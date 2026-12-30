#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# run_scanners.sh — run deterministic security scanners, REDACT all output,
# and write results to security-reports/raw/ for Claude to analyse.
#
# Every tool is optional: missing tools are skipped and listed in summary.md.
# Nothing here prints a raw secret: all output passes through redact.py.
# ---------------------------------------------------------------------------
set -uo pipefail

# Kit root = two levels above this script (works when the kit is installed in a subfolder of a repo).
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT" || exit 1
OUT="security-reports/raw"
mkdir -p "$OUT"
REDACT="python3 security/scripts/redact.py"
EXCL_DIRS=".git,.venv,venv,env,node_modules,__pycache__,dist,build,security-reports,.claude"
have() { command -v "$1" >/dev/null 2>&1; }

SUMMARY="$OUT/summary.md"
{
  echo "# Scanner summary"
  echo "_Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ) — all output redacted_"
  echo
} > "$SUMMARY"
note() { echo "- $*" >> "$SUMMARY"; }

# 1. Gitleaks — secrets in working tree AND full git history ------------------
if have gitleaks; then
  tmp="$(mktemp)"
  # gitleaks 8.19+ scans repositories with "gitleaks git"; older releases only have "detect".
  if gitleaks git --help >/dev/null 2>&1; then
    gitleaks git . --redact --no-banner --report-format json --report-path "$tmp" >/dev/null 2>&1
  else
    gitleaks detect --source . --redact --no-banner --report-format json --report-path "$tmp" >/dev/null 2>&1
  fi
  $REDACT < "$tmp" > "$OUT/gitleaks.json"; rm -f "$tmp"
  note "gitleaks: $(python3 -c 'import json,sys;print(len(json.load(open(sys.argv[1]))))' "$OUT/gitleaks.json" 2>/dev/null || echo '?') findings (history included)"
else note "gitleaks: NOT INSTALLED (https://github.com/gitleaks/gitleaks)"; fi

# 2. TruffleHog — history scan. --no-verification keeps secrets INSIDE (no API calls to providers)
if have trufflehog; then
  trufflehog git "file://$ROOT" --json --no-verification --no-update 2>/dev/null | $REDACT > "$OUT/trufflehog.jsonl"
  note "trufflehog: $(wc -l < "$OUT/trufflehog.jsonl" | tr -d ' ') findings (unverified mode by design)"
else note "trufflehog: NOT INSTALLED (https://github.com/trufflesecurity/trufflehog)"; fi

# 3. Bandit — Python SAST -----------------------------------------------------
if have bandit; then
  bandit -r . -x "./${EXCL_DIRS//,/,./}" -f json -q 2>/dev/null | $REDACT > "$OUT/bandit.json"
  note "bandit: done"
else note "bandit: NOT INSTALLED (pip install bandit)"; fi

# 4. Semgrep — Python, secrets, OWASP rulesets (metrics off) ------------------
if have semgrep; then
  semgrep scan --metrics=off --quiet --json \
    --config p/python --config p/secrets --config p/owasp-top-ten \
    --exclude .venv --exclude venv --exclude node_modules --exclude security-reports \
    2>/dev/null | $REDACT > "$OUT/semgrep.json"
  note "semgrep: done"
else note "semgrep: NOT INSTALLED (pip install semgrep)"; fi

# 5. pip-audit — known-vulnerable dependencies --------------------------------
if have pip-audit; then
  found_req=0
  while IFS= read -r req; do
    found_req=1
    safe_name="$(echo "$req" | tr '/' '_')"
    pip-audit -r "$req" -f json 2>/dev/null | $REDACT > "$OUT/pip-audit_${safe_name}.json"
  done < <(git ls-files 2>/dev/null | grep -E '(^|/)requirements[^/]*\.txt$' || true)
  if [ "$found_req" = 0 ]; then
    note "pip-audit: no requirements*.txt; run 'pip-audit' inside the project venv for pyproject/poetry/uv projects"
  else note "pip-audit: done"; fi
else note "pip-audit: NOT INSTALLED (pip install pip-audit)"; fi

# 6. Credential inventory — NAMES ONLY (never values) -------------------------
{
  echo "# Environment variable / config key names referenced in code"
  grep -rhoE --include='*.py' \
    "(os\.environ\.get|os\.getenv|os\.environ\[|environ\.get|getenv)\(?\s*['\"][A-Za-z0-9_]+['\"]" . 2>/dev/null \
    | grep -oE "['\"][A-Za-z0-9_]+['\"]" | tr -d "'\"" | sort | uniq -c | sort -rn
  echo
  echo "# Pydantic BaseSettings / SecretStr usage"
  grep -rnE --include='*.py' "BaseSettings|SecretStr|SecretBytes" . 2>/dev/null | cut -d: -f1,2 | sort -u
} > "$OUT/credential-inventory.txt"
note "credential inventory (names only): written"

# 7. Secret-file presence — PATHS ONLY, plus whether git tracks / ignores them -
{
  echo "# Secret-like files present (paths only — contents never read)"
  find . \( -path ./.git -o -path ./node_modules -o -path ./.venv -o -path ./venv -o -path ./security -o -path ./security-reports -o -path ./.claude -o -name __pycache__ \) -prune -o -type f \( \
      -name '.env' -o -name '.env.*' -o -name '*.pem' -o -name '*.key' -o -name '*.p12' -o -name '*.pfx' \
      -o -name 'credentials*.json' -o -name '*service*account*.json' -o -name '*.tfvars' \
      -o -name 'terraform.tfstate*' -o -name '.netrc' -o -name '.pypirc' -o -name 'id_rsa*' -o -name '*secret*' \
    \) -print 2>/dev/null | grep -vE '\.(example|sample|template|dist|tmpl)$' | while read -r f; do
      tracked="untracked"; git ls-files --error-unmatch "$f" >/dev/null 2>&1 && tracked="TRACKED-IN-GIT"
      ignored="not-ignored"; git check-ignore -q "$f" 2>/dev/null && ignored="gitignored"
      echo "$f  [$tracked] [$ignored]"
    done
  echo
  echo "# Secret-like files that EVER existed in git history"
  git log --all --pretty=format: --name-only --diff-filter=A 2>/dev/null \
    | grep -E '(^|/)(\.env(\.[^/]*)?|[^/]*\.(pem|key|p12|pfx|tfvars)|credentials[^/]*\.json|terraform\.tfstate[^/]*)$' \
    | grep -vE '\.(example|sample|template|dist|tmpl)$' | sort -u
} > "$OUT/secret-files.txt"
note "secret-file presence + history: written"

# 8. AI tooling / agent config inventory (possible injection or malicious hooks)
{
  echo "# AI-tooling and MCP configuration files in this repo"
  git ls-files 2>/dev/null | grep -E '(^|/)(CLAUDE\.md|AGENTS\.md|\.mcp\.json|mcp[^/]*\.json|\.cursorrules|\.claude/|\.cursor/|\.github/copilot)' || true
  echo
  echo "# Python files that look like MCP servers/clients or LLM integrations"
  grep -rlE --include='*.py' "from mcp|import mcp|FastMCP|StdioServerParameters|ClientSession|anthropic|openai|langchain|llama_index|litellm" . 2>/dev/null \
    | grep -vE '/(\.venv|venv|node_modules|security-reports)/|^\./(security|\.claude)/' | sort
} > "$OUT/ai-surface.txt"
note "AI/MCP surface inventory: written"

# 9. Hidden / bidirectional Unicode (Trojan Source, invisible prompt-injection payloads)
python3 security/scripts/scan_unicode.py 2>/dev/null | grep -vE '^(security/|\.claude/)' > "$OUT/hidden-unicode.txt" || true
hu_count="$(grep -c . "$OUT/hidden-unicode.txt" 2>/dev/null || true)"
note "hidden-unicode: ${hu_count:-0} suspicious line(s)"

# 10. OSV-Scanner — lockfiles incl. poetry.lock / uv.lock / Pipfile.lock (complements pip-audit)
if have osv-scanner; then
  osv-scanner scan source -r --format json . 2>/dev/null | $REDACT > "$OUT/osv.json" || \
  osv-scanner --format json -r . 2>/dev/null | $REDACT > "$OUT/osv.json"
  note "osv-scanner: done"
else note "osv-scanner: not installed (optional, https://github.com/google/osv-scanner)"; fi

# 11. zizmor — GitHub Actions security (pull_request_target, injection, unpinned actions)
if [ -d .github/workflows ]; then
  if have zizmor; then zizmor --format json .github/workflows 2>/dev/null | $REDACT > "$OUT/zizmor.json"; note "zizmor: done"
  else note "zizmor: not installed (optional, pip install zizmor)"; fi
fi

# 12. hadolint — Dockerfile best practices
if ls Dockerfile* */Dockerfile* >/dev/null 2>&1; then
  if have hadolint; then hadolint -f json $(ls Dockerfile* */Dockerfile* 2>/dev/null) 2>/dev/null | $REDACT > "$OUT/hadolint.json"; note "hadolint: done"
  else note "hadolint: not installed (optional)"; fi
fi

# 13. SBOM (CycloneDX) — inventory for supply-chain review
if have cyclonedx-py; then
  cyclonedx-py environment --of JSON -o "$OUT/sbom.cdx.json" >/dev/null 2>&1 && note "sbom: written" || note "sbom: failed"
else note "cyclonedx-py: not installed (optional, pip install cyclonedx-bom)"; fi

# 14. Python version end-of-life hint
pyver="$(grep -hoE 'python_requires\s*=\s*["'"'"'][^"'"'"']+|requires-python\s*=\s*["'"'"'][^"'"'"']+|^FROM python:[0-9.]+' pyproject.toml setup.cfg setup.py Dockerfile* 2>/dev/null | head -3 | tr '\n' ' ')"
note "python version declarations: ${pyver:-none found} (flag anything < 3.10 as EOL/near-EOL)"

echo >> "$SUMMARY"
echo "Raw results: \`$OUT/\`" >> "$SUMMARY"
cat "$SUMMARY"

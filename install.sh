#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# install.sh — copy the Claude security-audit kit into a target repository.
#
#   ./install.sh /path/to/your-repo        # install
#   ./install.sh /path/to/your-repo --force  # overwrite kit-owned files without prompting
#
# Safe by design:
#   * merges .claude/settings.json (union of permissions, appends hooks) after a backup
#   * never overwrites an existing CLAUDE.md — it adds an @import line instead
#   * adds security-reports/ to .gitignore (reports contain vulnerability details)
# ---------------------------------------------------------------------------
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-}"
FORCE="${2:-}"
[ -z "$TARGET" ] && { echo "usage: $0 /path/to/target-repo [--force]"; exit 1; }
TARGET="$(cd "$TARGET" && pwd)"
[ "$KIT" = "$TARGET" ] && { echo "Target must differ from the kit directory."; exit 1; }
command -v python3 >/dev/null || { echo "python3 is required."; exit 1; }

echo "Installing Claude security-audit kit into: $TARGET"
TS="$(date +%Y%m%d%H%M%S)"
mkdir -p "$TARGET/.claude/agents" "$TARGET/.claude/commands" "$TARGET/.claude/hooks" \
         "$TARGET/.claude/skills" "$TARGET/security/scripts"

copy() {  # copy file, asking before overwrite unless --force
  local src="$1" dst="$2"
  if [ -e "$dst" ] && ! cmp -s "$src" "$dst" && [ "$FORCE" != "--force" ]; then
    cp "$dst" "$dst.bak.$TS"; echo "  backed up existing $(realpath --relative-to="$TARGET" "$dst" 2>/dev/null || echo "$dst")"
  fi
  cp "$src" "$dst"
}

# agents may be organised in category subfolders (agents/security/, agents/ai-ml-security/, ...);
# copy recursively and preserve the relative path (the agent's identity is its frontmatter `name`,
# not its path, so the subfolders are purely organisational)
while IFS= read -r -d '' f; do
  rel="${f#"$KIT"/.claude/agents/}"
  mkdir -p "$TARGET/.claude/agents/$(dirname "$rel")"
  copy "$f" "$TARGET/.claude/agents/$rel"
done < <(find "$KIT/.claude/agents" -type f -name '*.md' -print0)
for f in "$KIT"/.claude/commands/*.md; do copy "$f" "$TARGET/.claude/commands/$(basename "$f")"; done
# retired kit commands (covered by other commands): remove them from earlier installs, keeping a backup
for old in mcp-audit ai-governance control-evidence quality-review security-fix; do
  if [ -f "$TARGET/.claude/commands/$old.md" ]; then
    mv "$TARGET/.claude/commands/$old.md" "$TARGET/.claude/commands/$old.md.bak.$TS"; echo "  retired /$old (backup kept)"
  fi
done
for f in "$KIT"/.claude/hooks/*.py;    do copy "$f" "$TARGET/.claude/hooks/$(basename "$f")"; done
# every skill the kit ships (python-ai-backend-security, code-structure-optimization, ...);
# only kit-owned skill folders are replaced, the target repo's own skills are untouched
for d in "$KIT"/.claude/skills/*/; do
  skill="$(basename "$d")"
  rm -rf "$TARGET/.claude/skills/$skill"
  # copy without bytecode caches (skills may contain helper scripts/)
  mkdir -p "$TARGET/.claude/skills"
  if command -v rsync >/dev/null 2>&1; then
    rsync -a --exclude='__pycache__/' --exclude='*.pyc' --exclude='*.pyo' \
      "$KIT/.claude/skills/$skill" "$TARGET/.claude/skills/"
  else
    cp -R "$KIT/.claude/skills/$skill" "$TARGET/.claude/skills/"
    find "$TARGET/.claude/skills/$skill" \( -type d -name '__pycache__' -o -name '*.pyc' -o -name '*.pyo' \) \
      -exec rm -rf {} + 2>/dev/null || true
  fi
done
for f in "$KIT"/security/scripts/*;    do [ -f "$f" ] && copy "$f" "$TARGET/security/scripts/$(basename "$f")"; done
# never leave bytecode next to installed hooks/scripts either
find "$TARGET/.claude/hooks" "$TARGET/security/scripts" "$TARGET/.claude/skills" \
  \( -type d -name '__pycache__' -o -name '*.pyc' -o -name '*.pyo' \) \
  -exec rm -rf {} + 2>/dev/null || true
mkdir -p "$TARGET/security/schema"
cp "$KIT"/security/schema/*.json "$TARGET/security/schema/"
chmod +x "$TARGET"/.claude/hooks/*.py "$TARGET"/security/scripts/*.sh "$TARGET"/security/scripts/*.py

# --- settings.json merge -----------------------------------------------------
python3 - "$KIT/.claude/settings.json" "$TARGET/.claude/settings.json" "$TS" <<'PY'
import json, os, shutil, sys
kit_path, tgt_path, ts = sys.argv[1:4]
kit = json.load(open(kit_path))
if os.path.exists(tgt_path):
    shutil.copy(tgt_path, f"{tgt_path}.bak.{ts}")
    try:
        tgt = json.load(open(tgt_path))
    except Exception:
        print("  existing settings.json is not valid JSON; kit settings written to settings.security.json — merge manually")
        json.dump(kit, open(tgt_path.replace("settings.json", "settings.security.json"), "w"), indent=2)
        sys.exit(0)
else:
    tgt = {}
perms = tgt.setdefault("permissions", {})
for key in ("allow", "ask", "deny"):
    merged = list(dict.fromkeys(perms.get(key, []) + kit["permissions"].get(key, [])))
    perms[key] = merged
# deny always wins in Claude Code, but remove kit-denied entries from allow for clarity
perms["allow"] = [a for a in perms["allow"] if a not in perms["deny"]]
# Report writes: bare "Edit"/"Write" in ask outrank Write/Edit(./security-reports/**) in allow and made every
# report write prompt (or fail headless). Edits elsewhere still prompt by default, so drop them.
perms["ask"] = [r for r in perms["ask"] if r not in ("Edit", "Write")]
# MANDATORY: Claude may never push. Drop any team allow/ask rule for git push and force the deny rule.
for key in ("allow", "ask"):
    perms[key] = [r for r in perms[key] if not r.replace(" ", "").startswith("Bash(gitpush")]
if "Bash(git push:*)" not in perms["deny"]:
    perms["deny"].append("Bash(git push:*)")
perms["disableBypassPermissionsMode"] = "disable"
if tgt.get("enableAllProjectMcpServers") is True:
    print("  NOTE: enableAllProjectMcpServers was true; set to false (approve MCP servers explicitly)")
tgt["enableAllProjectMcpServers"] = False
hooks = tgt.setdefault("hooks", {})
for event, groups in kit["hooks"].items():
    existing = hooks.setdefault(event, [])
    existing_cmds = {h.get("command") for g in existing for h in g.get("hooks", [])}
    for g in groups:
        if not any(h.get("command") in existing_cmds for h in g["hooks"]):
            existing.append(g)
tgt.setdefault("$schema", kit.get("$schema"))
json.dump(tgt, open(tgt_path, "w"), indent=2)
print("  merged .claude/settings.json (backup kept)" if os.path.exists(f"{tgt_path}.bak.{ts}") else "  created .claude/settings.json")
PY

# --- CLAUDE.md ----------------------------------------------------------------
cp "$KIT/CLAUDE.md" "$TARGET/.claude/CLAUDE.security.md"
IMPORT_LINE="@.claude/CLAUDE.security.md"
if [ -f "$TARGET/CLAUDE.md" ]; then
  if ! grep -qF "$IMPORT_LINE" "$TARGET/CLAUDE.md"; then
    printf '\n\n## Security audit mode\nSecurity review rules and workflow:\n%s\n' "$IMPORT_LINE" >> "$TARGET/CLAUDE.md"
    echo "  appended import to existing CLAUDE.md"
  fi
else
  printf '# CLAUDE.md\n\n%s\n' "$IMPORT_LINE" > "$TARGET/CLAUDE.md"
  echo "  created CLAUDE.md (imports .claude/CLAUDE.security.md)"
fi

# --- .gitignore -----------------------------------------------------------------
touch "$TARGET/.gitignore"
for line in "security-reports/" ".claude/settings.local.json" "*.bak.*"; do
  grep -qxF "$line" "$TARGET/.gitignore" || echo "$line" >> "$TARGET/.gitignore"
done
echo "  ensured security-reports/ is gitignored"

# --- optional CI workflow -------------------------------------------------------
if [ -d "$TARGET/.github" ] || [ "$FORCE" = "--force" ]; then
  mkdir -p "$TARGET/.github/workflows"
  [ -e "$TARGET/.github/workflows/claude-security-review.yml" ] || \
    cp "$KIT/templates/github-workflows/claude-security-review.yml" "$TARGET/.github/workflows/"
  echo "  added .github/workflows/claude-security-review.yml (review before enabling)"
fi

# --- integrity lock + self-test -------------------------------------------------
( cd "$TARGET" && CLAUDE_PROJECT_DIR="$TARGET" python3 security/scripts/make_lock.py >/dev/null && echo "  wrote security/kit.lock.json" )
echo "  running guardrail self-test..."
if ( cd "$TARGET" && bash security/scripts/selftest.sh >/tmp/kit-selftest.$$ 2>&1 ); then
  echo "  self-test: $(tail -1 /tmp/kit-selftest.$$)"
else
  echo "  SELF-TEST FAILED — see output below; do not rely on the guardrails until fixed:"; cat /tmp/kit-selftest.$$
fi
rm -f /tmp/kit-selftest.$$

cat <<MSG

Done. Next steps:
  1. cd "$TARGET"
  2. (optional) install scanners:  pip install bandit semgrep pip-audit zizmor cyclonedx-bom ; brew install gitleaks trufflehog osv-scanner hadolint
  3. Fill in section 8 of .claude/CLAUDE.security.md (framework, LLM provider, MCP servers...).
  4. Start Claude Code:  claude
       (session start prints "[security-kit] guardrails verified")
       /hooks         -> confirm the 4 hooks are registered
       /permissions   -> confirm deny rules loaded
       /security-audit
  5. Read security-reports/SECURITY_AUDIT_REPORT.md
MSG

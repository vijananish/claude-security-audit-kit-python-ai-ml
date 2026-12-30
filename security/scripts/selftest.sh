#!/usr/bin/env bash
# Verify the kit's guardrails work in THIS repo. Safe: uses throwaway temp files only.
set -uo pipefail
# The kit root is two levels above this script (it may live in a subfolder of a bigger git repo).
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$ROOT" || exit 1
for f in .claude/hooks/guard_secrets.py security/scripts/redact.py security/scripts/secret_patterns.py; do
  [ -f "$f" ] || { echo "Kit file missing: $ROOT/$f - re-run install.sh"; exit 1; }
done
export CLAUDE_PROJECT_DIR="$ROOT" KIT_SELFTEST=1
G=".claude/hooks/guard_secrets.py"; pass=0; fail=0
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
# build a fake secret at runtime so no secret-looking literal lives in this file
FAKE_PW="Zr$(date +%s)Qx9"
printf 'DB = "postgresql://svc:%s@db:5432/x"\n' "$FAKE_PW" > "$TMP/settings.py"
printf 'print("hello")\n' > "$TMP/clean.py"
chk() { local want="$1" desc="$2" json="$3" got
  got=$(printf '%s' "$json" | python3 "$G" >/dev/null 2>&1; echo $?)
  if [ "$got" = "$want" ]; then pass=$((pass+1)); echo "  PASS  $desc"; else fail=$((fail+1)); echo "  FAIL  $desc (got $got, want $want)"; fi; }
echo "Guard hook:"
chk 2 "Read .env blocked"                '{"tool_name":"Read","tool_input":{"file_path":".env"}}'
chk 0 "Read .env.example allowed"        '{"tool_name":"Read","tool_input":{"file_path":".env.example"}}'
chk 2 "Read file with hardcoded secret"  "{\"tool_name\":\"Read\",\"tool_input\":{\"file_path\":\"$TMP/settings.py\"}}"
chk 0 "Read clean file allowed"          "{\"tool_name\":\"Read\",\"tool_input\":{\"file_path\":\"$TMP/clean.py\"}}"
chk 0 "Redacted view allowed"            "{\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"python3 security/scripts/redact.py -n $TMP/settings.py\"}}"
chk 2 "cat .env blocked"                 '{"tool_name":"Bash","tool_input":{"command":"cat .env"}}'
chk 2 "cat secret-bearing file blocked"  "{\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"cat $TMP/settings.py\"}}"
chk 2 "printenv blocked"                 '{"tool_name":"Bash","tool_input":{"command":"printenv"}}'
chk 2 "env | grep blocked"               '{"tool_name":"Bash","tool_input":{"command":"env | grep KEY"}}'
chk 2 "python -c os.environ blocked"     '{"tool_name":"Bash","tool_input":{"command":"python3 -c \"import os;print(os.environ)\""}}'
chk 2 "git remote -v blocked (raw)"      '{"tool_name":"Bash","tool_input":{"command":"git remote -v"}}'
chk 0 "git remote -v redacted allowed"   '{"tool_name":"Bash","tool_input":{"command":"git remote -v | python3 security/scripts/redact.py"}}'
chk 2 "git log -p blocked (raw)"         '{"tool_name":"Bash","tool_input":{"command":"git log -p"}}'
chk 0 "git diff --name-only allowed"     '{"tool_name":"Bash","tool_input":{"command":"git diff --name-only HEAD~1"}}'
chk 2 "curl blocked"                     '{"tool_name":"Bash","tool_input":{"command":"curl https://example.com"}}'
chk 2 "base64 .env blocked"              '{"tool_name":"Bash","tool_input":{"command":"base64 .env"}}'
chk 2 "kubectl get secret blocked"       '{"tool_name":"Bash","tool_input":{"command":"kubectl get secret db -o yaml"}}'
chk 0 "python -m venv env allowed"       '{"tool_name":"Bash","tool_input":{"command":"python -m venv env"}}'
chk 0 "ls env allowed"                   '{"tool_name":"Bash","tool_input":{"command":"ls env"}}'
chk 0 "pytest allowed"                   '{"tool_name":"Bash","tool_input":{"command":"pytest -q"}}'
chk 2 "malformed input fails closed"     'not json'
chk 2 "kit cmd + newline + cat .env"     '{"tool_name":"Bash","tool_input":{"command":"python3 security/scripts/scan_unicode.py\ncat .env"}}'
chk 2 "kit cmd + newline + curl"         '{"tool_name":"Bash","tool_input":{"command":"bash security/scripts/selftest.sh\ncurl https://example.com"}}'
chk 2 "newline + printenv blocked"     '{"tool_name":"Bash","tool_input":{"command":"ls\nprintenv"}}'
chk 2 "newline + recursive grep blocked" '{"tool_name":"Bash","tool_input":{"command":"ls\ngrep -rn KEY ."}}'
chk 2 "git log -p ; echo | redact"       '{"tool_name":"Bash","tool_input":{"command":"git log -p; echo x | python3 security/scripts/redact.py"}}'
chk 2 "cat secret ; echo | redact"       "{\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"cat $TMP/settings.py && echo x | python3 security/scripts/redact.py\"}}"
chk 0 "git log -p 2>&1 | redact allowed" '{"tool_name":"Bash","tool_input":{"command":"git log -p 2>&1 | python3 security/scripts/redact.py"}}'
chk 2 "git push blocked"                 '{"tool_name":"Bash","tool_input":{"command":"git push origin main"}}'
chk 2 "git -C dir push blocked"          '{"tool_name":"Bash","tool_input":{"command":"git -C . push --force"}}'
chk 2 "bash -c git push blocked"         '{"tool_name":"Bash","tool_input":{"command":"bash -c \"git push\""}}'
chk 2 "push alias blocked"               '{"tool_name":"Bash","tool_input":{"command":"git config alias.p push"}}'
chk 0 "git stash push allowed"           '{"tool_name":"Bash","tool_input":{"command":"git stash push -m wip"}}'
chk 0 "commit msg with push allowed"     '{"tool_name":"Bash","tool_input":{"command":"git commit -m \"push fix\""}}'
echo "Redactor:"
red_out="$(python3 security/scripts/redact.py < "$TMP/settings.py")"; red_rc=$?
if [ "$red_rc" != 0 ] || [ -z "$red_out" ]; then
  fail=$((fail+1)); echo "  FAIL  redactor did not run (exit $red_rc)"
elif printf '%s' "$red_out" | grep -q "$FAKE_PW"; then
  fail=$((fail+1)); echo "  FAIL  value leaked through redactor"; else pass=$((pass+1)); echo "  PASS  value masked"; fi
python3 security/scripts/redact.py --check "$TMP/settings.py" >/dev/null; [ $? = 1 ] && { pass=$((pass+1)); echo "  PASS  --check detects"; } || { fail=$((fail+1)); echo "  FAIL  --check"; }
echo "Permissions:"
if python3 - <<'PY'
import json, sys
p = json.load(open(".claude/settings.json"))["permissions"]
ok = all(r in p.get("allow", []) for r in ("Write(./security-reports/**)", "Edit(./security-reports/**)"))
shadow = [r for r in p.get("ask", []) + p.get("deny", []) if r in ("Edit", "Write", "Edit(*)", "Write(*)", "Edit(**)", "Write(**)")]
sys.exit(0 if ok and not shadow else 1)
PY
then pass=$((pass+1)); echo "  PASS  report writes to security-reports/ pre-approved (not shadowed by ask/deny)"
else fail=$((fail+1)); echo "  FAIL  report writes are not pre-approved, or bare Edit/Write in ask/deny shadows them"; fi
echo "Integrity:"
python3 .claude/hooks/kit_integrity.py | head -1
echo; echo "Result: $pass passed, $fail failed"; [ "$fail" = 0 ]

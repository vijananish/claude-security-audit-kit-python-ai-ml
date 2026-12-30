#!/usr/bin/env python3
"""Replace a hardcoded secret with an environment-variable reference — without
ever printing the secret. Used by /fix (requires human approval).

  python3 security/scripts/secret_to_env.py <file> <line> <ENV_VAR_NAME> [--dry-run]

  .py                        -> os.environ["NAME"]   (adds `import os` if missing)
  .yml/.yaml/.env-like/.ini  -> ${NAME}
  .toml/.json/.cfg/others    -> refuses (edit manually with the redacted view)

Prints a MASKED before/after of the changed line. Remember: the old value is still
in git history -> it must be ROTATED.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secret_patterns import RULES, _looks_placeholder, redact  # noqa: E402


def main() -> int:
    a = [x for x in sys.argv[1:] if x != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(a) != 3 or not re.fullmatch(r"[A-Z][A-Z0-9_]{1,63}", a[2]):
        print(__doc__)
        return 2
    path, lineno, name = a[0], int(a[1]), a[2]
    ext = os.path.splitext(path)[1].lower()
    base = os.path.basename(path).lower()
    if ext == ".py":
        repl = f'os.environ["{name}"]'
    elif ext in (".yml", ".yaml", ".ini", ".conf", ".properties") or base.startswith(("docker-compose", "compose")):
        repl = "${" + name + "}"
    else:
        print(f"Unsupported file type '{ext}'. Edit manually using: python3 security/scripts/redact.py -n {path}")
        return 2

    lines = open(path, encoding="utf-8").read().split("\n")
    if not 1 <= lineno <= len(lines):
        print("line out of range")
        return 2
    line = lines[lineno - 1]
    spans = []
    for rule in RULES:
        for m in rule.regex.finditer(line):
            v = m.group(rule.group)
            if v and not _looks_placeholder(v):
                spans.append(m.span(rule.group))
    if not spans:
        print(f"No secret-like value detected on {path}:{lineno}. Nothing changed.")
        return 1
    s0, e0 = min(s for s, _ in spans), max(e for _, e in spans)
    # widen to the enclosing quoted literal, if any
    q = None
    for qc in ('"', "'"):
        ls, rs = line.rfind(qc, 0, s0), line.find(qc, e0)
        if ls != -1 and rs != -1:
            q = (ls, rs + 1)
            break
    if q and ext == ".py":
        new = line[: q[0]] + repl + line[q[1]:]
    elif q:
        new = line[: q[0]] + '"' + repl + '"' + line[q[1]:]
    else:
        new = line[:s0] + repl + line[e0:]

    print(f"{path}:{lineno}")
    print("  before: " + redact(line).strip())
    print("  after:  " + new.strip())
    if dry:
        print("(dry run — no change written)")
        return 0
    lines[lineno - 1] = new
    text = "\n".join(lines)
    if ext == ".py" and not re.search(r"^\s*import os\b|^\s*from os\b|^\s*import .*\bos\b", text, re.M):
        text = "import os\n" + text
        print("  added: import os")
    open(path, "w", encoding="utf-8").write(text)
    print(f"Done. Set {name} in your secrets manager / environment, and ROTATE the old credential.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

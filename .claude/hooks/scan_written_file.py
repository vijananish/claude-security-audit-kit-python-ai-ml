#!/usr/bin/env python3
"""PostToolUse hook — after Write/Edit, scan the file for secret-like values.

If anything is found, exit 2 so Claude is told (with masked values) to remove it.
Reports must never contain real secrets; code edits must never introduce them.
"""
import json
import os
import sys

PROJECT = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
sys.path.insert(0, os.path.join(PROJECT, "security", "scripts"))
from secret_patterns import find_secrets  # noqa: E402

SKIP = ("security/scripts/secret_patterns.py", "security/scripts/redact.py",
        ".claude/hooks/", ".claude/skills/")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    path = (data.get("tool_input") or {}).get("file_path", "")
    if not path or not os.path.isfile(path):
        return
    rel = os.path.relpath(path, PROJECT)
    if any(rel.startswith(s) or s in rel for s in SKIP):
        return
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return
    hits = find_secrets(text)
    if not hits:
        return
    lines = "\n".join(f"  {rel}:{h.line} {h.rule} -> {h.masked}" for h in hits[:20])
    in_reports = rel.startswith("security-reports")
    advice = (
        "This is a REPORT: replace every value with its masked form immediately."
        if in_reports else
        "If these values pre-existed in the file, record them as findings (INV-01) and do not "
        "copy them anywhere. If your edit introduced them, revert that part now."
    )
    print("SECRET-LIKE VALUES DETECTED after write:\n" + lines + "\n" + advice, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()

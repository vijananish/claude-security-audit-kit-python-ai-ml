#!/usr/bin/env python3
"""SessionStart hook — verify the security kit has not been tampered with.

Compares SHA-256 of the kit's hooks, scripts and settings against security/kit.lock.json
(written by install.sh). Anything printed on stdout is added to Claude's context.
"""
import hashlib
import json
import os
import sys

PROJECT = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
LOCK = os.path.join(PROJECT, "security", "kit.lock.json")


def sha(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def main() -> None:
    if not os.path.exists(LOCK):
        print("[security-kit] WARNING: security/kit.lock.json missing — guardrail integrity cannot be verified. "
              "Re-run install.sh or: python3 security/scripts/make_lock.py")
        return
    lock = json.load(open(LOCK))
    changed, missing = [], []
    for rel, digest in lock.get("files", {}).items():
        p = os.path.join(PROJECT, rel)
        if not os.path.exists(p):
            missing.append(rel)
        elif sha(p) != digest:
            changed.append(rel)
    if changed or missing:
        print("[security-kit] INTEGRITY ALERT: guardrail files differ from the installed lock.\n"
              f"  changed: {changed}\n  missing: {missing}\n"
              "Tell the user before doing anything else. Do not run audits until they confirm the change "
              "is intentional (then: python3 security/scripts/make_lock.py).")
    else:
        print(f"[security-kit] guardrails verified ({len(lock['files'])} files, kit v{lock.get('version', '?')}). "
              "Security audit mode active: follow .claude/CLAUDE.security.md.")


if __name__ == "__main__":
    main()
    sys.exit(0)

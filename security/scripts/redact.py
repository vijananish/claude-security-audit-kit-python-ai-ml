#!/usr/bin/env python3
"""Mask secrets in text. Use as a pipe filter or as a redacted file viewer.

  git log -p | python3 security/scripts/redact.py
  python3 security/scripts/redact.py -n app/settings.py      # numbered, redacted view
  python3 security/scripts/redact.py --check report.md       # exit 1 if secrets found
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secret_patterns import find_secrets, redact  # noqa: E402


def _read(f: str) -> str:
    if f == "-":
        return sys.stdin.read()
    with open(f, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def main() -> int:
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__.strip())
        return 0
    check, number = "--check" in args, "-n" in args
    files = [a for a in args if a not in ("--check", "-n", "-h", "--help")]

    if check:
        found = 0
        for f in files or ["-"]:
            for h in find_secrets(_read(f)):
                found += 1
                print(f"{f}:{h.line}: {h.rule} {h.masked}")
        return 1 if found else 0

    for f in files or ["-"]:
        text = redact(_read(f))  # redact the whole text first (multi-line keys)
        if len(files) > 1:
            print(f"==> {f} <==")
        if number:
            for i, line in enumerate(text.splitlines(), 1):
                print(f"{i:6}\t{line}")
        else:
            sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

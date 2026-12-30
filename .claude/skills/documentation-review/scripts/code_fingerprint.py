#!/usr/bin/env python3
"""Prove that a documentation edit did not change Python code behaviour.

Computes a SHA-256 of each file's AST with docstrings removed and without line/column info.
Comments are not part of the AST, so comment and docstring edits leave the fingerprint unchanged;
any change to code changes it. Prints only file names and hashes - never file content.

  python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --save  security-reports/docs/fingerprints.json a.py b.py
  python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --verify security-reports/docs/fingerprints.json

Exit codes: 0 = all unchanged, 1 = at least one file's code changed, 2 = usage or parse error.
"""
import ast
import hashlib
import json
import os
import sys


def _strip_docstrings(tree: ast.AST) -> ast.AST:
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                node.body = body[1:] or [ast.Pass()]
    return tree


def fingerprint(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)
    dumped = ast.dump(_strip_docstrings(tree), annotate_fields=True, include_attributes=False)
    return hashlib.sha256(dumped.encode()).hexdigest()


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("--save", "--verify"):
        print(__doc__.strip().splitlines()[0])
        print("usage: --save <store.json> <file.py>... | --verify <store.json>")
        return 2
    mode, store = args[0], args[1]
    if mode == "--save":
        files = [f for f in args[2:] if f.endswith(".py")]
        skipped = [f for f in args[2:] if not f.endswith(".py")]
        out = {}
        for f in files:
            try:
                out[f] = fingerprint(f)
            except (SyntaxError, OSError) as exc:
                print(f"cannot fingerprint {f}: {type(exc).__name__}")
                return 2
        os.makedirs(os.path.dirname(store) or ".", exist_ok=True)
        with open(store, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)
        print(f"saved {len(out)} fingerprint(s) to {store}")
        for f in skipped:
            print(f"skipped (not Python, cannot verify): {f}")
        return 0
    try:
        saved = json.load(open(store, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"cannot read {store}: {type(exc).__name__}")
        return 2
    changed = 0
    for f, digest in saved.items():
        try:
            now = fingerprint(f)
        except (SyntaxError, OSError) as exc:
            print(f"CHANGED  {f} (now unparseable: {type(exc).__name__})")
            changed += 1
            continue
        if now == digest:
            print(f"OK       {f} (only docstrings/comments differ, if anything)")
        else:
            print(f"CHANGED  {f} (code changed - revert the non-documentation part)")
            changed += 1
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Write security/kit.lock.json with SHA-256 of every guardrail file (checked at SessionStart)."""
import hashlib
import json
import os
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
VERSION = "1.1.0"
FILES = [
    ".claude/settings.json",
    ".claude/hooks/guard_secrets.py", ".claude/hooks/scan_written_file.py",
    ".claude/hooks/injection_sentinel.py", ".claude/hooks/kit_integrity.py",
    "security/scripts/secret_patterns.py", "security/scripts/redact.py",
    "security/scripts/secret_to_env.py", "security/scripts/run_scanners.sh",
]
out = {"version": VERSION, "files": {}}
for rel in FILES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        out["files"][rel] = hashlib.sha256(open(p, "rb").read()).hexdigest()
json.dump(out, open(os.path.join(ROOT, "security", "kit.lock.json"), "w"), indent=2)
print(f"kit.lock.json written ({len(out['files'])} files)")
sys.exit(0)

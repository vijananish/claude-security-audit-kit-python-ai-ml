#!/usr/bin/env python3
"""Find hidden/bidirectional Unicode in tracked text files (Trojan Source, invisible
prompt-injection payloads in prompts/docs). Prints path:line:codepoint — never content."""
import subprocess
import sys
import unicodedata

SUSPECT = set(range(0xE0000, 0xE0080)) | set(range(0x200B, 0x2010)) | set(range(0x202A, 0x202F)) \
    | set(range(0x2060, 0x2065)) | set(range(0x2066, 0x206A)) | {0x00AD, 0x180E}

files = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n")
count = 0
for f in filter(None, files):
    try:
        data = open(f, "rb").read()
        if b"\x00" in data[:4096] or len(data) > 5_000_000:
            continue
        text = data.decode("utf-8")
    except Exception:
        continue
    for ln, line in enumerate(text.split("\n"), 1):
        for col, ch in enumerate(line, 1):
            cp = ord(ch)
            if cp in SUSPECT and not (ln == 1 and col == 1 and cp == 0xFEFF):
                count += 1
                print(f"{f}:{ln}:{col}: U+{cp:04X} {unicodedata.name(ch, 'TAG/UNNAMED')}")
                break
print(f"# {count} line(s) with hidden/bidi Unicode", file=sys.stderr)

#!/usr/bin/env python3
"""Compare two findings.json files -> New / Persisting / Fixed (regression tracking).

  python3 security/scripts/compare_findings.py security-reports/history/<old>.json security-reports/findings.json

Matching: by fingerprint if present, else by (area, cwe, first path, normalised title).
Line numbers are NOT part of the key, so code inserted above a finding does not turn it into
New + Fixed. When several findings share a key (e.g. two same-titled sinks in one file), old and
new are paired by closest start_line, so none is silently dropped.
"""
import json
import re
import sys
from collections import defaultdict

ORDER = ["Critical", "High", "Medium", "Low", "Info"]


def usage() -> None:
    print(__doc__.strip(), file=sys.stderr)


def key(f):
    if f.get("fingerprint"):
        return f["fingerprint"]
    area = f["id"].split("-")[1] if f["id"].count("-") >= 2 else ""
    path = (f.get("locations") or [{}])[0].get("path", "")
    title = re.sub(r"[^a-z0-9]+", " ", f.get("title", "").lower()).strip()
    cwe = (f.get("category") or {}).get("cwe", "")
    return f"{area}|{cwe}|{path}|{title}"


def line(f) -> int:
    v = (f.get("locations") or [{}])[0].get("start_line")
    return v if isinstance(v, int) else 0


def group(findings):
    """key -> list of findings (false positives excluded)."""
    out = defaultdict(list)
    for f in findings:
        if f.get("status") != "false_positive":
            out[key(f)].append(f)
    return out


def pair(olds, news):
    """Pair old/new findings sharing a key by closest start_line.
    Returns (persisting_new, unmatched_new, unmatched_old)."""
    cands = sorted((abs(line(o) - line(n)), i, j) for i, o in enumerate(olds) for j, n in enumerate(news))
    used_o, used_n, persisting = set(), set(), []
    for _, i, j in cands:
        if i not in used_o and j not in used_n:
            used_o.add(i)
            used_n.add(j)
            persisting.append(news[j])
    return (persisting,
            [n for j, n in enumerate(news) if j not in used_n],
            [o for i, o in enumerate(olds) if i not in used_o])


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("-h", "--help"):
        usage()
        return 0
    if len(argv) != 2:
        usage()
        return 2

    old = group(json.load(open(argv[0], encoding="utf-8"))["findings"])
    new_all = group(json.load(open(argv[1], encoding="utf-8"))["findings"])
    # a finding marked fixed in the new file counts as gone
    new = {k: [f for f in v if f.get("status") != "fixed"] for k, v in new_all.items()}

    new_items, persisting, fixed = [], [], []
    for k in set(old) | set(new):
        p, n, o = pair(old.get(k, []), new.get(k, []))
        persisting += p
        new_items += n
        fixed += o

    print("# Regression comparison\n")
    for label, items in (("New", new_items), ("Persisting", persisting), ("Fixed", fixed)):
        print(f"## {label} ({len(items)})")
        for f in sorted(items, key=lambda x: (ORDER.index(x["severity"]) if x.get("severity") in ORDER else 99,
                                              x.get("id", ""))):
            print(f"- {f.get('severity', '?'):8} {f.get('id', '?')}: {f.get('title', '')}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Validate security-reports/findings.json and convert it to SARIF 2.1.0
(for GitHub code scanning / IDEs).

  python3 security/scripts/findings_to_sarif.py [findings.json] [out.sarif]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secret_patterns import find_secrets  # noqa: E402

SEV = {"Critical": ("error", "9.5"), "High": ("error", "8.0"), "Medium": ("warning", "5.5"),
       "Low": ("note", "3.0"), "Info": ("note", "0.0")}
REQUIRED = ["id", "title", "severity", "confidence", "status", "locations", "source_to_sink", "fix"]

if any(a in ("-h", "--help") for a in sys.argv[1:]):
    print(__doc__.strip())
    sys.exit(0)

src = sys.argv[1] if len(sys.argv) > 1 else "security-reports/findings.json"
dst = sys.argv[2] if len(sys.argv) > 2 else "security-reports/findings.sarif"
raw = open(src, encoding="utf-8").read()
if find_secrets(raw):
    sys.exit("findings.json contains secret-like values — mask them first (redact.py --check).")
doc = json.loads(raw)
errors = []
for i, f in enumerate(doc.get("findings", [])):
    for k in REQUIRED:
        if not f.get(k):
            errors.append(f"finding[{i}] {f.get('id', '?')}: missing '{k}'")
    if f.get("severity") not in SEV:
        errors.append(f"finding[{i}] {f.get('id', '?')}: bad severity '{f.get('severity')}'")
if errors:
    sys.exit("Schema errors:\n  " + "\n  ".join(errors))

rules, results = {}, []
for f in doc["findings"]:
    if f.get("status") in ("false_positive", "fixed"):
        continue
    level, score = SEV[f["severity"]]
    cat = f.get("category", {})
    rid = cat.get("cwe") or f["id"].rsplit("-", 1)[0]
    rules.setdefault(rid, {"id": rid, "name": rid,
                           "shortDescription": {"text": f["title"]},
                           "properties": {"tags": [t for t in [cat.get("owasp"), cat.get("llm"),
                                                              cat.get("agentic"), cat.get("cwe")] if t],
                                          "security-severity": score}})
    results.append({
        "ruleId": rid, "level": level,
        "message": {"text": f"[{f['id']}] {f['title']} — {f['source_to_sink']} | Fix: {f['fix'][:500]}"},
        "locations": [{"physicalLocation": {"artifactLocation": {"uri": loc["path"]},
                                            "region": {"startLine": max(1, int(loc.get("start_line", 1)))}}}
                      for loc in f["locations"]],
        "partialFingerprints": {"findingId": f["id"]},
        "properties": {"confidence": f["confidence"], "invariant": f.get("invariant", "")},
    })
sarif = {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0",
         "runs": [{"tool": {"driver": {"name": "claude-security-audit-kit", "version": "1.1.0",
                                       "rules": list(rules.values())}}, "results": results}]}
json.dump(sarif, open(dst, "w"), indent=2)
print(f"OK: {len(doc['findings'])} findings validated, {len(results)} written to {dst}")

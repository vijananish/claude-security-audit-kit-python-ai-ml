#!/usr/bin/env python3
"""Keep the kit's external links maintained.

Offline (default):
  * every http(s) link in the checked documents must be registered in docs/REFERENCES.md
  * every docs/REFERENCES.md row must have a URL, a valid Verified date, and a unique ID and URL
  * rows not verified within --max-age days (default 180) are reported as stale
  * rows with status `partial` are listed as needing a human re-check
--online (maintainers / CI only; never from an audit session, see CLAUDE.md §3 rule 7):
  * also requests every registered URL and reports HTTP errors and redirects

Exit code 0 = clean, 1 = problems found. Kit-maintenance tool: install.sh does not copy it.
Usage: python3 maintenance/check_references.py [--online] [--max-age DAYS] [doc.md ...]
"""
import argparse
import datetime as dt
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(ROOT, "docs", "REFERENCES.md")
DEFAULT_DOCS = [
    "docs/OVERVIEW_FOR_MANAGEMENT.md",
    "docs/AGENTS_AND_SKILLS.md",
    "docs/UNDERSTANDING.md",
    "docs/ARCHITECTURE.md",
    "docs/GLOSSARY.md",
    "docs/README.md",
    "docs/org/README.md",
    "docs/org/01-ic-software-engineer.md",
    "docs/org/02-tech-lead-staff.md",
    "docs/org/03-engineering-manager.md",
    "docs/org/04-director-vp-engineering.md",
    "docs/org/05-appsec-security.md",
    "docs/org/06-sre-platform.md",
    "docs/org/07-ai-ml-platform.md",
    "docs/org/08-product-manager.md",
    "docs/org/09-privacy-legal.md",
    "docs/org/10-compliance-grc.md",
    "docs/org/11-ciso-executive.md",
    "README.md",
    "COMMANDS.md",
    "CLAUDE.md",
]
URL_RE = re.compile(r"https?://[^\s)\]>`'\"|]+")
# placeholder / example hosts used in docs and test plans are never real references
IGNORE = re.compile(r"https?://([\w.-]*\.)?(example\.(com|org|net|invalid)|localhost|127\.0\.0\.1|"
                    r"169\.254\.169\.254|json\.schemastore\.org)(/|$)")


def norm(u):
    return u.rstrip(".,;:").rstrip("/")


def load_registry():
    rows, problems = [], []
    for n, line in enumerate(open(REGISTRY, encoding="utf-8"), 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6 or cells[0] in ("ID", "---") or set(cells[0]) <= {"-"}:
            continue
        rid, title, url, used_by, verified, status = cells
        row = {"id": rid, "title": title, "url": url, "verified": verified, "status": status, "line": n}
        if not URL_RE.fullmatch(url):
            problems.append(f"REFERENCES.md:{n} {rid}: URL missing or malformed")
        if verified == "-":
            row["date"] = None   # registered but never verified: warned below, not a failure
        else:
          try:
            row["date"] = dt.date.fromisoformat(verified)
          except ValueError:
            row["date"] = None
            problems.append(f"REFERENCES.md:{n} {rid}: Verified must be YYYY-MM-DD or -, got {verified!r}")
        rows.append(row)
    for key in ("id", "url"):
        seen = {}
        for r in rows:
            k = norm(r[key])
            if k in seen:
                problems.append(f"REFERENCES.md:{r['line']} duplicate {key} {r[key]} (also line {seen[k]})")
            seen[k] = r["line"]
    return rows, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("docs", nargs="*", help="documents to check (default: the kit's top-level docs)")
    ap.add_argument("--online", action="store_true", help="also request every URL (maintainers/CI only)")
    ap.add_argument("--max-age", type=int, default=180)
    a = ap.parse_args()

    rows, problems = load_registry()
    registered = {norm(r["url"]) for r in rows}
    warnings = []

    for doc in a.docs or DEFAULT_DOCS:
        path = doc if os.path.isabs(doc) else os.path.join(ROOT, doc)
        if not os.path.exists(path):
            continue
        for n, line in enumerate(open(path, encoding="utf-8"), 1):
            for u in URL_RE.findall(line):
                if IGNORE.match(u) or norm(u) in registered:
                    continue
                problems.append(f"{os.path.relpath(path, ROOT)}:{n} link not registered in REFERENCES.md: {norm(u)}")

    today = dt.date.today()
    for r in rows:
        if r["date"] and (today - r["date"]).days > a.max_age:
            warnings.append(f"stale ({(today - r['date']).days} days): {r['id']} {r['url']}")
        if r["verified"] == "-":
            warnings.append(f"never verified: {r['id']} {r['url']}")
        if r["status"].startswith("partial"):
            warnings.append(f"needs human re-check: {r['id']} ({r['status']})")

    if a.online:
        import urllib.request
        for r in rows:
            req = urllib.request.Request(r["url"], method="GET", headers={"User-Agent": "kit-reference-check"})
            try:
                with urllib.request.urlopen(req, timeout=20) as resp:
                    final = resp.geturl()
                    if norm(final) != norm(r["url"]):
                        warnings.append(f"redirect: {r['id']} {r['url']} -> {final} (update the row)")
            except Exception as exc:  # noqa: BLE001 - report every failure kind
                problems.append(f"unreachable: {r['id']} {r['url']} ({exc})")

    print(f"References: {len(rows)} registered")
    for w in warnings:
        print("  WARN  " + w)
    for p in problems:
        print("  FAIL  " + p)
    print("Result: " + ("clean" if not problems else f"{len(problems)} problem(s)"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

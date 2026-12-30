---
name: dependency-hygiene-analysis
description: "FOSSA/deptry/Renovate-style dependency hygiene and license analysis for Python. Matches imports to manifests to find declared-but-unused and imported-but-undeclared deps, dev/runtime group mistakes, conflicting or unbounded specifiers, missing lockfiles, git-URL/local-path deps, and an offline license inventory with compatibility notes (copyleft, AGPL, unknown, RAIL). Read-only, no network, never installs packages; not legal advice. Preloaded by dependency-hygiene-reviewer; use via /quality-gate, /review-panel or /run-agents deps. Distinct from supply-chain-config-audit (CVEs)."
---

# Dependency hygiene & license analysis — the "Dependencies" view

The FOSSA / deptry / Renovate perspective: do the declared dependencies match what the code imports, are
they specified, grouped and locked sanely, and do their licenses fit how the product ships? Findings use
`CQ-DEP-<NNN>`. Read-only, static, **no network** (no PyPI, license or advisory lookups), never
`pip install`, never import a package. `CQ-` findings are **not** added to `findings.json`/SARIF. License
notes are **decision support, not a legal conclusion** — recommend counsel review for Blocker items.

Scope boundary: CVEs, typosquats, dependency confusion, hash pinning and CI supply chain belong to
`supply-chain-config-audit` (security) — cross-reference, don't re-report. Import cost, slow startup and
bloat as a *performance* issue belong to `code-structure-optimization` (`OPT-DEP`). Model artifact safety
(pickle, `trust_remote_code`, unpinned revisions) belongs to `ai-model-supply-chain-audit`; this skill only
notes model/dataset **license terms**.

## Sources of fact (offline only)
- **Manifests**: `pyproject.toml` (`[project]`, optional-dependencies, `[tool.poetry]`, `[dependency-groups]`),
  `requirements*.txt` / `*.in`, `setup.cfg`, `setup.py`, `Pipfile`, `constraints*.txt`.
- **Lockfiles**: `poetry.lock`, `uv.lock`, `Pipfile.lock`, `pdm.lock`, pip-compile output.
- **Imports**: Grep `^\s*(import|from)\s+\w+` with `type: "py"`; exclude local packages, the stdlib and
  `if TYPE_CHECKING:` blocks; note lazy imports inside functions and `importlib.import_module` strings.
- **Import name ≠ distribution name** — map before calling anything unused/undeclared: `yaml`→PyYAML,
  `PIL`→Pillow, `cv2`→opencv-python(-headless), `sklearn`→scikit-learn, `bs4`→beautifulsoup4,
  `dateutil`→python-dateutil, `jwt`→PyJWT, `jose`→python-jose, `dotenv`→python-dotenv,
  `google.*`→google-* dists, `attr`→attrs, `magic`→python-magic, `docx`→python-docx, `fitz`→PyMuPDF.
  Plugins, CLIs, drivers and extras loaded by string (`psycopg2-binary` via a SQLAlchemy URL, `uvicorn`,
  `gunicorn`, pytest plugins) are not "unused" — mark `Needs verification` rather than guess.
- **Licenses**: lockfile license metadata, vendored `LICENSE`/`COPYING`/`NOTICE` files,
  `security-reports/raw/sbom.cdx.json` if present, and `*.dist-info/METADATA` only if a venv sits inside the
  repo. Model/dataset licenses only from model cards, `config.json`, `README.md` front matter or dataset
  cards in the repo. If no offline source states it: **"Unknown — verify"** (`Needs verification`), never guess.
- Never read `.pypirc`, `.netrc`, or `pip.conf`/`uv.toml` holding tokens; mask credentials embedded in
  `--index-url`/`--extra-index-url` or `git+https://` URLs that carry userinfo (a user name and token before `@`).

## Checks (find the declaration or import, then read in context to confirm)
| Issue | What to look for | Severity guide |
|---|---|---|
| Undeclared runtime dependency | imported on a runtime path but declared in no manifest — works only because another package pulls it in transitively | Critical (Major if only in scripts/tests) |
| Declared but unused | runtime dependency with no import, entry point, plugin or string-load anywhere | Major runtime / Minor dev |
| Dev/test in runtime groups (and vice versa) | `pytest`, `black`, `ruff`, `mypy`, `ipython` in `[project.dependencies]`; a runtime import satisfied only by a dev group | Major |
| Conflicting specifiers | same dist in two manifests with incompatible or diverging specifiers (`requirements.txt` vs `pyproject.toml`, `setup.py` vs `setup.cfg`) | Major |
| Unbounded / loose runtime specifiers | bare names, `>=` with no upper bound, `*` on runtime deps of an application | Major app / Minor library |
| No lockfile for an application | deployable service with only ranges and no lock/compiled requirements (libraries should *not* pin tightly — say so) | Major |
| Duplicate-purpose libraries | two HTTP clients (`requests` + `httpx` + `aiohttp`), two YAML/JSON/TOML parsers, several LLM SDK wrappers or env loaders for the same job | Minor–Major |
| Heavy dep for trivial use | `pandas`/`numpy`/`langchain` imported for one helper the stdlib or a small lib covers | Minor (perf angle → `OPT-DEP`) |
| Strong copyleft in proprietary/SaaS | GPL in distributed proprietary code; AGPL in any network-served product (§13 network clause) | Blocker |
| No license at all, shipped | runtime dependency or vendored code with no license anywhere offline | Blocker if confirmed shipped / else Needs verification |
| Weak copyleft vendored | LGPL/MPL code copied or statically bundled (not just imported) without the required notices/source offer | Major |
| Restricted model/dataset terms | CC-BY-NC, research-only, OpenRAIL/RAIL use restrictions, Llama-style acceptable-use terms in a commercial product (cross-ref `ai-model-supply-chain-auditor`) | Critical–Blocker by use |
| Vendored code without LICENSE/NOTICE | `vendor/`, `third_party/`, copied modules with an upstream header but no license file | Major |
| Project license missing or contradicting | no `LICENSE` file, or it disagrees with `license`/classifiers in `pyproject.toml`/`setup.cfg` | Minor–Major |
| Abandoned / pinned-forever signals | exact pins years behind sibling pins, "do not upgrade"/"pinned because" comments, `git+` URLs to forks or branches, local-path / `file:` deps in runtime groups | Minor–Major |
Rate each **Blocker / Critical / Major / Minor**: Blocker = strong copyleft in a distributed or network-served
proprietary product, or an unlicensed dependency shipped in production; Critical = an undeclared runtime
dependency that works only transitively (breaks on any upstream change); Major = unused runtime deps,
conflicting specifiers, no lockfile for an application; Minor = hygiene. Distribution model unknown → state
the assumption and mark license findings `Needs verification`.

## Finding format (CLAUDE.md §6, with a quality severity)
```
### CQ-DEP-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** pyproject.toml:LINE / requirements.txt:LINE / path/to/file.py:LINE (import site) (+ related)
- **Category:** dependency-hygiene | license
- **Evidence:** minimal excerpt (index/git URL credentials masked)
- **Risk:** what breaks, bloats, drifts or exposes the product to license obligations, and when
- **Fix:** the corrected manifest entry / group move / lockfile / replacement / license action
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed (manifests, lockfiles, license sources) / areas not reviewed; application vs library and
   the distribution model assumed.
2. **Dependency map**: declared dist | manifest:line | group (runtime/dev/optional) | import name(s) | used? (Y / N / Needs verification).
3. **License inventory** table: dependency | version | license | source of that fact (lockfile / SBOM /
   vendored LICENSE / METADATA / model card / "Unknown — verify") | compatibility note.
4. **Findings** `CQ-DEP-NNN`, ordered by severity.
5. **Rating input**: the highest `CQ-DEP` severity found and the total remediation minutes (the
   metrics/gate agent adds them to the debt and the gate condition "no Blocker `CQ-DEP`").
6. **Clean checks** — hygiene-sound areas worth noting (e.g. lockfile present, groups separated).
7. **Cross-references** — CVEs/typosquats/hash pinning/CI → `supply-chain-config-auditor`; import cost →
   `code-structure-optimizer` (`OPT-DEP`); model artifact safety → `ai-model-supply-chain-auditor`;
   Blocker license items → legal/counsel review.

## Self-check before returning
Every finding has a manifest or import `file:line`, the risk and a fix; import-name ≠ dist-name cases were
mapped before calling anything unused or undeclared; every license traces to an in-repo source or says
"Unknown — verify"; no network was used and no package was installed or imported; no CVE findings (those are
security); no secret or index credential appears unmasked; no legal conclusion is stated; `CQ-DEP` IDs never
enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

---
name: code-metrics-quality-gate
description: SonarQube-style code metrics, ratings and quality gate for Python - runs a deterministic metrics script (cyclomatic and cognitive complexity per function, duplication density, ncloc, comment density) with no network and without running the code, reports complexity and duplication hotspots, aggregates the independent wave-1 reviewers (reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience) plus the security findings into A-E ratings (Reliability, Maintainability, Security), estimates technical debt and a debt ratio, lists security hotspots to review, and emits a configurable pass/fail quality gate scorecard. Preloaded by the code-metrics-analyzer subagent; use via /quality-gate or /run-agents metrics. It aggregates — it does not re-find bugs (reliability-bug-analysis) or smells (maintainability-smell-analysis).
---

# Code metrics, ratings & quality gate — the SonarQube scorecard

This is the **aggregation/dashboard** layer: measurable metrics (complexity, duplication, size) plus the
A–E ratings, technical-debt estimate and pass/fail **quality gate**. It consumes the other reviewers'
results rather than re-finding issues. Read-only, static. `CQ-` findings are **not** added to
`findings.json`/SARIF.

Ownership: reliability bugs = `reliability-bug-analysis` (`CQ-BUG`); code smells =
`maintainability-smell-analysis` (`CQ-SMELL`); type holes = `type-safety-analysis` (`CQ-TYPE`);
async/concurrency = `concurrency-async-analysis` (`CQ-ASYNC`); test adequacy = `test-adequacy-analysis`
(`CQ-TEST`); dependency hygiene/licensing = `dependency-hygiene-analysis` (`CQ-DEP`); resilience =
`resilience-sre-analysis` (`CQ-RES`); tool/agent hygiene = `tool-agent-hygiene-audit` (`CQ-TOOL`). This skill never re-finds their issues; it owns **complexity/duplication metrics**
(`CQ-CPLX`, `CQ-DUP`), the **ratings**, the **technical-debt estimate** and the **quality gate**, and lists
**security hotspots to review** (`CQ-HOTSPOT`) as cross-references to the security agents.

## Inputs
Scope; the **Rating input** of every wave-1 reviewer that ran via `/quality-gate` (highest severity,
counts by severity, remediation minutes; for `CQ-TEST` also the number of untested critical paths) and the
list of lenses that did **not** run;
`security-reports/findings.json` (to set the Security rating); the previous `security-reports/quality-gate/`
report (for a trend); optional gate-threshold overrides.

## Workflow
1. **Metrics** — run
   `python3 .claude/skills/code-metrics-quality-gate/scripts/code_metrics.py <scope> --json security-reports/quality-gate/metrics.json --top 25 | python3 security/scripts/redact.py`.
   Read the rollup (files, ncloc, functions, duplication %, complexity counts, comment density).
2. **Complexity hotspots (`CQ-CPLX`)** — the top functions with cognitive > 15 or cyclomatic > 10 (also
   length > 60, params > 5, nesting > 4), each with the metric and a concrete refactor (extract method,
   early return, replace nested conditionals with a map). Deep design refactors cross-ref the OOP optimizer.
3. **Duplication (`CQ-DUP`)** — report duplication density and the worst clusters (`file:line` pairs).
4. **Security hotspots (`CQ-HOTSPOT`)** — patterns that *need review* (not confirmed vulns): `subprocess`,
   `eval`/`exec`, `pickle`/`yaml.load`, `requests`/`httpx` without a timeout, `tempfile.mktemp`, weak hashes,
   `verify=False`. Mark each "review" and cross-reference the owning security agent; never rate as a vuln.
   Note: SonarQube is moving many security-hotspot rules into security issues; this kit keeps `CQ-HOTSPOT`
   as "review" items and hands confirmed ones to the security agents — check the SonarQube docs for the
   current rule split if aligning with a SonarQube server.
5. **Ratings (A–E)**:
   - **Reliability** from the highest severity across `CQ-BUG`, `CQ-TYPE`, `CQ-ASYNC`, `CQ-RES` and `CQ-TOOL`
     (whichever ran): A none, B Minor, C Major, D Critical, E Blocker. Name the lens that set the rating.
   - **Maintainability** from the **technical-debt ratio**: A ≤5%, B ≤10%, C ≤20%, D ≤50%, E >50%.
   - **Security** by cross-reference to the security agents when run (A = 0 vulns; else by highest confirmed
     severity). If no security audit was run, mark **N/A** and recommend `/security-audit`.
6. **Technical debt (state it is an estimate)** — sum remediation minutes: trivial smell 10, complexity
   refactor 30, duplicated block 20, reliability bug 20, long function 20, hotspot review 15; for
   `CQ-TYPE`/`CQ-ASYNC`/`CQ-TEST`/`CQ-DEP`/`CQ-RES`/`CQ-TOOL` use each finding's own *Remediation effort* minutes.
   Show debt per lens as well as the total. **Debt ratio**
   = total minutes / (ncloc × 0.5 minutes) × 100 (0.5 min/line is the configurable dev-cost default).
   Report absolute debt (e.g. "~6h 30m") and the ratio.
7. **Quality gate** — PASS only if **all** hold, else FAIL with the breached conditions:
   - Reliability rating A (no Blocker/Critical/Major bug)
   - Maintainability rating A (debt ratio ≤ 5%)
   - Security rating A or N/A (no confirmed High/Critical from the security agents)
   - Duplication density ≤ 3%
   - No function with cognitive complexity > 25
   - Security hotspots 100% triaged (reviewed or handed to a security agent)
   - No Blocker `CQ-TEST` (no untested authz / tenant-isolation / destructive path) — if `tests` ran
   - No Blocker `CQ-DEP` (no strong-copyleft or unlicensed runtime dependency) — if `deps` ran
   A condition whose lens did not run is **Not evaluated**, listed separately, and never counted as passed;
   with `gate=strict`, any Not-evaluated condition makes the gate FAIL.
   Thresholds are configurable (a `gate=strict|default` preset); state which preset was used.

## Output contract
1. **Quality gate**: PASS / FAIL with breached conditions.
2. **Scorecard** table: metric | value | rating/threshold — ncloc, functions, duplication %, comment
   density, Reliability rating, Maintainability rating, Security rating, technical debt, debt ratio.
3. **Complexity hotspots** table (file:line | cognitive | cyclomatic | length | params | nesting).
4. **Metrics findings** `CQ-CPLX-NNN`, `CQ-DUP-NNN`, and `CQ-HOTSPOT-NNN` (review items).
5. **Rolled-up counts** per wave-1 lens (`CQ-BUG`, `CQ-SMELL`, `CQ-TYPE`, `CQ-ASYNC`, `CQ-TEST`,
   `CQ-DEP`, `CQ-RES`, `CQ-TOOL`: ran?, counts by severity, minutes) from the sibling agents (reference their reports; do not
   restate each finding).
6. **Trend** vs the previous report, if one exists.
7. **Cross-references** — confirmed security → `/security-audit`; design → OOP/algorithm optimizers;
   structure → `code-structure-optimization`; correctness/tests → `python-engineering-quality`.

## Self-check before returning
Every metric traces to the script's JSON or a `file:line`; debt is labelled an estimate; security hotspots
are "review" items, never rated as vulnerabilities; the gate lists every breached condition; `CQ-` IDs are
not in `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

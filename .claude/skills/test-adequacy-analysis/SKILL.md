---
name: test-adequacy-analysis
description: "Coverage and mutation-style test-adequacy analysis for Python AI backends. Maps critical paths (authz, tenant filters, money/quota, LLM output validation, tool dispatch, destructive ops) to Tested / Weakly tested / Untested, reasons about mutations of top functions, and flags assertion-weak/over-mocked/never-fail tests, missing negative and security-regression tests, live-LLM flakiness and property-based opportunities. Read-only, static, never runs pytest/coverage/mutmut. Preloaded by test-adequacy-reviewer; use via /quality-gate, /review-panel or /run-agents tests."
---

# Test adequacy — "if I flip this operator, would any test fail?"

The coverage + mutation-testing view of the suite: not "how many lines ran" but **would a regression on a
critical path be caught**. Findings use `CQ-TEST-<NNN>`. Read-only, static: never run `pytest`, `coverage`,
`mutmut`, Hypothesis or any project code — reason about tests by reading them. `CQ-` findings are **not**
added to `findings.json`/SARIF.

Scope boundary: this is the **per-critical-path, per-mutation** pass. General test strategy (layout,
`conftest.py` fixture scope, CI `--cov-fail-under` config, false-green patterns in general) belongs to
`python-engineering-quality` (TEST area) — cross-reference, don't re-report; here a false-green pattern is
reported only when it leaves a *critical path* unprotected. Vulnerabilities belong to the security agents and
`finding-verifier`; this skill only checks that a regression test would catch their reintroduction. Runtime
bug patterns belong to `reliability-bug-analysis`.

## Method
1. **Inventory critical paths** from `00-recon.md` if present, else Grep: route decorators / routers,
   auth dependencies and permission checks, tenant/owner filters in queries, money/credit/quota/rate-limit
   arithmetic, LLM output parsing (`json.loads`, `model_validate`, regex over completions), tool-call
   dispatch tables, delete/drop/overwrite/send operations.
2. **Find their tests** — search every plausible location (`tests/`, `test_*.py`, `*_test.py`, integration
   and contract suites) by symbol, route path and fixture name before calling a path untested. A cited test
   line must literally contain the named symbol or route.
3. **Mutate on paper** the top 5–10 critical functions and check each mutant against the assertions that
   reach it.

## Checks (Grep for the pattern, then read the test and the code under test to confirm)
| Issue | What to look for | Severity guide |
|---|---|---|
| Critical path untested | a path from the inventory with no test reaching it (Untested in the map) | Blocker if authz / tenant isolation / destructive; else Critical |
| Mutation survives | `<`→`<=`, `and`→`or`, `not` removed, authz call deleted, `return True`↔`False`, quota decrement dropped — and no existing assertion would fail | Critical on a critical path; Major elsewhere |
| Assertion-weak test | only `assert resp.status_code == 200`, `assert x`, `assert mock.called`, "does not raise" — no assertion on body, side effect or state | Critical if it is the only test of a critical path; else Major |
| Over-mocking | the unit under test is patched, or the security control itself (auth dependency, tenant filter, guard, validator) is overridden/mocked so the test never exercises it | Critical if it hides a security control; else Major |
| Test can never fail | `try/except` around asserts, `if` guarding the only assert, `skip`/`xfail` without reason or `strict=True`, asserting a mock's own return value | Critical on a critical path; else Minor |
| Negative path absent | an entry point with no test for 401/403/404/422/429, invalid or truncated LLM JSON, tool error, upstream timeout | Major |
| Security-control regression test absent | no test that a denied user gets 403, tenant A cannot read tenant B, the prompt-injection guard blocks, the SSRF allowlist rejects internal hosts, output is encoded; or a confirmed Critical/High SEC finding with no regression test | Blocker (authz/tenant) / Critical (other controls) |
| LLM feature without an eval set | an LLM/agent feature (prompt, RAG, tool-calling, output parser) with no capability or regression eval: no fixed input set with graders (schema/code checks first, model-graded rubric second), no pass-rate threshold (e.g. pass@k / pass^k over repeated runs), no eval run on prompt or model changes | Major (user-facing or tool-calling feature) / Minor |
| LLM tests unsafe or brittle | tests calling a live provider in CI (no fake client, no `integration` marker), asserting exact stochastic text instead of schema/structure | Major (live in CI) / Minor (exact text) |
| Property-based opportunity | parsers, validators, serializers, money/quota arithmetic, round-trips tested only by 1–2 examples | Minor (Major for money/quota) |
| Flaky signal | `time.sleep`, wall clock / `datetime.now()` without a frozen clock, unseeded randomness, dependence on test order or shared module/DB state | Minor (Major if on a critical path) |
| Secret in fixture | a fixture, cassette or snapshot holding a secret-like value | Report masked; cross-ref `secrets-credential-auditor` (do not rate as a CQ finding) |
Rate each **Blocker / Critical / Major / Minor**: Blocker = an authz / tenant-isolation / destructive path
with no test at all; Critical = a critical path whose tests would survive an obvious mutation; Major = missing
negative-path tests on an entry point; Minor = test hygiene. Test location uncertain → `Needs verification`.

## Finding format (CLAUDE.md §6, with a test-adequacy severity)
```
### CQ-TEST-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/code.py:LINE (code under test) + tests/test_x.py:LINE (or "no test found: searched <how>")
- **Category:** test-adequacy (untested-path | surviving-mutant | weak-assertion | over-mock | never-fails | negative-path | security-regression | llm-test | property | flaky)
- **Evidence:** minimal excerpt of the code and the (weak or missing) test, secrets masked
- **Failure mode:** the regression that would ship undetected (e.g. "change `>=` to `>` at quota.py:42 — all tests still pass")
- **Fix:** the concrete test to add, as a short pytest sketch
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed (code and tests) / areas not reviewed (and "surveyed but not deeply inspected").
2. **Critical-path → test map** table: path | file:line | test(s) file:line | Tested / Weakly tested /
   Untested | note.
3. **Mutation table** for the top critical functions: function | mutation | caught by (test:line) or
   **SURVIVES**.
4. **SEC regression coverage** — when `security-reports/findings.json` exists, each confirmed Critical/High
   `SEC-` finding | regression test present? (test:line or none). Otherwise state "no security audit input".
5. **Findings** `CQ-TEST-NNN`, ordered by severity.
6. **Static test-adequacy estimate** — critical paths with a meaningful test / total critical paths (%),
   labelled an **estimate from static reading, not line coverage**.
7. **Rating input**: count of Untested critical paths, highest `CQ-TEST` severity (the gate adds the condition
   "no Blocker `CQ-TEST`"), and total remediation minutes for the debt roll-up.
8. **Clean checks** — well-tested paths and good patterns worth keeping.
9. **Cross-references** — general test strategy / CI coverage gate → `python-engineering-quality`; runtime
   bugs → `reliability-bug-analysis`; vulnerabilities → security agents; fixture secrets →
   `secrets-credential-auditor`.

## Self-check before returning
Every "Untested" claim states what was searched; every finding names the undetected regression and gives a
pytest sketch with no real secrets or live endpoints; the adequacy figure is labelled an estimate; nothing
was executed; `CQ-TEST` IDs never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

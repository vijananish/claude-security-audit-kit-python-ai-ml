---
name: python-engineering-quality
description: Engineering-quality review of a Python backend - lint and typing setup, Pythonic correctness pitfalls (mutable defaults, bare except, truthiness on numbers, is vs ==), fail-loud error handling and determinism, test strategy (false-green tests, fixtures, property-based testing, network-isolated tests, coverage gates), public API design and deprecation, layered configuration that fails loudly, guards on destructive operations, rendering untrusted content safely, LLM-backed feature engineering (structured outputs, context budgets, stochastic evaluation, live-model tests kept out of CI), and MCP server engineering (tool contracts, event-loop safety, subprocess argv). Use when asked to review code quality, robustness, test quality, API design, "is this production-ready", or LLM/MCP feature engineering - even if they do not say "quality review". Not for vulnerability hunting (python-ai-backend-security) or performance/cost (code-structure-optimization).
---

# Python Engineering Quality Review

Topics adapted from the MIT-licensed skill collection github.com/wdm0006/python-skills (code-quality,
testing-strategy, api-design, app-config, destructive-operations, rendering-untrusted-content,
llm-features, mcp-servers, lazy-dependencies), rewritten as a read-only review method for this kit.

## The stance
A senior staff engineer deciding whether this code is safe to build on: does it **fail loudly**, is it
**deterministic**, do the **tests actually catch regressions**, are **interfaces stable**, and are
LLM and MCP features engineered as unreliable dependencies rather than trusted functions?

## Prerequisites
- Read `CLAUDE.md` (hard rules). Never read secret files; never print secret values. Read-only.
- Optional: `security-reports/00-recon.md`, the newest `security-reports/optimization/` report (do not
  duplicate its findings), and the previous report in `security-reports/quality-gate/`.
- **Do not execute repository code.** Running `pytest`, importing modules, or running `mypy` (its config
  can load plugins) executes or loads untrusted code: only with explicit human approval. `ruff check`
  (static, no fixes) may be run if installed, piped through `python3 security/scripts/redact.py`.
- Load references on demand:

| Need | Reference |
|---|---|
| Lint/type setup, correctness pitfalls, fail-loud, determinism, test strategy | `references/code-quality-testing.md` |
| Public API design, config layering, destructive-operation guards, untrusted rendering, heavy imports | `references/api-config-ops.md` |
| LLM-backed features and MCP servers as engineered components | `references/llm-mcp-engineering.md` |

## Workflow
1. **Plan first** - scope, areas, reuse, output path; run as the `quality` lens of `/quality-gate` (or `/run-agents quality`, which shows its plan first).
2. **Baseline the tooling** - `pyproject.toml`/`setup.cfg`/`ruff.toml`/`mypy.ini`, pre-commit, CI steps:
   which gates exist and whether CI enforces them (`ruff check`, `ruff format --check`, `mypy`, coverage
   threshold). A gate that runs locally but not in CI is a finding.
3. **Walk the areas** in the references: LINT, TYPE, ERR (error handling and fail-loud), DET (determinism),
   TEST, API, CONFIG, DESTRUCT, RENDER, LLM, MCP, IMPORT (heavy imports on cold paths).
4. **Triage** every candidate: (1) is it on a path that runs in production or in every change? (2) is the
   defect real in this code, not hypothetical? (3) does an existing mechanism already cover it?
   (4) what does the fix cost and risk? Unknown (1) or (2) -> `Needs verification`, Impact at most Medium.
5. **Report** with the finding format below and the section list in the agent's Output.

## Finding format
```
### QA-<AREA>-<NNN>: <short title>
- **Impact:** High | Medium | Low   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related)
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** what goes wrong, for whom, and how it would be noticed (or why it would not be)
- **Suggested change:** concrete code, config or test
- **How to verify:** the test, lint rule or check that proves it
```
Impact: **High** = silent wrong results, data loss, or a regression the tests cannot catch on a main path;
**Medium** = loud failure or confusing behaviour on a real path, or a missing gate; **Low** = consistency.

## Rules specific to this skill
- `QA-` findings are **not** added to `findings.json` or SARIF. Security issues go to "Security
  cross-references" (area code and location only); performance and cost go to `/code-optimize`.
- Never propose weakening a guardrail (redaction, auth, validation, tenant filters) for convenience.
- Write only under `security-reports/quality-gate/`. Source changes happen only if the human asks for a
  specific finding and approves a plan.

## Verification
- Every finding has `file:line`, a failure mode and a way to verify the fix.
- The tooling baseline table (gate, configured, enforced in CI) is present.
- Coverage table marks each area Reviewed / N/A / Not reviewed (with reason).
- `python3 security/scripts/redact.py --check <report>` exits 0.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

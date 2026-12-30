---
description: SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience, tool/agent hygiene and engineering practice (lint/type/CI gates, fail-loud errors, determinism, API and config design, destructive-operation guards, LLM/MCP engineering) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate. Read-only, no network, never runs the code
argument-hint: "[scope path] [gate=strict|default] [lenses=core|all|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /quality-gate

- **Purpose:** SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience, tool/agent hygiene and engineering practice (lint/type/CI gates, fail-loud errors, determinism, API and config design, destructive-operation guards, LLM/MCP engineering) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate
- **Arguments:** `[scope path] [gate=strict|default] [lenses=core|all|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `reliability-bug-analyzer`, `maintainability-smell-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `dependency-hygiene-reviewer`, `resilience-sre-reviewer`, `tool-agent-hygiene-reviewer`, `python-quality-reviewer`, `code-metrics-analyzer`
- **Writes:** `quality-gate/<date-time>-<topic>.md`, `metrics.json`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Scope: `$ARGUMENTS` (empty = whole repo). Follow CLAUDE.md §3. Read-only except the report under
`security-reports/quality-gate/`. This command orchestrates **independent reviewers** (each a separate
agent with its own lens, none sees another's output) and then **one aggregator**. The dimensions are
never merged into a single reviewer.

Do not modify source code in this command.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: gate the new code only (SonarQube "new code" style): metrics and ratings cover the changed files, and the report shows each file's metrics at `<ref>` when it existed, so the gate says whether the change made it better or worse.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

### Lenses
| Alias | Agent | IDs | Rating it feeds | Lens set |
|---|---|---|---|---|
| `bugs` | reliability-bug-analyzer | `CQ-BUG` | Reliability | core |
| `smells` | maintainability-smell-analyzer | `CQ-SMELL` | Maintainability (debt) | core |
| `types` | type-safety-reviewer | `CQ-TYPE` | Reliability + debt | all |
| `async` | concurrency-async-reviewer | `CQ-ASYNC` | Reliability + debt | all |
| `tests` | test-adequacy-reviewer | `CQ-TEST` | Test-adequacy condition + debt | all |
| `deps` | dependency-hygiene-reviewer | `CQ-DEP` | Dependency/licence condition + debt | all |
| `resilience` | resilience-sre-reviewer | `CQ-RES` | Reliability + debt | all |
| `tools` | tool-agent-hygiene-reviewer | `CQ-TOOL` | Reliability (broken registrations) + debt | all (when LLM tools, agents, MCP servers or `.claude/` AI tooling exist) |
| `quality` | python-quality-reviewer | `QA-` | Maintainability (engineering practice) + debt | all (static only: never runs tests, mypy or imports here) |
| `metrics` | code-metrics-analyzer | `CQ-CPLX`/`CQ-DUP`/`CQ-HOTSPOT` | aggregates all of the above | always |

`lenses=all` is the default. `lenses=core` runs only bugs + smells + metrics (the original three-reviewer
gate, fastest). `lenses=<alias,...>` runs the named ones plus metrics. Skip `async` with a note if recon
or a Grep finds no `async def`, threads, executors or worker framework; skip `deps` with a note only if
there is no dependency manifest **and** no third-party import (a missing manifest with third-party imports
is itself a `CQ-DEP` finding, so `deps` runs).

### Steps
1. `mkdir -p security-reports/quality-gate`. Note the previous report there (for a trend) and
   `security-reports/findings.json` if present (sets the Security rating; if absent, Security rating is N/A
   and you recommend `/security-audit`). Pass `security-reports/00-recon.md` to every agent if it exists.
2. **Wave 1 - independent reviewers, in parallel.** Launch every selected lens except `metrics` at once.
   Give each only the scope, recon and its own inputs - never another reviewer's output (independence is the
   point; cross-lens reconciliation happens in `/review-panel`). `test-adequacy-reviewer` additionally gets
   `findings.json` (to check regression tests exist for confirmed SEC findings). Save each output verbatim:
   `bugs.md`, `smells.md`, `types.md`, `async.md`, `tests.md`, `deps.md`, `resilience.md`, `tools.md` (+ `tool-inventory.json`), `quality.md` under
   `security-reports/quality-gate/`. Record a lens that failed or was skipped, with the reason.
3. **Wave 2 - aggregator.** Invoke **code-metrics-analyzer** with the scope, every wave-1 agent's
   **Rating input** (highest severity, counts, remediation minutes; for `tests` also untested critical
   paths), `findings.json` (if present), the previous report path, the gate preset, and the list of lenses
   that did not run. It runs
   `python3 .claude/skills/code-metrics-quality-gate/scripts/code_metrics.py <scope> --json security-reports/quality-gate/metrics.json`,
   computes complexity/duplication (`CQ-CPLX`/`CQ-DUP`), lists security hotspots (`CQ-HOTSPOT`), derives the
   A–E ratings and technical debt, and emits the quality gate. Gate conditions owned by a lens that did not
   run are reported as **Not evaluated** (never as passed).
4. Write `security-reports/quality-gate/<YYYY-MM-DD-HHMM>-<topic>.md`: the quality gate (PASS/FAIL +
   breached conditions + not-evaluated conditions), the scorecard, a **per-lens table** (lens | ran? |
   findings by severity | minutes | file), complexity hotspots, the `CQ-CPLX`/`CQ-DUP`/`CQ-HOTSPOT` findings,
   a trend vs the previous report, and cross-references. Do not restate every wave-1 finding; link the files.
5. Self-check: `python3 security/scripts/redact.py --check` on every file written.
6. In chat: the quality gate result, the ratings, duplication % and technical debt, findings per lens, the
   top 5 issues across lenses, and the lenses that were skipped. Note `CQ-` findings are separate from
   security findings and ratings are static estimates requiring human validation. Suggest `/review-panel`
   when two lenses touch the same file:line (a possible conflict or a high-consensus issue).

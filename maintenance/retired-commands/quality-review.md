---
description: Engineering-quality review (lint/type/CI gates, fail-loud errors, determinism, test strategy, API and config design, destructive-operation guards, untrusted rendering, LLM-feature and MCP-server engineering). Plan-first, read-only, never executes repository code without approval
argument-hint: "[scope path or focus, e.g. 'tests' or 'LLM' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

Request: `$ARGUMENTS` (empty = whole repository, all areas). Use the `python-engineering-quality` skill.
Follow CLAUDE.md §3. Read-only except for the report under `security-reports/quality/`.

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: the plan shows the changed-file count instead of the whole scope.

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). The chat reply is a summary; the report file is complete.

## Step 1 - Plan, then confirm
Present:
```
Quality Review Plan
Scope:   {paths}
Areas:   {LINT TYPE ERR DET TEST API CONFIG DESTRUCT RENDER IMPORT LLM MCP}
Reuses:  {00-recon.md? newest optimization report? previous quality report?}
Tools:   ruff check --no-fix (static) if installed; pytest/mypy/imports NOT run unless you approve
Output:  security-reports/quality/{date-time}-{topic}.md
```
Ask with the interactive question tool: "Proceed with this plan?" - "Yes, start review" |
"Yes, and allow running the test suite / mypy" | "Modify scope" | "Cancel".
Running tests or mypy executes or loads repository code: only offer it for repositories the human trusts.
Headless: write the plan into the report and continue without executing repository code.

## Step 2 - Setup
`mkdir -p security-reports/quality`. Ensure recon exists (invoke **recon-mapper** if not). Note the
newest `security-reports/optimization/` and `security-reports/quality/` reports.

## Step 3 - Analysis
Invoke **python-quality-reviewer** with scope, areas, the recon path, the other report paths, and
whether the human approved executing tests/mypy. Split large repositories per service as in `/code-optimize`.

## Step 4 - Spot-check
Re-open every High-impact finding's `file:line` yourself (redacted view if Read is blocked). Drop or
downgrade findings that do not hold up.

## Step 5 - Report and self-check
Write `security-reports/quality/<YYYY-MM-DD-HHMM>-<topic-slug>.md` with the agent's sections. Run
`python3 security/scripts/redact.py --check <report>`. `QA-` findings never go into `findings.json`/SARIF.
In chat: verdict, tooling baseline summary, top 5 findings (one line each with ID), untested critical paths.

Do not modify source code in this command.

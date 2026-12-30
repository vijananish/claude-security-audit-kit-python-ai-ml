---
description: Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit
argument-hint: "[optional path to an older findings.json]"
---

# /security-regression

- **Purpose:** Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit
- **Arguments:** `[optional path to an older findings.json]`
- **Agents:** `finding-verifier`
- **Writes:** `REGRESSION_REPORT.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** No: it compares the current code with an earlier findings file, not with a branch.

## Inputs and rules

Baseline: `$ARGUMENTS` (empty = newest file in `security-reports/history/`, else current
`security-reports/findings.json`).

## Diff mode

Not available: it compares the current code with an earlier findings file, not with a branch.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Copy the baseline to `security-reports/history/findings-<date>-baseline.json` if it is not already there.
2. For every finding with status `open` or `accepted` in the baseline: re-open the cited locations
   (use the redacted view if Read is blocked) and decide **still present**, **fixed**, or **moved**
   (update its location). Use **finding-verifier** for any you are unsure about.
3. Run `bash security/scripts/run_scanners.sh` and review only *new* scanner hits (compare with the
   baseline's locations) plus files changed since the baseline commit:
   `git diff --name-only <baseline-commit>...HEAD`. Review those changed files with the
   `python-ai-backend-security` skill for new issues.
4. Write the updated `security-reports/findings.json` (same IDs/fingerprints for persisting findings,
   next free IDs for new ones), regenerate SARIF with `python3 security/scripts/findings_to_sarif.py`,
   and run `python3 security/scripts/compare_findings.py <baseline> security-reports/findings.json`.
5. Write `security-reports/REGRESSION_REPORT.md`: comparison table, new findings in full format,
   fixed findings with the evidence they are fixed, updated scorecard. Self-check with
   `python3 security/scripts/redact.py --check`.

---
description: Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, prompts, MCP env, outbound, storage, rotation, telemetry)
argument-hint: "[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /secrets-scan

- **Purpose:** Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, prompts, MCP env, outbound, storage, rotation, telemetry)
- **Arguments:** `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `secrets-credential-auditor`, `finding-verifier`
- **Writes:** `SECRETS_REPORT.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Scope: `$ARGUMENTS` (empty = whole repo). Follow CLAUDE.md §2–§3 strictly.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: also check the commits in range for secrets added and later removed: `git log -p <ref>..HEAD | python3 security/scripts/redact.py` (a secret that was ever committed is compromised).

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. `mkdir -p security-reports/findings` and run `bash security/scripts/run_scanners.sh`.
2. Invoke the **secrets-credential-auditor** subagent with the scope and the paths of the raw
   scanner outputs. Save to `security-reports/findings/cred.md`.
3. Invoke **finding-verifier** on its findings; apply verdicts.
4. Write `security-reports/SECRETS_REPORT.md` containing: scorecard INV-01..INV-10,
   credential inventory (names only), verified findings, and a rotation list
   (credential NAME → why it must be rotated → where it is used).
5. Run `python3 security/scripts/redact.py --check security-reports/SECRETS_REPORT.md`; fix hits.
6. Summarise in chat: scorecard + rotation list. Never show a secret value.

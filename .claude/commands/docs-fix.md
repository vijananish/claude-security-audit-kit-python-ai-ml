---
description: Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, docstrings without code changes). Shows a plan and waits for approval before writing
argument-hint: "<DOC-ID list | quick-wins | P0 | P1 | all>"
---

# /docs-fix

- **Purpose:** Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, docstrings without code changes)
- **Arguments:** `<DOC-ID list | quick-wins | P0 | P1 | all>`
- **Agents:** `documentation-writer`
- **Writes:** Doc changes, `docs/DOCS_FIX_LOG.md`
- **Changes code:** Yes, only after you approve the plan
- **Asks first:** Yes: shows a plan and waits for your approval
- **Diff mode:** No: the input is a list of approved documentation IDs, not a file scope.

## Inputs and rules

Selection: `$ARGUMENTS`. Use the `documentation-review` skill. Follow CLAUDE.md §3.

## Diff mode

Not available: the input is a list of approved documentation IDs, not a file scope.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Find the newest report in `security-reports/docs/`. If there is none, stop and suggest `/docs-review`.
2. Resolve the selection to finding IDs (`quick-wins` = the report's Quick wins list; `P0`/`P1` = all
   findings of that priority; `all` = every finding not marked Needs verification). List any ID not found.
3. Present a **documentation plan**: per finding - target file and section, create or update, outline of
   the content, source files that will get docstrings, and the open questions that block it. Ask the human
   to answer open questions now or accept `TODO(owner)` markers. **Wait for explicit approval.**
4. After approval, invoke the **documentation-writer** subagent with the approved findings (full text),
   the plan rows, the human's answers and the report path.
5. Check its result yourself:
   - Fingerprint verification shows no `CHANGED` file (code behaviour untouched).
   - `python3 security/scripts/redact.py --check` passes for every written file.
   - Spot-read each created or changed doc section against two of its cited `file:line` facts.
   If any check fails, fix or revert that part before continuing.
6. Append to `security-reports/docs/DOCS_FIX_LOG.md`: date, finding IDs, files changed, TODOs left,
   open questions outstanding.
7. In chat: the change summary table, TODOs left for owners, and findings skipped with the reason.
   Suggest re-running `/docs-review` to confirm the readiness scorecard improved.

Never change code behaviour, kit files, or guardrails in this command.

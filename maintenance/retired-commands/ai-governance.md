---
description: AI risk and governance review - use-case inventory, ownership, human oversight, change-control, decision logging and NIST AI RMF GOVERN/MAP engineering signals (AIGOV items). Decision support, not legal advice
argument-hint: "[scope path - empty = whole repo] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

Scope: `$ARGUMENTS`. Use the `ai-risk-governance-audit` skill. Follow CLAUDE.md §3.

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: report only AI use cases the diff adds or changes (new model calls, more autonomy, removed human approval).

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). The chat reply is a summary; the report file is complete.

1. If `security-reports/00-recon.md` is missing or older than the latest commit, invoke **recon-mapper**
   first and save it. If the repo uses AI and `security-reports/ai-bom.md` is missing, invoke
   **ai-bom-inventory-builder** first and save `ai-bom.md` + `ai-bom.cdx.json` (inventory feeds risk signals).
2. `mkdir -p security-reports/findings`. Invoke **ai-risk-governance-auditor** with scope, recon, and any
   existing `ai-bom.md`, `findings/ai-safety.md`, `THREAT_MODEL.md`, and privacy/llm/agentic finding IDs
   to cite rather than duplicate.
3. Write `security-reports/findings/ai-governance.md`. `AIGOV-*` items are **not** added to
   `findings.json` or SARIF. Only genuine `SEC-*` items (if any) follow the normal findings path and
   should be verified with **finding-verifier** before merging.
4. Self-check with `python3 security/scripts/redact.py --check`.
5. In chat: use-case count, top risk signals (`RS-*`), top `AIGOV` items (one line each), and the
   compliance hand-off summary. State plainly this is engineering decision support, not an EU AI Act
   or ISO 42001 determination.

Do not modify source code in this command.

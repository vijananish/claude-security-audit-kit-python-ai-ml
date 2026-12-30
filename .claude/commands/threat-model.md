---
description: Produce or update an architecture threat model (trust boundaries, data flows, STRIDE + LLM/agentic threats, controls verified in code; incremental comparison when a previous model exists)
argument-hint: "[optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /threat-model

- **Purpose:** Produce or update an architecture threat model (trust boundaries, data flows, STRIDE + LLM/agentic threats, controls verified in code; incremental comparison when a previous model exists)
- **Arguments:** `[optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `recon-mapper`, `threat-modeler`
- **Writes:** `THREAT_MODEL.md` (+ `history/`)
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Scope: `$ARGUMENTS`. Follow CLAUDE.md §3.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: do not rewrite `THREAT_MODEL.md`; write `THREAT_MODEL_DELTA.md` in the diff folder with the trust boundaries, data flows, entry points and threats the diff adds or changes.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Ensure recon: invoke **recon-mapper** and save `security-reports/00-recon.md` if it is missing or older
   than the latest commit.
2. If `security-reports/THREAT_MODEL.md` exists and `--fresh` was not given, copy it to
   `security-reports/history/THREAT_MODEL-<date>.md` and run in **incremental mode**.
3. Invoke **threat-modeler** with the scope, the recon path, the previous model path (if any) and
   `security-reports/findings.json` (if any).
4. Write `security-reports/THREAT_MODEL.md` from its output.
5. Self-check with `python3 security/scripts/redact.py --check security-reports/THREAT_MODEL.md`.
6. In chat: the top 5 risks, counts of Unmitigated / Partially mitigated threats, and (incremental mode)
   what is new or resolved since the previous model.

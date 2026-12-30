---
description: Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings
argument-hint: "<FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003"
---

# /variant-hunt

- **Purpose:** Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings
- **Arguments:** `<FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003`
- **Agents:** `variant-analyst`, `finding-verifier`
- **Writes:** `findings/variants-<ID>.md`, `findings.json` updated
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** No: siblings of a finding can be anywhere in the repository, so the hunt always covers the whole repo.

## Inputs and rules

Findings: `$ARGUMENTS`. Use the `python-ai-backend-security` skill. Follow CLAUDE.md §3.

Do not modify source code in this command.

## Diff mode

Not available: siblings of a finding can be anywhere in the repository, so the hunt always covers the whole repo.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Locate each finding in `security-reports/findings.json` (or the report / `security-reports/findings/*.md`).
   If not found, stop and ask. Only `Confirmed` or `Likely` findings are hunted; for others, say why not.
2. Invoke **variant-analyst** with the full finding text(s), scope = whole repo, and the list of existing
   finding IDs and locations.
3. Invoke **finding-verifier** on the new variant findings; apply verdicts.
4. Save the analyst output to `security-reports/findings/variants-<ID>.md`. If `findings.json` exists,
   append confirmed variants (next free IDs, `fingerprint` per the security-audit rule, a note
   `Variant of: <ID>`), then run `python3 security/scripts/findings_to_sarif.py`.
5. Self-check with `python3 security/scripts/redact.py --check` on every file written.
6. In chat: patterns run with hit counts, confirmed variants (one line each), safe look-alikes, and the
   systemic fix. Suggest `/fix` with all related IDs so they are fixed together.

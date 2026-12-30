---
description: Policy vs code control-evidence review - inventory policy artefacts, map claims to enforcement and detective evidence, flag drift (CTRL items), build an auditor evidence pack. Decision support, not a certification
argument-hint: "[scope path - empty = whole repo] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

Scope: `$ARGUMENTS`. Use the `policy-control-evidence-audit` skill. Follow CLAUDE.md §3.

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: report only claims whose enforcing code or policy text changed in the diff.

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). The chat reply is a summary; the report file is complete.

1. Prefer an existing `security-reports/00-recon.md`; if missing, a lightweight path inventory inside
   the agent is enough (full recon optional). Pass any existing `findings.json`, `docs/` report,
   `findings/privacy.md`, `findings/ai-governance.md` and `ai-bom.md` so claims can be cross-checked.
2. `mkdir -p security-reports/governance security-reports/findings`. Invoke
   **policy-control-evidence-auditor** with scope and those inputs.
3. Write `security-reports/governance/control-evidence.md`. `CTRL-*` items are **not** added to
   `findings.json` or SARIF. If drift reveals an unverified exploitable gap with no `SEC-*` yet, note it
   for `/security-audit` / the owning specialist rather than minting security IDs here.
4. Self-check with `python3 security/scripts/redact.py --check`.
5. In chat: artefact count, Evidence / Partial / Claim-only / Gap counts, top `CTRL` items (one line
   each), and that this is audit-readiness decision support, not a SOC 2 / ISO attestation.

Do not modify source code or policies in this command (doc edits go through `/docs-fix` after approval).

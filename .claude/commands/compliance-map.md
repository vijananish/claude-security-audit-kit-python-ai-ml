---
description: Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS; NIST AI RMF, ISO 42001, EU AI Act for AI systems) - gap tables, risk register, audit-evidence pointers. Decision support, not legal advice
argument-hint: "[frameworks, e.g. 'nist-csf iso27001 nist-ai-rmf' - empty = NIST CSF 2.0 + OWASP ASVS, plus NIST AI RMF and ISO 42001 if LLMs/ML are used]"
---

# /compliance-map

- **Purpose:** Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS; NIST AI RMF, ISO 42001, EU AI Act for AI systems) - gap tables, risk register, audit-evidence pointers
- **Arguments:** `[frameworks, e.g. 'nist-csf iso27001 nist-ai-rmf' - empty = NIST CSF 2.0 + OWASP ASVS, plus NIST AI RMF and ISO 42001 if LLMs/ML are used]`
- **Agents:** `compliance-mapper`, `ai-bom-inventory-builder`, `ai-risk-governance-auditor`, `policy-control-evidence-auditor`
- **Writes:** `compliance/<date>-<frameworks>.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** No: it maps already-verified findings to frameworks; run the audit in diff mode first if needed.

## Inputs and rules

Frameworks: `$ARGUMENTS`. Use the `compliance-mapping` skill. Follow CLAUDE.md §3.

Do not modify source code or findings in this command.

## Diff mode

Not available: it maps already-verified findings to frameworks; run the audit in diff mode first if needed.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Require a verified audit: `security-reports/findings.json` (preferred) or `SECURITY_AUDIT_REPORT.md`.
   If neither exists, stop and suggest `/security-audit` first.
2. Resolve frameworks. Include the EU AI Act only if I name it (whether it applies is a legal question).
3. `mkdir -p security-reports/compliance`. Invoke **compliance-mapper** with the findings file, the
   scorecard, the LLM coverage table (if any), optional `security-reports/quality-gate/` and `security-reports/docs/`
   report paths, and the frameworks. When AI frameworks are in scope (NIST AI RMF, ISO 42001, EU AI Act), also
   pass `security-reports/ai-bom.md` + `ai-bom.cdx.json` and their `AIBOM-GAP` items (AI system inventory,
   record-keeping, transparency evidence); if they are missing and the repo uses AI, invoke
   **ai-bom-inventory-builder** first and save its output there. For privacy frameworks (GDPR, DPDP, CCPA, HIPAA engineering
   controls) pass `security-reports/findings/privacy.md` (personal-data inventory, erasure propagation table); for NIST AI RMF
   MEASURE/MANAGE and EU AI Act Art. 50 signals pass `security-reports/findings/ai-safety.md`. For AI RMF
   GOVERN/MAP and oversight signals pass `security-reports/findings/ai-governance.md` (invoke
   **ai-risk-governance-auditor** first if missing and the repo uses AI). For audit evidence pointers and
   claim-vs-code drift pass `security-reports/governance/control-evidence.md` (invoke
   **policy-control-evidence-auditor** first if missing and evidence-pack quality matters for the request).
4. Write `security-reports/compliance/<YYYY-MM-DD>-<frameworks-slug>.md`. Self-check with
   `python3 security/scripts/redact.py --check`.
5. In chat: the executive summary, the number of Gap / Partial / Evidence rows per framework, the top 5
   risks from the register, and the not-assessable list. State plainly that this is engineering decision
   support, not a compliance attestation or legal advice.

---
name: compliance-mapping
description: Maps verified security findings, the credential-containment scorecard, AI coverage tables and governance hand-offs (AI-BOM/AIBOM-GAP, privacy, AISAFE, AIGOV, CTRL control-evidence pack) to control frameworks for engineering leadership - NIST CSF 2.0, ISO/IEC 27001:2022 Annex A, SOC 2 TSC, CIS Controls v8, OWASP ASVS 5.0, and for AI systems NIST AI RMF 1.0 (+ GenAI profile), ISO/IEC 42001 and EU AI Act engineering obligations - producing a gap table, a risk register and audit-evidence pointers. Engineering decision support, never a legal or certification opinion. Preloaded by the compliance-mapper subagent; use via /compliance-map.
---

# Compliance mapping (decision support, not legal advice)

Topics adapted from skill 19-grc-compliance in github.com/Masriyan/Claude-Code-CyberSecurity-Skill (MIT,
author Masriyan), extended with AI frameworks. Input is the kit's **verified** output only; this skill
creates no new findings.

## Inputs
`security-reports/findings.json` (or `SECURITY_AUDIT_REPORT.md`), the INV scorecard, the LLM coverage
table, optional `security-reports/quality-gate/` and `docs/` reports, and the framework(s) requested.
When AI or privacy frameworks are in scope, also consume the hand-offs listed in
`references/framework-inputs.md` (`ai-bom.md`, `findings/privacy.md`, `findings/ai-safety.md`,
`findings/ai-governance.md` + `AIGOV-*`, `governance/control-evidence.md` + `CTRL-*`).

## Workflow
1. **Select frameworks** - only those requested (default: NIST CSF 2.0 + OWASP ASVS 5.0; add NIST AI RMF
   and ISO/IEC 42001 when the system uses LLMs or ML; EU AI Act only when the human says it applies).
2. **Map each finding** to the controls it evidences as failing, by control ID and name. Examples:
   access-control findings -> CSF PR.AA, ISO 27001 A.5.15/A.8.3, SOC 2 CC6.1, ASVS V8;
   secrets in source -> CSF PR.DS, ISO A.8.24/A.5.17, CIS 3/16; logging gaps -> CSF DE.CM, ISO A.8.15/A.8.16,
   SOC 2 CC7.2; supply chain -> CSF GV.SC, ISO A.5.21, SSDF PW.4; LLM findings -> NIST AI RMF MEASURE/MANAGE,
   ISO 42001 Annex A (AI system impact, data, operation), OWASP LLM IDs;
   `AIGOV-*` -> AI RMF GOVERN/MAP and oversight; `CTRL-*` -> evidence-pointer / drift rows;
   `AISAFE-*` -> MEASURE trustworthiness and transparency; `AIBOM-GAP-*` -> inventory / record-keeping.
   Verify control numbering against the framework edition you cite; when unsure, cite the control name only.
3. **Gap table** per framework - control | status (Gap / Partial / Evidence of control / Not assessed) |
   finding IDs or evidence (`file:line`) | owner role. Governance IDs support Gap/Partial only (see reference).
4. **Risk register** - one row per open Critical/High (and grouped Medium): Risk | Asset | Threat |
   Likelihood 1-5 | Impact 1-5 | Inherent | Existing controls | Residual | Treatment | Owner | Due.
5. **Audit evidence pointers** - prefer the pack from `policy-control-evidence-auditor` when present;
   otherwise where an auditor would find proof (CI config, settings module, tests, policies in the repo),
   and what is missing (policies, procedures, records not in code).
6. **Not assessable from code** - list explicitly (training, HR, vendor contracts, BC/DR tests, legal basis).

## Rules
- Never state that the system "is compliant" or "passes" a framework; say what the code evidences.
- Privacy and AI regulation items are engineering controls, not legal conclusions; recommend legal review.
- No new findings; disagreements with a finding go back to `/security-audit` verification.

## Output contract
Executive summary (3-5 sentences); per-framework gap table (every Gap or Partial row cites the finding IDs
behind it; a gap with no finding gets `GAP-<NNN>` with the missing control, fixable with `/fix GAP-<NNN>` for
its code side, with owner or policy actions listed separately); risk register; audit evidence pointers;
not-assessable list; limitations.

## Self-check before returning
Every Gap row cites at least one finding ID or governance ID (`AIGOV`/`CTRL`/`AISAFE`/`AIBOM-GAP`/`SEC`);
every control ID is from the edition named in the header; no certification language.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

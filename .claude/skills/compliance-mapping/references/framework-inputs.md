# Compliance-mapping inputs from kit agents

Decision support only. Verify control IDs against the framework edition named in the report header.

## Preferred input artefacts

| Artefact | Produced by | Use when |
|---|---|---|
| `security-reports/findings.json` + area markdown | security / AI auditors + verifier | Always (required) |
| INV-01…INV-10 scorecard | secrets / audit report | Credential frameworks |
| LLM / ASI coverage tables | llm / agentic / mcp auditors | AI frameworks |
| `security-reports/ai-bom.md` + `ai-bom.cdx.json` + `AIBOM-GAP-*` | `ai-bom-inventory-builder` | NIST AI RMF, ISO 42001, EU AI Act signals |
| `security-reports/findings/privacy.md` | `privacy-data-protection-auditor` | GDPR / DPDP / CCPA / HIPAA engineering controls |
| `security-reports/findings/ai-safety.md` + `AISAFE-*` | `ai-output-safety-reviewer` | AI RMF MEASURE/MANAGE, Art. 50 signals |
| `security-reports/findings/ai-governance.md` + `AIGOV-*` | `ai-risk-governance-auditor` | AI RMF GOVERN/MAP, ISO 42001 organisational, oversight signals |
| `security-reports/governance/control-evidence.md` + `CTRL-*` | `policy-control-evidence-auditor` | Audit evidence pointers, claim-vs-code drift |
| `security-reports/THREAT_MODEL.md` | `threat-modeler` | Risk context |
| `security-reports/quality-gate/` / `docs/` | quality / docs agents | Optional supporting evidence |

## How to cite non-SEC items
- `AIBOM-GAP`, `AISAFE`, `AIGOV`, `CTRL`, `DOC`, `CQ-*` support **Gap / Partial** rows and evidence
  pointers; they are **not** new SEC findings and must not be invented as such.
- When only a governance item exists for a control, status is at best Partial (engineering signal) or
  Gap; never "Evidence of control" from a gap ID.
- EU AI Act rows only if the human said the Act is in scope; still phrase as engineering signals.

## Not assessable (always list)
Training records, HR background checks, signed DPAs, insurance, board minutes, production SIEM
retention screenshots, pen-test reports not in repo, legal basis determinations.

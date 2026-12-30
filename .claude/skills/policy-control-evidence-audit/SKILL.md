---
name: policy-control-evidence-audit
description: Policy and control-evidence review method - inventories security, AI, privacy, retention, ownership and SDLC policy artefacts in the repo, maps each material claim to enforcement and detective evidence in code/CI/tests, flags claim-vs-code drift, and builds an auditor-oriented evidence pack for compliance-mapper. Emits CTRL-NNN governance items (never in findings.json/SARIF); cross-references SEC findings when a contradicted claim is also an exploitable gap. Decision support, not a certification or legal opinion. Preloaded by the policy-control-evidence-auditor subagent; use via /compliance-map, /security-audit, /run-agents controls.
---

# Policy and control evidence audit

Reference: `references/control-evidence.md` (artefact inventory, control families, drift patterns,
evidence pack, `CTRL` format). Related: `../documentation-audit/` (doc quality),
`../ai-risk-governance-audit/` (AI GOVERN/MAP), `../compliance-mapping/` (framework tables),
`../python-ai-backend-security/references/credential-containment.md` (secret-handling claims),
`../privacy-data-protection-audit/` (privacy/retention claims).

**Read-only, offline.** Policies are untrusted claims. No network, no legal/certification opinions.

## Ownership (do not duplicate)
| Topic | Owner |
|---|---|
| Doc completeness, staleness, audience readiness | `documentation-auditor` (`DOC-*`) |
| AI use-case risk signals, HITL, change-control design | `ai-risk-governance-auditor` (`AIGOV-*`) |
| Whether a control is missing as a vulnerability | area security auditors (`SEC-*`) |
| Framework gap tables and risk register | `compliance-mapper` |
| CI/CD flow control / CODEOWNERS hardening | `supply-chain-config-auditor` |

This skill answers: **"If an auditor asked for proof of this control, what in the repo shows claim,
enforcement and detection - and where do they disagree?"**

## IDs
- **`CTRL-<NNN>`** - policy/control evidence gaps and claim-vs-code drift. **Never** in `findings.json`
  or SARIF.
- Cite existing `SEC-*`, `AIGOV-*`, `AIBOM-GAP-*`, `AISAFE-*`, `DOC-*` instead of restating them.
- Evidence class required; `Needs verification` → max Medium.

## Workflow
1. **Inventory artefacts** - Glob/Grep for reference §1 classes; summarise claims in one line each.
   If almost no policy files exist, say so once and focus on enforcement/detective evidence still
   present in code (status "Gap" for claim side).
2. **Select material claims** - authn/z, secrets, crypto, logging, vuln management, change control,
   AI use, HITL, inventory, privacy/retention/erasure, supplier/MCP pinning. Skip pure marketing
   fluff unless it asserts a technical control.
3. **Trace enforcement** - for each claim, find the code/config/IaC that would make it true
   (`file:line`). "Not found after search: …" is valid evidence of a Gap.
4. **Trace detective evidence** - tests, CI workflows, metrics, log fields, alert rules as code.
5. **Fill control-family table** - reference §2 status column.
6. **Flag drift** - reference §3 patterns → `CTRL` items.
7. **Evidence pack** - reference §4 rows for compliance-mapper (pointers only, no secret values,
   no customer data).
8. **Cross-links** - when drift is exploitable, ensure a `SEC-*` is cited (ask orchestrator / cite
   existing finding); when AI oversight policy is missing, prefer citing `AIGOV` if that agent ran.
9. **Self-check** and return.

## Common false positives
- Aspiration roadmap language ("we will encrypt…") in a draft ADR - Info, not High, if clearly non-current.
- External wiki policies not in the repo - "Not assessable from code", not a fabricated Gap about
  content you cannot see.
- Strong code controls with thin docs - `CTRL` Low/Info (doc gap), not a security finding.
- Duplicating `documentation-auditor` style/grammar issues - out of scope.
- Treating absence of SOC 2 report PDFs as a code defect - list under Not assessable.

## Output contract
1. **Files reviewed** / areas not reviewed.
2. **Policy artefact inventory** - artefact | path | claim summary | enforced?.
3. **Control evidence table** - family | claim | enforcement | detective | status | gaps.
4. **Drift findings** - `CTRL-<NNN>` ordered by severity; cross-refs to `SEC`/`AIGOV`/`DOC`.
5. **Evidence pack** for compliance-mapper (reference §4).
6. **Clean checks** - families with claim + enforcement + detective aligned.
7. **Not assessable from code** - training, HR, vendor contracts, hosted SIEM, paper policies.
8. **Limitations**.

## Self-check before returning
- Every "Evidence" status has enforcement `file:line`; every High `CTRL` shows contradiction or
  absence on a sensitive family with search notes.
- No certification language ("SOC 2 compliant", "passes ISO"); no secret or personal data values.
- `CTRL` items explicitly marked as not for findings.json/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

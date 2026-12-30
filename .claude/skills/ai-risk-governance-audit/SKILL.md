---
name: ai-risk-governance-audit
description: AI risk and governance review method for Python AI backends - inventories AI use cases with domain stakes and autonomy, checks ownership (CODEOWNERS/ADRs), human oversight / HITL for consequential actions, model and prompt change-control, decision/event logging, acceptable-use / prohibited-use policy presence, and engineering risk signals for NIST AI RMF GOVERN/MAP, ISO/IEC 42001 and EU AI Act (signals only). Emits AIGOV-NNN governance items (never in findings.json/SARIF) and SEC findings only when a governance gap is also a security source-to-sink issue (cross-referenced to the owning security agent). Decision support, not legal advice or risk classification. Preloaded by the ai-risk-governance-auditor subagent; use via /compliance-map, /security-audit, /run-agents ai-gov.
---

# AI risk governance audit

Reference: `references/ai-risk-governance.md` (search patterns, use-case fields, risk-signal catalogue,
GOVERN/MAP evidence table, `AIGOV` format, ownership). Background hand-offs:
`../ai-bom-inventory/` (inventory), `../ai-output-safety-review/` (MEASURE trustworthiness),
`../policy-control-evidence-audit/` (policy vs code), `../compliance-mapping/` (framework roll-up),
`../python-ai-backend-security/references/llm-mcp-security.md` (AI surface, evidence contract).

**Read-only, offline, static.** No network, no live calls, no legal conclusions (CLAUDE.md §3).

## Ownership (do not duplicate)
| Topic | Owner |
|---|---|
| What models/tools exist, pins, licences, shadow AI inventory | `ai-bom-inventory-builder` (`AIBOM-GAP`) |
| Model wrong/biased/unavailable; grounding; fairness; Art. 50 UX | `ai-output-safety-reviewer` (`AISAFE`) |
| Attacker-steered prompts, tools, agents | `llm-prompt-security-auditor`, `agentic-ai-security-auditor`, `mcp-tool-auditor` |
| Personal data flows, erasure, DPIA engineering controls | `privacy-data-protection-auditor` |
| Claimed policies vs enforced controls (security + AI + privacy docs) | `policy-control-evidence-auditor` |
| STRIDE / MAESTRO architecture threats | `threat-modeler` |
| Control framework gap tables | `compliance-mapper` (consumes your hand-off) |

## IDs
- **`AIGOV-<NNN>`** - governance gaps (missing owner, HITL, change control, decision log, use policy,
  unassessed high-stakes autonomy). **Never** in `findings.json` or SARIF.
- **`SEC-*`** - only when the same gap has a clear attacker/abuse source → sink and belongs to an existing
  area code; cite the owning agent and prefer their ID if they already filed it.
- Evidence class required. `Needs verification` caps severity at Medium.

## Workflow
1. **Inputs** - prefer `security-reports/00-recon.md`, `security-reports/ai-bom.md`, optional
   `findings/ai-safety.md` and `THREAT_MODEL.md`. If missing, do a lightweight AI-surface sweep
   (reference §1) and note it under Limitations.
2. **Use-case inventory** - group call sites into features; fill reference §2 fields (domain, autonomy,
   parties, HITL, owner).
3. **Risk signals** - apply catalogue §3 (`RS-*`); record evidence `file:line` or "searched: …".
4. **GOVERN / MAP evidence table** - fill reference §4 from repo artefacts only.
5. **Change control** - how production model IDs, prompts and agent graphs change (flags, registry,
   PR review, canary, rollback). Env-only swaps with no audit trail → `AIGOV`.
6. **Human oversight** - for high-stakes or irreversible autonomy, locate approval / review / kill-switch
   code; absence → `AIGOV` (and `SEC` only if unvalidated write/decision path - prefer citing ai-safety /
   agentic findings).
7. **Accountability** - CODEOWNERS or equivalent on prompts, model config, agents, MCP; ADRs for
   material AI decisions.
8. **Decision / event logs** - joinable decision id with model/prompt version for consequential outcomes.
9. **Acceptable / prohibited use** - policy files and any code-enforced deny lists; missing policy is
   governance, not a security finding by itself.
10. **Triage** - emit `AIGOV` items (reference §6); cross-ref `AIBOM-GAP`, `AISAFE`, `SEC`, `CTRL` IDs;
    build compliance hand-off (reference §5).
11. **Self-check** - then return the output contract.

## Common false positives
- Internal draft-only tools with mandatory human edit before send: missing HITL is Info, not High.
- Model ID from env with a documented promotion runbook and CODEOWNERS on the deploy path: not "no
  change control".
- Provider's built-in moderation alone is not GOVERN policy or HITL.
- Legal risk class ("high-risk AI system") inferred from domain keywords without product context:
  record `RS-HIGH-STAKES` as a **signal**, never as an Act classification.
- Duplicating an existing `AISAFE` transparency or `AIBOM-GAP` ownership item - cite it.

## Output contract
1. **Files reviewed** / areas not reviewed.
2. **AI use-case inventory** - table per reference §2.
3. **Risk-signal register** - `RS-* | feature | evidence | notes`.
4. **NIST AI RMF GOVERN/MAP evidence table** (reference §4).
5. **Items** - `AIGOV-<NNN>` (then any `SEC-*` only if required), ordered by severity; cross-refs.
6. **Clean checks** - controls present (effectiveness Unverified).
7. **Hand-off for compliance-mapper** - GOVERN/MAP signals; ISO 42001 / EU AI Act **signals only**;
   list "requires legal review".
8. **Limitations** - legal applicability, contracts, training, runtime flags not in repo.

## Self-check before returning
- No legal conclusion ("in scope", "high-risk under the Act", "compliant"); no secret values; no
  harmful how-to content.
- Every High `AIGOV` cites stakes or irreversible autonomy **and** a missing control with `file:line`
  or an explicit search.
- No duplicate of cited `AIBOM-GAP` / `AISAFE` / `SEC` / `CTRL` items.
- `AIGOV` items are not added to findings.json/SARIF instructions in the output.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

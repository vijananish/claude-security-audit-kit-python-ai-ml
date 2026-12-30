# AI risk governance - reference

Engineering signals for NIST AI RMF GOVERN / MAP, ISO/IEC 42001 Annex A (organisation and AI system
impact), and EU AI Act **risk-category signals** only. Decision support, never a legal classification or
conformity assessment. Verify control IDs and article numbers against the edition the team cites.

## 1. Search patterns (discovery)

| Surface | Grep / Glob hints (examples) |
|---|---|
| AI call sites / features | `anthropic`, `openai`, `ChatCompletion`, `messages.create`, `bedrock-runtime`, `vertexai`, `litellm`, `ChatOpenAI`, `bind_tools`, `@tool`, `AgentExecutor`, `create_react_agent` |
| High-stakes domains | `medical`, `diagnos`, `prescri`, `legal advice`, `attorney`, `credit`, `underwrit`, `loan`, `employ`, `hiring`, `HR`, `biometric`, `face_recogn`, `child`, `minor`, `COPPA`, `safety-critical`, `autonomous` |
| Human oversight / HITL | `human_in_the_loop`, `hitl`, `require_approval`, `approval_required`, `manual_review`, `escalat`, `review_queue`, `pending_approval`, `interrupt_before`, `HumanMessage`, `confirm_before` |
| Model change / promotion | `MODEL_`, `model_version`, `prompt_version`, `canary`, `shadow_deploy`, `A/B`, `ab_test`, `feature_flag`, `launchdarkly`, `unleash`, `promot`, `rollback`, `model_registry`, `MlflowClient`, `register_model` |
| Ownership | `CODEOWNERS`, `CODEOWNERS.md`, `owners:`, `team:`, `responsible`, ADR / RFC paths under `docs/`, `adr/`, `.github/` |
| Acceptable / prohibited use | `acceptable_use`, `prohibited`, `disallowed`, `blocklist`, `deny_list`, `content_policy`, `usage_policy`, `safety_policy` |
| Decision / event logs | `decision_id`, `audit_log`, `ai_decision`, `model_id`, `prompt_version`, `trace_id`, `langfuse`, `langsmith`, `OpenTelemetry`, `span` |
| Risk / impact docs | `DPIA`, `FRIA`, `AI impact`, `system card`, `model card`, `risk register`, `AI risk`, `ISO 42001`, `AI RMF` |

## 2. Use-case inventory fields

For each user-visible or API-exposed AI feature:

| Field | What to record |
|---|---|
| Feature ID / name | Short stable name from route, product doc or module |
| Entry points | `file:line` of HTTP/RPC/job/agent trigger |
| Domain & stakes | general / medical / legal / financial / HR-employment / credit / biometric / children / safety-critical / other |
| Autonomy | display-only · draft-for-human · auto-action with undo · auto-action irreversible · multi-agent / tool loop |
| Affected parties | end user, staff, children, job applicants, credit subjects, patients, public |
| Human oversight | none / after-the-fact review / approval before commit / dual control - cite `file:line` |
| Owner | CODEOWNERS, team doc, or "Not documented" |
| Risk signals (engineering) | list from §3; never a legal risk class |

## 3. Risk-signal catalogue (engineering only)

Raise signals from **code and repo docs**, not from guessing regulation applicability.

| Signal ID | When observed | Typical hand-off |
|---|---|---|
| RS-HIGH-STAKES | Feature domain in high-stakes list (§1) with user-facing or decision-driving output | EU AI Act high-risk **signal**; AI RMF MAP; ISO 42001 impact |
| RS-AUTONOMOUS-IRREVERSIBLE | Output commits irreversible action (payment, delete, message send, access change) without HITL | AI RMF GOVERN/MANAGE; ASI / agency cross-ref |
| RS-BIOMETRIC | Biometric identification or categorisation in product path | EU AI Act biometric **signal** (legal review) |
| RS-CHILDREN | Audience or data indicates children / minors | Age-appropriate design + transparency signal |
| RS-EMPLOYMENT-CREDIT | Hiring, performance, credit, insurance eligibility uses model output | High-stakes gating expected |
| RS-NO-OWNER | AI paths with no CODEOWNERS / team / ADR owner | AI RMF GOVERN accountability |
| RS-NO-HITL | High-stakes or irreversible autonomy with no approval gate in code | GOVERN human oversight |
| RS-NO-CHANGE-CONTROL | Production model/prompt ID changed by env alone; no registry, flag, canary or rollback path visible | MAP/MANAGE change control |
| RS-NO-DECISION-LOG | Consequential decision with no joinable model/prompt/version/input hash in logs or traces | Record-keeping / transparency |
| RS-NO-USE-POLICY | No acceptable/prohibited-use policy in repo for customer or staff AI features | GOVERN policies |
| RS-PROHIBITED-PATTERN | Code implements manipulative dark-pattern scoring, untargeted scraping for faces, social scoring style aggregates - **describe abstractly**, never build the capability | Flag for legal review only |
| RS-SHADOW-AI | Call sites bypass declared gateway/config (cross-ref AIBOM / llm auditor) | GOVERN inventory integrity |

## 4. NIST AI RMF GOVERN / MAP evidence table

Fill from repo evidence only. Status: Evidence / Partial / Gap / Not assessable from code.

| Function (short name) | What "Evidence" looks like in a repo | Gap example |
|---|---|---|
| GOVERN - policies | AI / acceptable-use / security policy files; linked from README | No AI use policy |
| GOVERN - roles | CODEOWNERS on `prompts/`, model config, agent code; team ADRs | AI dirs unowned |
| GOVERN - human oversight design | Approval gates, review queues, kill switches in code | Auto-send email from model output |
| GOVERN - training / culture | Not assessable from code (list under limitations) | - |
| MAP - context | System/context docs, threat model, AI-BOM, feature list | No inventory of AI features |
| MAP - risks | Risk register, DPIA/FRIA drafts, ADRs naming harms | No impact analysis artefacts |
| MAP - categorisation | Internal risk tier field in config/docs (engineering tiers OK) | No tiering at all |
| MAP - third parties | Provider list with regions/terms in AI-BOM or vendor docs | Unknown subprocessors |

MEASURE / MANAGE detail for trustworthiness and misinformation is owned by `ai-output-safety-reviewer`;
do not re-score those dimensions here - cite `AISAFE-` / `SEC-` IDs.

## 5. ISO/IEC 42001 and EU AI Act - hand-off signals only

| Signal | ISO/IEC 42001 (names only; verify Annex) | EU AI Act (engineering signal) |
|---|---|---|
| AI policy / roles | AI policy, roles, responsibilities | Governance documentation |
| Impact / risk assessment | Impact assessment process evidence | Risk-management / FRIA **if** legal says Act applies |
| Human oversight | Human oversight measures in design | Art. 14-style oversight **signal** |
| Record-keeping | Logs, versions, datasets referenced | Art. 12-style logging **signal** |
| Transparency | User-facing AI disclosure | Art. 50 transparency **signal** (also AISAFE) |
| Data / model inventory | Inventory linked to AI-BOM | Technical documentation inputs |

Never state the system is "high-risk", "prohibited", or "in scope" of the Act. Say: "engineering
signals that legal should classify."

## 6. `AIGOV-<NNN>` item format

```
### AIGOV-<NNN>: <short title>
- **Severity:** High | Medium | Low | Info
- **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path:line (+ related)
- **Category:** NIST AI RMF GOVERN|MAP / ISO 42001 (name) / EU AI Act signal (name) — CWE if any
- **Evidence class:** Observed | Inferred | Unverified
- **Risk signals:** RS-* from §3
- **Source → Sink:** <feature entry> → <decision/action path> → <missing governance control>
- **Attack / failure scenario:** 2–4 sentences (governance failure or misuse, not a novel exploit)
- **Impact:** accountability, unsafe autonomy, unauditable decisions, regulatory readiness gap
- **Evidence:** minimal excerpt, secrets masked
- **Fix:** concrete policy-as-code, ownership, HITL gate, change-control or logging change
- **Verification:** how to prove the control exists (test, CODEOWNERS check, log field)
```

**Severity rubric (governance):** High = high-stakes or irreversible autonomy without oversight/owner;
Medium = missing change control, decision logs, or policy for production AI; Low/Info = documentation
or tiering hygiene. Cap at Medium when confidence is `Needs verification`.

Security-exploitable gaps (injection → tool, secret in prompt) stay `SEC-*` owned by other agents —
cite them, do not convert them into `AIGOV-`.

## 7. Ownership boundaries

| Topic | Owner |
|---|---|
| Component inventory, pins, licences | `ai-bom-inventory-builder` (`AIBOM-GAP`) |
| Misinformation, fairness, fail-safe, transparency UX | `ai-output-safety-reviewer` (`AISAFE`) |
| Adversarial agent / tool misuse | `agentic-ai-security-auditor`, `llm-prompt-security-auditor` |
| Personal-data inventory / erasure | `privacy-data-protection-auditor` |
| Policy docs vs enforcement across security controls | `policy-control-evidence-auditor` |
| Framework gap tables / risk register roll-up | `compliance-mapper` |
| STRIDE / MAESTRO threat model | `threat-modeler` |

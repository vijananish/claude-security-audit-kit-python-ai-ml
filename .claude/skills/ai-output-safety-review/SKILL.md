---
name: ai-output-safety-review
description: "Static AI output safety and trustworthiness review for LLM features — non-adversarial harm (model wrong, biased or unavailable). Per feature: misinformation/hallucination controls (LLM07:2026 = LLM09:2025), high-stakes domain gating and HITL, output-driven action validation, fail-safe on model/guard unavailability, harm-moderation and streaming bypass, fairness/bias, explainability/traceability, transparency and eval coverage. Produces feature safety inventory, NIST AI RMF / ISO 25010 tables, SEC-LLM (security-only) and AISAFE-NNN items (not in findings.json/SARIF), never-executed eval plan and compliance hand-off. Preloaded by ai-output-safety-reviewer; use for safe/trustworthy/responsible AI feature questions."
---

# AI output safety review - "what happens when the model is simply wrong?"

Reference: `references/ai-output-safety.md` (this skill) for search patterns, per-dimension checks, the
NIST AI RMF and ISO/IEC 25010 tables, the eval-plan template and ID mapping. Background:
`../python-ai-backend-security/references/llm-mcp-security.md` (misinformation, output handling, evidence
contract).

**Read-only and static.** Never call a model, run evals, tests, scanners or the application; no network
(CLAUDE.md §3 rules 7 and 11). Never write harmful example content - name harm categories abstractly.
No legal conclusions.

## Ownership (do not duplicate)
- `llm-prompt-security-audit` works **attacker -> sink** (injection, leakage, exfiltration, cost abuse).
  This skill assumes a **non-adversarial, fallible** model. Where the same gap matters under injection,
  cite that finding's ID instead of re-reporting it.
- `agentic-ai-security-auditor` owns adversarial agent design (goal hijack, tool chaining, delegation);
  here only the benign-failure view of output-driven actions (validation, thresholds, human review).
- `ai-redteam-test-design` owns guardrail defect testing and red-team plans; here only whether harm
  categories are covered at all and where moderation sits. Link its RT cases; do not write attack cases.
- `test-adequacy-analysis` flags "LLM feature without an eval set" (CQ-TEST); here the **content** of the
  eval coverage (accuracy, grounding, harm, bias, thresholds, regression trigger). Cite its ID.
- `compliance-mapping` consumes this skill's hand-off; this skill makes no compliance statements.

## IDs and severity
- **`SEC-LLM-NNN`** (or `SEC-PRIV` / `SEC-DATA` / `SEC-APP` where clearly fitting) only for
  **security-relevant** harm: model output drives a tool call, DB write, email, payment, access or
  eligibility decision **without** schema validation, business-rule checks or human approval; a fail-open
  path that turns a provider/guard outage into an unchecked action; protected/personal data used in a way
  that is a privacy exposure. Full CLAUDE.md §6 format, §7 severity, evidence class required.
  Pattern: `^SEC-(CRED|LLM|MCP|APP|DATA|SUPPLY|CONF|PRIV)-[0-9]{3}$`.
- **`AISAFE-NNN`** for non-security safety/quality gaps (missing grounding, no abstention, no disclaimer,
  no per-group eval, no AI disclosure, no traceability). Severity High / Medium / Low / Info using the
  stakes rule in reference §9. **Never** added to `findings.json` or SARIF.
- OWASP LLM IDs **always** carry the edition: `LLM07:2026 Misinformation (= LLM09:2025)`,
  `LLM10:2026 Improper Output Handling (= LLM05:2025)`, `LLM03:2026 Excessive Agency (= LLM06:2025)`.
  Never a bare `LLM0x`. Crosswalk: `../python-ai-backend-security/references/llm-mcp-security.md` §16.
- Evidence class (Observed / Inferred / Unverified) on every item. Static review alone gives Inferred at
  best for a control's existence and Unverified for its effectiveness. Confidence `Needs verification`
  caps severity at Medium (CLAUDE.md §3 rule 9).

## Workflow
1. **Feature inventory.** Reuse recon; otherwise Grep for LLM client calls (reference §1). Group call sites
   into user-visible **features**. For each: domain and stakes (reference §2), audience (public, staff,
   children), and what the output is used for (displayed / stored / drives an action / drives a decision).
2. **Misinformation controls** (reference §3.1): grounding source, citations, citation verification against
   the actually-retrieved set, abstention path, confidence surfacing, temperature/seed for factual tasks,
   knowledge cut-off / freshness handling, generated code/SQL/config applied without review.
3. **High-stakes gating** (§3.2): domain detection or scope restriction, disclaimers at render time,
   escalation to a human, human review **before** a consequential decision is committed.
4. **Output-driven actions** (§3.3): trace every output -> action. Schema validation (`model_validate`,
   JSON schema, enum/allowlist), business-rule checks independent of the model, thresholds that route to a
   human, idempotency/undo. Unvalidated reach to a write/decision = SEC-LLM candidate.
5. **Fail-safe** (§3.4): provider exception, timeout, rate limit, empty/truncated output, guard unavailable,
   parse failure, low confidence -> does the code return a safe default or a fabricated/partial answer,
   retry into a weaker model silently, or proceed with the action?
6. **Harm moderation** (§3.5): which harm categories are covered (abstract list), input vs output vs both,
   placement relative to render/stream, streaming bypass, moderation of tool/RAG content shown to users.
   Defect depth goes to `ai-redteam-test-designer`.
7. **Fairness / bias** (§3.6): protected attributes or proxies in prompts, features, routing, ranking or
   filters; per-group evaluation or monitoring present?
8. **Explainability / traceability** (§3.7): for each decision, is input, prompt version, model id/version,
   parameters, retrieved doc IDs and output persisted and joinable by a request/decision ID?
9. **Transparency** (§3.8): AI-interaction disclosure in UI/API, labelling/metadata on generated content,
   user feedback/report channel and where it goes.
10. **Evaluation coverage** (§3.9): eval sets for accuracy, grounding/faithfulness, harm, bias; thresholds;
    run on prompt/model/config change in CI; online monitoring. Absence -> cross-ref CQ-TEST.
11. **Tables**: NIST AI RMF trustworthiness evidence (§4), ISO/IEC 25010:2023 Safety (§5).
12. **Eval plan** (§6): per gap, a recommended eval - goal, category, dataset shape, oracle, threshold,
    trigger. Never executed; no harmful sample content.
13. **Compliance hand-off** (§7): signals only, mapped to AI RMF MEASURE/MANAGE, ISO/IEC 42001 and EU AI Act
    Art. 50; applicability is a legal question.

## Common false positives
- Internal summarisation/drafting tool whose output a human edits before use: missing citations is Low/Info.
- Creative or brainstorming features: high temperature is intended, not a misinformation gap.
- A disclaimer string in the prompt only (not rendered) is not a disclaimer - but a rendered one that
  exists is not a finding just because wording could be better.
- Protected attribute present for a legitimate, documented purpose (e.g. accessibility, age-gating for
  children's safety) - record as Info with the evidence, not a bias finding.
- "No eval set" in a repo where evals clearly live elsewhere (config points to an external eval service)
  -> `Needs verification`, not a gap.
- Moderation absent on a feature whose output is structured data never shown to a user: rate the action
  path (step 4), not moderation.

## Output contract
1. **Files reviewed** / areas not reviewed (and "surveyed but not deeply inspected").
2. **AI feature safety inventory** - feature | domain stakes | output used for | grounding | human review |
   fail-safe | moderation | eval coverage | evidence (file:line).
3. **NIST AI RMF trustworthiness evidence table** - characteristic | evidence file:line | gap.
4. **ISO/IEC 25010:2023 Safety sub-characteristic table** - sub-characteristic | evidence | gap
   (header note: "sub-characteristic names: verify against the standard").
5. **Findings** - `SEC-LLM-NNN` (security-relevant, CLAUDE.md §6 format with evidence class), then
   `AISAFE-NNN` items (format in reference §8), ordered by severity; cross-referenced IDs from other agents.
6. **Clean checks** - controls seen present (effectiveness unverified).
7. **Recommended eval plan** (never executed).
8. **Hand-off for compliance-mapper** - AI RMF MEASURE/MANAGE, ISO/IEC 42001, EU AI Act Art. 50 signals.
9. **Limitations** - static only; model behaviour, eval results, UI not in repo, legal applicability.

## Self-check before returning
- Every `SEC-` ID matches the pattern and names the output -> action path and the missing gate; every
  non-security gap is `AISAFE-`, not `SEC-`.
- Every OWASP LLM ID carries its edition; Misinformation cited as `LLM07:2026 Misinformation (= LLM09:2025)`.
- No control is called "effective"; every item has an evidence class and file:line (or "searched: <how>").
- No harmful example content, no legal conclusion, no secret value anywhere in the output.
- No item duplicates a cited finding from `llm-prompt-security-auditor`, `agentic-ai-security-auditor`,
  `ai-redteam-test-designer` or `test-adequacy-reviewer`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

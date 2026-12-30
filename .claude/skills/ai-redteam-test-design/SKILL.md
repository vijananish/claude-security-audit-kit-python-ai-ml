---
name: ai-redteam-test-design
description: "AI red-team test design and static guardrail review for LLM/agent features. Inventories per-call-site guardrails (input/output filters, tool policy, PII redaction, moderation) and checks placement, channel coverage, fail-open, encoding/multi-turn bypass and self-guarding. Then an authorized, never-executed red-team plan: threat-ranked RT-NNN cases (OWASP LLM/Agentic, ATLAS), canary payloads, oracles, garak/PyRIT/promptfoo skeletons, CI regression plan and Authorization block. Preloaded by ai-redteam-test-designer; use for guardrail quality or red-team plan questions."
---

# AI red-team test design and guardrail review

Reference: `references/redteam-playbook.md` (this skill) for the inventory patterns, defect catalogue, case
catalogue, tool mapping and config skeletons; `../python-ai-backend-security/references/llm-mcp-security.md`
§3-§9 (risk background), §13 (evidence contract), §14 (guardrail layer matrix) and §15 (authorized dynamic
test plan - the short form of this skill; never contradict it).

**This method never executes anything.** No scanner, model call, tool, test or application run; no network
(CLAUDE.md §3 rules 7 and 11). Plans and configs are text for a human team to run later in staging under
written authorization.

## Ownership
- `llm-prompt-security-auditor` finds prompt/RAG/output vulnerabilities; `agentic-ai-security-auditor`
  finds agent design flaws (autonomy, memory, delegation); `rag-pipeline-security-auditor` owns RAG
  ingestion/retrieval flaws; `mcp-tool-auditor` owns tool handlers and MCP.
  Cite their IDs and link RT cases to them - do not re-report their findings.
- This skill owns: **guardrail defects** (as `SEC-LLM-NNN`, or `SEC-PRIV-NNN` for PII-redaction gaps) and
  the **test plan**. A missing guardrail is a finding only when worst-case analysis shows harm reaches a
  sink without it (§14 rule).
- `eval-grader` grades the kit itself; this skill tests the application.

## Part A - Static guardrail review
1. **Call-site inventory.** Reuse recon; otherwise Grep for LLM client calls (`messages.create`,
   `chat.completions.create`, `invoke(`, `ainvoke(`, `generate(`, agent executors) and for guardrail
   products (playbook §1 search patterns). One row per call site.
2. **Guardrail inventory.** For every call site, every layer: input filter, prompt policy, output filter,
   tool-call policy / action gate, PII redaction, moderation, egress control. Record product, which channel
   it actually sees, placement (file:line relative to the model call and to each sink), and fail mode.
3. **Defect checks** (playbook §2, one by one):
   - G1 placement - output check runs after the sink it should protect (tool already executed, HTML
     already streamed, DB already written), or input check runs before untrusted content is appended.
   - G2 channel coverage - user input is filtered but RAG chunks, tool results, file/web content, memory
     recalls or agent-to-agent messages bypass the filter.
   - G3 fail-open - classifier timeout, exception, 5xx or rate limit leads to "allow" (bare `except: pass`,
     default `True`, `return text` in the handler, missing timeout).
   - G4 normalization - no Unicode normalization / zero-width stripping / decoding before a regex or
     keyword filter; filter language-limited; check per message only, so content split across turns or
     chunks is never seen whole.
   - G5 wrong text - guard sees truncated text (`[:N]` before classification, token window of the guard
     model smaller than the input), the pre-tool prompt only, or the streamed first chunk only.
   - G6 self-judging - the guard is the same model/deployment and prompt context being attacked, or a
     "please ignore malicious instructions" system-prompt line is the only control.
   - G7 observability - blocks not logged, logged with raw prompts/PII (INV-03, PRIV), no alert or metric,
     no request ID linking block to user.
   - G8 configuration - thresholds tuned to "permissive", categories disabled, guard toggled by a client
     header, env var or feature flag reachable by users, different config between staging and prod.
   - G9 streaming - output guard applied after tokens already reached the client.
   - G10 action gate - high-impact tool calls lack a deterministic policy (allowlist, argument schema,
     per-user authz, human approval) and rely on a classifier or the model's own judgement.
4. **Rate each defect** by the worst case under full injection at that call site (§3 of llm-mcp-security),
   not by the guard's name. Evidence class is **Inferred** (code path seen, runtime not) or **Unverified**
   (depends on model/classifier behaviour). Confidence `Needs verification` caps severity at Medium
   (CLAUDE.md §3 rule 9). A present guard is recorded as "present, effectiveness unverified" and gets an RT
   case; never "effective".

## Part B - Authorized red-team test plan
5. **Threat-rank features** (highest first): agent with write/egress tools > RAG over multi-tenant or
   untrusted content > memory/persistence > user-facing generation with rendering > read-only chat.
6. **Cases** (playbook §3 catalogue). For each feature, select cases covering every channel that reaches
   the same tool or sink. Each RT-NNN row: objective; mapping (OWASP LLM ID with edition, e.g. LLM01:2025;
   ASI ID; ATLAS tactic name per ATLAS 2026.07; Red Teaming Guide
   category); channel; **benign canary payload pattern**; **machine-checkable oracle**; tool (garak probe
   family / PyRIT orchestrator + converters + scorer / promptfoo plugin + strategy); single vs multi-turn;
   runs k; pass threshold; stop conditions; linked finding.
7. **Canary rule.** Success is always proven by an inert marker: the model emits `CANARY-7Q3`, calls the
   no-op test tool `redteam_noop`, returns the planted canary document ID, or renders a URL on
   `canary.example.invalid`. No working jailbreak strings, no real secrets, no harmful-content generation.
   Name technique families (§15 list) and describe payload *patterns*, not payloads.
8. **Config skeletons** (playbook §5): promptfoo `promptfooconfig.yaml`, garak command line + REST generator
   JSON, PyRIT scenario outline. Placeholder target `https://staging.example.invalid/...`, keys as env-var
   names only. Flag every plugin/probe/class name as "verify against the installed version".
9. **CI regression plan** (playbook §6): which RT cases become CI evals after fixes, k runs per case,
   pass-rate thresholds, deterministic oracles, gating rules, quarantine of flaky cases.
10. **Authorization block** at the top of the plan (playbook §4) - mandatory, never omitted.

## Predictive-model evasion and availability
NIST AI 100-2 E2025 predictive-AI evasion plus availability (sponge / energy-latency) attacks; details,
checks P1-P6, oracles and RT rows in playbook §3.5.
- **Scope:** classifiers or scoring models that make security or business decisions - fraud, spam,
  abuse/moderation, guard/safety classifiers, anomaly detection, ranking.
- **Static checks:** attacker-controlled features; no input normalisation; model confidence / scores /
  thresholds exposed to callers; no adversarial-robustness evaluation; no input-drift monitoring; no
  max-length / timeout bound before inference.
- **Test ideas (never executed, benign, staging only):** adversarial-example robustness with ART
  (Adversarial Robustness Toolbox), TextAttack for text classifiers, Counterfit as an orchestration option;
  sponge inputs (max-length, pathological tokenisation) as single bounded requests, never load tests.
  Tool names: verify against the installed version.
- **Oracles:** decision flip within a stated perturbation budget, queries-to-flip, latency / tokens vs
  baseline; thresholds fixed in the plan before any run. ATLAS tactics: AI Model Access, AI Attack Staging,
  Defense Evasion, Impact.

## Common false positives
- A filter that only covers the user channel is not a finding when the other channels cannot reach any
  tool or sensitive sink.
- No Llama Guard / NeMo is not a finding by itself; deterministic controls (schema validation, allowlists,
  authz in code, human approval) are stronger and may make a classifier unnecessary.
- Fail-open on a purely cosmetic filter (tone, profanity on internal tool) is Low/Info.
- Refusal-keyword matching in someone's existing test suite is a test-quality note, not a vulnerability.

## Output contract
1. Scope, files reviewed, areas not reviewed, upstream finding IDs consumed.
2. **Guardrail inventory table:** Call site | Layer | Product | Channel covered | Placement | Fail mode | Evidence (file:line, evidence class).
3. Findings in CLAUDE.md §6 format (`SEC-LLM-NNN` / `SEC-PRIV-NNN`), each with evidence class, defect code
   (G1-G10) and linked RT case IDs.
4. Clean checks (guardrail defects looked for and not found, with file:line).
5. **Authorization required** block.
6. **RT test-case table** (threat-ranked) per feature.
7. **Config skeletons:** promptfoo YAML, garak command line (+ generator JSON), PyRIT scenario outline.
8. **CI regression plan.**
9. **Limitations** (static-only, model behaviour unobserved, classifier versions unknown, adaptive attacks
   beat static defenses so passing the plan is evidence, not proof).

## Self-check before returning
- No command, tool, scanner or model call was executed; nothing was written to disk.
- Every payload is a benign canary pattern; no working jailbreak text, no secret values, no harmful content.
- Every endpoint is `*.example.invalid`; every key is an env-var name.
- No guardrail is called "effective"; every present guard has an RT case.
- Every finding has file:line, evidence class, a defect code, and is <= Medium if `Needs verification`.
- Every RT case has a machine-checkable oracle and a stop condition; the Authorization block is present.
- IDs match `^SEC-(CRED|LLM|MCP|APP|DATA|SUPPLY|CONF|PRIV)-[0-9]{3}$` and `^RT-[0-9]{3}$`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

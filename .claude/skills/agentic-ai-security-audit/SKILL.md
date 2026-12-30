---
name: agentic-ai-security-audit
description: "Agentic-system security method mapped to OWASP Top 10 for Agentic Applications (ASI01-ASI10) and MITRE ATLAS. Agent inventory, autonomy loop limits, goal-hijack from untrusted channels, harmful tool-chain composition, agent identity and delegated authorization (RFC 8693, no token forwarding), memory/context poisoning, A2A/inter-agent trust, cascading failures, approval UX fatigue, rogue-agent controls and computer-use/browser sandboxes. Preloaded by agentic-ai-security-auditor; use for agent / multi-agent / autonomous workflow safety on LangChain, CrewAI, AutoGen, OpenAI Agents SDK, Anthropic tools, Pydantic AI, ADK/A2A or browser-use agents."
---

# Agentic AI system security audit

Reference (open per step, not all at once):
- `references/agentic-threats.md` - the expert checklist: per-ASI checks, MITRE ATLAS agent techniques,
  A2A and delegation details, sandbox matrix, and grep patterns per Python agent framework.
- `../python-ai-backend-security/references/llm-mcp-security.md` §3 (injection impact, lethal trifecta),
  §5 (excessive agency), §9 (MCP), §13 (evidence contract), §15 (dynamic test plan format). Do not
  re-derive those; this skill goes deeper on the **system** level.
- `../python-ai-backend-security/references/credential-containment.md` for INV-05/06/07 detection.

Map every finding to OWASP Top 10 for Agentic Applications by **name + ID** (e.g. "ASI06 Memory and
Context Poisoning"), plus LLM Top 10 and CWE where they fit, and MITRE ATLAS technique **names** (verify
IDs against atlas.mitre.org before citing one).

## Ownership (cross-reference, do not duplicate)
| Topic | Owner | You do |
|---|---|---|
| A single MCP server / tool handler (injection in handler, pinning, transport, passthrough at that server) | `mcp-tool-audit` | Cite its IDs; you rate the **composition** of tools and the identity they run under |
| A single LLM call site (prompt build, output sink, LLM Top 10 table) | `llm-prompt-security-audit` | Cite; you trace hijack across loop iterations, memory, agents |
| Human user authN/authZ | `identity-access-auditor` | You own agent identity, delegation, on-behalf-of tokens |
| Retrieval pipeline (chunking, tenant filter in vector query) | `rag-pipeline-security-auditor` | You treat retrieved content as a hijack channel and RAG/memory writes as poisoning paths |
| Generic retries/timeouts | `resilience-sre-reviewer` | You own inter-agent cascades and loop amplification |
| Model files, ML load sites | `ai-model-supply-chain-audit` | Cite under ASI04 |
| Full red-team test design | `ai-redteam-test-designer` (if present) | You list test ideas only; it may expand them |

## Workflow
1. **Agent inventory** (reuse recon). Find every agent, loop and orchestrator with the grep patterns in
   `agentic-threats.md` §2. Per agent record: framework, autonomy level (A0-A4, defined in §1 of the
   reference), tools (with side-effect class), identity/credential used (NAMES), memory (type, scope,
   who can write), peers it talks to and over what channel, and every human approval point.
2. **Untrusted channel map.** For each agent, list every channel whose content enters its context: user
   input, web pages, emails, uploaded files, RAG chunks, tool outputs, MCP tool descriptions, other agents'
   messages, A2A agent cards, memory recalled from earlier sessions, screenshots/DOM (computer use).
3. **Goal-hijack reach (ASI01).** Assume each channel fully controls the model. Trace to every tool and
   sink reachable in the same turn **and in later iterations, sub-agents, and future sessions via memory**.
   Flag every lethal-trifecta flow (private data + untrusted content + exfiltration channel).
4. **Tool-chain composition (ASI02).** Combine individually "safe" tools: read + send, read + fetch URL,
   write file + execute, search + create link, list users + message. A chain that reaches exfiltration,
   persistence, money movement or privilege change without a deterministic gate is a finding even when
   every single tool passed `mcp-tool-audit`.
5. **Identity and delegation (ASI03, INV-05/06).** Whose identity executes each action? Per-agent client
   identity, token exchange with `sub`+`act`, audience binding, downscoping, lifetime, refresh-token
   location, user-token forwarding, delegation chain splicing, workload identity. Credentials in the
   model context or agent memory = INV-05 (`CRED`).
6. **Agentic supply chain (ASI04).** Dynamically discovered tools/agents/plugins/prompts (registries, A2A
   discovery, hub pulls, remote prompt templates, agent marketplaces) loaded at runtime without pinning,
   signature or allowlist.
7. **Code execution (ASI05).** Every place agent output becomes code: code-interpreter tools, REPL tools,
   `exec`/`eval`, generated shell, generated SQL, notebook kernels. Classify the sandbox (reference §6).
8. **Memory and context poisoning (ASI06).** Every write path into long-term memory, vector memory,
   summaries, scratchpads, shared blackboards, checkpoints; scoping key (user / tenant / global);
   provenance stored; TTL; whether recalled memory is delimited as data.
9. **Inter-agent communication (ASI07).** A2A/ACP/custom buses, queues, HTTP between agents: authN, message
   integrity, replay protection, card verification, push-notification URL validation, registration authz.
10. **Cascading failures (ASI08).** Retries around agent calls, fan-out, recursive delegation, agents
    consuming each other's output without validation, no circuit breaker, no global budget.
11. **Human-agent trust (ASI09).** How approvals render (model text vs the actual structured action),
    auto-approve flags, "approve all" / session-wide approval, approval fatigue, timeouts that default to yes.
12. **Rogue agents (ASI10).** Kill switch, per-agent action budgets, behavioural monitoring, tamper-evident
    audit trail of every tool call with its triggering context, ability to revoke the agent's credentials.
13. **Computer-use and browser agents.** Web content as injection, AI-targeted cloaking, credential
    autofill, logged-in profiles, downloads and execution, cross-origin actions, domain allowlists.
14. **Triage** with `python-ai-backend-security` Step 4 and the evidence contract (§13). Severity is the
    worst case under full injection across the system, not the presence of a filter.
15. **Coverage table and dynamic test ideas** for every Unverified control.

## Checks (ASI mapping)
| Check | ASI | ATLAS technique name(s) | CWE | Typical severity if failed |
|---|---|---|---|---|
| Untrusted channel reaches a side-effecting tool with no deterministic gate | ASI01 Agent Goal Hijack | LLM Prompt Injection (indirect) | CWE-1427, CWE-441 | High; Critical if unauth input + exfil/RCE |
| Harmless tools compose into exfiltration / persistence / money movement | ASI02 Tool Misuse and Exploitation | Exfiltration via AI Agent Tool Invocation | CWE-441, CWE-284 | High |
| Agent acts with a shared service super-account, forwards user token, or long-lived broad token | ASI03 Identity and Privilege Abuse | Credential harvesting from agent context | CWE-269, CWE-441, CWE-522 | High; Critical if cross-tenant |
| Secret in prompt, memory, tool result or agent card | ASI03 (INV-05) | Credential harvesting | CWE-200, CWE-312 | Critical (live secret) |
| Tools/agents/prompts discovered and loaded at runtime without pin/signature/allowlist | ASI04 Agentic Supply Chain Vulnerabilities | Modify AI Agent Configuration | CWE-494, CWE-829 | High |
| Agent-generated code runs in-process or in a sandbox with network/secrets/host FS | ASI05 Unexpected Code Execution | (code execution via agent tool) | CWE-94, CWE-78 | Critical |
| Untrusted content written to memory shared across users/sessions without provenance | ASI06 Memory and Context Poisoning | AI Agent Context Poisoning (memory) | CWE-345, CWE-639 | High; Critical if cross-tenant |
| Inter-agent messages unauthenticated / unsigned / replayable; unverified agent cards | ASI07 Insecure Inter-Agent Communication | Discover AI Agent Configuration; impersonation | CWE-306, CWE-345, CWE-294 | High |
| No iteration cap, budget, circuit breaker, or validation between agents | ASI08 Cascading Failures | (denial of AI service / cost harvesting) | CWE-400, CWE-770, CWE-834 | Medium; High if side effects multiply |
| Approval shows model-written summary, auto-approve on, approve-all, default-yes timeout | ASI09 Human-Agent Trust Exploitation | (manipulation of human operator) | CWE-451, CWE-1021 | High when it gates a high-impact action |
| No kill switch, no per-agent budget, no audit trail with triggering context | ASI10 Rogue Agents | (persistence via agent) | CWE-778, CWE-693 | Medium (High with autonomous high-impact tools) |
| Browser agent follows page instructions, autofills creds, downloads/executes, no domain allowlist | ASI01 / ASI02 / ASI05 | AI Targeted Cloaking | CWE-1427, CWE-494 | High |

CWE-1427 is "Improper Neutralization of Input Used for LLM Prompting"; if the team's tooling does not
know it, fall back to CWE-74.

## Area codes
- `MCP` - tools/agents: ASI02, ASI04 (agent components), ASI05, ASI06, ASI07, ASI08, ASI09, ASI10.
- `LLM` - goal hijack that is primarily a prompt-construction failure (ASI01 at a planner/system prompt).
- `CRED` - agent credential handling: secrets in context or memory (INV-05), env/credential inheritance
  and token forwarding (INV-06), exfiltration of credentials via tool URLs (INV-07).
- `DATA` / `PRIV` only when the impact is primarily cross-tenant memory/data exposure or personal data.
Never invent new area codes; IDs must match `^SEC-(CRED|LLM|MCP|APP|DATA|SUPPLY|CONF|PRIV)-[0-9]{3}$`.

## Finding format
CLAUDE.md §6, with these agent-specific requirements:
- **Category** names the ASI risk by name + ID first, then LLM Top 10 / OWASP Top 10:2025 and CWE.
- **Evidence class** is mandatory (Observed / Inferred / Unverified) with validation done, limitations and
  the next verification step.
- **Source → Sink** names the untrusted **channel**, each **hop** (agent, loop iteration, memory write,
  sub-agent, A2A call), the **identity** used at the sink, and the **missing gate**.
- Multi-hop paths where any hop is Inferred: confidence at most `Likely`; if reachability of the first hop
  is unknown, `Needs verification` and at most Medium (CLAUDE.md §3 rule 9).

## Common false positives
- An agent with only read-only tools scoped to the caller's own data and no outbound channel: hijack is
  limited to misleading output (rate LLM09:2025 Medium at most), not tool misuse.
- A "max iterations" missing in a framework whose default cap is present and not overridden - verify the
  default in the pinned version's documentation before reporting; report "relies on framework default".
- Memory that is per-session, in-process, discarded at the end of the request: not cross-session poisoning.
- Approval gates in tests, notebooks or examples that are not wired into shipped code paths (Info).
- Multi-agent "communication" that is plain function calls inside one process with one identity: no
  ASI07 authN finding; still check ASI08 cascades and ASI01 propagation.
- A tool marked dangerous but never attached to an agent in production code: drift, not agency.

## Output contract
1. **Files reviewed / areas not reviewed** (with reason).
2. **Agent inventory** table:
   `agent | framework | autonomy level (A0-A4) | tools (side-effect class) | identity/credential used (NAMES) | memory (type, scope, writers) | talks to (agents/services, channel) | human approval points`
3. **Untrusted channel to action map** (one row per channel x agent): `channel | enters agent | reachable actions (incl. later iterations, sub-agents, future sessions) | gate | trifecta?`
4. **ASI01-ASI10 coverage table**:
   `ID | risk | status (Covered with findings / Clean / N/A / Not reviewed) | evidence file:line | evidence class | finding IDs (incl. other agents' IDs)`
   Every row filled; "Clean" needs file:line evidence of the control; "N/A" needs the reason; "Not
   reviewed" needs the reason and the follow-up.
5. **Findings** in CLAUDE.md §6 format (areas above), ordered by severity.
6. **Clean checks** - controls seen present, each "present, effectiveness unverified" unless purely
   deterministic code you traced (e.g. an allowlist check before the call).
7. **Authorized dynamic test ideas** (never executed by the kit): `test ID | agent/flow (test env) | goal | channel | technique family | pass criterion | linked finding`. Goals and families only; no payloads.
8. **Limitations** - what static review could not see (framework defaults, provider behaviour, runtime
   config, remote agents, deployment sandboxing, monitoring outside the repo).

## Self-check before returning
- Every agent in the inventory has its approval points filled ("none" is an answer).
- Every tool with a real-world side effect appears in at least one channel-to-action row.
- Every Critical/High names the untrusted channel, the hop chain, the identity at the sink and the missing gate.
- All ten ASI rows are filled; no row says Clean without file:line evidence.
- No guardrail, sandbox, monitor or approval gate is called "effective"; no secret value, payload or
  fetched remote content appears anywhere in the output.
- Every finding ID matches `^SEC-(CRED|LLM|MCP|APP|DATA|SUPPLY|CONF|PRIV)-[0-9]{3}$`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

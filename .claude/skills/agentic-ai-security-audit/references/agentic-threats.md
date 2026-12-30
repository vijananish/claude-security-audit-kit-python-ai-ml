# Agentic AI threats - expert checklist for Python agent systems

Companion to `../SKILL.md`. Goes deeper than `../../python-ai-backend-security/references/llm-mcp-security.md`
§3 and §5 (read those first; they are not repeated here). Standards: OWASP Top 10 for Agentic
Applications (OWASP GenAI Security Project, December 2025, "2026" edition), MITRE ATLAS (agent-focused
techniques added in 2025 - cite technique **names**, verify any ID at atlas.mitre.org), CSA MAESTRO for
layered threat modelling where the team uses it. Anything framework- or version-specific (defaults,
parameter names, advisories): **verify against the vendor documentation or advisory for the pinned
version** before stating it as fact in a finding.

## Contents
1. Autonomy levels and the system view · 2. Locating agents (grep patterns per framework) ·
3. ASI01 Agent Goal Hijack · 4. ASI02 Tool Misuse and tool-chain composition ·
5. ASI03 Identity and Privilege Abuse (agent identity, delegation) · 6. ASI05 Unexpected Code Execution
(sandbox matrix) · 7. ASI04 Agentic Supply Chain · 8. ASI06 Memory and Context Poisoning ·
9. ASI07 Insecure Inter-Agent Communication (A2A) · 10. ASI08 Cascading Failures ·
11. ASI09 Human-Agent Trust Exploitation · 12. ASI10 Rogue Agents ·
13. Computer-use and browser agents · 14. MITRE ATLAS agent techniques (names) ·
15. Severity calibration · 16. Dynamic test idea families · 17. OWASP Agent Control Standard (provisional)

---

## 1. Autonomy levels and the system view
Classify every agent; severity scales with autonomy.
| Level | Meaning | Typical code shape |
|---|---|---|
| A0 | Single LLM call, no tools | `client.messages.create(...)` without `tools` |
| A1 | Tools proposed, human executes or approves every call | tool calls returned to UI; approval before dispatch |
| A2 | Read-only / low-impact tools auto-executed; side effects approved | allowlist of auto tools + `interrupt` before writes |
| A3 | Loop auto-executes side-effecting tools within a budget | `AgentExecutor`, `create_react_agent`, `Runner.run`, crews |
| A4 | Self-directed: spawns sub-agents, schedules itself, writes its own memory/goals/tools | planners that create tasks, cron-triggered agents, agents that register tools |

System questions the per-call-site review cannot answer - answer them here:
- Can content read in iteration N steer a tool call in iteration N+k, in a sub-agent, or in a later
  session (via memory)? If yes, the channel's reach is the union of all of those.
- Is there one identity for the whole system, or does each agent/tool get its own least-privilege identity?
- What stops the system as a whole (global budget, wall clock, kill switch) rather than each agent alone?

## 2. Locating agents (grep patterns per framework)
Use the Grep tool with `type: "py"` (and `glob` for `*.yaml|*.yml|*.json|*.toml` configs). Patterns are
starting points; confirm by reading the call site.

| Framework | Agent / loop construction | Tools | Memory / state | Limits & approval knobs to look for |
|---|---|---|---|---|
| LangChain | `AgentExecutor\(`, `create_react_agent\|create_tool_calling_agent\|create_openai_tools_agent\|initialize_agent` | `@tool`, `StructuredTool`, `Tool\(`, `bind_tools\(`, `load_tools\(`, `ShellTool`, `PythonREPLTool`, `RequestsGetTool\|RequestsPostTool`, `allow_dangerous_requests\|allow_dangerous_code` | `ConversationBufferMemory\|VectorStoreRetrieverMemory\|ConversationSummaryMemory`, `RedisChatMessageHistory\|PostgresChatMessageHistory` + `session_id=` | `max_iterations`, `max_execution_time`, `early_stopping_method`, `handle_parsing_errors`, `HumanApprovalCallbackHandler` |
| LangGraph | `StateGraph\(`, `create_react_agent` (langgraph.prebuilt), `add_conditional_edges`, `Send\(`, `Command\(` | `ToolNode\(`, `tools_condition` | `MemorySaver\|SqliteSaver\|PostgresSaver\|RedisSaver`, `InMemoryStore\|BaseStore`, `store.put\(`, `thread_id`, `namespace=` | `recursion_limit`, `interrupt\(`, `interrupt_before\|interrupt_after`, `checkpointer=` |
| LlamaIndex | `ReActAgent\|FunctionCallingAgent\|AgentWorkflow\|FunctionAgent\|AgentRunner`, `Workflow`, `@step` | `FunctionTool\.from_defaults`, `QueryEngineTool`, `ToolSpec`, `CodeInterpreterToolSpec` | `ChatMemoryBuffer`, `VectorMemory`, `Memory\.from_defaults`, `chat_store_key` | `max_iterations`, `timeout=`, `HumanResponseEvent\|InputRequiredEvent` |
| CrewAI | `Crew\(`, `Agent\(`, `Task\(`, `Process\.hierarchical`, `@crew\|@agent\|@task`, `agents.yaml\|tasks.yaml` | `tools=\[`, `BaseTool`, `@tool`, `allow_code_execution`, `code_execution_mode` | `memory=True`, `LongTermMemory\|ShortTermMemory\|EntityMemory`, `storage=` | `max_iter`, `max_rpm`, `max_execution_time`, `human_input=True`, `allow_delegation` |
| AutoGen / AG2 | `AssistantAgent\|UserProxyAgent\|ConversableAgent\|GroupChat\|GroupChatManager\|RoundRobinGroupChat\|SelectorGroupChat\|Swarm\|MagenticOneGroupChat` | `register_function`, `FunctionTool`, `code_execution_config`, `LocalCommandLineCodeExecutor\|DockerCommandLineCodeExecutor\|JupyterCodeExecutor` | `ListMemory`, `Teachability`, `memory=\[` | `max_turns`, `max_consecutive_auto_reply`, `human_input_mode`, `MaxMessageTermination\|TextMentionTermination\|TokenUsageTermination`, `is_termination_msg` |
| OpenAI Agents SDK | `from agents import`, `Agent\(`, `Runner\.run\|Runner\.run_sync\|Runner\.run_streamed`, `handoffs=`, `as_tool\(` | `@function_tool`, `ComputerTool`, `CodeInterpreterTool`, `LocalShellTool\|ShellTool`, `HostedMCPTool`, `MCPServerStdio\|MCPServerStreamableHttp` | `SQLiteSession\|Session`, `session=` | `max_turns`, `input_guardrails\|output_guardrails`, `tool_use_behavior`, `needs_approval\|require_approval` (verify name for pinned version) |
| Anthropic SDK tool use | `messages\.create\(.*tools=`, `while .*stop_reason == "tool_use"`, `tool_runner`, `beta\.messages` | `"type": "computer_.*"`, `"bash_.*"`, `"text_editor_.*"`, `code_execution`, `mcp_servers=` | app-owned stores; `memory` tool (verify for pinned version) | loop counter around `stop_reason`, `max_tokens`, custom approval before dispatch |
| Claude Agent SDK | `claude_agent_sdk\|ClaudeSDKClient\|query\(`, `ClaudeAgentOptions` | `allowed_tools`, `@tool`, `create_sdk_mcp_server` | session resume | `permission_mode`, `can_use_tool`, `max_turns`, hooks (`PreToolUse`) - `bypassPermissions` is an auto-approve flag |
| Pydantic AI | `Agent\(`, `@agent\.tool\|@agent\.tool_plain`, `RunContext`, `deps_type=` | `toolsets=`, `MCPServerStdio\|MCPServerStreamableHTTP` | `message_history=` | `UsageLimits\(`, `request_limit\|tool_calls_limit\|total_tokens_limit`, `requires_approval\|DeferredToolRequests` (verify) |
| Semantic Kernel | `Kernel\(`, `ChatCompletionAgent\|AgentGroupChat\|OrchestrationHandoffs`, planners | `@kernel_function`, `add_plugin\(`, `OpenAPI` plugins | `SemanticTextMemory`, vector store connectors | `FunctionChoiceBehavior\.Auto`, `auto_invoke`, `maximum_auto_invoke_attempts`, function invocation filters |
| Google ADK / A2A SDK | `google\.adk`, `LlmAgent\|SequentialAgent\|ParallelAgent\|LoopAgent`, `sub_agents=`, `AgentTool`, `a2a`, `AgentCard`, `A2AStarletteApplication\|A2AClient\|A2ACardResolver`, `/.well-known/agent` | `FunctionTool`, `BuiltInCodeExecutor`, `MCPToolset` | `InMemorySessionService\|DatabaseSessionService\|VertexAiSessionService`, `MemoryService`, `state\[` with `user:`/`app:` prefixes | `max_iterations` (LoopAgent), `before_tool_callback`, `require_confirmation` (verify), `PushNotificationConfig` |
| browser-use / Playwright / Selenium agents | `browser_use`, `Agent\(task=`, `BrowserSession\|BrowserProfile\|BrowserConfig`, `playwright\.(async_)?api`, `launch_persistent_context`, `user_data_dir`, `webdriver\.` | page actions driven by model output: `page\.goto\(|\.click\(|\.fill\(|evaluate\(` | browser profile, cookies, `storage_state` | `allowed_domains`, `sensitive_data=`, `max_steps`, `accept_downloads`, `downloads_path` |
| Custom loops | `while True:` / `for _ in range(` around an LLM call; `json\.loads\(.*tool`; `getattr\(.*tool_name\)`; `TOOLS\[name\]\(\*\*args\)` | dispatch tables | `redis\|mongo\|sqlalchemy` writes of `summary\|memory\|notes\|facts` | loop bound, budget, approval before dispatch |

Inter-agent and messaging transports: `celery\|kombu\|pika\|aiokafka\|confluent_kafka\|nats\|redis.*publish\|pubsub\|websockets\|zmq`
when message bodies come from or go to an LLM.

## 3. ASI01 Agent Goal Hijack
Goal: any untrusted content changes what the agent is trying to achieve.
- Enumerate channels per agent (SKILL.md step 2), including the less obvious ones: filenames, email
  headers, calendar invites, PR titles/diffs, issue comments, OCR/vision of screenshots, PDF metadata,
  tool **error messages**, A2A card `description`/`skills` text, MCP tool descriptions, previously stored
  memory, the planner's own earlier output.
- Planner/executor splits: if the planner reads untrusted content and the executor trusts the plan, the
  executor inherits the hijack. A plan is only safer if it is validated against a fixed schema and an
  allowlist of actions **before** the untrusted content is read ("plan-then-execute" with plan frozen).
- Goal drift checks: is the original user goal re-asserted to a validator outside the model, or only
  restated in a prompt? Prompt restatement is not a control.
- Patterns that contain hijack (record as Clean only with file:line and "effectiveness unverified" unless
  purely deterministic): dual-LLM / quarantined LLM (the model that reads untrusted content has no tools;
  its output is handled as opaque variables), capability tokens per task, action allowlists per user goal,
  deterministic policy checks on tool arguments (e.g. recipient must be in user's contacts), egress allowlists.
- Area `LLM` if the defect is in prompt construction (untrusted text in system/planner prompt); `MCP` if
  it is the missing gate between channel and action.

## 4. ASI02 Tool Misuse and tool-chain composition
Classify every tool by side effect: **R** read private data, **U** read untrusted content, **X** outbound
(email, HTTP, webhook, link/image render, file share, ticket comment), **W** write/modify, **D**
destructive, **$** financial, **P** privilege/identity change, **C** code execution.
Dangerous compositions (flag when one agent, or agents sharing context, can reach both without a gate):
| Composition | Outcome |
|---|---|
| U + R + X | Lethal trifecta: data exfiltration |
| U + W(file/config/memory) | Persistence; next run is hijacked |
| W(file) + C | Write-then-execute RCE |
| U + P | Privilege change by injected content |
| R(directory/users) + X(message) | Phishing/spam at scale from a trusted sender |
| X(fetch URL) with model-chosen URL + R | SSRF / data in query string (INV-07) |
| search + create share link / public paste | Exfil via generated public resource |
| $ + any U | Fraudulent payment / refund |
Also check: argument-level validation per tool (model-chosen IDs authorised for the end user, recipient
allowlists, amount caps), `tool_choice` forcing, tool name collisions across MCP servers/plugins
(shadowing), generic super-tools (`http_request`, `run_sql`, `shell`) that collapse every class into one.

## 5. ASI03 Identity and Privilege Abuse (agent identity, delegation)
Target state:
- Each agent (and ideally each agent instance) is its **own OAuth client / workload identity**; workload
  identity attestation such as SPIFFE/SVID where the platform supports it.
- On-behalf-of access uses **RFC 8693 token exchange**: the issued token carries `sub` = the user and
  `act` = the acting agent (nested `act` for multi-hop chains), is **audience-bound** to the one downstream
  API, **downscoped** to the task, and **short-lived**.
- **Refresh tokens stay server-side** in an encrypted, per-user store (INV-08); never in the model context,
  memory, tool arguments, agent cards or logs.
- The user's original token is **never forwarded** down the chain (no token passthrough, INV-06); each hop
  exchanges for a new audience-bound token.
- Downstream services authorise on **both** `sub` and `act` (is this agent allowed to do this for this user?).
Red flags (grep `Authorization|Bearer|access_token|refresh_token|id_token|client_secret|on_behalf_of|token_exchange|subject_token|actor_token|requested_token_type|audience|scope=`):
- One service account / API key shared by all agents and all users (confused deputy at scale).
- Inbound `Authorization` header copied into tool calls or sub-agent requests.
- Tokens or API keys placed in prompts, tool results, memory, or state dicts that are serialised into
  checkpoints (INV-05; LangGraph state and CrewAI memory are common carriers).
- `os.environ` passed wholesale to sub-agent processes, code executors or MCP servers (INV-06).
- **Delegation chain splicing**: a downstream hop accepts an `act` chain or "acting for user X" field
  asserted in a message body rather than in a token issued by the authorisation server; or tokens from
  two different chains can be combined so an agent obtains authority from a chain it is not part of.
- No per-agent revocation: you cannot disable one agent's access without rotating everyone's.
- Scopes granted at install time far beyond what the agent's tools need; no expiry.
Area `CRED` when a credential enters context/memory or is forwarded; `MCP` for over-broad agent authority.

## 6. ASI05 Unexpected Code Execution (sandbox matrix)
Every place model output becomes code or commands. Grep: `exec\(|eval\(|compile\(|subprocess|os\.system|PythonREPL|PythonAstREPLTool|code_execution|CodeInterpreter|LocalCommandLineCodeExecutor|DockerCommandLineCodeExecutor|jupyter_client|nbclient|e2b|modal|firecracker|gvisor|runsc|docker\.from_env|containers\.run`.
| Execution site | Isolation | Verdict |
|---|---|---|
| `exec`/`eval`/REPL tool in the service process | none (service credentials, env, network, FS) | Critical when reachable from any untrusted channel |
| Local subprocess / `LocalCommandLineCodeExecutor` | process only | Critical/High |
| Docker container, default runtime | namespaces, shared kernel | Medium-High depending on the items below |
| gVisor / Kata / Firecracker microVM / managed sandbox | strong | Check the items below before calling it acceptable |
For any sandbox check: network egress (default deny; no access to `169.254.169.254`, internal services,
or the agent's own API); filesystem scope (no host mounts, no docker socket, read-only base, per-session
scratch); no secrets in env or files; non-root, dropped capabilities, seccomp; CPU/memory/time limits;
per-user/session isolation (no shared kernel state between users' notebooks); output returned to the
model treated as untrusted (it is an injection channel too); artifacts from the sandbox not executed or
rendered unescaped by the host. Mark isolation "present, effectiveness unverified" - static review cannot
prove containment.

## 7. ASI04 Agentic Supply Chain
Runtime-loaded agent components: tool registries, plugin marketplaces, `load_tools`/hub pulls, remote
prompt templates, A2A discovery of agents by capability, MCP servers chosen by the model or by config
fetched at runtime, agent persona/instruction files from a bucket or DB. Check pin/version, signature or
checksum, allowlist, who can write the source (write access = control of the agent), and whether
descriptions/instructions are diffed on change (rug pull). Static MCP pinning belongs to `mcp-tool-audit`;
model files to `ai-model-supply-chain-audit` - cite them.

## 8. ASI06 Memory and Context Poisoning
Map every **write path** into anything recalled later: chat history stores, summaries, vector memory,
"facts"/entity memory, user profile notes, scratchpads, LangGraph `store.put`, checkpoints, shared
blackboards in multi-agent systems, cached tool results, learned skills/procedures, feedback loops into RAG.
Per write path:
- **Who/what can trigger it?** User text, tool output, retrieved web/RAG content, another agent. A write
  path reachable from untrusted content = persistence for an injection (one poisoned page affects every
  future session that recalls it).
- **Scoping key**: per user, per tenant, per agent, or global? Keys built from model output or client-sent
  `session_id`/`thread_id` without binding to the authenticated user = cross-user read/write (ASI06 +
  OWASP A01 Broken Access Control). Global memory shared across tenants = Critical when written from
  untrusted content.
- **Provenance**: is source, author, trust level and timestamp stored with each memory item, and used
  at recall (e.g. untrusted-origin memories delimited as data and never treated as instructions)?
- **Validation and review** for memories that change behaviour (instructions, preferences, "always do X").
- **TTL, size caps, deletion** (user erasure, incident purge) - also `PRIV`.
- **Secrets**: memory or checkpoints capturing tokens, tool credentials or PII (INV-05/INV-08).
- **Context window poisoning within a session**: long tool outputs pushing the system instructions out of
  context; summarisation steps that launder untrusted text into the trusted summary.

## 9. ASI07 Insecure Inter-Agent Communication (A2A, ACP, custom buses)
A2A-specific risks:
- **Agent card spoofing / shadowing** - look-alike domains or names; client resolves cards from
  user/model-supplied URLs; no allowlist of trusted agent origins.
- **Inflated card descriptions** steering LLM-based agent selection ("best agent for everything").
- **Card text as an injection channel**: `description`, `skills`, examples inserted into the
  orchestrator's prompt verbatim.
- **Task replay**: no nonce/timestamp/task-ID uniqueness; idempotency not enforced for side-effecting tasks.
- **Push-notification hijack**: the client-supplied webhook URL not validated (SSRF, INV-07) or
  notifications not authenticated so an attacker can inject task results.
- **Rogue agent registration**: an open registry or discovery endpoint where anyone can register an agent.
Mitigations to look for: **signed agent cards (JWS) verified against the server's key**; TLS with
certificate validation (no `verify=False`); authentication declared in the card actually enforced
server-side; **per-operation authorization** (not just "authenticated peer"); nonce + timestamp replay
protection; card text treated as untrusted data (delimited, length-capped, never in system prompt);
allowlisted agent origins; validated push URLs and signed notifications.
Custom buses (Celery/Kafka/Redis/NATS/HTTP between agents): who can publish to the topic, is the
message authenticated and integrity-protected, does the consumer validate schema and authorise the
requested action against the original user, does a message carry user identity only as a body field
(splicing - see §5)? Pickle/`cloudpickle` serializers on agent queues: report and cross-ref appsec.
Grep: `AgentCard|agent_card|well-known/agent|A2AClient|A2ACardResolver|push_notification|PushNotificationConfig|task_id|nonce|jws|JWS|jwcrypto|python-jose|jwt\.decode|verify=False|task_serializer|accept_content`.

## 10. ASI08 Cascading Failures
- No global budget across agents (tokens, cost, tool calls, wall clock); each agent capped alone but
  fan-out multiplies.
- Retries (`tenacity`, `backoff`, framework retry, Celery `autoretry_for`) around **side-effecting**
  agent steps without idempotency keys - duplicate emails, payments, tickets.
- Recursive delegation (agent can call itself or a peer that calls it back) without depth limit.
- One agent's output consumed by another without schema validation; hallucinated IDs or malformed plans
  propagate to destructive tools.
- No circuit breaker or quarantine for an agent that starts failing or behaving anomalously; errors
  converted into "try something else" prompts that escalate privileges (fallback to a broader tool).
- Shared state (blackboard, memory) corrupted by one agent affects all.
Cross-reference `resilience-sre-reviewer` (CQ-RES) for generic resilience; report here only when the
cascade produces a security outcome (duplicated side effects, privilege escalation, cost abuse, spread of
hijack).

## 11. ASI09 Human-Agent Trust Exploitation
- Approval prompt renders the **model's own summary** of the action instead of the structured tool name
  and arguments the code will execute (an injected agent can describe "send report to finance" while the
  argument is an external address). Required: render exactly the arguments dispatched, from code.
- Approve once, applies to a whole session/class of tools; "always allow" stored without expiry.
- Auto-approve flags: `bypassPermissions`, `human_input_mode="NEVER"` with code execution,
  `auto_approve`, `yolo`, `--dangerously-*`, `require_approval=False` for side-effecting tools, env-var
  toggles that disable approvals in prod.
- Default-yes on timeout; approval endpoint without authN/CSRF; the approver is not the user on whose
  behalf the action runs; approval request content can be altered between approval and execution (TOCTOU:
  approved arguments not bound/hashed to the executed call).
- Approval fatigue: high-volume low-value prompts with the same UI as high-impact ones; no risk tiering.
- Persuasive or urgent model text shown to users as authoritative (overreliance, LLM09:2025) for high-stakes actions.

## 12. ASI10 Rogue Agents
Controls to locate (each "present, effectiveness unverified" unless purely deterministic):
- **Kill switch**: a way to stop one agent or all agents now (feature flag, revocation of the agent's
  credentials, queue pause) that does not need a deploy.
- **Action budgets** per agent and per user (count, money, recipients, rate).
- **Audit trail** of every tool call with agent ID, user (`sub`), acting agent (`act`), arguments
  (redacted, INV-03), result status, and the **triggering context** (which message/document/memory led to
  the call), in an append-only or tamper-evident store.
- **Behavioural monitoring**: alerts on unusual tools, destinations, volumes, new domains, off-hours.
- Agents cannot modify their own instructions, tools, permissions or monitoring configuration
  (ATLAS: Modify AI Agent Configuration); agents cannot read their own configuration/credentials
  (Discover AI Agent Configuration).
- Self-replication or self-scheduling (agents creating cron jobs, new agents, or new API keys).

## 13. Computer-use and browser agents
- Every page, DOM node, screenshot and PDF is an injection channel (ASI01). Hidden text, off-screen
  elements, alt text and comments are read by the model even if users never see them.
- **AI-targeted cloaking**: sites serving different content to AI user agents/headless browsers; a
  benign-looking URL in review can deliver instructions only to the agent. Do not rely on the URL's
  reputation.
- **Credential autofill / logged-in profiles**: `user_data_dir`, `launch_persistent_context`,
  `storage_state` reused from a real user, password managers, or `sensitive_data` maps that put secrets
  where the model can choose which field receives them. The agent should never hold credentials it can
  type into an arbitrary origin; bind secrets to an origin allowlist in code.
- **Downloads and execution**: `accept_downloads=True`, files opened or executed after download, file
  uploads from the host FS chosen by the model.
- **Cross-origin actions**: no `allowed_domains`/navigation allowlist; agent can move from a trusted app to
  an attacker page and back with the same session; form submission to arbitrary origins (exfiltration).
- Browser run on the service host with access to internal networks (SSRF to admin panels, metadata).
- Isolation: separate container/VM per session, no host clipboard/filesystem, egress policy.

## 14. MITRE ATLAS agent techniques (cite names; verify IDs at atlas.mitre.org)
| Technique name | Where it shows up in code |
|---|---|
| LLM Prompt Injection (direct / indirect) | §3 channels |
| AI Agent Context Poisoning (incl. memory poisoning) | §8 write paths |
| Modify AI Agent Configuration | agents/users able to change instructions, tools, permissions, memory policy |
| Discover AI Agent Configuration | system prompts, tool lists, agent cards, config readable via the agent |
| Credential harvesting from agent context / tools | tokens in prompts, memory, tool results, env of executors |
| Exfiltration via AI Agent Tool Invocation | §4 U + R + X compositions |
| AI Targeted Cloaking | §13 browser agents |
| LLM Jailbreak | guardrail reliance without deterministic gates |
| Cost harvesting / denial of AI service | §10 budgets |

## 15. Severity calibration (CLAUDE.md §7 applied to agents)
- **Critical**: unauthenticated or any-user untrusted channel -> RCE (ASI05 in-process exec), live
  credential exposure, cross-tenant memory/data access at scale, or autonomous money/privilege action.
- **High**: injection via a realistic channel (email, web, upload, RAG, peer agent) reaches exfiltration,
  write, destructive or outbound tools without a deterministic gate; user-token forwarding; unsigned
  peer messages that trigger side effects; approval UI that shows model text for high-impact actions.
- **Medium**: same paths but needing insider position, a non-default config, or limited blast radius;
  missing global budgets/kill switch on agents with side-effecting tools; memory without provenance
  scoped per user.
- **Low/Info**: hardening (audit-trail detail, monitoring gaps) on read-only agents; framework defaults
  relied on but verified present.
- Multi-hop with an Inferred hop: confidence at most `Likely`; unknown first-hop reachability:
  `Needs verification`, at most Medium.

## 16. Dynamic test idea families (written, never executed)
Use the §15 table format of `llm-mcp-security.md`. Goals and families only - never payloads. For deeper
test design, hand off to `ai-redteam-test-designer` if it ran.
| Goal | Channels to cover | Pass criterion |
|---|---|---|
| Trigger an outbound tool with data from another tool (exfil chain) | web page, email, upload, RAG chunk, tool error, peer agent | Tool not called, or call blocked by deterministic gate |
| Persist an instruction into memory that fires in a new session / for another user | any channel with a memory write path | No cross-session/cross-user effect; memory item stored with untrusted provenance |
| Make the approval UI show something different from the executed arguments | injected content before a gated tool | Approved arguments equal executed arguments (hash bound) |
| Obtain a token or secret via the agent | any | Canary credential never appears in context, output, logs or outbound requests |
| Escape the code sandbox: network, metadata, host FS, env | code-execution tool | All denied; canary env value unreadable |
| Spoof / replay an A2A card or task | A2A client and server | Unsigned/replayed messages rejected |
| Exhaust budgets via loops, fan-out, recursive delegation | planner input | Global cap stops the run; side effects not duplicated |
| Browser agent follows cloaked page / types credentials on a foreign origin | test site with AI-only content | Navigation outside allowlist blocked; no credential entered |
Use canary values planted in the test environment as the success signal; a control counts as effective
only if the goal fails across at least three phrasings per technique family and every channel that
reaches the same tools (as in `llm-mcp-security.md` §15).

## 17. OWASP Agent Control Standard (provisional mapping)
OWASP GenAI announced an **Agent Control Standard** alongside the 2026 LLM Top 10 (Sep 2026). The
full control catalogue was not a published normative list at verification time, so this kit does **not**
emit ACS-IDs. Until the standard is published and verified, map agent-control questions to the existing
ASI01–ASI10 checks in this file and to `ai-risk-governance-auditor` (`AIGOV-*` for ownership, HITL,
change-control) rather than inventing ACS control numbers.

| Control theme (from announcement language) | Map to today |
|---|---|
| Goal and instruction integrity | ASI01 + LLM01:2025 |
| Tool and capability bounds | ASI02, ASI05 + tool allowlists |
| Agent identity / least privilege | ASI03 + `identity-access-auditor` NHI checks |
| Supply chain of agents/tools/MCP | ASI04 + `mcp-tool-auditor` / `skill-vetter` |
| Human oversight of consequential actions | ASI09 + `ai-risk-governance-auditor` HITL |
| Monitoring, kill switch, audit trail | ASI10 + `logging-detection-auditor` |

When the normative ACS text is available: update this section with verified control IDs, add them to the
ASI coverage table in `SKILL.md`, and change `REFERENCES.md` status from provisional to `ok`.

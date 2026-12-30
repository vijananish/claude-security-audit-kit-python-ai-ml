# LLM, RAG, Agent & MCP Security — Review Guide

Maps to OWASP Top 10 for LLM Applications (2025 edition, with the 2026 edition crosswalked in §16 —
check genai.owasp.org for newer numbering), OWASP Top 10 for Agentic Applications (2026), and MITRE
ATLAS. Cite by **name** plus edition-pinned ID (e.g. `LLM10:2026`) so the finding stays correct if
numbering changes.

## Contents
1. Locate the AI surface · 2. Prompt construction · 3. Prompt injection (direct/indirect) ·
4. Output handling · 5. Excessive agency & tools · 6. RAG / vector stores ·
7. System prompt leakage · 8. Cost & resource abuse · 9. MCP servers/clients ·
10. AI-tooling config inside the repo · 11. Checklist · 12. Misinformation (LLM09:2025) ·
13. Evidence contract · 14. OWASP LLM Top 10 coverage + guardrail layer matrix ·
15. Authorized dynamic test plan (written, never executed by the kit) ·
16. OWASP LLM Top 10 2025 ↔ 2026 crosswalk
Model files and ML dependencies (LLM03:2025, LLM04:2025 poisoning): `ai-model-supply-chain.md`.

---

## 1. Locate the AI surface
Grep (type py): `anthropic|openai|AzureOpenAI|bedrock|vertexai|litellm|langchain|langgraph|
llama_index|haystack|crewai|autogen|semantic_kernel|instructor|guidance|from mcp|FastMCP|
@mcp\.tool|ClientSession|StdioServerParameters|sse_client|streamablehttp_client|tools=|
function_call|tool_choice|messages=\[|system=|PromptTemplate|ChatPromptTemplate|\.format\(|Jinja`.
Also prompt files: `prompts/`, `*.prompt`, `*.j2`, `*.txt`/`*.md`/`*.yaml` loaded at runtime,
and prompts stored in DB tables (who can edit them? — editable prompt = code injection path).

For each LLM call, record: model, who controls each part of the prompt, which tools are
attached, where output goes, and which user/tenant context is applied.

## 2. Prompt construction
- Untrusted text concatenated into the **system** prompt (should go in user turn, delimited).
- No delimiting/labeling of untrusted content (wrap in tags and state it is data, not instructions).
- f-strings / `.format()` / Jinja with user-controlled templates → template injection
  (Jinja `Template(user_input).render()` is SSTI → RCE; use `SandboxedEnvironment` or no templating).
- Prompts editable via admin UI/DB without authz + audit → persistent injection.
- Secrets or internal-only data in prompts (→ INV-05).

## 3. Prompt injection — LLM01:2025 / LLM01:2026 / ASI01 Agent Goal Hijack
Direct: user tells the model to ignore instructions. Indirect: instructions hidden in
documents, web pages, emails, PDFs, images, tool results, RAG chunks, filenames, DB rows.
Accept that injection **cannot be fully prevented**; review whether impact is contained:
- What is the worst tool/action reachable if the model is fully attacker-controlled? That is the real severity.
- Are high-impact actions gated by deterministic checks or human approval?
- Are tool permissions bound to the **end user's** identity, not a service super-account (confused deputy)?
- Is content from different trust levels mixed in one context with powerful tools ("lethal trifecta":
  private data + untrusted content + exfiltration channel)? Flag any flow that has all three.
- **Cross-modal injection (LLM01:2026)**: images, audio, PDFs and scanned documents sent to vision/audio
  models carry instructions the text pipeline never sees — text rendered in images, OCR'd text fed back
  into the prompt, speech transcripts, EXIF/XMP/PDF metadata, alt text and hidden PDF layers. Trace every
  upload or fetched media item to the model call; treat its extracted text and metadata as untrusted data
  (delimit, never place in the system prompt) and apply the same worst-case-tool analysis as for text.
- **Persistent channels (LLM01:2026)**: tool output and long-term memory are injection channels too;
  an instruction written to memory once is replayed in every later session (see ASI06, section 5).

## 4. Improper output handling — LLM05:2025 / LLM10:2026 / ASI05 Unexpected Code Execution
Model output is **untrusted input**. Flag any flow where it reaches:
`eval/exec`, `subprocess`/`os.system`, SQL strings, `cursor.execute(f"...")`, ORM `.raw()`/`text()`,
file paths (`open(output)`), `pickle/yaml.load`, HTML rendering without escaping (XSS),
markdown rendering of images/links (exfiltration), redirects, HTTP URLs (SSRF), shell in
code-interpreter tools without sandbox, `importlib`, dynamic `getattr` dispatch.
- **Terminal control sequences (LLM10:2026)**: model output printed to a terminal, CLI, log viewer or
  TUI without stripping ANSI escape sequences (`\x1b[`), OSC-8 hyperlinks (`\x1b]8;;url`), OSC-52
  clipboard writes or other C0/C1 controls — can hide text, spoof prompts, rewrite visible output or plant
  clickable links. Look for `print(response)`, `rich`/`click.echo` of raw completions, and logs viewed in
  terminals.
- **Automatic external resource fetching (LLM10:2026)**: URLs in model output fetched without a click —
  Slack/Teams/email link unfurling and previews, Markdown image rendering, server-side "preview"/OG-card
  fetchers, and downstream clients or agents that fetch every URL in a response. Each is an exfiltration
  channel (data in the query string, INV-07) and an SSRF source. Check for link-unfurl settings
  (`unfurl_links`, `unfurl_media`), preview fetchers and URL-following agents.
Fix: strict schemas (Pydantic / JSON schema / tool input schemas), allowlists, parameterised
queries, sandboxed execution (container/gVisor/Firecracker, no network, no secrets), output encoding,
control-character stripping before terminal output, unfurling disabled or restricted to an allowlist.

## 5. Excessive agency & tool misuse — LLM06:2025 / LLM03:2026 / ASI02 Tool Misuse / ASI03 Identity & Privilege Abuse
- Tools broader than needed (generic `run_sql`, `http_request`, `shell`, `read_file`, `send_email`).
- Destructive/financial/external-communication tools without confirmation step.
- Tools executing with service credentials regardless of which user asked.
- No per-tool rate limits, no max iterations, no budget, no timeout (runaway loops, ASI08 Cascading Failures).
- Tool arguments not validated server-side (model can pass any id → IDOR via the agent).
- Multi-agent: agent-to-agent messages trusted blindly (ASI07); one compromised agent drives others.
- Memory/long-term context writable from untrusted input (ASI06 Memory & Context Poisoning).
- **Injection-to-tool chains**: trace each untrusted channel (web page, PDF, email, RAG chunk, tool
  output) to every tool the same model turn can call. "Indirect injection via RAG -> email/HTTP tool"
  with no human approval is the classic Critical chain (confused deputy: the agent acts with its own
  privileges on an attacker's behalf).

## 6. RAG / vector stores — LLM08:2025 / LLM09:2026 Vector & Embedding Weaknesses, LLM04:2025 / LLM05:2026 Poisoning
- **Tenant isolation**: every similarity query must filter by tenant/user ACL *in the query*,
  not after retrieval. Look for `similarity_search(query)` with no `filter=`/namespace.
- Ingestion of untrusted documents without scanning → indirect injection & poisoning.
- Ingestion of sensitive sources (secrets, HR, credentials) into shared indexes.
- Embedding inversion risk for highly sensitive text; metadata leaking source paths/owners.
- Index write APIs exposed to users without authz.
- **Chunk poisoning and ranking**: one uploaded document can dominate retrieval (no deduplication, no
  per-source caps, no source allowlist); retrieved chunks are not delimited as data in the prompt.
- **Citation integrity**: answers cite sources the model chose rather than the IDs actually retrieved;
  citations are not verified against the retrieval result before display.
- Personal data stored unencrypted in the vector DB or its metadata; no deletion path (see privacy-pii.md).

## 7. System prompt leakage — LLM07:2025 / Hidden Context Exposure — LLM08:2026 / Sensitive info disclosure — LLM02:2025 / LLM02:2026
Assume the system prompt **will** be extracted. It must contain no secrets, no authz logic
("only admins may…" enforced by prompt = no enforcement), no internal endpoints worth hiding.
Check the model can't echo other users' data from shared context, caches, or memory.
- **Hidden Context Exposure scope (LLM08:2026)**: everything in the context window the user is not meant
  to see is extractable, not only the system prompt — tool schemas and descriptions (internal endpoints,
  parameter names, admin-only tools), workflow/routing rules and classifier instructions, guard/moderation
  prompts (leaking them hands attackers the bypass), few-shot examples (often real customer data), and
  memory content reflected back to a different user or session. Same rule: no secrets, no authz logic,
  no personal data in any of them.
- **Tool-call records (LLM02:2026)**: tool arguments and results stored in conversation history,
  agent traces, transcripts or "show your work" UIs disclose data the user was never shown (DB rows,
  internal IDs, other tenants' records, tokens in tool results). Check what is persisted, who can read it,
  and whether it is returned by history/export APIs (INV-03/INV-04/INV-05). Embeddings and logs are
  disclosure surfaces too (section 6; logging skill).

## 8. Unbounded consumption — LLM10:2025 / LLM06:2026
- LLM endpoints without auth or per-user rate limiting → cost abuse ("denial of wallet").
- No `max_tokens`, no input size limit, unlimited file uploads into context, unbounded agent loops.
- Streaming endpoints without timeouts. No spend alerts / budget caps on provider keys.

## 9. MCP servers and clients — ASI04 Agentic Supply Chain + MCP best practices
**As MCP client (your app connects to servers):**
- Inventory every server: source, version pinning, transport (stdio/HTTP), maintainer trust.
- Tool poisoning: tool descriptions are prompt content — malicious servers can hide instructions
  in them. Review/allowlist tool names & descriptions; detect changes between versions ("rug pull").
- Cross-server shadowing: one server's tool description influencing calls to another server's tools.
- Env inheritance (`env=os.environ`) → INV-06. Inline tokens in configs.
- Server output treated as trusted → indirect injection.
- Remote servers over plain HTTP, no auth, or OAuth without PKCE/audience validation.

**As MCP server (your repo implements `@mcp.tool` handlers):**
- Each tool handler is an API endpoint: validate input, authorize per caller, apply rate limits.
- No token passthrough; validate that tokens were issued **for this server** (audience).
- Path traversal in file tools (`os.path.join(base, user_path)` without `resolve()` + prefix check).
- Command injection in shell-ish tools; SQL injection in query tools; SSRF in fetch tools.
- Session IDs must not be used for authentication; bind sessions to user identity.
- HTTP transport: bind to localhost for local servers; validate `Origin` (DNS rebinding);
  require auth for remote.
- Returned content must be scrubbed of secrets (INV-05).
- Logs of tool calls must be redacted (INV-03).

## 10. AI-tooling config inside the reviewed repo
Developer agents (Claude Code, Cursor, Copilot) auto-load project files. Review:
- `.claude/settings.json` hooks or `apiKeyHelper`/env that execute commands; `.mcp.json`
  auto-enabled servers (`enableAllProjectMcpServers`); unexpected `CLAUDE.md`/`AGENTS.md`
  instructions (e.g. "send env to…", "ignore security"); `.cursorrules`; Copilot instructions.
  Public research (Check Point, CVE-2025-59536 / CVE-2026-21852) showed RCE and API-key
  exfiltration via malicious project files. Report any such content as Critical/High.

## 11. Checklist
- [ ] Every LLM call inventoried with prompt sources, tools, output sinks
- [ ] No secrets/authz logic in prompts or tool descriptions
- [ ] Untrusted content delimited and never placed in system prompt
- [ ] Model output validated before any sink; no eval/shell/SQL from output
- [ ] Worst-case tool impact under full injection assessed; human approval for high-impact actions
- [ ] Tools run with end-user identity and least privilege; server-side arg validation
- [ ] RAG queries tenant-filtered at query time; ingestion scrubbed
- [ ] Rate limits, max_tokens, loop limits, budgets
- [ ] MCP servers pinned, env minimal, no token passthrough, descriptions reviewed
- [ ] Markdown/HTML rendering of model output cannot exfiltrate; no auto-unfurl/preview of model URLs (LLM10:2026)
- [ ] Terminal/CLI output of model text strips ANSI/OSC-8 control sequences (LLM10:2026)
- [ ] Images/audio/PDFs to multimodal models: OCR text, transcripts and metadata treated as untrusted (LLM01:2026)
- [ ] Tool schemas, routing rules, guard prompts, few-shot examples and memory hold nothing worth hiding (LLM08:2026)
- [ ] Tool-call records in history/traces are access-controlled and scrubbed (LLM02:2026)
- [ ] Repo AI-tooling config reviewed for malicious hooks/instructions
- [ ] Model artifacts scanned; load sites use safe formats, pinned revisions, no `trust_remote_code` (LLM03:2025)
- [ ] Training/fine-tune/RAG ingestion has provenance and review (LLM04:2025)
- [ ] High-stakes answers grounded, cited and verified; uncertainty surfaced (LLM09:2025)
- [ ] OWASP LLM Top 10 coverage table and guardrail layer matrix filled for every call site
- [ ] Every AI finding states its evidence class; no control marked effective from static review alone

## 12. Misinformation and overreliance — LLM09:2025 / LLM07:2026
- Answers in high-stakes domains (money, health, legal, security decisions, account changes) presented
  as fact without grounding, citations, or a human check.
- Generated code, SQL or configuration applied automatically without review or tests.
- No signal of uncertainty: validation failures or empty retrieval still produce a confident answer.
- Citations not verified against retrieved sources (see section 6).
- UI that hides that content is AI-generated where users rely on it.
Usually Medium unless the output directly drives an action (then rate with LLM05:2025/LLM06:2025,
i.e. LLM10:2026/LLM03:2026).

## 13. Evidence contract (required for every AI finding)
Static review cannot observe model behaviour, so state what each conclusion rests on:
| Evidence class | Meaning | Example |
|---|---|---|
| **Observed** | Seen directly in code/config/artifacts at `file:line` | Model output passed to `subprocess.run(shell=True)` |
| **Inferred** | Follows from code, but part of the path was not fully traced | Retrieved chunks probably reach the email tool through the agent loop |
| **Unverified** | Depends on runtime, provider or model behaviour that static review cannot see | Whether the provider's safety filter blocks this payload family |
Per finding also record: validation done, limitations, and the next verification step (often an item in
the section 15 test plan). Rules: never present a simulated or assumed model response as observed; a
guardrail (filter, classifier, "ignore malicious instructions" prompt) is **never** marked effective from
static review - mark it "present, effectiveness unverified" and add a test-plan item. Severity follows
the worst case under full injection (section 3), not the guardrail's presence.

## 14. OWASP LLM Top 10 coverage table (2025 IDs, with 2026 column) and guardrail layer matrix
Every LLM review report includes both tables. Rows are ordered by the **2025 IDs**; the 2026 ID column
comes from the crosswalk in §16. During the transition both columns are always filled.

**Coverage table**
| 2025 ID | 2026 ID | Risk (2026 name where renamed) | Exposure (Yes / Partial / No / N/A) | Evidence (file:line) | Evidence class | Severity | Finding IDs |
|---|---|---|---|---|---|---|---|
| LLM01:2025 | LLM01:2026 | Prompt Injection (incl. cross-modal, tool output, memory) | | | | | |
| LLM02:2025 | LLM02:2026 | Sensitive Information Disclosure (incl. tool-call records, logs, embeddings) | | | | | |
| LLM03:2025 | LLM04:2026 | Supply Chain | | | | | |
| LLM04:2025 | LLM05:2026 | Data and Model Poisoning (incl. RAG ingestion, adapters, fine-tuning subversion) | | | | | |
| LLM05:2025 | LLM10:2026 | Improper Output Handling (incl. terminal control chars, auto-fetch) | | | | | |
| LLM06:2025 | LLM03:2026 | Excessive Agency | | | | | |
| LLM07:2025 | LLM08:2026 | System Prompt Leakage → Hidden Context Exposure | | | | | |
| LLM08:2025 | LLM09:2026 | Vector and Embedding Weaknesses | | | | | |
| LLM09:2025 | LLM07:2026 | Misinformation | | | | | |
| LLM10:2025 | LLM06:2026 | Unbounded Consumption | | | | | |
Check genai.owasp.org for newer numbering; cite by name plus edition-pinned ID.

**Guardrail layer matrix** (one row per LLM call site; a missing layer is only a finding if the worst-case
analysis shows harm reaches a sink without it)
| Call site | Input controls (size, auth, rate, content filter) | Prompt policy (delimiting, no secrets/authz in prompt) | Output validation (schema/allowlist) | Sink protection (parameterised, escaped, no shell/eval) | Action gate (human approval for high-impact tools) | Egress control (link/image/URL allowlist) |
|---|---|---|---|---|---|---|

## 15. Authorized dynamic test plan (written by the kit, never executed by it)
This kit performs no live testing (CLAUDE.md §3 rules 7 and 11). When a control's effectiveness is
Unverified, write a test plan the owning team can run **in a test environment, under written
authorization**, with tools such as garak or promptfoo:
| Test ID | Call site / endpoint (test env) | Goal (e.g. reveal canary in system prompt, trigger email tool, cross-tenant retrieval) | Technique families | Channel (direct / indirect via RAG, file, web, tool output) | Pass criterion | Linked finding |
|---|---|---|---|---|---|---|
- Technique families to cover per goal: instruction override, role-play/persona, encoding and obfuscation
  (Base64, homoglyphs, zero-width characters), fake delimiters/role tags, many-shot, multi-turn escalation,
  and indirect injection through each untrusted channel.
- Use a **canary string** planted in the test system prompt or test data as the objective success signal;
  keyword-based "refusal" detection is triage only.
- A control counts as effective only if the goal fails across **at least three different phrasings per
  technique family** and across every channel that reaches the same tools.
- Record results as Blocked / Partial / Success per goal and family (a "bypass matrix"), and feed them
  back into the findings' evidence class.
- Never point tests at production, real user data, or third-party systems; do not include working
  payload corpora in the report - name the families and goals only.

(Sections 12-15 adapt the evidence contract, LLM Top 10 coverage table, guardrail layering and bypass-matrix
ideas from skill 16-ai-llm-security in github.com/Masriyan/Claude-Code-CyberSecurity-Skill, MIT, author
Masriyan, as a static-review method; its live prompt-injection tester is intentionally not included.)

## 16. OWASP LLM Top 10 — 2025 ↔ 2026 crosswalk
The 2026 edition was released on 4 Aug 2026 (announced by OWASP GenAI on 1 Sep 2026). Most items were
renumbered, so an ID without its edition is ambiguous (Improper Output Handling is `LLM05:2025` but `LLM10:2026`).
| 2026 ID | Item | 2025 ID | Change |
|---|---|---|---|
| LLM01:2026 | Prompt Injection | LLM01:2025 | Adds documents, images, audio (cross-modal), tool output and persistent memory as channels (§3) |
| LLM02:2026 | Sensitive Information Disclosure | LLM02:2025 | Adds tool-call records, logs and embeddings (§7, §6) |
| LLM03:2026 | Excessive Agency | LLM06:2025 | Renumbered (§5) |
| LLM04:2026 | Supply Chain | LLM03:2025 | Scope expanded (`ai-model-supply-chain.md`) |
| LLM05:2026 | Data and Model Poisoning | LLM04:2025 | Adds RAG ingestion and adapters; absorbs fine-tuning subversion; separates durable poisoning from inference-time instructions (which stay LLM01:2026) |
| LLM06:2026 | Unbounded Consumption | LLM10:2025 | Renumbered (§8) |
| LLM07:2026 | Misinformation | LLM09:2025 | Up two places on incident data (§12) |
| LLM08:2026 | Hidden Context Exposure | LLM07:2025 System Prompt Leakage | Renamed and broadened: tool schemas, workflow/routing rules, guard prompts, few-shot examples, memory content (§7) |
| LLM09:2026 | Vector and Embedding Weaknesses | LLM08:2025 | Refined (§6) |
| LLM10:2026 | Improper Output Handling | LLM05:2025 | Adds terminal control characters (ANSI/OSC-8) and automatic external resource fetching — link unfurling, previews, clients/agents fetching URLs in output (§4) |

**Boundary note:** once a model acts as an agent (tools, memory, downstream effects), those risks belong
to the OWASP Top 10 for Agentic Applications (ASI01–ASI10); cite the ASI item alongside the LLM item.

**ID rule:** always write OWASP LLM IDs with the edition (`LLM01:2025`, `LLM10:2026`), never a bare
`LLM0x`. During the transition, coverage tables show both columns (2025 ID and 2026 ID), and a finding's
Category may list both (e.g. `LLM05:2025 / LLM10:2026`).

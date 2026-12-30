---
name: mcp-tool-audit
description: MCP and agentic-tool security method - inventory of MCP servers/clients and model tools, client-side pinning and env minimisation, tool poisoning and rug pulls, server-side tool handlers treated as public APIs (validation, per-caller authorization, traversal, command/SQL injection, SSRF), token passthrough and audience checks, HTTP transport binding and Origin validation, agency limits and human approval, multi-agent trust, memory poisoning, and repo AI-tooling config. Preloaded by the mcp-tool-auditor subagent; use directly for "is this MCP server/agent safe" questions.
---

# MCP and agent tool audit

Reference: `../python-ai-backend-security/references/llm-mcp-security.md` sections 5, 9, 10, 11, 13.
Map findings to OWASP Top 10 for Agentic Applications (ASI01-ASI10) by name + ID.

## Workflow
1. **Inventory** - every MCP server the app connects to (config files and code), every MCP server the repo
   implements, every non-MCP tool given to a model: transport, command/args, version pin, env passed, auth
   method, credentials held (NAMES), identity used to act, high-impact actions, approval required?
2. **Client side** - pinned versions (no `@latest`, no `npx -y` unpinned); env minimal (never
   `dict(os.environ)`); descriptions reviewed/allowlisted; outputs treated as untrusted; trusted
   maintainers; remote servers authenticated over TLS.
3. **Server side / tool handlers** - each is a public API endpoint: input validation, per-caller
   authorization (whose identity executes?), path traversal, command and SQL injection, SSRF, rate limits,
   output scrubbing, redacted logging. No token passthrough; audience validation; sessions not used as auth;
   HTTP transport bound to localhost or authenticated; Origin validation (DNS rebinding).
4. **Engineering defects that become security issues** - blocking calls in async tools, unbounded results,
   `shell=True`/string-built commands, internal exceptions (paths, DSNs, tokens) returned as tool output.
5. **Agency** - destructive/financial/outbound-communication tools require confirmation; max iterations,
   budgets, timeouts; agent-to-agent messages validated; memory writable from untrusted input.
6. **Repo AI-tooling config** - `.mcp.json`, `.claude/settings.json` hooks (other than this kit),
   unexpected agent instructions: potential supply-chain attack on developers.

## MCP baseline controls (PASS / FAIL / NEEDS INVESTIGATION)
- **Config scan first**: `python3 .claude/skills/python-ai-backend-security/scripts/mcp_config_audit.py . --json security-reports/raw/mcp-config.json | python3 security/scripts/redact.py`
  (secrets in args/env, shell-injection shapes, unpinned `npx`/`uvx`/`pipx` packages, plain-HTTP or
  unauthenticated remotes; never runs a configured command). Never invent a pin: recommend pinning a version the team reviewed.
- **Transport classification** - stdio vs Streamable HTTP (SSE is legacy). `host="0.0.0.0"`, or a Docker
  `ports:` mapping, means network-exposed even if the process binds 127.0.0.1 inside the container. If the
  transport cannot be determined, do not assume stdio: mark NEEDS INVESTIGATION.
- **MCP-01 identity** - the server authenticates callers and never forwards the inbound token to
  downstream APIs (no token passthrough; audience-validated tokens).
- **MCP-02 sessions** - session IDs from a CSPRNG and never used as authentication.
- **MCP-03 rate limits** - enforced in server code per caller and per tool class (reads, writes,
  high-cost, discovery), returning 429 with `Retry-After`.
- **MCP-04 schema validation** - tool inputs validated (types, ranges, `additionalProperties: false`)
  before any side effect.
- **MCP-05 SDK** - an official, current MCP SDK; no hand-rolled JSON-RPC parsing.
- **RCE vectors in handlers** - command injection, dynamic eval, unsafe deserialization, path traversal,
  SSTI, dependency hijacking, SSRF: each SAFE / AT RISK / N/A with `file:line`.
- **stdio hygiene** - nothing but protocol on stdout (`print()` in a stdio server corrupts the stream and
  can leak data into the client); logs to stderr without secrets.
- **Tool annotations match behaviour** - a read-only tool declares `readOnlyHint`; a destructive one
  declares `destructiveHint` (and is confirmation-gated client-side); idempotent and open-world tools
  declare `idempotentHint` / `openWorldHint`. A destructive or state-changing tool annotated `readOnlyHint`
  (or unannotated) misleads the client's safety gate - flag it. Tools that return structured data should
  declare an `outputSchema` and return `structuredContent` the caller can validate, and raise actionable,
  non-leaking errors. (Adapted from Anthropic's mcp-builder skill; behaviour, not just the annotation, is
  what you verify.)
- Unclear evidence: do not guess - NEEDS INVESTIGATION, with the manual follow-up.

## OWASP MCP Top 10 (2025, beta) coverage
Beta list; verify item names against the current OWASP project page before citing them in a report.
Status rule: **Covered** = every in-scope server/tool checked with `file:line` evidence; **Partial** = some
servers/tools or sub-checks could not be resolved statically, or the item is owned elsewhere and that
agent's result is not yet in hand; **Human input needed** = the answer lives outside the repo (registry,
gateway, endpoint inventory, IdP console). Cite owning agents' finding IDs; do not file duplicates.

| Item | Owning agent(s) | What this skill checks | Status rule |
|---|---|---|---|
| MCP01 Token Mismanagement & Secret Exposure | mcp-tool-auditor, secrets-credential-auditor | Secrets in MCP config args/env (config scan), env minimisation, no token passthrough, tokens/DSNs not echoed in tool output or stdio logs (INV-05/06) | Covered when every server's env and handler error paths are reviewed; Partial if any config or secret source is blocked/unresolved |
| MCP02 Privilege Escalation via Scope Creep | mcp-tool-auditor, identity-access-auditor | Per-tool least-privilege credentials, identity each tool acts as, tool scopes vs need, tools added/widened without approval gating | Covered when inventory lists scope per tool; Partial if downstream credential scopes are set outside the repo |
| MCP03 Tool Poisoning | mcp-tool-auditor, skill-vetter | Tool descriptions/schemas reviewed for injected instructions and hidden Unicode, description allowlisting/pinning (rug pulls), annotation-vs-behaviour mismatch | Covered for in-repo and pinned servers; Partial for remote/unpinned servers whose descriptions are fetched at runtime |
| MCP04 Software Supply Chain Attacks & Dependency Tampering | mcp-tool-auditor, supply-chain-config-auditor | Version pins (no `@latest`, unpinned `npx -y`/`uvx`), trusted maintainers, official SDK (MCP-05), lockfile coverage of MCP packages | Covered when every server has a reviewed pin; Partial when CVE/provenance data for a server is missing |
| MCP05 Command Injection & Execution | mcp-tool-auditor, appsec-python-auditor | RCE vectors in handlers (command injection, eval, deserialization, traversal, SSTI, SSRF) SAFE / AT RISK / N/A with `file:line`; shell-injection shapes in config | Covered when every handler has a verdict; Partial if a handler is dynamic/unresolvable |
| MCP06 Prompt Injection via Contextual Payloads | mcp-tool-auditor, llm-prompt-security-auditor | Tool outputs treated as untrusted, indirect injection through fetched content, outputs flowing into further tool calls without gating (LLM01:2025) | Covered when every tool-output -> model path is traced; Partial when guardrail effectiveness is only static (evidence class Inferred) |
| MCP07 Insufficient Authentication & Authorization | mcp-tool-auditor, identity-access-auditor | MCP-01 identity, MCP-02 sessions, audience validation, per-caller authorization in handlers, HTTP transport binding and Origin validation | Covered when transport and auth are determined for every server; Partial if transport is NEEDS INVESTIGATION |
| MCP08 Lack of Audit and Telemetry | logging-detection-auditor | Only notes whether tool invocations (caller, tool, args redacted, result status) are logged to stderr/audit sink; defers depth to the owner | Partial unless logging-detection-auditor result is cited; Human input needed for SIEM/retention outside the repo |
| MCP09 Shadow MCP Servers | ai-bom-inventory-builder (shadow-AI list), tool-agent-hygiene-reviewer (MCP-UNUSED / unregistered inventory) | Compares this skill's inventory with configured/implemented servers and flags servers in code or dev configs not in any declared inventory | Partial from repo evidence alone; Human input needed for servers on developer machines or other repos |
| MCP10 Context Injection & Over-Sharing | agentic-ai-security-auditor | Tools returning more data than the task needs, shared context/memory across users or sessions, tool results with other tenants' data or secrets | Partial unless agentic-ai-security-auditor result is cited; Covered when both this inventory and the owner's context-flow review agree |

## Common false positives
A stdio MCP server launched with an explicit minimal `env={...}` and a pinned version; read-only tools
scoped to the caller's data; tools that are defined but never attached to a model call (report as
dead code / drift, not as excessive agency).

## Output contract
1. Files reviewed / areas not reviewed.
2. Inventory table (server/tool | direction | transport | pinned | credentials (names) | acts as | high-impact actions | approval?).
3. Baseline controls table (`control | status | evidence file:line | follow-up`) and config-scan summary.
4. OWASP Agentic (ASI01-ASI10) coverage table: `ID | risk | exposure | evidence | finding IDs`.
5. OWASP MCP Top 10 (2025, beta) coverage table: `ID | item | owning agent(s) | status (Covered / Partial / Human input needed) | evidence | finding IDs`.
6. Findings in CLAUDE.md §6 format, area `MCP`, with ASI mapping and evidence class.
7. Clean checks.

(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: mcp-security-audit, mcp-implementation-security-review, agent-owasp-compliance, python-mcp-server-generator.)

## Self-check before returning
Every tool with a real-world side effect appears in the inventory with its approval status.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

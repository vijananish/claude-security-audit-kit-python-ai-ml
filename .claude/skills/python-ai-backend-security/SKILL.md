---
name: python-ai-backend-security
description: White-box security review methodology for Python backends that expose APIs and use LLMs, prompts, RAG, MCP servers/tools, databases and third-party services, with a strict credential-containment focus (secrets must never reach logs, API responses, prompts, model output, or outbound requests). Use this skill whenever the user asks for a security review, audit, pentest-style code review, vulnerability scan, threat model, secrets/credential check, prompt-injection review, MCP or agent security review, or asks "is this secure" about Python, FastAPI, Flask, Django, LangChain, LlamaIndex, Anthropic or OpenAI SDK code — even if they do not say "security audit".
---

# Python AI Backend Security Review

## When to use
- Full or partial security review of a Python service (API, worker, agent, MCP server/client).
- Any question about secrets, API keys, tokens, `.env`, logging of sensitive data.
- Any code that builds prompts, calls an LLM, uses tools/function calling, RAG or MCP.
- Reviewing a PR/diff for security regressions.

## Prerequisites
- Read `CLAUDE.md` (hard rules + finding format). Never read secret files; never print secret values.
- Optional but recommended: `bash security/scripts/run_scanners.sh` → `security-reports/raw/`.
- Load references on demand (do not load all at once):

| Need | Reference |
|---|---|
| Credentials, logging, error handling, telemetry | `references/credential-containment.md` |
| Prompts, LLM calls, RAG, agents, MCP | `references/llm-mcp-security.md` |
| Python/framework dangerous sinks & safe fixes | `references/python-sinks.md` |
| Personal data, LLM provider data flows, retention, DSAR | `references/privacy-pii.md` |
| Fail-open defaults, footgun APIs (pickle, yaml.load, shell=True, verify=False...) | `references/insecure-defaults-sharp-edges.md` |
| Finding every sibling of a confirmed bug | `references/variant-analysis.md` |
| MCP config files (.mcp.json etc.): secrets, shell injection, unpinned packages | `scripts/mcp_config_audit.py` |
| Model files, ML load sites, Hugging Face pins, poisoning (LLM03:2025/LLM04:2025) | `references/ai-model-supply-chain.md` + `scripts/model_artifact_scan.py` |
| Vetting third-party skills, agents, plugins, hooks, MCP configs | `references/skill-supply-chain.md` |
| Skill authoring quality + honesty checks (triggering, context cost, metadata honesty) | `references/skill-authoring-quality.md` |
| Final report structure + machine-readable output | `references/report-template.md`, `security/schema/findings.schema.json` |

## Workflow

### Step 1 — Map the attack surface (never skip)
1. Identify stack: `pyproject.toml`, `requirements*.txt`, `Pipfile`, `poetry.lock`, `uv.lock`, Dockerfile.
2. Enumerate **entry points**: HTTP routes (`@app.get`, `@router.post`, `@app.route`, `urlpatterns`,
   DRF viewsets), WebSockets, queue consumers (Celery, RQ, Kafka), CLI, cron, webhooks,
   MCP tool handlers (`@mcp.tool`), LLM tool/function definitions.
3. Enumerate **sinks**: DB queries, shell/subprocess, filesystem, deserialization, templates,
   outbound HTTP, LLM calls, tool executions, logs, responses.
4. Identify **trust boundaries**: client ↔ API, API ↔ LLM provider, LLM ↔ tools/MCP,
   app ↔ DB/vector store, app ↔ third parties, tenant ↔ tenant.
5. Build a **credential inventory by name**: which env vars/config keys exist, where loaded,
   which component uses each, and what privileges each grants.

### Step 2 — Trace untrusted data (source → sink)
Untrusted sources include: request body/query/headers/cookies/files, **LLM output**,
**tool/MCP results**, **RAG documents**, emails/web pages fetched, DB rows written by users,
third-party webhooks. For each sink, walk backwards to see if an untrusted source reaches it
without validation, parameterisation, or authorization.

### Step 3 — Area checks
Run the checklists in the references for: credentials (INV-01…10), auth & access control,
injection, deserialization, SSRF, files, crypto, config/CORS/headers, LLM risks, agentic/MCP
risks, data layer/RAG isolation, privacy/PII flows, webhooks, OAuth/OIDC, GraphQL, business logic &
race conditions, supply chain, CI/CD, AI-tooling config in the repo, hidden Unicode.

### Step 4 — Triage every candidate finding
Files containing secret-like values cannot be opened with Read (the guard blocks it): use
`python3 security/scripts/redact.py -n <file>` for a numbered, masked view.

Before reporting, answer all four:
1. **Is the input attacker-controlled?** (directly, or via LLM/tool/RAG content)
2. **Is the sink reachable** from an entry point in production code (not dead code/tests)?
3. **Do existing controls stop it?** (validation, ORM params, auth dependency, middleware, WAF)
4. **What is the blast radius?** (one user, all tenants, credentials, infra)

If (1) or (2) is unknown → `Needs verification`, max Medium. Tests/examples → Info unless shipped.

### Step 5 — Report
Use the finding format in `CLAUDE.md` and `references/report-template.md`. Mask every secret.
Include the credential-containment scorecard (INV-01…INV-10 PASS/PARTIAL/FAIL) and a
prioritised remediation roadmap.

## Verification
- Every finding has file:line, source → sink, scenario, fix, and verification step.
- Scorecard covers all 10 invariants with evidence.
- `python3 security/scripts/redact.py --check security-reports/*.md` exits 0.
- `security-reports/findings.json` validates: `python3 security/scripts/findings_to_sarif.py`.
- Coverage table lists every area as Reviewed / Not applicable / Not reviewed (with reason).

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

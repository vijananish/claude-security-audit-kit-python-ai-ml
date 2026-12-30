# LLM gateways — expert checklist

Companion to `../SKILL.md`. Covers LiteLLM proxy, OpenRouter / OpenAI-compatible gateways, and custom
Python gateways (FastAPI/Starlette wrappers that multiplex provider keys). Anything version-specific:
**verify against the vendor docs for the pinned version**.

## 1. Discovery patterns
Grep (`type: py` and config globs `*.y*ml`, `*.toml`, `*.json`, `.env.example`, `Dockerfile*`, Helm):

| Signal | Patterns |
|---|---|
| LiteLLM | `litellm`, `LiteLLMProxy`, `litellm_settings`, `general_settings`, `master_key`, `LITELLM_MASTER_KEY`, `proxy_server`, `litellm.config`, `model_list` |
| OpenRouter | `openrouter.ai`, `OPENROUTER_API_KEY`, `HTTP-Referer`, `X-Title` |
| OpenAI-compatible gateway | `OPENAI_BASE_URL`, `base_url=` pointing at an internal host, `/v1/chat/completions` reverse proxy |
| Custom gateway | FastAPI routes wrapping `anthropic`/`openai`/`httpx` to multiple providers; `Router`, `Fallback`, `load_balance` |
| Virtual / team keys | `virtual_key`, `generate_key`, `/key/generate`, `team_id`, `user_id`, `spend_logs` |
| Budgets / rate limits | `max_budget`, `budget_duration`, `rpm_limit`, `tpm_limit`, `max_parallel_requests` |
| Logging callbacks | `success_callback`, `failure_callback`, `langfuse`, `langsmith`, `helicone`, `traceloop`, `store_prompts` |

## 2. Key pooling and identity
- One shared provider key (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) behind many tenants → blast radius is the pool.
- Virtual keys / team keys issued without expiry, rotation, or scoped models.
- Master / admin key (`LITELLM_MASTER_KEY`, admin UI password) in compose, Helm, launch args, or committed config.
- Client can choose provider credentials (header passthrough of `Authorization` / `x-api-key` to upstream) → INV-06.
- Keys logged in access logs, spend logs, or exception traces (INV-03).

## 3. Prompt and completion logging
- Callbacks that store full prompts/completions (Langfuse, LangSmith, Helicone, custom DB) without redaction → INV-03 / INV-10 / PRIV.
- `store_prompts_in_spend_logs` / equivalent enabled in prod.
- Debug logging of request bodies on the gateway.
- Telemetry scrubbing: is there a denylist for Authorization, cookie, API keys before export?

## 4. Budget and tenant limits
- No `max_budget` / `rpm_limit` / `tpm_limit` per virtual key or team → LLM10:2025 denial of wallet.
- Limits only on the gateway UI but not enforced in the request path (Needs verification).
- Missing per-tenant isolation of spend counters (one tenant can exhaust a shared budget).
- Streaming disconnect does not stop upstream token spend.

## 5. Routing, fallback and model allowlists
- Client-controlled `model=` with no allowlist → shadow AI / unapproved models (cross-ref `ai-bom-inventory-builder`).
- Fallback chains that escalate privilege (e.g. fail over to a stronger model or a different key pool).
- Load-balancing that ignores tenant affinity when the upstream keeps conversation state.

## 6. Admin and management surface
- LiteLLM `/key/*`, `/user/*`, `/team/*`, `/model/new`, `/config/update`, admin UI exposed beyond operators.
- Unauthenticated `/health` that returns model lists, spend, or config snippets.
- Dynamic model registration that loads remote configs (SSRF / supply chain).

## 7. Transport and network
- Gateway publicly exposed without auth; backend provider keys only protected by network myth.
- TLS termination that forwards client certs incorrectly; HTTP to providers from a shared egress without controls.
- SSRF if the gateway fetches tools, callbacks, or webhooks from user-supplied URLs.

## 8. Severity anchors
| Severity | Example |
|---|---|
| Critical | Master key or pooled provider key in committed config / launch args; admin API on the internet without auth |
| High | Shared pool with no per-tenant budget; full prompt logging to third-party without scrubbing; virtual keys without expiry for all models |
| Medium | Limits present but unverified; model allowlist missing behind authenticated gateway; spend logs retain prompts |
| Low | Verbose `/v1/models` listing internal aliases; missing TLS on internal-only hop |

## 9. Ownership boundaries
| Topic | Owner |
|---|---|
| Inference server bind/ports, GPU exhaustion on vLLM/Ollama | `model-serving-security-auditor` |
| Single call-site prompt injection / output sinks | `llm-prompt-security-auditor` |
| AI component inventory / floating model aliases | `ai-bom-inventory-builder` |
| Hardcoded provider keys in app config | `secrets-credential-auditor` |
| Gateway key pooling, virtual keys, spend/prompt logs, budgets, admin UI | **this skill** |

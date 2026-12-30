---
name: llm-gateway-audit
description: LLM gateway / AI proxy security method (static, files only) - LiteLLM proxy, OpenRouter and OpenAI-compatible gateways, and custom FastAPI/Starlette multiplexers. Inventories gateways and checks provider key pooling and blast radius, virtual/team/master keys (expiry, scope, rotation), prompt/completion logging and observability callbacks (INV-03/INV-10), per-tenant budgets and rpm/tpm limits (LLM10:2025 denial of wallet), model allowlists and fallback privilege, admin/management APIs, and transport/SSRF. Distinct from model-serving-security-audit (inference server bind/admin/GPU) and llm-prompt-security-audit (single call-site prompts). Preloaded by the llm-gateway-auditor subagent; use for "is our LiteLLM / OpenRouter / AI gateway safe" questions.
---

# LLM gateway / AI proxy security audit

Deep reference: `references/llm-gateways.md`. Shared base:
`../python-ai-backend-security/references/llm-mcp-security.md` §8 (LLM10:2025), §13 (evidence),
`../python-ai-backend-security/references/credential-containment.md` (INV-03/06/07/09/10),
`../python-ai-backend-security/references/privacy-pii.md` (prompt logging).

## Ownership (cross-reference, do not duplicate)
| Topic | Owner |
|---|---|
| vLLM/Ollama/Triton bind, auth flags, GPU exhaustion, prefix cache | `model-serving-security-audit` |
| Per-call-site prompt construction and output sinks | `llm-prompt-security-audit` |
| Model inventory / floating aliases | `ai-bom-inventory` |
| Hardcoded secrets in app config | `secrets-credential-audit` |
| Gateway key pooling, virtual keys, spend/prompt logs, budgets, admin UI | **this skill** |

When `model-serving-security-auditor` already reported a LiteLLM *server* exposure, cite its ID and add only
gateway-specific issues (pooling, virtual keys, callbacks, budgets).

## Workflow
1. **Discover** — Grep using `references/llm-gateways.md` §1 across Python, compose, Helm, `.env.example`,
   LiteLLM YAML/JSON configs. Record each gateway: product | config `file:line` | deploy path | tenants served.
2. **Inventory keys** — provider keys (pooled?), master/admin key, virtual/team keys. Names and `file:line`
   only; never values. Note expiry, model scope, rotation.
3. **Pooling / blast radius** — one upstream key for many tenants? Can a low-privilege virtual key exhaust or
   exfiltrate via the pool? Passthrough of client `Authorization` to upstream?
4. **Logging / telemetry** — success/failure callbacks, Langfuse/LangSmith/Helicone/custom DB,
   `store_prompts*` flags. Full prompts/completions retained? Scrubbing before export? (INV-03/INV-10)
5. **Budgets and rate limits** — per virtual key / team: `max_budget`, `rpm_limit`, `tpm_limit`, parallelism.
   Shared budgets that one tenant can drain. Streaming disconnect behaviour.
6. **Routing** — client-controlled `model=` allowlist; fallback chains that escalate capability; shadow AI.
7. **Admin surface** — `/key/*`, `/user/*`, `/model/new`, `/config/update`, admin UI, verbose health. Who can
   reach them?
8. **Transport / SSRF** — public exposure, TLS, user-controlled callback/webhook URLs.
9. **Rate and map** — fill the gateway inventory; assign evidence class; use areas below.

## Areas and severity
| Area | Use for |
|---|---|
| `CRED` | Master/provider keys in config/launch args; key passthrough (INV-01/02/06/09) |
| `CONF` | Gateway deploy config, admin APIs, missing TLS |
| `LLM` | Budgets/limits (LLM10:2025), model allowlist, fallback privilege |
| `PRIV` | Prompt/completion retention in logs/telemetry (with privacy cross-ref) |
| `APP` | Custom gateway code: auth middleware gaps, SSRF in callbacks |

Critical = exposed master/admin or live pooled key in repo; High = no per-tenant budget on a shared pool, or
full prompt logging off-box without scrubbing; Medium = missing allowlist / unverified limits; Low = verbose
internal model listing. Reachability not in repo → `Needs verification`, max Medium.

## Common false positives
- LiteLLM used only as a **library** router in-process with no proxy/admin UI (still check key pooling and
  callbacks; skip admin-API checks).
- Budgets configured in a secrets manager / SaaS console not visible in repo → record `not in repo`, do not
  invent a finding above Medium.
- OpenRouter HTTP-Referer / X-Title headers required by the vendor are not vulnerabilities.

## Output contract
1. Files / configs reviewed; gateways not in repo but referenced.
2. **Gateway inventory** table: gateway | config | keys (by name) | pooling | logging | budgets | admin | exposure.
3. Findings in CLAUDE.md §6 format (`CRED`/`CONF`/`LLM`/`PRIV`/`APP`), evidence class on each.
4. Clean checks.
5. Authorized dynamic test ideas (goals only: exhaust budget, read another tenant’s spend logs, call admin
   without master key) — never executed.
6. Limitations.

## Self-check before returning
No secret values; LiteLLM-as-library vs proxy distinguished; model-serving / llm-prompt duplicates cited not
re-reported; every High+ has `file:line` and source → sink; `python3 security/scripts/redact.py --check`
would pass on your text.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

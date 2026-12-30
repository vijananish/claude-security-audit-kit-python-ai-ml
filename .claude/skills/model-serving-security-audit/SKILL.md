---
name: model-serving-security-audit
description: "Model-serving and inference-gateway security method (static, file-only) for vLLM, Ollama, TGI, Triton/TensorRT-LLM, llama.cpp, SGLang, LocalAI, BentoML, KServe/Seldon, TorchServe, Ray Serve, LiteLLM proxy and custom wrappers. Inventory of inference endpoints (bind/port, auth, admin API, limits) and checks exposure, uncovered paths, management APIs, trust_remote_code, pickle/ZeroMQ IPC, multimodal URL fetching/SSRF (INV-07), resource limits and tenant isolation. Preloaded by model-serving-security-auditor; use for self-hosted inference / gateway hardening questions."
---

# Model-serving and inference-gateway security audit

Reference: `references/inference-servers.md` (per-server checklists: launch flags, env vars, config keys, default
ports, admin APIs, known-vulnerability notes, grep patterns; §0 cross-server patterns). Shared:
`../python-ai-backend-security/references/llm-mcp-security.md` §8 (LLM10:2025) and §13 (evidence contract),
`../python-ai-backend-security/references/credential-containment.md` (INV-03/07/10),
`../python-ai-backend-security/references/privacy-pii.md` (prompt logging).

Recurring pattern behind most serving incidents (CSA and vendor advisories): **unsafe deserialization over
IPC / inter-node channels** plus **missing or default-off auth on inference and management APIs**, made
exploitable by a port that is reachable from outside the trust boundary. Every workflow step tests one of those three.

Static and file-only: never start a server, load or download a model, pull an image, or send a request to
an inference, management or metrics endpoint (CLAUDE.md §3 rules 7 and 11).

## Workflow
1. **Discover serving** - Grep with the §0 discovery patterns of the reference across `*.py`, `Dockerfile*`,
   `docker-compose*.y*ml`, `*.yaml`/`*.yml` (K8s, Helm values, KServe/Seldon CRDs, Ray Serve configs),
   `*.sh`, `Procfile`, `Makefile`, `*.toml`, `*.properties`, `*.json`, `.env.example`. Include client-side hints
   (`base_url=` pointing at `:8000/v1`, `:11434`, `OLLAMA_HOST`, `OPENAI_BASE_URL`) - they reveal a server
   deployed elsewhere; record it as "referenced, config not in repo".
2. **Inventory** - one row per server instance: server | version pin (image tag/digest, pip pin) | launch config
   `file:line` | bind address and port(s) | exposure (localhost / cluster-internal / published / public LB) |
   auth (flag, gateway, mesh policy, none) | admin API (enabled? reachable by whom?) | limits (context, output,
   concurrency, request size, per-key quota). Unknown cells say `not in repo`, never a guess.
3. **Exposure** - bind `0.0.0.0` / `--host 0.0.0.0` / `OLLAMA_HOST=0.0.0.0`; compose `ports:` without a
   `127.0.0.1:` prefix; K8s `Service` type `LoadBalancer`/`NodePort`, `hostNetwork: true`, `hostPort`,
   Ingress/Route/VirtualService exposing the server path; Ray dashboard, metrics (Triton 8002, TorchServe 8082)
   and gRPC ports published alongside HTTP. Defer generic hardening (securityContext, RBAC) to `container-iac-audit`.
4. **Authentication and coverage** - is an API key / token / gateway / mesh policy present on **every** path,
   not just `/v1/*`? Check which paths the server's key flag actually covers (reference per server; mark uncertain
   coverage `Needs verification`). Keys passed as CLI args (`--api-key sk-...`) or in compose `command:` leak via
   `ps`, `/proc`, `docker inspect` and K8s pod specs -> `CRED`. A gateway (LiteLLM, nginx, Envoy, API gateway) only
   counts if the backend is unreachable except through it (NetworkPolicy, localhost bind, private subnet).
5. **Management and admin APIs** - model load/unload/pull/delete/create (Ollama `/api/pull|create|delete|push`,
   Triton `--model-control-mode=explicit` repository APIs, TorchServe management 8081 register-from-URL with
   `allowed_urls`, vLLM/SGLang runtime LoRA loading, LocalAI gallery apply, Ray Jobs API/dashboard, LiteLLM
   `/key/*`, `/user/*`, `/model/new`, admin UI). Any of these reachable by inference clients = code or model
   substitution -> rate as RCE/integrity when it loads pickle-capable formats.
6. **Serve-time code execution** - `trust_remote_code` / `--trust-remote-code`, custom handlers (TorchServe
   handler, Triton Python backend `model.py`, BentoML service, KServe custom predictor), pickle/cloudpickle/
   ZeroMQ `recv_pyobj` / `torch.distributed` between workers and nodes, Ray object transfer. Who can reach the
   IPC port and who can write the model directory or bucket. Cross-ref `ai-model-supply-chain-audit` for the
   load site itself; you report the serve-time reachability.
7. **Multimodal and URL inputs** - image/audio/video URL fetching (`image_url`, `video_url`, `audio_url`),
   `--allowed-local-media-path`, LocalAI/Ollama model pull from URL, TorchServe `url=`: SSRF to
   `169.254.169.254`, internal services and `file://` (INV-07, CWE-918); media parser exposure
   (ffmpeg/decoders/PIL) to untrusted bytes - pin versions and rate by reachability.
8. **Unbounded consumption (LLM10:2025)** - per server: max context (`max_model_len`, `--ctx-size`,
   `--max-input-tokens`), output cap and whether the client can override it, max concurrent sequences/requests,
   request body size, `n`/`best_of`/`num_beams` caps, timeouts, per-key rate limit and budget (LiteLLM
   `max_budget`, `rpm_limit`, `tpm_limit`), streaming without disconnect handling. Unauthenticated + uncapped =
   GPU exhaustion and denial of wallet. Availability tuning (autoscaling, retries) stays with `resilience-sre-analysis`.
9. **Model theft and extraction** - unrestricted `logprobs` / `top_logprobs` / `prompt_logprobs` / `echo` /
   TGI `decoder_input_details`, `--max-logprobs` uncapped, embeddings endpoint open, no per-key query budget,
   weights/model directory served statically or via a file server, `/v1/models` or metadata listing internal model
   names/paths, unauthenticated model push (Ollama `/api/push`). Fine-tuned proprietary weights raise impact.
10. **Tenant separation** - one server shared across tenants with prefix caching / KV cache reuse
    (`--enable-prefix-caching`, SGLang RadixAttention, llama.cpp slot cache/`--slot-save-path`), shared LoRA
    adapters, no per-tenant key or model routing. Cross-tenant cache timing leak = `Needs verification`, max Medium.
11. **Logging and telemetry** - request/prompt/completion logging flags (vLLM request logging, LiteLLM
    callbacks to Langfuse/LangSmith/Datadog, `store_prompts_in_spend_logs`, TorchServe access logs, Triton
    verbose), PII and secrets in prompts (INV-03, INV-10, privacy-pii.md). Metrics endpoints leaking model or
    tenant labels.
12. **Versions** - image tags/pins vs the reference's known-vulnerable notes. Phrase every match as "pinned
    version X appears inside the affected range of CVE-Y - verify against the vendor advisory / NVD". Unpinned
    `latest` = `SUPPLY` Low/Medium; inside a pre-auth RCE range and exposed = Critical.
13. **Transport and egress** - TLS (or mTLS / mesh) between gateway and server when they cross hosts; GPU node
    egress (model servers rarely need the internet after pull - default-deny egress, block 169.254.169.254, use
    IMDSv2); HF/registry tokens scoped read-only and not present on inference pods after download.

## Areas and severity
| Area | Use for |
|---|---|
| `CONF` | Bind/ports, auth flags off, admin API enabled, missing limits in server config |
| `APP` | Gateway/wrapper code: auth middleware gaps, path coverage, SSRF in wrapper, request validation |
| `SUPPLY` | Served model provenance at serve time, `trust_remote_code`, vulnerable server versions, unpinned images |
| `LLM` | LLM10:2025 unbounded consumption, model theft/extraction, cross-tenant cache |
| `CRED` | HF tokens, API keys, LiteLLM master key in launch args, compose, Helm values (INV-01/02/09) |

- **Critical**: inference or management API reachable from the internet without auth where it allows model
  load/pull/register, pickle IPC, or a pinned version inside a pre-auth RCE range; live credential in launch args.
- **High**: unauthenticated inference endpoint reachable beyond localhost (abuse, denial of wallet, theft);
  admin API reachable by authenticated low-privilege clients; SSRF to metadata from multimodal input;
  `trust_remote_code` with a third-party unpinned model.
- **Medium**: auth present but uncovered paths `Needs verification`; missing output/context/concurrency caps
  behind auth; unrestricted logprobs on proprietary models; prompt logging of PII; no TLS gateway -> server across hosts.
- **Low**: unpinned image on internal-only server; metrics port published internally; verbose model listing.
Per CLAUDE.md §3 rule 9: if exposure depends on infrastructure not in the repo, confidence `Needs verification`, max Medium.

## Ownership (avoid duplicates)
Loading model files (`torch.load`, pickle artifacts, HF pins at load) -> `ai-model-supply-chain-audit` (cross-ref its
ID; you report serve-time reachability). Training/tracking/registry platforms (MLflow server, Kubeflow, W&B,
feature stores) -> `mlops-platform-security-auditor`. Generic container/K8s hardening -> `container-iac-audit`.
LiteLLM/OpenRouter **gateway** concerns (key pooling, virtual keys, spend/prompt logs, budgets) ->
`llm-gateway-audit` (you still cover LiteLLM when it is the inference *server* surface). Application
embedding/semantic caches -> `embedding-cache-audit`. App-level LLM cost controls in the backend's own
LLM calls -> `llm-prompt-security-audit`. Hardcoded secret
values -> `secrets-credential-audit` (you report only that they sit in launch args). Availability tuning ->
`resilience-sre-analysis`; abuse/DoS as security is yours. Model extraction / membership-inference analysis as a
privacy attack -> `ml-privacy-attack-auditor` if present (you report the serving-side enablers: logprobs, budgets,
exposed weights). Gateway auth design beyond the serving path -> `identity-access-auditor` if present.

## Common false positives
`0.0.0.0` inside a container whose compose port is `127.0.0.1:`-bound or that has no published port and a
default-deny NetworkPolicy; dev-only compose files (rate Low, say so); `trust_remote_code=True` on a first-party
model pinned to an internal registry by digest; Ollama on a developer laptop config; K8s `ClusterIP` Service with
an authenticating gateway as the only Ingress; LiteLLM `master_key` read from `os.environ/LITELLM_MASTER_KEY`
(the reference syntax, not a value).

## Output contract
1. Files reviewed / areas not reviewed (deployment config not in repo, remote model stores).
2. **Inference endpoint inventory**: `server | version pin | launch config file:line | bind/port | exposure | auth | admin API | limits`.
3. Findings in CLAUDE.md §6 format, areas `CONF`/`APP`/`SUPPLY`/`LLM`/`CRED`, each with its evidence class
   (exposure that depends on unseen infrastructure is `Inferred` or `Unverified`).
4. Hardening checklist per server present (from the reference; tick what the repo already does, with `file:line`).
5. Authorized test ideas - never executed by the kit: goal, precondition (written authorization, non-production
   target), technique family and expected safe result (e.g. "unauthenticated GET of the model list from outside
   the VPC returns 401"). No exploit payloads, no load tests.
6. Clean checks (localhost binds, keys from env/secret store, admin API disabled, caps set).
7. Limitations (static only; versions and advisories to verify; runtime network topology unseen).

## Self-check before returning
No server was started, no model loaded or downloaded, no endpoint contacted; every credential appears by name
only; every CVE mention says "verify against the vendor advisory / NVD" and cites the repo's pinned version;
every inventory row has a `file:line` or `not in repo`; no finding uses an area code outside the CLAUDE.md list.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

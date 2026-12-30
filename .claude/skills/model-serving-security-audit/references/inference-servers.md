# Inference servers - per-server security checklists

Used by `model-serving-security-audit`. Static review only: these are things to **look for in files**, never
commands to run. Flags, defaults and version ranges change between releases - every version-specific statement
here must be confirmed against the vendor advisory / NVD and the pinned version in the repo before it appears in
a finding. Where this file says "verify", the fact is reported, not confirmed.

## Contents
0. Cross-server patterns (discovery greps, exposure, auth, IPC, SSRF, LLM10:2025, theft, tenancy, logging)
1. vLLM
2. Ollama
3. Hugging Face TGI (text-generation-inference)
4. NVIDIA Triton Inference Server / TensorRT-LLM
5. llama.cpp server (`llama-server`)
6. LMDeploy
7. SGLang
8. LocalAI
9. BentoML
10. KServe / Seldon Core
11. TorchServe
12. Ray Serve
13. LiteLLM proxy (AI gateway)
14. Custom FastAPI / Flask wrappers around transformers
15. Default port quick table

---

## 0. Cross-server patterns

### 0.1 Discovery greps (Grep tool; use `-i`, `output_mode: files_with_matches` first, then content)
| Target | Pattern | Glob |
|---|---|---|
| Server launch | `vllm (serve\|\.entrypoints)\|vllm/vllm-openai\|ollama (serve\|run)\|ollama/ollama\|text-generation-launcher\|text-generation-inference\|tritonserver\|nvcr\.io/nvidia/tritonserver\|trtllm-serve\|llama-server\|llama\.cpp\|lmdeploy serve\|openmmlab/lmdeploy\|sglang\.launch_server\|lmsysorg/sglang\|local-ai\|localai/localai\|bentoml serve\|@bentoml\.service\|InferenceService\|SeldonDeployment\|torchserve\|pytorch/torchserve\|serve\.run\|@serve\.deployment\|litellm --config\|ghcr\.io/berriai/litellm` | `*` |
| Client hints | `base_url\s*=.*(:8000\|:11434\|:8080\|:30000\|:23333\|:4000)\|OLLAMA_HOST\|OPENAI_(API_)?BASE(_URL)?\|VLLM_\|TGI_` | `*.py`, `*.env.example`, `*.y*ml` |
| Bind all interfaces | `0\.0\.0\.0\|--host[ =]\S*0\.0\.0\.0\|--hostname[ =]0\.0\.0\.0\|--server-name[ =]0\.0\.0\.0\|::` | `*` |
| Published ports | `ports:\|hostPort\|hostNetwork:\s*true\|type:\s*(LoadBalancer\|NodePort)` | `*.y*ml` |
| Remote code | `trust[_-]remote[_-]code` | `*` |
| Pickle IPC | `recv_pyobj\|send_pyobj\|pickle\.loads\|cloudpickle\|zmq\.\|torch\.distributed\|rpc\.init_rpc` | `*.py` |
| Logprobs / echo | `logprobs\|top_logprobs\|prompt_logprobs\|max[_-]logprobs\|echo\s*[:=]\|decoder_input_details\|top_n_tokens` | `*` |
| Limits | `max[_-]model[_-]len\|max[_-]num[_-]seqs\|max[_-]tokens\|max[_-]total[_-]tokens\|max[_-]input\|ctx[_-]size\|max[_-]concurrent\|max_budget\|rpm_limit\|tpm_limit\|max_request_size\|max_request_body` | `*` |
| Tokens | `HF_TOKEN\|HUGGING_FACE_HUB_TOKEN\|HUGGINGFACEHUB_API_TOKEN\|--api-key\|--api-keys\|API_KEY\|LITELLM_MASTER_KEY\|master_key` | `*` (use `files_with_matches` if content is blocked) |
| Media URLs | `image_url\|video_url\|audio_url\|allowed[_-]local[_-]media[_-]path\|requests\.get\(.*url\|httpx\.(get\|AsyncClient)` | `*.py`, `*.y*ml` |

### 0.2 Exposure decision table
| Repo shows | Exposure value |
|---|---|
| bind `127.0.0.1`/`localhost`, or no published port | `localhost` |
| `0.0.0.0` in container + compose `"127.0.0.1:P:P"` | `localhost (host)` |
| compose `"P:P"` / `"P"` | `published (all host interfaces)` |
| K8s `ClusterIP` + no Ingress for it | `cluster-internal` (check NetworkPolicy) |
| `NodePort`, `hostPort`, `hostNetwork: true` | `node network` |
| `LoadBalancer`, Ingress/Route/VirtualService path, cloud SG 0.0.0.0/0 | `public` unless annotations make it internal (e.g. internal LB annotation) |
| Nothing in repo | `not in repo` -> `Needs verification` |

### 0.3 Auth coverage
A key flag protects only the routes the server attaches it to. For every server record: which paths are
covered, which are not (health, metrics, admin, non-`/v1` routes), and whether a gateway is the **only** path in.
Keys on the command line (`--api-key <literal>`) are visible in process listings and pod specs - prefer an env var
or file reference sourced from a secret store.

### 0.4 IPC / inter-node deserialization
Pattern seen across vLLM, SGLang, Ray, Triton Python backend and TorchServe: workers or nodes exchange Python
objects with pickle over ZeroMQ / TCP / shared memory with no authentication. Anyone who can reach the IPC port
gets code execution. Check: IPC ports bound to all interfaces, multi-node deployments over a flat network,
NetworkPolicy that allows only peer pods, no `hostNetwork`.

### 0.5 SSRF via multimodal / remote model fetch
Inputs such as `image_url`, `video_url`, `audio_url`, register-from-URL and model-pull-from-URL make the server
an HTTP client. Look for: allowlists of domains, blocking link-local `169.254.169.254` / `fd00:ec2::254`,
private ranges, `file://`, redirect following, download size and timeout caps. Map to INV-07, CWE-918.
Media decoders (ffmpeg, OpenCV, PIL, libav) parse attacker bytes - pin and patch them.

### 0.6 LLM10:2025 limits to look for
context length cap; server-side output cap that clients cannot exceed; `n` / `best_of` / beams cap; max
concurrent sequences/requests; request body size; request timeout; per-key rate limit (RPM/TPM) and budget;
queue length / back-pressure. Unauthenticated + uncapped is the worst case.

### 0.7 Model theft / extraction signals
logprobs on prompt and completion uncapped; `echo`; embeddings for proprietary models; no per-key query budget or
anomaly alerting; model directories exposed by a static file server, `python -m http.server`, nginx `autoindex`,
an object-store bucket policy, or a management API that can export/push models.

### 0.8 Tenant separation on shared servers
Prefix/KV caching across tenants (possible timing side channel - `Needs verification`, max Medium), shared LoRA
adapter namespace (one tenant loads/overwrites another's adapter), shared request logs, single API key for all tenants.

---

## 1. vLLM
- **Default port**: 8000 (OpenAI-compatible HTTP). Distributed/multi-node uses additional ZeroMQ / torch.distributed ports.
- **Launch**: `vllm serve <model>`, `python -m vllm.entrypoints.openai.api_server`, image `vllm/vllm-openai`.
- **Flags / env to check**
  - `--host` (empty / `0.0.0.0` = all interfaces), `--port`.
  - `--api-key` / env `VLLM_API_KEY`: protects the OpenAI routes. Reports say some non-`/v1` paths may not be
    covered - **unconfirmed, mark `Needs verification`** and recommend a gateway that authenticates every path.
  - `--trust-remote-code`; `--tokenizer`, `--revision`, `--code-revision` (pin them).
  - `--enable-lora`, `--lora-modules`; env `VLLM_ALLOW_RUNTIME_LORA_UPDATING` enables `/v1/load_lora_adapter` and
    `/v1/unload_lora_adapter` - an admin capability on the inference port.
  - `--max-model-len`, `--max-num-seqs`, `--max-num-batched-tokens`, `--max-logprobs`, `--limit-mm-per-prompt`,
    `--gpu-memory-utilization`.
  - `--allowed-local-media-path` (local file read via multimodal inputs), media URL fetch timeouts/env.
  - `--enable-prefix-caching` (multi-tenant cache sharing).
  - Request logging: `--disable-log-requests` / `--enable-log-requests` (name changed across versions - verify)
    and `--max-log-len`.
  - `HF_TOKEN` env (read-only token; should not stay on pod if weights are pre-pulled).
- **Known issues (verify against the vendor advisory / NVD)**: pickle deserialization issues, e.g. CVE-2025-47277
  (fixed in 0.8.5 per advisory) and CVE-2025-30165 (ZeroMQ between nodes in multi-node setups); a pre-auth RCE
  via a crafted video URL to the multimodal endpoint reported as CVE-2026-22778. Compare with the repo's pin.
- **Hardening checklist**: bind localhost or private network; `--api-key` from secret env plus authenticating gateway
  for all paths; no `--trust-remote-code` for third-party models (or pinned `--revision`/`--code-revision`); runtime
  LoRA updating off; `--max-model-len`, `--max-num-seqs`, `--max-logprobs` set; multimodal disabled or URL fetching
  allowlisted; inter-node ports isolated by NetworkPolicy; request logging off or scrubbed; version patched.
- **Greps**: `vllm serve|api_server|VLLM_API_KEY|--api-key|VLLM_ALLOW_RUNTIME_LORA_UPDATING|load_lora_adapter|--enable-prefix-caching|--max-logprobs|allowed-local-media-path`.

## 2. Ollama
- **Default port**: 11434. No built-in authentication on any endpoint.
- **Env**: `OLLAMA_HOST` (default `127.0.0.1:11434` for the binary; the official container is commonly run with
  `0.0.0.0` and `-p 11434:11434` - check), `OLLAMA_ORIGINS` (CORS; `*` lets any web page call a local instance),
  `OLLAMA_MODELS` (model dir), `OLLAMA_KEEP_ALIVE`, `OLLAMA_NUM_PARALLEL`, `OLLAMA_MAX_LOADED_MODELS`,
  `OLLAMA_MAX_QUEUE`, `OLLAMA_NOPRUNE`.
- **Management endpoints on the same port**: `/api/pull`, `/api/push`, `/api/create`, `/api/delete`, `/api/copy`,
  `/api/blobs/*` - anyone reaching the port can pull arbitrary models (SSRF/disk exhaustion), delete or overwrite
  models, or push local models to a registry (theft).
- **Known issues (verify)**: auth-bypass CVE-2025-51471 reported; many exposed instances reported in public
  scans; earlier path-traversal / model-file parsing issues in older versions. Exposure of 11434 is the main risk.
- **Hardening checklist**: `OLLAMA_HOST=127.0.0.1` or private interface; never publish 11434 publicly; authenticating
  reverse proxy that also blocks `/api/pull|push|create|delete|copy|blobs` for clients; `OLLAMA_ORIGINS` explicit;
  `num_ctx`/`num_predict` limits enforced in gateway; patched version.
- **Greps**: `OLLAMA_HOST|OLLAMA_ORIGINS|11434|ollama/ollama|/api/(pull|push|create|delete|generate|chat)`.

## 3. Hugging Face TGI (text-generation-inference)
- **Default ports**: launcher `--port` (commonly 80 inside the official container, mapped e.g. `8080:80`; verify
  for the pinned version); internal gRPC shards over a unix socket.
- **Flags / env**: `--hostname` (`0.0.0.0` in container), `--port`, `--trust-remote-code`, `--revision`,
  `--max-input-tokens` (older `--max-input-length`), `--max-total-tokens`, `--max-batch-prefill-tokens`,
  `--max-concurrent-requests`, `--max-best-of`, `--max-stop-sequences`, `--max-top-n-tokens`,
  `--max-client-batch-size`, `--cors-allow-origin`, `--api-key` (present in newer versions - verify), `HF_TOKEN` /
  `HUGGING_FACE_HUB_TOKEN`, `--otlp-endpoint` (traces may contain prompts - INV-10).
- **Theft signals**: `decoder_input_details=true`, `top_n_tokens`, `details`.
- **Hardening**: auth gateway in front; `--max-*` set; `--max-top-n-tokens` low; no `--trust-remote-code` on
  third-party models; CORS explicit; OTLP scrubbed.
- **Greps**: `text-generation-launcher|text-generation-inference|--max-total-tokens|--max-concurrent-requests|decoder_input_details|--cors-allow-origin`.

## 4. NVIDIA Triton Inference Server / TensorRT-LLM
- **Default ports**: 8000 HTTP, 8001 gRPC, 8002 Prometheus metrics. `trtllm-serve` OpenAI-compatible (port per config - verify).
- **Flags**: `--model-repository` (local or `s3://`, `gs://`, `as://` - who can write it = who runs code via
  Python backend), `--model-control-mode` (`none` | `poll` | `explicit`; `explicit` enables
  `/v2/repository/models/<m>/load|unload` including load with inline config/files - admin capability),
  `--http-restricted-api` / `--grpc-restricted-api` (require a header key for categories such as
  `model-repository`, `model-config`, `shared-memory`, `statistics`, `trace`, `logging`),
  `--allow-http`, `--allow-grpc`, `--allow-metrics`, `--http-address`, `--log-verbose`, `--strict-model-config`.
- **Shared memory APIs**: system/CUDA shared memory registration endpoints - restrict.
- **Python backend**: `model.py` executes arbitrary Python; stub/IPC between server and backend process.
- **Known issues (verify)**: August 2025 Wiz-disclosed chain CVE-2025-23319 / CVE-2025-23320 / CVE-2025-23334 in the
  Python backend allowing unauthenticated RCE; fixed in release 25.07 per NVIDIA security bulletin. Any image tag
  `nvcr.io/nvidia/tritonserver:<25.07` with the Python backend and a reachable port = candidate Critical.
- **Hardening**: patched image; `--model-control-mode=none` in prod (or explicit + restricted API with key);
  restricted-api for `model-repository`, `shared-memory`, `logging`, `trace`; metrics port internal only; model
  repository read-only to the server, write-restricted to CI; gateway auth in front of 8000/8001.
- **Greps**: `tritonserver|model-control-mode|restricted-api|model-repository|nvcr\.io/nvidia/tritonserver:|trtllm-serve|8001|8002`.

## 5. llama.cpp server (`llama-server`)
- **Default**: `--host 127.0.0.1`, `--port 8080`.
- **Flags**: `--api-key`, `--api-key-file`, `-c/--ctx-size`, `-n/--n-predict`, `-np/--parallel`, `--slots` /
  `--slot-save-path` (slot save/restore endpoints write and read files; KV cache per slot - tenant mixing),
  `--props` (enables POST `/props` to change server settings), `--metrics`, `--no-webui`/webui exposure,
  `--ssl-key-file`/`--ssl-cert-file`, `--lora` and LoRA adapter endpoints, `--n-probs` / request `n_probs`.
- **Notes (verify)**: GGUF parsing memory-safety bugs have been reported historically - treat model files as code
  inputs and pin the build.
- **Hardening**: keep localhost bind; `--api-key-file` from secret mount; disable `--props`, `--slots` unless needed;
  `--slot-save-path` unset; ctx/n-predict caps; gateway with TLS.
- **Greps**: `llama-server|llama\.cpp|--api-key-file|--slot-save-path|--props|--n-predict|ctx-size`.

## 6. LMDeploy
- **Default port**: 23333 (`lmdeploy serve api_server`); proxy server for multi-node (verify port).
- **Flags**: `--server-name` (bind), `--server-port`, `--api-keys`, `--allow-origins`/`--allow-credentials`,
  `--trust-remote-code` (verify name), `--session-len`, `--max-batch-size`, `--cache-max-entry-count`,
  `--enable-prefix-caching`, `--log-level`.
- **Hardening**: bind private; `--api-keys` from secret; CORS explicit; session length cap; proxy-to-node channel internal.
- **Greps**: `lmdeploy serve|api_server|--api-keys|--server-name|23333|--session-len`.

## 7. SGLang
- **Default port**: 30000 (`python -m sglang.launch_server`); ZeroMQ between tokenizer, scheduler and detokenizer
  processes and between nodes.
- **Flags**: `--host`, `--port`, `--api-key`, `--trust-remote-code`, `--context-length`, `--max-running-requests`,
  `--max-total-tokens`, `--enable-lora`/`--lora-paths`, `--disable-radix-cache` (RadixAttention shares prefixes
  across requests - tenant consideration), `--log-requests`, `--enable-metrics`.
- **Admin-style endpoints on the serving port (verify per version)**: `/update_weights_from_disk`,
  `/load_lora_adapter`, `/flush_cache`, `/start_profile`, `/get_server_info`.
- **Known issues (verify)**: pickle-over-ZeroMQ deserialization reports similar to vLLM's - check advisories for the pin.
- **Hardening**: bind private; `--api-key` + gateway blocking admin paths; multi-node ZMQ ports isolated; context caps.
- **Greps**: `sglang\.launch_server|lmsysorg/sglang|update_weights_from_disk|flush_cache|--max-running-requests|radix`.

## 8. LocalAI
- **Default port**: 8080 (`--address :8080`).
- **Env / flags**: `API_KEY` / `--api-keys`, `GALLERIES` and model apply endpoint (`/models/apply` installs a model
  from a gallery or URL - SSRF and code/config from remote), `MODELS_PATH`, `CORS`/`CORS_ALLOW_ORIGINS`,
  `CONTEXT_SIZE`, `THREADS`, `PARALLEL_REQUESTS`, `DISABLE_WEBUI`, P2P/federated mode tokens.
- **Hardening**: API keys set; gallery install disabled or restricted to admins; models path read-only; CORS explicit.
- **Greps**: `localai|local-ai|GALLERIES|/models/apply|MODELS_PATH|PARALLEL_REQUESTS`.

## 9. BentoML
- **Default port**: 3000 (`bentoml serve`).
- **Config**: `@bentoml.service(traffic={"timeout": ..., "max_concurrency": ...}, resources=...)`, `bentofile.yaml`,
  `http.cors`, `api_server.workers`, metrics/`/metrics`, `/docs` Swagger UI exposed in prod.
- **Code**: service methods are custom Python - apply `appsec-python-audit` to input handling (file/URL inputs,
  pickle in `bentoml.models.get(...)` for pickle-based frameworks - cross-ref supply chain).
- **Hardening**: auth middleware or gateway; `max_concurrency` and `timeout` set; request size limit; `/docs` off.
- **Greps**: `bentoml serve|@bentoml\.service|bentofile\.yaml|max_concurrency|bentoml\.models\.get`.

## 10. KServe / Seldon Core
- **KServe**: `InferenceService` CRD; predictor runtimes (vLLM, Triton, TorchServe, HF runtime, custom);
  `storageUri` (`s3://`, `gs://`, `hf://`, `pvc://`) - storage initializer credentials (service account, secret
  refs); Knative/Istio ingress gives each service a domain - auth needs Istio `AuthorizationPolicy` / `RequestAuthentication`
  or an external gateway; `networking.knative.dev/visibility: cluster-local` label for internal-only;
  `containerConcurrency`, `minReplicas`/`maxReplicas` (cost abuse via autoscale), transformer/explainer containers
  (custom code).
- **Seldon Core v1/v2**: `SeldonDeployment` / `Model` / `Server` CRDs; executor/server ports (verify per version);
  Ambassador/Istio exposure; model `storageUri` and rclone secrets.
- **Hardening**: cluster-local visibility unless public by design; AuthorizationPolicy on each service; storage
  credentials read-only and per model; autoscale max bounded; runtime images patched (apply the per-runtime section).
- **Greps**: `kind:\s*InferenceService|kind:\s*SeldonDeployment|storageUri|visibility:\s*cluster-local|AuthorizationPolicy|containerConcurrency|maxReplicas`.

## 11. TorchServe
- **Default ports**: 8080 inference, **8081 management**, 8082 metrics; gRPC 7070/7071.
- **config.properties keys**: `inference_address`, `management_address`, `metrics_address` (bind - `0.0.0.0` on
  management = critical), `allowed_urls` (regex allowlist for model registration from URL; permissive default in
  older versions), `enable_token_auth` / `disable_token_authorization` and `enable_model_api` (token auth and model
  API control introduced in newer versions - verify names and defaults for the pin), `model_store`,
  `load_models`, `default_workers_per_model`, `max_request_size`, `max_response_size`, `install_py_dep_per_model`
  (pip install at registration), `cors_allowed_origin`.
- **Management API**: `POST /models?url=...` registers a `.mar` from a URL - SSRF and arbitrary handler code
  (pickle-capable model files, custom handler Python).
- **Known issues (verify)**: "ShellTorch" disclosures in 2023 (e.g. CVE-2023-43654 SSRF via registration
  `allowed_urls`), fixed in 0.8.2 per advisory - compare with the pin.
- **Hardening**: management and metrics bound to 127.0.0.1; token auth on; `enable_model_api=false` in prod;
  `allowed_urls` restricted to internal registry; `install_py_dep_per_model=false`; `max_request_size` set.
- **Greps**: `config\.properties|management_address|inference_address|allowed_urls|enable_token_auth|enable_model_api|install_py_dep_per_model|8081`.

## 12. Ray Serve
- **Default ports**: Serve HTTP 8000; Ray dashboard 8265 (Jobs API submits arbitrary code); GCS 6379; Ray client
  10001; worker port ranges.
- **Config**: `serve.run`, `@serve.deployment(max_ongoing_requests=..., autoscaling_config=...)`, Serve config YAML
  (`http_options.host`), `ray start --head --dashboard-host=0.0.0.0`, KubeRay `RayCluster`/`RayService` service types.
- **Known issues (verify)**: dashboard/Jobs API has no auth by design in many versions; the "ShadowRay" campaign
  exploited exposed dashboards (CVE-2023-48022, disputed by the vendor as intended behaviour). Treat a reachable 8265 as RCE.
- **Hardening**: dashboard bound to localhost / not exposed by KubeRay Service; Ray ports cluster-internal with
  NetworkPolicy; Serve behind authenticating ingress; `max_ongoing_requests` and autoscaling max set; Ray token auth
  where the version supports it (verify).
- **Greps**: `ray start|dashboard-host|8265|@serve\.deployment|serve\.run|RayService|RayCluster|max_ongoing_requests`.

## 13. LiteLLM proxy (AI gateway)
- **Default port**: 4000. Admin UI at `/ui`. Postgres (`DATABASE_URL`) holds virtual keys, spend logs.
- **Config keys (`config.yaml`)**: `general_settings.master_key` (should be `os.environ/LITELLM_MASTER_KEY`, never a
  literal), `general_settings.database_url`, `litellm_settings.callbacks` / `success_callback` (Langfuse, LangSmith,
  Datadog... - INV-10), `store_prompts_in_spend_logs` / `disable_spend_logs`, `turn_off_message_logging`,
  `model_list[].litellm_params.api_key` (provider keys - should be env refs), `api_base` (internal servers it fronts),
  `max_budget`, `budget_duration`, `rpm`/`tpm`, `allowed_routes`, `enforce_user_param`, `public_routes`.
- **Env**: `LITELLM_MASTER_KEY`, `LITELLM_SALT_KEY` (encrypts stored provider credentials - must be set and never
  change silently), `UI_USERNAME`, `UI_PASSWORD`, `DATABASE_URL`, `STORE_MODEL_IN_DB`.
- **Checks**: master key used by application clients instead of scoped virtual keys; virtual keys without
  `max_budget`/`rpm_limit`/`tpm_limit`/`models` restriction; admin UI reachable publicly with default or env-less
  credentials; `/key/generate`, `/user/new`, `/model/new` reachable by non-admins; provider keys shared across
  environments (INV-09); backends it fronts (vLLM, Ollama) still directly reachable, bypassing the gateway.
- **Known issues (verify)**: several LiteLLM advisories (SSRF via `api_base`, injection, key exposure in logs) in
  2024-2025 - compare with the pin.
- **Greps**: `litellm|master_key|LITELLM_MASTER_KEY|LITELLM_SALT_KEY|UI_PASSWORD|store_prompts_in_spend_logs|success_callback|max_budget|rpm_limit|tpm_limit|api_base`.

## 14. Custom FastAPI / Flask wrappers around transformers
- **Find**: `pipeline(`, `AutoModelFor*.from_pretrained`, `model.generate(` inside a route handler; `uvicorn.run(host="0.0.0.0")`.
- **Checks**: auth dependency on the route; `max_new_tokens` taken from the request without a cap; `num_beams`,
  `num_return_sequences`, input length unbounded; `output_scores=True` / returned logits; synchronous generate on the
  event loop (one request blocks all - DoS); model name/path or `revision` chosen by the request (cross-ref supply
  chain: attacker-choosable model = Critical); `trust_remote_code=True`; file/URL inputs fetched server-side (SSRF);
  exception handlers returning tracebacks with paths and env (INV-04); `/docs` and `/openapi.json` public.
- **Hardening**: auth dependency; Pydantic model with `Field(le=...)` caps; request size limit at server/ingress;
  run generation in a bounded worker pool with timeout; fixed model id and revision from config.
- **Greps**: `from_pretrained|pipeline\(|\.generate\(|max_new_tokens|num_beams|num_return_sequences|output_scores|uvicorn\.run`.

## 15. Default port quick table (verify per version)
| Server | Inference | Admin / other |
|---|---|---|
| vLLM | 8000 | multi-node ZMQ / torch.distributed ports |
| Ollama | 11434 | same port (`/api/pull`, `/api/delete`...) |
| TGI | 80 in container (often mapped 8080) / launcher `--port` | shard sockets internal |
| Triton | 8000 HTTP, 8001 gRPC | 8002 metrics; repository API on 8000/8001 |
| llama.cpp | 8080 | `/slots`, `/props` on same port |
| LMDeploy | 23333 | proxy server |
| SGLang | 30000 | admin paths on same port; ZMQ internal |
| LocalAI | 8080 | `/models/apply` on same port |
| BentoML | 3000 | `/metrics`, `/docs` |
| KServe / Seldon | via ingress (container 8080 typical) | runtime-specific |
| TorchServe | 8080, gRPC 7070 | 8081 management, 8082 metrics, gRPC 7071 |
| Ray Serve | 8000 | 8265 dashboard/Jobs API, 6379 GCS, 10001 client |
| LiteLLM proxy | 4000 | `/ui`, `/key/*`, `/user/*`, `/model/*` on same port |

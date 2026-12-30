---
name: mlops-platform-security-audit
description: MLOps platform security method (static, files only) - inventories MLflow, Ray/Anyscale, Kubeflow/KFP, Jupyter/JupyterHub, Airflow/Prefect/Dagster ML pipelines, W&B/Neptune/Comet, Label Studio, DVC, Feast, SageMaker/Vertex/Azure ML SDKs and Hugging Face Hub tokens from code, requirements, compose/K8s/Helm/Terraform and notebooks; checks authentication, network exposure, who can submit jobs or execute code (ShadowRay class), secrets in job envs and notebook cells/outputs, artifact-store and model-registry write and stage-promotion controls, training-data lineage and poisoning paths, experiment-tracking telemetry leaks (INV-10), GPU-job egress and metadata access, model CI/CD and notebook hygiene; builds the ML lifecycle trust map. Preloaded by the mlops-platform-security-auditor subagent; use directly for "is our MLflow/Ray/Jupyter/Kubeflow setup safe" questions.
---

# MLOps platform security audit

Single question: **who can run code on, read from, or change what flows through the ML platform - data,
experiments, registry, artifacts, pipelines - and could that reach production models or credentials?**

Deep reference (per-platform checklists + search patterns): `references/mlops-platforms.md`.
Shared base: `python-ai-backend-security` -
`../python-ai-backend-security/references/ai-model-supply-chain.md` (load safety, LLM03:2025/LLM04:2025, i.e. LLM04:2026/LLM05:2026),
`../python-ai-backend-security/references/credential-containment.md` (INV-01/02/09/10),
`../python-ai-backend-security/references/privacy-pii.md` (training data),
`../python-ai-backend-security/references/llm-mcp-security.md` §13 (evidence classes).

## Why this matters
MLflow, Ray, Kubeflow, Jupyter and similar tools were built for a **trusted network**: several ship with
authentication off or absent, and some expose code-execution APIs by design. Ray's job-submission /
dashboard API has no authentication by default (CVE-2023-48022, vendor-disputed; Ray's docs say to run it
only in strictly controlled networks) and was exploited at scale ("ShadowRay") to run code on GPU clusters,
steal cloud/LLM credentials and model weights. MLflow tracking servers have had unauthenticated path
traversal / arbitrary file read (e.g. CVE-2023-1177) and other server-side issues, and its built-in auth is
off unless enabled. Kubeflow components have had SSRF/RCE-class issues. Jupyter notebooks hold plaintext
credentials and outputs, and XSS in Jupyter is effectively code execution on the server; reported attack
chains went notebook credentials -> MLflow -> model registry -> object storage. Verify each CVE's affected
range against the vendor advisory / NVD before quoting it.

## Ownership (cross-reference, do not duplicate)
| Topic | Owner |
|---|---|
| Is loading this model file safe (pickle, `torch.load`, `trust_remote_code`, artifact scan) | `ai-model-supply-chain-auditor` |
| Who can **write / promote** the model, data or artifact that gets loaded | **this skill** (`SUPPLY`) |
| Inference servers and their request path (vLLM, TGI, Triton, KServe, BentoML, Ray Serve endpoints) | `model-serving-security-auditor` |
| Generic Dockerfile/K8s/Terraform hardening (non-root, RBAC, IMDSv2, public buckets in general) | `container-iac-auditor` |
| ML-platform exposure, auth, job submission, registry, tracking, notebooks | **this skill** (`CONF`/`SUPPLY`/`CRED`/`PRIV`) |
| Full INV-01..INV-10 scorecard | `secrets-credential-auditor` (this skill feeds it INV-01/02/09/10 evidence) |

## Workflow
1. **Platform inventory** - search requirements/lockfiles, imports, compose/K8s/Helm/Terraform, CI and
   notebooks for every platform in `references/mlops-platforms.md` §1. Per platform record: version pin,
   where deployed (file), auth setting, exposure (bind address, published port, Service type, Ingress,
   security group), and who can submit code/jobs. A platform only seen as a client SDK (e.g. `mlflow` logging
   to a remote URI) is still inventoried: the server is out of tree, mark it `Unverified` and say what to check.
2. **Authentication and exposure** - per-platform checklist (reference §3-§12): auth flag/proxy present?
   `0.0.0.0` binds, `ports:` without `127.0.0.1:`, `type: LoadBalancer`/`NodePort`, public Ingress without
   an auth annotation (oauth2-proxy, IAP, OIDC), `0.0.0.0/0` security-group rules on platform ports.
3. **Code-execution surfaces** - Ray job submission / dashboard / client port, Jupyter kernels and
   terminals, Kubeflow pipeline and notebook creation, Airflow/Prefect/Dagster UI-triggered runs and
   DAG-folder write access, MLflow `pyfunc` models and `mlflow run` projects, Label Studio ML backends.
   Who can reach each one, from which network, with what identity, and what that identity can touch.
4. **Secrets in job environments and notebooks** (`CRED`, INV-01/02/09) - long-lived cloud keys, HF tokens,
   W&B/Neptune/Comet keys, MLflow tracking credentials, DB URLs in: `runtime_env={"env_vars": ...}`, KFP
   `set_env_variable`/`V1EnvVar`, Airflow Variables/Connections in code, Helm values, notebook cells
   (`%env`, `os.environ[...] =`, literal tokens) and **cell outputs** (printed env, tracebacks, `!env`,
   `!aws configure list`). Prefer workload identity / short-lived credentials scoped per job.
5. **Artifact store and registry integrity** (`SUPPLY`) - bucket policy, public access block, versioning,
   object lock, who can write the artifact root (write = swap a model = code execution for pickle formats,
   cross-ref ai-model-supply-chain). Registry stage/alias promotion (`transition_model_version_stage`,
   `set_registered_model_alias`, Vertex/SageMaker model package approval): who can promote to Production,
   is promotion gated by CI review/approval and signed digests, does serving pin a version/digest or follow
   a mutable alias/`latest`?
6. **Training data lineage and poisoning** (`SUPPLY`/`PRIV`) - where training/fine-tune/eval data comes
   from (DVC remotes, Feast sources, Label Studio exports, buckets, scraped/user data), who can write it,
   whether versions and hashes are recorded per model, whether eval sets share write paths with training
   data. Personal data in training sets: minimisation, retention, consent/lawful basis noted (engineering
   controls only, no legal conclusions; see `privacy-pii.md`).
   **Fine-tuning subversion (LLM04:2025 / LLM05:2026)** - who can trigger a fine-tune job (pipeline UI,
   CI dispatch, provider tuning API keys) or replace an adapter/LoRA in the registry or artifact store;
   fine-tune dataset and job config hashed and versioned per run; adapters carry provenance and a verified
   signature/digest; an evaluation gate (safety + task evals, backdoor/trigger probes on an eval set the
   training path cannot write) blocks promotion of an adapter or tuned model on failure. Adapter *load*
   safety is owned by `ai-model-supply-chain-auditor` (`ai-model-supply-chain.md` §5a) - cross-reference.
7. **Experiment tracking telemetry** (`PRIV`/`CRED`, INV-10) - `mlflow.log_param/log_dict/log_text/
   log_artifact`, `wandb.config`/`wandb.log`/`wandb.Table`, Neptune/Comet logging of full configs (keys),
   prompts, completions, user records or datasets to third-party SaaS; `autolog()` capturing everything;
   `wandb.init(config=vars(args))` with secret args; `save_code=True` uploading files with secrets.
8. **Network egress and metadata** - training/GPU job pods and Ray workers: NetworkPolicy egress,
   reachability of `169.254.169.254` / `metadata.google.internal`, IMDSv2 hop limit, node IAM role breadth
   (a job that can read the metadata service inherits the node's cloud role).
9. **Model CI/CD** - who can trigger training or deploy (workflow `on:` triggers, `pull_request_target`,
   manual dispatch permissions), pinned base images and pipeline component images by digest, pinned
   dependencies, reproducibility (seed/data version/code SHA recorded), deploy step pulls an approved
   registry version rather than a branch artifact.
10. **Notebook hygiene** - committed outputs (no `nbstripout` / `nbQA` / pre-commit strip hook),
    `!pip install` / `%pip install` unpinned or from URLs, `%env` secrets, `!curl | sh`, hard-coded
    `mlflow.set_tracking_uri("http://...")` to internal hosts, notebooks in production images.
11. **Versions** - compare pins against known-vulnerable ranges from `pip-audit`/`osv` output if present;
    otherwise list the pin and say "verify against the vendor advisory / NVD". No network lookups.
12. **Trust map** - assemble the ML lifecycle trust map (data -> train -> track -> register -> deploy) with
    the write-capable identities per stage; any stage writable by a broader group than the next stage's
    approver is a finding.

## Severity (rate exploitability x impact, CLAUDE.md §7)
| Condition | Severity |
|---|---|
| Code-execution API (Ray jobs/dashboard, Jupyter without token, KFP, Airflow UI) reachable from the internet or an untrusted network without auth | **Critical** |
| Live credential in a notebook cell/output, job env or Helm values committed to git | **Critical** (rotate; history persists) |
| Registry promotion or artifact-store write open to anyone who can reach the tracking server, feeding production serving | **High** (Critical if unauthenticated and internet-reachable) |
| Tracking/registry server unauthenticated but only on a private network; job env carries long-lived broad keys; training jobs can reach metadata service with broad node role | **High** if any untrusted workload shares that network, else **Medium** |
| Prompts/PII/keys logged to third-party experiment SaaS | **High** for keys, **Medium** for PII/prompts |
| Training data writable by a broader group than model approvers; no lineage | **Medium** (High if user-submitted data flows in unreviewed) |
| Committed notebook outputs without secrets/PII, unpinned `%pip install`, no nbstripout | **Low** |
Unconfirmed exposure (deployment out of tree, client SDK only) = `Needs verification`, max Medium.

## Common false positives
- `docker-compose` for local development binding to `0.0.0.0` where a production manifest exists and is
  locked down - Low, note it.
- `mlflow ui` / `jupyter lab` in README instructions for laptops - Info, unless the same command is the
  container entrypoint.
- Ray `ray.init()` with no address (local, in-process) - no exposed API.
- `wandb` in `mode="offline"`/`"disabled"` everywhere in shipped code - no third-party egress.
- Notebook outputs containing only metrics/plots.
- Managed services (SageMaker, Vertex, Azure ML) where auth is IAM-enforced - focus on role breadth and
  approval gates, not "auth off".

## Output contract
1. **Files reviewed / areas not reviewed** (with reason, e.g. "MLflow server deployed out of tree").
2. **ML platform inventory**: `platform | version pin | where deployed | auth | exposure | who can submit code/jobs | evidence (file:line)`.
3. **ML lifecycle trust map**: `stage (data / train / track / register / deploy) | system | who can write | gate/approval | integrity control (hash, signature, pinned version) | evidence`.
4. **Findings** in CLAUDE.md §6 format, IDs `SEC-CONF-NNN` (exposure/auth/config), `SEC-SUPPLY-NNN`
   (pipeline, registry, artifact, data integrity), `SEC-CRED-NNN` (keys in notebooks/job envs, INV-01/02/09),
   `SEC-PRIV-NNN` (training data, telemetry PII), numbered from 001, every value masked, each with its
   **Evidence class** (Observed / Inferred / Unverified) and cross-references to sibling owners.
5. **Hardening checklist per platform found** - from `references/mlops-platforms.md`, each item marked
   met / not met / unknown with evidence.
6. **Authorized test ideas (not executed)** - what a human with written authorisation could check in a
   staging environment (e.g. "unauthenticated GET to the Ray dashboard `/api/jobs/` from outside the VPC
   should be refused").
7. **Clean checks** (one line each, with `file:line`).
8. **Limitations** - static review only; no endpoint contacted; versions not checked against live advisories.

## Self-check before returning
- Nothing was run, imported, connected to or downloaded; no notebook was executed.
- Every secret is masked as first 4 chars + `****` + `[REDACTED len=N]`; credentials named, not valued.
- Every finding has `file:line` (notebooks: file + cell index), source -> sink, evidence class, and an ID
  matching `^SEC-(CRED|LLM|MCP|APP|DATA|SUPPLY|CONF|PRIV)-[0-9]{3}$`.
- No model-loading finding duplicated from ai-model-supply-chain; no inference-server finding duplicated
  from model-serving; generic IaC items cross-referenced to container-iac.
- Every CVE mention says "verify against the vendor advisory / NVD".

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

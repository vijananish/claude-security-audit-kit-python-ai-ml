# MLOps platforms - per-platform hardening checklists and search patterns

Static, files-only reference for `mlops-platform-security-audit`. Nothing here is to be run against a live
endpoint. Ports, flags and environment variable names are the upstream defaults at the time of writing:
confirm against the version pinned in the repo. Every CVE or "fixed in" statement must be quoted as
**"verify against the vendor advisory / NVD"** - affected ranges change and some issues are vendor-disputed.

Map findings to: OWASP A01/A02/A05:2025 (access control, misconfiguration), OWASP LLM03:2025/LLM04:2025 (supply chain,
poisoning), CWE-306 (missing authentication for critical function), CWE-284/CWE-732, CWE-798 (hardcoded
credentials), CWE-200/CWE-359, CWE-918 (SSRF), CWE-22 (path traversal), CWE-94 (code injection), and MITRE
ATLAS technique names (verify IDs at atlas.mitre.org). NIST AI 100-2 E2025 for poisoning taxonomy.

---

## 1. Inventory - where to look

| Platform | Dependency / import markers | Deployment markers |
|---|---|---|
| MLflow | `mlflow`, `mlflow-skinny`, `import mlflow`, `MLFLOW_TRACKING_URI`, `mlflow.set_tracking_uri` | `mlflow server`, `mlflow ui`, `ghcr.io/mlflow/mlflow`, port 5000, Helm `community-charts/mlflow`, `bitnami/mlflow` |
| Ray / Anyscale | `ray`, `ray[default]`, `ray[serve]`, `ray.init(address=`, `JobSubmissionClient`, `anyscale` | `ray start --head`, `rayproject/ray`, KubeRay `RayCluster`/`RayJob`/`RayService`, ports 8265/6379/10001/52365 |
| Kubeflow / KFP | `kfp`, `kfp.dsl`, `kfp.Client(host=`, `kubeflow`, `katib` | `kubeflow/manifests`, `ml-pipeline` service (8888), `centraldashboard`, `Profile`, `Notebook` CRs, `minio` in `kubeflow` ns, Istio `AuthorizationPolicy` |
| Jupyter / JupyterLab / JupyterHub | `jupyter`, `jupyterlab`, `notebook`, `jupyterhub`, `*.ipynb`, `jupyter_server_config.py`, `jupyterhub_config.py` | `jupyter lab --ip`, `jupyter/*-notebook`, `quay.io/jupyter/*`, Z2JH Helm `jupyterhub/jupyterhub`, port 8888/8000 |
| Airflow | `apache-airflow`, `from airflow import DAG`, `airflow.providers.*` | `apache/airflow` image, `AIRFLOW__*` env, `dags/` folder, port 8080 |
| Prefect | `prefect`, `@flow`, `@task`, `PREFECT_API_URL` | `prefect server start`, port 4200, `prefect.yaml` |
| Dagster | `dagster`, `@asset`, `@op`, `Definitions(` | `dagster-webserver`/`dagit`, port 3000, `dagster.yaml`, `workspace.yaml` |
| Weights & Biases | `wandb`, `wandb.init`, `WANDB_API_KEY`, `WANDB_BASE_URL` | W&B Server (self-hosted) `wandb/local` |
| Neptune | `neptune`, `neptune.init_run`, `NEPTUNE_API_TOKEN` | - |
| Comet | `comet_ml`, `Experiment(`, `COMET_API_KEY` | - |
| Label Studio / annotation | `label-studio`, `label_studio_sdk`, `LABEL_STUDIO_*`; also CVAT, Argilla, Doccano | `heartexlabs/label-studio`, port 8080 |
| DVC | `dvc`, `dvc.yaml`, `dvc.lock`, `*.dvc`, `.dvc/config` | remotes (`s3://`, `gs://`, `azure://`, `ssh://`, `http(s)://`) |
| Feast | `feast`, `feature_store.yaml`, `FeatureStore(` | `feast serve` (default 6566), registry DB/bucket, online store (Redis, DynamoDB...) |
| SageMaker | `sagemaker`, `boto3.client("sagemaker")`, `Estimator(`, `ModelPackage`, `role=` | CloudFormation/Terraform `aws_sagemaker_*` |
| Vertex AI | `google-cloud-aiplatform`, `aiplatform.init`, `CustomJob`, `PipelineJob` | Terraform `google_vertex_ai_*`, `google_workbench_instance`, `google_notebooks_instance` |
| Azure ML | `azure-ai-ml`, `azureml-*`, `MLClient(`, `command(` | Bicep/Terraform `azurerm_machine_learning_*` |
| Hugging Face Hub | `huggingface_hub`, `HF_TOKEN`, `HUGGING_FACE_HUB_TOKEN`, `push_to_hub`, `upload_folder`, `login(` | `huggingface-cli login` in Dockerfile/CI |

Generic exposure patterns (all platforms) - use Grep with a glob on `*.yml,*.yaml,*.tf,*.json,Dockerfile*,*.sh,*.toml,*.cfg,*.ini,*.py`:
- `0\.0\.0\.0`, `--host`, `--ip`, `--bind`, `dashboard-host`, `host:\s*0`
- compose `ports:` entries without a `127.0.0.1:` prefix
- `type:\s*(LoadBalancer|NodePort)`, `kind:\s*Ingress` without auth annotations
  (`nginx.ingress.kubernetes.io/auth-url`, `auth-signin`, oauth2-proxy, IAP `BackendConfig`, Istio `RequestAuthentication`)
- `cidr_blocks\s*=\s*\[\"0\.0\.0\.0/0\"\]`, `source_ranges`, `0.0.0.0/0` on ports 5000, 8265, 6379, 10001, 8888, 8080, 4200, 3000, 6566
- `hostNetwork: true` on platform pods

---

## 2. Cross-cutting checklist (apply to every platform found)

1. **AuthN on every UI and API**, enforced server-side (built-in auth or an authenticating proxy: oauth2-proxy,
   IAP, Istio + OIDC, cloud IAM). "Behind the VPN" is a mitigation, not authentication - note it as such.
2. **Private networking**: bind to localhost or a private interface; ClusterIP services; no public
   LoadBalancer; security groups restricted to known CIDRs; NetworkPolicy default-deny ingress.
3. **Code-execution surfaces listed** with who can reach them (job submission, notebook kernels/terminals,
   pipeline/DAG upload, pyfunc models, ML backends).
4. **No long-lived keys in job environments**: workload identity (IRSA/EKS Pod Identity, GKE Workload
   Identity, Azure Workload Identity), short-lived per-job credentials, least-privilege per pipeline step.
5. **Artifact store**: not public, public-access-block on, versioning + object lock (or retention) on model
   and dataset prefixes, write access limited to the pipeline identity, read limited to consumers, encryption.
6. **Registry promotion gated**: separate identity for promotion, approval in CI, serving pins an immutable
   version/digest, promotion events audited.
7. **Lineage**: model version -> code SHA + data version/hash + params recorded; reproducible from pins.
8. **Telemetry scrubbing (INV-10)**: no secrets, prompts with personal data, or raw user records sent to
   SaaS trackers; config objects filtered before `log_params`/`config=`.
9. **Egress**: training/GPU workloads cannot reach `169.254.169.254` / `metadata.google.internal` /
   `168.63.129.16` unless required; IMDSv2 with hop limit 1; egress allowlist for package/model hubs.
10. **Pinned versions and images** (digest), patched against known advisories (verify against vendor/NVD).

---

## 3. MLflow

**Why it matters:** the tracking server is the registry's front door. Built-in authentication is **off unless
enabled**; historically it has had unauthenticated path traversal / arbitrary file read (e.g. CVE-2023-1177)
and further server-side issues (verify each against the vendor advisory / NVD). Write access to the registry or
artifact root lets an attacker swap a production model; `pyfunc`/cloudpickle models execute code on load
(load safety -> ai-model-supply-chain).

**Search patterns**
- `mlflow server`, `mlflow ui`, `--host`, `--port 5000`, `--app-name basic-auth`, `--serve-artifacts`,
  `--artifacts-destination`, `--default-artifact-root`, `--backend-store-uri`, `--allowed-hosts`, `--cors-allowed-origins`
- `MLFLOW_TRACKING_URI`, `MLFLOW_TRACKING_USERNAME`, `MLFLOW_TRACKING_PASSWORD`, `MLFLOW_TRACKING_TOKEN`,
  `MLFLOW_TRACKING_INSECURE_TLS`, `MLFLOW_S3_ENDPOINT_URL`, `MLFLOW_FLASK_SERVER_SECRET_KEY`, `basic_auth.ini`
- `transition_model_version_stage`, `set_registered_model_alias`, `models:/.*/(Production|Staging|latest)`,
  `models:/.*@`, `mlflow.pyfunc.load_model`, `mlflow.autolog`, `log_param`, `log_params`, `log_dict`, `log_text`, `log_artifact`
- `--backend-store-uri` with a `postgresql://` URI that carries userinfo (user name and password before `@`) (credentials in a command line or compose file)

**Hardening checklist**
- [ ] Auth enabled (`--app-name basic-auth` with changed admin credentials and default permission `NO_PERMISSIONS`
      or `READ`), or an authenticating proxy in front; no unauthenticated route to `/api/2.0/mlflow/*` or `/ajax-api/*`.
- [ ] Bound to `127.0.0.1` / ClusterIP; not a public LoadBalancer/Ingress without auth.
- [ ] Host/origin protections configured where the version supports them (`--allowed-hosts`, CORS restricted) - verify version.
- [ ] Artifact proxying (`--serve-artifacts`) chosen deliberately: clients get no direct bucket keys, but the
      server's bucket identity becomes the blast radius - scope it to the artifact prefix.
- [ ] Backend DB and artifact credentials from a secret store, not in command lines/compose.
- [ ] Registry: permission to edit/promote models limited (MLflow per-model `MANAGE`/`EDIT` permissions); CI
      performs promotion; serving references a specific version or a protected alias, not `latest`.
- [ ] `autolog()` and `log_params(vars(args))` reviewed for secrets/PII; `MLFLOW_TRACKING_INSECURE_TLS` not true in prod.
- [ ] Version pinned and checked against advisories (verify against the vendor advisory / NVD).

**Authorized test ideas (never executed):** unauthenticated `GET /api/2.0/mlflow/experiments/search` from
outside the private network is refused; a READ-only user cannot transition a model version or set an alias.

---

## 4. Ray / Anyscale / KubeRay

**Why it matters:** Ray's dashboard and Jobs API accept code to run on the cluster. They are
**unauthenticated by default** (CVE-2023-48022, vendor-disputed - Ray's documentation says to run Ray only in a
strictly controlled network). The "ShadowRay" campaign exploited exposed clusters at scale to run code on GPU
nodes, harvest cloud/LLM/HF credentials from job environments, and exfiltrate model weights and data; later
Ray issues have also been reported as exploited (verify against the vendor advisory / NVD). Newer Ray releases
add optional token authentication - confirm the pinned version supports it and that it is enabled.

**Ports:** dashboard + Jobs REST API 8265, GCS 6379, Ray Client 10001, dashboard agent 52365, Ray Serve HTTP 8000
(serving request path -> model-serving auditor), metrics 8080.

**Search patterns**
- `ray start --head`, `--dashboard-host`, `dashboard-host: '0.0.0.0'`, `--include-dashboard`, `--ray-client-server-port`
- `ray.init(address="ray://`, `JobSubmissionClient(`, `submit_job(`, `entrypoint=`, `runtime_env=`,
  `"env_vars"`, `"pip"`, `"working_dir"`, `"py_modules"`
- KubeRay: `kind: RayCluster|RayJob|RayService`, `headGroupSpec`, `serviceType: LoadBalancer`, `rayStartParams`,
  `enableIngress: true`, `headService`
- `RAY_AUTH_MODE`, `RAY_AUTH_TOKEN` (name only; newer token auth - verify names against the pinned version's docs)

**Hardening checklist**
- [ ] Head node ports reachable only from the cluster/private network; dashboard not on `0.0.0.0` with a
      public Service/Ingress; any external access via an authenticating proxy.
- [ ] Token authentication enabled where the version supports it (verify).
- [ ] NetworkPolicy: only known clients may reach 8265/10001/6379; workers' egress allowlisted; metadata endpoint blocked.
- [ ] `runtime_env.env_vars` carries no long-lived cloud keys, HF write tokens or LLM keys; use workload identity.
- [ ] `runtime_env.pip` pinned; `working_dir` from a trusted, integrity-checked source.
- [ ] Head/worker service account least privilege (no cluster-admin, no broad bucket write).
- [ ] Version pinned and checked against advisories (verify against the vendor advisory / NVD).

**Authorized test ideas:** from outside the VPC, `GET :8265/api/jobs/` must not answer; from a non-ML namespace
pod, TCP to 8265/10001 must be blocked by NetworkPolicy.

---

## 5. Kubeflow / Kubeflow Pipelines (KFP)

**Why it matters:** KFP runs arbitrary container steps; whoever can create runs or upload pipelines executes
code with the pipeline service account. Kubeflow components have had SSRF/RCE-class issues, and artifact /
visualization endpoints can reach internal networks (verify specific CVEs against the vendor advisory / NVD).
Multi-user isolation depends on Istio + Profiles being configured correctly.

**Search patterns**
- `kfp.Client(host=`, `existing_token=`, `create_run_from_pipeline_func`, `upload_pipeline`, `dsl.component`,
  `set_env_variable`, `V1EnvVar`, `use_secret_as_env`, `base_image=`, `packages_to_install=`
- Manifests: `kind: Profile`, `AuthorizationPolicy`, `RequestAuthentication`, `dex`, `oauth2-proxy`,
  `ml-pipeline`, `ml-pipeline-ui`, `minio`, `mlpipeline-minio-artifact`, `accesskey`/`secretkey` (names), `Notebook` CRs, `katib`
- Default MinIO credentials in manifests (report masked; a default credential is still a credential finding)

**Hardening checklist**
- [ ] Central dashboard and KFP API behind Istio + OIDC (Dex/oauth2-proxy or cloud IAP); no direct exposure of
      `ml-pipeline` / `ml-pipeline-ui` Services.
- [ ] Multi-user mode with Profiles; namespace isolation enforced by `AuthorizationPolicy`; no shared admin profile.
- [ ] Default MinIO/artifact credentials replaced and stored in a secret store; artifact bucket not public.
- [ ] Pipeline components pinned by image digest; `packages_to_install` pinned; no `:latest`.
- [ ] Pipeline service account least privilege; no cluster-admin; workload identity for cloud access.
- [ ] Visualization/artifact viewers cannot fetch arbitrary URLs (SSRF) - egress restricted.
- [ ] Notebook servers: see §6; no default service account with broad RBAC.
- [ ] Version pinned and checked against advisories (verify against the vendor advisory / NVD).

**Authorized test ideas:** a user in profile A cannot list runs or read artifacts of profile B; an
unauthenticated request to the KFP API through the ingress is redirected to login.

---

## 6. Jupyter / JupyterLab / JupyterHub

**Why it matters:** a notebook server *is* a remote shell. Token-less servers are full RCE; XSS in Jupyter
equals code execution on the server. Notebooks committed to git routinely contain plaintext credentials in cells
and secrets/PII in **outputs**; reported attack chains started from notebook credentials and pivoted to MLflow,
the model registry and object storage.

**Search patterns (config / deployment)**
- `--ip=0.0.0.0`, `--ip='*'`, `--NotebookApp.token=''`, `--ServerApp.token=''`, `--NotebookApp.password=''`,
  `--allow-root`, `c.ServerApp.disable_check_xsrf = True`, `allow_origin = '*'`, `allow_remote_access`,
  `--no-browser` with published 8888
- JupyterHub: `authenticator_class`, `DummyAuthenticator`, `NullAuthenticator`, `allow_all`, `admin_users`,
  `c.Spawner.environment`, `JUPYTERHUB_API_TOKEN`, `api_tokens`, `services` with `admin: true`
- Zero-to-JupyterHub Helm: `proxy.service.type: LoadBalancer`, `hub.config.Authenticator`, `singleuser.networkPolicy.enabled`,
  `singleuser.serviceAccountName`, `singleuser.extraEnv`, `cloudMetadata.blockWithIptables` (should not be false)

**Search patterns (notebook content - `.ipynb` is JSON; Grep with glob `*.ipynb`, prefer `files_with_matches`)**
- Cells: `%env `, `os.environ\[`, `api_key\s*=`, `token\s*=`, `password\s*=`, `aws_access_key_id`, `login(token=`,
  `wandb.login(key=`, `!huggingface-cli login`, `!aws configure`, `set_tracking_uri("http`
- Outputs: `"outputs": [` blocks with `"name": "stdout"` containing env dumps, `!env`, `!printenv`, tracebacks
  with connection strings, `df.head()` of personal data (`email`, `phone`, `ssn`, `dob`, `address`)
- Installs: `!pip install`, `%pip install` without `==`, `git+https://`, `!curl .* \| (ba)?sh`
- Hygiene: absence of `nbstripout` in `.pre-commit-config.yaml` / `.gitattributes` (`filter=nbstripout`), no `nbQA`

**Hardening checklist**
- [ ] Token/password or Hub auth always on; never `token=''`; XSRF check on; no `allow_origin='*'`.
- [ ] Bound to localhost or behind JupyterHub/authenticating proxy; no public LoadBalancer.
- [ ] JupyterHub: real authenticator (OAuth/OIDC/LDAP), explicit `allowed_users`/groups, minimal `admin_users`,
      API tokens scoped (roles), not hard-coded.
- [ ] Single-user pods: NetworkPolicy on, cloud metadata blocked, non-root, minimal service account, no
      long-lived cloud keys in `extraEnv`.
- [ ] Notebooks in git stripped of outputs (nbstripout/pre-commit); no credentials in cells; secrets via env/secret manager.
- [ ] `%pip install` pinned; notebooks not shipped in production images.
- [ ] Version pinned and checked against advisories (verify against the vendor advisory / NVD).

**Authorized test ideas:** unauthenticated request to `/api/kernels` is refused; a single-user pod cannot reach
`169.254.169.254`; CI fails a PR that adds a notebook with non-empty outputs.

---

## 7. Airflow / Prefect / Dagster (ML pipelines)

**Why it matters:** whoever can write the DAG/flow code location or trigger runs with parameters executes code
with the orchestrator's credentials (often broad: warehouse, buckets, registry). UIs have historically had
auth-bypass and information-disclosure issues (verify against the vendor advisory / NVD).

**Search patterns**
- Airflow: `AIRFLOW__WEBSERVER__EXPOSE_CONFIG`, `AIRFLOW__API__AUTH_BACKENDS` (`...deny_all` vs `...basic_auth`/`default`),
  `AUTH_ROLE_PUBLIC`, `AIRFLOW__CORE__FERNET_KEY` (name; value never), `AIRFLOW__WEBSERVER__SECRET_KEY`,
  `_AIRFLOW_WWW_USER_USERNAME`/`_AIRFLOW_WWW_USER_PASSWORD` defaults in compose, `Variable.get(`, `Connection(`,
  `conn_uri`, `BashOperator(bash_command=` with `{{ dag_run.conf`/`params` (template injection), `KubernetesPodOperator(env_vars=`
- Prefect: `PREFECT_API_URL`, `PREFECT_SERVER_API_HOST`, `PREFECT_SERVER_API_AUTH_STRING` (newer, verify), `Secret.load`, `prefect.yaml` `pull:` steps from git
- Dagster: `dagster-webserver -h 0.0.0.0`, `dagit -h`, `workspace.yaml` code locations, `EnvVar(`, run launcher config

**Hardening checklist**
- [ ] UI/API authenticated (Airflow RBAC with no public role and API auth backend not open; Prefect/Dagster OSS
      have limited or no built-in auth -> authenticating proxy required).
- [ ] `expose_config` off; Fernet and webserver secret keys from a secret store and rotated; default users removed.
- [ ] DAG/flow code location write access restricted to CI; git-sync from a protected branch.
- [ ] `dag_run.conf`/params never interpolated into shell commands or SQL.
- [ ] Connections/Variables in a secrets backend, not in code; per-task least-privilege credentials.
- [ ] Worker pods: NetworkPolicy, metadata endpoint blocked, workload identity.

---

## 8. Experiment tracking SaaS - Weights & Biases, Neptune, Comet (INV-10)

**Why it matters:** these send configs, metrics, code, environment details and artifacts to a third party.
Common leaks: API keys in `config`, full CLI `args` objects, prompts/completions with personal data, sample
tables of user records, uploaded source with hard-coded secrets, environment/host details.

**Search patterns**
- `wandb.init(config=`, `config=vars(args)`, `config=dict(os.environ`, `wandb.config.update`, `wandb.Table`,
  `wandb.log({"prompt"`, `save_code=True`, `wandb.save(`, `log_artifact`, `WANDB_API_KEY`, `wandb.login(key=`
- `neptune.init_run(api_token=`, `run["parameters"] =`, `NEPTUNE_API_TOKEN`, `source_files=`
- `comet_ml.Experiment(api_key=`, `log_code`, `log_env_details`, `log_env_host`, `log_git_metadata`, `COMET_API_KEY`
- `mlflow.autolog`, LLM tracing integrations (`mlflow.openai.autolog`, `wandb.integration.openai`, Weave) capturing prompts

**Hardening checklist**
- [ ] API keys only from env/secret store, never in code or notebooks; separate keys per environment and team.
- [ ] Logged config built from an allowlist of hyperparameters, not `vars(args)` / full settings objects.
- [ ] Prompts, completions and dataset samples redacted or not logged when they may contain personal data;
      provider data terms (retention, region) recorded (engineering controls only).
- [ ] `save_code`/`log_code`/env-detail logging off or reviewed; offline/self-hosted mode for sensitive projects.
- [ ] Project visibility private; team membership reviewed.

---

## 9. Label Studio and annotation tools (CVAT, Argilla, Doccano)

**Why it matters:** annotators can change labels (poisoning), the tool stores raw training data (often personal
data), and Label Studio has had SSRF, XSS and access-control issues (verify against the vendor advisory / NVD).

**Search patterns**
- `LABEL_STUDIO_DISABLE_SIGNUP_WITHOUT_LINK`, `LABEL_STUDIO_USERNAME`, `LABEL_STUDIO_PASSWORD`, `LABEL_STUDIO_USER_TOKEN`,
  `LOCAL_FILES_SERVING_ENABLED`, `LOCAL_FILES_DOCUMENT_ROOT`, `SSRF_PROTECTION_ENABLED`, `ML backend` URLs, `label_studio_sdk.Client(api_key=`

**Hardening checklist**
- [ ] Open sign-up disabled; SSO; roles separate annotator / reviewer / admin.
- [ ] Not exposed publicly; local file serving off or tightly rooted; SSRF protection on (verify setting for the version).
- [ ] Storage connections use scoped read-only credentials; export bucket not public.
- [ ] Label changes reviewed (agreement metrics, reviewer approval) before export to training.
- [ ] Data retention and access for personal data in tasks defined.

---

## 10. DVC and Feast (data lineage and feature stores)

**DVC search patterns:** `.dvc/config` remotes (`url = s3://...`, `url = https://` remotes with userinfo before `@` - mask),
`credentialpath`, `access_key_id`, `.dvc/config.local` (secret file - path only), `dvc.lock` `md5`/`hash`,
`dvc push` in CI with broad keys.

**DVC checklist**
- [ ] No credentials in committed `.dvc/config`; `config.local` gitignored.
- [ ] Remote bucket private, versioned, write limited to the data pipeline identity.
- [ ] `dvc.lock` committed so each model maps to dataset hashes (lineage, rollback after poisoning).

**Feast search patterns:** `feature_store.yaml` `registry:`, `online_store:` `connection_string`/`password`
(mask), `offline_store`, `feast serve`, `--host 0.0.0.0`, `auth:` block (newer versions - verify), `feast apply` in CI.

**Feast checklist**
- [ ] Store connection secrets from env/secret store, not `feature_store.yaml`.
- [ ] Feature server not public; auth configured where supported (verify version).
- [ ] Registry and source tables write-limited (feature poisoning = training and inference poisoning).
- [ ] Features containing personal data identified; online store access scoped.

---

## 11. Managed ML platforms - SageMaker, Vertex AI, Azure ML

Auth is IAM-enforced; focus on **role breadth, network isolation, notebook exposure and approval gates**.
(Generic IAM/Terraform hardening -> container-iac-auditor; cross-reference.)

**Search patterns**
- SageMaker: `role=` ARNs with `AmazonSageMakerFullAccess`/`*`, `enable_network_isolation`, `EnableNetworkIsolation`,
  `subnets=`/`VpcConfig`, `aws_sagemaker_notebook_instance` `direct_internet_access = "Enabled"`, `root_access = "Enabled"`,
  `ModelApprovalStatus`, `update_model_package`, `environment=` on Estimator/Model, `aws_sagemaker_domain` `app_network_access_type = "PublicInternetOnly"`
- Vertex: `service_account=` (default compute SA = broad), `network=`, `enable_web_access`, `google_workbench_instance`
  `disable_public_ip`, `Model.upload` / `aliases=["default"]`, `PipelineJob(... enable_caching`, `environment_variables=`
- Azure ML: `public_network_access`, `ssh_public_access_enabled`, `identity`, `environment_variables=`, `ComputeInstance`,
  registry `model` versions, managed online endpoint `auth_mode` (serving -> model-serving auditor)

**Checklist**
- [ ] Execution roles per job/pipeline, least privilege, no `*` on S3/GCS/registry.
- [ ] Training in VPC/private network; network isolation where data allows; no public notebook IPs.
- [ ] Notebook root access off; idle shutdown; no long-lived keys in notebook environments.
- [ ] Model registry approval status required before deploy; deploy job reads only approved versions.
- [ ] No secrets in `environment=` / `environment_variables=` (use secret manager references).

---

## 12. Hugging Face Hub tokens and publishing

**Search patterns:** `HF_TOKEN`, `HUGGING_FACE_HUB_TOKEN`, `HUGGINGFACE_TOKEN`, `login(token=`, `huggingface-cli login --token`,
`push_to_hub(`, `upload_folder(`, `create_repo(private=False`, `use_auth_token=` (deprecated), `hf_` literals (mask).

**Checklist**
- [ ] Read-only fine-grained tokens for training/serving pulls; write tokens only in the publish job.
- [ ] Tokens not baked into images (`huggingface-cli login` in Dockerfile = token in a layer), not in notebooks.
- [ ] Organisation repos private by default; publishing gated by review.
- [ ] Pulls pinned to commit SHA (load safety and pins -> ai-model-supply-chain).

---

## 13. ML lifecycle trust map - how to build it

| Stage | Typical systems | Questions |
|---|---|---|
| Data | buckets, DVC remotes, Feast sources, Label Studio exports, warehouses, scraped/user feeds | Who can write? Versioned + hashed? Personal data? Eval set on a separate write path? |
| Train | Ray, KFP, Airflow/Prefect/Dagster, SageMaker/Vertex/Azure ML jobs, notebooks | Who can submit/trigger? Which identity/keys does the job get? Egress/metadata? Pinned images/deps? |
| Track | MLflow, W&B, Neptune, Comet | Auth? Public? What is logged to SaaS (INV-10)? |
| Register | MLflow registry, SageMaker Model Registry, Vertex Model Registry, Azure ML registry, HF Hub | Who can create versions / promote / move aliases? Approval? Signed digest? |
| Deploy | CI/CD, KServe/Seldon/BentoML/SageMaker endpoints | Pulls an immutable approved version? Who can trigger? (serving runtime -> model-serving auditor) |

A finding exists wherever an earlier stage is writable by a **broader** set of identities than the approver of
a later stage (e.g. any notebook user can write the artifact root that production serving loads from), or
wherever integrity (hash, signature, immutable version) is lost between stages.

---

## 14. Severity anchors (with CLAUDE.md §7)

- Unauthenticated Ray Jobs API / Jupyter kernel API / KFP / orchestrator UI reachable from the internet: **Critical**, `SEC-CONF`.
- Live key in notebook cell or output, job env, Helm values: **Critical**, `SEC-CRED`, rotate; history persists.
- Unauthenticated MLflow with registry write feeding production: **High** (Critical if internet-reachable), `SEC-SUPPLY`.
- Default MinIO/Airflow/Label Studio credentials in manifests: **High** if the service is reachable beyond the
  pod network, else Medium, `SEC-CRED`.
- Training job reaches metadata endpoint with broad node role: **High** if untrusted code (user data, third-party
  packages, notebooks) runs there, else Medium, `SEC-CONF`.
- Keys logged to SaaS tracker: **High** (`SEC-CRED`, INV-10); PII/prompts logged: **Medium** (`SEC-PRIV`).
- Out-of-tree deployment, only a client SDK seen: `Needs verification`, max **Medium**, evidence class `Unverified`.

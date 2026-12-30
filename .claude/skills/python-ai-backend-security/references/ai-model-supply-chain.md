# AI model and ML supply chain - LLM03:2025 / LLM04:2026 Supply Chain, LLM04:2025 / LLM05:2026 Data & Model Poisoning

Topics adapted from the "Model & ML Supply Chain" section of skill 16-ai-llm-security in
github.com/Masriyan/Claude-Code-CyberSecurity-Skill (MIT, author Masriyan), rewritten for a static,
white-box review of Python backends. Map findings to OWASP LLM03:2025 Supply Chain / LLM04:2025 Data
and Model Poisoning (2026 edition: LLM04:2026 / LLM05:2026; crosswalk in `llm-mcp-security.md` §16) and
MITRE ATLAS (cite technique names; verify IDs against atlas.mitre.org).

## 1. Why it matters
Many model formats are **pickles**: loading one runs arbitrary code with the service's credentials,
before any of your code sees the weights. A model download is therefore a dependency install. Adapters
(LoRA), tokenizers, datasets with loading scripts, and "custom code" repositories carry the same risk.

## 2. Inventory (code side) - grep these load sites
| Load site | Risk | Safe pattern |
|---|---|---|
| `torch.load(path)` (without `weights_only=True`; default changed to True in torch 2.6, check the pinned version) | Pickle code execution | `weights_only=True`, or safetensors |
| `pickle.load`, `joblib.load`, `dill.load`, `cloudpickle.load`, `pandas.read_pickle` | Code execution | Safe format; never load from user-reachable paths |
| `numpy.load(..., allow_pickle=True)` | Code execution via object arrays | `allow_pickle=False` |
| `transformers` `from_pretrained(..., trust_remote_code=True)`; `AutoModel` on a repo with custom code | Runs Python from the model repo | `trust_remote_code=False`; vendor reviewed code |
| `from_pretrained` / `hf_hub_download` / `snapshot_download` **without `revision=<commit sha>`** | Repo can change under you (rug pull) | Pin a commit SHA; mirror internally |
| `datasets.load_dataset(..., trust_remote_code=True)` | Dataset loading script executes | Parquet/Arrow without scripts |
| `keras.models.load_model` with `Lambda` layers / `custom_objects`; `safe_mode=False` | Code execution | `safe_mode=True` (Keras 3), no Lambda from untrusted sources |
| `tf.saved_model.load` / `tf.keras` from untrusted sources | Arbitrary graph ops (file/network ops) | Trusted provenance only |
| `peft.PeftModel.from_pretrained` (adapters) | Same as models; often overlooked | Same controls as base model |
| `sentence_transformers.SentenceTransformer(name)` | Downloads model + possibly custom modules | Pin revision; trusted orgs |
| `mlflow.pyfunc.load_model`, `cloudpickle` model registries | Pickled Python models | Registry access control; signed artifacts |
| `langchain` `load_chain`/`load_prompt`/hub pulls, serialized agents | Deserialisation of configs that can name arbitrary classes | Build chains in code |
| Model path or name taken from **request input, DB rows, or LLM output** | Attacker chooses what is loaded | Allowlist of model IDs |

## 3. Inventory (artifact side)
- Run the static scanner (no loading, no network):
  `python3 .claude/skills/python-ai-backend-security/scripts/model_artifact_scan.py <repo-or-models-dir> --json security-reports/raw/model-artifacts.json | python3 security/scripts/redact.py`
  Verdicts: DANGEROUS (imports `os.system`, `subprocess`, `eval`, ...) -> Critical if the file is loaded
  in production; REVIEW (builds arbitrary objects or unresolvable imports) -> needs a human or a dedicated
  scanner (modelscan, picklescan) before use; PICKLE-OK -> still prefer safetensors; SAFE-FORMAT.
- Large binaries in git or Git LFS, `models/`, `checkpoints/`, `weights/`, Docker `COPY` of model dirs,
  download scripts in Dockerfiles/entrypoints (`wget`/`curl` of weights with no checksum).

## 4. Provenance and integrity
- Source organisation and repository, pinned commit, licence; internal mirror or registry with access control.
- Checksums or signatures verified at download/startup (SHA-256 recorded next to the pin); Sigstore/model
  signing where the organisation supports it.
- Who can push to the model registry or bucket the service loads from (write access = code execution).
- ML library CVEs (torch, transformers, tensorflow, keras, onnxruntime, llama-cpp-python, vllm,
  langchain): cross-check `security-reports/raw/pip-audit_*.json` and `osv.json`.

## 5. Data and model poisoning (LLM04:2025)
- Fine-tuning or embedding pipelines that ingest user-submitted or scraped data without provenance,
  filtering, deduplication or review.
- Feedback loops: user ratings or conversations automatically fed into training or RAG indexes.
- Evaluation sets that can be modified by the same people/paths that modify training data.
- No record of which data version produced which model (cannot roll back a poisoned model).
- Scope note (LLM05:2026): durable poisoning (training/fine-tune data, adapters, RAG ingestion) is
  LLM05:2026; instructions that only act at inference time stay LLM01:2026 Prompt Injection.

### 5a. Fine-tuning subversion (LLM05:2026)
| Check | What to look for | Safe pattern |
|---|---|---|
| Dataset integrity | Fine-tune datasets in writable buckets/tables, no hash recorded per job, user/feedback data merged in unreviewed | Versioned, hashed dataset per job; write access limited to data owners; review of new sources |
| Job control | Who can call `fine_tuning.jobs.create` / SageMaker/Vertex tuning jobs / training CLI, from which CI triggers or API endpoints | Restricted role; jobs only from reviewed CI; job config (base model, hyperparameters, data URI) pinned |
| Adapter/LoRA replacement | `PeftModel.from_pretrained`, `load_adapter`, `set_adapter`, `load_lora_weights` with paths from config, DB, request input or a mutable registry alias | Allowlisted adapter IDs; pinned revision/digest; write access to adapter store = model-change authority |
| Adapter provenance and signing | Adapters downloaded from public hubs without pin or checksum; no signature | Pinned commit, SHA-256 verified at load, Sigstore/model signing where supported; safetensors only |
| Evaluation gate | Adapter or fine-tuned model promoted without passing evals | Required safety + task evals and backdoor/trigger probes on a held-out set the training path cannot write; promotion blocked on failure |
Adapters are small and swapped often, so they are the cheapest place to plant a backdoor - review them
with the same rigour as the base model.

## 6. Third-party AI components are dependencies
LLM SDK plugins, agent toolkits, MCP servers and Claude/IDE skills are code and instructions executed
with your credentials: pin, review and scan them (see `skill-supply-chain.md` and section 9 of
`llm-mcp-security.md`).

## 7. Reporting
Area `SUPPLY` (category LLM03:2025 / LLM04:2026, LLM04:2025 / LLM05:2026). State: the load site (`file:line`), what is loaded and from where,
who controls that source, whether the revision is pinned, the scanner verdict for any artifact in the repo,
and the evidence class (Observed / Inferred / Unverified - see `llm-mcp-security.md` section 13).

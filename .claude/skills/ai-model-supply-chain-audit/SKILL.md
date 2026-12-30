---
name: ai-model-supply-chain-audit
description: AI/ML supply-chain method (OWASP LLM03:2025 / LLM04:2026 Supply Chain, LLM04:2025 / LLM05:2026 Data and Model Poisoning, incl. fine-tuning subversion) - model, adapter, embedding and dataset load sites (torch.load, pickle/joblib, numpy allow_pickle, from_pretrained trust_remote_code, unpinned Hugging Face revisions, Keras Lambda layers, MLflow/cloudpickle registries), static scan of model files without loading them, provenance, checksums and registry write access, ML library CVEs, and training/fine-tune/RAG ingestion poisoning paths. Preloaded by the ai-model-supply-chain-auditor subagent; use directly for "is it safe to load this model" questions.
---

# AI model and ML supply-chain audit

Reference: `../python-ai-backend-security/references/ai-model-supply-chain.md`; evidence contract in
`../python-ai-backend-security/references/llm-mcp-security.md` §13.
Scanner: `../python-ai-backend-security/scripts/model_artifact_scan.py` (static pickle-opcode walk; never
loads, imports or unpickles; no network; `--self-test` available).

## Workflow
1. **Load sites** - Grep (`type: py`): `torch.load`, `pickle.load`, `joblib.load`, `dill`, `cloudpickle`,
   `read_pickle`, `allow_pickle=True`, `trust_remote_code`, `from_pretrained`, `hf_hub_download`,
   `snapshot_download`, `load_dataset`, `load_model`, `custom_objects`, `safe_mode`, `PeftModel`,
   `SentenceTransformer`, `mlflow`, `load_chain`. Per site: what, from where, who controls the source,
   pinned revision?, can request input / DB rows / LLM output choose it?
2. **Artifacts** -
   `python3 .claude/skills/python-ai-backend-security/scripts/model_artifact_scan.py . --json security-reports/raw/model-artifacts.json | python3 security/scripts/redact.py`.
   Also model downloads in Dockerfiles/entrypoints/scripts and whether checksums are verified.
3. **Provenance and integrity** - pins, checksums/signatures, internal mirror, registry/bucket write
   access, ML library versions vs `pip-audit` / `osv` output.
4. **Poisoning (LLM04:2025)** - fine-tune/embedding/feedback pipelines ingesting user or scraped data;
   provenance, filtering, review, dataset versioning, rollback.
5. **Fine-tuning subversion (LLM05:2026)** - integrity of fine-tune datasets and jobs (hashes recorded,
   write access to the dataset and job config); who can trigger a fine-tune or replace an adapter/LoRA
   (`PeftModel.from_pretrained`, `load_adapter`, `set_adapter`, provider fine-tune APIs such as
   `fine_tuning.jobs.create`, adapter paths from config/DB); adapter provenance and signing (pinned
   revision, checksum/signature verified at load); an evaluation gate (safety + task evals, backdoor/trigger
   probes) that must pass before an adapter or fine-tuned model is promoted. Registry/promotion workflow
   is owned by `mlops-platform-security-audit` - cross-reference.

## Severity
DANGEROUS artifact loaded in production, or attacker-choosable model source = Critical;
third-party `trust_remote_code=True` or unpinned third-party model = High; pinned trusted source without
checksum = Medium; REVIEW artifact not loaded anywhere = Low.

## Output contract
1. Files reviewed / areas not reviewed.
2. Model inventory: `load site | artifact/model id | source | pinned? | format | scanner verdict | who can change the source`.
3. Findings in CLAUDE.md §6 format, area `SUPPLY` (LLM03:2025 / LLM04:2026, LLM04:2025 / LLM05:2026), each with its evidence class.
4. Clean checks (safe formats, pinned trusted sources, `weights_only=True`).

## Self-check before returning
Nothing was loaded, imported or downloaded; every artifact in the tree has a scanner verdict.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

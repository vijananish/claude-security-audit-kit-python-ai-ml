---
name: ml-privacy-attack-audit
description: "Model-level privacy attack method (NIST AI 100-2 E2025; OWASP LLM02:2025 / LLM02:2026). Training/fine-tuning data flows from code with consent, PII scrubbing, tenant mixing and retention; exposure surfaces for membership inference, training-data extraction, model extraction/inversion and attribute inference; memorization eval and PII output filters; erasure/unlearning; provider terms; DP/federated learning. Produces data-flow table, attack-surface matrix and never-executed eval plan. Preloaded by ml-privacy-attack-auditor; use for training-data leak or fine-tune-on-customer-data questions."
---

# ML privacy-attack audit

Reference: `references/ml-privacy-attacks.md` (taxonomy, exposure signals, defenses, evaluation plan rows).
Shared: `../python-ai-backend-security/references/llm-mcp-security.md` §13 (evidence contract) and §15
(test-plan conventions); `../python-ai-backend-security/references/privacy-pii.md` (PII categories).

## Ownership (do not duplicate)
| Topic | Owner |
|---|---|
| PII in databases, logs, caches; DSAR across DB/storage; retention jobs | `data-layer-audit` - cite its IDs |
| Poisoning of training/fine-tune data, unsafe model loading, model provenance | `ai-model-supply-chain-audit` |
| Retrieval corpus, vector-store isolation, embeddings at rest | `rag-pipeline-security-auditor` |
| Inference server config, auth, ports, resource limits | `model-serving-security-auditor` |
| Training platform, registries, pipelines, notebook servers (access control, not data content) | `mlops-platform-security-auditor` |
| Prompt injection, PII in prompts to providers | `llm-prompt-security-audit` |
| Legal framework mapping | `compliance-mapping` |
| **This skill** | What a **model** learned (training/fine-tune/feedback data), what its served outputs let an attacker infer or copy, memorization testing, erasure from models, provider training terms, DP and federated learning |

Embeddings are in scope only when **returned via an API** or **used as training data**.

## Workflow
1. **Model inventory** - Grep (`type: py`, plus `*.yaml`, `*.toml`, `*.ipynb`, `Dockerfile`, `*.md`):
   `fine_tuning.jobs`, `FineTuningJob`, `create_model_customization_job`, `fine_tune`, `Trainer(`,
   `SFTTrainer`, `DPOTrainer`, `PPOTrainer`, `RewardTrainer`, `peft`, `LoraConfig`, `get_peft_model`,
   `train_test_split`, `.fit(`, `xgboost`, `lightgbm`, `torch.optim`, `opacus`, `PrivacyEngine`,
   `tensorflow_privacy`, `flwr`, `tensorflow_federated`, `syft`. One row per model: base, trained/fine-tuned
   on what, by which script, where the output model/adapter goes, who queries it.
2. **Training data flows** - trace each training input back to its source table, export, log or feedback
   capture (`thumbs`, `feedback`, `rating`, `preference`, `chosen`/`rejected`, `improve`, `training_opt`,
   `consent`, `allow_training`). Per flow check: consent/purpose flag enforced **in the query or export**
   (not only in UI); PII scrubbing (Presidio, regex, custom) before export; dedupe; tenant scoping (does one
   tenant's data train a model served to other tenants?); test/eval split leakage of real user data;
   retention of exported JSONL snapshots, uploaded provider files (`files.create`, S3 training buckets) and
   intermediate checkpoints. Data files: schema/header only, field **types** only.
3. **Exposure surfaces** - for each served model trace response construction to the client:
   `logprobs`, `top_logprobs`, `echo`, `return_full_text`, `output_scores`, `predict_proba`,
   `decision_function`, raw logits, confidence/score fields, raw embedding vectors in responses, forced
   `temperature=0`/`seed` with user-chosen prompts, `n`/`best_of` multipliers, model/adapter/weights download
   routes or public buckets, model metadata endpoints. Then the controls: auth per key, per-key query
   budgets and rate limits, rounding/top-1-only outputs, batch limits, abuse monitoring.
4. **Attack-surface matrix** - for each model, rate membership inference, training-data extraction, model
   extraction, model inversion and attribute inference (plus user inference for fine-tuned LLMs) as
   Yes / Partial / No using the signals in the reference. Partial = surface present but a control narrows it.
5. **Memorization and leakage evaluation** - canaries inserted in training data, extraction/MIA test
   suites, PII or canary output filters on responses, re-evaluation gates after each fine-tune (safety
   **and** leakage). Present filters are "present, effectiveness unverified" - never effective.
6. **Erasure and unlearning** - for a user who asks for deletion: is their data removed from training
   exports, provider-uploaded files, feedback logs, eval sets, and is the fine-tuned model/adapter
   retrained or rolled back? Is lineage recorded (which dataset version trained which model)? Claims of
   "unlearning" without retraining are Unverified.
7. **Provider data terms** - from config and repo docs only: training-on-customer-data opt-out, retention,
   zero-data-retention, region, fine-tuned model ownership/deletion. Absent = open question, never a finding
   by itself and never a legal conclusion.
8. **Classical ML** - sklearn/xgboost/torch classifiers on personal data served with probabilities:
   MIA and attribute inference exposure; overfitting signals (no held-out evaluation, no regularisation, tiny
   datasets).
9. **Aggregation and DP** - analytics models or dashboards built from personal data: DP-SGD/Opacus or
   noise addition, epsilon recorded, small-cohort suppression (k-thresholds).
10. **Federated / on-device learning** - if present: secure aggregation, update clipping and DP noise, raw
    gradient upload (gradient inversion risk), on-device model export.
11. **Evidence class** for every finding (Observed / Inferred / Unverified); actual memorization or
    extractability is always Unverified from static review - the exposure surface may be Observed.
12. **Evaluation plan** - one row per Partial/Yes matrix cell or Unverified control: goal, technique family
    (named only), access level, pass criteria, owner. Never executed, no working attack code.

## Severity guidance
- Customer/tenant personal data fine-tunes a model served to **other** tenants or the public, with no
  scrubbing or consent filter: High (Critical if the data includes T1 categories - credentials, government
  IDs, health, financial - and the endpoint is unauthenticated).
- Conversations or feedback exported for training with consent flag ignored or absent in the export query:
  High (`PRIV`).
- `logprobs`/`top_logprobs`/`predict_proba` returned to untrusted clients for a model trained on personal
  data, no per-key budget: Medium; Low if the model was trained only on public or synthetic data.
- Fine-tuned weights/adapters downloadable without auth from a model trained on personal data: High.
- Raw embeddings of personal text returned via API (inversion surface): Medium.
- No memorization evaluation or re-evaluation gate after fine-tuning on personal data: Medium.
- No erasure path from fine-tuned models/feedback logs: Medium; Low if training data is non-personal.
- Provider terms not recorded: Info / open question.
Cap at Medium when reachability or training-data content is `Needs verification` (CLAUDE.md §3.9).

## Common false positives
Fine-tuning only on public, synthetic or licensed non-personal corpora (confirm from the data schema, not the
filename). Logprobs used server-side only (e.g. classification thresholds) and never serialised to clients.
Base-provider models never fine-tuned by the team - memorization of the provider's pretraining data is the
provider's risk; record as Info. Embeddings computed and stored but never returned. A `seed`/`temperature=0`
setting on an internal batch job with no user-chosen input.

## Output contract
1. Files reviewed / areas not reviewed (including data files classified by schema only).
2. **Model data-flow table**: model | trained/fine-tuned on | contains personal data? | consent/purpose
   evidence | who queries it | outputs exposed | erasure path.
3. **Attack-surface matrix**: model x {membership inference, training-data extraction, model extraction,
   model inversion, attribute inference} -> Yes / Partial / No with `file:line` evidence.
4. Findings in CLAUDE.md §6 format, areas `PRIV` (primary), `LLM` (outputs leaking data, extraction via API),
   `DATA` (training data stores and snapshots), numbered from 001 per area, each with OWASP LLM02:2025 (or
   LLM10:2025 for extraction via unbounded queries) / NIST AI 100-2 attack name, CWE-359 / CWE-200 / CWE-212 /
   CWE-770 as fits, and an evidence class.
5. Clean checks (with `file:line`) and open questions (provider terms, data content not visible).
6. **Recommended evaluation plan** (never executed).
7. Limitations - static review cannot measure memorization, overfitting or actual extractability.

## Self-check before returning
- Every finding names the model, the data it learned from (by field type), the exposed surface or missing
  control, and who can reach it.
- No row, sample or value from a training dataset appears anywhere in the output.
- No legal conclusion; no new area code; no claim that a filter, DP setting or unlearning step is effective.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

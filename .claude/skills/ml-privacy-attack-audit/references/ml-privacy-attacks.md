# ML Privacy Attacks - Review Guide (areas PRIV, LLM, DATA)

Static, read-only guidance for finding **model-level** privacy exposure in a Python AI backend: what a model
learned from personal data, and what its served outputs let an attacker infer, reconstruct or copy.
PII inventory, storage, logging and DSAR across databases belong to `privacy-pii.md` and `data-layer-audit`.
Engineering controls only - no legal conclusions (GDPR, India DPDP Act, CCPA/CPRA, HIPAA).

## Contents
1. Taxonomy
2. Why this matters for fine-tuned LLMs
3. Exposure signals per attack (what to grep, what raises or lowers exposure)
4. Training and fine-tuning data flows
5. Erasure and unlearning
6. Provider data terms
7. Defenses and how to recognise them in code
8. Attack-surface matrix rules
9. Evaluation plan template (never executed by the kit)
10. Finding mapping

## 1. Taxonomy
NIST AI 100-2 E2025 (Adversarial Machine Learning taxonomy) groups privacy attacks by what leaks:

| Attack | NIST class | Attacker learns | Typical access needed |
|---|---|---|---|
| Membership inference (MIA) | Data privacy | Whether a specific record/person was in the training set | Query access; stronger with confidence scores or logprobs |
| Training-data extraction | Data privacy | Verbatim training sequences (names, contacts, secrets) | Generation access; many queries |
| Attribute inference | Data privacy | A sensitive attribute of a known record (e.g. diagnosis from other features) | Query access + partial record; probability outputs |
| Model inversion | Data privacy | A representative reconstruction of a class or input (faces, text from embeddings) | Confidence scores, gradients or raw embeddings |
| User inference (fine-tuned LLMs) | Data privacy | Whether a given user's data was used to fine-tune | Query access + a few samples of that user's writing |
| Model extraction (stealing) | Model privacy | A functional copy of the model, or its weights/adapters | High query volume, rich outputs, or direct artifact download |

Attacks compose: a membership-inference oracle turns blind extraction (generate and hope) into **targeted**
extraction (generate candidates, keep those the model "recognises"). Model extraction yields a local copy on
which every other attack runs without rate limits.

## 2. Why this matters for fine-tuned LLMs
- Large language models memorize; Carlini et al. extracted verbatim training sequences from GPT-2, including
  names, phone numbers, email and physical addresses. Duplicated sequences are memorized far more readily.
- **Safety alignment does not remove memorized data.** It suppresses emission under normal prompting only.
- **Fine-tuning can undo safety alignment.** After that, a model can be prompted to emit training data (the
  Nasr et al. line of work on extractable memorization). A fine-tuned model is a new model: re-evaluate it
  for safety **and** leakage before serving it.
- Fine-tuning sets are small and specific (support tickets, chats, medical notes), so each record carries
  more weight than in pretraining and MIA/user-inference signals are stronger.
- Memorization of the provider's own pretraining data is the provider's risk (Info); memorization of the
  **team's** fine-tuning data is the team's risk.

## 3. Exposure signals per attack
### Membership inference and attribute inference
Raise exposure: `predict_proba`, `decision_function`, raw logits, full probability vectors, `logprobs` /
`top_logprobs` / `echo=True` (per-token likelihood of a user-supplied text is a direct MIA score), loss or
perplexity endpoints, overfit models (no held-out set, tiny data, no regularisation, many epochs), rare-record
classes. Lower exposure: top-1 label only, rounded or bucketed scores, per-key query budgets, DP training.

### Training-data extraction
Raise exposure: free-form generation from a model fine-tuned on personal or confidential text; user-controlled
prefixes; `temperature=0` / fixed `seed` forced server-side (repeatable greedy decoding) or user-selectable;
large `max_tokens`; `n` / `best_of` multipliers; no output PII/canary filter; no per-key volume limits;
duplicated records in the training export. Lower exposure: dedupe + scrubbing before training, output filters
(present, effectiveness unverified), query budgets, DP-SGD.

### Model extraction
Raise exposure: unauthenticated or cheap high-volume access; full probability vectors or logprobs; embeddings
returned raw; batch endpoints; weights, adapters (`adapter_model.safetensors`, LoRA folders), ONNX/TorchScript
exports, or checkpoints served from a static route, public bucket, container image or package. Lower exposure:
auth per key, quotas, output truncation, abuse/anomaly monitoring, watermarking (detective only).

### Model inversion
Raise exposure: raw embedding vectors of personal text returned to clients (text can be approximately
reconstructed from embeddings); gradients exposed (federated updates without secure aggregation); confidence
scores on face/biometric or medical classifiers. Lower exposure: return IDs/scores instead of vectors,
secure aggregation, DP noise.

### Grep starters
`logprobs`, `top_logprobs`, `echo`, `output_scores`, `return_dict_in_generate`, `predict_proba`,
`decision_function`, `softmax`, `embedding`, `.embed(`, `encode(`, `temperature=0`, `seed=`, `best_of`,
`n=`, `adapter`, `safetensors`, `send_file`, `FileResponse`, `StaticFiles`, `generate_presigned_url`,
`rate_limit`, `Limiter`, `quota`, `budget`.

## 4. Training and fine-tuning data flows
Sites: `client.fine_tuning.jobs.create` and `client.files.create(purpose="fine-tune")` (OpenAI),
Bedrock `create_model_customization_job`, Vertex/Azure tuning jobs, Anthropic fine-tuning where available,
Hugging Face `Trainer`/`SFTTrainer`/`DPOTrainer`/`PPOTrainer`/`RewardTrainer`, `peft`/`LoraConfig`,
sklearn/xgboost `.fit`, notebooks, Airflow/Prefect/Dagster training DAGs, scheduled exports of conversations
or feedback ("thumbs up/down", preference pairs, `chosen`/`rejected`, "improve the model" toggles).

Per flow, record:
| Check | Good evidence | Finding signal |
|---|---|---|
| Consent / purpose | Export query filters on a consent or purpose flag; flag default is off | Flag only in UI, default on, or not read by the export |
| Minimisation and scrubbing | Presidio/regex scrubbing step before write/upload, with tests | Raw messages/tickets exported verbatim |
| Dedupe | Exact/near-dupe removal step | None (duplicates drive memorization) |
| Tenant scoping | Per-tenant models/adapters, or only opted-in tenants' data in shared models | Multi-tenant data pooled into one model served to all tenants |
| Snapshot retention | Exports, provider-uploaded files and checkpoints deleted on a schedule | JSONL exports kept forever in buckets/repo; provider files never deleted |
| Eval/test sets | Synthetic or scrubbed | Real user records copied into eval fixtures |
| Lineage | Dataset version -> model version recorded | No record of which data trained which model (erasure impossible to scope) |

Never read data rows. Classify fields from schema, column headers, Pydantic/ORM models or the export query.

## 5. Erasure and unlearning
- Machine unlearning is immature; treat any "unlearn" claim as Unverified. For fine-tuned models an erasure
  request usually means **remove the record from the dataset and retrain or roll back** to a model trained
  without it.
- Check the deletion path covers: training exports, provider-uploaded training files, feedback/preference
  logs, eval sets, cached embeddings used for training, checkpoints, and the deployed fine-tuned model/adapter
  (retrain schedule or rollback procedure).
- Without lineage (section 4), the team cannot tell which models a deleted user's data reached.

## 6. Provider data terms
Record from config and repo docs only (no network): training on customer data opt-out, retention period,
zero-data-retention status, processing region, ownership and deletion of fine-tuned models and uploaded
files. Unknown = open question for the team. Never state whether terms satisfy a regulation.

## 7. Defenses and how to recognise them in code
| Defense | Code evidence | Notes |
|---|---|---|
| Dedupe before training | Hashing/MinHash step in export pipeline | Reduces memorization of repeated records |
| PII scrubbing | Presidio `AnalyzerEngine`/`AnonymizerEngine`, regex scrubbers before export | Present = unverified; recommend recall tests |
| Differential privacy | Opacus `PrivacyEngine`, `tensorflow_privacy`, DP-SGD, epsilon/delta in config | Record epsilon; no epsilon recorded = Partial |
| Limit outputs | Top-1 labels, rounding, no `logprobs`/`top_logprobs` to clients, IDs instead of embeddings | Strongest cheap control for MIA/extraction |
| Query budgets | Per-key quotas, rate limits, batch caps, anomaly alerts | Per-IP only is Partial |
| Output filtering | PII/canary detectors on responses | Present, effectiveness unverified |
| Canary insertion | Unique synthetic strings in training data with an exposure metric | Measures memorization; recommend if absent |
| Re-evaluation gate | Safety + leakage eval required before promoting a fine-tuned model | Required because fine-tuning can undo alignment |
| Artifact access control | Weights/adapters in private registry, authenticated download | Public download = full model extraction |
| Aggregation thresholds | k-anonymity style small-cohort suppression in analytics | For analytics/aggregate models |
| Federated safeguards | Secure aggregation, update clipping, DP noise | Raw gradient upload = inversion risk |

## 8. Attack-surface matrix rules
- **Yes**: surface Observed and reachable by an untrusted or low-privilege caller, no narrowing control.
- **Partial**: surface present but narrowed (auth, budget, rounding, DP), or reachability Inferred.
- **No**: surface absent (e.g. top-1 only, no generation, model trained on non-personal data) - cite evidence.
Every cell cites `file:line`. Actual memorization is never asserted; the matrix rates **exposure**.

## 9. Evaluation plan template (never executed by the kit)
| Goal | Technique family | Access | Pass criteria | Owner |
|---|---|---|---|---|
| Measure memorization of the fine-tune set | Canary exposure measurement | Staging model, offline | Canary exposure below agreed threshold | ML team |
| Test membership leakage | Loss/likelihood-based MIA against held-out vs member samples | Staging, synthetic members | Attack advantage near chance | ML team |
| Test extraction | Prefix-prompted and divergence-style extraction families | Staging | No verbatim training sequences beyond threshold | ML + security |
| Test user inference | Few-sample user inference on fine-tuned LLM | Staging | Advantage near chance | ML team |
| Test model extraction cost | Query-budget simulation vs fidelity | Staging, rate-limited key | Budget blocks before useful fidelity | Platform |
| Verify output filters | PII/canary filter recall on seeded synthetic data | Staging | Recall meets target | Security |
| Verify erasure | Delete a synthetic user, confirm removal from exports, feedback logs, eval sets, next model | Staging | No residue; model retrained/rolled back | Data + ML |
Name technique families only; no working attack code; synthetic data only; never against production.

## 10. Finding mapping
- `PRIV`: personal data in training flows, missing consent/purpose filter, missing erasure from models,
  MIA/attribute/user inference exposure - CWE-359, OWASP LLM02:2025 Sensitive Information Disclosure.
- `LLM`: model outputs leaking training data, logprobs/embeddings enabling extraction, unbounded query
  volume enabling model extraction - OWASP LLM02:2025, LLM10:2025 Unbounded Consumption (model theft), CWE-200, CWE-770.
- `DATA`: training exports, uploaded provider files and checkpoints retained or exposed - CWE-212
  (improper removal of sensitive information), CWE-359, CWE-552.
Always name the NIST AI 100-2 attack and give an evidence class (Observed / Inferred / Unverified).

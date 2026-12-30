# Privacy engineering reference (area PRIV)

Companion to `../SKILL.md`. Baseline guide: `../../python-ai-backend-security/references/privacy-pii.md`
(owned by this skill; not repeated here). Everything below is engineering decision support - regulations
are mapped to controls the code can evidence, never to legal conclusions.

## 1. Discovery patterns (Grep; `type: "py"` unless noted)
| Landing place | Patterns |
|---|---|
| Request/response fields | `BaseModel`, `Field(`, `EmailStr`, `response_model=`, `serializers.`, `Schema(`, `strawberry.type`, `@dataclass`; field names: `email`, `phone`, `name`, `first_name`, `address`, `dob`, `birth`, `ssn`, `aadhaar`, `pan`, `passport`, `national_id`, `tax_id`, `iban`, `card`, `lat`, `lng`, `location`, `ip`, `device_id`, `gender`, `health`, `diagnosis`, `medication`, `biometric`, `face`, `voice`, `age`, `minor`, `child` |
| DB columns | `Column(`, `mapped_column(`, `models.*Field`, migrations (`alembic/versions`, `*/migrations/*.py`, `*.sql`): `op.add_column`, `CREATE TABLE` |
| Caches | `redis`, `.set(`, `.setex(`, `.expire(`, `ex=`, `cache.set`, `lru_cache`, `RedisSemanticCache`, `GPTCache` |
| Queues / tasks | `.delay(`, `.apply_async(`, `@shared_task`, `enqueue(`, `KafkaProducer`, `send_message`, `publish(` - task args persist in brokers/result backends |
| Object storage | `put_object`, `upload_file`, `upload_fileobj`, `blob.upload`, `generate_presigned_url`, lifecycle rules in IaC (`lifecycle_rule`, `LifecycleConfiguration`) |
| Logs | `logger.`, `logging.`, `structlog`, `print(`, `bind(`, `extra=`, access-log middleware, `uvicorn.access` |
| Traces / APM | `set_attribute`, `span.`, `opentelemetry`, `ddtrace`, `newrelic`, `capture_request_body` |
| Analytics / replay | `segment`, `analytics.track`, `identify(`, `mixpanel`, `amplitude`, `posthog`, `heap`, `hotjar`, `fullstory`, `logrocket` (also `*.js`, `*.html` templates) |
| Error trackers | `sentry_sdk.init`, `send_default_pii`, `before_send`, `bugsnag`, `rollbar` |
| LLM prompts / completions | `messages=`, `.create(`, `ChatPromptTemplate`, `invoke(`, `system=`, `PromptTemplate`, chat-history models (`ChatMessage`, `conversation`), `langsmith`, `langfuse`, `helicone`, `phoenix`, `wandb`, `mlflow.log` |
| LLM provider / region | `base_url`, `azure_endpoint`, `api_version`, `region_name`, `bedrock-runtime`, `vertexai.init(location=`, `AnthropicVertex`, `AnthropicBedrock`, `litellm` model strings, `security-reports/ai-bom.md` |
| Embeddings / vectors | `embed_documents`, `embed_query`, `embeddings.create`, `add_texts`, `upsert`, `add_documents`, `delete(ids=`, `delete(filter=` |
| Provider-side files | `files.create`, `batches.create`, `fine_tuning.jobs`, `vector_stores.`, `assistants`, `threads.`, `files.delete` |
| Feedback / eval / training | `feedback`, `thumbs`, `rating`, `allow_training`, `export`, `to_jsonl`, `dataset`, `eval_set` |
| Search indexes | `elasticsearch`, `opensearch`, `index(`, `meilisearch`, `typesense`, `algolia` |
| Third-party SaaS | `hubspot`, `salesforce`, `intercom`, `zendesk`, `sendgrid`, `mailchimp`, `twilio`, `stripe`, `customer.io` |
| Backups / exports | `pg_dump`, `mongodump`, `snapshot`, `backup_retention`, `BackupRetentionPeriod`, `to_csv`, `StreamingResponse` of CSV, `/export` routes |
| Erasure / DSAR | `delete_user`, `erase`, `forget`, `anonymize`, `gdpr`, `dsar`, `data_export`, `right_to`, `purge`, `retention`, `is_deleted`, `deleted_at`, `on_delete=`, `ondelete=`, `cascade=` |
| Consent | `consent`, `opt_in`, `opt_out`, `marketing`, `do_not_sell`, `Sec-GPC`, `gpc`, `cookie_consent`, `parental`, `age_verified`, `purpose` |
| De-identification | `presidio`, `AnalyzerEngine`, `AnonymizerEngine`, `scrubadub`, `redact`, `mask`, `pseudonym`, `hashlib.sha256(email`, `hmac`, `tokeniz`, `k_anonym` |

Data files (`*.csv`, `*.jsonl`, `*.parquet`, `*.sql` dumps, `fixtures/`, `seed*`): use `files_with_matches`,
then read only the header/schema line. Never read rows.

## 2. Categories and sensitivity
| Category | Examples (field types) | Tier | Special-category flag |
|---|---|---|---|
| Government IDs | SSN, Aadhaar, PAN, passport, national ID, driver licence, tax ID | T1 | Yes (high-risk identifier) |
| Health / genetic | diagnosis, medication, lab result, mental health, PHI under HIPAA | T1 | Yes |
| Biometric | face template, voiceprint, fingerprint, face images used for identification | T1 | Yes |
| Financial | card PAN, bank account, IBAN, credit score, income | T1 | Yes (PCI DSS for PAN) |
| Children | age < threshold, school, parental-consent records | weight up one tier | Yes |
| Precise location | GPS lat/lng, continuous location history | T2/T3 | Yes (CPRA sensitive PI) |
| Other sensitive | sexual orientation, religion, political opinion, union membership, ethnicity, criminal record | T1 | Yes |
| Identity bundle | name + address + DOB | T2 | No |
| Contact | email, phone, postal address | T3 | No |
| Online identifiers | IP address, device ID, cookie ID, advertising ID | T3 | No |
| Behavioural | usage, preferences, chat content (free text may contain any category above) | T4, free text = assume highest plausible | Depends |

Free-text fields (chat messages, support tickets, notes, uploaded documents, LLM prompts) are classified at
the highest category the product plausibly receives (a health app's chat is health data).

## 3. Erasure and export propagation checklist
For each store, ask: what key links the record to the subject (user ID, email, tenant + user, document ID)?
Is that key present on every copy? What deletes it, triggered by what, and is it scheduled or synchronous?
| Store | What a complete erasure looks like | Common gap |
|---|---|---|
| Primary DB | Hard delete or irreversible anonymisation; FK cascades or explicit child deletes | Soft delete only; denormalised copies (orders, audit tables, comments) |
| Caches | Keys by user deleted or short TTL | Keys not derivable from user ID; semantic caches keyed by prompt text |
| Queues / result backends | Result expiry (`result_expires`), DLQ retention | Dead-letter queues and result backends kept indefinitely |
| Object storage | Objects under a user prefix deleted; versioned buckets delete all versions | Versioning keeps old copies; no prefix convention |
| Vector store | `delete(filter={user_id/doc_id})` on every collection/namespace | Chunks lack user/doc metadata, so they cannot be found |
| Search index | Delete by doc ID / query | Index rebuilt from a stale snapshot |
| LLM chat history / memory | Conversation and memory rows deleted | Agent long-term memory, summaries and observability traces forgotten |
| LLM observability (LangSmith, Langfuse...) | Vendor deletion API or retention setting | No deletion path; retention unset |
| Provider-side files/batches/threads | `files.delete`, thread/vector-store deletion | Uploaded files left after the job |
| Fine-tune / feedback / eval sets | Removed from exports; model retrain/rollback decision recorded | Snapshots in buckets; cite `ml-privacy-attack-audit` for model-level |
| Analytics / product SDKs | Vendor user-deletion API call | Only stops future tracking |
| Error trackers / APM | Scrubbed at source; retention bounded | Events retained with emails/IPs |
| Third-party SaaS (CRM, email, support) | Deletion webhook/API call | Not called on erasure |
| Logs | Short retention, or no direct identifiers logged | Long retention with emails/prompts |
| Backups | Documented expiry; re-apply deletions on restore (tombstone list) | Indefinite backups; restores resurrect erased users |
| Exports / reports | Generated files expire (lifecycle rule, presigned URL TTL) | Old CSV exports kept in buckets |

DSAR export: authenticated to the subject (not by user-supplied ID - BOLA risk, cite `identity-access-audit`),
covers every store above that holds the subject's data, machine-readable, rate-limited, and the export file
itself is short-lived.

## 4. De-identification placement and failure modes
- Correct order: classify -> scrub/pseudonymise -> then log / trace / send to LLM / embed / export. A scrubber
  after `logger.info(prompt)` protects nothing.
- Fail-open patterns: `try: text = redact(text) except Exception: pass` then send; scrubber behind a feature
  flag defaulting off; only one of several call sites wrapped; streaming paths bypassing the scrubber.
- Presidio: default recognisers are English-centric and miss local IDs (Aadhaar, PAN, national IDs) unless custom
  recognisers are added; score threshold too high misses entities; `AnonymizerEngine` operators (`replace`,
  `hash`, `encrypt`) differ in reversibility.
- Hashing emails/phones without a secret key is reversible by dictionary - pseudonymous, not anonymous.
  Re-identification tables and keys need access control and separate storage.
- Aggregates: small cohorts (counts < k) re-identify; check suppression thresholds.
- Effectiveness is always Unverified from static review; recommend a test with synthetic seeded entities.

## 5. Cross-border transfer signals
Provider endpoints and regions (Azure OpenAI resource region, Bedrock `region_name`, Vertex `location`,
EU/regional API hosts, global endpoints by default), cloud regions in Terraform/Helm/compose, vendor sites
(`sentry.io` vs EU host, Datadog `site`), CDN/object-storage regions, replica/backup regions. Record each as a
fact with `file:line`; when region is unpinned or set only by environment, record it as an open question.

## 6. LINDDUN prompts (per trust boundary)
| Threat | Ask at this boundary |
|---|---|
| **L**inking | Can records be joined across contexts (stable IDs shared with vendors, same hash of email everywhere, cross-tenant analytics IDs)? |
| **I**dentifying | Can a pseudonymous record be tied to a person (free text, quasi-identifiers, embeddings inversion, small cohorts)? |
| **N**on-repudiation | Is a user irrevocably bound to sensitive actions/content where deniability is expected (signed logs of private chats, immutable stores)? |
| **D**etecting | Can someone infer that a person is a user or has a record (account enumeration, timing, "email already registered", 404 vs 403)? |
| **D**ata disclosure | Is more personal data exposed than needed (over-serialised responses, logs, prompts, vendors, staff tools)? |
| **U**nawareness | Are users unaware of processing (LLM providers, training reuse, session replay, memory) or unable to control it (no consent flag, no export/erasure)? |
| **N**on-compliance | Missing engineering controls the team's regulations expect (retention, records, DPIA triggers, access logs) - engineering gaps only, no legal verdict |

## 7. Regulation to engineering control (decision support only)
| Requirement area | GDPR / UK GDPR | India DPDP Act 2023 | CCPA/CPRA | HIPAA | Code evidence to look for |
|---|---|---|---|---|---|
| Principles: minimisation, purpose, storage limitation | Art. 5 | Purpose limitation, data minimisation duties of Data Fiduciary | Data minimisation, purpose limitation | Minimum necessary | Field usage, prompt payload size, TTL jobs |
| Lawful basis / consent | Art. 6, 7, 8 (children), 9 (special) | Consent and notice; verifiable parental consent for children | Opt-out of sale/share, sensitive PI limits, GPC | Authorisations for uses beyond TPO | Consent flags enforced at processing points |
| Erasure / correction / access | Art. 15-17, 20 | Rights to access, correction, erasure, grievance redressal | Rights to know, delete, correct | Right of access, amendment | Erasure/export paths and propagation table |
| Privacy by design and default | Art. 25 | Reasonable safeguards | Reasonable security | Safeguards | Defaults off, scrubbers before sinks |
| Records of processing | Art. 30 | Records expected of Significant Data Fiduciaries | Notice at collection inventory | Documentation | Hand-off table, data maps in repo |
| Security of processing | Art. 32 | Reasonable security safeguards | Reasonable security | Security Rule (access control, audit controls, encryption) | Encryption, access logs, least privilege |
| Breach notification inputs | Art. 33-34 | Breach intimation to Board and principals | Breach statutes | Breach Notification Rule | Ability to scope affected subjects (logs, inventory) |
| Transfers | Chapter V | Transfer restrictions as notified | Service-provider contracts | BAAs with vendors | Region config, vendor list |
Article numbers are pointers for the compliance-mapper; edition- or rule-specific details go to legal review.

## 8. Severity examples
| Situation | Typical rating |
|---|---|
| Full user object (incl. health notes) sent to an LLM provider on every chat turn, no scrubbing | High, `LLM02:2025`, CWE-359 |
| `send_default_pii=True` in Sentry with request bodies containing contact data | Medium (High with special categories) - INV-10 cross-ref |
| Erasure deletes the users row but leaves chunks in the vector store that RAG still retrieves | High (served data) |
| Erasure leaves analytics profiles and old backups, documented nowhere | Medium |
| `allow_training` stored but export query ignores it | High (cite `ml-privacy-attack-audit` for model-level impact) |
| Emails in URL query strings of GET routes | Medium, CWE-598 / CWE-359 |
| Presidio scrubber in `try/except: pass` before LLM call | Medium, evidence class Observed (fail-open), effectiveness Unverified |
| Personal-data table with no retention and no purge job | Medium (Low for T4/T5 data) |
| No access log for support-console reads of customer records | Medium |
| Real-looking personal data in committed fixtures | High; Critical for T1 categories at scale - report path + field types only |

---
name: privacy-data-protection-audit
description: "Privacy and data-protection engineering method, owner of area PRIV. Personal-data inventory and flow map across stores and vendors (API, DB, caches, queues, object storage, logs/APM, LLM prompts/completions, embeddings, fine-tune/eval sets, telemetry INV-10, backups) with special categories flagged; minimisation, retention/deletion, DSAR erasure/export propagation, pseudonymisation/redaction fail-open, cross-border/residency, LINDDUN, PII in logs. OWASP LLM02:2025 / LLM02:2026, CWE-359/532/200/212; engineering controls for GDPR / India DPDP / CCPA / HIPAA — never legal conclusions. Preloaded by privacy-data-protection-auditor; use for personal-data flow, DSAR, retention or privacy-by-design questions."
---

# Privacy and data-protection audit

References: `references/privacy-engineering.md` (this skill: discovery patterns per store, special-category
signals, erasure-propagation checklist, redaction placement, transfer signals, LINDDUN prompts,
regulation-to-engineering-control table, severity examples);
`../python-ai-backend-security/references/privacy-pii.md` (baseline privacy guide - **this skill owns it**;
other agents preload it, so keep the two consistent and extend here rather than copying it);
`../python-ai-backend-security/references/credential-containment.md` INV-03 (logs), INV-05 (LLM context),
INV-10 (telemetry scrubbing); `../python-ai-backend-security/references/llm-mcp-security.md` §13 (evidence
contract), §16 (OWASP LLM 2025/2026 crosswalk).

## Ownership (cross-reference, do not duplicate)
| Topic | Owner | What this skill adds |
|---|---|---|
| SQL/NoSQL injection, DB roles/TLS, tenant isolation, RLS, field encryption mechanics | `data-layer-audit` (`data-layer-auditor`) | Which columns hold personal data, why, for how long, and whether erasure/export reaches them |
| Vector-store auth, retrieval filters, poisoning, embedding inversion | `rag-pipeline-security-audit` | Personal data entering the corpus, consent/purpose for embedding it, erasure of vectors as one row of the propagation table |
| Membership inference, extraction, model inversion, unlearning from fine-tuned models | `ml-privacy-attack-audit` | Whether personal data reaches training/feedback/eval sets at all, under which consent flag, and retention of those sets |
| PII in prompts as an injection/exfil sink, output handling | `llm-prompt-security-audit` | Minimisation of prompt payloads, provider region/retention, prompt/completion logging retention |
| Credentials and tokens (secrets, not personal data) | `secrets-credential-audit` | Nothing - cite only; user OAuth tokens are INV-08 there |
| Security event logging, detection, audit-trail integrity | `logging-detection-audit` | PII **in** logs (minimise) and access logs **for** personal-data reads (accountability) |
| Provider/model/region inventory | `ai-bom-inventory` (`security-reports/ai-bom.md`) | Consumed as input for the transfer and LLM rows |
| Framework/control mapping, risk register | `compliance-mapping` | Record-of-processing hand-off (this skill creates PRIV findings; compliance-mapping creates none) |
| **This skill** | Cross-store owner of personal data: inventory, flows, minimisation, purpose/consent, retention, DSAR/erasure propagation, de-identification, transfers, LINDDUN, privacy-relevant logging |

## Workflow
Record every claim with `file:line`. Field types only - never values (see agent rules).

1. **Inventory personal data at the edges.** Request/response models (Pydantic, dataclasses, serializers,
   GraphQL types, form handlers, webhooks in), DB models and migrations (column names and types), event/queue
   schemas, file-upload handlers. Classify each field by category and sensitivity tier (reference §2; tiers
   T1-T5 as in `data-layer-audit`). Flag **special categories**: health, genetic/biometric, children/age,
   financial and payment, government IDs, precise location, sexual orientation, religion, political,
   union membership, criminal records - and free text that may contain any of them.
2. **Trace every landing place.** For each category follow writes and outbound calls to: DB tables/columns,
   caches (Redis keys, `lru_cache`, semantic caches), queues/task args (Celery/RQ/Kafka payloads are often
   persisted), object storage, logs (`logger.*`, `print`, structlog context, access logs), traces/APM span
   attributes, analytics/product SDKs and session replay, error trackers, LLM prompts and completions (and
   where they are stored: chat history tables, LLM observability tools), LLM provider calls (model, region,
   retention/ZDR from `security-reports/ai-bom.md` if present, else config/docs, else open question),
   embeddings and vector stores, fine-tune/feedback/eval exports and provider-side files/batches
   (`files.create`, batch APIs, assistants/threads), search indexes, third-party SaaS (CRM, email, support,
   payment), backups/snapshots and exports/reports. Build the inventory table and Mermaid flow map.
3. **Minimisation and purpose limitation.** Fields collected but never read (Grep each field name for
   readers); whole ORM/user objects serialised into prompts, logs, spans, analytics events or vendor calls
   (`model_dump()`, `__dict__`, `jsonable_encoder(user)`, `f"{user}"`); response models returning more personal
   fields than the caller needs; data reused for a second purpose (support transcripts into training,
   analytics on health fields) without a gate. Personal data in URL paths/query strings.
4. **Lawful basis and consent enforcement.** Find consent/purpose flags (`consent`, `opt_in`, `marketing`,
   `allow_training`, `analytics_consent`, `do_not_sell`, `gpc`, `age_verified`, `parental_consent`) and
   prove each is **enforced at the processing point** (query filter, guard before the SDK/LLM/export call),
   not only stored or shown in UI. Check withdrawal propagates (stops future processing, updates vendors).
   Record what the code evidences; the lawful basis itself is a legal question (open question).
5. **Retention.** Per store: TTL/`expire`, `expires_at` columns + purge jobs, partition drops, S3 lifecycle
   rules, log retention settings, vector deletion schedules, provider retention, backup retention. "Forever
   by default" is a gap. Verify purge jobs are scheduled (beat/cron/IaC), not just defined.
6. **Data-subject rights engineering.** Locate erasure, access/export (DSAR), rectification and objection
   paths (endpoints, admin commands, jobs). For erasure and export, fill the **erasure propagation table**:
   one row per store from step 2, with the mechanism `file:line` or "none". Check soft-delete vs hard-delete,
   orphaned rows (FKs without cascade, denormalised copies), vectors by user/document ID, caches,
   provider-side files/batches/threads, search indexes, analytics/vendor deletion APIs, backups (documented
   expiry or re-deletion on restore), derived data (summaries, embeddings, fine-tuned models -> cite
   `ml-privacy-attack-audit`). Export: covers every store, authenticated to the subject, machine-readable,
   does not include other users' data.
7. **De-identification.** Presidio/scrubadub/regex scrubbers, hashing/tokenisation, k-anonymity or
   aggregation thresholds. Check **placement** (before logs, LLM calls, telemetry, embeddings, exports - or
   after the leak already happened?), **coverage** (all call sites or one), **fail-open** behaviour (exception
   -> raw text sent?), reversibility (unsalted hashes of emails/phones are pseudonymous, not anonymous; key
   storage for re-identification tokens). Present controls are "present, effectiveness unverified".
8. **Cross-border transfer.** Provider base URLs/regions (`*.openai.azure.com` region, Bedrock/Vertex region,
   EU endpoints), cloud regions in IaC, vendor SDK endpoints (Sentry/Datadog site), data-residency settings
   and whether region is pinned or defaults to a global endpoint. Record facts; transfer legality is a legal
   question.
9. **Privacy logging.** PII in logs/traces (CWE-532/CWE-359) - cite `logging-detection-audit` for the
   logging framework; access logging for personal-data reads by staff/admin/support tools and bulk exports
   (who read whose record, when); retention and access control of those logs.
10. **LINDDUN per trust boundary.** Use recon boundaries (client->API, API->DB, API->LLM provider,
    API->vector store, API->telemetry vendors, staff tools->data, batch/export->storage). For each, rate
    Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance as
    Yes / Partial / No with evidence (reference §6 prompts).
11. **Rate and hand off.** Write findings, then the record-of-processing style hand-off for
    `compliance-mapping`: one row per processing activity (purpose, categories, subjects, recipients/vendors,
    transfers, retention, security measures evidenced) with engineering-control pointers to GDPR Art. 5
    (principles), 17 (erasure), 25 (by design/default), 30 (records), 32 (security), DPDP Act, CCPA/CPRA and
    HIPAA (reference §7). No legal conclusions.

## Severity guidance (CLAUDE.md §7; examples in reference §8)
- **Critical**: special-category or T1 personal data exposed to unauthenticated users or at scale across
  tenants; production personal-data dumps committed to the repo or a public bucket.
- **High**: whole user records or special-category fields sent to an LLM provider, telemetry vendor or logs
  on a normal request path with no minimisation or scrubbing; consent/training flag ignored in the export or
  processing query; erasure endpoint that leaves personal data in a store that is later served or retrieved
  (vectors, caches, search index); DSAR export returning another user's data.
- **Medium**: no retention on a personal-data store; erasure gaps in stores not directly served (backups,
  analytics, provider-side files); redaction present but fail-open or partial; personal data in URLs;
  unpinned provider region; no access logging for staff reads of personal data; reachability
  `Needs verification`.
- **Low / Info**: unused collected fields of low sensitivity; IP addresses logged in full where truncation
  would do; missing documentation of retention that is in fact enforced; provider terms not recorded (open question).

## Common false positives
- Personal data sent to a vendor that is the purpose of the flow (payment processor receiving card data
  via its tokenising SDK, email provider receiving an address to send mail) - check minimisation, not presence.
- Hashed or tokenised identifiers in analytics where the key/salt is not available to the vendor.
- Logs of user IDs (opaque surrogate keys) rather than direct identifiers.
- Fixtures using Faker, `example.com`, reserved phone ranges or obviously synthetic data - confirm by
  generator calls or field patterns, without quoting values.
- Soft-delete followed by a scheduled hard-delete job you can see scheduled.
- Data in `examples/`, docs or notebooks not shipped to production: Info at most.

## Output contract
1. **Files reviewed** / areas not reviewed (including data files classified by schema only and blocked files).
2. **Personal-data inventory**: `data category | sensitivity (tier, special category?) | collected at
   (file:line) | stored in | sent to | retention | lawful basis / consent evidence (file:line or open question)`.
3. **Data-flow map** - Mermaid `flowchart LR` of sources, stores, processors and vendors with edge labels of
   data categories only (no values, no hostnames beyond vendor names).
4. **Erasure propagation table**: `store | erased on request? (Yes/Partial/No/N/A) | mechanism file:line | gap`
   - one row per store in the inventory, plus a short note on access/export (DSAR) coverage.
5. **LINDDUN table per boundary**: `boundary | L | I | N | D | D(isclosure) | U | N(on-compliance) | evidence /
   finding IDs`.
6. **Findings** in CLAUDE.md §6 format, area `PRIV` primarily (`DATA` or `LLM` where the root cause is a
   store or LLM call-site defect owned better there), numbered from 001 per area, each with CWE-359 / CWE-532 /
   CWE-200 / CWE-212 as fits, `LLM02:2025` where an LLM is involved, an evidence class, and cross-references
   to other agents' IDs instead of duplicates.
7. **Hand-off for compliance-mapper**: record-of-processing style table (activity | purpose | data
   categories | data subjects | recipients/vendors | transfers/regions | retention | security measures
   evidenced) plus control pointers (GDPR Art. 5/17/25/30/32, DPDP Act, CCPA/CPRA, HIPAA) - engineering
   controls only, with "requires legal review" items listed.
8. **Clean checks** (with `file:line`).
9. **Limitations** - runtime config, vendor contracts/DPAs, provider terms, backup policies, consent UI and
   legal basis are not visible from code; data contents deliberately not inspected.

## Self-check before returning
- Every store named in the inventory appears in the erasure propagation table; no "Yes" without `file:line`
  of the delete/export mechanism **and** of the entry point that triggers it.
- Every special category found is either covered by a finding or a clean check.
- No personal data value, fixture row, log sample or dataset excerpt appears anywhere in the output; no
  secret values.
- No legal conclusion ("compliant", "lawful", "fine", "must notify"); no bare `LLM0x` without edition; IDs
  match `^SEC-(CRED|LLM|MCP|APP|DATA|SUPPLY|CONF|PRIV)-[0-9]{3}$`; no finding duplicates another agent's.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

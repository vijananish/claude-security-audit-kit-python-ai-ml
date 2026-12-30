---
name: data-layer-audit
description: Data-layer security method - SQL/ORM and NoSQL injection, database privileges and TLS, multi-tenant isolation and row-level security, encryption of sensitive fields and stored tokens, caches and queues (Redis, pickle serializers), object storage, vector databases and RAG retrieval filters, and database-level personal-data protection (sensitive fields encrypted, DB retention, row-level access); cross-store privacy (inventory, erasure propagation, LINDDUN) is owned by privacy-data-protection-auditor. Preloaded by the data-layer-auditor subagent; use directly for tenant-isolation, database or personal-data questions.
---

# Data-layer and privacy audit

References: `../python-ai-backend-security/references/python-sinks.md` (queries, caches),
`../python-ai-backend-security/references/privacy-pii.md` (personal data),
`../python-ai-backend-security/references/credential-containment.md` INV-08 (secrets at rest).

## Workflow
1. **Inventory** every data store, driver and connection setup: TLS (`sslmode`), credentials source, pool.
2. **Queries** - every raw/text/formatted query and every place LLM output builds a query or filter.
3. **Tenant isolation** - how is scoping enforced (per query, base repository, middleware, Postgres RLS)?
   Hunt the paths that skip it: admin helpers, background jobs, exports, search, vector retrieval, caches
   keyed without tenant.
4. **Privileges** - app connects as owner/superuser? read-only role for analytics/LLM-SQL tools?
   migrations with app credentials?
5. **Sensitive fields** - password hashing; third-party tokens and API keys encrypted with managed keys;
   PII minimised and masked in logs/exports.
6. **Caches and queues** - Redis without auth/TLS, sensitive data without TTL, pickle serializers
   (Celery `accept_content=['pickle']`).
7. **Vector stores** - tenant namespace/filter at query time; who can write to the index; documents
   scrubbed of secrets/PII before embedding; deletion path.
8. **Object storage** - public buckets, presigned URL lifetimes, user-controlled keys (traversal).
9. **Privacy (database level only)** - cross-store inventory, erasure propagation across vectors/caches/logs/
   providers and LINDDUN belong to `privacy-data-protection-audit`; here report only what the database layer itself
   gets wrong and cross-reference that agent's IDs: sensitive categories encrypted at field level, retention enforced
   in the database (TTL/deletion jobs), deletes that really remove rows (no orphaned soft-deletes), real personal
   data in fixtures or seed files.

## SQL and row-level security details
- Every dynamic query parameterised (including `ORDER BY`/column names via allowlists); no `SELECT *`
  from sensitive tables in API paths; sensitive columns masked through views or response models.
- Stored procedures/functions: `SECURITY DEFINER` only when needed, with `SET search_path = ''` (or a fixed
  schema); prefer `SECURITY INVOKER`; views over RLS tables use `security_invoker = true` (Postgres 15+).
- RLS (Postgres/Supabase): RLS enabled on every tenant table; every policy names its role (`TO ...`) or it
  applies to PUBLIC; one policy per operation; `INSERT`/`UPDATE` `WITH CHECK` binds the owner column;
  authorization claims come from server-controlled metadata (e.g. `app_metadata`), never user-editable
  metadata; policy columns indexed; policies proven by tests that sign in as two different users and
  assert the second user can neither read nor modify the first user's rows (recommend, do not run).
- App connects with a role that is not the table owner, so RLS actually applies (`FORCE ROW LEVEL SECURITY` otherwise).

## Breach blast radius (for PRIV findings and the report's impact statements)
Tier sensitive data found in models, DTOs, configs and logs: **T1** credentials and secrets, government
IDs, health, financial credentials (card PAN, bank logins); **T2** identity bundles (name + address + DOB),
SSN/passport; **T3** contact data, precise location, IP addresses, hashed passwords; **T4** preferences
and usage; **T5** public data. For each store, state the tiers held, the population scale (rows/users if
visible), encryption at rest, and the exposure paths found. Weight minors, health and financial data
higher. Do not estimate fines or legal outcomes; flag notification-relevant data for legal review.

(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: sql-code-review, supabase-rls-policies, data-breach-blast-radius.)

## Common false positives
ORM queries with bound parameters; tenant filter applied in a shared base repository the code actually
uses; Redis on a private network with auth configured in deployment files you can see.

## Output contract
1. Files reviewed / areas not reviewed.
2. Data-store inventory (store | driver | TLS | credential NAME | tenancy mechanism).
3. Findings in CLAUDE.md §6 format, areas `DATA` and `PRIV`, numbered from 001 per area.
4. Clean checks (with `file:line`).

## Self-check before returning
Each tenant-isolation finding names the query path that skips scoping and the entry point that reaches it.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

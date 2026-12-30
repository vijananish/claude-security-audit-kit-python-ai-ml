---
name: embedding-cache-audit
description: Embedding and semantic-cache security method (static, files only) for multi-tenant Python AI backends - LangChain/LlamaIndex RedisSemanticCache and GPTCache, custom Redis/SQLite/disk embedding caches, process-local LRU of embeddings, and shared KV stores of vectors or cached LLM completions. Checks cache-key tenant composition, fail-closed empty-tenant behaviour, Vec2Text / embedding-inversion risk on stored vectors, cache backend auth/TLS/snapshots, cross-tenant semantic near-hits, poisoning of shared caches, and erasure/TTL on delete. Distinct from rag-pipeline-security-audit (index retrieval) and model-serving-security-audit (GPU prefix/KV cache). Preloaded by the embedding-cache-auditor subagent; use for "can tenants share embedding cache hits" or "are our cached vectors invertible" questions.
---

# Embedding / semantic cache security audit

Deep reference: `references/embedding-caches.md`. Shared base:
`../python-ai-backend-security/references/llm-mcp-security.md` §6 (RAG/embeddings), §13 (evidence),
`../python-ai-backend-security/references/privacy-pii.md` §2–3 (embeddings as sensitive, erasure),
`../python-ai-backend-security/references/credential-containment.md` (INV-03/05/08).

## Ownership (cross-reference, do not duplicate)
| Topic | Owner |
|---|---|
| Vector store query paths, chunk ACLs, index poisoning | `rag-pipeline-security-audit` |
| vLLM/SGLang prefix / RadixAttention KV cache | `model-serving-security-audit` |
| Embedding model pins / pickle indexes as RCE | `ai-model-supply-chain-audit` |
| Model-level membership inference / extraction | `ml-privacy-attack-audit` |
| Application embedding/semantic/completion **caches**, keying, Vec2Text on cache | **this skill** |

RAG skills may mention semantic caches in one line — cite their IDs and own the isolation proof here.

## Workflow
1. **Discover** — Grep using `references/embedding-caches.md` §1. List every cache: library | backend
   (Redis/SQLite/memory/disk) | config `file:line` | what is stored (embedding / completion / both).
2. **Key composition** — for each write and read path, extract how the key is built. Is `tenant_id` /
   `user_id` / ACL included from the **authenticated principal**? Client-supplied? Absent?
3. **Isolation proof table** — one row per path: path | key formula | tenant source | empty-tenant
   behaviour | post-filter? | verdict (isolated / shared / Needs verification).
4. **Backend exposure** — Redis/URL auth, network exposure, TLS, DB files committed or shared across
   tenants in a container image.
5. **Sensitivity / Vec2Text** — are cached vectors derived from PII or confidential text? Export/debug
   endpoints returning vectors? Long TTL without erasure on document/user delete?
6. **Poisoning** — who can write? Does a poisoned entry get served before filters? Eval vs prod namespace?
7. **Similarity threshold** — for semantic caches, threshold and distance metric; near-match cross-tenant
   risk (usually `Needs verification`, cap Medium unless proven).
8. **Rate** — assign areas and evidence class.

## Areas and severity
| Area | Use for |
|---|---|
| `DATA` | Cross-tenant cache hits, shared keyspace, missing tenant in key |
| `PRIV` | Embeddings of personal data cached/exported; erasure gaps; Vec2Text exposure |
| `LLM` | Semantic cache returning another tenant’s completion into an LLM context |
| `CONF` | Cache backend deploy (Redis open, committed SQLite) |
| `CRED` | Cache URL passwords in config (by name; INV-01/08) |

Critical = reachable unauthenticated cache of tenant embeddings/completions; High = authenticated users
share keys without tenant component; Medium = sensitive embeddings cached without TTL/erasure, or
similarity near-hit unverified; Low = local LRU of public corpus only.

## Common false positives
- Caching embeddings of **public** documentation with no tenant data.
- Inference-engine prefix caching (hand to `model-serving-security-auditor`).
- Vector **index** isolation issues already filed by `rag-pipeline-security-auditor` — cite, don’t duplicate.
- `@lru_cache` on pure functions of non-user constants.

## Output contract
1. Files reviewed; caches referenced but config not in repo.
2. **Cache inventory** table: cache | backend | stores | key formula | tenant in key? | TTL/erasure.
3. **Tenant-isolation proof** table (every read/write path).
4. Findings in CLAUDE.md §6 format (`DATA`/`PRIV`/`LLM`/`CONF`/`CRED`), evidence class on each.
5. Clean checks.
6. Authorized dynamic test ideas (goals only: write tenant A embedding, read as tenant B; export vectors;
   poison semantic cache) — never executed; never connect to a live Redis/vector cache.
7. Limitations.

## Self-check before returning
No live cache access; no opening of cache dump files beyond path/size; RAG/serving duplicates cited;
every High+ has `file:line` and source → sink; secret values masked; redactor check would pass.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

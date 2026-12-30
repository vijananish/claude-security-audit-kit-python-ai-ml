# Embedding and semantic caches — expert checklist

Companion to `../SKILL.md`. Covers embedding result caches, semantic/KV response caches, and shared
vector caches used across tenants. Research basis: Vec2Text / embedding inversion
(see REFERENCES.md `vec2text`). Version-specific defaults: **verify against the pinned library docs**.

## 1. Discovery patterns
Grep (`type: py` and config globs):

| Kind | Patterns |
|---|---|
| LangChain semantic cache | `SemanticCache`, `RedisSemanticCache`, `GPTCache`, `SQLAlchemyCache`, `MomentoSemanticCache`, `AzureCosmosDBSemanticCache` |
| LlamaIndex | `RedisCache`, `CachedStorageContext`, `IngestionCache`, `vector_store` + `cache` |
| GPTCache | `gptcache`, `CacheBase`, `get_embedding`, `similarity_threshold` |
| Redis / KV | `redis.from_url`, `Redis(...).set`, `cache.set`, keys containing `embed`, `embedding`, `semcache`, `llm_cache` |
| Custom embedding cache | `@lru_cache` / `functools.cache` on embed functions; `diskcache`; SQLite/Postgres tables of vectors |
| Shared inference KV | Cross-ref only: vLLM `--enable-prefix-caching`, SGLang RadixAttention (owned by `model-serving`) |
| Multi-tenant hints | `tenant_id`, `org_id`, `workspace_id` missing from cache key construction |

## 2. Cache key composition
- Key = hash(text) or hash(prompt) **without** `tenant_id` / `user_id` / `acl` → cross-tenant hit.
- Key derived from client-supplied tenant header/body → spoofable isolation (same class as RAG filter bypass).
- Shared global `@lru_cache` / process memory for embeddings of user content.
- Semantic similarity threshold too loose → near-match returns another tenant’s cached completion.

## 3. Stored value sensitivity
- Cached embeddings of PII, secrets, or confidential docs = same sensitivity as source text (Vec2Text).
- Cached LLM completions that include retrieved chunks from another tenant.
- Cache backends without auth/TLS (Redis open, SQLite on shared volume, local disk in multi-user image).
- Cache dumps, snapshots, or AOF/RDB committed to git or baked into images.

## 4. Tenant isolation proof (per cache path)
For every read and write path:
1. Where is the tenant/ACL component taken from? (server-side principal vs request)
2. Is it in the **key**, the **namespace/prefix**, or only a post-filter?
3. Empty / missing tenant → fail closed or hit global cache?
4. Eviction / TTL / invalidation on document delete or membership change (link to RAG erasure).

Fill one row per path in the isolation table (see SKILL output contract).

## 5. Vec2Text / inversion risk
- Embeddings of high-sensitivity text stored long-term in a shared cache.
- Third-party embedding API that also stores vectors (retention unknown → open question).
- Export/debug endpoints that return raw vectors or cache entries to clients.
- No distinction between public corpus embeddings and private user embeddings in the same keyspace.

## 6. Poisoning and integrity
- Unauthenticated or any-tenant write into a shared semantic cache → poisoned completions for others.
- Cache stamped before prompt-injection filters run (serve poisoned hit forever until TTL).
- No namespace separation between eval/fixture caches and production.

## 7. Severity anchors
| Severity | Example |
|---|---|
| Critical | Unauthenticated Redis/semantic cache holding tenant embeddings or completions on a reachable network |
| High | Production cache key omits tenant for authenticated users; any user can read another’s cached completion/embedding |
| Medium | Embeddings of sensitive text cached without TTL/erasure; similarity threshold enables cross-tenant near-hits (`Needs verification`) |
| Low | Process-local LRU of public docs only; missing TTL on non-sensitive corpus |

## 8. Ownership boundaries
| Topic | Owner |
|---|---|
| Vector DB retrieval filters, chunk ACLs, index poisoning | `rag-pipeline-security-auditor` |
| Inference prefix/KV cache on vLLM/SGLang | `model-serving-security-auditor` |
| Embedding model provenance / `trust_remote_code` | `ai-model-supply-chain-auditor` |
| Membership inference on fine-tuned models | `ml-privacy-attack-auditor` |
| Embedding/semantic/KV **application caches**, keying, Vec2Text on cached vectors | **this skill** |

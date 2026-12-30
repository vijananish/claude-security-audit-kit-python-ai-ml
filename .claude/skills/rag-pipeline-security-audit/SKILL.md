---
name: rag-pipeline-security-audit
description: RAG pipeline security method - walks retrieval-augmented generation stage by stage as trust boundaries (sources and connectors, ingestion parsers, chunk metadata and provenance, embedding data flows, vector store exposure, retrieval filters on every query path, context assembly, citations and exfiltration, deletion/erasure propagation, poisoning defenses, GraphRAG and agent memory), maps evidence to the OWASP LLM08:2025 Vector and Embedding Weaknesses sub-risks (unauthorized embedding access, multi-tenant context leakage, data poisoning, embedding inversion, data federation conflicts), and proves tenant isolation per query path. Includes grep patterns for LangChain, LlamaIndex, Haystack, pgvector, Chroma, Qdrant, Weaviate, Milvus, Pinecone, Elasticsearch/OpenSearch kNN, Redis vector, FAISS and LanceDB. Preloaded by the rag-pipeline-security-auditor subagent; use directly for "is our RAG / vector search / knowledge base secure", cross-tenant retrieval, document poisoning or embedding privacy questions.
---

# RAG pipeline security audit

References: `references/rag-threats.md` (this skill: per-stage checklists, grep patterns, LLM08:2025 sub-risk
mapping, tenant-isolation proof method, test ideas); `../python-ai-backend-security/references/llm-mcp-security.md`
§6 (RAG baseline), §3 (injection worst case), §13-15 (evidence contract, coverage table, dynamic test plan);
`../python-ai-backend-security/references/privacy-pii.md` §2-3 (embeddings, erasure);
`../python-ai-backend-security/references/credential-containment.md` INV-05/06/07/08.

## Ownership (cross-reference, do not duplicate)
| Topic | Owner | What this skill adds |
|---|---|---|
| SQL/ORM tenancy, RLS, DB TLS and roles, Redis auth in general | `data-layer-audit` (its step 7 checks "tenant filter at query time" at a high level) | Per-query-path proof including hybrid/keyword fallback, re-rankers, self-query and LLM query rewriting; ACL survival through ingestion; namespace-vs-confidentiality analysis |
| Prompt assembly, output sinks, guardrail matrix per call site | `llm-prompt-security-audit` | The retrieved-context block only: delimiting, instruction stripping, citation integrity, link/image exfil originating in retrieved text |
| Embedding model / reranker provenance, `trust_remote_code`, pickled indexes as RCE | `ai-model-supply-chain-audit` | Embeddings as sensitive data; model pinning only as it affects index consistency |
| Membership inference, model inversion, training-data extraction from models | `ml-privacy-attack-audit` | Embedding inversion of stored vectors (Vec2Text) and erasure of vectors |
| Agent loops, tool permissions, memory-write authority | `agentic-ai-security-audit` (if installed) | Memory stores reviewed as retrieval stores: isolation, poisoning, erasure |
| Embedding / semantic / LLM-response **caches** (RedisSemanticCache, GPTCache, keying, Vec2Text on cache) | `embedding-cache-audit` | Mention caches only as a hand-off; do not re-prove cache-key tenant isolation here |
| Hardcoded vector DB / connector keys | `secrets-credential-audit` | Scope of those credentials (read vs write vs admin) and whether the LLM or a tool can use them |

## Workflow
Walk the pipeline in order. Each stage is a trust boundary: record what enters, who controls it, which control
exists at `file:line`, and what is missing. Use the grep patterns in `references/rag-threats.md` §2.

1. **Sources and connectors** - list every source feeding the index (uploads, wiki/Confluence, tickets, email,
   Slack, Drive/SharePoint, web crawl, DB rows, tool output written back). For each: who can write to it
   (anonymous, any tenant user, employees, partners), connector credential NAME and scope (read-only? org-wide
   admin token? INV-06/INV-08), whether a delegated user token is stored and how (encrypted, per user).
2. **Ingestion and parsing** - parsers are attack surface: PDF/Office/HTML/Markdown loaders, `unstructured`,
   OCR, archive extraction. Check size/page/decompression limits (zip bombs), sandboxing or timeouts, hidden
   content (white-on-white, tiny fonts, off-page text, HTML comments, `display:none`, zero-width and bidi
   Unicode, alt text, PDF metadata/annotations), and SSRF in URL/sitemap/recursive loaders (scheme and host
   allowlist, redirects, `169.254.169.254`, INV-07).
3. **Chunking and metadata** - tenant/owner/ACL/classification metadata attached at ingest from server-side
   identity, copied to **every** chunk, and immutable afterwards; source ID + content hash (provenance); secret
   and PII scrubbing before chunking (INV-05/INV-08); metadata fields that reveal internal paths or owners.
4. **Embedding** - which provider receives raw text (third-party processor, retention/ZDR unknown = open
   question); embeddings treated as sensitive as their source text (Vec2Text); embedding model pinned so
   re-embedding cannot silently mix vector spaces; embedding cache keyed without tenant.
5. **Vector store** - authN on, not internet-exposed, TLS, API keys split read/write/admin, isolation
   mechanism (separate DB / collection / namespace / partition key / metadata filter / RLS), snapshots and
   backups (location, encryption, retention), persisted local indexes committed to git or baked into images.
6. **Retrieval** - for **every** query path, prove the tenant/ACL filter is (a) applied inside the vector
   query, (b) derived from the authenticated principal server-side, never from request body, headers the
   client controls, or LLM output, (c) present on fallbacks: hybrid/BM25/keyword search, re-rankers fed a
   wider pool, MMR, multi-query and HyDE expansion, self-query/metadata-extraction retrievers, parent-document
   and auto-merging retrievers, GraphRAG traversal, agent retrieval tools. Check `top_k` caps, similarity
   thresholds, empty-filter behaviour (an empty dict must fail closed). Fill the tenant-isolation proof table.
7. **Context assembly** - retrieved text delimited as data (tagged blocks, escaped delimiters), not merged into
   system instructions; instruction-like content handled; source IDs attached by code, not by the model;
   per-source caps so one document cannot fill the context; total context budget.
8. **Answer and citations** - citations validated against the actual retrieved IDs; links and Markdown images
   copied from retrieved documents rendered without a URL allowlist (exfil, INV-07); citation spoofing (a
   chunk claiming to be "official policy" or another source).
9. **Lifecycle** - deletion of a document or user propagates to chunks, vectors, metadata, BM25 index,
   embedding/semantic caches, GraphRAG nodes, snapshots/backups; ACL or tenant changes trigger re-index or
   query-time ACL lookup; stale permissions after a user leaves a group; TTL on agent memory.
10. **Poisoning defenses** - write-access review per source, quarantine / provisional visibility before new
    content is retrievable, provenance and trust score per source, near-duplicate and anomaly detection on new
    chunks, per-source retrieval caps, conflict handling when sources disagree (data federation), rollback
    by ingestion batch.
11. **Variants** - GraphRAG/knowledge-graph stores (Neo4j, entity extraction by LLM = injection into the graph),
    agent long-term memory (Mem0, LangGraph stores, Zep, LlamaIndex memory), semantic caches (GPTCache,
    LangChain `RedisSemanticCache`) - all are retrieval stores with the same isolation and poisoning questions.
12. **Map and rate** - fill the RAG pipeline map and the LLM08:2025 sub-risk table; assign evidence class; rate
    by worst case: what the attacker reads (other tenants' chunks) or makes the model do (via the tools and
    sinks reachable in the same turn - cite `llm-prompt-security-auditor` for the sink analysis).

## Severity guidance (consistent with CLAUDE.md §7)
- **Critical**: unauthenticated or internet-exposed vector store holding tenant/personal data; tenant filter
  taken from the request so any user reads any tenant; corpus containing live credentials retrievable by users.
- **High**: a query path (fallback, re-ranker, rewrite, agent tool) that drops the tenant filter for
  authenticated users; any-user-writable source retrievable by other users with no quarantine **and** tools
  or exfil sinks reachable; retrieved Markdown images rendered without allowlist; erasure that leaves vectors.
- **Medium**: low-privilege poisoning with only answer-integrity impact; missing parser limits on
  authenticated upload; embeddings of sensitive text sent to a provider with unknown retention; stale ACLs
  after group change; reachability `Needs verification`.
- **Low / Info**: missing similarity threshold, no provenance hash, single-tenant internal corpus without
  ACL needs, isolation by separate deployment confirmed.

## Common false positives
- `similarity_search(query)` with no filter on a store that is single-tenant by deployment (separate DB or
  collection chosen from server-side tenant context) - confirm where the collection name comes from.
- Namespaces/collections chosen from the session principal are a valid isolation mechanism - but they are
  isolation, not confidentiality; the store's admin key still reads everything.
- Post-retrieval filtering is only a finding if fewer-than-k results leak information or the unfiltered
  results reach the prompt, logs or a re-ranker call to a third party.
- Ingested documents that are written only by trusted staff via reviewed pipelines: poisoning is Low unless
  the source also accepts external content (email, tickets, crawled pages).
- Local FAISS/Chroma in a notebook or `examples/` directory not shipped: Info.

## Output contract
1. Files reviewed / areas not reviewed (including any index data files deliberately not opened).
2. **RAG pipeline map** - `stage | component | file:line | trust level of inputs | controls present | gaps`,
   one row per stage (1-11), `N/A` with reason where a stage does not exist.
3. **LLM08:2025 sub-risk coverage table** - `sub-risk | exposure (Yes/Partial/No/N/A) | evidence file:line |
   evidence class | finding IDs` for: unauthorized access to embeddings, multi-tenant context leakage,
   data poisoning, embedding inversion, data federation conflicts; plus rows for LLM01:2025 indirect injection via
   retrieved content and LLM02:2025 (personal data in corpus). Cite other agents' IDs where they own the evidence.
4. **Tenant-isolation proof table** - `query path (entry point -> retriever) | filter source | enforced
   server-side? | bypass condition`, one row per query path, including fallbacks and agent tools.
5. Findings in CLAUDE.md §6 format, areas `DATA` (store, retrieval, tenancy, lifecycle), `LLM` (indirect
   injection via retrieved content, poisoning, citation/exfil, LLM08:2025) and `PRIV` (personal data in corpus,
   embeddings, erasure), numbered from 001 per area, each with evidence class and OWASP LLM ID by name.
6. Clean checks (with `file:line`).
7. Authorized dynamic test ideas (never executed) in the §15 table format of `llm-mcp-security.md`, e.g.
   canary-document poisoning in staging, two-tenant retrieval probe, erasure verification - goals, channel,
   canary and pass criterion only.
8. Limitations - runtime config not visible (store auth, network policy), provider terms unknown, index
   contents not inspected, model behaviour unverified.

## Self-check before returning
- Every query path found in recon appears in the tenant-isolation proof table; no row says "enforced" without
  `file:line` of the filter construction **and** of where its value comes from.
- Every Critical/High names the attacker's write or read channel, the stage that lacks the control, and the
  reachable impact (other tenant's data, tool, or exfil sink).
- No finding duplicates a `data-layer-auditor` or `llm-prompt-security-auditor` finding; overlaps are cross-references.
- No secret values, no corpus excerpts containing personal data, no working poisoning payloads in the output.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

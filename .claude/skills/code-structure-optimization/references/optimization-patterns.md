# Optimization Patterns - Python AI Backends

Format: **pattern** - how to spot it - why it costs - fix - caveat.
Rule zero: **measure before and after, and never state a speed-up you did not measure.**
Give a measurement method instead (see section 9). Only local micro-benchmarks and profiling are in
scope; never load-test a deployed environment.

## Contents
1. Async and concurrency - 2. Database - 3. HTTP and clients - 4. Caching -
5. Memory and payloads - 6. CPU hot spots - 7. LLM cost and latency - 8. Dependencies and startup -
9. How to measure - 10. AI-tooling efficiency - 11. Security guardrails on optimization

---

## 1. Async and concurrency
- **Blocking call inside `async def`** - sync SDK (`Anthropic(`, `OpenAI(`), `requests.*`, `sqlite3`,
  `time.sleep`, `subprocess.run`, file reads inside an `async def` handler. It stalls the whole event
  loop, so one slow call delays every other request. Fix: async client (`AsyncAnthropic`, `httpx.AsyncClient`),
  `asyncio.to_thread`, or make the handler a plain `def`.
- **Caveat (FastAPI):** a plain `def` endpoint already runs in a threadpool, so blocking inside it does
  not stall the loop. Do not report it as event-loop blocking.
- **Sequential independent awaits** - `await a(); await b()` where `b` does not need `a`. Fix: `asyncio.gather`
  (with a concurrency limit if the calls hit a rate-limited API).
- **Fire-and-forget tasks without a reference** - tasks that can be garbage collected or swallow errors.
- **Unbounded concurrency** - `gather` over thousands of items; use a semaphore.

## 2. Database
- **N+1 queries** - a query inside a loop over results. Fix: join, `IN (...)`, or eager loading
  (`selectinload`, `prefetch_related`).
- **`SELECT *` and over-fetching** - fetching wide rows to use two columns.
- **Missing pagination or `LIMIT`** - endpoints that return every row.
- **Leading-wildcard `LIKE '%x%'`** - cannot use a normal index. Needs verification of table size
  before rating it; fix with full-text search or trigram index where it matters.
- **Filter or join on unindexed column** - Needs verification (check migrations and schema); suggest
  `EXPLAIN` on the real query.
- **No connection pooling, or one connection shared across threads** - a single module-level connection
  used by concurrent requests risks lock contention and thread-safety problems. Fix: pool or per-request session.
- **Writes without commit, or one commit per row** - lost updates, or slow bulk inserts. Fix: explicit
  transaction scope, batched inserts.
- **Heavy work inside a transaction** - network or LLM calls while holding a lock.

## 3. HTTP and clients
- **Client or session created per request** - new `httpx.Client()`, `requests.get` without a `Session`,
  or a new SDK client in each call. Costs TLS handshakes and connection setup. Fix: one shared client
  created at startup. (A client created once at module level is fine; do not report it.)
- **No timeouts** - a hung upstream pins a worker. Fix: explicit connect and read timeouts.
- **Retries without backoff and jitter** - retry storms. Fix: bounded retries with exponential backoff.
- **Large downloads read fully into memory** - stream instead.

## 4. Caching
- **Pure or expensive results recomputed** - parsing, embeddings of unchanged text, config loads,
  repeated identical lookups. Fix: `functools.lru_cache` for pure functions, a TTL cache for remote data.
- **Cache key missing the user or tenant** - a cache shared across users leaks data. Any caching
  proposal must include the tenant or user in the key (security cross-reference, credential invariant INV-08 area).
- **Caching things that must not be cached** - tokens, per-user authorization decisions without a short TTL.
- **No invalidation story** - state it in the suggested change.

## 5. Memory and payloads
- **Whole request body read with no size cap** (`await request.body()`) - memory spikes. Fix: size limit,
  streaming.
- **Whole file or table loaded to iterate** - use generators, chunked reads, server-side cursors.
- **Large objects kept in module-level lists or dicts** - unbounded growth.
- **Repeated serialization** - dumping the same object to JSON several times per request.

## 6. CPU hot spots
- `re.compile` inside loops or per request (compile once at module level).
- Repeated parsing of the same YAML, JSON or templates (load once).
- Quadratic loops over lists where a set or dict lookup works.
- String concatenation in loops where `join` works.
Only report these when they sit on a hot path (per request or per item in a large loop).

## 7. LLM cost and latency
Check current provider documentation for exact limits and feature names before recommending.

- **Model tier mismatch** - the largest model used for classification, extraction or routing. Suggest a
  smaller, faster tier for mechanical steps and keep the strongest model for reasoning. Needs an
  evaluation on real examples before switching.
- **Prompt caching not possible because the prefix changes** - per-user or per-request text placed
  early in the system prompt means the long stable part cannot be cached. Fix: stable instructions and
  tool definitions first, mark the cache breakpoint after them, put per-request content last (ideally in
  the user turn). Caveat: caching only pays off once the stable prefix exceeds the provider's minimum
  cacheable size; for a short prompt expect little or no benefit.
- **Unbounded conversation history** - the whole history resent every turn. Fix: truncate, summarise, or
  keep a rolling window.
- **Tool results dumped whole into context** - large JSON or HTML returned to the model. Fix: trim fields,
  paginate, summarise.
- **Oversized tool descriptions and repeated boilerplate** - paid on every call.
- **RAG `k` too large, or full documents instead of chunks.**
- **No `max_tokens`, or a very large one** - cost and latency ceiling.
- **Identical calls repeated** - deduplicate or cache (with the user or tenant in the key).
- **Offline or bulk work done synchronously** - use the provider's batch interface when latency does not matter.
- **No streaming for long answers** - perceived latency; stream when a user is waiting.
- **Agent loops without iteration or budget limits** - runaway cost (also a security issue: unbounded consumption).
- **Embeddings recomputed for unchanged content** - cache by content hash; batch the requests.
- **Model name, `max_tokens` and temperature hard-coded at call sites** - move to configuration so a
  tier change is a config change.

## 8. Dependencies and startup
- Declared but unused packages; packages imported but not declared.
- Two libraries for one job (`requests` and `httpx`, two YAML libraries).
- Heavy package imported for one helper.
- Dev tools in production requirements.
- Slow import-time work (model loading, network calls) - create in an app lifespan hook.
- Lazy imports are legitimate for heavy optional dependencies; they are a smell only when they hide a cycle.
- No lockfile or unpinned versions is a **security** finding (supply chain) - cross-reference, do not rate it here.

## 9. How to measure
Every finding must say how to prove the benefit:
- Latency: time the function with `timeit` or `time.perf_counter`; profile with `cProfile`, `py-spy` or `pyinstrument`.
- Database: run `EXPLAIN` / `EXPLAIN ANALYZE` on the real query against a realistic local dataset; count queries per request.
- Memory: `tracemalloc`, or peak resident memory in a local run.
- LLM: log input and output token counts per call (never log prompts that contain personal data or
  secrets) and compare before and after on a fixed set of examples; compare answer quality too.
- Structure: import graph, file length, duplicate count, test coverage of the touched area.
Keep the timing and token logs free of secrets and personal data.

## 10. AI-tooling efficiency (agents, commands, skills, CLAUDE.md in the repo)
Adapted from the claude-code-optimizer project's evaluation checklist.
- **Vague description** - an agent whose description says "helps with stuff" will not be selected reliably.
  A good description states what it does, what it examines, and when to use it.
- **Tools broader than needed** - restrict `tools:` to what the agent truly needs (read-only agents
  should not have write or shell access).
- **Model tier** - mechanical agents (listing, formatting, summarising) can run on a cheaper tier by
  setting `model:`; judgement-heavy agents (verification, threat modelling) should stay on the strongest.
  Change it only after trying it on real tasks.
- **No output format** - ask for a fixed structure so the main session can consume results.
- **Long always-loaded context** - a long `CLAUDE.md` is paid on every turn. Keep rules short and put
  long reference material in skills (loaded on demand).
- **Duplicated blocks** - the same rules repeated in many agent files cost context and drift apart.
  In this kit the repeated rules block is deliberate (each agent runs in an isolated context), so record it
  as an accepted trade-off, not a defect.
- **Missing prior-work check** - commands that redo analysis already saved in `security-reports/`.
- **Guardrail files are out of scope for optimization.** Findings about hooks, `settings.json`,
  `security/scripts/` or `kit.lock.json` are informational only; never recommend loosening them for speed.

## 11. Security guardrails on optimization
- Never remove or bypass log redaction, auth checks, input validation or tenant filters for speed.
- Caches, pools and batching must keep per-user and per-tenant isolation.
- Concurrency changes must not share credentials or clients across tenants unless the client is stateless
  with respect to the user.
- If an optimization touches credentials, prompts or authorization, note it under "Security cross-references"
  and recommend `/security-review-diff` on the change.

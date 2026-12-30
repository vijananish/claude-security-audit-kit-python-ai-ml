---
name: concurrency-async-analysis
description: "Concurrency and async-correctness analysis for Python AI backends (FastAPI/Starlette/aiohttp, Celery/RQ, LLM SDKs, MCP). Finds blocking I/O in async def, un-awaited coroutines, fire-and-forget create_task, shared mutable state races, TOCTOU/read-modify-write, asyncio vs threading lock confusion, asyncio.run inside a running loop, unbounded executors, missing timeouts/CancelledError handling, contextvars leaks, unclosed streams and fork-unsafe import-time clients. Each finding names the interleaving with file:line and a fix. Read-only, static. Preloaded by concurrency-async-reviewer; use via /quality-gate, /review-panel or /run-agents async."
---

# Concurrency & async analysis — race detector + asyncio expert

Bugs that only appear **under concurrency**: two requests on one event loop, threads in a pool, Celery/gunicorn
workers after a fork. They pass every single-request test and fail under load. Findings use `CQ-ASYNC-<NNN>`.
Read-only, static: never run the code, its tests or imports, and never load-test or race-test it. `CQ-`
findings are **not** added to `findings.json`/SARIF.

Scope boundary: this is the **async/concurrency correctness** pass. Timeout/retry/circuit-breaker *policy*
(values, budgets, backoff) belongs to `resilience-sre-reviewer` — you own whether a timeout or cancellation
is *correct* (applied, propagated, not swallowed); cross-reference. Single-threaded bug patterns belong to
`reliability-bug-analysis`. MCP "event-loop safety" in `python-engineering-quality` is the basic check — you
go deeper; cross-reference, don't re-report. A race that leaks data **across tenants/users** is also a
security issue: report it here as `CQ-ASYNC` and add a Security cross-reference to `data-layer-auditor` /
`appsec-python-auditor`; never rate it as a vulnerability yourself.

## Checks (Grep for the pattern, then read in context to confirm it runs concurrently and is reachable)
| Issue | What to look for | Severity guide |
|---|---|---|
| Event-loop blocking | inside `async def`: `requests.*`, `time.sleep`, sync DB drivers (`psycopg2`, `pymysql`, sync SQLAlchemy `Session`), sync LLM SDK clients (`OpenAI()`, `Anthropic()` vs `Async*`), `open().read()` of large files, `subprocess.run`, heavy `json`/regex/tokenization/embedding CPU work — not offloaded via `await asyncio.to_thread` / `run_in_executor` | Critical on a hot request path; Major elsewhere |
| Un-awaited coroutine | coroutine call result discarded (`client.send(x)` without `await`), `async def` called from sync code and dropped | Major (silent no-op); Critical if it skips a write/audit/billing step |
| Fire-and-forget task | `asyncio.create_task(...)` / `ensure_future` with no stored reference (task can be GC'd) and no done-callback/`try` (exceptions lost); `BackgroundTasks` doing critical work with no error path | Major |
| Shared mutable state | module-level `dict`/`list`/counters/caches, class attributes, or singleton clients carrying per-request fields (`client.user_id = ...`, `self.messages.append`) mutated from concurrent requests or threads | Blocker if it carries tenant/user data across requests; Critical for quotas/money; Major otherwise |
| Request-context leakage | `threading.local` / globals holding tenant, user, auth or trace IDs in async code (all coroutines share the thread); contextvars set without reset in a pooled thread; context not propagated into tasks/executors | Blocker |
| Check-then-act / TOCTOU | `exists()`→`create()`, `get`→`if not`→`insert`, read-modify-write on DB rows/Redis keys without `SELECT ... FOR UPDATE`, atomic `UPDATE ... SET x = x - 1 WHERE x >= 1`, unique constraint or `INCR`; idempotency-key check and insert not atomic | Critical for money/quotas/credits/rate limits; Major otherwise |
| Lock misuse | `threading.Lock` in async code (blocks the loop) or `asyncio.Lock` shared across threads/loops; a lock held across `await` of slow I/O (serialises every request); lock created per call (protects nothing); nested acquire order that can deadlock | Critical if it deadlocks or serialises a hot path; Major otherwise |
| Nested event loop | `asyncio.run` / `loop.run_until_complete` / `nest_asyncio` called from code that can run inside a running loop (FastAPI handler, MCP tool, Jupyter) | Critical on a request path (RuntimeError); Major otherwise |
| Executor lifecycle | `ThreadPoolExecutor`/`ProcessPoolExecutor` created per request, with no `max_workers` bound on user-driven fan-out, or never `shutdown()` | Major |
| Timeout / cancellation correctness | awaits on network/LLM/MCP calls with no `asyncio.wait_for` / `timeout` / SDK timeout; `except CancelledError: pass` or `except BaseException` swallowing cancellation; cleanup missing in `finally` on cancel; `asyncio.shield` hiding stuck work | Major; Critical if a stuck call pins a worker on the hot path |
| `gather` semantics | `asyncio.gather` without `return_exceptions=True` where one failing LLM/tool call should not discard the others — or with it where failures are then ignored; siblings not cancelled on first failure (prefer `TaskGroup`) | Major |
| Per-request clients / pools | `httpx.AsyncClient()`, `aiohttp.ClientSession()`, DB engines, LLM SDK clients or Redis pools constructed inside a handler (connection churn, socket/FD exhaustion, unclosed session warnings) | Major on a hot path; Minor otherwise |
| Unclosed streams / generators | `StreamingResponse`/SSE async generators without `try/finally` cleanup on client disconnect; LLM stream iterators not closed; `async with` missing on stream contexts | Major |
| Fork safety | clients, DB pools, gRPC channels, threads or locks created at import time then inherited by gunicorn `--preload` / Celery prefork / `multiprocessing` fork workers (shared sockets, dead threads, held locks) | Critical if workers share a socket/pool; Major otherwise |
| Style-level async misuse | `async def` with no `await` (needless), `asyncio.get_event_loop()` deprecated usage, `await` in a tight loop where batching is clearly intended | Minor |
Rate each **Blocker / Critical / Major / Minor** by how likely the interleaving is under real load and how bad
the outcome is: Blocker for request-context/tenant leakage across concurrent requests; Critical for
event-loop blocking on a hot request path or lost-update races on money/quotas; Major for lost task
exceptions, unbounded executors and similar; Minor for style-level misuse. Unknown concurrency or
reachability → `Needs verification`, rated no higher than Major.

## Finding format (CLAUDE.md §6, with a reliability severity)
```
### CQ-ASYNC-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related)
- **Category:** concurrency-async
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** the interleaving or load condition that triggers it (e.g. "request A awaits the LLM
  while request B overwrites `client.tenant_id`; A's response is built for B's tenant") and what happens
- **Fix:** the corrected code (e.g. `await asyncio.to_thread(...)`, atomic UPDATE, contextvar, stored task)
- **Remediation effort:** ~minutes (for the debt roll-up)
- **Cross-reference:** (optional) resilience-sre-reviewer / data-layer-auditor / appsec-python-auditor
```

## Output contract
1. Files reviewed / areas not reviewed (name the concurrency model found: asyncio server, threads, workers, forks).
2. **Concurrency findings** `CQ-ASYNC-NNN`, ordered by severity.
3. **Rating input**: the highest `CQ-ASYNC` severity found (consumed by `code-metrics-analyzer` alongside
   `CQ-BUG` for the A–E Reliability rating: A none, B Minor, C Major, D Critical, E Blocker) and the total
   remediation minutes (for the technical-debt roll-up).
4. **Clean checks** — concurrency-sound areas worth noting (e.g. async clients reused, atomic updates, contextvars).
5. **Cross-references** — timeout/retry policy → `resilience-sre-reviewer`; single-threaded bugs →
   `reliability-bug-analysis`; MCP event-loop basics → `python-engineering-quality`; cross-tenant races →
   **Security:** `data-layer-auditor` / `appsec-python-auditor`.

## Self-check before returning
Every finding names a concrete interleaving or load condition (not "might be racy") and a fix with
remediation minutes; blocking calls are confirmed to sit inside `async def` on a reachable path; cross-tenant
races carry a Security cross-reference but no vulnerability rating; no secret values appear; `CQ-ASYNC` IDs
never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

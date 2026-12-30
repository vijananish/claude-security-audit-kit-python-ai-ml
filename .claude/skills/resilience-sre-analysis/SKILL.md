---
name: resilience-sre-analysis
description: "SRE production-readiness (resilience) analysis for Python AI backends: what happens when the LLM provider, DB, cache, vector store, MCP, webhook or object store is slow or down. Builds a dependency failure-mode table (timeout, retries, backoff+jitter, circuit breaker, fallback, idempotency) and finds missing timeouts, non-idempotent retries, nested retry storms, LLM 429/5xx/max_tokens gaps, streaming without disconnect handling, unbounded agent loops, liveness/readiness mistakes, missing drain/DLQ, unbounded queues/bodies, and weak RED/request-ID signals. Read-only, static. Preloaded by resilience-sre-reviewer; use via /quality-gate, /review-panel or /run-agents resilience."
---

# Resilience & SRE production readiness — "what breaks at 3 a.m.?"

The **outage/load lens**: how the service behaves when a dependency is slow, down, rate-limited or
overloaded, and when traffic spikes. Findings use `CQ-RES-<NNN>`. Read-only, static: never run the code,
never call real services, never load- or chaos-test. `CQ-` findings are **not** added to
`findings.json`/SARIF.

Scope boundary: this skill owns **failure modes under outage and load**. Security event logging and
detections belong to `logging-detection-audit` (you cover operational signals only); async correctness of
timeouts/cancellation (blocking the loop, lost `CancelledError`) belongs to the concurrency/async reviewer;
LLM/MCP engineering design (`../python-engineering-quality/references/llm-mcp-engineering.md`) belongs to
`python-engineering-quality` — cross-reference, don't re-report. An unbounded agent loop or missing
per-tenant limit is **also** a cost-abuse/LLM10:2025 risk: report it as `CQ-RES` and add a Security
cross-reference; never rate it as a vulnerability.

## Step 1 — Dependency inventory
From `00-recon.md` (if given) and Grep (`httpx`, `requests`, `aiohttp`, `anthropic`, `openai`, `boto3`,
`redis`, `sqlalchemy`/`asyncpg`/`psycopg`, `pymongo`, vector-store SDKs, MCP `ClientSession`/`stdio_client`,
`celery`/`rq`/`arq`/`kombu`/SQS), list every outbound dependency and fill one row each in the
**dependency failure-mode table**: dependency | client + file:line | timeout | retries | backoff+jitter |
retry budget/cap | circuit breaker | fallback/degraded mode | idempotent? | gaps (→ `CQ-RES-NNN`).
Record SDK defaults as defaults (e.g. "SDK default, not set explicitly") and mark unknowns `?`.

## Checks (Grep for the pattern, then read in context to confirm it is reachable)
| Issue | What to look for | Severity guide |
|---|---|---|
| No / infinite timeout | `requests.*`/`httpx.Client()`/`aiohttp` without `timeout=`; `timeout=None`; DB pool/`connect_timeout`/`statement_timeout` unset; Redis `socket_timeout` unset; SDK client default overridden to huge | Blocker on a shared worker pool / event loop; else Critical–Major |
| Retry on non-idempotent op | retries (`tenacity`, SDK `max_retries`, queue redelivery) around payments, emails, writes, side-effecting tool calls, without an idempotency key or dedupe | Blocker if money/destructive; else Major |
| Retry storm | nested retries (SDK + app decorator + queue redelivery) multiplying attempts; no backoff/jitter; no retry budget; retries on 4xx | Major (Critical on the primary LLM path) |
| LLM call hardening | no `max_tokens`; no handling of 429/`overloaded`/5xx/`RateLimitError`; `Retry-After` ignored; no model/provider fallback or degraded answer | Critical on the primary LLM call; Major on secondary |
| Streaming | streamed responses not stopped on client disconnect (`request.is_disconnected()`, generator cleanup); no stream timeout/idle timeout | Major |
| Unbounded agent loop | `while True` / recursion over tool calls with no max iterations, wall-clock budget or token budget | Critical (+ Security cross-ref LLM10:2025) |
| Context overflow | history/RAG/tool results appended with no token budget; context-length errors not caught/truncated | Major |
| Circuit breaker / fallback | a dependency that can hang or fail with no breaker, bulkhead, cached/degraded response or clear fast-fail | Major |
| Health checks | liveness that checks dependencies (restart storms); readiness that skips critical deps; readiness/liveness that calls the paid LLM; health endpoints with no timeout | Major |
| Graceful shutdown | no SIGTERM handling; no in-flight request drain; workers that drop or double-process tasks on shutdown; `terminationGracePeriodSeconds` shorter than work | Major |
| Queue/worker semantics | ack-before-process (`acks_late=False` for side effects); no poison-message handling / max deliveries; no DLQ; visibility timeout shorter than task duration | Major (Critical if it loses or duplicates money/destructive work) |
| Unbounded memory | unbounded `asyncio.Queue()`, `dict`/`lru_cache(maxsize=None)` caches keyed by user input, request bodies/uploads without size limits, unbounded result fetches | Major (Critical if remotely triggerable OOM of the whole service) |
| Startup fail mode | hard crash on an optional dependency (metrics, cache, telemetry); silent start without a required one (DB, LLM key) | Major–Minor |
| Operational signals | no RED metrics (rate, errors, duration) per endpoint/dependency; no request ID / trace-context propagation to outbound calls and workers | Minor–Major (operational only; security logging → `logging-detection-audit`) |
| Load protection | no per-tenant/per-user rate limits or quotas; no concurrency cap on LLM calls; no load shedding | Major (+ Security cross-ref LLM10:2025/API4) |
| Tuning | timeouts/retry counts/pool sizes that are set but mismatched (client timeout > upstream gateway timeout, pool smaller than worker concurrency) | Minor |

Rate each **Blocker / Critical / Major / Minor**: **Blocker** = a single slow dependency can take down the
whole service (no timeout on a shared worker pool / event loop) or retries duplicate a money/destructive
side effect; **Critical** = no timeout/429 handling on the primary LLM call, unbounded agent loop;
**Major** = missing breaker/fallback, health-check misdesign, no graceful shutdown; **Minor** = tuning.
Reachability or deployment config unknown → `Needs verification` and do not rate above Major.

## Finding format (CLAUDE.md §6, with a reliability severity)
```
### CQ-RES-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related)
- **Category:** resilience — <dependency | timeout | retry | llm | health | shutdown | queue | memory | startup | signals | load>
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** the outage/load condition (e.g. "LLM provider returns 529 for 10 min") and what happens,
  with blast radius (one request / one tenant / all workers / whole service)
- **Fix:** the corrected code or config (timeout, backoff+jitter, idempotency key, breaker, cap, probe)
- **Remediation effort:** ~minutes (for the debt roll-up)
- **Cross-reference:** (optional) Security LLM10:2025/API4, logging-detection-audit, concurrency/async, python-engineering-quality
```

## Output contract
1. Files reviewed / areas not reviewed (incl. deployment files absent or not in scope).
2. **Dependency failure-mode table** (one row per outbound dependency, as in Step 1).
3. **Resilience findings** `CQ-RES-NNN`, ordered by severity.
4. **Rating input**: the highest `CQ-RES` severity (feeds the Reliability rating with the `CQ-BUG` results:
   A none, B Minor, C Major, D Critical, E Blocker) and the total remediation minutes (for the debt roll-up).
5. **Clean checks** — dependencies and paths that are already well protected.
6. **Cross-references** — cost abuse/rate limits → security agents (LLM10:2025/API4); security event logging →
   `logging-detection-audit`; async timeout/cancellation → concurrency/async reviewer; LLM/MCP design →
   `python-engineering-quality`.

## Self-check before returning
Every outbound dependency has a table row; every finding names the outage/load condition, its blast
radius, a fix and remediation minutes; no finding is rated as a vulnerability (cost abuse is a
cross-reference); nothing was run, called or load-tested; no secret values appear; `CQ-RES` IDs never
enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

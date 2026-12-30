---
name: code-structure-optimization
description: Methodology for locating a repository's code, mapping its structure, and finding evidence-based optimization opportunities - oversized or tangled modules, duplication, dead code, config sprawl, blocking calls in async handlers, N+1 queries, missing pooling or caching, unbounded payloads, LLM token and cost waste (model tier, prompt caching, history growth), dependency bloat, test gaps, and inefficient AI-tooling configuration (.claude agents, commands, CLAUDE.md). Use whenever the user asks to optimize, speed up, clean up, restructure, reduce LLM cost, find dead code, review architecture or code structure of a Python backend, even if they do not say "optimization". Not for vulnerability hunting - use python-ai-backend-security for that.
---

# Code Structure and Optimization Review

## When to use
- "Where is the code and how is it organised?" or "Can this be optimised / cleaned up / made cheaper?"
- Performance, latency, memory or LLM-cost reviews of a Python service (API, worker, agent, MCP server).
- Dead-code, duplication, layering and dependency clean-ups.
- Reviewing the repo's own AI-tooling files (agents, commands, skills, `CLAUDE.md`) for efficiency.

Not for vulnerabilities. Anything security-related that you notice goes into "Security cross-references"
and is handed to `/security-audit` or `/security-review-diff`.

## Prerequisites
- Read `CLAUDE.md` (hard rules). Never read secret files; never print secret values. This skill is read-only.
- Optional but useful: `security-reports/00-recon.md` (entry points and AI surface) and the previous
  report in `security-reports/optimization/` for a New / Persisting / Done comparison.
- Load references on demand (do not load all at once):

| Need | Reference |
|---|---|
| Locating code, layering, smells, proving dead code | `references/structure-checklist.md` |
| Performance, database, LLM cost, dependencies, AI-tooling, how to measure | `references/optimization-patterns.md` |
| Report structure and scoring scale | `references/optimization-report-template.md` |

## Workflow

### Step 1 - Plan first
State the scope, the categories you will cover, what you will reuse, and where the report will be written.
Get the user's confirmation before analysing (the `/code-optimize` command enforces this).

### Step 2 - Locate and map the code
Follow section 1 of the structure checklist: source roots, sizes, entry points, tests, config, infra.
Reuse the recon output when it exists. Produce the "Code found" table.

### Step 3 - Structure analysis
Walk the smell table (god modules, cycles, duplication, config sprawl, import-time side effects, mixed
sync and async, untested critical paths). Prove dead code with the full procedure, not a single search.

### Step 4 - Hot-path analysis
For each entry point trace what happens per request or per item: blocking calls in async code, N+1
queries, repeated client construction, missing pooling, unbounded reads, repeated work.
Follow `optimization-patterns.md` sections 1-6.

### Step 5 - LLM cost and latency
For every LLM call site: model tier versus task, prompt layout (stable prefix first), history growth,
tool-result size, `max_tokens`, repeated calls, streaming, batching. Section 7 of the patterns file.

### Step 6 - Dependencies, tests, AI-tooling
Unused or duplicate packages, slow startup, untested critical paths, and the repo's own agents,
commands and `CLAUDE.md` (specific descriptions, minimal tools, sensible model tier, short always-loaded context).

### Step 7 - Triage every candidate
Answer all four before reporting:
1. **Is it on a hot or frequently changed path?** (per request, per item, every build, every edit)
2. **Is the waste real?** Evidence from the code, not intuition. If it depends on data size or traffic,
   mark `Needs verification`.
3. **Does an existing mechanism already cover it?** (framework threadpool for plain `def` endpoints,
   a pool, a cache, a client created once)
4. **What does the change cost and risk?** (effort S/M/L, tests needed, behaviour change, security impact)

If (1) or (2) is unknown, the confidence is `Needs verification` and Payoff is capped at 5.
Tests, examples and one-off scripts are rated at most 3.

### Step 8 - Score and report
Score each finding with Payoff 1-10 and Effort S/M/L (scale in the template). Order by Payoff, then
Effort. Use the finding format and report structure in `references/optimization-report-template.md`.
Do not state numeric speed-ups you did not measure; give a "How to measure" instead.

## Rules specific to this skill
- Optimization findings use IDs `OPT-<AREA>-<NNN>` and are **not** added to `findings.json` or SARIF.
- Never trade a guardrail for speed: no removing redaction, auth checks, validation or tenant filters.
- Findings about this kit's own guardrail files (hooks, `settings.json`, `security/scripts/`, `kit.lock.json`)
  are informational only.
- Write only under `security-reports/optimization/`. Source changes happen only after the human asks
  for a specific finding and approves a plan.

## Verification
- Every finding has `file:line`, evidence, a suggested change, a way to measure, and the risk of change.
- Every dead-code finding lists the searches that were run.
- The "Code found" table, "Looks good" list and "Security cross-references" sections are present.
- `python3 security/scripts/redact.py --check <report>` exits 0.
- Coverage table marks each area Reviewed / N/A / Not reviewed (with reason).

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

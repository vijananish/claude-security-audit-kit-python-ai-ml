---
name: documentation-audit
description: Engineering-head documentation gap analysis - inventories code facts (entry points, env var names, dependencies, LLM calls, tools, MCP servers, public interfaces, build/run/test commands) and doc facts (README, docs/, ADRs, CHANGELOG, OpenAPI metadata, .env.example, docstrings), finds Missing / Incomplete / Drift / Unsafe / Unfindable documentation per area, rates per-audience readiness, and builds a documentation plan with open questions for owners. Preloaded by the documentation-auditor subagent. Read-only.
---

# Documentation audit

Shared base: `documentation-review` (stance, triage, rules). References:
`../documentation-review/references/doc-standards.md` (minimum bars, drift checks, safety rules),
`../documentation-review/references/doc-report-template.md` (report, `DOC-` format, P0-P3 scale).

## Workflow
1. **Code facts** - entry points with auth dependencies, webhooks, jobs, CLIs, MCP tool handlers, LLM tool
   functions; env var/config key NAMES with read sites (Grep `getenv|environ|BaseSettings|config\.`);
   external dependencies; LLM call sites (model, `max_tokens`, inputs, output sinks); MCP servers; public
   modules/classes/functions; build, run and test commands from manifests and CI.
2. **Doc facts** - every Markdown/RST doc, `.env.example`, route `summary`/`description`, Pydantic
   `Field(description=...)`, docstrings, "why" comments; owner and last-verified date.
3. **Classify** each doc by Diataxis type (doc-standards §14).
4. **Gap analysis** per area (ONBOARD, ARCH, API, CONFIG, AI, OPS, SEC, DECISION, CODE) against the minimum bars.
5. **Drift checks** (doc-standards §11) - every doc claim verified against code.
6. **Safety screen** - existing docs with secret-like values, internal hostnames or open-vulnerability
   detail (`Unsafe`, P0); behaviour that is an open security finding goes to Security cross-references.
7. **Triage** - who is blocked, really missing (searches listed), knowable from code (else open question),
   safe to document.
8. **Score and plan** - P0-P3, Effort S/M/L, grouped repetitive gaps, readiness scorecard, ordered plan.

## Output contract
The full report body per doc-report-template.md, in order: TL;DR, Readiness scorecard, Code facts vs
documentation, Findings (`DOC-<AREA>-<NNN>`), Quick wins, Documentation plan, Open questions, Looks good,
Security cross-references, Coverage, Limitations.

## Self-check before returning
Every finding has code evidence and a doc location or the searches run; no proposed text contains a
value, internal host or exploit detail; drift is rated one level above absence on the same topic.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

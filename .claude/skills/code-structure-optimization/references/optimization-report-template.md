# Optimization Report - <topic> | <YYYY-MM-DD HH:MM>

File name: `security-reports/optimization/<YYYY-MM-DD-HHMM>-<topic-slug>.md`
(if the time is unknown, use the next free sequence number: `001-<topic-slug>.md`).

| | |
|---|---|
| Commit | `<git rev-parse HEAD>` or "not a git repository" |
| Scope | <paths / services> |
| Categories | STRUCT / PERF / COST / DEP / TEST / TOOL (those that apply) |
| Reviewer | Claude Code (code-structure-optimizer) - **estimates, requires human validation** |

## TL;DR
1-2 sentences, actionable: the single most valuable change and where it is.

## Code found
| Path | Role | Lines | Notes |
|---|---|---|---|

Language and file counts - ten largest files - entry points - test layout - skipped paths (with reason).

## Findings
Ordered by Payoff (high first), then Effort (low first).

```
### OPT-<AREA>-<NNN>: <short title>
- **Payoff:** 1-10   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related locations)
- **Category:** STRUCT | PERF | COST | DEP | TEST | TOOL
- **Evidence:** minimal code excerpt (secrets masked)
- **Why it matters:** the concrete cost (latency, tokens, memory, maintainability) and on which path
- **Suggested change:** concrete corrected code or structure
- **How to measure:** the benchmark, query plan, token count or test that proves the benefit
- **Risk of change:** behaviour risk, tests needed first, security cross-reference if any
```

Area codes: `STRUCT` structure and dead code, `PERF` runtime performance, `COST` LLM tokens and spend,
`DEP` dependencies and startup, `TEST` test gaps, `TOOL` AI-tooling configuration.

### Payoff scale (adapted from the 1-10 source scoring used by claude-code-optimizer)
| Score | Meaning |
|---|---|
| 9-10 | Hot path hit on every request or call; large, easily measured benefit |
| 7-8 | Frequent path, clear benefit, or a structural problem that slows every change |
| 5-6 | Occasional path or moderate benefit |
| 3-4 | Minor benefit or cosmetic |
| 1-2 | Housekeeping |

## Quick wins
Findings with Payoff 7 or more and Effort S. One line each, with the finding ID.

## Actions
- **Now:** immediate, low-risk changes (IDs)
- **Later:** strategic or riskier changes, with prerequisites such as tests (IDs)

## Looks good (do not change)
Things checked that are already fine, with `file:line`, so nobody "fixes" them.

## Other observations (not optimization)
Correctness problems noticed on the way (for example a write that is never committed). Not scored.

## Security cross-references
Issues seen that belong to the security audit (area code and location only, no severity rating).
Recommend `/security-audit` or `/security-review-diff` for them.

## Change since last report
New / Persisting / Done compared with the previous file in `security-reports/optimization/`
(omit on the first report).

## Coverage
| Area | Status | Notes |
|---|---|---|
| Structure and layering | Reviewed / N/A / Not reviewed | |
| Hot paths (async, DB, HTTP, caching) | | |
| LLM cost and latency | | |
| Dependencies and startup | | |
| Tests | | |
| AI-tooling configuration | | |

## Limitations
Static review only; no benchmarks were run. Payoff scores are estimates. Measure before and after
each change. Secret values were never read or reproduced.

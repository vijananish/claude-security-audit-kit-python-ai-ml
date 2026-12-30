# Documentation Review - <topic> | <YYYY-MM-DD HH:MM>

File name: `security-reports/docs/<YYYY-MM-DD-HHMM>-<topic-slug>.md`
(if the time is unknown, use the next free sequence number: `001-<topic-slug>.md`).

| | |
|---|---|
| Commit | `<git rev-parse HEAD>` or "not a git repository" |
| Scope | <paths / services> |
| Audiences | New engineer / Maintainer / API consumer / On-call / Security reviewer / Leadership |
| Reviewer | Claude Code (documentation-auditor) - **requires human validation** |

## TL;DR (engineering-head summary)
2-3 sentences: is this service documented well enough to be owned by someone new? The single most
important gap and the risk it carries.

## Readiness scorecard
| Audience | Rating (Ready / Partial / Blocked) | Why | Blocking findings |
|---|---|---|---|

## Code facts vs documentation
| Fact type | Found in code | Documented | Correct | Notes |
|---|---|---|---|---|
| Entry points (routes, webhooks, jobs, CLIs) | n | n | n | |
| Environment variables (names) | n | n | n | |
| External dependencies | n | n | n | |
| LLM call sites / tools / MCP servers | n | n | n | |
| Public modules with docstrings | n of N | | | |

## Findings
Ordered by Priority, then Effort.

```
### DOC-<AREA>-<NNN>: <short title>
- **Priority:** P0 | P1 | P2 | P3   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Audience affected:** <who is blocked or misled>
- **Code evidence:** path/to/file.py:LINE (+ related) - what the code does
- **Doc location:** path/to/doc.md:LINE, or "absent - searched: <patterns and paths>"
- **Gap type:** Missing | Incomplete | Drift (wrong) | Unsafe (secret/internal/vuln detail) | Unfindable
- **Why it matters:** the concrete consequence (outage, wrong integration, onboarding time, security exposure)
- **Proposed doc change:** target file + section + outline or exact text (no secrets, no invented facts)
- **Open questions:** facts the code cannot answer, each with the owner role
```

Area codes: `ONBOARD`, `ARCH`, `API`, `CONFIG`, `AI`, `OPS`, `SEC`, `DECISION`, `CODE`, `DRIFT`.

### Priority scale
| Priority | Meaning | Examples |
|---|---|---|
| P0 | Causes an outage, a security exposure, or a wrong integration; or blocks a new engineer from running the service | Required env var undocumented; webhook contract unknown; docs instruct an unsafe setting; README cannot get the app running |
| P1 | Slows every change or every incident | No architecture/flow doc; no runbook for a critical dependency; auth model undocumented; drift in API docs |
| P2 | Hurts maintainers of specific areas | Missing docstrings on public interfaces; no ADR for a surprising decision |
| P3 | Polish | Style consistency, broken links in non-critical docs |

Drift on a topic is rated one level higher than absence on the same topic (wrong docs mislead).

## Quick wins
P0/P1 with Effort S. One line each with the finding ID.

## Documentation plan (for `/docs-fix`)
| Order | Finding IDs | File to create or change | Content outline | Needs owner input? |
|---|---|---|---|---|

## Open questions for owners
| # | Question | Owner role | Blocks finding |
|---|---|---|---|

## Looks good (do not change)
Existing docs that are accurate and useful, with location.

## Security cross-references
Behaviour that must NOT be documented as intended because it is (or looks like) a vulnerability, and any
repository text addressed to AI agents. Area code and location only. Recommend `/security-audit`.

## Change since last report
New / Persisting / Done compared with the previous file in `security-reports/docs/` (omit on first report).

## Coverage
| Area | Status | Notes |
|---|---|---|
| ONBOARD | Reviewed / N/A / Not reviewed | |
| ARCH | | |
| API | | |
| CONFIG | | |
| AI | | |
| OPS | | |
| SEC | | |
| DECISION | | |
| CODE | | |
| DRIFT checks | | |

## Limitations
Static review. Facts not present in code (SLOs, owners, deployment targets, business rules) are listed as
open questions, not documented. Secret values were never read or reproduced.

# Security Audit Report — <repository name>

| | |
|---|---|
| Date | YYYY-MM-DD |
| Commit | `<git rev-parse HEAD>` |
| Scope | <paths / services in scope> |
| Out of scope | <excluded> |
| Method | White-box code review assisted by Claude Code + deterministic scanners (list which ran) |
| Reviewer | Claude Code (security-audit kit) — **requires human validation** |

## At a glance
**Verdict:** 🔴 Not ready / 🟠 Ready with fixes / 🟢 Ready - <one sentence why>

**In one paragraph:** <what was reviewed, what is good, what is worrying, whether passwords and keys are
kept safe - written for someone who does not write code>

| Action | Count | What it means |
|---|---|---|
| 🔴 Fix now | | Real, reachable problems. Fix before the next release or merge. |
| 🟠 Fix this sprint | | Real problems with limited reach, or serious ones still being confirmed. |
| 🟡 Plan it | | Hardening and quality gaps. Backlog with an owner. |
| 🟢 No action | | Observations, accepted risks, things confirmed to be fine. |

**Top risks in plain words:**
1. <what could happen, to whom - one sentence>
2. <...>
3. <...>

**Decision needed from you:** <accept a risk / fund work / pick an owner - or "None">
**Effort for everything in 🔴 and 🟠:** about <N> engineer-days.

**Contents:** 1 Summary · 2 System overview · 3 Credential scorecard · 4 Findings · 5 Roadmap · 6 Coverage ·
7 Changes since last audit · 8 Rejected candidates · 9 Machine-readable output · 10 Limitations ·
11 Completeness · Glossary

## 1. Executive summary
3–6 sentences for leadership: overall risk posture, the most important issues in plain
language, whether credentials are contained, and the top three actions.

| Severity | Count | Fix now | Fix this sprint | Plan it | No action |
|---|---|---|---|---|---|
| Critical | | | | | |
| High | | | | | |
| Medium | | | | | |
| Low | | | | | |
| Info | | | | | |

## 2. System overview & threat model
- Architecture summary (components, LLM providers, MCP servers, data stores, third parties).
- Trust boundaries and the main data flows (a Mermaid diagram is welcome).
- Assets: credentials, user data, tenant data, money/actions, model/tool capabilities.
- Threat actors considered: anonymous internet user, authenticated user, malicious tenant,
  malicious document/web content (indirect prompt injection), compromised MCP server/dependency, insider.

## 3. Credential containment scorecard
| ID | Invariant | Status | Evidence |
|---|---|---|---|
| INV-01 | No secrets in source/history | | |
| INV-02 | Centralised typed loading | | |
| INV-03 | No secrets in logs | | |
| INV-04 | No secrets in API responses | | |
| INV-05 | No secrets in LLM context | | |
| INV-06 | Least-privilege MCP/tools | | |
| INV-07 | No outbound leakage / SSRF | | |
| INV-08 | Secrets at rest protected | | |
| INV-09 | Scoped, separated, rotatable | | |
| INV-10 | Telemetry scrubbed | | |

Credential inventory (names only):
| Name | Loaded at | Used by | Privilege | Notes |
|---|---|---|---|---|

### 3b. AI security coverage (only when the repo uses LLMs, agents, RAG or ML models)
- OWASP LLM Top 10 (2025) coverage table and guardrail layer matrix (`llm-mcp-security.md` §14).
- Model inventory (`ai-model-supply-chain.md`; scanner verdicts from `security-reports/raw/model-artifacts.json`).
- Authorized dynamic test plan (§15) for controls whose effectiveness is Unverified - for the team to run
  in a test environment under written authorization; not executed by this audit.

## 4. Findings
Ordered by severity, then confidence. Use the mandatory format from CLAUDE.md §6 (with the evidence
class for AI findings).

### 4b. Attack chains (red-team view — from `findings/chains.md`, when attack-chain-analyst ran)
| Chain | Combined severity | Confidence | Entry point | Steps (finding IDs) | Final impact |
|---|---|---|---|---|---|
| CHAIN-001 | | | | SEC-…→SEC-…→SEC-… | |

**Chain breakers** (fix these first — each breaks the most chains):
| Fix / finding ID | Chains broken | Effort |
|---|---|---|

Chains link only verified findings; a chain with a hypothetical link is `Needs verification` and capped at
Medium. CHAIN entries are not new findings and are not in `findings.json`/SARIF.

## 5. Remediation roadmap
Order within each priority: chain breakers first, then by severity.
| Priority | Finding IDs | Action | Owner | Effort |
|---|---|---|---|---|
| Immediate (24–48h) | | Rotate exposed credentials; disable debug; close unauth endpoints | | |
| Short term (≤2 weeks) | | | | |
| Medium term (≤1 quarter) | | | | |

## 6. Coverage
| Area | Status | Notes |
|---|---|---|
| Credentials & secrets | Reviewed / N/A / Not reviewed | |
| AuthN / AuthZ | | |
| Injection & deserialization | | |
| SSRF / files | | |
| LLM prompts & output handling | | |
| Agents / tools / MCP | | |
| RAG / vector store | | |
| Database layer | | |
| Configuration & deployment | | |
| Privacy / personal data | | |
| Webhooks / OAuth / GraphQL / business logic | | |
| Dependencies & CI/CD | | |
| Hidden Unicode / repo AI-tooling config | | |
| AI-tooling config in repo | | |

Scanners run: <gitleaks / trufflehog / bandit / semgrep / pip-audit — versions>; not run: <list>.

### 6b. File coverage ledger (merged from every agent; see the `report-completeness` skill)
Files in scope: N (`git ls-files <scope> | wc -l`, or the diff-mode list) | Reviewed R | Partially reviewed P |
Not reviewed U | Not applicable A  (R+P+U+A = N). List every Partially reviewed and Not reviewed file with
the reason and which agent should cover it next.

### 6c. Not checked
Every check any agent marked `Not checked`: agent | check | reason | how to close it.

### 6d. Agents run
| Agent | Ran? (or skipped: reason) | Full output | Items returned | Output complete? |
|---|---|---|---|---|

## 7. Change since last audit
New / Persisting / Fixed table from `compare_findings.py` (omit on first audit).

## 8. Rejected / downgraded candidates
Brief list of candidates the verifier rejected and why (shows rigor, prevents re-reporting).

## 8b. Reconciliation
| Agent | Items returned | In this report | Rejected by verifier | Merged as duplicate (into ID) |
|---|---|---|---|---|
Totals must satisfy: returned = in report + rejected + merged. Any gap is a defect in the report.

## 9. Machine-readable output
`security-reports/findings.json` (schema `security/schema/findings.schema.json`) and
`security-reports/findings.sarif` (upload to GitHub code scanning). Audit trail: `security-reports/.audit/trail.jsonl`.

## 10. Limitations
Static review only; no runtime testing against live services; findings require human
validation; secret values were intentionally never read or reproduced.

## 11. Completeness statement
```
Files in scope: N | reviewed R | partial P | not reviewed U | not applicable A
Checks: C | finding F | clean K | not applicable X | not checked Y
Findings: n (Critical a, High b, Medium c, Low d, Info e) | rejected r | merged m
Agents: run g of h planned | all outputs complete: yes / no - <which, why>
```

## Glossary
Every technical term used in this report, in one plain sentence each. For example:
| Term | Meaning |
|---|---|
| IDOR | One user reading or changing another user's records just by changing an ID in the request. |
| Prompt injection | Text that tricks the AI model into ignoring its instructions. |
| SSRF | Making our server fetch a URL chosen by an attacker, often to reach internal systems. |

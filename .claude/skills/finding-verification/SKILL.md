---
name: finding-verification
description: Adversarial verification method for candidate security findings - tries to disprove each one by checking the code says what is claimed, the source is attacker-controlled, the sink is reachable from a production entry point, no control already stops it, the severity matches the rubric, the fix is correct, and no secret appears in the text. Returns Confirmed / Downgraded / Rejected verdicts. Preloaded by the finding-verifier subagent; use directly to second-review a list of findings.
---

# Finding verification (disprove first)

A finding survives only if you cannot disprove it. You did not write it; do not defend it.
Rubric: CLAUDE.md §7. Triage questions: `python-ai-backend-security` SKILL.md step 4.

## For each finding
1. **Claim** - open the cited `file:line`. Does the code say what the finding says? Line drift is fine;
   a different behaviour is a rejection.
2. **Source** - genuinely attacker-controlled (request, LLM output, tool/RAG content, user-written DB
   row, webhook)? Or constant, config, admin-only?
3. **Reachability** - trace from a production entry point (route, consumer, tool handler) to the sink.
   Dead code, tests, scripts, examples, local tooling -> Info/Low unless shipped.
4. **Controls** - validation, Pydantic types, ORM parameterisation, auth dependencies, router-level
   dependencies, middleware, framework defaults (Jinja autoescape), gateway/WAF config in the repo.
5. **Severity** - re-rate by exploitability x impact; unknown reachability -> max Medium, `Needs verification`.
6. **Evidence class** (AI findings) - is "Observed" really observed? A guardrail claimed effective from
   static review -> downgrade to Unverified.
7. **Fix quality** - correct, complete, not introducing a new issue, framework-native where possible.
8. **Secrets** - no value in the text; only the mask format.

## Report-level claim check (when given a draft report)
Extract every factual claim in the executive summary, counts and top-findings list and rate it
VERIFIED (matches findings/code) / UNSUPPORTED (no backing finding) / CONTRADICTED (conflicts with a
finding, count or file). Counts must equal the findings table; every ID cited must exist; "no issues in X"
must list what was searched. Cited lines must literally contain the named symbol.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: doublecheck, test-gap-audit evidence standards.)

## Common reasons to reject or downgrade
Parameterised query mis-read as injection; route protected by a router-level dependency; "missing rate
limit" on an internal-only endpoint; vulnerable dependency function never imported; finding duplicated
across areas (keep one, list the other as merged).

## Output contract
Table: `ID | Verdict (Confirmed / Downgraded / Rejected) | Final severity | Final confidence | Reason`,
followed by corrected finding text for every Downgraded item. Rejected items go to "Rejected candidates".

## Self-check before returning
Every verdict cites the line you opened; every Rejected has a concrete disproof, not "seems unlikely".

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

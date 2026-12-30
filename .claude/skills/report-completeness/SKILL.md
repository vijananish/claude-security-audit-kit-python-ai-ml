---
name: report-completeness
description: "Shared completeness and readability standard preloaded by every agent and applied by every command that writes a report. Completeness: a coverage ledger for every file in scope, a status for every checklist item (finding, clean with evidence, not applicable, not checked), every instance with file:line, no empty fields, reproducible inventories, continuation when output is too long, a reconciled completeness statement, and safe report writing. Readability: an 'At a glance' box with a verdict and action counts for managers, a plain-language block with a practical example for every item, the same action labels everywhere (Fix now, Fix this sprint, Plan it, No action) with effort sizes, clear formatting, clickable locations, diagrams and a glossary. Use whenever an agent returns results or a command writes a report."
---

# Report completeness

A report is complete only when a reader can tell, for every file and every check in scope, what was
done and what was found. Silence is never allowed to mean "clean". This standard is added to each
agent's or skill's own output contract, never instead of it. Secret values stay masked everywhere.

## 1. Coverage ledger (start of every output)
- **Scope:** the path(s), the commit (`git rev-parse --short HEAD`) and, in diff mode, `base=<ref>`.
- **Files in scope:** the count and how it was obtained (for example `git ls-files <scope> | wc -l`, or
  the diff mode list). Every file lands in exactly one bucket:
  `Reviewed` / `Partially reviewed (which part, why)` / `Not reviewed (why)` / `Not applicable to this
  lens (why)`. The bucket counts must add up to the total.
- With 50 or fewer files, list every file. With more, show counts per directory, and still list every
  `Partially reviewed` and `Not reviewed` file individually.
- **Inputs used:** recon, scanner outputs, earlier reports and specs, each marked used / missing.
- **Tools:** which scanners or scripts ran, and which were missing or failed (with the error line).

## 2. Every check gets a status
Make a **Checklist status** table covering every workflow step and checklist bullet of the agent's own
skill: `check | status | evidence`. The status is exactly one of:
- `Finding` - with the ID(s);
- `Clean` - with the evidence that the control exists (`file:line` of the validator, handler, config);
- `Not applicable` - with why (for example "no MCP servers: grep `mcp` in `type: py` returned 0 files");
- `Not checked` - with why (blocked file, missing input, out of time or budget), so a human can follow up.

## 3. Every instance, every field
- List **every** occurrence with its own `file:line`. Never write "etc.", "and others", "...", "similar
  issues elsewhere" or "for example". With many instances of one root cause, keep one finding and add a
  locations table listing all of them.
- Fill **every** field of the finding format (CLAUDE.md §6, or the skill's own format). If a value is
  unknown, write `Unknown - <what would settle it>`; never leave a field empty or drop it.
- Give the source-to-sink path in full, including the intermediate functions.
- Include rejected or downgraded candidates in a short **Considered and rejected** table (location,
  reason), so a reviewer can see they were not missed.

## 4. Inventories are reproducible
Each inventory (endpoints, LLM calls, tools, credentials by name, data stores, dependencies, tests,
docs...) states its **count** and the **search used to build it** (grep pattern and file type, or the
script). If recon reported a different count for the same thing, explain the difference.

## 5. Too long for one reply
Never shorten detail to fit. If the output would be cut off, end the reply at a clean item boundary with
```
OUTPUT INCOMPLETE - continue from: <last item ID or file:line>; remaining: <what is left>
```
The caller then invokes the same agent again with "continue from <that point>", and joins the parts in
order. Repeat until the completeness statement says complete.

## 6. Completeness statement (end of every output)
```
Completeness
- Files in scope: N  | reviewed R | partial P | not reviewed U | not applicable A   (R+P+U+A = N)
- Checklist items: C | finding F | clean K | not applicable X | not checked Y       (F+K+X+Y = C)
- Findings/items reported: n (by severity) | considered and rejected: r
- Output complete: yes | no - <what remains and why>
```
If a sum does not reconcile, fix the output before returning it.

## 7. Rules for commands that combine agent outputs
- Save each agent's **full** output under `security-reports/findings/` (or the command's folder) before
  summarising; the report links to every one of them.
- Carry **every** item into the final report. Verifier rejections and merged duplicates are listed with
  their reason and the IDs involved, never silently dropped.
- **Reconcile:** items from agents = items in report + rejected + merged. Show this table in the report.
- Merge every agent's coverage ledger; a file is `Reviewed` only if at least one relevant agent reviewed
  it, and `Not reviewed` files appear in the report's Coverage section.
- The report's structure: header (scope, commit, date, base, tools run or missing) -> summary ->
  coverage -> findings/items in full -> clean checks -> not checked -> limitations -> reconciliation ->
  appendix (links to the full agent outputs).
- The chat message is a summary; the report file is complete. Say where the full report is.

## 8. How to write report files (every command)
Report writes are pre-approved only for `security-reports/**` through the Write and Edit tools. To
avoid permission prompts and lost reports:
- **Use the Write tool** to create each report file and the Edit tool to change one. Never build a report
  with Bash (`cat >>`, `tee`, `echo >`, heredocs, `cp`, `mv`) or with a helper script, and never write
  outside `security-reports/` (no scratchpad or `/tmp` files).
- **Save as you go.** Write each agent's full output to its file (for example
  `security-reports/findings/api-surface.md`) as soon as the agent returns, before verification, so
  nothing is lost if a later step stops.
- **Large reports go in parts.** If a report would not fit in one Write (roughly more than 1,500 lines, or
  the reply would be cut off), write the main report with the summary, coverage, reconciliation and
  completeness statement, and write the rest as numbered part files next to it, for example
  `security-reports/API_ANALYSIS.parts/01-contract-matrix.md`, `02-endpoint-cards.md`. The main report
  links every part. Never concatenate files with Bash.
- **Update, don't rewrite.** After verification, change severities in the saved agent files with Edit, and
  add a "Verification" section; keep the original wording of each item.
- **Then check:** `python3 security/scripts/redact.py --check <file>` for every file written.
- **If a write is refused** (a prompt was declined or a hook blocked it): stop, tell the human which file
  and why, and do not retry it another way. Everything already saved stays valid.

## 9. Readable by everyone: manager, engineer and non-specialist
Every report has two layers: a **plain-language layer** that anyone can act on, and the **engineer
layer** with full technical detail. Never drop the engineer detail to make the report shorter.

### 9.1 "At a glance" box (top of every report, before anything technical)
```
## At a glance
**Verdict:** 🔴 Not ready / 🟠 Ready with fixes / 🟢 Ready (one sentence why)
**In one paragraph:** what was reviewed, what is good, what is worrying - no jargon.

| Action | Count | What it means |
|---|---|---|
| 🔴 Fix now | 2 | Real, reachable problems. Fix before the next release or merge. |
| 🟠 Fix this sprint | 5 | Real problems with limited reach, or serious ones still being confirmed. |
| 🟡 Plan it | 9 | Hardening and quality gaps. Put them on the backlog with an owner. |
| 🟢 No action | 4 | Observations, accepted risks, or things confirmed to be fine. |

**Top risks in plain words:** 3 bullets, one sentence each: what could happen, to whom.
**Decision needed from you:** anything a manager must decide (accept a risk, fund work, pick an owner),
or "None".
**Effort to fix everything in 🔴 and 🟠:** about N engineer-days (sum of the items below).
```

### 9.2 Every item starts with a plain-language block
Whatever the ID type (`SEC-`, `CQ-`, `API-`, `DOC-`, `OPT-`, `QA-`, `AIGOV-`, `CTRL-`...), put this block
first, then the engineer detail in the item's own format:
```
### 🔴 SEC-APP-004: Customers can set their own booking price
**In plain words:** The booking form sends the price from the user's phone, and the server trusts it.
**Practical example:** A user edits the request and books a 400 USD hotel night for 1 USD. The booking
is confirmed and the company pays the supplier the difference.
**Who or what is affected:** every paid booking; direct money loss; no special skill needed.
**If we do nothing:** anyone who notices can repeat it; losses grow until someone checks the ledger.
**Action:** 🔴 Fix now - reachable by any logged-in user and causes direct loss.
**Effort:** Small (under half a day): read the price from the server-side offer, not the request.
**Where:** [app/api/bookings.py:57](../app/api/bookings.py#L57)
**Fix with:** `/fix SEC-APP-004` (DOC items: `/docs-fix <ID>`; CHAIN/PANEL items: fix the listed IDs; RT/EVAL: no fix command)

<engineer detail: Severity, Confidence, Category, Source -> Sink, Evidence, Fix code, Verification>
```
- **Practical example** = a short, concrete, realistic story with a named actor (a user, a tenant, a
  partner, an attacker) and a visible outcome (money, data, outage, wrong answer, angry customer). Use
  real endpoint and field names from the code. Never include a working exploit payload or a secret.
- For non-security items use the same block: for example "Practical example: when Bedrock is slow, the
  chat request hangs for 2 minutes and the user sees a spinner, then a blank screen".
- Every fixable item ends its plain-language block with **Fix with:** and the exact command, so a reader
  can hand it straight to an engineer.
- For items that are fine (`Clean`), one plain line is enough: "Login rate limiting is in place
  (`app/middleware/rate_limit.py:20`); nothing to do."

### 9.3 Action labels (same in every report)
| Label | Security findings | Quality / API / docs / optimization items |
|---|---|---|
| 🔴 Fix now | Critical; High that is Confirmed or Likely | Blocker; anything breaking production behaviour |
| 🟠 Fix this sprint | High that Needs verification; Medium that is Confirmed or Likely | Critical; user-visible bugs |
| 🟡 Plan it | Medium that Needs verification; Low | Major; maintainability, missing tests, docs gaps |
| 🟢 No action | Info; accepted risks; clean checks | Minor or Info, unless cheap to fix |
Always add the reason after the label ("reachable without login", "only admins can reach it"). A human
may move an item to another label; record who and why.

### 9.4 Effort sizes
Small = under half a day; Medium = up to 2 days; Large = more than 2 days (say what makes it large).
The "At a glance" effort total adds up the 🔴 and 🟠 items.

### 9.5 Formatting rules
- One `#` title, then `##` sections in the order of the report's contract, `###` per item. Every report
  has a short contents list when it has more than 5 sections.
- Tables: at most 6 columns; one fact per cell; long text goes below the table, not in it.
- Paragraphs: at most 4 lines. Prefer short bullets. Bold only the key words.
- Code: fenced blocks with the language (`python`, `json`, `yaml`), at most ~15 lines per excerpt,
  secrets masked.
- Locations: `file:line` as a Markdown link relative to the report file, so editors open it in one click
  (from `security-reports/` use `../path/to/file.py#L57`; from deeper folders add one `../` per level).
- Diagrams: a Mermaid diagram when a flow is easier to see than to read (attack chain, data flow,
  request path through middleware); keep it under ~15 nodes.
- Explain every acronym on first use ("IDOR (one user reading another user's records by changing an
  ID)"), and end the report with a **Glossary** of every technical term used in it.
- Plain words in the plain-language layer: no "sink", "taint", "deserialization", "CWE" there; those
  belong in the engineer detail.
- Numbers instead of adjectives: "27 endpoints, 4 without input limits", not "many endpoints".
- Same names everywhere: an item ID, title and label never change between the summary, the body and the
  appendix.

## 10. "How to fix" section (end of every report that lists items, and of the chat reply)
Every report that lists items ends with this section, and the chat reply repeats it, so nobody has to work
out the next step:
```
## How to fix
| Action | Items | Run |
|---|---|---|
| 🔴 Fix now | SEC-APP-004, API-ERR-003 | `/fix SEC-APP-004,API-ERR-003` |
| 🟠 Fix this sprint | API-IN-002, CQ-BUG-005, TM-007 | `/fix API-IN-002,CQ-BUG-005,TM-007` |
| 🟡 Plan it | CQ-SMELL-011, OPT-PERF-002 | `/fix CQ-SMELL-011` · `/fix OPT-PERF-002` |
| 📄 Docs | DOC-API-003, DOC-ENV-001 | `/docs-fix DOC-API-003,DOC-ENV-001` |
| 👤 Needs a person | AIGOV-002 (owner decision), RT-004 (run in test env) | not a code fix: <who, what> |
```
- List **every** fixable item exactly once, in the row of its action label (🟢 No action items are not listed).
- Group items with the same root cause in one `/fix` call; otherwise keep calls short (at most ~5 IDs).
- `CHAIN-` / `PANEL-` items appear as the IDs they point to; `RT-` and `EVAL-` go in "Needs a person".
- Then one line: "Before fixing `SEC-` items, consider `/variant-hunt <ID>` to find copies of the same bug."

## Self-check before returning
Coverage ledger present and adds up; checklist status table covers every bullet in the agent's skill;
no "etc." / "similar elsewhere" / empty fields; every inventory has a count and a search method;
completeness statement present and reconciled; nothing truncated without an `OUTPUT INCOMPLETE` marker;
every report file written with the Write/Edit tools under `security-reports/` and redaction-checked;
"At a glance" box present; every item has its plain-language block, practical example, action label
with reason and effort; every acronym explained and listed in the Glossary; a "How to fix" section lists every fixable item once with
the exact command.

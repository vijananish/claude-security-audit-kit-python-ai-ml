# Role brief: Software Engineer — Individual Contributor (IC)

**Also called:** Software Engineer (SWE), Software Development Engineer (SDE), developer, backend engineer, full-stack engineer  
**Reports to:** Engineering Manager (**EM**) (or Tech Lead (**TL**) in very small teams)  
**Partners with:** Tech Lead (**TL**), peer reviewers, on-call, Application Security (**AppSec**) (when escalated)  
**Your job with this kit:** run the right review on your change, fix what you own, escalate what you don’t — without fear and without disabling safety rails

**Abbreviations:** see [`README.md`](README.md) quick reference and [`../GLOSSARY.md`](../GLOSSARY.md) §0. Pull Request (**PR**), Large Language Model (**LLM**), Model Context Protocol (**MCP**), Retrieval-Augmented Generation (**RAG**).

Index: [`README.md`](README.md) · Company brief: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) · Commands: [`../../COMMANDS.md`](../../COMMANDS.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

Imagine you finish a kitchen renovation and, before guests arrive, you walk through with a checklist:
gas off? smoke alarm working? knives not in reach of kids? That walkthrough does **not** replace a fire
marshal inspection, and it does not remodel the house for you — it catches the dangerous stuff early.

This kit is that walkthrough for your **code**:

- You type a short command in Claude Code (like choosing “check this PR” or “check the whole service”).
- Several specialist “inspectors” look at different rooms (secrets, login, AI tools, databases, …).
- They leave notes in a folder called `security-reports/` (usually not committed to git).
- You fix the serious notes, or ask your Tech Lead when something is unclear.
- The kit does **not** merge your PR, does **not** touch production, and does **not** replace your
  teammate’s human code review.

You do **not** need to memorize 51 specialist names. Pick the command that matches what you changed.
Shared questions (why 18 commands vs 51 agents, do skills create files, etc.) live in
[`README.md`](README.md) §6 FAQ.

---

## 1. What this kit is (for you)

A **read-only AI reviewer** installed in your service/repo. You type a slash command in Claude Code;
specialist reviewers run and write results under `security-reports/` (usually gitignored).

It checks:

| Area | Everyday meaning |
|---|---|
| Classic security | Can someone break in, steal data, or act as another customer? |
| AI / LLM risks | Can a crafty prompt make the AI leak data or call a dangerous tool? |
| Privacy *engineering* signals | Where does personal data go? Would “delete my account” actually reach every copy? (Not legal advice.) |
| Quality / docs | Flaky concurrency, missing tests on critical paths, docs that lie about the API |

It does **not** merge your PR, hit production, or replace human code review.

```mermaid
flowchart LR
  You[You write code] --> Cmd[Slash command]
  Cmd --> Agents[Specialist reviewers]
  Agents --> Report[security-reports/]
  Report --> You2[You triage Critical/High]
  You2 --> Fix[Fix or escalate]
  Fix --> PR[Open / update PR]
```

### Tiny analogy — restaurant health check
- **Command** = “inspect tonight’s kitchen” vs “full annual inspection.”
- **Agents** = specialist inspectors (fridge temps, grease traps, staff hygiene).
- **Skill** = the checklist each inspector carries (you never hand a checklist to the customer — the
  inspector uses it).
- **Report** = the inspection form left on the counter (`security-reports/`).

---

## 2. Responsibilities

| You do | You do not |
|---|---|
| Run diff review on your PRs | Set org-wide policy |
| Fix findings in code you own | Accept Critical risk alone |
| Escalate unclear Critical/High | Disable hooks/guardrails |
| Rotate secrets if found (with AppSec) | Paste secret values into Slack/Jira/PR |
| Summarize review results in the PR | Maintain the kit version |
| Ask TL when a fix would break product behavior | Pretend “Needs verification” means “ignore” |

**RACI:** you are **Responsible** for PR reviews and implementing fixes. The Tech Lead is **Accountable**
for triage quality on the service.

**Fear-free culture note:** finding a High on your own PR is a *good* outcome — better than customers
finding it. Your EM should treat early finds as prevention, not as a performance hit. If someone shames
you for a first Medium, that is a culture problem, not a kit problem — escalate to TL/EM.

---

## 3. Which command to use

| Situation | Command | Why (layman) |
|---|---|---|
| Normal PR | `/security-review-diff base=origin/main` (or your default branch) | “Only check what I changed” — fast |
| Auth, billing, tenant isolation, PII, admin APIs | Ask TL for `/review-panel` on the diff | Several inspectors + a referee — for high-stakes changes |
| Touched config / secrets / auth wiring | `/secrets-scan` | “Did we leave keys under the doormat?” |
| Touched prompts, tools, MCP, RAG, agents | `/llm-audit` | AI-specific rooms of the house |
| Helping with a release | `/security-audit`, `/quality-gate` | Whole-house + quality scorecard |
| Assigned a finding ID | `/fix <ID>` | Helper proposes a patch — **you/human must approve** |
| Explore what exists | `/run-agents` | Menu of specialists and groups |

You do not need to learn all 51 agents. Run the command that matches the change; read the findings.
All shared Q&A: [`README.md`](README.md) §6 FAQ.

### What happens when you run a command?
1. Claude may show a **plan** (especially `/run-agents`, panel, fix). Read it; say Yes / Modify / Cancel.
2. Agents that do not apply (e.g. “MCP auditor” when you have no MCP) are **skipped with a reason**.
3. Files appear under `security-reports/`.
4. Chat gets a short summary — still open the report for Critical/High detail.

---

## 4. Daily workflow (detail)

```text
1. Implement on a branch
2. Run /security-review-diff <base>
3. Open the report — sort by Critical → High → Medium
4. For each Critical/High:
     a. Open file:line
     b. Read Source → Sink — can a real user reach it?
     c. Fix, or ask TL if product behavior conflicts
5. Re-run diff review
6. Open/update PR with finding IDs fixed and any deferred items + owner
7. If using /fix: never apply without approval
```

```mermaid
stateDiagram-v2
  [*] --> Coding
  Coding --> DiffReview
  DiffReview --> Triage
  Triage --> Fixing: Critical/High found
  Triage --> PRReady: clean or only Low/Info
  Fixing --> DiffReview
  PRReady --> PeerReview
  PeerReview --> Merged
  Triage --> Escalated: unclear / product conflict
  Escalated --> Triage: TL/AppSec guidance
```

### Layman tip — “Source → Sink”
Think of water: **source** = where dirty water enters (user input, uploaded file, LLM answer, tool
result). **Sink** = where it can do damage (SQL, shell, “delete user,” send email, write to another
tenant’s folder). A finding is serious when there is a pipe connecting them. If the pipe is capped by
strong auth or an allowlist, it may be a false alarm — still check with TL before dismissing Highs.

---

## 5. How to read a finding

| Field | What to check | Layman prompt |
|---|---|---|
| Severity | Critical/High → handle before merge | “Would I tell my manager before shipping?” |
| Confidence | “Needs verification” → investigate | “Is this a confirmed leak or a maybe?” |
| Location | Does `file:line` match a real path? | “Is the inspector looking at the right room?” |
| Source → Sink | Reachable from user/attacker input? | “Is there a real pipe?” |
| Impact | Data, credentials, money, tenancy, integrity, availability? | “What do we lose if wrong?” |
| Fix | Safe? Or does it weaken auth/tenant filters? | “Does the patch remove the lock to ‘fix’ the door?” |
| Verification | What test proves the fix? | “How do we know it won’t come back?” |

**Priority rule:** one High tenant-isolation issue beats twenty Low style smells.  
Closing “unused import” while customer A can see customer B’s documents is the wrong day at work.

### Severity in everyday terms

| Severity | Rough meaning |
|---|---|
| **Critical** | Drop everything — live key in repo, remote code execution, cross-customer data at scale, unauthenticated admin |
| **High** | Block the release — missing auth on money/PII/admin, AI tool that can export data or move money without approval |
| **Medium** | Real hardening gap; schedule it; don’t pretend it doesn’t exist |
| **Low / Info** | Education or polish — don’t block Critical/High for these |

---

## 6. Worked examples (stories)

### Example A — Normal API PR (“catalog endpoint”)
You add a GET endpoint that returns public catalog data — like adding a public menu board.

1. Run `/security-review-diff base=origin/main`.  
2. Report shows one Medium about missing rate limit (someone could hammer the menu) and two Info notes.  
3. You add a simple rate limit if it is cheap; otherwise ticket it (`BACK-123`) and tell TL in the PR.  
4. PR description: “Diff review clean of Critical/High; Medium rate-limit ticketed as BACK-123.”

**What good looks like:** honest PR text. Reviewers and future-you can see the debt.

### Example B — Auth change (“who can open the admin door”)
You change how JWT roles are checked on admin routes — like rewiring who has the master key.

1. Ask TL for `/review-panel` on the diff (auth is high-risk; one inspector is not enough).  
2. Arbiter flags a High: one route missing the role check (a side door without a lock).  
3. You add the check + a regression test (“try admin action as normal user → 403”).  
4. Re-run panel/diff until High is gone.  
5. Do not merge on “we’ll fix next sprint” without TL written acceptance.

### Example C — Secret found (“key under the doormat”)
Diff review reports a hardcoded API key in `settings.py` (Critical, INV-01).

1. Do **not** paste the key into Slack or the PR — that spreads the leak.  
2. Rotate the key at the cloud/provider console **first** (change the locks).  
3. Replace code with env/secrets-manager reference (prefer `/fix` / `secret_to_env` so the
   value stays masked in chat).  
4. Notify AppSec per team policy; tell EM.  
5. Deleting the line alone is **not** enough — git history may still contain the old key.

**Layman:** throwing away a photo of your house key does not help if copies already circulated — change
the lock, then clean up photos.

### Example D — Finding in code you did not write
Review surfaces a High in a shared utility you imported but did not author — like a faulty elevator
in a building you only rent a floor in.

1. Still flag it in the PR — silence ships the risk.  
2. TL assigns the owning team.  
3. If it blocks your merge, escalate same day — do not silently ship.

### Example E — `/fix` approval
You run `/fix SEC-APP-014`. The tool shows a plan and a failing test (red before green).

1. Wait for human approval in the session — this is intentional, not a bug.  
2. Review the proposed diff yourself — reject anything that removes auth checks “for simplicity.”  
3. After apply, re-run diff review.

### Example F — “It’s just a refactor”
You rename modules and move auth helpers. You skip review because “behavior unchanged.”

Later a High appears in production: one import path bypassed the middleware.  
**Lesson:** refactors still break authz. Run the diff review anyway.

### Example G — AI feature: chat that can call tools
You add an LLM that can call `export_user_data`. You run only a normal diff review.

TL asks for `/llm-audit`. They find the tool has no human approval and uses a broad
token. You add HITL (human clicks “Approve export for user X”) and least-privilege credentials.  
**Lesson:** AI changes need AI commands, not only generic diff review.

### Example H — Confidence “Needs verification”
A High says possible SQL injection but confidence is “Needs verification.”

1. Do not close it as noise without looking.  
2. Trace the query path with TL for 15 minutes.  
3. Either confirm + fix, or document why it is unreachable and ask AppSec/TL to downgrade properly.

---

## 7. Escalation

| Situation | Go to | What to say |
|---|---|---|
| Can’t tell if finding is real | Tech Lead | “Here’s file:line and Source→Sink — can you sanity-check?” |
| Fix breaks product / SLA / API contract | Tech Lead → EM | “Fix options A/B; product impact if we choose A” |
| Critical credential in repo or history | **AppSec + rotate now** (tell EM) | Finding ID + masked value only |
| INTEGRITY ALERT at session start | Platform + AppSec — **stop** | Do not disable hooks |
| Severity dispute | TL mediates; AppSec wins on Critical | Keep the thread written |
| Privacy / deletion / regulatory wording | TL → Privacy/Legal | Do not invent “we’re GDPR compliant” |
| Shared gateway/RAG bug | TL → AI Platform | “Looks like platform default, not just our service” |

---

## 8. Definition of done for your PR

- [ ] Diff review run on current branch vs agreed base  
- [ ] No open Critical on the change  
- [ ] High either fixed or explicitly deferred with TL acknowledgment  
- [ ] No secrets committed; any found secret rotated  
- [ ] PR description lists finding IDs touched  
- [ ] Hooks/guardrails untouched  
- [ ] If AI/tools/RAG touched: LLM/MCP review requested or completed per TL  

---

## 9. Mistakes to avoid

| Mistake | Better approach | Why it hurts |
|---|---|---|
| Disabling hooks “to unblock” | Fix the cause or escalate | Like disabling the smoke alarm because it beeps |
| Closing Critical by deleting a secret line only | Rotate + AppSec | History still has the key |
| Ignoring “Needs verification” Highs | Spike with TL | Maybes still burn down houses |
| Pasting secrets into tickets | IDs + masked values only | Spreads the leak |
| Treating Info/Low as blockers while Highs remain | Re-prioritize | Busywork over real risk |
| Skipping review because “it’s just a refactor” | Always diff-review | Auth breaks silently |
| Waiting for CI only | Run locally before asking for review | Faster feedback, fewer surprises |

---

## 10. Learning path and cheat sheet

1. This brief  
2. [`README.md`](README.md) §6 FAQ (shared answers for the whole company)  
3. [`../UNDERSTANDING.md`](../UNDERSTANDING.md)  
4. [`../../README.md`](../../README.md) Quick start  
5. [`../../COMMANDS.md`](../../COMMANDS.md)

```text
/run-agents
/security-review-diff base=origin/main
/secrets-scan
/llm-audit
/llm-audit
/fix SEC-AREA-NNN
```

CI may also annotate your PR. Treat annotations like review comments: fix or get an approved exception
per team policy — never invent a local bypass.

### One-week personal practice plan
| Day | Practice |
|---|---|
| 1 | Read this brief + FAQ §6; run `/run-agents` once to see the menu |
| 2 | Run diff review on a small open PR (even if already reviewed) |
| 3 | Open one finding and walk Source → Sink with a teammate |
| 4 | Ask TL what READY means on your team |
| 5 | If you touch AI code, run `/llm-audit` on a branch and skim the summary |

You are done with “IC onboarding” for this kit when you can run a diff review, explain one Critical/High
in your own words, and know who to call when a secret appears.

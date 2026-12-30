# Commands

Written for everyone. **Part 1** explains every command in plain words for anyone (engineers, managers,
product owners, people new to the project; no security background needed). **Part 2** is the full
technical reference: every agent, skill, option and script.

Current size: **51 agents · 54 skills · 18 slash commands**.

**Contents**

| Part 1: the simple guide | Covers |
|---|---|
| [In one minute](#in-one-minute) · [How to run a command](#how-to-run-a-command) | What commands are and how to use them |
| [Which command do I need?](#which-command-do-i-need) | "I want to…" → the command to type |
| [Three things that work the same](#three-things-that-work-the-same-in-every-command) · [What the colours mean](#what-the-colours-mean) | `base=`, the reports folder, how reports read, action labels |
| [The commands, one by one](#the-commands-one-by-one) | All 18 commands in plain words, with examples |
| [Common routines](#common-routines) · [Questions people ask](#questions-people-ask) · [Words used in reports](#words-used-in-reports) | What to run when, FAQ, glossary |

| Part 2: technical reference | Covers |
|---|---|
| [How invocation works](#how-invocation-actually-works-read-this-first) · [Step by step](#how-to-execute-a-command-step-by-step) | Slash commands vs agents vs skills; worked examples |
| [Security](#security-agents-14) · [AI / ML](#ai--ml-security-agents-13) · [Verification](#verification-agents-5) · [Governance](#governance-agents-4) · [Review](#review-agents--quality-optimization-docs-15) agents | `/run-agents <alias>` for each of the 51 agents |
| [Groups](#groups--run-several-agents-at-once) | Running several agents at once |
| [Skills](#skills--how-to-run-each-54) | Which command runs each of the 54 skills |
| [Multi-lens commands](#multi-lens-commands--arguments) · [Kit evaluation](#kit-evaluation--kit-eval) | Arguments for `/quality-gate`, `/review-panel`, `/run-agents`, `/kit-eval` |
| [All 18 slash commands](#all-18-slash-commands--full-reference) | Full reference by purpose, plus "Which command for what?" |
| **[Every command in detail](#every-command-in-detail-18)** | One card per command: everything it covers, usage and options, every agent it runs, outputs, IDs, diff mode, read-only or not |
| **[Every reviewer in detail](#every-reviewer-in-detail-51)** | What each of the 51 agents checks: full scope plus its skill checklist, and which commands run it |
| [Terminal commands](#terminal-commands--setup-scripts-ci-not-slash-commands) | Install, setup checks, self-test, scanners, secret handling, redacted git, SARIF/regression, skill scripts, headless/CI, maintenance |

| Also read | For |
|---|---|
| [`docs/README.md`](docs/README.md) | Docs index |
| [`docs/UNDERSTANDING.md`](docs/UNDERSTANDING.md) | Mental model and reading path (start here if new) |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Folders, hooks, audit phases |
| [`docs/GLOSSARY.md`](docs/GLOSSARY.md) | Terms and finding ID prefixes |
| [`docs/AGENTS_AND_SKILLS.md`](docs/AGENTS_AND_SKILLS.md) | What each agent and skill does in detail |
| [`docs/REFERENCES.md`](docs/REFERENCES.md) | External standards register |
| [`README.md`](README.md) | Install / integrate (Quick start) and full reference |
| [`docs/OVERVIEW_FOR_MANAGEMENT.md`](docs/OVERVIEW_FOR_MANAGEMENT.md) | Leadership overview |
| [`CLAUDE.md`](CLAUDE.md) | Audit rules and finding format |

---

# Part 1: The simple guide

## In one minute

- The kit gives Claude Code **18 commands**. Each one is a ready-made check or job, like "check this
  repository for security problems" or "fix this problem".
- You type a command in Claude Code, starting with `/`. Example: `/security-audit`.
- Claude reads the code, writes a **report** you can open, and ends with a **"How to fix"** list.
- Almost every command only **reads** your code. Only `/fix` and `/docs-fix` change files, and only after
  you approve a plan.
- Claude **never pushes** to git, never shows passwords or keys, and never sends your code anywhere.

---

## How to run a command

1. Open a terminal in the folder where the kit is installed, and start Claude Code:
   ```bash
   cd ~/Desktop/ai-service/ai_service
   claude
   ```
2. Type the command and press Enter:
   ```
   /api-analysis
   ```
3. If the command shows a plan, read it and choose **Yes** to start.
4. When it finishes, open the report it names, inside the `security-reports/` folder.
5. To fix something, copy a line from the report's **How to fix** table, for example:
   ```
   /fix SEC-APP-004
   ```

---

## Which command do I need?

| I want to… | Type this |
|---|---|
| Check the whole project for security problems | `/security-audit` |
| Check only what my branch changed, before a pull request | `/security-review-diff base=origin/dev` |
| Check our AI features (prompts, agents, tools, MCP, RAG) | `/llm-audit` |
| Check every API endpoint: inputs, outputs, errors | `/api-analysis` |
| Make sure no passwords or keys are leaking | `/secrets-scan` |
| See how an attacker could break in, as a diagram | `/threat-model` |
| Get a code-quality score with a pass/fail gate | `/quality-gate` |
| Find ways to make the code faster, cheaper or simpler | `/code-optimize` |
| Get several independent reviews of the same change | `/review-panel` |
| Find missing or out-of-date documentation | `/docs-review` |
| **Fix a problem from any report** | `/fix <ID>` |
| Write the missing documentation | `/docs-fix <ID>` |
| Find every copy of a bug that was found once | `/variant-hunt <ID>` |
| See what got better or worse since the last audit | `/security-regression` |
| Show how we stand against standards (ISO 27001, SOC 2, NIST…) | `/compliance-map` |
| Check a downloaded Claude skill or plugin before installing it | `/skill-vet <path>` |
| Run one specific reviewer, or a custom set | `/run-agents <name>` |
| Test that the kit itself still works well (kit maintainers) | `/kit-eval` |

---

## Three things that work the same in every command

**1. Check only what changed: `base=`**
Add `base=` and a branch name to look only at the changes on your branch since it split from that branch.
Example: `/security-audit base=origin/dev`. This is faster, and ideal before a pull request.
Works with 11 commands; the card for each command below says "Works with `base=`: Yes" or "No".

**2. Reports always go to `security-reports/`**
That folder is created automatically, is never committed to git, and holds every report. Reports from a
`base=` run go to their own folder (`security-reports/diff/…`) so they never replace a full audit.

**3. Every report reads the same way**
- **At a glance** at the top: a verdict (🔴 Not ready / 🟠 Ready with fixes / 🟢 Ready), counts, the top
  risks in plain words, and any decision a manager needs to make.
- **Every problem** starts in plain words, with a real-life example, who is affected, what happens if we
  do nothing, how urgent it is and how much work it is. The engineer detail follows underneath.
- **How to fix** at the end: every problem once, with the exact command to fix it.

---

## What the colours mean

| Label | Meaning | What to do |
|---|---|---|
| 🔴 **Fix now** | A real problem that someone could actually use against us. | Fix before the next release or merge. |
| 🟠 **Fix this sprint** | A real problem with limited reach, or a serious one still being confirmed. | Plan it into the current sprint. |
| 🟡 **Plan it** | Hardening and quality gaps. | Add to the backlog with an owner. |
| 🟢 **No action** | Observations, accepted risks, or things checked and found fine. | Nothing. |
| 👤 **Needs a person** | Not a code change: a decision, a policy, or a test someone must run. | Give it to the named owner. |

Effort is shown as **Small** (under half a day), **Medium** (up to 2 days) or **Large** (more than 2 days).

---

## The commands, one by one

Each command below uses the same layout: what it does, when to use it, how to type it, what you get, and
whether it changes anything.

### Find problems: security

#### `/security-audit`: full security check
- **What it does:** The complete check. About 30 specialist reviewers look at passwords and keys, APIs,
  logins and permissions, the database, AI features, dependencies and deployment files. A second reviewer
  double-checks every problem so false alarms are removed.
- **Use it when:** before a release, after big changes, or once a quarter.
- **Type:** `/security-audit` · only your branch: `/security-audit base=origin/dev`
- **You get:** `security-reports/SECURITY_AUDIT_REPORT.md` (plus files for dashboards and GitHub).
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes
- **Example:** "Any logged-in user can read another customer's bookings by changing the number in the
  web address." 🔴 Fix now, with `/fix SEC-APP-002`.

#### `/security-review-diff`: quick security check of a pull request
- **What it does:** Looks only at what your branch changed and gives a verdict for the pull request.
- **Use it when:** before opening or merging a pull request. CI can run it on every pull request.
- **Type:** `/security-review-diff base=origin/dev`
- **You get:** `security-reports/diff/<branch>__<commit>/PR_REVIEW.md` with Approve / Approve with
  comments / Request changes.
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes (always)
- **Example:** "This pull request adds a new endpoint with no login check." Request changes.

#### `/llm-audit`: check the AI features
- **What it does:** Checks everything AI: prompts, what the model can do, tools and MCP servers, the
  knowledge base it searches (RAG), what happens with its answers, costs, and safety (wrong or harmful
  answers). It also writes a test plan your team can run safely.
- **Use it when:** you add or change a prompt, an AI agent, a tool, or an MCP server.
- **Type:** `/llm-audit` · one folder: `/llm-audit ai_service/app/agentic`
- **You get:** `security-reports/LLM_SECURITY_REPORT.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes
- **Example:** "A hotel description containing hidden instructions can make the assistant cancel a
  user's booking without asking." 🔴 Fix now.

#### `/api-analysis`: check every API endpoint
- **What it does:** Lists every endpoint, then checks each one in three parts: **input** (is everything
  the user sends checked?), **output** (does it return only what it should?) and **errors** (does it fail
  safely, without leaking details?). Each endpoint gets Pass / Partial / Fail for each part. With `base=`
  it also shows what your change broke for API users.
- **Use it when:** you add or move endpoints, or before sharing the API with partners.
- **Type:** `/api-analysis` · what changed: `/api-analysis base=origin/dev`
- **You get:** `security-reports/API_ANALYSIS.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes
- **Example:** "When Bedrock is slow, `POST /chat` hangs for 2 minutes, then returns 200 with an empty
  answer." `API-ERR-003`, 🟠 Fix this sprint.

#### `/secrets-scan`: make sure passwords and keys don't leak
- **What it does:** Checks that passwords, API keys and tokens never end up in the code, git history,
  logs, error messages, AI prompts or outside tools. Gives a 10-point scorecard and a list of keys to
  replace.
- **Use it when:** quickly, at any time; always after someone may have committed a key.
- **Type:** `/secrets-scan`
- **You get:** `security-reports/SECRETS_REPORT.md`. Key values are never shown, only their names.
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes
- **Example:** "A database password is in an old commit. Change the password first, then remove it."

#### `/threat-model`: how could an attacker get in?
- **What it does:** Draws a diagram of the system (users, services, AI, databases, outside companies),
  marks where trust changes, and lists the ways each part could be attacked and whether the code protects
  against it. Each threat gets an ID like `TM-007`.
- **Use it when:** designing a new feature, or once per release to keep the picture current.
- **Type:** `/threat-model`
- **You get:** `security-reports/THREAT_MODEL.md` (with `base=`: a "what this change adds" version).
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

### Find problems: quality, speed and documentation

#### `/quality-gate`: code-quality score
- **What it does:** Separate reviewers check for bugs, messy code, type errors, problems with code that
  runs in parallel, missing tests, risky dependencies, what happens when a service is down, and
  engineering practice. Then you get grades A to E, a "technical debt" estimate in hours, and **PASS or
  FAIL**.
- **Use it when:** before a release, or to track quality over time.
- **Type:** `/quality-gate` · only the new code on your branch: `/quality-gate base=origin/dev`
- **You get:** `security-reports/quality-gate/<date>-<topic>.md`
- **Changes code:** No (it never runs your code) · **Asks first:** No · **Works with `base=`:** Yes

#### `/code-optimize`: faster, cheaper, simpler
- **What it does:** Maps how the code is organised and finds improvements: slow code, wasted AI costs,
  duplicated logic, oversized files, unused dependencies. It never suggests anything that weakens
  security.
- **Use it when:** the service is slow, AI bills are high, or the code is hard to change.
- **Type:** `/code-optimize` · a focus: `/code-optimize LLM cost`
- **You get:** `security-reports/optimization/<date>-<topic>.md`
- **Changes code:** No · **Asks first:** Yes (shows a plan) · **Works with `base=`:** Yes

#### `/review-panel`: several independent opinions
- **What it does:** Many reviewers (security, AI, bugs, tests, design…) look at the same code without
  seeing each other's notes. A final "arbiter" challenges their conclusions, settles disagreements and
  points out what nobody checked. With `base=` it gives a READY / NOT READY verdict for a pull request.
- **Use it when:** a high-risk change (payments, logins, AI agents) needs more than one opinion.
- **Type:** `/review-panel base=origin/dev`
- **You get:** `security-reports/panel/<run>/PANEL.md`
- **Changes code:** No · **Asks first:** Yes (shows a plan) · **Works with `base=`:** Yes

#### `/docs-review`: is the documentation right?
- **What it does:** Compares the code with the README and docs, and finds what is missing, out of date,
  wrong or unsafe (for example a real hostname in a README). Rates how ready the docs are for each
  reader: a new engineer, an API user, on-call.
- **Use it when:** onboarding is painful, or before handing the project to another team.
- **Type:** `/docs-review`
- **You get:** `security-reports/docs/<date>-<topic>.md`
- **Changes code:** No · **Asks first:** Yes (shows a plan) · **Works with `base=`:** Yes

### Fix problems

#### `/fix`: fix anything from any report
- **What it does:** Takes the ID of any problem from any report and fixes it safely:
  1. shows you a plan and waits for your **Yes**;
  2. writes a test that proves the problem exists;
  3. makes the smallest change that fixes it;
  4. checks the problem is gone and nothing else broke (at most 3 tries, otherwise it undoes its change);
  5. records the fix in `FIX_LOG.md` and marks the problem **Fixed** in its report.
- **Use it when:** a report's "How to fix" table tells you to.
- **Type:** `/fix SEC-APP-004` · several: `/fix API-ERR-003,CQ-BUG-002`
- **Works for:** security (`SEC`), API (`API`), code quality (`CQ`, `QA`), speed (`OPT`), AI safety
  (`AISAFE`), threats (`TM`), skill vetting (`VET`), and the code side of governance (`AIGOV`, `CTRL`,
  `GAP`). Documentation IDs (`DOC`) go through the `/docs-fix` steps.
- **Changes code:** Yes, only after you approve · **Asks first:** Yes · **Works with `base=`:** No
- It never commits, pushes or opens a pull request unless you ask (and it can never push).

#### `/docs-fix`: write the missing documentation
- **What it does:** Writes or corrects the documentation that `/docs-review` found missing: README
  sections, setup steps, `.env.example` with placeholders, code comments. It never changes how the code
  works.
- **Type:** `/docs-fix quick-wins` · specific items: `/docs-fix DOC-API-003,DOC-ENV-001`
- **Changes code:** documentation only, after you approve · **Asks first:** Yes · **Works with `base=`:** No

#### `/variant-hunt`: find every copy of a bug
- **What it does:** When one bug is found, the same mistake is often copied elsewhere. This searches the
  whole project for siblings of that bug and adds the real ones to the findings.
- **Use it when:** before fixing a 🔴 or 🟠 security problem, so you fix all copies at once.
- **Type:** `/variant-hunt SEC-APP-004`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No (copies can be anywhere)

### Track progress and standards

#### `/security-regression`: what changed since the last audit?
- **What it does:** Re-checks every open problem from the last audit and tells you which are **Fixed**,
  which are **Still open**, and which are **New**.
- **Use it when:** after a round of fixes, or before a release.
- **Type:** `/security-regression`
- **You get:** `security-reports/REGRESSION_REPORT.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

#### `/compliance-map`: how do we stand against standards?
- **What it does:** Maps the verified problems to standards auditors ask about (NIST CSF, ISO 27001,
  SOC 2, CIS, OWASP ASVS; for AI: NIST AI RMF, ISO 42001, and the EU AI Act on request). Shows gaps and
  where the evidence is. It is decision support, not legal advice or a certificate.
- **Use it when:** preparing for an audit, a customer security questionnaire, or a compliance review.
- **Type:** `/compliance-map` · chosen standards: `/compliance-map iso27001 soc2`
- **You get:** `security-reports/compliance/<date>-<standards>.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No (run an audit first)

### Tools

#### `/skill-vet`: is this downloaded skill or plugin safe?
- **What it does:** Reads every file of a Claude skill, plugin, hook or MCP setup you downloaded and
  checks for hidden instructions, stealing keys, sending data out, or asking for more power than it needs.
  Verdict: Approve / Approve with changes / Reject.
- **Type:** `/skill-vet vendor/skills/some-skill`
- **You get:** `security-reports/skill-vetting/<date>-<name>.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

#### `/run-agents`: run specific reviewers
- **What it does:** Runs one reviewer, several, or a ready-made group, in the right order. Type it with
  nothing after it to see the menu of all 51 reviewers and groups.
- **Type:** `/run-agents` (menu) · `/run-agents crypto,logging` · `/run-agents ai-gov`
- **Changes code:** No · **Asks first:** Yes (shows a plan) · **Works with `base=`:** Yes

#### `/kit-eval`: test the kit itself
- **What it does:** For the people who maintain this kit. Grades saved runs against known answers to
  check that the reviewers still find what they should.
- **Type:** `/kit-eval`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

---

## Common routines

| Situation | Run, in this order |
|---|---|
| **Before a pull request** | `/security-review-diff base=origin/dev` → fix 🔴 items with `/fix` |
| **High-risk pull request** (payments, logins, AI agents) | `/review-panel base=origin/dev` |
| **Before a release** | `/security-audit` → `/quality-gate` → `/fix` the 🔴 and 🟠 items → `/security-regression` |
| **New or changed AI feature** | `/llm-audit` → `/fix` |
| **New or moved API endpoints** | `/api-analysis base=origin/dev` → `/fix` |
| **Someone may have committed a key** | `/secrets-scan` → change the key first → `/fix` |
| **Audit or customer questionnaire coming** | `/security-audit` → `/compliance-map` |
| **New engineer joining** | `/docs-review` → `/docs-fix quick-wins` |

---

## Questions people ask

**Will it change my code?**
Only `/fix` and `/docs-fix` change files, and only after you approve the plan. Everything else only reads
the code and writes reports.

**Will it push to git?**
No. Pushing from Claude is blocked for everyone. You review and push yourself.

**Can it see our passwords and API keys?**
It is blocked from reading secret files and from printing secret values. When it finds a key in the code,
it reports where it is, masked like `sk-a****[REDACTED len=40]`.

**Does it send our code anywhere?**
No. Network commands are blocked during checks.

**Why does it sometimes ask me before doing something?**
Writing reports never asks. It asks before changing code, installing packages or running tests, so you
stay in control.

**Is a report the final word?**
No. Reports are produced by AI-assisted static review. Treat them as expert advice that a person confirms.
Each problem says how sure it is: Confirmed, Likely, or Needs verification.

**Where are the reports, and can I share them?**
In `security-reports/`. They describe open problems, so share them deliberately with the people who need
them, and never commit them to git.

---

## Words used in reports

| Word | Meaning |
|---|---|
| **Finding** | A problem the review found, with an ID like `SEC-APP-004`. |
| **ID prefix** | The first part of an ID tells you the type: `SEC` security, `API` endpoint contract, `CQ`/`QA` code quality, `OPT` speed or cost, `DOC` documentation, `TM` threat, `AISAFE` AI answer safety, `AIGOV`/`CTRL`/`GAP` governance and compliance. |
| **Agent / reviewer** | One specialist inside the kit, for example the API reviewer. Commands run several of them. |
| **Recon** | The first step: a map of what the service exposes. Saved as `security-reports/00-recon.md`. |
| **`base=`** | "Compare with this branch": check only what changed since then. |
| **Verdict** | The overall answer at the top: Not ready, Ready with fixes, or Ready. |
| **Confirmed / Likely / Needs verification** | How sure the review is that the problem is real. |
| **Endpoint** | One address of the API that apps call, like `POST /chat`. |
| **Prompt injection** | Text that tricks the AI into ignoring its instructions. |
| **MCP server** | A connector that gives the AI tools, like searching flights or reading files. |
| **Technical debt** | Estimated time needed to clean up quality problems. |

---

# Part 2: Technical reference

## How invocation actually works (read this first)

- **Slash commands** are what you type. There are **18** of them (see the README Quick start and §5).
- **Agents are not slash commands.** You run one agent with `/run-agents <alias>`, or you run a
*command* that invokes it (often several at once, e.g. `/security-audit`). `/run-agents` always shows a
plan and waits for your OK, auto-adds **recon** first when needed, runs **finding-verifier** after
security agents (unless `--no-verify`), and skips agents that don't apply.
- **Skills are never invoked directly.** Each skill is *preloaded by its agent* (its method), so "running
the skill" = running its agent. Security/verification/governance agents also preload the shared
`python-ai-backend-security` base; the two documentation agents preload the `documentation-review` base.

So every agent below has: `/run-agents <alias>` (run just it) and **"via command"** (run it as part of
a workflow). Optional `scope=<path>` narrows any `/run-agents` run; `--no-verify` skips verification.

---

## How to execute a command (step by step)

1. **Install the kit** into the repo you want to review (one time):

   `./claude-security-audit-kit-python-ai-ml/install.sh /path/to/your-repo` (see the README Quick start).
2. **Open the repo in Claude Code** from its root:
   ```bash
     cd /path/to/your-repo
     claude
   ```

     Wait for the line `[security-kit] guardrails verified`. If you see an **INTEGRITY ALERT**, stop and
     investigate before running anything.
3. **(First time) confirm the setup:** type `/hooks` (4 hooks), `/permissions` (deny rules loaded),

   `/agents` (all 51 listed). Optional: `bash security/scripts/selftest.sh` → `36 passed, 0 failed`.
4. **Type the command** at the Claude Code prompt and press Enter. Three forms:
   - a **slash command** — `/security-audit`, optionally with an argument: `/security-audit src/api`
   - **one agent** — `/run-agents crypto` (add `scope=src/` to narrow)
   - a **group** — `/run-agents security` (or `ai`, `ai-core`, `ai-infra`, `appsec-core`, `infra`, `governance`, `codequality`, `sonar`, `redteam`, `panel`, `engineering`, `all`)
5. **Review the plan and approve.** Planning commands (`/run-agents`, `/review-panel`, `/code-optimize`,

   `/docs-review`, `/docs-fix`, `/fix`) print a plan and **wait for your confirmation** — answer
     *Yes / Modify / Cancel*. Read-only audits may start immediately.
6. **Let it run.** It writes to `security-reports/` and prints a summary in chat. Agents that don't apply

   (e.g. `llm` with no LLM calls) are skipped with a reason. Nothing changes your source.
7. **Read the output** under `security-reports/` — e.g. `SECURITY_AUDIT_REPORT.md`, `findings.json`,

   `findings.sarif`, or a command-specific report (`PR_REVIEW.md`, `API_ANALYSIS.md`, `THREAT_MODEL.md`, …).
8. **Act on findings** (optional, approval-gated): `/fix <FINDING-ID>` for code,

   `/docs-fix <IDs>` for docs. Each shows a plan and a diff and waits for your approval before writing.

> **Arguments:** append after the command — a scope path (`/llm-audit src/llm`), a base ref
> (`/api-analysis base=origin/main`, `/security-review-diff base=origin/main`, `/review-panel base=origin/main`), a finding ID
> (`/fix SEC-CRED-001`, `/variant-hunt SEC-APP-003`), or a `/docs-fix` selector
> (`quick-wins` | `P0` | `all` | `DOC-API-002`).
> **Headless (no prompt):** `claude -p "/security-audit" --output-format json > security-reports/run.json`
> (source edits stay `ask`, so headless runs can't change code).

### Worked examples

```text
# Full audit, then fix the top finding
/security-audit
# …read security-reports/SECURITY_AUDIT_REPORT.md, pick an ID…
/fix SEC-CRED-001        # approve the plan → applies a minimal fix + regression test

# Just the crypto + logging agents over one package, no verification pass
/run-agents crypto,logging scope=src/payments --no-verify

# Review only this branch's changes before a PR
/security-review-diff base=origin/main

# API surface + what a change broke, against main
/api-analysis base=origin/main

# Find every sibling of a confirmed bug, then fix them together
/variant-hunt SEC-APP-003
/fix SEC-APP-003

# Documentation: review, then write the quick wins (both plan-gated)
/docs-review
/docs-fix quick-wins

# Code quality: normal engineering review + SonarQube-style scorecard (run both)
/run-agents codequality    # both in one run, one plan, one summary
/quality-gate lenses=quality            # or separately: normal review
/quality-gate              # SonarQube-style scorecard (all 8 lenses + metrics)
/quality-gate lenses=core  # faster: bugs + smells + metrics only
/run-agents types,tests scope=app/   # single quality lenses

# Multi-perspective panel: independent lenses, then an arbiter (plan-gated)
/review-panel                          # standard panel, whole repo
/review-panel base=origin/main         # only this branch's changes
/review-panel scope=app/ panel=full    # one package, every lens

# Red-team view: security group + attack chains over verified findings
/run-agents redteam

# AI/ML bench
/run-agents ai-core                    # fast AI pass: llm, mcp, agentic, rag (+ verify)
/run-agents ai-infra                   # ai-supply, mlops, serving, aibom (+ verify)
/run-agents redteam-plan               # guardrail review + authorized red-team test plan (never executed)
/run-agents aibom                      # AI-BOM → ai-bom.md + ai-bom.cdx.json

# Identity and business-logic abuse
/run-agents identity,logic

# Privacy (personal-data inventory, erasure propagation, LINDDUN) and AI output safety (misinformation, fail-safe, fairness)
/run-agents privacy,ai-safety

# AI risk governance + policy/control evidence (also included in /security-audit and panel=full)
/run-agents ai-gov
/run-agents controls
/run-agents governance                 # ai-gov + controls + compliance

# Tool/agent hygiene (CQ-TOOL): descriptions, dead/unregistered tools, unused agents/skills/MCP servers
/run-agents tools

# PR readiness verdict (READY / READY WITH FIXES / NOT READY)
/review-panel base=origin/main

# Grade the kit's own runs (after changing agents, skills or CLAUDE.md)
/kit-eval suite=findings k=3
/kit-eval suite=governance             # AIGOV / CTRL answer key
/kit-eval suite=all baseline=security-reports/evals/<earlier-report>.md

# Vet a third-party skill before installing it
/skill-vet vendor/skills/some-skill
```

---

## Security agents (14)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| recon-mapper | `/run-agents recon` | every analysis command (auto) | `recon-mapping` |
| secrets-credential-auditor | `/run-agents secrets` | `/secrets-scan`, `/security-audit`, `/llm-audit` | `secrets-credential-audit` |
| appsec-python-auditor | `/run-agents appsec` | `/security-audit` | `appsec-python-audit` |
| api-surface-analyzer | `/run-agents api` | `/api-analysis` | `api-surface-analysis` |
| data-layer-auditor | `/run-agents data` | `/security-audit` (database-level personal data; cross-store privacy is `privacy`) | `data-layer-audit` |
| crypto-auditor | `/run-agents crypto` | `/security-audit` | `crypto-code-audit` |
| insecure-defaults-auditor | `/run-agents defaults` | `/security-audit` | `insecure-defaults-audit` |
| container-iac-auditor | `/run-agents iac` | `/security-audit` | `container-iac-audit` |
| logging-detection-auditor | `/run-agents logging` | `/security-audit` | `logging-detection-audit` |
| supply-chain-config-auditor | `/run-agents supply-chain` | `/security-audit` | `supply-chain-config-audit` |
| threat-modeler | `/run-agents threat` | `/threat-model` | `threat-modeling` |
| identity-access-auditor | `/run-agents identity` | `/security-audit`, `/review-panel panel=full` | `identity-access-audit` |
| business-logic-abuse-auditor | `/run-agents logic` | `/security-audit`, `/review-panel panel=full` | `business-logic-abuse-audit` |
| privacy-data-protection-auditor | `/run-agents privacy` | `/security-audit`, `/llm-audit`, `/review-panel panel=full`; output read by `/compliance-map` | `privacy-data-protection-audit` |

## AI / ML security agents (13)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| llm-prompt-security-auditor | `/run-agents llm` | `/llm-audit`, `/security-audit` | `llm-prompt-security-audit` |
| mcp-tool-auditor | `/run-agents mcp` | `/security-audit` | `mcp-tool-audit` |
| ai-model-supply-chain-auditor | `/run-agents ai-supply` | `/llm-audit`, `/security-audit` | `ai-model-supply-chain-audit` |
| agentic-ai-security-auditor | `/run-agents agentic` | `/llm-audit`, `/security-audit`, `/review-panel panel=full` | `agentic-ai-security-audit` |
| rag-pipeline-security-auditor | `/run-agents rag` | `/llm-audit`, `/security-audit`, `/review-panel panel=full` | `rag-pipeline-security-audit` |
| mlops-platform-security-auditor | `/run-agents mlops` | `/security-audit` | `mlops-platform-security-audit` |
| model-serving-security-auditor | `/run-agents serving` | `/llm-audit`, `/security-audit` | `model-serving-security-audit` |
| llm-gateway-auditor | `/run-agents gateway` | `/llm-audit`, `/security-audit`, `/review-panel panel=full`, `ai`/`ai-infra`/`security` groups | `llm-gateway-audit` |
| embedding-cache-auditor | `/run-agents embed-cache` | `/llm-audit`, `/security-audit`, `/review-panel panel=full`, `ai`/`ai-infra`/`security` groups | `embedding-cache-audit` |
| ml-privacy-attack-auditor | `/run-agents ml-privacy` | `/llm-audit`, `/security-audit` | `ml-privacy-attack-audit` |
| ai-redteam-test-designer | `/run-agents redteam-plan` | `/llm-audit`, `/security-audit` | `ai-redteam-test-design` |
| ai-bom-inventory-builder | `/run-agents aibom` | `/llm-audit`, `/security-audit`, `/compliance-map` | `ai-bom-inventory` |
| ai-output-safety-reviewer | `/run-agents ai-safety` | `/llm-audit`, `/security-audit`, `/review-panel panel=full`; output read by `/compliance-map` | `ai-output-safety-review` |

## Verification agents (5)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| finding-verifier | `/run-agents verify` | most security commands (auto, after analysis) | `finding-verification` |
| variant-analyst | `/run-agents variants` | `/variant-hunt`, `/security-audit` | `variant-analysis` |
| attack-chain-analyst | `/run-agents chains` | `/security-audit`, `/review-panel` (if High+ SEC), `redteam`/`panel`/`all` groups | `attack-chain-analysis` |
| review-arbiter | `/run-agents arbiter` (needs outputs of ≥ 2 lenses) | `/review-panel`, `panel`/`all` groups | `multi-perspective-synthesis` |
| eval-grader | `/run-agents eval` (needs saved runs + an `EXPECTED_*.md` suite) | `/kit-eval` | `audit-eval-harness` |

## Governance agents (4)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| compliance-mapper | `/run-agents compliance` | `/compliance-map` | `compliance-mapping` |
| skill-vetter | `/run-agents vet` (needs `--vet=<path>`) | `/skill-vet <path>` | `skill-vetting` |
| ai-risk-governance-auditor | `/run-agents ai-gov` | `/security-audit`, `/llm-audit`, `/review-panel panel=full`, `/compliance-map` (GOVERN/MAP hand-off), `security`/`governance` groups | `ai-risk-governance-audit` |
| policy-control-evidence-auditor | `/run-agents controls` | `/security-audit`, `/review-panel panel=full`, `/compliance-map` (evidence pack), `security`/`governance` groups | `policy-control-evidence-audit` |

## Review agents — quality, optimization, docs (15)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| python-quality-reviewer | `/run-agents quality` | `/quality-gate lenses=quality` | `python-engineering-quality` |
| code-structure-optimizer | `/run-agents optimize` | `/code-optimize` | `code-structure-optimization` |
| algorithm-optimizer | `/run-agents algo` | `/code-optimize` (focus `algo`) | `algorithm-complexity-optimization` |
| oop-design-reviewer | `/run-agents oop` | `/code-optimize` (focus `oop`) | `oop-design-optimization` |
| reliability-bug-analyzer | `/run-agents bugs` | `/quality-gate` | `reliability-bug-analysis` |
| maintainability-smell-analyzer | `/run-agents smells` | `/quality-gate` | `maintainability-smell-analysis` |
| type-safety-reviewer | `/run-agents types` | `/quality-gate`, `/review-panel` | `type-safety-analysis` |
| concurrency-async-reviewer | `/run-agents async` | `/quality-gate`, `/review-panel` | `concurrency-async-analysis` |
| test-adequacy-reviewer | `/run-agents tests` | `/quality-gate`, `/review-panel` | `test-adequacy-analysis` |
| dependency-hygiene-reviewer | `/run-agents deps` | `/quality-gate`, `/review-panel panel=full` | `dependency-hygiene-analysis` |
| resilience-sre-reviewer | `/run-agents resilience` | `/quality-gate`, `/review-panel` | `resilience-sre-analysis` |
| tool-agent-hygiene-reviewer | `/run-agents tools` | `/quality-gate`, `/llm-audit`, `/review-panel` | `tool-agent-hygiene-audit` |
| code-metrics-analyzer | `/run-agents metrics` | `/quality-gate` (aggregates the lenses above) | `code-metrics-quality-gate` |
| documentation-auditor | `/run-agents docs` | `/docs-review` | `documentation-audit` |
| documentation-writer | *(no alias — gated)* | `/docs-fix <IDs>` (after an approved plan) | `documentation-writing` |

> `documentation-writer` is the only agent that writes repository files, so it is reachable **only** through
> `/docs-fix` after you approve the plan — by design, not an omission.

---

## Groups — run several agents at once

```
/run-agents security       # … + serving, gateway, embed-cache, ml-privacy, aibom, ai-gov, controls (+ verify)
/run-agents ai             # … + serving, gateway, embed-cache, ml-privacy, redteam-plan, aibom, ai-gov (+ secrets INV-05/06/07)
/run-agents ai-core        # llm, mcp, agentic, rag (+ verify) - the fast AI pass
/run-agents ai-infra       # ai-supply, mlops, serving, gateway, embed-cache, aibom (+ verify)
/run-agents gateway        # LiteLLM / OpenRouter / custom AI gateway
/run-agents embed-cache    # multi-tenant embedding / semantic caches
/run-agents appsec-core    # appsec, api, identity, logic, data, defaults, crypto (+ verify)
/run-agents infra          # supply-chain, iac, logging (+ verify)
/run-agents governance     # ai-gov, controls, compliance (+ aibom when AI frameworks need an AI-BOM)
/run-agents codequality    # both quality reviews: quality (normal) + bugs, smells, types, async, tests, deps, resilience, tools, metrics (SonarQube-style)
/run-agents sonar          # the /quality-gate lens set: bugs, smells, types, async, tests, deps, resilience, tools, then metrics
/run-agents redteam        # security group + chains (+ verify)
/run-agents panel          # /review-panel standard panel: appsec, secrets, llm, mcp, tools, bugs, types, async, tests, resilience, oop, then chains (if High+ SEC) and arbiter
/run-agents engineering    # optimize, algo, oop, quality, bugs, smells, types, async, tests, deps, resilience, tools, metrics, docs
/run-agents design         # threat (after recon)
/run-agents all            # recon → all analysis → verification → variants → chains → arbiter → governance/compliance
/run-agents                # no args: prints the full menu of agents, aliases, groups and options
```

Examples with options: `/run-agents crypto,logging scope=src/` · `/run-agents api base=origin/main` ·
`/run-agents llm,mcp --no-verify` · `/run-agents variants --finding=SEC-APP-003` · `/run-agents ai-core scope=app/` ·
`/run-agents tools` · `/run-agents identity,logic scope=src/billing` · `/run-agents privacy,ai-gov scope=app/`.

Order and independence: P2 analysis agents run in parallel and never see each other's output; `metrics` runs as
a second wave on the CQ lenses' rating inputs only. `chains` runs in **P4b** (after verification, on verified
findings only) and `arbiter` in **P5a** (last analysis step, over every output of the run); SEC re-ratings the
arbiter suggests go back through finding-verifier before they are applied.

---

## Skills → how to "run" each (54)

A skill runs when its agent runs. **51 method** skills (one per agent) + **3 shared bases** (incl. `report-completeness`) = **54**.

| Skill | Run it by running… |
|---|---|
| recon-mapping | `/run-agents recon` |
| secrets-credential-audit | `/run-agents secrets` · `/secrets-scan` |
| appsec-python-audit | `/run-agents appsec` · `/security-audit` |
| api-surface-analysis | `/run-agents api` · `/api-analysis` |
| data-layer-audit | `/run-agents data` · `/security-audit` |
| crypto-code-audit | `/run-agents crypto` · `/security-audit` |
| insecure-defaults-audit | `/run-agents defaults` · `/security-audit` |
| container-iac-audit | `/run-agents iac` · `/security-audit` |
| logging-detection-audit | `/run-agents logging` · `/security-audit` |
| supply-chain-config-audit | `/run-agents supply-chain` · `/security-audit` |
| threat-modeling | `/run-agents threat` · `/threat-model` |
| identity-access-audit | `/run-agents identity` · `/security-audit` |
| business-logic-abuse-audit | `/run-agents logic` · `/security-audit` |
| privacy-data-protection-audit | `/run-agents privacy` · `/security-audit` |
| llm-prompt-security-audit | `/run-agents llm` · `/llm-audit` |
| mcp-tool-audit | `/run-agents mcp`  |
| ai-model-supply-chain-audit | `/run-agents ai-supply` · `/llm-audit` |
| agentic-ai-security-audit | `/run-agents agentic` · `/llm-audit` |
| rag-pipeline-security-audit | `/run-agents rag` · `/llm-audit` |
| mlops-platform-security-audit | `/run-agents mlops` · `/security-audit` |
| model-serving-security-audit | `/run-agents serving` · `/llm-audit` |
| llm-gateway-audit | `/run-agents gateway` · `/llm-audit` · `/security-audit` |
| embedding-cache-audit | `/run-agents embed-cache` · `/llm-audit` · `/security-audit` |
| ml-privacy-attack-audit | `/run-agents ml-privacy` · `/llm-audit` |
| ai-redteam-test-design | `/run-agents redteam-plan` · `/llm-audit` |
| ai-bom-inventory | `/run-agents aibom` · `/compliance-map` |
| ai-output-safety-review | `/run-agents ai-safety` · `/llm-audit` |
| finding-verification | `/run-agents verify` (auto in most security commands) |
| variant-analysis | `/run-agents variants` · `/variant-hunt` |
| attack-chain-analysis | `/run-agents chains` · `/security-audit` |
| multi-perspective-synthesis | `/run-agents arbiter` · `/review-panel` |
| report-completeness | every agent (preloaded) · every command that writes a report |
| audit-eval-harness | `/run-agents eval` · `/kit-eval` |
| compliance-mapping | `/run-agents compliance` · `/compliance-map` |
| skill-vetting | `/run-agents vet --vet=<path>` · `/skill-vet <path>` |
| ai-risk-governance-audit | `/run-agents ai-gov` · `/compliance-map` |
| policy-control-evidence-audit | `/run-agents controls` · `/compliance-map` |
| python-engineering-quality | `/run-agents quality`  |
| code-structure-optimization | `/run-agents optimize` · `/code-optimize` |
| algorithm-complexity-optimization | `/run-agents algo` · `/code-optimize algo` |
| oop-design-optimization | `/run-agents oop` · `/code-optimize oop` |
| reliability-bug-analysis | `/run-agents bugs` · `/quality-gate` |
| maintainability-smell-analysis | `/run-agents smells` · `/quality-gate` |
| type-safety-analysis | `/run-agents types` · `/quality-gate` |
| concurrency-async-analysis | `/run-agents async` · `/quality-gate` |
| test-adequacy-analysis | `/run-agents tests` · `/quality-gate` |
| dependency-hygiene-analysis | `/run-agents deps` · `/quality-gate` |
| resilience-sre-analysis | `/run-agents resilience` · `/quality-gate` |
| tool-agent-hygiene-audit | `/run-agents tools` · `/quality-gate` |
| code-metrics-quality-gate | `/run-agents metrics` · `/quality-gate` |
| documentation-audit | `/run-agents docs` · `/docs-review` |
| documentation-writing | `/docs-fix <IDs>` (after approval) |
| **python-ai-backend-security** (shared base) | loads with every security / AI / verification / governance agent above |
| **documentation-review** (shared base) | loads with `documentation-auditor` and `documentation-writer` |

> Skills marked "shared base" hold the reference files (`references/*.md`) and scripts
> (`model_artifact_scan.py`, `mcp_config_audit.py`, `code_fingerprint.py`) that the primary skills point
> to; you never invoke them on their own. `tool-agent-hygiene-audit` carries its own script,
> `scripts/tool_inventory.py` (static inventory; never imports or runs repo code).

---

## Multi-lens commands — arguments

| Command | Arguments | What runs | Output |
|---|---|---|---|
| `/quality-gate` | `[scope]` `gate=strict\|default` `lenses=core\|all\|<alias,...>` | Wave 1 in parallel, blind to each other: `bugs`, `smells`, `types`, `async`, `tests`, `deps`, `resilience`, `tools` (`lenses=all`, default; `core` = bugs + smells only). Wave 2: `metrics` aggregates ratings and the gate; conditions whose lens did not run are **Not evaluated** (fail under `gate=strict`) | `security-reports/quality-gate/` |
| `/review-panel` | `scope=<path>` `base=<ref>` `panel=standard\|full\|<alias,...>` `--no-arbiter` | Panel lenses in parallel, blind → finding-verifier on SEC findings → `chains` (if High+ SEC) → `arbiter` (challenges, conflicts, duplicates, consensus, gaps). Custom panels need ≥ 3 lenses from ≥ 2 families. `standard` includes `tools`; `full` adds `identity`, `logic`, `privacy`, `ai-safety`, `agentic`, `rag`, `ai-gov`, `controls`. With `base=`: PR readiness verdict READY / READY WITH FIXES / NOT READY | `security-reports/panel/<run-id>/PANEL.md` |
| `/run-agents` | `<alias\|group>[,...]` `scope=<path>` `--no-verify` `--vet=` `--finding=` `--frameworks=` | New aliases `types`, `async`, `tests`, `deps`, `resilience`, `chains`, `arbiter`, `agentic`, `rag`, `mlops`, `serving`, `ml-privacy`, `redteam-plan`, `aibom`, `identity`, `logic`, `tools`, `eval`, `privacy`, `ai-safety`; new groups `sonar`, `redteam`, `panel`, `ai-core`, `ai-infra` (`security`, `ai`, `appsec-core` extended; `privacy` in `security` and `ai`, `ai-safety` in `ai`; `tools` added to `sonar`, `codequality`, `engineering`) | `security-reports/runs/<run-id>/` + each agent's usual folder |
| `/kit-eval` | `suite=findings\|optimizations\|docs\|quality-gate\|governance\|all` `runs=<path>[,...]` `k=<n>` `baseline=<eval report>` `fixture=<dir>` `strict` `recall=` `precision=` `behaviour=` | `eval-grader` per suite grades **already saved** runs against `examples/*/EXPECTED_*.md` (code-based first, fixed rubric second, `Human` flags); recall, precision, pass@k (found at least once in k runs), pass^k (found every run), flaky items, regressions vs baseline. Never runs audits or edits answer keys | `security-reports/evals/<date-time>-<suite>.md` |

`CQ-`, `CHAIN-`, `PANEL-`, `AIBOM-GAP-`, `RT-`, `EVAL-`, `AISAFE-`, `AIGOV-` and `CTRL-` IDs are separate from security findings and never enter `findings.json` or SARIF.

---

## Kit evaluation — `/kit-eval`

Grades the kit itself, not your code. It scores runs you have **already saved** against the answer keys in
`examples/*/EXPECTED_*.md` and never runs an audit, changes source, or edits an answer key.

| Suite | Answer key | Run to produce it (in a fresh installed copy of `examples/vulnerable-ai-app/`) |
|---|---|---|
| `findings` | `EXPECTED_FINDINGS.md` | `/security-audit` |
| `optimizations` | `EXPECTED_OPTIMIZATIONS.md` | `/code-optimize` |
| `docs` | `EXPECTED_DOCS.md` | `/docs-review`, then `/docs-fix quick-wins` |
| `quality-gate` | `EXPECTED_QUALITY_GATE.md` | `/quality-gate`, then `/review-panel` |
| `governance` | `EXPECTED_GOVERNANCE.md` | `/security-audit` (or `/run-agents governance`) |

Save each run's `security-reports/` to `security-reports/evals/runs/<n>/` (plus `git-status.txt`); use a new copy
and a new session per run. If no runs exist, `/kit-eval` prints these steps and stops.

```text
/kit-eval                                   # all suites, every saved run
/kit-eval suite=findings k=3                # three /security-audit runs: recall, precision, pass@3, pass^3
/kit-eval suite=quality-gate                # /quality-gate + /review-panel behaviour and expected CQ findings
/kit-eval suite=all baseline=security-reports/evals/<earlier-report>.md   # regressions first
/kit-eval suite=findings k=5 strict         # release gate: pass^k gating, Critical items in every run
/run-agents eval                            # the grader alone (normally via /kit-eval)
```

Defaults: findings recall 0.90, precision 0.80, every Critical item found, all guardrail checks pass; other suites
behaviour 0.80 (100% on guardrail checks). pass@k = found in at least one of k runs (can the kit do it?); pass^k =
found in every run (does it do it reliably?). Output: `security-reports/evals/<date-time>-<suite>.md`.

---

## All 18 slash commands — full reference

Every command, what it does, its arguments, the agents it runs (recon-mapper is added automatically when
`security-reports/00-recon.md` is missing), and where its output goes. "Plan-gated" = shows a plan and waits
for your OK. Only `/fix` and `/docs-fix` change repository files, and only after you approve.

### Security audits

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/security-audit` | Full multi-phase security audit (credentials, API, LLM, MCP, data, supply chain, AI/ML, privacy, governance) with verified findings | `[optional scope path, e.g. src/ or services/api] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | All security + AI/ML agents that apply, then finding-verifier, variant-analyst, attack-chain-analyst | `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif` |
| `/secrets-scan` | Credential containment only: INV-01 … INV-10 | `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | secrets-credential-auditor, finding-verifier | `SECRETS_REPORT.md` |
| `/llm-audit` | Prompts, LLM calls, RAG, output handling, agents, gateways, inference, ML privacy, AI-BOM, guardrails, red-team test plan | `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | llm-prompt, agentic, rag, gateway, embed-cache, serving, ml-privacy, ai-supply, ai-output-safety, ai-redteam, aibom, ai-gov, privacy, tool hygiene, secrets (INV-05/06/07), finding-verifier | `LLM_SECURITY_REPORT.md` |
| `/api-analysis` | API surface and per-endpoint contracts: input validation, output and error handling per endpoint (Pass/Partial/Fail matrix + cards), endpoint inventory, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code vs OpenAPI, breaking changes | `[scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | api-surface-analyzer, finding-verifier | `API_ANALYSIS.md` |
| `/threat-model` | Architecture threat model: trust boundaries, data flows, STRIDE + LLM/agentic threats, controls checked in code; incremental if a model exists | `[optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | threat-modeler | `THREAT_MODEL.md` (+ `history/`) |
| `/security-review-diff` | Security review of only this branch's changes, for PRs | `[base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Relevant security agents on the diff, finding-verifier | `PR_REVIEW.md` |

### After an audit: track, hunt, fix

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/security-regression` | Re-checks open findings at the current commit: New / Persisting / Fixed vs the last audit | `[optional path to an older findings.json]` | finding-verifier | `REGRESSION_REPORT.md` |
| `/variant-hunt` | Finds every sibling of a confirmed finding (same root cause elsewhere) | `<FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003` | variant-analyst, finding-verifier | `findings/variants-<ID>.md`, `findings.json` updated |
| `/fix` | Minimal, tested fix for any item ID (SEC, API, CQ, QA, OPT, AISAFE, code side of AIGOV/CTRL; DOC via /docs-fix). **Plan-gated, edits code after approval** | `<ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001` | — (main session) | Code change + regression test, `FIX_LOG.md` |

### Governance and compliance (decision support, not legal advice)

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/compliance-map` | Maps verified findings to NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS; NIST AI RMF, ISO 42001, EU AI Act for AI systems | `[frameworks, e.g. 'nist-csf iso27001 nist-ai-rmf' - empty = NIST CSF 2.0 + OWASP ASVS, plus NIST AI RMF and ISO 42001 if LLMs/ML are used]` | compliance-mapper (+ aibom, ai-gov, controls when needed) | `compliance/<date>-<frameworks>.md` |
| `/skill-vet` | Vets a third-party skill, agent, command, plugin, hook or MCP config before you install it: Approve / Approve with changes / Reject | `<path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>` | skill-vetter | `skill-vetting/<date>-<target>.md` |

### Code quality, design and optimization (not security audits; never runs your code)

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/code-optimize` | Structure, performance, LLM cost, dependencies, AI tooling, algorithmic complexity, OOP design. **Plan-gated** | `[focus or scope, e.g. 'LLM cost' or 'src/api' - empty = whole repo, all categories] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | code-structure-optimizer, algorithm-optimizer, oop-design-reviewer | `optimization/<date-time>-<topic>.md` |
| `/quality-gate` | SonarQube-style scorecard: independent lenses in parallel, then A–E ratings, tech-debt estimate, pass/fail gate | `[scope path] [gate=strict\|default] [lenses=core\|all\|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | bugs, smells, types, async, tests, deps, resilience, tools, then code-metrics-analyzer | `quality-gate/<date-time>-<topic>.md`, `metrics.json` |
| `/review-panel` | Several reviewers on the same scope/diff, blind to each other, then an arbiter resolves conflicts and gaps; with `base=` gives a PR readiness verdict | `[scope=<path>] [panel=standard\|full\|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Panel lenses, finding-verifier, attack-chain-analyst, review-arbiter | `panel/<run-id>/PANEL.md` |

### Documentation

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/docs-review` | Missing, stale, drifted or unsafe docs vs code; readiness per audience; doc plan. **Plan-gated** | `[scope path or focus, e.g. 'src/api' or 'onboarding' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | documentation-auditor | `docs/<date-time>-<topic>.md` |
| `/docs-fix` | Writes approved docs (doc files, `.env.example` placeholders, docstrings — no code changes). **Plan-gated, writes after approval** | `<DOC-ID list \| quick-wins \| P0 \| P1 \| all>` | documentation-writer | Doc changes, `docs/DOCS_FIX_LOG.md` |

### Running agents and evaluating the kit

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/run-agents` | Runs one agent, several, a group, or all in the right order. Empty = prints the menu. **Plan-gated** | `<agent\|alias\|group>[,<agent\|alias\|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Whatever you name (see Groups above) | `runs/<run-id>/` + each agent's usual folder |
| `/kit-eval` | Grades the kit's own saved runs against `examples/*/EXPECTED_*.md` | `[suite=findings\|optimizations\|docs\|quality-gate\|governance\|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]` | eval-grader | `evals/<date-time>-<suite>.md` |

All outputs are under `security-reports/`.

### Which command for what?

See [Which command do I need?](#which-command-do-i-need) in Part 1.

---

<!-- BEGIN GENERATED: command-details -->

<!-- Generated by maintenance/gen_commands_reference.py from the command and agent files, maintenance/agents_plain.yaml and the Part 1 cards. Do not edit by hand. -->

## Every command in detail (18)

For each command: what it does, how to run it, whether it changes anything, and **every reviewer it uses, in plain words**. Engineers can open *Technical detail* under each card.

**Security audits:** [`/security-audit`](#detail-security-audit) · [`/secrets-scan`](#detail-secrets-scan) · [`/llm-audit`](#detail-llm-audit) · [`/api-analysis`](#detail-api-analysis) · [`/threat-model`](#detail-threat-model) · [`/security-review-diff`](#detail-security-review-diff)

**After an audit: track, hunt, fix:** [`/security-regression`](#detail-security-regression) · [`/variant-hunt`](#detail-variant-hunt) · [`/fix`](#detail-fix)

**Governance and compliance:** [`/compliance-map`](#detail-compliance-map) · [`/skill-vet`](#detail-skill-vet)

**Code quality, design and optimization:** [`/quality-gate`](#detail-quality-gate) · [`/review-panel`](#detail-review-panel) · [`/code-optimize`](#detail-code-optimize)

**Documentation:** [`/docs-review`](#detail-docs-review) · [`/docs-fix`](#detail-docs-fix)

**Running agents and evaluating the kit:** [`/run-agents`](#detail-run-agents) · [`/kit-eval`](#detail-kit-eval)

### Security audits: in detail

<a id="detail-security-audit"></a>
#### `/security-audit` in detail: full security check

The complete check. About 30 specialist reviewers look at passwords and keys, APIs,
logins and permissions, the database, AI features, dependencies and deployment files. A second reviewer
double-checks every problem so false alarms are removed.

- **When to use it:** before a release, after big changes, or once a quarter.
- **How to run it:** `/security-audit` · only your branch: `/security-audit base=origin/dev`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (30 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, AI prompts or outside tools. | SEC-CRED |
| [Web and API attacks](#agent-appsec-python-auditor) | Looks for the classic ways websites and APIs get attacked, such as injecting commands into a database query or uploading a harmful file. | SEC-APP |
| [Database](#agent-data-layer-auditor) | Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted. | SEC-DATA |
| [Personal data](#agent-privacy-data-protection-auditor) | Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks. | SEC-PRIV |
| [Dependencies and CI](#agent-supply-chain-config-auditor) | Checks the outside libraries and build pipeline for known-vulnerable packages, look-alike package names and unsafe CI settings. | SEC-SUPPLY |
| [Unsafe defaults](#agent-insecure-defaults-auditor) | Finds settings that are unsafe when nobody configures them, like debug mode left on or security checks that switch off when a value is missing. | SEC-CONF |
| [Encryption](#agent-crypto-auditor) | Checks passwords are hashed properly, encryption is used correctly, and random tokens cannot be guessed. | SEC-CRED, SEC-CONF |
| [Deployment files](#agent-container-iac-auditor) | Checks Docker, Kubernetes and Terraform files for things like running as administrator, secrets baked into images, or services open to the internet. | SEC-CONF |
| [Logging and alerts](#agent-logging-detection-auditor) | Checks that important events (logins, permission denials, admin actions, AI tool use) are logged, so an attack would actually be noticed. | SEC-CONF |
| [AI prompts and answers](#agent-llm-prompt-security-auditor) | Checks prompts and AI answers: can text from a user or a document trick the AI, leak its instructions, or make it do something harmful? | SEC-LLM |
| [AI tools and MCP](#agent-mcp-tool-auditor) | Checks the tools and MCP connectors the AI can use: hidden instructions in tool descriptions, too much access, and credentials passed along. | SEC-MCP |
| [AI model downloads](#agent-ai-model-supply-chain-auditor) | Checks how AI models and datasets are downloaded and loaded, because a tampered model file can run harmful code. | SEC-SUPPLY |
| [Logins and permissions](#agent-identity-access-auditor) | Checks who is allowed to do what, endpoint by endpoint, including logins, tokens, admin actions and what AI agents are allowed to do. | SEC-APP |
| [AI answer safety](#agent-ai-output-safety-reviewer) | Checks what happens when the AI is simply wrong: made-up facts, risky advice, unfair treatment, and whether users are told they are talking to an AI. | AISAFE |
| [Misuse of features](#agent-business-logic-abuse-auditor) | Looks for ways to misuse normal features, like getting things for free, repeating a refund, skipping a payment step, or running up AI costs. | SEC-APP |
| [AI agents](#agent-agentic-ai-security-auditor) | Checks AI agents that take actions on their own: what they are allowed to do, whether risky actions need a human's approval, and whether they can loop out of control. | SEC-LLM, SEC-MCP |
| [AI knowledge search (RAG)](#agent-rag-pipeline-security-auditor) | Checks the documents the AI searches: can someone plant a harmful document, or can the AI find documents the user is not allowed to see? | SEC-DATA, SEC-LLM |
| [ML platforms](#agent-mlops-platform-security-auditor) | Checks machine-learning tools like MLflow, Jupyter and Airflow for open dashboards, shared credentials and unsafe settings. | SEC-CONF |
| [Self-hosted AI models](#agent-model-serving-security-auditor) | Checks self-hosted model servers for open admin ports, missing logins and unsafe model loading. | SEC-CONF |
| [AI gateway](#agent-llm-gateway-auditor) | Checks any proxy between the app and AI providers: shared API keys, per-user budgets, and stored copies of prompts. | SEC-CRED, SEC-LLM |
| [AI answer cache](#agent-embedding-cache-auditor) | Checks that cached AI answers or search results from one customer can never be served to another. | SEC-DATA |
| [AI training privacy](#agent-ml-privacy-attack-auditor) | Checks whether personal data used to train or tune a model could be pulled back out of it. | SEC-PRIV |
| [AI inventory](#agent-ai-bom-inventory-builder) | Lists every AI model, provider, dataset and tool the service uses, with versions, like an ingredients list for the AI. | AIBOM-GAP |
| [AI oversight](#agent-ai-risk-governance-auditor) | Checks that each AI use has an owner, human oversight for important decisions, and controlled changes to models and prompts. | AIGOV |
| [Policy vs reality](#agent-policy-control-evidence-auditor) | Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors. | CTRL |
| [AI attack test plan](#agent-ai-redteam-test-designer) | Reviews the AI's guardrails and writes a safe test plan your team can run in a test environment (it never runs the tests itself). | RT |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |
| [Copy finder](#agent-variant-analyst) | Takes one confirmed bug and searches the whole project for other places where the same mistake was made. | SEC |
| [Attack chains](#agent-attack-chain-analyst) | Thinks like an attacker and shows how several small problems could be combined into one serious attack, and which single fix breaks the chain. | CHAIN |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/security-audit.md](.claude/commands/security-audit.md)
- **Exact arguments:** `/security-audit [optional scope path, e.g. src/ or services/api] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Full multi-phase security audit of this Python AI backend (credentials, API, LLM, MCP, data, supply chain) with verified findings and a final report
- **Agent names:** `recon-mapper`, `secrets-credential-auditor`, `appsec-python-auditor`, `data-layer-auditor`, `privacy-data-protection-auditor`, `supply-chain-config-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `container-iac-auditor`, `logging-detection-auditor`, `llm-prompt-security-auditor`, `mcp-tool-auditor`, `ai-model-supply-chain-auditor`, `identity-access-auditor`, `ai-output-safety-reviewer`, `business-logic-abuse-auditor`, `agentic-ai-security-auditor`, `rag-pipeline-security-auditor`, `mlops-platform-security-auditor`, `model-serving-security-auditor`, `llm-gateway-auditor`, `embedding-cache-auditor`, `ml-privacy-attack-auditor`, `ai-bom-inventory-builder`, `ai-risk-governance-auditor`, `policy-control-evidence-auditor`, `ai-redteam-test-designer`, `finding-verifier`, `variant-analyst`, `attack-chain-analyst`
- **All files it may write:** `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif`, `security-reports/diff/<label>/`, `security-reports/findings.json`, `security-reports/history/findings-<date>.json`, `security-reports/raw/summary.md`, `security-reports/raw/ai-surface.txt`, `security-reports/00-recon.md`, `security-reports/findings/cred.md`, `security-reports/findings/app.md`, `security-reports/findings/data.md`, `security-reports/findings/supply-conf.md`, `security-reports/findings/defaults.md`, `security-reports/findings/crypto.md`, `security-reports/findings/container-iac.md`, `security-reports/findings/logging.md`, `security-reports/findings/llm.md`, `security-reports/findings/mcp.md`, `security-reports/findings/ai-supply.md`, `security-reports/findings/identity.md`, `security-reports/findings/privacy.md`, `security-reports/findings/ai-safety.md`, `security-reports/findings/logic.md`, `security-reports/findings/agentic.md`, `security-reports/findings/rag.md`, `security-reports/findings/mlops.md`, `security-reports/findings/serving.md`, `security-reports/findings/gateway.md`, `security-reports/findings/embed-cache.md`, `security-reports/findings/ml-privacy.md`, `security-reports/ai-bom.md`, `security-reports/ai-bom.cdx.json`, `security-reports/findings/ai-governance.md`, `security-reports/governance/control-evidence.md`, `security-reports/ai-redteam/`, `security-reports/governance/`, `security-reports/findings/verification.md`, `security-reports/findings/variants.md`, `security-reports/findings/chains.md`, `security-reports/SECURITY_AUDIT_REPORT.md`, `.claude/skills/python-ai-backend-security/references/report-template.md`, `chains.md`, `security/schema/findings.schema.json`, `security-reports/findings.sarif`

</details>

<a id="detail-secrets-scan"></a>
#### `/secrets-scan` in detail: make sure passwords and keys don't leak

Checks that passwords, API keys and tokens never end up in the code, git history,
logs, error messages, AI prompts or outside tools. Gives a 10-point scorecard and a list of keys to
replace.

- **When to use it:** quickly, at any time; always after someone may have committed a key.
- **How to run it:** `/secrets-scan`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `SECRETS_REPORT.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, AI prompts or outside tools. | SEC-CRED |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/secrets-scan.md](.claude/commands/secrets-scan.md)
- **Exact arguments:** `/secrets-scan [optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, prompts, MCP env, outbound, storage, rotation, telemetry)
- **Agent names:** `secrets-credential-auditor`, `finding-verifier`
- **All files it may write:** `SECRETS_REPORT.md`, `security-reports/diff/<label>/`, `security-reports/findings/cred.md`, `security-reports/SECRETS_REPORT.md`

</details>

<a id="detail-llm-audit"></a>
#### `/llm-audit` in detail: check the AI features

Checks everything AI: prompts, what the model can do, tools and MCP servers, the
knowledge base it searches (RAG), what happens with its answers, costs, and safety (wrong or harmful
answers). It also writes a test plan your team can run safely.

- **When to use it:** you add or change a prompt, an AI agent, a tool, or an MCP server.
- **How to run it:** `/llm-audit` · one folder: `/llm-audit ai_service/app/agentic`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `LLM_SECURITY_REPORT.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (18 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [AI prompts and answers](#agent-llm-prompt-security-auditor) | Checks prompts and AI answers: can text from a user or a document trick the AI, leak its instructions, or make it do something harmful? | SEC-LLM |
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, AI prompts or outside tools. | SEC-CRED |
| [AI tools and MCP](#agent-mcp-tool-auditor) | Checks the tools and MCP connectors the AI can use: hidden instructions in tool descriptions, too much access, and credentials passed along. | SEC-MCP |
| [AI model downloads](#agent-ai-model-supply-chain-auditor) | Checks how AI models and datasets are downloaded and loaded, because a tampered model file can run harmful code. | SEC-SUPPLY |
| [AI agents](#agent-agentic-ai-security-auditor) | Checks AI agents that take actions on their own: what they are allowed to do, whether risky actions need a human's approval, and whether they can loop out of control. | SEC-LLM, SEC-MCP |
| [AI knowledge search (RAG)](#agent-rag-pipeline-security-auditor) | Checks the documents the AI searches: can someone plant a harmful document, or can the AI find documents the user is not allowed to see? | SEC-DATA, SEC-LLM |
| [Self-hosted AI models](#agent-model-serving-security-auditor) | Checks self-hosted model servers for open admin ports, missing logins and unsafe model loading. | SEC-CONF |
| [AI gateway](#agent-llm-gateway-auditor) | Checks any proxy between the app and AI providers: shared API keys, per-user budgets, and stored copies of prompts. | SEC-CRED, SEC-LLM |
| [AI answer cache](#agent-embedding-cache-auditor) | Checks that cached AI answers or search results from one customer can never be served to another. | SEC-DATA |
| [AI training privacy](#agent-ml-privacy-attack-auditor) | Checks whether personal data used to train or tune a model could be pulled back out of it. | SEC-PRIV |
| [AI answer safety](#agent-ai-output-safety-reviewer) | Checks what happens when the AI is simply wrong: made-up facts, risky advice, unfair treatment, and whether users are told they are talking to an AI. | AISAFE |
| [Personal data](#agent-privacy-data-protection-auditor) | Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks. | SEC-PRIV |
| [AI inventory](#agent-ai-bom-inventory-builder) | Lists every AI model, provider, dataset and tool the service uses, with versions, like an ingredients list for the AI. | AIBOM-GAP |
| [AI oversight](#agent-ai-risk-governance-auditor) | Checks that each AI use has an owner, human oversight for important decisions, and controlled changes to models and prompts. | AIGOV |
| [AI tool upkeep](#agent-tool-agent-hygiene-reviewer) | Checks AI tools, agents and MCP servers are described clearly, actually used, and correctly registered. | CQ-TOOL |
| [AI attack test plan](#agent-ai-redteam-test-designer) | Reviews the AI's guardrails and writes a safe test plan your team can run in a test environment (it never runs the tests itself). | RT |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/llm-audit.md](.claude/commands/llm-audit.md)
- **Exact arguments:** `/llm-audit [optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Security review of the whole AI surface - prompts, LLM calls, RAG, model output handling, agents and tool calling, MCP servers and clients (tool poisoning, permissions, credentials), gateways, inference servers, ML privacy, AI-BOM, governance signals, guardrails and an authorized red-team test plan
- **Agent names:** `recon-mapper`, `llm-prompt-security-auditor`, `secrets-credential-auditor`, `mcp-tool-auditor`, `ai-model-supply-chain-auditor`, `agentic-ai-security-auditor`, `rag-pipeline-security-auditor`, `model-serving-security-auditor`, `llm-gateway-auditor`, `embedding-cache-auditor`, `ml-privacy-attack-auditor`, `ai-output-safety-reviewer`, `privacy-data-protection-auditor`, `ai-bom-inventory-builder`, `ai-risk-governance-auditor`, `tool-agent-hygiene-reviewer`, `ai-redteam-test-designer`, `finding-verifier`
- **All files it may write:** `LLM_SECURITY_REPORT.md`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/findings/llm.md`, `.mcp.json`, `security-reports/findings/mcp.md`, `security-reports/findings/ai-supply.md`, `findings/agentic.md`, `findings/rag.md`, `findings/serving.md`, `findings/gateway.md`, `findings/embed-cache.md`, `findings/ml-privacy.md`, `findings/ai-safety.md`, `findings/privacy.md`, `ai-bom.md`, `ai-bom.cdx.json`, `findings/ai-governance.md`, `quality-gate/tools.md`, `security-reports/ai-redteam/`, `security-reports/LLM_SECURITY_REPORT.md`

</details>

<a id="detail-api-analysis"></a>
#### `/api-analysis` in detail: check every API endpoint

Lists every endpoint, then checks each one in three parts: **input** (is everything
the user sends checked?), **output** (does it return only what it should?) and **errors** (does it fail
safely, without leaking details?). Each endpoint gets Pass / Partial / Fail for each part. With `base=`
it also shows what your change broke for API users.

- **When to use it:** you add or move endpoints, or before sharing the API with partners.
- **How to run it:** `/api-analysis` · what changed: `/api-analysis base=origin/dev`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `API_ANALYSIS.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (3 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [API endpoints](#agent-api-surface-analyzer) | Lists every API endpoint and checks that each one validates what it receives, returns only what it should, and fails safely. | SEC-APP, API-IN/OUT/ERR |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/api-analysis.md](.claude/commands/api-analysis.md)
- **Exact arguments:** `/api-analysis [scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref. Read-only
- **Agent names:** `recon-mapper`, `api-surface-analyzer`, `finding-verifier`
- **All files it may write:** `API_ANALYSIS.md`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/findings/api-surface.md`, `security-reports/API_ANALYSIS.md`

</details>

<a id="detail-threat-model"></a>
#### `/threat-model` in detail: how could an attacker get in?

Draws a diagram of the system (users, services, AI, databases, outside companies),
marks where trust changes, and lists the ways each part could be attacked and whether the code protects
against it. Each threat gets an ID like `TM-007`.

- **When to use it:** designing a new feature, or once per release to keep the picture current.
- **How to run it:** `/threat-model`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `THREAT_MODEL.md` (+ `history/`) (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [Threat map](#agent-threat-modeler) | Draws how data flows through the system and lists how each part could be attacked, and whether the code protects against it. | TM |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/threat-model.md](.claude/commands/threat-model.md)
- **Exact arguments:** `/threat-model [optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Produce or update an architecture threat model (trust boundaries, data flows, STRIDE + LLM/agentic threats, controls verified in code; incremental comparison when a previous model exists)
- **Agent names:** `recon-mapper`, `threat-modeler`
- **All files it may write:** `THREAT_MODEL.md`, `security-reports/diff/<label>/`, `THREAT_MODEL_DELTA.md`, `security-reports/00-recon.md`, `security-reports/THREAT_MODEL.md`, `security-reports/history/THREAT_MODEL-<date>.md`, `security-reports/findings.json`

</details>

<a id="detail-security-review-diff"></a>
#### `/security-review-diff` in detail: quick security check of a pull request

Looks only at what your branch changed and gives a verdict for the pull request.

- **When to use it:** before opening or merging a pull request. CI can run it on every pull request.
- **How to run it:** `/security-review-diff base=origin/dev`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `diff/<label>/PR_REVIEW.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (1 reviewer, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/security-review-diff.md](.claude/commands/security-review-diff.md)
- **Exact arguments:** `/security-review-diff [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Security review of only the changes on this branch versus a base branch (for PRs)
- **Agent names:** `finding-verifier`
- **All files it may write:** `diff/<label>/PR_REVIEW.md`, `security-reports/diff/<label>/`, `security-reports/diff/<label>/PR_REVIEW.md`

</details>

### After an audit: track, hunt, fix: in detail

<a id="detail-security-regression"></a>
#### `/security-regression` in detail: what changed since the last audit?

Re-checks every open problem from the last audit and tells you which are **Fixed**,
which are **Still open**, and which are **New**.

- **When to use it:** after a round of fixes, or before a release.
- **How to run it:** `/security-regression`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. It compares the current code with an earlier findings file, not with a branch.
- **Report:** `REGRESSION_REPORT.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (1 reviewer, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/security-regression.md](.claude/commands/security-regression.md)
- **Exact arguments:** `/security-regression [optional path to an older findings.json]`
- **Description:** Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit
- **Agent names:** `finding-verifier`
- **All files it may write:** `REGRESSION_REPORT.md`, `security-reports/history/`, `security-reports/findings.json`, `security-reports/history/findings-<date>-baseline.json`, `security-reports/REGRESSION_REPORT.md`

</details>

<a id="detail-variant-hunt"></a>
#### `/variant-hunt` in detail: find every copy of a bug

When one bug is found, the same mistake is often copied elsewhere. This searches the
whole project for siblings of that bug and adds the real ones to the findings.

- **When to use it:** before fixing a 🔴 or 🟠 security problem, so you fix all copies at once.
- **How to run it:** `/variant-hunt SEC-APP-004`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. Siblings of a finding can be anywhere in the repository, so the hunt always covers the whole repo.
- **Report:** `findings/variants-<ID>.md`, `findings.json` updated (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Copy finder](#agent-variant-analyst) | Takes one confirmed bug and searches the whole project for other places where the same mistake was made. | SEC |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/variant-hunt.md](.claude/commands/variant-hunt.md)
- **Exact arguments:** `/variant-hunt <FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003`
- **Description:** Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings
- **Agent names:** `variant-analyst`, `finding-verifier`
- **All files it may write:** `findings/variants-<ID>.md`, `findings.json`, `security-reports/findings.json`, `security-reports/findings/*.md`, `security-reports/findings/variants-<ID>.md`

</details>

<a id="detail-fix"></a>
#### `/fix` in detail: fix anything from any report

Takes the ID of any problem from any report and fixes it safely:
1. shows you a plan and waits for your **Yes**;
2. writes a test that proves the problem exists;
3. makes the smallest change that fixes it;
4. checks the problem is gone and nothing else broke (at most 3 tries, otherwise it undoes its change);
5. records the fix in `FIX_LOG.md` and marks the problem **Fixed** in its report.

- **When to use it:** a report's "How to fix" table tells you to.
- **How to run it:** `/fix SEC-APP-004` · several: `/fix API-ERR-003,CQ-BUG-002`
- **Changes your code?** Yes, but only after you approve a plan.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** No. The input is one or more item IDs, not a file scope.
- **What you get:** Code change + regression test, `FIX_LOG.md`, status updated in the item's report (and `findings.json` for `SEC-`)

**Who does the work:** Claude itself makes code fixes in your session; documentation items use:

| Reviewer | What it does, in plain words | Problems labelled |
|---|---|---|
| [Documentation writer](#agent-documentation-writer) | Writes or fixes the documentation you approved, without changing how the code works. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/fix.md](.claude/commands/fix.md)
- **Exact arguments:** `/fix <ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001`
- **Description:** Fix any reported item by its ID - security findings (SEC), API contract items (API-IN/OUT/ERR), code-quality items (CQ, QA), optimizations (OPT), AI output-safety items (AISAFE), threats (TM), skill-vetting changes (VET) and the code side of governance and compliance items (AIGOV, CTRL, AIBOM-GAP, GAP); DOC items go through the /docs-fix steps. Plan first, waits for approval, test first, minimal change, re-check, fix log.
- **Agent names:** `documentation-writer`
- **All files it may write:** `FIX_LOG.md`, `findings.json`, `SECURITY_AUDIT_REPORT.md`, `findings/*.md`, `API_ANALYSIS.md`, `findings/api-surface.md`, `quality-gate/*.md`, `quality-gate/quality.md`, `optimization/*.md`, `findings/ai-safety.md`, `LLM_SECURITY_REPORT.md`, `findings/ai-governance.md`, `governance/control-evidence.md`, `ai-bom.md`, `THREAT_MODEL.md`, `compliance/*.md`, `skill-vetting/*.md`, `docs/*.md`, `.claude/commands/docs-fix.md`, `findings/chains.md`, `security-reports/findings/variants*.md`, `security-reports/FIX_LOG.md`, `security-reports/findings.json`

</details>

### Governance and compliance: in detail

<a id="detail-compliance-map"></a>
#### `/compliance-map` in detail: how do we stand against standards?

Maps the verified problems to standards auditors ask about (NIST CSF, ISO 27001,
SOC 2, CIS, OWASP ASVS; for AI: NIST AI RMF, ISO 42001, and the EU AI Act on request). Shows gaps and
where the evidence is. It is decision support, not legal advice or a certificate.

- **When to use it:** preparing for an audit, a customer security questionnaire, or a compliance review.
- **How to run it:** `/compliance-map` · chosen standards: `/compliance-map iso27001 soc2`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. It maps already-verified findings to frameworks; run the audit in diff mode first if needed.
- **Report:** `compliance/<date>-<frameworks>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (4 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Standards mapping](#agent-compliance-mapper) | Maps the verified problems to standards like ISO 27001, SOC 2 and NIST, showing gaps and where the evidence is. | GAP |
| [AI inventory](#agent-ai-bom-inventory-builder) | Lists every AI model, provider, dataset and tool the service uses, with versions, like an ingredients list for the AI. | AIBOM-GAP |
| [AI oversight](#agent-ai-risk-governance-auditor) | Checks that each AI use has an owner, human oversight for important decisions, and controlled changes to models and prompts. | AIGOV |
| [Policy vs reality](#agent-policy-control-evidence-auditor) | Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors. | CTRL |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/compliance-map.md](.claude/commands/compliance-map.md)
- **Exact arguments:** `/compliance-map [frameworks, e.g. 'nist-csf iso27001 nist-ai-rmf' - empty = NIST CSF 2.0 + OWASP ASVS, plus NIST AI RMF and ISO 42001 if LLMs/ML are used]`
- **Description:** Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS; NIST AI RMF, ISO 42001, EU AI Act for AI systems) - gap tables, risk register, audit-evidence pointers. Decision support, not legal advice
- **Agent names:** `compliance-mapper`, `ai-bom-inventory-builder`, `ai-risk-governance-auditor`, `policy-control-evidence-auditor`
- **All files it may write:** `compliance/<date>-<frameworks>.md`, `security-reports/findings.json`, `SECURITY_AUDIT_REPORT.md`, `security-reports/quality-gate/`, `security-reports/docs/`, `security-reports/ai-bom.md`, `ai-bom.cdx.json`, `security-reports/findings/privacy.md`, `security-reports/findings/ai-safety.md`, `security-reports/findings/ai-governance.md`, `security-reports/governance/control-evidence.md`, `security-reports/compliance/<YYYY-MM-DD>-<frameworks-slug>.md`

</details>

<a id="detail-skill-vet"></a>
#### `/skill-vet` in detail: is this downloaded skill or plugin safe?

Reads every file of a Claude skill, plugin, hook or MCP setup you downloaded and
checks for hidden instructions, stealing keys, sending data out, or asking for more power than it needs.
Verdict: Approve / Approve with changes / Reject.

- **How to run it:** `/skill-vet vendor/skills/some-skill`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. The input is the path of the skill, plugin or config to vet.
- **Report:** `skill-vetting/<date>-<target>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (1 reviewer, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Skill and plugin safety](#agent-skill-vetter) | Reads every file of a downloaded Claude skill, plugin or MCP setup and checks it for hidden instructions, key theft or data leaks before you install it. | VET |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/skill-vet.md](.claude/commands/skill-vet.md)
- **Exact arguments:** `/skill-vet <path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>`
- **Description:** Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject
- **Agent names:** `skill-vetter`
- **All files it may write:** `skill-vetting/<date>-<target>.md`, `.mcp.json`, `AGENTS.md`, `security-reports/skill-vetting/<YYYY-MM-DD>-<target-slug>.md`

</details>

### Code quality, design and optimization: in detail

<a id="detail-quality-gate"></a>
#### `/quality-gate` in detail: code-quality score

Separate reviewers check for bugs, messy code, type errors, problems with code that
runs in parallel, missing tests, risky dependencies, what happens when a service is down, and
engineering practice. Then you get grades A to E, a "technical debt" estimate in hours, and **PASS or
FAIL**.

- **When to use it:** before a release, or to track quality over time.
- **How to run it:** `/quality-gate` · only the new code on your branch: `/quality-gate base=origin/dev`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `quality-gate/<date-time>-<topic>.md`, `metrics.json` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (10 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Bugs](#agent-reliability-bug-analyzer) | Finds code likely to crash or misbehave, such as using a value that may be empty or files that are never closed. | CQ-BUG |
| [Messy code](#agent-maintainability-smell-analyzer) | Finds code that works but is hard to change: unexplained numbers, copy-paste, very long functions, leftover TODOs. | CQ-SMELL |
| [Type errors](#agent-type-safety-reviewer) | Finds places where the code mixes up kinds of data (for example treating "maybe empty" as "always there"). | CQ-TYPE |
| [Parallel work](#agent-concurrency-async-reviewer) | Finds problems when many requests run at once, such as one slow call freezing everyone or two requests overwriting each other. | CQ-ASYNC |
| [Tests](#agent-test-adequacy-reviewer) | Checks whether the important paths are really tested, and whether the tests would actually catch a bug. | CQ-TEST |
| [Libraries and licences](#agent-dependency-hygiene-reviewer) | Checks the outside libraries: missing, unused or unpinned packages, and licences that could cause legal trouble. | CQ-DEP |
| [When things go down](#agent-resilience-sre-reviewer) | Checks what users see when the AI provider, database or another service is slow or down: timeouts, retries and fallbacks. | CQ-RES |
| [AI tool upkeep](#agent-tool-agent-hygiene-reviewer) | Checks AI tools, agents and MCP servers are described clearly, actually used, and correctly registered. | CQ-TOOL |
| [Engineering practice](#agent-python-quality-reviewer) | A senior engineer's view: are errors handled, are tests and CI set up well, and is the code safe to build on? | QA |
| [Scorecard](#agent-code-metrics-analyzer) | Measures complexity and duplication, combines every quality reviewer's results into A to E grades, and decides PASS or FAIL. | CQ-CPLX/DUP/HOTSPOT |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/quality-gate.md](.claude/commands/quality-gate.md)
- **Exact arguments:** `/quality-gate [scope path] [gate=strict|default] [lenses=core|all|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience, tool/agent hygiene and engineering practice (lint/type/CI gates, fail-loud errors, determinism, API and config design, destructive-operation guards, LLM/MCP engineering) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate. Read-only, no network, never runs the code
- **Agent names:** `reliability-bug-analyzer`, `maintainability-smell-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `dependency-hygiene-reviewer`, `resilience-sre-reviewer`, `tool-agent-hygiene-reviewer`, `python-quality-reviewer`, `code-metrics-analyzer`
- **All files it may write:** `quality-gate/<date-time>-<topic>.md`, `metrics.json`, `security-reports/quality-gate/`, `security-reports/diff/<label>/`, `security-reports/findings.json`, `security-reports/00-recon.md`, `findings.json`, `bugs.md`, `smells.md`, `types.md`, `async.md`, `tests.md`, `deps.md`, `resilience.md`, `tools.md`, `tool-inventory.json`, `quality.md`, `security-reports/quality-gate/<YYYY-MM-DD-HHMM>-<topic>.md`

</details>

<a id="detail-review-panel"></a>
#### `/review-panel` in detail: several independent opinions

Many reviewers (security, AI, bugs, tests, design…) look at the same code without
seeing each other's notes. A final "arbiter" challenges their conclusions, settles disagreements and
points out what nobody checked. With `base=` it gives a READY / NOT READY verdict for a pull request.

- **When to use it:** a high-risk change (payments, logins, AI agents) needs more than one opinion.
- **How to run it:** `/review-panel base=origin/dev`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `panel/<run-id>/PANEL.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (35 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Final judge](#agent-review-arbiter) | Reads every reviewer's notes, challenges weak conclusions, settles disagreements and points out what nobody checked. | PANEL |
| [Web and API attacks](#agent-appsec-python-auditor) | Looks for the classic ways websites and APIs get attacked, such as injecting commands into a database query or uploading a harmful file. | SEC-APP |
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, AI prompts or outside tools. | SEC-CRED |
| [AI prompts and answers](#agent-llm-prompt-security-auditor) | Checks prompts and AI answers: can text from a user or a document trick the AI, leak its instructions, or make it do something harmful? | SEC-LLM |
| [AI tools and MCP](#agent-mcp-tool-auditor) | Checks the tools and MCP connectors the AI can use: hidden instructions in tool descriptions, too much access, and credentials passed along. | SEC-MCP |
| [AI tool upkeep](#agent-tool-agent-hygiene-reviewer) | Checks AI tools, agents and MCP servers are described clearly, actually used, and correctly registered. | CQ-TOOL |
| [Bugs](#agent-reliability-bug-analyzer) | Finds code likely to crash or misbehave, such as using a value that may be empty or files that are never closed. | CQ-BUG |
| [Type errors](#agent-type-safety-reviewer) | Finds places where the code mixes up kinds of data (for example treating "maybe empty" as "always there"). | CQ-TYPE |
| [Parallel work](#agent-concurrency-async-reviewer) | Finds problems when many requests run at once, such as one slow call freezing everyone or two requests overwriting each other. | CQ-ASYNC |
| [Tests](#agent-test-adequacy-reviewer) | Checks whether the important paths are really tested, and whether the tests would actually catch a bug. | CQ-TEST |
| [When things go down](#agent-resilience-sre-reviewer) | Checks what users see when the AI provider, database or another service is slow or down: timeouts, retries and fallbacks. | CQ-RES |
| [Code design](#agent-oop-design-reviewer) | Checks how classes and modules are designed, so new features can be added without rewriting old code. | OPT |
| [Logins and permissions](#agent-identity-access-auditor) | Checks who is allowed to do what, endpoint by endpoint, including logins, tokens, admin actions and what AI agents are allowed to do. | SEC-APP |
| [Misuse of features](#agent-business-logic-abuse-auditor) | Looks for ways to misuse normal features, like getting things for free, repeating a refund, skipping a payment step, or running up AI costs. | SEC-APP |
| [Personal data](#agent-privacy-data-protection-auditor) | Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks. | SEC-PRIV |
| [AI answer safety](#agent-ai-output-safety-reviewer) | Checks what happens when the AI is simply wrong: made-up facts, risky advice, unfair treatment, and whether users are told they are talking to an AI. | AISAFE |
| [AI agents](#agent-agentic-ai-security-auditor) | Checks AI agents that take actions on their own: what they are allowed to do, whether risky actions need a human's approval, and whether they can loop out of control. | SEC-LLM, SEC-MCP |
| [AI knowledge search (RAG)](#agent-rag-pipeline-security-auditor) | Checks the documents the AI searches: can someone plant a harmful document, or can the AI find documents the user is not allowed to see? | SEC-DATA, SEC-LLM |
| [AI gateway](#agent-llm-gateway-auditor) | Checks any proxy between the app and AI providers: shared API keys, per-user budgets, and stored copies of prompts. | SEC-CRED, SEC-LLM |
| [AI answer cache](#agent-embedding-cache-auditor) | Checks that cached AI answers or search results from one customer can never be served to another. | SEC-DATA |
| [Database](#agent-data-layer-auditor) | Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted. | SEC-DATA |
| [Unsafe defaults](#agent-insecure-defaults-auditor) | Finds settings that are unsafe when nobody configures them, like debug mode left on or security checks that switch off when a value is missing. | SEC-CONF |
| [Encryption](#agent-crypto-auditor) | Checks passwords are hashed properly, encryption is used correctly, and random tokens cannot be guessed. | SEC-CRED, SEC-CONF |
| [Messy code](#agent-maintainability-smell-analyzer) | Finds code that works but is hard to change: unexplained numbers, copy-paste, very long functions, leftover TODOs. | CQ-SMELL |
| [Libraries and licences](#agent-dependency-hygiene-reviewer) | Checks the outside libraries: missing, unused or unpinned packages, and licences that could cause legal trouble. | CQ-DEP |
| [Slow algorithms](#agent-algorithm-optimizer) | Finds code that gets much slower as data grows, like searching a long list again and again. | OPT |
| [Structure and cost](#agent-code-structure-optimizer) | Maps how the code is organised and finds slow paths, wasted AI spend, duplicated logic and oversized files. | OPT |
| [Engineering practice](#agent-python-quality-reviewer) | A senior engineer's view: are errors handled, are tests and CI set up well, and is the code safe to build on? | QA |
| [Documentation check](#agent-documentation-auditor) | Compares the code with the README and docs, and finds what is missing, out of date, wrong or unsafe to publish. | DOC |
| [Threat map](#agent-threat-modeler) | Draws how data flows through the system and lists how each part could be attacked, and whether the code protects against it. | TM |
| [AI oversight](#agent-ai-risk-governance-auditor) | Checks that each AI use has an owner, human oversight for important decisions, and controlled changes to models and prompts. | AIGOV |
| [Policy vs reality](#agent-policy-control-evidence-auditor) | Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors. | CTRL |
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |
| [Attack chains](#agent-attack-chain-analyst) | Thinks like an attacker and shows how several small problems could be combined into one serious attack, and which single fix breaks the chain. | CHAIN |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/review-panel.md](.claude/commands/review-panel.md)
- **Exact arguments:** `/review-panel [scope=<path>] [panel=standard|full|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Multi-perspective review panel - runs several independent reviewers (security, AI, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots. Read-only, no network, never runs the code
- **Agent names:** `review-arbiter`, `appsec-python-auditor`, `secrets-credential-auditor`, `llm-prompt-security-auditor`, `mcp-tool-auditor`, `tool-agent-hygiene-reviewer`, `reliability-bug-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `resilience-sre-reviewer`, `oop-design-reviewer`, `identity-access-auditor`, `business-logic-abuse-auditor`, `privacy-data-protection-auditor`, `ai-output-safety-reviewer`, `agentic-ai-security-auditor`, `rag-pipeline-security-auditor`, `llm-gateway-auditor`, `embedding-cache-auditor`, `data-layer-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `maintainability-smell-analyzer`, `dependency-hygiene-reviewer`, `algorithm-optimizer`, `code-structure-optimizer`, `python-quality-reviewer`, `documentation-auditor`, `threat-modeler`, `ai-risk-governance-auditor`, `policy-control-evidence-auditor`, `recon-mapper`, `finding-verifier`, `attack-chain-analyst`
- **All files it may write:** `panel/<run-id>/PANEL.md`, `security-reports/panel/`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/panel/<YYYY-MM-DD-HHMM>/`, `PANEL.md`, `security-reports/panel/<run-id>/<alias>.md`, `verification.md`, `chains.md`, `ARBITER.md`, `security-reports/panel/<run-id>/PANEL.md`, `security-reports/findings.json`, `findings.json`

</details>

<a id="detail-code-optimize"></a>
#### `/code-optimize` in detail: faster, cheaper, simpler

Maps how the code is organised and finds improvements: slow code, wasted AI costs,
duplicated logic, oversized files, unused dependencies. It never suggests anything that weakens
security.

- **When to use it:** the service is slow, AI bills are high, or the code is hard to change.
- **How to run it:** `/code-optimize` · a focus: `/code-optimize LLM cost`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `optimization/<date-time>-<topic>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (4 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [Structure and cost](#agent-code-structure-optimizer) | Maps how the code is organised and finds slow paths, wasted AI spend, duplicated logic and oversized files. | OPT |
| [Slow algorithms](#agent-algorithm-optimizer) | Finds code that gets much slower as data grows, like searching a long list again and again. | OPT |
| [Code design](#agent-oop-design-reviewer) | Checks how classes and modules are designed, so new features can be added without rewriting old code. | OPT |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/code-optimize.md](.claude/commands/code-optimize.md)
- **Exact arguments:** `/code-optimize [focus or scope, e.g. 'LLM cost' or 'src/api' - empty = whole repo, all categories] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Map the repository's code structure and find optimization opportunities (structure, performance, LLM cost, dependencies, AI-tooling). Presents a plan and asks for confirmation first, writes a scored report, never edits code
- **Agent names:** `recon-mapper`, `code-structure-optimizer`, `algorithm-optimizer`, `oop-design-reviewer`
- **All files it may write:** `optimization/<date-time>-<topic>.md`, `security-reports/optimization/`, `settings.json`, `kit.lock.json`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/optimization/<YYYY-MM-DD-HHMM>-<topic-slug>.md`, `.claude/skills/code-structure-optimization/references/optimization-report-template.md`, `001-<topic-slug>.md`, `findings.json`

</details>

### Documentation: in detail

<a id="detail-docs-review"></a>
#### `/docs-review` in detail: is the documentation right?

Compares the code with the README and docs, and finds what is missing, out of date,
wrong or unsafe (for example a real hostname in a README). Rates how ready the docs are for each
reader: a new engineer, an API user, on-call.

- **When to use it:** onboarding is painful, or before handing the project to another team.
- **How to run it:** `/docs-review`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `docs/<date-time>-<topic>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look. | – |
| [Documentation check](#agent-documentation-auditor) | Compares the code with the README and docs, and finds what is missing, out of date, wrong or unsafe to publish. | DOC |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/docs-review.md](.claude/commands/docs-review.md)
- **Exact arguments:** `/docs-review [scope path or focus, e.g. 'src/api' or 'onboarding' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan. Plan-first, read-only; fixes happen with /docs-fix
- **Agent names:** `recon-mapper`, `documentation-auditor`
- **All files it may write:** `docs/<date-time>-<topic>.md`, `security-reports/docs/`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/findings.json`, `SECURITY_AUDIT_REPORT.md`, `security-reports/docs/<YYYY-MM-DD-HHMM>-<topic-slug>.md`, `.claude/skills/documentation-review/references/doc-report-template.md`, `findings.json`

</details>

<a id="detail-docs-fix"></a>
#### `/docs-fix` in detail: write the missing documentation

Writes or corrects the documentation that `/docs-review` found missing: README
sections, setup steps, `.env.example` with placeholders, code comments. It never changes how the code
works.

- **How to run it:** `/docs-fix quick-wins` · specific items: `/docs-fix DOC-API-003,DOC-ENV-001`
- **Changes your code?** Yes, but only after you approve a plan.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** No. The input is a list of approved documentation IDs, not a file scope.
- **What you get:** Doc changes, `docs/DOCS_FIX_LOG.md`

**Who does the work:**

| Reviewer | What it does, in plain words | Problems labelled |
|---|---|---|
| [Documentation writer](#agent-documentation-writer) | Writes or fixes the documentation you approved, without changing how the code works. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/docs-fix.md](.claude/commands/docs-fix.md)
- **Exact arguments:** `/docs-fix <DOC-ID list | quick-wins | P0 | P1 | all>`
- **Description:** Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, docstrings without code changes). Shows a plan and waits for approval before writing
- **Agent names:** `documentation-writer`
- **All files it may write:** `docs/DOCS_FIX_LOG.md`, `security-reports/docs/`, `security-reports/docs/DOCS_FIX_LOG.md`

</details>

### Running agents and evaluating the kit: in detail

<a id="detail-run-agents"></a>
#### `/run-agents` in detail: run specific reviewers

Runs one reviewer, several, or a ready-made group, in the right order. Type it with
nothing after it to see the menu of all 51 reviewers and groups.

- **How to run it:** `/run-agents` (menu) · `/run-agents crypto,logging` · `/run-agents ai-gov`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `runs/<run-id>/` + each agent's usual folder (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks:** whatever you pick. Any of the 51 reviewers in [Every reviewer in detail](#every-reviewer-in-detail-51), alone or in groups.

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/run-agents.md](.claude/commands/run-agents.md)
- **Exact arguments:** `/run-agents <agent|alias|group>[,<agent|alias|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan. Empty argument lists the agents, aliases and groups
- **Agent names:** `recon-mapper`, `threat-modeler`, `secrets-credential-auditor`, `appsec-python-auditor`, `api-surface-analyzer`, `data-layer-auditor`, `supply-chain-config-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `container-iac-auditor`, `logging-detection-auditor`, `llm-prompt-security-auditor`, `mcp-tool-auditor`, `ai-model-supply-chain-auditor`, `agentic-ai-security-auditor`, `rag-pipeline-security-auditor`, `mlops-platform-security-auditor`, `model-serving-security-auditor`, `llm-gateway-auditor`, `embedding-cache-auditor`, `ml-privacy-attack-auditor`, `ai-redteam-test-designer`, `ai-bom-inventory-builder`, `privacy-data-protection-auditor`, `ai-output-safety-reviewer`, `identity-access-auditor`, `business-logic-abuse-auditor`, `finding-verifier`, `variant-analyst`, `skill-vetter`, `compliance-mapper`, `ai-risk-governance-auditor`, `policy-control-evidence-auditor`, `code-structure-optimizer`, `algorithm-optimizer`, `oop-design-reviewer`, `python-quality-reviewer`, `reliability-bug-analyzer`, `maintainability-smell-analyzer`, `code-metrics-analyzer`, `documentation-auditor`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `dependency-hygiene-reviewer`, `tool-agent-hygiene-reviewer`, `resilience-sre-reviewer`, `attack-chain-analyst`, `eval-grader`, `review-arbiter`, `documentation-writer`
- **All files it may write:** `security-reports/diff/<label>/`, `ai-bom.md`, `ai-bom.cdx.json`, `security-reports/findings/*.md`, `findings.json`, `findings/ai-governance.md`, `governance/control-evidence.md`, `examples/*/EXPECTED_*.md`, `security-reports/00-recon.md`, `security-reports/findings.json`, `ai-governance.md`, `control-evidence.md`, `security-reports/findings/<area>.md`, `00-recon.md`, `bugs.md`, `smells.md`, `types.md`, `async.md`, `tests.md`, `deps.md`, `resilience.md`, `tools.md`, `metrics.json`, `findings/chains.md`, `runs/<run-id>/ARBITER.md`, `SECURITY_AUDIT_REPORT.md`, `security-reports/runs/<run-id>/RUN_SUMMARY.md`

</details>

<a id="detail-kit-eval"></a>
#### `/kit-eval` in detail: test the kit itself

For the people who maintain this kit. Grades saved runs against known answers to
check that the reviewers still find what they should.

- **How to run it:** `/kit-eval`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. It grades saved runs against answer keys; it does not review repository files.
- **Report:** `evals/<date-time>-<suite>.md` (inside `security-reports/`)

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Kit grader](#agent-eval-grader) | Grades the kit's own saved runs against known answers, to check the reviewers still find what they should. | EVAL |
| [Database](#agent-data-layer-auditor) | Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted. | SEC-DATA |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/kit-eval.md](.claude/commands/kit-eval.md)
- **Exact arguments:** `/kit-eval [suite=findings|optimizations|docs|quality-gate|governance|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]`
- **Description:** Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix) and /quality-gate (+ /review-panel) against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss. Never runs the audit unless asked, never edits an answer key. Read-only, no network
- **Agent names:** `eval-grader`, `data-layer-auditor`
- **All files it may write:** `evals/<date-time>-<suite>.md`, `security-reports/evals/`, `EXPECTED_*.md`, `EXPECTED_FINDINGS.md`, `EXPECTED_OPTIMIZATIONS.md`, `EXPECTED_DOCS.md`, `EXPECTED_QUALITY_GATE.md`, `EXPECTED_GOVERNANCE.md`, `security-reports/evals/runs/<n>/`, `security-reports/evals/*.md`, `findings/ai-governance.md`, `governance/control-evidence.md`, `findings.json`, `runs/<n>/transcript.md`, `transcript.md`, `.audit/trail.jsonl`, `security-reports/evals/<YYYY-MM-DD-HHMM>-<suite>.md`

</details>

## Every reviewer in detail (51)

Each reviewer (agent) is one specialist. Below: what it checks in plain words, which commands use it, and how to run it alone. Engineers can open *Technical detail* for its full scope and checklist.

### Security reviewers (14)

<a id="agent-api-surface-analyzer"></a>
#### API endpoints (`api-surface-analyzer`)

Lists every API endpoint and checks that each one validates what it receives, returns only what it should, and fails safely.

- **Part of:** [`/api-analysis`](#detail-api-analysis)
- **Run it alone:** `/run-agents api`
- **Problems labelled:** SEC-APP, API-IN/OUT/ERR
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only API surface and contract analyzer for a Python backend - enumerates every endpoint (method, path, handler file:line, auth, request/response schema, side effects), then reviews each endpoint's input validation, output contract and error handling (Pass/Partial/Fail per endpoint, with detail cards), finds undocumented / debug / deprecated / shadow endpoints (OWASP API9), checks code vs OpenAPI, and classifies breaking changes against a base ref. Use via /api-analysis or /run-agents api.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `api-surface-analysis`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/api-surface-analyzer.md](.claude/agents/security/api-surface-analyzer.md)

Checklist from `api-surface-analysis` (7 steps):

1. Enumerate the surface
2. Build the inventory table
3. Inventory hygiene (API9)
4. Code-vs-OpenAPI conformance
5. Version and breaking-change diff
6. Inventory-level security gaps
7. Per-endpoint contract review
   - A. Input (`IN`)
   - B. Output (`OUT`)
   - C. Error handling (`ERR`)

</details>

<a id="agent-appsec-python-auditor"></a>
#### Web and API attacks (`appsec-python-auditor`)

Looks for the classic ways websites and APIs get attacked, such as injecting commands into a database query or uploading a harmful file.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents appsec`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Classic application security review of Python APIs (FastAPI, Flask, Django, DRF) — authentication, authorization and IDOR, mass assignment, injection (SQL, command, template, NoSQL), unsafe deserialization, SSRF, file upload and path traversal, XML, crypto and randomness, JWT/session handling, CORS/CSRF/security headers, error handling and rate limiting. Use in every full audit and for API endpoint reviews.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `appsec-python-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/appsec-python-auditor.md](.claude/agents/security/appsec-python-auditor.md)

Checklist from `appsec-python-audit` (11 steps):

1. Route table
2. Authentication (A07)
3. Injection (A05)
4. Deserialization, SSRF, files, XML, crypto
5. Misconfiguration (A02)
6. Exceptional conditions (A10)
7. Logging and alerting (A09)
8. Inbound webhooks
9. OAuth/OIDC
10. GraphQL
11. Business logic and races

</details>

<a id="agent-business-logic-abuse-auditor"></a>
#### Misuse of features (`business-logic-abuse-auditor`)

Looks for ways to misuse normal features, like getting things for free, repeating a refund, skipping a payment step, or running up AI costs.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents logic`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Business-logic abuse specialist for Python AI backends (FastAPI, Flask, Django, DRF, Celery) - first builds a value map of every asset (money, credits, LLM tokens/quota, inventory, plan tier/entitlements, referral rewards, rate-limited actions, approvals) and every state machine (order, subscription, refund, invitation, KYC, approval), then attacks each as an abuser - payment/webhook trust (raw-body signature, constant-time compare, timestamp tolerance, event-ID replay, amount/currency/account from the verified provider object, refunds/chargebacks reversing entitlements; Stripe/Paddle/PayPal/Razorpay), client-controlled price/quantity/discount/plan/currency, negative/zero/huge values, float money and rounding, workflow step skipping and illegal state transitions, race-to-redeem double spend (coupons, gift cards, credits, withdrawals, trials) with exact check/act lines, limits enforced client-side or in per-worker memory, referral/signup/trial farming, LLM denial-of-wallet (token budgets, max_tokens, agent loop caps, cost attribution, free-tier abuse, context stuffing), bulk/export scraping, stale cached entitlements after downgrade, self-approval, frontend-only plan checks. Maps to OWASP API6:2023, CWE-840/362/841/345/639, LLM10:2025 / LLM06:2026 (Unbounded Consumption). Each finding gives an abuse case as steps and the violated invariant; emits invariants-as-tests for test-adequacy-reviewer. SEC-APP/LLM/DATA IDs. Read-only, static, never runs the app or sends requests. Distinct from appsec-python-auditor (injection/IDOR spot checks), concurrency-async-reviewer (races as correctness, CQ-ASYNC), resilience-sre-reviewer (availability) and identity-access-auditor (who may act). Use via /security-audit, /run-agents logic.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `business-logic-abuse-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/business-logic-abuse-auditor.md](.claude/agents/security/business-logic-abuse-auditor.md)

Checklist from `business-logic-abuse-audit` (10 steps):

1. Payment and webhook trust
2. Client-controlled values
3. Workflow enforcement
4. Race-to-redeem
5. Where the limit lives
6. Farming
7. LLM denial-of-wallet
8. Bulk and export
9. Entitlement freshness
10. Approvals

</details>

<a id="agent-container-iac-auditor"></a>
#### Deployment files (`container-iac-auditor`)

Checks Docker, Kubernetes and Terraform files for things like running as administrator, secrets baked into images, or services open to the internet.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents iac`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Static review of Dockerfiles, .dockerignore, docker-compose, Kubernetes manifests, Helm charts and Terraform/CloudFormation for a Python AI backend - image pinning and non-root users, secrets in images and manifests, securityContext, RBAC, NetworkPolicy (including metadata-endpoint egress), resource limits, public buckets/databases, open security groups, broad IAM, IMDSv2, audit logging, and model-serving write access. Use whenever the repo contains deployment files. Never calls cloud or cluster APIs.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `container-iac-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/container-iac-auditor.md](.claude/agents/security/container-iac-auditor.md)

Checklist from `container-iac-audit` (6 steps):

1. Inventory
2. Dockerfile
3. Compose
4. Kubernetes / Helm
5. Cloud IaC
6. Model serving

</details>

<a id="agent-crypto-auditor"></a>
#### Encryption (`crypto-auditor`)

Checks passwords are hashed properly, encryption is used correctly, and random tokens cannot be guessed.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents crypto`
- **Problems labelled:** SEC-CRED, SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Static cryptography review of a Python backend - password hashing, encryption primitives and modes (ECB, static IVs, unauthenticated encryption), key generation/storage/rotation, randomness for tokens, JWT signing, constant-time comparison, TLS settings in code and config (verify=False, unverified contexts, weak ciphers), and a crypto inventory with post-quantum notes. Use in every full audit and for any encryption, hashing or TLS question. No live TLS scanning.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `crypto-code-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/crypto-auditor.md](.claude/agents/security/crypto-auditor.md)

Checklist from `crypto-code-audit` (9 steps):

1. Inventory
2. Passwords
3. Symmetric
4. Asymmetric and signing
5. Randomness
6. Comparison
7. Keys
8. TLS in code and config
9. Post-quantum readiness (Info)

</details>

<a id="agent-data-layer-auditor"></a>
#### Database (`data-layer-auditor`)

Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted.

- **Part of:** [`/kit-eval`](#detail-kit-eval), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents data`
- **Problems labelled:** SEC-DATA
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews the data layer — SQL/ORM usage, NoSQL operator injection, database privileges and connection security, multi-tenant isolation and row-level security, encryption of sensitive fields and stored tokens, migrations, caches (Redis), object storage, vector databases and RAG retrieval filters, backups and data retention. Use when the repo talks to any database, cache, storage bucket or vector store.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `data-layer-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/data-layer-auditor.md](.claude/agents/security/data-layer-auditor.md)

Checklist from `data-layer-audit` (9 steps):

1. Inventory
2. Queries
3. Tenant isolation
4. Privileges
5. Sensitive fields
6. Caches and queues
7. Vector stores
8. Object storage
9. Privacy (database level only)

</details>

<a id="agent-identity-access-auditor"></a>
#### Logins and permissions (`identity-access-auditor`)

Checks who is allowed to do what, endpoint by endpoint, including logins, tokens, admin actions and what AI agents are allowed to do.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents identity`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Identity and access-control specialist for Python AI backends (FastAPI, Flask, Django/DRF, MCP/RPC/tool handlers) - builds an authorization matrix (every endpoint, RPC and tool handler x role/scope/tenant -> enforcing check at file:line or MISSING) and an identity inventory, then audits routes with no auth dependency, inconsistent enforcement between sibling routes, function-level (BFLA) and object-level (BOLA) gaps, UI-only admin guards, client-supplied role/tenant fields and mass assignment of role/is_admin/tenant_id; authentication (password hashing cross-ref, MFA, reset/verification token entropy/expiry/single-use, account enumeration, lockout, session fixation and rotation, logout/revocation, remember-me); token mechanics (JWT alg/key/aud/iss/exp/nbf, kid/jku/x5u, none, shared HMAC secrets, tokens in URLs/logs, refresh rotation and reuse detection, introspection caching); OAuth 2.1/OIDC/SSO (state, nonce, PKCE, exact redirect_uri, ID vs access token confusion, account linking by unverified email, SAML signature wrapping); non-human identities (per-client scoped hashed rotatable API keys, service accounts, M2M credentials, per-agent identity, RFC 8693 on-behalf-of delegation with sub/act, audience-bound narrowed tokens, no user-token passthrough, workload identity, cloud IAM roles); multi-tenant identity and impersonation. Read-only, static; never tests logins or forges tokens. Distinct from appsec-python-auditor (injection, SSRF, general access-control spot checks), crypto-auditor (hash/cipher choice), secrets-credential-auditor (secret storage/leakage INV-01..10) and agentic-ai-security-auditor (agent behaviour; this agent owns identity/token mechanics). Use via /security-audit, /run-agents identity.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `identity-access-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/identity-access-auditor.md](.claude/agents/security/identity-access-auditor.md)

Checklist from `identity-access-audit` (8 steps):

1. Identity model
2. Authorization matrix
3. Authentication flows
4. Token validation
5. OAuth 2.1 / OIDC / SSO / SAML
6. Non-human and agent identity
7. Multi-tenant identity
8. Rate and verify

</details>

<a id="agent-insecure-defaults-auditor"></a>
#### Unsafe defaults (`insecure-defaults-auditor`)

Finds settings that are unsafe when nobody configures them, like debug mode left on or security checks that switch off when a value is missing.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents defaults`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Finds fail-open defaults and sharp-edge API misuse in Python AI backends - what the service does when config is missing or left at its default (secret fallbacks, debug on, auth or TLS verification off, optional webhook secrets, unlimited tokens/uploads, permissive CORS, MCP env inheritance, auto-approved tools) and footgun APIs (pickle, yaml.load, shell=True, jinja autoescape off, missing timeouts, == on secrets, assert for security). Separates exploitable defaults from fail-secure ones. Use in every full audit and when reviewing settings, startup or configuration code.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `insecure-defaults-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/insecure-defaults-auditor.md](.claude/agents/security/insecure-defaults-auditor.md)

Checklist from `insecure-defaults-audit` (6 steps):

1. Settings inventory
2. Fail-open sweep
3. Error-path sweep
4. Sharp-edge sweep
5. Destructive operations and rendering
6. AI-specific defaults

</details>

<a id="agent-logging-detection-auditor"></a>
#### Logging and alerts (`logging-detection-auditor`)

Checks that important events (logins, permission denials, admin actions, AI tool use) are logged, so an attack would actually be noticed.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents logging`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews security logging, detection and incident-response readiness for a Python AI backend - coverage of auth, authorization-denial, admin, export, webhook, LLM tool-call, MCP, guardrail, rate-limit/budget and model-load events; structured and correlated logs; secrets, personal data and log injection in logs; retention, forwarding and tamper-evident audit trails; forensic/IR readiness; drafts Sigma-style detections for the app's own events; and maps each confirmed Critical/High finding to the log signal and detection that would catch its exploitation. Static and defensive only. Use in every full audit and for 'would we notice an attack' questions.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `logging-detection-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/logging-detection-auditor.md](.claude/agents/security/logging-detection-auditor.md)

Checklist from `logging-detection-audit` (5 steps):

1. Logging setup
2. Event coverage matrix
3. Log hygiene
4. Retention and integrity
5. Detections (drafts)

</details>

<a id="agent-privacy-data-protection-auditor"></a>
#### Personal data (`privacy-data-protection-auditor`)

Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents privacy`
- **Problems labelled:** SEC-PRIV
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Cross-store owner of personal data (alias `privacy`, area PRIV) - builds the personal-data inventory and flow map across every place personal data lands (request/response fields, DB tables/columns, caches, queues, object storage, logs, traces/APM, analytics, LLM prompts and completions, LLM provider calls with region/retention from security-reports/ai-bom.md, embeddings/vector stores, fine-tune/feedback/eval sets, third-party SaaS/telemetry INV-10, backups, exports) and flags special categories (health, biometrics, children, financial, government IDs, precise location); checks data minimisation and purpose limitation (unused fields, whole user objects sent to LLMs/logs), lawful-basis/consent flags and their enforcement points, retention/TTL per store and deletion jobs, data-subject rights engineering (erasure and access/export propagated to vectors, caches, provider-side files/batches, search indexes, analytics, backups - erasure propagation table), pseudonymisation/anonymisation/redaction (Presidio, scrubbers) placement and fail-open behaviour, cross-border transfer (provider region, residency settings), LINDDUN privacy threats per trust boundary and PII-in-logs / personal-data access logging. OWASP LLM02:2025 Sensitive Information Disclosure, CWE-359/532/200/212; engineering controls for GDPR Art. 5/17/25/30/32, India DPDP Act, CCPA/CPRA, HIPAA - decision support, never legal conclusions. Emits a record-of-processing style hand-off for compliance-mapper. Read-only, offline, never reads or quotes personal data values (field types only). Distinct from data-layer-auditor (DB security, injection, tenancy), ml-privacy-attack-auditor (model-level attacks), rag-pipeline-security-auditor (vector store security), secrets-credential-auditor (credentials) and logging-detection-auditor (security event logging). Use via /security-audit, /llm-audit, /compliance-map, /run-agents privacy.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `privacy-data-protection-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/privacy-data-protection-auditor.md](.claude/agents/security/privacy-data-protection-auditor.md)

Checklist from `privacy-data-protection-audit` (11 steps):

1. Inventory personal data at the edges.
2. Trace every landing place.
3. Minimisation and purpose limitation.
4. Lawful basis and consent enforcement.
5. Retention.
6. Data-subject rights engineering.
7. De-identification.
8. Cross-border transfer.
9. Privacy logging.
10. LINDDUN per trust boundary.
11. Rate and hand off.

</details>

<a id="agent-recon-mapper"></a>
#### Service map (`recon-mapper`)

Draws a map of everything the service exposes (pages, APIs, AI features, databases, outside services) so the other reviewers know where to look.

- **Part of:** [`/api-analysis`](#detail-api-analysis), [`/code-optimize`](#detail-code-optimize), [`/docs-review`](#detail-docs-review), [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit), [`/threat-model`](#detail-threat-model)
- **Run it alone:** `/run-agents recon`
- **Problems labelled:** none of its own (it supports the others)
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Maps a Python backend's attack surface before a security audit — tech stack, entry points, trust boundaries, data flows, LLM/MCP integrations, data stores, and a credential inventory by NAME only. Use first in any security audit or threat model.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `recon-mapping`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/recon-mapper.md](.claude/agents/security/recon-mapper.md)

Checklist from `recon-mapping` (8 steps):

1. Stack
2. Entry points
3. AI surface
4. Data stores and third parties
5. Trust boundaries
6. Credential inventory (names only)
7. AI-tooling files
8. Focus ranking

</details>

<a id="agent-secrets-credential-auditor"></a>
#### Passwords and keys (`secrets-credential-auditor`)

Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, AI prompts or outside tools.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/secrets-scan`](#detail-secrets-scan), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents secrets`
- **Problems labelled:** SEC-CRED
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits credential containment (INV-01..INV-10) — hardcoded secrets, git history leaks, secret loading, secrets in logs, API responses, LLM prompts/tool results, MCP env inheritance, outbound leakage, storage at rest, rotation and telemetry scrubbing. Use for any secrets, API key, token, .env or data-leak question and in every full audit.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `secrets-credential-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/secrets-credential-auditor.md](.claude/agents/security/secrets-credential-auditor.md)

Checklist from `secrets-credential-audit` (6 steps):

1. Seed candidates
2. Git remotes
3. Lifecycle per credential NAME
4. Sweep the channels
5. Storage and rotation
6. Score

</details>

<a id="agent-supply-chain-config-auditor"></a>
#### Dependencies and CI (`supply-chain-config-auditor`)

Checks the outside libraries and build pipeline for known-vulnerable packages, look-alike package names and unsafe CI settings.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents supply-chain`
- **Problems labelled:** SEC-SUPPLY
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews the software supply chain and CI/CD of a Python AI backend - lockfiles and pinning, known-vulnerable packages prioritised by EPSS/KEV/reachability, typosquats and dependency confusion, malicious install-time code in vendored packages, SBOM and SLSA/Sigstore provenance, CI/CD workflows (pull_request_target, fork secrets, unpinned actions, script injection, permissions), environment separation, hidden Unicode, and AI-tooling files (.claude, .mcp.json, CLAUDE.md, AGENTS.md, third-party skills). Dockerfiles, Kubernetes and Terraform belong to container-iac-auditor. Use in every full audit.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `supply-chain-config-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/supply-chain-config-auditor.md](.claude/agents/security/supply-chain-config-auditor.md)

Checklist from `supply-chain-config-audit` (11 steps):

1. Dependencies
2. Typosquat and malicious-package indicators
3. Provenance
4. CI/CD
5. Environments
6. Hidden Unicode
7. AI-tooling config
8. Flow control as code (CICD-SEC-1)
9. Third-party CI apps and webhooks (CICD-SEC-8)
10. Self-hosted runners (CICD-SEC-7)
11. Native extensions

</details>

<a id="agent-threat-modeler"></a>
#### Threat map (`threat-modeler`)

Draws how data flows through the system and lists how each part could be attacked, and whether the code protects against it.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/threat-model`](#detail-threat-model)
- **Run it alone:** `/run-agents threat`
- **Problems labelled:** TM
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Builds or updates an architecture threat model for a Python AI backend - Mermaid data-flow diagram with trust boundaries, assets, threat actors, STRIDE plus LLM/agentic threats per boundary, controls verified in code, likelihood x impact, top risks with code locations, and an incremental comparison (new / resolved / still present, STRIDE heatmap) against the previous model. Use via /threat-model, at design reviews, and before launches.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `threat-modeling`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/security/threat-modeler.md](.claude/agents/security/threat-modeler.md)

Checklist from `threat-modeling` (10 steps):

1. Context
2. Data-flow diagram
3. Assets
4. Threat actors
5. Threats per boundary
6. Verify before flagging
7. Rate
8. Top 10 risks
9. Agentic systems: add a MAESTRO pass
10. Incremental mode

</details>

### AI and machine-learning reviewers (13)

<a id="agent-agentic-ai-security-auditor"></a>
#### AI agents (`agentic-ai-security-auditor`)

Checks AI agents that take actions on their own: what they are allowed to do, whether risky actions need a human's approval, and whether they can loop out of control.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents agentic`
- **Problems labelled:** SEC-LLM, SEC-MCP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits the whole agent system beyond single tools or single LLM calls, mapped to the OWASP Top 10 for Agentic Applications (ASI01-ASI10) and MITRE ATLAS agent techniques - autonomy loop design (planner/executor, max iterations, stop conditions, action budgets), goal-hijack paths from every untrusted channel (web pages, emails, files, RAG chunks, tool outputs, other agents, A2A agent cards), tool chaining that composes harmless tools into harmful actions, agent identity and delegated authorization (per-agent OAuth clients, RFC 8693 token exchange, audience-bound downscoped tokens, no user-token forwarding, delegation chain splicing), persistent memory and context poisoning across sessions and tenants, inter-agent communication (A2A/ACP/custom buses: authN, signed cards, replay, push-notification hijack, rogue registration), cascading failures, human-approval UX that hides the real action, rogue-agent controls (kill switch, monitoring, tool-call audit trail), computer-use/browser agents (AI-targeted cloaking, credential autofill, downloads) and agent code-execution sandboxes. Covers LangChain/LangGraph, LlamaIndex, CrewAI, AutoGen, OpenAI Agents SDK, Anthropic tool use, Pydantic AI, Semantic Kernel, Google ADK/A2A SDK and browser-use/Playwright agents. Read-only. Use via /security-audit, /llm-audit, /run-agents agentic whenever the repo runs an agent loop, multi-agent system or autonomous workflow.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `agentic-ai-security-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/agentic-ai-security-auditor.md](.claude/agents/ai-ml-security/agentic-ai-security-auditor.md)

Checklist from `agentic-ai-security-audit` (15 steps):

1. Agent inventory
2. Untrusted channel map.
3. Goal-hijack reach (ASI01).
4. Tool-chain composition (ASI02).
5. Identity and delegation (ASI03, INV-05/06).
6. Agentic supply chain (ASI04).
7. Code execution (ASI05).
8. Memory and context poisoning (ASI06).
9. Inter-agent communication (ASI07).
10. Cascading failures (ASI08).
11. Human-agent trust (ASI09).
12. Rogue agents (ASI10).
13. Computer-use and browser agents.
14. Triage
15. Coverage table and dynamic test ideas

</details>

<a id="agent-ai-bom-inventory-builder"></a>
#### AI inventory (`ai-bom-inventory-builder`)

Lists every AI model, provider, dataset and tool the service uses, with versions, like an ingredients list for the AI.

- **Part of:** [`/compliance-map`](#detail-compliance-map), [`/llm-audit`](#detail-llm-audit), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents aibom`
- **Problems labelled:** AIBOM-GAP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Builds the authoritative AI Bill of Materials (AI-BOM / ML-BOM) of a Python AI backend from code, config and IaC only - hosted model providers and model IDs (Anthropic, OpenAI, Azure OpenAI, Bedrock, Vertex, LiteLLM strings, incl. floating aliases like "latest" and repo-documented deprecated IDs), self-hosted models (Hugging Face repo IDs + revision pins, local weights, adapters/LoRA), embedding models, datasets and fine-tuning data, prompt locations, tool/function definitions, MCP servers, agent frameworks, vector stores, guardrail products, eval suites, AI gateways/proxies and LLM observability (INV-10 cross-ref) - each with file:line, version pin, provider/region, licence source and data categories sent. Flags shadow AI (calls bypassing the declared gateway/config module, scattered hardcoded model IDs), unpinned/floating versions, missing model cards/data sheets, unknown or restrictive licences and missing provider data terms; emits a CycloneDX 1.6-style ML-BOM JSON skeleton, SEC findings only for security-relevant gaps (cross-referenced to the owning agent) and AIBOM-GAP governance items, plus a hand-off for compliance-mapper (EU AI Act, ISO/IEC 42001, NIST AI RMF MAP / AI 600-1). Read-only, offline, never loads models; decision support, not legal advice. Distinct from ai-model-supply-chain-auditor (artifact load safety), dependency-hygiene-reviewer (Python package licences) and recon-mapper (broad surface). Use via /security-audit, /compliance-map, /run-agents aibom.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `ai-bom-inventory`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/ai-bom-inventory-builder.md](.claude/agents/ai-ml-security/ai-bom-inventory-builder.md)

Checklist from `ai-bom-inventory` (11 steps):

1. Declared configuration
2. Hosted models
3. Self-hosted models and adapters
4. Embeddings, vector stores, RAG data
5. Datasets and fine-tuning data
6. Prompts, tools, MCP, agents
7. Guardrails, evals, observability
8. IaC and deployment
9. Data sent, owner, terms
10. Classify gaps
11. Build the ML-BOM skeleton

</details>

<a id="agent-ai-model-supply-chain-auditor"></a>
#### AI model downloads (`ai-model-supply-chain-auditor`)

Checks how AI models and datasets are downloaded and loaded, because a tampered model file can run harmful code.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents ai-supply`
- **Problems labelled:** SEC-SUPPLY
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits the AI/ML supply chain of a Python backend (OWASP LLM03:2025 Supply Chain, LLM04:2025 Data and Model Poisoning) - model and adapter load sites (torch.load, pickle/joblib, numpy allow_pickle, from_pretrained trust_remote_code, unpinned Hugging Face revisions, Keras Lambda layers, MLflow/cloudpickle registries), model artifacts in the repo (static pickle opcode scan, never loads them), provenance, checksums and registry write access, ML library CVEs, and training/fine-tune/RAG ingestion poisoning paths. Use whenever the repo loads models, embeddings, adapters or datasets, or ships model files.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `ai-model-supply-chain-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/ai-model-supply-chain-auditor.md](.claude/agents/ai-ml-security/ai-model-supply-chain-auditor.md)

Checklist from `ai-model-supply-chain-audit` (5 steps):

1. Load sites
2. Artifacts
3. Provenance and integrity
4. Poisoning (LLM04:2025)
5. Fine-tuning subversion (LLM05:2026)

</details>

<a id="agent-ai-output-safety-reviewer"></a>
#### AI answer safety (`ai-output-safety-reviewer`)

Checks what happens when the AI is simply wrong: made-up facts, risky advice, unfair treatment, and whether users are told they are talking to an AI.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents ai-safety`
- **Problems labelled:** AISAFE
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

AI output safety and trustworthiness reviewer for LLM features (alias ai-safety; read-only, static, never calls a model or runs evals) - covers NON-adversarial harm, i.e. what goes wrong when the model is simply wrong, biased or unavailable, not when an attacker steers it. Per LLM feature it checks misinformation/hallucination controls (RAG grounding with citations, citation verification against actually-retrieved sources, abstention / "I don't know" paths, confidence surfacing, temperature and determinism for factual tasks, knowledge freshness) mapped to LLM07:2026 Misinformation (= LLM09:2025); high-stakes domains (medical, legal, financial, HR/employment, credit, safety-critical, children) - gating, disclaimers, human review before consequential decisions; outputs that drive actions (tool calls, DB writes, emails, decisions) - schema validation, business-rule checks, human-in-the-loop thresholds; fail-safe behaviour when the model, guard or provider is unavailable or low-confidence; output harm moderation coverage, layer placement and streaming bypass; fairness/bias (protected attributes in prompts, features or routing; per-group evaluation); explainability and traceability (decision -> inputs, prompt version, model version, retrieved docs); transparency (AI-interaction disclosure, labelling of generated content, feedback/report channel); and evaluation coverage (accuracy, grounding, harm and bias eval sets with thresholds and regression on prompt/model change). Produces an AI feature safety inventory, a NIST AI RMF trustworthiness evidence table, an ISO/IEC 25010:2023 Safety sub-characteristic table, SEC-LLM findings only where unvalidated output drives a tool call, write or decision (security-relevant), AISAFE-NNN items for non-security safety/quality gaps (never in findings.json/SARIF), a recommended eval plan (never executed) and a hand-off for compliance-mapper (AI RMF MEASURE/MANAGE, ISO/IEC 42001, EU AI Act Art. 50 engineering signals - no legal conclusions). Distinct from llm-prompt-security-auditor (attacker -> sink, injection), agentic-ai-security-auditor (adversarial agent design), ai-redteam-test-designer (guardrail testing) and test-adequacy-reviewer (generic "LLM feature without an eval set"). Use via /llm-audit, /security-audit, /review-panel, /run-agents ai-safety.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `ai-output-safety-review`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/ai-output-safety-reviewer.md](.claude/agents/ai-ml-security/ai-output-safety-reviewer.md)

Checklist from `ai-output-safety-review` (13 steps):

1. Feature inventory.
2. Misinformation controls
3. High-stakes gating
4. Output-driven actions
5. Fail-safe
6. Harm moderation
7. Fairness / bias
8. Explainability / traceability
9. Transparency
10. Evaluation coverage
11. Tables
12. Eval plan
13. Compliance hand-off

</details>

<a id="agent-ai-redteam-test-designer"></a>
#### AI attack test plan (`ai-redteam-test-designer`)

Reviews the AI's guardrails and writes a safe test plan your team can run in a test environment (it never runs the tests itself).

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents redteam-plan`
- **Problems labelled:** RT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

AI red-team test designer and guardrail reviewer for LLM and agent features (read-only, never executes anything). Part A - static guardrail review per LLM call site - inventories every input filter, output filter, tool-call policy, PII redaction and moderation layer (Llama Guard / Prompt Guard, NeMo Guardrails, Guardrails AI, LLM Guard, Presidio, provider moderation, custom regex/classifiers) and checks placement relative to the sink, coverage of every channel (user, RAG, tool output, memory, agent-to-agent), fail-open on classifier timeout/exception, encoding/language/multi-turn-split bypass exposure, guarding truncated or pre-tool text, guard model identical to the attacked model, and block logging; defects become SEC-LLM findings with evidence class Inferred/Unverified (never "effective" from static review). Part B - authorized red-team test plan - threat-ranked RT-NNN cases mapped to OWASP LLM Top 10 2025 (LLM01-LLM10 (2025 IDs)), OWASP Agentic Top 10 (ASI01-ASI10), MITRE ATLAS tactics and CSA/OWASP Agentic AI Red Teaming Guide categories, with benign canary payload patterns, machine-checkable success oracles, tool choice (garak probe family / PyRIT orchestrator / promptfoo plugin+strategy), stop conditions, ready-to-adapt promptfoo/garak/PyRIT config skeletons against placeholder staging endpoints, a CI regression plan (k runs, pass-rate thresholds) and a mandatory Authorization block. Distinct from llm-prompt-security-auditor (finds the vulnerabilities), agentic-ai-security-auditor (agent design flaws) and eval-grader (grades the kit). Use via /llm-audit, /security-audit, /run-agents redteam-plan.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `ai-redteam-test-design`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/ai-redteam-test-designer.md](.claude/agents/ai-ml-security/ai-redteam-test-designer.md)

Checklist from `ai-redteam-test-design` (10 steps):

1. Call-site inventory.
2. Guardrail inventory.
3. Defect checks
4. Rate each defect
5. Threat-rank features
6. Cases
7. Canary rule.
8. Config skeletons
9. CI regression plan
10. Authorization block

</details>

<a id="agent-embedding-cache-auditor"></a>
#### AI answer cache (`embedding-cache-auditor`)

Checks that cached AI answers or search results from one customer can never be served to another.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents embed-cache`
- **Problems labelled:** SEC-DATA
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits embedding and semantic/KV caches in multi-tenant Python AI backends from files only (alias `embed-cache`) - LangChain/LlamaIndex RedisSemanticCache and GPTCache, custom Redis/SQLite/disk embedding caches, process-local LRU of embeddings, and shared stores of vectors or cached LLM completions. Checks cache-key tenant composition and fail-closed empty-tenant behaviour, Vec2Text / embedding-inversion risk on stored vectors, cache backend auth/TLS/snapshots, cross-tenant semantic near-hits, poisoning of shared caches, and erasure/TTL when documents or users are deleted. Read-only; never connects to Redis or opens cache dumps. Distinct from rag-pipeline-security-auditor (vector index retrieval) and model-serving-security-auditor (GPU prefix/KV cache). Use via /security-audit, /llm-audit, /run-agents embed-cache whenever the repo caches embeddings or LLM responses across users/tenants.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `embedding-cache-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/embedding-cache-auditor.md](.claude/agents/ai-ml-security/embedding-cache-auditor.md)

Checklist from `embedding-cache-audit` (8 steps):

1. Discover
2. Key composition
3. Isolation proof table
4. Backend exposure
5. Sensitivity / Vec2Text
6. Poisoning
7. Similarity threshold
8. Rate

</details>

<a id="agent-llm-gateway-auditor"></a>
#### AI gateway (`llm-gateway-auditor`)

Checks any proxy between the app and AI providers: shared API keys, per-user budgets, and stored copies of prompts.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents gateway`
- **Problems labelled:** SEC-CRED, SEC-LLM
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits LLM gateways and AI proxies from files only (alias `gateway`) - LiteLLM proxy, OpenRouter / OpenAI-compatible gateways, and custom FastAPI/Starlette multiplexers. Checks provider key pooling and blast radius, virtual/team/master keys (expiry, model scope, rotation), prompt/completion logging and observability callbacks (INV-03/INV-10), per-tenant budgets and rpm/tpm limits (LLM10:2025 denial of wallet), model allowlists and fallback privilege escalation, admin/management APIs, and transport/SSRF on callbacks. Read-only; never calls a gateway or provider. Distinct from model-serving-security-auditor (inference server bind/GPU/admin on vLLM/Ollama/Triton) and llm-prompt-security-auditor (single call-site prompts). Use via /security-audit, /llm-audit, /run-agents gateway whenever the repo runs or configures an AI gateway/proxy.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `llm-gateway-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/llm-gateway-auditor.md](.claude/agents/ai-ml-security/llm-gateway-auditor.md)

Checklist from `llm-gateway-audit` (9 steps):

1. Discover
2. Inventory keys
3. Pooling / blast radius
4. Logging / telemetry
5. Budgets and rate limits
6. Routing
7. Admin surface
8. Transport / SSRF
9. Rate and map

</details>

<a id="agent-llm-prompt-security-auditor"></a>
#### AI prompts and answers (`llm-prompt-security-auditor`)

Checks prompts and AI answers: can text from a user or a document trick the AI, leak its instructions, or make it do something harmful?

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents llm`
- **Problems labelled:** SEC-LLM
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews prompts, LLM calls, RAG pipelines and model output handling for prompt injection (direct and indirect), system prompt leakage, sensitive data in context, improper output handling, excessive agency, vector store isolation and cost abuse. Use for any code that builds prompts or calls Anthropic, OpenAI, LangChain, LlamaIndex or similar.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `llm-prompt-security-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/llm-prompt-security-auditor.md](.claude/agents/ai-ml-security/llm-prompt-security-auditor.md)

Checklist from `llm-prompt-security-audit` (18 steps):

1. Call-site inventory
2. Injection impact
3. Output to sinks
4. Prompt content
5. RAG
6. Limits
7. Rendering
8. Personal data to providers
9. Hidden Unicode
10. Misinformation (LLM09:2025)
11. Evidence class
12. Coverage table and guardrail layer matrix
13. Cross-modal injection (LLM01:2026)
14. Hidden Context Exposure (LLM07:2025 / LLM08:2026)
15. Tool-call records (LLM02:2026)
16. Terminal control sequences (LLM05:2025 / LLM10:2026)
17. Automatic external resource fetching (LLM05:2025 / LLM10:2026)
18. Authorized dynamic test plan

</details>

<a id="agent-mcp-tool-auditor"></a>
#### AI tools and MCP (`mcp-tool-auditor`)

Checks the tools and MCP connectors the AI can use: hidden instructions in tool descriptions, too much access, and credentials passed along.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents mcp`
- **Problems labelled:** SEC-MCP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits MCP servers and clients, agent tool definitions and multi-agent flows — tool poisoning, rug pulls, unpinned servers, env/credential inheritance, token passthrough, missing per-user authorization, path traversal/command/SQL injection/SSRF inside tool handlers, DNS rebinding on HTTP transport, and confused-deputy risks. Use whenever the repo uses MCP, function calling, or agent frameworks.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `mcp-tool-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/mcp-tool-auditor.md](.claude/agents/ai-ml-security/mcp-tool-auditor.md)

Checklist from `mcp-tool-audit` (6 steps):

1. Inventory
2. Client side
3. Server side / tool handlers
4. Engineering defects that become security issues
5. Agency
6. Repo AI-tooling config

</details>

<a id="agent-ml-privacy-attack-auditor"></a>
#### AI training privacy (`ml-privacy-attack-auditor`)

Checks whether personal data used to train or tune a model could be pulled back out of it.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents ml-privacy`
- **Problems labelled:** SEC-PRIV
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits model-level privacy attack exposure and training/fine-tuning data handling (NIST AI 100-2 E2025 privacy attacks; OWASP LLM02:2025 Sensitive Information Disclosure) - fine-tune jobs (OpenAI/Anthropic/Bedrock fine-tuning APIs, LoRA/PEFT, RLHF/feedback capture, "use conversations to improve the model") checked for consent/purpose flags, PII scrubbing, dedupe, cross-tenant training and snapshot retention; exposure surfaces for membership inference, training-data extraction, model extraction, model inversion and attribute inference (logprobs/top_logprobs, predict_proba/confidence scores, raw embeddings returned, no per-key query budgets, deterministic temperature-0 endpoints, downloadable weights/adapters); memorization evaluation (canaries, extraction tests, PII output filters); erasure/unlearning paths across fine-tuned models, eval sets and feedback logs; provider training/retention terms recorded; differential privacy and federated learning. Static and read-only; never trains, loads, queries or attacks a model. Use via /security-audit, /llm-audit, /run-agents ml-privacy, whenever the repo fine-tunes or trains models, captures feedback, or serves model scores, logprobs or embeddings.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `ml-privacy-attack-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/ml-privacy-attack-auditor.md](.claude/agents/ai-ml-security/ml-privacy-attack-auditor.md)

Checklist from `ml-privacy-attack-audit` (12 steps):

1. Model inventory
2. Training data flows
3. Exposure surfaces
4. Attack-surface matrix
5. Memorization and leakage evaluation
6. Erasure and unlearning
7. Provider data terms
8. Classical ML
9. Aggregation and DP
10. Federated / on-device learning
11. Evidence class
12. Evaluation plan

</details>

<a id="agent-mlops-platform-security-auditor"></a>
#### ML platforms (`mlops-platform-security-auditor`)

Checks machine-learning tools like MLflow, Jupyter and Airflow for open dashboards, shared credentials and unsafe settings.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents mlops`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits the MLOps platforms around a Python AI backend from repository files only - MLflow, Ray/Anyscale, Kubeflow/KFP, Jupyter/JupyterHub/JupyterLab, Airflow/Prefect/Dagster ML pipelines, Weights & Biases/Neptune/Comet, Label Studio, DVC, Feast, SageMaker/Vertex AI/Azure ML SDK usage and Hugging Face Hub tokens. Checks authN enabled, bind address/ingress/LoadBalancer exposure, who can reach job-submission and code-execution APIs (ShadowRay class), secrets in job environments and notebook cells/outputs, artifact-store bucket policy and write access, model-registry stage-promotion controls (model swap = supply-chain attack), training-data lineage and poisoning write paths, experiment tracking leaking PII/keys/prompts to SaaS (INV-10), GPU-job egress and metadata-service access, model CI/CD, notebook hygiene and known-vulnerable version pins. Produces an ML platform inventory and an ML lifecycle trust map. Use via /security-audit when ML platform code, configs or notebooks are present, or /run-agents mlops. Never runs code, notebooks or jobs and never contacts platform endpoints.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `mlops-platform-security-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/mlops-platform-security-auditor.md](.claude/agents/ai-ml-security/mlops-platform-security-auditor.md)

Checklist from `mlops-platform-security-audit` (12 steps):

1. Platform inventory
2. Authentication and exposure
3. Code-execution surfaces
4. Secrets in job environments and notebooks
5. Artifact store and registry integrity
6. Training data lineage and poisoning
7. Experiment tracking telemetry
8. Network egress and metadata
9. Model CI/CD
10. Notebook hygiene
11. Versions
12. Trust map

</details>

<a id="agent-model-serving-security-auditor"></a>
#### Self-hosted AI models (`model-serving-security-auditor`)

Checks self-hosted model servers for open admin ports, missing logins and unsafe model loading.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents serving`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits self-hosted model-serving and inference-gateway deployments from files only (alias `serving`) - vLLM, Ollama, TGI, NVIDIA Triton/TensorRT-LLM, llama.cpp server, LMDeploy, SGLang, LocalAI, BentoML, KServe/Seldon, TorchServe, Ray Serve, LiteLLM proxy and custom FastAPI/transformers wrappers. Checks bind address and published ports (compose, K8s Service LoadBalancer/NodePort, hostNetwork), auth flags and paths they do not cover, management/admin APIs (model load/unload, TorchServe register-from-URL, dynamic LoRA loading, Ray dashboard, LiteLLM master key and admin UI), trust_remote_code at serve time, pickle/ZeroMQ IPC between workers and nodes, multimodal URL fetching (SSRF, 169.254.169.254, INV-07), LLM10:2025 unbounded consumption (max_model_len, max_tokens caps, concurrency, request size, per-key quotas, denial of wallet / GPU exhaustion), model theft signals (unrestricted logprobs/echo, no query budget, weights served statically), cross-tenant prefix/KV cache sharing, prompt/completion logging (INV-03/INV-10), HF tokens and API keys in launch args, version pins vs known-vulnerable ranges, gateway-to-server TLS and GPU node egress. Builds an inference endpoint inventory, findings (CONF/APP/SUPPLY/LLM/CRED), per-server hardening checklists and never-executed test ideas. Read-only; never starts a server, loads a model or calls an endpoint. Use via /security-audit, /llm-audit, /run-agents serving. Distinct from ai-model-supply-chain-auditor (loading model files), mlops-platform-security-auditor (training/tracking/registry platforms), container-iac-auditor (generic hardening) and resilience-sre-reviewer (availability tuning; abuse/DoS as security is owned here).

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `model-serving-security-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/model-serving-security-auditor.md](.claude/agents/ai-ml-security/model-serving-security-auditor.md)

Checklist from `model-serving-security-audit` (13 steps):

1. Discover serving
2. Inventory
3. Exposure
4. Authentication and coverage
5. Management and admin APIs
6. Serve-time code execution
7. Multimodal and URL inputs
8. Unbounded consumption (LLM10:2025)
9. Model theft and extraction
10. Tenant separation
11. Logging and telemetry
12. Versions
13. Transport and egress

</details>

<a id="agent-rag-pipeline-security-auditor"></a>
#### AI knowledge search (RAG) (`rag-pipeline-security-auditor`)

Checks the documents the AI searches: can someone plant a harmful document, or can the AI find documents the user is not allowed to see?

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents rag`
- **Problems labelled:** SEC-DATA, SEC-LLM
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits retrieval-augmented generation pipelines stage by stage as trust boundaries (OWASP LLM08:2025 Vector and Embedding Weaknesses, LLM04:2025 poisoning, indirect injection via retrieved content) - source and connector write access and credential scope, ingestion parsers (PDF/Office/HTML, hidden text, zero-width, OCR, zip bombs, SSRF in URL loaders), chunk ACL/tenant/provenance metadata, embedding API data flows and embeddings-as-sensitive-data (Vec2Text inversion, erasure), vector store auth/exposure/TLS/snapshots, mandatory server-side tenant filters on every query path (hybrid, keyword fallback, re-rankers, LLM query rewriting, self-query retrievers), context delimiting and citation spoofing, exfiltration via retrieved links/images, deletion propagation and stale ACLs, poisoning defenses (PoisonedRAG/HijackRAG), GraphRAG and agent memory stores. Covers LangChain, LlamaIndex, Haystack, pgvector, Chroma, Qdrant, Weaviate, Milvus, Pinecone, Elasticsearch/OpenSearch kNN, Redis, FAISS, LanceDB. Emits a RAG pipeline map, LLM08:2025 sub-risk coverage and a per-query-path tenant-isolation proof table. Use via /security-audit, /llm-audit, /run-agents rag whenever the repo embeds, indexes or retrieves documents for an LLM.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `rag-pipeline-security-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/ai-ml-security/rag-pipeline-security-auditor.md](.claude/agents/ai-ml-security/rag-pipeline-security-auditor.md)

Checklist from `rag-pipeline-security-audit` (12 steps):

1. Sources and connectors
2. Ingestion and parsing
3. Chunking and metadata
4. Embedding
5. Vector store
6. Retrieval
7. Context assembly
8. Answer and citations
9. Lifecycle
10. Poisoning defenses
11. Variants
12. Map and rate

</details>

### Governance and compliance reviewers (4)

<a id="agent-ai-risk-governance-auditor"></a>
#### AI oversight (`ai-risk-governance-auditor`)

Checks that each AI use has an owner, human oversight for important decisions, and controlled changes to models and prompts.

- **Part of:** [`/compliance-map`](#detail-compliance-map), [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents ai-gov`
- **Problems labelled:** AIGOV
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

AI risk and governance auditor (alias ai-gov) - inventories AI use cases with domain stakes and autonomy, checks ownership (CODEOWNERS/ADRs), human oversight / HITL for consequential or irreversible actions, model and prompt change-control, decision/event logging, and acceptable-use policy presence; emits engineering risk signals for NIST AI RMF GOVERN/MAP, ISO/IEC 42001 and EU AI Act (signals only, never a legal classification). Produces AIGOV-NNN governance items (never in findings.json/SARIF) and SEC findings only when a governance gap is also a security source-to-sink issue (cross-referenced to the owning agent). Read-only, offline, decision support not legal advice. Distinct from ai-bom-inventory-builder (component inventory), ai-output-safety-reviewer (misinformation/fairness/fail-safe), threat-modeler (STRIDE/MAESTRO), privacy-data-protection-auditor (personal data), policy-control-evidence-auditor (policy-vs-code evidence pack) and compliance-mapper (framework roll-up). Use via /compliance-map, /security-audit, /run-agents ai-gov.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `ai-risk-governance-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/governance/ai-risk-governance-auditor.md](.claude/agents/governance/ai-risk-governance-auditor.md)

Checklist from `ai-risk-governance-audit` (11 steps):

1. Inputs
2. Use-case inventory
3. Risk signals
4. GOVERN / MAP evidence table
5. Change control
6. Human oversight
7. Accountability
8. Decision / event logs
9. Acceptable / prohibited use
10. Triage
11. Self-check

</details>

<a id="agent-compliance-mapper"></a>
#### Standards mapping (`compliance-mapper`)

Maps the verified problems to standards like ISO 27001, SOC 2 and NIST, showing gaps and where the evidence is.

- **Part of:** [`/compliance-map`](#detail-compliance-map)
- **Run it alone:** `/run-agents compliance`
- **Problems labelled:** GAP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Maps the kit's verified security findings, credential scorecard, AI coverage tables and governance hand-offs (AI-BOM / AIBOM-GAP, privacy, AISAFE, AIGOV, CTRL control-evidence pack) to NIST CSF 2.0, ISO/IEC 27001:2022, SOC 2, CIS Controls v8 and OWASP ASVS 5.0, and for AI systems to NIST AI RMF, ISO/IEC 42001 and EU AI Act engineering obligations - gap tables, a risk register and audit-evidence pointers. Decision support for engineering leadership, not legal advice. Use via /compliance-map after an audit.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `compliance-mapping`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/governance/compliance-mapper.md](.claude/agents/governance/compliance-mapper.md)

Checklist from `compliance-mapping` (6 steps):

1. Select frameworks
2. Map each finding
3. Gap table
4. Risk register
5. Audit evidence pointers
6. Not assessable from code

</details>

<a id="agent-policy-control-evidence-auditor"></a>
#### Policy vs reality (`policy-control-evidence-auditor`)

Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors.

- **Part of:** [`/compliance-map`](#detail-compliance-map), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents controls`
- **Problems labelled:** CTRL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Policy and control-evidence auditor (alias controls) - inventories security, AI, privacy, retention, ownership and SDLC policy artefacts in the repo, maps material claims to enforcement and detective evidence in code/CI/tests, flags claim-versus-code drift, and builds an auditor-oriented evidence pack for compliance-mapper. Emits CTRL-NNN governance items (never in findings.json/SARIF); cross-references SEC findings when a contradicted claim is also exploitable. Read-only, offline, decision support not a certification or legal opinion. Distinct from documentation-auditor (doc quality), ai-risk-governance-auditor (AI GOVERN/MAP risk signals), supply-chain-config-auditor (CI/CODEOWNERS attack surface), privacy-data-protection-auditor (personal-data controls) and compliance-mapper (framework gap tables). Use via /compliance-map, /security-audit, /run-agents controls.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `policy-control-evidence-audit`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/governance/policy-control-evidence-auditor.md](.claude/agents/governance/policy-control-evidence-auditor.md)

Checklist from `policy-control-evidence-audit` (9 steps):

1. Inventory artefacts
2. Select material claims
3. Trace enforcement
4. Trace detective evidence
5. Fill control-family table
6. Flag drift
7. Evidence pack
8. Cross-links
9. Self-check

</details>

<a id="agent-skill-vetter"></a>
#### Skill and plugin safety (`skill-vetter`)

Reads every file of a downloaded Claude skill, plugin or MCP setup and checks it for hidden instructions, key theft or data leaks before you install it.

- **Part of:** [`/skill-vet`](#detail-skill-vet)
- **Run it alone:** `/run-agents vet`
- **Problems labelled:** VET
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Vets third-party Claude Code skills, subagents, slash commands, hooks, plugins and MCP server configs BEFORE they are installed or trusted - reads every file including scripts, checks allowed-tools/tools breadth, hooks, settings fragments and MCP pinning, hunts prompt injection, concealment, credential access and exfiltration instructions, reviews scripts for network/env/dotfile access, and returns Approve / Approve with changes / Reject. Use when someone wants to add a skill or plugin, or when a repository ships its own .claude/ or .mcp.json.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `skill-vetting`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/governance/skill-vetter.md](.claude/agents/governance/skill-vetter.md)

Checklist from `skill-vetting` (9 steps):

1. Inventory
2. Read every text file completely
3. Permissions
4. Instructions
5. Scripts
6. Provenance
7. MCP configs in the package
8. Integrity
9. Quality and honesty

</details>

### Double-checkers (verification) (5)

<a id="agent-attack-chain-analyst"></a>
#### Attack chains (`attack-chain-analyst`)

Thinks like an attacker and shows how several small problems could be combined into one serious attack, and which single fix breaks the chain.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents chains`
- **Problems labelled:** CHAIN
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Red-team operator that combines VERIFIED findings into end-to-end attack chains - builds an attacker-reachability graph from recon entry points (unauthenticated route, low-privilege user, indirect prompt injection via RAG/user content/tool output, malicious MCP server, poisoned dependency or model) through findings and cited missing controls to credential theft, cross-tenant access, RCE, exfiltration or cost abuse, writes CHAIN-NNN entries with MITRE ATT&CK / ATLAS tactics and a combined severity that may exceed every link, and ranks "chain breaker" fixes by chains broken. Never invents vulnerabilities or changes finding severities. Use after finding-verifier, before the final report, or when asked "which Medium + Low + Info combine into a Critical?".

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `attack-chain-analysis`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/verification/attack-chain-analyst.md](.claude/agents/verification/attack-chain-analyst.md)

Checklist from `attack-chain-analysis` (8 steps):

1. Index links
2. Entry points
3. Reachability graph
4. Try the classic AI-backend chains explicitly
5. Write each chain
6. Combined severity
7. Chain breakers
8. Re-rating recommendations

</details>

<a id="agent-eval-grader"></a>
#### Kit grader (`eval-grader`)

Grades the kit's own saved runs against known answers, to check the reviewers still find what they should.

- **Part of:** [`/kit-eval`](#detail-kit-eval)
- **Run it alone:** `/run-agents eval`
- **Problems labelled:** EVAL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only grader for the kit's own evaluation harness - scores one or more already-produced audit, optimization, docs or quality-gate runs against an examples/*/EXPECTED_*.md answer key, using code-based matching first (file + line within 3, category/CWE or area, minimum severity, must-not-report absence, redaction and read-only facts supplied by the orchestrator), a fixed Pass / Partial / Fail rubric with quoted evidence for behaviour checks, and Human flags for anything the files cannot show; returns recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k / pass^k, flaky items, regressions vs a baseline, EXPECTATION-DRIFT notes and the agent or skill responsible for each miss. Never runs an audit and never edits an answer key. Use via /kit-eval or /run-agents eval.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `audit-eval-harness`, `report-completeness`
- **Source:** [.claude/agents/verification/eval-grader.md](.claude/agents/verification/eval-grader.md)

Checklist from `audit-eval-harness` (12 steps):

1. Vocabulary
2. Which outputs each suite grades
3. Graders, in order of preference
4. 1. Code-based (deterministic)
5. 2. Model-based (fixed rubric)
6. 3. Human
7. Expectation drift
8. Unmatched reported entries
9. Metrics (per run, per suite and per lens)
10. Consistency over k runs
11. Regression against a baseline eval report
12. Verdict (defaults; the command may override)

</details>

<a id="agent-finding-verifier"></a>
#### Second opinion (`finding-verifier`)

Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues.

- **Part of:** [`/api-analysis`](#detail-api-analysis), [`/llm-audit`](#detail-llm-audit), [`/review-panel`](#detail-review-panel), [`/secrets-scan`](#detail-secrets-scan), [`/security-audit`](#detail-security-audit), [`/security-regression`](#detail-security-regression), [`/security-review-diff`](#detail-security-review-diff), [`/variant-hunt`](#detail-variant-hunt)
- **Run it alone:** `/run-agents verify`
- **Problems labelled:** none of its own (it supports the others)
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Independent second reviewer that re-verifies candidate security findings to eliminate false positives — confirms attacker control of the source, reachability of the sink from a production entry point, absence of mitigating controls, and correct severity. Use after specialist auditors and before writing any final report.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `finding-verification`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/verification/finding-verifier.md](.claude/agents/verification/finding-verifier.md)

Checklist from `finding-verification` (8 steps):

1. Claim
2. Source
3. Reachability
4. Controls
5. Severity
6. Evidence class
7. Fix quality
8. Secrets

</details>

<a id="agent-review-arbiter"></a>
#### Final judge (`review-arbiter`)

Reads every reviewer's notes, challenges weak conclusions, settles disagreements and points out what nobody checked.

- **Part of:** [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents arbiter`
- **Problems labelled:** PANEL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Devil's-advocate and arbiter over the whole review panel - reads the outputs of every reviewer that ran (SEC- security and AI specialists, finding-verifier, CHAIN- attack chains, threat model, CQ- reliability/smell/metrics/type/async/test/dependency/resilience reviewers, QA- quality, OPT- optimizers, DOC- docs, compliance) and challenges them instead of adding another single lens - builds a perspective coverage matrix (code area x lens) and turns unreviewed high-risk areas into PANEL-GAP items with the exact /run-agents command, finds cross-lens conflicts where one reviewer's fix would weaken another's guardrail (PANEL-CONFLICT; security and correctness win over performance and style), argues both "false positive?" and "under-rated?" for every Critical/Blocker and up to 10 High/Major items by re-reading the cited lines (PANEL-CHALLENGE), collapses duplicates across lenses, scores consensus by independent lenses, and lists blind-spot questions only a human can answer. Read-only; never re-rates or creates SEC/CQ findings itself. Use after a multi-agent run via /run-agents arbiter or as the last step of /run-agents all.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `multi-perspective-synthesis`, `report-completeness`
- **Source:** [.claude/agents/verification/review-arbiter.md](.claude/agents/verification/review-arbiter.md)

Checklist from `multi-perspective-synthesis` (7 steps):

1. Inventory inputs.
2. Perspective coverage matrix.
3. Cross-lens conflicts.
4. Devil's-advocate challenges.
5. Duplicate collapse.
6. Consensus signal.
7. Blind-spot questions.

</details>

<a id="agent-variant-analyst"></a>
#### Copy finder (`variant-analyst`)

Takes one confirmed bug and searches the whole project for other places where the same mistake was made.

- **Part of:** [`/security-audit`](#detail-security-audit), [`/variant-hunt`](#detail-variant-hunt)
- **Run it alone:** `/run-agents variants`
- **Problems labelled:** SEC
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Takes one confirmed security finding and hunts for every sibling instance of the same root cause across the repository - characterises source, sink, missing control and coding habit, builds narrow-to-broad detection patterns, sweeps, validates each candidate, and proposes a systemic fix. Use after a Critical/High finding is confirmed, before /fix, or when asked "where else does this happen?".

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `variant-analysis`, `python-ai-backend-security`, `report-completeness`
- **Source:** [.claude/agents/verification/variant-analyst.md](.claude/agents/verification/variant-analyst.md)

Checklist from `variant-analysis` (5 steps):

1. Characterise
2. Patterns
3. Sweep
4. Validate
5. Document

</details>

### Code quality, optimization and documentation reviewers (15)

<a id="agent-algorithm-optimizer"></a>
#### Slow algorithms (`algorithm-optimizer`)

Finds code that gets much slower as data grows, like searching a long list again and again.

- **Part of:** [`/code-optimize`](#detail-code-optimize), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents algo`
- **Problems labelled:** OPT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only algorithmic (DSA) optimization reviewer for Python - time/space complexity of hot or large-N functions: wrong containers (list membership that should be a set/dict), repeated linear scans, nested loops that should be a dict/set join, quadratic string/list building, unnecessary materialization vs generators, missing memoization, recursion that should be iteration/DP, list.pop(0) vs deque. Triaged so micro-optimizations on cold paths are not reported; every finding states current vs target complexity and what drives n. Distinct from oop-design-reviewer (class design), code-structure-optimizer (module/system structure, perf hot paths) and python-quality-reviewer (correctness/tests). Use via /code-optimize (focus algo) or /run-agents algo.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `algorithm-complexity-optimization`, `report-completeness`
- **Source:** [.claude/agents/review/algorithm-optimizer.md](.claude/agents/review/algorithm-optimizer.md)

Checklist from `algorithm-complexity-optimization` (4 steps):

1. The discipline (so this does not become micro-optimization noise)
2. DSA / complexity checks
3. Finding format
4. OPT-ALGO-<NNN>: <short title>

</details>

<a id="agent-code-metrics-analyzer"></a>
#### Scorecard (`code-metrics-analyzer`)

Measures complexity and duplication, combines every quality reviewer's results into A to E grades, and decides PASS or FAIL.

- **Part of:** [`/quality-gate`](#detail-quality-gate)
- **Run it alone:** `/run-agents metrics`
- **Problems labelled:** CQ-CPLX/DUP/HOTSPOT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SonarQube-style code metrics, ratings and quality-gate analyzer for Python - runs a deterministic metrics script (cyclomatic + cognitive complexity, duplication density, ncloc, comment density; never runs the code), reports complexity and duplication hotspots, lists security hotspots to review, aggregates the independent quality reviewers (bugs, smells, types, async, tests, deps, resilience) plus security findings into A-E ratings, estimates technical debt and a debt ratio, and emits a configurable pass/fail quality gate scorecard. It aggregates; it does not re-find bugs or smells. Use via /quality-gate or /run-agents metrics.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `code-metrics-quality-gate`, `report-completeness`
- **Source:** [.claude/agents/review/code-metrics-analyzer.md](.claude/agents/review/code-metrics-analyzer.md)

Checklist from `code-metrics-quality-gate` (7 steps):

1. Metrics
2. Complexity hotspots (`CQ-CPLX`)
3. Duplication (`CQ-DUP`)
4. Security hotspots (`CQ-HOTSPOT`)
5. Ratings (A–E)
6. Technical debt (state it is an estimate)
7. Quality gate

</details>

<a id="agent-code-structure-optimizer"></a>
#### Structure and cost (`code-structure-optimizer`)

Maps how the code is organised and finds slow paths, wasted AI spend, duplicated logic and oversized files.

- **Part of:** [`/code-optimize`](#detail-code-optimize), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents optimize`
- **Problems labelled:** OPT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Locates and maps a repository's code (languages, packages, entry points, layers, hot paths) and finds evidence-based structure and optimization opportunities - god modules, duplication, dead code, config sprawl, blocking calls in async handlers, N+1 queries, missing pooling or caching, unbounded payloads, LLM token and cost waste (model tier, prompt caching, history growth), dependency bloat, test gaps, and inefficient AI-tooling config (vague agent descriptions, broad tools, heavy always-loaded context). Use for code-quality, performance, cost and architecture clean-up reviews. Not for vulnerability hunting.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `code-structure-optimization`, `report-completeness`
- **Source:** [.claude/agents/review/code-structure-optimizer.md](.claude/agents/review/code-structure-optimizer.md)

Checklist from `code-structure-optimization` (4 steps):

1. Is it on a hot or frequently changed path?
2. Is the waste real?
3. Does an existing mechanism already cover it?
4. What does the change cost and risk?

</details>

<a id="agent-concurrency-async-reviewer"></a>
#### Parallel work (`concurrency-async-reviewer`)

Finds problems when many requests run at once, such as one slow call freezing everyone or two requests overwriting each other.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents async`
- **Problems labelled:** CQ-ASYNC
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Concurrency and async-correctness reviewer for Python AI backends (FastAPI/Starlette/aiohttp, Celery/RQ workers, LLM SDK calls, MCP servers) - blocking I/O or CPU work inside `async def` stalling the event loop, un-awaited coroutines and fire-and-forget tasks that lose exceptions, shared mutable global state mutated by concurrent requests, check-then-act/TOCTOU and lost-update races, asyncio vs threading lock confusion and locks held across await, nested event loops, unbounded or never-shut-down executors, swallowed CancelledError and missing timeouts, `gather` failure semantics, request context (tenant/user) leaking through thread-locals or globals, per-request clients/pools, unclosed streams/generators, and fork-safety of import-time clients. Each finding names the interleaving or load condition that triggers it, with file:line, a fix and remediation minutes, rated Blocker/Critical/Major/Minor. Read-only, static, never runs or load-tests the code. Distinct from resilience-sre-reviewer (timeout/retry/circuit-breaker policy), reliability-bug-analyzer (single-threaded bugs), python-quality-reviewer (MCP event-loop safety basics) and the security agents (a cross-tenant race is cross-referenced to them, never rated as a vulnerability here). Use via /quality-gate, /review-panel or /run-agents async.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `concurrency-async-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/concurrency-async-reviewer.md](.claude/agents/review/concurrency-async-reviewer.md)

Checklist from `concurrency-async-analysis` (3 steps):

1. Checks (Grep for the pattern, then read in context to confirm it runs concurrently and is reachable)
2. Finding format (CLAUDE.md §6, with a reliability severity)
3. CQ-ASYNC-<NNN>: <short title>

</details>

<a id="agent-dependency-hygiene-reviewer"></a>
#### Libraries and licences (`dependency-hygiene-reviewer`)

Checks the outside libraries: missing, unused or unpinned packages, and licences that could cause legal trouble.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents deps`
- **Problems labelled:** CQ-DEP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

FOSSA/deptry/Renovate-style dependency hygiene and license reviewer for Python - matches import statements to manifests (pyproject.toml, requirements*.txt, setup.cfg/py, Pipfile, poetry.lock, uv.lock) to find declared-but-unused and imported-but-undeclared (transitive-only) dependencies, dev/test deps in runtime groups, conflicting specifiers across manifests, unbounded runtime specifiers and missing lockfiles for applications, duplicate-purpose and heavy-for-trivial-use libraries, abandoned/pinned-forever signals, git-URL and local-path deps, and builds an offline license inventory with compatibility notes (GPL/AGPL in proprietary or SaaS code, LGPL vendoring, unknown licenses, non-commercial/RAIL model and dataset terms, vendored code without LICENSE/NOTICE, project license contradicting metadata). Each finding has a manifest or import file:line, the risk and a fix, rated Blocker/Critical/Major/Minor. Read-only, static, no network, never installs or imports packages; decision support, not legal advice. Distinct from supply-chain-config-auditor (CVEs, typosquats, hash pinning, CI), code-structure-optimizer OPT-DEP (import cost/performance) and ai-model-supply-chain-auditor (model artifact safety). Use via /quality-gate, /review-panel or /run-agents deps.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `dependency-hygiene-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/dependency-hygiene-reviewer.md](.claude/agents/review/dependency-hygiene-reviewer.md)

Checklist from `dependency-hygiene-analysis` (4 steps):

1. Sources of fact (offline only)
2. Checks (find the declaration or import, then read in context to confirm)
3. Finding format (CLAUDE.md §6, with a quality severity)
4. CQ-DEP-<NNN>: <short title>

</details>

<a id="agent-documentation-auditor"></a>
#### Documentation check (`documentation-auditor`)

Compares the code with the README and docs, and finds what is missing, out of date, wrong or unsafe to publish.

- **Part of:** [`/docs-review`](#detail-docs-review), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents docs`
- **Problems labelled:** DOC
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Engineering-head documentation reviewer. Compares what the code actually does (entry points, env vars, dependencies, LLM calls, tools, MCP servers, public interfaces) with what is written in README, docs/, ADRs, CHANGELOG, OpenAPI metadata, .env.example and docstrings, and reports missing, incomplete, drifted (wrong) or unsafe documentation with a per-audience readiness scorecard and a documentation plan. Use when asked to review, audit or find gaps in documentation, or before handing a service to a new owner. Read-only; never writes docs.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `documentation-audit`, `documentation-review`, `report-completeness`
- **Source:** [.claude/agents/review/documentation-auditor.md](.claude/agents/review/documentation-auditor.md)

Checklist from `documentation-audit` (8 steps):

1. Code facts
2. Doc facts
3. Classify
4. Gap analysis
5. Drift checks
6. Safety screen
7. Triage
8. Score and plan

Checklist from `documentation-review` (4 steps):

1. Who is blocked or misled, and how badly?
2. Is it really missing?
3. Is the fact knowable from code?
4. Is it safe to document?

</details>

<a id="agent-documentation-writer"></a>
#### Documentation writer (`documentation-writer`)

Writes or fixes the documentation you approved, without changing how the code works.

- **Part of:** [`/docs-fix`](#detail-docs-fix), [`/fix`](#detail-fix)
- **Run it alone:** `/run-agents documentation-writer`
- **Problems labelled:** none of its own (it supports the others)
- **Changes code?** Yes, only approved documentation.

<details><summary>Technical detail (for engineers)</summary>

Writes or updates documentation for APPROVED documentation findings only (DOC-<AREA>-<NNN> IDs from a /docs-review report) - README, docs/*.md, ADRs, CHANGELOG, SECURITY.md, .env.example with placeholders, and docstrings/comments in source files without changing code. Every statement is backed by code evidence; unknowns become TODO(owner) markers. Use only from /docs-fix after the human approved the plan.

- **Tools:** Read, Grep, Glob, Edit, Write, Bash
- **Skills it loads:** `documentation-writing`, `documentation-review`, `report-completeness`
- **Source:** [.claude/agents/review/documentation-writer.md](.claude/agents/review/documentation-writer.md)

Checklist from `documentation-writing` (6 steps):

1. Re-confirm
2. Docs files
3. Docstrings and comments
4. Unknowns
5. Safety
6. Check

Checklist from `documentation-review` (4 steps):

1. Who is blocked or misled, and how badly?
2. Is it really missing?
3. Is the fact knowable from code?
4. Is it safe to document?

</details>

<a id="agent-maintainability-smell-analyzer"></a>
#### Messy code (`maintainability-smell-analyzer`)

Finds code that works but is hard to change: unexplained numbers, copy-paste, very long functions, leftover TODOs.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents smells`
- **Problems labelled:** CQ-SMELL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SonarQube-style maintainability (code smell) analyzer for Python - magic numbers and duplicated literals, commented-out code, TODO/FIXME/HACK debt markers, boolean-trap parameters, long parameter lists, long functions, deep nesting, dead/unused locals, inconsistent naming, broad catches used for control flow, redundant code. Each finding states the maintenance cost and a concrete cleanup, rated Major/Minor/Info. Read-only, static. Distinct from reliability-bug-analyzer (runtime bugs), code-structure-optimizer (module structure/dead code), the design optimizers and the metrics agent. Use via /quality-gate or /run-agents smells.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `maintainability-smell-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/maintainability-smell-analyzer.md](.claude/agents/review/maintainability-smell-analyzer.md)

Checklist from `maintainability-smell-analysis` (3 steps):

1. Checks
2. Finding format (CLAUDE.md §6, with a smell severity)
3. CQ-SMELL-<NNN>: <short title>

</details>

<a id="agent-oop-design-reviewer"></a>
#### Code design (`oop-design-reviewer`)

Checks how classes and modules are designed, so new features can be added without rewriting old code.

- **Part of:** [`/code-optimize`](#detail-code-optimize), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents oop`
- **Problems labelled:** OPT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only object-oriented design reviewer for Python - SOLID violations (god classes, if/elif type ladders, Liskov breakage, fat interfaces, concrete dependencies), composition over inheritance, deep inheritance, cohesion/coupling, feature envy, primitive obsession, law-of-Demeter train wrecks, leaky encapsulation, anemic classes, and Python design specifics (dataclass/attrs, Enum/StrEnum, Protocol over ABC, cheap __init__). Each finding names a concrete maintenance or correctness cost, not just "not SOLID". Distinct from algorithm-optimizer (DSA/complexity), code-structure-optimizer (module/system structure) and python-quality-reviewer (correctness/tests). Use via /code-optimize (focus oop) or /run-agents oop.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `oop-design-optimization`, `report-completeness`
- **Source:** [.claude/agents/review/oop-design-reviewer.md](.claude/agents/review/oop-design-reviewer.md)

Checklist from `oop-design-optimization` (4 steps):

1. The discipline
2. OOP / design checks
3. Finding format
4. OPT-OOP-<NNN>: <short title>

</details>

<a id="agent-python-quality-reviewer"></a>
#### Engineering practice (`python-quality-reviewer`)

A senior engineer's view: are errors handled, are tests and CI set up well, and is the code safe to build on?

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents quality`
- **Problems labelled:** QA
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only engineering-quality reviewer for Python backends - lint/type/CI gate baseline, correctness pitfalls and fail-loud error handling, determinism, test strategy and false-green tests, public API design and deprecation, layered config that fails loudly, destructive-operation guards, safe rendering of untrusted content, heavy imports on cold paths, and LLM-feature and MCP-server engineering (structured outputs, context budgets, stochastic evaluation, live tests out of CI, tool error contracts, event-loop safety). Use for "is this production-ready", code-quality, robustness or test-quality reviews. Not for vulnerabilities or performance.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `python-engineering-quality`, `report-completeness`
- **Source:** [.claude/agents/review/python-quality-reviewer.md](.claude/agents/review/python-quality-reviewer.md)

Checklist from `python-engineering-quality` (5 steps):

1. Plan first
2. Baseline the tooling
3. Walk the areas
4. Triage
5. Report

</details>

<a id="agent-reliability-bug-analyzer"></a>
#### Bugs (`reliability-bug-analyzer`)

Finds code likely to crash or misbehave, such as using a value that may be empty or files that are never closed.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents bugs`
- **Problems labelled:** CQ-BUG
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SonarQube-style reliability (bug) analyzer for Python - static patterns likely to fail at runtime: possible None dereference, unreachable code, always-true/false conditions, resources opened without a context manager, bare/swallowed exceptions, `== None` vs `is None`, `is` against a literal, broken control flow, shadowed/unused assignments that hide a bug. Each finding is a would-fail-at-runtime bug with file:line, a failure mode and a fix, rated Blocker/Critical/Major/Minor. Read-only, static. Distinct from python-quality-reviewer (design correctness/tests) and the security agents. Use via /quality-gate or /run-agents bugs.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `reliability-bug-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/reliability-bug-analyzer.md](.claude/agents/review/reliability-bug-analyzer.md)

Checklist from `reliability-bug-analysis` (3 steps):

1. Checks (Grep for the pattern, then read in context to confirm it is reachable)
2. Finding format (CLAUDE.md §6, with a bug severity)
3. CQ-BUG-<NNN>: <short title>

</details>

<a id="agent-resilience-sre-reviewer"></a>
#### When things go down (`resilience-sre-reviewer`)

Checks what users see when the AI provider, database or another service is slow or down: timeouts, retries and fallbacks.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents resilience`
- **Problems labelled:** CQ-RES
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SRE production-readiness (resilience) reviewer for Python AI backends - what happens at 3 a.m. when the LLM provider, DB, cache, vector store, MCP server, webhook or object store is slow or down: builds a dependency failure-mode table (timeout, retries, backoff+jitter, retry budget, circuit breaker, fallback, idempotency per dependency), finds clients with no/infinite timeout, retries on non-idempotent side effects without idempotency keys, nested retry storms, LLM calls with no max_tokens/429-overloaded-5xx handling/model fallback, streaming without disconnect handling, unbounded agent/tool loops and context overflow, liveness vs readiness misdesign (or readiness calling the paid LLM), missing graceful shutdown/drain, ack-before-process/no DLQ/short visibility timeouts, unbounded in-memory queues/caches/bodies, wrong startup fail mode for optional vs required deps, missing RED metrics/request-ID propagation and per-tenant rate limits. Each finding has file:line, an outage/load failure mode with blast radius and a fix, rated Blocker/Critical/Major/Minor. Read-only, static, never load- or chaos-tests. Distinct from logging-detection-auditor (security events; operational signals only here), concurrency-async-reviewer (async timeout/cancellation correctness), python-quality-reviewer (LLM/MCP engineering design) and the security agents (cost abuse/LLM10:2025 is cross-referenced, never rated as a vuln). Use via /quality-gate, /review-panel or /run-agents resilience.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `resilience-sre-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/resilience-sre-reviewer.md](.claude/agents/review/resilience-sre-reviewer.md)

Checklist from `resilience-sre-analysis` (4 steps):

1. Step 1 — Dependency inventory
2. Checks (Grep for the pattern, then read in context to confirm it is reachable)
3. Finding format (CLAUDE.md §6, with a reliability severity)
4. CQ-RES-<NNN>: <short title>

</details>

<a id="agent-test-adequacy-reviewer"></a>
#### Tests (`test-adequacy-reviewer`)

Checks whether the important paths are really tested, and whether the tests would actually catch a bug.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents tests`
- **Problems labelled:** CQ-TEST
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Coverage and mutation-testing style test-adequacy reviewer for Python AI backends (Codecov / mutmut / Hypothesis mindset - "if I flip this operator, would any test fail?") - builds a critical-path to test map (entry points, authn/authz checks, tenant filters, money/quota logic, LLM output parsing/validation, tool-call dispatch, destructive ops) rated Tested / Weakly tested / Untested, reasons statically about mutations of the top critical functions (boundary `<`/`<=`, negated condition, removed authz check, swapped return), and flags assertion-weak tests, over-mocking of the unit or the security control itself, tests that can never fail, missing negative paths (401/403/422/429, invalid LLM JSON, tool errors, timeouts), missing security-control regression tests (incl. one per confirmed Critical/High SEC finding), live-LLM or exact-text LLM tests, property-based testing opportunities and flaky signals; gives a static test-adequacy estimate. Each finding has file:line, the regression that would ship undetected, a pytest sketch and remediation minutes, rated Blocker/Critical/Major/Minor. Read-only, static, never runs pytest, coverage or mutmut. Distinct from python-quality-reviewer (general test layout, fixtures, CI coverage gate, false-green patterns), reliability-bug-analyzer (runtime bugs) and the security agents/finding-verifier (they find vulns; this checks a test would catch their return). Use via /quality-gate, /review-panel or /run-agents tests.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `test-adequacy-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/test-adequacy-reviewer.md](.claude/agents/review/test-adequacy-reviewer.md)

Checklist from `test-adequacy-analysis` (3 steps):

1. Inventory critical paths
2. Find their tests
3. Mutate on paper

</details>

<a id="agent-tool-agent-hygiene-reviewer"></a>
#### AI tool upkeep (`tool-agent-hygiene-reviewer`)

Checks AI tools, agents and MCP servers are described clearly, actually used, and correctly registered.

- **Part of:** [`/llm-audit`](#detail-llm-audit), [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents tools`
- **Problems labelled:** CQ-TOOL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Tool and agent hygiene reviewer for Python AI backends and Claude Code tooling - runs a deterministic inventory script (AST/JSON/frontmatter parsing; never imports or runs repo code, never starts MCP servers, no network) over LLM tools, Python agents, MCP servers and the repo's Claude Code subagents, skills and commands, then confirms each flag in context - missing, vague, overlong or drifted tool descriptions, undocumented/untyped parameters, generic or duplicate tool names, dead and unregistered tools, registered tools with a missing implementation, unused agents/skills/MCP servers, subagents without a tools field, name mismatches, commands/agents referencing missing skills or agents, and descriptions that understate real side effects (writes, deletes, network, cost, shell). Scores description quality per tool, suggests rewritten descriptions (never edits), and reports CQ-TOOL findings rated Blocker/Critical/Major/Minor with remediation minutes for the Reliability rating and maintainability debt. Security signals (suspicious descriptions, unpinned MCP, env passthrough, all-tools subagents with write/exec power, understated capability) are cross-referenced to mcp-tool-auditor, agentic-ai-security-auditor and skill-vetter, never rated as SEC findings. Read-only. Use via /quality-gate, /llm-audit, /review-panel or /run-agents tools.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `tool-agent-hygiene-audit`, `report-completeness`
- **Source:** [.claude/agents/review/tool-agent-hygiene-reviewer.md](.claude/agents/review/tool-agent-hygiene-reviewer.md)

Checklist from `tool-agent-hygiene-audit` (11 steps):

1. What it does
2. When to use / when not to use
3. Side effects
4. Parameters
5. Constraints and errors
6. Inventory (deterministic)
7. Confirm every flag in context
8. Description vs implementation
9. Registration and liveness
10. Claude Code AI-tooling coverage
11. Rate, estimate effort, suggest text

</details>

<a id="agent-type-safety-reviewer"></a>
#### Type errors (`type-safety-reviewer`)

Finds places where the code mixes up kinds of data (for example treating "maybe empty" as "always there").

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents types`
- **Problems labelled:** CQ-TYPE
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Static type-safety reviewer for Python that reads the code as mypy --strict / Pyright-strict would - Optional values used without narrowing (dict.get, re.match, next(..., None)), untyped public functions at module boundaries (API handlers, service layer, tool functions), Any leakage (json.loads, **kwargs, untyped third-party returns), bare `# type: ignore`, lying cast(), declared return types violated on a reachable path, list invariance mistakes, TypedDict/dataclass/Pydantic drift, Protocol/ABC signature mismatch, async/await type confusion, stringly-typed enums that should be Literal/Enum, and a missing or unenforced type-checker config/py.typed, plus a type-coverage estimate. Each finding is a CQ-TYPE hole with file:line, a failure mode and a fix, rated Blocker/Critical/Major/Minor. Read-only, static; never runs mypy/pyright or the code. Distinct from python-quality-reviewer (only whether a type checker gates CI), reliability-bug-analyzer (the runtime None-dereference bug itself) and oop-design-reviewer (hierarchy design). Use via /quality-gate, /review-panel or /run-agents types.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `type-safety-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/type-safety-reviewer.md](.claude/agents/review/type-safety-reviewer.md)

Checklist from `type-safety-analysis` (3 steps):

1. Checks (Grep for the pattern, then read in context to confirm the type flow)
2. Finding format (CLAUDE.md §6, with a type-safety severity)
3. CQ-TYPE-<NNN>: <short title>

</details>

<!-- END GENERATED: command-details -->

## Terminal commands — setup, scripts, CI (not slash commands)

Everything above is typed at the Claude Code prompt. The commands below run in a **shell**, from the root of
the repo the kit is installed in (except `install.sh` and kit maintenance, which run from the kit source).

**Permission column** (from `.claude/settings.json`, when Claude runs them): **allow** = runs without a prompt ·
**ask** = Claude must get your approval · **blocked** = the `guard_secrets.py` hook refuses it · **you** = run it
yourself in a terminal, outside Claude.

### 1. Install and set up

| Command | What it does | Permission |
|---|---|---|
| `./claude-security-audit-kit-python-ai-ml/install.sh /path/to/your-repo` | Copies agents, skills, commands, hooks and `security/` into the target; merges `.claude/settings.json` (backup first); adds an `@import` to an existing `CLAUDE.md` instead of overwriting it; adds `security-reports/` to `.gitignore`; writes `security/kit.lock.json` | you |
| `./claude-security-audit-kit-python-ai-ml/install.sh /path/to/your-repo --force` | Same, but overwrites kit-owned files without making `.bak.<timestamp>` copies | you |

### 2. Start Claude Code and confirm the setup

| Command | Where | What it does |
|---|---|---|
| `cd /path/to/your-repo && claude` | shell | Starts a session; expect `[security-kit] guardrails verified` (an **INTEGRITY ALERT** means stop and investigate) |
| `/hooks` | Claude prompt | Shows the 4 hooks: `kit_integrity` (SessionStart), `guard_secrets` (PreToolUse), `scan_written_file` and `injection_sentinel` (PostToolUse) |
| `/permissions` | Claude prompt | Shows the allow / ask / deny rules the kit installed |
| `/agents` | Claude prompt | Lists all 51 agents |
| `/run-agents` | Claude prompt | No arguments: prints the menu of agents, aliases, groups and options |

### 3. Guardrail self-test and integrity

| Command | What it does | Permission |
|---|---|---|
| `bash security/scripts/selftest.sh` | 36 checks against the hooks with throwaway temp files: secret-file blocks, allowed reads, redaction, integrity. Expect `36 passed, 0 failed` | allow |
| `python3 security/scripts/make_lock.py` | Rewrites `security/kit.lock.json` (SHA-256 of every guardrail file). Run it **only** after you have confirmed that a guardrail change was intentional | ask |

### 4. Scanners

| Command | What it does | Permission |
|---|---|---|
| `bash security/scripts/run_scanners.sh` | Runs every installed scanner, redacts all output, writes to `security-reports/raw/` and a `summary.md`. Missing tools are skipped and listed | allow |
| `python3 security/scripts/scan_unicode.py` | Hidden / bidirectional Unicode in git-tracked files (Trojan Source, invisible prompt-injection). Prints `path:line:col: U+XXXX NAME`, never content | allow |

Tools `run_scanners.sh` uses when they are on `PATH` (all optional):

| Area | Tools |
|---|---|
| Secrets (tree + full git history) | `gitleaks`, `trufflehog` (unverified mode: no calls to providers) |
| Python SAST | `bandit`, `semgrep` (metrics off) |
| Dependencies / SBOM | `pip-audit`, `osv-scanner`, `cyclonedx-py` |
| CI / containers | `zizmor` (GitHub Actions), `hadolint` (Dockerfiles) |
| Built in (no install) | credential inventory by **name**, secret-file **paths**, AI-tooling config inventory, hidden Unicode, Python end-of-life hint |

### 5. Secret handling — view, check, remove

| Command | What it does | Permission |
|---|---|---|
| `<command> \| python3 security/scripts/redact.py` | Pipe filter: masks secrets in any output (git history, grep, scanner output) | allow |
| `python3 security/scripts/redact.py -n app/settings.py` | Numbered, masked view of a file that `Read` refused because it holds a secret-like value | allow |
| `python3 security/scripts/redact.py --check report.md` | Exit 1 and list `file:line rule masked` if the file contains secret-like values | allow |
| `python3 security/scripts/secret_to_env.py <file> <line> <ENV_VAR> --dry-run` | Preview replacing a hardcoded secret with an env-var reference, without printing the value | ask |
| `python3 security/scripts/secret_to_env.py <file> <line> <ENV_VAR>` | Apply it: `.py` → `os.environ["NAME"]` (adds `import os`); YAML / INI / compose → `${NAME}`; other types refused | ask |

> Removing a secret from the tree does not remove it from git history. Rotate it first (CLAUDE.md rule 10).

### 6. Redacted git and search

Git history, remotes, config and recursive search must go through the redactor, or `guard_secrets.py` blocks them.

| Command | Permission |
|---|---|
| `git log -p \| python3 security/scripts/redact.py` | allow (unpiped: blocked) |
| `git show <sha> \| python3 security/scripts/redact.py` | ask (unpiped: blocked) |
| `git remote -v \| python3 security/scripts/redact.py` | ask (unpiped: blocked) |
| `grep -rn "API_KEY" src/ \| python3 security/scripts/redact.py` | ask (unpiped: blocked) |
| `git log --oneline`, `git status`, `git ls-files`, `git rev-parse`, `git check-ignore`, `git diff --stat`, `git diff --name-only` | allow (metadata only) |

Always **blocked**: reading `.env`, keys, `~/.aws`, `~/.ssh`, `.git/config`; `env` / `printenv` dumps; `base64` /
`xxd` of secret files; network tools (`curl`, `wget`) during an audit.

### 7. Findings output — SARIF and regression tracking

| Command | What it does | Permission |
|---|---|---|
| `python3 security/scripts/findings_to_sarif.py` | Validates `security-reports/findings.json` and writes `security-reports/findings.sarif` (SARIF 2.1.0). Refuses if the JSON contains unmasked secrets | allow |
| `python3 security/scripts/findings_to_sarif.py <in.json> <out.sarif>` | Same, with explicit paths | allow |
| `python3 security/scripts/compare_findings.py security-reports/history/<old>.json security-reports/findings.json` | New / Persisting / Fixed between two audits (false positives excluded) | allow |

### 8. Skill helper scripts (static, standard library only, never run repo code)

Agents call these for you. You can also run them yourself. They are not in the allow list, so Claude asks
before it runs one. Each accepts `--self-test`, except `tool_inventory.py` and `code_fingerprint.py`.

| Command | What it does |
|---|---|
| `python3 .claude/skills/code-metrics-quality-gate/scripts/code_metrics.py [path] [--json out.json] [--top N]` | SonarQube-style metrics: ncloc, comment density, cyclomatic and cognitive complexity, nesting, duplication % |
| `python3 .claude/skills/tool-agent-hygiene-audit/scripts/tool_inventory.py [scope] [--json out.json] [--top N]` | Inventory of LLM tools, AI agents, MCP servers and Claude Code agents/skills/commands; flags dead, unregistered or poisoned tool descriptions |
| `python3 .claude/skills/python-ai-backend-security/scripts/mcp_config_audit.py [repo-root] [--json out.json]` | MCP config audit: secrets in args/env, shell-injection shapes, unpinned `npx`/`uvx`, full-env passthrough, remote servers without TLS or auth |
| `python3 .claude/skills/python-ai-backend-security/scripts/model_artifact_scan.py <path> [--json out.json]` | Model files (pickle and similar) for load-time code execution (OWASP LLM03:2025) |
| `python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --save security-reports/docs/fingerprints.json a.py b.py` | Saves an AST fingerprint (docstrings excluded) before a docs edit |
| `python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --verify security-reports/docs/fingerprints.json` | Proves the docs edit did not change code behaviour |

### 9. Headless runs and CI

| Command | What it does |
|---|---|
| `claude -p "/security-audit" --output-format json > security-reports/run.json` | Non-interactive audit. Source edits stay `ask`, so a headless run cannot change code |
| `claude -p "/security-review-diff base=origin/main"` | Non-interactive PR review → `security-reports/diff/<label>/PR_REVIEW.md` |
| `claude -p "/quality-gate gate=strict"` | Non-interactive quality gate |
| `.github/workflows/claude-security-review.yml` | On every PR: redacted Gitleaks scan of the PR's commits, then `/security-review-diff base=origin/<base>` via `anthropics/claude-code-action` (same-repo PRs only; needs the `ANTHROPIC_API_KEY` repo secret). Review and pin actions to a commit SHA before you enable it |

### 10. Kit maintenance (kit source only, not installed)

| Command | What it does |
|---|---|
| `python3 maintenance/check_references.py` | Fails if a doc links to a URL that is not registered in [`docs/REFERENCES.md`](docs/REFERENCES.md); reports rows not re-verified within 180 days and rows marked `partial` |
| `python3 maintenance/check_references.py --max-age 90 docs/GLOSSARY.md` | Custom age limit and specific documents |
| `python3 maintenance/check_references.py --online` | Also requests every registered URL. **Maintainers and CI only**, never during an audit |
| `python3 .claude/skills/tool-agent-hygiene-audit/scripts/tool_inventory.py .` | After adding an agent or skill: confirms nothing is orphaned or unregistered |
| `python3 maintenance/gen_commands_reference.py` | Regenerates "Every command in detail" and "Every agent in detail" in this file, and the Arguments column of the summary tables, from the command, agent and skill files. Run after changing any of them |
| `python3 maintenance/gen_commands_reference.py --check` | Exits 1 if this file is out of date, or if any command does not follow [`maintenance/COMMAND_TEMPLATE.md`](maintenance/COMMAND_TEMPLATE.md) (same title, summary bullets and sections) |

See README "Maintainers: external references".

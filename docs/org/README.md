# Organization roles — who does what with this kit

This folder explains the **Claude Security Audit Kit** for every role in a software organization —
from individual engineers through security, platform, product, privacy, compliance, and executive
leadership.

It applies to **any** company size and **any** project shape. Small teams merge roles; large orgs
keep them separate. The duties stay the same.

**Start here so nobody has to ask:** [§6 FAQ](#faq--every-common-question-managers--all-roles) —
commands vs agents vs skills, reports, ownership, safety, cost, compliance, cadence, and “which
command?”. Then open your role brief below.

Each role brief (01–11) is written for **lay readers**: plain-English openers, analogies, step-by-step
duties, and multiple worked stories. They are intentionally long so managers and teammates can get
answers from the doc instead of a meeting.

**Shared company brief (any manager):** [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md)  
**Full abbreviation list:** [`../GLOSSARY.md`](../GLOSSARY.md) §0

### Abbreviations used throughout this folder (quick reference)

| Short | Full form |
|---|---|
| **IC** | Individual Contributor |
| **TL** | Tech Lead |
| **EM** | Engineering Manager |
| **VP** | Vice President |
| **AppSec** | Application Security |
| **SRE** | Site Reliability Engineering |
| **PM** | Product Manager |
| **GRC** | Governance, Risk, and Compliance |
| **CISO** | Chief Information Security Officer |
| **CTO** | Chief Technology Officer |
| **DPO** | Data Protection Officer |
| **RACI** | Responsible, Accountable, Consulted, Informed |
| **PR** | Pull Request |
| **CI** | Continuous Integration |
| **SLA** | Service Level Agreement |
| **SLO** | Service Level Objective |
| **OKR** | Objectives and Key Results |
| **KPI** | Key Performance Indicator |
| **LLM** | Large Language Model |
| **RAG** | Retrieval-Augmented Generation |
| **MCP** | Model Context Protocol |
| **HITL** | Human-In-The-Loop |
| **AI-BOM** | Artificial Intelligence Bill of Materials |
| **PII** | Personally Identifiable Information |
| **SARIF** | Static Analysis Results Interchange Format |
| **SDLC** | Software Development Life Cycle |
| **DSAR** | Data Subject Access Request |
| **DPIA** | Data Protection Impact Assessment |
| **FTE** | Full-Time Equivalent |
| **FP** | False Positive |
| **SOC** | Security Operations Center |
| **SOC 2** | System and Organization Controls 2 |

After the first expanded use in a document, the short form alone is used.

---

## 1. How different organizations use these briefs

| Your situation | How to use this folder |
|---|---|
| Startup / small team (same people wear many hats) | Read the roles you combine (e.g. Engineering Manager (**EM**) + Application Security (**AppSec**) + Platform). Use the Responsible / Accountable / Consulted / Informed (**RACI**) table as a **duty checklist**, not separate headcount |
| Mid-size product company | Assign each brief to the matching owner |
| Large enterprise / multi-business-unit | Use RACI + rollout phases; Platform distributes, AppSec governs, service teams own outcomes |
| Open-source / research / agency | Map “service owner” → maintainer; “AppSec” → whoever validates Critical findings; skip roles you don’t have |
| Single service / single repo | Individual Contributor (**IC**) + Tech Lead (**TL**) (+ one security reviewer) is enough to start |

### Example — 8-person product team
One backend lead acts as Tech Lead (**TL**) + light Application Security (**AppSec**). The Engineering
Manager (**EM**) also owns Platform install. They still publish: a READY bar, a Critical escalation path,
and a rule that hooks are never disabled.

### Example — 200-engineer division
Platform owns install and Continuous Integration (**CI**). AppSec owns Critical validation and kit-eval.
Each EM owns READY adherence on their services. Governance, Risk, and Compliance (**GRC**) consumes the
Artificial Intelligence Bill of Materials (**AI-BOM**) and control packs at audit time.

---

## 2. Role map

```text
Executive / CISO / CTO office          →  11-ciso-executive.md
        │
   Director / VP Engineering           →  04-director-vp-engineering.md
        │
   Engineering Manager                 →  03-engineering-manager.md
        │
   Tech Lead / Staff / Principal       →  02-tech-lead-staff.md
        │
   Software Engineer (IC)              →  01-ic-software-engineer.md

Cross-functional partners:
   AppSec / Product Security           →  05-appsec-security.md
   SRE / Developer Platform            →  06-sre-platform.md
   AI / ML Platform                    →  07-ai-ml-platform.md
   Product Management                  →  08-product-manager.md
   Privacy / Legal                     →  09-privacy-legal.md
   Compliance / GRC / Internal Audit   →  10-compliance-grc.md
```

```mermaid
flowchart TB
  subgraph Leadership
    CISO[CISO / Exec]
    DIR[Director / VP Eng]
  end
  subgraph Delivery
    EM[Engineering Manager]
    TL[Tech Lead / Staff]
    IC[Software Engineer]
  end
  subgraph Partners
    APPSEC[AppSec]
    PLAT[SRE / Platform]
    AIPLAT[AI / ML Platform]
    PM[Product Manager]
    PRIV[Privacy / Legal]
    GRC[GRC / Compliance]
  end
  CISO --> DIR
  DIR --> EM
  EM --> TL
  TL --> IC
  APPSEC -.->|Critical validation / method| EM
  APPSEC -.->|kit governance| PLAT
  PLAT -.->|install / CI / SARIF| IC
  AIPLAT -.->|gateway / RAG / agents| TL
  PM -.->|ship vs risk| EM
  PRIV -.->|privacy evidence| GRC
  GRC -.->|audit narrative| CISO
  APPSEC -.->|residual risk input| CISO
```

---

## 3. Document index

| # | Document | Primary reader | What you will learn (detailed layman briefs) |
|---|---|---|---|
| 01 | [`01-ic-software-engineer.md`](01-ic-software-engineer.md) | Software engineer | Commands, Source→Sink, secrets, AI PRs, escalation, DoD — with kitchen/inspection analogies |
| 02 | [`02-tech-lead-staff.md`](02-tech-lead-staff.md) | Tech lead / staff+ | READY bar, triage/ER analogy, attack chains, mentoring, architecture pressure points |
| 03 | [`03-engineering-manager.md`](03-engineering-manager.md) | Engineering manager | Policy pack, cadence, culture, capacity vs dates, upward reporting stories |
| 04 | [`04-director-vp-engineering.md`](04-director-vp-engineering.md) | Director / VP Eng | Mandate, OKRs, funding, rollout phases, exec conversation scripts |
| 05 | [`05-appsec-security.md`](05-appsec-security.md) | AppSec | Critical truth, kit governance, FP teaching, recurring-class leverage |
| 06 | [`06-sre-platform.md`](06-sre-platform.md) | SRE / platform | Blessed install, CI soft→hard, INTEGRITY runbooks, upgrade trains |
| 07 | [`07-ai-ml-platform.md`](07-ai-ml-platform.md) | AI/ML platform | Gateway/RAG/MCP defaults, HITL vs latency, AI-BOM, platform fixes |
| 08 | [`08-product-manager.md`](08-product-manager.md) | Product manager | Ship / rescope / accept, launch checklist, RFP language, trust |
| 09 | [`09-privacy-legal.md`](09-privacy-legal.md) | Privacy / legal | Evidence vs legal determination, deletion maps, vendor/logging stories |
| 10 | [`10-compliance-grc.md`](10-compliance-grc.md) | GRC / audit | Assurance ≠ certification, evidence catalog, audit-season playbook |
| 11 | [`11-ciso-executive.md`](11-ciso-executive.md) | CISO / executives | Residual risk, KPIs, board language, non-negotiables, investment |

---

## 4. Company-wide RACI

**R** = Responsible · **A** = Accountable · **C** = Consulted · **I** = Informed

| Activity | IC | TL | EM | Dir/VP | AppSec | Platform | AI Plat | PM | Privacy | GRC | CISO |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Install kit on a repo/service | C | A | A | I | C | **R** | C | I | I | I | I |
| PR diff review | **R** | A | I | I | C | C | C | I | I | I | I |
| Full release audit | **R** | A | A | I | C | C | C | C | I | I | I |
| Validate Critical / High | C | C | I | I | **A/R** | I | C | I | C* | I | I |
| Accept / defer a finding | C | **R** | A | I | A† | I | C | C | A* | C | I |
| READY / merge bar policy | C | **R** | A | A | A | C | C | C | I | I | I |
| Org-wide rollout | I | C | C | **A/R** | A | **R** | C | I | I | C | A |
| Kit version & `/kit-eval` | I | C | I | I | **A** | **R** | C | I | I | I | I |
| Use of privacy evidence | I | I | I | I | C | I | C | C | **A/R** | C | I |
| Compliance attestation | I | I | I | I | C | I | I | I | A | **A/R** | A |
| Board / residual risk | I | I | I | C | C | I | C | I | C | C | **A/R** |

\* Privacy for personal-data and regulatory conclusions.  
† AppSec must concur on Critical (and usually High).

**Small-team shortcut:** one person may be IC+TL+EM; another may be AppSec+Platform. Keep the **duties**; collapse the boxes.

---

## 5. End-to-end work flow

```mermaid
flowchart LR
  A[Change proposed] --> B[IC: diff / panel review]
  B --> C{Critical / High?}
  C -->|yes| D[Fix or escalate]
  D --> E[AppSec validates Critical]
  E --> F[TL triage / attack-chain priority]
  C -->|no| F
  F --> G{READY bar met?}
  G -->|no| H[NOT READY / defer release]
  G -->|yes| I[Merge / release]
  I --> J[Regression on next cycle]
  J --> K[EM reports trends]
  K --> L[Dir / CISO / GRC consume rollups]
```

```mermaid
flowchart TB
  subgraph Install
    I1[Platform packages kit] --> I2[Service installs]
    I2 --> I3[Self-test + integrity OK]
  end
  subgraph Review
    R1[Command e.g. /security-audit] --> R2[Blind specialist agents]
    R2 --> R3[Verifier + variants + attack chains]
    R3 --> R4[Report + SARIF + JSON]
  end
  subgraph Decide
    D1[TL triage] --> D2[EM capacity / READY]
    D2 --> D3[AppSec on Critical]
    D3 --> D4[PM launch call]
  end
  Install --> Review --> Decide
```

---

## 6. What the kit is (cross-role baseline)

The kit is a drop-in Claude Code configuration. It runs **51 specialist reviewers** (security, AI/ML,
privacy engineering signals, governance, quality) through **18 commands**, with guardrails so the
reviewer does not read or repeat secret values.

| Property | Detail |
|---|---|
| Default mode | Read-only review of the repository |
| Writes | Reports under `security-reports/` (usually gitignored) |
| Code changes | Only via explicit fix/docs commands **after human approval** |
| Network during audit | Offline by design — no live attacks |
| Company size | Works on one repo or a fleet |
| Stack focus | Tuned for Python backends with APIs and/or AI features |

It does **not** replace pen tests, AppSec judgment, or legal/compliance attestation.  
**“No findings” is not proof of safety.**

### FAQ — every common question (managers + all roles)

**Purpose of this FAQ:** after reading it, managers and team members should not need to ask
clarifying questions about what the kit is, how pieces fit, what runs, what gets written, who owns
what, safety, cost, compliance, or adoption. Deeper technical wiring (optional):  
[`../UNDERSTANDING.md`](../UNDERSTANDING.md) · [`../../COMMANDS.md`](../../COMMANDS.md) ·  
[`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md).

---

#### A. What it is / what it is not

**A1. What is this kit in one sentence?**  
An AI-assisted, multi-specialist code reviewer installed into a Python backend repo. Engineers type
a slash command; specialists analyse the repo and write evidence under `security-reports/`.

**A2. What problems does it solve?**  
Security/AI review that can’t keep up with PRs; AI risks classic scanners miss (prompt injection,
agent tools, RAG tenant bleed, secrets in LLM context); weak evidence for GRC/privacy/AI inventory;
inconsistent quality bars; “small bugs that chain into a breach.”

**A3. What is it *not*?**  

| Not this | Why |
|---|---|
| Penetration test | Does not attack running systems |
| Compliance certification / legal opinion | Engineering evidence only |
| Proof of safety when empty | “No findings” ≠ secure |
| New SaaS vendor | Runs in existing Claude Code; offline during audit |
| Autopilot that merges fixes | Changes only after a human approves a fix/docs plan |
| Replacement for AppSec / human review | Humans still triage Critical/High and accept risk |

**A4. What stack is it for?**  
Tuned for **Python backends** with APIs and/or AI (LLM, MCP, RAG, agents, ML serving). Other stacks
are out of tune — don’t force a poor fit; fund a different program.

**A5. Does it work for a 5-person startup and a 500-engineer org?**  
Yes. Small teams merge roles (one person may be TL + light AppSec). Large orgs keep Platform / AppSec
/ GRC / Privacy separate. Duties in the role briefs stay the same; headcount does not.

---

#### B. Commands, agents, skills (the “why 18 / 51 / 54” questions)

**B1. Why 18 commands if there are 51 agents?**  
**Commands = workflows you type. Agents = specialists those workflows start.** You do not need 51
slash commands. One command (e.g. `/security-audit`) often runs many agents and merges results.

| Piece | Count | Plain meaning | Who types / runs it |
|---|---|---|---|
| **Commands** | 18 | Jobs/menus: full audit, PR diff, LLM pass, quality gate… | Engineer / operator |
| **Agents** | 51 | Specialist reviewers (secrets, RAG, crypto, privacy…) | Started by a command |
| **Skills** | 54 | Written methods agents preload | Nobody — never run alone |

**B2. What are the 18 commands for, then?**  
Entry points for common jobs. Examples: `/security-audit` (full), `/security-review-diff` (PR),
`/llm-audit` (AI surface), `/quality-gate` (scorecard), `/review-panel` (multi-lens + arbiter),
`/secrets-scan`, `/docs-review`, `/compliance-map`, `/kit-eval`, `/run-agents`, …
Full list: [`../../COMMANDS.md`](../../COMMANDS.md).

**B3. How do I run just one agent?**  
`/run-agents <alias>` (e.g. `/run-agents crypto`). With no args, `/run-agents` lists aliases and
groups (`security`, `ai`, `codequality`, `governance`, `all`, …). It shows a plan and waits for OK.

**B4. What is a skill? Does each skill create a report?**  
A skill is the **method + references** an agent loads. **Skills never create files.** “Run the skill”
= run its agent via a command. 54 = 51 method skills + 3 shared bases
(`python-ai-backend-security`, `documentation-review`).

**B5. Do people need to learn all 51 agents?**  
**No.** ICs/PMs pick the command for the change. AppSec / AI platform / kit maintainers learn agents
when they own method quality. Role cheat sheets: [`01-ic-software-engineer.md`](01-ic-software-engineer.md)
§3, [`08-product-manager.md`](08-product-manager.md).

**B6. Do agents see each other’s work?**  
**Analysis agents are blind to each other on purpose** (less groupthink). Only verifier, attack-chain,
arbiter, and quality-metrics roles read across lenses. Conflict rule: **security/correctness beat
performance/style**; real trade-offs go to a **named human**.

---

#### C. Reports and what running a command does

**C1. If I execute a command, will it create report files?**  
**Yes.** Output goes under `security-reports/` (usually gitignored).

**C2. Does each of the 51 agents create its own main report?**  
**No.** Agents produce findings; the **command** consolidates. Typical shared artifacts:

| File / folder | Usually from |
|---|---|
| `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif` | `/security-audit` |
| `LLM_SECURITY_REPORT.md` | `/llm-audit` |
| `quality-gate/` | `/quality-gate` |
| `panel/<run-id>/` | `/review-panel` |
| `docs/`, `optimization/`, `evals/`, `ai-redteam/` | Matching commands |
| `runs/<run-id>/RUN_SUMMARY.md` | `/run-agents …` |
| Area notes (`findings/privacy.md`, `ai-bom.md`, …) | Specific agents when relevant |
| `.audit/trail.jsonl` | Every run (redacted tool-call evidence) |

**C3. Will it change my source code or docs?**  
**Not by default.** Audits are read-only. `/fix` and `/docs-fix` show a plan and wait for
**human approval** before writing. Headless/CI runs cannot change source (writes under
`security-reports/` only).

**C4. Are reports committed to git?**  
Normally **no** — `security-reports/` is gitignored. Teams may archive approved summaries elsewhere
per GRC policy; never commit secret values or raw exploit-detail packs to customer-facing repos.

**C5. What finding IDs will we see?**  
Security: `SEC-*`. Separate tracks (not mixed into security `findings.json`): quality `CQ-*`, docs
`DOC-*`, optimization `OPT-*`, governance `AIGOV-*` / `CTRL-*`, red-team plans `RT-*`, eval `EVAL-*`,
chains `CHAIN-*`, etc. Glossary: [`../GLOSSARY.md`](../GLOSSARY.md).

---

#### D. Who runs what / when (operating model)

**D1. What should an IC run on a normal PR?**  
`/security-review-diff base=origin/main` (or default branch). High-risk auth/billing/tenant/AI changes:
ask TL for `/review-panel` on the diff.

**D2. What before a release?**  
Full `/security-audit` + `/quality-gate`, triage to the published **READY** bar. AI-heavy releases
also `/llm-audit` (covers tools and MCP).

**D3. Recommended cadence (default)**  

| When | What |
|---|---|
| Every risky PR (or all in-scope PRs) | Diff review; panel on high-risk |
| Every release | Full audit + quality gate → READY |
| After fixes | `/security-regression` or re-diff |
| Kit/agent/skill changes | `/kit-eval` |
| New third-party skill/MCP | `/skill-vet` before install |

**D4. What is READY?**  
An **engineering** verdict your org defines (example: no open Critical/High). It is **not** a legal
sign-off, compliance certification, or automatic CISO approval.

**D5. Who owns fixing a finding?**  
Service that owns the code: IC implements, TL owns triage quality, AppSec validates Critical,
Platform owns recurring shared-infra patterns. See §7 below and the role briefs.

**D6. Who can accept risk?**  
TL proposes → EM accounts → AppSec concurs on Critical/High → Privacy when personal data/regulatory
→ exceptional launch waives via CISO path. Never “IC alone accepts Critical.”

---

#### E. Safety of the tool (secrets, production, attacks)

**E1. Can the reviewer leak our secrets?**  
Guardrails block secret files, env dumps, and unredacted sensitive output; values are masked in
reports. **Still rotate** any secret found in the repo — presence in git/history is already a
compromise. Never paste secret values into Slack/Jira/PR text.

**E2. What is INTEGRITY ALERT?**  
Guardrail/hook files no longer match the lock file. **Stop.** Investigate with Platform/AppSec.
**Do not disable hooks** to “unblock.”

**E3. Does it hit production or customer data?**  
**No.** It reviews repository content only. No live exploitation, no DoS, no production writes.

**E4. What about AI “red team”?**  
The kit writes an **authorized test plan** (`RT-*` cases) for humans later. It **never executes**
those attacks.

**E5. Is network used during an audit?**  
Offline by design for the auditor. Optional local scanners run only via kit scripts — not arbitrary
outbound calls from the agent.

---

#### F. Cost, time, CI, vendors

**F1. What does it cost?**  
Uses the **existing Claude Code subscription**. No new security-vendor SaaS. Optional scanners
(Bandit, Semgrep, Gitleaks, …) are free/open-source if installed.

**F2. How long does a run take?**  
Diff reviews are the daily fast path. A full `/security-audit` is a thorough review window (depends
on repo size and capacity) — budget it like a serious human review, not a 30-second linter.

**F3. Can we run it in CI?**  
Yes (headless form writes under `security-reports/`; source edits stay approval-gated). Many orgs
start **report-only**, then gate on Critical when false-positive rate is acceptable. Platform owns
install/CI packaging; AppSec owns method quality.

**F4. Does customer/source code leave our boundary via a new vendor?**  
The kit itself does not send audit traffic to a new security SaaS. It uses your existing Claude Code
setup. Follow your company’s Claude/AI data terms for model-provider retention.

---

#### G. Compliance, privacy, sales, customers

**G1. Can we say we are “SOC 2 / ISO / GDPR / AI Act certified” because of this kit?**  
**No.** Outputs are engineering evidence for GRC/Legal processes — not certification.

**G2. What can Sales / RFP say?**  
Use **GRC-approved** language only. Safe pattern: process description + approved AI inventory
summaries. **Never** attach raw vulnerability lists or exploit-detail reports to customers.

**G3. Are privacy findings legal advice?**  
**No.** Privacy agents produce **engineering signals** (where personal data flows, whether deletion
paths look reachable). DPO/Legal own regulatory conclusions, DPIAs, and DSAR process design.

**G4. What is an AI-BOM?**  
Artificial Intelligence Bill of Materials — inventory of models, datasets, tools, and AI services
seen in code. Useful for customer/regulator “what AI do you use?” conversations after GRC review.

---

#### H. Quality of findings (noise, disagreement, empty reports)

**H1. Will there be false positives?**  
Sometimes. A dedicated **verifier** tries to disprove security findings; severity rubrics require
reachability. Act first on **Critical/High** and attack-chain “fix these first.” If a miss or FP
repeats, AppSec improves the skill — don’t disable the kit.

**H2. What if two lenses disagree?**  
Arbiter surfaces the conflict. Security/correctness win over style/perf. Genuine product trade-offs
need a **named human** decision (usually TL/EM + AppSec).

**H3. “No findings” on a release — are we done?**  
**No.** Absence of findings is not proof of safety. Keep pen tests / AppSec judgment on the cadence
your risk profile needs.

**H4. How do we know the kit itself still works after we change it?**  
Run `/kit-eval` against answer-key suites after agent/skill/`CLAUDE.md` changes. AppSec owns the
pass bar; Platform owns rollout.

---

#### I. Adoption and leadership decisions

**I1. Is it safe to pilot?**  
Yes for a read-only pilot on one in-scope Python AI/API service: guardrails on, Critical/High +
chains for prioritisation, humans own residual risk.

**I2. Suggested 30 / 60 / 90?**  
0–30: install + baseline + fix Critical/High. 31–60: PR diff habit + READY bar. 61–90: more
services + CI SARIF. Detail: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) §12.

**I3. What decisions does leadership still own?**  
READY/merge bar; whether CI gates or report-only; risk acceptance path; customer claim language;
kit version/fleet rollout; when to require panel vs diff; funding AppSec validation capacity.

**I4. Who maintains the kit day to day?**  
**Platform** ships versions and CI. **AppSec** owns method quality, Critical validation, `/kit-eval`
thresholds. Service teams consume and fix. Nobody disables hooks without AppSec+Platform incident
handling.

**I5. Which role brief should each person open?**  

| Role | Brief |
|---|---|
| IC / SWE | [`01-ic-software-engineer.md`](01-ic-software-engineer.md) |
| Tech lead / staff | [`02-tech-lead-staff.md`](02-tech-lead-staff.md) |
| Engineering manager | [`03-engineering-manager.md`](03-engineering-manager.md) |
| Director / VP Eng | [`04-director-vp-engineering.md`](04-director-vp-engineering.md) |
| AppSec | [`05-appsec-security.md`](05-appsec-security.md) |
| Platform / SRE | [`06-sre-platform.md`](06-sre-platform.md) |
| AI/ML platform | [`07-ai-ml-platform.md`](07-ai-ml-platform.md) |
| Product manager | [`08-product-manager.md`](08-product-manager.md) |
| Privacy / Legal | [`09-privacy-legal.md`](09-privacy-legal.md) |
| GRC / Compliance | [`10-compliance-grc.md`](10-compliance-grc.md) |
| CISO / Exec | [`11-ciso-executive.md`](11-ciso-executive.md) |

**I6. Where is the one-page company brief for any manager?**  
[`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) — purpose, coverage map, operating
model, limits, cost, 30/60/90, decision checklist.

---

#### J. Quick command map (so nobody asks “which command?”)

| Situation | Command |
|---|---|
| Normal PR | `/security-review-diff <base>` |
| High-risk PR / READY verdict | `/review-panel base=<ref>` |
| Full service / release | `/security-audit` |
| AI / prompts / RAG / agents | `/llm-audit` |
| MCP / tools | `/llm-audit` |
| Credentials only | `/secrets-scan` |
| Quality scorecard | `/quality-gate` |
| Docs drift | `/docs-review` (writes via `/docs-fix` after approval) |
| Fix a finding | `/fix <ID>` (approve plan first) |
| List / run one specialist | `/run-agents` or `/run-agents <alias>` |
| Grade the kit | `/kit-eval` |
| Vet third-party skill | `/skill-vet <path>` |

Exact aliases and groups: [`../../COMMANDS.md`](../../COMMANDS.md).

---

## 7. Ownership in practice

| Topic | How it works |
|---|---|
| Fixing a finding | Service/team that owns the code (IC does the work; TL owns triage). AppSec validates Critical. Platform fixes recurring shared-infra issues |
| Accepting risk | TL proposes → EM accounts → AppSec concurs on Critical/High → Privacy concurs when personal-data/regulatory → exceptional launch waives via CISO path |
| Maintaining the kit | Platform ships versions; AppSec owns method quality and `/kit-eval` thresholds |
| PR expectation | At least diff review on risky changes; many orgs require it on all in-scope PRs |
| Release expectation | Full `/security-audit` + `/quality-gate`, then triage to the READY bar |
| READY meaning | An **engineering** verdict your org defines (example: no open Critical/High). Not a legal or CISO signature by itself |

### Example — who owns what on one High finding
A High “missing tenant filter on RAG query” appears on Service A.

1. IC who touched retrieval code investigates and drafts a fix.  
2. TL confirms it is reachable and release-blocking.  
3. AI Platform is consulted if the bug is in a shared RAG library.  
4. If launch is at risk, EM + PM decide delay vs accept; AppSec must concur on acceptance.  
5. Privacy is informed if customer documents could cross tenants.

---

## 8. Safety of the tool itself

| Topic | Detail |
|---|---|
| Secret exposure by the reviewer | Guardrails block secret files, env dumps, and unredacted sensitive output; values are masked. Still **rotate** any secret found in the repo |
| INTEGRITY ALERT | Guardrail files no longer match the lock file — stop, investigate with Platform/AppSec, do **not** disable hooks |
| Live attacks | Never. AI red-team output is a **plan** for authorized humans later |
| Production / customer data | Not modified. The kit reviews repository content only |

### Example — INTEGRITY ALERT handling
A developer sees `INTEGRITY ALERT` at session start after someone edited a hook “to unblock.” Platform
compares files to `kit.lock.json`, restores the blessed version, and AppSec treats unauthorized hook
edits as a process incident.

---

## 9. Compliance, customers, and external claims

| Topic | Detail |
|---|---|
| ISO / SOC / GDPR / AI Act “certified because of this” | **Not valid.** Outputs are engineering evidence for GRC/Legal processes |
| What to show customers | Process description + AI inventory summaries approved by GRC/Legal — **not** raw vulnerability lists |
| Sales / RFP pressure | Use approved language from GRC; never attach full exploit-detail reports |

### Example — safe customer sentence
“We run automated multi-specialist security and AI-risk reviews on in-scope services, with human
validation of high-severity issues and tracked remediation.”

### Example — unsafe customer sentence
“Our product is GDPR certified and AI-secure because we use this Claude audit kit.”

---

## 10. Adoption path (with example timeline)

| Step | Action |
|---|---|
| 1 | Pick one in-scope service (Python API/AI preferred) |
| 2 | Install → self-test → confirm guardrails verified |
| 3 | Run full `/security-audit` + `/quality-gate` |
| 4 | Fix or formally accept Critical/High |
| 5 | Make PR diff review a habit |
| 6 | Expand to the next services; platformize install/CI |

```mermaid
gantt
  title Example first 90 days
  dateFormat  YYYY-MM-DD
  section Pilot
  Install + baseline audit           :2026-01-01, 21d
  Fix Critical/High                  :2026-01-15, 21d
  section Habit
  PR diff review required            :2026-02-01, 30d
  section Expand
  Second service + CI SARIF          :2026-03-01, 30d
```

If the stack is not Python AI/API, treat this kit as out of tune and fund a separate program rather
than forcing a poor fit.

---

## 11. Suggested reading order

**Everyone:** [§6 FAQ](#faq--every-common-question-managers--all-roles) first (shared answers).  
Then your role brief.

| Role | Read first | Then |
|---|---|---|
| IC | FAQ + 01 | [`../UNDERSTANDING.md`](../UNDERSTANDING.md), [`../../COMMANDS.md`](../../COMMANDS.md) |
| Tech lead | FAQ + 02 + skim 01 | A real audit report’s attack-chain section |
| EM | FAQ + 03 + [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) | 02 |
| Director / VP | FAQ + 04 | 11 |
| AppSec | FAQ + 05 + overview | [`../AGENTS_AND_SKILLS.md`](../AGENTS_AND_SKILLS.md) as needed |
| Platform / SRE | FAQ + 06 | [`../../README.md`](../../README.md) CI sections |
| AI platform | FAQ + 07 | LLM/MCP sections in [`../../COMMANDS.md`](../../COMMANDS.md) |
| PM | FAQ + 08 | Overview §§1, 5–7, 13 |
| Privacy / Legal | FAQ + 09 | Overview privacy bullets |
| GRC | FAQ + 10 | [`../REFERENCES.md`](../REFERENCES.md) |
| CISO / Exec | FAQ + 11 | Overview §1 if more depth needed |

---

## 12. Related docs

| Doc | Purpose |
|---|---|
| [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) | One-pass manager brief |
| [`../UNDERSTANDING.md`](../UNDERSTANDING.md) | Builder mental model |
| [`../ARCHITECTURE.md`](../ARCHITECTURE.md) | Folders, hooks, phases |
| [`../GLOSSARY.md`](../GLOSSARY.md) | Terms and ID prefixes |
| [`../../README.md`](../../README.md) | Install and operate |
| [`../../COMMANDS.md`](../../COMMANDS.md) | Exact commands |

# Role brief: Director / Vice President (VP) of Engineering

**Also called:** Director of Engineering, Senior Director, Vice President (**VP**) Engineering, Head of Engineering  
**Owns:** a portfolio of teams/services  
**Your job with this kit:** **rollout, investment, Objectives and Key Results (OKRs), and portfolio risk** — not individual finding triage

**Abbreviations:** Engineering Manager (**EM**), Application Security (**AppSec**), Site Reliability Engineering / Platform (**SRE**), Continuous Integration (**CI**), Static Analysis Results Interchange Format (**SARIF**), Full-Time Equivalent (**FTE**), False Positive (**FP**), Chief Information Security Officer (**CISO**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Exec partner view: [`11-ciso-executive.md`](11-ciso-executive.md) · Shared FAQ: [`README.md`](README.md) §6 · Manager brief: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md)

---

## 0. In plain English (read this first)

You are not here to read every Medium finding. You are here to answer portfolio questions:

- Are the right services covered by a consistent review bar?  
- Are Critical/High trending the right way without destroying the roadmap?  
- Did we fund Platform + AppSec so teams don’t invent broken forks?  
- Can we survive launch reviews and audit season without heroics?

Think of the kit as a **shared fire-inspection program** for engineering: one standard method, local
teams fix their buildings, a central office keeps the inspectors calibrated, and you fund the program
and set the mandate.

This kit multiplies scarce AppSec. It is **not** a headcount replacement story (“fire AppSec, buy a
bot”). It is “AppSec stops drowning in first-pass review and spends time on Critical truth and design.”

---

## 1. Portfolio questions this kit answers

| Question | Kit’s contribution | What you look at |
|---|---|---|
| Are in-scope services covered by a consistent review bar? | Coverage metrics | % installed + audited in last 90 days |
| Are Critical/High trending the right way without killing roadmap? | Trends + SLAs | Critical open; High age p90 |
| Are Platform + AppSec funded so teams don’t fork broken installs? | Central version | Named owners; kit-eval health |
| Can we defend launches and audit season without heroics? | Reports + evidence packs | Days-to-AI-BOM; exception ageing |

```mermaid
flowchart TB
  You[Director / VP] --> Mandate[Mandate + READY org bar]
  You --> Invest[Fund Platform + AppSec maintainers]
  You --> OKR[OKRs / KPIs]
  Mandate --> EMs[EMs execute]
  Invest --> Plat[Platform distributes kit]
  Invest --> AppSec[AppSec governs method]
  OKR --> Dash[Portfolio dashboard]
  EMs --> Dash
  Plat --> Dash
  AppSec --> Dash
```

---

## 2. Decisions at your level

| Decision | Options | Typical good pattern | Layman |
|---|---|---|---|
| Scope of mandate | Voluntary → mandated on in-scope repos | Mandate PR diff + release audit for Python AI/API (or your in-scope set); expand by risk | “Seatbelts required on these cars first” |
| READY bar | Per-team vs org minimum | Org minimum; teams may be stricter | Floor, not ceiling |
| Investment | Ad-hoc vs explicit maintainer capacity | Named Platform + AppSec owners | Someone’s real job, not “when free” |
| CI enforcement | Report-only vs gate Critical | Start report-only → gate Critical when FP rate OK | Soft alarm → hard stop |
| Launch review | Optional vs required kit summary | Required for AI, payments, identity, multi-tenant data | No silent launches on trust surfaces |
| Exceptions | Who waives High | Dir + AppSec; exceptional Critical path via CISO | Adults sign the waiver |

Diff reviews are cheap; full audits are release-scoped. Quarter one usually clears baseline debt —
plan for a “mess discovery” tax.

---

## 3. Example OKRs

**Objective:** Reduce ship-time security and AI risk on in-scope services.

| Key result | Example target | How to explain to non-eng |
|---|---|---|
| Coverage | ≥ 90% in-scope services installed + audited in last 90 days | Most of our important houses got inspected |
| Hygiene | Open Critical = 0 weekly; High p90 age within SLA | No active fires; serious issues don’t age out |
| Process | ≥ 95% risky PRs with diff/panel (sampled) | High-stakes changes actually get checked |
| Quality honesty | “Not evaluated” never shown as pass in exec dashboards | Blank ≠ A+ |
| Tool assurance | `/kit-eval` meets thresholds each kit release | The inspectors themselves are tested |
| Audit readiness | AI-BOM + control-evidence available ≤ 5 days from request | No scavenger hunt before auditors arrive |

---

## 4. Operating model

```text
Director / VP Eng
 ├── Service EMs (own backlog & READY adherence)
 ├── Tech Leads / Staff (architecture bar)
 └── partners:
      ├── AppSec (method, Critical SLA, kit Accountable)
      ├── Platform / SRE (install, CI, SARIF, Responsible)
      ├── AI Platform (model/gateway/RAG defaults)
      ├── Privacy / GRC (evidence consumers)
      └── CISO office (residual risk)
```

**Anti-pattern:** every team forks the kit.  
**Pattern:** one versioned kit · Platform distributes · AppSec governs method · EMs own outcomes.

In a 10-person company you may personally be Dir + EM + AppSec. Still separate the *duties* in writing:
who validates Critical, who publishes READY, who installs.

SOC2/ISO claims do **not** come from this kit alone — GRC uses outputs as evidence.

### Funding picture (layman)
Paying for Platform + AppSec maintainers is like paying for a city inspection office. If you refuse,
every neighborhood invents its own clipboard — and then you cannot compare risk across the city.

---

## 5. Rollout phases

| Phase | Done means | Failure mode |
|---|---|---|
| 0 Pilot | 1–3 high-risk services; measure triage load | Pilot forever with no mandate |
| 1 Policy | Org READY bar + SLA published | “We’ll know it when we see it” |
| 2 Platformize | Standard install + SARIF/dashboard | Copy-paste installs drift |
| 3 Enforce | Block or ticket-gate on Critical | Gate before FP rate known → revolt |
| 4 Expand | Next stack only with a tuned program — do not pretend | Force Python kit onto mobile/Java poorly |

```mermaid
gantt
  title Example 90-day rollout
  dateFormat  YYYY-MM-DD
  section Pilot
  Select services + baseline audits     :a1, 2026-01-01, 30d
  section Policy
  Publish READY + SLA                   :a2, after a1, 15d
  section Platform
  CI + SARIF + install path             :a3, after a1, 45d
  section Enforce
  Critical gate / ticket policy         :a4, after a3, 20d
```

Monorepos need Platform support for scoped runs — do not expect multi-hour full-monorepo audits on every PR.

---

## 6. Worked examples (stories)

### Example A — Refusing team opt-out
A team says “we’ll use our own ChatGPT checklist instead.”

You treat it like refusing CI: engineering standard, clear escalation, offer Platform help to install,
do not allow a silent fork of hooks.  
**Layman:** everyone doesn’t get to invent their own seatbelt buckle.

### Example B — Funding ask
You request 0.5 FTE Platform + 0.5 FTE AppSec for kit distribution and `/kit-eval`. Finance asks for
vendor spend. Answer: no new security vendor; cost is Claude capacity already in use plus maintainer
time; benefit is AppSec leverage and fewer high-severity incident classes. Compare to one cross-tenant
AI incident.

### Example C — Exec update slide
Show: coverage 72%→91%, Critical open 0, High p90 age 19d→11d, exceptions past expiry 3→0, top
recurring class “RAG tenant filter” now owned by AI Platform. Do not paste finding dumps.  
**Layman:** show the city’s fire trend, not every smoke-detector battery SKU.

### Example D — Kit-eval regression
AppSec reports `/kit-eval` recall dropped after a kit upgrade. You block fleet rollout, Platform
rolls back the pin, AppSec investigates — same as a bad compiler upgrade.  
Never “push through” a broken assurance tool because the calendar says so.

### Example E — Expanding beyond Python
A mobile org wants “the same kit.” You commission a separate proposal rather than stretching this
Python AI/API-tuned kit into a poor fit. Honesty beats fake coverage.

### Example F — EM asks to waive READY for a partner demo
You ask: Critical? High tenant? Written accept? AppSec? If the answer is “no, but sales is excited,”
you protect the company brand and say no — or require a scoped demo environment with synthetic data.

### Example G — Portfolio dashboard lie
A dashboard paints services “green” when quality gate was “not evaluated.” You order the dashboard
fixed. Blank is blank. Fake green destroys trust when a real incident hits.

---

## 7. What you read vs delegate

| You read | You delegate |
|---|---|
| Weekly Critical/High rollup | Individual Medium triage |
| Cross-service attack-chain themes | Single-service fix design |
| Kit-eval regressions | Agent method details |
| Audit-season readiness | Evidence pack drafting |
| Cross-team blockers | Day-to-day AppSec consults |
| Exception ageing | Writing each exception ticket |

---

## 8. Conversation scripts

**To CISO:** “We mandate offline AI-assisted review on in-scope services, human validation on
Critical/High, no live testing by the tool. Residual risk stays with service owners under an org bar;
AppSec concurs on Critical.”

**To Product leadership:** “Launch reviews include kit summaries. Date vs High risk uses written
acceptance with expiry — we will not silently waive tenant isolation.”

**To Finance:** “No new security vendor required. Cost is existing Claude capacity plus maintainer
time. Benefit is AppSec leverage and fewer high-severity incident classes.”

**To an EM opting out:** “This is an engineering standard like CI. Platform will help install. Forking
hooks is not an option. Bring capacity concerns — don’t go dark.”

**To the board (one line):** “We run a consistent, offline multi-specialist review on in-scope services,
track Critical/High to SLA, and keep human validation — this reduces unknown risk; it does not certify
zero risk.”

---

## 9. Six-month success picture

Mandate is normal behavior. Critical stays at zero. CI annotations are trusted. Audit packs take days
not weeks. Recurring classes die in platform fixes. Exceptions are rare and aged deliberately. EMs can
explain READY without you in the room.

---

## 10. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Measuring vanity Info closures | Coverage + Critical/High age + exceptions |
| Underfunding Platform/AppSec owners | Named capacity before mandate |
| Allowing per-team kit forks | One blessed version |
| Counting “not evaluated” as pass | Honest dashboards |
| Forcing the kit onto untuned stacks | Separate program proposal |
| Reading every finding yourself | Read rollups; trust EMs + AppSec |

---

## 11. Decision checklist (print for pilot approval)

- [ ] In-scope service set named  
- [ ] Org READY minimum published  
- [ ] Platform owner named  
- [ ] AppSec owner named for Critical + kit-eval  
- [ ] CI plan: report-only first, then Critical gate criteria  
- [ ] Launch review requires kit summary for AI/payments/identity/multi-tenant  
- [ ] Exception path written (who signs High waivers)  
- [ ] Quarterly KPI review on the calendar  

When checked, this is a **funded program**, not a side experiment.

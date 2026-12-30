# Role brief: Engineering Manager (EM)

**Also called:** Engineering Manager (**EM**), development manager, team lead (manager track)  
**Reports to:** Director / Head of Engineering / Vice President (**VP**)  
**Manages:** Individual Contributors (**ICs**) and often a Tech Lead (**TL**)  
**Your job with this kit:** turn a tool into a **team operating system** — cadence, Service Level Agreements (**SLAs**), capacity, culture, honest risk reporting

**Abbreviations:** Application Security (**AppSec**), Product Manager (**PM**), Governance, Risk, and Compliance (**GRC**), Pull Request (**PR**), Key Performance Indicator (**KPI**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Also read: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

You do not need to become a security researcher. You need the team to treat security and AI risk the
way you already treat **reliability** and **on-call**:

- There is a published bar (“we don’t ship if Critical is open”).  
- There is a cadence (every PR / every release).  
- There is capacity (someone’s time is reserved for Highs).  
- There is culture (finding a bug early is praise, not shame).  
- There is honest upward reporting (counts and trends, not vibes).

This kit is leverage: consistent reviews without waiting days for a central security consult. If you
treat it as an optional linter, you still own the incident when a leaked key or tenant bleed ships.

**You typically do not run every command yourself.** You ensure they happen, spot-check reports, and
own exceptions.

---

## 1. Why this sits with the EM

Security and AI review do not scale if they only live in a central ticket queue. **Service/project owners
own outcomes.** This kit gives your team:

| Benefit | Everyday meaning |
|---|---|
| On-demand review | “We don’t wait a week for a security meeting to look at a PR” |
| Visible backlog | Critical/High/age like a reliability backlog |
| Launch evidence | Something concrete for launch review besides “we were careful” |
| Incident learning | “Would the kit have caught this?” becomes a real retro question |

```mermaid
flowchart TB
  Policy[You publish team policy] --> Cadence[Cadence: PR / release / planning]
  Cadence --> Backlog[Security + quality backlog]
  Backlog --> Capacity[Capacity vs features]
  Capacity --> Up[Report trends to Director]
  Partners[AppSec / Platform / Privacy / PM] --> Policy
```

---

## 2. Accountabilities

| You are Accountable for | How the kit helps | Layman check |
|---|---|---|
| Team ships within published READY bar | Panel / diff + clear policy | Can a new PM find the bar without asking you? |
| Capacity for security fixes vs features | Attack-chain ranking reduces thrash | Did you reserve points for Highs this sprint? |
| No surprise Criticals at launch | Release audit on the checklist | Was audit on the launch doc? |
| Healthy culture (findings ≠ blame) | Verifier cuts noise; you set tone | Do people hide findings? |
| Honest upward reporting | Counts + trends, not vibes | Would you say the same numbers to your Director? |

You are **not** Accountable for kit correctness (AppSec/Platform) or legal attestation (GRC/Legal).

---

## 3. Team policy pack (publish this)

Copy, adapt, publish in the team handbook. Silence = chaos at launch.

| Policy | Example rule | Why |
|---|---|---|
| PR review | Risky paths require diff review; auth/PII/LLM/billing require panel | High-stakes rooms get more inspectors |
| READY bar | TL drafts; you **approve** and publish | One definition of “done” |
| SLA | Critical → same-day AppSec escalate; High → fix or accept ≤ 14 days; Medium → groom biweekly | Age is risk |
| Secrets | Any secret finding → rotate + incident-lite; no exceptions | Keys under doormats are never “later” |
| Hooks | Disabling guardrails = priority process violation | Like disabling CI to merge faster |
| Risk acceptance | Written, owner, expiry ≤ 90 days; AppSec concur on High+ | Temporary means temporary |

Mandate Critical/High hygiene and deliberate accepts — not “close every Info forever.”

### Sample READY blurb you can paste
> **READY:** no open Critical; no open High without a ticket owner and date ≤ 14 days and AppSec
> concur if security High; no live secrets. **NOT READY:** open Critical, live secret, or cross-tenant
> High without mitigation. READY is an engineering bar, not a legal certification.

---

## 4. Cadence

| Ritual | Kit usage | Your question in the room |
|---|---|---|
| Sprint / iteration planning | Open Highs + expired accepts | “What’s the capacity tax?” |
| Launch review | Full audit summary | “Any Critical/High or chain-breaker?” |
| 1:1s | Noise vs signal per IC | Training or scope tuning? |
| Retro after incident | Would the kit have caught it? | Gap → AppSec/Platform |
| Quarterly planning | Quality gate + debt | Invest or accept deliberately |

**Minimum recommended:** diff review on PRs · full audit + quality gate each release · regression after fix waves.

```mermaid
flowchart LR
  PR[Every PR] --> Diff[Diff / panel]
  Rel[Every release] --> Full[Full audit + quality gate]
  Fix[After fixes] --> Reg[Regression]
  Diff --> EM[EM reviews exceptions]
  Full --> EM
  Reg --> EM
```

### Layman calendar picture
- **Daily/PR:** quick walkthrough of the rooms you renovated.  
- **Release:** full house inspection + quality scorecard.  
- **After fixes:** “Did the leaks stay closed?”  

---

## 5. People management detail

| Situation | Move | What not to do |
|---|---|---|
| Strong IC ignores Highs | Coaching + READY enforcement | Joke it away in standup |
| Junior flooded by Mediums | TL pairs on triage; teach confidence vs severity | Demand “close all tickets” |
| Staff wants to waive security for a date | Escalate early with PM — do not privately override | Silent Slack “LGTM” |
| On-call + audit week | Slip features, not Criticals | Expect heroes to do both at 100% |
| Performance / promo | Reward prevention and better tests on critical paths | Only reward feature velocity |
| Someone disabled hooks | Process violation; restore; involve AppSec/Platform | “Don’t do it again” without restoring |

Praise early find/fix. Do not shame first-time Mediums. Escalate ignored Highs or disabled hooks.

### 1:1 prompt bank
- “Which finding taught you something this month?”  
- “Is the kit noisy, or are we avoiding triage?”  
- “Any High older than SLA? What’s blocking it?”  
- “Did anyone ask you to skip review for a date?”  

---

## 6. Worked examples (stories)

### Example A — First month baseline
Your team installs the kit. Full audit returns 2 Critical, 11 High, 40 Medium.

1. Stop feature crunch for Critical/High week (like stopping a product push during a Sev-1).  
2. Rotate secrets immediately.  
3. TL sequences attack-chain breakers.  
4. You report to Director: “Baseline debt; Critical→0 by Friday; High SLA clock started.”  
5. You do **not** ask ICs to “also close all Mediums this sprint.”

**Layman:** when you discover the building has two active fires and forty scratched walls, you put out
fires first — you do not schedule a painting party.

### Example B — PM date pressure
Launch is Wednesday. Panel says NOT READY (one High tenant filter).

1. You host EM + PM + TL (+ AppSec).  
2. Options: delay; cut the feature; emergency fix; written accept (rare).  
3. You refuse a Slack “LGTM ship it.”  
4. Outcome documented in the launch record.

**What you say to PM:** “I’m protecting the launch email you’ll send customers when this goes wrong —
let’s pick delay, cut, or a real fix.”

### Example C — Feature flag as mitigation
A High can be mitigated by disabling the new tool behind a flag.

1. Accept only with ticket, owner, expiry, AppSec concur.  
2. Flag-off is temporary; root fix remains scheduled.  
3. Expired accepts appear in your biweekly grooming.  
4. Turning the flag **on** later is a new READY event — not a silent toggle.

### Example D — You are also the Tech Lead
Publish READY and SLA anyway so Product and leadership can inspect the process without a meeting.
Dual-hat is fine; tribal knowledge is not.

### Example E — Upward one-liner
To your Director: “We require diff reviews and release audits; Critical=0; High SLA 14d; AppSec
validates Criticals; accepted risks are listed with owners.”

### Example F — Culture slip
An IC jokes in standup: “Kit found my secret again, lol.” Team laughs and moves on.

You follow up in 1:1: rotate if needed, thank them for not hiding it, and tell the team in the next
standup that early finds are celebrated. Humor is fine; skipping rotation is not.

### Example G — Capacity math
TL estimates 3 engineers × 2 days to clear Highs that block launch. Roadmap wants a new feature.

You present PM with the trade: “Launch with READY, or feature with NOT READY. Not both this week.”
That is product management with a spine — and it is your job to surface the fork clearly.

---

## 7. Team dashboard metrics

| Metric | Why | Bad look |
|---|---|---|
| Open Critical | Always 0 outside active response | “We’ll get to it Monday” for a live key |
| High age p50 / p90 | Delivery health | Highs older than SLA with no owner |
| % releases with audit completed | Process adherence | “We skipped because busy” |
| % risky PRs with diff/panel | Leading indicator | Auth PRs with zero review |
| Accepted risks past expiry | Governance smell | Waivers from last quarter still “temporary” |
| Recurring finding class | Training or architecture debt | Same RAG bug every sprint |

Avoid vanity metrics such as “thousands of Info findings closed.”

---

## 8. Cross-org coordination

| Partner | When you ping them | Example |
|---|---|---|
| AppSec | Criticals, novel classes, High READY exceptions | Live key; weird SSRF |
| Platform / SRE | Install failures, CI, INTEGRITY ALERT, SARIF | Hooks edited; CI printing secrets |
| AI Platform | New agents, gateways, RAG tenancy | Shared cache bleed |
| Privacy | Deletion/export gaps, sensitive data types | Vectors not erased |
| PM | Launch risk vs date | NOT READY Wednesday |
| GRC | Audit-season evidence | AI-BOM request |
| Director | Cross-team blockers; portfolio rollup | Shared lib owned elsewhere |

---

## 9. Load, cost, and capacity

Full audits use Claude capacity and eng triage time — budget them like design reviews. Month one is
heavier (baseline debt). Steady state is PR diffs plus targeted full runs.

If Medium volume is high, narrow scope with the TL (paths, packs) before asking for emergency headcount.

**Layman:** the first deep clean of a neglected apartment takes a weekend; weekly tidying is shorter.
Do not promise leadership “zero overhead after install.”

---

## 10. First-week and 90-day outcomes

**This week:** approve READY bar → add release checklist item → pick one service for baseline full audit.

**In 90 days:** PR habit stuck; Critical stays 0; High age within SLA; launch reviews include a kit summary;
nobody disables hooks; expired accepts are groomed.

### 90-day checklist
- [ ] READY + SLA published  
- [ ] Diff review expected on in-scope PRs  
- [ ] Release checklist includes audit + quality gate  
- [ ] Critical = 0 sustained  
- [ ] High SLA met or exceptions written  
- [ ] Director can quote your metrics without a scramble  

---

## 11. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Treating the kit as “AppSec’s tool” | Own team outcomes |
| Ordering 100% finding closure | Critical/High + deliberate accepts |
| Hidden waivers in chat | Written exceptions |
| Celebrating Low cleanup during an open Critical | Reorder the backlog |
| Letting hooks get disabled to “go faster” | Process violation; restore immediately |
| Surprising PM on launch day | Put kit summary on the launch template early |

---

## 12. How this brief connects

| If you need… | Open |
|---|---|
| Shared company Q&A | [`README.md`](README.md) §6 FAQ |
| Manager one-pass brief | [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) |
| What TLs decide | [`02-tech-lead-staff.md`](02-tech-lead-staff.md) |
| What ICs run | [`01-ic-software-engineer.md`](01-ic-software-engineer.md) |
| What Directors fund | [`04-director-vp-engineering.md`](04-director-vp-engineering.md) |

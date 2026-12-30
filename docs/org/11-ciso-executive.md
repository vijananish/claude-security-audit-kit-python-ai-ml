# Role brief: Chief Information Security Officer (CISO) / Executive Leadership

**Readers:** Chief Information Security Officer (**CISO**), Deputy CISO, Chief Technology Officer (**CTO**), Head of Security, Chief AI Officer, Vice President (**VP**) Risk, founders in small companies, board technology/risk briefers  
**Your job with this kit:** understand **risk reduction, residual risk, and governance** — approve the program, not the pull requests

**Abbreviations:** Application Security (**AppSec**), Governance, Risk, and Compliance (**GRC**), Large Language Model (**LLM**), Retrieval-Augmented Generation (**RAG**), Pull Request (**PR**), Continuous Integration (**CI**), Key Performance Indicator (**KPI**), Service Level Agreement (**SLA**), Full-Time Equivalent (**FTE**), False Positive (**FP**), Security Operations Center (**SOC**), Artificial Intelligence Bill of Materials (**AI-BOM**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Depth: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

You do not merge PRs and you should not live in finding queues. You decide whether this capability is
an **owned control** in your security program:

- Mandate it on the right services?  
- Fund Platform + AppSec maintainers?  
- Accept that READY is an engineering bar — not your automatic signature on every launch?  
- Keep pen tests and detection funded (this kit does not replace them)?  
- Forbid “certified secure by this tool” marketing?  

**Analogy:** approving city-wide smoke-detector standards and inspection capacity — not personally
checking every apartment’s battery.

Adopting the kit **reduces unknown risk** and improves evidence. It does **not** reduce residual risk
to zero. Document what remains.

In a startup where the CEO/CTO is also “CISO,” still name duties: who validates Critical, who can accept
risk, who is forbidden from disabling hooks.

Agency/client delivery: treat the client environment as production trust; do not ship silent Highs.

---

## 1. One-page leadership language

**Capability:** An offline, read-only, multi-specialist AI-assisted review kit for **Python AI/API backend**
repositories. Fifty-one specialist reviewers cover classic application security, AI/LLM/agent/RAG/ML-platform
risk, privacy engineering signals, governance evidence, and code quality.

**Business outcome:** Faster, consistent first-pass assurance where human AppSec cannot scale; earlier
detection of credential leakage, cross-tenant AI data exposure, and unsafe agent tools; auditable artifacts
for GRC — without requiring a new security vendor or live attacks against production.

**Controls on the tool itself:** fail-closed secret guardrails, integrity verification, human approval before
any code change, no internet during audit, findings treated as leads with human validation on Critical/High.

**Residual risk you still own:** Static analysis cannot prove absence of vulnerabilities; pen tests and
runtime detections remain mandatory; compliance certifications remain GRC/Legal processes; scope excludes
stacks the kit is not tuned for.

**Ask of leadership:** Endorse a mandate for in-scope services (PR diff + release audit), fund Platform +
AppSec maintainers, accept that READY means an engineering bar — not an automatic executive signature on
every launch.

```mermaid
flowchart TB
  Program[Kit program] --> Reduce[Reduces unknown risk in-scope]
  Program --> Evidence[Produces GRC evidence]
  Program --> Residual[Leaves residual risk]
  Residual --> You[You own residual narrative]
  Reduce --> KPIs[Coverage / Critical / High age]
  Evidence --> Audit[Audit readiness]
```

### Elevator version (30 seconds)
“We install a disciplined, offline multi-specialist reviewer on our Python AI/API services. Teams fix
Critical/High to a published bar; AppSec validates Criticals; GRC gets evidence — not certification.
It multiplies AppSec; it does not replace pen tests or legal attestation.”

---

## 2. What it reduces vs what it does not replace

| Reduces (when adopted well) | Does not replace | Layman |
|---|---|---|
| Unknown secrets in code/history/prompts | Vault/KMS architecture & rotation ops | Finds keys under doormats; doesn’t build the safe |
| Repeatable AppSec blind spots on PRs | Human design review for novel systems | First pass ≠ architecture judgment |
| AI-specific classes scanners miss | Authorized AI red-team *execution* | Plans ≠ attacking prod |
| Inventory ignorance (models/tools) | Contractual vendor risk management | BOM ≠ contract |
| Undocumented accepted risk | Enterprise risk-register discipline | Tickets with expiry ≠ risk forum |
| Inconsistent security/quality storytelling | Production detection & response (SOC) | Review ≠ SOC monitoring |

The SOC does **not** run this kit — eng/AppSec/Platform do. SOC consumes detections.

Keep pen tests. This kit does not replace runtime assurance.

---

## 3. Governance model

```text
CISO / CTO / Security leadership
 ├── AppSec Accountable — method, Critical truth, kit quality gates
 ├── Eng Director/VP Accountable — coverage mandate, READY org bar, capacity
 ├── Platform Responsible — fleet install, CI, integrity
├── AI Platform Accountable — shared AI control defaults
├── Privacy/Legal Accountable — regulatory conclusions
├── GRC Accountable — attestations & audit response
 └── Service EMs Accountable — fixing & local risk acceptance under policy
```

**Non-negotiables**

1. No disabling of kit guardrails.  
2. Critical findings → AppSec + rotate secrets if applicable.  
3. Written exceptions with expiry.  
4. Kit upgrades gated on `/kit-eval`.  
5. No marketing claim of “certified secure” from kit reports alone.

Vendor concentration on the model provider is the same class of dependency as existing AI coding tools;
offline audit mode limits new egress; analysis quality remains a third-party dependency to manage.

---

## 4. Executive KPIs (quarterly)

Prefer coverage + Critical/High trends + exception ageing over one magic “security score.”

| KPI | Healthy | Board-friendly sentence |
|---|---|---|
| In-scope coverage | High % audited within policy window | “Most in-scope services inspected recently” |
| Open Critical (org) | 0 sustained | “No open Critical fires” |
| High age p90 | Within published SLA | “Serious issues don’t rot” |
| Exception hygiene | Very low % past expiry | “Temporary waivers stay temporary” |
| Kit-eval | Above AppSec thresholds each release | “The reviewer itself is tested” |
| Material incidents in covered classes | Down over time | “Fewer of the bugs this program targets” |
| Audit evidence lead time | Days, not weeks | “We don’t scramble for auditors” |

Update cadence: quarterly KPIs; immediate notice on org-wide Critical or INTEGRITY incidents affecting many repos.

### Why refuse a single 0–100 score
A composite can hide “Critical = 2” behind “we closed 5,000 Infos.” Give a small KPI set instead.

---

## 5. Investment framing

| Cost | Benefit | Comparison |
|---|---|---|
| Existing Claude spend (incremental tokens) | AppSec leverage across many PRs | vs hiring linear AppSec headcount for first-pass |
| Partial/full FTE Platform + AppSec maintainers | Avoid N broken forks | vs every team inventing a snowflake |
| Eng triage time (esp. first quarter) | Fewer high-severity incidents from known classes | vs one cross-tenant AI incident |
| No new scanner vendor required | Optional open-source scanners only | vs another SaaS contract |

Compare to the cost of one cross-tenant AI data incident or a leaked cloud key.

---

## 6. Decisions only leadership should make

| Decision | Guidance | Layman |
|---|---|---|
| Org-wide mandate vs voluntary | Mandate for in-scope; expand by risk | Seatbelts on these cars first |
| Blocking CI on Critical | Yes after FP rate acceptable | Soft alarm → hard stop |
| Launch with open High | Rare; leadership + Eng + written expiry | Adults sign the waiver |
| Public claims | GRC/Legal only | No freelance “certified” |
| Funding AI red-team to execute kit plans | Separate program — recommended for top AI products | Recipes need a kitchen with rules |
| Expanding beyond Python AI/API | New program proposal | Don’t fake coverage |

---

## 7. Crisis use

| Event | Kit’s role | Not its role |
|---|---|---|
| Suspected secret leak | Secrets scan + history discipline; **rotate first** | Containment tooling / key vault ops |
| AI data bleed between tenants | RAG/embedding/privacy sections; AppSec validate | Live traffic blocking |
| Regulator asks AI inventory | AI-BOM export | Legal classification |
| “Did process fail?” | Trail + whether review was skipped on the change | Blame theater without facts |

The kit is for **assurance and process forensics**, not incident containment tooling.

---

## 8. Worked examples (stories)

### Example A — Board update
You report: in-scope coverage 88%; Critical open 0 for 12 weeks; High p90 age 14 days; two exceptions
active with dates; kit-eval pass on last upgrade; one tenant-RAG class closed via AI Platform. Residual
risk: static analysis limits; pen test schedule unchanged.

### Example B — Marketing draft
Marketing writes “AI-certified secure with Claude audits.”

You block. Replace with: “We perform automated multi-specialist security and AI-risk reviews on in-scope
services, with human validation of high-severity issues.”

### Example C — Launch waiver
Product wants to launch with an open High. You require Eng VP + AppSec + written expiry + customer-impact
note. If denied, launch slips — that is the control working.

### Example D — INTEGRITY wave
Twenty repos alert after a bad script edited hooks. Platform rolls back; AppSec investigates; you get a
same-day incident note — process integrity is part of security posture.

### Example E — “Single score” request
Finance wants one number 0–100. You provide a small KPI set instead (coverage, Critical, High age,
exceptions). A single composite hides whether Critical is non-zero.

### Example F — “We can cut pen tests now”
A VP suggests canceling pen tests because the kit exists.

You refuse. Static review ≠ runtime assurance. Keep both; tell Finance why.

### Example G — Founder dual-hat startup
You are CTO and de-facto CISO. You still write on a wiki: who validates Critical (you or a contractor),
who can accept High risk (you + eng lead), hooks never disabled. Dual-hat without written duties becomes
tribal chaos at the first launch crunch.

---

## 9. Safe vs unsafe external language

| Safe | Unsafe |
|---|---|
| “We perform automated multi-specialist security and AI-risk reviews on in-scope services, with human validation of high-severity issues.” | “Our AI is certified secure by this tool.” |
| “We maintain an AI inventory from code for governance.” | “We are GDPR compliant because of this kit.” |
| “Red-team *plans* are produced for authorized testing.” | “We continuously pen test with this kit.” |
| “Findings are tracked to SLA with human validation on Critical.” | “Zero residual risk.” |

---

## 10. One-year success picture

In-scope mandate is normal. Critical stays at zero. Audit packs are routine. No one confuses kit green
with certification. Residual risk is explicit. Pen test and detection programs remain funded. Board
updates use the KPI set without a scramble.

For more depth: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) §1 and §§8–13.  
Shared Q&A for every role: [`README.md`](README.md) §6 FAQ.

---

## 11. Leadership decision checklist

- [ ] Endorse in-scope mandate  
- [ ] Fund Platform distribution + AppSec kit governance  
- [ ] Approve org READY / exception policy  
- [ ] Require human validation on Critical  
- [ ] Forbid public certification claims from kit alone  
- [ ] Keep pen test + detection programs funded  
- [ ] Review quarterly KPIs in risk/leadership forum  
- [ ] Confirm residual-risk narrative is written  

When checked, the program is an **owned control**, not a side project.

---

## 12. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Treating adoption as residual risk = 0 | Document residual risk |
| Letting SOC “own” the kit | Eng/AppSec/Platform operate |
| Approving certification marketing | GRC/Legal language only |
| One magic score | KPI set |
| Defunding pen tests after kit rollout | Keep runtime assurance |
| Reading every Medium yourself | Read rollups; trust the operating model |

---

## 13. What to read once, then delegate

| Read once | Then delegate |
|---|---|
| This brief + Overview §1 | Day-to-day triage |
| FAQ §6 (shared mental model) | Command mechanics |
| Quarterly KPI pack | Individual ticket debates |
| Exception ageing summary | Writing each exception |
| Kit-eval pass/fail on upgrades | Agent method details |

You are succeeding when the board can explain the program in one minute, marketing cannot freelance
certification claims, and Critical stays at zero without you living in GitHub.

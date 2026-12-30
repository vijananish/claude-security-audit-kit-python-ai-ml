# Role brief: Application Security (AppSec) / Product Security

**Also called:** Application Security (**AppSec**), product security, security engineering, AI security  
**Partners with:** every engineering team, Platform, AI Platform, Chief Information Security Officer (**CISO**), Governance, Risk, and Compliance (**GRC**)  
**Your job with this kit:** own **method quality, Critical Service Level Agreement (SLA), severity truth, and kit governance** — scale yourself through service teams

**Abbreviations:** Static Application Security Testing (**SAST**), Software Composition Analysis (**SCA**), Pull Request (**PR**), Large Language Model (**LLM**), Model Context Protocol (**MCP**), False Positive (**FP**), Mean Time To Validate (**MTTV**), Static Analysis Results Interchange Format (**SARIF**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Shared FAQ: [`README.md`](README.md) §6 · Agents detail: [`../AGENTS_AND_SKILLS.md`](../AGENTS_AND_SKILLS.md)

---

## 0. In plain English (read this first)

You cannot personally review every PR across a growing fleet. This kit is how you give every team a
**disciplined first pass** — with source→sink thinking, a verifier that tries to disprove bad findings,
and SARIF/JSON that fits the dashboards you already have.

Your enduring jobs do not go away:

- **Severity truth** on Critical (and disputes on High)  
- **Kit quality** (skills/agents, `/kit-eval`, edition-correct LLM IDs)  
- **Secret incidents** with the service team  
- Saying clearly when the kit is **wrong**  

Think of yourself as the **medical board** for a network of clinics: clinics run the checkups; you
validate the scary diagnoses, improve the protocols when false alarms repeat, and forbid anyone from
unplugging the safety equipment.

Keep pen tests and human design review. This is structured static analysis, not a full replacement.

---

## 1. Why AppSec should champion this

| Without the kit | With the kit |
|---|---|
| Unstructured “ask ChatGPT if this is safe” | Fixed method, evidence, trail |
| AppSec is the bottleneck for every PR | Teams self-serve first pass |
| AI risks invisible to classic SAST | Dedicated LLM/agent/RAG/MCP lenses |
| Weak audit trail | Redacted trail + SARIF |
| Recurring bugs rediscovered forever | Themes → skill tweaks + platform patterns |

```mermaid
flowchart LR
  Teams[Service teams run kit] --> Findings[Findings]
  Findings --> Crit{Critical/High?}
  Crit -->|Critical| You[You validate]
  Crit -->|High consult| You
  Crit -->|Medium/Low| Teams
  You --> Truth[Confirm / downgrade / reject]
  Truth --> Fix[Team fixes]
  Themes[Recurring themes] --> Kit[You improve skills/agents]
  Themes --> Patterns[Central secure patterns]
```

If you have no separate AI security team, these AI agents are how you cover that surface until you staff
specialists.

---

## 2. RACI

| Activity | You | Layman |
|---|---|---|
| Severity truth on Critical; disputes on High | **A** | You say if the fire is real |
| Kit method quality; agent/skill changes | **A** (Platform may **R** ship) | You own the checklist quality |
| `/kit-eval` thresholds | **A** | You set the exam pass mark |
| Secret-incident response with service team | **A/R** with EM | Rotate first, argue later |
| Writing application fixes | **C** (team **R**) | You advise; they patch |
| Compliance attestation | **C** (GRC **A**) | You don’t sign SOC 2 alone |
| Live pen test / red-team execution | Program **A** — kit only writes AI **plans** | Plans ≠ attacks |

Minimum staffing pattern: a **named owner** for the Critical queue and kit-eval — even partial FTE —
beats an unowned tool.

---

## 3. Operating model

### Intake
| Severity | Handling | Everyday SLA |
|---|---|---|
| Critical | P0 / page per org preference; validate reachability same day | “Is this house on fire *today*?” |
| High | Team owns; AppSec consult SLA (e.g. ≤ 2 business days) if asked | Office hours, not abandonment |
| Recurring class (≥ N services) | Central pattern doc + kit skill tweak | Stop whack-a-mole |

### Validation checklist (Critical/High)
1. Reachable in *this* deployment topology?  
2. Existing control the agent missed?  
3. Exploitability vs noisy SAST-style hit?  
4. Correct CWE / OWASP / LLM **edition** ID?  
5. Fix guidance safe (does not weaken auth/tenant filters)?  

Document downgrades so teams learn — a silent downgrade teaches nothing.

### Kit governance
- No team disables hooks  
- INTEGRITY ALERT = investigate before continue  
- Skill/agent changes need AppSec review + `/kit-eval` non-regression  
- Track edition-sensitive LLM IDs (2025 vs 2026)  
- Discourage `--no-verify`; allow only with documented exception  

CI gating: start with Critical after FP rate is acceptable; expand to High later.

---

## 4. Mapping to programs you may already run

| Existing program | Relationship | Layman |
|---|---|---|
| SAST / SCA / secrets scanning | Complementary; kit adds AI/agent/RAG/business-logic | Different metal detectors |
| Secure design review | Feed threat-model + attack-chain outputs | Bring evidence to the design meeting |
| Bug bounty | Not a replacement; may reduce duplicate classic reports | Still pay hunters for runtime creativity |
| AI red team | Consume `RT-*` plans; execute only under rules of engagement | Recipe ≠ cooking in prod |
| Security champions | Champions = TL/EM running kit locally | Local coaches |
| Detection engineering | Logging-detection findings → detection roadmap | “Would we notice?” |

When kit and classic SAST disagree, investigate both; document the resolution.

---

## 5. Severity alignment

| Kit severity | Typical incident mapping | Story |
|---|---|---|
| Critical | Sev0/1 potential — live cred, RCE, cross-tenant at scale, unauth | Keys on GitHub; anyone opens any tenant |
| High | Sev1/2 — authz holes, prompt→tool exfil, sensitive deletion misses | Normal user hits admin; AI exports data |
| Medium | Hardening / conditional | Real, but needs conditions or limited blast radius |
| Low / Info | Backlog / education | Teach, don’t page |

Do not let “AI said Critical” bypass your rubric — and do not dismiss AI/LLM classes as “theoretical”
by default. Prompt→tool→money is as real as broken authz.

---

## 6. Worked examples (stories)

### Example A — Critical secret in history
Kit flags a cloud key in git history.

1. Instruct rotate **now**.  
2. Confirm key disabled at provider.  
3. Ticket history purge separately.  
4. Finding is the detection signal — rotation is the containment.

**Layman:** finding a photo of your house key online is step one; changing the locks is step zero that
people skip when they only “delete the photo.”

### Example B — Downgrade with teaching
Agent reports Critical SSRF. You find a strict URL allowlist enforced in middleware the agent missed.

1. Downgrade or reject with explanation.  
2. Ask team to add an allowlist regression test.  
3. If the miss repeats, improve the skill’s false-positive notes.  
4. Thank the team for not disabling the kit over one FP.

### Example C — Recurring RAG tenant bug
Three services show the same High.

1. Stop asking each EM to invent a one-off.  
2. Partner with AI Platform for a shared library fix.  
3. Track “class closed centrally” as an AppSec leverage metric.

**Layman:** if three restaurants fail the same fridge thermometer check, fix the supplier — don’t
write three unrelated corrective essays.

### Example D — GRC wants “control = green kit”
Explain: reports are evidence artifacts, not sole operating effectiveness. Offer sampled validation
records and exception registers instead. Protect them from a false sense of certification.

### Example E — Edition churn
LLM Top 10 renumbers. You update skills to require edition tags, re-run `/kit-eval`, and brief EMs
that old IDs in tickets need crosswalk notes. Boring work; prevents years of confused tickets.

### Example F — Team wants `--no-verify` always
A team disables verification “because it’s slow.”

1. Deny as standing policy.  
2. Allow one-off documented exception for a scoped experiment.  
3. Measure whether verifier was catching FPs they cared about — usually it was.

### Example G — Champion burnout
A security champion is drowning validating every Medium for their org.

1. Reset expectations: teams own Mediums; you own Critical truth.  
2. Publish office hours.  
3. Push recurring themes to platform patterns so champions stop being human lint.

---

## 7. Metrics

| Metric | Intent | Healthy story |
|---|---|---|
| MTTV Critical (find → validated) | Responsiveness | Same-day clarity |
| False-positive rate on validated sample | Trust | Teams believe Criticals |
| % in-scope coverage | Scale | Fleet not a random sample |
| Recurring classes closed centrally | Leverage | AppSec multiplies |
| Kit-eval recall/precision trend | Tool quality | Upgrades don’t quietly rot |
| Exceptions past expiry | Governance | Temps stay temporary |

---

## 8. Messages to service teams

- Findings are **leads**; Critical/High need human confirmation  
- Never paste secrets into tickets — IDs + masked values only  
- Attack-chain breakers beat Low cleanup  
- We partner on architecture; we do not pair on every Medium  
- Disabling hooks is a security incident, not a productivity hack  
- “Needs verification” means investigate, not ignore  

### Office-hours one-liner
“Bring Critical/High with file:line and what you already tried. Don’t bring fifty Infos.”

---

## 9. Success picture

Teams trust the queue. Critical false positives are rare. Recurring classes die in platform/patterns.
`/kit-eval` stays stable across upgrades. Exceptions are explicit and aged. You spend more time on
design and novel classes than on first-pass secret grepping.

---

## 10. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Rubber-stamping AI Criticals | Validation checklist |
| Dismissing LLM findings as hype | Threat-model them like other authz issues |
| Letting teams disable hooks | Integrity + process response |
| Owning every Medium fix | Push ownership to service teams |
| Shipping kit changes without eval | `/kit-eval` gate |
| Competing with SAST instead of composing | Document when each tool wins |

---

## 11. First 30 days if you inherit the kit

| Week | Focus |
|---|---|
| 1 | Name Critical queue owner; read FAQ §6; verify hooks/self-test green on pilot |
| 2 | Validate every open Critical; rotate secrets; publish consult SLA |
| 3 | Sample FP rate; decide CI soft vs hard; meet AI Platform on top recurring AI class |
| 4 | Run `/kit-eval`; set pass thresholds; brief EMs on READY vs AppSec role |

You are succeeding when Critical means something, teams don’t fear the tool, and upgrades are gated
like compiler upgrades — not like blog posts.

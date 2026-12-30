# Role brief: Tech Lead (TL) / Staff / Principal Engineer

**Also called:** Tech Lead (**TL**), staff engineer, principal engineer, team architect  
**Reports to:** Engineering Manager (**EM**) or Director  
**Your job with this kit:** make reviews *decisive* — triage, attack-chain priority, READY bar, architecture trade-offs

**Abbreviations:** Application Security (**AppSec**), Retrieval-Augmented Generation (**RAG**), Large Language Model (**LLM**), Model Context Protocol (**MCP**), Human-In-The-Loop (**HITL**), Pull Request (**PR**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Shared FAQ: [`README.md`](README.md) §6 · IC brief (what your engineers follow): [`01-ic-software-engineer.md`](01-ic-software-engineer.md)

---

## 0. In plain English (read this first)

If ICs are the people walking through the house with smoke detectors, **you are the person who decides
whether the house is safe enough for guests tonight.**

The kit will produce many notes. Some are “the stove is on fire” (Critical). Some are “maybe paint the
fence” (Low). Your job is to:

1. Sort the pile so the team fixes what actually prevents a bad night.  
2. Publish a clear **READY** rule so Product and EM are not guessing in Slack.  
3. Spot when five services all have the same broken window — that is an architecture/platform fix, not
   five heroic one-offs.  
4. Bring AppSec in for Critical truth, AI Platform for shared gateway/RAG bugs, Privacy when personal
   data deletion is the story.

You are the **technical Accountable** for security quality of changes on your service, even when AppSec
is Accountable for validating Critical findings.

---

## 1. Mandate

ICs run the tool. **You decide what “done” means** for the service/project:

- What blocks merge  
- Which attack-chain breakers ship this quarter  
- When a Medium is accepted (with expiry)  
- When AppSec, AI Platform, or Privacy must enter  

```mermaid
flowchart TB
  IC[IC runs review] --> Report[Findings report]
  Report --> You[You triage]
  You --> P1[Critical/High / chain-breakers]
  You --> P2[Medium backlog]
  You --> P3[Low/Info / quality]
  P1 --> AppSec{Needs AppSec?}
  AppSec -->|Critical| AV[AppSec validates]
  AppSec -->|clear| Fix[Fix plan]
  AV --> Fix
  Fix --> Ready{READY bar?}
  Ready -->|yes| Ship[Ship]
  Ready -->|no| Hold[Hold / exception process]
```

### Everyday analogy — emergency room triage
Hospitals do not treat “scraped knee” before “chest pain” just because scraped knee arrived first.
Attack-chain “breakers” are like treating the injury that stops three other complications at once —
fix the missing authz on the admin door before polishing error-message wording.

---

## 2. Responsibilities (RACI slice)

| Activity | You | Notes |
|---|---|---|
| Draft READY / merge bar with EM | **R** | EM publishes; you draft the technical meaning |
| Triage full-audit + panel results | **R** | Do not leave ICs alone with 80 Mediums |
| Sequence attack-chain breakers | **R** | Prefer one fix that breaks many paths |
| Mediate IC ↔ AppSec severity disputes | **R** | AppSec wins on Critical truth |
| Design reviews (auth, tenancy, LLM tools) | **R** — kit informs | Kit is evidence, not the design doc |
| Accept Medium/Low with ticket + expiry | **R** (AppSec **C** on security; Privacy **C** on PII) | Written, not Slack thumbs-up |
| Service install correctness | **A** (Platform **R** for automation) | You own “our repo is on the blessed kit” |

Kit severity is a **prior**, not law. You + AppSec set the service truth after validation.

---

## 3. Operating rhythm

### High-risk PRs
Require `/review-panel` or at least `/security-review-diff`. Read arbiter output for conflicts, gaps,
and duplicates. If performance advice conflicts with security, **security wins** unless there is a
written exception (EM + AppSec).

**High-risk examples (teach your team this list):**
- Authn/authz, sessions, API keys, admin  
- Multi-tenant filters, “customer id in the URL”  
- Billing, refunds, credits, quotas, AI spend  
- Prompts, tools, MCP servers, agents, RAG corpora  
- Encryption, secret loading, logging of tokens  

### Releases
1. `/security-audit` + `/quality-gate`.  
2. Rank: Critical → High → **chain-breakers** → Medium.  
3. Publish a short release risk note (half a page is enough).  
4. `/security-regression` after fixes — prove New / Still-open / Fixed.

### After major architecture change
Run `/threat-model`. If agents/RAG/gateways changed, run `/llm-audit`. Feed GRC with AI-BOM /
control evidence before audit season — do not wait for the auditor’s email.

### Weekly 30-minute TL ritual (suggested)
| Minute | Activity |
|---|---|
| 0–10 | Open Critical/High age; any expired accepts? |
| 10–20 | Skim new panel/arbiter conflicts; assign owners |
| 20–30 | One architecture theme (e.g. “all LLM calls via gateway?”) |

---

## 4. Triage rules

| Priority | Examples | Action |
|---|---|---|
| P0 | Live credential, RCE, cross-tenant at scale | Immediate fix + AppSec; rotate secrets |
| P1 | Authz missing on money/PII/admin; prompt→exfil tool | Block release |
| P2 | Attack-chain with ≥2 verified nodes | Prefer chain-breaker fix |
| P3 | Medium hardening | Backlog with owner |
| P4 | Low / quality smells without security impact | Quality budget — do not block P0–P2 |

**Anti-pattern:** closing 40 Low smells while one High tenant finding ages.  
**Better story for standup:** “We closed the chain-breaker; ten Mediums waited.”

### How to read an attack chain (layman)
Suppose findings are:

1. Verbose errors leak internal paths (Medium).  
2. Admin route missing authz (High).  

Alone, (1) looks like polish. Linked, (1) helps an attacker find and aim at (2). Fixing (2) is the
**chain-breaker**. Fixing (1) afterward is hygiene. Ignoring (2) to rename variables is malpractice.

---

## 5. READY policy (draft for EM to publish)

| Verdict | Meaning (example — adapt and publish) |
|---|---|
| **READY** | No open Critical/High; no release-blocking chain-breaker open |
| **READY WITH FIXES** | Highs ticketed with owner + date ≤ 14 days; mitigations documented |
| **NOT READY** | Open Critical, live secret, or cross-tenant High without mitigation |

Without a published bar, panel “READY” is theater — like a restaurant saying “we’re fine” with no
health grade posted.

### What READY is *not*
- Not a GDPR certificate  
- Not Sales permission to say “secure AI”  
- Not automatic CISO signature  
- Not “quality gate ignored forever” unless your published bar says so  

Write the bar in the team handbook. Link it from the launch checklist.

---

## 6. Architecture pressure points

| Topic | Kit will push you toward | Layman version |
|---|---|---|
| LLM access | Central gateway vs scattered provider keys | One front desk for AI calls, not keys in every drawer |
| RAG / embeddings | Tenant in every query and cache key | Hotel keys that only open *your* room |
| Agents / MCP | Least-privilege tools + HITL for high impact | Robot may fetch coffee; need a human for refunds |
| Secrets | Secrets manager + redacting types; no prompt leakage | Keys in a safe, not taped to the monitor or pasted into chat with the AI |
| Defaults | Fail-closed auth middleware | Door locked by default; unlock intentionally |

Use findings as **design-doc evidence**, not as the design itself. When the same theme repeats three
times, schedule a design review — the kit is nagging you for a reason.

---

## 7. Worked examples (stories)

### Example A — Attack chain beats Low cleanup
Audit finds:

- Medium: verbose error returns internal path  
- High: admin route missing authz  
- Info: unused import  

Attack-chain analyst links “info leak → helps target admin route.”  
**Your call:** fix authz first (chain-breaker), then errors; ignore unused import for this release.  
**What you tell the IC:** “Ship the lock on the door; we’ll tidy the closet next sprint.”

### Example B — Launch waiver request
PM wants to ship Friday with one High: missing tenant filter on a search API.

1. You write: impact = cross-customer document exposure (customer A reads customer B).  
2. Mitigation options: delay; feature-flag off search; emergency filter patch.  
3. Acceptance would need EM + AppSec + expiry ≤ 7 days — you recommend **delay**.  
4. You do not privately tell the IC “just merge.”

**Layman:** shipping Friday with a known master-key bug is not “hustle” — it is choosing the incident.

### Example C — False positive handling
AppSec downgrades a Critical SSRF after showing the URL allowlist you missed documenting.

1. You ask the IC to add an allowlist test so the next audit does not reopen it.  
2. You note the false-positive pattern for AppSec kit feedback if it repeats.  
3. You thank AppSec publicly — trust goes both ways.

### Example D — Same person is IC and TL
In a 5-person team you do both jobs. You still write the READY bar in the team handbook so PM and
EM can see the rule without asking you in chat. Dual-hat does not mean tribal knowledge.

### Example E — Security clean, quality gate red
`/security-audit` is clean; `/quality-gate` fails on concurrency and test adequacy.

Follow the published READY policy. If READY is security-only, you may ship with a dated quality plan.
If READY includes quality gate, you hold or get an explicit EM exception.  
**Do not invent a private third meaning of READY mid-launch.**

### Example F — “Performance wants to skip HITL”
Latency team wants the refund agent tool to auto-run to save 2 seconds.

1. You restate: money movement without a human is a product/security decision, not a micro-optimization.  
2. Offer async approval UX or a lower-risk v1 without refunds.  
3. Only a written accept with AppSec/EM (and often PM) can remove HITL.

### Example G — Mentoring moment
Junior IC closes 25 Info findings and leaves a High untouched because “the ticket board looked green.”

You pair for 30 minutes: sort by severity, walk one Source→Sink, reopen the High, and celebrate the
High fix in standup — not the Info streak.

---

## 8. Mentoring ICs

Teach:

1. **Source → sink thinking** — “where does bad input enter, where can it hurt?”  
2. **Never disable guardrails** — smoke alarms stay on  
3. **Rotate secrets** — do not only scrub git  
4. **Confidence ≠ severity** — “Needs verification” still deserves a look  
5. **How to write risk acceptance** — what, why, expiry, owner, who concurred  

Promote engineers who leave services **more reviewable** (clearer auth boundaries, better tests on
critical paths, fewer “it works on my laptop” secrets).

### Pairing script (15 minutes)
1. Open one High together.  
2. IC explains Source→Sink in their own words.  
3. You ask: “Can a logged-in normal user hit this?”  
4. Agree fix or escalate.  
5. IC writes the PR summary with finding ID.

---

## 9. Service metrics

| Metric | Healthy instinct | Layman |
|---|---|---|
| Open Critical | 0 outside active response | No active kitchen fires |
| High age | p50 under your SLA (e.g. 14 days) | Serious tickets don’t rot |
| Regression reopen rate | Declining | Same bug doesn’t boomerang |
| Risky PRs with diff/panel | → 100% | High-stakes changes always inspected |
| Accepted risks past expiry | 0 | Temporary waivers stay temporary |
| Quality gate | “Not evaluated” ≠ pass | Blank scorecard is not an A |

Show progress with `/security-regression` (New / Still-open / Fixed) plus High-age trend — not “we
closed 200 Infos.”

---

## 10. Escalation

| Up to | When | Example ask |
|---|---|---|
| EM | Capacity vs fix load; READY exceptions | “We need a feature freeze week for two Criticals” |
| AppSec | Critical validation; novel class | “Is this SSRF real in our topology?” |
| AI Platform | Gateway/RAG/agent standard gaps | “Five services miss tenant filter — need SDK fix” |
| Privacy | Deletion/export gaps; sensitive categories | “Vectors not deleted on account close” |
| Director | Cross-team blocker on a chain-breaker | “Payments team owns shared lib; we are blocked” |

---

## 11. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Treating kit severity as unchallengeable | Validate with AppSec; document downgrades |
| Waiving High in Slack with no ticket | Written accept + expiry + AppSec |
| Letting Low cleanup consume the sprint | Sequence by attack-chain breakers |
| Skipping architecture write-up when the kit nags the same theme | Fix the platform/pattern once |
| Holding the READY bar only in your head | Publish it |
| Doing all triage yourself forever | Teach ICs; reserve yourself for P0–P2 and design |

---

## 12. First 30 days as TL on this kit

| Week | Focus |
|---|---|
| 1 | Publish READY draft with EM; ensure kit installed; run one full audit baseline |
| 2 | Triage Critical/High; rotate any secrets; teach one IC Source→Sink |
| 3 | Require panel on one high-risk PR; write a one-page release risk note template |
| 4 | Review High age; kill expired accepts; send recurring themes to AI Platform/AppSec |

You are succeeding when ICs know which command to run, PM can read READY without a meeting, and
Critical stays at zero without heroics.

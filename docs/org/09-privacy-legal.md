# Role brief: Privacy / Legal / Data Protection Officer (DPO)

**Also called:** privacy engineering, privacy counsel, Data Protection Officer (**DPO**) office, product counsel, data protection  
**Your job with this kit:** consume **engineering evidence** about personal data and AI processing — and make the **legal/regulatory decisions the kit must never make**

**Abbreviations:** Personally Identifiable Information (**PII**), Data Subject Access Request (**DSAR**), Data Protection Impact Assessment (**DPIA**), Record of Processing Activities (**ROPA**), Data Processing Agreement (**DPA**), Standard Contractual Clause (**SCC**), General Data Protection Regulation (**GDPR**), California Consumer Privacy Act (**CCPA**), Health Insurance Portability and Accountability Act (**HIPAA**), Digital Personal Data Protection Act (**DPDP**, India), Artificial Intelligence Bill of Materials (**AI-BOM**), Governance, Risk, and Compliance (**GRC**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

The kit is a careful **janitor with a map**, not a lawyer.

It can show you:

- Where code *appears* to store or send personal data  
- Whether “delete my account” hooks *look* like they reach vector DBs, logs, prompt stores  
- Whether prompts/traces may contain emails and secrets  
- Which AI models/vendors show up in an AI-BOM  

It **cannot** decide:

- Lawful basis  
- DPIA outcome  
- Whether a transfer mechanism is adequate  
- That you are “GDPR/CCPA/HIPAA/DPDP/AI Act certified”

**Analogy:** a building inspector can say “this pipe carries waste into the river.” Only counsel decides
what that means under environmental law, what notice you must send, and what contract language you need.

If a report mentions a regulation, read it as: “engineering control gap relevant to that conversation.”  
**“No privacy findings” does not mean compliant.**

Startups without a DPO still separate engineering evidence from legal conclusions — whoever owns
privacy risk must keep that split.

---

## 1. Boundary: evidence vs determination

| It can suggest | It cannot decide |
|---|---|
| Where code appears to store/send personal data | Lawful basis |
| Whether deletion/export hooks appear to reach stores | DPIA outcome |
| Whether prompts/logs may contain PII | Transfer mechanism adequacy |
| Config hints about training/retention | GDPR/CCPA/HIPAA/DPDP/AI Act certification |

```mermaid
flowchart LR
  Eng[Eng runs privacy-relevant auditors] --> Artifacts[Maps / gaps / AI-BOM]
  Artifacts --> You[Privacy / Legal review]
  You --> Legal[Legal conclusions / notices]
  You --> Backlog[Engineering backlog priorities]
  You --> GRC[GRC evidence narrative]
```

Prefer eng-owned scheduled runs; Privacy reviews outputs and prioritizes.

---

## 2. Artifacts to request

| Artifact | Use | Layman |
|---|---|---|
| Privacy / data-protection section of audit | Store inventory (categories, not records) | “Where do the binders live?” |
| Deletion / export reachability gaps | DSAR / erasure engineering backlog | “Does delete delete?” |
| Logging / prompt / telemetry findings | Observability & vendor risk | “Are we secretly keeping a second copy?” |
| AI-BOM | Which models/vendors process data | “Who touches the data outside?” |
| AI governance notes (`AIGOV-*`) | Ownership, HITL, change-control signals | “Who owns this AI use-case?” |
| LLM gateway / telemetry findings | Subprocessor & retention questions | Front-desk logging habits |
| Control-evidence pack (`CTRL-*`) | Policy vs code drift | “Did we do what the policy says?” |

Refresh maps on release for high-risk AI/data products; at least quarterly otherwise.

---

## 3. RACI

| Activity | You | Eng / others |
|---|---|---|
| Regulatory conclusions & notices | **A/R** | Informed |
| DPIA / ROPA / transfer assessments | **A** | Eng **C** with kit evidence |
| Prioritizing engineering privacy fixes | **A** with EM (risk-based) | Eng **R** to implement |
| Customer contract / DPA language | **A** | Sales **C** |
| Running the kit | **I** | Eng **R** |
| Pure security vuln severity | **I** | AppSec **A** |

---

## 4. How to read privacy findings

1. List **stores** and **flows** (DB, logs, LLM vendor, vector DB, analytics, backups).  
2. Mark **sensitive categories** (health, children, auth secrets, precise location, etc.).  
3. Check **deletion/export** gaps → program work items.  
4. Separate **security** (authz/tenant) from **privacy program** (retention, purpose, vendor).  
5. Route security authz issues to AppSec; keep retention/vendor/purpose with Privacy.  

Children’s / health data callouts escalate immediately — they may change product scope, not just a ticket.

```mermaid
flowchart TB
  Finding[Privacy-related finding] --> Type{Security authz/tenant vs program?}
  Type -->|authz/tenant| AppSec[AppSec + eng fix]
  Type -->|retention/vendor/purpose/deletion hooks| Priv[Privacy-owned backlog]
  Priv --> LegalQ{Legal determination needed?}
  LegalQ -->|yes| Counsel[Counsel decision]
  LegalQ -->|no| EngFix[Eng implements hooks]
```

### Layman sorting hat
- “Customer A can read customer B” → security/AppSec first (also a privacy incident waiting to happen).  
- “We keep prompts forever at a US vendor” → Privacy/Legal + contracts + scrubbing.  
- “Delete account doesn’t clear vectors” → Privacy prioritizes; eng implements; you may update notices.

---

## 5. Collaboration triggers

| Trigger | Privacy action | Why |
|---|---|---|
| New LLM vendor / region | AI-BOM + gateway logging findings before go-live | New hands on personal data |
| New RAG over user content | Tenant isolation + retention + deletion hooks | Content becomes a store |
| Employee / internal AI tools | Skill-vet + prompt logging policy | Staff PII and secrets leak too |
| DSAR failure | Compare kit deletion map vs runbooks | Map vs reality |
| Marketing “privacy secure” claim | Block unless Legal/GRC approved — kit ≠ proof | Certification theater |
| Cross-border model inference | AI-BOM + vendor terms — kit will not resolve SCCs | Transfers need counsel |
| Vendor trains on prompts | Gateway/observability findings + contract review | Purpose creep |

Litigation or discovery: follow Legal hold rules; treat reports as eng work product; ensure secrets are redacted.

---

## 6. Worked examples (stories)

### Example A — Deletion gap
Kit shows vectors in a tenant index are never deleted on account closure.

1. Privacy prioritizes erasure backlog with EM.  
2. Legal updates retention narrative if needed.  
3. Eng implements delete-by-tenant in the vector store.  
4. Re-audit confirms the hook.

**Layman:** shredding the paper file but leaving the photocopy in the basement is not deletion.

### Example B — Prompt logging to a US vendor from EU users
Gateway findings show full prompts with emails leaving the region.

1. Scrub or stop logging.  
2. Legal reviews transfer mechanism.  
3. AI-BOM updated; marketing claims blocked until resolved.

### Example C — “GDPR finding” wording in a report
An engineer forwards a finding titled with GDPR.

1. You restate: this is an engineering control gap.  
2. You decide whether a DPIA update is required.  
3. You do not let Sales quote the finding as a compliance certificate.

### Example D — Product date vs regulatory High
Same path as security Highs: written accept only when residual regulatory risk is understood by counsel.
EM/PM cannot “accept GDPR” in Slack.

### Example E — Executive briefing line
“We use an offline engineering review that maps personal-data stores and hooks in in-scope services. It
improves discovery of deletion and logging gaps. Legal still owns compliance determinations; AppSec owns
exploitability.”

### Example F — Children’s data feature creep
A “family accounts” feature starts collecting child profiles. Kit flags sensitive category handling gaps.

1. You halt GA messaging.  
2. Product scope may need redesign (not just a ticket).  
3. Security authz and privacy program both engage.

### Example G — DSAR takes 40 days because vectors were forgotten
Retro finds the kit map had warned about vector stores two releases ago and was ignored.

1. You escalate process failure with EM/Director.  
2. Deletion map becomes a release gate for AI features.  
3. GRC documents the control strengthening.

---

## 7. Success picture

Deletion maps stay accurate. DSAR engineering gaps shrink. AI vendor reviews include BOM + logging
findings by default. No one confuses kit output with legal certification. Marketing cannot freelance
privacy claims.

---

## 8. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Treating kit output as legal conclusion | Separate evidence vs determination |
| Ignoring children’s/health callouts | Escalate product scope |
| Letting marketing claim “privacy secure” | GRC/Legal approval only |
| Waiting for audit season to refresh maps | Release/quarterly rhythm |
| Running the kit instead of reviewing outputs | Eng runs; Privacy prioritizes |
| Accepting “no findings = compliant” | Explicit residual risk language |

---

## 9. Privacy intake checklist (for each high-risk AI release)

- [ ] Fresh privacy/data section or map attached  
- [ ] Deletion/export gaps listed with owners  
- [ ] AI-BOM includes new vendors/models  
- [ ] Gateway/telemetry scrubbing reviewed  
- [ ] Sensitive categories called out  
- [ ] Security tenant/authz issues routed to AppSec  
- [ ] Any customer claim language routed to GRC/Legal  
- [ ] DPIA/ROPA update decision recorded (yes/no + reason)  

You are succeeding when engineers bring maps early, and when “the kit said GDPR” never appears in a
customer email without your rewrite.

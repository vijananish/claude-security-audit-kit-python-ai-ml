# Role brief: Governance, Risk, and Compliance (GRC) / Internal Audit

**Also called:** Governance, Risk, and Compliance (**GRC**), risk, internal audit, security compliance, AI governance office  
**Your job with this kit:** turn technical findings into **control evidence and audit narratives** — without mistaking a tool report for certification

**Abbreviations:** National Institute of Standards and Technology (**NIST**) Cybersecurity Framework (**CSF**), International Organization for Standardization (**ISO**), System and Organization Controls 2 (**SOC 2**), Center for Internet Security (**CIS**), Artificial Intelligence Risk Management Framework (**AI RMF**), Static Analysis Results Interchange Format (**SARIF**), Artificial Intelligence Bill of Materials (**AI-BOM**), Software Development Life Cycle (**SDLC**), Application Security (**AppSec**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Standards: [`../REFERENCES.md`](../REFERENCES.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

The kit produces **artifacts** — reports, SARIF, AI-BOM, control-evidence packs, regression trends.
Your job is to weave those artifacts into **control conversations** under frameworks your company
already cares about (NIST CSF, ISO 27001, SOC 2, CIS, NIST AI RMF, ISO 42001, …).

The kit is **not**:

- A certification  
- An attestation  
- A legal determination under privacy laws or the EU AI Act  
- Something Internal Audit can solely rely on without sampling  

**Analogy:** a restaurant’s temperature logs support a health-code discussion. The logs are not the
health department license. If a manager says “our thermometer is green so we’re certified,” you reject
that claim.

Startups without formal GRC still separate “evidence” from “we’re compliant” — especially in customer
questionnaires.

---

## 1. Positioning statement

> The Claude Security Audit Kit is an **engineering assurance activity**. Its outputs are **artifacts** that
> support control design and operation discussions under frameworks such as NIST CSF, ISO 27001, SOC 2,
> CIS Controls, NIST AI RMF, and ISO 42001. They are **not** themselves a certification, attestation, or
> legal determination under privacy laws or the EU AI Act.

If a control owner claims “we’re compliant because the kit is green,” **reject** that claim.  
Internal Audit must still sample, retest, and interview — the kit is not sole reliance.

```mermaid
flowchart TB
  Kit[Kit reports / SARIF / AI-BOM / CTRL packs] --> GRC[GRC maps to controls]
  GRC --> Owners[Control owners remediate]
  GRC --> Audit[External / internal audit]
  Audit --> Attest[Attestation — separate process]
  Kit -.->|does not equal| Attest
```

---

## 2. Evidence catalog

| Kit output | Control conversation | Layman use |
|---|---|---|
| `SECURITY_AUDIT_REPORT.md` + `findings.json` | Vuln management / secure development | “We looked; here’s what we found” |
| SARIF in code scanning | Continuous scanning evidence | PR-time trail |
| Credential containment INV scorecard | Secrets management | Keys discipline |
| `/security-regression` New/Fixed | Remediation tracking | Progress over time |
| AI-BOM | AI inventory / change inventory | “What AI do we use?” |
| `AIGOV-*` notes | NIST AI RMF GOVERN/MAP signals | Ownership / HITL / change-control |
| `CTRL-*` policy vs code pack | Policy enforcement & detective controls | Policy vs reality |
| Privacy map | Data lifecycle / DSAR engineering | Where personal data goes |
| Redacted `.audit/trail.jsonl` | Process discipline | Reviewer behaved |
| `/kit-eval` results | Assurance over the assurance tool | Inspectors get inspected |
| Skill-vet records | Third-party / AI tooling supply chain | No random plugins |

Use `/compliance-map` as **decision support** for control owners. You own SOC 2 TSC mapping and ISO
narratives; the kit does not. EU AI Act classification remains Legal’s.

How often services re-run is a **policy choice** — recommend each release plus a periodic window for high risk.

---

## 3. RACI

| Activity | You | Notes |
|---|---|---|
| Framework scoping & audit response | **A** | You narrate to auditors |
| Control owner assignment | **A** with business | Eng/Platform often operate |
| Sampling kit evidence in audits | **R** | Never sole reliance |
| Forcing eng to fix every Medium | **C** — risk-based with AppSec/EM | Risk appetite, not perfection |
| Saying “certified” from kit alone | **Never** | Hard rule |
| AI Act risk classification | Legal **A**; you coordinate evidence | Inventory ≠ classification |

CTRL drift is fixed by control owners (often Eng/Platform); you track to closure.

---

## 4. Audit-season playbook

| When | Actions | Layman |
|---|---|---|
| T−90 days | Confirm in-scope services audited recently; request AI-BOM + control-evidence; check exception register | Start packing early |
| T−30 days | Sample Critical/High closure; sample risky PR diffs; confirm kit version + `/kit-eval` | Spot-check reality |
| During audit | Process description + samples; Eng produces, GRC narrates, Legal reviews external wording | Walkthrough, not dump truck |
| Never | Hand auditors raw secrets or unredacted sensitive trails | Don’t leak in the name of compliance |
| RFPs / sales | Approved summaries only — avoid publishing exploit detail | Sales gets a brochure, not a vuln dump |

```mermaid
gantt
  title Audit-season evidence prep
  dateFormat X
  axisFormat %s
  section Prep
  Coverage check           :0, 30
  Packs AI-BOM CTRL        :10, 40
  section Sample
  Critical/High sample     :40, 25
  PR process sample        :45, 20
  section Audit
  Auditor walkthrough      :70, 30
```

---

## 5. Control narrative templates

**Secure SDLC:** “In-scope services run mandatory diff-based AI-assisted security review and release-time full audits; Critical validated by AppSec; findings tracked; SARIF retained.”

**Secrets:** “Credential-containment invariants assessed; guardrails prevent reviewer secret exposure; rotations tracked when invariants fail.”

**AI governance:** “AI-BOM generated from code; ownership and HITL signals reviewed; gaps tracked as AIGOV items — regulatory classification remains with Legal.”

**Remediation:** “Regression reports show New / Still-open / Fixed; Highs aged against published SLA; exceptions listed with owners and expiry.”

Customize voice to your framework; keep the honesty: assurance activity ≠ attestation.

---

## 6. Worked examples (stories)

### Example A — Control owner overclaim
An EM writes “Control operating effectively — kit green.”

You rewrite: “Engineering assurance activity completed on date D; Critical=0; two Highs accepted with
expiry; sample evidence attached. Operating effectiveness conclusion reserved for control assessment.”

**Layman:** “We cleaned the kitchen and kept the receipt” ≠ “health department certified us.”

### Example B — Kit vs SAST disagreement
SAST silent; kit High on business-logic coupon abuse.

1. Do not discard either.  
2. Ask AppSec to validate.  
3. Document which tool found it and how it was remediated.

### Example C — Evidence pack SLA
Leadership wants AI-BOM in five days. Because services already run quarterly audits, Platform exports
BOM in two days. You note the process for next year so it is not heroic.

### Example D — Sales attaches a full audit PDF to an RFP
You stop distribution, provide a redacted process summary, and update the sales enablement kit.
Exploit detail in an RFP is a gift to competitors and attackers.

### Example E — Exception ageing
Eight accepted Highs are past expiry. You escalate to Dir/CISO risk forum; EMs must fix or re-accept
with new dates — stale accepts are a governance finding of their own.

### Example F — Internal Audit sole reliance temptation
IA proposes “rely on kit SARIF only this year.”

You insist on sampling + interviews + retests on a Critical/High subset. Tools drift; humans still verify.

### Example G — “Green kit” in a customer security questionnaire
Sales drafts “We are SOC 2 because of Claude audits.”

You replace with approved language about assurance activities and point to the real SOC 2 report process.

---

## 7. GRC metrics

| Metric | Use | Healthy |
|---|---|---|
| % in-scope assets audited ≤ N days | Coverage | High and known |
| Open Critical at audit date | Material issue signal | 0 |
| Exception ageing | Governance | Near 0 past expiry |
| Evidence pack lead time | Operational readiness | Days, not weeks |
| Kit-eval status | Meta-assurance | Pass on last kit release |

---

## 8. Success picture

Evidence packs in days. Clear control narratives. No “green kit = certified” confusion. Exceptions under
control. Auditors receive samples, not secret-bearing dumps. Sales enablement stays boring and approved.

---

## 9. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Equating kit green with attestation | Separate assurance vs certification |
| Sole reliance in Internal Audit | Sample + retest + interview |
| Publishing raw vulns to customers | Approved summaries |
| Ignoring exception ageing | Risk-forum hygiene |
| Waiting until T−7 for AI-BOM | Continuous / T−90 prep |
| Letting control owners write fantasy narratives | Edit to evidence language |

---

## 10. Audit-week go bag (checklist)

- [ ] In-scope list + last audit dates  
- [ ] AI-BOM export  
- [ ] CTRL / policy-vs-code pack  
- [ ] Critical/High sample with closure evidence  
- [ ] Exception register with ageing  
- [ ] Kit version + `/kit-eval` result  
- [ ] Process one-pager (what the kit is / is not)  
- [ ] Approved external wording for Sales  
- [ ] Redaction confirmed on anything shared  

You are succeeding when auditors say “clear process, clear samples,” and when nobody in the company
equates a green dashboard with a signed attestation.

# Role brief: Product Manager (PM)

**Also called:** Product Manager (**PM**), product owner, product lead  
**Your job with this kit:** use risk evidence for **ship / don’t ship / ship with mitigation** — protect customer trust without pretending to be Application Security (**AppSec**)

**Abbreviations:** Engineering Manager (**EM**), Tech Lead (**TL**), Large Language Model (**LLM**), Model Context Protocol (**MCP**), Retrieval-Augmented Generation (**RAG**), Human-In-The-Loop (**HITL**), Artificial Intelligence Bill of Materials (**AI-BOM**), Governance, Risk, and Compliance (**GRC**), Request for Proposal (**RFP**), Launch Review (**LR**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Overview: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

You are not expected to run slash commands every day or read agent source files. You **are** expected to:

- Ask for a **release risk note** before you commit a date  
- Understand **READY** (engineering bar — not legal magic)  
- Treat **cross-tenant** and **money-moving AI tools** as launch blockers unless mitigated  
- Refuse Sales pressure to attach raw vuln reports or claim “certified secure by this kit”  
- Prefer **re-scoping** (cut a tool, add HITL, delay a surface) over silent High acceptance  

**Analogy:** before opening a restaurant to the press, you ask the manager for the health inspection
summary — not for every temperature log. If the summary says “rodents in the kitchen,” you do not
open because the photographer is booked.

**READY** means engineering readiness under a published bar. It is **not** go-to-market, legal, or
security certification by itself.

---

## 1. What you need (and what you can skip)

| Need | Source | Skip |
|---|---|---|
| Release risk note | EM / Tech Lead | Raw 50-finding dump in every meeting |
| READY verdict | Panel / published bar | Debating Low smells yourself |
| Critical/High list with owners | Triage | Agent markdown internals |
| AI-BOM for “what models do we use?” | Eng / AI Platform | Inventing model lists from memory |
| Privacy gaps that affect customers | Privacy + eng privacy section | DIY legal conclusions |

```mermaid
flowchart LR
  Eng[Eng runs kit] --> Note[Release risk note]
  Note --> You[PM launch decision]
  You --> Ship[Ship]
  You --> Rescope[Cut scope / add HITL / delay]
  You --> Accept[Written accept with expiry]
  Accept --> AppSec[AppSec concur if High+]
```

Overview §§1, 5–7, 13 plus this brief and FAQ §6 are enough for most PMs.

---

## 2. When to demand a kit run

| Product moment | Ask eng for | Why (layman) |
|---|---|---|
| New LLM feature / agent / tool | `/llm-audit` | New robot with new powers |
| Multi-tenant data in AI answers | RAG / embedding / privacy sections | Wrong customer’s binder |
| Payments, credits, quotas, AI usage pricing | Business-logic abuse findings | Fraud and free-money bugs |
| External launch / press / enterprise RFP | Full audit summary + AI-BOM | Public trust + questionnaire |
| Date pressure | Written risk acceptance — not silence | Silence is not a plan |
| Trust / safety incident | “Would the kit have caught this?” → roadmap | Learn, don’t only apologize |

Pilots that touch real customer data still need isolation, logging, and deletion thinking. “It’s only
a pilot” is not a privacy force field.

---

## 3. How to prioritize findings (product lens)

| Finding class | Product framing | Default move |
|---|---|---|
| Cross-tenant data leak | Block launch — trust existential | Delay / fix / flag-off |
| Authz on admin/PII | Block or hard mitigate | Same |
| Prompt injection → money movement / export | Block until permissions/HITL fixed | Add HITL or cut tool |
| Output safety on high-stakes domains | HITL + disclosure or cut scope | Don’t autopilot medical/legal/finance advice |
| Eng says “only Medium” but reachable on money/PII/tenant | Treat as launch-relevant until proven otherwise | Ask TL to re-explain |
| Quality smells / Low | Do not trade away Critical fixes | Schedule |
| Docs drift | Schedule unless it misleads customers | Fix customer-facing lies first |

**Rule:** if you would not put the risk in the launch email to your leadership, do not silently accept it.

Shipping on date with a known High tenant bug is a career problem when it becomes an incident. Using
the kit to **re-scope** (remove a tool, add HITL, delay a surface) is good product judgment.

---

## 4. Launch review checklist

Print this. Fill it. No empty cells on launch day.

| Item | Status | Notes |
|---|---|---|
| Kit run date + command | | |
| Open Critical (must be 0) | | |
| Open High + mitigation or acceptance ID | | |
| Attack-chain breakers deferred? | | |
| AI-BOM attached? | | |
| Privacy deletion gaps? | | |
| READY verdict | READY / READY WITH FIXES / NOT READY | |
| AppSec concur on Critical/High accepts? | | |
| Feature flags default state | | |
| Customer-facing claims reviewed by GRC/Legal? | | |

---

## 5. Worked examples (stories)

### Example A — Agent that can issue refunds
Eng wants to ship an agent tool `issue_refund`.

1. Demand `/llm-audit`.  
2. High: tool lacks HITL and has broad credentials.  
3. You choose: add HITL approval UI showing amount + user, or cut refunds from v1.  
4. You do not accept “we’ll add HITL later” without written expiry and AppSec concur.

**Layman:** you wouldn’t let a new hire issue refunds with no manager approval “to move faster.”

### Example B — Enterprise RFP security questionnaire
Sales asks “are you OWASP compliant?”

1. Route to Security/GRC.  
2. Provide approved process language + AI-BOM summary.  
3. Never attach raw vulnerability reports or claim certification from the kit.

### Example C — Feature flag mitigation
A High can be avoided by leaving the feature flagged off for 100% of users at launch.

1. Ship the binary only if the flag defaults off and ownership/expiry are written.  
2. Turning the flag on later requires a new READY check.  
3. Marketing must not demo the flagged-off path as GA.

### Example D — Agency delivery to a client
You are PM on a client engagement. Same rules apply — the client environment is production trust.
Do not ship silent Highs to meet an internal utilization target.

### Example E — Residual risk conversation
You and the EM explain product impact; CISO (or founder/security lead) owns org residual-risk language.
You do not freelance “we’re safe” in customer calls.

### Example F — “Just ship; we’ll monitor”
Monitoring is not a substitute for a missing tenant filter. Monitoring tells you after customers already
saw each other’s data. You insist on fix or delay.

### Example G — Re-scope that saves the date
NOT READY on “agent can export all users.” You cut export from v1, keep Q&A chatbot, ship on date with
READY. That is product craft — not failure.

---

## 6. Working with other roles

| Partner | You ask | You avoid |
|---|---|---|
| EM / TL | Capacity vs date; READY meaning | Pressuring silent waivers |
| AppSec | Real-world exploitability | Arguing severity without reading impact |
| AI Platform | “Is this a platform gap we should wait on?” | Building a one-off insecure cache |
| Privacy / Legal | Customer messaging; regulatory exposure | DIY “GDPR OK” claims |
| Marketing / Sales | No “certified secure by this tool” claims | Attaching audit PDFs to RFPs |

---

## 7. Success picture

Launches include risk notes by default. Fewer emergency date slips caused by surprise Highs. Trust
incidents decline in kit-covered classes. Sales uses approved language instead of raw reports. You
regularly choose re-scope over silent risk.

---

## 8. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Treating READY as legal sign-off | Separate eng bar from GTM/legal |
| Silent High acceptance in chat | Written accept + AppSec |
| Trading Critical fixes for polish | Re-scope the release |
| Promising certification from the kit | GRC-approved wording only |
| Skipping review on “just a pilot” with real data | Same isolation/deletion bar |
| Learning about Highs on launch morning | Put kit summary on the launch template early |

---

## 9. PM one-week onboarding

| Day | Do this |
|---|---|
| 1 | Read FAQ §6 + this brief + Overview §§1 and 13 |
| 2 | Ask TL what READY means on your team; get the link |
| 3 | Sit in one triage of Critical/High (listen only) |
| 4 | Add kit fields to your launch checklist template |
| 5 | Ask GRC for approved customer sentence about reviews |

You are succeeding when you can explain READY vs certification in one minute, and when date pressure
produces a written decision — not a whisper.

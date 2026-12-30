# Claude Security Audit Kit — Manager Brief

**Audience:** engineering managers, tech leads, security/compliance leads, and anyone who must decide
whether to adopt this capability and how to run it.

**Goal of this document:** after one careful read, you should understand **what it is, what it is for,
how it helps, what it covers, what it costs, what it does not do, and what decisions you still own.**
You should not need another document to brief a director or approve a pilot.

| If you need… | Open |
|---|---|
| **Your role in the organization (IC→CISO)** | [`org/README.md`](org/README.md) — 11 perspective briefs with examples, RACI, flows (any company size) |
| Install / run commands (engineers) | [`../README.md`](../README.md), [`../COMMANDS.md`](../COMMANDS.md) |
| Mental model for builders | [`UNDERSTANDING.md`](UNDERSTANDING.md) |
| Every specialist’s method | [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) |
| Standards & paper register | [`REFERENCES.md`](REFERENCES.md) |

**Size today:** 51 specialist reviewers · 54 knowledge modules · 18 one-line commands · v1.1.0

**Abbreviations:** Application Security (**AppSec**), Pull Request (**PR**), Large Language Model (**LLM**),
Retrieval-Augmented Generation (**RAG**), Model Context Protocol (**MCP**), Human-In-The-Loop (**HITL**),
Artificial Intelligence Bill of Materials (**AI-BOM**), Governance, Risk, and Compliance (**GRC**),
Static Analysis Results Interchange Format (**SARIF**), Service Level Agreement (**SLA**).  
Complete list: [`GLOSSARY.md`](GLOSSARY.md) §0 · Role briefs: [`org/README.md`](org/README.md)

---

## 1. Executive summary (read this first)

### What it is
An **AI-assisted, automated code-review capability** that we install into a Python backend repository.
It turns our existing Claude Code tooling into a **disciplined, multi-specialist reviewer** for:

- application & API security  
- AI / LLM / agent / RAG / ML-platform risks  
- privacy engineering signals  
- governance / policy-vs-code evidence  
- code quality, resilience, and documentation drift  

It produces **evidence-based reports** engineers can act on, plus machine-readable output for dashboards
and GitHub code scanning.

### Why we care
Security and AI review are scarce, inconsistent, and too slow for the pace of AI feature shipping.
Classic scanners miss prompt injection, agent tool abuse, tenant bleed in RAG, credential leaks into
LLM context, and “the AI is wrong but confident” product harm. This kit makes a **repeatable review
available on demand** — on a service, on a pull request, or before a release — with a consistent method.

### How it helps (in one line)
It finds high-risk issues earlier, ranks what to fix first, gives compliance/privacy/AI-governance
**engineering evidence**, and does so **without** changing production, calling the internet during
audit, or replacing human judgment.

### What it is not
| It is not… | Because… |
|---|---|
| A penetration test | It does not attack running systems |
| A compliance certification | Mapping is decision support, not a legal opinion |
| A guarantee of safety | “No findings” ≠ “secure” |
| A new vendor SaaS | It runs in our existing Claude Code setup, offline during audit |
| An autopilot that merges fixes | Code/docs change only after a human approves a specific plan |

### Bottom-line recommendation
Safe to pilot on one Python AI/API service: **read-only by default**, guardrails prevent secret leakage
by the reviewer itself, and findings are leads for humans. Use Critical/High + attack-chain “fix these
first” for prioritisation; keep AppSec/legal as owners of residual risk and formal compliance claims.

---

## 2. The problem it solves

| Business / engineering pain | What changes with the kit |
|---|---|
| Security review can’t keep up with every service and PR | On-demand, same-method review for full services or diffs |
| AI features create risks our old tools don’t see | Dedicated AI/LLM/agent/RAG/ML reviewers |
| “Which models and data do we use?” for customers/regulators | AI Bill of Materials from the code |
| We want to red-team AI safely | A **test plan** for an authorized test env — kit never runs attacks |
| Credentials still leak (code, logs, prompts, tickets) | Ten hard “credential containment” checks + enforced guardrails |
| Findings don’t stick; we can’t show progress | Severity, SARIF/JSON, New / Still-open / Fixed trends |
| Auditors ask ISO/SOC/NIST/AI-Act questions | Findings mapped to recognised frameworks (engineering evidence) |
| Personal data lives in too many places | Privacy map + “would deletion reach every copy?” check |
| Quality / debt is tribal knowledge | SonarQube-style A–E ratings, debt estimate, quality gate |
| Small bugs combine into a breach | Attack-chain view: which single fixes break the most paths |
| Reviewers contradict each other | Independent lenses + an arbiter that surfaces trade-offs for a named human |
| Docs drift; onboarding is slow | Docs vs code review (and optional write-after-approval) |
| “Is the AI reviewer itself any good?” | Self-evaluation against known answer keys (`/kit-eval`) |

**Cost profile:** uses the Claude Code subscription we already have. No new security vendor. No code or
customer data sent to a third party by the kit during an audit. Optional scanners (Bandit, Semgrep,
Gitleaks, …) are free/open-source if we install them.

---

## 3. What it is made of (enough for a manager)

Think of three layers:

| Layer | Plain meaning | Count |
|---|---|---|
| **Commands** | One-liners the engineer types (e.g. “run a full audit”) | 18 |
| **Agents** | Specialist reviewers that each own one slice of risk | 51 |
| **Skills** | The written method each specialist follows | 54 |

**Why fewer commands than reviewers?** A command is a *job* (“full audit”, “PR review”). An agent is a
*specialist* that job may call. One command often runs many agents; skills are instruction manuals
agents load — they are not typed and do not create files alone. Reports land under `security-reports/`
as consolidated artifacts (not 51 separate main reports).

**Full cross-role FAQ (managers + every team — read so you do not need to ask):**  
[`org/README.md`](org/README.md) §6 — what it is/isn’t, 18 vs 51 vs 54, reports, who runs what, READY,
safety, cost/CI, compliance/sales language, false positives, adoption, command map.

**How quality stays honest**

1. Specialists review **blind to each other** (no groupthink).  
2. A **verifier** tries to disprove security findings before they stick.  
3. An **attack-chain** reviewer shows how confirmed issues combine.  
4. An **arbiter** challenges ratings, merges duplicates, and names coverage gaps.  
5. **Security and correctness beat performance/style** when advice conflicts; real trade-offs go to a
   **named human** — never silently decided by the tool.

**Prime technical rule the whole kit is built around:**  
credentials are used inside the service and must **never** leave via code, git history, logs, APIs,
prompts, tools, or outbound calls — and the reviewer itself is blocked from reading or repeating secret
values.

---

## 4. What it covers — complete map

The 51 reviewers form **five teams**. If a topic is on this list, the kit has a specialist for it.

### Team A — Application & infrastructure security (14)
Classic “is this service safe?”

| Area | What a manager should hear |
|---|---|
| Attack-surface map | What we expose before deep dive |
| Secrets & credentials | Keys/passwords in code, history, logs, prompts, responses |
| AppSec | Login, access control, injection and classic web/API flaws |
| API surface | Every endpoint; hidden/debug/undocumented; breaking changes |
| Data layer | DB access, **tenant isolation** (customer A seeing B’s data) |
| Crypto | Hashing/encryption done right; weak crypto flagged |
| Insecure defaults | Misconfig → fail-open or fail-safe? |
| Containers / IaC | Docker, Kubernetes, cloud deploy settings |
| Logging & detection | Would we notice an attack? Without logging secrets |
| Supply chain / CI | Vulnerable packages, unsafe pipelines |
| Threat model | Structured “how could this be attacked?” view |
| Identity & access | Who can do what, per endpoint/role/tenant; SSO, tokens, AI-agent identities |
| Business-logic abuse | Fraud lens: payments, credits, coupons, AI usage costs |
| Privacy / data protection | Where personal data goes; deletion/export reachability — **engineering evidence, not legal advice** |

### Team B — AI / LLM / ML security (13)
Risks unique to AI products.

| Area | What a manager should hear |
|---|---|
| Prompt / LLM security | Prompt injection; data leaking through answers; AI over-acting |
| MCP / AI tools | Safety of connectors we give the model |
| Model supply chain | Malicious code inside model files we load |
| Agentic AI | Hijacked agents, tool combinations, memory poisoning, human approval of real actions |
| RAG / document search | Cross-tenant document bleed; planted docs steering the AI |
| ML platforms | Exposed MLflow/Ray/Jupyter/etc.; model swap; training-data poison |
| Model servers | Unauth admin, runaway cost, model theft signals |
| LLM gateways | Shared keys, prompt logging to observability, spend limits |
| Embedding caches | Cross-tenant cache hits; vectors reversible to text |
| Model privacy | Training-data extraction; training on customer data; deletion |
| AI red-team designer | **Plan only** for authorized later tests — never executes attacks |
| AI output safety | Wrong-but-confident answers; high-stakes HITL; fail-safe; fairness; “you are talking to AI” |
| AI inventory (AI-BOM) | Models, datasets, tools, AI services in use |

### Team C — Verification / quality control (5)
Keeps false positives down and finds what one lens misses: verifier, variant hunt, attack chains,
review arbiter, kit self-eval grader.

### Team D — Governance (4)
Compliance mapping · third-party AI-tool vetting · AI risk governance (ownership, HITL, change-control) ·
policy vs code control-evidence pack. **Decision support for auditors — not a certification.**

### Team E — Code quality, performance & docs (15)
Bugs, smells, types, concurrency, test adequacy, dependency/licence hygiene, SRE resilience,
tool/agent hygiene, quality gate (A–E + debt), structure/algorithm/OOP review, engineering quality,
documentation audit + write-after-approval.

### Standards it aligns to (for auditor conversations)

You do **not** need to memorise these. The kit cites them in findings so AppSec/compliance can map work
to external language:

- Web/API: OWASP Top 10:2025, API Security Top 10, ASVS 5.0, CWE  
- AI/LLM: OWASP LLM Top 10 (2025 **and** 2026 — edition always stated), Agentic Top 10 (ASI), MCP Top 10  
- AI systems: NIST AI RMF, NIST AI 100-2, AISVS, ISO 42001 / EU AI Act **signals**  
- Privacy: engineering controls relevant to GDPR / CCPA / HIPAA / India DPDP (not legal conclusions)  
- Compliance reporting: NIST CSF 2.0, ISO 27001, SOC 2, CIS Controls v8  
- Quality: SonarQube-style reliability/maintainability/metrics model  

Full link register with verification dates: [`REFERENCES.md`](REFERENCES.md).

---

## 5. How it helps — by role

### Engineering manager / tech lead
- Comparable **risk and quality picture** per service (severity counts + A–E quality gate).  
- **Trend:** New / Still-open / Fixed since last audit.  
- Clear **“fix these first”** list from attack chains.  
- Conflicts and coverage gaps **named for a human decision**, not buried in chat.  
- PR-level verdict option: READY / READY WITH FIXES / NOT READY.

### AppSec / security engineering
- Consistent method and finding format (source → sink, severity, fix, verification).  
- Credential-containment scorecard (10 invariants).  
- AI/agent/RAG coverage without standing up a separate AI red team for every service.  
- Redacted audit trail of what the reviewer did.

### Privacy / legal (consumers of output, not operators)
- Personal-data **location map** and deletion-reach gaps as engineering evidence.  
- No customer record contents are read — only **kinds** of data and where they flow.  
- Legal still owns regulatory conclusions; this does not replace counsel.

### Compliance / GRC
- Findings mapped to frameworks leadership already discusses.  
- AI-BOM, AI-governance signals, policy-vs-code evidence pack for audit prep.  
- Explicit disclaimer: **not** a certification or legal opinion.

### Product / AI feature owners
- Output-safety gaps (hallucination handling, HITL, fail-safe, disclosure).  
- Ownership and change-control gaps on AI use cases.  
- Cost/abuse angles (AI usage, gateway spend limits, business-logic gaming).

---

## 6. How the team uses it (operating model)

### One-time setup (per service repo)
1. Engineer runs the installer into the service repository (~minutes).  
2. Fills a short project context block (framework, LLM providers, data stores, tenancy).  
3. Confirms guardrails: session prints “guardrails verified”; self-test expected to pass.

### Day-to-day commands managers will hear

| Situation | Typical command | What you get |
|---|---|---|
| Full service review | `/security-audit` | Full report + findings.json + SARIF |
| This pull request only | `/security-review-diff` or `/review-panel` on the diff | PR review / READY verdict |
| Credentials focus | `/secrets-scan` | Containment scorecard |
| AI features focus | `/llm-audit` | AI/MCP findings + related plans |
| Pre-release quality | `/quality-gate` | A–E ratings, debt, gate pass/fail |
| After fixes | `/security-regression` | New / Still-open / Fixed |
| Fix one issue (assisted) | `/fix <ID>` | Plan → **human approve** → change + test |
| Is the kit still accurate? | `/kit-eval` | Recall, precision, consistency scores |

### Recommended cadence

| When | What to run | Owner |
|---|---|---|
| Every PR | Diff review; full panel on high-risk PRs | Authoring team |
| Before each release | Full `/security-audit` + `/quality-gate` | Service tech lead |
| After a batch of fixes | `/security-regression` | Same |
| When AI tooling is added | `/skill-vet` before install; `/llm-audit` after | Platform / AI eng |
| When the kit itself changes | `/kit-eval` | Kit maintainers |
| Quarterly (or pre-audit) | Compliance map + AI-BOM + governance + control evidence | Eng + GRC |

### Who decides what

| Decision | Who |
|---|---|
| Adopt / pilot / expand | Engineering manager + AppSec |
| Accept or defer a finding | Service owner (with AppSec on Critical/High) |
| Trade-off where reviewers conflict | Named owner listed in the arbiter output |
| “READY” to merge despite Medium/Low | Tech lead policy (document the bar) |
| Legal/compliance claims from reports | Legal / GRC — kit output is input only |
| Approve a code or docs fix plan | Human reviewer on `/fix` or `/docs-fix` |

---

## 7. What you get as artefacts

| Deliverable | Why a manager cares |
|---|---|
| `SECURITY_AUDIT_REPORT.md` | Readable risk narrative for the service |
| `findings.json` + `findings.sarif` | Dashboards, GitHub code scanning, ticketing |
| Credential containment scorecard | PASS/PARTIAL/FAIL on 10 invariants |
| Attack-chain section | “Fix these first” that breaks the most paths |
| Quality-gate report | A–E ratings + technical-debt estimate |
| AI-BOM | Answer “what AI do we run?” from code |
| Privacy map | Answer “where does personal data go?” |
| AI red-team **plan** | Ready for authorized test env later |
| Governance / control-evidence notes | Audit prep packets |
| `.audit/trail.jsonl` | Proof the process was controlled (secrets redacted) |

Reports land in a **gitignored** `security-reports/` folder — they do not silently pollute the product repo.

---

## 8. Adoption safety — why this is low risk to turn on

| Control | What it means for you |
|---|---|
| Read-only by default | Audits write reports only |
| Human gate on changes | Fixes/docs require an approved plan |
| Offline during audit | No internet calls from the reviewer; no data exfil by design |
| Secret guardrails | Reviewer blocked from secret files, env dumps, unredacted git/grep; values masked |
| Untrusted-repo stance | If the code tries to manipulate the reviewer, that is reported, not obeyed |
| Tamper detection | Startup integrity check; **INTEGRITY ALERT** means stop and investigate |
| Self-test | Built-in guardrail test (currently **23/23 passing**) |
| No live exploitation | Never attacks production or staging as part of the kit |

**Running the kit should not create new security exposure.** Residual risk is the usual one: humans
might over-trust “clean” reports — see limitations below.

---

## 9. Honest limitations (set expectations here)

1. **Static, AI-assisted analysis** — strong leads, not proof. Humans validate Critical/High.  
2. **Not a pen test** — no live exploit, load, or dynamic probing.  
3. **Not a certification** — compliance mapping ≠ ISO/SOC/AI-Act attestation.  
4. **“No findings” ≠ safe** — absence of evidence is not evidence of absence.  
5. **Scope is Python AI/API backends** — other languages/stacks are out of tune.  
6. **Self-eval is on a sample vulnerable app** — real-service accuracy can differ; track it.  
7. **Severity and debt numbers are estimates** for prioritisation, not accounting-grade metrics.  
8. **Privacy/legal outputs are engineering signals** — counsel still decides regulatory posture.  
9. **Optional scanners** improve coverage when installed; the kit still runs without them and notes gaps.  
10. **Token/time cost** — a full audit uses Claude capacity; budget like any thorough review.

---

## 10. Effort, cost, and prerequisites

| Item | Expectation |
|---|---|
| Prerequisites | Claude Code, git, Python 3.9+; optional free scanners |
| Install per repo | One script, minutes; does not overwrite an existing project `CLAUDE.md` blindly |
| Engineer skill | Comfortable with Claude Code slash commands; AppSec review of Critical/High |
| Manager time | This brief once; then release/PR dashboards and decision queues |
| Vendor cost | No new vendor — existing Claude subscription |
| Data residency during audit | Review runs locally/in our Claude environment per our existing Claude terms; kit itself adds no third-party sink |
| Ongoing maintenance | Keep kit version current; run `/kit-eval` when agents/skills change |

---

## 11. How you know it’s working (success measures)

| Signal | Healthy pattern |
|---|---|
| Critical/High backlog | Trend down; regressions rare after `/security-regression` |
| Time-to-review | PR diff review becomes default; full audit before release is routine |
| False-positive trust | Engineers don’t ignore the queue; verifier keeps noise manageable |
| Attack-chain fixes | Top chain-breakers get scheduled, not only “easy” Low items |
| Credential invariants | INV failures rare; any Critical secret → immediate rotate |
| Quality gate | Ratings stable or improving; “not evaluated” not reported as pass |
| Kit eval | Recall/precision/consistency don’t regress after kit upgrades |
| Audit readiness | AI-BOM + control-evidence packs exist before auditor asks |

---

## 12. Suggested 30 / 60 / 90-day adoption

### Days 0–30 — Pilot
- Pick **one** Python API/AI service (preferably with LLM or multi-tenant data).  
- Install; run self-test; run `/security-audit` + `/quality-gate`.  
- Triage Critical/High with AppSec; fix or explicitly accept with owner + date.  
- Brief this document to the service’s EM and tech lead.

### Days 31–60 — Habit
- Turn on **PR diff review** for that service.  
- Add `/security-regression` after fix waves.  
- If AI-heavy: `/llm-audit` + review the red-team **plan** (do not execute without authorization).  
- Feed SARIF into GitHub code scanning if the repo uses GitHub.

### Days 61–90 — Expand
- Second and third services; share severity bar and READY policy.  
- Quarterly pack: compliance map, AI-BOM, privacy map, control evidence for GRC.  
- Kit maintainers: schedule `/kit-eval` in the kit’s own release process.

**Stop / escalate if:** INTEGRITY ALERT on startup; Critical live credential found (rotate immediately);
kit-eval shows large accuracy regression after an upgrade.

---

## 13. Clarifications managers need (detail)

### Relationship to AppSec and pen tests
The kit scales first-pass and AI-specific review. Keep AppSec for Critical/High validation and keep
periodic pen tests for runtime assurance. It is complementary, not a replacement.

### Production and customer data
Audits are read-only reviews of the repository. The kit does not run the application against real
customer data and does not attack environments.

### Secrets while reviewing
Guardrails block secret files, env dumps, and unredacted sensitive output; values are masked. Still:
never store production secrets in the repo. If a secret is found, treat it as compromised and **rotate**.

### Noise and false positives
A dedicated verifier and severity rubric cut false positives. Act first on Critical/High and
attack-chain breakers. If Medium volume is high, narrow scope with the Tech Lead before declaring the
tool “too noisy.”

### When reviewers disagree
The arbiter surfaces conflicts. Security and correctness win over speed/style. Genuine trade-offs need
a **named human** decision — that is intentional, not a bug.

### What READY means
READY is an engineering panel verdict against your published bar (for example: no open Critical/High).
It is not a formal security accreditation or legal sign-off. Publish the bar or the word is empty.

### Privacy and compliance sections in audits
Legal/GRC may use them as **supporting engineering evidence**. They are not a substitute for legal
analysis or certification.

### Stack scope and time
In scope: Python backends with APIs and/or AI/LLM features. Full audits take a design/security-review
window of time (repo size and capacity dependent). Diff reviews are the daily fast path.

### Who maintains the kit
A designated Platform/AppSec owner versions it, runs `/kit-eval` on changes, and pushes updates.
Service teams consume; they must not disable guardrails.

### Leadership slide language (example)
“We installed an offline, read-only, multi-specialist AI review kit on our Python AI/API services. It
covers classic AppSec plus AI/agent/privacy/governance and quality gates, with human approval before any
code change. Findings are prioritised leads; AppSec validates Critical/High; it does not replace pen
tests or legal sign-off.”

### Worked example — first pilot conversation
EM: “Do we need AppSec on every Medium?”  
Answer: No — AppSec validates Critical (and High on request). The team owns Medium triage under the
READY bar.  
PM: “Can we still launch Friday?”  
Answer: Only if READY is met or a written High acceptance exists with AppSec concur and expiry.

---

## 14. At a glance

| | |
|---|---|
| Purpose | Repeatable security + AI + privacy + governance + quality review for Python AI/API backends |
| Shape | 51 reviewers · 54 skills · 18 commands |
| Default mode | Read-only, offline audit → reports under `security-reports/` |
| Changes code? | Only via explicit fix/docs commands **after human approval** |
| New vendor? | No |
| Live attacks? | Never (red-team output is a plan only) |
| Human still required? | Yes — validation, trade-offs, legal/compliance claims, fix approval |
| Best first use | Pilot one service → PR habit → release gate → expand |
| Manager’s home doc | **This file** |
| Engineer’s next stop | [`../README.md`](../README.md) Quick start |

---

## 15. Decision checklist (print / paste into the pilot ticket)

- [ ] We accept findings as **leads**, not automatic truth  
- [ ] AppSec (or delegate) will validate **Critical/High** within an agreed SLA  
- [ ] We defined the **READY / merge bar** for PRs  
- [ ] Secrets found ⇒ **rotate**, don’t only delete from the tree  
- [ ] Privacy/compliance outputs go to **GRC/legal as evidence**, not as conclusions  
- [ ] Guardrails stay on; INTEGRITY ALERT stops the line  
- [ ] Kit upgrades include `/kit-eval` before wide rollout  
- [ ] Owner named for arbiter trade-offs on this service  

If every box is intentional, you are ready to pilot.

---

*End of manager brief. Technical install and command detail: [`../README.md`](../README.md) and
[`../COMMANDS.md`](../COMMANDS.md). Builder mental model: [`UNDERSTANDING.md`](UNDERSTANDING.md).*

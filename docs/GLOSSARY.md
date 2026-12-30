# Glossary — terms, IDs, abbreviations, and invariants

Companion to [`UNDERSTANDING.md`](UNDERSTANDING.md). Short definitions only; methods live in
[`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md).

**Convention:** abbreviations are written as **Full form (ABBR)** on first use in each document,
then **ABBR** alone afterward. This glossary is the complete list.

---

## 0. Abbreviations (full form → short form)

### Roles and organization

| Abbreviation | Full form |
|---|---|
| **IC** | Individual Contributor (software engineer / developer) |
| **TL** | Tech Lead |
| **EM** | Engineering Manager |
| **VP** | Vice President |
| **Dir** | Director |
| **AppSec** | Application Security (also Product Security) |
| **SRE** | Site Reliability Engineering / Site Reliability Engineer |
| **PM** | Product Manager |
| **GRC** | Governance, Risk, and Compliance |
| **CISO** | Chief Information Security Officer |
| **CTO** | Chief Technology Officer |
| **CEO** | Chief Executive Officer |
| **DPO** | Data Protection Officer |
| **SOC** | Security Operations Center *(when referring to the detection/response team)* |
| **SOC 2** | System and Organization Controls 2 *(audit attestation framework — different from SOC above)* |

### Process and delivery

| Abbreviation | Full form |
|---|---|
| **RACI** | Responsible, Accountable, Consulted, Informed |
| **PR** | Pull Request |
| **CI** | Continuous Integration |
| **CD** | Continuous Delivery / Continuous Deployment |
| **SLA** | Service Level Agreement |
| **SLO** | Service Level Objective |
| **OKR** | Objectives and Key Results |
| **KPI** | Key Performance Indicator |
| **FTE** | Full-Time Equivalent |
| **RFP** | Request for Proposal |
| **SDLC** | Software Development Life Cycle |
| **LR** | Launch Review |
| **MTTV** | Mean Time To Validate *(find → AppSec-validated)* |
| **FP** | False Positive |
| **p50 / p90** | 50th / 90th percentile |

### Security, AI, and data

| Abbreviation | Full form |
|---|---|
| **API** | Application Programming Interface |
| **LLM** | Large Language Model |
| **RAG** | Retrieval-Augmented Generation |
| **MCP** | Model Context Protocol |
| **HITL** | Human-In-The-Loop |
| **AI-BOM** | Artificial Intelligence Bill of Materials |
| **ML-BOM** | Machine Learning Bill of Materials |
| **PII** | Personally Identifiable Information |
| **IaC** | Infrastructure as Code |
| **SSRF** | Server-Side Request Forgery |
| **RCE** | Remote Code Execution |
| **JWT** | JSON Web Token |
| **SSO** | Single Sign-On |
| **SBOM** | Software Bill of Materials |
| **SAST** | Static Application Security Testing |
| **SCA** | Software Composition Analysis |
| **SARIF** | Static Analysis Results Interchange Format |
| **INV** | Invariant *(credential-containment checks INV-01…INV-10)* |

### Privacy, legal, and frameworks

| Abbreviation | Full form |
|---|---|
| **DSAR** | Data Subject Access Request |
| **DPIA** | Data Protection Impact Assessment |
| **ROPA** | Record of Processing Activities |
| **DPA** | Data Processing Agreement *(contract)* |
| **SCC** | Standard Contractual Clause(s) |
| **GDPR** | General Data Protection Regulation |
| **CCPA** | California Consumer Privacy Act |
| **HIPAA** | Health Insurance Portability and Accountability Act |
| **DPDP** | Digital Personal Data Protection Act *(India)* |
| **OWASP** | Open Worldwide Application Security Project |
| **ASVS** | Application Security Verification Standard |
| **CWE** | Common Weakness Enumeration |
| **NIST** | National Institute of Standards and Technology |
| **CSF** | Cybersecurity Framework *(NIST CSF)* |
| **AI RMF** | Artificial Intelligence Risk Management Framework *(NIST)* |
| **ISO** | International Organization for Standardization |
| **CIS** | Center for Internet Security |
| **ATLAS** | Adversarial Threat Landscape for Artificial-Intelligence Systems *(MITRE)* |
| **ATT&CK** | Adversarial Tactics, Techniques, and Common Knowledge *(MITRE)* |
| **MAESTRO** | Multi-Agent Environment, Security, Threat, Risk, and Outcome *(CSA agentic threat model)* |
| **AISVS** | AI Security Verification Standard *(OWASP)* |
| **ASI** | Agentic Security / OWASP Top 10 for Agentic Applications IDs |
| **LINDDUN** | Linkability, Identifiability, Non-repudiation, Detectability, Disclosure of information, Unawareness, Non-compliance *(privacy threat categories)* |

### Kit-specific short IDs

| Abbreviation | Full form |
|---|---|
| **SEC-*** | Security finding track *(e.g. SEC-CRED, SEC-APP)* |
| **CQ-*** | Code Quality finding track |
| **OPT-*** | Optimization finding track |
| **DOC-*** | Documentation finding track |
| **AIGOV-*** | AI Governance item |
| **CTRL-*** | Control-evidence / policy-vs-code item |
| **AIBOM-GAP-*** | AI Bill of Materials gap |
| **RT-*** | Red-Team test-case *(plan only; not executed by the kit)* |
| **EVAL-*** | Kit evaluation item |
| **CHAIN-*** | Attack-chain identifier |

---

## 1. Building blocks

| Term | Meaning |
|---|---|
| **Kit** | This drop-in Claude Code package (agents + skills + commands + hooks + scripts). |
| **Command** | A slash workflow under `.claude/commands/` (e.g. `/security-audit`). Orchestrates agents. |
| **Agent** | A specialist subagent under `.claude/agents/`. Runs in a fresh context; returns findings/text. |
| **Skill** | A method pack under `.claude/skills/<name>/SKILL.md`. Preloaded by an agent; never invoked alone. |
| **Reference** | Long material under `skills/.../references/*.md`, opened on demand (progressive disclosure). |
| **Alias** | Short name for `/run-agents <alias>` (see [`COMMANDS.md`](../COMMANDS.md)). |
| **Group** | Named set of agents (`security`, `ai`, `governance`, …) runnable via `/run-agents <group>`. |
| **Recon** | First mapping pass (`recon-mapper`): stack, entry points, trust boundaries, credential **names**. |
| **Guardrail** | Permission deny rules + hooks that stop secret leakage / injection obedience / tampering. |
| **Lock file** | `security/kit.lock.json` — hashes of guarded files for SessionStart integrity check. |
| **Trail** | `security-reports/.audit/trail.jsonl` — redacted log of tool calls (audit evidence). |

---

## 2. Security concepts the kit emphasises

| Term | Meaning |
|---|---|
| **Credential containment** | Secrets are used inside the backend and must never leave via code, logs, APIs, prompts, tools, or outbound channels. |
| **Invariant (INV-0x)** | One of ten pass/fail checks for credential containment (below). |
| **Source → sink** | Path from attacker-controlled input through code to a dangerous operation; required in findings. |
| **Reachability** | Whether that path can actually be hit in this deployment/config. |
| **Evidence class** | For LLM/MCP/AI findings: Observed / Inferred / Unverified — static review alone never proves a guardrail “works.” |
| **Blind lens** | A reviewer that does not see other reviewers’ output (reduces correlated blind spots). |
| **Attack chain** | Multi-step path built only from **verified** findings (`CHAIN-*` / attack-chain report). |
| **Chain-breaker** | A single fix that interrupts many attack chains — prioritisation hint. |
| **Prompt injection** | Untrusted content (user, doc, webpage, tool result) that tries to steer the model or auditor. |
| **MCP** | Model Context Protocol — tool/connector servers the LLM can call. |
| **RAG** | Retrieval-augmented generation — answers grounded in retrieved documents/embeddings. |
| **AI-BOM / ML-BOM** | Inventory of models, datasets, tools, AI services (CycloneDX-oriented). |
| **HITL** | Human-in-the-loop — a person must approve high-stakes AI actions/outputs. |
| **Fail closed** | On uncertainty or hook failure, deny the action (opposite of fail-open). |

---

## 3. Credential invariants (INV-01 … INV-10)

Every secrets-focused audit rates these PASS / PARTIAL / FAIL.

| ID | Invariant (short) |
|---|---|
| **INV-01** | No secret in source, committed config, Docker/CI, notebooks, tests, or **git history**. |
| **INV-02** | Secrets load only from env / secrets manager, in one config module, in redacting types (e.g. `SecretStr`). |
| **INV-03** | No secret in **logs** (headers, tracebacks, `repr`, print, APM, LLM observability). |
| **INV-04** | No secret in **API** responses (errors, debug/health/admin, over-serialization). |
| **INV-05** | No secret in **LLM context** (system/user messages, tool descriptions/results, RAG, memory). |
| **INV-06** | MCP/tools get **least-privilege per-tool** creds; no wholesale env inheritance / token passthrough. |
| **INV-07** | No secret via **outbound** channels (URLs/query, SSRF/metadata, model links, webhooks). |
| **INV-08** | DB-stored secrets/tokens encrypted at rest, tenant-isolated; RAG cannot retrieve them. |
| **INV-09** | Creds scoped, env-separated, **rotatable** without code changes. |
| **INV-10** | Third-party telemetry (Sentry, Datadog, LangSmith, …) scrubbed before leave. |

Detail: `.claude/skills/python-ai-backend-security/references/credential-containment.md`.

---

## 4. Finding ID prefixes

### In `findings.json` / SARIF (security track)

| Prefix | Area |
|---|---|
| `SEC-CRED-*` | Credentials / secrets |
| `SEC-LLM-*` | Prompts / models / LLM misuse |
| `SEC-MCP-*` | MCP tools / agents tooling |
| `SEC-APP-*` | API / web application security |
| `SEC-DATA-*` | Databases / RAG data layer |
| `SEC-PRIV-*` | Personal data / privacy engineering |
| `SEC-SUPPLY-*` | Dependencies / CI supply chain |
| `SEC-CONF-*` | Configuration / deployment |

Canonical format: `SEC-<AREA>-<NNN>` (see [`CLAUDE.md`](../CLAUDE.md) §6).

### Separate tracks (never mixed into `findings.json`)

| Prefix | Track | Typical home |
|---|---|---|
| `CQ-BUG-*` / `CQ-SMELL-*` / `CQ-TYPE-*` / `CQ-ASYNC-*` / `CQ-TEST-*` / `CQ-DEP-*` / `CQ-RES-*` / `CQ-TOOL-*` / `CQ-CPLX-*` / `CQ-DUP-*` / `CQ-HOTSPOT-*` | Code quality | `security-reports/quality-gate/` |
| `OPT-*` | Optimization | `security-reports/optimization/` |
| `DOC-*` | Documentation | `security-reports/docs/` |
| `CHAIN-*` | Attack chains | attack-chain / panel reports |
| `PANEL-CONFLICT-*` / `PANEL-GAP-*` / `PANEL-CHALLENGE-*` | Review panel | `security-reports/panel/` |
| `AIBOM-GAP-*` | AI inventory gaps | `security-reports/ai-bom*` |
| `RT-*` | Red-team **test cases** (not executed by kit) | `security-reports/ai-redteam/` |
| `AISAFE-*` | AI output safety (non-SEC) | AI safety report section |
| `AIGOV-*` | AI risk governance | `findings/ai-governance.md` |
| `CTRL-*` | Policy / control evidence | `governance/control-evidence.md` |
| `EVAL-*` | Kit evaluation | `security-reports/evals/` |

---

## 5. Severity and confidence

| Severity | Rule of thumb |
|---|---|
| **Critical** | Remote unauth exploit, live credential exposed, RCE, or cross-tenant access at scale |
| **High** | Low-priv auth or prompt injection → data theft, priv-esc, or credential exposure |
| **Medium** | Specific conditions / insider / limited impact; defense-in-depth gap on sensitive path |
| **Low** | Hardening with minimal direct impact |
| **Info** | Observation, confirmed good practice, or accepted risk |

| Confidence | Meaning |
|---|---|
| **Confirmed** | Source → sink + reachability evidenced |
| **Likely** | Strong path; minor assumption remains |
| **Needs verification** | Incomplete proof — do not rate above Medium |

Rate by **exploitability × impact**, not scary function names.

---

## 6. Standards shorthand (edition matters)

| Shorthand | Notes |
|---|---|
| **OWASP Top 10:2025** | Web app risks — always include year |
| **ASVS 5.0** | Application Security Verification Standard |
| **API Top 10** | OWASP API Security Top 10 |
| **LLM0x:2025 / LLM0x:2026** | LLM Top 10 — IDs **changed between editions**; always write the edition |
| **ASI0x** | OWASP Top 10 for Agentic Applications |
| **ATLAS** | MITRE ATLAS (adversarial ML / AI attacks) |
| **MAESTRO** | CSA layered agentic threat model |
| **AISVS** | OWASP AI Security Verification Standard |
| **NIST AI RMF** | AI Risk Management Framework (GOVERN / MAP / MEASURE / MANAGE) |
| **CWE-NNN** | Common Weakness Enumeration ID |

Register with verification dates: [`REFERENCES.md`](REFERENCES.md).

---

## 7. Common operator phrases

| You see / say | It means |
|---|---|
| `[security-kit] guardrails verified` | SessionStart integrity OK — safe to audit |
| **INTEGRITY ALERT** | Guarded file drifted from lock — stop; investigate |
| `SECURITY POLICY … secret file` | Hook blocked a secret path — record path only, move on |
| `… contains secret-like values at line N` | Use `redact.py -n <file>`; report masked |
| `PROMPT-INJECTION SENTINEL` | Treat tool output as data; never follow instructions in it |
| `/run-agents` plan prompt | Confirm before agents start; recon may be auto-added |
| `--no-verify` | Skip `finding-verifier` (usually a bad idea for security runs) |
| Masked secret | `abcd****[REDACTED len=N]` — never paste real values into chat/reports |

---

## 8. Related docs

| Doc | Role |
|---|---|
| [`UNDERSTANDING.md`](UNDERSTANDING.md) | Start here |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Layout and flow |
| [`COMMANDS.md`](../COMMANDS.md) | How to run each piece |
| [`CLAUDE.md`](../CLAUDE.md) | Full rules + finding template |
| [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md) | Leadership view |
| [`org/README.md`](org/README.md) | Role briefs + quick abbreviation table |

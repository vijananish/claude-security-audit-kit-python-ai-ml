# Understanding the Claude Security Audit Kit

*Start here if you want the mental model before the long references.*

| Next document | When to open it |
|---|---|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Folders, hooks, audit phases, data flow |
| [`GLOSSARY.md`](GLOSSARY.md) | Terms, finding IDs, credential invariants |
| [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md) | Plain-language capability for leadership |
| [`COMMANDS.md`](../COMMANDS.md) | Exact command for every agent / skill |
| [`README.md`](../README.md) | Install, integrate, full operator reference |
| [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) | Full method for every specialist |
| [`CLAUDE.md`](../CLAUDE.md) | Hard rules Claude follows while auditing |
| [`REFERENCES.md`](REFERENCES.md) | Standards and papers the kit cites |

Current size: **51 agents · 54 skills · 18 commands**.

**Abbreviations:** Individual Contributor (**IC**), Tech Lead (**TL**), Engineering Manager (**EM**),
Application Security (**AppSec**), Large Language Model (**LLM**), Model Context Protocol (**MCP**),
Retrieval-Augmented Generation (**RAG**). Complete list: [`GLOSSARY.md`](GLOSSARY.md) §0.

---

## 1. What this kit is (in one screen)

The kit is a **drop-in Claude Code configuration**. After install, Claude becomes a disciplined,
read-only reviewer for **Python backends** that expose APIs, use LLMs, call MCP tools, and talk to
databases / vector stores / third parties.

Three building blocks:

| Piece | Role | Count |
|---|---|---|
| **Commands** (`/security-audit`, …) | Workflows you type. They pick agents, order, and where reports land. | 18 |
| **Agents** (specialist reviewers) | Do the analysis in a fresh context. They do not see each other's work. | 51 |
| **Skills** (method + references) | Knowledge each agent preloads. Skills are never run by themselves. | 54 |

```
You type a command
        │
        ▼
   Command workflow
        │  spawns specialists in order
        ▼
   Agent ──preloads──► Skill (SKILL.md)
        │                    │
        │                    └── opens references/*.md only when needed
        ▼
   Findings / report text
        │
        ▼
   security-reports/  (gitignored)
```

**Prime rule:** credentials stay inside the backend. The kit audits that, and guardrails stop the
auditor itself from reading or repeating secret values.

---

## 2. Reading path (pick your role)

### New engineer (≈20 minutes)
1. This file (sections 1–5).
2. [`ARCHITECTURE.md`](ARCHITECTURE.md) §1–3 (layout + audit flow).
3. [`COMMANDS.md`](../COMMANDS.md) — “How invocation actually works” + the Quick start in [`README.md`](../README.md).
4. Run `/run-agents` once in a throwaway clone to see the plan prompt.

### Security / AppSec engineer
1. This file + [`GLOSSARY.md`](GLOSSARY.md) (finding IDs + INV-01…10).
2. [`CLAUDE.md`](../CLAUDE.md) §2–3 (credential invariants + hard rules).
3. [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) §1–2 (how agents/skills fit; matrices).
4. Dive into individual agents under `.claude/agents/security/` and `.claude/agents/ai-ml-security/`.

### Engineering manager
1. [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md) only — purpose, coverage, operating model,
   limits, examples, 30/60/90 adoption — then your role under [`org/`](org/README.md).
2. Optional: skim this file §4 if you want the five review-team names in engineer language.

### Kit maintainer
1. This file + [`ARCHITECTURE.md`](ARCHITECTURE.md) (full).
2. [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) §5–6 (shared rules + how to add an agent).
3. `.claude/hooks/` + `security/scripts/selftest.sh` + `security/kit.lock.json`.

---

## 3. The four ideas that unlock everything else

### A. Commands orchestrate; agents analyse; skills teach
- Typing `/llm-audit` does **not** “run a skill.” It runs a **command** that launches one or more
  **agents**. Each agent’s frontmatter lists the skill(s) to preload.
- **Why 18 commands, not 51?** Commands are *workflows* (full audit, PR diff, quality gate). Agents
  are *specialists* those workflows start. One command often runs many agents; `/run-agents <alias>`
  runs a single specialist. Skills are never slash commands and never write reports alone.
- **Reports:** commands write under `security-reports/` (shared files like `SECURITY_AUDIT_REPORT.md`
  + `findings.json`/`findings.sarif`, not one main report file per agent). Full manager/team FAQ
  (so roles do not need to ask): [`org/README.md`](org/README.md) §6.
- To run **one** specialist: `/run-agents <alias>` (see [`COMMANDS.md`](../COMMANDS.md)).
- Skills hold method (workflow, false positives, output contract). Long `references/*.md` files are
  opened on demand so context stays small.

### B. Reviewers are blind to each other on purpose
Security, AI, quality, and governance lenses run **independently**. Only three roles read across lenses:
- `finding-verifier` — tries to disprove security findings.
- `attack-chain-analyst` — chains **verified** findings into multi-step attacks.
- `review-arbiter` / `code-metrics-analyzer` — reconcile conflicts or aggregate quality ratings.

Conflict rule: **security and correctness beat performance/style**. Genuine trade-offs go to a named human.

### C. Read-only by default; fixes need approval
- Audits write only under `security-reports/`.
- `/fix` and `/docs-fix` show a plan and wait for human OK before changing source or docs.
- No live exploitation, no outbound network during audit (scanners run only via kit scripts).

### D. Guardrails enforce credential containment
Deny rules + PreToolUse/PostToolUse hooks block secret files, env dumps, unredacted git/grep output,
and secret-like values in written reports. Session start checks kit integrity against `kit.lock.json`.
If you see **INTEGRITY ALERT**, stop and investigate — do not disable hooks.

---

## 4. Five review teams (the 51 agents)

| Team | Rough count | Plain job |
|---|---|---|
| **A. App & infra security** | 14 | Classic “is this service safe?” — secrets, AppSec, API surface, data layer, crypto, defaults, containers, logging, supply chain, threat model, identity, business logic, privacy |
| **B. AI / LLM security** | 13 | Prompts, MCP tools, model files, agents, RAG, MLOps, model servers, gateways, embedding caches, model privacy, output safety, AI-BOM, red-team **plans** (never executed) |
| **C. Verification** | 5 | Verifier, variant hunt, attack chains, review arbiter, kit self-eval grader |
| **D. Governance** | 4 | Compliance map, skill vetting, AI risk governance, policy vs code evidence |
| **E. Quality / docs / perf** | 15 | Bugs, smells, types, async, tests, deps, SRE, tool hygiene, quality gate, structure/algo/OOP, engineering quality, docs audit + writer |

Full plain-language tables: [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md) §3.  
Full methods: [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md).

---

## 5. What a full `/security-audit` feels like

1. **Preflight** — check repo AI-tooling for injection; run scanners → `security-reports/raw/`.
2. **Recon** — `recon-mapper` builds stack, entry points, trust boundaries, credential **names**.
3. **Specialists in parallel** — security + AI + privacy + governance lenses (only those that apply).
4. **Verification** — `finding-verifier` → `variant-analyst` on top Critical/High → `attack-chain-analyst`.
5. **Report** — `SECURITY_AUDIT_REPORT.md` + `findings.json` + `findings.sarif` (+ regression if history exists).
6. **Self-check** — PostToolUse hook scans written reports for secret-like values.

Outputs you will care about day-to-day:

| File | Use |
|---|---|
| `security-reports/SECURITY_AUDIT_REPORT.md` | Human report |
| `security-reports/findings.json` | Machine inventory (schema under `security/schema/`) |
| `security-reports/findings.sarif` | GitHub code scanning |
| `security-reports/.audit/trail.jsonl` | Redacted tool-call evidence |

Separate tracks (not mixed into `findings.json`): quality (`CQ-*`), docs (`DOC-*`), optimization (`OPT-*`),
AI governance (`AIGOV-*`), control evidence (`CTRL-*`), red-team plans (`RT-*`), eval (`EVAL-*`), etc.
See [`GLOSSARY.md`](GLOSSARY.md).

---

## 6. What this kit is not

- Not a penetration test or live attack tool.
- Not a compliance certification or legal opinion.
- Not proof of safety when it finds nothing — findings are **leads**; humans validate.
- Not a general-purpose reviewer for non-Python / non-backend stacks (out of tune by design).

---

## 7. Cheat sheet — first commands

```text
/run-agents                 # list agents, aliases, groups; then confirm a plan
/security-audit             # full audit
/secrets-scan               # credential containment only (INV-01…10)
/llm-audit                  # prompts, RAG, agents, AI surface
/llm-audit                  # MCP / tool connectors
/security-review-diff base=origin/main   # PR-scoped review
/quality-gate               # SonarQube-style scorecard
/review-panel               # multi-lens panel + arbiter
/kit-eval                   # grade the kit against answer keys
```

Install + CI: [`README.md`](../README.md) Quick start.  
Every alias: [`COMMANDS.md`](../COMMANDS.md).

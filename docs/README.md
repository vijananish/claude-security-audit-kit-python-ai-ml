# Docs — Claude Security Audit Kit

Human-facing documentation for understanding and operating the kit.
Runtime config stays under `.claude/`; reports land in `security-reports/`.

| Document | Audience | What it is |
|---|---|---|
| [`../COMMANDS.md`](../COMMANDS.md) (Part 1) | Anyone (no security background needed) | Every command in plain words: which one to use, what you get, how to read a report and fix problems |
| [`UNDERSTANDING.md`](UNDERSTANDING.md) | Anyone new | Mental model, reading path, five review teams, first commands |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Engineers / maintainers | Folders, hooks, agent↔skill wiring, audit phases, outputs |
| [`GLOSSARY.md`](GLOSSARY.md) | Everyone | **Abbreviations (full forms)**, terms, INV-01…10, finding ID prefixes, severity |
| [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) | Maintainers / deep dive | Every agent and skill method, references, finding IDs |
| [`REFERENCES.md`](REFERENCES.md) | Maintainers | External standards/papers the kit cites (with verification dates) |
| [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md) | Engineering managers / leadership | **One-pass manager brief** — purpose, coverage, operating model, limits, examples, adoption checklist |
| [`org/README.md`](org/README.md) | **Any organization / project** | Per-role briefs with examples, RACI, flows, detail sections: IC → CISO |

### Still at kit root

| Document | Why it stays at root |
|---|---|
| [`../README.md`](../README.md) | Install, integrate, Quick start |
| [`../COMMANDS.md`](../COMMANDS.md) | Exact `/run-agents` alias and slash command for every agent/skill |
| [`../CLAUDE.md`](../CLAUDE.md) | Hard rules Claude follows while auditing (also installed into target repos) |

**Managers (any level):** [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md), then your role under [`org/`](org/README.md).  
**Engineers (IC):** [`org/01-ic-software-engineer.md`](org/01-ic-software-engineer.md) → [`UNDERSTANDING.md`](UNDERSTANDING.md) → [`../README.md`](../README.md).  
**Exec / CISO:** [`org/11-ciso-executive.md`](org/11-ciso-executive.md) (optional: manager brief §1).  
**Small teams:** start at [`org/README.md`](org/README.md) §1 (merge roles) and the ownership / adoption sections.

Current size: **51 agents · 54 skills · 18 commands**.

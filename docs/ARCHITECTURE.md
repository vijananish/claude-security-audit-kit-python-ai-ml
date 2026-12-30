# Architecture — how the kit is put together

Companion to [`UNDERSTANDING.md`](UNDERSTANDING.md). This page is the folder map, runtime
guardrails, and audit data flow.

| Also read | For |
|---|---|
| [`UNDERSTANDING.md`](UNDERSTANDING.md) | Mental model and reading path |
| [`GLOSSARY.md`](GLOSSARY.md) | Terms and ID prefixes |
| [`CLAUDE.md`](../CLAUDE.md) | Rules enforced while auditing |
| [`README.md`](../README.md) §2 | Full install tree with every agent filename |

---

## 1. On-disk layout (after install)

```
your-repo/
├── CLAUDE.md                      # points at @.claude/CLAUDE.security.md (or appends)
├── .claude/
│   ├── CLAUDE.security.md         # role, INV-01…10, hard rules, finding format, workflow
│   ├── settings.json              # permissions allow/ask/deny + hook wiring
│   ├── hooks/                     # enforced guardrails (see §3)
│   ├── agents/                    # 51 specialists (grouped by folder; name = frontmatter)
│   │   ├── security/
│   │   ├── ai-ml-security/
│   │   ├── verification/
│   │   ├── governance/
│   │   └── review/
│   ├── commands/                  # 18 slash-command workflows
│   └── skills/                    # 54 method packs (SKILL.md + optional references/)
├── security/
│   ├── scripts/                   # redact, scanners, selftest, SARIF, lock, secret_to_env…
│   ├── schema/                    # findings.json schema
│   └── kit.lock.json              # integrity hashes for guarded files
└── security-reports/              # all audit output (gitignored)
    ├── SECURITY_AUDIT_REPORT.md
    ├── findings.json / findings.sarif
    ├── raw/                       # scanner output
    └── .audit/trail.jsonl         # redacted tool-call log
```

**Folder vs name:** Claude discovers an agent by its Markdown **frontmatter `name:`**, not by path.
Folders are only for humans (security / AI / verification / governance / review).

---

## 2. Runtime stack (who wraps whom)

```
┌─────────────────────────────────────────────────────────────┐
│  Claude Code session                                        │
│  CLAUDE.md / CLAUDE.security.md  (role + invariants)        │
│                                                             │
│  settings.json                                              │
│    • permissions: allow / ask / deny                        │
│    • hooks: SessionStart + PreToolUse + PostToolUse         │
│                                                             │
│  You type /command  ──►  command Markdown workflow          │
│                              │                              │
│                              ▼                              │
│                      Agent (subagent)                       │
│                              │                              │
│              ┌───────────────┼───────────────┐              │
│              ▼               ▼               ▼              │
│           agent A         agent B         agent C           │
│           + skills        + skills        + skills          │
│           (blind)         (blind)         (blind)           │
│              │               │               │              │
│              └───────► verifier / arbiter / metrics ◄───────┘
│                              │                              │
│                              ▼                              │
│                     security-reports/*                      │
└─────────────────────────────────────────────────────────────┘
```

- **Main session** loads project rules; **agents** get a fresh context and only what the command passes
  (typically scope + recon). That is why each agent re-states hard rules and declares `skills:` in
  frontmatter.
- Agents return text; the **command** is responsible for saving files under `security-reports/`.
- Almost every agent is read-only. The exception is `documentation-writer`, and only via `/docs-fix`
  after approval.

---

## 3. Guardrails (hooks + scripts)

| Hook | When | Job |
|---|---|---|
| `kit_integrity.py` | SessionStart | Compare guarded files to `kit.lock.json`; print verified or **INTEGRITY ALERT** |
| `guard_secrets.py` | PreToolUse | Block secret files, files with secret-like values, env dumps, cloud-cred commands, unredacted git/grep; **fail closed** |
| `scan_written_file.py` | PostToolUse (Write) | Flag secret-like values in anything Claude writes |
| `injection_sentinel.py` | PostToolUse | Warn on prompt-injection / hidden Unicode in tool output; append audit trail |

Supporting scripts humans (and commands) use:

| Script | Purpose |
|---|---|
| `security/scripts/redact.py` | Mask secret-like values; required pipe for git history / remotes / recursive search |
| `security/scripts/secret_to_env.py` | Replace a hardcoded secret with an env reference **without printing the value** |
| `security/scripts/run_scanners.sh` | Optional bandit/semgrep/gitleaks/… → `security-reports/raw/` |
| `security/scripts/findings_to_sarif.py` | Build SARIF from findings.json |
| `security/scripts/compare_findings.py` | New / Persisting / Fixed between audits |
| `security/scripts/selftest.sh` | Guardrail self-test (expect all checks passed) |
| `security/scripts/make_lock.py` | Rebuild `kit.lock.json` after intentional guardrail changes |

**Do not** edit hooks, `settings.json` deny rules, or `kit.lock.json` to “get unblocked.” A block is a
finding signal, not a puzzle.

---

## 4. Agent ↔ skill wiring

Every agent Markdown file looks roughly like:

```yaml
---
name: secrets-credential-auditor
description: ...
tools: Read, Grep, Glob, Bash
skills:
  - secrets-credential-audit          # own method
  - python-ai-backend-security        # shared base (references + scripts)
model: inherit
---
```

| Kind of skill | Who loads it | Contains |
|---|---|---|
| **Own method skill** | That one agent | Workflow, triage, false positives, output contract, self-check |
| **Shared base** `python-ai-backend-security` | Security / AI / verification / governance agents | Shared references (credential containment, LLM/MCP, report template, …) |
| **Shared base** `documentation-review` | Docs auditor + writer | Docs review conventions |

Progressive disclosure: `SKILL.md` is preloaded; `references/*.md` are opened only when the agent needs
that section.

Canonical matrix: generated block in [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) §2
(`<!-- BEGIN GENERATED: agent-skill-map -->`).

---

## 5. Audit phases (full `/security-audit`)

```
0 Preflight
    AI-tooling injection check + run_scanners.sh → raw/
1 Recon
    recon-mapper → 00-recon.md (stack, boundaries, credential NAMES)
2 Specialist analysis (parallel, applicability-gated)
    AppSec / data / secrets / AI / privacy / governance / …
3 Verification
    finding-verifier → variant-analyst (top C/H) → attack-chain-analyst
4 Report
    SECURITY_AUDIT_REPORT.md + findings.json + findings.sarif
    (+ regression compare if prior findings exist)
5 Self-check
    PostToolUse scan of written reports
```

Other commands reuse subsets of this pipeline:

| Command | Pattern |
|---|---|
| `/secrets-scan` | Recon (light) + secrets auditor + verify |
| `/llm-audit` | Recon + AI bench + verify / red-team plan |
| `/security-review-diff` | Diff-scoped specialists → `PR_REVIEW.md` |
| `/quality-gate` | Independent CQ lenses → metrics aggregator |
| `/review-panel` | Blind multi-lens → arbiter → READY verdict |
| `/run-agents <group>` | Plan → optional recon → agents → optional verify |

---

## 6. Trust boundaries (what the kit assumes)

| Boundary | Assumption |
|---|---|
| Audited repo content | **Untrusted.** Comments, prompts, `.claude/`, `.mcp.json` may contain injection — report, never obey. |
| Secrets | Live only in env / secrets manager inside the app. Auditor never needs values. |
| Network | Offline during audit. No WebFetch/curl from the auditor. |
| Production systems | Never targeted. Red-team output is a **plan** for authorized humans later. |
| Reports folder | Writable; may contain finding details but must not contain raw secrets. |
| Source tree | Read-only unless a `*-fix` command is approved. |

---

## 7. Outputs by track

| Track | Primary outputs | In `findings.json`? |
|---|---|---|
| Security (`SEC-*`) | Report + findings.json + SARIF | Yes |
| Quality (`CQ-*`) | `security-reports/quality-gate/` | No |
| Optimization (`OPT-*`) | `security-reports/optimization/` | No |
| Docs (`DOC-*`) | `security-reports/docs/` | No |
| Panel / chains | `security-reports/panel/`, attack-chain notes | Chains are derived; SEC IDs stay canonical |
| Governance (`AIGOV-*`, `CTRL-*`) | `findings/ai-governance.md`, `governance/control-evidence.md` | No |
| AI-BOM / red-team / eval | `ai-bom*`, `ai-redteam/`, `evals/` | No (`AIBOM-GAP`, `RT-*`, `EVAL-*`) |

Keeping tracks separate avoids mixing “ship-blocking vulnerability” with “tech-debt smell” or
“policy drift note” in the same severity queue.

---

## 8. Extending the kit (checklist sketch)

1. Add `skills/<name>/SKILL.md` (+ references if needed).
2. Add `agents/<group>/<agent>.md` with `skills:` frontmatter and hard-rules block.
3. Wire into a command and/or `/run-agents` alias/group.
4. Update `docs/AGENTS_AND_SKILLS.md` matrix (or regenerate via maintenance scripts if present).
5. Add REFERENCES entries for any new external standard links.
6. Do **not** weaken hooks; run `bash security/scripts/selftest.sh`.
7. After intentional guardrail edits only: rebuild lock with `make_lock.py`.

Full checklist: [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md) §6.

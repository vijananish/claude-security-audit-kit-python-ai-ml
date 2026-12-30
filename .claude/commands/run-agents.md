---
description: Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan. Empty argument lists the agents, aliases and groups
argument-hint: "<agent|alias|group>[,<agent|alias|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /run-agents

- **Purpose:** Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan
- **Arguments:** `<agent|alias|group>[,<agent|alias|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** Any of the 51 agents, by name, alias or group (see Step 0)
- **Writes:** `runs/<run-id>/` + each agent's usual folder
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** Yes: shows a plan and waits for your approval
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Request: `$ARGUMENTS`. Follow CLAUDE.md §3 for every step. This command orchestrates the kit's subagents;
it never edits source code (documentation writing stays in `/docs-fix`, code fixes in `/fix`).

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: pass the changed-file list to every selected agent; if `scope=` is also given, use the intersection.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

### Step 0 - Empty request: show the menu and stop
If `$ARGUMENTS` is empty, print the tables below (agents, aliases, groups, options) and an example
for each form, then stop.

#### Agents and aliases
| Alias | Agent | Needs |
|---|---|---|
| `recon` | recon-mapper | - |
| `threat` | threat-modeler | recon (added automatically) |
| `secrets` | secrets-credential-auditor | - |
| `appsec` | appsec-python-auditor | - |
| `api` | api-surface-analyzer | recon (added automatically); optional `base=<ref>` |
| `data` | data-layer-auditor | - |
| `supply-chain` | supply-chain-config-auditor | - |
| `defaults` | insecure-defaults-auditor | - |
| `crypto` | crypto-auditor | - |
| `iac` | container-iac-auditor | deployment files (skipped with a note if none) |
| `logging` | logging-detection-auditor | - |
| `llm` | llm-prompt-security-auditor | LLM usage in recon (skipped with a note if none) |
| `mcp` | mcp-tool-auditor | MCP/tools in recon (skipped with a note if none) |
| `ai-supply` | ai-model-supply-chain-auditor | model/dataset loading in recon (skipped with a note if none) |
| `agentic` | agentic-ai-security-auditor | agents / tool-calling / multi-agent / A2A / computer-use in recon (skipped with a note if none); OWASP ASI01-ASI10 |
| `rag` | rag-pipeline-security-auditor | retrieval, vector store or agent memory store in recon (skipped with a note if none); LLM08:2025 |
| `mlops` | mlops-platform-security-auditor | MLflow/Ray/Kubeflow/Jupyter/Airflow/W&B etc. or notebooks in the repo (skipped with a note if none) |
| `serving` | model-serving-security-auditor | self-hosted inference (vLLM, Ollama, TGI, Triton, llama.cpp, TorchServe, LiteLLM proxy as server...) (skipped with a note if none) |
| `gateway` | llm-gateway-auditor | LiteLLM proxy / OpenRouter / OpenAI-compatible or custom AI gateway (key pooling, virtual keys, prompt logs, budgets) (skipped with a note if none) |
| `embed-cache` | embedding-cache-auditor | embedding / semantic / LLM-response caches shared across tenants (RedisSemanticCache, GPTCache, custom Redis/SQLite) (skipped with a note if none) |
| `ml-privacy` | ml-privacy-attack-auditor | training/fine-tuning, feedback capture, or models whose scores/logprobs/embeddings are returned (skipped with a note if none) |
| `redteam-plan` | ai-redteam-test-designer | LLM usage in recon; guardrail review + authorized test plan, never executed → `ai-redteam/` |
| `aibom` | ai-bom-inventory-builder | any AI usage in recon; AI component inventory + CycloneDX ML-BOM skeleton → `ai-bom.md`, `ai-bom.cdx.json` |
| `privacy` | privacy-data-protection-auditor | - (personal-data inventory and flow map, minimisation, retention, erasure propagation across every store, LINDDUN; owns `SEC-PRIV`) |
| `ai-safety` | ai-output-safety-reviewer | LLM usage in recon (skipped with a note if none); misinformation (LLM07:2026), high-stakes gating, fail-safe, harm moderation, fairness, transparency; `AISAFE-` |
| `identity` | identity-access-auditor | - (authorization matrix, authn, tokens, OAuth/OIDC, service and agent identities) |
| `logic` | business-logic-abuse-auditor | - (value map, abuse cases, payments/credits/quotas, LLM denial-of-wallet) |
| `verify` | finding-verifier | findings from this run or `security-reports/findings/*.md` |
| `variants` | variant-analyst | `--finding=<ID>`, or the top confirmed Critical/High of this run |
| `vet` | skill-vetter | `--vet=<path>` |
| `compliance` | compliance-mapper | verified findings (`findings.json`); `--frameworks=` optional |
| `ai-gov` | ai-risk-governance-auditor | AI usage in recon (skipped with a note if none); use-case risk signals, HITL, change-control, GOVERN/MAP → `findings/ai-governance.md`, `AIGOV-` |
| `controls` | policy-control-evidence-auditor | - (policy vs code evidence pack, claim drift → `governance/control-evidence.md`, `CTRL-`) |
| `optimize` | code-structure-optimizer | - |
| `algo` | algorithm-optimizer | - (algorithmic complexity / DSA) |
| `oop` | oop-design-reviewer | - (object-oriented design) |
| `quality` | python-quality-reviewer | - (never executes repo code unless approved in the plan) |
| `bugs` | reliability-bug-analyzer | - (SonarQube reliability) |
| `smells` | maintainability-smell-analyzer | - (SonarQube maintainability) |
| `metrics` | code-metrics-analyzer | - (metrics, ratings + quality gate; aggregates bugs/smells/security) |
| `docs` | documentation-auditor | - (writing docs is `/docs-fix` only) |
| `types` | type-safety-reviewer | - (mypy/Pyright-strict lens, `CQ-TYPE`) |
| `async` | concurrency-async-reviewer | async/threads/workers in recon or code (skipped with a note if none), `CQ-ASYNC` |
| `tests` | test-adequacy-reviewer | - (critical-path test map + static mutation reasoning, `CQ-TEST`; gets `findings.json` if present) |
| `deps` | dependency-hygiene-reviewer | a dependency manifest or third-party imports (skipped with a note if neither); licences + unused/undeclared deps, `CQ-DEP` |
| `tools` | tool-agent-hygiene-reviewer | LLM tools, agents, MCP servers or `.claude/` AI tooling (skipped with a note if none); descriptions, dead/unregistered tools, unused agents/skills/MCP servers, broken cross-references, `CQ-TOOL` |
| `resilience` | resilience-sre-reviewer | - (SRE outage/load lens, `CQ-RES`) |
| `chains` | attack-chain-analyst | verified SEC findings (after verification); red-team kill chains, `CHAIN-` |
| `eval` | eval-grader | existing run outputs + an `examples/*/EXPECTED_*.md` suite (normally via `/kit-eval`); `EVAL-` |
| `arbiter` | review-arbiter | outputs of at least two other lenses (this run or existing reports); `PANEL-` |

Full agent names are accepted as well as aliases.

#### Groups
| Group | Expands to |
|---|---|
| `security` | secrets, appsec, identity, logic, privacy, ai-safety, data, supply-chain, defaults, crypto, iac, logging, llm, mcp, ai-supply, agentic, rag, mlops, serving, gateway, embed-cache, ml-privacy, aibom, ai-gov, controls (+ verify) |
| `ai` | llm, mcp, agentic, rag, tools, ai-safety, privacy, ai-supply, mlops, serving, gateway, embed-cache, ml-privacy, redteam-plan, aibom, ai-gov, and secrets limited to INV-05/06/07 (+ verify) |
| `ai-core` | llm, mcp, agentic, rag (+ verify) - the fast AI pass |
| `ai-infra` | ai-supply, mlops, serving, gateway, embed-cache, aibom (+ verify) - models, platforms, inference, gateways, caches, inventory |
| `appsec-core` | appsec, api, identity, logic, data, defaults, crypto (+ verify) |
| `infra` | supply-chain, iac, logging (+ verify) |
| `codequality` | both quality reviews: quality (normal) + bugs, smells, types, async, tests, deps, resilience, tools, metrics (SonarQube-style gate) |
| `sonar` | the `/quality-gate` lens set: bugs, smells, types, async, tests, deps, resilience, tools, then metrics |
| `redteam` | security group + chains (+ verify) |
| `panel` | the `/review-panel` standard panel: appsec, secrets, llm, mcp, tools, bugs, types, async, tests, resilience, oop, then chains (if High+ SEC) and arbiter |
| `engineering` | optimize, algo, oop, quality, bugs, smells, types, async, tests, deps, resilience, tools, metrics, docs |
| `design` | threat (after recon) |
| `governance` | ai-gov, controls, compliance (+ aibom when AI frameworks needed and AI-BOM missing); not `vet` unless `--vet=` is given |
| `all` | security + threat + engineering + bounded variants + chains + governance + arbiter (not `vet` unless `--vet=` is given; never documentation-writer) |

#### Options
`scope=<path>` (default whole repo) - `--no-verify` (skip finding-verifier; findings stay "unverified") -
`--vet=<path>` - `--finding=<ID>[,<ID>]` - `--frameworks=<list>` for compliance.

### Step 1 - Resolve and order
1. Parse the request into a set of agents (aliases, full names, groups; comma or space separated).
   Unknown names: stop and show the closest matches from the table.
2. Add dependencies automatically and say so in the plan:
   - any analysis agent and no `security-reports/00-recon.md` (or recon older than the latest commit) -> add **recon-mapper** first;
   - any security or AI specialist and not `--no-verify` -> add **finding-verifier** after them;
   - `variants` without `--finding` -> runs after verification on the top 5 confirmed Critical/High;
   - `compliance` -> needs `security-reports/findings.json`; if this run produces security findings, it
     runs after the report step; if none exist at all, drop it and say why.
   - `metrics` together with any of `bugs`, `smells`, `types`, `async`, `tests`, `deps`, `resilience`, `tools` ->
     **code-metrics-analyzer runs after them** (still in P2, as a second wave) and receives each one's
     Rating input (counts, highest severity, minutes) and the list of lenses not run, as in `/quality-gate`.
   - `chains` -> runs in P4b after verification, on verified findings only; needs at least one confirmed
     SEC finding (this run or `findings.json`), else drop it and say why.
   - `arbiter` -> runs in P5a, last of the analysis steps, with every output path of this run (and existing
     reports for lenses not re-run); needs outputs from at least two lenses, else drop it and say why.
   - **Independence**: P2 agents never receive each other's outputs (only `metrics` aggregates, and only
     rating inputs). Cross-lens reasoning belongs to `chains` and `arbiter`.
3. Order into phases:
   - **P0 Preflight** (only if a security/AI agent is selected): session start said "guardrails verified";
     `bash security/scripts/selftest.sh`; `bash security/scripts/run_scanners.sh` (once per run).
   - **P1 Recon**: recon-mapper.
   - **P2 Analysis (parallel)**: all selected specialists plus threat, optimize, quality, bugs, smells, types,
     async, tests, deps, resilience, docs, vet, ai-gov, controls, gateway, embed-cache; then `metrics`
     (second wave, after the CQ lenses) (threat-modeler also receives this run's findings at P5 if it is
     re-run in incremental mode).
   - **P3 Verification**: finding-verifier over all security/AI findings of this run (batched by area).
   - **P4 Variants**: variant-analyst.
   - **P4b Attack chains**: attack-chain-analyst (red-team view over verified findings).
   - **P5a Arbitration**: review-arbiter (devil's advocate, conflicts, duplicates, consensus, gaps).
     SEC re-ratings it suggests go back through finding-verifier before they are applied.
   - **P5 Report**: see Step 4.
   - **P6 Compliance**: compliance-mapper (receives `ai-governance.md` and `control-evidence.md` when those agents ran).

### Step 2 - Plan, then confirm
Present:
```
Agent Run Plan
Requested:  {what the user typed}
Will run:   P1 recon-mapper (auto: recon missing) -> P2 crypto-auditor, logging-detection-auditor (parallel)
            -> P3 finding-verifier -> P5 report
Skipped:    {agent - reason}
Scope:      {path}
Outputs:    security-reports/runs/{YYYY-MM-DD-HHMM}/... (+ findings.json / SARIF if security findings)
Not done:   no source edits, no network, no live testing
```
Ask with the interactive question tool: "Run this plan?" - "Yes, run" | "Modify" | "Cancel"
(for `quality`, add "Yes, and allow running the test suite / mypy"). Headless: write the plan into
the run summary and continue.

### Step 3 - Execute
- `mkdir -p security-reports/runs/<run-id> security-reports/findings`.
- Run each phase in order; launch every agent of a phase in parallel where possible. Pass each agent:
  scope, the recon path, scanner output paths, and the inputs its "Inputs you may receive" section names
  (for example the LLM auditor gets the ai-supply finding IDs; secrets limited to INV-05/06/07 in the `ai` group).
- Save each agent's output verbatim to its usual file (`security-reports/findings/<area>.md`, `00-recon.md`,
  `optimization/`, `quality/`, `docs/`, `skill-vetting/`; the CQ lenses go to `quality-gate/` as `bugs.md`,
  `smells.md`, `types.md`, `async.md`, `tests.md`, `deps.md`, `resilience.md`, `tools.md`, `metrics.json` + the dated
  scorecard; `chains` to `findings/chains.md`; `arbiter` to `runs/<run-id>/ARBITER.md`) and copy the path into the run summary.
- When both kinds of quality review ran (e.g. `codequality`), the run summary gets one "Code quality" section:
  the normal review's readiness verdict and top `QA-` findings next to the SonarQube-style gate (PASS/FAIL),
  A–E ratings, technical debt and top `CQ-` findings, with any issue both reviews found listed once.
- When `arbiter` ran, the run summary opens with its panel verdict and lists its conflicts and gaps.
- If a Read/Grep/Glob-only specialist reports a file as "blocked: holds secret-like values", run
  `python3 security/scripts/redact.py -n <file>` yourself and pass the masked view back.
- If an agent fails or is skipped, record why and continue with the rest.

### Step 4 - Report
- **Security/AI findings produced** (any specialist ran): apply verifier verdicts, de-duplicate, keep stable
  IDs. If the `security` group or `all` ran, follow `/security-audit` Phase 4-5 in full
  (`SECURITY_AUDIT_REPORT.md`, `findings.json`, SARIF, comparison). For a partial run, merge the verified
  findings into `security-reports/findings.json` (update existing IDs/fingerprints, next free IDs for new
  ones; keep findings from areas not re-run), regenerate SARIF with `python3 security/scripts/findings_to_sarif.py`,
  and mark in the run summary which areas were re-checked.
- **Always** write `security-reports/runs/<run-id>/RUN_SUMMARY.md`: plan, phases with agents and status
  (done / skipped / failed + reason), severity counts per agent, top findings (one line each), output file
  paths, coverage gaps, and suggested next commands (`/fix <ID>`, `/docs-fix`, `/variant-hunt <ID>`).
- `python3 security/scripts/redact.py --check` on every file written in this run; mask any hit.

### Step 5 - Chat summary
Agents run / skipped (with reasons), severity counts, the top 5 findings across agents, output paths, and
the next suggested command.

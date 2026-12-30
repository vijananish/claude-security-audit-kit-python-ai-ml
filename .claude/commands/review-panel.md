---
description: Multi-perspective review panel - runs several independent reviewers (security, AI, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots. Read-only, no network, never runs the code
argument-hint: "[scope=<path>] [panel=standard|full|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /review-panel

- **Purpose:** Multi-perspective review panel - runs several independent reviewers (security, AI, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots
- **Arguments:** `[scope=<path>] [panel=standard|full|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `appsec-python-auditor`, `secrets-credential-auditor`, `llm-prompt-security-auditor`, `mcp-tool-auditor`, `tool-agent-hygiene-reviewer`, `reliability-bug-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `resilience-sre-reviewer`, `oop-design-reviewer`, `identity-access-auditor`, `business-logic-abuse-auditor`, `privacy-data-protection-auditor`, `ai-output-safety-reviewer`, `agentic-ai-security-auditor`, `rag-pipeline-security-auditor`, `llm-gateway-auditor`, `embedding-cache-auditor`, `data-layer-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `maintainability-smell-analyzer`, `dependency-hygiene-reviewer`, `algorithm-optimizer`, `code-structure-optimizer`, `python-quality-reviewer`, `documentation-auditor`, `threat-modeler`, `ai-risk-governance-auditor`, `policy-control-evidence-auditor`, `recon-mapper`, `finding-verifier`, `attack-chain-analyst`, `review-arbiter`
- **Writes:** `panel/<run-id>/PANEL.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** Yes: shows a plan and waits for your approval
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Request: `$ARGUMENTS`. Follow CLAUDE.md §3. Read-only except reports under `security-reports/panel/`.
Purpose: no single reviewer's perspective decides the outcome. Every lens reviews the **same scope**
independently; only the arbiter sees them all.

Do not modify source code in this command.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: every panelist receives only the changed-file list, and the report ends with the PR readiness verdict.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

### Step 0 - Resolve scope and panel
- `scope=<path>` (default whole repo). `base=<ref>`: scope becomes the changed Python/config files from
  `git diff --name-only <ref>...HEAD` (pass the list to every panelist and tell them to report only on
  changed lines and the code those lines reach).
- Panels (aliases are the `/run-agents` aliases):
  | Panel | Lenses |
  |---|---|
  | `standard` (default) | `appsec`, `secrets`, `llm`*, `mcp`*, `tools`*, `bugs`, `types`, `async`*, `tests`, `resilience`, `oop` |
  | `full` | standard + `identity`, `logic`, `privacy`, `ai-safety`*, `agentic`*, `rag`*, `gateway`*, `embed-cache`*, `data`, `defaults`, `crypto`, `smells`, `deps`, `algo`, `optimize`, `quality`, `docs`, `threat`, `ai-gov`*, `controls` |
  | `<alias,...>` | exactly those (at least 3 lenses from at least 2 families — security / quality / design; refuse fewer and say why) |
  `*` = skipped with a note when recon shows no LLM usage / MCP / async code.
- If `security-reports/00-recon.md` is missing or older than HEAD, add **recon-mapper** first.

### Step 1 - Plan, then confirm
Show: lenses (grouped by family), skipped lenses with reasons, scope/diff size, output folder
`security-reports/panel/<YYYY-MM-DD-HHMM>/`, and "not done: no source edits, no network, no live testing".
Ask with the interactive question tool: "Run this panel?" - "Yes, run" | "Modify" | "Cancel".
Headless: record the plan in `PANEL.md` and continue.

### Step 2 - Independent review (parallel, blind)
- `mkdir -p security-reports/panel/<run-id>`.
- Launch every panelist at once. Each receives **only** the scope (or diff file list), recon and its own
  normal inputs - never another panelist's output, and no hint of what others are looking for.
- Save each output verbatim to `security-reports/panel/<run-id>/<alias>.md`. Record failures/skips.
- Security panelists' SEC findings go through **finding-verifier** (batched) before the arbiter sees them;
  save the verdicts to `verification.md`. Quality/design findings are not verified here (the arbiter
  challenges them instead).
- If at least one confirmed High/Critical SEC finding exists, run **attack-chain-analyst** on the verified
  findings + recon → `chains.md` (it is another perspective: the attacker's).

### Step 3 - Arbitration
Unless `--no-arbiter`: invoke **review-arbiter** with the paths of every panelist output, `verification.md`,
`chains.md` (if any), recon, and the list of lenses that did not run. Save its output to `ARBITER.md`.
Where it suggests a SEC re-rating, run **finding-verifier** on that item before accepting it; never accept
a re-rating on the arbiter's word alone.

### Step 4 - Panel report
Write `security-reports/panel/<run-id>/PANEL.md`:
1. Plan and lenses run / skipped.
2. **Panel verdict** (from the arbiter) and a findings-by-lens × severity table.
3. **High-consensus issues** (≥ 2 independent lenses) first, then single-lens High+/Critical+/Blocker items.
4. **Conflicts** and their resolutions (security and correctness guardrails win; genuine trade-offs are
   listed for a human decision with the owner named).
5. **Challenged findings** (upheld / downgrade / upgrade suggested / needs human).
6. **Attack chains** summary and chain-breaker fixes (if run).
7. **PR readiness** (only with `base=<ref>`): one verdict for the diff - **READY** (no Critical/High SEC,
   no Blocker/Critical CQ, no unresolved PANEL-CONFLICT on changed lines), **READY WITH FIXES** (only
   Medium/Major or lower on changed lines, each listed with its fix), or **NOT READY** (the blocking items).
   Also state which static checks ran (each lens) and that nothing was executed; if the human approved
   running the project's lint/type/test commands, report their pass/fail separately.
8. **Gaps** with the exact `/run-agents <alias> scope=<path>` command to close each, and the arbiter's
   blind-spot questions for humans.
If SEC findings were produced, merge the verified ones into `security-reports/findings.json` exactly as
`/run-agents` Step 4 describes (partial-run merge) and regenerate SARIF. `CQ-`, `QA-`, `OPT-`, `DOC-`,
`CHAIN-` and `PANEL-` IDs never enter `findings.json`/SARIF.

### Step 5 - Self-check and chat summary
`python3 security/scripts/redact.py --check` on every file written. In chat: the panel verdict, the top 5
high-consensus issues, the most important conflict and its resolution, lenses skipped, and the next
commands (`/fix <ID>`, `/run-agents <alias> scope=<path>` for gaps).

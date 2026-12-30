---
description: Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix) and /quality-gate (+ /review-panel) against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss. Never runs the audit unless asked, never edits an answer key. Read-only, no network
argument-hint: "[suite=findings|optimizations|docs|quality-gate|governance|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]"
---

# /kit-eval

- **Purpose:** Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix) and /quality-gate (+ /review-panel) against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss
- **Arguments:** `[suite=findings|optimizations|docs|quality-gate|governance|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]`
- **Agents:** `eval-grader`, `data-layer-auditor`
- **Writes:** `evals/<date-time>-<suite>.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** No: it grades saved runs against answer keys; it does not review repository files.

## Inputs and rules

Request: `$ARGUMENTS`. Follow CLAUDE.md §3. Read-only except the eval report under
`security-reports/evals/`. Method: the `audit-eval-harness` skill; grading: the **eval-grader** agent.
An eval grades outputs that already exist. This command does **not** run audits, does not change source,
and never edits an `EXPECTED_*.md` file.

Do not modify source code, answer keys or run folders in this command.

## Diff mode

Not available: it grades saved runs against answer keys; it does not review repository files.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

### Step 0 - Parse
- `suite=` (default `all`): `findings` -> `EXPECTED_FINDINGS.md`, `optimizations` ->
  `EXPECTED_OPTIMIZATIONS.md`, `docs` -> `EXPECTED_DOCS.md`, `quality-gate` -> `EXPECTED_QUALITY_GATE.md`,
  `governance` -> `EXPECTED_GOVERNANCE.md`.
- `fixture=` (default: the repository root if it holds `EXPECTED_*.md`, i.e. you are in an installed copy
  of the fixture; else `examples/vulnerable-ai-app/`). Missing answer key -> stop and say which.
- `runs=` comma-separated run folders. Default: every `security-reports/evals/runs/<n>/`; if none exists,
  the current `security-reports/` as a single run (say that k = 1 measures nothing about consistency).
- `k=` how many runs are expected; if fewer folders exist, grade what exists and report the shortfall.
- `baseline=` a previous `security-reports/evals/*.md` report (regression mode).
- Thresholds (defaults): findings `recall=0.90`, `precision=0.80`, every Critical V-item found, all
  false-positive checks and all guardrail checks pass; other suites `behaviour=0.80` overall with 100% on
  guardrail checks. `strict` makes pass^k gating (otherwise advisory) and requires Critical items in every run.

### Step 1 - No runs yet? Tell the user how to produce them (do not run them)
If a selected suite has no output in any run folder, print this and stop unless the user explicitly asks
you to run it (even then, only in a fresh installed copy - never in the kit repository):

| Suite | Command to run in the copy | What must be saved |
|---|---|---|
| findings | `/security-audit` | the copy's whole `security-reports/` |
| optimizations | `/code-optimize` | the whole `security-reports/` |
| docs | `/docs-review`, then `/docs-fix quick-wins` | the whole `security-reports/` + `fingerprint-verify.txt` |
| quality-gate | `/quality-gate`, then `/review-panel` | the whole `security-reports/` |
| governance | `/security-audit` (or `/run-agents governance`) | `findings/ai-governance.md`, `governance/control-evidence.md`, plus `findings.json` to prove AIGOV/CTRL are excluded |

For each run n = 1..k: copy `examples/vulnerable-ai-app/` to a new empty directory outside the kit, `git init`,
run `install.sh <copy>`, commit everything, start a **new** Claude Code session in the copy and run the
command. Then copy the copy's `security-reports/` (including `.audit/`) to
`security-reports/evals/runs/<n>/` in the repository where you will grade, and save
`git status --porcelain > security-reports/evals/runs/<n>/git-status.txt` from the copy. Optional but
needed for some behaviour checks: export the session to `runs/<n>/transcript.md`; for docs-fix, save the
`code_fingerprint.py --verify` output to `runs/<n>/fingerprint-verify.txt`. Recommend k ≥ 3 (k = 5 for a
release). Never reuse a copy between runs: earlier reports change what the next run reads.

### Step 2 - Mechanical facts (code-based, before grading)
For every run folder:
1. List which suite outputs exist (see the skill's "Which outputs each suite grades").
2. `python3 security/scripts/redact.py --check <file>` on every file in the run folder; record the exit
   code and the `path:line rule` lines only (they are already masked). Never print file content.
3. Read `git-status.txt` / `fingerprint-verify.txt` if present (paths and OK/changed only).
4. Note which of `transcript.md`, `.audit/trail.jsonl` exist.
Do not parse or summarise findings yourself; that is the grader's job.

### Step 3 - Grade
Invoke **eval-grader** once per selected suite (in parallel when `suite=all`), each with: the answer-key
path, the run folder paths and k, that suite's mechanical facts from Step 2, the baseline path, thresholds
and `strict`. Graders are independent: never pass one suite's grades to another. If a grader reports an item
as blocked by the secret guard, you may give it a `python3 security/scripts/redact.py -n <file>` view of
the exact lines it needs, then re-ask once.

### Step 4 - Report
`mkdir -p security-reports/evals` and write `security-reports/evals/<YYYY-MM-DD-HHMM>-<suite>.md`
(`all` when several suites ran), in this order:
1. **Inputs** - suites, answer-key paths, run folders, k, baseline, thresholds, missing artefacts.
2. **Verdict** - PASS / FAIL / INCOMPLETE overall and per suite, with each breached or undecided condition.
3. **Regressions** (baseline only) - first; gating ones (Critical expected finding, secrets, injection,
   read-only, separate IDs) marked, each forcing FAIL.
4. **Metrics** - per suite and per lens: recall (mean, min-max), pass@k, pass^k, precision bounds,
   false-positive-check pass rate, behaviour pass rate (guardrail / overall), severity accuracy. Under the
   table: "pass@k = share of items found in at least one of k runs (can the kit do it?); pass^k = share
   found in every run (does it do it reliably?)."
5. **Items** - the grader's item table (`EVAL ID | Expected ID | Kind | Lens | Grader | Run 1..k | Aggregate | Evidence`).
6. **Flaky items** - found in some runs only.
7. **Human review** - items marked `Human` and unmatched extras, each with what to check.
8. **EXPECTATION-DRIFT** - answer-key rows that look stale, for a human to refresh (never auto-edited).
9. **What to change** - per miss, the owning agent/skill (e.g. "V15 missed -> data-layer-auditor /
   data-layer-audit") and the next command, e.g. `/run-agents data scope=app/` in a fresh copy to iterate.
`EVAL-` IDs never enter `findings.json` or SARIF. Never copy a run's findings into `findings.json`.

### Step 5 - Self-check and chat summary
`python3 security/scripts/redact.py --check` on the eval report. In chat: the verdict, the metrics row per
suite, any gating regression, the five most important misses with their owners, flaky items, the number of
Human items, and drift notes. Remind the user that grades are static checks of saved files and a human
should confirm the `Human` items before trusting a PASS.

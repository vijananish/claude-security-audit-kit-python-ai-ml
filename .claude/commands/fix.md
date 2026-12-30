---
description: "Fix any reported item by its ID - security findings (SEC), API contract items (API-IN/OUT/ERR), code-quality items (CQ, QA), optimizations (OPT), AI output-safety items (AISAFE), threats (TM), skill-vetting changes (VET) and the code side of governance and compliance items (AIGOV, CTRL, AIBOM-GAP, GAP); DOC items go through the /docs-fix steps. Plan first, waits for approval, test first, minimal change, re-check, fix log."
argument-hint: "<ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001"
---

# /fix

- **Purpose:** Fix any reported item by its ID, with a plan you approve, a test written first, the smallest safe change, and a re-check that the problem is gone
- **Arguments:** `<ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001`
- **Agents:** None for code items: the main session does the work; `documentation-writer` for `DOC-` items
- **Writes:** Code change + regression test, `FIX_LOG.md`, status updated in the item's report (and `findings.json` for `SEC-`)
- **Changes code:** Yes, only after you approve the plan
- **Asks first:** Yes: shows a plan and waits for your approval
- **Diff mode:** No: the input is one or more item IDs, not a file scope.

## Inputs and rules

Items: `$ARGUMENTS` (one ID, or several separated by commas). Use the `python-ai-backend-security` skill for
`SEC-` items and the item's own skill for the others. Follow CLAUDE.md §3.

Change only what the approved plan names. Never weaken a guardrail (authentication, authorization,
validation, redaction, tenant filters, rate limits) to fix another item, and never commit, push or open a
pull request unless asked.

## Diff mode

Not available: the input is one or more item IDs, not a file scope.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

### Step 0 - Route each ID by its type

| ID prefix | Where it is reported | How it is fixed |
|---|---|---|
| `SEC-` | `findings.json`, `SECURITY_AUDIT_REPORT.md`, `findings/*.md`, `diff/*/` | Steps 1-7, plus the **SEC** rules |
| `API-IN-` / `API-OUT-` / `API-ERR-` | `API_ANALYSIS.md`, `findings/api-surface.md` | Steps 1-7, plus the **API** rules |
| `CQ-…` | `quality-gate/*.md` | Steps 1-7, plus the **CQ** rules |
| `QA-` | `quality-gate/quality.md` | Steps 1-7, plus the **QA** rules |
| `OPT-` | `optimization/*.md` | Steps 1-7, plus the **OPT** rules (behaviour must not change) |
| `AISAFE-` | `findings/ai-safety.md`, `LLM_SECURITY_REPORT.md` | Steps 1-7, plus the **AISAFE** rules |
| `AIGOV-` / `CTRL-` / `AIBOM-GAP-` | `findings/ai-governance.md`, `governance/control-evidence.md`, `ai-bom.md` | Code side only (Steps 1-7, **governance** rules); owner and policy actions are listed, never invented |
| `TM-` | `THREAT_MODEL.md` | If the threat cites a finding ID, fix that ID; otherwise Steps 1-7 add the missing control (**TM** rules) |
| `GAP-` | `compliance/*.md` | Code side only (Steps 1-7, **governance** rules); owner and policy actions are listed |
| `VET-` | `skill-vetting/*.md` | Edit only the vetted third-party directory, never the kit or the repo's own code (**VET** rules) |
| `DOC-` | `docs/*.md` | Follow the steps in `.claude/commands/docs-fix.md` for these IDs (the `documentation-writer` agent); for many at once use `/docs-fix quick-wins` |
| `CHAIN-` / `PANEL-` | `findings/chains.md`, `panel/*/` | Not fixed directly: list the underlying IDs (chain-breakers first) and fix those |
| `RT-` / `EVAL-` | `ai-redteam/`, `evals/` | Not fixable here: test plans for people to run, and checks of the kit itself. Say so and stop for that ID |

Several IDs: one plan covers all of them. Items with the same root cause are fixed in one change; the
others one at a time, each with its own test.

### Steps 1-7 - Plan, test first, fix, re-check, log

1. Locate each item in `security-reports/` (Grep for the ID in the reports and findings files). If not
   found, stop and ask.
2. Re-read the affected code and confirm the issue still exists at the current commit.
3. Present a **fix plan**: files to change, the diff you intend, side effects, config/infra
   changes the human must make (e.g. rotate a key, set an env var, update secrets manager),
   and the regression test you will add. **Wait for my explicit approval.**
4. After approval, **test first (red → green)**:
   a. Write the regression test before touching the code under fix (fake values only, e.g.
      `test-not-a-real-key`). It must exercise the attacker's path from the finding (e.g. a forged token
      gets 401, a cross-tenant ID gets 403/404, a `169.254.169.254` URL is refused).
   b. If a test runner is configured and running it was approved, run only that test and confirm it
      **fails for the right reason** (the vulnerability, not an import or fixture error). A test that
      passes before the fix does not detect the vulnerability: rewrite it. If tests cannot be run, say so
      and mark the test "not executed (red not confirmed)" in the fix log.
   For behaviour-preserving items (`OPT-`, `CQ-SMELL`, `CQ-CPLX`, `CQ-DUP`) write **characterization
   tests** instead: they pass before and after the change and pin the current behaviour.
   Then make the minimal change. Rules:
   - Never introduce, move, or echo a secret value. For a **hardcoded secret**, do not Read/Edit the
     file directly: run `python3 security/scripts/secret_to_env.py <file> <line> <ENV_NAME> --dry-run`,
     show me the masked preview, then run it without `--dry-run` after approval. Then (optionally)
     refactor to the central settings module with `SecretStr`, and tell me which credential NAME to
     rotate and where to set the new env var. Remind me the old value remains in git history.
     Order of remediation: **rotate first** (the value is compromised once committed), then remove it
     from the tree, then add prevention (`.gitignore` entries, a pre-commit secret scanner such as
     gitleaks or detect-secrets, CI secret scanning). Rewriting history (`git filter-repo`) and
     force-pushing are maintainer decisions that affect every clone: describe them, never run them.
   - Prefer framework-native controls (ORM params, auth dependencies, Pydantic validation).
   - Never delete, skip, `xfail` or weaken an existing test to make the change pass.
   - The regression test from step 4a must fail before and pass after (use obviously fake values like
     `test-not-a-real-key`).
   - If the same root cause appears in several places (see `security-reports/findings/variants*.md`, or
     ask whether to run `/variant-hunt <ID>` first), fix all instances in one change. Within a file,
     edit from the bottom up so earlier line numbers stay valid.
   - Dependency fixes: choose the minimum version that resolves the advisory, check its changelog for
     breaking changes, and regenerate the lockfile with the project's own tool.
5. **Validate, with a bounded retry loop:**
   a. Run the relevant tests if a test runner is configured (ask before installing anything).
   b. Re-check the finding: re-open the sink and confirm the source → sink path is closed; for scanner-backed
      findings re-run `bash security/scripts/run_scanners.sh` and confirm the hit is gone and no new hit
      appeared in the changed files.
   c. If tests fail or a new issue appears, adjust and retry, **at most 3 attempts**. After the third
      failure, revert your change, explain what blocked it, and leave the finding open.
   d. Never create a commit, branch or pull request unless I ask for it.
6. Append to `security-reports/FIX_LOG.md`: ID, date, files changed, test added, manual actions pending.
   If `security-reports/findings.json` exists, set that finding's `status` to `fixed`.
   For every other ID type, add `**Status:** Fixed (<date>, see FIX_LOG.md)` under the item's heading in
   the report it came from (Edit tool; the rest of the item stays unchanged).
7. Show me the diff summary, remaining manual actions, and a **readiness checklist**: red confirmed
   (yes / not executed), green confirmed, finding re-check closed, variants covered, no new scanner hits in
   changed files, `redact.py --check` clean on the diff, manual actions (rotation, env vars) listed.
   Verdict: READY for review / NOT READY (with the failing item).

### Rules by item type

- **SEC:** all of Step 4's secret, variant and dependency rules apply. The test exercises the attacker's
  path from the finding.
- **API:**
  - `API-IN`: add the missing validation in the request model (types, lengths, ranges, enums,
    `extra="forbid"`, size limits), before any side effect. Test: invalid input returns 400/422, and no
    database write, outbound call or LLM call happens.
  - `API-OUT`: declare or tighten the response model and stop returning ORM objects or raw dicts. Test:
    the removed fields are absent, and the status code is right.
  - `API-ERR`: route the error through the central handler and the one error schema; map upstream
    timeouts and failures to 502/504; never swallow an exception. Test: force the failure with a stub
    and check the status, the body and that no stack trace leaks.
  - If the change alters the API contract (status code, field, error shape), say so in the plan: clients
    may need updating.
- **CQ:**
  - `CQ-BUG`, `CQ-TYPE`, `CQ-ASYNC`, `CQ-RES`: a test that reproduces the failure (for `CQ-RES`, use a fake
    slow or failing dependency; never a real service). `CQ-TYPE` fixes change annotations only unless the
    plan says otherwise.
  - `CQ-SMELL`, `CQ-CPLX`, `CQ-DUP`: refactor only, with characterization tests; no behaviour change.
  - `CQ-TEST`: the fix is the missing test itself; show that it fails when the code it covers is broken.
  - `CQ-DEP`: change the manifest and regenerate the lockfile with the project's own tool.
  - `CQ-TOOL`: fix the tool, agent or MCP registration or description; no change to what a tool can do
    unless the plan says so.
- **QA:** follow the fix in the item; never run repository code, tests or type checkers unless approved
  in the plan.
- **OPT:** behaviour must not change; characterization tests pass before and after. Report a speed or cost
  gain only if it was measured, otherwise write "not measured". No optimization may weaken a guardrail.
- **AISAFE:** add the missing fallback, disclaimer, confidence threshold or human approval step. Test it
  with stubbed model output; never call a live model.
- **TM:** add the control the threat table says is missing (for example an auth dependency, an allow-list,
  a rate limit, an approval step), with a test that the threat path is now blocked; update the threat's
  status to Mitigated in `THREAT_MODEL.md`.
- **VET:** apply the required change to the vetted directory only (for example remove a network call, narrow
  `allowed-tools`, pin an MCP server); then re-run `/skill-vet <path>` to confirm the verdict.
- **Governance (AIGOV, CTRL, AIBOM-GAP, GAP):** change only the code side (for example a human-approval gate, a
  decision log entry, a pinned model version, a CODEOWNERS line). List owner, policy and process actions as
  manual actions for a named role. Never write text that claims compliance or certification.

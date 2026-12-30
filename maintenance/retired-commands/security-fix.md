---
description: Fix one verified finding with a minimal, tested change (asks for approval before editing)
argument-hint: "<FINDING-ID, e.g. SEC-CRED-002>"
---

# /security-fix

- **Purpose:** Fix one verified finding with a minimal, tested change (asks for approval before editing)
- **Arguments:** `<FINDING-ID, e.g. SEC-CRED-002>`
- **Agents:** None: the main session does the work
- **Writes:** Code change + regression test, `FIX_LOG.md`
- **Changes code:** Yes, only after you approve the plan
- **Asks first:** Yes: shows a plan and waits for your approval
- **Diff mode:** No: the input is one finding ID, not a file scope.

## Inputs and rules

Finding: `$ARGUMENTS`.

## Diff mode

Not available: the input is one finding ID, not a file scope.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). The chat reply is a summary; the report file is complete.

## Steps

1. Locate the finding in `security-reports/` (report or findings files). If not found, stop and ask.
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
7. Show me the diff summary, remaining manual actions, and a **readiness checklist**: red confirmed
   (yes / not executed), green confirmed, finding re-check closed, variants covered, no new scanner hits in
   changed files, `redact.py --check` clean on the diff, manual actions (rotation, env vars) listed.
   Verdict: READY for review / NOT READY (with the failing item).

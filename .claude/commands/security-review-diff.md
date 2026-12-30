---
description: Security review of only the changes on this branch versus a base branch (for PRs)
argument-hint: "[base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /security-review-diff

- **Purpose:** Security review of only the changes on this branch versus a base branch (for PRs)
- **Arguments:** `[base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `finding-verifier`
- **Writes:** `diff/<label>/PR_REVIEW.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Arguments: `$ARGUMENTS`. `<base>` below means the resolved `<ref>`.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: this command is always in diff mode. A bare ref (`/security-review-diff origin/dev`) is still accepted for existing CI; with no ref, use `origin/main`, falling back to `main`. The review goes to `security-reports/diff/<label>/PR_REVIEW.md`.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. List changed files: `git diff --name-only <base>...HEAD`.
2. Get the patch **through the redactor**: `git diff <base>...HEAD | python3 security/scripts/redact.py`.
3. For each changed Python/config/CI/Docker/prompt file, review the change **in context** (read the
   surrounding file) using the `python-ai-backend-security` skill. Focus on: new routes without
   auth, new queries, new subprocess/eval/deserialization, new outbound requests, new prompts or
   tools, new MCP servers, new logging of request data, new env vars/secrets, dependency changes,
   CI workflow changes, any committed secret.
4. Run **finding-verifier** on candidates.
5. Write `security-reports/diff/<label>/PR_REVIEW.md`: verdict (Approve / Approve with comments / Request changes),
   findings in CLAUDE.md §6 format, and inline-comment-ready snippets (file:line → comment).
6. Self-check with `python3 security/scripts/redact.py --check security-reports/diff/<label>/PR_REVIEW.md`.

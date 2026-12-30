---
description: "<What the command does, in one sentence a new engineer understands. Read-only or not.>"
argument-hint: "<arguments> [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /<command-name>

- **Purpose:** <same as description>
- **Arguments:** `<same as argument-hint>`
- **Agents:** `<agent>`, `<agent>`, ... (or "None: the main session does the work")
- **Writes:** `<main report path under security-reports/>`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>` (or "No: <reason>")

## Inputs and rules

Scope: `$ARGUMENTS` (empty = whole repo). Use the `<skill>` skill. Follow CLAUDE.md §3.

Do not modify source code in this command.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` ... (copy the shared paragraph from any command), then
"In diff mode: <what this command does differently>." Or: "Not available: <reason>."

## Report standard

**Report completeness:** (copy the shared paragraph from any command, unchanged)

## Steps

1. ...

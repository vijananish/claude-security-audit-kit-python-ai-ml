---
description: Security review of MCP servers/clients, agent tools and multi-agent flows
argument-hint: "[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

Scope: `$ARGUMENTS` (empty = whole repo).

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: include every changed `.mcp.json`, MCP server/client file and tool definition, and check whether the change widens a tool's permissions or credentials.

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). The chat reply is a summary; the report file is complete.

1. `mkdir -p security-reports/findings`. Ensure recon exists (invoke **recon-mapper** if not).
2. Invoke **mcp-tool-auditor**. Save to `security-reports/findings/mcp.md`.
3. Invoke **secrets-credential-auditor** limited to INV-05 and INV-06; append.
4. Invoke **finding-verifier**; apply verdicts.
5. Write `security-reports/MCP_SECURITY_REPORT.md` with an inventory table
   (server/tool | direction client/server | transport | version pinned | credentials held (names) |
   identity used to act | high-impact actions | approval required?) followed by verified findings.
6. Self-check with `python3 security/scripts/redact.py --check` and summarise in chat.

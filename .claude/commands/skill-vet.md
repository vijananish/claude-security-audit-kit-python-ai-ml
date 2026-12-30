---
description: Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject
argument-hint: "<path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>"
---

# /skill-vet

- **Purpose:** Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject
- **Arguments:** `<path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>`
- **Agents:** `skill-vetter`
- **Writes:** `skill-vetting/<date>-<target>.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** No: the input is the path of the skill, plugin or config to vet.

## Inputs and rules

Target: `$ARGUMENTS`. If empty, review the repository's own AI-tooling files that are NOT part of this kit
(`.mcp.json`, `.claude/**` except the kit's agents/commands/hooks/skills/settings entries, `AGENTS.md`,
`.cursorrules`, `.claude-plugin/`). Follow CLAUDE.md §3.

## Diff mode

Not available: the input is the path of the skill, plugin or config to vet.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Confirm the target is a local path inside the working directory. Do not download anything; if the
   human wants a remote skill vetted, ask them to clone it at a pinned commit into a separate folder first.
   Never install, run or source anything from the target.
2. `mkdir -p security-reports/skill-vetting`. `python3 security/scripts/scan_unicode.py` scans only
   git-tracked files, so it covers the repository's own AI-tooling files but not an untracked download;
   for an untracked target, hidden Unicode is caught by the injection sentinel as each file is read.
3. Invoke **skill-vetter** with the target path.
4. Write `security-reports/skill-vetting/<YYYY-MM-DD>-<target-slug>.md` with its verdict, red flags,
   permissions summary, required changes and install guidance.
5. Self-check with `python3 security/scripts/redact.py --check` on the report.
6. In chat: verdict, top red flags (one line each with file:line), and the required changes. If the verdict
   is Reject, say plainly not to install it.

---
name: variant-analysis
description: Sibling-bug hunting method for one confirmed security finding - characterise source, sink, missing control and coding habit, build exact / semantic / structural detection patterns, sweep the repository, validate each candidate with the triage questions, merge duplicates, and propose a systemic fix (shared wrapper, base repository, Semgrep/lint rule). Preloaded by the variant-analyst subagent; use directly for "where else does this happen?".
---

# Variant analysis

Reference: `../python-ai-backend-security/references/variant-analysis.md` (five steps in detail).
Never execute code or send payloads to confirm a variant (CLAUDE.md §3 rule 11).

## Workflow
1. **Characterise** - one sentence each: source, sink, missing control, habit.
2. **Patterns** - at least one exact, one semantic, one structural pattern per finding (regex for Grep,
   or a Semgrep rule if Semgrep output exists in `security-reports/raw/`).
3. **Sweep** - Grep with `type: py` (or a glob), `files_with_matches` first; include tests/scripts but
   rate them per step 4; record hit counts per pattern.
4. **Validate** - attacker control, reachability, existing controls, blast radius; mark safe look-alikes.
5. **Document** - new findings keep the original's AREA code and add `Variant of: <ID>`; merge instances
   already covered; recommend one systemic fix.

## Output contract
Per original finding: root cause; patterns table (`pattern | kind | hits | confirmed | safe | needs verification`);
new findings in CLAUDE.md §6 format with `Variant of:`; merged locations; safe variants with `file:line`;
systemic fix.

## Self-check before returning
Zero hits is reported as "no variants found by these patterns", never as "no variants exist".

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

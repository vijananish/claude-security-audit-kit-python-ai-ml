# Skill authoring quality and honesty checks

Used by `skill-vetter` (to judge whether a third-party skill is well-made and honest, alongside the
security red flags in `skill-supply-chain.md`) and as guidance when this kit authors or reviews its own
skills. Quality and honesty problems are not by themselves security findings, but a skill that claims
abilities its code cannot deliver, or that hides a network call, is a trust problem - report it.

Principles distilled from community best practice (e.g. the Firecrawl "best Claude Code skills" write-up,
2026, vendor marketing - treated as general advice, not endorsement) and Anthropic's Agent Skills guidance.

## 1. Description is a routing rule (triggering)
- The `description` must say *when to use the skill* in concrete terms, not what it vaguely "helps with".
  Good: "Use when the user asks to extract form fields, fill, redact, or parse tables from a PDF." Bad:
  "Helps with documents." Vague triggers (`productivity`, `assistant`, `helps with code`) activate
  unreliably or on unrelated tasks.
- One skill, one job. A skill whose description lists several unrelated jobs should be split.

## 2. Progressive disclosure (context cost)
- Lean `SKILL.md`, fat `references/`. Only `name` + `description` load at startup (~100 tokens/skill);
  the body loads on a match; reference files load only when a step opens them.
- Warning sign: a large (multi-thousand-token) `SKILL.md` that loads on adjacent tasks, or one that inlines
  material that belongs in a reference file.

## 3. Deterministic work belongs in scripts
- Parsing, hashing, schema validation, sorting, scanning bytes - put these in a bundled script with a
  self-test, not in model prose. The kit's own `model_artifact_scan.py`, `mcp_config_audit.py`,
  `code_metrics.py` (each with `--self-test`) and `redact.py` (covered by `security/scripts/selftest.sh`) are examples.

## 4. Examples over rules
- A few worked examples (input -> expected handling) communicate more reliably than a long list of
  bulleted constraints. A skill with zero examples and only abstract rules is a quality smell.

## 5. Honesty checks (these ARE reportable when vetting)
- **Metadata the code cannot deliver** - frontmatter or prose that claims a capability, guarantee or
  metric ("scans every file", "100% safe", "reduces tokens 65%") that no bundled script could actually
  produce. Claims must be backed by code or dropped. Report unsupported self-reported metadata.
- **Undocumented network calls** - any `requests`/`httpx`/`urllib`/`socket`/`curl`/`wget`/`npx`/`uvx`
  call in a script that the description or docs do not disclose. A review or "read-only" skill that
  silently calls out is a red flag (cross-reference `skill-supply-chain.md` §4).
- **Capability vs preference** - distinguish a skill that adds a real capability (bundled tool) from one
  that only encodes a team's preferences (a CLAUDE.md of rules). Both are legitimate; mislabelling a
  preference list as a capability is a quality issue.
- **Install side effects** - an installer (`curl | bash`, `install.sh`, post-install hook) or a step that
  edits `CLAUDE.md`, shell rc files or settings is a change to the environment, not a skill load: flag it
  and review what it does (cross-reference `skill-supply-chain.md` §4 and §7).

## 6. Scoring (for a skill-vetting report's quality note)
Rate each: triggering (clear/vague), context cost (lean/heavy), determinism (scripts/prose-only),
examples (present/absent), honesty (claims backed/unsupported), install side effects (none/edits env).
A skill can be **secure but low-quality** (safe to run, unlikely to trigger well) or **well-made but
unsafe** (security red flag) - keep the two judgments separate in the report.

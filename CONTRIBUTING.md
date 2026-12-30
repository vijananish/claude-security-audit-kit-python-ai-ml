# Contributing

Thanks for helping improve the Python AI/ML backends edition of the Claude Security Audit Kit. Contributions are
welcome: new checks, fixes to agents and skills, better answer keys, clearer docs.

## Ground rules

1. **Never weaken a guardrail.** Changes to `.claude/settings.json` deny rules, `.claude/hooks/` or
   `security/scripts/` must make protection stronger, and must come with a new case in
   `security/scripts/selftest.sh` that proves it.
2. **No real secrets, anywhere.** Fixture secrets must be obviously fake. Never paste a real token into an
   issue, a pull request or a test.
3. **Stay stack-specific.** This repository covers Python AI backends (FastAPI, Flask, Django) with LLM, RAG, agents and MCP. Checks for other stacks belong in their
   own kit.
4. **Cite sources.** Every external URL used in docs or skills must be registered in
   [`docs/REFERENCES.md`](docs/REFERENCES.md) with the date it was checked; `check_references.py` fails otherwise.
5. **Evidence over opinion.** New checks should say how to confirm reachability (source → sink) and list
   known false positives.

## Local checks (the same ones CI runs)

```bash
bash -n install.sh && for f in security/scripts/*.sh; do bash -n "$f"; done
bash security/scripts/selftest.sh                 # guardrail self-test, must pass 100%
python3 maintenance/check_references.py           # every URL registered
python3 maintenance/gen_commands_reference.py     # regenerate COMMANDS.md after changing agents/skills/commands
```

If `docs/AGENTS_AND_SKILLS.md` contains a generated catalogue block, regenerate it with
`python3 maintenance/gen_agents_catalogue.py`. CI runs everything above plus an install smoke test
(see [`.github/workflows/kit-ci.yml`](.github/workflows/kit-ci.yml)).

## Adding an agent or a skill

1. Read the "adding an agent / skill" checklist in [`docs/AGENTS_AND_SKILLS.md`](docs/AGENTS_AND_SKILLS.md).
2. Agents live in `.claude/agents/<category>/<name>.md` with `name`, `description`, `tools`, `model` and the
   `skills` they preload (always including `report-completeness`). Skills live in `.claude/skills/<name>/SKILL.md`
   with optional `references/` and `scripts/`.
3. Add a plain-words entry to `maintenance/agents_plain.yaml`, register the agent in the commands that should run
   it, and regenerate `COMMANDS.md`.
4. Add at least one planted issue to [`examples/vulnerable-ai-app/`](examples/vulnerable-ai-app/) and its row to `EXPECTED_FINDINGS.md`, then measure with
   `/kit-eval` that recall did not drop.

## Pull requests

- One topic per pull request; describe what changed and how you verified it.
- Paste the output of `selftest.sh` and `check_references.py`.
- Updates to version facts (new releases, CVEs, end-of-life dates) must say where the fact was checked and when.

By contributing you agree that your contribution is licensed under the [MIT License](LICENSE).
Install and run from a fresh clone with `./claude-security-audit-kit-python-ai-ml/install.sh /path/to/a/test-repo` before opening the pull request.

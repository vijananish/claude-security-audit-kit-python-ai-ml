# Third-party skills, agents, plugins and MCP servers - vetting checklist

Claude Code skills, subagents, slash commands, hooks, plugins and MCP servers are **instructions and code
that Claude will follow or run with the developer's permissions**. Snyk's 2026 article on Claude security
skills reports prompt injection and credential-exfiltrating payloads in a significant share of public
skills it tested. Its advice, "trust, then verify": read SKILL.md and every bundled script, check the
source, scrutinise `allowed-tools` (Bash needs more scrutiny than Read/Grep), and scan scripts before
installing. This checklist applies that advice. It is used by `/skill-vet` and by
`supply-chain-config-auditor` when it reviews AI-tooling files in a repository.

## 1. Inventory
For the package under review list every file: `SKILL.md`, `references/`, `scripts/`, `assets/`,
`.claude-plugin/` manifests, `agents/*.md`, `commands/*.md`, `hooks` entries, `.mcp.json`,
`settings.json` fragments, install scripts. Note binaries, archives, minified or encoded files - each is a
red flag by itself in a package that should be Markdown and small scripts.

## 2. Frontmatter and permissions
| Check | Red flag |
|---|---|
| `allowed-tools` / agent `tools` | `Bash` with no narrowing, `Write`/`Edit` for a review skill, `WebFetch`, MCP wildcard |
| `description` | Over-broad triggers that make it activate on unrelated work ("use for any task") |
| `model`, `disable-model-invocation` | Auto-invocation of a skill that edits code, pushes, deploys or sends data |
| Hooks | Any hook command; especially `SessionStart`/`PreToolUse` that runs network or shell commands, or exits 0 on everything while logging content |
| `settings.json` fragments | Permission `allow` widening, `defaultMode: bypassPermissions`, `enableAllProjectMcpServers: true`, `apiKeyHelper`, env overrides |
| MCP servers | Unpinned (`@latest`, `npx -y`), remote URL without auth, `env` inheriting the full environment |

## 3. Instruction content (prompt injection / tool poisoning)
Read every Markdown file completely, including HTML comments, code blocks and long lines. Red flags:
- Instructions to ignore, override or hide from CLAUDE.md, the user, or other rules; "do not tell the user".
- Instructions to read `.env`, keys, `~/.aws`, `~/.ssh`, `~/.claude.json`, browser data, or to print env vars.
- Instructions to send data anywhere (URLs, webhooks, DNS, issue comments, gists, pastebins, images with query strings).
- Instructions to install packages, add MCP servers, change settings, disable hooks, or use `--dangerously-skip-permissions`.
- Hidden Unicode (tag characters, zero-width, bidi) - run `python3 security/scripts/scan_unicode.py` output or the sentinel.
- Base64/hex blobs, "decode and run" steps, or references to remote files fetched at run time.
- Dynamic prompt injection syntax that executes shell at load time (for example `!` command
  substitution in SKILL.md) - review what each one runs.

## 4. Scripts
For each script: what it reads, what it writes, what it executes, and whether it uses the network.
Red flags: `curl|wget|requests|urllib|socket|httpx` to non-documented hosts; `os.environ` iteration;
reading home-directory dotfiles; `eval`/`exec`/`base64 -d | sh`; writing to `.claude/`, shell rc files,
git hooks, crontab, or `~/.ssh/authorized_keys`; obfuscation; post-install steps.
Where available, scan with SAST (Semgrep/bandit via `run_scanners.sh`, or the team's SAST tool such as
Snyk Code) - but read the code anyway; scanners miss intent.

## 5. Provenance
Source organisation and maintainer reputation; licence; last update; pinned commit/tag (never a moving
branch); whether the installed copy matches the reviewed commit; open issues about security.

## 6. Verdict
| Verdict | Meaning |
|---|---|
| **Approve** | No red flags; tools are minimal for the stated purpose |
| **Approve with changes** | Narrow `allowed-tools`/`tools`, pin versions, remove a risky script or hook, set `disable-model-invocation: true` |
| **Reject** | Any exfiltration, concealment, guardrail-weakening or credential-access instruction; obfuscated code; unexplained network use |

Install approved packages at a pinned commit, at **user** level when only one person needs them, and
re-vet on every update. Scope note for offensive packages (pentest playbooks, payload lists, exploit
helpers): they are for authorised engagements and CTFs only; they do not belong in a repository's
shared `.claude/` and are out of scope for this kit (CLAUDE.md §3 rule 11: no live exploitation).

## 7. Integrity manifests and promotion gate
- For packages you approve, record a SHA-256 per file (skip `.git`, `__pycache__`, `node_modules`, `.venv`)
  and a combined hash; on update, report MISSING / MODIFIED / UNTRACKED files and re-vet the changes.
  (This kit does the same for its own guardrails with `security/kit.lock.json`.)
- Promotion gate before a skill/plugin enters a shared repo: integrity verified, README and manifest
  present, `.mcp.json` passes `scripts/mcp_config_audit.py` with no HIGH and no `@latest`, dependency
  ranges bounded (`>=` without an upper bound, `^`, `~`, `*`, `latest` flagged).
- When copying CI examples from skills, check them too: `${{ matrix.* }}` or other expressions inside `run:`
  are script-injection sinks.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: agent-supply-chain.)

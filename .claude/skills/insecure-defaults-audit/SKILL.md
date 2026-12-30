---
name: insecure-defaults-audit
description: Fail-open defaults and sharp-edge API method - what a Python AI backend does when configuration is missing or left at its default (secret fallbacks, debug on, auth or TLS verification off, optional webhook secrets, unlimited tokens/uploads, permissive CORS, MCP env inheritance, auto-approved tools, unknown config keys ignored) and footgun APIs (pickle, yaml.load, shell=True, jinja autoescape off, missing timeouts, == on secrets, assert for security, destructive operations without guards). Separates exploitable defaults from fail-secure ones. Preloaded by the insecure-defaults-auditor subagent.
---

# Insecure defaults and sharp edges

Reference: `../python-ai-backend-security/references/insecure-defaults-sharp-edges.md` (triage §2,
default patterns §3, sharp edges §4, destructive ops and rendering §4b).

## Workflow
1. **Settings inventory** - every config source (settings module, `BaseSettings`, `os.getenv(.., default)`,
   framework settings, Dockerfile `ENV`, compose, Helm, CI env). Per setting: default in code, value
   production gets (if visible), effect when unset.
2. **Fail-open sweep** - walk §3; for every candidate answer the four triage questions of §2
   (prod value? fail-closed elsewhere? attacker gain? dev-only?).
3. **Error-path sweep** - `except` blocks in auth, permission, signature, quota, tenancy and tool-approval
   code: does an exception grant access or skip a check?
4. **Sharp-edge sweep** - §4; report only uses reachable with attacker-influenced input, or security
   checks that silently disappear (`assert`, optional verification).
5. **Destructive operations and rendering** - §4b.
6. **AI-specific defaults** - `max_tokens`, loop caps, tool auto-approval, MCP `env=`, unpinned servers,
   output rendering defaults, prompt/payload logging level.

## Ownership (avoid duplicates)
Hardcoded secret values -> `secrets-credential-audit` (reference its ID, report only the fail-open
behaviour). Crypto primitives -> `crypto-code-audit`. Container/K8s defaults -> `container-iac-audit`.

## Common false positives
Debug default `True` overridden by every deployment file you can see (rate Low, cite the override);
startup validation that refuses to boot without the variable; dev-only scripts.

## Output contract
1. Files reviewed / areas not reviewed.
2. Settings table: `setting | default in code | prod value (if known) | effect when unset | fail-open?` (names only, values masked).
3. Findings in CLAUDE.md §6 format, areas `CONF`, `APP`, `CRED`.
4. Clean checks (fail-secure patterns confirmed, with `file:line`).

## Self-check before returning
Every fail-open finding states what production actually gets, or says `Needs verification`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

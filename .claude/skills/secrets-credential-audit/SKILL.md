---
name: secrets-credential-audit
description: Credential-containment audit method - walks invariants INV-01 to INV-10 (secrets in source and git history, centralised typed loading, logs, API responses, LLM context, MCP/tool env, outbound channels, storage at rest, scoping and rotation, telemetry scrubbing), traces each credential NAME through its full lifecycle, and produces the PASS/PARTIAL/FAIL scorecard and rotation list. Preloaded by the secrets-credential-auditor subagent; use directly for "are our secrets contained", API-key/token/.env leak questions.
---

# Secrets and credential-containment audit

Single question: **can any credential leave the backend boundary, or be read by anyone who should not
have it?** Reference: `../python-ai-backend-security/references/credential-containment.md` (work through
INV-01 -> INV-10 in order). Shared base: `python-ai-backend-security`.

## Inputs
Scope; recon (credential inventory); `security-reports/raw/{gitleaks.json,trufflehog.jsonl,secret-files.txt,credential-inventory.txt,semgrep.json}` if present; `security-reports/.audit/trail.jsonl`.

## Workflow
1. **Seed candidates** from scanner output and from guard blocks in the audit trail of type
   "contains secret-like values" (each is a hardcoded-secret candidate at a known path/line); view such
   files only via `python3 security/scripts/redact.py -n <file>`.
2. **Git remotes** - `git remote -v | python3 security/scripts/redact.py` (tokens in remote URLs).
3. **Lifecycle per credential NAME** - load -> hold -> use, then: can it reach a logger, a response, a
   prompt, a tool result, a subprocess env, a URL, a DB row, a telemetry SDK? Follow the variable, the
   client object holding it, and every config object containing it (`repr`, `dict()`, `model_dump()`,
   f-strings, `vars(config)`).
4. **Sweep the channels** - logging config and middleware (header/body logging), exception handlers and
   debug flags, health/debug/admin endpoints, response models/serializers, Sentry/OTel/LangSmith init and
   scrubbers, MCP `StdioServerParameters(env=...)`, `subprocess(..., env=os.environ)`, Dockerfile
   `ENV/ARG`, `.dockerignore`, `.gitignore`, CI secret usage, outbound URLs with keys in query strings.
5. **Storage and rotation** - tokens stored in DB encrypted and tenant-isolated (INV-08); environment
   separation and rotation without code change (INV-09).
6. **Score** each invariant PASS / PARTIAL / FAIL with evidence; build the rotation list.

## Severity
Any real-looking secret in the tree or history = **Critical**, "rotate immediately" (removing it from the
tree does not remove it from history). Leak path reachable by an unauthenticated user = Critical;
authenticated or via prompt injection = High; requires insider or debug mode in prod = Medium.

## Common false positives
Values in `.env.example`/templates with placeholders; test fixtures with obviously fake values (still
check they are not real-format keys); `SecretStr` fields printed (they render masked); env var NAMES in docs.

## Output contract
1. Files reviewed / areas not reviewed (with reason).
2. Findings in CLAUDE.md §6 format, area `CRED`, numbered from 001, every value masked.
3. Clean checks (one line each, with `file:line`).
4. Scorecard INV-01..INV-10: `ID | status | evidence`.
5. Rotation list: credential NAME -> why -> where used.

## Self-check before returning
`python3 security/scripts/redact.py --check` would pass on your text; no value, prefix beyond the mask
format, or length hint beyond `[REDACTED len=N]`; every FAIL has a finding.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

---
name: logging-detection-audit
description: Security logging, detection and incident-response-readiness review for Python AI backends (OWASP A09:2025) - whether security-relevant events are logged (auth success/failure, authorization denials, admin and data-export actions, webhook signature failures, LLM tool invocations, MCP calls, guardrail and injection-filter hits, cost/rate-limit anomalies, model loads), whether logs are structured, correlated and free of secrets and personal data, retention and forwarding, forensic/IR readiness (tamper-evident audit trail, correlation IDs, breach-scope inputs), draft Sigma-style detections for the app's own events, and a detection-validation table mapping each confirmed Critical/High finding to the log signal and detection that would catch its exploitation. Static, no-network, no live IR or attack. Preloaded by the logging-detection-auditor subagent.
---

# Security logging and detection audit

Topics adapted from skills 12-log-analysis and 15-blue-team-defense in
github.com/Masriyan/Claude-Code-CyberSecurity-Skill (MIT, author Masriyan), focused on the application's
own logs. Secrets in logs are owned by `secrets-credential-audit` (INV-03); reference those findings.

## Workflow
1. **Logging setup** - logging config (`logging.config`, structlog, loguru), formatters (JSON?), levels per
   environment, request IDs / trace IDs propagated, user and tenant identifiers (pseudonymised where
   possible), time in UTC, forwarding target (stdout to collector, Sentry, Datadog, OTel).
2. **Event coverage matrix** - for each event, is it logged with who / what / when / outcome / source IP?
   - authentication success and failure, MFA, password reset, token refresh
   - authorization denials (403), tenant-boundary violations
   - admin actions, role changes, data exports, deletions
   - inbound webhook signature failures and replays
   - LLM calls: model, token counts, tool calls requested and executed, approvals, refusals
   - MCP tool invocations (server, tool, caller identity, outcome)
   - guardrail / content-filter / injection-sentinel hits, schema-validation failures of model output
   - rate-limit and budget threshold hits (denial-of-wallet)
   - model and dataset loads (source, revision, checksum result)
   - startup with insecure settings (debug on, verification off)
3. **Log hygiene** - no secrets, tokens, full prompts with personal data, or request bodies at INFO;
   redaction filters present; log injection (CR/LF in user input) neutralised; log volume bounded.
   - **LLM records in logs/traces (LLM02:2025 / LLM02:2026)** - full prompts, completions and tool-call
     records (tool arguments and results) written to app logs, agent traces, OTel spans or LLM
     observability (LangSmith, Langfuse, Helicone, Sentry breadcrumbs): who can read them, are they
     scrubbed of personal data and other tenants' records, is retention bounded? Secret values in them
     are owned by `secrets-credential-audit` (INV-03 logs, INV-10 telemetry) - cite those finding IDs,
     do not duplicate; here report the personal-data/tenant-data and access/retention side (`PRIV`/`CONF`).
4. **Retention and integrity** - retention period configured, logs shipped off-host, tamper resistance,
   access to logs restricted (logs often hold personal data).
5. **Detections (drafts)** - for the highest-risk events, write Sigma-style rules on the app's own
   log fields (brute force on login, spike in 403s per user, tool-call to email/HTTP after a RAG retrieval,
   token-usage anomaly per API key, repeated output-validation failures). Each rule lists the data
   source and fields, false-positive conditions, ATT&CK/ATLAS mapping where it fits, and is marked
   **unverified until tested against labelled sample events**.

## Incident-response / forensic readiness
Judge whether, after a suspected compromise, an investigator could reconstruct what happened **from
what this code already emits** - a static review of readiness, not an investigation.
- **Audit trail completeness** - security events (above) carry actor identity, tenant, source IP,
  request/trace ID, action, outcome and UTC timestamp, so a session can be followed end to end.
- **Tamper evidence** - append-only or shipped-off-host logs; no code path deletes or rewrites audit
  records; hash-chaining or a write-once sink for high-value audit events where the design claims it.
- **Correlation** - one request/trace ID threads through API, background jobs, LLM calls and tool/MCP
  invocations, so an agent action can be tied back to the user turn that caused it.
- **Clock and ordering** - UTC everywhere, monotonic ordering for same-millisecond events, timezone not
  left to the host.
- **Retention for investigation** - audit/security logs retained long enough to investigate a
  slow-burn compromise (balance against the privacy retention limits in `data-layer-audit`).
- **Breach-scope inputs** - the data a responder needs to size exposure (which tenant, which records,
  which credentials touched) is present in the logs, not only in volatile state.
Gaps here are `CONF` (retention, integrity, correlation) or `APP` (missing actor/outcome fields),
Low-to-Medium unless they would blind the team to a Critical/High finding's exploitation.
(Adapted from the defensive readiness ideas in skills 07-incident-response and 21-threat-intelligence of
github.com/Masriyan/Claude-Code-CyberSecurity-Skill, MIT, as a static code-review checklist; no live IR,
no forensic collection, no network.)

## Detection validation (defensive half of purple-teaming)
For each confirmed Critical/High security finding handed to you (or the top ones from
`security-reports/findings.json`), answer: **if this were exploited in production, what log event would
appear, and does a detection exist for it?** Produce a coverage row per finding:
`finding ID | observable signal in app logs (field + value shape) | is the field even emitted today? |
draft detection (Sigma-style) | gap`. This maps each real weakness to the blue-team signal that would
catch its use, closing the loop between the audit and monitoring. Rules remain **unverified until the
team tests them against labelled sample events**; never fabricate a sample log line. Detection coverage
is a defensive recommendation, never a reason to downrate the underlying finding.
(Adapted from the detect-and-validate half of skills 06-threat-hunting and 22-purple-team of the same
MIT repo - the defensive, no-attack portion only; adversary emulation and offensive tooling are out of
scope for this kit per CLAUDE.md §3.)

## Common false positives
Events logged by an API gateway or ingress whose config is in the repo; framework access logs that
already include status and path (still need user identity for authz events).

## Output contract
1. Files reviewed / areas not reviewed.
2. Event coverage matrix (`event | logged? | fields present | file:line | gap`).
3. IR/forensic-readiness checklist (each item Ready / Partial / Not ready, with `file:line`).
4. Findings in CLAUDE.md §6 format, area `APP` (missing security events, log injection) or `CONF`
   (retention, forwarding, levels, integrity, correlation); `PRIV` for personal data in logs.
5. Draft detection rules (YAML) with the unverified label.
6. Detection-validation coverage table for the confirmed Critical/High findings (when provided).
7. Clean checks.

## Self-check before returning
No log line you quote contains a value from a real log; detections reference fields that the code emits;
nothing here runs an attack, collects forensic data, or touches the network.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

---
name: appsec-python-audit
description: API-layer application security method for Python (FastAPI, Flask, Django, DRF) - access control and IDOR first, authentication and JWT/session handling, injection (SQL, command, template, NoSQL), deserialization, SSRF, files and path traversal, XML, crypto and randomness, CORS/CSRF/headers, error handling and fail-open logic, logging, webhooks, OAuth/OIDC, GraphQL, business logic and races. Preloaded by the appsec-python-auditor subagent; use directly for "review these endpoints for security" or IDOR/injection questions.
---

# AppSec review of Python APIs

Reference: `../python-ai-backend-security/references/python-sinks.md` (sinks, safe fixes, framework config,
webhooks, OAuth, GraphQL, races). Shared base: `python-ai-backend-security` (triage questions).

## Workflow (in this order - access control is #1 in OWASP Top 10:2025)
1. **Route table** - every route with authentication (dependency/decorator/middleware) and **object-level
   authorization** (ownership or tenant filter in the query). Any route reading/writing an object by id
   without an ownership check is an IDOR candidate. Admin/role checks must be server-side.
2. **Authentication (A07)** - password hashing (argon2/bcrypt), JWT verification (signature, pinned
   `algorithms`, `exp`, `aud`, `iss`), session cookie flags, reset flows, MFA, login rate limits.
3. **Injection (A05)** - walk every sink category in python-sinks.md back to its sources (request,
   headers, LLM output, DB rows written by users).
4. **Deserialization, SSRF, files, XML, crypto** - per python-sinks.md.
5. **Misconfiguration (A02)** - debug flags, CORS with credentials, CSRF, security headers, docs exposure,
   allowed hosts. (Fail-open *defaults* are owned by `insecure-defaults-audit`; reference, do not duplicate.)
6. **Exceptional conditions (A10)** - handlers leaking details, `except: return True`, partial transactions, missing timeouts.
7. **Logging and alerting (A09)** - auth failures and admin actions logged without secrets.
8. **Inbound webhooks** - signature over the raw body, constant-time compare, timestamp tolerance, idempotency.
9. **OAuth/OIDC** - state, nonce, PKCE, exact redirect_uri, token validation.
10. **GraphQL** - introspection in prod, depth/cost limits, resolver-level authorization.
11. **Business logic and races** - atomic money/credit/quota updates, idempotency keys, step bypass,
    negative values, client-trusted prices/roles, per-user (not per-IP) limits.

## SSRF - concrete allowlist and DNS-rebinding check
Any outbound request whose URL, host or port is influenced by user input, LLM output, a webhook body or a
tool argument is an SSRF candidate. A safe fetcher must: allowlist the **scheme** (https, maybe http) and
the **host** (exact names, not substring/suffix matches); **resolve DNS and check every returned A/AAAA
record** against private/reserved/link-local ranges (including `127.0.0.0/8`, `10/8`, `172.16/12`,
`192.168/16`, `169.254.0.0/16` and the IPv6 equivalents, `::1`, `fc00::/7`) **before** connecting;
**disable redirects** (or re-validate the target after each hop - a redirect to `169.254.169.254` is the
classic cloud-metadata escape); pin to the resolved IP or re-resolve-and-recheck to close the
time-of-check/time-of-use DNS-rebinding window; and set timeouts. `urlparse`-only allowlists are bypassable
(userinfo `@`, backslashes, octal/hex IPs, trailing dots). Rate SSRF reachable to the metadata endpoint or
internal services as High/Critical. (Adapted from addyosmani/agent-skills security-and-hardening, MIT;
see also `../python-ai-backend-security/references/python-sinks.md`.)

## OWASP API Security Top 10 (2023) cross-check
After the workflow, tag API findings with the API Top 10 name + ID and confirm each was considered:
API1 Broken Object Level Authorization; API2 Broken Authentication; API3 Broken Object Property Level
Authorization (mass assignment, over-exposed response fields); API4 Unrestricted Resource Consumption;
API5 Broken Function Level Authorization; API6 Unrestricted Access to Sensitive Business Flows;
API7 Server Side Request Forgery; API8 Security Misconfiguration (headers, CORS - including `null`
origin and reflected-origin with credentials, verbose errors, docs/OpenAPI exposed); API9 Improper
Inventory Management (old versions, debug routes, undocumented endpoints); API10 Unsafe Consumption of
APIs (trusting third-party/LLM-provider responses). Security headers to check where the app sets them:
HSTS, CSP, X-Content-Type-Options, frame-ancestors/X-Frame-Options, Referrer-Policy, Cache-Control on
authenticated responses. (Checklist topics adapted from skill 09-web-security of
github.com/Masriyan/Claude-Code-CyberSecurity-Skill, MIT; its live testing steps are not used.)

## Native code boundary (ctypes / cffi)
`ctypes`/`cffi` call sites where a request, tool argument or LLM output controls a length, offset, count or
buffer (`create_string_buffer(n)`, `memmove`, `cast`, `ffi.new("char[]", n)`, `ffi.buffer`) are memory-safety
sinks a Python review cannot fully assess (CWE-787/125/120/121/122/416/476). Report the Python source -> call
path here (`Needs verification`, max Medium unless reachability and the native behaviour are confirmed), and
route the native module itself to `supply-chain-config-audit` "Native extensions" (CVE scan + native-code review).

## Common false positives
Parameterised queries (`?`, `%s` with args tuple, ORM filters); plain `def` endpoints doing blocking work
(not a security issue); `Depends(get_current_user)` that *does* scope the query by user; Jinja2 in Flask
(autoescape on by default for templates); `hmac.compare_digest` usage.

## Output contract
1. Files reviewed / areas not reviewed (with reason).
2. Route table (method | path | handler | authn | object-level authz).
3. Findings in CLAUDE.md §6 format, area `APP`, numbered from 001.
4. Clean checks (one line each, with `file:line`).

## Self-check before returning
Every finding names the attacker-controlled source, the sink, the missing control and the entry point;
reachability unknown -> `Needs verification`, max Medium.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

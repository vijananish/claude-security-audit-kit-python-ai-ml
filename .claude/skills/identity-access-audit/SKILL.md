---
name: identity-access-audit
description: "Identity and access-control audit for Python AI backends (FastAPI, Flask, Django/DRF, MCP/RPC/tool handlers). Builds an authorization matrix and identity inventory, then audits BOLA/BFLA, inconsistent sibling routes, client-supplied role/tenant, mass assignment; authn (MFA, reset tokens, lockout, session fixation); JWT/token validation; OAuth 2.1/OIDC/SSO/SAML; non-human identities (API keys, M2M, per-agent identity, RFC 8693 delegation, no token passthrough); multi-tenant identity and impersonation. Read-only, static, never tests logins or forges tokens. Preloaded by identity-access-auditor; use for who-can-call-what, JWT/SSO/API-key or agent-identity questions."
---

# Identity and access-control audit

Deep reference: `references/identity-access.md` (per-framework Python patterns, grep seeds, safe fixes).
Shared base: `python-ai-backend-security` (triage questions), `../python-ai-backend-security/references/python-sinks.md`
(sections "Auth / session / JWT" and "OAuth 2.0 / OIDC"), `../python-ai-backend-security/references/credential-containment.md`
(INV-03/07/08/09 when a token leaks or is stored). Standards: OWASP Top 10:2025 A01 (Broken Access Control)
and A07 (Identification and Authentication Failures), OWASP API Security Top 10 (2023) API1/API2/API3/API5,
OWASP ASVS 5.0 (authentication, session, token, authorization, OAuth/OIDC chapters), NIST SP 800-63B,
RFC 9700 (OAuth 2.0 Security BCP), OAuth 2.1 draft, RFC 8693 (token exchange), RFC 8725 (JWT BCP),
OWASP Top 10 for Agentic Applications (2026) for agent identity and privilege.

## Ownership (cross-reference, never duplicate)
| Topic | Owner | This skill does |
|---|---|---|
| Authorization matrix, BOLA/BFLA depth, role/scope/tenant model, authn flows, token/OAuth mechanics, non-human and agent identity | **identity-access-audit** | Owns and reports |
| Injection, SSRF, deserialization, files, general access-control spot checks in the route table | `appsec-python-audit` | If appsec already reported the same `file:line` IDOR, add matrix context and cite its ID; do not file a second finding |
| Password hash algorithm/cost, JWT signing-key strength, randomness primitive, TLS | `crypto-code-audit` | Note the flow-level issue (e.g. reset token never expires); cite crypto for the primitive |
| Secret storage/leakage, hardcoded keys, env/secrets manager, INV-01..10 | `secrets-credential-audit` | Report token-handling design (rotation, scope, per-client keys); cite secrets for a leaked value |
| Agent behaviour: excessive agency, tool misuse, goal hijack, memory poisoning | `agentic-ai-security-audit` (agentic-ai-security-auditor) | Own the agent's identity, credential, delegation and token mechanics; cite back for behaviour |
| MCP tool design / poisoning / per-tool creds (INV-06) | `mcp-tool-audit` | Own the authN/authZ on MCP/tool handlers in the matrix; cite MCP for tool design |
| Cloud IAM policies, K8s service accounts, workload identity config | `container-iac-audit` | Record the identity the app assumes and its blast radius; cite IaC for the policy text |
| Fail-open auth defaults (`AUTH_ENABLED=false` default) | `insecure-defaults-audit` | Cite; report only reachable bypass logic in code |
| Auth event logging/alerting | `logging-detection-audit` | Cite; report tokens/credentials written to logs only as INV-03 cross-ref |
| Business-flow abuse, races, quota/credit logic | `business-logic-abuse-audit` (business-logic-abuse-auditor) | Own only the identity/authorization step of the flow; cite for workflow abuse |

## Workflow
1. **Identity model** - Grep for the auth stack (seeds in the reference): framework auth, JWT libs,
   OAuth/OIDC clients, IdP SDKs, policy engines, API-key tables, service tokens, `X-User`/`X-Tenant`
   style headers, MCP auth, agent credential loaders. Write down: who the principals are (end users,
   admins, support staff, tenants, services, AI agents, MCP clients, webhooks, cron jobs), how each is
   authenticated, which claims carry role/scope/tenant, and where the authorization decision is made
   (decorator, dependency, middleware, policy engine, query filter, nothing).
2. **Authorization matrix** - rows: every endpoint, RPC (gRPC/GraphQL resolver/WebSocket message),
   background-job trigger, MCP tool and LLM tool handler. Reuse the api-surface-analyzer inventory if
   supplied; otherwise enumerate per `../api-surface-analysis/SKILL.md` step 1 (resolve router prefixes,
   router-level and app-level dependencies/middleware, DRF `DEFAULT_PERMISSION_CLASSES`). Columns: authn
   check; function-level check (role/scope/permission); object-level check (ownership or tenant filter
   in the query itself); tenant source (token server-side / header / body / path / none). Each cell is
   the enforcing `file:line` or **MISSING** (or `n/a` with reason, e.g. public health probe). Then flag:
   - routes with no auth at route, router **and** middleware level (verify all three before saying MISSING);
   - **inconsistent siblings**: same resource where GET is checked but PUT/PATCH/DELETE/export/bulk is not,
     v1 vs v2 diverging, REST vs GraphQL vs WebSocket vs tool handler exposing the same action with different checks;
   - **BFLA**: admin/internal actions guarded only by authentication, by a hidden UI/menu, by an
     `/admin` path prefix assumption, or by a frontend `isAdmin` flag;
   - **BOLA**: object fetched/updated by id and the ownership/tenant check is absent, done after the
     side effect, or done on a different object than the one mutated (parent checked, child id taken from body);
   - **client-supplied authority**: role, scope, tenant, user_id or `is_admin` read from body, query,
     header, cookie or unsigned JWT claims instead of the server-side session/verified token;
   - **mass assignment (API3)**: request models/serializers that accept `role`, `is_admin`, `is_staff`,
     `is_superuser`, `permissions`, `tenant_id`, `org_id`, `owner_id`, `email_verified`, `scopes`.
3. **Authentication flows** - login (enumeration via message/status/timing, lockout or per-account and
   per-IP rate limit, credential stuffing defences), password storage (cite crypto for the algorithm),
   MFA (enforced server-side on every login path incl. SSO/API-key/remember-me; OTP rate-limited,
   single-use, bound to the session; recovery codes hashed), password reset and email verification
   tokens (`secrets` entropy >= 128 bits, stored hashed, short expiry, single-use, invalidated on
   password change, not in Referer/logs, no host-header-injected reset links), sessions (ID rotated on
   login and on privilege change/MFA step-up, fixation, cookie `Secure`/`HttpOnly`/`SameSite`, idle and
   absolute timeout, server-side invalidation on logout and password change, remember-me token separate,
   hashed and revocable), and change-email/change-password requiring re-authentication.
4. **Token validation** - for every `jwt.decode`/`jws.verify`/`JsonWebToken` call: signature verified,
   `algorithms` pinned to the expected family (no `none`, no HS/RS confusion, no alg taken from the
   header), key chosen server-side (`kid` looked up in a fixed JWKS from a configured issuer; `jku`/`x5u`
   never fetched from the token), `exp`/`nbf`/`iat` enforced with small leeway, `aud` = this API and `iss`
   = expected issuer, token type checked (access vs ID vs refresh). Also: one HMAC secret shared across
   services or environments (any holder can mint tokens for all), tokens in query strings, redirects or
   logs (INV-03/07), refresh-token rotation with reuse detection and family revocation, refresh tokens
   kept server-side (not in `localStorage`), revocation/denylist for logout, opaque-token introspection
   cached no longer than token lifetime and keyed by token hash, never cached on failure as success.
5. **OAuth 2.1 / OIDC / SSO / SAML** - as client: `state` bound to session, `nonce` checked in ID token,
   PKCE (S256) for all clients, exact `redirect_uri` match, no open redirect in post-login `next`/`return_to`,
   ID token validated (sig, iss, aud = client_id, exp, nonce) and **not** used as an API bearer token;
   account linking/JIT provisioning only on `email_verified` from a trusted IdP and never by email alone
   across IdPs (pre-account-takeover), tenant mapped from a verified IdP claim, not from the email domain
   typed by the user. As resource server: access-token `aud`/`scope` checked per route. As provider:
   exact redirect registration, no implicit flow, short codes, single-use. SAML: signature over the
   asserted element (XSW), `NotOnOrAfter`, `Audience`, `InResponseTo`, `defusedxml`.
6. **Non-human and agent identity** - inventory every API key, service account, M2M client, webhook
   secret, cloud role and AI agent/MCP client identity: is each caller distinct (per client/agent, not
   one shared key), scoped (least privilege, per tool), hashed at rest (API keys stored as a hash with a
   public prefix id), rotatable without code change and expiring (INV-09)? For agents acting for users:
   RFC 8693 token exchange (or equivalent) producing a token with `sub` = user and `act` = agent/service,
   audience-bound to the downstream API and narrower than the user's grant; the user's original token is
   **never forwarded** downstream or to MCP servers (passthrough, INV-06); access tokens short-lived;
   refresh tokens server-side; service-to-service authenticated with workload identity (mTLS/SPIFFE SVID,
   cloud workload identity) rather than static keys where possible; intermediaries never combine or
   splice tokens from different principals into one call (**delegation chain splicing**), and the
   downstream authorizes on the full `act` chain. Record cloud IAM roles assumed by the app and their scope.
7. **Multi-tenant identity** - tenant derived server-side from the verified token/session only; every
   query filtered by it (cite data-layer for RAG/vector filters); cross-tenant admin and support roles
   explicit, minimal and audited; impersonation/"login as" requires a privileged role, re-auth or
   approval, is time-boxed, visibly marked, cannot escalate beyond the impersonator, and logs both
   identities; per-tenant IdP config cannot be edited by tenant users to take over other tenants.
8. **Rate and verify** - CLAUDE.md §7: unauthenticated BOLA/BFLA or auth bypass on sensitive data =
   Critical; low-privilege escalation or cross-tenant read = High (Critical at scale); flow weaknesses
   requiring extra conditions = Medium. Unconfirmed reachability -> `Needs verification`, max Medium.

## OWASP Non-Human Identities Top 10 (2025) coverage
Run after step 6 against the identity inventory. Status rule: **Covered** = every NHI in the inventory was
checked with `file:line` evidence; **Partial** = some NHIs or sub-checks depend on config outside the repo
or on another agent's result not yet in hand; **Human input needed** = the fact is not visible in code
(IdP/cloud console, HR or ops process). Cite owning agents' finding IDs; do not file duplicates.

| Item | Owning agent(s) | What this skill checks | Status rule |
|---|---|---|---|
| NHI1 Improper Offboarding | identity-access-auditor | Only records each NHI's owner/purpose if declared in repo (comments, IaC tags, CODEOWNERS); flags NHIs referenced nowhere in code | Human input needed: deprovisioning of keys/accounts for retired services or departed staff is not visible in code |
| NHI2 Secret Leakage | secrets-credential-auditor | Cites INV-01/03/04/07 findings for NHI credentials; adds token-handling design context only | Covered when the secrets result is cited for every NHI; Partial otherwise |
| NHI3 Vulnerable Third-Party NHI | identity-access-auditor, supply-chain-config-auditor | Third-party integrations (SaaS apps, CI apps, OAuth clients, MCP servers) holding tokens to this system: scopes granted, per-integration credential, revocable | Partial from repo evidence; Human input needed for grants made in vendor consoles |
| NHI4 Insecure Authentication | identity-access-auditor | Service/M2M/agent auth uses workload identity, mTLS or audience-bound short-lived tokens rather than static shared keys; API keys hashed at rest; no deprecated flows | Covered when every NHI's auth method is recorded with `file:line` |
| NHI5 Overprivileged NHI | identity-access-auditor, container-iac-auditor | Scope per NHI vs actions used in code; per-tool/per-agent scoping (INV-06); cloud roles assumed by the app (policy text cited from IaC) | Covered when scope is visible for every NHI; Partial when scope is set in a console or IaC not in repo |
| NHI6 Insecure Cloud Deployment Configurations | container-iac-auditor (incl. CI OIDC trust) | Records which CI/deploy identity the app relies on; cites static cloud keys in CI vs OIDC federation and trust-policy subject conditions | Partial unless container-iac-auditor result is cited |
| NHI7 Long-Lived Secrets | identity-access-auditor, secrets-credential-auditor | Expiry and rotation of API keys, service tokens, signing keys, refresh tokens (INV-09); rotation possible without code change | Covered when lifetime is visible in code/config; Partial when set in an IdP/console |
| NHI8 Environment Isolation | identity-access-auditor, secrets-credential-auditor | Same key, HMAC secret, service account or client ID reused across dev/staging/prod; per-env config separation | Covered when per-env config is in repo; Human input needed when values live only in a secrets manager |
| NHI9 NHI Reuse | identity-access-auditor | One credential/service account shared across services, agents, tenants or tools (shared static key, shared HMAC secret) | Covered when every NHI is marked per-client or shared in the inventory |
| NHI10 Human Use of NHI | identity-access-auditor | Notes signs only (service credentials in developer scripts, notebooks, README how-tos) | Human input needed: whether people log in or act with service identities is an operational fact |

## Finding conventions
Area `APP` for authentication, authorization, session, OAuth/OIDC/SAML and agent identity/delegation
logic; area `CRED` for credential/token **storage, scoping and rotation** (API keys stored plaintext,
shared static service keys, non-rotatable signing keys, refresh tokens in the browser). Number from 001
within each area. Category tags: A01:2025 + API1/API3/API5 for authorization; A07:2025 + API2 for
authentication; ASI0x for agent identity/privilege. Typical CWEs: 284/285/639 (BOLA), 862/863 (missing/
incorrect authz), 915 (mass assignment), 287/306 (authn), 307 (brute force), 204/203 (enumeration),
384 (session fixation), 613 (session expiry), 640 (reset), 347 (JWT signature), 345, 601 (open redirect),
352 (OAuth CSRF), 522/256 (credential storage), 798 (hardcoded, cite secrets), 441/923 (confused deputy).

## Common false positives
Router- or app-level dependency (`APIRouter(dependencies=[...])`, `app = FastAPI(dependencies=...)`),
middleware or DRF `DEFAULT_PERMISSION_CLASSES` that covers a route with no per-route decorator;
ownership enforced inside the query (`.filter(owner=request.user)`, `where(Doc.tenant_id == user.tenant_id)`)
rather than a separate check; intentionally public routes (health, login, JWKS, OpenAPI in dev only,
webhooks authenticated by signature - verify the signature path); `jwt.decode` without `algorithms` in a
**test** file; PyJWT >= 2 requiring `algorithms` (it raises if omitted, but still check the list content);
Django `get_object_or_404(Model, pk=pk, owner=request.user)`; admin site behind a separate network
boundary documented in IaC (record as `Needs verification`, not clean).

## Output contract
1. Files reviewed / areas not reviewed (with reason).
2. **Authorization matrix** table: `kind (HTTP/RPC/GraphQL/WS/MCP tool/LLM tool/job) | method | path or name | handler file:line | authn | role/scope check | object-level check | tenant source | verdict (OK / GAP / MISSING / n/a)`. Every non-OK cell cites the finding ID.
3. **Identity inventory**: (a) human auth methods (password, SSO/IdP, MFA factors, magic link, remember-me) with `file:line`; (b) token types (session cookie, JWT access/ID/refresh, opaque, API key, reset/verification) with issuer, lifetime, storage, validation `file:line`; (c) service and agent identities (service accounts, M2M clients, API keys, agents, MCP clients, cloud roles) by NAME with scope, per-client or shared, hashed at rest, rotation and expiry. Never values. (d) OWASP NHI Top 10 (2025) coverage table: `ID | item | owning agent(s) | status (Covered / Partial / Human input needed) | evidence | finding IDs`.
4. Findings in CLAUDE.md §6 format, areas `APP` / `CRED`, ordered by severity.
5. Clean checks (one line each, with `file:line`).
6. Cross-references: appsec, crypto, secrets, agentic-ai-security, mcp, data-layer, container-iac, insecure-defaults, logging (finding ID or location and why it belongs there).
7. Limitations: runtime-only facts (gateway/IdP config, network-level admin gating, token lifetimes set in the IdP console), files blocked by the guardrails, dynamic routes not resolvable statically.

## Self-check before returning
Every matrix row came from routing code (or the supplied inventory) and every **MISSING** was checked at
route, router and middleware level; every finding names the principal, the action or object, the missing
control and the entry point; no token, key, hash or secret value appears anywhere (names and masked
prefixes only); nothing was executed, no login attempted, no token decoded, forged or sent; no finding
duplicates an appsec/crypto/secrets/agentic ID that already covers the same `file:line`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

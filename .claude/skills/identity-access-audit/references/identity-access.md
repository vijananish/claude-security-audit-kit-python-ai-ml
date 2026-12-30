# Identity and access control - Python patterns reference

Used by the `identity-access-audit` skill. Static review only: these are patterns to **find in code**,
never steps to run against a live system. Every example uses placeholder names; never paste a real key,
token or hash into a report (mask as first 4 chars + `****` + `[REDACTED len=N]`).

Contents: 1 Grep seeds · 2 Building the authorization matrix · 3 FastAPI · 4 Flask · 5 Django / DRF ·
6 JWT libraries · 7 OAuth/OIDC clients (Authlib, IdP SDKs) · 8 fastapi-users · 9 Policy engines ·
10 Authentication flows · 11 Sessions · 12 API keys and non-human identity · 13 Agent identity and
delegation · 14 Multi-tenant identity and impersonation · 15 SAML · 16 Severity examples

---

## 1. Grep seeds (use `type: "py"` unless noted)

| Purpose | Pattern |
|---|---|
| FastAPI auth deps | `Depends\(|Security\(|SecurityScopes|OAuth2PasswordBearer|OAuth2AuthorizationCodeBearer|HTTPBearer|APIKeyHeader|APIKeyCookie|APIKeyQuery|dependencies=\[` |
| Flask auth | `login_required|current_user|login_user|logout_user|jwt_required|get_jwt_identity|verify_jwt_in_request|roles_required|before_request` |
| Django / DRF | `permission_classes|DEFAULT_PERMISSION_CLASSES|DEFAULT_AUTHENTICATION_CLASSES|IsAuthenticated|AllowAny|has_object_permission|get_queryset|@login_required|@permission_required|LoginRequiredMixin|UserPassesTestMixin|user_passes_test|csrf_exempt` |
| Object perms | `get_objects_for_user|ObjectPermissionChecker|assign_perm|guardian|rules\.|has_perm` |
| JWT | `jwt\.decode|jwt\.encode|jws\.verify|jose\.jwt|JsonWebToken|jwcrypto|get_unverified_header|get_unverified_claims|verify_signature|algorithms=|PyJWKClient|jwks` |
| OAuth/OIDC | `authlib|OAuth\(|register\(|authorize_redirect|authorize_access_token|parse_id_token|code_verifier|code_challenge|redirect_uri|state=|nonce|requests_oauthlib|msal|python-keycloak|KeycloakOpenID|auth0|boto3\.client\(.cognito|cognito-idp|fastapi_azure_auth` |
| Client-supplied authority | `headers\.get\(.(x-user|x-tenant|x-role|x-org|x-forwarded-user)|request\.(json|args|form|query_params)\.get\(.(role|tenant|is_admin|user_id|org_id)` (case-insensitive) |
| Mass assignment | `\*\*(request|data|payload|body)|\.dict\(\)\)|model_dump\(\)\)|setattr\(.*(request|data)|fields\s*=\s*.__all__.|exclude\s*=` |
| Reset / verify tokens | `reset|verify_email|confirm|magic_link|otp|totp|pyotp|itsdangerous|URLSafeTimedSerializer|default_token_generator|random\.|uuid\.uuid1|uuid4\(\)\.hex` |
| Sessions | `SESSION_COOKIE_|session\.regenerate|cycle_key|session\.clear|flush\(|remember|REMEMBER_COOKIE|permanent_session_lifetime|SessionMiddleware` |
| API keys / service identity | `api_key|x-api-key|service_token|client_credentials|SERVICE_ACCOUNT|assume_role|AssumeRole|workload_identity|spiffe|svid|mtls|ssl_context.*cert_reqs` |
| Agent / delegation | `on_behalf_of|obo|token_exchange|urn:ietf:params:oauth:grant-type:token-exchange|subject_token|actor_token|act\b|Authorization.*forward|headers\[.Authorization.\]` |
| Policy engines | `casbin|Enforcer\(|oso|Oso\(|authorize\(|cerbos|CerbosClient|opa|/v1/data/|permit\.check|openfga|spicedb` |
| Impersonation | `impersonat|login_as|sudo|become_user|switch_user|hijack|act_as` |
| SAML | `python3-saml|OneLogin_Saml2|pysaml2|saml2\.|xmlsec|signxml` |

Also Glob config: `**/settings*.py`, `**/config*.py`, `**/*.yaml`, `**/*.toml`, `**/policy*.csv`,
`**/*.rego`, `**/model.conf`, `**/*.polar` (policy files are part of the matrix).

---

## 2. Building the authorization matrix

1. Rows = every handler that performs an action on behalf of a caller: HTTP routes, GraphQL
   resolvers/mutations, WebSocket message handlers, gRPC methods, MCP `@mcp.tool()`/`@server.call_tool()`
   handlers, LLM tool functions (`@tool`, `tools=[...]`, function-calling dispatch tables), Celery/RQ tasks
   triggered from user input, admin CLI commands exposed over HTTP. Reuse the api-surface-analyzer
   inventory when supplied.
2. For each row resolve the **effective** auth stack, outermost first:
   middleware (`app.add_middleware`, Django `MIDDLEWARE`, `before_request`) -> app-level dependencies ->
   router/blueprint-level dependencies or decorators -> route decorator/dependency -> in-handler check ->
   query-level filter. A check after the side effect does not count.
3. Columns and how to fill them:

| Column | What counts as enforced | Common MISSING |
|---|---|---|
| authn | dependency/decorator/middleware that rejects unauthenticated callers | `Depends(get_current_user_optional)` then no `None` check; middleware with an allowlist regex that also matches the route |
| role/scope | server-side check of role/permission/scope from verified identity | role read from body/header; frontend-only gating; `if user.role == "admin"` on GET only |
| object-level | ownership/tenant predicate in the same query that loads/mutates the object | `db.get(Model, id)` then return; check on parent but child id from body |
| tenant source | tenant from verified token/session, server-side lookup | `X-Tenant-Id` header, path param trusted as authority, email domain |

4. Then compare **siblings**: group rows by resource (path stem / model) and diff their columns. Any column
   that is enforced on one sibling and not another is a candidate finding (`GET /docs/{id}` checks owner,
   `DELETE /docs/{id}` does not; `/v2/users/{id}` checks tenant, `/v1/users/{id}` still routed and does not;
   REST endpoint checks role, the LLM tool that calls the same service function does not).
5. Cross-surface rule: an LLM or MCP tool that wraps a service function must authorize as the **end
   user** whose request triggered it, not as the backend's service identity. A tool row with authn =
   "service key" and no user context is a confused-deputy candidate (cite agentic/mcp for behaviour).

---

## 3. FastAPI / Starlette

```python
# Router-level dependency covers every route in the router (check before reporting MISSING)
router = APIRouter(prefix="/admin", dependencies=[Depends(require_role("admin"))])

# Scopes: Security() + SecurityScopes; verify the dependency actually compares scopes
async def get_current_user(security_scopes: SecurityScopes, token: str = Depends(oauth2_scheme)):
    claims = verify_access_token(token)                     # sig, alg, aud, iss, exp
    granted = set(claims.get("scope", "").split())
    if not set(security_scopes.scopes) <= granted:          # MISSING this comparison = scopes are decorative
        raise HTTPException(403)
    return claims

@router.get("/items/{item_id}")
async def read_item(item_id: int, user=Security(get_current_user, scopes=["items:read"]), db=Depends(get_db)):
    item = await db.scalar(select(Item).where(Item.id == item_id, Item.tenant_id == user.tenant_id))  # BOLA-safe
```

Red flags:
- `OAuth2PasswordBearer(auto_error=False)` / `HTTPBearer(auto_error=False)` with no `if token is None` branch.
- Dependency declared but result unused (`_=Depends(get_current_user)` is fine; a dependency that *returns*
  `None` on failure instead of raising is fail-open).
- `include_router(admin_router)` without `dependencies=` and admin routes lacking per-route checks.
- `app.mount("/sub", sub_app)` - mounted sub-apps do **not** inherit the parent app's dependencies.
- WebSocket routes: `Depends` on `WebSocket` endpoints does run, but browsers cannot send `Authorization`
  headers - check what token is used (query string -> INV-07 logs) and that `Origin` is validated.
- Request models (`class UserUpdate(BaseModel)`) containing `role`, `is_admin`, `tenant_id`; use separate
  admin-only models or `model_config = ConfigDict(extra="forbid")` with an explicit field set.
- `request.state.user` set by middleware from an **unverified** header (e.g. trusting `X-User` from a
  gateway without verifying the network path or a signed header).

## 4. Flask (Flask-Login, Flask-JWT-Extended, Flask-Security)

```python
@bp.route("/docs/<int:doc_id>", methods=["PUT"])
@login_required
def update_doc(doc_id):
    doc = Doc.query.filter_by(id=doc_id, owner_id=current_user.id).first_or_404()   # object-level
```

Red flags:
- Blueprint-level `@bp.before_request` auth that returns early for a path list (allowlist drift).
- `login_user(user, remember=True)` with `REMEMBER_COOKIE_DURATION` very long and no server-side revocation;
  `REMEMBER_COOKIE_SECURE/HTTPONLY` unset.
- No session regeneration on login: Flask's signed cookie session carries data client-side; on login call
  `session.clear()` before setting identity; for server-side sessions (Flask-Session) regenerate the ID.
- Flask-JWT-Extended: `JWT_DECODE_ALGORITHMS` / `JWT_ALGORITHM` mismatch, `JWT_ACCESS_TOKEN_EXPIRES=False`,
  `JWT_TOKEN_LOCATION` including `query_string`, `JWT_COOKIE_CSRF_PROTECT=False` with cookie tokens, no
  `@jwt.token_in_blocklist_loader` (logout cannot revoke), `get_jwt()["role"]` taken from an
  `additional_claims` value the client influenced at login.
- `@jwt_required(optional=True)` handlers that then trust `get_jwt_identity()` as non-None.
- Role checks implemented in Jinja templates only (`{% if current_user.is_admin %}`) - the route is still callable.

## 5. Django / DRF / django-guardian

```python
class DocViewSet(viewsets.ModelViewSet):
    serializer_class = DocSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    def get_queryset(self):                       # scopes list AND detail/update/destroy
        return Doc.objects.filter(tenant=self.request.user.tenant)
```

Red flags:
- `DEFAULT_PERMISSION_CLASSES` = `AllowAny` (DRF default when unset!) and views without `permission_classes`.
- `queryset = Doc.objects.all()` with `has_object_permission` only - DRF does **not** call
  `has_object_permission` for `list` or for custom `@action(detail=False)`, and only when the view calls
  `get_object()`; a custom `update` using `Doc.objects.get(pk=pk)` skips it.
- `@action(detail=True, methods=["post"])` on a viewset with per-action `get_permissions()` that forgets the new action.
- Serializer `fields = "__all__"` or `read_only_fields` missing `is_staff`, `is_superuser`, `groups`,
  `user_permissions`, `owner`, `tenant` (mass assignment).
- Function views missing `@login_required`; class views missing `LoginRequiredMixin` (mixin order matters:
  it must be leftmost).
- `UserPassesTestMixin.test_func` returning `True` for `is_authenticated` only.
- `django.contrib.auth.views.PasswordResetView` customized with a token generator not based on
  `PasswordResetTokenGenerator` or with `PASSWORD_RESET_TIMEOUT` very large; host header used to build the
  link without `ALLOWED_HOSTS` restriction (reset-link poisoning).
- `django-guardian`: `get_objects_for_user(user, perm, klass, accept_global_perms=True)` granting all
  objects to any user with the model-level perm; `with_superuser=True` defaults.
- Django admin exposed at `/admin/` on the public app with no MFA (`django-otp`) and no IP restriction
  (record as finding only with evidence it is publicly routed).
- `SESSION_COOKIE_AGE` huge with `SESSION_EXPIRE_AT_BROWSER_CLOSE=False`; `login()` rotates the session key
  automatically (`cycle_key`) - custom login code that sets `request.session["user_id"]` manually does not.

## 6. JWT libraries (PyJWT, python-jose, Authlib jose, jwcrypto)

```python
# PyJWT - safe shape
claims = jwt.decode(token, key=signing_key_for(kid_from_fixed_jwks), algorithms=["RS256"],
                    audience=API_AUDIENCE, issuer=EXPECTED_ISSUER,
                    options={"require": ["exp", "iat", "aud", "iss", "sub"]}, leeway=30)
```

| Check | Unsafe pattern |
|---|---|
| signature | `options={"verify_signature": False}`; python-jose `jwt.get_unverified_claims()` used for authz; `jwt.decode(token, options={"verify_aud": False})` in prod paths |
| alg pinning | `algorithms=jwt.get_unverified_header(token)["alg"]`; `algorithms=["HS256","RS256"]` with the RSA public key usable as HMAC secret (alg confusion; python-jose < 3.4 and old PyJWT were vulnerable); `"none"` in the list |
| key selection | `kid` used as a file path or SQL key without allowlisting; `jku`/`x5u` header URL fetched (attacker-hosted JWKS); `PyJWKClient(url_from_token)`; JWKS URL from config that a tenant admin can edit |
| claims | no `audience=` (token for another API accepted); no `issuer=`; `exp` not required; very large `leeway`; `nbf` ignored |
| token type | ID token accepted as bearer; refresh token accepted on API routes (check a `typ`/`token_use`/custom claim) |
| secret | one HMAC secret for every service and environment; short/default secrets (cite crypto for strength, secrets for location) |
| lifetime | access tokens of days/weeks; no revocation path for logout/password change |
| transport | token in query string (`?token=`, `?access_token=`) -> server/proxy logs, Referer (INV-03/07); token logged by request middleware |

Opaque tokens and introspection (RFC 7662): cache keyed by `sha256(token)`, TTL <= min(token exp, short
bound), negative results not cached as active, `active` **and** `aud`/`scope`/`client_id` checked.

Refresh tokens: rotate on every use, store server-side (hashed) or in `HttpOnly; Secure; SameSite` cookie,
detect reuse of a rotated token and revoke the whole family, bind to client/device, absolute lifetime.

## 7. OAuth 2.1 / OIDC clients (Authlib, requests-oauthlib, MSAL, IdP SDKs)

```python
# Authlib (Starlette/FastAPI) - safe shape
oauth.register("idp", server_metadata_url=ISSUER + "/.well-known/openid-configuration",
               client_kwargs={"scope": "openid email profile", "code_challenge_method": "S256"})
redirect = await oauth.idp.authorize_redirect(request, EXACT_CALLBACK_URL)      # state+nonce stored in session
token = await oauth.idp.authorize_access_token(request)                         # validates state, ID token, nonce
```

Red flags:
- Callback builds `redirect_uri` from `request.url_for` behind a proxy without trusted host config, or from
  a query param; post-login `next`/`return_to`/`redirect` not validated against a relative-path or exact
  allowlist (open redirect -> code/token theft, CWE-601).
- `state` generated but never compared, or stored in a non-session location; no `nonce`; no PKCE.
- `requests_oauthlib.OAuth2Session(... ).fetch_token(authorization_response=request.url)` with
  `OAUTHLIB_INSECURE_TRANSPORT=1` outside dev.
- Using `userinfo["email"]` to find-or-create/link a local account without `email_verified is True` and
  without matching on `(iss, sub)` - pre-account-takeover and cross-IdP takeover. Primary key for
  federated identities must be `(issuer, sub)`.
- Tenant/role from a claim the end user can edit at the IdP (e.g. profile attribute, Entra `upn` domain
  instead of `tid`, Cognito custom attribute writable by the app client).
- Resource server validating tokens with the IdP's ID-token audience (`aud == client_id`) instead of the API audience.
- IdP specifics to check by name:
  - **Keycloak** (`python-keycloak`): `KeycloakOpenID.decode_token(..., validate=False)`; realm roles vs
    client roles confused; admin client with `realm-admin` used for ordinary requests.
  - **Auth0**: `aud` must be the API identifier; `https://<ns>/roles` custom claims set by Actions - verify
    namespace; Management API token scoped minimally.
  - **AWS Cognito**: verify `token_use` (`access` vs `id`), `client_id` (access) or `aud` (id), `iss` per user
    pool; custom attributes writable by app client must not drive authz; group claims `cognito:groups`.
  - **Microsoft Entra ID** (`msal`, `fastapi-azure-auth`): multi-tenant apps must validate `iss`/`tid`
    against an allowlist (the `common` endpoint accepts any tenant); `roles` (app roles) vs `scp`
    (delegated) distinguished; `azp`/`appid` checked for app-only tokens.

## 8. fastapi-users

- `fastapi_users.current_user(active=True, verified=True)` vs `current_user()` - unverified users may reach
  sensitive routes; `superuser=True` needed on admin routes.
- `UserUpdate` schema including `is_superuser`/`is_verified`; `users` router `/users/{id}` PATCH is
  superuser-only by default - check overrides.
- `JWTStrategy(secret=..., lifetime_seconds=...)` - lifetime; `DatabaseStrategy`/`RedisStrategy` allow
  revocation, JWT strategy does not.
- `on_after_forgot_password` / `on_after_request_verify` hooks must not log or return the token (INV-03/04).

## 9. Policy engines (Casbin, Oso, Cerbos, OPA, OpenFGA/SpiceDB)

- The engine decides only what it is asked: confirm every matrix row actually calls
  `enforcer.enforce(sub, obj, act)` / `oso.authorize(actor, action, resource)` / `cerbos.is_allowed(...)` /
  OPA query; a central engine with uncalled routes is still MISSING.
- Inputs must be server-derived: `sub` from verified identity, `obj` loaded from DB (not the client's claim
  about the object's owner/tenant), `act` fixed per route.
- Casbin: `keyMatch`/regex matchers broader than intended (`/api/*` matching `/api/admin/*`); `p, *, *, *`
  wildcard policies; policy files writable by the app user; `enforcer.load_policy()` from a tenant-editable source.
- Oso/Polar: `allow(_, _, _)` catch-alls; `oso.authorized_query` filters applied to list endpoints?
- OPA: fail-open on OPA error/timeout (`except: allow = True`); default `allow := true`; decision cached across users.
- Cerbos: `principal.roles` passed from request body.

## 10. Authentication flows

| Flow | Must have | Flag |
|---|---|---|
| Login | generic error and equal timing for unknown user vs bad password; per-account + per-IP throttling; credential-stuffing controls | distinct messages/status codes; early return before hash (timing); lockout that lets attackers lock any account without notice (DoS) |
| Password storage | argon2id/bcrypt/scrypt via passlib/argon2-cffi/Django hashers (cite crypto) | plaintext/fast hash - cite crypto, flow impact here |
| MFA | enforced server-side on every primary login path (password, SSO where required, API-key-to-session exchange, remember-me restore); TOTP window small and codes single-use; OTP attempts limited; recovery codes hashed, single-use | MFA flag checked only in frontend; "MFA pending" session already usable; OTP via `random`; step-up missing on sensitive changes |
| Reset / verify / magic link | `secrets.token_urlsafe(32)` or signed + timed (`itsdangerous.URLSafeTimedSerializer` with `max_age`, Django token generator); stored hashed; single-use; expiry <= 1h (reset) ; invalidates other sessions on success | `uuid1`/`random`/timestamp tokens; never expire; reusable; token compared with `==` on plaintext column; reset link built from `Host` header; token in GET logged |
| Change email/password | re-authentication; notification to old email; sessions/tokens revoked | change without current password; email change instantly used for reset |
| Registration | email verification before privileged use; no role/tenant field accepted | `role` in sign-up body |

## 11. Sessions

Rotate session ID on login, logout, privilege change and MFA step-up (Django `login()`/`cycle_key()`,
Starlette `request.session.clear()` then set, Flask `session.clear()`); cookies `Secure`, `HttpOnly`,
`SameSite=Lax|Strict`, `__Host-` prefix where possible; idle and absolute timeouts; server-side logout
(delete session record or add JWT `jti` to denylist); "log out all devices" and revocation on password
change; remember-me as a separate, hashed, revocable token - not a longer-lived copy of the session.

## 12. API keys, service accounts and M2M credentials

Safe shape: key = `<public_prefix>_<random 32 bytes>`; store `prefix` + `sha256(key)` (or HMAC with a
server pepper); look up by prefix, compare hash with `hmac.compare_digest`; key row carries owner, tenant,
scopes, created/expires/last-used, revoked flag; one key per client/integration/agent; rotation by issuing
a second key then revoking the first (no code change, INV-09).

Flag:
- Plaintext key column; key compared with `==` (timing); key returned again by a list/GET endpoint (INV-04).
- One shared static key for all clients, services or agents (no attribution, no per-client revocation);
  surveys in 2026 report most teams still use shared keys for agents - treat it as a finding, not a norm.
- API key grants full user/admin rights with no scope; keys never expire; no last-used tracking.
- Key accepted in query string (`?api_key=`) -> logs (INV-03/07).
- M2M via `client_credentials` with a client secret shared across environments; prefer `private_key_jwt`
  or mTLS client auth; workload identity (Kubernetes service account token projection, cloud workload
  identity, SPIFFE/SVID via mTLS) over long-lived static secrets for service-to-service.
- Cloud IAM: role/instance profile assumed by the app with `*` actions or resources, used by every code
  path including LLM tools; `sts.assume_role` with a role ARN from user/LLM input. Record the identity and
  cite container-iac for the policy document.
- Internal service endpoints that trust "inside the VPC" with no caller authentication (cite threat model).

## 13. AI agent identity and delegation (on-behalf-of)

Target model:
- Each AI agent, MCP client and backend service has **its own identity** (OAuth client or workload identity),
  never a borrowed user token or a shared API key.
- User-consented access: OAuth 2.1 authorization code + PKCE; consent records which agent got which scopes.
- On-behalf-of: **RFC 8693 token exchange** at the authorization server
  (`grant_type=urn:ietf:params:oauth:grant-type:token-exchange`, `subject_token` = user token,
  `actor_token` = agent credential). Resulting token: `sub` = user, `act` = `{ "sub": agent/service }`
  (nested `act` for multi-hop), `aud` = the single downstream API, scope **narrower** than the original
  grant, short lifetime. Downstream APIs authorize on both `sub` and the `act` chain (and log both).
- **Never forward the user's original token** downstream, to tools, to MCP servers or to third-party
  APIs (token passthrough - also INV-06). The MCP authorization spec forbids passthrough: an MCP server
  must only accept tokens whose audience is itself.
- Access tokens short-lived; refresh tokens kept server-side, never in the LLM context (INV-05), never in tool args.
- **Delegation chain splicing**: an intermediary (orchestrator, gateway, multi-agent router) that combines
  a subject token from one principal with an actor token from another, or reuses an exchanged token for a
  different user's request, lets an attacker obtain authority neither principal holds. Check that exchange
  inputs come from the same request context, that the authorization server validates `may_act`/policy for
  the actor-subject pair, and that cached exchanged tokens are keyed by (user, agent, audience, scope).

Flag in code:
- `headers={"Authorization": request.headers["Authorization"]}` in outbound calls from tools/agents (passthrough).
- Agent/tool calls made with a backend super-credential while the end user's identity is dropped (confused deputy, ASI privilege abuse).
- One API key in env shared by all agents/tools; tokens or keys placed in prompts, tool descriptions or memory (cite secrets INV-05).
- Exchanged/delegated tokens cached in a process-global dict keyed only by audience (cross-user reuse).
- Downstream accepting any token from the IdP regardless of `aud` (any agent token usable everywhere).

## 14. Multi-tenant identity and impersonation

- Tenant id comes from the verified token/session (`claims["tid"]`, `user.tenant_id` loaded server-side),
  never from `X-Tenant-Id`, path, subdomain or body **as authority** (a path/subdomain tenant may select,
  but must be checked against the user's memberships).
- Users in multiple tenants: active tenant switch re-validates membership and rotates session/claims.
- Cross-tenant admin/support roles: separate role, separate login (ideally separate IdP app), MFA, audited.
- Impersonation ("login as"/"act as"): only for a privileged role; requires reason/approval and re-auth;
  time-boxed; impersonator id preserved (`act` claim or session field) and logged on every action;
  cannot impersonate higher-privileged users or other tenants' admins; visible banner; dangerous actions
  (password/MFA/email change, payout) blocked while impersonating.
- Per-tenant SSO config (IdP metadata URL, allowed domains) editable only by that tenant's admin and
  validated so it cannot claim another tenant's domain or users.

## 15. SAML (python3-saml / pysaml2 / signxml)

`wantAssertionsSigned` / `wantMessagesSigned` true; `strict=True` (python3-saml); signature verified over
the element actually consumed (XML signature wrapping); reject unsigned assertions; `Audience`,
`Recipient`, `NotOnOrAfter`, `InResponseTo` checked; replay cache for assertion IDs; parsing via
`defusedxml`; IdP certificate pinned, not taken from the response. python3-saml `strict=False` or
`debug=True` in prod is a finding.

## 16. Severity examples (CLAUDE.md §7)

| Example | Severity |
|---|---|
| Unauthenticated route returns or modifies other users' data; JWT signature not verified; `alg` from header; admin route with no server-side check | Critical |
| Authenticated user changes `role`/`is_admin`/`tenant_id` via mass assignment; BOLA on a low-privilege route; cross-tenant read; agent forwards user token to third-party tool; ID token accepted as API token across clients; account linking by unverified email | High (Critical if at scale or unauthenticated) |
| No refresh-token rotation; reset token valid 7 days; session not rotated on login (needs fixation vector); enumeration via messages; shared static key across internal services; API keys plaintext at rest (DB access needed) | Medium |
| Missing `nbf` check with short tokens; remember-me cookie lacks `SameSite`; no last-used tracking on keys | Low |
| Confirmed good patterns | Info / Clean checks |

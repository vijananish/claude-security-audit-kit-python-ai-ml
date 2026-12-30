# Python & Framework Dangerous Sinks — Quick Reference

Format: **sink** → why → safe alternative. CWE in brackets. Confirm reachability before reporting.

## Code / command execution
- `eval`, `exec`, `compile`, `__import__`/`importlib.import_module(user)` [CWE-95] → `ast.literal_eval`, explicit dispatch dict.
- `os.system`, `os.popen`, `subprocess.*(..., shell=True)`, `commands` [CWE-78] → `subprocess.run([...], shell=False)` with arg list + allowlist; `shlex.quote` only as last resort.
- `asyncio.create_subprocess_shell` [CWE-78] → `create_subprocess_exec`.

## Deserialization [CWE-502]
- `pickle.load(s)`, `cPickle`, `dill`, `joblib.load` on untrusted data, `shelve`, `marshal`,
  `jsonpickle.decode`, `torch.load` (without `weights_only=True`), `numpy.load(allow_pickle=True)`
  → JSON + schema validation; safetensors for models.
- `yaml.load` without `SafeLoader`, `yaml.unsafe_load`, `yaml.full_load` → `yaml.safe_load`.

## SQL / NoSQL injection [CWE-89 / CWE-943]
- `cursor.execute(f"...{x}")`, `% x`, `.format(x)`, string concat → `cursor.execute(sql, (x,))`.
- SQLAlchemy `text(f"...")`, `.filter(f"...")`, `literal_column(user)`, `order_by(user)` → bound params, column allowlist.
- Django `.raw()`, `.extra()`, `RawSQL`, `cursor.execute` with formatting → ORM / params.
- Mongo: `find({"$where": user})`, passing raw request JSON as filter (operator injection `{"$ne": null}`) → validate types with Pydantic.
- LLM-generated SQL executed directly → read-only role, statement allowlist, row-level security, query timeout.

## Templates / XSS [CWE-79 / CWE-1336]
- Flask `render_template_string(user)`, Jinja `Template(user)` → SSTI/RCE; never template user input.
- `Environment(autoescape=False)`, `Markup(user)`, `|safe`, Django `mark_safe`, `{% autoescape off %}`.
- Returning model output as HTML without escaping.

## Files & paths
- `open(os.path.join(base, user))`, `send_file(user)`, `FileResponse(user)` [CWE-22] →
  `p = (BASE / user).resolve(); assert p.is_relative_to(BASE)`.
- `zipfile.extractall`, `tarfile.extractall` without `filter="data"` (Zip Slip) [CWE-22].
- Upload handling: no size limit, trusting extension/MIME, storing in web root, original filenames [CWE-434].
- `tempfile.mktemp` [CWE-377] → `NamedTemporaryFile` / `mkstemp`.

## SSRF [CWE-918]
- `requests/httpx/urllib/aiohttp.get(user_url)`, PDF/HTML renderers fetching URLs, webhook
  URLs, LLM `fetch` tools → scheme+host allowlist, resolve DNS and block private/link-local/
  loopback ranges (incl. IPv6, decimal/octal IPs), disable redirects or re-validate each hop.

## XML [CWE-611]
- `xml.etree`, `lxml` with entity resolution, `xml.dom.minidom`, `xmlrpc` on untrusted XML → `defusedxml`.

## Crypto & randomness [CWE-327/328/330/916]
- `hashlib.md5/sha1` for passwords or integrity of security data → `argon2-cffi` / `bcrypt`; HMAC-SHA256.
- `random.*` for tokens/OTPs → `secrets.token_urlsafe()`.
- Hardcoded `SECRET_KEY`, static IVs/salts, ECB mode, `DES`, custom crypto.
- `==` for comparing tokens/HMACs → `hmac.compare_digest`.
- `requests(..., verify=False)`, `ssl._create_unverified_context`, `CERT_NONE` [CWE-295].

## Auth / session / JWT [CWE-287/285/639/347]
- `jwt.decode(..., options={"verify_signature": False})`, missing `algorithms=[...]`,
  accepting `alg=none`, no `aud`/`iss`/`exp` validation, symmetric secret shared widely.
- Routes missing auth dependency (`Depends(get_current_user)`, `@login_required`,
  DRF `permission_classes`) — compare route list against protected list.
- IDOR: object fetched by id without ownership/tenant check (`get(id)` vs `get(id, owner=user)`).
- Mass assignment: `Model(**request.json())`, `model.update(**data)`, Pydantic models that
  accept `is_admin`, `role`, `tenant_id`.
- Password reset/token flows: predictable tokens, no expiry, user enumeration via messages/timing.
- Missing rate limiting on login/OTP/LLM endpoints.

## Framework configuration
- **FastAPI:** `debug=True`; `CORSMiddleware(allow_origins=["*"], allow_credentials=True)`;
  docs (`/docs`, `/openapi.json`) public in prod when sensitive; no `TrustedHostMiddleware`;
  missing `response_model` (over-exposure); background tasks running with elevated creds.
- **Flask:** `app.run(debug=True)` (Werkzeug debugger = RCE); hardcoded `SECRET_KEY`;
  `SESSION_COOKIE_SECURE/HTTPONLY/SAMESITE` unset; no CSRF (Flask-WTF) on cookie-auth forms.
- **Django:** `DEBUG=True`; `ALLOWED_HOSTS=["*"]`; `SECRET_KEY` in settings; `@csrf_exempt`;
  `SECURE_*` settings off; `CORS_ALLOW_ALL_ORIGINS=True`; admin on default path without MFA.
- **Celery/RQ:** pickle serializer (`accept_content=['pickle']`), broker without auth/TLS.
- **Security headers:** HSTS, CSP, X-Content-Type-Options, frame-ancestors.

## Logging & errors [CWE-532 / CWE-209 / CWE-117]
- Logging secrets/PII (see credential-containment.md INV-03); returning tracebacks (INV-04);
  log injection via unsanitised newlines in user input.

## Concurrency / DoS [CWE-400/1333]
- Catastrophic regex on user input (ReDoS); unbounded `request.body()` reads; no pagination limits;
  `json.loads` on huge payloads; unbounded LLM context building.

## Supply chain & build [OWASP A03:2025]
- Unpinned deps / no lockfile; `--extra-index-url` (dependency confusion); `pip install git+https://…@main`;
  known CVEs (pip-audit); typosquats; `setup.py` executing code; Docker `FROM python:latest`, root user,
  secrets in `ARG`/`ENV`/layers, `COPY . .` including `.env` (check `.dockerignore`).
- CI: `pull_request_target` with PR checkout; secrets exposed to forks; unpinned third-party
  actions (pin to SHA); `permissions:` not minimised; scripts using `${{ github.event.* }}` in `run:` (injection).

## Webhooks (inbound) [CWE-345 / CWE-294]
- Missing signature verification (Stripe `Stripe-Signature`, GitHub `X-Hub-Signature-256`, Slack signing
  secret, Twilio, Svix) → anyone can forge events. Verify HMAC over the **raw body** with
  `hmac.compare_digest`, enforce timestamp tolerance (replay), and use idempotency keys.
- Parsing JSON before verifying; verifying a re-serialised body (signature mismatch → devs disable it).

## OAuth 2.0 / OIDC (as client or provider)
- Missing `state` (CSRF) or `nonce`; no PKCE for public clients; `redirect_uri` matched by prefix/regex
  instead of exact match (open redirect → code theft); tokens in URL fragments logged.
- ID token not validated (signature, `iss`, `aud`, `exp`); accepting access tokens issued for another audience.
- Refresh tokens stored unencrypted or sent to the browser; long-lived tokens without rotation.
- Implicit flow; client secrets in frontend/mobile code.

## GraphQL (Strawberry, Graphene, Ariadne)
- Introspection/GraphiQL enabled in production; no query depth/complexity/cost limits (DoS);
  batching/aliasing abuse for brute force; field-level authorization missing in resolvers (IDOR via nested
  fields); error messages leaking internals.

## Business logic & concurrency [CWE-362 / CWE-840]
- Race conditions on balance/credit/quota/coupon/inventory updates (read-modify-write without
  `SELECT … FOR UPDATE`, atomic `UPDATE … WHERE balance >= x`, or unique constraints).
- Missing idempotency on payment/order/LLM-credit endpoints; replayable requests.
- Workflow bypass (calling step 3 without step 2), negative quantities/amounts, integer/float rounding in money
  (use `Decimal`), trusting client-side prices/roles/limits.
- Quota/rate limits enforced per IP only (bypassable) or only in the UI.
- TOCTOU on file checks; async tasks acting on stale authorization.

## gRPC / internal services
- Plaintext channels (`insecure_channel`) across network boundaries; no mTLS/auth between services;
  "internal" endpoints reachable from the internet; reflection enabled in production.

## Runtime
- End-of-life Python (< 3.10 as of 2026 is EOL or close to it) or EOL framework versions → no security patches.

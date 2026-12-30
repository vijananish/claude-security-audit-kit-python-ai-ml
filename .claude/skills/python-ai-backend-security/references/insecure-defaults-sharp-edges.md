# Insecure defaults (fail-open) and sharp-edge APIs - Python and AI backends

Adapted for this kit from the "insecure-defaults" and "sharp-edges" ideas in Trail of Bits' skills
(github.com/trailofbits/skills, CC BY-SA 4.0), rewritten for Python web and AI services.

## 1. The question
**What does this service do when configuration is missing, malformed, or left at its default?**
A fail-open default runs insecurely and silently; a fail-secure default refuses to start or refuses
the request. Only fail-open defaults that are reachable in production are findings.

## 2. Triage - separate exploitable from fail-secure (cuts false positives)
For every default you find:
1. **Is the insecure value what production gets when the variable is unset?** (Look at Dockerfile, compose,
   Helm, CI env and settings classes. If prod always sets it, rate lower and say so.)
2. **Does the code fail closed elsewhere?** (startup validation, `Field(...)` required, `assert` at boot,
   a check that raises when `ENV == "production"` and `DEBUG` is on)
3. **What does an attacker gain from the default?** (auth bypass, secret disclosure, RCE, data exposure)
4. **Is it a dev-only path?** (`if __name__ == "__main__"`, tests, local scripts) -> Info.

## 3. Fail-open defaults - what to grep for
| Pattern | Why it is fail-open | Fail-secure fix |
|---|---|---|
| `os.getenv("SECRET_KEY", "dev")`, `getenv("JWT_SECRET", "...")`, credential-bearing DSN defaults | Missing secret silently becomes a known value | No default; raise at startup (`os.environ["X"]` or Pydantic required `SecretStr`) |
| `DEBUG = os.getenv("DEBUG", "True")`, `FastAPI(debug=True)`, Flask `app.run(debug=True)`, Django `DEBUG=True` | Debug pages leak code, config, sometimes a console | Default false; refuse to start with debug in prod |
| `getenv("AUTH_ENABLED", "false")`, `if not settings.AUTH: return user_stub` | Auth off when the flag is missing | Default on; disabling requires an explicit dev-only flag |
| `except Exception: return True` / `pass` in auth, permission, signature or quota checks | Errors grant access | Deny on error; log without secrets |
| `verify=False` / `REQUESTS_CA_BUNDLE=""` / `ssl.CERT_NONE` / `sslmode=disable` / `sslmode=prefer` | TLS silently off or downgradable | Verify by default; `sslmode=verify-full` in prod |
| `jwt.decode(..., options={"verify_signature": False})`, `algorithms` missing or containing `none` | Any token accepted | Pin algorithms; verify signature, `exp`, `aud`, `iss` |
| CORS `allow_origins=["*"]` with `allow_credentials=True`; `ALLOWED_HOSTS=["*"]` | Cross-origin credentialed access; host-header attacks | Explicit origin and host lists from config |
| Rate limits, `max_tokens`, upload size, pagination limits defaulting to unlimited / `None` | Cost abuse and DoS | Conservative defaults, overridable upward |
| Webhook secret optional: `if secret: verify(...)` | Unset secret means no verification | Missing secret = reject all webhooks |
| Feature flags for safety controls (`REQUIRE_TOOL_APPROVAL`, `SANDBOX_TOOLS`) defaulting off | Agent acts with no human gate | Default on |
| MCP/agent: `env=dict(os.environ)`, `@latest`, auto-approve tool calls, `allow_all_tools=True` | Full credential inheritance; rug pulls; no human gate | Minimal env, pinned versions, explicit allowlist |
| Object storage / DB created public or without auth when unset (`REDIS_PASSWORD=""`) | Open data stores | Require credentials; private by default |
| Logging level `DEBUG` by default with request/LLM payload logging | Secrets and personal data in logs | `INFO`; payload logging opt-in and redacted |

## 4. Sharp-edge APIs (footguns that are easy to misuse even when "configured")
| API / pattern | Edge | Safe use |
|---|---|---|
| `pickle`, `marshal`, `shelve`, `joblib.load`, `torch.load(weights_only=False)` on untrusted data | Code execution on load | JSON / safetensors; `torch.load(weights_only=True)` |
| `yaml.load` with `Loader=yaml.Loader`/`FullLoader`/`UnsafeLoader` | Object construction | `yaml.safe_load` |
| `subprocess(..., shell=True)`, `os.system`, `os.popen` | Shell injection | Arg lists, no shell, allowlisted commands |
| `eval`, `exec`, `compile`, LangChain `PythonREPLTool`, `LLMMathChain` on model output | Code execution from prompts | Remove, or isolate in a sandbox with no credentials |
| `jinja2.Environment()` (autoescape off by default), `Markup(user)`, `|safe` | XSS / template injection | `autoescape=select_autoescape()`; never `from_string(user)` |
| `requests`/`httpx` without `timeout` | Hangs and resource exhaustion | Always set timeouts |
| `random` for tokens; `uuid1` for secrets | Predictable values | `secrets` module |
| `hashlib.md5/sha1` for passwords; fast hashes for passwords | Offline cracking | argon2/bcrypt |
| `==` on secrets/MACs | Timing leak | `hmac.compare_digest` |
| `tempfile.mktemp`, predictable `/tmp` paths | Race / symlink attacks | `NamedTemporaryFile`, `mkstemp` |
| `os.path.join(base, user)`; `zipfile.extractall`/`tarfile.extractall` without filter | Path traversal / zip-slip | Resolve and check prefix; `tarfile` `filter="data"` |
| `xml.etree`/`lxml` on untrusted XML | XXE / billion laughs | `defusedxml` |
| SQLAlchemy `text(f"...")`, Django `.raw()/.extra()` with f-strings | SQL injection | Bound parameters |
| `urllib.parse.urlparse` for allowlists (userinfo / backslash tricks) | SSRF allowlist bypass | Parse, resolve, check IP after DNS; block link-local |
| `assert` used for security checks | Removed with `python -O` | Explicit `if ...: raise` |
| Pydantic `model_dump()`/`dict()` of settings, `repr` of config objects | Secret disclosure | `SecretStr`, `exclude=` |
| `functools.lru_cache` on per-user auth lookups | Stale authorization | TTL caches keyed safely |

## 4b. Destructive operations and untrusted rendering (security view)
- Delete/overwrite/rmtree/truncate sites whose target comes from a request, an LLM tool argument, or an
  unset variable: missing empty/root/wildcard guards or path containment -> `APP` finding
  (path traversal, mass deletion). Bulk operations with an empty filter that act on everything -> `APP`/`DATA`.
- `|safe`, `Markup`, `mark_safe`, `innerHTML` or Markdown with raw HTML on user or LLM content without an
  allowlist sanitiser (for example `nh3`) -> XSS; remote images in rendered LLM output -> exfiltration (INV-07).
- Settings that accept unknown keys (`extra="allow"`/`"ignore"`) where a misspelled security flag
  (`REQUIRE_AUTH`, `VERIFY_SSL`) would silently fall back to an insecure default -> `CONF`.
(Engineering-quality counterparts live in `python-engineering-quality/references/api-config-ops.md`.)

## 5. Reporting
Use area `CONF` for configuration defaults and `APP` for sharp-edge API misuse in request paths
(`CRED` when the default is a credential). In each finding state: the default value's **effect when
unset** (masked if secret-like), where production config sets or omits it, and the fail-secure fix.
Confirmed fail-secure patterns go under "Clean checks" so nobody "fixes" them.

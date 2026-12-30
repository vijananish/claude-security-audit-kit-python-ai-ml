# API design, configuration, destructive operations, rendering, heavy imports

## 1. API - public interface design and evolution
- **Explicit surface**: `__all__` or a documented public module; private helpers prefixed `_`; tests
  import from the public path (so a refactor that breaks it fails a test).
- **Fail loud at the boundary**: validate arguments before any side effect; raise specific exception
  types (a package-level base exception plus subclasses); never return `None`/`False` for errors that
  callers must handle.
- **Empty-filter guard**: functions that act on "all items matching a filter" must reject an empty or
  missing filter instead of acting on everything (bulk delete/update with `filters={}`).
- **Stable contracts**: keyword-only arguments for options (`*,`); no boolean "mode" flags that change
  return types; return typed objects (dataclass/Pydantic) rather than loose dicts across module boundaries.
- **HTTP APIs**: request and response models typed (Pydantic) - not `request.json()` with key indexing;
  consistent error envelope; status codes match semantics; pagination bounded.
- **Evolution**: deprecations emit `DeprecationWarning` with the removal version; breaking changes follow
  semantic versioning and are recorded in the changelog; removed parameters raise a clear `TypeError`
  message pointing to the replacement during the deprecation window.

## 2. CONFIG - layered configuration that fails loudly
- One settings module (Pydantic `BaseSettings` or equivalent) with typed fields; secrets as `SecretStr`.
- Layer order is explicit and documented (defaults < file < env < CLI) and tested.
- **Unknown keys are errors** (`extra="forbid"`), so a misspelled key cannot be silently ignored.
- Required settings have no default and are validated at startup, not at first use deep in a request.
- Environment-specific invariants are enforced in code (e.g. refuse to start with debug on in production).
- No `os.getenv` scattered through business logic; no module-level reads that freeze config at import time
  when tests or workers need to override it.
- Tests cover: missing required key fails, misspelled key fails, override precedence works.

## 3. DESTRUCT - guards on destructive operations
Applies to code that deletes, overwrites, truncates, rewrites history, or resolves a caller-supplied
name to a filesystem path or storage key.
- **Preconditions**: refuse empty, root-like or wildcard targets (`""`, `/`, `.`, `*`, `None`); require an
  explicit target list or ID set.
- **Containment**: resolve paths (`Path(base, name).resolve()`) and check `is_relative_to(base.resolve())`;
  reject symlinks escaping the base; validate names against an allowlist pattern.
- **Dry run and confirmation** for bulk operations; log what will be affected before acting.
- **Atomicity**: write to a temp file, `fsync`, then `os.replace`; never truncate-then-write in place.
- **Rebuild-by-delete** (`shutil.rmtree(out_dir)` then regenerate): ensure `out_dir` is the intended,
  kit-owned directory, never derived from user input or an unset variable.
- **LLM/agent tools** that delete or overwrite require human confirmation and are not exposed to
  untrusted prompts.

## 4. RENDER - rendering untrusted content
- Untrusted text (user content, LLM output, imported documents) rendered as HTML must be escaped or
  sanitised with an **allowlist** sanitiser (for example `nh3`) after Markdown conversion.
- Review every `|safe`, `Markup(...)`, `mark_safe(...)`, `format_html` misuse, `innerHTML` and
  `dangerouslySetInnerHTML` sink.
- Markdown renderers: disable raw HTML; restrict link schemes (`http`, `https`, `mailto`); add
  `rel="noopener noreferrer nofollow"`; block remote images from LLM output (exfiltration via query strings).
- Tests assert that `<script>`, `javascript:` links and event-handler attributes are removed.

## 5. IMPORT - heavy dependencies on cold paths
- Heavy imports (ML models, tokenizers, large SDKs, spellcheck dictionaries, embedded databases) at module
  import time slow every process start, CLI call and test run that never uses them.
- Defer them into the function that needs them or behind a cached loader (`functools.cache`), and add a
  test asserting the loader is not called on paths that do not need it.
- Measure with `python -X importtime -c "import pkg"` - only with approval, since it imports repo code.

# Code quality, determinism and test strategy

## 1. LINT / TYPE - tooling baseline
| Gate | Good state | Finding when |
|---|---|---|
| Ruff lint | Rules beyond defaults for a service: `E,F,W,I,B,UP,SIM,BLE,S` (bugbear, blind-except, bandit subset); per-file ignores justified | Only defaults, or broad `ignore` lists that hide whole categories |
| Ruff format | `ruff format --check` in CI | Formatting enforced locally only |
| Types | `mypy` (or pyright) on `src/` with `disallow_untyped_defs` for new code, `warn_unused_ignores`, `no_implicit_optional` | No type checking, or `ignore_errors = true` on core packages; many bare `# type: ignore` |
| CI parity | CI runs the same commands as the Makefile/pre-commit, read-only (no `--fix` in CI) | CI auto-fixes, or skips a gate developers rely on |
| Pinned tool versions | Ruff/mypy versions pinned so a tool upgrade cannot silently change the gate | Unpinned gate tools |

## 2. ERR - correctness pitfalls and fail-loud
| Pattern | Why it is wrong | Fix |
|---|---|---|
| Mutable default arguments (`def f(x=[])`, `={}`) | Shared state across calls | `None` sentinel |
| Bare `except:` / `except Exception: pass` / `return None` on error | Swallows bugs; callers cannot tell failure from empty | Catch specific exceptions; re-raise or return a typed error |
| `value or default` when `0`, `0.0`, `""`, `[]` are valid | Valid falsy values replaced | `default if value is None else value` |
| `is` / `is not` against literals (`x is 1`, `x is "a"`) | Identity, not equality | `==` |
| `if x:` on numeric or optional fields that can be `0` | Zero treated as missing | `if x is not None:` |
| Returning `0.0` / `""` for "unknown" metrics | Unknown looks like a real measurement | Return `None` and make callers handle it |
| `assert` for runtime validation | Stripped under `-O` | Explicit checks raising `ValueError` |
| Duplicate definitions (`F811`), shadowed names | Later definition silently wins | Remove or rename |
| Validating after mutating caller-visible state | Partial updates on error | Validate first, then mutate |
| Silent fallbacks (`dict.get` with a default for required keys) | Misconfiguration runs on | Index required keys; fail at startup |

## 3. DET - determinism
- Iteration over `set`/`dict` from external data that feeds output, hashing or IDs: sort first.
- Serialisation used in caches, signatures or snapshots: `json.dumps(sort_keys=True, separators=...)`.
- Randomness: inject or seed RNGs (`random.Random(seed)`), never module-level `random` in logic under test.
- Time: inject a clock; avoid `datetime.now()` without timezone; tests pinned with a fixed TZ.
- Floating-point comparisons with tolerance; locale-independent formatting.

## 4. TEST - strategy and false greens
**Structure**: tests mirror the package; fixtures in `conftest.py` with the narrowest scope; parametrise
instead of copy-paste; `pytest --import-mode=importlib`; coverage threshold enforced in CI
(`--cov-fail-under`), measured on branches for core logic.

**False-green patterns (each is a finding)**:
- Assertions that cannot fail: `assert result` on a non-empty object, `assert True`, asserting on a mock's
  own return value, `assert x == x`.
- Mocking the unit under test, or mocking so much that only the mock is exercised.
- `try/except` in tests that swallows the assertion error.
- Tests that pass when the feature is deleted (no assertion on behaviour; only "does not raise").
- `pytest.mark.skip`/`xfail` without a reason or ticket; `xfail` that silently started passing (`strict=True` missing).
- Snapshot tests updated wholesale without review.
- Tests depending on order, wall-clock time, real network or shared DB state.

**Isolation**: network disabled by default in unit tests (`pytest-socket --disable-socket`, or a
fixture that blocks sockets); integration tests marked (`@pytest.mark.integration`) and opt-in.

**Property-based tests** (Hypothesis) for parsers, serializers, money/quantity arithmetic, and
round-trips (`decode(encode(x)) == x`).

**Mutation sanity check** (manual): for one critical function, reverse a comparison or drop a branch and
confirm a test fails. If none does, the suite is false-green for that function.

**Packaging check**: tests run against the installed wheel in a clean venv at least in CI, so missing
package data or wrong imports are caught.

## 5. Review commands (only when safe)
- `ruff check --no-fix <scope> | python3 security/scripts/redact.py` (static; does not run repo code).
- `pytest --collect-only -q` still imports test modules - **it executes repo code**: ask first.
- `mypy` can load plugins named in repo config - ask first.

## 6. Test-gap audit rubric and evidence standards
- **P0** missing coverage on data loss, security/privacy exposure, billing/credits, or destructive actions
  with no safety net; **P1** auth, critical API contracts, migrations, background jobs; **P2** edge cases and
  weak tests; **P3** cleanup.
- Evidence: a cited line must literally contain the named symbol; every count states the command or search
  that produced it; before calling something untested, search every plausible location (other test dirs,
  integration suites, contract tests, CI jobs).
- Large repos: inventory surfaces, rank by risk, inspect the top ones deeply, and list the rest under
  "Surveyed but not deeply inspected".
- Coverage loop (only with approval, it runs repo code): `pytest --cov=<pkg> --cov-branch --cov-report=annotate:cov_annotate`;
  lines marked `!` are uncovered. Aim at risk-weighted branch coverage on critical modules, not 100% line coverage everywhere.
- Guardrail for any test change: never delete, skip, `xfail` or weaken a failing test to make a change
  pass; never use flags that skip tests in CI.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: test-gap-audit, pytest-coverage, java-junit guardrails.)

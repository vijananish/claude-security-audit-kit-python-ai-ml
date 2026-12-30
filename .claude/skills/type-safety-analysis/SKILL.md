---
name: type-safety-analysis
description: "Static type-safety analysis for Python as mypy --strict / Pyright-strict would: Optional used without narrowing, untyped public boundaries, Any leakage, bare type: ignore, lying cast(), violated return types, container invariance mistakes, TypedDict/dataclass/Pydantic drift, Protocol/ABC mismatch, async/await type confusion, stringly-typed enums, and missing/unenforced type-checker config, plus a type-coverage estimate. Findings CQ-TYPE with file:line and a fix. Read-only, never runs a type checker. Preloaded by type-safety-reviewer; use via /quality-gate, /review-panel or /run-agents types."
---

# Type-safety analysis — the strict type checker's view

Read the code the way `mypy --strict` or Pyright in strict mode would: every place the checker would reject,
or could only accept through `Any`, a bare ignore or a lying `cast`, is a hole that lets a wrong-shaped value
reach logic that assumes a shape. Findings use `CQ-TYPE-<NNN>`. Read-only, static: never run the code, its
tests, its imports, or mypy/pyright — emulate them by reading. `CQ-` findings are **not** added to
`findings.json`/SARIF.

Scope boundary: this is the **type-hole** pass. The runtime crash a hole permits (e.g. a None dereference)
belongs to `reliability-bug-analysis` — if both apply, report the type hole and write "see CQ-BUG-NNN"
rather than double-counting the debt. Whether a type checker is configured as a CI gate in general belongs
to `python-engineering-quality` — here you only report *what* the config fails to enforce (strictness,
excluded paths, missing `py.typed`). Hierarchy design belongs to `oop-design-optimization`; style to
`maintainability-smell-analysis`; vulnerabilities to the security agents.

## Checks (Grep for the pattern, then read in context to confirm the type flow)
| Issue | What to look for | Severity guide |
|---|---|---|
| Optional used without narrowing | `dict.get(...)`, `re.match/search(...)`, `next(it, None)`, `os.environ.get`, `Optional[X]`/`X \| None` params or returns, then attribute/index/call with no `is None` guard, `assert`, or early return | Major on a request/tool path; Minor internal (see CQ-BUG if it crashes) |
| Untyped public boundary | public `def`/`async def` with missing parameter or return annotations in API handlers, service layer, MCP/LLM tool functions, package `__init__` exports | Major at a request/tool boundary; Minor on internal helpers |
| `Any` leakage | `json.loads`, `request.json()`, `yaml.safe_load`, `**kwargs`, `dict[str, Any]`, untyped third-party returns (no stubs) flowing unvalidated into typed code that assumes keys/attributes | Major when it crosses a request or tool boundary into logic assuming a shape |
| Unjustified ignore | `# type: ignore` without `[error-code]` or a reason; `# pyright: ignore` blanket; file-level `# mypy: ignore-errors` | Minor; Major when it masks a boundary or return-type error |
| Lying `cast()` | `cast(X, v)` where `v` can provably be `None`, another type, or unvalidated input | Major; Critical if it hides a provable return-type violation |
| Return-type violation | `-> X` (not Optional) with a reachable path that falls off the end, `return None`, or returns another type; `-> NoReturn` that returns | Critical when the violating path is provably reachable |
| Invariance / mutation | `list[Sub]` passed as `list[Base]` (or `dict` values likewise) then appended/assigned to; should be `Sequence`/`Mapping` or copied | Minor–Major |
| Model drift | `TypedDict`/dataclass/Pydantic model whose fields differ from how the dicts are built or read (extra/missing keys, wrong value types, `total=` mismatch, `.get` on a required key) | Major on a request/response or tool schema; Minor internal |
| Protocol/ABC mismatch | implementation whose parameter names/types, return type, or sync/async-ness differ from the `Protocol`/ABC method (Liskov at the type level) | Major |
| Async type confusion | `async def` annotated/consumed as returning `X` without `await`; coroutine stored or returned as a value; sync `Callable` typed where an awaitable is passed | Critical if the un-awaited value is used as `X` on a reachable path; else Major |
| Stringly-typed enums | status/role/mode/event values passed as `str` and compared to literals across modules; should be `Literal[...]`, `Enum`/`StrEnum` | Minor; Major when a typo would silently select the wrong branch on a boundary |
| Checker config absent / unenforced | no `[tool.mypy]`/`[tool.pyright]` in `pyproject.toml`, `setup.cfg`, `mypy.ini`, `pyrightconfig.json`; non-strict settings (`ignore_missing_imports` global, `disallow_untyped_defs = false`, `typeCheckingMode = "basic"/"off"`); key packages excluded; no checker step in `.github/workflows/*` or other CI; library without `py.typed` | Major if absent or unenforced; Minor for loose settings (cross-ref python-engineering-quality for the CI gate itself) |
Rate each **Blocker / Critical / Major / Minor** by how reachable the hole is and how much a wrong-shaped
value can do once through it. Reserve **Blocker** for a provable violation on a hot request/tool path that
corrupts or loses data. Reachability unknown → `Needs verification`, at most Major.

**Type-coverage estimate.** Count public defs (`^\s*(async )?def [a-z]` not starting with `_`) and those
with a return annotation and fully annotated parameters, using Grep `count` per directory; report
`annotated / total` overall and per top-level package. Label it an **estimate** (multi-line signatures and
decorators skew regex counts).

## Finding format (CLAUDE.md §6, with a type-safety severity)
```
### CQ-TYPE-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related: where the value enters, where the shape is assumed)
- **Category:** type-safety — <check name> (mypy/pyright rule it maps to, e.g. union-attr, no-untyped-def, return-value)
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** the concrete wrong-typed value/path and what happens when it reaches the assuming code (see CQ-BUG-NNN if a crash is already reported)
- **Fix:** the corrected annotation / narrowing / model / config
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed / areas not reviewed; type-checker config files found (or "none").
2. **Type-coverage estimate** — `annotated / total` public defs overall and per package, labelled an estimate.
3. **Type-safety holes** `CQ-TYPE-NNN`, ordered by severity.
4. **Rating input**: the highest `CQ-TYPE` severity found (consumed by `code-metrics-analyzer` for the
   Reliability rating: A none, B Minor, C Major, D Critical, E Blocker) and the **total remediation minutes**
   (for the technical-debt roll-up; exclude findings marked "see CQ-BUG" to avoid double-counting).
5. **Clean checks** — boundaries that are fully typed, validated models at the edge, strict config enforced.
6. **Cross-references** — runtime crashes → `reliability-bug-analysis` (`CQ-BUG`); CI gate baseline →
   `python-engineering-quality`; hierarchy design → `oop-design-optimization`; vulnerabilities enabled by
   unvalidated input → security agents.

## Self-check before returning
Every hole names where the wrong-typed value enters, where the shape is assumed, and a fix; no finding is
"would be flagged by mypy" without a `file:line`; nothing was established by running a checker; the coverage
figure is labelled an estimate; overlaps say "see CQ-BUG" instead of double-counting; `CQ-TYPE` IDs never
enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

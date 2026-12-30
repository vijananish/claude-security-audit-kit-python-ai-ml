---
name: reliability-bug-analysis
description: "SonarQube-style reliability (bug) analysis for Python - static patterns that are likely to fail at runtime: possible None dereference / attribute on an optional, unreachable code after return/raise/continue, always-true/false conditions, resources opened without a context manager (file/socket/lock leaks), bare or swallowed exceptions, `== None` instead of `is None`, comparing with `is` against a literal, empty `raise` outside an except, shadowed or unused assignments that hide a bug. Each finding is a would-fail-at-runtime bug with file:line and a fix. Read-only, static, never runs the code. Preloaded by the reliability-bug-analyzer subagent; use via /quality-gate or /run-agents bugs. Distinct from python-engineering-quality (design-level correctness/tests) and the security agents (vulnerabilities)."
---

# Reliability (bug) analysis — the "Bugs" rating

SonarQube's **Reliability** dimension: code that is likely to misbehave or crash at runtime, independent of
security. Findings use `CQ-BUG-<NNN>`. Read-only, static, never run the code. `CQ-` findings are **not**
added to `findings.json`/SARIF.

Scope boundary: this is the **static bug-pattern** pass. Deeper correctness (fail-loud design, determinism,
test gaps, mutable default *arguments*) belongs to `python-engineering-quality` — cross-reference, don't
re-report. Vulnerabilities belong to the security agents. Code smells (maintainability) belong to
`maintainability-smell-analysis`.

## Checks (Grep for the pattern, then read in context to confirm it is reachable)
| Bug | What to look for | Severity guide |
|---|---|---|
| Possible None dereference | attribute/index/call on a value that can be `None` (optional return, `dict.get`, `re.match`) used without a guard | Major if on a request path |
| Unreachable code | statements after `return`/`raise`/`continue`/`break`; `if False`; a condition that can't be reached | Minor–Major |
| Always true/false condition | `if x is not None or y` tautologies, constant conditions, `if x == x` | Minor–Major |
| Resource leak | `open(...)`, `socket(...)`, `Lock()` acquired without a `with` / `try/finally` close | Major |
| Swallowed exception | `except: pass`, `except Exception: pass`/`return None` that hides failure | Major |
| Identity vs equality | `== None` / `!= None` (use `is`), `is`/`is not` against a literal (`x is 5`, `x is "a"`) | Minor |
| Broken control flow | `raise` with no active exception, `return` inside `finally`, `break`/`continue` in the wrong scope | Major |
| Shadowed / unused that hides a bug | a value assigned then overwritten before use; a loop variable reused; `=` where `==` was meant | Minor–Major |
| Mutable state surprise | returning a shared mutable default/attr that the caller then mutates | Major |
| Format/number pitfalls | integer division where float meant, `%`/`.format` arg count mismatch, comparing incompatible types | Minor |
Rate each **Blocker / Critical / Major / Minor** (SonarQube reliability severities) by how likely it is to
fire and how bad the outcome is on a production path. Reachability unknown → `Needs verification`.

## Finding format (CLAUDE.md §6, with a bug severity)
```
### CQ-BUG-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related)
- **Category:** reliability-bug
- **Evidence:** minimal excerpt
- **Failure mode:** the concrete input/state that makes it fail, and what happens
- **Fix:** the corrected code
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed / areas not reviewed.
2. **Bugs** `CQ-BUG-NNN`, ordered by severity.
3. **Reliability rating input**: the highest bug severity found (the metrics/gate agent turns this into the
   A–E Reliability rating: A none, B Minor, C Major, D Critical, E Blocker).
4. **Clean checks** — reliability-sound areas worth noting.
5. **Cross-references** — design correctness/tests → `python-engineering-quality`; vulnerabilities → security agents.

## Self-check before returning
Every bug names the failing input/state and a fix; no style-only nits (those are code smells); `CQ-BUG`
IDs never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

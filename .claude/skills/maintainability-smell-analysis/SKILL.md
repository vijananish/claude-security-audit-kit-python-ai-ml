---
name: maintainability-smell-analysis
description: SonarQube-style maintainability (code smell) analysis for Python - magic numbers and string literals, commented-out code, TODO/FIXME/HACK debt markers, boolean-trap parameters, long parameter lists, long functions, deep nesting, dead/unused locals, inconsistent naming, overly broad catches used for control flow, redundant code, and other readability/maintainability smells that raise the cost of change without being a crash or a vulnerability. Each finding states the maintenance cost and a concrete cleanup. Read-only, static. Preloaded by the maintainability-smell-analyzer subagent; use via /quality-gate or /run-agents smells. Distinct from reliability-bug-analysis (runtime bugs), code-structure-optimization (module/system structure, dead code proof), algorithm/OOP optimizers and the security agents.
---

# Maintainability (code smell) analysis — the "Code Smells" rating

SonarQube's **Maintainability** dimension: patterns that make the code harder and riskier to change,
without being a runtime bug or a vulnerability. Findings use `CQ-SMELL-<NNN>`. Read-only, static. `CQ-`
findings are **not** added to `findings.json`/SARIF.

Scope boundary: **code smells** only. Complexity/duplication *metrics* and the quality gate belong to
`code-metrics-quality-gate`; proven dead code and module/layering belong to `code-structure-optimization`;
algorithmic and OOP design belong to `algorithm-complexity-optimization` / `oop-design-optimization`;
runtime bugs belong to `reliability-bug-analysis`. Cross-reference, don't duplicate.

## Checks
| Smell | What to look for | Cleanup |
|---|---|---|
| Magic numbers / literals | unexplained numeric or string constants in logic | named constants / `Enum` / config |
| Duplicated string literals | the same literal repeated many times | a single named constant |
| Commented-out code | blocks of code left commented | delete (version control remembers) |
| Debt markers | `TODO` / `FIXME` / `HACK` / `XXX` without a ticket reference | link a tracked issue or resolve |
| Boolean-trap parameter | `f(..., True, False)` flags that change behaviour | keyword-only args, split functions, enums |
| Long parameter list | > 5 parameters | group into a dataclass/params object |
| Long function | > ~60 lines doing several things | extract methods (cross-ref complexity metric) |
| Deep nesting | arrow-code, > 4 levels | early returns, guard clauses (cross-ref complexity) |
| Dead/unused local | assigned, never read; unused import/param | remove |
| Inconsistent naming | mixed conventions, misleading names, 1-letter names in non-trivial scope | rename to the project glossary |
| Broad catch for control flow | `except Exception` used to branch, not to handle an error | specific exceptions / explicit checks |
| Redundant code | needless pass-through wrappers, double negatives, `if x: return True else return False` | simplify |
| Comment quality | comments restating code, or stale comments contradicting it | remove or correct |
Rate each **Major / Minor / Info** by how much it slows or endangers future changes (and how often the file
changes). A single stable constant is Info; a boolean trap on a core API is Major.

## Finding format (CLAUDE.md §6, with a smell severity)
```
### CQ-SMELL-<NNN>: <short title>
- **Severity:** Major | Minor | Info   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related)
- **Category:** code-smell
- **Evidence:** minimal excerpt
- **Why it matters:** the concrete maintenance cost (which change it will slow or trip)
- **Cleanup:** the concrete fix
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed / areas not reviewed.
2. **Code smells** `CQ-SMELL-NNN`, ordered by severity then frequency. Group repeated smells of one kind.
3. **Maintainability input**: counts by severity and an estimated remediation total (minutes) for the
   metrics/gate agent's debt and Maintainability rating.
4. **Looks good** — clean, readable modules worth keeping.
5. **Cross-references** — complexity/duplication → `code-metrics-quality-gate`; dead code/structure →
   `code-structure-optimization`; design → OOP/algorithm optimizers; runtime bugs → `reliability-bug-analysis`.

## Self-check before returning
Every smell names a concrete maintenance cost (not taste); repeated smells are grouped; no runtime-bug or
vulnerability claims here; `CQ-SMELL` IDs never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

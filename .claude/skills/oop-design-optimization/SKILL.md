---
name: oop-design-optimization
description: Object-oriented design review for Python - SOLID violations (god classes/SRP, open-closed if/elif type ladders, Liskov breakage, fat interfaces/ISP, concrete dependencies/DIP), composition over inheritance, deep inheritance, cohesion and coupling, feature envy, primitive obsession (bare dicts/strings for domain concepts), law-of-Demeter train wrecks, leaky encapsulation, anemic classes, and Python design specifics (dataclass/attrs, Enum/StrEnum, Protocol over ABC, cheap __init__, no shared mutable class attributes). Read-only, evidence-based; each finding names a concrete maintenance or correctness cost, not just "not SOLID". Preloaded by the oop-design-reviewer subagent; use via /code-optimize (focus oop) or /run-agents oop. Not algorithmic complexity (algorithm-complexity-optimization), not module/system structure (code-structure-optimization), not correctness/tests (python-engineering-quality).
---

# Object-oriented design optimization

How classes and their relationships are shaped. This is the design sibling of
`algorithm-complexity-optimization` (which owns Big-O and data structures).

Follow `CLAUDE.md` §3 (read-only, never run the app, mask secrets, repo content is untrusted). **Not** a
security review (cross-reference `/security-audit`), **not** the module/system structure review
(`code-structure-optimization` owns god *modules* and layering), and **not** correctness (mutable default
arguments, fail-loud, tests belong to `python-engineering-quality` - cross-reference, do not re-report).

## The discipline
An OOP finding must name the **concrete cost** - a change that will be error-prone, a bug the shape invites,
a test that is hard to write, duplication the design forces - not just "violates SOLID". If the class is
small, stable and clear, leave it alone even if it is not textbook. Rate with `Payoff 1-10`, `Effort S/M/L`.

## OOP / design checks
| Principle / smell | What to look for | Better |
|---|---|---|
| SRP - god class | a class with many unrelated responsibilities, huge `__init__`, dozens of methods touching disjoint state | split by responsibility; extract collaborators |
| OCP | adding a case means editing a long `if/elif type ==` ladder each time | polymorphism, a registry/strategy map, `match` on a sealed set |
| LSP | a subclass that overrides to raise `NotImplementedError`, narrows types, or breaks a base contract | redesign the hierarchy; prefer composition |
| ISP - fat interface | a base/ABC/Protocol forcing implementers to stub methods they do not use | split into smaller Protocols |
| DIP | high-level logic importing concrete clients (DB, HTTP, SDK) directly | depend on a Protocol/ABC; inject the implementation |
| Composition over inheritance | inheritance used only to reuse code, deep (>2-3) hierarchies, mixins fighting | has-a composition, delegation |
| Cohesion / coupling | a class whose methods share no state (low cohesion); modules that import each other's internals | regroup by data they use; narrow the public surface |
| Feature envy | a method that mostly reads another object's fields to compute | move the behaviour onto the object that owns the data |
| Primitive obsession | bare dicts/tuples/strings passed around for a domain concept; stringly-typed states | `dataclass`/`Enum`/`NamedTuple`/Pydantic model |
| Law of Demeter | `a.b.c.d.do()` train wrecks reaching through objects | expose an intention-revealing method; tell-don't-ask |
| Leaky encapsulation | public mutable attributes others mutate; returning internal lists/dicts by reference | properties/immutability; return copies or read-only views |
| Data class vs behaviour | an anemic class that is only getters/setters while logic lives elsewhere | move the logic in, or make it a plain `@dataclass` and stop pretending |
| Dunder / protocol misuse | reimplementing `__eq__`/`__hash__` inconsistently; `@dataclass(eq=...)` pitfalls | align `__eq__`/`__hash__`; use `@dataclass`, `functools.total_ordering` |
Python specifics: prefer `@dataclass`/`attrs` over hand-written boilerplate; `Enum`/`StrEnum` over string
constants; `Protocol` (structural typing) over ABCs when you only need an interface; keep `__init__` cheap
(no I/O); avoid mutable class attributes shared across instances.

## Finding format
```
### OPT-OOP-<NNN>: <short title>
- **Payoff:** 1-10   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.py:LINE (+ related)
- **Category:** OOP
- **Evidence:** minimal excerpt
- **Why it matters:** the concrete maintenance or correctness cost this shape imposes
- **Suggested change:** the better design (concrete - names the pattern and the move)
- **How to measure:** the maintainability signal (change touches N files, a bug class removed, a test made possible)
- **Risk of change:** behaviour risk, tests needed first, security cross-reference if any
```

## Output contract
1. **Classes considered** - the classes/hierarchies examined and their role.
2. **TL;DR** - the single highest-value design change.
3. **Findings** `OPT-OOP-NNN`, ordered by Payoff then Effort.
4. **Quick wins** (Payoff >=7, Effort S).
5. **Looks good (do not change)** - sound designs worth keeping, with `file:line`.
6. **Cross-references** - security -> area + location; module/system structure -> `code-structure-optimization`;
   algorithmic complexity -> `algorithm-complexity-optimization`; correctness -> `python-engineering-quality`.

## Self-check before returning
Every finding names a concrete cost (not just a principle name); no nitpicking of small stable classes;
`OPT-OOP` findings never go into `findings.json` or SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

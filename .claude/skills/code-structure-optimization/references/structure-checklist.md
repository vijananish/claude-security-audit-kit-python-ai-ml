# Code Structure - Locating and Mapping Guide

Goal: find where the code is, understand how it is organised, and spot structural problems
before looking for performance wins. All searches use the Grep tool with `type: "py"` (or a glob)
or the Glob tool. Pipe any Bash search output through `python3 security/scripts/redact.py`.

## Contents
1. Locate the code - 2. Reference architecture for an AI backend - 3. Smells and thresholds -
4. Proving code is dead - 5. What to produce

---

## 1. Locate the code
**Skip (never review as first-party code):** `.git`, `node_modules`, `.venv`, `venv`, `env`,
`__pycache__`, `.mypy_cache`, `.pytest_cache`, `dist`, `build`, `*.egg-info`, `security-reports`,
vendored directories, generated code (note that it exists, do not review it).

**Glob starting points:** `**/*.py` - `**/pyproject.toml` - `**/requirements*.txt` -
`**/Dockerfile*` - `.github/workflows/*.yml` - `**/tests/**` - `**/migrations/**` -
`**/prompts/**` - `**/*.j2` - `.claude/**`.

**Source roots:** directories that contain `__init__.py`, a `src/` layout, or the packages named in
`pyproject.toml`. Top-level modules count too.

**Size per file:** Grep with `pattern: "^"`, `output_mode: "count"`, `type: "py"` returns the line
count of every file. List the ten largest and the total.

**Entry points (where code is actually used):**

| Kind | Look for |
|---|---|
| FastAPI | `FastAPI(`, `APIRouter(`, `@app.get`, `@router.post` |
| Flask | `Flask(`, `@app.route`, `Blueprint(` |
| Django / DRF | `urlpatterns`, `ROOT_URLCONF`, `ViewSet`, `APIView` |
| Workers | `@shared_task`, `@app.task`, queue consumers, scheduled jobs |
| CLI / scripts | `argparse`, `click`, `typer`, `__main__`, `[project.scripts]` |
| MCP | `FastMCP`, `@mcp.tool`, `ClientSession`, `StdioServerParameters` |
| LLM calls | `messages.create`, `chat.completions`, `.invoke(`, `.generate(` |
| Process start | Dockerfile `CMD` / `ENTRYPOINT`, compose `command:`, workflow steps |

If `security-reports/00-recon.md` exists, reuse its entry-point table instead of recomputing it.

---

## 2. Reference architecture for an AI backend
Use this as the yardstick, not as a rule. A small service may legitimately collapse layers.

```
transport      routes / handlers / MCP tool handlers / webhooks     (thin: parse, authorise, delegate)
   |
services       use cases: orchestrate prompts, tools, retrieval     (no framework imports)
   |
adapters       LLM client, vector store, DB repositories, HTTP APIs (one place per external system)
   |
models         schemas, domain types
```

- Prompts and tool definitions live in their own package, not inline in route handlers.
- Configuration is loaded in one module (also credential invariant INV-02).
- Cross-cutting concerns (auth, logging, telemetry, rate limits) are middleware or dependencies.
- Dependencies point downwards only: adapters never import transport code.

---

## 3. Smells and thresholds
Thresholds are guidelines. A finding needs evidence from the code, not just a size.

| Smell | Signal | How to confirm | Typical fix |
|---|---|---|---|
| God module | More than ~400 lines, or routes + prompts + DB + tools in one file | Read it and list its responsibilities | Split by layer (routers, services, adapters) |
| Long function | More than ~60 lines or nesting deeper than 4 | Read it | Extract steps, early returns |
| Function-local imports hiding a cycle | `import` inside function bodies | Grep `^\s+(from\|import) `; check whether it is a heavy optional dependency (legitimate) or a cycle workaround | Move shared code down a layer |
| Missing referenced module | Import of a module that is not in the tree | Glob for it | Add it, remove the import, or mark Needs verification if the tree is partial |
| Duplicated logic or prompts | Near-identical blocks in two or more places | Grep a distinctive string | Single shared function or template |
| Dumping-ground module | `utils.py`, `helpers.py`, `common.py` over ~300 lines | Read headings | Move functions next to their callers |
| Config sprawl | `os.environ` / `getenv` read in many modules | Grep `getenv\|environ` | One settings module (INV-02) |
| Import-time side effects | Clients, connections or network calls created at import | Read module top level | Create lazily or in an app lifespan hook |
| Shared mutable global state | Module-level dicts or lists mutated per request | Grep module-level assignments, then writers | Per-request state, or a locked or external store |
| Mixed sync and async | Blocking I/O (`requests`, `sqlite3`, a sync SDK) inside `async def` | Read the handler | Async client, or run in a thread |
| Dead code | Defined but never referenced | Section 4 | Delete |
| Inconsistent conventions | Two HTTP clients, two config styles, mixed naming | Grep imports | Pick one |
| Untested critical path | Auth, payments, tool handlers with no test | Glob `tests/**`, Grep the function name | Add tests before refactoring |

---

## 4. Proving code is dead
Never report dead code from a single-name search. Check all of these:
1. Search the name across the **whole repository**, including YAML, TOML, Dockerfiles, templates and docs.
2. Dynamic use: `getattr`, `importlib`, registries, decorators (`@app.get`, `@tool`, `@shared_task`,
   pytest fixtures), `pyproject.toml` entry points, string references (Celery task names, signal
   receivers, admin registrations, `__all__`).
3. Public API: is it exported for other packages?
4. Referenced only from tests: call it "test-only code", not dead.

Classify: **Confirmed** (no reference anywhere), **Likely** (only the definition, but dynamic
patterns exist in the repo), **Needs verification** (anything else).

---

## 5. What to produce
A "Code found" table at the top of every report:

| Path | Role | Lines | Notes |
|---|---|---|---|
| `app/main.py` | routes, prompts, DB, webhooks | 82 | god module candidate |

Followed by language and file counts, the ten largest files, the entry points, the test layout,
and anything skipped with the reason.

# Documentation templates

Use the smallest template that serves the audience. Fill only what the code proves; everything else is
`TODO(<owner role>): <question>`. Never put secret values, internal hostnames or open-vulnerability
details in these files (see `doc-standards.md` section 12).

Default file layout (adapt to what the repo already uses - never create a parallel structure):
```
README.md                 # purpose, quick start, repo map, links
docs/ARCHITECTURE.md      # context, components, flows, data stores, decisions index
docs/CONFIGURATION.md     # env var table (names only) + .env.example
docs/API.md               # only what OpenAPI cannot express (webhooks, untyped bodies, side effects)
docs/AI.md                # LLM calls, prompts, tools, RAG, MCP servers
docs/RUNBOOK.md           # deploy, rollback, observability, failure modes
docs/adr/NNNN-title.md    # one decision per file
SECURITY.md               # how to report a vulnerability; security model summary
CHANGELOG.md
```

---

## README.md
```markdown
# <Service name>

<One paragraph: what it does, for whom, and what it is not.>

**Owner:** TODO(eng-manager): team and contact channel
**Status:** <prototype | internal | production>   **Last verified against code:** <YYYY-MM-DD>

## Quick start
### Prerequisites
- Python <version from pyproject/Dockerfile>
- <local services: Postgres, Redis ...>

### Install
<commands that match the manifest that exists>

### Configure
Copy `.env.example` to `.env` and set the variables in [docs/CONFIGURATION.md](docs/CONFIGURATION.md).

### Run
<command, port>

### Test
<command>

## Repository map
| Path | What lives here |
|---|---|

## Further reading
Architecture - Configuration - API - AI behaviour - Runbook - Security
```

## docs/ARCHITECTURE.md
```markdown
# Architecture

## Context
<Who calls this service; what it depends on.>

```mermaid
flowchart LR
  user[Client] -->|HTTPS + Bearer JWT| api[API service]
  api --> db[(Database)]
  api -->|prompt| llm[LLM provider]
  subgraph trust boundary: internal
    api
    db
  end
```

## Components
| Component | Location | Responsibility | Depends on |
|---|---|---|---|

## Main flows
### <Flow name, e.g. Chat request>
1. <step with file:line reference in the writer's change log, not in the doc>

## Data stores
| Store | Data held | Retention | Owner |
|---|---|---|---|

## Cross-cutting concerns
Auth - tenancy - error handling - background work - logging.

## Decisions
Links to `docs/adr/`.
```

## docs/CONFIGURATION.md
```markdown
# Configuration

All configuration is read from environment variables. Secrets come from <secrets manager - TODO(platform)>,
never from files committed to git.

| Name | Purpose | Required | Default | Read at | Set in | Secret |
|---|---|---|---|---|---|---|
| `ANTHROPIC_API_KEY` | Authenticates calls to the LLM provider | yes | - | `app/config.py` | secrets manager | yes |
| `DEBUG` | Enables framework debug mode | no | `false` | `app/config.py` | env | no - **never true in production** |

## .env.example
See `.env.example` at the repository root (placeholders only).
```

`.env.example`:
```
# Copy to .env for local development. Never commit .env. Placeholders only.
ANTHROPIC_API_KEY=<from secrets manager>
DATABASE_URL=<postgresql DSN from secrets manager>
DEBUG=false
```

## docs/API.md (supplements OpenAPI)
```markdown
# API

Interactive schema: `/docs` (OpenAPI). This page covers what the schema cannot express.

## Authentication
<scheme, header, token issuer, expiry - TODO(security) where unknown>

## <METHOD> <path>
**Purpose:**  **Auth:**  **Authorization rule:**
**Request:**
| Field | Type | Required | Meaning |
|---|---|---|---|
**Response:**  **Errors:**  **Side effects:**  **Limits:**  **Idempotency:**

## Webhooks
### <path>
**Sender:**  **Signature:**  **Payload:**  **Retries / idempotency:**  **Side effects:**
```

## docs/AI.md
```markdown
# AI behaviour

## LLM calls
| Call site | Purpose | Model (configured at) | max_tokens | Prompt inputs | Output goes to |
|---|---|---|---|---|---|

## System prompts
Where they live, who may change them, how changes are reviewed.

## Tools available to the model
| Tool | What it can do | Acts as (identity/credential NAME) | Human confirmation |
|---|---|---|---|

## Retrieval (RAG)
Sources, index, tenant filtering, refresh.

## MCP servers
| Server | Purpose | Transport | Version pin | Credentials (names) |
|---|---|---|---|---|

## Provider data handling
TODO(legal/security): retention / zero-data-retention status with the provider.
```

## docs/RUNBOOK.md
```markdown
# Runbook

## Deploy and roll back
## Health and observability
Health endpoint - logs (where, what is never logged) - metrics - alerts - dashboards.
## Dependencies and failure modes
| Dependency | Symptom when down | Timeout/retry behaviour | Action |
|---|---|---|---|
## Procedures
- Rotate a credential (by NAME): <steps>
- Replay or drain webhooks: <steps>
- Run a database migration: <steps>
```

## docs/adr/NNNN-title.md
```markdown
# NNNN. <Decision title>
Date: <YYYY-MM-DD>   Status: proposed | accepted | superseded by NNNN
## Context
## Decision
## Consequences
## Alternatives considered
```
Only write an ADR for a decision visible in code; the "Context" for past decisions is usually an open
question - mark it `TODO(original author)` rather than inventing history.

## SECURITY.md
```markdown
# Security
## Reporting a vulnerability
TODO(security): contact address and expected response time.
## Security model (summary)
Trust boundaries, auth scheme, where credentials come from (names), personal data handled.
```

## Docstrings (Google style unless the repo uses another)
```python
def payment_webhook(request: Request) -> dict:
    """Apply a payment provider event to an account's credit balance.

    Called by the payment provider, not by end users.

    Args:
        request: Raw request; JSON body with ``account_id`` (str) and ``amount`` (int, credits).

    Returns:
        ``{"ok": True}`` once the update has been issued.

    Side effects:
        Increments ``accounts.credits`` for ``account_id``.
    """
```
Rules: describe purpose, contract, side effects, and errors. Do not restate the body. Do not describe
security-sensitive behaviour that is an open finding as intended (write the intended contract and leave
the gap to the security report).

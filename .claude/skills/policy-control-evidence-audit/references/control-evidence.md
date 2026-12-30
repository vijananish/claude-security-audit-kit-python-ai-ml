# Policy and control evidence - reference

Maps **claims in repository policy and design docs** to **enforcement and evidence in code/CI**.
Decision support for audit readiness (SOC 2 / ISO 27001 / AI RMF style evidence pointers), not a
certification opinion.

## 1. Policy and control artefact inventory

| Artefact class | Typical paths / names |
|---|---|
| Security policy | `SECURITY.md`, `docs/security*`, `policies/security*`, `.github/SECURITY.md` |
| Acceptable use / AI policy | `AI_POLICY*`, `ACCEPTABLE_USE*`, `docs/ai/*`, `responsible-ai*` |
| Privacy / retention | `PRIVACY*`, `docs/privacy*`, `retention*`, `data-retention*` |
| Threat / architecture | `THREAT_MODEL*`, `docs/architecture*`, `adr/`, `rfcs/` |
| Ownership | `CODEOWNERS`, `OWNERS`, `docs/ownership*` |
| Secure SDLC / contrib | `CONTRIBUTING.md`, `docs/sdlc*`, `pull_request_template*`, required-check configs |
| Incident / vuln disclosure | `SECURITY.md` reporting section, `docs/incident*` |
| Model / system cards | beside models, `modelcard*`, `system-card*`, `docs/models*` |
| Retention / logging standards | runbooks, `docs/logging*`, helm values comments |

Record each as: `artefact | path | last-touched signal (if visible) | claims (1-line summary) | enforced in code?`.

## 2. Control families to evidence (engineering)

For each family: **Claim** (doc) → **Enforcement** (`file:line`) → **Detective evidence** (log/metric/test)
→ **Status** (Evidence / Partial / Claim only / Gap / Not in repo).

| Family | Enforcement examples | Detective examples |
|---|---|---|
| Authn / session | auth dependencies, middleware | auth failure logs, tests for 401 |
| Authz / tenant isolation | RLS, `tenant_id` filters | IDOR tests, access logs |
| Secrets handling | SecretStr, no hardcode, vault inject | gitleaks in CI, redaction tests |
| Encryption | TLS settings, field crypto | config tests |
| Input validation | Pydantic, allowlists | 422 tests |
| Logging & audit | structured logs, no secrets | detection rules draft, retention config |
| Vulnerability management | Dependabot/OSV in CI | workflow files |
| Change control | CODEOWNERS, required reviews in branch rulesets **as code** (if present), env promotion | workflow `paths` filters |
| AI acceptable use | deny lists, policy middleware | policy tests |
| AI human oversight | HITL gates | approval audit events |
| AI inventory / versions | central model config, AI-BOM | pin checks in CI |
| Privacy / retention / erasure | TTL jobs, delete APIs | erasure tests |
| Supplier / MCP pinning | pinned mcp.json, lockfiles | `mcp_config_audit` in CI |
| Backup / restore | backup cron IaC | restore runbook (often Not in repo) |

## 3. Drift patterns (claim vs code)

| Pattern | Example | CTRL severity hint |
|---|---|---|
| Claim only | SECURITY.md says "all PII encrypted at rest"; no field crypto or DB TDE config in repo | High if T1 data present |
| Stale claim | Policy says "we do not send prompts to third parties"; code calls hosted LLM with prompts | High |
| Enforcement without claim | Strong HITL in code but no AI policy naming oversight | Low / Info (doc gap) |
| Partial | Retention stated as 30 days; only one store has TTL | Medium |
| Test theatre | Test asserts policy string exists, not behaviour | Medium |
| Wrong layer | Privacy policy in marketing site only; backend has no erasure | High for privacy controls |

## 4. Evidence pack structure (for compliance-mapper)

Produce pointers an external auditor would ask for:

```
Control objective | Framework hint (name only) | Claim artefact | Enforcement file:line |
Detective file:line | Test file:line | Gaps | Owner role
```

Framework hints are **names** (e.g. "SOC 2 CC6.1", "ISO 27001 A.8.15", "AI RMF GOVERN") verified only
when the edition is known; otherwise use the control family name.

## 5. `CTRL-<NNN>` item format

```
### CTRL-<NNN>: <short title>
- **Severity:** High | Medium | Low | Info
- **Confidence:** Confirmed | Likely | Needs verification
- **Location:** policy path and/or code path:line
- **Category:** control family — CWE if a security defect; else governance evidence gap
- **Evidence class:** Observed | Inferred | Unverified
- **Claim → Enforcement:** <doc claim> → <missing or contradicting code>
- **Impact:** audit failure, false assurance, undetected control gap
- **Evidence:** short masked excerpts from policy and code
- **Fix:** align doc and code (implement control, or narrow the claim); add detective test
- **Verification:** test or config check that fails if the control regresses
```

**Severity:** High = security/privacy claim contradicted by production path, or critical control
family with neither enforcement nor detective evidence; Medium = partial enforcement or missing
detective evidence on a sensitive path; Low/Info = documentation-only gaps where code is strong.

If the gap is exploitable as a vulnerability, also ensure a `SEC-*` exists (owned by the right
auditor) and **cross-reference** it; do not replace security findings with `CTRL-`.

## 6. Ownership boundaries

| Topic | Owner |
|---|---|
| General docs quality, drift, audience readiness | `documentation-auditor` (`DOC-*`) |
| AI risk tiers, HITL design, GOVERN/MAP signals | `ai-risk-governance-auditor` (`AIGOV-*`) |
| AI component inventory | `ai-bom-inventory-builder` |
| Privacy inventory / erasure | `privacy-data-protection-auditor` |
| CI supply chain, CODEOWNERS as attack surface | `supply-chain-config-auditor` |
| Framework roll-up / risk register | `compliance-mapper` |

---
name: supply-chain-config-audit
description: Supply-chain and deployment-configuration security method - dependency pinning and lockfiles, known-vulnerable and typosquat packages, dependency confusion, EOL runtimes, Dockerfiles and .dockerignore, Kubernetes/Terraform/compose, CI/CD workflows (pull_request_target, fork secrets, unpinned actions, script injection, permissions), environment separation, hidden Unicode, and AI-tooling files (.claude, .mcp.json, CLAUDE.md, AGENTS.md, third-party skills). Preloaded by the supply-chain-config-auditor subagent; use directly for dependency, Docker, CI or AI-tooling-config security questions.
---

# Supply-chain and configuration audit (OWASP A02 + A03:2025)

References: `../python-ai-backend-security/references/python-sinks.md` ("Supply chain & build",
"Framework configuration"), `../python-ai-backend-security/references/skill-supply-chain.md`.
ML model artifacts are owned by `ai-model-supply-chain-audit`; fail-open config defaults by
`insecure-defaults-audit`; Dockerfiles, compose, Kubernetes and Terraform by `container-iac-audit` -
reference, do not duplicate. Supply-chain topics below also adapt skills 20-supply-chain-security and
02-vulnerability-scanner of github.com/Masriyan/Claude-Code-CyberSecurity-Skill (MIT, author Masriyan);
their optional registry lookups are not used (no network).

## Workflow
1. **Dependencies** - lockfile with hashes? `--extra-index-url` (dependency confusion)? VCS/branch installs?
   Unpinned or `>=` ranges in deployable services. Known CVEs from `security-reports/raw/pip-audit_*.json`,
   `osv.json`, `sbom.cdx.json`. **Prioritise** each CVE with: CVSS | EPSS (if present in scanner output)
   | CISA KEV (Y/N, if known) | Reachable (Y / N / Unknown - is the vulnerable function imported and
   called?) | Fixed version. EOL Python/framework versions.
2. **Typosquat and malicious-package indicators** - names one edit away from popular packages, hyphen/
   underscore swaps, homoglyphs; internal package names that also resolve on public PyPI (dependency
   confusion); vendored or local packages whose `setup.py`/build hooks run code at install, fetch URLs,
   decode base64, or read env tokens; obfuscated code in vendored dependencies.
   **Slopsquatting (AI-hallucinated packages):** code assistants and agents recommend packages that do not
   exist (studies of code models found roughly one in five recommended packages was non-existent), and
   attackers register those names. Flag dependencies that are absent from the lockfile, very generic or
   plausible-sounding compound names (`<lib>-utils`, `<framework>-<feature>-helper`), names that appear
   only in AI-tooling files (agent skills, `CLAUDE.md`, `.cursorrules`, prompt templates that tell an agent
   to `pip install`), and any agent/tool code path that installs packages at runtime from model output.
   Offline you cannot prove a name is new on PyPI: mark `Needs verification`, recommend checking package
   age, maintainer and download history, and an allowlist/proxy registry for agent-driven installs.
3. **Provenance** - SBOM present (CycloneDX/SPDX); build provenance (SLSA level), signing (Sigstore/cosign)
   for images and releases; OpenSSF Scorecard for critical dependencies (note only, no lookups).
4. **CI/CD** - `pull_request_target` with PR checkout, secrets to forks, actions not pinned to SHA,
   broad `permissions:`, `${{ github.event.* }}` in `run:` (script injection), artifacts with secrets,
   deploy-key scope; AI review workflows that run the PR's own `.claude/` config. Use `zizmor.json`.
5. **Environments** - dev/staging/prod separation, debug defaults, sample configs with real values.
6. **Hidden Unicode** - `security-reports/raw/hidden-unicode.txt`.
7. **AI-tooling config** (ignore this kit's own files) - other hooks, `apiKeyHelper`, MCP auto-enable,
   permission widening, agent instructions that execute commands or send data out -> Critical/High.
   Third-party skills/plugins/agents: apply skill-supply-chain.md and recommend `/skill-vet <path>`.
8. **Flow control as code (CICD-SEC-1)** - `CODEOWNERS` covering workflows, deploy config and security-
   sensitive paths; branch protection or rulesets committed in repo config (e.g. `.github/settings.yml`,
   rulesets JSON, Terraform `github_branch_protection`) requiring reviews and status checks; deploy jobs bound
   to `environment:` entries that have required reviewers; no workflow that deploys on `push` to `main`
   without review gates, and no bot/token able to push to `main` directly. Settings held only in the platform
   UI are not visible: mark `Needs verification`, never "clean".
9. **Third-party CI apps and webhooks (CICD-SEC-8)** - GitHub/GitLab apps, bots and webhooks referenced in
   repo (app config files, `.github/` app manifests, webhook URLs in CI, actions that take an app token) that
   hold write scopes (`contents`, `pull_requests`, `workflows`, `administration`) or receive secrets; flag
   unused or broadly scoped integrations; grants made in the org console = `Needs verification`.
10. **Self-hosted runners (CICD-SEC-7)** - `runs-on: self-hosted` (or custom labels): ephemeral/just-in-time
    runners vs persistent hosts, isolation per job (container/VM), no use on fork PRs or public repos, no
    long-lived cloud credentials on the runner host, runner groups restricted to the repos that need them.
11. **Native extensions** - detect C/C++/Cython (`.pyx`, `.pxd`), pyo3/maturin/Rust (`Cargo.toml`,
    `pyproject` `build-backend = "maturin"`), `setup.py` `Extension(...)`/`ext_modules`, `ctypes`/`cffi`
    call sites, and vendored `.so`/`.pyd`/`.dylib`/`.dll` files. These bring memory-safety weaknesses a Python
    review cannot see (CWE Top 25 2025: CWE-787 out-of-bounds write, CWE-416 use after free, CWE-125
    out-of-bounds read, CWE-120/121/122 buffer overflows, CWE-476 NULL pointer dereference). Route them to
    CVE scanning (pip-audit/OSV on the wheel's package and any bundled C library version) and to a native-code
    review (static analysis plus fuzzing/sanitizers by the owning team); record vendored binaries with no
    source or provenance as `SUPPLY` findings. Mark every native-extension item `Needs verification`; for
    `ctypes`/`cffi` call sites fed by attacker-controlled sizes or buffers, cite `appsec-python-audit`.

## OWASP Top 10 CI/CD Security Risks coverage
Verify item titles against the current OWASP project page before citing them. Status rule: **Covered** =
every workflow/pipeline file in repo checked with `file:line` evidence; **Partial** = some controls live in
platform settings or depend on another agent's result not yet in hand; **Human input needed** = only the
CI/SCM console or org admin can answer. Cite owning agents' finding IDs; do not file duplicates.

| Item | Owning agent(s) | What this skill checks | Status rule |
|---|---|---|---|
| CICD-SEC-1 Insufficient Flow Control Mechanisms | supply-chain-config-auditor | Workflow step 8: CODEOWNERS, committed branch protection/rulesets, required reviewers on deploy environments, no direct-to-main deploys | Covered when rules are in repo config; Partial/Human input needed when only in platform UI |
| CICD-SEC-2 Inadequate Identity and Access Management | supply-chain-config-auditor, identity-access-auditor | Deploy keys, bot accounts, PAT usage in workflows, per-pipeline identities (names only) | Partial from repo; Human input needed for org membership, stale users and SCM role assignments |
| CICD-SEC-3 Dependency Chain Abuse | supply-chain-config-auditor | Workflow steps 1-3: pins, hashes, dependency confusion, typosquat/slopsquat, provenance | Covered when every manifest and lockfile is reviewed |
| CICD-SEC-4 Poisoned Pipeline Execution | supply-chain-config-auditor | Privileged triggers with PR checkout, `${{ }}` script injection, PR-controlled build files (Makefile, scripts, `.claude/`) executed with secrets | Covered when every workflow trigger and `run:` is reviewed |
| CICD-SEC-5 Insufficient PBAC (Pipeline-Based Access Controls) | supply-chain-config-auditor, container-iac-auditor | `permissions:` per job, secrets scoped per environment/job, OIDC trust-policy subject conditions (cite IaC) | Covered when every job's permissions are explicit; Partial if trust policy is outside repo |
| CICD-SEC-6 Insufficient Credential Hygiene | secrets-credential-auditor, supply-chain-config-auditor | Secrets echoed/`set -x`, `persist-credentials`, long-lived cloud keys vs OIDC, secrets in artifacts or cache | Covered for workflow files; Partial unless the secrets result is cited for INV-01 in CI files |
| CICD-SEC-7 Insecure System Configuration | supply-chain-config-auditor, container-iac-auditor | Workflow step 10: self-hosted runner isolation/ephemerality, runner groups, build images | Partial from repo; Human input needed for runner host hardening and CI server versions |
| CICD-SEC-8 Ungoverned Usage of 3rd Party Services | supply-chain-config-auditor | Workflow step 9: third-party apps/webhooks with write scopes or secrets; third-party actions pinned to SHA | Partial from repo; Human input needed for console-installed apps |
| CICD-SEC-9 Improper Artifact Integrity Validation | supply-chain-config-auditor, container-iac-auditor | Signing/attestation (Sigstore/cosign, SLSA provenance), artifacts verified before deploy, image digests not tags | Covered when the build-to-deploy path is in repo |
| CICD-SEC-10 Insufficient Logging and Visibility | logging-detection-auditor | Notes only whether CI audit logs/alerting are referenced; defers to the owner | Human input needed (SCM/CI audit log settings); Partial when logging-detection-auditor result is cited |

## GitHub Actions hardening details
- Core insight: `${{ }}` is expanded into the script **before** the shell runs, so untrusted fields
  (issue/PR title and body, `head_ref`, comment body, commit messages, review body) inside `run:`,
  `github-script` or action inputs are code-injection sinks - pass them via `env:` and quote.
- Privileged triggers: `pull_request_target`, `workflow_run`, `issue_comment`, `issues`. Checking out and
  running fork code under them is **Critical**. Safe split: unprivileged `pull_request` workflow produces
  artifacts; a privileged `workflow_run` only consumes results. A plain fork `pull_request` running
  untrusted code is not by itself a finding (read-only token, no secrets).
- `permissions:` - missing block or `write-all` is a finding; prefer `permissions: {}` at top level and
  minimal per-job grants; OIDC instead of long-lived cloud secrets.
- Third-party actions pinned to a full 40-character SHA with the version in a comment; `@main`/`@master` = High.
- Secrets: no `echo`/`set -x` of secrets; random-delimiter heredocs for `GITHUB_ENV`/`GITHUB_OUTPUT`;
  `persist-credentials: false` where untrusted code runs; no self-hosted runners for public-repo PRs.
- AI review workflows (including this kit's) must not run the PR branch's own `.claude/` config with secrets.

## Platform security controls (report missing ones as `CONF` Low/Info with the fix)
- Secret scanning with push protection enabled; custom patterns for internal token formats.
- Dependabot (or equivalent) `.github/dependabot.yml` covering every ecosystem directory, security updates
  enabled, grouped updates, cooldowns for major versions.
- Code scanning (CodeQL `security-extended` for `python`, or Semgrep) on pull requests and a weekly
  schedule with `security-events: write, contents: read` only.

(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: github-actions-hardening, secret-scanning, dependabot, codeql.)

## Common false positives
Dev-only dependencies with CVEs in unreachable code (rate Low/Info, say why); `pull_request` workflows
that skip forks; base images pinned by tag in local-only compose files.

## Output contract
1. Files reviewed / areas not reviewed.
2. OWASP Top 10 CI/CD Security Risks coverage table: `ID | item | owning agent(s) | status (Covered / Partial / Human input needed) | evidence | finding IDs`.
3. Native-extension inventory (module | kind: C/Cython/Rust/ctypes/cffi/vendored binary | file | routed to CVE scan / native review), all `Needs verification`.
4. Findings in CLAUDE.md §6 format, areas `SUPPLY` and `CONF`, numbered from 001 per area.
5. Clean checks.

## Self-check before returning
Every CVE finding states the vulnerable function and whether the code reaches it (or `Needs verification`).

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

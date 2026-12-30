---
name: container-iac-audit
description: Static review of how a Python AI backend is packaged and deployed - Dockerfiles and .dockerignore, docker-compose, Kubernetes manifests and Helm charts (securityContext, RBAC, NetworkPolicy, secrets, service accounts, resource limits, GPU/model-serving pods), Terraform/CloudFormation for the service's cloud resources (public buckets and databases, open security groups, broad IAM, IMDSv1, unencrypted storage, logging off), and model-serving specifics (model volume write access, inference endpoints exposed). Preloaded by the container-iac-auditor subagent. Files only - no aws/az/gcloud/kubectl calls.
---

# Container and infrastructure-as-code audit

Topics adapted from skills 10-cloud-security and 02-vulnerability-scanner in
github.com/Masriyan/Claude-Code-CyberSecurity-Skill (MIT, author Masriyan), limited to files in the
repository: no cloud CLI, kubectl, docker-bench or kube-bench runs (CLAUDE.md §3 rules 7 and 11).
Map to CIS Docker / Kubernetes / AWS-Azure-GCP Foundations benchmarks by control name. Use
`security-reports/raw/{hadolint.json,checkov*.json,trivy*.json}` if the scanners produced them.

## Workflow
1. **Inventory** - `Dockerfile*`, `.dockerignore`, `docker-compose*.yml`, `k8s/`, `charts/`, `helm/`,
   `kustomization.yaml`, `*.tf`, `*.tfvars` (path only - never open; secret file), CloudFormation/CDK, serverless configs.
2. **Dockerfile** - base image pinned by digest; minimal/distroless; multi-stage; non-root `USER`;
   no secrets in `ARG`/`ENV`/`RUN` or copied files; `COPY` not `ADD` for local files; no `COPY . .` without
   a `.dockerignore` excluding `.env`, `.git`, keys, `security-reports/`; model weights downloaded with a
   checksum; `HEALTHCHECK` that does not leak; package manager caches cleaned; build tools and compilers absent from the final stage; `COPY --chown` with
   restrictive permissions instead of a later `chmod -R`; layers ordered by change frequency (multi-stage-dockerfile,
   github/awesome-copilot, MIT).
3. **Compose** - published ports bound to 127.0.0.1 for internal services (DB, Redis, vector DB, model
   server); secrets via `secrets:`/env files outside git; no `privileged`, no Docker socket mounts.
4. **Kubernetes / Helm** - `runAsNonRoot`, `readOnlyRootFilesystem`, `allowPrivilegeEscalation: false`,
   capabilities drop ALL, `seccompProfile: RuntimeDefault`, no `hostNetwork/hostPID/hostPath`,
   `automountServiceAccountToken: false` unless needed, least-privilege RBAC (no wildcard verbs, no
   cluster-admin), NetworkPolicy default-deny with egress allowlist (blocks 169.254.169.254 for SSRF
   defence), resource requests/limits (GPU pods too), secrets from an external store not plain manifests,
   images pinned by digest, ingress TLS.
5. **Cloud IaC** - storage not public and encrypted; databases/vector stores not publicly reachable;
   security groups without 0.0.0.0/0 on admin/DB ports; IAM least privilege (no `*:*`), workload identity
   instead of static keys; IMDSv2 required; audit logging (CloudTrail/Activity Log) on; state backend
   encrypted and access-controlled; LLM provider keys in a secrets manager.
6. **Model serving** - who can write the model volume/bucket (write = code execution for pickle formats);
   inference endpoints not exposed without auth; GPU nodes isolated.

## Common false positives
Root user in a build stage that is not the final stage; `latest` tags in local-only dev compose files
(Low); permissive NetworkPolicy in a namespace where a default-deny policy exists elsewhere in the repo.

## Output contract
1. Files reviewed / areas not reviewed.
2. Findings in CLAUDE.md §6 format, area `CONF` (secrets in images/manifests: `CRED`), each stating
   misconfiguration -> reachable identity or data -> blast radius, with the exact file fix.
3. Clean checks.

## Self-check before returning
No cloud or cluster command was run; every finding points at a file line, not at a live resource.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

---
description: Security review of the whole AI surface - prompts, LLM calls, RAG, model output handling, agents and tool calling, MCP servers and clients (tool poisoning, permissions, credentials), gateways, inference servers, ML privacy, AI-BOM, governance signals, guardrails and an authorized red-team test plan
argument-hint: "[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /llm-audit

- **Purpose:** Security review of the whole AI surface - prompts, LLM calls, RAG, model output handling, agents and tool calling, MCP servers and clients (tool poisoning, permissions, credentials), gateways, inference servers, ML privacy, AI-BOM, governance signals, guardrails and an authorized red-team test plan
- **Arguments:** `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `recon-mapper`, `llm-prompt-security-auditor`, `secrets-credential-auditor`, `mcp-tool-auditor`, `ai-model-supply-chain-auditor`, `agentic-ai-security-auditor`, `rag-pipeline-security-auditor`, `model-serving-security-auditor`, `llm-gateway-auditor`, `embedding-cache-auditor`, `ml-privacy-attack-auditor`, `ai-output-safety-reviewer`, `privacy-data-protection-auditor`, `ai-bom-inventory-builder`, `ai-risk-governance-auditor`, `tool-agent-hygiene-reviewer`, `ai-redteam-test-designer`, `finding-verifier`
- **Writes:** `LLM_SECURITY_REPORT.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Scope: `$ARGUMENTS` (empty = whole repo).

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: run only the AI agents whose surface the diff touches (prompts, LLM calls, tools, RAG, agent graphs, model loading); list the others as skipped with the reason.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. `mkdir -p security-reports/findings`. If `security-reports/00-recon.md` does not exist, invoke
   **recon-mapper** first (AI surface section is required) and save it.
2. Invoke **llm-prompt-security-auditor** with the recon AI-surface section. Save to
   `security-reports/findings/llm.md`.
3. Also check INV-05 (no secrets in LLM context) by invoking **secrets-credential-auditor**
   limited to INV-05, INV-06 and INV-07; append to the same file.
   If recon found MCP servers or clients, `.mcp.json`, or agent tool definitions, invoke **mcp-tool-auditor**
   and save to `security-reports/findings/mcp.md` (tool poisoning, rug pulls, unpinned servers, env/credential
   inheritance, token passthrough, per-user authorization, approval for high-impact tools).
   If recon found model, embedding, adapter or dataset loading (or model files), also invoke
   **ai-model-supply-chain-auditor** and save to `security-reports/findings/ai-supply.md`.
   Based on recon, also invoke in parallel (skip each with a reason when its surface is absent):
   **agentic-ai-security-auditor** → `findings/agentic.md`, **rag-pipeline-security-auditor** → `findings/rag.md`,
   **model-serving-security-auditor** → `findings/serving.md`, **llm-gateway-auditor** → `findings/gateway.md`,
   **embedding-cache-auditor** → `findings/embed-cache.md`, **ml-privacy-attack-auditor** → `findings/ml-privacy.md`, **ai-output-safety-reviewer** → `findings/ai-safety.md`
   (misinformation, high-stakes gating, fail-safe, fairness, transparency), **privacy-data-protection-auditor** → `findings/privacy.md`,
   **ai-bom-inventory-builder** → `ai-bom.md` + `ai-bom.cdx.json`, **ai-risk-governance-auditor** →
   `findings/ai-governance.md` (`AIGOV-` GOVERN/MAP signals), **tool-agent-hygiene-reviewer** → `quality-gate/tools.md`
   (tool descriptions, dead/unregistered tools, unused agents and MCP servers; its security signals go to the MCP/agentic findings). Then **ai-redteam-test-designer** (with the IDs
   above) → `security-reports/ai-redteam/` (guardrail review + authorized test plan, never executed).
4. Invoke **finding-verifier**; apply verdicts.
5. Write `security-reports/LLM_SECURITY_REPORT.md`: per-LLM-call table (prompt sources, tools,
   output sinks, worst-case-under-injection), the OWASP LLM Top 10 (2025) coverage table, the guardrail
   layer matrix, the model inventory (if any), verified findings with their evidence class, prioritised
   fixes, and the agent inventory and ASI01-ASI10 coverage (if agentic ran), the RAG
   pipeline map (if rag ran), the MCP inventory (if mcp ran: server/tool | client or server | transport | version pinned | credentials
   held (names) | identity used to act | high-impact actions | approval required?), the AI-BOM summary, the AI governance summary (`AIGOV-` from
   `findings/ai-governance.md` when present), the authorized dynamic test plan from `ai-redteam/` (written for the team to run in a test environment
   under written authorization; this command never runs it).
6. Self-check with `python3 security/scripts/redact.py --check` and summarise in chat.

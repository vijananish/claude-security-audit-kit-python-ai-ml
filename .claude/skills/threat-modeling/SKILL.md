---
name: threat-modeling
description: Architecture threat-modelling method for a Python AI backend - system context, Mermaid data-flow diagram with trust boundaries, assets, threat actors, STRIDE plus LLM/agentic threats per boundary (prompt injection, tool misuse, data exfiltration via output, memory poisoning, model supply chain, cost abuse), existing controls verified in code, likelihood x impact, top risks with code locations, and an incremental mode that compares against the previous model (new / resolved / still present, STRIDE heatmap). Preloaded by the threat-modeler subagent; used by /threat-model.
---

# Threat modelling (STRIDE + AI/agentic)

Topics adapted from the threat-model-analyst skill in github.com/github/awesome-copilot (MIT, (c) GitHub)
and the kit's own recon. References: `../python-ai-backend-security/references/llm-mcp-security.md`
(AI threats), `../python-ai-backend-security/references/ai-model-supply-chain.md`,
`../python-ai-backend-security/references/credential-containment.md` (credential assets).

## Inputs
`security-reports/00-recon.md` (required), scope, and optionally the previous `security-reports/THREAT_MODEL.md`
and `security-reports/findings.json` (incremental mode).

## Workflow
1. **Context** - purpose, users, deployment, external dependencies (from recon; verify key facts in code).
2. **Data-flow diagram** - Mermaid flowchart: processes, data stores, external entities, data flows,
   trust boundaries (internet/API, API/LLM provider, LLM/tools/MCP, app/data stores, tenant/tenant,
   CI/CD/build, developer workstation/AI-tooling).
3. **Assets** - credentials (by NAME), user and tenant data by sensitivity tier, money/credit operations,
   actions with real-world effect (email, payments, deletes, deploys), models and prompts, availability/budget.
4. **Threat actors** - anonymous user, authenticated user, malicious tenant, poisoned document/web content
   (indirect injection), compromised MCP server or dependency, malicious model artifact, insider,
   compromised developer workstation or AI-tooling config.
5. **Threats per boundary** - STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, Denial of
   service, Elevation of privilege) plus AI/agentic: prompt injection (direct/indirect), tool misuse and
   confused deputy, exfiltration via rendered output, memory/context poisoning, model/data supply chain,
   unbounded consumption.
6. **Verify before flagging** - for each threat, look for the control in code (`file:line`); classify
   Mitigated / Partially mitigated / Unmitigated / Unknown. A threat with an existing confirmed finding
   cites the finding ID instead of restating it.
7. **Rate** likelihood (1-5) x impact (1-5); map to CWE and OWASP Top 10:2025 / LLM Top 10 / ASI where
   it fits (optional CVSS 4.0 vector for unmitigated High risks).
8. **Top 10 risks** with recommended controls, each linked to the code location where the control belongs.
9. **Agentic systems: add a MAESTRO pass** (CSA MAESTRO, Multi-Agent Environment, Security, Threat, Risk
   and Outcome) when recon shows agents, tool-calling, MCP or multi-agent flows. Place every component
   on one of seven layers - L1 Foundation models, L2 Data operations (RAG, vector stores, memory),
   L3 Agent frameworks, L4 Deployment and infrastructure, L5 Evaluation and observability, L6 Security
   and compliance, L7 Agent ecosystem (other agents, A2A, marketplaces, users) - and enumerate threats per
   layer **and across layers** (e.g. a poisoned L2 document hijacks an L3 agent that calls an L4 tool with
   cloud credentials). Map agent threats to OWASP Agentic Top 10 (ASI01 Agent Goal Hijack ... ASI10 Rogue
   Agents) and MITRE ATLAS tactic names. Keep STRIDE as the per-boundary lens; MAESTRO adds the layer and
   cross-layer view. Add a `layer` column to the threat table for agentic threats. Verify layer names
   against the current CSA publication when the team relies on them formally.
10. **Incremental mode** (previous model exists) - label each threat New / Still present / Resolved
   (with evidence of the fix) / Changed severity; add a STRIDE x boundary heatmap of counts and a
   "what changed in the architecture" section (new routes, tools, MCP servers, data stores, models).

## Output contract
`THREAT_MODEL.md` body: context; Mermaid DFD; assets; actors; per-boundary threat table
(`ID | boundary | category | threat | control (file:line) | status | L | I | risk | finding ID`), where ID is
`TM-<NNN>` (stable across incremental runs; a threat keeps its ID); an Unmitigated or Partially mitigated
threat with no finding ID is fixable with `/fix TM-<NNN>` (add the missing control);
STRIDE heatmap; MAESTRO layer table (agentic systems only); top 10 risks and controls; changes since the previous model (incremental mode);
assumptions and open questions; limitations.

## Self-check before returning
Every "Mitigated" cites a `file:line`; every trust boundary in the diagram appears in the threat table;
no credential value or internal hostname appears.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

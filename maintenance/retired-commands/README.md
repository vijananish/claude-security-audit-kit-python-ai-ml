# Retired commands

Removed because another command already covered them (kept here for reference; not installed).

| Retired | Use instead |
|---|---|
| `/mcp-audit` | `/llm-audit` (now also runs `mcp-tool-auditor` and checks INV-06), or `/run-agents mcp` |
| `/ai-governance` | `/run-agents ai-gov`; also part of `/security-audit`, `/llm-audit`, `/compliance-map` |
| `/control-evidence` | `/run-agents controls`; also part of `/security-audit`, `/compliance-map` |
| `/quality-review` | `/quality-gate` (the `quality` lens, on by default), `/quality-gate lenses=quality`, or `/run-agents quality` |
| `/security-fix` | `/fix <ID>`: same plan, approval and test-first flow, now for every item type (SEC, API, CQ, QA, OPT, AISAFE, code side of AIGOV/CTRL; DOC via the /docs-fix steps) |

# References — sources behind the kit's agents and skills

The single source of truth for every external link the kit's documents cite. Other documents
([`UNDERSTANDING.md`](UNDERSTANDING.md), [`ARCHITECTURE.md`](ARCHITECTURE.md),
[`GLOSSARY.md`](GLOSSARY.md), [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md),
[`README.md`](../README.md), [`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md), [`COMMANDS.md`](../COMMANDS.md),
[`CLAUDE.md`](../CLAUDE.md))
may only link to URLs listed here; `python3 maintenance/check_references.py` enforces that and flags
stale entries.

Supports the kit's **51 agents · 54 skills · 18 commands**.

**How to maintain**
- Add a row here first, then cite it elsewhere. Keep the `ID` stable; change the URL in one place.
- `Verified` is the date a person (or a fetch) last confirmed the page resolves and matches the title.
  Entries older than 180 days are reported as stale by the checker; re-verify and bump the date.
- Prefer primary sources (standards bodies, the paper, the vendor advisory). Vendor blogs are allowed only
  for incident write-ups and are marked `secondary`.
- Agents run **offline** during audits: skills cite these sources by name and say "verify against the
  vendor advisory" for anything version-specific. This file is for humans and for maintaining the kit.
- `maintenance/check_references.py --online` checks every URL over the network. Run it yourself or in CI,
  never from an audit session (CLAUDE.md §3 rule 7).

Status: `ok` = resolved and matched · `redirect-fixed` = URL updated to the canonical location ·
`partial` = resolved but content could only be partly confirmed (see note).

## Application and API security
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| owasp-top10-2025 | OWASP Top 10:2025 | https://top10.owasp.org/2025/ | appsec-python-auditor, identity-access-auditor, insecure-defaults-auditor, all SEC findings (CLAUDE.md §1) | 2026-11-27 | redirect-fixed |
| owasp-asvs-5 | OWASP Application Security Verification Standard 5.0 | https://asvs.owasp.org/ | compliance-mapper, appsec-python-auditor, identity-access-auditor | 2026-11-27 | redirect-fixed |
| owasp-api6-2023 | OWASP API6:2023 Unrestricted Access to Sensitive Business Flows | https://api-security.owasp.org/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows | business-logic-abuse-auditor, api-surface-analyzer | 2026-11-27 | redirect-fixed |
| owasp-api-top10-2023 | OWASP API Security Top 10 2023 | https://api-security.owasp.org/editions/2023/en/0x11-t10 | api-surface-analyzer, identity-access-auditor, business-logic-abuse-auditor | 2026-11-27 | ok (gap search) |
| owasp-nhi-top10-2025 | OWASP Non-Human Identities Top 10 (2025) | https://owasp.org/www-project-non-human-identities-top-10/2025/ | identity-access-auditor | 2026-11-27 | ok (gap search) |
| owasp-cicd-top10 | OWASP Top 10 CI/CD Security Risks | https://owasp.org/projects/top-10-cicd-security-risks | supply-chain-config-auditor | 2026-11-27 | ok (gap search) |
| cwe-top25-2025 | 2025 CWE Top 25 Most Dangerous Software Weaknesses | https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html | appsec-python-auditor, supply-chain-config-auditor (native extensions) | 2026-11-27 | ok (gap search) |
| rfc8693 | RFC 8693: OAuth 2.0 Token Exchange | https://www.rfc-editor.org/rfc/rfc8693 | identity-access-auditor, agentic-ai-security-auditor | 2026-11-27 | ok |

## LLM, agentic and MCP security
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| owasp-llm-top10-2025 | OWASP Top 10 for LLM Applications 2025 | https://genai.owasp.org/llm-top-10/ | llm-prompt-security-auditor, rag-pipeline-security-auditor, ai-redteam-test-designer | 2026-11-27 | ok |
| owasp-agentic-top10-2026 | OWASP Top 10 for Agentic Applications for 2026 | https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ | agentic-ai-security-auditor, mcp-tool-auditor, ai-redteam-test-designer, threat-modeler | 2026-11-27 | ok |
| owasp-llm-top10-2026 | OWASP GenAI LLM Top 10 2026 (resource page; IDs renumbered vs 2025 — see llm-mcp-security.md §16) | https://genai.owasp.org/home/resources/owasp-genai-llm-top-10-2026/ | llm-prompt-security-auditor, ai-output-safety-reviewer, all LLM-area findings | 2026-11-27 | ok (gap search) |
| owasp-llm-2026-announcement | OWASP GenAI: 2026 Top 10 for LLM Applications and Agent Control Standard announced | https://genai.owasp.org/2026/09/01/owasp-genai-security-project-unveils-2026-top-10-for-llm-applications-new-agent-control-standard-and-sponsors-as-community-tops-30000-members/ | agentic-ai-security-auditor (provisional ACS→ASI map in `agentic-threats.md` §17; normative ACS IDs pending publication), ai-risk-governance-auditor | 2026-11-27 | partial (ACS catalogue not yet published) |
| csa-llm-2026-changes | CSA — The OWASP Top 10 for LLM Applications 2026: what changed (secondary; used for the 2025↔2026 crosswalk) | https://cloudsecurityalliance.org/articles/the-owasp-top-10-for-llm-applications-2026-what-changed-and-why-it-matters | llm-mcp-security.md §16 | 2026-11-27 | ok (gap search) |
| owasp-mcp-top10 | OWASP MCP Top 10 (2025, beta) | https://owasp.org/www-project-mcp-top-10/ | mcp-tool-auditor | 2026-11-27 | ok (gap search) |
| mitre-atlas-data-2026-07 | MITRE ATLAS data release 2026.07 (16 tactics) | https://atlas.mitre.org/atlas-data/dist/v6/ATLAS-2026.07.yaml | attack-chain-analyst, ai-redteam-test-designer | 2026-11-27 | ok (gap search) |
| mitre-atlas | MITRE ATLAS | https://atlas.mitre.org/ | agentic-ai-security-auditor, attack-chain-analyst, ai-redteam-test-designer, threat-modeler | 2026-11-27 | partial (JavaScript-rendered page; title confirmed only) |
| mcp-security-best-practices | Model Context Protocol — Security Best Practices | https://modelcontextprotocol.io/specification/latest/basic/security_best_practices | mcp-tool-auditor, tool-agent-hygiene-reviewer | 2026-11-27 | ok |
| csa-maestro | CSA — Agentic AI Threat Modeling Framework: MAESTRO | https://cloudsecurityalliance.org/blog/2025/02/06/agentic-ai-threat-modeling-framework-maestro | threat-modeler, agentic-ai-security-auditor | 2026-11-27 | ok |
| csa-a2a-maestro | CSA — Threat Modeling Google's A2A Protocol with the MAESTRO Framework | https://cloudsecurityalliance.org/blog/2025/04/30/threat-modeling-google-s-a2a-protocol-with-the-maestro-framework | agentic-ai-security-auditor | 2026-11-27 | ok |
| csa-agentic-redteam | CSA — Agentic AI Red Teaming Guide | https://cloudsecurityalliance.org/artifacts/agentic-ai-red-teaming-guide | ai-redteam-test-designer | 2026-11-27 | ok |
| a2a-agent-cards | We Have All the Cards: Securing Agent Cards at the Operational Trust Boundary of the Agent2Agent Protocol (arXiv 2611.18887) | https://arxiv.org/abs/2611.18887 | agentic-ai-security-auditor | 2026-11-27 | ok |

## Adversarial ML, RAG and model privacy
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| nist-ai-100-2-e2025 | NIST AI 100-2 E2025 — Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations | https://csrc.nist.gov/pubs/ai/100/2/e2025/final | ml-privacy-attack-auditor, mlops-platform-security-auditor, ai-redteam-test-designer | 2026-11-27 | ok |
| poisonedrag | PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation of Large Language Models | https://arxiv.org/abs/2402.07867 | rag-pipeline-security-auditor | 2026-11-27 | ok |
| vec2text | Text Embeddings Reveal (Almost) As Much As Text | https://arxiv.org/abs/2310.06816 | rag-pipeline-security-auditor, ml-privacy-attack-auditor | 2026-11-27 | ok |
| carlini-extraction | Extracting Training Data from Large Language Models | https://arxiv.org/abs/2012.07805 | ml-privacy-attack-auditor | 2026-11-27 | ok |
| mia-targeted-extraction | On the Effectiveness of Membership Inference in Targeted Data Extraction from Large Language Models | https://arxiv.org/abs/2512.13352 | ml-privacy-attack-auditor | 2026-11-27 | ok |

## AI governance, inventory and risk
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| nist-ai-rmf | NIST AI Risk Management Framework | https://www.nist.gov/itl/ai-risk-management-framework | compliance-mapper, ai-bom-inventory-builder, ai-risk-governance-auditor | 2026-11-27 | ok |
| nist-ai-600-1 | NIST AI 600-1 — Generative AI Profile | https://doi.org/10.6028/NIST.AI.600-1 | compliance-mapper, ai-bom-inventory-builder, ai-risk-governance-auditor | 2026-11-27 | partial (DOI from the NIST AI RMF page; PDF text not extractable) |
| owasp-aisvs | OWASP Artificial Intelligence Security Verification Standard (AISVS) | https://github.com/OWASP/AISVS | ai-bom-inventory-builder, compliance-mapper, ai-risk-governance-auditor | 2026-11-27 | ok |
| iso-42001 | ISO/IEC 42001 — AI management system | https://www.iso.org/standard/81230.html | compliance-mapper, ai-risk-governance-auditor, OVERVIEW_FOR_MANAGEMENT.md | 2026-11-27 | ok (landing page) |
| eu-ai-act | EU Artificial Intelligence Act (overview) | https://artificialintelligenceact.eu/ | compliance-mapper, ai-risk-governance-auditor, ai-output-safety-reviewer, OVERVIEW_FOR_MANAGEMENT.md | 2026-11-27 | ok (secondary overview site; prefer EUR-Lex for normative text) |
| cyclonedx-mlbom | CycloneDX — Machine Learning Bill of Materials (ML-BOM) | https://cyclonedx.org/capabilities/mlbom/ | ai-bom-inventory-builder | 2026-11-27 | ok |
| ecma-424 | ECMA-424 — CycloneDX Bill of Materials specification | https://ecma-international.org/publications-and-standards/standards/ecma-424/ | ai-bom-inventory-builder | 2026-11-27 | ok |

## Classic compliance frameworks (decision support for compliance-mapper)
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| nist-csf-2 | NIST Cybersecurity Framework 2.0 | https://www.nist.gov/cyberframework | compliance-mapper, OVERVIEW_FOR_MANAGEMENT.md | 2026-11-27 | ok |
| iso-27001 | ISO/IEC 27001 — Information security management | https://www.iso.org/standard/27001.html | compliance-mapper, policy-control-evidence-auditor, OVERVIEW_FOR_MANAGEMENT.md | 2026-11-27 | ok (landing page) |
| cis-controls-v8 | CIS Controls Version 8 | https://www.cisecurity.org/controls/v8 | compliance-mapper, OVERVIEW_FOR_MANAGEMENT.md | 2026-11-27 | ok |

## ML platforms, inference servers and supply chain
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| jfrog-mloops | From MLOps to MLOops: Exposing the Attack Surface of Machine Learning Platforms (secondary) | https://jfrog.com/blog/from-mlops-to-mloops-exposing-the-attack-surface-of-machine-learning-platforms/ | mlops-platform-security-auditor | 2026-11-27 | ok |
| nvd-cve-2023-48022 | NVD — CVE-2023-48022 (Ray, "ShadowRay"; vendor-disputed) | https://nvd.nist.gov/vuln/detail/CVE-2023-48022 | mlops-platform-security-auditor, model-serving-security-auditor | 2026-11-27 | partial (JavaScript-rendered page; CVE ID not confirmed from page text) |
| wiz-triton-chain | Breaking NVIDIA Triton: CVE-2025-23319 — A Vulnerability Chain Leading to AI Server Takeover (secondary) | https://www.wiz.io/blog/nvidia-triton-cve-2025-23319-vuln-chain-to-ai-server | model-serving-security-auditor | 2026-11-27 | ok |
| package-hallucination | We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs | https://arxiv.org/abs/2406.10279 | supply-chain-config-auditor (slopsquatting) | 2026-11-27 | ok |

## Red-team tooling (named in test plans; never run by the kit)
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| garak | garak — LLM vulnerability scanner (NVIDIA) | https://github.com/NVIDIA/garak | ai-redteam-test-designer | 2026-11-27 | ok |
| pyrit | PyRIT — Python Risk Identification Tool for generative AI | https://github.com/microsoft/PyRIT | ai-redteam-test-designer | 2026-11-27 | redirect-fixed (Azure/PyRIT is archived; moved to microsoft/PyRIT) |
| promptfoo-redteam | promptfoo — LLM red teaming guide | https://www.promptfoo.dev/docs/red-team/ | ai-redteam-test-designer | 2026-11-27 | ok |

## Code quality
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| iso-25010-2023 | ISO/IEC 25010:2023 — Product quality model (adds Safety) | https://www.iso.org/standard/78176.html | ai-output-safety-reviewer, code-metrics-analyzer | 2026-11-27 | partial (ISO page confirmed; sub-characteristic names to verify against the standard) |
| sonarqube-qualities | SonarQube Server — Software qualities | https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/software-qualities | code-metrics-analyzer | 2026-11-27 | ok (gap search) |
| sonarqube-metrics | SonarQube — Understanding measures and metrics (ratings, quality gate) | https://docs.sonarsource.com/sonarqube-server/latest/user-guide/code-metrics/metrics-definition/ | code-metrics-analyzer, reliability-bug-analyzer, maintainability-smell-analyzer | 2026-11-27 | ok |

## Kit provenance and Claude Code tooling (pre-existing README links)
Registered as found; not yet verified (`-`). Verify, then set the date.
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| claude-code | Claude Code | https://code.claude.com | README.md | - | unverified |
| claude-code-sandboxing | Claude Code — Sandboxing | https://code.claude.com/docs/en/sandboxing | README.md | - | unverified |
| claude-code-owasp | agamm/claude-code-owasp (prior art) | https://github.com/agamm/claude-code-owasp | README.md | - | unverified |
| awesome-claude-code-security | efij/awesome-claude-code-security (prior art) | https://github.com/efij/awesome-claude-code-security | README.md | - | unverified |
| anthropic-cybersecurity-skills | mukul975/Anthropic-Cybersecurity-Skills (prior art) | https://github.com/mukul975/Anthropic-Cybersecurity-Skills | README.md | - | unverified |
| claude-code-optimizer | t0dorakis/claude-code-optimizer (prior art for /code-optimize) | https://github.com/t0dorakis/claude-code-optimizer | README.md, code-structure-optimizer | - | unverified |

## Open follow-ups
- **Done 2026-11-27:** the 2026 LLM Top 10 renumbered 8 of 10 IDs. Every ID in the kit is now written with its edition
  (`LLM05:2025`, `LLM10:2026`); crosswalk in `llm-mcp-security.md` §16. Re-check the crosswalk against the official list.
- **Done 2026-11-27 (provisional):** OWASP **Agent Control Standard** announced 2026-09-01 — themes mapped to ASI01–ASI10
  and `ai-risk-governance-auditor` in `agentic-threats.md` §17. Replace with normative ACS control IDs when published.
- Re-verify the `partial` rows with a browser (MITRE ATLAS page, NVD CVE page, NIST AI 600-1 PDF, ISO 25010 sub-characteristics).
- SOC 2 Trust Services Criteria: cited by name in compliance/policy agents; add a primary AICPA URL when a stable public link is chosen.

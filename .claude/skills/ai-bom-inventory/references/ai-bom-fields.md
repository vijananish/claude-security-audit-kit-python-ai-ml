# AI-BOM fields, ML-BOM mapping and gap catalogue

Reference for the `ai-bom-inventory` skill. Offline only: every value comes from a file in the repository
or is written as "Unknown - verify" / "Not documented". Never a secret value, never a prompt body.

## Contents
1. Background (what an AI-BOM is, standards)
2. Component types and inventory fields
3. Pin classes
4. CycloneDX 1.6-style ML-BOM skeleton (and SPDX 3.0 mapping)
5. Data categories
6. Gap catalogue (AIBOM-GAP vs SEC)
7. Compliance hand-off signals

## 1. Background
- An **AI-BOM** extends an SBOM to models, datasets, fine-tuning data and their dependencies, plus the
  services, tools and controls around them.
- **CycloneDX** (standardised as **ECMA-424**) supports ML-BOM: component type `machine-learning-model`,
  `data` components, and a `modelCard` (model parameters, quantitative analysis, considerations).
  The kit emits a CycloneDX **1.6-style** skeleton.
- **SPDX 3.0** has an **AI profile** and a **Dataset profile**; map fields there if the team uses SPDX.
- **OWASP AISVS** (AI Security Verification Standard) includes a control that each model artifact should
  have a machine-readable AI BOM covering datasets, weights and licences, in SPDX or CycloneDX.
- **NIST AI 600-1** is the Generative AI Profile of the NIST AI RMF; inventory work supports the MAP function.

## 2. Component types and inventory fields
| Inventory type | CycloneDX `type` | Examples |
|---|---|---|
| `hosted-model` | `machine-learning-model` (+ `service` for the provider endpoint) | Anthropic/OpenAI/Azure OpenAI/Bedrock/Vertex/Gemini/Mistral/Cohere models, LiteLLM `provider/model` strings |
| `self-hosted-model` | `machine-learning-model` | HF repo IDs, local `*.safetensors`/`*.gguf`/`*.onnx`, vLLM/Ollama/TGI/llama.cpp served models |
| `adapter` | `machine-learning-model` (pedigree -> base model) | LoRA/PEFT adapters, `adapter_config.json` |
| `embedding-model` | `machine-learning-model` | `text-embedding-*`, `SentenceTransformer(...)`, Bedrock/Vertex embedding IDs |
| `dataset` | `data` | fine-tuning `*.jsonl`, `load_dataset(...)`, eval datasets, RAG corpora |
| `prompt` | `data` (location only, `classification: prompt`) | system prompts, templates, prompt-registry references |
| `tool` | `data` (`classification: tool-definition`) | function/tool schemas, `@tool` handlers |
| `mcp-server` | `service` | `.mcp.json` entries, stdio/SSE/streamable-HTTP clients |
| `agent-framework` | `library` (with `purl` if declared in a manifest) | LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen, Pydantic AI, Agents SDKs |
| `vector-store` | `service` or `library` | pgvector, Pinecone, Qdrant, Weaviate, Chroma, Milvus, FAISS |
| `guardrail` | `service` or `library` | Guardrails AI, NeMo Guardrails, Llama Guard, Lakera, Presidio, provider moderation |
| `eval-suite` | `library` or `data` | promptfoo, DeepEval, Ragas, Inspect, `evals/` |
| `gateway` | `service` | LiteLLM proxy, Portkey, Helicone proxy, Cloudflare AI Gateway, APIM/Kong AI |
| `observability` | `service` | LangSmith, Langfuse, Helicone, Phoenix/Arize, Weave, Traceloop, Datadog LLM Obs |

Per row, record:
| Field | Rule |
|---|---|
| `ID` | `AI-<NNN>`, stable within the report; reused as CycloneDX `bom-ref` |
| `referenced at` | every `file:line` (collapse > 5 to "first 3 + N more" and list all in Shadow AI if outside the sanctioned path) |
| `version / pin` | literal model ID / revision / package version + pin class (§3) |
| `provider / region` | from config or IaC only; "Not configured" otherwise |
| `licence source` | repo file path (`LICENSE`, model card front matter `license:`, dataset card) or "Unknown - verify"; hosted models: "Provider terms - record not in repo" unless a file records them |
| `data sent` | categories from §5 |
| `owner` | `CODEOWNERS`, docs, component README; else "Not documented" |
| `scope` | prod / test / docs / example / notebook |
| `notes / cross-refs` | owning-agent IDs (e.g. ai-model-supply-chain-auditor SEC-SUPPLY-00x), INV references |

Never include: API key values, tokens, base URLs with credentials, prompt bodies, tool description text,
user data samples.

## 3. Pin classes
| Class | Meaning | Examples |
|---|---|---|
| `immutable` | content-addressed | HF `revision=<40-hex commit>`, weights with checksum recorded |
| `dated` / `versioned` | provider snapshot with date or version | dated model IDs, Azure deployment `model_version`, Bedrock IDs with `-v1:0` |
| `floating-alias` | provider alias that can move | IDs ending `-latest`, bare family names, `:latest` tags, alias without date |
| `branch` | mutable ref | HF `revision="main"` or a tag, no revision argument |
| `env-driven` | value from env/config | record env var name, code default, where set |
| `dynamic` | chosen at runtime by user input, DB or LLM output | flag for llm-prompt-security-auditor if attacker-choosable |
| `unknown` | cannot be determined statically | explain in Limitations |
Do not decide whether a specific ID is an alias or deprecated from memory or online sources; use the repo's
own docs/config, otherwise describe the string shape and mark "verify".

## 4. CycloneDX 1.6-style ML-BOM skeleton
Valid JSON, no comments, no secret values, no prompt bodies. Keep `properties` names under the `aibom:`
namespace. Unknown values are the string `"Unknown - verify"`, not invented.

```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.6",
  "version": 1,
  "metadata": {
    "timestamp": "<ISO-8601 of the audit>",
    "tools": { "components": [ { "type": "application", "name": "claude-security-audit-kit/ai-bom-inventory-builder" } ] },
    "component": { "type": "application", "bom-ref": "app", "name": "<repo name>" },
    "properties": [ { "name": "aibom:generation", "value": "static, offline, from repository files only" } ]
  },
  "components": [
    {
      "type": "machine-learning-model",
      "bom-ref": "AI-001",
      "name": "<model ID>",
      "version": "<pin or 'unpinned'>",
      "supplier": { "name": "<provider>" },
      "licenses": [ { "license": { "name": "Unknown - verify" } } ],
      "modelCard": {
        "modelParameters": { "task": "<e.g. text-generation>", "approach": { "type": "<supervised|...|Unknown - verify>" } },
        "considerations": { "useCases": [ "<from repo docs or omitted>" ] }
      },
      "properties": [
        { "name": "aibom:inventory-type", "value": "hosted-model" },
        { "name": "aibom:provider", "value": "<provider>" },
        { "name": "aibom:region", "value": "<region or Not configured>" },
        { "name": "aibom:pin-class", "value": "floating-alias" },
        { "name": "aibom:referenced-at", "value": "app/llm.py:42" },
        { "name": "aibom:credential-name", "value": "<ENV_VAR_NAME only>" },
        { "name": "aibom:data-categories", "value": "user-prompts,pii-direct" },
        { "name": "aibom:owner", "value": "Not documented" }
      ]
    },
    { "type": "data", "bom-ref": "AI-002", "name": "<dataset or prompt location>",
      "data": [ { "type": "dataset", "name": "<name>", "classification": "<training|eval|rag|prompt|tool-definition>" } ],
      "properties": [ { "name": "aibom:referenced-at", "value": "<file:line>" } ] },
    { "type": "library", "bom-ref": "AI-003", "name": "<framework>", "version": "<declared spec>", "purl": "pkg:pypi/<name>@<version>" },
    { "type": "service", "bom-ref": "AI-004", "name": "<gateway / MCP server / vector store / observability>",
      "endpoints": [ "<host only, no credentials or query strings>" ],
      "data": [ { "flow": "outbound", "classification": "<data categories>" } ],
      "properties": [ { "name": "aibom:inventory-type", "value": "observability" } ] }
  ],
  "dependencies": [
    { "ref": "app", "dependsOn": [ "AI-001", "AI-003", "AI-004" ] }
  ]
}
```
Adapters: add `"pedigree": { "ancestors": [ { "bom-ref": "<base model ID>" } ] }`. Self-hosted weights in the
repo: add `"hashes"` only if a checksum file in the repo states it (never compute by loading).
If the repo already ships an SBOM (`security-reports/raw/sbom.cdx.json`), reuse its `purl`s for `library` rows.

**SPDX 3.0 mapping (if requested):** `machine-learning-model` -> `ai_AIPackage` (AI profile: `typeOfModel`,
`domain`, `limitation`, `autonomyType`, `informationAboutTraining`); `data` -> `dataset_DatasetPackage`
(Dataset profile: `datasetType`, `dataCollectionProcess`, `hasSensitivePersonalInformation`); `library` ->
`software_Package`. Verify property names against the SPDX 3.0 spec the team adopts.

## 5. Data categories
`user-prompts`, `pii-direct` (names, emails, phone), `pii-sensitive` (health, financial, biometric, children),
`documents` (uploaded/RAG content), `source-code`, `tenant-data`, `system-prompt`, `tool-results`,
`embeddings-only`, `telemetry` (traces, prompts/completions captured by observability), `none-observed`.
`credentials` must never appear as a sent category; if it does, that is a SEC-CRED finding (INV-05/INV-07).
Derive categories from the call site's inputs (trace back one or two hops), mark `Inferred` when not direct.

## 6. Gap catalogue
| Gap type | Default bucket | Becomes a SEC finding when |
|---|---|---|
| Shadow AI (SDK/HTTP AI call outside the sanctioned gateway/config module) | AIBOM-GAP P1 | the bypassed path applied redaction, PII scrubbing, auth, quota or audit logging -> SEC-LLM / SEC-PRIV |
| Model IDs hardcoded in many places | AIBOM-GAP P2 | never on its own |
| Floating alias / unpinned hosted model | AIBOM-GAP P1 | never on its own (behaviour drift is governance) |
| Unpinned self-hosted model (branch / no revision) | AIBOM-GAP P1 | combined with `trust_remote_code=True` or pickle -> SEC-SUPPLY (owner ai-model-supply-chain-auditor) |
| Repo-documented deprecated model still referenced | AIBOM-GAP P1 | never on its own |
| Missing model card / data sheet for self-hosted or fine-tuned model/dataset | AIBOM-GAP P1 | never on its own |
| Licence unknown / restrictive (CC-BY-NC, OpenRAIL use restrictions, Llama community licence, research-only) | AIBOM-GAP P0 if used in prod, else P1 - "verify" | never; licences are not vulnerabilities |
| No record of provider data terms (retention, ZDR, training use, region) | AIBOM-GAP P1 | never on its own |
| Region not configured / differs across envs | AIBOM-GAP P1 | never on its own |
| No owner documented | AIBOM-GAP P2 | never |
| Observability capturing prompts/completions without scrubbing | cross-ref | SEC-CRED (INV-10) / SEC-PRIV if secrets or PII reach the vendor |
| MCP server launched unpinned (`npx -y`, `uvx`, `:latest`) | cross-ref | SEC-SUPPLY (owner mcp-tool-auditor) |
| Hardcoded provider key at a call site | cross-ref | SEC-CRED Critical (INV-01), name and location only |
| Model choosable by request input / DB / LLM output | cross-ref | SEC-LLM (cost abuse, LLM10:2025) or SEC-SUPPLY if self-hosted source |
Priority: P0 = blocks a release or audit, P1 = fix this quarter, P2 = backlog.

## 7. Compliance hand-off signals (decision support, not legal advice)
| Framework | Signal from the AI-BOM |
|---|---|
| EU AI Act (only when the human says it applies) | transparency signals (AI-generated output disclosed? chat UI informs users?), record-keeping / logging of AI system events, technical documentation availability (model cards, data sheets), provider vs deployer role per component (GPAI models consumed via API) |
| ISO/IEC 42001 | AI system inventory exists and is maintained; data resources and provenance recorded; third-party/supplier AI components and their terms recorded; ownership assigned |
| NIST AI RMF 1.0 + NIST AI 600-1 | MAP function: context, components, third-party dependencies, data provenance; GenAI profile items on value chain and component integration, information integrity, data privacy |
| OWASP AISVS | machine-readable AI BOM per model artifact (datasets, weights, licences) in SPDX or CycloneDX |
| NIST CSF 2.0 / ISO 27001 | asset inventory (ID.AM / A.5.9), supplier relationships (GV.SC / A.5.19-A.5.21) |
State each as "evidence present / gap / not assessable from code"; never "compliant".

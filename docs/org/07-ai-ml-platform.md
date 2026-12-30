# Role brief: Artificial Intelligence (AI) / Machine Learning (ML) Platform

**Also called:** Generative AI (GenAI) platform, Machine Learning (**ML**) platform, inference platform, agent framework team, Large Language Model (**LLM**) gateway owners  
**Your job with this kit:** ensure **shared AI infrastructure and defaults** pass what product teams will be graded on — and turn recurring findings into **platform fixes**

**Abbreviations:** Retrieval-Augmented Generation (**RAG**), Model Context Protocol (**MCP**), Human-In-The-Loop (**HITL**), Artificial Intelligence Bill of Materials (**AI-BOM**), Personally Identifiable Information (**PII**), Application Security (**AppSec**), Governance, Risk, and Compliance (**GRC**), Invariant (**INV**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Commands: [`../../COMMANDS.md`](../../COMMANDS.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

Product teams will keep getting the same AI findings until **you** fix the shared pipes:

- Gateway that all LLM calls go through  
- RAG / vector / embedding caches  
- Agent runtimes and MCP brokers  
- Model serving and training platforms  
- AI observability (traces that accidentally hold secrets and emails)

**Analogy:** if every apartment in a building fails “smoke enters neighbor’s unit,” you don’t tell each
tenant to invent a different towel under the door — you fix the HVAC and the firestops.

Product teams that “only call our SDK” still run the kit — they can mis-wire tools and prompts. Your
job is to make the secure path the **default** path, and the insecure path hard or impossible.

Red-team **plans** (`RT-*`) from the kit are recipes for authorized humans later — **never** executed
by the kit in production.

---

## 1. Why AI Platform is on the critical path

AI risk concentrates in **shared layers**:

| Shared layer | Example risk | Layman |
|---|---|---|
| LLM gateways | Shared keys, prompt logging, spend runaway | One front desk with the master AI key |
| RAG / vector / embedding caches | Cross-tenant bleed; vec→text | Hotel key opens wrong room; or reverse-engineering the keycut |
| Agent runtimes & MCP brokers | Tool abuse, confused deputy | Robot with too many badges |
| Model serving & training platforms | Unauth admin, artifact tampering | Unlocked model kitchen |
| AI observability | PII/secrets in traces | CCTV that records passwords |

```mermaid
flowchart TB
  Products[Product services] --> Gateway[LLM Gateway]
  Products --> RAG[RAG / embeddings]
  Products --> Agents[Agent / MCP runtime]
  Gateway --> Kit[Kit findings themes]
  RAG --> Kit
  Agents --> Kit
  Kit --> You[AI Platform backlog]
  You --> Defaults[Secure defaults + libraries]
  Defaults --> Products
```

In a small org the “platform” may be one senior engineer — still publish the standards in §4.

---

## 2. Accountabilities

| Area | You | Layman |
|---|---|---|
| Gateway keys, virtual keys, spend limits, log redaction | **A** | Nobody keeps raw provider keys in app drawers |
| Tenant isolation in RAG / embeddings / caches | **A** | Retrieval always knows whose data |
| Agent tool permission model & HITL patterns | **A** (with AppSec) | Money/export needs a human click |
| Model supply-chain ingest (registries, scanning) | **A** | Don’t load mystery pickles from the internet |
| Prompt/PII logging policy in AI observability | **A** with Privacy | Traces aren’t a second customer database |
| Themes from `/llm-audit` across orgs | **R** | Monthly “same bug everywhere?” review |
| Per-product prompt copy | **C** (product **R**) | You don’t word every chatbot |
| AI-BOM accuracy for platform services | **A** (products own their add-ons; GRC consumes) | Inventory stays truthful |

On-prem and open-source models still need serving/supply-chain review and AI-BOM entries.

---

## 3. Kit surfaces → roadmap

| Kit area / command | Backlog theme | Everyday translation |
|---|---|---|
| LLM gateway auditor | Key pools, virtual keys, budgets, log scrubbing | Front desk hygiene |
| Embedding-cache auditor | Tenant in cache keys; inversion risk | Shared fridge labeled by apartment |
| RAG pipeline auditor | Corpus isolation; poisoned documents | Wrong binder in the wrong meeting |
| MCP / tool auditor | Least privilege; no env passthrough | Badges, not master keys |
| Agentic auditor | Memory poison; approval UX shows real action | Robot memory + honest approval screens |
| Model-serving / MLOps auditors | Exposed admin; artifact integrity | Locked kitchens; signed recipes |
| Model privacy auditor | Retention; deletion hooks | Forget means forget |
| AI-BOM builder | Registry of approved models/services | “What’s in the AI pantry?” |
| AI output-safety reviewer | Shared grounding / fail-safe / disclosure libs | Wrong-but-confident answers |
| AI risk governance auditor | Use-case registry, HITL, change-control | Who owns this AI feature? |
| `/skill-vet` | Third-party skills before install | Don’t install random browser extensions |

---

## 4. Standards to publish

Prefer **enforced platform guards** over wiki-only policy:

1. All production LLM calls via **approved gateway** (no raw provider keys in services).  
2. Tenant ID in every retrieval and cache key.  
3. Tools allowlisted; high-impact tools require HITL.  
4. Secrets never enter prompts, tool results, or traces.  
5. Models pinned + inventoried (AI-BOM).  
6. Eval sets for high-stakes features.  
7. Deletion/export hooks for prompt stores and vector indexes.  

Observability tools (LangSmith, Langfuse, and similar) are INV-10 / gateway concerns — scrub or do not
log raw secrets/PII.

### Wiki vs enforcement (layman)
A wiki saying “please include tenant_id” fails. An SDK function `retrieve_for_tenant(tenant_id, query)`
that is the *only* supported API succeeds.

---

## 5. Operating rhythm

| Cadence | Action | Why |
|---|---|---|
| Every platform PR (gateway/RAG/agent) | Diff/panel mandatory | You are the blast radius |
| Monthly | Theme review of AI findings from consumer services | Catch recurring classes early |
| Quarterly | AI-BOM accuracy; `/kit-eval` if you contribute agents | Inventory + tool quality |
| New agent framework launch | Full `/llm-audit` + red-team **plan** handoff | Don’t surprise AppSec at GA |

---

## 6. Worked examples (stories)

### Example A — Shared embedding cache “for speed”
Product teams want a global cache. Embedding-cache auditor flags cross-tenant hits.

1. You redesign cache keys to include tenant + ACL hash.  
2. Document residual vec2text risk with Privacy.  
3. Ship a platform library so services stop inventing caches.

**Layman:** a shared memo pad in the lobby where anyone can read anyone else’s notes is not “performance.”

### Example B — New MCP server tomorrow
A product asks to add a powerful MCP server with broad credentials.

1. Require `/skill-vet` + MCP audit.  
2. Issue least-privilege tokens — no wholesale env inheritance.  
3. High-impact tools behind HITL with approval UI showing the real action (“Refund $250 to user 9981”).

### Example C — Latency vs HITL
Product wants to remove human approval to save 2 seconds on refunds via an agent tool.

1. Surface to PM + AppSec.  
2. Keep HITL for money movement unless leadership accepts written residual risk.  
3. Offer async approval UX rather than silent auto-execute.

**Layman:** ATMs don’t skip PIN to save two seconds.

### Example D — Prompt logging to a vendor SaaS
Gateway auditor finds full prompts (with emails) shipped to an observability vendor.

1. Default scrub PII/secrets at the gateway.  
2. Privacy reviews vendor terms.  
3. AI-BOM lists the observability subprocessor.

### Example E — Recurring finding across five services
All five miss tenant filters because they copy-pasted an old RAG snippet.

1. Deprecate the snippet.  
2. Ship `retrieve_for_tenant(tenant_id, query)` as the only supported API.  
3. Track open Highs to zero after migration.

### Example F — “Bring your own key” culture
A team hardcodes a provider key “just for staging.”

1. Staging still uses virtual keys via gateway.  
2. Kit secrets scan + AppSec rotate if it leaked.  
3. You make local `.env` patterns that only accept gateway tokens.

### Example G — Model file from a random URL
An ML engineer downloads a pickle “checkpoint” from a blog.

1. Model supply-chain auditor flags dangerous format.  
2. You require registry ingest + scan.  
3. AI-BOM entry or reject.

---

## 7. Partners

| Partner | Joint topics | Example ask |
|---|---|---|
| AppSec | Exploitability of tool chains, MCP, agent identity | “Is this tool combo a real chain?” |
| Privacy | Prompt stores, vendor training opt-out, retention | “Do traces become personal data stores?” |
| GRC / Legal | ISO 42001 / AI Act **signals** — you supply inventory; Legal classifies | AI-BOM export in 5 days |
| Product EMs | Adoption of gateway/SDK; breaking changes | Migration plan for old RAG snippet |

---

## 8. Metrics

| Metric | Why | Healthy |
|---|---|---|
| % traffic through approved gateway | Control adoption | → 100% prod |
| Open cross-tenant RAG findings | Trust | Near zero |
| Stale AI-BOM entries | Audit pain | Refresh ≤ policy window |
| Time to platform-fix a recurring AI class | Leverage | Weeks, not quarters of whack-a-mole |
| High-stakes features with HITL + eval | Output safety | Money/health/legal have gates |

---

## 9. Success picture

One gateway path. Rare cross-tenant findings. AI-BOM always ready. Recurring issues fixed once in the
platform. Product teams inherit secure defaults by default — insecure shortcuts look weird, not clever.

---

## 10. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Wiki policy without enforcement | Gateway/SDK guards |
| Letting services hold raw provider keys | Mandatory gateway |
| Global caches without tenant keys | Tenant-safe cache design |
| Executing kit red-team plans in prod | Authorized program only |
| Skipping AI-BOM until audit week | Continuous inventory |
| Blaming product teams for shared bugs | Fix the platform once |

---

## 11. First 30 days on AI Platform

| Week | Focus |
|---|---|
| 1 | Inventory gateways, RAG libs, MCP brokers; run `/llm-audit` on platform repos |
| 2 | Publish the seven standards; find top recurring consumer finding |
| 3 | Ship one enforced default (tenant-safe retrieve or gateway-only keys) |
| 4 | AI-BOM for platform services; hand AppSec any `RT-*` plan needing a program |

You are succeeding when product EMs say “we can’t ship without the gateway” and mean it as a feature,
not a complaint.

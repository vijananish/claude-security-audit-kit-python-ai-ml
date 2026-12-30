---
name: llm-prompt-security-audit
description: LLM application security method - per-call-site prompt source mapping, worst-case-under-injection analysis (direct and indirect), output-to-sink tracing, secrets and authorization logic in prompts, RAG isolation and poisoning, limits and cost abuse, exfiltration via rendered output, personal data to providers, misinformation, cross-modal injection, hidden context exposure, terminal control sequences and auto-fetched URLs in output, an evidence class per finding, the OWASP LLM Top 10 coverage table (2025 and 2026 IDs), a guardrail layer matrix and an authorized dynamic test plan (never executed). Preloaded by the llm-prompt-security-auditor subagent; use directly for prompt-injection or "is our LLM feature secure" questions.
---

# LLM prompt and application security audit

Reference: `../python-ai-backend-security/references/llm-mcp-security.md` sections 1-8 and 11-15;
`../python-ai-backend-security/references/privacy-pii.md` §2. 2025 ↔ 2026 ID crosswalk: `llm-mcp-security.md` §16.
Model files and ML load sites (LLM03:2025/LLM04:2025, i.e. LLM04:2026/LLM05:2026)
belong to `ai-model-supply-chain-audit` - cite those findings in the coverage table, do not duplicate.

## Workflow
1. **Call-site inventory** (reuse recon): for each LLM call, every prompt component and its source -
   static / config / DB-editable / user / RAG / tool result / web.
2. **Injection impact** - assume the model is fully attacker-controlled. Which tools, data and sinks can
   it reach in the same turn or loop? That worst case drives severity, not the presence of filters.
3. **Output to sinks** - SQL, shell, eval, file paths, HTML/Markdown, URLs/redirects, another agent, DB
   writes, email. Unvalidated reach to a dangerous sink = finding.
4. **Prompt content** - secrets, internal URLs, authorization rules stated only in the prompt.
5. **RAG** - tenant filter in the vector query, trusted ingestion, chunk poisoning and ranking, citation integrity.
6. **Limits** - auth and rate limits on LLM endpoints, `max_tokens`, input caps, loop/iteration caps, timeouts.
7. **Rendering** - can output produce links/images that exfiltrate data on render?
8. **Personal data to providers** (`PRIV`) - minimisation, retention/ZDR status (open question if
   unknown), prompt logging in gateways/observability, memory TTL, erasure for vector stores.
9. **Hidden Unicode** in prompts and prompt files (`security-reports/raw/hidden-unicode.txt`).
10. **Misinformation (LLM09:2025)** - high-stakes answers without grounding/citations/verification; generated
    code/SQL/config applied without review.
11. **Evidence class** for every finding (Observed / Inferred / Unverified) with validation done,
    limitations and next verification step. Never mark a guardrail effective from static review.
12. **Coverage table and guardrail layer matrix** (§14) for every call site; the coverage table emits
    **both** the 2025 ID and the 2026 ID per row (crosswalk §16).
13. **Cross-modal injection (LLM01:2026)** - images, audio, PDFs and scans sent to vision/audio models:
    OCR'd text, transcripts, EXIF/PDF metadata and hidden layers treated as untrusted data and delimited?
    Apply the step-2 worst case to each media channel; also tool output and persistent memory as channels.
14. **Hidden Context Exposure (LLM07:2025 / LLM08:2026)** - beyond the system prompt: tool schemas and
    descriptions, workflow/routing rules, guard/moderation prompts, few-shot examples, memory reflected to
    another user or session. Any secret, authz rule, personal data or bypass hint in them = finding.
15. **Tool-call records (LLM02:2026)** - tool arguments/results persisted in history, traces or
    "show your work" UIs, or returned by history/export APIs: who can read them, are they scrubbed?
    (Logs/telemetry: cite `logging-detection-audit` and INV-03/INV-10 findings, do not duplicate.)
16. **Terminal control sequences (LLM05:2025 / LLM10:2026)** - model output written to terminals, CLIs or
    log viewers without stripping ANSI/OSC-8/OSC-52 and other control characters.
17. **Automatic external resource fetching (LLM05:2025 / LLM10:2026)** - URLs in output fetched without a
    click: chat link unfurling/previews, Markdown images, server-side preview fetchers, downstream agents
    or clients that follow URLs (exfiltration via query string, INV-07; SSRF).
18. **Authorized dynamic test plan** (§15) for each control whose effectiveness is Unverified: goals,
    technique families, channels, pass criteria. No working payloads; never run anything against a model.

## System prompt review (for each prompt file or constant)
Rate Low / Medium / High: secrets or internal endpoints present; authorization or business rules enforced
only by the prompt; untrusted content placed above or inside instructions; missing delimiting of user,
RAG and tool content; output format the code depends on but does not validate; instructions that invite
the model to take actions without confirmation. Add test-plan rows covering normal, edge, injection and
bias/safety cases for prompts that drive actions or user-facing high-stakes answers.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: ai-prompt-engineering-safety-review.)

## Common false positives
"Ignore previous instructions" filters missing is not by itself a finding - rate the reachable sink.
Model output returned to the same user only as escaped text, with no tools, is low impact. A system
prompt containing no secrets and no authz logic leaking is Info.

## Output contract
1. Files reviewed / areas not reviewed.
2. Per-call-site table (prompt sources | tools | output sinks | worst case under injection).
3. Findings in CLAUDE.md §6 format, areas `LLM` and `PRIV`, each mapped to OWASP LLM Top 10 by name + ID
   with edition-pinned IDs (e.g. `LLM05:2025 / LLM10:2026`, never a bare ID; Agentic ASI where relevant)
   and carrying its evidence class.
4. Clean checks.
5. OWASP LLM Top 10 coverage table with both 2025 and 2026 ID columns, and guardrail layer matrix.
6. Authorized dynamic test plan, or "none needed" with the reason.

## Self-check before returning
Every Critical/High names the untrusted channel, the reachable tool or sink, and the missing gate.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

# LLM-backed features and MCP servers as engineered components

Security of these surfaces is covered by `python-ai-backend-security` (llm-mcp-security.md). This file
covers **engineering quality**: treating the model and tools as unreliable, versioned dependencies.

## 1. LLM - LLM-backed features
**Prompt surfaces**
- Prompts live in one place per feature (module or file), versioned, reviewed like code; not assembled
  ad hoc in handlers.
- Stable instructions first, variable content later (helps caching and diffing); user content clearly
  delimited from instructions.
- Model name, `max_tokens`, temperature and timeouts come from configuration, not literals at call sites.

**Structured outputs**
- When code consumes the output, request a schema (tool/function calling or JSON schema) and **validate**
  with Pydantic; handle validation failure explicitly (retry once with the error, then fail or degrade).
- Never parse free text with ad hoc string prefixes to trigger behaviour (e.g. `if answer.startswith("RUN:")`).

**Context budgets**
- History, retrieved documents and tool results are bounded (count and tokens); truncation strategy is
  explicit and tested; oversized inputs fail with a clear error rather than a provider 400 deep in a request.

**Reliability**
- Timeouts, bounded retries with backoff on retryable errors only, and a defined fallback (degraded
  answer, cached answer, or a clear error) when the provider is down or rate-limited.
- Idempotency for operations retried after partial failure.

**Evaluation**
- Model behaviour is stochastic: evaluate each case several times and record raw outcomes; report pass
  rates, not a single run.
- Golden sets for regressions; evaluators (LLM-as-judge or rules) are themselves validated on known
  good/bad examples before being trusted.
- **Live-model tests are kept out of the default CI run** (marked `integration`/`live`, opt-in), while
  unit tests use recorded or fake responses that cover failure shapes (refusal, truncation, invalid JSON,
  empty content, tool call without text).

**Output hedging and UX**
- When confidence is low or validation fails, the feature says so instead of presenting a guess as fact.

## 2. MCP - MCP servers (FastMCP or SDK)
**Tool design**
- Few, purposeful tools with precise names and descriptions that say what the tool does, its inputs,
  limits and side effects; typed parameters with constraints (enums, ranges, max lengths).
- Read and write tools separated; destructive tools clearly named and confirmation-gated by the client.

**Error contracts**
- Errors are returned as structured tool errors with an actionable message (what was wrong, how to fix
  the call); internal exceptions are logged server-side without secrets and not dumped into results.
- Results are bounded in size (pagination, truncation markers) so they do not flood the client's context.

**Event-loop safety**
- Blocking work (file I/O, CPU work, sync HTTP/DB clients, subprocesses) inside async tools runs via
  `asyncio.to_thread` or async clients; long tasks have timeouts and cancellation.

**Subprocess wrapping**
- `subprocess.run([...argv...], shell=False, timeout=..., check=...)`; arguments validated against an
  allowlist; `shlex.split` only on trusted strings; minimal `env`; working directory confined.

**Untrusted content**
- Tool results that include external content are treated as data by the server and labelled as such;
  the server never follows instructions found in fetched content.

**Packaging and testing**
- Server version pinned and published with a changelog; startup does not perform network calls;
  tests call tools in-process (no live network) and cover invalid input, error contracts and large results.

## 3. Evaluation and RAG quality details
- **Judges are models too**: validate every LLM-as-judge on a labelled set before trusting it (aim for
  true-positive and true-negative rates above about 80%); prefer binary pass/fail criteria over 1-10 or Likert
  scales; one criterion per judge; log the judge's reasoning.
- **Refinement loops** (generate -> evaluate -> refine): hard iteration cap (3-5), a convergence check, a
  score threshold, structured JSON verdicts and explicit handling of parse failures.
- **Eval data**: real-looking inputs, not unit-test fixtures; external data sources may be mocked, the
  model under evaluation must not be when the eval claims to measure model quality; keep raw outcomes.
- **RAG quality**: chunking respects sentence/section boundaries; the vector index dimension matches the
  embedding model; original text and source IDs stored with each vector; one namespace or filter per
  tenant; diagnose bad results by testing exact (brute-force) search first, then index parameters, then
  model choice; consider hybrid (BM25 + dense) and reranking before changing models.
- **Similarity reporting**: raw cosine similarities between embeddings are inflated by anisotropy; report
  them against a baseline (e.g. unrelated pairs) or after mean-centering on a held-out split.
- **MCP servers (Python SDK)**: stdout is the protocol channel in stdio servers (log to stderr, never
  `print`); return tool errors as tool results the model can act on; prefer Streamable HTTP over legacy SSE;
  test tools in-process with the SDK client.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: agentic-eval, phoenix-evals, eval-driven-dev (principles only), pinecone-rag, qdrant-search-quality, embedding-anisotropy-check, python-mcp-server-generator.)

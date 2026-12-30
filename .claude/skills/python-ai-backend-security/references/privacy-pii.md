# Privacy & Personal Data — Review Guide (area code PRIV)

AI backends move personal data to places classic apps never did: LLM providers, embedding
APIs, vector stores, observability vendors, and long-term agent memory. Review where personal
data flows, whether that flow is necessary, and whether it is controlled.

Regulations commonly in scope (confirm with the team's legal/compliance owner — Claude does not
give legal advice): GDPR (EU), UK GDPR, India DPDP Act 2023, CCPA/CPRA (California), HIPAA (US health),
PCI DSS (card data), sector rules. Map findings to *engineering* controls, not legal conclusions.

## 1. Inventory personal data
- Identify models/tables/fields holding PII: names, emails, phones, addresses, government IDs,
  health, financial, biometric, precise location, children's data, free-text that may contain any of these.
- Identify where it is **sent**: LLM prompts, embeddings, RAG indexes, logs, analytics, error trackers,
  third-party APIs, exports, backups.

## 2. LLM-specific flows
- PII placed in prompts without need (send IDs or minimised fields, not whole records).
- Provider data handling: retention, training use, region, zero-data-retention availability,
  enterprise agreement in place? (record as an open question if unknown).
- Prompt/response logging at provider gateways, LiteLLM proxies, LangSmith/Langfuse — retention and access.
- RAG indexes containing personal data without deletion path (right to erasure needs vector deletion
  by document/user id) or without per-user ACL filtering.
- Agent long-term memory storing user data across sessions/users without consent or TTL.
- Model output that may reveal other users' data (shared context, caches, cross-tenant retrieval).
- Redaction/pseudonymisation before sending (e.g. Presidio, custom scrubbers) — present? tested?

## 3. Storage & lifecycle
- Encryption at rest for sensitive categories; field-level encryption for IDs/health/financial data.
- Retention policies enforced in code (TTL jobs, partition drops) vs. "forever by default".
- Deletion/export endpoints (DSAR) actually cover DB + object storage + vector store + caches + logs.
- Backups and test fixtures containing real personal data; production dumps in repo or CI artifacts.

## 4. Logging & telemetry
- Request/response bodies, prompts, completions, emails/phones in logs (CWE-532/CWE-359).
- Analytics/session-replay SDKs capturing form fields.
- Error trackers with `send_default_pii=True`.

## 5. Access
- Who (staff/admin tools/support consoles) can see raw personal data; audit logging of that access.
- Internal "debug" endpoints returning user records.

## Finding mapping
Use area `PRIV`, CWE-359 (Exposure of Private Personal Information), CWE-532, CWE-200, and
OWASP LLM02:2025 Sensitive Information Disclosure where an LLM is involved.

## GDPR-oriented engineering rules (engineering controls, not legal advice)
Golden rule: collect less, store less, expose less, retain less.
- No personal data in URL paths or query strings (they end up in logs, caches and referrers).
- Logs: no request bodies with personal data; mask IPs (e.g. drop the last octet) where full IPs are not needed.
- Errors: RFC 7807 problem details with a correlation ID; no personal data or stack traces in bodies.
- Every personal-data table has an owner, a purpose and a retention rule enforced by a job
  (e.g. an `expires_at` column); erasure covers DB, object storage, vector stores, caches, backups policy and logs.
- Typical retention starting points to confirm with legal: auth/audit logs 12-24 months, session tokens
  30-90 days, analytics around 13 months.
- Pseudonymise analytics identifiers; tests and fixtures use generated fake data (Faker), never production copies.
- PR checklist: new personal fields justified, minimised, encrypted if sensitive, covered by retention and
  erasure, excluded from logs and LLM prompts unless necessary.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: gdpr-compliant.)

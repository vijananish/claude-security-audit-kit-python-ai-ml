---
name: attack-chain-analysis
description: Red-team attack-chain method for verified security findings - builds an attacker-reachability graph from recon entry points (anonymous user, low-privilege user, indirect prompt injection via RAG/user content/tool output, malicious MCP server, poisoned dependency or model) through verified findings and missing controls to a final impact, writes CHAIN-NNN entries with MITRE ATT&CK / ATLAS tactic steps and a combined CLAUDE.md §7 severity that may exceed every link, and ranks "chain breaker" fixes by how many chains each one breaks. Never invents vulnerabilities; hypothetical links cap a chain at Medium and go to finding-verifier. Preloaded by the attack-chain-analyst subagent; use directly for "which Medium + Low + Info combine into a Critical?".
---

# Attack-chain analysis (red-team view)

Specialists rate findings in isolation. This skill asks what an attacker gets by **combining** them:
a verbose error (Low) plus a debug route (Medium) plus an unscoped key (Info) can be a Critical.
Output IDs are `CHAIN-<NNN>`. A chain is not a new SEC finding, never gets an SEC ID, and is not added to
`findings.json` unless the orchestrator chooses to record it. Rubric: CLAUDE.md §7. References:
`../python-ai-backend-security/references/llm-mcp-security.md` (agentic chains),
`../python-ai-backend-security/references/credential-containment.md` (INV-01..INV-10 impacts).
Never execute code, send payloads or make network calls to prove a chain (CLAUDE.md §3 rule 11).

## Scope boundary
In scope: composing **verified** findings (status `open` or `accepted`, verdict Confirmed or Downgraded)
and explicitly cited missing controls into end-to-end paths. Out of scope: discovering new bugs
(that is the specialists' and `variant-analyst`'s job), re-verifying single findings (`finding-verifier`),
and changing any finding's severity. Rejected / `false_positive` findings are never links.

## Inputs
- Verified findings: `security-reports/findings.json` or this run's verified findings plus `verification.md`.
- `security-reports/00-recon.md` (required): entry points, auth per route, trust boundaries, credential inventory by name.
- Threat model if present (`security-reports/THREAT_MODEL.md` or similar): assets, actors, unmitigated threats.
- Info / "Looks good" / coverage notes: a **missing** control (no egress filter, no IMDSv2, no output
  sanitiser, no tenant filter) can be a link when it is explicitly cited there.

## Workflow
1. **Index links** - one row per usable item: `ID | file:line | precondition (what the attacker needs) |
   capability gained (what they hold afterwards) | severity`. Missing controls get `MISSING:<source note>`.
2. **Entry points** - start ONLY from attacker-controlled entry points in recon: unauthenticated endpoint,
   low-privilege authenticated user, indirect prompt injection (RAG document, user-written content, fetched
   web page, tool output), malicious or compromised MCP server, poisoned dependency or model artifact.
   An insider/admin start is out of scope unless recon names it as an actor.
3. **Reachability graph** - edge A -> B when the capability gained at A satisfies B's precondition
   (entry point -> finding -> capability -> next finding). Stop a path at a terminal impact: credential
   theft (name the INV), cross-tenant access, RCE, privilege escalation, data exfiltration, cost abuse /
   unbounded consumption, integrity loss with real-world effect.
4. **Try the classic AI-backend chains explicitly** - record each as found, partial (which link is missing)
   or not applicable:
   - indirect prompt injection -> tool call with excessive agency (LLM06:2025 / ASI02) -> SSRF to
     `169.254.169.254` -> cloud credentials (INV-07);
   - verbose error / traceback leak (INV-04) -> secret -> admin or provider API;
   - IDOR + missing tenant filter in RAG (INV-08) -> cross-tenant retrieval -> exfiltration via model-rendered
     markdown image or link (INV-07, LLM02:2025/LLM05:2025);
   - debug / health endpoint -> config `repr()` -> API key (INV-02/INV-04);
   - plus any chain the threat model's unmitigated threats suggest (malicious MCP server -> token
     passthrough INV-06; poisoned model -> deserialisation RCE; leaked key -> unbounded LLM spend).
5. **Write each chain** - preconditions, ordered steps with MITRE ATT&CK tactics (Initial Access, Execution,
   Privilege Escalation, Credential Access, Discovery, Lateral Movement, Collection, Exfiltration, Impact) or
   MITRE ATLAS tactics for AI steps (e.g. AI Model Access, AI Attack Staging, LLM Prompt Injection technique
   under Initial Access / Execution), OWASP LLM / ASI IDs where they fit, and the final impact.
   ATLAS tactics (16): Reconnaissance, Resource Development, Initial Access, AI Model Access, Execution,
   Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement,
   Collection, AI Attack Staging, Command and Control, Exfiltration, Impact. Tactic names per ATLAS 2026.07;
   verify against atlas.mitre.org when the release changes (older releases used "ML"-prefixed names for
   the two AI tactics).
6. **Combined severity** - rate the whole path by CLAUDE.md §7 (exploitability of the entry point x impact
   at the end); it may exceed every link. Confidence is the weakest link's confidence. Any hypothetical link
   (not a verified finding or cited missing control) -> chain is `Needs verification`, max **Medium**
   (CLAUDE.md §3 rule 9), and the link is listed for `finding-verifier`.
7. **Chain breakers** - for each fix (by finding ID or missing control), count the chains it breaks; rank
   by chains broken, then by combined severity removed, then by lowest effort (S / M / L). The top row is
   the single most valuable fix.
8. **Re-rating recommendations** - when a link's isolated severity understates its role (e.g. a Low that is
   the only entry to three Criticals), recommend a re-rating to the orchestrator with justification. Do not
   edit the finding.

## Chain entry format
```
### CHAIN-<NNN>: <short title>
- **Combined severity:** Critical | High | Medium | Low   (individual links: SEC-...=Low, SEC-...=Medium)
- **Confidence:** Confirmed | Likely | Needs verification
- **Entry point:** <route / content channel / MCP server / dependency> (00-recon.md section)
- **Preconditions:** <attacker position, account, deployment assumptions>
- **Steps:**
  | # | Tactic (ATT&CK / ATLAS; OWASP LLM / ASI) | Finding ID | file:line | Capability gained |
  |---|---|---|---|---|
  | 1 | Initial Access - LLM Prompt Injection (LLM01:2025) | SEC-LLM-002 | app/rag.py:88 | attacker text in system context |
- **Impact:** <credential theft (INV-0x) / cross-tenant / RCE / cost abuse / exfil> and blast radius.
- **Chain breaker:** <finding ID or missing control> - <one-line fix> (breaks N chains)
```

## Output contract
1. Inputs used and coverage (files read, finding counts by status, entry points considered, classic chains
   tried with found / partial / not applicable).
2. Attack-path graph: Mermaid `flowchart LR` text - entry points, finding IDs, capabilities, impacts; no
   secrets, no internal hostnames.
3. CHAIN-NNN entries in the format above, highest combined severity first.
4. Chain-breaker ranking: `Fix / finding ID | chains broken (IDs) | severity removed | effort`.
5. Re-rating recommendations: `Finding ID | current | recommended | justification (chains)`.
6. Hypothetical links for verification: `Hypothesis | would connect | what to check (file:line) | chains affected`.
7. Limitations (unverified reachability, missing recon or threat model, runtime/infra facts not in the repo).

## Self-check before returning
Every step cites an existing verified finding ID or a cited missing control with its source note; no
Rejected / false_positive ID appears; every chain starts at a recon entry point; every chain with a
hypothetical link is `Needs verification` and at most Medium; no SEC ID was created and no finding severity
was changed; zero chains is reported as "no chains found from these inputs", never as "no chains exist";
no secret value, payload or internal hostname appears.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

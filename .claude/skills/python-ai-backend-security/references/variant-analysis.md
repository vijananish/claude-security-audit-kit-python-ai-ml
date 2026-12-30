# Variant analysis - find every sibling of a confirmed bug

Adapted for this kit from the five-step variant-analysis workflow in Trail of Bits' skills
(github.com/trailofbits/skills, CC BY-SA 4.0). One confirmed bug usually has siblings written by the
same people with the same habits; fixing one instance leaves the rest exploitable.

## When to run
- After `finding-verifier` confirms a Critical or High finding (the `/security-audit` command does this
  automatically, bounded) or on demand with `/variant-hunt <FINDING-ID>`.
- Before `/fix`, so the fix plan covers every instance in one change.

## Step 1 - Characterise the root cause
Write one sentence each:
- **Source:** what untrusted input (request field, LLM output, tool/RAG content, header, file).
- **Sink:** the dangerous call (`db.execute(f"...")`, `subprocess(shell=True)`, `pickle.loads`, outbound URL).
- **Missing control:** what should have been between them (parameterisation, ownership check, signature
  verification, allowlist, redaction).
- **Habit:** the coding pattern that produced it (f-string SQL, `Depends(get_current_user)` without an
  ownership check, header dict logged, tool built from `requests.get(url)`).

## Step 2 - Create detection patterns (from narrow to broad)
1. **Exact**: the same API call with the same argument shape.
2. **Semantic**: same sink with different spellings (`execute`, `executemany`, `text()`, `.raw()`; `run`,
   `Popen`, `os.system`; `yaml.load`, `pickle.loads`, `joblib.load`).
3. **Structural**: same missing control in sibling code (every route that takes an `*_id` path param
   with `Depends(get_current_user)` but no owner filter; every webhook route; every tool function).
4. **Cross-language/config**: the same habit in templates, SQL files, notebooks, CI, Dockerfiles, prompts.
Write each pattern down (regex for Grep, or a Semgrep rule if `security-reports/raw/semgrep.json`
shows Semgrep is available).

## Step 3 - Sweep
- Grep with `type: "py"` (or a glob) for each pattern, `output_mode: "files_with_matches"` first, then
  open candidates. Pipe any Bash search through `python3 security/scripts/redact.py`.
- Include tests, scripts and examples in the sweep, but rate them per Step 4.
- Record the number of hits per pattern so coverage is visible.

## Step 4 - Validate each candidate
Apply the skill's four triage questions (attacker control, reachability, existing controls, blast radius).
A variant is confirmed only if the source is attacker-influenced and the sink is reachable in production code.
Mark clear safe look-alikes (parameterised query, constant command) as **Safe variants**.

## Step 5 - Document
- New confirmed instances become findings with the **same AREA code** and a `Variant of: <ORIGINAL-ID>` line,
  numbered with the next free IDs.
- Instances already covered by another finding are merged (list the location under that finding).
- Produce the table: `Pattern | Hits | Confirmed | Safe | Needs verification`.
- Recommend one **systemic fix** where possible (a shared repository layer with owner filtering, a safe
  wrapper, a lint/Semgrep rule in CI) in addition to per-instance fixes.

## Limits
Pattern sweeps miss variants that look different. Zero hits is not proof of absence - say which patterns
were run. Never run code or send payloads to confirm a variant (CLAUDE.md §3 rule 11).

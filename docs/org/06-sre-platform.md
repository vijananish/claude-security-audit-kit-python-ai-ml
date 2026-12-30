# Role brief: Site Reliability Engineering (SRE) / Developer Platform

**Also called:** Site Reliability Engineering (**SRE**), developer productivity, DevInfra, platform engineering, central SRE, engineering systems  
**Your job with this kit:** make the right thing easy — **install at scale, Continuous Integration (CI), Static Analysis Results Interchange Format (SARIF), integrity, version trains**

**Abbreviations:** Application Security (**AppSec**), Pull Request (**PR**), Service Level Objective (**SLO**), False Positive (**FP**), Personally Identifiable Information (**PII**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Install reference: [`../../README.md`](../../README.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

If AppSec owns *what good review means*, you own *making that review boring to install and hard to
break*.

Without you:

- Every team copies the kit into a snowflake  
- Someone edits a hook “to unblock” and silent-fails secret protection  
- Dashboards lie because SARIF never uploaded  
- Upgrades land as drive-by chaos  

With you:

- One blessed version  
- One install path  
- CI that warns, then later blocks Critical when AppSec says FP rate is OK  
- An INTEGRITY ALERT runbook people actually follow  
- Upgrade trains with rollback  

**Analogy:** you run the city’s water system. AppSec sets water-quality standards. Service teams drink
the water. Nobody should be drilling private wells that bypass treatment — and you don’t remove the
treatment plant because someone wants faster showers.

You are typically **Responsible** for install automation and CI wiring; AppSec is **Accountable** for
method quality. Platform ships after AppSec `/kit-eval` pass.

---

## 1. Why Platform owns distribution

If every team copies and forks the kit, you get drifted hooks, disabled guardrails, unmaintainable
versions, and useless dashboards.

**Pattern for any org size:** one blessed version · Platform-packaged · AppSec-governed method.

Developers may want a local bypass — provide support paths instead; never ship a “disable guardrails”
flag.

```mermaid
flowchart TB
  Blessed[Blessed kit version] --> Wrap[Internal wrapper / install]
  Wrap --> Services[Service repos]
  Services --> CI[CI: diff review / SARIF upload]
  CI --> Dash[Org dashboard / code scanning]
  Blessed --> Lock[kit.lock.json integrity]
  Lock --> Alert[INTEGRITY ALERT runbook]
  Eval[/kit-eval on upgrade/] --> Blessed
```

In a small company the same person may be Platform and AppSec — separate the duties in writing when
you change hats.

---

## 2. Deliverables

| Deliverable | Done means | Layman |
|---|---|---|
| Install path | Idempotent, logged, supportable (`install.sh` or internal wrapper) | One blessed “setup” button |
| Version pin | Services pin versions; upgrade train documented | No mystery versions |
| CI workflow | PR job runs diff review or uploads SARIF; secrets never printed | PR gets annotations, not leaked keys |
| Dashboard sink | `findings.sarif` / `findings.json` → code scanning or SDP | Leadership can see Critical rollup |
| Self-test gate | `selftest.sh` in kit release pipeline | Kit ships only if self-test passes |
| Integrity | Lock verified; INTEGRITY ALERT runbook published | Tamper → stop |
| Support docs | Eng portal: how-to + “do not disable hooks” | Reduce Slack archaeology |
| Capacity guidance | Estimates for full vs diff audits | Teams know cost of full vs diff |

Vendor the kit internally with mirror + release notes + pin. Optional scanners in the base image help;
document missing scanners as coverage gaps when absent.

---

## 3. CI design principles

1. Prefer `pull_request` over `pull_request_target` for untrusted forks.  
2. Pin actions to SHAs.  
3. Never echo env/secrets in logs.  
4. Write only under `security-reports/` (artifacts).  
5. Headless mode cannot approve code edits — keep `*-fix` interactive.  
6. Start **non-blocking** annotations; move to blocking Critical when AppSec signs FP rate.  
7. Rate-limit full audits (release/nightly), not every commit.  

For monorepo CI cost: path filters + scoped reviews + full audit on release only. If SARIF floods the
dashboard, filter by severity with AppSec — do not drop Critical.

```mermaid
flowchart LR
  PR[Pull request] --> Job[CI job]
  Job --> Diff[Diff-scoped review or scanners]
  Diff --> SARIF[Upload SARIF]
  SARIF --> Annot[PR annotations]
  Annot --> Gate{Blocking Critical?}
  Gate -->|not yet| Soft[Warn only]
  Gate -->|yes| Hard[Fail check]
```

### Layman CI story
Week 1–2: smoke detector chirps (annotations).  
After FP rate is sane: smoke detector can cut the gas valve on Critical (blocking check).  
Cutting gas on day one for every chirp makes people rip the detector off the wall.

---

## 4. Runbooks

| Runbook | Trigger | First moves |
|---|---|---|
| INTEGRITY ALERT | Session start mismatch vs lock | Diff vs lock → restore blessed → incident if intentional bypass |
| Secret finding in CI | Redact, rotate, purge logs/artifacts | Assume compromise of what was printed |
| Claude outage / quota | Degrade to scanner-only; delay audit | Don’t invent a hook bypass |
| Kit upgrade regression | `/kit-eval` fail → block rollout | Roll back pin |
| Install failure | Support matrix (Python version, monorepo layout) | Reproduce on template repo |

Publish these where on-call can find them in two clicks.

---

## 5. Monorepo and multi-service detail

| Practice | Why | Layman |
|---|---|---|
| Scoped runs (`scope=path`) | Avoid multi-hour full-monorepo audits on every PR | Inspect the floor you renovated |
| Highest-risk packages first | Auth, billing, AI gateways | Fire doors before decorative trim |
| Short artifact TTL | Reduce secret retention risk | Don’t keep inspection photos forever |
| Template repos | Make install boring and identical | Cookie-cutter kitchens pass inspection easier |

This kit is Python AI/API-tuned. Do not force it onto unrelated language stacks without a separate program.

---

## 6. Worked examples (stories)

### Example A — INTEGRITY ALERT
A service edited `guard_secrets.py` locally. Session start alerts.

1. Compare to `kit.lock.json`.  
2. Restore blessed files from the internal mirror.  
3. Open a process incident if the edit was intentional bypass.  
4. Re-run self-test.  
5. Tell EM: this is not “CI flakiness.”

**Layman:** someone disconnected the smoke alarm. You reconnect it and ask why.

### Example B — First CI rollout
You add non-blocking SARIF upload on PRs for 10 services.

1. Measure annotation noise for two weeks with AppSec.  
2. Only then enable failing check on Critical.  
3. Publish “how to read annotations” in the eng portal.  
4. Celebrate the first Critical caught in CI — with rotation if secret-related.

### Example C — Upgrade train
AppSec clears `/kit-eval` on v1.2.0.

1. Pin 10% of services for a week.  
2. Watch CI failures and support tickets.  
3. Expand pin; keep previous pin for ≤ 1 hour rollback.  
4. Write release notes in human language (“what changed for developers”).

### Example D — Secret in CI logs
A misconfigured job printed an env dump.

1. Revoke the secret.  
2. Purge logs/artifacts per retention policy.  
3. Fix the job; add a regression check that fails if env dumps appear.  
4. Remind teams the kit’s PreToolUse guard is local — CI needs its own hygiene.

### Example E — Install support matrix
Document: Python 3.9+, supported monorepo layouts, known failure when `CLAUDE.md` merge conflicts.
Link to wrapper flags. Reduce “it doesn’t work on my repo” chat.

### Example F — Developer asks for “dev mode without hooks”
You refuse. Offer: better error messages, faster scoped runs, office hours.  
Shipping a disable flag is how integrity dies quietly.

### Example G — Dashboard flood
SARIF uploads 10,000 Lows; Criticals get lost.

1. Filter with AppSec to Critical/High for the default view.  
2. Keep Lows available for download.  
3. Never drop Critical to “clean the graph.”

---

## 7. Platform SLOs (examples)

| SLO | Example | Why leaders care |
|---|---|---|
| Install success | ≥ 99% on supported templates | Mandate without install pain |
| CI annotation freshness | Diff results within agreed p95 | PR flow stays usable |
| Kit rollback | ≤ 1 hour to previous pin | Bad upgrade ≠ bad week |
| Integrity incident ack | ≤ 15 min business hours | Tamper is security, not “docs” |

---

## 8. What you do not own

- Severity truth (AppSec)  
- Accepting product risk (EM/TL)  
- Legal meaning of privacy findings (Privacy/Legal)  
- Application fix implementation (service ICs)  
- Saying “we’re SOC 2 because SARIF uploaded” (GRC)

---

## 9. Success picture

Boring installs. Green self-tests. Trusted CI annotations. Fast integrity response. Clean upgrade train.
Developers complain about findings, not about “the kit won’t install.”

---

## 10. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Stripping hooks for speed | Keep fail-closed guardrails |
| Letting every team vendor a fork | One blessed mirror |
| Blocking CI before FP rate is known | Soft → hard with AppSec |
| Infinite artifact retention | Short TTL + secret scrubbing |
| Pretending one kit fits every language | Scope honestly |
| Silent upgrades with no kit-eval | Gate like compiler upgrades |

---

## 11. First 30 days platform plan

| Week | Focus |
|---|---|
| 1 | Internal mirror + wrapper; self-test in pipeline; eng portal stub |
| 2 | Pilot install on 1–3 services; INTEGRITY runbook live |
| 3 | Non-blocking SARIF on those PRs; measure noise with AppSec |
| 4 | Document upgrade train; capacity guidance for full vs diff |

You are succeeding when a new service installs in under an hour without a Zoom call, and when an
INTEGRITY ALERT pages a clear runbook instead of a Slack pile-on.

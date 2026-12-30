---
name: business-logic-abuse-audit
description: "Business-logic abuse analysis for Python AI backends. Builds a value map (money, credits, LLM tokens/quota, inventory, entitlements, referrals) and state-machine map, then walks each as an abuser: payment/webhook trust, client-controlled price/plan, illegal transitions, race-to-redeem double spend, referral/trial farming, LLM denial-of-wallet, bulk export scraping, stale entitlements, self-approval and frontend-only plan checks. OWASP API6, CWE-840/362/841, LLM10:2025. Findings SEC-APP/LLM/DATA with step-wise abuse cases. Preloaded by business-logic-abuse-auditor; use for coupon/billing/webhook/quota abuse reviews."
---

# Business-logic abuse audit

Deep companion to step 11 ("Business logic and races") of `../appsec-python-audit/SKILL.md` - that step is a
spot check; this skill is the full method. Do not duplicate appsec's injection/IDOR/SSRF/JWT checks.
References: `references/business-logic.md` (abuse-case catalogue, Python grep patterns, safe patterns),
`../python-ai-backend-security/references/python-sinks.md` ("Webhooks (inbound)", "Business logic &
concurrency"), `../python-ai-backend-security/references/llm-mcp-security.md` §8 (LLM10:2025 unbounded consumption).

Standards: OWASP API6:2023 Unrestricted Access to Sensitive Business Flows; API4:2023 Unrestricted Resource
Consumption (cost side); OWASP LLM10:2025 Unbounded Consumption; CWE-840 business logic errors, CWE-362 race
condition, CWE-841 improper enforcement of behavioral workflow, CWE-345 insufficient verification of data
authenticity (webhooks), CWE-639 authorization bypass through user-controlled key (when abuse is tied to
identity), CWE-20 / CWE-1284 (unchecked quantity), CWE-190 (overflow), CWE-682 (incorrect calculation),
CWE-799 (improper control of interaction frequency), CWE-770 (allocation without limits).

## Workflow
### 1. Value map (do this before looking for bugs)
Grep the catalogue's "find the value" patterns in `references/business-logic.md` §1. For every asset with
value record: what it is, where it is stored (model/table/Redis key/provider), every **entry point that
increases it** (purchase, webhook, coupon, referral, admin grant, signup bonus, refund reversal, cron
top-up), every **entry point that decreases or consumes it** (spend, LLM call, withdrawal, export), and the
**invariant** that must hold (e.g. "credits never increase without a verified, unique payment event";
"balance never goes below zero"; "one trial per real person"; "LLM spend per tenant per day <= plan budget").
Assets to look for: money and wallet balances, credits/points, LLM tokens/request quota, inventory/seats,
entitlements and plan tier, feature flags tied to plan, referral/affiliate rewards, gift cards/coupons/promo
codes, free trials, rate-limited actions (OTP/SMS/email send, password reset, invitations), exports/bulk
reads, approvals.

### 2. State-machine map
For every lifecycle (order, payment, subscription, refund/chargeback, invitation, KYC/verification,
approval/maker-checker, onboarding wizard, password reset): list states, the field holding the state, every
transition and the code that performs it, and whether the transition is **guarded server-side** (current
state checked in the same atomic write - `UPDATE ... SET status='paid' WHERE id=? AND status='pending'`, a
transition table, `django-fsm` `@transition(source=...)`) or merely assumed from the UI order.

### 3. Abuser walk (per asset and per state machine)
Apply every relevant row of the catalogue (`references/business-logic.md` §2-§12):
1. **Payment and webhook trust** - signature over raw body, `hmac.compare_digest`/SDK verify, timestamp
   tolerance, event-ID dedup, amount/currency/customer/metadata re-read from the **verified** provider object
   (not from the request or the redirect URL), success-redirect never grants, refunds/disputes/cancellations
   revoke entitlements. (Generic webhook signature hygiene is also in appsec step 8; you own the value
   consequences - cross-reference, report once.)
2. **Client-controlled values** - price, unit amount, quantity, discount, plan id, currency, tax, shipping,
   seat count, trial length, `max_tokens`, model name; negative, zero, fractional, huge, NaN/Infinity,
   duplicate line items, currency mismatch; float money and rounding direction.
3. **Workflow enforcement** - step skipping, re-entering completed states, reviving cancelled/expired
   objects, out-of-order webhooks, approval by the requester.
4. **Race-to-redeem** - check-then-act on a valued counter or one-time token without a lock, atomic
   conditional update, unique constraint or Redis atomic op. **Cite the exact read line and write line.**
5. **Where the limit lives** - frontend only, per-process memory (`dict`, `lru_cache`, `cachetools`,
   in-memory `slowapi`/`limits` storage with several workers), per-IP only, reset by re-login/new API key.
6. **Farming** - signup bonuses, trials, referrals: identity uniqueness (email normalisation, plus/dot
   aliases, disposable domains, phone, payment fingerprint, device), self-referral, reward on signup instead
   of on qualifying paid event, reward not clawed back on refund.
7. **LLM denial-of-wallet** - per-user/tenant token or cost budgets, `max_tokens` set server-side, input size
   cap, agent/tool loop cap, retries bounded, cost attributed to the caller (not a shared key with no
   attribution), free tier and anonymous access, model choice controllable by the client, streaming that
   keeps billing after disconnect.
8. **Bulk and export** - pagination limits, export endpoints, search with wildcard, no per-account volume
   cap (scraping of the business's own data, API6).
9. **Entitlement freshness** - plan/role cached in JWT claims, session or Redis for longer than the
   downgrade/cancel window; checks done only in templates, frontend or feature-flag client SDK.
10. **Approvals** - maker == checker, approve own request, approve after edit without re-approval, bulk
    approve bypassing per-item checks.

### 4. Confirm and rate
For each candidate, read the full path from entry point to the write. State the abuse case as steps
(actor -> request sequence at a high level -> gain) and the violated invariant. Rate with CLAUDE.md §7 by
exploitability x impact: unauthenticated minting of money/credits or forged payment webhooks -> Critical;
low-privilege user can double-spend, get paid features free or burn unbounded LLM spend -> High;
needs timing luck plus small gain, or needs insider position -> Medium; hardening -> Low. A race whose
window cannot be confirmed statically (e.g. lock may exist in a DB trigger) -> `Needs verification`, max Medium.

## Area codes
- `SEC-APP-NNN` - logic, workflow, pricing, webhooks, farming, limits, approvals.
- `SEC-LLM-NNN` - AI cost abuse / denial of wallet (LLM10:2025, API4).
- `SEC-DATA-NNN` - integrity of stored balances/ledgers (non-atomic writes, missing constraints, float columns).
Number from 001 within this run; the orchestrator renumbers on consolidation.

## Ownership and cross-references (report once, point to the other lens)
- `appsec-python-auditor`: injection, IDOR, SSRF, generic webhook signature hygiene, its API6 one-liner.
  If both would report a missing webhook signature, you report it when it mints value; note the duplicate.
- `identity-access-auditor`: **who** may perform an action (roles, scopes, tenant). You: whether performing
  it, as an allowed user, can be abused. Self-approval sits with you when the role is allowed but the
  same-person rule is missing.
- `concurrency-async-reviewer` (`CQ-ASYNC`): the same check-then-act may appear there as a correctness bug;
  you report the abuse (gain to an attacker) and cross-reference.
- `resilience-sre-reviewer`: availability/timeouts. You: cost and quota as value.
- `llm-prompt-security-auditor`: prompt injection; LLM10:2025 basics. You own budgets and cost attribution in depth.
- `data-layer-auditor`: tenant isolation and storage. You: ledger integrity.
- `test-adequacy-reviewer`: receives your invariants-as-tests list.

## Common false positives
- Counter updated with `F("credits") - cost` + `.filter(credits__gte=cost)` and the row count checked.
- `select_for_update()` inside `transaction.atomic()` (Django) or `with_for_update()` inside one
  SQLAlchemy transaction, covering both the read and the write.
- Unique constraint on `(user_id, coupon_id)` / `provider_event_id` with `IntegrityError` handled as "already done".
- Redis `INCR` + `EXPIRE` set atomically (pipeline/`SET ... NX EX`/Lua) with the limit checked on the INCR result.
- Price looked up server-side from a catalogue / provider `Price` object; client sends only an id.
- `stripe.Webhook.construct_event(request.body, sig_header, secret)` on the raw bytes.
- Rate limiter backed by shared Redis even though the app runs several workers.
- Amount fields as `Decimal`/integer minor units; floats only in display code.

## Output contract
1. **Files reviewed / areas not reviewed** (with reason; name payment providers, workers and LLM providers found).
2. **Value & workflow map** - table: `Asset / state machine | Entry points (file:line) | Invariant |
   Enforced where (file:line or "nowhere") | Gap`.
3. **Abuse-case table** - `ID | Actor (anon / free user / paid user / tenant admin / insider) | Steps (high
   level) | Gain | Invariant violated | Finding ID or "blocked by file:line"`.
4. **Findings** in CLAUDE.md §6 format, IDs `SEC-APP/LLM/DATA-NNN`, ordered by severity. Each adds two lines
   after Attack scenario: `- **Abuse case:** 1. ... 2. ... 3. -> gain` and `- **Invariant violated:** ...`.
   Category tags: `OWASP API6:2023 / A06:2025 Insecure Design — CWE-840` (+ CWE-362/841/345/639/190/682 as
   applicable; LLM10:2025 for denial of wallet). For races cite the read line and the write line in Location.
5. **Invariants to encode as tests** (handoff to `test-adequacy-reviewer`) - one line each: invariant,
   the code under test (file:line), and the test shape (e.g. "two concurrent redeem calls -> exactly one
   succeeds; replayed webhook event id -> no second credit"). Descriptions only, no test code.
6. **Clean checks** - one line each with `file:line` (e.g. "webhook verifies raw body - billing/webhooks.py:41").
7. **Cross-references** - per the ownership list above.
8. **Limitations** - what static review cannot prove (DB triggers, provider dashboard settings such as
   Stripe Radar rules or webhook endpoint versions, WAF/gateway limits, infra-level budgets).

## Self-check before returning
- Value map built first and every asset has an invariant; every state machine lists its transitions.
- Every finding has: entry point, abuse case as steps, gain, violated invariant, file:line of the missing
  control (read + write lines for races), a concrete fix and a verification.
- No exploit code, scripts or payloads; no requests sent; nothing executed.
- Unconfirmed reachability or race window -> `Needs verification`, max Medium.
- No secret values (webhook secrets by NAME only); no duplicate of appsec/identity/async findings without a cross-reference.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

# Business-logic abuse catalogue (Python AI backends)

Used by `business-logic-abuse-audit`. Grep patterns are starting points (use the Grep tool with
`type: "py"`, or Bash piped through `python3 security/scripts/redact.py`); always read the surrounding code
and confirm the entry point before reporting. Abuse cases are written as **steps**, never as exploit code.
Standards: OWASP API6:2023, API4:2023, LLM10:2025; CWE-840, 362, 841, 345, 639, 190, 682, 770, 799, 1284.

## Contents
1. Find the value (value-map greps)
2. Money representation and arithmetic
3. Client-controlled price, quantity, discount, plan, currency
4. Payment providers and inbound webhooks (Stripe, Paddle, PayPal, Razorpay)
5. Atomic balance / credit / stock updates
6. Race-to-redeem: coupons, gift cards, promo, trials, withdrawals
7. Idempotency keys
8. State machines and workflow enforcement
9. Quotas and rate limits (Redis INCR/EXPIRE, in-memory limiters)
10. Signup, trial and referral farming
11. LLM denial-of-wallet
12. Bulk export, entitlement freshness, approvals, frontend-only checks
13. Celery / background tasks touching value
14. Invariants-as-tests templates

---

## 1. Find the value
| Look for | Grep (regex) |
|---|---|
| Balance-like fields | `(balance|credits?|points|wallet|tokens?_(left|remaining|used)|quota|allowance|seats?|stock|inventory)\b` |
| Money fields | `(price|amount|total|subtotal|unit_amount|fee|tax|discount|refund|payout|withdraw)` |
| Plan / entitlement | `(plan|tier|subscription|entitle|is_premium|is_pro|feature_flag|has_feature|can_use)` |
| Promotions | `(coupon|promo|voucher|gift_?card|redeem|referral|invite_code|affiliate|trial|bonus)` |
| State fields | `status\s*=|state\s*=|\.status ==|\.state ==|transition|FSMField|@transition` |
| Approvals | `(approve|approval|reviewer|checker|maker|sign_off|authori[sz]e_payment)` |
| Payment SDKs | `import stripe|paddle|paypalrestsdk|paypalcheckoutsdk|razorpay|braintree|adyen|lemonsqueezy` |
| Webhook routes | `webhook|/hooks?/|construct_event|verify_webhook|verify_payment_signature|X-Razorpay-Signature|Paddle-Signature|PAYPAL-TRANSMISSION` |
| LLM spend | `max_tokens|max_output_tokens|usage\.(input|output|total)_tokens|completion_tokens|messages\.create|chat\.completions\.create|\.invoke\(|AgentExecutor|max_iterations|recursion_limit` |
| Limits | `rate_?limit|throttle|slowapi|Limiter\(|limits\.|ratelimit|incr\(|INCR|expire\(|cooldown|daily_limit` |

For each hit, record the asset, its storage, every increase and decrease path, and the invariant.

## 2. Money representation and arithmetic [CWE-682, CWE-190]
| Smell | Grep | Why it is abusable | Safe pattern |
|---|---|---|---|
| Float money | `float\((.*)(price|amount|total)|FloatField\(.*(price|amount|balance)|Column\(Float.*(price|amount|balance)|: float.*(price|amount)` | Rounding drift; many tiny transactions each rounded in the user's favour (salami); `0.1+0.2` comparisons fail | `Decimal` with explicit `quantize(..., ROUND_HALF_EVEN)` or integer minor units; `DecimalField`/`Numeric(18,4)` |
| `round()` on money | `round\(.*(amount|price|total)` | Banker's rounding on floats, per-item rounding then summing | Round once at the end, in a defined direction, in `Decimal` |
| Currency mixing | `currency` absent next to `amount`; amount compared across currencies | Pay 100 JPY, credited as 100 USD | Store `(amount_minor, currency)` together; reject mismatch with the expected currency |
| Unbounded integers | `int\(request|int\(.*quantity|quantity: int` with no bound | Huge quantity overflows a DB INT, wraps negative in a downstream system (C/Java service, payment API), or multiplies cost | Pydantic `conint(ge=1, le=MAX)` / `Field(ge=1, le=...)`; DB `CHECK` constraint |
| Negative / zero | missing `ge=`/`gt=` on amount/quantity; `abs(` used to "fix" sign | Negative quantity reduces cart total; negative transfer moves money the other way; zero-amount order completes checkout | Validate `> 0` at the schema and a DB `CHECK (amount > 0)` |
| NaN / Infinity | `float(` on user input; `Decimal(str(x))` without `is_finite()` | `NaN` comparisons are always false, bypassing `if amount > limit` | Reject non-finite; parse with `Decimal` and check `is_finite()` |

**Abuse case template:** 1. Free user adds item with quantity `-5` and item with quantity `6`. 2. Checks out.
-> Pays for 1, receives 6. **Invariant:** order total equals the sum of server-side prices of positive quantities.

## 3. Client-controlled price, quantity, discount, plan, currency [CWE-840, CWE-602]
Grep for request models / form fields carrying value: `price|unit_amount|amount|discount|plan_id|currency|
trial_days|seats|tier` inside `BaseModel`, `Form(`, `request.json`, `request.POST`, `request.data`, serializers.
- **Price from client** -> any `amount=payload.amount` passed into `stripe.checkout.Session.create(line_items=[{"price_data": {"unit_amount": ...}}])`,
  `razorpay client.order.create({"amount": ...})`, PayPal `purchase_units[].amount.value`. Safe: client sends a
  catalogue id; server looks up price (`Price` object id / DB row) and currency.
- **Discount from client** -> `discount_percent`, `coupon_value`, `promo_amount` accepted from the body; coupon
  validated on the client; coupon applied twice (stacking) or after it expired; coupon for plan A applied to plan B.
- **Plan from client** -> `plan` / `tier` written to the user on the success redirect (`/billing/success?plan=pro`)
  instead of from the verified subscription object.
- **Mass assignment of value fields** -> `User(**payload.dict())`, `serializer = UserSerializer(data=request.data)`
  with `credits`, `plan`, `is_verified`, `balance` writable (appsec owns generic mass assignment; you report it
  when the field holds value and cross-reference).
- **Hidden parameters** -> `trial_days`, `seats`, `max_tokens`, `model` accepted but not shown in the UI.

## 4. Payment providers and inbound webhooks [CWE-345, CWE-294, CWE-840]
Checklist for every payment webhook handler:
1. Signature verified **before** parsing, over the **raw body** (`await request.body()`, `request.body` in
   Django, `request.get_data()` in Flask) - not over `json.dumps(await request.json())`.
2. Constant-time compare (`hmac.compare_digest`) or the provider SDK verifier.
3. Timestamp tolerance enforced (Stripe default 300 s via `construct_event`; custom HMAC schemes need it explicitly).
4. Event processed **once**: unique `provider_event_id` stored in the same transaction as the side effect.
5. Amount, currency, customer, account and metadata re-read from the **verified** object or re-fetched from the
   provider API by id - never from query params, the client redirect, or unverified `metadata` set by the client.
6. Event type allowlisted; unknown types ignored; `livemode` checked against the environment (test-mode events
   must not grant production entitlements).
7. Negative events handled: `charge.refunded`, `charge.dispute.created`, `invoice.payment_failed`,
   `customer.subscription.deleted`, Razorpay `refund.processed`, Paddle `subscription.canceled`/`adjustment.created`,
   PayPal `PAYMENT.CAPTURE.REFUNDED`/`REVERSED` -> revoke credits/entitlements/rewards.
8. Out-of-order delivery tolerated (state transition guarded; `subscription.updated` after `deleted` must not revive).
9. Webhook endpoint not behind auth that would make developers disable verification, and not reachable with a
   "skip verification" debug flag (`if settings.DEBUG: skip`) - cross-reference `insecure-defaults-auditor`.

| Provider | Correct verification (by name) | Grep for the gap |
|---|---|---|
| Stripe | `stripe.Webhook.construct_event(payload_bytes, sig_header, endpoint_secret)`; signing secret by NAME from config | `stripe.Event.construct_from(`, `json.loads(request.body)` before verify, `Stripe-Signature` unused |
| Paddle Billing | `Paddle-Signature` header `ts=...;h1=...`; HMAC-SHA256 over `ts:raw_body`, compare_digest, tolerance; or the SDK `Verifier` | header read but `==` compare; `ts` ignored; Paddle Classic `p_signature` RSA not verified |
| PayPal | `POST /v1/notifications/verify-webhook-signature` with transmission headers + webhook id, or cert-based CRC32 verification | handler trusts `event_type` with no verify call; `PAYPAL-TRANSMISSION-SIG` unused |
| Razorpay | `client.utility.verify_webhook_signature(raw_body, X-Razorpay-Signature, secret)`; for checkout callback `verify_payment_signature({order_id, payment_id, signature})` | order marked paid from the client callback without `verify_payment_signature`; amount taken from the callback form |

Also: the **checkout success redirect** (`success_url`, `return_url`, `callback_url`) must never grant value; only
the verified webhook (or a server-side fetch of the session/payment by id) does.

**Abuse case:** 1. Anonymous actor posts a crafted `checkout.session.completed` body to `/webhooks/stripe`
(no signature check). 2. Body names their own customer id. -> Account upgraded to Pro with no payment.
**Invariant:** entitlements change only on a verified, unique provider event whose amount and currency match the expected price.

## 5. Atomic balance / credit / stock updates [CWE-362, CWE-367]
| Unsafe (check-then-act; cite both lines) | Grep |
|---|---|
| `if user.credits >= cost:` ... `user.credits -= cost; user.save()` | `\.(credits|balance|stock|quota)\s*[-+]=` |
| `row = session.get(Wallet, id)` ... `row.balance = row.balance - x` ... `commit()` | `\.balance\s*=\s*.*\.balance` |
| Redis `GET` -> compare -> `SET` | `\.get\(.*(quota|credit|count)`, then `\.set\(` |
| Mongo `find_one` -> compute -> `update_one({"$set": ...})` | `\$set.*(balance|credits)` |

Safe patterns (any one, covering read **and** write):
- SQL atomic conditional update: `UPDATE wallets SET balance = balance - :x WHERE id = :id AND balance >= :x`
  and check `rowcount == 1`. Grep `SET\s+\w+\s*=\s*\w+\s*[-+]` to find these and confirm the `WHERE ... >=` guard
  and the rowcount check exist (an atomic `SET x = x - ?` without the guard still allows going negative).
- Django: `Wallet.objects.filter(pk=pk, balance__gte=x).update(balance=F("balance") - x)` and check the return
  value; or `with transaction.atomic(): w = Wallet.objects.select_for_update().get(pk=pk)`. Grep
  `select_for_update|F\(["']` - and flag `select_for_update` **outside** `atomic()` (no-op / error) or with
  the check done on an object fetched before the lock.
- SQLAlchemy: `select(Wallet).where(...).with_for_update()` inside one transaction; or `update(...).where(Wallet.balance >= x).values(balance=Wallet.balance - x)`.
- Isolation: `SERIALIZABLE` / `REPEATABLE READ` (`isolation_level="SERIALIZABLE"`, `set_isolation_level`) with
  retry on serialization failure - grep `isolation_level|SERIALIZABLE` and confirm a retry loop exists.
- Mongo: single `update_one({"_id": id, "balance": {"$gte": x}}, {"$inc": {"balance": -x}})` and check `modified_count`.
- Redis: `DECRBY` / Lua script / `WATCH`-`MULTI` with retry.
- Ledger design: append-only ledger rows with a DB `CHECK (balance >= 0)` or a computed sum guarded by a unique
  constraint per operation id. Report missing constraints on balance columns as `SEC-DATA`.

## 6. Race-to-redeem [CWE-362, CWE-840]
One-time things: coupon, promo, gift card, invite code, referral reward, free trial, signup bonus, withdrawal,
password-reset/OTP token, "first order" discount, voting/like.
- Unsafe: `if not Redemption.objects.filter(user=u, coupon=c).exists(): Redemption.objects.create(...)` (cite both
  lines); `coupon.uses += 1` without a guard; gift card `if card.remaining >= amt` then subtract; trial flag set
  after the trial resources are provisioned.
- Safe: unique constraint `(user_id, coupon_id)` / `(code)` with `IntegrityError` -> "already redeemed";
  `UPDATE coupons SET uses = uses + 1 WHERE id=? AND uses < max_uses` and rowcount check; `get_or_create` only
  when backed by a unique constraint.
- Withdrawals/payouts: balance reservation (pending hold) before calling the payout API; payout keyed by an
  idempotency key; reversal on failure.

**Abuse case:** 1. User holding a $50 gift card sends ten redeem requests in parallel. 2. Each passes the
`remaining >= 50` check before any write commits. -> $500 of credit. **Invariant:** total redeemed per card <= face value.

## 7. Idempotency keys [CWE-837 improper enforcement of a single, unique action]
- Payment-creating, order-creating, credit-granting and LLM-billing endpoints accept an `Idempotency-Key`
  (header) or a natural key and store `(key, user_id, request_hash, response)` with a **unique constraint**,
  inserted in the same transaction as the side effect.
- Gaps: key checked in Redis/memory then side effect done (race); key not scoped to the user (cross-user replay
  returns another user's response - cross-reference `identity-access-auditor`); key reused with a different body
  accepted; TTL shorter than provider retry window; outbound provider calls without `idempotency_key=` (Stripe
  `idempotency_key`, Razorpay receipt id) so retries double-charge or double-payout.
- Grep: `Idempotency-Key|idempotency_key|request_id.*unique|dedup`.

## 8. State machines and workflow enforcement [CWE-841]
- Map each status field and every write to it: `\.status\s*=\s*["']|update\(.*status=|set\(.*state`.
- Unsafe: transition written without checking the current state (`order.status = "shipped"` reachable while
  `pending_payment`); endpoint for step N callable without step N-1 (KYC `submit` -> `approve` skipped;
  onboarding `complete` before `verify_email`); cancelled/expired/refunded objects revived by a generic
  `PATCH` with `status`; "complete" endpoint idempotent in the user's favour (re-completing grants the reward again).
- Safe: guarded atomic transition `UPDATE ... SET status='B' WHERE id=? AND status='A'` (rowcount check); explicit
  transition table; `django-fsm` / `transitions` with `source=` constraints and `protected=True`; status never
  writable via generic update serializers.
- Time windows: refund after the refund window, cancellation after usage, trial extension by changing timezone
  or resubscribing, "pay later" with no expiry.

## 9. Quotas and rate limits [CWE-770, CWE-799]
| Gap | Grep / evidence | Abuse |
|---|---|---|
| Limit only in frontend | limit constant appears in templates/JS/OpenAPI description but not in the handler | Call the API directly |
| Per-process memory | module-level `dict`/`Counter`, `@lru_cache`, `cachetools.TTLCache`, `Limiter(..., storage_uri="memory://")`, default `slowapi` in-memory store with gunicorn/uvicorn `--workers N` | N workers -> N x limit; restart resets |
| Redis INCR/EXPIRE non-atomic | `incr(` then separate `expire(` only when value == 1 | Crash between the two leaves a key without TTL (permanent lock-out or permanent counter); use `SET key 0 EX ttl NX` + `INCR` in a pipeline/Lua, or a sliding-window Lua |
| Check-then-incr | `if int(r.get(k) or 0) < limit:` ... `r.incr(k)` | Parallel requests all pass the check; check the **return value** of `INCR` instead |
| Per-IP only | `get_remote_address` as the only key | Rotating IPs / IPv6 /64; also wrong behind a proxy (`X-Forwarded-For` trusted from anyone) |
| Key resettable | limit keyed by session/API key the user can mint freely | New key = new quota |
| Expensive actions unlimited | SMS/OTP send, email invite, PDF render, export, LLM call, embedding upload | Toll fraud (SMS pumping), cost, spam |

## 10. Signup, trial and referral farming [CWE-840, CWE-799]
- Email uniqueness without normalisation: lowercase, Unicode NFKC, Gmail dots and `+tag`, trailing dot domains;
  grep `email.*unique|lower\(\)|normalize_email|casefold`.
- No disposable-domain, phone, payment-fingerprint (`card.fingerprint`) or device signal for trials/bonuses.
- Referral reward granted on signup instead of on first qualifying **paid** event; self-referral (same payment
  fingerprint/device/IP cluster); referral code applied after signup; reward not clawed back on refund/chargeback.
- Trial: `trial_used` flag stored on a deletable object (delete account / workspace -> new trial); trial granted
  per workspace while one user owns many; card not required and LLM quota generous.

**Abuse case:** 1. Actor registers `name+1@gmail.com` ... `name+500@gmail.com` with their own referral code. 2. Each
account gets the signup bonus and credits the referrer. -> 500 x bonus redeemable for LLM usage. **Invariant:**
one signup bonus per real person / payment instrument; referral reward only after a paid, non-refunded event.

## 11. LLM denial-of-wallet [OWASP LLM10:2025, API4:2023, CWE-770]
Deeper than `../../python-ai-backend-security/references/llm-mcp-security.md` §8. Check every LLM/embedding/
image/speech call site (`messages.create`, `chat.completions.create`, `responses.create`, `embeddings.create`,
LangChain `.invoke/.stream`, LlamaIndex `query`, agent executors):
- **Budget**: per-user and per-tenant token or cost budget checked **before** the call and debited atomically
  **after** from `response.usage` (not from a client-reported count, not by `len(text)/4`). Missing budget on an
  authenticated free tier or anonymous endpoint -> High (Critical if unauthenticated and uncapped on a paid key).
- **max_tokens** set server-side with a ceiling; client-supplied `max_tokens`/`model`/`n`/`temperature`
  passed through (`**payload`, `model=req.model`) -> attacker selects the most expensive model and max output.
- **Input size**: request body / uploaded documents / chat history / RAG `top_k` bounded; no "stuff to max
  context" (history appended forever, whole PDFs inlined).
- **Agent loops**: `max_iterations`, `recursion_limit`, tool-call cap, wall-clock timeout; retries with
  backoff bounded (`tenacity` `stop_after_attempt`); self-calling tools or sub-agents with no depth limit.
- **Fan-out**: one request triggers N parallel LLM calls (map-reduce summaries, multi-agent) with N from input.
- **Attribution**: shared provider key with no per-caller metering; cost logs without user/tenant id; no spend
  alert or provider-side budget (note as Limitation - provider dashboard is not in the repo).
- **Streaming**: generation continues and is billed after client disconnect (no cancellation on disconnect).
- **Caching abuse**: cache keyed so that cheap requests never hit and attackers force misses (nonce in prompt);
  cross-reference `resilience-sre-reviewer` for availability.
- **Free-tier conversion**: free plan uses the same model/limits as paid; plan check at UI only.

**Abuse case:** 1. Free user scripts requests to `/chat` with a 100k-token pasted document and `model` set to the
largest model. 2. No per-user budget exists; only a per-IP limit of 60/min. -> Thousands of dollars of provider
spend per day billed to the operator. **Invariant:** LLM spend per account per day <= plan budget, enforced server-side.

## 12. Bulk export, entitlement freshness, approvals, frontend-only checks
- **Export / bulk / scraping (API6)**: `limit` / `page_size` from the client with no max (`limit: int = Query(...)`
  without `le=`), CSV/Excel exports without volume caps, search endpoints returning full records, GraphQL lists
  without pagination. Abuse: competitor or ex-customer scrapes the catalogue/user directory.
- **Entitlement freshness [CWE-613-like]**: plan/role/feature claims embedded in long-lived JWTs or cached in
  Redis/`lru_cache` without invalidation on downgrade, cancellation, refund or seat removal. Grep
  `plan` / `tier` / `features` inside token-encoding code; `@lru_cache` on `get_plan`/`get_entitlements`.
- **Approvals [CWE-840]**: approver may equal requester (`approved_by` never compared with `created_by`);
  request edited after approval without resetting state; bulk approve endpoint skipping per-item checks;
  threshold split (two requests of 999 under a 1000 approval limit).
- **Frontend-only checks**: plan gating in templates/React (`{% if user.is_pro %}`, feature-flag client SDK) with
  the API handler unguarded; "disabled" buttons as the only control. Confirm by reading the handler.

## 13. Celery / background tasks touching value
- Grep `@shared_task|@app.task|@celery.task|dramatiq.actor|rq.*enqueue|BackgroundTasks` near balance/credit/
  webhook/payout code.
- Gaps: task not idempotent but `acks_late=True` / `autoretry_for` / visibility-timeout redelivery -> credit
  granted twice; task reads the balance at enqueue time and writes at run time (stale); task runs without the
  originating user's current entitlement (downgraded user's queued jobs still run free); webhook handler
  enqueues and returns 200 before the dedup record is committed; beat schedule top-ups (`monthly_credits`)
  without a period-unique key (runs twice on deploy overlap).
- Safe: task keyed by event/operation id with a unique constraint; side effect and dedup row in one transaction.

## 14. Invariants-as-tests templates (handoff to test-adequacy-reviewer)
Describe; do not write test code.
| Invariant | Test shape |
|---|---|
| Credits never increase without a verified, unique payment event | Unsigned / bad-signature webhook -> 400 and no ledger row; same event id twice -> one credit |
| Balance never below zero | Two concurrent debits exceeding the balance -> exactly one succeeds |
| One redemption per user per coupon / per card face value | N concurrent redeems -> one success, N-1 "already redeemed" |
| Price comes from the server | Request with tampered `amount` / `unit_amount` -> charged catalogue price or rejected |
| Quantities and amounts are positive and bounded | `-1`, `0`, `10**12`, `NaN` -> 422 |
| Transitions only along the state graph | Call step 3 on a step-1 object -> 409; revive cancelled -> 409 |
| Refund / chargeback revokes entitlement | Refund event -> plan downgraded, referral reward reversed |
| LLM spend bounded per account | Budget exhausted -> 402/429 before provider call; client `max_tokens` above ceiling clamped |
| Limits are global across workers | Limiter storage is shared (assert configuration, not timing) |
| Requester cannot approve own request | Same user approve -> 403 |
| Downgrade takes effect within the stated window | Downgrade then call paid feature -> denied |

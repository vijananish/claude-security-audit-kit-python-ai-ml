---
name: crypto-code-audit
description: Static cryptography review for Python backends - password hashing, symmetric and asymmetric primitives and modes (ECB, static or reused IV/nonce, unauthenticated encryption), key generation, storage and rotation, randomness, TLS settings in code and config (verify=False, unverified contexts, minimum TLS version, cipher strings in nginx/uvicorn/gunicorn config), JWT and token signing, HMAC comparison, and a crypto inventory with post-quantum notes. Preloaded by the crypto-auditor subagent; use directly for "review our encryption/hashing/TLS code". No live TLS scanning.
---

# Cryptography code review (OWASP A04:2025 Cryptographic Failures)

Topics adapted from skill 13-crypto-analysis in github.com/Masriyan/Claude-Code-CyberSecurity-Skill
(MIT, author Masriyan), limited to static review: no `openssl s_client`, sslyze, testssl.sh or live
handshakes (CLAUDE.md §3 rules 7 and 11). Standards: NIST SP 800-63B (passwords), SP 800-52r2 (TLS),
SP 800-57 (keys), OWASP Cryptographic Storage and Password Storage cheat sheets, FIPS 203/204/205 (PQC).

## Workflow
1. **Inventory** - Grep (`type: py`) for `hashlib`, `hmac`, `secrets`, `random`, `cryptography`,
   `Crypto.` / `Cryptodome`, `nacl`, `jwt`, `jose`, `passlib`, `bcrypt`, `argon2`, `ssl.`, `verify=`,
   `create_default_context`, `CERT_NONE`, `check_hostname`, `PROTOCOL_`, `Fernet`, `AES`, `RSA`, `ECDSA`.
   Build a crypto inventory: purpose | primitive | mode | key size/curve | key source | file:line.
2. **Passwords** - argon2id (memory >= 19 MiB, t >= 2) or bcrypt (cost >= 12; 72-byte input limit
   handled) or PBKDF2-HMAC-SHA256 (>= 600k iterations); never MD5/SHA-1/SHA-256 unsalted or fast hashes.
3. **Symmetric** - AEAD (AES-GCM, ChaCha20-Poly1305, Fernet); flag ECB, CBC without MAC, static or reused
   IV/nonce, nonce from `random`, home-made padding or "XOR encryption".
4. **Asymmetric and signing** - RSA >= 3072 for new keys (2048 legacy), OAEP not PKCS#1 v1.5 for
   encryption, PSS for signatures; Ed25519/P-256; JWT `algorithms` pinned, no `none`, no HS/RS confusion,
   secrets of adequate length.
5. **Randomness** - tokens, reset codes, API keys, session IDs from `secrets`, never `random` or `uuid1`.
6. **Comparison** - MACs, tokens and signatures compared with `hmac.compare_digest`.
7. **Keys** - generated, stored (KMS/secrets manager, not source), rotated, separated per environment;
   key material never logged or sent to an LLM (INV-02/03/05).
8. **TLS in code and config** - `verify=False`, `CERT_NONE`, `check_hostname=False`, custom CA bundles,
   `minimum_version` below TLS 1.2, weak cipher strings in nginx/uvicorn/gunicorn/Helm ingress files,
   HSTS on the edge config if present.
9. **Post-quantum readiness (Info)** - list long-lived confidentiality uses of RSA/ECDH for a migration
   note (hybrid X25519+ML-KEM where the stack supports it); not a vulnerability by itself.

## Common false positives
MD5/SHA-1 used for non-security checksums, cache keys or ETags; `random` in simulations or jitter;
`verify=False` only in tests against a local mock; Fernet (already AEAD).

## Output contract
1. Files reviewed / areas not reviewed.
2. Crypto inventory table.
3. Findings in CLAUDE.md §6 format, area `APP` (crypto in request paths) or `CONF` (TLS/config), each
   stating primitive, key size or curve, mode, and the upgrade path; CWE (e.g. CWE-327, 328, 329, 330, 916, 295).
4. Clean checks.

## Self-check before returning
Every finding says what the primitive protects; a weak hash used for a non-security purpose is not reported.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.

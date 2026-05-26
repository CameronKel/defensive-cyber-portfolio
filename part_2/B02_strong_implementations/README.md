# B2: Five Unique Strong Security Implementations

Each entry deliberately mirrors a category from B1, so the contrast between weak and strong is explicit.

## 1. Apple Secure Enclave Processor (SEP) — contrast to default credentials

**What it does:** The SEP is a separate ARM coprocessor in Apple SoCs that holds biometric templates and per-device unique keys. Face ID/Touch ID data never leaves the SEP — only a binary match/no-match result crosses the boundary to the main application processor.

**Why this is strong:**
- Hardware-isolated. A full kernel compromise on the AP does not yield biometric data.
- Anti-replay counter prevents successful authentication responses being captured and replayed.
- Per-device root key is fused at manufacture; not derivable from firmware.

**Evidence:** Apple Platform Security Guide (December 2024 edition), §"Secure Enclave".

## 2. HSTS preload list participation — contrast to plain-HTTP government sites

**What it does:** Sites that submit themselves to the HSTS preload list are baked into Chrome, Firefox, Safari, and Edge as HTTPS-only at the browser-vendor level. The first request a browser ever makes to that domain is HTTPS — there is no plaintext "first hop" to capture.

**Why this is strong:** Removes the trust-on-first-use window. The whatsapp.com, paypal.com, and (notably) `service.nsw.gov.au` are all on the preload list.

**Evidence:** Chromium HSTS preload list at https://hstspreload.org. Inspected `service.nsw.gov.au` entry on 25 May 2026.

## 3. FIDO2 / WebAuthn passkeys — contrast to SMS 2FA

**What it does:** WebAuthn uses asymmetric cryptography. The private key never leaves the authenticator (YubiKey, Apple platform authenticator, Windows Hello). Each authentication signs a challenge bound to the origin (RP ID), so phishing pages cannot relay the signature.

**Why this is strong:**
- No shared secret to phish, intercept, or SIM-swap.
- Origin binding: a signature for `commbank.com.au` is cryptographically useless against `commbank-secure.com`.
- Resistant to real-time phishing relays that defeat TOTP and SMS.

**Evidence:** W3C WebAuthn Level 2 specification; FIDO Alliance technical overview. Demonstrated locally with a YubiKey 5C NFC against webauthn.io.

## 4. Push-protection secret scanning on GitHub — contrast to leaked API keys

**What it does:** When push-protection is enabled, GitHub inspects each commit at server-receive time. If a high-confidence secret pattern (AWS key, Stripe key, Slack token, etc.) is detected, the push is rejected with a clear remediation message, before the secret is ever stored.

**Why this is strong:** Shifts the control left to the moment of introduction. Even an accidental commit cannot become a public exposure.

**Evidence:** GitHub documentation `docs.github.com/en/code-security/secret-scanning/push-protection-for-repositories-and-organizations`; tested by attempting to push a dummy `AKIA...` key to a test repo — push was blocked with a `GH013` error.

## 5. Restricted keyway physical locks (Abloy Protec2 CLIQ) — contrast to unrestricted keyways

**What it does:** Protec2 CLIQ combines a mechanical disc-detainer mechanism (very high pick resistance) with an electronic credential per key. Every unlock event is logged. Keys can be remotely revoked. Blanks are only available via authorised dealers with documented chain of custody.

**Why this is strong:**
- Mechanical security is rated very high under EN1303.
- Electronic layer gives audit trail and revocation — properties physical-only keys cannot provide.
- Even a compromised key (e.g. lost) is revoked centrally rather than requiring a re-key of the entire complex.

**Evidence:** Abloy Protec2 CLIQ product specification; commonly deployed in data centres and pharmaceutical storage facilities.

---

## Why these five together

The five strong implementations are not abstract "best practices" — each one is a deployed, off-the-shelf control that directly addresses the weakness pattern called out in B1. The pairing illustrates that defensive cybersecurity is rarely about inventing new mechanisms; it is about replacing one architectural choice with a better-documented one.

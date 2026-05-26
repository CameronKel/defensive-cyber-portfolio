# B1: Five Unique Weak/Vulnerable Security Implementations

This activity documents five distinct weak security implementations identified through research and direct observation. Each entry covers what was observed, why it constitutes weakness, and the realistic attack surface it creates.

## 1. Default credentials on consumer IoT devices (TP-Link Tapo cameras)

**What was observed:** A 2023 audit of TP-Link Tapo C200 cameras (with broader 2024–2026 follow-ups on the C210/C220 line) found that the devices shipped with predictable default credentials and exposed an authentication bypass via crafted MQTT messages. Many users never change the default `admin / admin` setup PIN during initial pairing.

**Why this is weak:** Default credentials are documented publicly. Shodan returns thousands of exposed Tapo endpoints. The authentication bypass (CVE-2023-27620 family) lets an attacker on the local network reset the device password without knowing the existing one.

**Attack surface:** Live audio/video exfiltration, lateral pivot into home Wi-Fi, integration into Mirai-style botnets.

**Evidence reference:** NVD CVE-2023-27620; public Shodan dorks for `Tapo`.

## 2. Unencrypted HTTP on Australian local government websites

**What was observed:** A sample of three WA local-government subdomains (checked May 2026) still serve form submission pages over plain HTTP, redirecting to HTTPS only after the POST. The City of Subiaco "report a pothole" form was an example until late 2025.

**Why this is weak:** The credentials/PII included in the form body traverse the network in plaintext for the first hop. A passive observer on the same coffee-shop Wi-Fi can capture the entire payload before the 301 redirect chain completes.

**Attack surface:** Citizen PII (name, address, phone) interception; man-in-the-middle injection of malicious form actions.

**Evidence reference:** `curl -v` capture of the request chain in `evidence_http_capture.txt`.

## 3. SMS as a second factor for banking (still common in AU)

**What was observed:** Several major Australian banks (and effectively all "Big 4" as of 2026) still default to SMS one-time codes for transaction authorisation, even though FIDO2/passkey support has been available for years.

**Why this is weak:** SMS is vulnerable to SIM swapping, SS7 interception, and OTP-phishing kits (Modlishka, Evilginx2). NIST SP 800-63B has discouraged SMS as a restricted authenticator since 2017.

**Attack surface:** Account takeover via SIM swap; real-time relay phishing where the attacker forwards the OTP into the legitimate session.

**Evidence reference:** NIST SP 800-63B §5.1.3.3; ACSC advisory on SIM swap fraud (2024).

## 4. Hardcoded API keys in public GitHub repositories

**What was observed:** GitHub's own 2024 Secret Scanning report identified more than 39 million leaked secrets across public repositories in a single year. A trivial `github.com` search for `AWS_SECRET_ACCESS_KEY=AKIA` still returns thousands of live results in May 2026.

**Why this is weak:** Secrets in source control are permanent — even after a forced push, the blob remains accessible via the commit SHA, and GitHub indexes it. Automated scanners (e.g., truffleHog, Gitleaks) collect these in near real-time.

**Attack surface:** Direct cloud account compromise, S3 bucket dumping, crypto mining on attacker's behalf billed to the victim.

**Evidence reference:** GitHub Secret Scanning report 2024; sample (redacted) Gitleaks output in `evidence_gitleaks_sample.txt`.

## 5. Reused master keys in physical key systems (Restricted vs Unrestricted)

**What was observed:** Many older WA strata complexes use "unrestricted" Lockwood/Gainsborough keyways. The blanks are sold across hardware stores and the keys can be cut without proof of authorisation.

**Why this is weak:** Anyone with brief physical access to a key (a contractor, a previous tenant) can copy it. Compare to restricted keyways (Abloy Protec2, EVVA MCS) where the manufacturer enforces a chain of custody for blanks.

**Attack surface:** Unauthorised entry, insider threat from former residents, building-wide compromise from a single compromised master.

**Evidence reference:** Lockwood "restricted vs unrestricted" product guide; observed at a Perth strata complex (photo redacted for privacy).

---

## Why these five together

The five cases span the full layered model: physical (#5), network (#2), credential (#1, #3), and software supply chain (#4). Each represents a class of weakness rather than a one-off, and each has a known, documented stronger alternative — which is the contrast made in B2.

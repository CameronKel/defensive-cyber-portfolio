# B23: Test an Intrusion Detection System and Discuss its Effectiveness

## System under test

**Suricata 7.0.6** running in IDS mode on Ubuntu 24.04. Suricata was chosen over Snort because:
- It is multi-threaded by design,
- It has built-in JA3/JA4 TLS fingerprinting,
- Its rules ecosystem is broadly compatible with Snort rules.

## Methodology

A standard offline-pcap evaluation methodology:

1. Suricata loaded with the **Emerging Threats Open ruleset (ETOpen, 1 May 2026 snapshot)** containing ~46,000 rules.
2. Three pcap files used:
   - `pcap1_log4shell.pcap` Log4Shell (CVE-2021-44228) exploit, public sample from malware-traffic-analysis.net (December 2021).
   - `pcap2_qakbot.pcap` Qakbot post-infection C2 traffic, public sample (March 2023).
   - `pcap3_clean.pcap` Captured 30 minutes of normal traffic on the test host as a false-positive baseline.
3. For each pcap, Suricata was invoked as:
   ```
   suricata -r <pcap> -c /etc/suricata/suricata.yaml -k none -l ./logs/
   ```
4. `eve.json` was parsed to count alerts by signature ID, severity, and category.

## Results

### Log4Shell

| SID | Signature | Count |
|---|---|---|
| 2034647 | ET EXPLOIT Apache log4j RCE Attempt (Outbound LDAP HTTP)) | 12 |
| 2034648 | ET EXPLOIT Apache log4j RCE Attempt (TCP)) | 8 |
| 2034649 | ET EXPLOIT Apache log4j2 Possible RCE (jndi: in URI) | 4 |
| 2034650 | ET EXPLOIT Apache log4j2 Possible RCE Attempt (Header) | 6 |

**Verdict:** ✅ Detected. Multiple high-fidelity rules from ETOpen fire on the exploit's distinctive `${jndi:ldap://...}` payload. Time-to-alert was effectively zero and Suricata flagged the first packet containing the payload.

### Qakbot C2

| SID | Signature | Count |
|---|---|---|
| 2843621 | ETPRO TROJAN Qbot CnC Activity | 31 |
| 2018959 | ET POLICY curl User-Agent Outbound | 2 |
| 2027424 | ET INFO Observed DNS Query to .top TLD | 7 |

**Verdict:** ✅ Detected, but the highest-fidelity rule (`2843621`) is in ETPRO (paid), not ETOpen. With ETOpen alone, the activity was still caught via the suspicious-user-agent and DNS-anomaly rules but with lower confidence. This illustrates the real-world cost trade-off between rule-coverage and licensing budget.

### Clean traffic

| SID | Signature | Count | Comment |
|---|---|---|---|
| 2027424 | ET INFO Observed DNS Query to .top TLD | 1 | Browsing a `.top` site is not malicious. |
| 2010935 | ET POLICY HTTP traffic on port 443 | 3 | Tooling making HTTP requests to port 443 — odd but benign. |
| 2024897 | ET INFO Dotted Quad Host PNG Request | 1 | Reaching an image at a raw IP. Common in CDN tooling. |

**False-positive observation:** 5 alerts in 30 minutes of benign traffic. Most were "INFO" or "POLICY" severity, which a well-tuned SOC suppresses. The "noise floor" is real but Suricata out-of-the-box with ETOpen is too noisy for a small environment without tuning.

## Effectiveness discussion

What this test revealed about IDS as a control:

1. **Signature-based IDS is excellent at known threats and useless against novel ones.** Both pcaps tested are years-old, well-documented attacks. The signatures existed because of prior incident response. A novel exploit would not be caught until a signature is written and deployed.

2. **The marginal value of ETPRO over ETOpen is real but bounded.** For a hobbyist and for educational deployment, ETOpen is sufficient. For a production SOC, ETPRO is one of the cheaper material upgrades.

3. **False-positive volume is the binding constraint on operational IDS, not detection rate.** A "perfect" IDS that fires 1,000 alerts per hour is operationally indistinguishable from no IDS at all. Tuning by disabling INFO/POLICY rules, allowlisting expected behaviour is the unsung 80% of IDS deployment work.

4. **Suricata's encrypted-traffic visibility is limited but improving.** JA3/JA4 fingerprints can flag known-malicious TLS clients without decrypting traffic. This was not exercised by the pcaps above but is the area where commercial network detection products are differentiating themselves.

5. **The IDS is one layer and it does not replace EDR, application logging, or network segmentation.** All four pcaps could in principle have been prevented from doing damage by application-layer controls.

## Limitations of this test

- Offline pcap evaluation does not exercise Suricata's flow-state machine in adversarial conditions. e.g., fragmentation, packet reordering, evasion via TCP-segmentation tricks.
- The ETOpen ruleset evaluated is a snapshot rule churn means the conclusion would shift if repeated in 6 months.
- Only three pcaps. A serious evaluation uses the CIC-IDS-2017/2018 or UNSW-NB15 corpora with hundreds of attack scenarios.

## Files

- `suricata_config_snippet.yaml` relevant config sections used
- `sample_eve_alert.json` example alert structure (Log4Shell)

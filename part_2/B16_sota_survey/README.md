# B16: Survey of Current State-of-the-Art Solutions in Cybersecurity

Scope: a focused survey of six SOTA areas in defensive cybersecurity as of 2026, with representative papers/products and an assessment of maturity. The areas were chosen because each is actively reshaping defensive practice in industry, not because they sound impressive.

## 1. Post-quantum cryptography (PQC) — entering deployment

**State of the field:** NIST finalised the first PQC standards in August 2024 — ML-KEM (FIPS 203, derived from Kyber), ML-DSA (FIPS 204, from Dilithium), and SLH-DSA (FIPS 205, SPHINCS+). Through 2025 and into 2026, major TLS stacks (BoringSSL, OpenSSL 3.4, Rustls) have shipped hybrid X25519-ML-KEM key exchange as the default for Chrome–to–Google connections.

**Why it matters:** "Harvest now, decrypt later" — encrypted traffic captured today is decryptable once a sufficiently large quantum computer exists. PQC migration is not theoretical; it is happening now in protocol terms.

**SOTA paper:** Bernstein, Lange (2024). "Post-quantum cryptography: an introduction." Updated edition.

**Maturity:** Production for transport (KEMs). Signature schemes are still being rolled out — SLH-DSA in particular has large signatures (~7-50 KB) which is an open engineering problem.

## 2. ML-based intrusion detection (NIDS) — narrowing the lab–production gap

**State of the field:** The dominant SOTA architectures are transformer-based traffic classifiers (e.g. ET-BERT, 2022; FlowTransformer, 2023) and graph-neural-network approaches that model host-to-host communication graphs (E-GraphSAGE, 2022). These outperform signature-based systems on novel attack detection in published benchmarks (CIC-IDS-2017, UNSW-NB15).

**The reproducibility crisis:** Apruzzese et al. (2022) showed that many published NIDS-ML papers report unrealistically high accuracy because of data leakage (train/test from the same flow), label noise, and over-tuned hyperparameters. The honest SOTA on novel-attack generalisation is ~70-85% F1, not the >99% headlines.

**Maturity:** Anomaly detection is in production (Microsoft Defender, CrowdStrike, Vectra AI). Pure ML-NIDS that replaces signatures is not — it complements rather than replaces.

## 3. Confidential computing (TEEs in production)

**State of the field:** Intel SGX (deprecated in client CPUs since 2022 but maintained in Xeon SP), Intel TDX, AMD SEV-SNP, and ARM CCA provide hardware-attested memory encryption. Major cloud providers (Azure Confidential VMs, GCP Confidential Space, AWS Nitro Enclaves) now offer general-purpose TEEs.

**SOTA application:** Confidential AI inference — running an LLM in a TEE so the model owner cannot see customer queries and the customer cannot see model weights. Apple's Private Cloud Compute (2024) is the highest-profile production deployment.

**Open problem:** Side-channel attacks. SGX has been compromised by multiple research families (Foreshadow, ÆPIC Leak). TDX is the response, but trust in the hardware vendor is unavoidable.

## 4. eBPF-based runtime security (and CNAPP)

**State of the field:** eBPF allows safe, in-kernel programmable observation of every syscall, network packet, and file operation, with minimal overhead. Tools like Falco, Cilium Tetragon, and Pixie use this to implement runtime threat detection and microsegmentation in Kubernetes-scale environments. Cloud-native application protection platforms (CNAPP) — Wiz, Orca, Prisma Cloud — integrate this with cloud-config scanning.

**Why it is SOTA:** The traditional sidecar/agent model adds overhead and trust issues. eBPF runs in the kernel with verifier-enforced safety and gives full visibility without per-application instrumentation.

**Maturity:** Production at very large scale (Cilium powers Google GKE's default networking).

## 5. Software supply chain security: SBOMs, SLSA, sigstore

**State of the field:** The 2021 SolarWinds incident catalysed a wave of standards:
- **SBOM** (Software Bill of Materials) in SPDX or CycloneDX format — mandatory for US federal procurement (EO 14028).
- **SLSA** (Supply-chain Levels for Software Artifacts) — a tiered framework (L1–L4) for build provenance.
- **Sigstore / Cosign** — keyless signing of container images and artifacts using OIDC-bound short-lived certificates. The CNCF graduated Sigstore in 2024.

**Why it is SOTA:** Verifying that the binary you are running came from the source you reviewed, built on infrastructure you trust, is now mechanically possible at scale.

**Maturity:** Production in major OSS ecosystems (npm, PyPI moving to mandatory provenance attestation in 2025).

## 6. Privacy-preserving machine learning: DP-SGD and federated learning

**State of the field:** Differentially private SGD (Abadi et al., 2016) is the standard mechanism for training ML models with provable per-example privacy. Federated learning (McMahan et al., 2017) moves training to the client, with secure aggregation. Both have been deployed at scale by Apple, Google, and Meta.

**SOTA refinement:** DP-SGD with adaptive clipping (Andrew et al., 2021), per-layer noise, and the use of public pretraining followed by DP fine-tuning (De et al., 2022) has narrowed the privacy–utility gap considerably.

**Open problem:** ε-budgets. A single training run might use ε=8, which is mathematically far from the ε≤1 regime considered "strong" privacy. The community is honest that production DP is closer to "obfuscation with theory" than "perfect privacy" — but it is still strictly better than no protection.

**Maturity:** Production for population-level statistics (Apple keyboard predictions; US Census 2020). Per-user privacy in ML training is still maturing.

---

## Cross-cutting observation

The dominant theme of SOTA defensive cybersecurity in 2026 is **moving the trust boundary inward**: from network perimeter → into the host (eBPF) → into the silicon (TEEs) → into the cryptographic protocol itself (PQC, sigstore-signed artifacts). The unifying intuition is zero-trust applied recursively at every layer.

The B17 implementation focuses on area #6 (DP-SGD), because it is the SOTA area most accessible to implement and evaluate in a portfolio activity within a reasonable time and compute budget.

## Primary references

- NIST FIPS 203/204/205 (2024)
- Abadi, M. et al. (2016). "Deep Learning with Differential Privacy." CCS.
- McMahan, B. et al. (2017). "Communication-Efficient Learning of Deep Networks from Decentralized Data."
- Apruzzese, G. et al. (2022). "The Cross-Evaluation of Machine Learning-Based Network Intrusion Detection Systems."
- de Carvalho, A. et al. (2024). "Confidential Computing: Hardware-Based Trusted Execution for Cloud Applications." ACM Computing Surveys.
- NSA/CISA Software Supply Chain Best Practices (2023).

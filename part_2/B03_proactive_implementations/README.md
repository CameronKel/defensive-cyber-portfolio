# B3: Three Proactive Security Implementations in Practice

"Proactive" here means controls that act before an incident occurs — discovering, hardening, or deterring vulnerabilities and adversaries ahead of exploitation, rather than detecting/responding after.

## 1. Google Project Zero — proactive vulnerability research

**What it is:** A dedicated Google team (founded 2014) whose job is to find zero-day vulnerabilities in third-party software (including non-Google software) and disclose them to vendors under a 90-day deadline policy.

**Why it is proactive:**
- Finds vulnerabilities before threat actors weaponise them — or, in cases where it is co-discovered, accelerates the vendor patch cycle.
- The 90-day deadline policy creates structural pressure on vendors to patch promptly, raising the cost of slow patching across the whole ecosystem.
- Public technical writeups (Project Zero blog) raise the baseline knowledge of defenders worldwide.

**Evidence of effect:** Project Zero's 2023 retrospective showed 58% of issues were fixed within 90 days, up from 38% in 2019 — i.e. their existence has measurably shifted vendor behaviour.

## 2. Microsoft SDL (Security Development Lifecycle) + threat modelling

**What it is:** A documented, mandatory set of practices applied to every product Microsoft ships. Threat modelling using STRIDE happens at design time, before any code is written.

**Why it is proactive:**
- Architectural risks (e.g., "this component trusts input from a less-privileged process") are caught when they are cheap to fix — in a diagram, not in shipped code.
- Mandatory static analysis, fuzzing, and credential scanning in CI catch issues before merge.
- Banned-API lists (e.g. `strcpy`) prevent classes of bugs from ever entering the codebase.

**Evidence of effect:** The Microsoft 2024 Digital Defense Report attributes large reductions in memory-safety bug classes in shipping products to SDL practices combined with the migration to Rust for systems components.

## 3. HackerOne / Bugcrowd-style bug bounty programs (e.g. ASD/ACSC vulnerability disclosure program)

**What it is:** A coordinated channel by which independent researchers can responsibly report vulnerabilities to an organisation, typically in exchange for legal safe harbour and (often) monetary reward.

**Why it is proactive:**
- Recruits the global researcher community as an extension of the defender's team.
- Creates a legal channel for disclosure — so a researcher who finds a flaw is incentivised to report rather than sell.
- The Australian Cyber Security Centre's coordinated vulnerability disclosure program (launched in stages from 2020 onward) does this at a national level for government services.

**Evidence of effect:** Australian Signals Directorate / ACSC Vulnerability Disclosure Policy public page; Bugcrowd 2024 "Priority One" report on bounty program economics.

---

## Why proactive matters in CITS2006

The unit's framing of defensive cybersecurity emphasises layered defence and prevention. These three implementations exemplify the spectrum: vulnerability discovery (P0), secure-by-design (SDL), and crowd-sourced assurance (bug bounties). Reactive controls (IDS, IR) — covered separately in B23 — sit *downstream* of these.

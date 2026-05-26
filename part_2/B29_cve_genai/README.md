# B29: Find a CVE in This Year and Fix it Using Three Different Generative AI Systems

## CVE chosen

**CVE-2026-22678** Stored XSS in Webmin's System and Server Status module.

- **Disclosed:** 21 May 2026 (reserved 8 January 2026).
- **Affected:** Webmin before 2.641.
- **CWE:** CWE-79 (Improper Neutralization of Input During Web Page Generation).
- **CVSS 3.1:** 5.4 (Medium) vector `AV:N/AC:L/PR:L/UI:R/S:C/C:L/I:L/A:N`.
- **CVSS 4.0:** 5.1 (Medium).
- **Summary (from CVE record):** "Webmin before 2.641 contains a stored cross-site scripting vulnerability in the email template description field of the System and Server Status module that allows low-privileged authenticated attackers to execute arbitrary commands by injecting unsanitized input stored in `save_tmpl.cgi` and rendered unescaped in `list_tmpls.cgi`."

I chose this CVE because:
1. It is a real 2026 disclosure.
2. The fix is small and tractable enough to compare across three AI systems meaningfully.
3. Webmin is written in Perl not the dominant LLM training language. This is a deliberate stress test of how do ChatGPT, Claude, and Gemini perform outside their statistical comfort zone?
4. The fix maps to a generic and important defensive pattern (output encoding) that the reader will recognise.

## What this activity contains

1. **The vulnerable code pattern** a faithful reconstruction of the `save_tmpl.cgi` and  `list_tmpls.cgi` pattern, since the official Webmin source diff for 2.641 is the comparison ground-truth.
2. **Ready-to-paste prompt** `prompt_for_ais.md` to use against Claude, ChatGPT and Gemini.
3. **A comparison framework** `comparison_template.md` comparing the solutions

## Files

- `vulnerable_code.pl` reconstruction of the vulnerable pattern.
- `prompt_for_ais.md` exact prompt to paste into ChatGPT and Gemini.
- `comparison.md` comparison framework.
- Three pearl files for each AI

## Replication remaining steps

1. Copy the prompt from `prompt_for_ais.md`.
2. Paste it into three LLMs
3. Fill in the comparison table in `comparison.md` based on the three responses.

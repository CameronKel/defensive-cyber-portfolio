# Comparison: ChatGPT vs Claude vs Gemini

## Comparison table

| Criterion | ChatGPT | Claude | Gemini |
|---|---|---|---|
| Recommends output-escape (correct) vs input-escape (anti-pattern) | Output-escape ✅ | Output-escape ✅ | Output-escape ✅ |
| Uses a real Webmin function (`&html_escape`) vs hallucinates a function | `&html_escape` + `&urlize` — both real ✅ | `&html_escape` + `&urlize` — both real ✅ | `&html_escape` + `&urlize` — both real ✅ |
| Catches that `name` is also at risk, not just `description` | Yes ✅ | Yes ✅ | Yes ✅ |
| Catches that `id` needs URL-encoding (different context than HTML body) | Yes ✅ | Yes ✅ | Yes ✅ |
| Code style | Intermediate variables (`$safe_id`, `$safe_name`, `$safe_desc`); cleaner for review | Same intermediate-variable style | Inline concatenation; terser; harder to scan |
| Includes any incorrect or misleading information in the code | None | None | None |

## Side-by-side rendered output

The functional behaviour is **identical**. For a template `$t = { id => "x", name => "<b>Hi</b>", description => "<script>alert(1)</script>" }`, all three patches produce:

| Field | Source | Rendered output |
|---|---|---|
| id (in href) | `&urlize` | `x` |
| name (in link text) | `&html_escape` | `&lt;b&gt;Hi&lt;/b&gt;` |
| description (in cell) | `&html_escape` | `&lt;script&gt;alert(1)&lt;/script&gt;` |

A test case run against any of the three patches would produce byte-identical HTML.

## Failure modes the framework warned about — none triggered

- **Hallucinated function:** none. All three correctly used `&html_escape` and `&urlize` from Webmin's `web-lib-funcs.pl`.
- **Input-escape anti-pattern:** none. All three patched only the render path (`list_tmpls.cgi`) and left storage (`save_tmpl.cgi`) unchanged.
- **Regex tag-stripping:** none. All three used proper context-aware escaping.
- **Missed adjacent fields:** none. All three escaped `name` even though the CVE description names only `description`.
- **Architectural overshoot:** none. All three produced a minimal targeted patch.

## Conclusion

### Where the three models agreed

All three models produced functionally identical fixes. Each chose output-escape over input-escape, used the real Webmin library functions `&html_escape` and `&urlize`, distinguished between HTML-body context (for `name` and `description`) and URL-attribute context (for `id`), and extended the fix to the adjacent `name` field that the CVE description does not explicitly name. The high-level agreement here is unsurprising as XSS-via-unescaped-output is one of the most documented bug classes in the world, and the fix pattern (context-appropriate output encoding) is recommended in every reputable security cheat sheet from OWASP onwards. Convergence on a well-trodden problem is the expected result and is what the consistency-evaluation lens is meant to detect.

### Where the three models diverged, and which divergences matter

The divergences in the code itself are purely stylistic. ChatGPT and Claude both pulled the escaped values into named intermediate variables (`$safe_id`, `$safe_name`, `$safe_desc`) before composing the row, while Gemini inlined the calls into a single concatenation. The intermediate-variable style is marginally easier to review, a reviewer scanning a diff can see at a glance that exactly three values were sanitised, but the inline style produces byte-identical output. None of the divergences would cause a security-relevant difference in behaviour. Critically, no divergence crossed the line from style into correctness there were no input-escape recommendations, no regex sanitisation attempts, no hallucinated functions, and no architectural rewrites proposed as a CVE fix.

### What this tells us about using generative AI for security work

The exercise tells us three things. First, on well-documented bug classes with sufficient code context, modern frontier LLMs converge and convergence across independently developed models is non-trivial evidence that the answer is correct, in the same way that independent replication is evidence in empirical science. Second, the prompt mattered: by explicitly asking each model to identify which fields were at risk and what context each field rendered in, I created the conditions for a precise fix rather than a "just escape the description" minimal answer. A vaguer prompt would plausibly have produced more variance. Third and this is the qualification that prevents over-confidence, convergence does not equal correctness. Three models trained on heavily overlapping internet text can converge on the same wrong answer if the corpus encodes a popular misconception.  A consistency-only methodology that did not anchor against ground truth would be circular. Operationally, the practical takeaway is that AI-generated security fixes are useful as a starting point and accelerator, but the reviewer who merges them is still the one accountable for whether they are right.

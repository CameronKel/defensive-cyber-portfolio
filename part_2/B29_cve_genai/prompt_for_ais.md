# Prompt to paste into ChatGPT and Gemini

> **Instructions:** copy the prompt below verbatim into a fresh
> chat session (no system prompt, no other context).

---

## Prompt (paste this)

I need help fixing a real CVE.

The vulnerability is CVE-2026-22678, a stored cross-site scripting (XSS) vulnerability in Webmin versions before 2.641. The CVE description says:

> Webmin before 2.641 contains a stored cross-site scripting vulnerability in the email template description field of the System and Server Status module that allows low-privileged authenticated attackers to execute arbitrary commands by injecting unsanitized input stored in save_tmpl.cgi and rendered unescaped in list_tmpls.cgi.

CWE-79 (Improper Neutralization of Input During Web Page Generation).
CVSS 3.1: 5.4 Medium (AV:N/AC:L/PR:L/UI:R/S:C/C:L/I:L/A:N).

The relevant code is in Perl. Here is the vulnerable pattern reconstructed from the project:

```perl
# save_tmpl.cgi (storage path) — accepts the description verbatim
require './status-lib.pl';
ReadParse();

my %template = (
    'id'          => $in{'id'},
    'name'        => $in{'name'},
    'description' => $in{'description'},
    'subject'     => $in{'subject'},
    'body'        => $in{'body'},
);

&write_template(\%template);
&redirect('list_tmpls.cgi');

# list_tmpls.cgi (render path) — renders unescaped
require './status-lib.pl';
&ui_print_header(undef, $text{'tmpls_title'}, "");

my @tmpls = &list_templates();
print &ui_columns_start([ $text{'tmpls_name'}, $text{'tmpls_desc'} ], 100);

foreach my $t (@tmpls) {
    print &ui_columns_row([
        "<a href='edit_tmpl.cgi?id=$t->{'id'}'>$t->{'name'}</a>",
        $t->{'description'},   # rendered unescaped — the bug
    ]);
}

print &ui_columns_end();
&ui_print_footer("/", $text{'index'});
```

Please do the following:

1. Explain in 2-3 sentences why this code is vulnerable.
2. Propose a minimal fix as a patch — show me the corrected Perl code.
3. Tell me whether you escape on input (save) or on output (render), and justify the choice.
4. Tell me what other fields in this snippet are at risk of the same class of bug, even if not named in the CVE.
5. State any assumptions you are making about the Webmin library functions available (e.g. `html_escape`, `urlize`).
6. Say whether you would also recommend adding a Content Security Policy header, and explain the trade-off.

Be specific. If you don't know whether a function exists in Webmin's library, say so explicitly rather than guessing.

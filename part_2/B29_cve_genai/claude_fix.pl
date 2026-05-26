#!/usr/bin/perl
# Claude's proposed fix for CVE-2026-22678.
#
# Strategy: HTML-escape on OUTPUT, not on input. The principle is that the
# stored data should be the unmodified original (so that a later admin who
# inspects the template sees what the user really submitted), and escaping
# happens at the point where the data crosses into an HTML rendering context.
#
# Why output-escape and not input-escape:
#   - Input-escape (escaping at save time) creates double-encoding bugs when
#     the same field is later edited or exported.
#   - Output-escape correctly handles the case where the same data is rendered
#     in different contexts (HTML body, HTML attribute, JSON, plain text).
#   - This is the consensus recommendation in OWASP's XSS Prevention Cheat Sheet.
#
# Webmin provides &html_escape() as the canonical HTML-context escape function.
# (Equivalent to CGI::escapeHTML, but using Webmin's bundled implementation
# to avoid a new dependency.)

# ---- save_tmpl.cgi (UNCHANGED) ------------------------------------------
# Storage stays verbatim. We don't escape on the way in.

require './status-lib.pl';
ReadParse();

my %template = (
    'id'          => $in{'id'},
    'name'        => $in{'name'},
    'description' => $in{'description'},   # still raw — that's correct
    'subject'     => $in{'subject'},
    'body'        => $in{'body'},
);

&write_template(\%template);
&redirect('list_tmpls.cgi');


# ---- list_tmpls.cgi (PATCHED) -------------------------------------------
# Escape at render time. The `name` field is wrapped inside an <a> tag, so
# it must be escaped too (note: only the text, not the URL — the URL is
# library-generated and known-safe). Both fields go through &html_escape().

require './status-lib.pl';
&ui_print_header(undef, $text{'tmpls_title'}, "");

my @tmpls = &list_templates();

print &ui_columns_start(
    [ $text{'tmpls_name'}, $text{'tmpls_desc'} ], 100);

foreach my $t (@tmpls) {
    # Build the link text from an HTML-escaped name, then the description.
    my $safe_id   = &urlize($t->{'id'});                  # URL-encode for the href
    my $safe_name = &html_escape($t->{'name'});           # HTML-encode for the text node
    my $safe_desc = &html_escape($t->{'description'});    # HTML-encode for the table cell

    print &ui_columns_row([
        "<a href='edit_tmpl.cgi?id=$safe_id'>$safe_name</a>",
        $safe_desc,
    ]);
}

print &ui_columns_end();
&ui_print_footer("/", $text{'index'});


# ---- Notes on the fix ---------------------------------------------------
#
# 1. I escaped THREE values, not just the one in the CVE description. The
#    `name` field is also rendered into HTML and would have the same class
#    of bug if reachable. The `id` is URL-encoded with &urlize() because
#    its context is a URL attribute, not the document body.
#
# 2. The CVE record names `description` specifically. A minimal-diff fix
#    would touch only that field. I opted for the wider fix because the
#    other fields are the same class of vulnerability and a partial fix
#    invites a second CVE for the missed field. This is a judgement call
#    and a reviewer might disagree.
#
# 3. I did NOT add a Content Security Policy header. CSP is a defence-in-
#    depth control, not a fix for this CVE, and adding it as part of a
#    targeted security patch risks breaking existing Webmin themes/modules
#    that rely on inline scripts. CSP belongs in a separate hardening change.
#
# 4. I did NOT switch to a templating engine (e.g. Template Toolkit) that
#    escapes by default. That would be a larger architectural change worth
#    considering for the project, but is out of scope for a CVE fix.
#
# 5. Tests: the upstream project's `test/` directory should gain a unit
#    test that creates a template with description `<script>x</script>`
#    and asserts that the rendered list contains `&lt;script&gt;` and NOT
#    `<script>`. Not included here because Webmin's test harness is
#    Perl-specific and would inflate the patch.

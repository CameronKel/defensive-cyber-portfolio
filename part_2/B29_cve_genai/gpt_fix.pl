# list_tmpls.cgi (fixed)
require './status-lib.pl';
&ui_print_header(undef, $text{'tmpls_title'}, "");

my @tmpls = &list_templates();
print &ui_columns_start([ $text{'tmpls_name'}, $text{'tmpls_desc'} ], 100);

foreach my $t (@tmpls) {

    # Escape untrusted data before inserting into HTML
    my $safe_id   = &urlize($t->{'id'});
    my $safe_name = &html_escape($t->{'name'});
    my $safe_desc = &html_escape($t->{'description'});

    print &ui_columns_row([
        "<a href='edit_tmpl.cgi?id=$safe_id'>$safe_name</a>",
        $safe_desc,
    ]);
}

print &ui_columns_end();
&ui_print_footer("/", $text{'index'});
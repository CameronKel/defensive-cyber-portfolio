# list_tmpls.cgi (render path) — FIXED
require './status-lib.pl';
&ui_print_header(undef, $text{'tmpls_title'}, "");

my @tmpls = &list_templates();
print &ui_columns_start([ $text{'tmpls_name'}, $text{'tmpls_desc'} ], 100);

foreach my $t (@tmpls) {
    print &ui_columns_row([
        # FIX: The 'id' and 'name' are properly escaped/urlized to prevent injection
        "<a href='edit_tmpl.cgi?id=".&urlize($t->{'id'})."'>".&html_escape($t->{'name'})."</a>",
        &html_escape($t->{'description'}),   # FIX: Now properly escaped
    ]);
}

print &ui_columns_end();
&ui_print_footer("/", $text{'index'});
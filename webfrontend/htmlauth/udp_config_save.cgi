#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use CGI;
use JSON::PP ();
use File::Path qw(make_path);
use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use somfy_version qw(plugin_version);
require LoxBerry::Web;

binmode STDOUT, ':encoding(UTF-8)';

my $q = CGI->new;
my $DATA = '/opt/loxberry/data/plugins/somfy_tahoma_connect';
make_path($DATA) unless -d $DATA;

my $devices = [];
if (-f "$DATA/devices_cache.json" && open my $fh, '<', "$DATA/devices_cache.json") {
    local $/;
    eval { $devices = JSON::PP::decode_json(<$fh>) };
    close $fh;
}

sub html_escape {
    my ($value) = @_;
    $value //= '';
    $value =~ s/&/&amp;/g;
    $value =~ s/</&lt;/g;
    $value =~ s/>/&gt;/g;
    $value =~ s/"/&quot;/g;
    $value =~ s/'/&#39;/g;
    return $value;
}

sub field_name {
    my ($id, $state) = @_;
    my $value = "$id|$state";
    $value =~ s/([^A-Za-z0-9_.~-])/sprintf("%%%02X", ord($1))/eg;
    return "state_$value";
}

my %selected;
for my $device (@$devices) {
    for my $state (keys %{ $device->{states} || {} }) {
        my $field = field_name($device->{id}, $state);
        $selected{($device->{id} // '') . '|' . $state} = 1
            if defined $q->param($field);
    }
}

my $ok = 0;
my $error = '';
eval {
    my $tmp = "$DATA/udp_selection.json.tmp";
    open my $fh, '>', $tmp or die "Temporäre Datei kann nicht geschrieben werden: $!";
    print {$fh} JSON::PP::encode_json(\%selected);
    close $fh or die "Temporäre Datei kann nicht geschlossen werden: $!";
    rename $tmp, "$DATA/udp_selection.json"
        or die "UDP-Auswahl kann nicht gespeichert werden: $!";
    $ok = 1;
};
$error = $@ if $@;

LoxBerry::Web::lbheader('Somfy TaHoma Connect - UDP-Auswahl', '', '');
print <<'HTML';
<style>
.somfy-wrap{max-width:1000px;margin:0 auto;padding:8px 0 24px;font-family:Arial,Helvetica,sans-serif}
.somfy-nav,.somfy-actions{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.somfy-nav a,.somfy-btn{appearance:none!important;-webkit-appearance:none!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;min-height:44px!important;padding:10px 17px!important;border-radius:7px!important;background:#0b5cad!important;border:1px solid #084a8a!important;color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important;font:700 15px/1.25 Arial,Helvetica,sans-serif!important;letter-spacing:0!important;text-decoration:none!important;box-shadow:none!important;cursor:pointer!important;box-sizing:border-box!important}
.somfy-nav a:link,.somfy-nav a:visited,.somfy-nav a:hover,.somfy-nav a:active,.somfy-nav a:focus,.somfy-btn:link,.somfy-btn:visited,.somfy-btn:hover,.somfy-btn:active,.somfy-btn:focus{color:#fff!important;-webkit-text-fill-color:#fff!important;text-decoration:none!important;text-shadow:none!important;outline-offset:2px}
.somfy-nav a:hover,.somfy-btn:hover{background:#084a8a!important}
.somfy-btn-green{background:#237a35!important;border-color:#195d27!important}.somfy-btn-green:hover{background:#195d27!important}
.somfy-btn-grey{background:#455a64!important;border-color:#34434a!important}.somfy-btn-grey:hover{background:#34434a!important}
.somfy-card{background:#fff;border:1px solid #dfe4e8;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,.06);padding:22px;margin-bottom:20px}
.somfy-card h2{margin-top:0}.somfy-banner{padding:15px;border-radius:8px;margin-bottom:20px}.somfy-ok{color:#1b5e20;background:#e8f5e9;border:1px solid #a5d6a7}.somfy-error{color:#b71c1c;background:#ffebee;border:1px solid #ef9a9a}.somfy-count{font-size:26px;font-weight:700;margin:8px 0 2px}.somfy-muted{color:#607d8b}
@media(max-width:700px){.somfy-nav,.somfy-actions{flex-direction:column}.somfy-nav a,.somfy-btn{width:100%!important}}
</style>
<div class="somfy-wrap">
<nav class="somfy-nav"><a href="index.cgi">Startseite</a><a href="settings.cgi">Einstellungen</a><a href="udp_config.cgi">UDP-Konfiguration</a><a href="control.cgi">Steuerung</a><a href="backup.cgi">Backup</a><a href="loxone_export.cgi">Loxone-Export</a><a href="sync.cgi">Jetzt Werte lesen</a><a href="udp_test.cgi">UDP-Test</a></nav>
<section class="somfy-card">
<h2>UDP-Auswahl speichern</h2>
HTML
print '<p class="somfy-muted">Version '.html_escape(plugin_version()).'</p>';

if ($ok) {
    my $count = scalar keys %selected;
    print '<div class="somfy-banner somfy-ok"><strong>UDP-Auswahl gespeichert.</strong>';
    print '<div class="somfy-count">' . $count . '</div>';
    print '<div class="somfy-muted">Werte sind für den UDP-Versand freigegeben.</div></div>';
    print '<div class="somfy-actions">';
    print '<a class="somfy-btn somfy-btn-green" href="sync.cgi">Werte lesen und testen</a>';
    print '<a class="somfy-btn" href="udp_config.cgi">Zur UDP-Konfiguration</a>';
    print '<a class="somfy-btn somfy-btn-grey" href="index.cgi">Zur Startseite</a>';
    print '</div>';
} else {
    print '<div class="somfy-banner somfy-error"><strong>Speichern fehlgeschlagen.</strong><br>' . html_escape($error) . '</div>';
    print '<div class="somfy-actions"><a class="somfy-btn somfy-btn-grey" href="udp_config.cgi">Zurück zur UDP-Konfiguration</a></div>';
}

print '</section></div>';
LoxBerry::Web::lbfooter();
exit($ok ? 0 : 1);

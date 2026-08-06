#!/usr/bin/perl

use strict;
use warnings;
use utf8;

use lib "/opt/loxberry/bin/plugins/somfy_tahoma_connect";
use config;

binmode STDOUT, ':encoding(UTF-8)';

my $script =
    '/opt/loxberry/bin/plugins/somfy_tahoma_connect/somfy_connect.pl';

my $output = '';
my $exit_code;
my $timed_out = 0;

my $cfg = config::read_config();
$cfg = {} unless $cfg && ref($cfg) eq 'HASH';
my $plugin_enabled = ($cfg->{PLUGIN_ENABLED} // 'true') eq 'true';
my $token_present = length($cfg->{TAHOMA_TOKEN} // '') > 0;


if (!$plugin_enabled) {
    $output = 'Plugin ist deaktiviert. Bitte auf der Startseite aktivieren.';
    $exit_code = 2;
}
elsif (!$token_present) {
    $output = 'Kein Somfy-Token gewählt. Bitte zuerst die Einstellungen öffnen.';
    $exit_code = 2;
}
elsif (!-f $script) {
    $output = "Hauptprogramm nicht gefunden:\n$script";
    $exit_code = 1;
}
elsif (!-r $script) {
    $output = "Hauptprogramm kann nicht gelesen werden:\n$script";
    $exit_code = 1;
}
else {
    eval {
        local $SIG{ALRM} = sub {
            die "TIMEOUT\n";
        };

        alarm 90;

        $output = qx{/usr/bin/perl "$script" 2>&1};
        $exit_code = $? >> 8;

        alarm 0;
    };

    if ($@) {
        alarm 0;

        if ($@ eq "TIMEOUT\n") {
            $timed_out = 1;
            $output .= "\nSynchronisation nach 90 Sekunden abgebrochen.";
            $exit_code = 1;
        }
        else {
            $output .= "\nInterner Fehler: $@";
            $exit_code = 1;
        }
    }
}

$output = 'Das Hauptprogramm hat keine Ausgabe erzeugt.'
    unless defined $output && length $output;

my $safe_output = html_escape($output);

my $status_class =
    defined $exit_code && $exit_code == 0
    ? 'success'
    : 'error';

my $status_text =
    defined $exit_code && $exit_code == 0
    ? 'Synchronisation erfolgreich abgeschlossen'
    : 'Synchronisation mit Fehler beendet';

$status_text =
    'Synchronisation wegen Zeitüberschreitung abgebrochen'
    if $timed_out;

require LoxBerry::Web;
use LoxBerry::System;

binmode STDOUT, ':encoding(UTF-8)';

LoxBerry::Web::lbheader("Somfy TaHoma Connect - Synchronisation", "", "");
print <<'Somfy_STATIC';

<style>
.somfy-wrap{max-width:1000px;margin:0 auto;padding:8px 0 24px}.somfy-nav{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}.somfy-nav a,.somfy-btn{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:10px 16px;border-radius:7px;background:#1976d2;color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important;font-family:Arial,Helvetica,sans-serif!important;font-size:15px!important;line-height:1.25!important;font-weight:700!important;letter-spacing:0!important;text-decoration:none!important;border:0!important;box-shadow:none!important;cursor:pointer;white-space:normal;text-align:center;box-sizing:border-box}.somfy-nav a:link,.somfy-nav a:visited,.somfy-nav a:hover,.somfy-nav a:active,.somfy-nav a:focus,.somfy-btn:link,.somfy-btn:visited,.somfy-btn:hover,.somfy-btn:active,.somfy-btn:focus{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important;text-decoration:none!important}.somfy-btn::-moz-focus-inner{border:0;padding:0}.somfy-nav a:hover,.somfy-btn:hover{background:#125ea8}.somfy-btn-green{background:#2e7d32}.somfy-btn-green:hover{background:#216425}.somfy-btn-grey{background:#546e7a}.somfy-btn-grey:hover{background:#40545d}.somfy-card{background:#fff;border:1px solid #dfe4e8;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,.06);padding:22px;margin-bottom:20px}.somfy-card h2{margin-top:0}.somfy-header-row{display:flex;justify-content:space-between;align-items:flex-start;gap:20px}.somfy-version{padding:6px 10px;background:#eceff1;border-radius:6px;color:#455a64;font-size:13px;font-weight:700;white-space:nowrap}.somfy-banner{padding:15px;margin-bottom:18px;border-radius:8px;font-weight:700}.somfy-ok{color:#1b5e20;background:#e8f5e9;border:1px solid #a5d6a7}.somfy-error{color:#b71c1c;background:#ffebee;border:1px solid #ef9a9a}.somfy-unknown{color:#5d4037;background:#fff8e1;border:1px solid #ffe082}.somfy-indicators{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px}.somfy-indicator,.somfy-stat{padding:15px;border-radius:8px;background:#f7f9fa;border:1px solid #e1e6e9}.somfy-small{color:#607d8b;font-size:13px;margin-bottom:6px}.somfy-good{color:#2e7d32;font-weight:700}.somfy-bad{color:#c62828;font-weight:700}.somfy-warn{color:#ef6c00;font-weight:700}.somfy-details,.somfy-form-grid,.somfy-result-grid{display:grid;grid-template-columns:220px 1fr;gap:12px 20px;align-items:center}.somfy-label{color:#607d8b;font-weight:700}.somfy-message{padding:14px;margin-top:20px;background:#f7f9fa;border-left:4px solid #1976d2;border-radius:4px;overflow-wrap:anywhere}.somfy-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.somfy-stat{text-align:center}.somfy-number{font-size:26px;font-weight:700;color:#1976d2;margin-bottom:5px}.somfy-actions{display:flex;flex-wrap:wrap;gap:12px}.somfy-form-grid input[type=text],.somfy-form-grid input[type=password],.somfy-form-grid input[type=number]{width:100%;padding:11px 12px;border:1px solid #b0bec5;border-radius:6px;box-sizing:border-box}.somfy-help{grid-column:2;color:#78909c;font-size:13px;margin-top:-8px}.somfy-token-row{display:flex;gap:8px}.somfy-token-row input{flex:1}.somfy-switch{display:flex;align-items:center;gap:10px}.somfy-switch input{width:20px;height:20px}.somfy-pre{overflow:auto;padding:16px;background:#17212b;color:#e5edf3;border-radius:7px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45}.somfy-code{padding:3px 7px;background:#e8edf0;border-radius:4px}.somfy-error-list{margin:12px 0 0 20px}.somfy-footer{text-align:center;color:#78909c;font-size:13px;margin-top:20px}
\@media(max-width:760px){.somfy-header-row{flex-direction:column}.somfy-indicators,.somfy-stats{grid-template-columns:1fr 1fr}.somfy-details,.somfy-form-grid,.somfy-result-grid{grid-template-columns:1fr;gap:6px}.somfy-help{grid-column:1;margin-top:0;margin-bottom:8px}.somfy-token-row{flex-direction:column}.somfy-btn,.somfy-nav a{width:100%;text-align:center;box-sizing:border-box}}
\@media(max-width:480px){.somfy-indicators,.somfy-stats{grid-template-columns:1fr}}
</style>
<div class="somfy-wrap"><nav class="somfy-nav"><a href="index.cgi">Startseite</a><a href="settings.cgi">Einstellungen</a><a href="udp_config.cgi">UDP-Konfiguration</a><a href="control.cgi">Steuerung</a><a href="backup.cgi">Backup</a><a href="loxone_export.cgi">Loxone-Export</a><a href="sync.cgi">Jetzt synchronisieren</a><a href="udp_test.cgi">UDP-Test</a></nav>
Somfy_STATIC
print <<"Somfy_HTML";
<section class="somfy-card"><h2>Synchronisation</h2><div class="somfy-banner $status_class">$status_text</div><h3>Programmausgabe</h3><pre class="somfy-pre">$safe_output</pre><div class="somfy-actions">@{[defined $exit_code && $exit_code == 0 ? '<a class="somfy-btn somfy-btn-green" href="udp_config.cgi">UDP-Konfiguration öffnen</a>' : '']}<a class="somfy-btn" href="sync.cgi">Erneut Werte lesen</a><a class="somfy-btn somfy-btn-grey" href="index.cgi">Zurück zur Startseite</a></div></section>
Somfy_HTML
print <<'Somfy_STATIC';
<div class="somfy-footer">Somfy TaHoma Connect für LoxBerry</div></div>
Somfy_STATIC
LoxBerry::Web::lbfooter();
exit 0;

sub html_escape
{
    my ($text) = @_;

    $text = '' unless defined $text;

    $text =~ s/&/&amp;/g;
    $text =~ s/</&lt;/g;
    $text =~ s/>/&gt;/g;
    $text =~ s/"/&quot;/g;
    $text =~ s/'/&#39;/g;

    return $text;
}
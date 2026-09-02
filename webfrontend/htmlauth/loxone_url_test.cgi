#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use LWP::UserAgent;
use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use config; use somfy_version qw(user_agent);
use somfy_ui qw(css nav esc);
require LoxBerry::Web;
binmode STDOUT, ':encoding(UTF-8)';

my $cfg = config::read_config() || {};
my $protocol = lc($cfg->{LOXONE_COMMAND_PROTOCOL} // 'https');
$protocol = 'https' unless $protocol =~ /^(?:http|https)$/;
my $host = $cfg->{LOXONE_COMMAND_HOST} // '';
$host =~ s{^https?://}{}i;
$host =~ s{/.*$}{};
my $url = $protocol . '://' . $host . '/';
my ($ok, $message, $status) = (0, '', '');
if (!$host) {
    $message = 'Kein LoxBerry Hostname oder keine IP-Adresse konfiguriert.';
} else {
    my $ua = LWP::UserAgent->new(timeout => 8, agent => user_agent());
    $ua->ssl_opts(verify_hostname => 0, SSL_verify_mode => 0x00) if $protocol eq 'https';
    my $res = eval { $ua->head($url) };
    if ($@) {
        $message = 'Verbindung fehlgeschlagen: ' . $@;
    } elsif (!$res) {
        $message = 'Keine Antwort erhalten.';
    } else {
        $status = $res->code . ' ' . $res->message;
        $ok = 1 if $res->code >= 100 && $res->code < 500;
        $message = $ok ? 'Webserver erreichbar.' : 'Webserver antwortet, meldet aber einen Serverfehler.';
    }
}

LoxBerry::Web::lbheader('Loxone URL-Test', '', '');
print css();
print '<div class="somfy-wrap">' . nav();
print '<div class="somfy-card"><h2>Loxone Basisadresse testen</h2>';
print '<div class="' . ($ok ? 'somfy-banner somfy-ok' : 'somfy-banner somfy-error') . '"><strong>' . esc($message) . '</strong>';
print '<br>Status: ' . esc($status) if $status;
print '</div>';
print '<p><strong>Geprüfte Adresse:</strong></p><p class="mono">' . esc($url) . '</p>';
print '<div class="somfy-actions"><a class="somfy-btn somfy-btn-grey" href="settings.cgi">Zurück zu den Einstellungen</a><a class="somfy-btn" href="control.cgi">Steuerung öffnen</a></div>';
print '</div></div>';
LoxBerry::Web::lbfooter();

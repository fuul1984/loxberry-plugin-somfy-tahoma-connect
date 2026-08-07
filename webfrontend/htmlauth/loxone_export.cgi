#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use JSON::PP ();
use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use somfy_ui qw(css nav esc);
require LoxBerry::Web;
binmode STDOUT, ':encoding(UTF-8)';

my $DATA = '/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $devices = [];
my $selection = {};
if (open my $fh, '<', "$DATA/devices_cache.json") {
    local $/;
    eval { $devices = JSON::PP::decode_json(<$fh>) };
    close $fh;
}
if (open my $fh, '<', "$DATA/udp_selection.json") {
    local $/;
    eval { $selection = JSON::PP::decode_json(<$fh>) };
    close $fh;
}
my $selected_count = ref($selection) eq 'HASH' ? scalar(grep { $selection->{$_} } keys %$selection) : 0;
my $command_count = 0;
for my $device (@$devices) {
    $command_count += scalar(@{$device->{commands} || []});
}

LoxBerry::Web::lbheader('Loxone Export', '', '');
print css();
print '<div class="somfy-wrap">' . nav();
print '<div class="somfy-card"><h2>Loxone Export</h2>';
print '<p>Die CSV wird bewusst mit ASCII-kompatiblen Namen erzeugt. Umlaute und Sonderzeichen in Geraetenamen werden fuer Loxone umgewandelt.</p>';
print '<div class="somfy-stats">';
print '<div class="somfy-stat"><div>UDP-Werte</div><div class="somfy-num">' . $selected_count . '</div></div>';
print '<div class="somfy-stat"><div>Heartbeat</div><div class="somfy-num">1</div></div>';
print '<div class="somfy-stat"><div>Geraetebefehle</div><div class="somfy-num">' . $command_count . '</div></div>';
print '</div>';
print '<div class="notice"><strong>Enthalten:</strong> ausgewaehlte UDP-Eingaenge, Somfy.Heartbeat sowie konfigurierte HTTP- oder HTTPS-Beispiele fuer Oeffnen, Schliessen, Stop, my und Position - sofern das Geraet diese Befehle anbietet.</div>';
print '<a class="somfy-btn somfy-btn-green" href="loxone_export_download.cgi">CSV herunterladen</a>';
print '<a class="somfy-btn somfy-btn-grey" href="control.cgi">Steuerbefehle anzeigen</a>';
print '</div></div>';
LoxBerry::Web::lbfooter();

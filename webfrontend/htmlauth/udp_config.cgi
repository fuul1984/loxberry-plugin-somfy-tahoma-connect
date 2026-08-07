#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use JSON::PP ();
require LoxBerry::Web;
binmode STDOUT, ':encoding(UTF-8)';

my $DATA = '/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $devices = [];
my $selected;
my $sel_file = "$DATA/udp_selection.json";

if (-f "$DATA/devices_cache.json" && open my $fh, '<', "$DATA/devices_cache.json") {
    local $/;
    eval { $devices = JSON::PP::decode_json(<$fh>) };
    close $fh;
}
if (-f $sel_file && open my $fh, '<', $sel_file) {
    local $/;
    eval { $selected = JSON::PP::decode_json(<$fh>) };
    close $fh;
}

my %selected = ref($selected) eq 'HASH' ? %{$selected} : ();
my $selection_exists = ref($selected) eq 'HASH';

sub escape_html {
    my $text = shift // '';
    $text =~ s/&/&amp;/g;
    $text =~ s/</&lt;/g;
    $text =~ s/>/&gt;/g;
    $text =~ s/"/&quot;/g;
    return $text;
}

sub field_name {
    my ($device_id, $state) = @_;
    my $value = "$device_id|$state";
    $value =~ s/([^A-Za-z0-9_.~-])/sprintf("%%%02X", ord($1))/eg;
    return "state_$value";
}

# Alle Geräte mit mindestens einem gelesenen State anbieten.
# io-Geräte erhalten weiterhin sinnvolle Standardauswahlen; andere Protokolle
# sind sichtbar, aber ohne gespeicherte Auswahl zunächst abgewählt.
my @eligible_devices;
for my $device (@{$devices}) {

    my @states;
    for my $state (sort keys %{$device->{states} || {}}) {
        my $value = $device->{states}{$state};
        my $display;
        if (!defined $value) {
            $display = '(nicht definiert)';
        } elsif (ref($value)) {
            $display = eval { JSON::PP::encode_json($value) } // '(komplexer Wert)';
        } elsif ("$value" eq '') {
            $display = '(leer)';
        } else {
            $display = "$value";
        }
        push @states, [$state, $display, $value];
    }
    next unless @states;
    push @eligible_devices, [$device, \@states];
}

LoxBerry::Web::lbheader('Somfy TaHoma Connect - UDP-Konfiguration', '', '');
print <<'HTML';
<style>
.somfy-wrap{max-width:1200px;margin:0 auto;padding:8px 0 24px;color:#263238}
.somfy-nav,.somfy-actions{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.somfy-nav a,.somfy-button{
  box-sizing:border-box!important;display:inline-flex!important;align-items:center!important;
  justify-content:center!important;min-height:44px!important;padding:10px 18px!important;
  border-radius:7px!important;border:1px solid #084a8a!important;
  background:#0b5cad!important;background-image:none!important;
  color:#fff!important;-webkit-text-fill-color:#fff!important;
  font:700 15px/1.25 Arial,sans-serif!important;text-shadow:none!important;
  text-decoration:none!important;box-shadow:0 1px 2px rgba(0,0,0,.18)!important;
  cursor:pointer!important;opacity:1!important
}
.somfy-nav a:hover,.somfy-button:hover{background:#084d91!important;color:#fff!important;-webkit-text-fill-color:#fff!important}
.somfy-button-green{background:#237a35!important;border-color:#195d27!important}
.somfy-button-green:hover{background:#1c672c!important}
.somfy-button-grey{background:#455a64!important;border-color:#34434a!important}
.somfy-button-grey:hover{background:#37474f!important}
.somfy-card{background:#fff;border:1px solid #dfe4e8;border-radius:10px;padding:22px;margin-bottom:18px;color:#263238}
.somfy-card h2{margin-top:0;color:#263238!important;text-shadow:none!important}
.somfy-help{background:#fff8e1;border:1px solid #ffe082;padding:14px;border-radius:8px;margin-bottom:18px;color:#4e4200}
.somfy-empty{background:#eef6ff;border:1px solid #77aee8;border-radius:9px;padding:22px;margin:18px 0;color:#173d66}
.somfy-empty h3{margin:0 0 8px;color:#0b5cad!important}
.device{border:1px solid #d4dce2;border-radius:8px;margin:12px 0 18px;overflow:hidden;background:#fff}
.device h3{margin:0;padding:13px 15px;background:#f3f6f8;color:#263238!important;text-shadow:none!important}
.states{display:grid;grid-template-columns:repeat(2,minmax(260px,1fr));gap:0}
.state-option{position:relative;display:flex!important;align-items:center!important;gap:12px!important;min-height:64px;padding:10px 14px!important;margin:0!important;border-top:1px solid #e3e8ec;border-right:1px solid #e3e8ec;background:#fff!important;color:#263238!important;cursor:pointer!important;text-shadow:none!important;box-sizing:border-box}
.state-option:nth-child(even){border-right:0}
.state-option:hover{background:#f8fbfd!important}
.state-option input.udpstate{position:absolute!important;left:-10000px!important;width:1px!important;height:1px!important;opacity:0!important;margin:0!important;padding:0!important}
.state-check{display:inline-flex!important;flex:0 0 24px!important;width:24px!important;height:24px!important;align-items:center!important;justify-content:center!important;border:2px solid #8c9aa5!important;border-radius:4px!important;background:#fff!important;box-sizing:border-box!important;color:transparent!important;font:bold 18px/1 Arial!important;box-shadow:inset 0 1px 2px rgba(0,0,0,.08)!important}
.udpstate:checked + .state-check{background:#0b5cad!important;border-color:#0b5cad!important;color:#fff!important}
.udpstate:checked + .state-check:after{content:'OK';color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important}
.udpstate:focus + .state-check{outline:3px solid rgba(11,92,173,.25)!important;outline-offset:2px!important}
.state-text{display:block!important;min-width:0!important}
.state-name{display:block;font-weight:700!important;color:#1f2d35!important;overflow-wrap:anywhere}
.state-value{display:block;margin-top:4px;color:#52636d!important;font:12px/1.35 monospace!important;overflow-wrap:anywhere}
.mono{font-family:monospace;font-size:12px}
@media(max-width:700px){.states{grid-template-columns:1fr}.state-option{border-right:0}.somfy-nav a,.somfy-button{width:100%!important}}
</style>
<div class="somfy-wrap">
  <div class="somfy-nav">
    <a href="index.cgi">Startseite</a>
    <a href="settings.cgi">Einstellungen</a>
    <a href="udp_config.cgi">UDP-Konfiguration</a><a href="control.cgi">Steuerung</a><a href="backup.cgi">Backup</a><a href="loxone_export.cgi">Loxone-Export</a>
    <a href="sync.cgi">Jetzt lesen</a>
    <a href="udp_test.cgi">UDP-Test</a>
  </div>
  <div class="somfy-card">
    <h2>UDP-Konfiguration</h2>
    <p>Hier bestimmst du, welche gelesenen Gerätewerte an Loxone gesendet werden.</p>
HTML

if (!@eligible_devices) {
    print <<'HTML';
    <div class="somfy-empty">
      <h3>Bitte erst Werte lesen</h3>
      <p>Es sind noch keine Gerätewerte vorhanden. Führe zuerst einen Readback aus. Danach kannst du hier auswählen, welche Werte per UDP gesendet werden.</p>
      <a class="somfy-button" href="sync.cgi">Jetzt Werte lesen</a>
    </div>
HTML
} else {
    print <<'HTML';
    <div class="somfy-help">Alle gelesenen States werden angeboten. io-Werte sind beim ersten Öffnen sinnvoll vorausgewählt. RTS-, Gateway- und interne Werte sind zunächst abgewählt, können aber manuell freigegeben werden. Komplexe Werte werden bei Auswahl kompakt als JSON gesendet.</div>
    <form method="post" action="udp_config_save.cgi" data-ajax="false">
      <div class="somfy-actions">
        <button type="button" class="somfy-button somfy-button-green" data-role="none" onclick="document.querySelectorAll('.udpstate').forEach(function(item){item.checked=true;})">Alle auswählen</button>
        <button type="button" class="somfy-button somfy-button-grey" data-role="none" onclick="document.querySelectorAll('.udpstate').forEach(function(item){item.checked=false;})">Alle abwählen</button>
        <button type="submit" class="somfy-button" data-role="none">UDP-Auswahl speichern</button>
      </div>
HTML

    for my $entry (@eligible_devices) {
        my ($device, $states) = @{$entry};
        my $protocol = (($device->{id} // '') =~ m{^io://}i) ? 'io' :
                       (($device->{id} // '') =~ m{^rts://}i) ? 'RTS' : 'intern/sonstig';
        print '<div class="device"><h3>' . escape_html($device->{label}) .
              ' <span class="mono">(' . escape_html($device->{key}) . ' - ' . escape_html($protocol) . ')</span></h3><div class="states">';

        for my $state_entry (@{$states}) {
            my ($state, $value, $raw_value) = @{$state_entry};
            my $selection_key = ($device->{id} // '') . '|' . $state;
            my $is_io = (($device->{id} // '') =~ m{^io://}i) ? 1 : 0;
            my $safe_default = $is_io && lc($state) ne 'core:namestate' && !ref($raw_value) && defined($raw_value) && "$raw_value" ne '';
            my $checked = ($selection_exists ? $selected{$selection_key} : $safe_default) ? ' checked' : '';
            my $name = field_name($device->{id}, $state);
            print '<label class="state-option">' .
                  '<input class="udpstate" data-role="none" type="checkbox" name="' . escape_html($name) . '" value="1"' . $checked . '>' .
                  '<span class="state-check" aria-hidden="true"></span>' .
                  '<span class="state-text"><span class="state-name">' . escape_html($state) . '</span>' .
                  '<span class="state-value">Aktuell: ' . escape_html($value) . '</span></span></label>';
        }
        print '</div></div>';
    }

    print <<'HTML';
      <div class="somfy-actions">
        <button class="somfy-button somfy-button-green" data-role="none" type="submit">UDP-Auswahl speichern</button>
        <a class="somfy-button somfy-button-grey" href="index.cgi">Abbrechen</a>
      </div>
    </form>
HTML
}

print '</div></div>';
LoxBerry::Web::lbfooter();

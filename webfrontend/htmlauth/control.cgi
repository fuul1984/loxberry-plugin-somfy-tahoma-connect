#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use JSON::PP qw(decode_json);
use Encode qw(encode_utf8);
use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use somfy_ui qw(css nav esc category icon protocol);
use config;
require LoxBerry::Web;
binmode STDOUT, ':encoding(UTF-8)';

my $DATA = '/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $devices = [];
my $cfg = config::read_config() || {};
my $command_protocol = lc($cfg->{LOXONE_COMMAND_PROTOCOL} // 'https');
$command_protocol = 'https' unless $command_protocol =~ /^(?:http|https)$/;
my $command_host = $cfg->{LOXONE_COMMAND_HOST} // 'loxberry.local';
$command_host =~ s{^https?://}{}i; $command_host =~ s{/.*$}{};
$command_host = 'loxberry.local' unless length $command_host;
if (open my $fh, '<', "$DATA/devices_cache.json") {
    local $/;
    eval { $devices = decode_json(<$fh>) };
    close $fh;
}

sub url_encode {
    my ($value) = @_;
    $value = '' unless defined $value;
    my $bytes = encode_utf8($value);
    $bytes =~ s/([^A-Za-z0-9\-._~])/sprintf('%%%02X', ord($1))/eg;
    return $bytes;
}

sub example_url {
    my ($device, $command, $position) = @_;
    my $url = $command_protocol . '://<BENUTZER>:<PASSWORT>@' . $command_host
            . '/admin/plugins/somfy_tahoma_connect/control_exec.cgi'
            . '?device=' . url_encode($device)
            . '&command=' . url_encode($command);
    $url .= '&position=' . int($position) if defined $position;
    return $url;
}

sub example_row {
    my ($label, $url) = @_;
    my $safe_url = esc($url);
    return '<div class="cmd-example">'
         . '<div class="cmd-label">' . esc($label) . '</div>'
         . '<div class="cmd-copy-row"><code class="cmd-url">' . $safe_url . '</code>'
         . '<button type="button" class="copy-btn" data-copy="' . $safe_url . '" title="URL kopieren">Kopieren</button></div></div>';
}

LoxBerry::Web::lbheader('Somfy Steuerung', '', '');
print css();
print q{<style>
.control-form{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.control-form p{width:100%;display:flex;gap:8px;align-items:center}
.control-form input[type=number]{width:100px;padding:9px;box-sizing:border-box}
.control-action-btn,.control-action-btn:link,.control-action-btn:visited,.control-action-btn:hover,.control-action-btn:active,.control-action-btn:focus{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:auto!important;min-width:92px!important;min-height:40px!important;height:40px!important;padding:8px 14px!important;margin:0!important;border:1px solid #084a8a!important;border-radius:6px!important;background:#0b5cad!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;text-shadow:none!important;text-decoration:none!important;font:700 14px/1 Arial,sans-serif!important;letter-spacing:0!important;box-shadow:none!important;cursor:pointer!important;box-sizing:border-box!important;opacity:1!important;visibility:visible!important}
.control-action-btn:hover,.control-action-btn:focus{background:#084a8a!important;border-color:#063b6e!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important}
.control-position-btn,.control-position-btn:link,.control-position-btn:visited,.control-position-btn:hover,.control-position-btn:active,.control-position-btn:focus{background:#237a35!important;border-color:#195d27!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important}
.control-position-btn:hover,.control-position-btn:focus{background:#195d27!important;border-color:#12461d!important}
.loxone-examples{margin-top:14px;border-top:1px solid #dfe4e8;padding-top:12px}
.loxone-examples summary{cursor:pointer;font-weight:700;color:#0b5cad;padding:8px 0;outline:none}
.loxone-examples[open] summary{margin-bottom:8px}
.cmd-example{margin:8px 0 12px;padding:10px;background:#f8fafb;border:1px solid #e0e6ea;border-radius:7px}
.cmd-label{font-weight:700;font-size:13px;color:#263238;margin-bottom:6px}
.cmd-copy-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:7px;align-items:center}
.cmd-url{display:block;min-width:0;padding:8px 9px;background:#fff;border:1px solid #d9e0e5;border-radius:5px;overflow-wrap:anywhere;word-break:break-word;white-space:normal;font:12px/1.4 monospace;color:#263238}
.copy-btn{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:auto!important;min-width:72px!important;max-width:90px!important;min-height:30px!important;height:30px!important;padding:4px 9px!important;margin:0!important;border:1px solid #34434a!important;border-radius:5px!important;background:#455a64!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font:700 12px/1 Arial,sans-serif!important;text-decoration:none!important;box-shadow:none!important;cursor:pointer!important;box-sizing:border-box!important}
.copy-btn:link,.copy-btn:visited,.copy-btn:hover,.copy-btn:active,.copy-btn:focus{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;text-shadow:none!important;text-decoration:none!important}
.copy-btn:hover,.copy-btn:focus{background:#263238!important;border-color:#1c2529!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important}
.copy-btn.copied{background:#237a35!important;border-color:#195d27!important}
.loxone-help{font-size:13px;line-height:1.45;color:#455a64;margin:10px 0 0}
@media(max-width:700px){
  .cmd-copy-row{grid-template-columns:1fr}
  .copy-btn{width:auto!important;justify-self:start!important}
  .control-form p{display:block}
  .control-action-btn{width:100%!important;margin-bottom:7px!important}
  .control-form input[type=number]{width:100%;margin-bottom:8px}
}
</style>};
print '<div class="somfy-wrap">' . nav();
print q{<div class="somfy-card"><h2>Gerätesteuerung</h2>
<div class="notice">Befehle werden direkt über die lokale TaHoma API ausgeführt. Es werden nur Geräte mit erkannten Steuerbefehlen angezeigt.</div>
<div class="notice"><strong>Loxone:</strong> Unter jedem Gerät findest du passende Beispiel-URLs für virtuelle HTTP-Ausgänge. Protokoll und Host werden aus den Einstellungen übernommen. Ersetze nur die Platzhalter für Benutzer und Passwort.</div>
<div class="device-grid">};

my $count = 0;
for my $device (@$devices) {
    my %commands = map { (($_->{name} // '') => 1) } @{$device->{commands} || []};
    my @supported = grep { $commands{$_} } qw(open close stop my setClosure);
    next unless @supported;
    $count++;

    my $device_url = $device->{id} // '';
    print '<div class="device-card"><h3>' . icon(category($device)) . ' ' . esc($device->{label}) . '</h3>';
    print '<p><span class="tag">' . esc(protocol($device_url)) . '</span></p>';
    print '<form class="control-form" method="post" action="control_exec.cgi">';
    print '<input type="hidden" name="device" value="' . esc($device_url) . '">';

    for my $pair (['open','Öffnen'], ['close','Schliessen'], ['stop','Stop'], ['my','my']) {
        print '<button class="control-action-btn" name="command" value="' . $pair->[0] . '">' . $pair->[1] . '</button> '
            if $commands{$pair->[0]};
    }
    if ($commands{setClosure}) {
        print '<p><input type="number" min="0" max="100" name="position" value="50">'
            . '<button class="control-action-btn control-position-btn" name="command" value="setClosure">Position setzen</button></p>';
    }
    print '</form>';

    if (@supported) {
    print '<details class="loxone-examples"><summary>Loxone-Beispielbefehle anzeigen</summary>';
    print example_row('Öffnen', example_url($device_url, 'open')) if $commands{open};
    print example_row('Schliessen', example_url($device_url, 'close')) if $commands{close};
    print example_row('Stop', example_url($device_url, 'stop')) if $commands{stop};
    print example_row('my-Position', example_url($device_url, 'my')) if $commands{my};
    if ($commands{setClosure}) {
        print example_row('Position 0 %', example_url($device_url, 'setClosure', 0));
        print example_row('Position 50 %', example_url($device_url, 'setClosure', 50));
        print example_row('Position 100 %', example_url($device_url, 'setClosure', 100));
        print '<p class="loxone-help">Für eine variable Position kannst du in Loxone den Wert hinter <code>position=</code> ersetzen, beispielsweise mit einem analogen virtuellen Ausgang von 0 bis 100.</p>';
    }
    print q{<p class="loxone-help">Loxone Config: Virtuellen Ausgang anlegen, Typ HTTP wählen und die gewünschte URL als Ein-Befehl eintragen. Die Anmeldung erfolgt über die LoxBerry-Zugangsdaten in der URL.</p>};
    print '</details>';
    }
    print '</div>';
}
print '<p>Keine steuerbaren Geräte erkannt. Bitte zuerst Werte lesen.</p>' unless $count;
print q{</div></div></div>
<script>
document.addEventListener('click',function(e){
  var b=e.target.closest('.copy-btn');
  if(!b)return;
  var text=b.getAttribute('data-copy')||'';
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(function(){b.textContent='Kopiert';b.classList.add('copied');setTimeout(function(){b.textContent='Kopieren';b.classList.remove('copied')},1200)});}
  else{var t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();document.execCommand('copy');document.body.removeChild(t);b.textContent='Kopiert';b.classList.add('copied');setTimeout(function(){b.textContent='Kopieren';b.classList.remove('copied')},1200);}
});
</script>};
LoxBerry::Web::lbfooter();

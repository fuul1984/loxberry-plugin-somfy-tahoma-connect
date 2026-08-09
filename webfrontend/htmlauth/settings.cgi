#!/usr/bin/perl
use strict; use warnings; use utf8; use CGI;
use lib "/opt/loxberry/bin/plugins/somfy_tahoma_connect"; use config;
require LoxBerry::Web; use LoxBerry::System; binmode STDOUT, ':encoding(UTF-8)';
my $cfg=config::read_config()||{};
sub e { my $t=shift//''; $t=~s/&/&amp;/g;$t=~s/</&lt;/g;$t=~s/>/&gt;/g;$t=~s/"/&quot;/g;return $t; }
my $host=e($cfg->{TAHOMA_HOST}); my $port=e($cfg->{TAHOMA_PORT}//8443); my $token=e($cfg->{TAHOMA_TOKEN});
my $timeout=e($cfg->{API_TIMEOUT}//20); my $interval=e($cfg->{INTERVAL}//15); my $udp_port=e($cfg->{UDP_PORT}//5007); my $prefix=e($cfg->{UDP_PREFIX}//'Somfy');
my $ssl=(($cfg->{SSL_VERIFY}//'false') eq 'true')?'checked':''; my $udp=(($cfg->{UDP_ENABLED}//'false') eq 'true')?'checked':'';
my $send_mode=$cfg->{UDP_SEND_MODE};
$send_mode=(($cfg->{SEND_ONLY_CHANGES}//'false') eq 'true')?'changes':'all' unless defined($send_mode) && $send_mode=~/^(?:all|changes)$/;
my $mode_all=$send_mode eq 'all'?'selected':''; my $mode_changes=$send_mode eq 'changes'?'selected':'';
my $selected=$cfg->{LOXONE_MSNO}//''; my $current_host=$cfg->{UDP_HOST}//''; my @servers=get_servers(); my $options='<option value="">-- Miniserver wählen --</option>';
for my $m (@servers){my $sel=("$m->{no}" eq "$selected" || (!$selected && $current_host eq $m->{host}))?' selected':'';$options.='<option value="'.e($m->{no}).'"'.$sel.'>'.e($m->{name}.' ('.$m->{host}.')').'</option>';}
my $ms_notice=@servers ? '' : '<div class="somfy-notice"><strong>Hinweis:</strong> In der LoxBerry-Grundkonfiguration wurde kein Miniserver gefunden. Die Ziel-IP kann unten manuell eingetragen werden.</div>';
my $manual_host=e($current_host);
my $command_protocol=lc($cfg->{LOXONE_COMMAND_PROTOCOL}//'https');
$command_protocol='https' unless $command_protocol=~/^(?:http|https)$/;
my $proto_http=$command_protocol eq 'http'?'selected':'';
my $proto_https=$command_protocol eq 'https'?'selected':'';
my $command_host=e($cfg->{LOXONE_COMMAND_HOST}//'loxberry.local');
my $udp_control=(($cfg->{UDP_CONTROL_ENABLED}//'false') eq 'true')?'checked':''; my $udp_control_port=e($cfg->{UDP_CONTROL_PORT}//7001);
my $udp_control_source=lc($cfg->{UDP_CONTROL_SOURCE_MODE}//'miniserver'); $udp_control_source='miniserver' unless $udp_control_source=~/^(?:miniserver|any)$/;
my $udp_control_msno=$cfg->{UDP_CONTROL_MSNO}//''; my $udp_control_allowed_ip=$cfg->{UDP_CONTROL_ALLOWED_IP}//'';
my $source_options='';
for my $m (@servers){
    my $val='ms:'.$m->{no};
    my $sel=($udp_control_source eq 'miniserver' && ((length($udp_control_msno) && "$m->{no}" eq "$udp_control_msno") || (!length($udp_control_msno) && length($udp_control_allowed_ip) && $m->{host} eq $udp_control_allowed_ip)))?' selected':'';
    $source_options.='<option value="'.e($val).'"'.$sel.'>'.e($m->{name}.' ('.$m->{host}.')').'</option>';
}
my $src_any=$udp_control_source eq 'any'?' selected':'';
$source_options.='<option value="any"'.$src_any.'>Alle Geräte im erreichbaren Netz</option>';
if(!@servers){ $source_options='<option value="" disabled selected>Kein Miniserver in der LoxBerry-Grundkonfiguration gefunden</option><option value="any"'.$src_any.'>Alle Geräte im erreichbaren Netz</option>'; }
LoxBerry::Web::lbheader('Somfy TaHoma Connect - Einstellungen','','');
print <<"HTML";
<style>
.somfy-wrap{max-width:1200px;margin:0 auto;padding:8px 0 24px}
.somfy-nav{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.somfy-nav a,.somfy-btn{display:inline-flex!important;align-items:center!important;justify-content:center!important;min-height:42px!important;padding:10px 16px!important;border-radius:7px!important;background:#0b5cad!important;color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important;font:700 15px/1.25 Arial,Helvetica,sans-serif!important;text-decoration:none!important;border:1px solid #084a8a!important;box-shadow:none!important;cursor:pointer!important;box-sizing:border-box!important}
.somfy-nav a:hover,.somfy-btn:hover{background:#084a8a!important;color:#fff!important;-webkit-text-fill-color:#fff!important}
.somfy-btn-green{background:#237a35!important;border-color:#195d27!important}.somfy-btn-green:hover{background:#195d27!important}
.somfy-btn-grey{background:#455a64!important;border-color:#34434a!important}.somfy-btn-grey:hover{background:#34434a!important}
.somfy-btn-red{background:#b3261e!important;border-color:#8c1d18!important}.somfy-btn-red:hover{background:#8c1d18!important}
.somfy-card{background:#fff;border:1px solid #dfe4e8;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,.06);padding:22px;margin-bottom:18px;color:#263238}
.somfy-card h2{margin-top:0;color:#263238}.somfy-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:18px}.somfy-stat{background:#f6f8fa;padding:16px;border:1px solid #e1e6e9;border-radius:8px;color:#263238}.somfy-num{font-size:25px;font-weight:700;color:#1976d2}
.somfy-grid{display:grid;grid-template-columns:230px 1fr;gap:12px 20px;align-items:center}.somfy-grid input[type=text],.somfy-grid input[type=password],.somfy-grid input[type=number],.somfy-grid select{width:100%;padding:10px 12px;box-sizing:border-box;background:#fff!important;color:#263238!important;border:1px solid #9eafb8!important;border-radius:6px!important}.somfy-grid input[type=checkbox]{width:auto;min-width:22px;min-height:22px}.somfy-help{grid-column:2;color:#607d8b;font-size:13px}.somfy-row{display:flex;gap:10px}.somfy-row input{flex:1}.somfy-actions{display:flex;flex-wrap:wrap;gap:12px}.somfy-actions form{margin:0}.somfy-banner{padding:15px;margin-bottom:18px;border-radius:8px;font-weight:700}.somfy-ok{color:#1b5e20;background:#e8f5e9;border:1px solid #a5d6a7}.somfy-error{color:#b71c1c;background:#ffebee;border:1px solid #ef9a9a}.somfy-notice{padding:14px;background:#fff8e1;border:1px solid #ffe082;border-radius:8px;color:#5d4037;margin-bottom:18px}
table{width:100%;border-collapse:collapse}th,td{padding:9px;border-bottom:1px solid #ddd;text-align:left;vertical-align:top;color:#263238}th{background:#f3f6f8}.mono{font-family:monospace;font-size:12px;word-break:break-all}.ok{color:#237a35;font-weight:700}
\@media(max-width:700px){.somfy-stats{grid-template-columns:1fr 1fr}.somfy-grid{grid-template-columns:1fr}.somfy-help{grid-column:1}.somfy-row{flex-direction:column}.somfy-btn,.somfy-nav a{width:100%}}
\@media(max-width:480px){.somfy-stats{grid-template-columns:1fr}}
</style>
<div class="somfy-wrap"><div class="somfy-nav"><a href="index.cgi">Startseite</a><a href="settings.cgi">Einstellungen</a><a href="udp_config.cgi">UDP-Konfiguration</a><a href="control.cgi">Steuerung</a><a href="backup.cgi">Backup</a><a href="loxone_export.cgi">Loxone-Export</a><a href="sync.cgi">Jetzt lesen</a><a href="udp_test.cgi">UDP-Test</a></div>
$ms_notice
<form method="post" action="save.cgi">
<div class="somfy-card"><h2>Lokale Somfy TaHoma API</h2><div class="somfy-grid">
<label>TaHoma Host / IP</label><input name="host" value="$host" placeholder="192.168.1.50 oder gateway-xxxx.local" required><div class="somfy-help">Ohne https:// eingeben.</div>
<label>HTTPS-Port</label><input type="number" name="tahoma_port" value="$port" min="1" max="65535" required>
<label>Developer-Token</label><div class="somfy-row"><input id="token" type="password" name="token" value="$token" required><button class="somfy-btn" type="button" onclick="let i=document.getElementById('token');i.type=i.type==='password'?'text':'password'">Anzeigen</button></div>
<label>SSL-Zertifikat prüfen</label><input type="checkbox" name="ssl_verify" $ssl><div class="somfy-help">Bei der lokalen TaHoma-API meist zunächst deaktiviert lassen.</div>
<label>API-Timeout</label><input type="number" name="timeout" value="$timeout" min="5" max="120">
</div></div>
<div class="somfy-card"><h2>Loxone UDP</h2><div class="somfy-grid">
<label>UDP aktivieren</label><input type="checkbox" name="udp_enabled" $udp>
<label>Miniserver aus LoxBerry</label><select name="miniserver">$options</select><div class="somfy-help">Die Liste wird direkt aus der LoxBerry-Grundkonfiguration gelesen.</div>
<label>Manuelle Ziel-IP</label><input name="udp_host_manual" value="$manual_host" placeholder="Nur verwenden, wenn kein Miniserver auswählbar ist"><div class="somfy-help">Wird nur genutzt, wenn oben kein Miniserver gewählt wurde.</div>
<label>UDP-Port</label><input type="number" name="udp_port" value="$udp_port" min="1" max="65535">
<label>UDP-Präfix</label><input name="prefix" value="$prefix">
<label>UDP-Sendeverhalten</label><select name="udp_send_mode"><option value="all" $mode_all>Alle ausgewählten Werte bei jedem Lauf senden</option><option value="changes" $mode_changes>Nur geänderte ausgewählte Werte senden</option></select><div class="somfy-help">Im Modus "Alle" werden die ausgewählten Werte in jedem eingestellten Intervall erneut an Loxone übertragen.</div>
</div></div>

<div class="somfy-card"><h2>Loxone UDP-Steuerung</h2><div class="somfy-grid">
<label>UDP-Steuerung empfangen</label><input type="checkbox" name="udp_control_enabled" $udp_control><div class="somfy-help">Empfängt kurze Befehle von Loxone und leitet sie an die lokale TaHoma API weiter.</div>
<label>Empfangsport</label><input type="number" name="udp_control_port" value="$udp_control_port" min="1" max="65535"><div class="somfy-help">Standard: 7001. Dieser UDP-Port muss vom Miniserver zum LoxBerry erreichbar sein.</div>
<label>Erlaubter Sender</label><select name="udp_control_source">$source_options</select><div class="somfy-help">Die Miniserver werden direkt aus der LoxBerry-Grundkonfiguration gelesen. Empfohlen: genau den Miniserver auswählen, der die Somfy-Befehle sendet.</div>
<label>Format</label><div class="mono">Somfy_Geraet=down<br>Somfy_Geraet=up<br>Somfy_Geraet=stop<br>Somfy_Geraet=setClosure:50</div><div class="somfy-help">Die tatsächlich erlaubten Befehle werden dynamisch aus dem letzten TaHoma-Readback geprüft.</div>
</div></div>
<div class="somfy-card"><h2>Loxone Beispielbefehle</h2><div class="somfy-grid">
<label>Protokoll</label><select name="loxone_command_protocol"><option value="https" $proto_https>HTTPS (empfohlen)</option><option value="http" $proto_http>HTTP</option></select><div class="somfy-help">Wird für die Beispielbefehle auf der Steuerungsseite und im CSV-Export verwendet.</div>
<label>LoxBerry Hostname oder IP</label><input name="loxone_command_host" value="$command_host" placeholder="loxberry.local oder 192.168.1.20"><div class="somfy-help">Ohne http:// oder https:// und ohne Pfad eingeben. Benutzername und Passwort werden nicht gespeichert.</div>
<label>Verbindung prüfen</label><a class="somfy-btn" href="loxone_url_test.cgi">Konfigurierte Basisadresse testen</a><div class="somfy-help">Ein HTTP-Status wie 200, 301, 401 oder 403 bedeutet, dass der Webserver erreichbar ist.</div>
</div></div>
<div class="somfy-card"><h2>Scheduler</h2><div class="somfy-grid"><label>Abrufintervall</label><input type="number" name="interval" value="$interval" min="1" max="1440"><div class="somfy-help">Intervall in Minuten.</div></div></div>
<div class="somfy-card"><div class="somfy-actions"><button class="somfy-btn somfy-btn-green" type="submit">Einstellungen speichern</button><a class="somfy-btn somfy-btn-grey" href="index.cgi">Abbrechen</a></div></div></form></div>
HTML
LoxBerry::Web::lbfooter();
sub get_servers {
    my @raw = eval { LoxBerry::System::get_miniservers() };
    @raw = @{$raw[0]} if @raw == 1 && ref($raw[0]) eq 'ARRAY';
    my @out; my $i = 0;
    for my $m (@raw) {
        next unless ref($m) eq 'HASH';
        $i++;
        my $no = first($m, qw(NO MSNO NUMBER No no msno)) // $i;
        my $name = first($m, qw(NAME MSNAME Name name LABEL label)) // "Miniserver $no";
        my $host = first($m, qw(IPADDRESS IPADDRESSLOCAL IPAddress IpAddress Ipaddress ipaddress HOSTNAME Hostname hostname HOST host IP ip)) // '';
        next unless length $host;
        push @out, { no => $no, name => $name, host => $host };
    }
    return @out;
}
sub first {
    my ($h,@keys)=@_;
    for my $key (@keys) {
        return $h->{$key} if defined $h->{$key} && length $h->{$key};
    }
    return undef;
}

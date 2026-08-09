#!/usr/bin/perl
use strict; use warnings; use utf8; use CGI;
use lib "/opt/loxberry/bin/plugins/somfy_tahoma_connect"; use config;
require LoxBerry::Web; use LoxBerry::System; binmode STDOUT, ':encoding(UTF-8)';
my $q=CGI->new; my $cfg=config::read_config()||{}; my @err;
sub trim{my$v=shift//'';$v=~s/^\s+|\s+$//g;$v}
$cfg->{TAHOMA_HOST}=trim($q->param('host')); $cfg->{TAHOMA_TOKEN}=trim($q->param('token'));
$cfg->{TAHOMA_PORT}=int($q->param('tahoma_port')||8443); $cfg->{API_TIMEOUT}=int($q->param('timeout')||20);
$cfg->{SSL_VERIFY}=defined$q->param('ssl_verify')?'true':'false'; $cfg->{UDP_ENABLED}=defined$q->param('udp_enabled')?'true':'false';
$cfg->{UDP_CONTROL_ENABLED}=defined$q->param('udp_control_enabled')?'true':'false';
$cfg->{UDP_CONTROL_PORT}=int($q->param('udp_control_port')||7001);
my $udp_control_source=trim($q->param('udp_control_source'));
if($udp_control_source eq 'any'){
    $cfg->{UDP_CONTROL_SOURCE_MODE}='any';
    $cfg->{UDP_CONTROL_MSNO}='';
    $cfg->{UDP_CONTROL_ALLOWED_IP}='';
} elsif($udp_control_source =~ /^ms:(.+)$/){
    my $wanted=$1; my $ms=find_server($wanted);
    if($ms){
        $cfg->{UDP_CONTROL_SOURCE_MODE}='miniserver';
        $cfg->{UDP_CONTROL_MSNO}=$ms->{no};
        $cfg->{UDP_CONTROL_ALLOWED_IP}=$ms->{host};
    } else {
        $cfg->{UDP_CONTROL_SOURCE_MODE}='miniserver';
        $cfg->{UDP_CONTROL_MSNO}=$wanted;
        $cfg->{UDP_CONTROL_ALLOWED_IP}='';
    }
} else {
    $cfg->{UDP_CONTROL_SOURCE_MODE}='miniserver';
    $cfg->{UDP_CONTROL_MSNO}='';
    $cfg->{UDP_CONTROL_ALLOWED_IP}='';
}
my $command_protocol=lc(trim($q->param('loxone_command_protocol'))); $command_protocol='https' unless $command_protocol=~/^(?:http|https)$/;
my $command_host=trim($q->param('loxone_command_host')); $command_host=~s{^https?://}{}i; $command_host=~s{/.*$}{};
$cfg->{LOXONE_COMMAND_PROTOCOL}=$command_protocol; $cfg->{LOXONE_COMMAND_HOST}=$command_host;
my $send_mode=trim($q->param('udp_send_mode')); $send_mode='all' unless $send_mode=~/^(?:all|changes)$/; $cfg->{UDP_SEND_MODE}=$send_mode; $cfg->{SEND_ONLY_CHANGES}=($send_mode eq 'changes')?'true':'false'; $cfg->{UDP_PORT}=int($q->param('udp_port')||5007); $cfg->{INTERVAL}=int($q->param('interval')||15); $cfg->{UDP_PREFIX}=trim($q->param('prefix'))||'Somfy';
push @err,'TaHoma Host fehlt.' unless length $cfg->{TAHOMA_HOST}; push @err,'Developer-Token fehlt.' unless length $cfg->{TAHOMA_TOKEN};
push @err,'LoxBerry Hostname oder IP für Beispielbefehle fehlt.' unless length $cfg->{LOXONE_COMMAND_HOST};
push @err,'Ungültiger LoxBerry Hostname oder IP.' if length($cfg->{LOXONE_COMMAND_HOST}) && $cfg->{LOXONE_COMMAND_HOST}=~/[\s\/]/;
my $msno=trim($q->param('miniserver')); my $manual_host=trim($q->param('udp_host_manual'));
$cfg->{LOXONE_MSNO}=''; $cfg->{UDP_HOST}=''; delete $cfg->{LOXONE_NAME};
if(length $msno){
    my $ms=find_server($msno);
    if($ms){$cfg->{LOXONE_MSNO}=$ms->{no};$cfg->{UDP_HOST}=$ms->{host};$cfg->{LOXONE_NAME}=$ms->{name};}
    else{push @err,'Der gewählte Miniserver wurde in der LoxBerry-Grundkonfiguration nicht gefunden.';}
} elsif(length $manual_host){
    $cfg->{UDP_HOST}=$manual_host;
}
if(($cfg->{UDP_ENABLED}//'false') eq 'true' && !length($cfg->{UDP_HOST}//'')){
    push @err,'Für UDP muss ein Miniserver gewählt oder eine manuelle Ziel-IP eingetragen werden.';
}
push @err,'Ungültiger UDP-Steuerungsport.' if ($cfg->{UDP_CONTROL_PORT}//0) < 1 || ($cfg->{UDP_CONTROL_PORT}//0) > 65535;
if(($cfg->{UDP_CONTROL_ENABLED}//'false') eq 'true' && ($cfg->{UDP_CONTROL_SOURCE_MODE}//'miniserver') eq 'miniserver' && !length($cfg->{UDP_CONTROL_ALLOWED_IP}//'')){ push @err,'Für die UDP-Steuerung muss unter Erlaubter Sender ein Miniserver aus der LoxBerry-Grundkonfiguration gewählt werden.'; }
my $ok=0; if(!@err){eval{config::write_config($cfg);$ok=1};push@err,$@ if$@;}
LoxBerry::Web::lbheader('Somfy TaHoma Connect - Speichern','','');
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
<div class="somfy-wrap"><div class="somfy-nav"><a href="index.cgi">Startseite</a><a href="settings.cgi">Einstellungen</a><a href="udp_config.cgi">UDP-Konfiguration</a><a href="control.cgi">Steuerung</a><a href="backup.cgi">Backup</a><a href="loxone_export.cgi">Loxone-Export</a><a href="sync.cgi">Jetzt Geräte lesen</a><a href="udp_test.cgi">UDP-Test</a></div>
<div class="somfy-card"><h2>Somfy TaHoma Connect</h2>
HTML
my $class=$ok?'somfy-ok':'somfy-error';
my $title=$ok?'Einstellungen gespeichert':'Einstellungen nicht gespeichert';
print '<div class="somfy-banner '.$class.'"><strong>'.$title.'</strong>';
if($ok){ print '<br>Die Konfiguration wurde erfolgreich übernommen. Der UDP-Steuerungslistener übernimmt Änderungen spätestens beim nächsten 1-Minuten-Cronlauf.</div><div class="somfy-actions"><a class="somfy-btn somfy-btn-green" href="sync.cgi">Jetzt Geräte lesen</a><a class="somfy-btn" href="udp_test.cgi">UDP testen</a><a class="somfy-btn somfy-btn-grey" href="settings.cgi">Zurück zu den Einstellungen</a><a class="somfy-btn somfy-btn-grey" href="index.cgi">Zur Startseite</a></div>'; }
else { print '<br>Bitte korrigiere die folgenden Angaben.</div><ul><li>'.join('</li><li>',map { html_escape($_) } @err).'</li></ul><div class="somfy-actions"><a class="somfy-btn somfy-btn-grey" href="settings.cgi">Zurück zu den Einstellungen</a></div>'; }
print '</div></div>';
LoxBerry::Web::lbfooter(); exit($ok?0:1);

sub html_escape { my $t=shift // ''; $t=~s/&/&amp;/g; $t=~s/</&lt;/g; $t=~s/>/&gt;/g; $t=~s/"/&quot;/g; $t=~s/'/&#39;/g; return $t; }

sub find_server {
    my $wanted=shift;
    my @raw=eval { LoxBerry::System::get_miniservers() };
    @raw=@{$raw[0]} if @raw==1 && ref($raw[0]) eq 'ARRAY';
    my $i=0;
    for my $m (@raw) {
        next unless ref($m) eq 'HASH';
        $i++;
        my $no=first($m,qw(NO MSNO NUMBER No no msno)) // $i;
        next unless "$no" eq "$wanted";
        my $host=first($m,qw(IPADDRESS IPADDRESSLOCAL IPAddress IpAddress Ipaddress ipaddress HOSTNAME Hostname hostname HOST host IP ip)) // '';
        my $name=first($m,qw(NAME MSNAME Name name LABEL label)) // "Miniserver $no";
        return {no=>$no,host=>$host,name=>$name} if length $host;
    }
    return undef;
}
sub first {
    my ($h,@keys)=@_;
    for my $key (@keys) { return $h->{$key} if defined $h->{$key} && length $h->{$key}; }
    return undef;
}

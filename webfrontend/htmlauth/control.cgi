#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use JSON::PP ();
use Encode qw(encode_utf8);
use CGI;
use Digest::SHA qw(sha1_hex);

use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use somfy_ui qw(css nav esc protocol);
use config;
use somfy_control qw(safe_key);
require LoxBerry::Web;
binmode STDOUT, ':encoding(UTF-8)';

my $STAGE = 'Start';
sub _diag_escape {
    my $text = shift // '';
    $text =~ s/&/&amp;/g; $text =~ s/</&lt;/g; $text =~ s/>/&gt;/g; $text =~ s/"/&quot;/g;
    return $text;
}
$SIG{__DIE__} = sub {
    my $error = shift;
    return if $^S;
    my $safe_error = _diag_escape($error);
    my $safe_stage = _diag_escape($STAGE);
    print "Content-Type: text/html; charset=UTF-8\r\n\r\n" unless $ENV{SOMFY_HEADER_SENT};
    print '<!doctype html><html><head><meta charset="utf-8"><title>Somfy Diagnose</title></head><body style="font-family:Arial;padding:20px">';
    print '<h2>Somfy Steuerung - Laufzeitfehler</h2><p><strong>Phase:</strong> '.$safe_stage.'</p>';
    print '<pre style="white-space:pre-wrap;background:#f3f3f3;padding:12px;border:1px solid #ccc">'.$safe_error.'</pre>';
    print '<p>Bitte diese Meldung vollstaendig kopieren.</p></body></html>';
    exit 1;
};

$STAGE='Request auswerten';
my $q=CGI->new;
my $feedback_status=$q->param('status')//'...';
$feedback_status='' if $feedback_status eq '...';
my $feedback_command=$q->param('cmd')//'';
my $feedback_execid=$q->param('execid')//'';
my $feedback_error=$q->param('error')//'';
my $feedback_target=$q->param('target')//'';
$feedback_status='' unless $feedback_status =~ /^(?:ok|error)$/;
$feedback_target='' unless $feedback_target =~ /^[a-f0-9]{40}$/;
sub command_anchor { my($device,$command)=@_; return 'cmd-'.sha1_hex(($device//'')."\0".($command//'')); }

$STAGE='Konfiguration laden';
my $DATA='/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $devices=[];
my $cfg=config::read_config()||{};
my $command_protocol=lc($cfg->{LOXONE_COMMAND_PROTOCOL}//'https');
$command_protocol='https' unless $command_protocol=~/^(?:http|https)$/;
my $command_host=$cfg->{LOXONE_COMMAND_HOST}//'loxberry.local';
my $udp_control_port=$cfg->{UDP_CONTROL_PORT}//7001; $udp_control_port=7001 unless $udp_control_port=~/^\d+$/;
my $udp_prefix=safe_key($cfg->{UDP_PREFIX}//'Somfy')||'Somfy';
$command_host=~s{^https?://}{}i; $command_host=~s{/.*$}{};
$command_host='loxberry.local' unless length $command_host;
$STAGE='Geraetecache lesen';
if(open my$fh,'<',"$DATA/devices_cache.json"){
    local $/;
    my $raw=<$fh>;
    close $fh;
    my $decoded=eval{JSON::PP::decode_json($raw)};
    $devices=$decoded if ref($decoded) eq 'ARRAY';
}
sub safe_commands {
    my($device)=@_;
    return [] unless ref($device) eq 'HASH';
    my$c=$device->{commands};
    return $c if ref($c) eq 'ARRAY';
    return [values %$c] if ref($c) eq 'HASH';
    return [];
}

sub url_encode { my($v)=@_;$v='' unless defined$v;my$b=encode_utf8($v);$b=~s/([^A-Za-z0-9\-._~])/sprintf('%%%02X',ord($1))/eg;return$b; }
sub command_label {
    my($name)=@_;
    my%labels=(up=>'Auf',down=>'Ab',open=>'Öffnen',close=>'Schliessen',stop=>'Stop',my=>'my-Position',setClosure=>'Position',setPosition=>'Position');
    return $labels{$name}//$name;
}
sub default_value { my($name,$idx)=@_; return 50 if $idx==1 && $name=~/^(?:setClosure|setPosition|setDeployment|setIntensity)$/i; return 0; }
sub command_url {
    my($device,$command,$nparams)=@_;
    my$url=$command_protocol.'://<BENUTZER>:<PASSWORT>@'.$command_host.'/admin/plugins/somfy_tahoma_connect/control_exec.cgi?device='.url_encode($device).'&command='.url_encode($command);
    if($nparams==1){$url.='&value='.default_value($command,1)}
    elsif($nparams>1){for my$i(1..$nparams){$url.='&p'.$i.'='.default_value($command,$i)}}
    return$url;
}
sub example_row {
    my($label,$url)=@_;my$safe=esc($url);
    return '<div class="cmd-example"><div class="cmd-label">'.esc($label).'</div><div class="cmd-copy-row"><code class="cmd-url">'.$safe.'</code><button type="button" class="copy-btn" data-copy="'.$safe.'">Kopieren</button></div></div>';
}

$STAGE='LoxBerry Header erzeugen';
LoxBerry::Web::lbheader('Somfy Steuerung','','');
$ENV{SOMFY_HEADER_SENT}=1;
$STAGE='HTML und CSS ausgeben';
print css();
print q{<style>
.control-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:16px}.device-card{border:1px solid #dce3e8;border-radius:9px;padding:15px;background:#fff}.command-list{display:flex;flex-direction:column;gap:10px}.command-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:9px;background:#f7f9fa;border:1px solid #e3e8eb;border-radius:7px}.command-name{font-weight:700;min-width:120px}.command-row input{width:90px!important;min-width:70px;padding:8px!important;margin:0!important}.control-action-btn,.control-action-btn:visited,.control-action-btn:hover,.control-action-btn:focus{display:inline-flex!important;width:auto!important;min-width:80px!important;height:36px!important;padding:7px 12px!important;margin:0!important;border:1px solid #084a8a!important;border-radius:6px!important;background:#0b5cad!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font:700 13px/1 Arial,sans-serif!important;text-decoration:none!important;box-shadow:none!important;cursor:pointer!important}.control-action-btn:hover{background:#084a8a!important}.loxone-examples{margin-top:12px;border-top:1px solid #e1e6ea;padding-top:8px}.loxone-examples summary{cursor:pointer;font-weight:700;color:#0b5cad}.cmd-example{margin:8px 0;padding:9px;background:#f8fafb;border:1px solid #e0e6ea;border-radius:7px}.cmd-label{font-weight:700;font-size:13px;margin-bottom:5px}.cmd-copy-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:7px;align-items:center}.cmd-url{display:block;padding:8px;background:#fff;border:1px solid #d9e0e5;border-radius:5px;overflow-wrap:anywhere;word-break:break-word;white-space:normal;font:12px/1.4 monospace}.copy-btn,.copy-btn:hover,.copy-btn:focus{display:inline-flex!important;width:auto!important;min-width:70px!important;height:30px!important;padding:4px 8px!important;margin:0!important;border:1px solid #34434a!important;border-radius:5px!important;background:#455a64!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font:700 12px/1 Arial,sans-serif!important;cursor:pointer!important}.copy-btn.copied{background:#237a35!important}.command-row.command-feedback{border:2px solid #0b5cad;background:#eef6ff;scroll-margin-top:24px}.command-flash{width:100%;padding:9px 11px;border-radius:6px;font-weight:700;box-sizing:border-box}.command-flash.ok{background:#e8f5ec;color:#165c2a;border:1px solid #9bcaaa}.command-flash.error{background:#fff0ef;color:#8a1f17;border:1px solid #e3a39d}.command-flash small{display:block;font-weight:400;margin-top:3px}.udp-control-box{flex:1 1 100%;margin-top:7px;padding:9px;background:#eef7ff;border:1px solid #b9d7f2;border-radius:6px}.udp-control-title{font-weight:700;font-size:12px;margin-bottom:5px;color:#244b68}.udp-command{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:7px;align-items:center;margin:5px 0}.udp-command code{display:block;padding:7px;background:#fff;border:1px solid #ccdbe6;border-radius:5px;overflow-wrap:anywhere;word-break:break-word;font:12px/1.4 monospace}
</style>};
print '<div class="somfy-wrap">'.nav().'<div class="somfy-card"><h2>Dynamische Gerätesteuerung</h2><p>Die Befehle werden direkt aus dem letzten TaHoma-Readback übernommen. Es werden keine Command-Namen mehr erraten.</p>';
if(!@$devices){print '<div class="notice">Bitte zuerst Werte lesen.</div>'}
print '<div class="control-grid">';
my$count=0;
$STAGE='Geraete und Befehle darstellen';
for my$device(@$devices){
    next unless ref($device) eq 'HASH';
    my@commands=grep{ref($_)eq'HASH'&&length($_->{name}//'')}@{safe_commands($device)};
    next unless @commands;
    $count++;
    my$device_url=$device->{id}//'';
    print '<div class="device-card"><h3>'.esc($device->{label}//$device_url).'</h3><p><span class="tag">'.esc(protocol($device_url)).'</span> <code>'.esc($device_url).'</code></p><div class="command-list">';
    for my$cmd(@commands){
        my$name=$cmd->{name}//'';my$n=($cmd->{nparams}//0);$n=0 unless defined($n)&&$n=~/^\d+$/;$n=int($n);$n=8 if$n>8;
        my$anchor=command_anchor($device_url,$name);
        my$is_target=($feedback_target ne '' && $feedback_target eq substr($anchor,4));
        print '<form id="'.esc($anchor).'" class="command-row'.($is_target?' command-feedback':'').'" method="post" action="control_exec.cgi"><input type="hidden" name="device" value="'.esc($device_url).'"><input type="hidden" name="command" value="'.esc($name).'"><input type="hidden" name="return_to" value="control"><input type="hidden" name="target" value="'.esc(substr($anchor,4)).'"><span class="command-name">'.esc(command_label($name)).'</span>';
        if($is_target && $feedback_status){
            my$msg=$feedback_status eq 'ok' ? 'Befehl '.uc($feedback_command||$name).' wurde an TaHoma übergeben.' : 'Befehl '.uc($feedback_command||$name).' konnte nicht ausgeführt werden.';
            print '<div class="command-flash '.esc($feedback_status).'">'.esc($msg);
            print '<small>Execution-ID: <code>'.esc($feedback_execid).'</code></small>' if $feedback_execid ne '';
            print '<small>'.esc($feedback_error).'</small>' if $feedback_error ne '';
            print '</div>';
        }
        if($n==1){print '<label>Wert <input name="value" value="'.default_value($name,1).'" inputmode="decimal"></label>'}
        elsif($n>1){for my$i(1..$n){print '<label>P'.$i.' <input name="p'.$i.'" value="'.default_value($name,$i).'" inputmode="decimal"></label>'}}
        print '<button class="control-action-btn" type="submit">Senden</button>';
        my $stable_id=safe_key($device->{key}//'device')||'device'; my $readable_id=safe_key($device->{label}//'');
        my $udp_suffix=$name; if($n==1){$udp_suffix.=':'.default_value($name,1)}elsif($n>1){$udp_suffix.=':'.join(',',map{default_value($name,$_)}1..$n)}
        my $udp_stable=$udp_prefix.'_'.$stable_id.'='.$udp_suffix;
        print '<div class="udp-control-box"><div class="udp-control-title">Loxone UDP (empfohlen) - Ausgang: <code>/dev/udp/'.esc($command_host).'/'.esc($udp_control_port).'</code></div><div class="udp-command"><code>'.esc($udp_stable).'</code><button type="button" class="copy-btn" data-copy="'.esc($udp_stable).'">Kopieren</button></div>';
        if($readable_id && lc($readable_id) ne lc($stable_id)){my$u=$udp_prefix.'_'.$readable_id.'='.$udp_suffix;print '<div class="udp-command"><code>'.esc($u).'</code><button type="button" class="copy-btn" data-copy="'.esc($u).'">Kopieren</button></div>'}
        print '</div></form>';
    }
    print '</div><details class="loxone-examples"><summary>HTTP/HTTPS-Alternative anzeigen</summary>';
    for my$cmd(@commands){my$name=$cmd->{name}//'';my$n=($cmd->{nparams}//0);$n=0 unless defined($n)&&$n=~/^\d+$/;$n=int($n);print example_row(command_label($name),command_url($device_url,$name,$n));}
    print '<p>UDP ist für Loxone der empfohlene Steuerweg. Bei HTTP/HTTPS-Befehlen mit Parametern kann der Wert in der URL angepasst werden.</p></details></div>';
}
print '</div><div class="notice">Keine Geräte mit gemeldeten Steuerbefehlen gefunden. Bitte Werte neu lesen.</div>' unless$count;
print q{</div></div><script>if(location.hash){var t=document.querySelector(location.hash);if(t){setTimeout(function(){t.scrollIntoView({behavior:'smooth',block:'center'});var b=t.querySelector('button[type=submit]');if(b)b.focus();},120)}}document.addEventListener('click',function(e){var b=e.target.closest('.copy-btn');if(!b)return;var t=b.getAttribute('data-copy')||'';function ok(){b.textContent='Kopiert';b.classList.add('copied');setTimeout(function(){b.textContent='Kopieren';b.classList.remove('copied')},1200)}if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok)}else{var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');document.body.removeChild(a);ok()}});</script>};
LoxBerry::Web::lbfooter();

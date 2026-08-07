#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use CGI;
use JSON::PP ();
use Scalar::Util qw(looks_like_number);
use Encode qw(encode_utf8);
use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use config;
use somfy_api;
use logger;
$logger::CONSOLE=0;

binmode STDOUT, ':encoding(UTF-8)';

sub esc {
    my ($v)=@_;
    $v='' unless defined $v;
    $v=eval { JSON::PP::encode_json($v) } if ref($v);
    $v='' unless defined $v;
    $v =~ s/&/&amp;/g; $v =~ s/</&lt;/g; $v =~ s/>/&gt;/g; $v =~ s/"/&quot;/g;
    return $v;
}
sub page {
    my ($title,$body,$status)=@_;
    $status ||= '200 OK';
    print "Status: $status\r\n";
    print "Content-Type: text/html; charset=UTF-8\r\n\r\n";
    print '<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">';
    print '<title>'.esc($title).'</title><style>body{font-family:Arial,sans-serif;background:#f4f5f7;margin:0;padding:24px;color:#222}.box{max-width:900px;margin:auto;background:#fff;border-radius:10px;padding:22px;box-shadow:0 1px 5px #bbb}.ok{border-left:6px solid #198754}.bad{border-left:6px solid #b42318}code{word-break:break-all;white-space:pre-wrap}.btn{display:inline-block!important;width:auto!important;background:#333!important;color:#fff!important;padding:10px 15px!important;border-radius:5px;text-decoration:none!important;font-weight:bold}</style></head><body>';
    print '<div class="box '.($status =~ /^2/ ? 'ok':'bad').'">'.$body.'<p><a class="btn" href="control.cgi">Zurück zur Steuerung</a></p></div></body></html>';
}

sub url_escape { my($v)=@_; $v='' unless defined $v; my$b=encode_utf8($v); $b=~s/([^A-Za-z0-9\-._~])/sprintf('%%%02X',ord($1))/eg; return $b; }

sub redirect_to_control {
    my(%args)=@_;
    my@pairs;
    for my$k(qw(status cmd execid error target)){
        next unless defined $args{$k} && length $args{$k};
        my$v=$args{$k};
        $v=substr($v,0,300) if $k eq 'error';
        push @pairs, url_escape($k).'='.url_escape($v);
    }
    my$url='control.cgi'.(@pairs?'?'.join('&',@pairs):'');
    $url.='#cmd-'.$args{target} if $args{target};
    print "Status: 303 See Other\r\n";
    print "Location: $url\r\n";
    print "Cache-Control: no-store\r\n\r\n";
}

my $ok = eval {
    my $q=CGI->new;
    my $device=$q->param('device')//'';
    my $command=$q->param('command')//$q->param('cmd')//'';
    my $return_to=$q->param('return_to')//'';
    my $target=$q->param('target')//'';
    $target='' unless $target =~ /^[a-f0-9]{40}$/;

    if ($device eq '' || $command eq '') {
        page('Somfy Steuerung', '<h2>Kein Steuerbefehl angegeben</h2><p>Dieser Endpunkt benötigt die Parameter <code>device</code> und <code>cmd</code>.</p><p>Bitte den Befehl über die Seite <strong>Steuerung</strong> aufrufen.</p>', '400 Bad Request');
        return 1;
    }

    my $DATA='/opt/loxberry/data/plugins/somfy_tahoma_connect';
    my $devices=[];
    if(open my $fh,'<',"$DATA/devices_cache.json"){
        local $/; my $raw=<$fh>; close $fh;
        my $decoded=JSON::PP::decode_json($raw);
        $devices=$decoded if ref($decoded) eq 'ARRAY';
    }
    sub safe_commands {
        my($d)=@_;
        return [] unless ref($d) eq 'HASH';
        my$c=$d->{commands};
        return $c if ref($c) eq 'ARRAY';
        return [values %$c] if ref($c) eq 'HASH';
        return [];
    }
    my($device_info)=grep{ref($_)eq'HASH'&&($_->{id}//'')eq$device}@$devices;
    my($command_info)=$device_info ? grep{ref($_)eq'HASH'&&($_->{name}//'')eq$command}@{safe_commands($device_info)} : ();
    my $nparams=$command_info ? ($command_info->{nparams}//0) : 0;
    $nparams=0 unless defined($nparams)&&$nparams=~/^\d+$/; $nparams=int($nparams); $nparams=8 if $nparams>8;
    my @params;
    my $validation_error='';
    if(!$device_info){$validation_error='Gerät wurde im aktuellen Readback nicht gefunden.'}
    elsif(!$command_info){$validation_error='Der angeforderte Befehl wird von diesem Gerät nicht gemeldet.'}
    elsif($nparams==1){
        my$v=defined($q->param('value'))?$q->param('value'):$q->param('position');
        if(!defined$v||$v eq ''){$validation_error='Für diesen Befehl fehlt der Parameter value.'}
        else{push@params,looks_like_number($v)?0+$v:$v}
    } elsif($nparams>1){
        for my$i(1..$nparams){my$v=$q->param('p'.$i);if(!defined$v||$v eq ''){$validation_error="Parameter p$i fehlt.";last}push@params,looks_like_number($v)?0+$v:$v}
    }

    if ($validation_error) {
        logger::error("Steuerung abgewiesen: device=$device command=$command error=$validation_error");
        if($return_to eq 'control'){
            redirect_to_control(status=>'error',cmd=>$command,error=>$validation_error,target=>$target);
        }else{
            page('Steuerung fehlgeschlagen','<h2>Steuerung fehlgeschlagen</h2><p><strong>'.esc($validation_error).'</strong></p><p>Gerät: <code>'.esc($device).'</code><br>Befehl: <code>'.esc($command).'</code></p>','400 Bad Request');
        }
        return 1;
    }

    my $cfg=config::read_config()||{};
    my($res,$err,$detail)=somfy_api::execute_command($cfg->{TAHOMA_HOST},$cfg->{TAHOMA_PORT},$cfg->{TAHOMA_TOKEN},(($cfg->{SSL_VERIFY}//'false')eq'true'),$cfg->{API_TIMEOUT},$device,$command,\@params);
    my$exec_id=ref($res)eq'HASH'?($res->{execId}//''):'';
    my$state=ref($res)eq'HASH'?($res->{state}//'ACCEPTED'):'ACCEPTED';
    my$payload=ref($detail)eq'HASH'&&ref($detail->{request})?JSON::PP::encode_json($detail->{request}):'';
    if($err){
        logger::error("Steuerung fehlgeschlagen: device=$device command=$command error=$err payload=$payload");
        if($return_to eq 'control'){
            redirect_to_control(status=>'error',cmd=>$command,error=>$err,target=>$target);
        }else{
            page('Steuerung fehlgeschlagen','<h2>Steuerung fehlgeschlagen</h2><p><strong>'.esc($err).'</strong></p><p>Gerät: <code>'.esc($device).'</code><br>Befehl: <code>'.esc($command).'</code></p><details><summary>Payload</summary><code>'.esc($payload).'</code></details>','500 Internal Server Error');
        }
    } else {
        logger::info("Steuerung angenommen: device=$device command=$command params=".join(',',@params)." execId=$exec_id state=$state payload=$payload");
        if($return_to eq 'control'){
            redirect_to_control(status=>'ok',cmd=>$command,execid=>$exec_id,target=>$target);
        }else{
            page('Befehl gesendet','<h2>Befehl an TaHoma übergeben</h2><p><strong>Befehl:</strong> '.esc($command).'<br><strong>Status:</strong> '.esc($state).($exec_id?'<br><strong>Execution-ID:</strong> <code>'.esc($exec_id).'</code>':'').'</p><p>Bitte prüfen, ob das Gerät reagiert hat.</p><details><summary>Diagnosedaten</summary><p>Gerät: <code>'.esc($device).'</code></p><p>Parameter: <code>'.esc(join(',',@params)).'</code></p><p>Payload: <code>'.esc($payload).'</code></p></details>','200 OK');
        }
    }
    return 1;
};

if (!$ok) {
    my $fatal=$@||'Unbekannter Perl-Fehler';
    eval { logger::error("control_exec.cgi Laufzeitfehler: $fatal") };
    page('Interner Fehler','<h2>Interner Fehler in control_exec.cgi</h2><p>Der Somfy-Befehl kann bereits ausgeführt worden sein. Die folgende Meldung betrifft die Verarbeitung der Antwort:</p><pre>'.esc($fatal).'</pre>','500 Internal Server Error');
}

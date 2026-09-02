#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use IO::Socket::INET;
use Socket qw(sockaddr_in inet_ntoa inet_aton);
use POSIX qw(setsid strftime);
use File::Path qw(make_path);
use Fcntl qw(:flock);
use JSON::PP ();

use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use config;
use logger;
use somfy_control qw(load_devices parse_udp_message execute_cached_command);

my $DATA='/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $CACHE="$DATA/devices_cache.json";
my $PIDFILE="$DATA/udp_control_listener.pid";
my $STATUS="$DATA/udp_control_status.cfg";
my $ENSURE_LOCK="$DATA/udp_control_ensure.lock";
my $DAEMON_LOCK="$DATA/udp_control_daemon.lock";
make_path($DATA,{mode=>0750}) unless -d $DATA;

my $action=shift(@ARGV)//'--foreground';
if($action eq '--status'){ exit print_status(); }
if($action eq '--stop'){ exit stop_daemon(); }
if($action eq '--ensure'){ exit ensure_daemon(); }
if($action eq '--daemon'){ daemonize(); exit run_listener_safe(); }
exit run_listener_safe();

sub cfg { return config::read_config()||{}; }
sub pid_read { return 0 unless -f $PIDFILE; open my$f,'<',$PIDFILE or return 0; my$p=<$f>//0;close$f;chomp$p;return $p=~/^\d+$/?$p:0; }
sub alive {
    my $p=shift;
    return 0 unless $p && $p =~ /^\d+$/ && kill(0,$p);
    # Schutz vor wiederverwendeten PIDs nach Reboot/Crash.
    if (open my $fh,'<',"/proc/$p/cmdline") {
        local $/; my $cmd=<$fh>//''; close $fh;
        return 0 unless $cmd =~ /somfy_udp_listener\.pl/;
    }
    return 1;
}
sub status_read { my%h;if(open my$f,'<',$STATUS){while(<$f>){chomp;my($k,$v)=split(/=/,$_,2);$h{$k}=$v if defined$k}close$f}return%h; }
sub status_write { my(%h)=@_; my$tmp="$STATUS.tmp.$$"; open my$f,'>',$tmp or return; for my$k(sort keys%h){my$v=$h{$k}//'';$v=~s/[\r\n]/ /g;print$f "$k=$v\n"}close$f;rename$tmp,$STATUS; }

sub ensure_daemon {
    open my$ef,'>>',$ENSURE_LOCK or do { logger::error("UDP Listener Ensure-Lock nicht schreibbar: $!"); return 1; };
    return 0 unless flock($ef, LOCK_EX | LOCK_NB);

    my$c=eval{cfg()};
    if(!$c || ref($c) ne 'HASH'){
        logger::error('UDP-Steuerung: Konfiguration beim Start noch nicht verfügbar; erneuter Versuch durch Cron');
        status_write(STATE=>'WAITING',PID=>'',LAST_RESULT=>'WAITING',LAST_ERROR=>'Konfiguration nicht verfügbar');
        return 1;
    }
    my$enabled=(($c->{PLUGIN_ENABLED}//'true')eq'true' && ($c->{UDP_CONTROL_ENABLED}//'false')eq'true');
    my$p=pid_read();
    if(!$enabled){ stop_daemon() if alive($p); return 0; }
    my$port=$c->{UDP_CONTROL_PORT}//7001; $port=7001 unless $port=~/^\d+$/&&$port>=1&&$port<=65535;
    my%st=status_read();
    if(alive($p) && ($st{PORT}//'') eq "$port"){ return 0; }
    unlink $PIDFILE if $p && !alive($p); # stale PID nach Crash/Reboot
    stop_daemon() if alive($p);
    my$pid=fork();
    if(!defined$pid){ logger::error("UDP-Steuerung: fork fehlgeschlagen: $!"); return 1; }
    return 0 if $pid;
    exec($^X,$0,'--daemon');
    logger::error("UDP-Steuerung: exec fehlgeschlagen: $!");
    exit 1;
}
sub stop_daemon {
    my$p=pid_read();
    if(alive($p)){ kill 'TERM',$p; for(1..20){last unless alive($p);select undef,undef,undef,.1} kill 'KILL',$p if alive($p); }
    unlink $PIDFILE if -f $PIDFILE;
    my%st=status_read();$st{STATE}='STOPPED';$st{PID}='';status_write(%st);
    return 0;
}
sub print_status { my%st=status_read(); print join("\n",map{"$_=".($st{$_}//'')}sort keys%st),"\n"; return (($st{STATE}//'')eq'RUNNING')?0:1; }
sub daemonize {
    chdir '/'; umask 027; setsid();
    open STDIN,'<','/dev/null'; open STDOUT,'>','/dev/null'; open STDERR,'>','/dev/null';
}
sub sender_ip { my($peer)=@_; my($port,$addr)=sockaddr_in($peer); return inet_ntoa($addr); }
sub allowed_sender {
    my($c,$ip)=@_; my$mode=lc($c->{UDP_CONTROL_SOURCE_MODE}//'miniserver');
    return 1 if $mode eq 'any'; my$allowed=$c->{UDP_CONTROL_ALLOWED_IP}//($c->{UDP_HOST}//''); return 0 unless length$allowed;
    my$packed=inet_aton($allowed); my$allowed_ip=$packed?inet_ntoa($packed):$allowed;
    return lc($ip) eq lc($allowed_ip);
}
sub nowstr { return strftime('%Y-%m-%d %H:%M:%S',localtime); }

sub run_listener_safe {
    my $ok=eval { run_listener(); 1 };
    return 0 if $ok;
    my $error=$@||'unbekannter Listener-Fehler';
    $error=~s/[\r\n]+/ /g;
    unlink $PIDFILE if -f $PIDFILE;
    status_write(STATE=>'CRASHED',PID=>'',LAST_RESULT=>'ERROR',LAST_ERROR=>$error);
    logger::error("UDP-Steuerung abgestürzt: $error");
    return 1;
}

sub run_listener {
    open my$df,'>>',$DAEMON_LOCK or die "Daemon-Lock nicht schreibbar: $!";
    die "UDP Listener läuft bereits\n" unless flock($df, LOCK_EX | LOCK_NB);
    local $SIG{TERM}=sub{unlink$PIDFILE;my%st=status_read();$st{STATE}='STOPPED';status_write(%st);exit 0};
    local $SIG{INT}=$SIG{TERM};
    open my$pf,'>',$PIDFILE or die "PID-Datei nicht schreibbar: $!";print$pf $$;close$pf;
    my$c=cfg();
    if(($c->{PLUGIN_ENABLED}//'true') ne 'true' || ($c->{UDP_CONTROL_ENABLED}//'false') ne 'true'){unlink$PIDFILE;return}
    my$port=$c->{UDP_CONTROL_PORT}//7001; die "Ungültiger UDP_CONTROL_PORT\n" unless $port=~/^\d+$/&&$port>=1&&$port<=65535;
    my$sock=IO::Socket::INET->new(LocalAddr=>'0.0.0.0',LocalPort=>$port,Proto=>'udp',ReuseAddr=>1) or die "UDP-Port $port kann nicht geöffnet werden: $!";
    status_write(STATE=>'RUNNING',PID=>$$,PORT=>$port,STARTED=>nowstr(),LAST_RESULT=>'Bereit');
    logger::info("UDP-Steuerung gestartet: Port $port");
    while(1){
        my$data=''; my$peer=recv($sock,$data,4096,0); next unless defined$peer;
        my$ip=eval{sender_ip($peer)}||'';
        $c=cfg();
        if(($c->{PLUGIN_ENABLED}//'true') ne 'true' || ($c->{UDP_CONTROL_ENABLED}//'false') ne 'true'){ logger::info('Plugin/UDP-Steuerung deaktiviert; Listener beendet'); last; }
        if(!allowed_sender($c,$ip)){
            logger::error("UDP-Steuerung verworfen: nicht erlaubter Sender $ip");
            status_write(STATE=>'RUNNING',PID=>$$,PORT=>$port,LAST_MESSAGE=>nowstr(),LAST_SOURCE=>$ip,LAST_RESULT=>'REJECTED',LAST_ERROR=>'Sender nicht erlaubt');
            next;
        }
        my($parsed,$perr)=parse_udp_message($data,$c->{UDP_PREFIX}//'Somfy');
        if($perr){ logger::error("UDP-Steuerung ungültig von $ip: $perr");status_write(STATE=>'RUNNING',PID=>$$,PORT=>$port,LAST_MESSAGE=>nowstr(),LAST_SOURCE=>$ip,LAST_RESULT=>'ERROR',LAST_ERROR=>$perr);next; }
        my($devices,$derr)=load_devices($CACHE);
        if($derr){logger::error("UDP-Steuerung: $derr");status_write(STATE=>'RUNNING',PID=>$$,PORT=>$port,LAST_MESSAGE=>nowstr(),LAST_SOURCE=>$ip,LAST_RESULT=>'ERROR',LAST_ERROR=>$derr);next;}
        logger::info("UDP empfangen: $parsed->{raw} von $ip");
        my($result,$err)=execute_cached_command(config=>$c,devices=>$devices,identifier=>$parsed->{identifier},command=>$parsed->{command},params=>$parsed->{params});
        if($err){logger::error("UDP-Steuerung fehlgeschlagen: $err");status_write(STATE=>'RUNNING',PID=>$$,PORT=>$port,LAST_MESSAGE=>nowstr(),LAST_SOURCE=>$ip,LAST_DEVICE=>$parsed->{identifier},LAST_COMMAND=>$parsed->{command},LAST_RESULT=>'ERROR',LAST_ERROR=>$err);next;}
        my$exec=ref($result->{result})eq'HASH'?($result->{result}{execId}//''):'';
        logger::info("UDP weitergeleitet: device=".($result->{device}{id}//'')." command=".($result->{command}{name}//'')." execId=$exec");
        status_write(STATE=>'RUNNING',PID=>$$,PORT=>$port,LAST_MESSAGE=>nowstr(),LAST_SOURCE=>$ip,LAST_DEVICE=>$result->{device}{label}//$parsed->{identifier},LAST_COMMAND=>$result->{command}{name}//$parsed->{command},LAST_RESULT=>'ACCEPTED',LAST_EXECID=>$exec,LAST_ERROR=>'');
    }
    close$sock;unlink$PIDFILE;my%st=status_read();$st{STATE}='STOPPED';status_write(%st);
}

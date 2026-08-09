package somfy_control;
use strict;
use warnings;
use utf8;
use JSON::PP ();
use Scalar::Util qw(looks_like_number);
use Exporter 'import';
our @EXPORT_OK = qw(safe_key load_devices safe_commands find_device find_command parse_udp_message execute_cached_command udp_command_examples);

use somfy_api;

sub safe_key {
    my ($value)=@_; $value='' unless defined $value;
    $value =~ s/ä/ae/gi; $value =~ s/ö/oe/gi; $value =~ s/ü/ue/gi; $value =~ s/ß/ss/g;
    $value =~ s/[^A-Za-z0-9_]+/_/g; $value =~ s/^_+|_+$//g; $value =~ s/_+/_/g;
    return $value;
}

sub load_devices {
    my ($file)=@_;
    return ([], 'Gerätecache fehlt. Bitte zuerst Werte lesen.') unless defined $file && -f $file;
    open my $fh,'<',$file or return ([], "Gerätecache nicht lesbar: $!");
    local $/; my $raw=<$fh>; close $fh;
    my $data; eval { $data=JSON::PP::decode_json($raw) };
    return ([], "Gerätecache ungültig: $@") if $@ || ref($data) ne 'ARRAY';
    return ($data, undef);
}

sub safe_commands {
    my ($device)=@_;
    return [] unless ref($device) eq 'HASH';
    my $c=$device->{commands};
    return $c if ref($c) eq 'ARRAY';
    return [values %$c] if ref($c) eq 'HASH';
    return [];
}

sub find_device {
    my ($devices,$identifier)=@_;
    return (undef,'Gerätekennung fehlt') unless defined $identifier && length $identifier;
    my $needle=lc safe_key($identifier);
    my @matches;
    for my $d (@{$devices||[]}) {
        next unless ref($d) eq 'HASH';
        my @aliases=($d->{key}//'', safe_key($d->{label}//''), $d->{id}//'');
        push @matches,$d if grep { lc(safe_key($_)) eq $needle || lc($_//'') eq lc($identifier) } @aliases;
    }
    return (undef,"Gerät '$identifier' nicht gefunden") unless @matches;
    return (undef,"Gerätekennung '$identifier' ist nicht eindeutig") if @matches>1;
    return ($matches[0],undef);
}

sub find_command {
    my ($device,$wanted)=@_;
    return (undef,'Befehl fehlt') unless defined $wanted && length $wanted;
    my @cmds=@{safe_commands($device)};
    my ($exact)=grep { ref($_) eq 'HASH' && ($_->{name}//'') eq $wanted } @cmds;
    return ($exact,undef) if $exact;
    my @ci=grep { ref($_) eq 'HASH' && lc($_->{name}//'') eq lc($wanted) } @cmds;
    return ($ci[0],undef) if @ci==1;
    return (undef,"Befehl '$wanted' wird von diesem Gerät nicht gemeldet");
}

sub parse_udp_message {
    my ($message,$prefix)=@_;
    $message='' unless defined $message; $prefix=safe_key($prefix||'Somfy')||'Somfy';
    $message =~ s/[\x00\r\n]+$//; $message =~ s/^\s+|\s+$//g;
    return (undef,'Leeres UDP-Telegramm') unless length $message;
    my ($left,$right)=split(/=/,$message,2);
    return (undef,'Format muss PREFIX_GERAET=BEFEHL sein') unless defined $right;
    $left =~ s/^\s+|\s+$//g; $right =~ s/^\s+|\s+$//g;
    return (undef,"Telegrammpräfix '$prefix' fehlt") unless $left =~ /^\Q$prefix\E_(.+)$/i;
    my $identifier=$1;
    my ($command,$paramstr)=split(/:/,$right,2);
    $command =~ s/^\s+|\s+$//g;
    return (undef,'Befehl fehlt') unless length $command;
    my @params;
    if (defined $paramstr && length $paramstr) {
        @params=map { my $v=$_; $v=~s/^\s+|\s+$//g; looks_like_number($v)?0+$v:$v } split(/,/,$paramstr,-1);
    }
    return ({identifier=>$identifier,command=>$command,params=>\@params,raw=>$message},undef);
}

sub execute_cached_command {
    my (%arg)=@_;
    my ($device,$derr)=find_device($arg{devices},$arg{identifier}); return (undef,$derr) if $derr;
    my ($cmd,$cerr)=find_command($device,$arg{command}); return (undef,$cerr) if $cerr;
    my $n=$cmd->{nparams}//0; $n=0 unless defined($n)&&$n=~/^\d+$/; $n=int($n);
    my @params=@{$arg{params}||[]};
    return (undef,"Befehl '$arg{command}' erwartet $n Parameter, empfangen: ".scalar(@params)) if @params != $n;
    my $cfg=$arg{config}||{};
    my ($res,$err,$detail)=somfy_api::execute_command(
        $cfg->{TAHOMA_HOST},$cfg->{TAHOMA_PORT},$cfg->{TAHOMA_TOKEN},
        (($cfg->{SSL_VERIFY}//'false') eq 'true'),$cfg->{API_TIMEOUT},
        $device->{id},$cmd->{name},\@params
    );
    return (undef,$err,{device=>$device,command=>$cmd,detail=>$detail}) if $err;
    return ({device=>$device,command=>$cmd,result=>$res,detail=>$detail},undef);
}

sub udp_command_examples {
    my ($device,$prefix)=@_; $prefix=safe_key($prefix||'Somfy')||'Somfy';
    my $key=safe_key($device->{key}//'device')||'device'; my $label=safe_key($device->{label}//'');
    my @ids=($key); push @ids,$label if $label && lc($label) ne lc($key);
    my @out;
    for my $cmd (@{safe_commands($device)}) {
        next unless ref($cmd) eq 'HASH' && length($cmd->{name}//'');
        my $n=$cmd->{nparams}//0; $n=0 unless defined($n)&&$n=~/^\d+$/; $n=int($n);
        my $suffix=$cmd->{name};
        if($n==1){ $suffix.=':50'; }
        elsif($n>1){ $suffix.=':'.join(',',(0)x$n); }
        push @out, map { {identifier=>$_,command=>$cmd->{name},telegram=>$prefix.'_'.$_.'='.$suffix,nparams=>$n} } @ids;
    }
    return \@out;
}
1;

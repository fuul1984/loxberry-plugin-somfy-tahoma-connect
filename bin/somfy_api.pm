package somfy_api;
use strict;
use warnings;
use LWP::UserAgent;
use HTTP::Request;
use IO::Socket::SSL ();
use JSON::PP qw(decode_json encode_json);
use Time::HiRes qw(sleep);
use somfy_version qw(user_agent);

sub _ua {
    my ($verify,$timeout)=@_;
    my $ssl_mode=$verify ? IO::Socket::SSL::SSL_VERIFY_PEER() : IO::Socket::SSL::SSL_VERIFY_NONE();
    my $ua=LWP::UserAgent->new(timeout=>$timeout||20);
    $ua->ssl_opts(verify_hostname=>$verify?1:0,SSL_verify_mode=>$ssl_mode);
    $ua->agent(user_agent());
    return $ua;
}
sub _base {
    my ($host,$port)=@_; $port||=8443; $host//=q{}; $host=~s{^https?://}{}; $host=~s{/$}{};
    return "https://$host:$port/enduser-mobile-web/1/enduserAPI";
}
sub _json_request {
    my ($method,$url,$token,$body,$verify,$timeout)=@_;
    my $req=HTTP::Request->new($method=>$url);
    $req->header('Authorization'=>"Bearer $token");
    $req->header('Accept'=>'application/json');
    if (defined $body) {
        $req->header('Content-Type'=>'application/json');
        $req->content(encode_json($body));
    }
    # Nur idempotente GET-Abfragen werden bei temporären Netzwerk-/Serverfehlern
    # wiederholt. POST-Steuerbefehle werden bewusst nie automatisch wiederholt,
    # damit ein Somfy-Befehl nicht doppelt ausgeführt werden kann.
    my $attempts = uc($method) eq 'GET' ? 3 : 1;
    my $res;
    for my $try (1..$attempts) {
        $res=_ua($verify,$timeout)->request($req);
        last if $res->is_success;
        my $code=$res->code||0;
        my $temporary = ($code==0 || $code==408 || $code==429 || $code==500 || $code==502 || $code==503 || $code==504 || $code>=590);
        last unless $temporary && $try < $attempts;
        sleep(0.5 * $try);
    }
    my $content=$res->decoded_content(charset=>'none');
    return (undef,'HTTP '.$res->status_line.($content ne ''?": $content":''),$res) unless $res->is_success;
    return ({},undef,$res) if !defined($content) || $content eq '';
    my $json; eval{$json=decode_json($content)};
    return (undef,"Ungültige JSON-Antwort: $@",$res) if $@;
    return ($json,undef,$res);
}
sub get_setup {
    my ($host,$port,$token,$verify,$timeout)=@_;
    return (undef,'TaHoma Host fehlt') unless defined $host&&length$host;
    return (undef,'TaHoma Token fehlt') unless defined $token&&length$token;
    my ($json,$err)=_json_request('GET',_base($host,$port).'/setup',$token,undef,$verify,$timeout);
    return ($json,$err);
}
sub get_execution {
    my ($host,$port,$token,$verify,$timeout,$exec_id)=@_;
    return (undef,'Execution-ID fehlt') unless $exec_id;
    return _json_request('GET',_base($host,$port).'/exec/current/'.$exec_id,$token,undef,$verify,$timeout);
}
sub execute_command {
    my ($host,$port,$token,$verify,$timeout,$device_url,$command,$params)=@_;
    return (undef,'TaHoma Host fehlt') unless defined $host&&length$host;
    return (undef,'TaHoma Token fehlt') unless defined $token&&length$token;
    return (undef,'Device URL fehlt') unless $device_url;
    return (undef,'Befehl fehlt') unless $command;
    $params=[] unless ref($params) eq 'ARRAY';

    # Exakt dasselbe Schema wie bei einem funktionierenden curl-Aufruf.
    my $command_data={name=>$command};
    $command_data->{parameters}=$params if @$params;
    my $body={
        label=>'Somfy TaHoma Connect',
        actions=>[{
            commands=>[$command_data],
            deviceURL=>$device_url
        }]
    };
    my ($json,$err,$res)=_json_request('POST',_base($host,$port).'/exec/apply',$token,$body,$verify,$timeout);
    my $raw=defined($res)?$res->decoded_content(charset=>'none'):'';
    return (undef,$err,{request=>$body,response=>$raw}) if $err;
    my $exec_id=ref($json) eq 'HASH' ? ($json->{execId}//$json->{id}//'') : '';
    my $result={accepted=>1,execId=>$exec_id,request=>$body,response=>$json,state=>'ACCEPTED'};

    if ($exec_id) {
        for (1..8) {
            sleep(0.25);
            my ($state_json,$state_err,$state_res)=get_execution($host,$port,$token,$verify,$timeout,$exec_id);
            if (!$state_err && ref($state_json) eq 'HASH') {
                my $state=$state_json->{state}//'';
                $result->{execution}=$state_json;
                $result->{state}=$state if $state;
                return (undef,'Ausführung fehlgeschlagen: '.($state_json->{detail}//$state_json->{failureType}//$state_json->{error}//'unbekannter Fehler'),$result)
                    if uc($state) eq 'FAILED';
                last if uc($state) eq 'COMPLETED';
            } elsif (defined($state_res) && $state_res->code != 404) {
                $result->{execution_check_error}=$state_err;
                last;
            }
        }
    }
    return ($result,undef,$result);
}
sub _command_nparams {
    my ($cmd)=@_;
    return 0 unless ref($cmd) eq 'HASH';
    return int($cmd->{nparams}) if defined($cmd->{nparams}) && $cmd->{nparams}=~/^\d+$/;
    return int($cmd->{parameters}) if defined($cmd->{parameters}) && !ref($cmd->{parameters}) && $cmd->{parameters}=~/^\d+$/;
    return scalar(@{$cmd->{parameters}}) if ref($cmd->{parameters}) eq 'ARRAY';
    return scalar(keys %{$cmd->{parameters}}) if ref($cmd->{parameters}) eq 'HASH';
    return 0;
}
sub _normalize_state_value {
    my ($value)=@_;
    return undef unless defined $value;
    # JSON-Booleans bereits beim Einlesen zu echten Loxone-Werten 0/1 normalisieren.
    return $value ? 1 : 0 if JSON::PP::is_bool($value);
    # Manche Gateways/Firmwares liefern Bool-Werte als Text. Nur true/false anfassen.
    if (!ref($value)) {
        my $text="$value";
        $text =~ s/^\s+|\s+$//g;
        return 1 if lc($text) eq 'true';
        return 0 if lc($text) eq 'false';
    }
    return $value;
}
sub normalize_devices {
    my($setup)=@_; my @devices;
    for my$d(@{$setup->{devices}||[]}){
      my%states; for my$s(@{$d->{states}||[]}){next unless defined$s->{name};$states{$s->{name}}=_normalize_state_value($s->{value});}
      my$url=$d->{deviceURL}//''; my$key=$url;$key=~s{.*/}{};$key=~s/[^A-Za-z0-9_]+/_/g;$key||='device_'.(scalar(@devices)+1);
      my @commands;
      if(ref($d->{definition})eq'HASH'){
        my $source=$d->{definition}->{commands};
        my @source_commands = ref($source) eq 'ARRAY' ? @$source : ref($source) eq 'HASH' ? values %$source : ();
        for my$c(@source_commands){
          next unless ref($c) eq 'HASH';
          my $name=$c->{commandName}//$c->{name}//'';
          next unless length $name;
          push@commands,{
              name=>$name,
              nparams=>_command_nparams($c),
              parameterSpec=>$c->{parameters},
              raw=>$c
          };
        }
      }
      push@devices,{id=>$url,key=>$key,label=>$d->{label}//$d->{name}//$url//'Somfy Gerät',widget=>$d->{widget}//'',type=>ref($d->{definition})eq'HASH'?($d->{definition}->{qualifiedName}//''):'',states=>\%states,commands=>\@commands};
    }
    return \@devices;
}
1;

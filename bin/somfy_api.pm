package somfy_api;
use strict;
use warnings;
use LWP::UserAgent;
use IO::Socket::SSL ();
use JSON::PP qw(decode_json encode_json);

sub _ua {
    my ($verify,$timeout)=@_;
    my $ssl_mode=$verify ? IO::Socket::SSL::SSL_VERIFY_PEER() : IO::Socket::SSL::SSL_VERIFY_NONE();
    local $ENV{PERL_LWP_SSL_VERIFY_HOSTNAME}=$verify?1:0;
    my $ua=LWP::UserAgent->new(timeout=>$timeout||20);
    $ua->ssl_opts(verify_hostname=>$verify?1:0,SSL_verify_mode=>$ssl_mode);
    $ua->agent('Somfy-TaHoma-Connect/0.5.2');
    return $ua;
}
sub _base {
    my ($host,$port)=@_; $port||=8443; $host//=q{}; $host=~s{^https?://}{}; $host=~s{/$}{};
    return "https://$host:$port/enduser-mobile-web/1/enduserAPI";
}
sub get_setup {
    my ($host,$port,$token,$verify,$timeout)=@_;
    return (undef,'TaHoma Host fehlt') unless defined $host&&length$host;
    return (undef,'TaHoma Token fehlt') unless defined $token&&length$token;
    my $ua=_ua($verify,$timeout); my $res=$ua->get(_base($host,$port).'/setup','Authorization'=>"Bearer $token",'Accept'=>'application/json');
    return (undef,'HTTP '.$res->status_line.': '.$res->decoded_content) unless $res->is_success;
    my $json; eval{$json=decode_json($res->decoded_content)}; return (undef,"Ungültige JSON-Antwort: $@") if $@; return($json,undef);
}
sub execute_command {
    my ($host,$port,$token,$verify,$timeout,$device_url,$command,$params)=@_;
    return (undef,'Device URL fehlt') unless $device_url;
    return (undef,'Befehl fehlt') unless $command;
    $params=[] unless ref($params) eq 'ARRAY';
    my $body={label=>'Somfy TaHoma Connect',actions=>[{deviceURL=>$device_url,commands=>[{name=>$command,parameters=>$params}]}]};
    my $ua=_ua($verify,$timeout); my $res=$ua->post(_base($host,$port).'/exec/apply','Authorization'=>"Bearer $token",'Accept'=>'application/json','Content-Type'=>'application/json',Content=>encode_json($body));
    return (undef,'HTTP '.$res->status_line.': '.$res->decoded_content) unless $res->is_success;
    my $json={}; eval{$json=decode_json($res->decoded_content)}; return($json,undef);
}
sub normalize_devices {
    my($setup)=@_; my @devices;
    for my$d(@{$setup->{devices}||[]}){
      my%states; for my$s(@{$d->{states}||[]}){next unless defined$s->{name};$states{$s->{name}}=$s->{value};}
      my$url=$d->{deviceURL}//''; my$key=$url;$key=~s{.*/}{};$key=~s/[^A-Za-z0-9_]+/_/g;$key||='device_'.(scalar(@devices)+1);
      my @commands;
      if(ref($d->{definition})eq'HASH'){
        for my$c(@{$d->{definition}->{commands}||[]}){push@commands,{name=>$c->{commandName}//$c->{name}//'',parameters=>$c->{nparams}//$c->{parameters}//0} if ($c->{commandName}//$c->{name}//'');}
      }
      push@devices,{id=>$url,key=>$key,label=>$d->{label}//$d->{name}//$url//'Somfy Gerät',widget=>$d->{widget}//'',type=>ref($d->{definition})eq'HASH'?($d->{definition}->{qualifiedName}//''):'',states=>\%states,commands=>\@commands};
    }
    return \@devices;
}
1;

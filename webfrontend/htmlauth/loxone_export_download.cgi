#!/usr/bin/perl
use strict;
use warnings;
use utf8;
use JSON::PP qw(decode_json);
use Encode qw(encode_utf8);
use lib '/opt/loxberry/bin/plugins/somfy_tahoma_connect';
use config;

my $DATA = '/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $devices = [];
my $selection = {};
if (open my $fh, '<', "$DATA/devices_cache.json") {
    local $/;
    eval { $devices = decode_json(<$fh>) };
    close $fh;
}
if (open my $fh, '<', "$DATA/udp_selection.json") {
    local $/;
    eval { $selection = decode_json(<$fh>) };
    close $fh;
}
my $cfg = config::read_config() || {};
my $command_protocol = lc($cfg->{LOXONE_COMMAND_PROTOCOL} // 'https');
$command_protocol = 'https' unless $command_protocol =~ /^(?:http|https)$/;
my $command_host = $cfg->{LOXONE_COMMAND_HOST} // 'loxberry.local';
$command_host =~ s{^https?://}{}i; $command_host =~ s{/.*$}{};
$command_host = 'loxberry.local' unless length $command_host;

sub ascii_text {
    my ($value) = @_;
    $value = '' unless defined $value;
    $value =~ s/ä/ae/g; $value =~ s/Ä/Ae/g;
    $value =~ s/ö/oe/g; $value =~ s/Ö/Oe/g;
    $value =~ s/ü/ue/g; $value =~ s/Ü/Ue/g;
    $value =~ s/ß/ss/g;
    $value =~ s/[\x{2013}\x{2014}]/-/g;
    $value =~ s/[\x{2018}\x{2019}]/'/g;
    $value =~ s/[\x{201C}\x{201D}\x{201E}]/"/g;
    $value =~ s/[^\x20-\x7E]/_/g;
    return $value;
}
sub safe_key {
    my ($value) = @_;
    $value = ascii_text($value);
    $value =~ s/[^A-Za-z0-9_]+/_/g;
    $value =~ s/^_+|_+$//g;
    $value =~ s/_+/_/g;
    return $value;
}
sub csv_field {
    my ($value) = @_;
    $value = ascii_text($value);
    $value =~ s/"/""/g;
    return '"' . $value . '"';
}
sub url_encode {
    my ($value) = @_;
    $value = '' unless defined $value;
    my $bytes = encode_utf8($value);
    $bytes =~ s/([^A-Za-z0-9\-._~])/sprintf('%%%02X', ord($1))/eg;
    return $bytes;
}
sub command_url {
    my ($device, $command, $position) = @_;
    my $url = $command_protocol . '://BENUTZER:PASSWORT@' . $command_host
            . '/admin/plugins/somfy_tahoma_connect/control_exec.cgi'
            . '?device=' . url_encode($device)
            . '&command=' . url_encode($command);
    $url .= '&position=' . int($position) if defined $position;
    return $url;
}
sub row {
    return join(';', map { csv_field($_) } @_ ) . "\r\n";
}

binmode STDOUT, ':raw';
print "Content-Type: text/csv; charset=US-ASCII\r\n";
print "Content-Disposition: attachment; filename=Somfy_Loxone_Export.csv\r\n\r\n";
print row('Typ','Name','Geraet','State_oder_Befehl','Adresse_oder_URL','Loxone_Vorlage');

my $prefix = safe_key($cfg->{UDP_PREFIX} // 'Somfy') || 'Somfy';

# Heartbeat is always available and is not part of the selectable device states.
print row('UDP','Heartbeat','System','Heartbeat','Somfy.Heartbeat','Somfy.Heartbeat=\\v');

# Selected UDP states. Export both technical and readable names because the plugin sends both.
for my $device (@$devices) {
    my $id = $device->{id} // '';
    my $technical = safe_key($device->{key} // 'device');
    my $readable = safe_key($device->{label} // 'device');
    my @keys = ($technical);
    push @keys, $readable if $readable && $readable ne $technical;
    for my $state (sort keys %{$device->{states} || {}}) {
        next unless ref($selection) eq 'HASH' && $selection->{$id . '|' . $state};
        my $state_key = safe_key($state);
        for my $device_key (@keys) {
            my $address = join('_', $prefix, $device_key, $state_key);
            print row('UDP','Statuswert',$device->{label},$state,$address,$address . '=\\v');
        }
    }
}

# HTTP command examples for every command actually reported by the TaHoma setup.
for my $device (@$devices) {
    my %commands = map { (($_->{name} // '') => 1) } @{$device->{commands} || []};
    my $device_id = $device->{id} // '';
    next unless $device_id && %commands;
    print row('HTTP','Oeffnen',$device->{label},'open',command_url($device_id,'open'),'Virtueller HTTP-Ausgang') if $commands{open};
    print row('HTTP','Schliessen',$device->{label},'close',command_url($device_id,'close'),'Virtueller HTTP-Ausgang') if $commands{close};
    print row('HTTP','Stop',$device->{label},'stop',command_url($device_id,'stop'),'Virtueller HTTP-Ausgang') if $commands{stop};
    print row('HTTP','my-Position',$device->{label},'my',command_url($device_id,'my'),'Virtueller HTTP-Ausgang') if $commands{my};
    if ($commands{setClosure}) {
        for my $position (0, 50, 100) {
            print row('HTTP','Position_' . $position,$device->{label},'setClosure',command_url($device_id,'setClosure',$position),'Virtueller HTTP-Ausgang');
        }
    }
}

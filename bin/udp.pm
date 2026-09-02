package udp;

use strict;
use warnings;

use IO::Socket::INET;

sub send_udp
{
    my ($host, $port, $message) = @_;

    return 'ERROR: Host fehlt' unless defined $host && length $host;
    return 'ERROR: Port fehlt' unless defined $port && $port =~ /^\d+$/;
    return 'ERROR: Ungültiger Port' if $port < 1 || $port > 65535;
    return 'ERROR: Nachricht fehlt' unless defined $message && length $message;

    my $last_error = '';
    for my $attempt (1..3) {
        my $socket = IO::Socket::INET->new(
            PeerAddr => $host,
            PeerPort => $port,
            Proto    => 'udp'
        );

        if ($socket) {
            my $bytes_sent = $socket->send($message);
            my $send_error = $!;
            $socket->close();
            return "OK: $bytes_sent Bytes gesendet" if defined $bytes_sent;
            $last_error = "UDP Versand fehlgeschlagen: $send_error";
        } else {
            $last_error = "UDP Socket konnte nicht erstellt werden: $!";
        }

        select undef, undef, undef, 0.20 * $attempt if $attempt < 3;
    }

    return "ERROR: $last_error";
}

1;
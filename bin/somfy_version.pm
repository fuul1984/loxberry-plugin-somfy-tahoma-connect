package somfy_version;
use strict;
use warnings;
use Exporter 'import';
our @EXPORT_OK = qw(plugin_version user_agent);

sub plugin_version {
    my @candidates = (
        '/opt/loxberry/bin/plugins/somfy_tahoma_connect/plugin.cfg',
        'plugin.cfg',
    );
    for my $file (@candidates) {
        next unless -f $file;
        if (open my $fh, '<', $file) {
            while (my $line = <$fh>) {
                if ($line =~ /^VERSION\s*=\s*([^\s\r\n]+)/) {
                    my $version = $1;
                    close $fh;
                    return $version;
                }
            }
            close $fh;
        }
    }
    return 'unbekannt';
}

sub user_agent {
    return 'Somfy-TaHoma-Connect/' . plugin_version();
}

1;

package config;
use strict;
use warnings;
use File::Spec;
use File::Path qw(make_path);
use File::Basename qw(dirname);

sub _canonical_file {
    if (defined $ENV{LBPCONFIG} && length $ENV{LBPCONFIG}) {
        return $ENV{LBPCONFIG} if $ENV{LBPCONFIG} =~ /\.cfg$/i;
        return File::Spec->catfile($ENV{LBPCONFIG}, 'somfy.cfg');
    }
    return '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg';
}

sub _candidates {
    my @files = (
        _canonical_file(),
        '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg',
        '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy_tahoma.cfg',
        '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy_tahoma_connect.cfg',
    );
    my %seen;
    return grep { defined($_) && length($_) && !$seen{$_}++ } @files;
}

sub config_file {
    for my $file (_candidates()) {
        return $file if -f $file;
    }
    return _canonical_file();
}

sub read_config {
    my %cfg;
    my $file = config_file();
    # Eine fehlende Konfiguration darf keine CGI-Seite mit HTTP 500 abbrechen.
    # Die Oberfläche zeigt dann Defaults; gespeichert wird erst nach Benutzereingabe.
    return \%cfg unless defined($file) && -f $file;
    open(my $fh, '<', $file) or return \%cfg;
    while (my $line = <$fh>) {
        chomp $line; $line =~ s/\r//g;
        next if $line =~ /^\s*$/ || $line =~ /^\s*[#;]/;
        if ($line =~ /^\s*([^=]+?)\s*=\s*(.*?)\s*$/) { $cfg{$1} = $2; }
    }
    close $fh;
    return \%cfg;
}

sub write_config {
    my ($cfg) = @_;
    die "Ungültige Konfiguration\n" unless ref($cfg) eq 'HASH';
    my $file = config_file();
    my $dir = dirname($file);
    make_path($dir) unless -d $dir;
    my $tmp = "$file.tmp.$$";
    open(my $fh, '>', $tmp) or die "Kann Konfigurationsdatei nicht schreiben: $tmp ($!)\n";
    for my $key (sort keys %{$cfg}) {
        my $value = defined $cfg->{$key} ? $cfg->{$key} : '';
        $value =~ s/[\r\n]+/ /g;
        print {$fh} "$key=$value\n";
    }
    close($fh) or die "Kann Konfigurationsdatei nicht schließen: $tmp ($!)\n";
    chmod 0600, $tmp;
    rename($tmp, $file) or do { unlink $tmp; die "Kann Konfigurationsdatei nicht ersetzen: $file ($!)\n"; };
    return 1;
}
1;

package config;
use strict;
use warnings;
use File::Spec;

sub _candidates {
    my @files;
    push @files, File::Spec->catfile($ENV{LBPCONFIG}, 'somfy.cfg') if $ENV{LBPCONFIG};
    push @files,
        '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg',
        '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy_tahoma.cfg',
        '/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy_tahoma_connect.cfg';
    my %seen;
    return grep { !$seen{$_}++ } @files;
}

sub config_file {
    for my $file (_candidates()) {
        return $file if -f $file;
    }
    return (_candidates())[0];
}

sub read_config {
    my %cfg;
    my $file = config_file();
    open(my $fh, '<', $file) or die "Kann Konfigurationsdatei nicht öffnen: $file ($!)\n";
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
    my $file = config_file();
    open(my $fh, '>', $file) or die "Kann Konfigurationsdatei nicht schreiben: $file ($!)\n";
    for my $key (sort keys %{$cfg}) {
        my $value = defined $cfg->{$key} ? $cfg->{$key} : '';
        print {$fh} "$key=$value\n";
    }
    close $fh;
    return 1;
}
1;

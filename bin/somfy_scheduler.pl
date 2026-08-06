#!/usr/bin/perl

use strict;
use warnings;

use Fcntl qw(:flock);
use File::Path qw(make_path);

use lib "/opt/loxberry/bin/plugins/somfy_tahoma_connect";

use config;
use logger;

my $plugin_dir = "/opt/loxberry/bin/plugins/somfy_tahoma_connect";
my $data_dir   = "/opt/loxberry/data/plugins/somfy_tahoma_connect";

my $main_script = "$plugin_dir/somfy_connect.pl";
my $state_file  = "$data_dir/last_run.timestamp";
my $lock_file   = "$data_dir/scheduler.lock";

make_path($data_dir, { mode => 0750 }) unless -d $data_dir;

open(my $lock_fh, ">>", $lock_file)
    or die "Kann Sperrdatei nicht öffnen: $!\n";

exit 0 unless flock($lock_fh, LOCK_EX | LOCK_NB);

my $cfg = config::read_config();

die "Konfiguration konnte nicht gelesen werden\n"
    unless $cfg && ref($cfg) eq "HASH";

my $plugin_enabled = ($cfg->{PLUGIN_ENABLED} // "true") eq "true";

# Deaktiviertes Plugin: keine API-Abfrage und kein UDP-Versand.
exit 0 unless $plugin_enabled;

my $interval = $cfg->{INTERVAL};
$interval = 15 unless defined $interval && $interval =~ /^\d+$/;

die "INTERVAL muss zwischen 1 und 1440 Minuten liegen\n"
    if $interval < 1 || $interval > 1440;

die "Hauptprogramm nicht gefunden: $main_script\n"
    unless -f $main_script;

my $last_run = 0;

if (-f $state_file && open(my $state_fh, "<", $state_file)) {
    my $value = <$state_fh>;
    close $state_fh;
    chomp $value if defined $value;
    $last_run = $value if defined $value && $value =~ /^\d+$/;
}

my $now = time();
my $interval_seconds = $interval * 60;

exit 0 if $last_run > 0 && ($now - $last_run) < $interval_seconds;

my $result = system("/usr/bin/perl", $main_script);

if ($result == -1) {
    logger::error("Scheduler: somfy_connect.pl konnte nicht gestartet werden: $!");
    exit 1;
}

my $exit_code = $result >> 8;
if ($exit_code != 0) {
    # Kein Zeitstempel bei Fehler: Der Cron versucht beim nächsten Minutenlauf erneut.
    logger::error("Scheduler: somfy_connect.pl endete mit Fehlercode $exit_code; erneuter Versuch beim nächsten Minutenlauf");
    exit $exit_code;
}

# Erst einen erfolgreichen Lauf als erledigt markieren.
my $tmp_state = "$state_file.tmp.$$";
open(my $state_fh, ">", $tmp_state)
    or die "Kann temporären Zeitstempel nicht speichern: $!\n";
print $state_fh time();
close $state_fh
    or die "Kann temporären Zeitstempel nicht schliessen: $!\n";
rename($tmp_state, $state_file)
    or die "Kann Zeitstempel nicht übernehmen: $!\n";

exit 0;

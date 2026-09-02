#!/usr/bin/perl
use strict; use warnings; use utf8;
use POSIX qw(strftime); use File::Path qw(make_path); use JSON::PP qw(encode_json decode_json); use Fcntl qw(:flock);
use lib "/opt/loxberry/bin/plugins/somfy_tahoma_connect";
use config; use somfy_api; use logger; use udp; use somfy_version qw(plugin_version);
my $DATA_DIR='/opt/loxberry/data/plugins/somfy_tahoma_connect';
my $STATUS_FILE="$DATA_DIR/status.cfg"; my $CACHE_FILE="$DATA_DIR/devices_cache.json"; my $UDP_SELECTION_FILE="$DATA_DIR/udp_selection.json";
make_path($DATA_DIR) unless -d $DATA_DIR;
# Globaler Worker-Lock: schützt auch manuelle Abrufe (sync.cgi) gegen parallele
# Scheduler-/Worker-Läufe. Ein gesperrter Lauf gilt nicht als erfolgreich.
my $WORKER_LOCK="$DATA_DIR/worker.lock";
open(my $worker_lock_fh,'>>',$WORKER_LOCK) or die "Worker-Lock nicht schreibbar: $!\n";
unless (flock($worker_lock_fh, LOCK_EX | LOCK_NB)) {
  logger::warning('Somfy Worker läuft bereits; paralleler Start verworfen');
  exit 75;
}
my $cfg=config::read_config(); die "Konfiguration nicht lesbar\n" unless $cfg;
exit 0 unless (($cfg->{PLUGIN_ENABLED}//'true') eq 'true');
my $start=time; my $sent=0; my $errors=0; my $changed=0;
write_running_status($start);
logger::info('Somfy TaHoma Connect '.plugin_version().' gestartet');
my ($setup,$api_error)=somfy_api::get_setup($cfg->{TAHOMA_HOST},$cfg->{TAHOMA_PORT},$cfg->{TAHOMA_TOKEN},(($cfg->{SSL_VERIFY}//'false') eq 'true'),$cfg->{API_TIMEOUT});
if (!$setup) {
  logger::error($api_error);
  send_heartbeat($cfg,0);
  write_status('ERROR',0,0,time-$start,$api_error);
  exit 1;
}
my $devices=somfy_api::normalize_devices($setup);
my $old=[]; if (-f $CACHE_FILE && open my $fh,'<',$CACHE_FILE) { local $/; eval{$old=decode_json(<$fh>)}; close $fh; }
my %oldstate; for my $d (@$old) { $oldstate{$d->{id}}=$d->{states}||{}; }
my $udp_selection;
if (-f $UDP_SELECTION_FILE && open my $sf,'<',$UDP_SELECTION_FILE) { local $/; eval { $udp_selection=decode_json(<$sf>) }; close $sf; }
my %udp_selected = ref($udp_selection) eq 'HASH' ? %$udp_selection : ();
my $selection_active = ref($udp_selection) eq 'HASH' ? 1 : 0;
if (($cfg->{UDP_ENABLED}//'false') eq 'true') {
  my $host=$cfg->{UDP_HOST}//''; my $port=$cfg->{UDP_PORT}//'';
  if (!$host || $port!~/^\d+$/ || $port < 1 || $port > 65535) {
    $errors++;
    logger::error('UDP aktiviert, aber Ziel oder Port ungültig');
  }
  else {
    for my $d (@$devices) {
      # Mit gespeicherter UDP-Auswahl dürfen auch RTS-, Gateway- und interne
      # Gerätewerte gesendet werden. Ohne Auswahl bleibt das sichere historische
      # Standardverhalten auf io-Geräte beschränkt.
      next if !$selection_active && (($d->{id}//'') !~ m{^io://}i);

      my $readable_key=safe_udp_key($d->{label}//'');
      my @device_keys=($d->{key});
      push @device_keys,$readable_key if $readable_key && $readable_key ne $d->{key};

      for my $state (sort keys %{$d->{states}||{}}) {
        my $selection_key=($d->{id}//'').'|'.$state;
        my $raw=$d->{states}{$state};

        # Mit gespeicherter Auswahl wird exakt diese verwendet. Ohne Auswahl bleibt
        # das bisherige sichere Standardverhalten erhalten.
        if ($selection_active) {
          next unless $udp_selected{$selection_key};
        } else {
          next if lc($state) eq 'core:namestate';
          next if ref $raw;
          next unless defined $raw && "$raw" ne '';
        }

        my $v=udp_value($raw);
        my $before=exists($oldstate{$d->{id}}{$state}) ? $oldstate{$d->{id}}{$state} : undef;
        my $before_norm=udp_value($before);

        # UDP_SEND_MODE=all: Alle ausgewählten Werte bei jedem fälligen Lauf senden.
        # UDP_SEND_MODE=changes: Nur senden, wenn sich der normalisierte Wert geändert hat.
        # SEND_ONLY_CHANGES bleibt für ältere Konfigurationen als Fallback erhalten.
        my $send_mode=$cfg->{UDP_SEND_MODE};
        if (!defined($send_mode) || $send_mode !~ /^(?:all|changes)$/) {
          $send_mode=(($cfg->{SEND_ONLY_CHANGES}//'false') eq 'true') ? 'changes' : 'all';
        }
        next if $send_mode eq 'changes' && defined($before) && "$before_norm" eq "$v";

        my $s=safe_udp_key($state); my $prefix=safe_udp_key($cfg->{UDP_PREFIX}//'Somfy') || 'Somfy';
        for my $device_key (@device_keys) {
          my $telegram="${prefix}_${device_key}_${s}=$v";
          my $r=udp::send_udp($host,$port,$telegram);
          if (defined $r && $r=~/^OK/i) { $sent++; $changed++; logger::info("UDP gesendet: $telegram"); }
          else { $errors++; logger::error("UDP-Fehler: $telegram"); }
        }
      }
    }
  }
}

sub safe_udp_key {
  my ($value)=@_; $value='' unless defined $value;
  # Umlaute lesbar transliterieren, danach nur Loxone-taugliche Zeichen behalten.
  $value =~ s/ä/ae/gi; $value =~ s/ö/oe/gi; $value =~ s/ü/ue/gi; $value =~ s/ß/ss/g;
  $value =~ s/[^A-Za-z0-9_]+/_/g; $value =~ s/^_+|_+$//g; $value =~ s/_+/_/g;
  return $value;
}

sub udp_value {
  my ($value)=@_;
  return '' unless defined $value;
  # Ausgewählte Arrays/Objekte werden kompakt als JSON übertragen.
  return encode_json($value) if ref($value) && !JSON::PP::is_bool($value);
  return normalize_udp_value($value);
}

sub normalize_udp_value {
  my ($value)=@_; return '' unless defined $value;
  # JSON::PP-Bools und textuelle Bool-Werte werden zu 0/1.
  if (JSON::PP::is_bool($value)) { return $value ? 1 : 0; }
  my $text="$value"; $text =~ s/^\s+|\s+$//g; my $lc=lc($text);
  my %map=(
    'true'=>1, 'false'=>0,
    'available'=>1, 'unavailable'=>0,
    'online'=>1, 'offline'=>0,
    'open'=>1, 'closed'=>0,
  );
  return $map{$lc} if exists $map{$lc};
  return $text;
}
open my $cf,'>',$CACHE_FILE or do {
  my $error="Cache nicht schreibbar: $!";
  logger::error($error);
  send_heartbeat($cfg,0);
  write_status('ERROR',scalar(@$devices),$sent,time-$start,$error);
  exit 1;
};
print $cf encode_json($devices);
close $cf or do {
  my $error="Cache konnte nicht geschlossen werden: $!";
  logger::error($error);
  send_heartbeat($cfg,0);
  write_status('ERROR',scalar(@$devices),$sent,time-$start,$error);
  exit 1;
};

# Der Heartbeat ist immer das letzte Telegramm eines Durchlaufs.
# 1 = API, Verarbeitung und alle ausgewählten UDP-Telegramme erfolgreich.
# 0 = mindestens ein Fehler im Durchlauf.
my $heartbeat_ok = $errors ? 0 : 1;
my $heartbeat_sent = send_heartbeat($cfg,$heartbeat_ok);
$errors++ if (($cfg->{UDP_ENABLED}//'false') eq 'true') && !$heartbeat_sent;

my $status=$errors?'WARNING':'OK';
my $msg=scalar(@$devices)." Geräte gelesen, $sent UDP-Telegramme gesendet, Heartbeat=".($heartbeat_ok?1:0);
write_status($status,scalar(@$devices),$sent,time-$start,$msg);
logger::info($msg);
exit($errors?1:0);

sub send_heartbeat {
  my ($config,$value)=@_;
  return 1 unless (($config->{UDP_ENABLED}//'false') eq 'true');

  my $host=$config->{UDP_HOST}//'';
  my $port=$config->{UDP_PORT}//'';
  unless ($host && $port=~/^\d+$/ && $port >= 1 && $port <= 65535) {
    logger::error("Heartbeat=$value konnte nicht gesendet werden: UDP-Ziel oder Port ungültig");
    return 0;
  }

  my $telegram="Somfy.Heartbeat=$value";
  my $result=udp::send_udp($host,$port,$telegram);
  if (defined $result && $result=~/^OK/i) {
    logger::info("UDP gesendet: $telegram");
    return 1;
  }

  logger::error("UDP-Fehler: $telegram");
  return 0;
}

sub write_running_status {
  my ($epoch)=@_;
  my %previous=read_status_file();
  open my $fh,'>',$STATUS_FILE or return;
  print $fh "RUN_STATUS=RUNNING\n";
  print $fh "CURRENT_RUN_START_EPOCH=$epoch\n";
  print $fh "CURRENT_RUN_START=".strftime('%Y-%m-%d %H:%M:%S',localtime($epoch))."\n";
  for my $key (qw(LAST_RUN_EPOCH LAST_RUN LAST_SUCCESS_EPOCH LAST_SUCCESS DEVICE_COUNT TELEGRAM_COUNT DURATION MESSAGE)) {
    print $fh "$key=$previous{$key}\n" if defined $previous{$key};
  }
  close $fh;
}

sub read_status_file {
  my %status;
  if (open my $fh,'<',$STATUS_FILE) {
    while (<$fh>) { chomp; my ($k,$v)=split(/=/,$_,2); $status{$k}=$v if defined $k; }
    close $fh;
  }
  return %status;
}

sub write_status {
  my($status,$devices,$telegrams,$duration,$message)=@_;
  my $finished=time;
  my %previous=read_status_file();
  open my $fh,'>',$STATUS_FILE or return;
  print $fh "RUN_STATUS=$status\n";
  print $fh "CURRENT_RUN_START_EPOCH=".($previous{CURRENT_RUN_START_EPOCH}//$finished)."\n";
  print $fh "CURRENT_RUN_START=".($previous{CURRENT_RUN_START}//strftime('%Y-%m-%d %H:%M:%S',localtime($finished)))."\n";
  print $fh "LAST_RUN_EPOCH=$finished\n";
  print $fh "LAST_RUN=".strftime('%Y-%m-%d %H:%M:%S',localtime($finished))."\n";
  if ($status eq 'OK') {
    print $fh "LAST_SUCCESS_EPOCH=$finished\n";
    print $fh "LAST_SUCCESS=".strftime('%Y-%m-%d %H:%M:%S',localtime($finished))."\n";
  } else {
    print $fh "LAST_SUCCESS_EPOCH=$previous{LAST_SUCCESS_EPOCH}\n" if defined $previous{LAST_SUCCESS_EPOCH};
    print $fh "LAST_SUCCESS=$previous{LAST_SUCCESS}\n" if defined $previous{LAST_SUCCESS};
  }
  print $fh "DEVICE_COUNT=$devices\nTELEGRAM_COUNT=$telegrams\nDURATION=$duration\nMESSAGE=$message\n";
  close $fh;
}

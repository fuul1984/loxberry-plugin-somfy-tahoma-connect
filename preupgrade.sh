#!/bin/bash
# Update-sichere Sicherung: Konfiguration (inkl. Token/UDP-Steuerung) und UDP-Auswahl erhalten.
set -u
/usr/bin/perl /opt/loxberry/bin/plugins/somfy_tahoma_connect/somfy_udp_listener.pl --stop >/dev/null 2>&1 || true

BACKUP_DIR="/tmp/somfy_tahoma_connect_upgrade"
rm -rf "$BACKUP_DIR"
mkdir -p "$BACKUP_DIR"

for CONFIG_FILE in \
  /opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg \
  /opt/loxberry/config/plugins/somfy_tahoma_connect/somfy_tahoma.cfg \
  /opt/loxberry/config/plugins/somfy_tahoma_connect/somfy_tahoma_connect.cfg; do
  if [ -f "$CONFIG_FILE" ]; then
    cp -p "$CONFIG_FILE" "$BACKUP_DIR/somfy.cfg"
    printf '%s\n' "$CONFIG_FILE" > "$BACKUP_DIR/config_source.txt"
    break
  fi
done

UDP_SELECTION_FILE="/opt/loxberry/data/plugins/somfy_tahoma_connect/udp_selection.json"
[ -f "$UDP_SELECTION_FILE" ] && cp -p "$UDP_SELECTION_FILE" "$BACKUP_DIR/udp_selection.json"
exit 0

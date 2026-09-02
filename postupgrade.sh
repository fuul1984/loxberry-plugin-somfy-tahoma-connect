#!/bin/bash
# Wiederherstellung auf den kanonischen Config-Pfad; alte Dateinamen werden damit migriert.
set -u
BACKUP_DIR="/tmp/somfy_tahoma_connect_upgrade"
CONFIG_FILE="/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg"
UDP_SELECTION_FILE="/opt/loxberry/data/plugins/somfy_tahoma_connect/udp_selection.json"

if [ -f "$BACKUP_DIR/somfy.cfg" ]; then
    mkdir -p "$(dirname "$CONFIG_FILE")"
    cp -p "$BACKUP_DIR/somfy.cfg" "$CONFIG_FILE"
    chown loxberry:loxberry "$CONFIG_FILE" 2>/dev/null || true
    chmod 600 "$CONFIG_FILE" 2>/dev/null || true
fi

if [ -f "$BACKUP_DIR/udp_selection.json" ]; then
    mkdir -p "$(dirname "$UDP_SELECTION_FILE")"
    cp -p "$BACKUP_DIR/udp_selection.json" "$UDP_SELECTION_FILE"
    chown loxberry:loxberry "$UDP_SELECTION_FILE" 2>/dev/null || true
    chmod 600 "$UDP_SELECTION_FILE" 2>/dev/null || true
fi
rm -rf "$BACKUP_DIR"

mkdir -p /opt/loxberry/data/plugins/somfy_tahoma_connect
chown -R loxberry:loxberry /opt/loxberry/data/plugins/somfy_tahoma_connect 2>/dev/null || true
chmod 750 /opt/loxberry/data/plugins/somfy_tahoma_connect 2>/dev/null || true

if command -v runuser >/dev/null 2>&1; then
    runuser -u loxberry -- /usr/bin/perl /opt/loxberry/bin/plugins/somfy_tahoma_connect/somfy_udp_listener.pl --ensure >/dev/null 2>&1 || true
else
    su -s /bin/sh loxberry -c "/usr/bin/perl /opt/loxberry/bin/plugins/somfy_tahoma_connect/somfy_udp_listener.pl --ensure" >/dev/null 2>&1 || true
fi
exit 0

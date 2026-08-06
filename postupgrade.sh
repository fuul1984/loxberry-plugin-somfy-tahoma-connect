#!/bin/bash
# Benutzereinstellungen und UDP-State-Auswahl nach dem Plugin-Update wiederherstellen.
set -u
CONFIG_FILE="/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg"
CONFIG_BACKUP="/tmp/somfy_tahoma_connect_somfy.cfg.upgrade"
UDP_SELECTION_FILE="/opt/loxberry/data/plugins/somfy_tahoma_connect/udp_selection.json"
UDP_SELECTION_BACKUP="/tmp/somfy_tahoma_connect_udp_selection.json.upgrade"

if [ -f "$CONFIG_BACKUP" ]; then
    mkdir -p "$(dirname "$CONFIG_FILE")"
    cp -p "$CONFIG_BACKUP" "$CONFIG_FILE"
    chown loxberry:loxberry "$CONFIG_FILE" 2>/dev/null || true
    chmod 660 "$CONFIG_FILE" 2>/dev/null || true
    rm -f "$CONFIG_BACKUP"
fi

if [ -f "$UDP_SELECTION_BACKUP" ]; then
    mkdir -p "$(dirname "$UDP_SELECTION_FILE")"
    cp -p "$UDP_SELECTION_BACKUP" "$UDP_SELECTION_FILE"
    chown loxberry:loxberry "$UDP_SELECTION_FILE" 2>/dev/null || true
    chmod 660 "$UDP_SELECTION_FILE" 2>/dev/null || true
    rm -f "$UDP_SELECTION_BACKUP"
fi

exit 0

#!/bin/bash
# Vorhandene Benutzereinstellungen und UDP-State-Auswahl vor dem Update sichern.
set -u
/usr/bin/perl /opt/loxberry/bin/plugins/somfy_tahoma_connect/somfy_udp_listener.pl --stop >/dev/null 2>&1 || true
CONFIG_FILE="/opt/loxberry/config/plugins/somfy_tahoma_connect/somfy.cfg"
CONFIG_BACKUP="/tmp/somfy_tahoma_connect_somfy.cfg.upgrade"
UDP_SELECTION_FILE="/opt/loxberry/data/plugins/somfy_tahoma_connect/udp_selection.json"
UDP_SELECTION_BACKUP="/tmp/somfy_tahoma_connect_udp_selection.json.upgrade"

if [ -f "$CONFIG_FILE" ]; then
    cp -p "$CONFIG_FILE" "$CONFIG_BACKUP"
fi

if [ -f "$UDP_SELECTION_FILE" ]; then
    cp -p "$UDP_SELECTION_FILE" "$UDP_SELECTION_BACKUP"
fi

exit 0

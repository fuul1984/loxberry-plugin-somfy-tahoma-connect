#!/bin/bash

PLUGIN="somfy_tahoma_connect"

/usr/bin/perl /opt/loxberry/bin/plugins/${PLUGIN}/somfy_udp_listener.pl --stop >/dev/null 2>&1 || true

rm -rf "/opt/loxberry/config/plugins/${PLUGIN}"
rm -rf "/opt/loxberry/data/plugins/${PLUGIN}"
rm -rf "/opt/loxberry/log/plugins/${PLUGIN}"

exit 0
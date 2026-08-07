# Changelog

## 0.5.11 - 2026-08-06

- Nach einem Befehl automatische Rückkehr zur Gerätesteuerung.
- Zuletzt verwendeter Befehl wird hervorgehoben und in den sichtbaren Bereich gescrollt.
- Erfolg, Execution-ID oder Fehler erscheinen direkt beim ausgelösten Befehl.
- Direkte Loxone-Aufrufe behalten weiterhin die eigenständige Ergebnis-Seite.

## 0.5.10 - 2026-08-06

- HTTP-500 nach ausgeführtem Steuerbefehl behoben.
- Logger schreibt im CGI-Betrieb nicht mehr auf STDOUT.
- CGI-Logmeldungen werden nach STDERR beziehungsweise ins Plugin-Log geschrieben.

## 0.5.10 - CGI- und Konfigurationsfix

- JSON-Funktionskonflikt mit LoxBerry::Web behoben.
- Alle CGI-Dateien verwenden JSON::PP-Funktionen mit vollständigem Paketnamen.
- Konfigurationspfad wird über LBPCONFIG und kompatible Fallbacks ermittelt.
- Fehlermeldungen enthalten nun auch den tatsächlichen Betriebssystemfehler.


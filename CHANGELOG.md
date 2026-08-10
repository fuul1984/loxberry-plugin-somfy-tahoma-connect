## 0.6.1


## 0.6.2

- Dashboard-Version vollständig auf 0.6.2 vereinheitlicht und Footer verwendet nun die Version aus `plugin.cfg`.
- JSON-Boolean-Werte werden bereits beim TaHoma-Readback als `1`/`0` normalisiert.
- Textuelle `True`/`False`-Werte werden unabhängig von Groß-/Kleinschreibung und umgebenden Leerzeichen als `1`/`0` behandelt.
- Gerätecache, UDP-Konfiguration und UDP-Ausgabe verwenden dadurch konsistente Boolean-Werte.

- "Erlaubter Sender" der UDP-Steuerung zeigt alle Miniserver aus der LoxBerry-Grundkonfiguration mit Name und IP.
- Senderfreigabe ist unabhängig vom Miniserver für UDP-Rückmeldungen.
- Erlaubte Sender-IP wird separat als `UDP_CONTROL_ALLOWED_IP` gespeichert.

# Changelog

## 0.6.1

- Bidirektionale Loxone-Integration: UDP-Steuerbefehle werden auf einem konfigurierbaren Port empfangen und über die lokale TaHoma API ausgeführt.
- Standard-Empfangsport 7001, optional nur vom ausgewählten Loxone Miniserver.
- Dynamische Prüfung gegen die vom Gerät gemeldeten TaHoma-Befehle.
- Unterstützt Befehle ohne Parameter sowie Parameterformate wie `setClosure:50`.
- Steuerungsseite zeigt direkt kopierbare UDP-Beispiele; HTTP/HTTPS bleibt als Alternative erhalten.
- UDP-Steuerungslistener wird vom Cron überwacht und bei Update/Deinstallation sauber verwaltet.
- Dashboard zeigt Status und Port des UDP-Steuerungslisteners.
- Loxone CSV-Export enthält jetzt auch UDP-Steuerbefehle.
- Wiki und GitHub-Dokumentation für 0.6.1 aktualisiert.

## 0.6.1 - 2026-08-06

- Nach einem Befehl automatische Rückkehr zur Gerätesteuerung.
- Zuletzt verwendeter Befehl wird hervorgehoben und in den sichtbaren Bereich gescrollt.
- Erfolg, Execution-ID oder Fehler erscheinen direkt beim ausgelösten Befehl.
- Direkte Loxone-Aufrufe behalten weiterhin die eigenständige Ergebnis-Seite.

## 0.6.1 - 2026-08-06

- HTTP-500 nach ausgeführtem Steuerbefehl behoben.
- Logger schreibt im CGI-Betrieb nicht mehr auf STDOUT.
- CGI-Logmeldungen werden nach STDERR beziehungsweise ins Plugin-Log geschrieben.

## 0.6.1 - CGI- und Konfigurationsfix

- JSON-Funktionskonflikt mit LoxBerry::Web behoben.
- Alle CGI-Dateien verwenden JSON::PP-Funktionen mit vollständigem Paketnamen.
- Konfigurationspfad wird über LBPCONFIG und kompatible Fallbacks ermittelt.
- Fehlermeldungen enthalten nun auch den tatsächlichen Betriebssystemfehler.


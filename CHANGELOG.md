# Changelog

## 0.6.4

- Sicherheits-/Reboot-Teststand als Stable konsolidiert.
- FYTA-CGI-Regressionsfall explizit abgesichert: CGI-Compile- und Settings-Smoke-Test im Release-Workflow.
- Einstellungsseite bleibt auch bei fehlender/älterer Konfigurationsdatei funktionsfähig.
- Konfigurationspfad zentralisiert und atomisches Schreiben ergänzt.
- Update-Sicherung erkennt ältere Config-Dateinamen und migriert auf `somfy.cfg`.
- Token, Miniserver-, UDP- und Steuerungseinstellungen bleiben bei Updates erhalten.
- Alte hardcodierte Versionsangaben aus CGI-Dateien entfernt; Version zentral aus `plugin.cfg`.
- Worker-/Listener-Locks, stale PID-Erkennung und Restart-Überwachung aus 0.6.3 übernommen.
- Begrenzte Retries für temporäre GET/API- und UDP-Netzwerkfehler; keine automatische Wiederholung von POST-Steuerbefehlen.

## 0.6.2

- Dashboard-Version zentralisiert.
- JSON- und textuelle Boolean-Werte werden zuverlässig als `1/0` normalisiert.
- Gerätecache, UDP-Konfiguration und UDP-Ausgabe verwenden konsistente Boolean-Werte.

## 0.6.1

- Auswahl des erlaubten UDP-Senders direkt aus den LoxBerry-Miniservers.
- Senderfreigabe unabhängig vom Ziel-Miniserver für Rückmeldungen.
- Erlaubte Sender-IP wird separat gespeichert.

## 0.6.0

- Bidirektionale Loxone-Integration über UDP.
- Dynamische Validierung der von TaHoma gemeldeten Commands.
- UDP-Listener mit konfigurierbarem Port und Senderprüfung.
- UDP-Steuerbefehle im Loxone-Export.
- HTTP/HTTPS-Steuerung bleibt als Alternative erhalten.

Frühere Entwicklungsstände siehe Git-Historie und GitHub Releases.

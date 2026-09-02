# Somfy TaHoma Connect für LoxBerry

**Status:** Stable  
**Version:** 0.6.4  
**Minimum LoxBerry:** 4.0.0

Somfy TaHoma Connect verbindet eine Somfy TaHoma Switch über die lokale Developer API mit LoxBerry und Loxone. Das Plugin liest Geräte, Zustände und verfügbare Befehle möglichst dynamisch aus TaHoma, sendet ausgewählte Zustände per UDP an Loxone und nimmt Steuerbefehle von Loxone per UDP entgegen.

## Funktionen

- lokale Somfy TaHoma Developer API
- automatische Geräte-, State- und Command-Erkennung
- frei wählbare UDP-Rückmeldungen an Loxone
- zyklischer Versand aller ausgewählten Werte oder nur Änderungen
- Boolean-Normalisierung `true/false` → `1/0`
- Heartbeat `Somfy.Heartbeat=1/0`
- dynamische Gerätesteuerung anhand der tatsächlich gemeldeten Commands
- Loxone → UDP → Plugin → lokale TaHoma API
- konfigurierbarer UDP-Empfangsport und erlaubter Miniserver
- HTTP/HTTPS-Steuerung als Alternative
- Dashboard mit Scheduler-, API- und Listenerstatus
- CSV-/Loxone-Export
- Backup/Restore und update-sichere Konfiguration
- Reboot-/Crash-Robustheit für Worker und UDP-Listener
- GitHub AutoUpdate

## Installation

1. `Somfy_TaHoma_Connect_v0.6.4.zip` in der LoxBerry-Pluginverwaltung installieren.
2. Developer Mode der TaHoma aktivieren und lokalen Token erzeugen.
3. TaHoma Host/IP, Port 8443 und Token unter **Einstellungen** eintragen.
4. Loxone Miniserver aus der LoxBerry-Grundkonfiguration wählen.
5. **Jetzt lesen** ausführen.
6. Gewünschte Werte unter **UDP-Konfiguration** auswählen.
7. Optional die UDP-Steuerung von Loxone aktivieren.

## UDP TaHoma → Loxone

Ausgewählte Zustände werden mit Loxone-kompatiblen Namen übertragen. Boolean-Werte werden immer als `1/0` gesendet.

Heartbeat:

```text
Somfy.Heartbeat=1
```

## UDP Loxone → TaHoma

Standard-Empfangsport: `7001`

Loxone UDP-Ziel:

```text
/dev/udp/<LOXBERRY-IP>/7001
```

Beispiele:

```text
Somfy_Terrassendach_Neu=up
Somfy_Terrassendach_Neu=down
Somfy_Terrassendach_Neu=stop
Somfy_Sonnenstoren_links=setClosure:50
```

Das Plugin akzeptiert nur Geräte und Commands, die im letzten TaHoma-Readback erkannt wurden. Der erlaubte Sender kann aus den in LoxBerry hinterlegten Miniservers gewählt werden.

## Robustheit ab 0.6.3/0.6.4

- globaler Worker-Lock gegen parallele API-Läufe
- Listener-Lock gegen Doppelstarts
- veraltete PID-Dateien blockieren keinen Neustart
- Listener wird vom Minuten-Cron überwacht und nach Crash erneut gestartet
- temporäre GET/API- und UDP-Netzwerkfehler erhalten begrenzte Retries
- POST-Steuerbefehle werden nicht automatisch wiederholt
- fehlende/ältere Konfigurationsdateien verursachen auf der Einstellungsseite keinen HTTP-500
- Update-Sicherung erkennt ältere Config-Dateinamen und migriert sie
- CGI-Versionen werden ausschließlich zentral aus `plugin.cfg` ermittelt

## AutoUpdate

- Stable: `release.cfg`
- Pre-release: `prerelease.cfg`
- Release-ZIP: GitHub Releases

## Dokumentation

Die vollständige DokuWiki-Seite befindet sich unter `docs/Somfy_TaHoma_Connect_Wiki.txt`.

## Sicherheit

Tokens oder Kennwörter niemals in Issues, Logs oder Screenshots veröffentlichen. Die UDP-Steuerung sollte auf den vorgesehenen Loxone Miniserver beschränkt und der Empfangsport nicht aus dem Internet erreichbar sein.

## Lizenz

Siehe `LICENSE`.

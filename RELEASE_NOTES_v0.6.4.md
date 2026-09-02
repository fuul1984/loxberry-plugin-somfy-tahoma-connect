# Somfy TaHoma Connect v0.6.4 – Stabilität, Reboot & Sicherheit

Version 0.6.4 konsolidiert die Sicherheits- und Reboot-Verbesserungen der vorherigen Teststände und macht sie zum offiziellen Stable-Release.

## Verbesserungen

- zuverlässiger Neustart von Worker und UDP-Listener nach Reboot oder Crash
- Locks gegen parallele Worker- und Listener-Prozesse
- Erkennung veralteter PID-Dateien
- begrenzte Retries bei temporären API-/Netzwerkproblemen
- keine automatische Wiederholung von Somfy-Steuerbefehlen
- robustere, update-sichere Konfigurationsmigration
- Einstellungsseite bleibt auch ohne vorhandene Config funktionsfähig
- zentrale Versionsanzeige aus `plugin.cfg`
- Regressionstest gegen den bekannten FYTA-CGI/HTTP-500-Fehlertyp
- bestehende UDP-Steuerung, Senderprüfung, Heartbeat und Boolean-`1/0` bleiben erhalten

## Update

Das Update kann über LoxBerry AutoUpdate oder das Release-ZIP installiert werden. Bestehende TaHoma-, Miniserver-, UDP- und Steuerungseinstellungen bleiben erhalten.

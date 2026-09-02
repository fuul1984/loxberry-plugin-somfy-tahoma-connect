# Somfy TaHoma Connect 0.6.4 – FYTA-Regressions-Test

Diese Testversion prüft gezielt den beim FYTA-Plugin beobachteten Fehler: leere Einstellungsfelder bzw. HTTP 500 nach Sicherheits-/Update-Anpassungen.

## Testfälle

1. Update von 0.6.2/0.6.3 auf 0.6.4 durchführen.
2. Einstellungen öffnen: kein HTTP 500.
3. TaHoma-IP, Token, Miniserver, UDP-Port, UDP-Auswahl und erlaubten Sender prüfen: Werte müssen erhalten sein.
4. Einstellungen ohne Änderung speichern und Seite erneut öffnen.
5. LoxBerry rebooten; danach Einstellungen erneut öffnen.
6. `Jetzt Werte lesen` ausführen und Heartbeat/UDP prüfen.
7. UDP-Steuerung testen.
8. Optional Legacy-Migration: vorhandene `somfy_tahoma.cfg` oder `somfy_tahoma_connect.cfg` wird beim Update nach `somfy.cfg` übernommen.

## Automatische Regressionstests

Der GitHub-Workflow kompiliert alle CGI-Dateien und rendert zusätzlich `settings.cgi` mit einer temporären Konfiguration. Damit wird insbesondere ein FYTA-artiger Perl-Fehler durch interpolierte `@`-Zeichen in `qq{}`/Heredocs erkannt.

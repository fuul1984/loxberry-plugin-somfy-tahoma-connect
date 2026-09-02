# Somfy TaHoma Connect 0.6.3 - Reboot-/Sicherheitstest

## Vor dem Reboot
- [ ] Plugin aktiv, API-Verbindung OK und Heartbeat = 1
- [ ] UDP-Statuswerte erreichen Loxone
- [ ] UDP-Steuerung aktiv und Listenerstatus RUNNING
- [ ] Erlaubter Miniserver ist korrekt ausgewählt
- [ ] Ein Testbefehl (z. B. up/down) wird nur vom erlaubten Sender akzeptiert

## LoxBerry-Reboot
- [ ] LoxBerry neu starten
- [ ] Innerhalb von spätestens ca. 1-2 Minuten läuft der UDP-Listener wieder
- [ ] Dashboard zeigt Listener RUNNING
- [ ] Nächster fälliger API-Lauf ist erfolgreich
- [ ] Heartbeat wird wieder 1
- [ ] UDP-Statuswerte werden wieder gesendet
- [ ] UDP-Steuerbefehl funktioniert wieder

## Temporärer Netzwerkausfall
- [ ] Netzwerk/TaHoma kurzzeitig unerreichbar machen
- [ ] Fehlgeschlagener Lauf setzt keinen Erfolgs-Zeitstempel
- [ ] Heartbeat 0 wird versucht/gesendet, sofern Loxone erreichbar ist
- [ ] Nach Wiederkehr des Netzes erfolgt beim nächsten Cron-Lauf erneut ein Versuch
- [ ] Nach erfolgreichem Komplettlauf Heartbeat wieder 1

## Sicherheit
- [ ] Befehl vom erlaubten Miniserver wird akzeptiert
- [ ] Befehl von nicht erlaubter IP wird abgelehnt und geloggt
- [ ] Unbekanntes Gerät wird abgelehnt
- [ ] Nicht vom Gerät gemeldeter Command wird abgelehnt
- [ ] Falsche Parameteranzahl wird abgelehnt
- [ ] Plugin deaktivieren beendet den UDP-Listener
- [ ] Plugin wieder aktivieren startet ihn über den Minuten-Wächter erneut

## Parallelitäts-/Crash-Test
- [ ] Manuellen Werteabruf während Scheduler-Lauf starten: zweiter Worker wird verworfen
- [ ] UDP-Listener-Prozess beenden: Minuten-Wächter startet ihn erneut
- [ ] Keine zwei Listenerprozesse gleichzeitig vorhanden

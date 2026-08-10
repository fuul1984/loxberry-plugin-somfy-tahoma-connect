# Somfy TaHoma Connect für LoxBerry

**Status:** Beta  
**Aktuelle Version:** 0.6.2  
**Minimum LoxBerry:** 4.0.0

Lokale Anbindung einer Somfy TaHoma Switch an LoxBerry und Loxone. Das Plugin liest Geräte und Zustände über die lokale Developer API, sendet frei wählbare Werte per UDP und kann unterstützte io-Geräte steuern.

## Funktionen

- lokale TaHoma Developer API, kein Cloud-Polling
- Dashboard mit Laufstatus, Heartbeat und Geräteübersicht
- frei konfigurierbare UDP-Auswahl für alle gelesenen States
- Versand aller Werte oder nur geänderter Werte
- `Somfy.Heartbeat=1/0` bei jedem tatsächlichen Lauf
- Miniserver-Auswahl aus der LoxBerry-Grundkonfiguration
- Steuerung unterstützter Geräte: Öffnen, Schliessen, Stop, my und Position
- Loxone-Beispielbefehle und CSV-Export
- Backup und Restore von Einstellungen und UDP-Auswahl
- Update-sichere Konfiguration

## Installation

1. Release-ZIP aus GitHub laden.
2. In der LoxBerry Pluginverwaltung installieren.
3. In der TaHoma-App den Developer Mode aktivieren und einen Token erzeugen.
4. Host/IP, Port 8443 und Token in den Einstellungen eintragen.
5. API-Test beziehungsweise **Werte lesen** ausführen.
6. UDP-Auswahl konfigurieren.

## UDP

Beispiele:

```text
Somfy_16248476_core_ClosureState=0
Somfy_Terrassendach_vorne_core_ClosureState=0
Somfy.Heartbeat=1
```

## Dokumentation

Die vollständige DokuWiki-Seite liegt unter [`docs/Somfy_TaHoma_Connect_Wiki.txt`](docs/Somfy_TaHoma_Connect_Wiki.txt).

## Lizenz

Siehe [LICENSE](LICENSE).

## HTTP/HTTPS fuer Loxone-Befehle

Unter **Einstellungen -> Loxone Beispielbefehle** kann festgelegt werden, ob generierte Steuerbefehle `http://` oder `https://` verwenden. Zusätzlich wird der LoxBerry-Hostname oder die IP-Adresse hinterlegt. Diese Angaben werden auf der Steuerungsseite und im CSV-Export verwendet. Benutzername und Passwort werden nicht gespeichert und bleiben Platzhalter.

Der Button **Konfigurierte Basisadresse testen** prüft, ob der Webserver unter der gewählten Basisadresse erreichbar ist. Auch HTTP 401 oder 403 gilt als erreichbarer Webserver, weil dabei nur die Anmeldung fehlt.


## AutoUpdate

Das Plugin verwendet die integrierte LoxBerry-AutoUpdate-Funktion.

- stabile Versionen: `release.cfg`
- Vorabversionen: `prerelease.cfg`
- Installationspakete: GitHub Releases

Nach der einmaligen manuellen Installation von Version 0.6.2 werden zukünftige Versionen von LoxBerry erkannt. Vorabversionen werden nur angezeigt, wenn sie in der LoxBerry-Pluginverwaltung zugelassen sind.


## Dynamische Gerätesteuerung

Die Steuerungsseite verwendet exakt die Befehle, die das jeweilige Gerät im lokalen TaHoma-Setup meldet. Dadurch werden auch Befehle wie `up` und `down` ohne feste Übersetzung unterstützt.


### Bedienfluss der Steuerung

Nach einem Befehl aus der Weboberfläche kehrt das Plugin automatisch zur Gerätesteuerung zurück, hebt den verwendeten Befehl hervor und zeigt Status sowie Execution-ID direkt an dieser Stelle an. Direkte Loxone-URLs behalten ihre eigenständige Rückmeldeseite.


## UDP-Steuerung von Loxone (ab 0.6.2)

Neben der UDP-Ausgabe von TaHoma-Zuständen kann das Plugin jetzt auch Steuerbefehle von Loxone empfangen. Standardport ist `7001`.

Beispiele:

```text
Somfy_Terrassendach_Neu=up
Somfy_Terrassendach_Neu=down
Somfy_Terrassendach_Neu=stop
Somfy_Sonnenstoren_links=setClosure:50
```

Loxone UDP-Ziel:

```text
/dev/udp/<LOXBERRY-IP>/7001
```

Die Befehle werden gegen den letzten TaHoma-Readback validiert. Standardmäßig werden nur Telegramme vom ausgewählten Miniserver akzeptiert. HTTP/HTTPS-Steuerung bleibt als Alternative bestehen.

### Boolean-Werte

Somfy-Zustände vom Typ Boolean werden vom Plugin einheitlich als numerische Loxone-Werte übertragen und angezeigt:

```text
true / True  -> 1
false / False -> 0
```

Die Normalisierung erfolgt bereits beim Einlesen der TaHoma-Zustände.

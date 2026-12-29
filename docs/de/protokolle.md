# Protokolle und Platinen

[English](../protocols.md)

Oberfläche, Einrichtung und Home Assistant sind für alle Maschinen gleich. Austauschbar sind das Protokoll und der ESP.

| Hersteller | Bus | Stand |
|---|---|---|
| AEG, Electrolux, Zanussi | MACS | läuft an einer [AEG L6FB4047EP](getestete-maschinen.md), andere Modelle ungetestet |
| Bosch, Siemens, Neff, Constructa | D-Bus-2 | mit nachgebauten Nachrichten getestet, an keiner Maschine |

Nur für Waschmaschinen. Trockner und Geschirrspüler nutzen auf dem D-Bus teils dieselben Adressen mit anderer Bedeutung,
die Werte sähen dann plausibel aus und wären falsch.

## Hersteller wählen

- **Fertige Firmware:** Die Einrichtung im Hotspot fragt danach.
- **ESPHome Builder:** `protokoll` in `washery.yaml`, voreingestellt ist `macs`.
- **Später ändern:** auf der Webseite unter System, oder in Home Assistant mit "Busprotokoll". Diese Auswahl hat Vorrang
  vor der Vorgabe. Alle bisherigen Werte werden dabei geleert. Die Programmnamen bleiben, sie danach bitte prüfen.

## Was gegen Fehler schützt

- **Nur lauschen:** Die Firmware hat keinen Sendepin. Das gilt für beide Protokolle.
- **Ohne Auswahl keine Werte:** Washery hört zu, meldet das erkannte Protokoll und wertet nichts aus.
- **Falsche Auswahl fällt auf:** Kommen eine Minute lang Bytes an, aber keine gültige Nachricht, probiert Washery die
  anderen Einstellungen der Reihe nach durch. Erkennt es dabei ein anderes Protokoll, steht das auf der Webseite und im
  Gerätestatus. Werte gibt es dann keine. Umgestellt wird nie von selbst.
- **Prüfsumme:** Ausgewertet wird nur, was sie erfüllt. Nach drei gültigen Nachrichten gilt die Maschine als erkannt, und
  die Einstellung bleibt fest.
- **Unbekanntes Modell:** Sind die Nachrichten gültig, aber ohne bekannte Bedeutung, steht das da, statt Werte zu raten.
- **Anschluss bestätigen:** Die Einrichtung zeigt Kontakte und Spannungen und geht erst nach einer Bestätigung weiter.
- **Fernstart:** gibt es nur für MACS und nur als getrennte Datei. Er sendet erst, wenn die Maschine erkannt ist.

"Buserkennung" zeigt den Stand auch in Home Assistant:

| Anzeige | Bedeutung |
|---|---|
| Passt | gewähltes Protokoll bestätigt |
| Passt, aber Modell unbekannt | lesbar, aber keine Nachricht mit bekannter Bedeutung |
| Passt nicht, erkannt: … | falscher Hersteller gewählt |
| Nicht gewählt, erkannt: … | Auswahl fehlt noch |
| Nichts Lesbares | Leitung gestört, falscher Kontakt oder anderes Protokoll |
| Warte auf Daten | es kommt nichts oder fast nichts an |

## Werte auf dem D-Bus

Je nach Baujahr nutzen die Maschinen einen von zwei Adressbereichen, Washery liest beide. Übernommen ist nur, was in den
Aufzeichnungen mehrerer Modelle gleich ist.

| Wert | Bereich 11/21 | Bereich 14/26/2A |
|---|---|---|
| Zustand | `11.1001`, `21.1003` | `26.1101` |
| Phase | `21.1003` | `26.1020` |
| Restzeit | `21.1002`, dazwischen zählt Washery selbst | `2A.1600` |
| Tür | `21.1000` | `26.1200` |
| Programmnummer | `11.1006` | `14.1005` |
| Drehzahl | `11.1006` | `14.1006` |
| Temperatur | `11.1006`, nur 20 bis 70 °C | nicht, die Modelle widersprechen sich |
| Vorwäsche, Leichtbügeln | `11.1006` | `14.1007` |

Fehlercodes, Waschgänge, Betriebsstunden und Startzeitvorwahl liest Washery hier nicht. Maschinen mit ganz anderen
Adressen, zum Beispiel die WM14E3A0, werden als unbekanntes Modell gemeldet.

## Platinen

| Platine | Chip | Bus an | Stand |
|---|---|---|---|
| XIAO ESP32-C5 | ESP32-C5 | GPIO10 (D10) | läuft in einer AEG L6FB4047EP |
| XIAO ESP32-C6 | ESP32-C6 | GPIO18 (D10) | ungetestet |
| XIAO ESP32-C3 | ESP32-C3 | GPIO10 (D10) | ungetestet |
| XIAO ESP32-S3 | ESP32-S3 | GPIO9 (D10) | ungetestet |
| [BSH-Board](https://github.com/Bouni/BSH-Board) | ESP32-C6 | GPIO4 | ungetestet, für D-Bus |
| [BaSHi](https://github.com/kiu/BaSHi) mit C3, C6 oder S3 Super Mini | je nach Modul | GPIO10, GPIO3 oder GPIO4 | ungetestet, für D-Bus |

- **Web-Flasher und Releases:** Platine auswählen oder die passende Datei nehmen.
- **ESPHome Builder:** Im Kopf von `washery.yaml` die Werte `platine_name`, `platine`, `chip`, `flash` und `bus_pin` aus
  [`firmware/platinen.json`](../../firmware/platinen.json) eintragen.
- **Andere ESP32:** Dieselben fünf Werte anpassen. Er braucht Bluetooth und mindestens 4 MB Speicher.
- Nur der ESP32-C5 kann WLAN mit 5 GHz.
- Das gedruckte [Gehäuse](../../gehaeuse/README.de.md) passt nur zum XIAO ESP32-C5.

## Weiteres Modell oder Protokoll

1. Auf der Seite "Bus" einen ganzen Waschgang mitlesen und "Als Datei sichern". Dazu notieren, was die Maschine wann
   angezeigt hat.
2. Neue Bedeutungen gehören in `firmware/washery.yaml` in `macs_auswerten` oder `dbus_auswerten`. Ein weiteres Protokoll
   braucht dazu einen Eintrag bei `bus_einstellen`, eine Rahmenprüfung und die Auswahl in beiden Webseiten.
3. Alle Protokolle füllen dieselben Entitäten (`zustand`, `phase`, `restzeit` und so weiter), dann stimmt die Oberfläche
   von selbst.
4. Für jede neue Nachricht einen Fall in `tests/test_auswertung.py` ergänzen.
5. Modell, Programmnummern und Bestätigtes unter [getestete Maschinen](getestete-maschinen.md) eintragen.

## Quellen

Die Bedeutung der D-Bus-Nachrichten haben die Beteiligten von
[hn/bsh-home-appliances](https://github.com/hn/bsh-home-appliances) herausgefunden,
[bsh-dbus-adapter](https://github.com/bruestel/bsh-dbus-adapter) hat sie nach Adressbereichen verglichen. Beide Projekte
stehen unter GPL-3.0. Washery hat keine Zeilen von dort übernommen, die Zuordnung der Adressen, Codes und Bits stammt
aber aus diesen Quellen. Die MACS-Auswertung baut auf Code aus
[aeg-dryer-macs-esphome](https://github.com/Olaf-laboratory/aeg-dryer-macs-esphome) (MIT) auf, die Bedeutung der Bytes
stammt aus [esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs), das keine Lizenz nennt.
Von dort ist kein Code übernommen.
Genauer steht es in den [Hinweisen zu fremden Bestandteilen](../../THIRD-PARTY-NOTICES.md).

Washery steht selbst unter [GPL-3.0](../../LICENSE). Wer Code oder Mitschnitte aus einem GPL-3.0-Projekt übernimmt, lässt den
Urhebervermerk in der Datei stehen und trägt die Herkunft in die Hinweise ein. Aus Projekten ohne Lizenz nichts kopieren. Wer viele Hausgeräte von Bosch oder Siemens auslesen will, ist bei bsh-dbus-adapter besser
aufgehoben.

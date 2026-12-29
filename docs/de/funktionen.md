# Funktionen und Logik

[English](../features.md)

## Messwerte

Welche Nachricht welchen Wert liefert, hängt vom Hersteller ab. Für AEG und Electrolux (MACS):

| Wert | Herkunft |
|---|---|
| Zustand, Phase, Tür, Verriegelung | Nachricht `52` der Hauptplatine |
| Programm, Temperatur, Drehzahl, Zusatzfunktionen | Nachricht `50` |
| Restzeit, Start in, Betriebsstunden, Waschgänge | Nachricht `56` |
| Fehlercode, letzter Fehlercode | Nachricht `57` |

- **Fortschritt** wird aus der Restzeit gerechnet und erscheint nur, wenn der ESP den Beginn mitgelesen hat.
- **Fertig gegen** ist jetzt plus Restzeit. Die Maschine korrigiert die Restzeit unterwegs.
- **Bus verbunden** geht aus, wenn 30 Sekunden lang keine gültige Nachricht kommt.

Die Bedeutung der Bytes stammt aus [esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs).
Welche Werte an einer echten Maschine bestätigt sind, steht unter [getestete Maschinen](getestete-maschinen.md). "Tür offen" ist je nach Modell Bit `02` oder Bit `08` der Nachricht
`52` (`08` an einer AEG L6FB4047EP beobachtet). Bei beiden zeigt Washery die Tür als offen. Bosch und Siemens: [Werte auf dem D-Bus](protokolle.md#werte-auf-dem-d-bus).

## Programmnamen

Die Maschine sendet nur Nummern, und die sind je Modell verschieden.

1. Seite "Maschine" öffnen und das Programmrad langsam durchdrehen. Jede gelesene Nummer erscheint in der Liste.
2. Namen daneben eintragen und auf "Auf dem Gerät speichern" tippen. Sie gelten dann überall, auch in Home Assistant, und
   bleiben nach Neustart und Update erhalten. Zusammen passen rund 250 Zeichen.

In Home Assistant lassen sie sich auch in die Entität "Programmnamen" schreiben, als `1=Name;2=Name`. Stimmt das Format
nicht, bleiben die alten Namen, und der "Gerätestatus" sagt es.

Die Nummern der AEG L6FB4047EP stehen unter [getestete Maschinen](getestete-maschinen.md#programmnummern).

## Weboberfläche

Die Seite kommt komplett vom Gerät und lädt nichts aus dem Internet.

| Seite | Inhalt |
|---|---|
| Wäsche | Zustand, Phase, Restzeit, Fertig gegen, Programm, Temperatur, Drehzahl, Tür, Zusatzfunktionen |
| Maschine | Waschgänge, Betriebsstunden, Fehlercodes mit Erklärung, Programmnamen |
| Bus | Verbindung, Nachrichten je Minute, Live-Monitor, Verlauf |
| System | Gerätestatus, Hersteller, Bluetooth-Proxy, Web-Passwort, Firmware-Update, Neustart, alle Messwerte, Protokoll |

- **Aktionen** wie Neustart oder Update fragen vorher nach.
- **Deutsch und Englisch:** Oben rechts umschaltbar, vorgegeben ist die Sprache des Browsers. Übersetzt wird nur die
  Anzeige, die Entitäten in Home Assistant behalten ihre deutschen Namen.
- **Live-Monitor** und Verlauf beginnen mit dem Öffnen der Seite. "Als Datei sichern" speichert die Rohdaten, zum
  Beispiel um ein neues Modell zu untersuchen.
- **Sparsam:** Live-Daten überträgt das Gerät nur, solange die Seite offen und sichtbar ist.
- **Vorschau ohne Gerät:** [Weboberfläche](../demo/index.html) und [Einrichtung](../demo/einrichtung.html) mit erfundenen
  Werten. GitHub zeigt dort nur den Quelltext, zum Ansehen herunterladen und im Browser öffnen.
- **Rohdaten in Home Assistant:** Die Entitäten "Zustand Rohdaten" und "Einstellungen Rohdaten" sind ab Werk deaktiviert,
  weil sie sich beim Waschen alle paar Sekunden ändern.
- **Anpassen:** Quellen sind `firmware/web/index.html` und `firmware/web/einrichtung.html`, die englischen Texte stehen
  jeweils in `EN` und `MUSTER`. Danach `python3 firmware/web/einbauen.py` ausführen. Symbole: Material Design Icons
  (Apache 2.0).

## Passwort der Weboberfläche

- **Ändern:** Unter System bei "Web-Passwort" ein neues Passwort mit 8 bis 63 Zeichen eintragen, oder in Home Assistant.
  Es gilt sofort und bleibt nach Neustart und Update erhalten. Benutzer ist immer `admin`.
- **Vergessen:** "Web-Passwort zurücksetzen" in Home Assistant drücken, dann gilt wieder das Werkspasswort.
- Die Weboberfläche nutzt HTTP ohne Verschlüsselung, ein neues Passwort also nur im eigenen Netz eintragen.

## Firmware-Update

Mit der fertigen Firmware unter System die Datei `washery-<version>-<platine>.ota.bin` aus dem
[neuesten Release](https://github.com/mikehr03/washery/releases/latest) auswählen und installieren, passend zur eigenen Platine. Das geht erst, wenn
ein eigenes Web-Passwort gesetzt ist. Wer den ESPHome Builder nutzt, installiert von dort per WLAN, der Abschnitt fehlt dann.

## Bluetooth-Proxy

Mit dem Schalter "Bluetooth-Proxy" reicht Washery Bluetooth-Geräte (BLE) in seiner Nähe an Home Assistant weiter, zum
Beispiel einen SwitchBot. Bis zu zwei aktive Verbindungen gleichzeitig sind möglich. Ab Werk ist der Proxy aus, die
Einstellung bleibt nach einem Neustart erhalten.

WLAN und Bluetooth teilen sich ein Funkmodul. Bei schwachem WLAN kann die Verbindung schlechter werden, dann den Proxy
ausschalten. Im Metallgehäuse der Waschmaschine ist die Reichweite vermutlich kleiner. Das Mitlesen läuft über einen
eigenen Baustein im Chip mit Puffer für mehr als eine Sekunde und sollte davon nicht gestört werden. Mit echter Hardware
geprüft ist das noch nicht. Unter 25 kB freiem Arbeitsspeicher warnt der Gerätestatus.

## Betrieb ohne Home Assistant

Lesen, Anzeigen und Einstellen laufen komplett auf dem Gerät. Ohne WLAN liest es weiter und startet nicht neu. Nach
90 Sekunden ohne WLAN öffnet es einen eigenen Hotspot, siehe [Ersteinrichtung](einrichtung.md#ersteinrichtung-im-hotspot).
Einen Verlauf speichert das Gerät nicht, dafür braucht es Home Assistant.

## Diagnose

"Gerätestatus" fasst in Klartext zusammen, was nicht stimmt und was hilft (WLAN, Einrichtung, Hersteller, Arbeitsspeicher,
Werkspasswort), sonst steht dort "OK". Ob die Maschine mitgelesen wird, zeigt die Seite "Bus". Ob der gewählte Hersteller
stimmt, zeigt die ["Buserkennung"](protokolle.md#was-gegen-fehler-schützt).

## Fernstart

Eine getrennte, noch nicht getestete Option, siehe [Fernstart](fernstart.md).

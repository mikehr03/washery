<div align="center">

<img src="docs/assets/banner.png" alt="Washery von Mike Ehrenberg: Waschmaschine für Home Assistant" width="100%">

[Im Browser installieren](https://mikehr03.github.io/washery/) · [Dokumentation](#dokumentation) · [Gehäuse](gehaeuse/README.de.md) · [Änderungen (englisch)](CHANGELOG.md) · [English](README.md)

</div>

---

Washery liest mit, was eine Waschmaschine gerade macht, und zeigt es im Browser und in Home
Assistant. Es läuft lokal und ohne Cloud. Die normale Firmware sendet nie etwas an die Maschine.

> [!WARNING]
> **Lebensgefahr.** Die Elektronik in der Waschmaschine ist nicht vom Netz getrennt, auch die 5-V-Seite und GND nicht.
> Vor jedem Handgriff den Netzstecker ziehen. Nie USB anschließen, solange die Platine mit der Maschine verbunden ist.
> Nachbau auf eigene Gefahr.

**Beta:** Washery läuft bisher in einer echten Maschine, einer [AEG L6FB4047EP](docs/de/getestete-maschinen.md). Andere
Modelle von AEG, Electrolux und Zanussi können abweichen.
[Was bestätigt ist und was nicht](docs/de/getestete-maschinen.md)

**Hersteller:** AEG, Electrolux und Zanussi (MACS) sowie Bosch, Siemens, Neff und Constructa (D-Bus, noch ganz
ungetestet). Die Einrichtung fragt danach. Passt die Auswahl nicht zur Maschine, meldet Washery das und zeigt keine Werte.
Als Platine ist bisher nur der XIAO ESP32-C5 ausprobiert. Alles dazu: [Protokolle und Platinen](docs/de/protokolle.md).

![Weboberfläche: Wäsche, Maschine, Bus und System](docs/assets/screenshots/weboberflaeche-de.webp)

*Die Weboberfläche mit erfundenen Werten.*

## Schnellstart

1. [Sicherheitshinweise](docs/de/hardware.md) lesen, Teile besorgen und verdrahten.
2. Die zwei Teile des [Gehäuses](gehaeuse/README.de.md) drucken.
3. Die Firmware per USB **am Tisch** aufspielen, auf einem der drei Wege unten.
4. Das Handy mit dem Hotspot `Washery` verbinden (Passwort `washery-start`) und der
   [geführten Einrichtung](docs/de/einrichtung.md#ersteinrichtung-im-hotspot) folgen.
5. Auf Wunsch das gefundene Gerät in Home Assistant hinzufügen, am besten gleich nach der Einrichtung.
6. USB abziehen, Netzstecker der Maschine ziehen und [anschließen](docs/de/hardware.md#schaltung).

## Drei Wege zur Installation

| | Web-Flasher | ESPHome Web | ESPHome Builder |
|---|---|---|---|
| **Gut für** | die meisten | eine heruntergeladene Datei | eigene Änderungen an der Konfiguration |
| **Du brauchst** | Chrome, Edge oder einen aktuellen Firefox am Computer | Chrome oder Edge am Computer | ESPHome, zum Beispiel in Home Assistant |
| **So geht es** | [Web-Flasher öffnen](https://mikehr03.github.io/washery/) und "Per USB installieren" klicken, vorher die Platine wählen | `washery-….factory.bin` für die eigene Platine aus dem [neuesten Release](https://github.com/mikehr03/washery/releases/latest) laden und auf [web.esphome.io](https://web.esphome.io) aufspielen | [`firmware/washery.yaml`](firmware/washery.yaml) verwenden, siehe [Installation](docs/de/einrichtung.md#weg-3-esphome-builder) |
| **Updates** | per WLAN in der Weboberfläche | per WLAN in der Weboberfläche | per WLAN aus ESPHome |
| **Schlüssel für Home Assistant** | vergibt Home Assistant beim Hinzufügen | dasselbe | eigener `washery_api_key` |
| **Adresse** | `http://washery-xxxxxx.local/` | dasselbe | `http://washery.local/` |

`xxxxxx` steht für die letzten Stellen der MAC-Adresse. Die Einrichtung zeigt die vollständige Adresse.

![Geführte Einrichtung: Willkommen, WLAN, Web-Passwort und Fertig](docs/assets/screenshots/einrichtung-de.webp)

*Die geführte Einrichtung mit Beispielwerten. Nicht im Bild: Hersteller, Anschluss, Home Assistant und letzte Prüfung.*

## Dokumentation

| Bauen | Benutzen |
|---|---|
| [Hardware, Schaltung und Fotos](docs/de/hardware.md) | [Funktionen und Logik](docs/de/funktionen.md) |
| [Getestete Maschinen](docs/de/getestete-maschinen.md), [Fotos und Messwerte einer AEG L6FB4047EP](docs/de/hardware.md#beispiel-aeg-l6fb4047ep) | [Protokolle und Platinen](docs/de/protokolle.md) |
| [Gehäuse und Lötplan](gehaeuse/README.de.md) | [Fernstart (Versuch)](docs/de/fernstart.md) |
| [Einrichtung](docs/de/einrichtung.md) | [Releases und Web-Flasher](docs/de/veroeffentlichen.md) |

Der Fernstart ist ein getrennter, noch nicht getesteter Versuch.

## Lizenz

Das Gehäuse steht unter [CC BY-NC-SA 4.0](gehaeuse/LICENSE), alles andere samt der
fertigen Firmware unter [GPL-3.0](LICENSE), ohne Gewähr. Wer Washery oder eine geänderte Fassung weitergibt, muss den
Quelltext unter derselben Lizenz mitgeben. Fremde Bestandteile und Quellen: [Hinweise](THIRD-PARTY-NOTICES.md).

---

<div align="center">

<img src="docs/assets/me-logo.png" width="40" alt="ME"><br>
<sub>Made by <b>Mike Ehrenberg</b> · <a href="https://github.com/mikehr03">github.com/mikehr03</a> · <a href="LICENSE">GPL-3.0</a></sub>

</div>

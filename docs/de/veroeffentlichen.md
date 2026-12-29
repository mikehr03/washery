# Releases und Web-Flasher

[English](../releasing.md)

## Einmalig

Der Web-Flasher läuft auf GitHub Pages, dafür muss das Repo öffentlich sein. Unter
Settings, Pages bei "Source" den Eintrag "GitHub Actions" wählen, am besten vor dem
ersten Release.

`main` schützen: Settings, Rules, Rulesets, "New ruleset", "Import a ruleset" und
[`.github/ruleset-main.json`](../../.github/ruleset-main.json) auswählen. Danach geht jede
Änderung nur noch per Pull Request mit grüner CI, Force-Push und Löschen sind gesperrt.
Eine zweite Person muss nicht freigeben. Auch das braucht ein öffentliches Repo (oder
GitHub Pro).

## Neues Release

Bei einer neuen Version von ESPHome oder ESP-IDF die Versionen in `THIRD-PARTY-NOTICES.md` und die Texte in `licenses/`
anpassen.

1. In `CHANGELOG.md` einen Abschnitt `## 1.1.0 – 2027-01-31` anlegen, dieselbe `version` in `firmware/washery.yaml` eintragen und mergen.
2. Auf GitHub ein Release mit dem Tag `v1.1.0` auf `main` veröffentlichen. "Set as a pre-release" nicht ankreuzen, auch
   nicht bei Beta-Versionen (0.x), sonst finden der Web-Flasher und die Links auf das neueste Release es nicht.
3. GitHub baut die Firmware für alle Platinen, hängt die Dateien an das Release und
   aktualisiert danach den [Web-Flasher](https://mikehr03.github.io/washery/).

| Datei | Inhalt |
|---|---|
| `washery-<version>-<platine>.factory.bin` | Fertige Firmware je [Platine](protokolle.md#platinen) aus `firmware/washery.factory.yaml` |
| `washery-<version>-<platine>.ota.bin` | Dieselbe Firmware für Updates per WLAN über die Weboberfläche |
| `washery-esphome-<version>.zip` | Konfiguration für den ESPHome Builder |
| `washery-licenses-<version>.zip` | Lizenzen und Hinweise zu den Firmware-Dateien |
| `washery-enclosure-<version>.zip` | Druckdateien mit Anleitung und Lizenz |
| `SHA256SUMS` | Prüfsummen |

Bei jeder Änderung baut CI dieselben Dateien mit der Version 0.0.0, aber nur für den XIAO ESP32-C5. Alle Platinen baut
CI, wenn man es unter Actions von Hand startet. Schlägt nur der
Web-Flasher fehl, den Workflow "Web-Flasher" unter Actions noch einmal starten.

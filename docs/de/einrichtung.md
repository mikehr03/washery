# Einrichtung

[English](../setup.md)

Vorher: [Hardware und Sicherheit](hardware.md), [Gehäuse](../../gehaeuse/README.de.md).

**Per USB nur am Tisch.** Hängt der ESP in der Maschine, kommt nie ein USB-Kabel dran.

## Firmware aufspielen

Alle drei Wege gehen beim ersten Mal per USB. Danach folgt die [Ersteinrichtung](#ersteinrichtung-im-hotspot).

### Weg 1: Web-Flasher

1. <https://mikehr03.github.io/washery/> in Chrome, Edge oder einem aktuellen Firefox am Computer öffnen.
2. Die eigene Platine auswählen und per USB anschließen, "Per USB installieren" klicken und das Gerät auswählen. Fehlt es in der Liste,
   beim Einstecken die BOOT-Taste halten.
3. Beim ersten Mal "Erase device" ankreuzen.

### Weg 2: ESPHome Web

1. `washery-<version>-<platine>.factory.bin` aus dem [neuesten Release](https://github.com/mikehr03/washery/releases/latest) laden.
2. <https://web.esphome.io> öffnen, das Gerät verbinden und die Datei installieren.

### Weg 3: ESPHome Builder

Für eigene Änderungen und Updates per WLAN aus Home Assistant. Gebaut mit ESPHome 2026.12.2.

1. Im ESPHome Builder ein Gerät anlegen und den Inhalt von [`washery.yaml`](../../firmware/washery.yaml) übernehmen.
2. Das Secret aus [`secrets.yaml.example`](../../firmware/secrets.yaml.example) im Builder anlegen.
3. Den Block `substitutions` ganz oben anpassen (Name, Hotspot, Protokoll). Bei anderen ESPs auch die
   [Platine](protokolle.md#platinen).
4. Das erste Mal per USB aufspielen, danach per WLAN (OTA).

### Unterschiede der fertigen Firmware (Weg 1 und 2)

- **Name:** Er endet auf die letzten Stellen der MAC-Adresse, zum Beispiel `washery-a1b2c3`. Die Adresse ist dann
  `http://washery-a1b2c3.local`.
- **Schlüssel:** Home Assistant vergibt ihn beim Hinzufügen, jedes Gerät bekommt einen eigenen. Bis dahin ist die
  Schnittstelle im Heimnetz offen, deshalb gleich nach der Einrichtung hinzufügen.
- **Updates:** per WLAN über die [Weboberfläche](funktionen.md#firmware-update).

## Ersteinrichtung im Hotspot

Das geht mit jedem Handy oder Rechner, ohne Internet und ohne Home Assistant. Die Sprache (Deutsch oder Englisch) lässt
sich oben rechts umschalten.

1. Mit dem WLAN `Washery` verbinden, Passwort `washery-start` (Vorgaben aus `hotspot_name` und `hotspot_passwort`).
2. Die Einrichtung öffnet sich meist von selbst, sonst im Browser `http://192.168.4.1` aufrufen.
3. Schritt für Schritt Hersteller, Anschluss, WLAN und eigenes Web-Passwort festlegen. Übernommen wird alles erst am Ende mit "Speichern".
4. Sobald die Verbindung steht, schließt sich der Hotspot. Das eigene Gerät wieder mit dem Heimnetz verbinden und die
   angezeigte Adresse öffnen (`http://<geraetename>.local`). Klappt das nicht, steht die IP-Adresse im Router unter dem
   Gerätenamen. Anmelden mit Benutzer `admin`.

- **Hersteller unbekannt:** "Weiß ich noch nicht" wählen. Washery hört dann nur zu und meldet, was es erkennt, siehe
  [Protokolle](protokolle.md).
- **Falsches WLAN-Passwort:** Der Hotspot bleibt offen, dort lässt es sich korrigieren.
- **Ohne WLAN nutzen:** Den gleichnamigen Punkt wählen. Die Weboberfläche läuft dann im Hotspot.
- **Neuer Router:** Nach 90 Sekunden ohne WLAN öffnet sich der Hotspot wieder. Alle Einstellungen bleiben erhalten.
- **WLAN fest vorgeben:** Nur mit Weg 3. In der Konfiguration unter `wifi` die Zeilen `ssid` und `password`
  einkommentieren und die Werte in die Secrets eintragen.

## In Home Assistant hinzufügen (optional)

Home Assistant findet Washery im Heimnetz von selbst (Einstellungen, Geräte und Dienste). Nach Weg 3 fragt es nach dem
Schlüssel `washery_api_key`.

Fertig-Meldung: `homeassistant/blueprints/fertig-meldung.yaml` nach `config/blueprints/automation/washery/` kopieren,
Automationen neu laden und daraus eine Automation anlegen. Weitere Beispiele stehen in
[`automationen.yaml`](../../homeassistant/automationen.yaml).

### Zustand mit "Aus"

Manche Maschinen nehmen Washery beim Ausschalten den Strom, Home Assistant zeigt dann "nicht verfügbar". Dieser Blueprint legt
stattdessen einen Sensor mit einem passenden Zustand an:

| Washery | Verbrauch an der Messsteckdose | Sensor |
|---|---|---|
| online | egal | der echte Zustand, z. B. "Läuft" oder "Fertig" |
| online, noch nichts gelesen | egal | "Warte auf Daten" |
| offline | bis 5 W, oder keine Messsteckdose | "Aus" |
| offline | über 5 W | "Nicht erreichbar" |

1. [`zustand.yaml`](../../homeassistant/blueprints/zustand.yaml) nach `config/blueprints/template/washery/` kopieren.
2. Home Assistant bietet Template-Blueprints nur in YAML an. In `configuration.yaml` einfügen und die Entitäten anpassen:

   ```yaml
   template:
     - use_blueprint:
         path: washery/zustand.yaml
         input:
           zustand: sensor.washery_zustand
           leistung: sensor.waschmaschine_leistung  # Messsteckdose in Watt, optional
           schwelle: 5
       name: Waschmaschine
       unique_id: washery_zustand_mit_aus
   ```

3. Unter Entwicklerwerkzeuge, YAML die Template-Entitäten neu laden. Beim ersten Mal Home Assistant neu starten.

Nach dem Einschalten kann kurz "Nicht erreichbar" erscheinen, bis Washery wieder im WLAN ist. Wer lieber einen Helfer in der
Oberfläche anlegt, nimmt die Vorlage aus [`homeassistant/zustand.yaml`](../../homeassistant/zustand.yaml).

## Erster Test an der Maschine

Auf der Seite "Bus" sollte "Die Maschine wird mitgelesen" stehen. Sonst:

| Anzeige | Ursache |
|---|---|
| Der Bus ist still | Maschine aus, falscher Kontakt oder DATA lose |
| Der gewählte Hersteller passt nicht | unter System umstellen, siehe [Protokolle](protokolle.md) |
| Es kommt etwas an, aber nichts Lesbares | anderes Protokoll oder gestörte Leitung |

Zum Prüfen immer zuerst den Netzstecker ziehen. Danach die [Programmnamen](funktionen.md#programmnamen) eintragen.

## Sicherheit der Zugänge

Das Werkspasswort der Weboberfläche (`web_werkspasswort`) ist öffentlich bekannt, deshalb bei der Einrichtung ein eigenes
festlegen. Bis dahin erinnert der "Gerätestatus" daran, und Updates über die Weboberfläche bleiben gesperrt.

Auch das Hotspot-Passwort ist öffentlich bekannt. Wer in Reichweite ist, während der Hotspot offen ist, kann das WLAN des
Geräts ändern. Mehr Schutz bietet ein eigenes `hotspot_passwort`.

# Fernstart (Versuch)

[English](../remote-start.md)

**Stand: Entwurf.** Firmware und Schaltung sind an keiner Maschine getestet. Die normale Firmware `washery.yaml` und die
fertige Firmware lesen nur. Der Fernstart steht getrennt in `washery.fernstart.yaml` und ist gesperrt, bis der eigene
Startbefehl eingetragen ist.

## So ist er gedacht

1. Wäsche einfüllen, Tür schließen, Programm wählen, an der Maschine eine **späte Startzeit** einstellen und starten.
2. Home Assistant oder die Webseite kann diese Startzeit vorziehen, zum Beispiel bei Solarstrom.
3. Passiert nichts oder fällt Washery aus, startet die Maschine zur eingestellten Zeit.

Die Startzeit an der Maschine ist die Freigabe. Ohne sie lässt sich nichts aus der Ferne starten, und sie gilt nur für
diese eine Ladung. Eine Waschmaschine sollte nicht unbeaufsichtigt laufen, also nur starten, wenn jemand zu Hause ist.

## Was die Firmware prüft

- Nur für AEG und Electrolux (MACS), und erst, wenn die Maschine durch gültige Nachrichten erkannt ist.
- Zustand ist "Startzeitvorwahl" und höchstens 10 Sekunden alt, Tür zu, kein Fehlercode.
- Gesendet werden nur Programmeinstellungen (`50`), Start (`51 00 60`) und Pause (`51 00 62`), nur vom Bedienfeld an die
  Hauptplatine. Steht etwas anderes in der Liste, bleibt alles gesperrt. Die Motorsteuerung wird nie angesprochen.
- Die Leitung muss 50 ms still sein. Die eigene Nachricht wird mitgelesen. Ist sie gestört, folgen höchstens zwei
  weitere Versuche.
- Die Maschine muss mit `98 <Prüfsumme>` antworten und danach "Läuft" melden. Sonst steht unter "Fernstart", dass man an
  der Maschine nachsehen soll. Ein Befehl ohne Antwort wird nicht wiederholt.

## Was dafür und dagegen spricht

- Bedienfeld, Hauptplatine und das WLAN-Modul des Herstellers hängen laut
  [esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs) an derselben Leitung.
- Startbefehle sind bei [EWX-Waschmaschinen](https://github.com/agocsdaniel/esphome_electrolux_macs) und einem
  [AEG-Trockner](https://github.com/Olaf-laboratory/aeg-dryer-macs-esphome) mitgelesen (`51 00 60 …`).
- Ein Beispiel, in dem jemand sie selbst gesendet hat, ist nicht bekannt. Offen ist auch, ob ein Startbefehl während der
  Startzeitvorwahl reicht oder ob vorher Pause und eine neue Programmeinstellung nötig sind, und wie das Bedienfeld auf
  Nachrichten reagiert, die es nicht selbst geschickt hat.

## Schaltung

Zusätzlich zur [Leseschaltung](hardware.md#schaltung). Es gelten dieselben Warnungen, die Elektronik ist nicht vom Netz getrennt.

![Schaltplan für den Fernstart](../../gehaeuse/schaltplan-2-fernstart.png)

| Teil | Wofür |
|---|---|
| Q1 BC547, Q2 BC557 | schalten DATA auf 5 V, wenn D9 auf 3,3 V liegt |
| R3, R5: 4,7 kΩ | Basisstrom für Q1 und Q2 |
| R4, R6: 10 kΩ | halten beide Transistoren sicher aus, solange D9 nichts vorgibt, zum Beispiel beim Booten |
| R7: 220 Ω | begrenzt den Strom auf rund 22 mA, wenn ein anderer Teilnehmer DATA gleichzeitig auf 0 V hält |

Der Entwurf setzt voraus, dass DATA in Ruhe bei 0 V liegt und jeder Teilnehmer nur nach 5 V schaltet. **Das muss an der
eigenen Maschine erst gemessen werden.**

Die 220 Ω sind ein Startwert für eine Leitung mit rund 900 Ω zwischen DATA und GND, wie an einer AEG L6FB4047EP stromlos
gemessen. Zusammen mit der Leseschaltung ergibt das:

| Widerstand R7 | DATA beim Senden | Strom gegen einen Teilnehmer auf 0 V |
|---|---|---|
| 470 Ω | 3,1 V, zu wenig | 10 mA |
| **220 Ω** | **3,9 V** | **22 mA** |
| 150 Ω | 4,2 V | 33 mA |

Der ESP liest seine eigene Nachricht an D10 mit. Bei 3,9 V auf DATA kommen dort mit 4,7 kΩ und 10 kΩ rund 2,6 V an, nötig
sind rund 2,5 V.

Übliche 5-V-Eingänge erkennen erst ab etwa 3,5 V sicher ein High. Was das Bedienfeld wirklich braucht und wie viel Strom es
verträgt, ist nicht bekannt. Vor dem Aufbau deshalb messen, wie hoch DATA geht, wenn die Maschine selbst sendet.

Der [Lötplan](../../gehaeuse/README.de.md#lötplan) bringt Lese- und Startschaltung auf ein Streifenraster mit 10 x 8 Löchern, passend zum Gehäuse "Komplett".

## Reihenfolge

1. Mitlesen einbauen und eine Woche lang prüfen, ob Zustand, Tür und Restzeit stimmen.
2. Startbefehl aufnehmen: Seite "Bus" öffnen, an der Maschine eine Startzeit einstellen und starten. Danach von Hand
   Pause drücken, die Startzeit auf 0 stellen und starten. "Als Datei sichern". Gebraucht werden die Nachrichten vom
   Bedienfeld an die Hauptplatine.
3. Ruhepegel und Pegel der Leitung prüfen, dann die Schaltung bauen und am Tisch testen: Ohne Signal an D9 darf der
   Ausgang nicht nach 5 V ziehen, auch nicht beim Einschalten.
4. Den Datenteil der Nachrichten bei `start_nachrichten` eintragen, zum Beispiel `51 00 60 00 00 1B 03`, und installieren.
5. Erster Versuch mit leerer Trommel, neben der Maschine, Wasserhahn und Netzstecker in Reichweite.

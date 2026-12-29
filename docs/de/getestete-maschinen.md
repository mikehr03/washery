# Getestete Maschinen

[English](../tested-machines.md)

| Maschine | Protokoll | Platine | Stand |
|---|---|---|---|
| AEG L6FB4047EP (PNC 914913205) | MACS | XIAO ESP32-C5 | läuft, seit 29. Dezember 2026 |
| Bosch, Siemens, Neff, Constructa | D-Bus | keine | **noch an keiner Maschine getestet** |

Selbst im gleichen Modell kann eine andere Platine stecken. Immer [selbst messen](hardware.md).

## AEG L6FB4047EP

**An der Maschine bestätigt**, mit einem ganzen Waschgang (Pflegeleicht, rund 2 Stunden):

- Zustand: Bereit, Läuft, Tür wird entriegelt, Fertig, Aus
- Phasen: Waschen, Spülen, Schleudern
- Restzeit und Fortschritt
- Programmnummer, Temperatur, Drehzahl
- Tür offen oder zu (Bit `08` im sechsten Datenbyte der Nachricht `52`), Tür verriegelt (Bit `01` im selben Byte, vom Start
  bis zum Entriegeln)
- Waschgänge, Betriebsstunden, letzter Fehlercode

**Noch nicht bestätigt:**

- Andere Programme als Pflegeleicht über einen ganzen Waschgang
- Pause, Startzeitvorwahl, Vorwäsche und andere Zusatzfunktionen, ein aktueller Fehler
- [Bluetooth-Proxy](funktionen.md#bluetooth-proxy) in der Maschine und [Fernstart](fernstart.md)

**Gut zu wissen:** "Fertig" stand nur 9 Sekunden da, dann schaltete sich die Maschine aus, und rund zwei Minuten später war
Washery ohne Strom. Eine Fertig-Meldung sollte deshalb auf den Wechsel zu "Fertig" reagieren, so wie der
[Blueprint](einrichtung.md#in-home-assistant-hinzufügen-optional), und den Zustand nicht erst später abfragen.

Ausgeschaltet und im Energiesparen nimmt die Maschine Washery den Strom. Ein
[Blueprint](einrichtung.md#zustand-mit-aus) zeigt in Home Assistant dann "Aus" statt "nicht verfügbar". Für
Updates siehe [Wenn die Maschine aus ist](hardware.md#wenn-die-maschine-aus-ist).

### Programmnummern

Sie stammen von einer Maschine mit deutschem Programmrad. Steht das Rad auf Aus, sendet die Maschine 0.

| Nummer | Name am Programmrad |
|---|---|
| 1 | Baumwolle |
| 2 | Baumwolle Eco |
| 3 | Pflegeleicht |
| 4 | Leicht bügeln |
| 5 | Feinwäsche |
| 6 | Wolle / Seide |
| 7 | Daunen |
| 8 | Pumpen / Schleudern |
| 9 | Spülen |
| 10 | Anti Allergie |
| 11 | Jeans |
| 12 | Sportwäsche |
| 13 | Baumwolle 20 Grad |
| 14 | 20 Minuten - 3KG |

Alle auf einmal eintragen: diese Zeile in Home Assistant in die Entität "Programmnamen" setzen.

```
1=Baumwolle;2=Baumwolle Eco;3=Pflegeleicht;4=Leicht bügeln;5=Feinwäsche;6=Wolle / Seide;7=Daunen;8=Pumpen / Schleudern;9=Spülen;10=Anti Allergie;11=Jeans;12=Sportwäsche;13=Baumwolle 20 Grad;14=20 Minuten - 3KG
```

## Deine Maschine

Läuft Washery mit einem anderen Modell, oder eben nicht? Bitte ein [Issue anlegen](https://github.com/mikehr03/washery/issues),
mit Modell, PNC und dem, was du siehst. Hilfreich ist eine Aufnahme von der Seite "Bus" ("Als Datei sichern"), siehe
[weiteres Modell](protokolle.md#weiteres-modell-oder-protokoll).

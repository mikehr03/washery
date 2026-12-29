# Hardware

[English](../hardware.md)

## Sicherheit zuerst

**Die Elektronik der Waschmaschine ist nicht vom Netz getrennt.** Auch die 5-V-Seite und GND können Netzspannung
gegen Erde führen.

- Vor jedem Handgriff den **Netzstecker** ziehen und ein paar Minuten warten. Eine schaltbare Steckdose reicht nicht.
- Hängt der ESP in der Maschine, kommt **nie ein USB-Kabel** dran. Updates gehen dann nur noch per WLAN.
- Unter Spannung nur mit einem isolierten Multimeter messen und dabei nichts anderes anfassen.
- GND der Elektronik ist weder Schutzleiter (PE) noch Neutralleiter. Nie damit verbinden.
- Der Kontakt mit 12 V oder mehr bleibt immer frei.
- Die Antenne bleibt ganz in der Maschine, ihr Metall hängt an GND.

Teile und Schaltung unten gelten für **AEG, Electrolux und Zanussi** (MACS). Für Bosch und Siemens siehe
[Bosch und Siemens](#bosch-und-siemens), dort darf diese Schaltung nicht verwendet werden.

## Stand

| Teil | Stand |
|---|---|
| Busanschluss an der AEG L6FB4047EP | gefunden, Versorgung und GND gemessen, DATA durch Mitlesen bestätigt |
| Schaltung und Lötplan | Leseteil aufgebaut, am Tisch (3,3 bis 3,4 V an D10) und in der Maschine getestet, Fernstartteil nicht aufgebaut |
| Gehäuse | in der Maschine eingebaut, die Blende geht zu |
| Mitlesen an der Maschine | funktioniert, siehe [getestete Maschinen](getestete-maschinen.md) |
| Fernstart | Entwurf, nicht getestet |

## Teile

| Teil | Wofür |
|---|---|
| Seeed XIAO ESP32-C5 mit Antenne | liest den Bus mit |
| R1 4,7 kΩ und R2 10 kΩ | machen aus 5 V rund 3,4 V |
| C1 Elko 470 µF, 16 V | puffert die Stromspitzen beim WLAN-Senden |
| Streifenraster, 10 x 8 Löcher | trägt R1 und R2, siehe [Lötplan](../../gehaeuse/README.de.md#lötplan) |
| Kunststoffgehäuse ([zum Drucken](../../gehaeuse/README.de.md)), dünne Litze, Schrumpfschlauch | Einbau und Isolierung |
| Stecker für den Busanschluss | siehe [Stecker](#stecker) |

## Schaltung

![Schaltplan zum Mitlesen](../../gehaeuse/schaltplan-1-mitlesen.png)

**Die Reihenfolge der Kontakte ist je nach Platine verschieden.** Immer selbst messen:

| Kontakt | Messwert gegen GND |
|---|---|
| +5 V | gleichmäßig rund 5 V |
| DATA | fast 0 V, zuckt alle paar Sekunden kurz hoch |
| 12 V | etwa 9 bis 15 V, nie benutzen |

Vor dem Einbau am Tisch prüfen: ESP per USB versorgen, DATA an 5V halten. An D10 müssen 3,3 bis 3,5 V
anliegen. Bei mehr als 3,6 V stimmt der Spannungsteiler nicht, dann nicht anschließen. Der ESP32-C5 erkennt ein Signal erst ab
rund 2,5 V sicher, DATA muss an der Maschine also mindestens 3,7 V erreichen.

Diese Schaltung kann nur lesen. Der [Fernstart](fernstart.md) braucht eine eigene Zusatzschaltung und ist noch ein Entwurf.

## Beispiel: AEG L6FB4047EP

Die Fotos und Messwerte stammen von einer einzelnen Maschine. Selbst im gleichen Modell kann eine andere Platine stecken, also
den Aufdruck vergleichen und selbst nachmessen.

### Die Platine finden

Der Busanschluss sitzt auf der Anzeigeplatine hinter der Bedienblende, nicht auf der Leistungsplatine hinten. Ohne Deckel sieht
die Maschine so aus:

![Offene Waschmaschine von oben, beschriftet sind Leistungsplatine, Netzspannung, Wasserstandssensor und Bedienblende](../assets/hardware/machine-open.webp)

Auch die Leistungsplatine hat einen freien Anschluss. Seine Kontakte liegen rund 5 mm auseinander, er ist nicht der Bus, und
seine Funktion ist unbekannt. Direkt daneben liegt das Netzkabel, also Finger weg.

![Freier Anschluss auf der Leistungsplatine neben dem Netzkabel](../assets/hardware/power-board.webp)

Das ist die Anzeigeplatine von hinten bei gelöster Blende:

![Anzeigeplatine von hinten, beschriftet sind J1, X2, ED_J1 und die Platine am Drehknopf](../assets/hardware/display-board.webp)

| Aufdruck auf dem Aufkleber | Wert |
|---|---|
| Hersteller, Typ | Bitron, PONE S6 WM FL & TL |
| ELUX ANC | A03922610/A |
| App.type | EUI16P60BC |
| Firmware, Bootloader | U1B06102, BAAG013 |

### Anschluss X2

Am Rand der Platine sind drei freie Anschlüsse. Der mittlere ist der Bus. Er hat auf der Platine keinen Namen, wir nennen ihn
**X2**. Eine Lücke für die Kodierung des Steckers trennt Kontakt A von den drei anderen.

![Anschluss X2 mit den Kontakten D GND, C DATA, B +5 V und A 12 V](../assets/hardware/connector-x2.webp)

| Kontakt | Funktion | Maschine an | Maschine aus, Stecker steckt | Wie sicher |
|---|---|---|---|---|
| A (einzeln, hinter der Lücke) | 12 V, **nie anschließen** | 12,3 V, stabil | 6 bis 11 V, schwankt | gemessen |
| B | +5 V | 5 V, stabil | 3 bis 4,8 V, schwankt | gemessen |
| C | DATA | springt immer wieder auf rund 0,4 V (Mittelwert kurzer Impulse am Multimeter) | nicht gemessen | durch Mitlesen bestätigt, Höhe der Impulse nicht gemessen |
| D | GND | Bezugspunkt | Bezugspunkt | Durchgang zu den GND-Kontakten beider Nachbaranschlüsse |

Stromlos liegen zwischen C und D rund 900 Ω. Das ist für den [Fernstart](fernstart.md#schaltung) wichtig.

Die beiden Nachbaranschlüsse nicht benutzen, also ED_J1 mit 5 Kontakten und den mit 4 Kontakten ohne Lücke. Ihre Funktion ist
unbekannt.

### Stecker

Die Kontakte von X2 liegen rund 2,5 mm auseinander, das passt zum System RAST 2.5:

![Zollstock neben dem Anschluss X2](../assets/hardware/connector-x2-pitch.webp)

- An dieser Maschine sind die drei Litzen ohne Stecker direkt an X2 gelötet.
- Als Stecker sollte der **Lumberg 3517-04 K01** mit 4 Kontakten passen. Seine Kodierung sitzt laut Hersteller zwischen Kontakt 3 und 4, das
  passt zur Lücke in X2. An dieser Platine ist er **noch nicht ausprobiert**, auch die Steckrichtung nicht.
- Das Datenblatt der Baureihe erlaubt Litze von 0,14 bis 0,38 mm² mit höchstens 1,6 mm dicker Isolierung.
- Nach dem Anschlagen mit dem Durchgangsprüfer kontrollieren, welche Litze an welchem Kontakt sitzt. Kontakt A bleibt ohne Litze.

### Platz für das Gehäuse

Platz ist in der Blende zwischen Drehknopf und Waschmittelfach. Das Gehäuse passt dort hin, und die Blende geht zu.
An der eigenen Maschine zuerst die Tiefe prüfen, dazu den Abstand zur Trommel und die Feuchte am Waschmittelfach.

![Gedrucktes Gehäuse in der Blende, zwischen der Platine am Drehknopf und dem Waschmittelfach](../assets/hardware/mounting-place.webp)

## Wenn die Maschine aus ist

Manche Maschinen liefern ausgeschaltet nur eine schwache, schwankende Spannung (gemessen: 3 bis 4,8 V). Dann reicht es für
den ESP nicht. Die Firmware erkennt den Abbruch, schläft 30 Sekunden und versucht es wieder, statt dauernd neu zu starten.
Nach dem Einschalten ist Washery deshalb spätestens nach rund einer Minute da. An der Schaltung ändert sich nichts.

- Bleibt Washery bei **laufender** Maschine weg oder steht unter "Letzter Neustart" dann "Unterspannung", reicht der Strom
  nicht. Kabel, Lötstellen und Elko prüfen.
- Updates nur bei wacher Maschine. Die AEG L6FB4047EP schaltet den Strom auch im Energiesparen ab, dann bricht das Update ab.
  Am Programmrad drehen hält sie wach. Danach erst nach einer Minute wieder ausschalten, sonst kehrt der ESP zur alten
  Firmware zurück.
- In Home Assistant sind die Werte bei ausgeschalteter Maschine "nicht verfügbar". Ein Blueprint
  [zeigt stattdessen "Aus"](einrichtung.md#zustand-mit-aus).

## Andere ESPs

Die Schaltung bleibt gleich, nur der Eingang ist ein anderer, siehe [Platinen](protokolle.md#platinen).

## Bosch und Siemens

**Noch an keiner Maschine getestet.** Der D-Bus hat drei Kontakte:

| Kontakt | Spannung | Anschluss |
|---|---|---|
| DATA | 5 V | über einen Pegelwandler an den ESP |
| VBUS | 9 V bei Waschmaschinen, bei anderen Geräten bis 13,5 V | nur über einen Spannungswandler, **nie an den 5V-Pin** |
| GND | 0 V | GND |

- Am einfachsten ist eine fertige Adapterplatine wie [BSH-Board](https://github.com/Bouni/BSH-Board) oder
  [BaSHi](https://github.com/kiu/BaSHi). Pegelwandler und Spannungswandler sind dort schon drauf.
- Die Reihenfolge der Kontakte ist je nach Platine verschieden, immer selbst messen.
- Auch hier ist die Elektronik nicht sicher vom Netz getrennt. Es gelten alle Warnungen von oben.
- Mehr zu Steckern und Adaptern: [hn/bsh-home-appliances](https://github.com/hn/bsh-home-appliances#d-bus-adapter).

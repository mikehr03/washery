# Gehäuse

[English](README.md)

Zweiteiliges Gehäuse aus dem 3D-Drucker, mit bewusst **keiner USB-Öffnung**: In der Maschine darf nie USB angeschlossen werden.

![Gehäuse mit allen Bauteilen](gehaeuse-komplett-offen.png)

**Bisher in einer Maschine eingebaut**, einer AEG L6FB4047EP. Dort passt es in die Blende, und sie geht zu, siehe
[Platz für das Gehäuse](../docs/de/hardware.md#platz-für-das-gehäuse). Bei anderen Maschinen erst nachmessen.

## Welches Gehäuse

| | **Komplett (empfohlen)** | Klein |
|---|---|---|
| Datei | `washery-gehaeuse-komplett.3mf` | `washery-gehaeuse.3mf` |
| Inhalt | ESP, Elko, Streifenraster mit Lese- und Startschaltung | ESP, Elko, zwei lose Widerstände |
| Außen L x B x H | 83 x 31 x 16,8 mm | 56 x 31 x 14,8 mm |
| Länge mit Ösen | 97 mm | 70 mm |
| Innen L x B x H | 79 x 27 x 12 mm | 52 x 27 x 10 mm |

![Maßzeichnung](masszeichnung.png)

![Lageplan](lageplan.png)

## Was hineinpasst

- XIAO ESP32-C5 ohne Stiftleisten, die Litzen werden direkt angelötet
- Elko bis 8 x 12 mm (470 oder 680 µF, 16 V), liegend. 1000 µF mit 10 x 16 mm passt nicht.
- Streifenraster (oder Lochraster) mit **10 x 8 Löchern**, 25,4 x 20,3 mm, 1,6 mm dick. Bauteile höchstens 7,5 mm über und Lötstellen höchstens
  2 mm unter der Platine. Transistoren deshalb mit etwa 2 mm Beinlänge einlöten.
- Drei Litzen 22 AWG nach außen und das Antennenkabel

## Lötplan

Die Schaltpläne dazu: [Mitlesen](schaltplan-1-mitlesen.png) und [Fernstart](schaltplan-2-fernstart.png).

Für **Streifenraster** (Kupferstreifen, Raster 2,54 mm). Die Streifen laufen entlang der langen Seite.

Alle Teile, Litzen und Trennstellen sind beschriftet, die Zeichnungen lassen sich auch schwarz-weiß drucken.

**Schritt 1: Streifen trennen**

![Schritt 1: Streifen trennen](loetplan-streifenraster-1-trennen.png)

**Schritt 2: Teile für das Mitlesen**

![Schritt 2: Mitlesen](loetplan-streifenraster-2-mitlesen.png)

**Schritt 3: Zusätzliche Teile für den Fernstart (später)**

![Schritt 3: Fernstart](loetplan-streifenraster-3-fernstart.png)

**Kontrolle nach Schritt 2 und nach Schritt 3**

![Kontrolle von unten](loetplan-streifenraster-4-kontrolle.png)

Alle Löcher als Liste: [loetliste-streifenraster.md](loetliste-streifenraster.md). Zum Mitlesen reichen die drei Trennstellen, R1, R2
und der Elko. Der [Fernstart](../docs/de/fernstart.md) kommt später auf dieselbe Platine, erst dafür braucht es die Brücken J1 und J2.
Die Brücken liegen auf der Bauteilseite. Blanker Silberdraht geht, solange er keine Bauteilbeine berührt. Die Beinfolge E, B, C gilt
für BC547 und BC557 üblicher Hersteller, vorher im Datenblatt prüfen.

Wer Lochraster mit einzelnen Lötpunkten hat, nimmt [diesen Plan](loetplan.png) und [diese Liste](loetliste.md). Die beiden Pläne
**nicht mischen**: Auf Streifenraster gibt der Lochraster-Plan Kurzschlüsse. Der Lageplan oben zeigt die Kabel für Streifenraster.

| Kabel | Länge | Farbe |
|---|---|---|
| C5 zur Platine: 5V, GND, D10, D9 | je 6 cm | rot, schwarz, zwei beliebige andere |
| Platine zur Maschine: +5 V, GND, DATA | je 30 cm, nach dem Anschlussort kürzen | rot, schwarz, gelb |

## Drucken

- Material: **ASA**, ersatzweise ABS oder PETG. PLA wird bei Wärme weich. Kein Filament mit Carbonfasern, das kann leiten.
- 0,2 mm Schichthöhe, 4 Wände, 30 % Füllung, keine Stützen. Beide Teile liegen in der 3MF-Datei schon richtig herum.
- ASA und ABS mit geschlossener Haube und bei Bedarf mit Rand drucken.

## Einbauen (Komplett)

1. Streifenraster auf 10 x 8 Löcher zuschneiden: 10 Löcher **entlang** der Streifen, 8 Streifen breit. Durch die nächste Lochreihe
   sägen, auf 25,4 x 20,3 mm feilen und trocken ins Fach legen. Kupfergrat zwischen den Streifen entfernen.
   Eine etwas ausgefranste Kante stört nicht. Geht der Schnitt in die äußeren Löcher, mit dem Durchgangsprüfer kontrollieren, dass
   der äußere Streifen noch durchgehend leitet.

   ![Zugeschnittenes Streifenraster mit 10 x 8 Löchern](../docs/assets/hardware/stripboard-cut.webp)
2. Streifen bei A4, D5 und G3 trennen: Kupfer rund um das Loch mit einem 4-mm-Bohrer von Hand ganz wegdrehen. Von unten gesehen ist
   der Plan gespiegelt. Mit dem Durchgangsprüfer kontrollieren, dass links und rechts keine Verbindung mehr ist.
3. R1 (A8 und D8) und R2 (A9 und E9) einlöten. Für den Fernstart später J1, J2, R3 bis R7, Q1, Q2 und die Litze D9.
4. Drei Litzen vom C5 anlöten: Pin 5V an Loch F2, Pin GND an E2, Pin D10 an A5. Pin D9 an A3 kommt erst zum Fernstart. Elko anlöten:
   Plus (langes Bein) an F3, Minus (heller Streifen) an E3. Beine isolieren, zu kurze mit Litze verlängern.
5. Drei Litzen zur Maschine anlöten: +5 V an Loch F10, GND an E10, DATA an D10 (Loch D10 ist nicht Pin D10). Dann ohne Strom prüfen, dass benachbarte Streifen nicht
   verbunden sind, vor allem E (GND) und F (+5 V). Der Elko piept dabei kurz, das ist normal, ein Dauerton ist ein Kurzschluss.
6. Am Tisch testen, siehe [Hardware](../docs/de/hardware.md). Danach USB abziehen, im Gehäuse passt kein USB-Stecker mehr dran.
7. Antenne am C5 einstecken und den Stecker mit Kaptonband sichern.
8. C5 auf die vier Ecken legen, USB zur geschlossenen Seite. Elko und Platine in ihre Fächer legen.
9. Drei Litzen auf die Brücke legen und mit einem Kabelbinder (bis 4,8 mm) festziehen, er läuft unter der Brücke durch. Das
   Antennenkabel kommt am Rand entlang in den schmalen Schlitz und **nicht** unter den Kabelbinder.
10. Klappert etwas, Schaumstoff zwischen Bauteil und Deckel legen.
11. Deckel aufdrücken, bis er einrastet, und einen Kabelbinder in die Rille um das Gehäuse legen. Zum Öffnen mit einem flachen
    Schraubendreher in die Kerbe an der USB-Seite.
12. Mit Schaumklebeband aufkleben und über die Ösen mit Kabelbindern sichern. Die Kabel zeigen nach **unten**.

Im kleinen Gehäuse liegen R1 und R2 lose und isoliert neben dem C5, der Rest ist gleich.

Das Gehäuse ist nicht wasserdicht. Die Antenne bleibt außerhalb des Gehäuses, aber innerhalb der Maschine.

## Ändern

Alle Maße stehen oben in `gehaeuse.py`: `pip install cadquery trimesh networkx lxml`, dann `python gehaeuse.py`.
Der Lötplan steht in `streifenraster.py` (für Lochraster in `platine.py`) und wird beim Aufruf gegen die Schaltung geprüft. `zeichnungen.py` erzeugt
die Zeichnungen und Schaltpläne als SVG, auf Deutsch und Englisch. Die englischen Texte stehen in `englisch.py`.

Boardumriss laut [Seeed](https://wiki.seeedstudio.com/xiao_esp32c5_getting_started/), Bauteilhöhen und Lage der Taster
nach den Messwerten von [SlapRF](https://github.com/kaack/SlapRF/tree/HEAD/cases/seeed_xiao_esp32c5). Das Gehäuse selbst ist eigenständig entworfen.

## Lizenz

© 2026 Mike Ehrenberg, [CC BY-NC-SA 4.0](LICENSE): Remixe mit Namensnennung und unter derselben Lizenz erlaubt, Verkauf nicht.

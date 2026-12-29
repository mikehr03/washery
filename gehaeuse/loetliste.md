# Lötliste für Lochraster

**Nur für Lochraster mit einzelnen Lötpunkten, nicht für Streifenraster.** Dafür gilt loetliste-streifenraster.md.

10 x 8 Löcher. Reihe A bis H, Spalte 1 bis 10, Blick auf die Bauteilseite, A1 unten links.
Ecklöcher A1, A10, H1 und H10 bleiben frei.

| Bauteil | Wert | Löcher | Netze | Für |
|---|---|---|---|---|
| R1 | 4,7 kΩ | E2 – E5 | D10 – DATA | Mitlesen |
| R2 | 10 kΩ | A2 – D2 | GND – D10 | Mitlesen |
| R3 | 4,7 kΩ | F1 – F4 | D9 – Basis Q1 | Fernstart |
| R4 | 10 kΩ | A3 – D3 | GND – Basis Q1 | Fernstart |
| R5 | 4,7 kΩ | C6 – F6 | Kollektor Q1 – Basis Q2 | Fernstart |
| R6 | 10 kΩ | E9 – H9 | Basis Q2 – +5 V | Fernstart |
| R7 | 220 Ω | D8 – G8 | DATA – Kollektor Q2 | Fernstart |
| Q1 | BC547 | E B4, B B5, C B6, flache Seite zu Reihe H | GND, Basis Q1, Kollektor Q1 | Fernstart |
| Q2 | BC557 | E G5, B G6, C G7, flache Seite zu Reihe H | +5 V, Basis Q2, Kollektor Q2 | Fernstart |

| Lötbrücke | Löcher |
|---|---|
| GND | A2-A3-A4-A5-A6-A7-A8-A9-B9-B10; A4-B4; A2-B2-B1-C1 |
| +5 V | H2-H3-H4-H5-H6-H7-H8-H9-G9-G10; H5-G5 |
| D10 | D2-E2-E1 |
| DATA | E5-E6-E7-E8-D8-D9-D10 |
| D9 | F1-G1 |
| Basis Q1 | D3-D4-D5-C5-B5; D4-E4-F4 |
| Kollektor Q1 | B6-C6 |
| Basis Q2 | G6-F6-F7-F8-F9-E9 |
| Kollektor Q2 | G7-G8 |

| Anschluss | Loch |
|---|---|
| C5 5V | H2 |
| C5 GND | B1 |
| C5 D10 | E1 |
| C5 D9 | G1 |
| Elko + | H3 |
| Elko – | C1 |
| +5 V (Bus zur Maschine) | G10 |
| DATA (Bus zur Maschine) | D10 |
| GND (Bus zur Maschine) | B10 |

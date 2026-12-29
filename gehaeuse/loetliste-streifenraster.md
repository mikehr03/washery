# Lötliste für Streifenraster

10 x 8 Löcher, Raster 2,54 mm. Jede Reihe (A bis H) ist ein Kupferstreifen durch die Spalten 1 bis 10.
Blick auf die Bauteilseite, A1 unten links. Die Ecklöcher A1, A10, H1 und H10 bleiben frei.

Streifen trennen (Kupfer rund um das Loch ganz wegbohren): **A4, D5, G3**

| Brücke (Silberdraht, Bauteilseite) | Löcher | Netz | Für |
|---|---|---|---|
| J1 | F1 – G1 | +5 V | Fernstart |
| J2 | B3 – D3 | Basis Q1 | Fernstart |

| Bauteil | Wert | Löcher | Netze | Für |
|---|---|---|---|---|
| R1 | 4,7 kΩ | A8 – D8 | D10 – DATA | Mitlesen |
| R2 | 10 kΩ | A9 – E9 | D10 – GND | Mitlesen |
| R3 | 4,7 kΩ | A2 – D2 | D9 – Basis Q1 | Fernstart |
| R4 | 10 kΩ | B1 – E1 | Basis Q1 – GND | Fernstart |
| R5 | 4,7 kΩ | C6 – G6 | Kollektor Q1 – Basis Q2 | Fernstart |
| R6 | 10 kΩ | G2 – G5 | +5 V – Basis Q2 | Fernstart |
| R7 | 220 Ω | D7 – H7 | DATA – Kollektor Q2 | Fernstart |
| Q1 | BC547 | E E4, B D4, C C4, flache Seite zu Spalte 10 | GND, Basis Q1, Kollektor Q1 | Fernstart |
| Q2 | BC557 | E F9, B G9, C H9, flache Seite zu Spalte 1 | +5 V, Basis Q2, Kollektor Q2 | Fernstart |

| Anschluss | Loch | Für |
|---|---|---|
| C5 5V | F2 | Mitlesen |
| C5 GND | E2 | Mitlesen |
| C5 D10 | A5 | Mitlesen |
| C5 D9 | A3 | Fernstart |
| Elko + | F3 | Mitlesen |
| Elko – | E3 | Mitlesen |
| +5 V (zur Maschine) | F10 | Mitlesen |
| GND (zur Maschine) | E10 | Mitlesen |
| DATA (zur Maschine) | D10 | Mitlesen |

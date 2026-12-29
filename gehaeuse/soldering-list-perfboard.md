# Soldering list for perfboard

**Only for perfboard with separate pads, not for stripboard.** For that, use soldering-list-stripboard.md.

10 x 8 holes. Rows A to H, columns 1 to 10, view onto the component side, A1 at the bottom left.
The corner holes A1, A10, H1 and H10 stay empty.

| Part | Value | Holes | Nets | For |
|---|---|---|---|---|
| R1 | 4.7 kΩ | E2 – E5 | D10 – DATA | Listening |
| R2 | 10 kΩ | A2 – D2 | GND – D10 | Listening |
| R3 | 4.7 kΩ | F1 – F4 | D9 – Base Q1 | Remote start |
| R4 | 10 kΩ | A3 – D3 | GND – Base Q1 | Remote start |
| R5 | 4.7 kΩ | C6 – F6 | Collector Q1 – Base Q2 | Remote start |
| R6 | 10 kΩ | E9 – H9 | Base Q2 – +5 V | Remote start |
| R7 | 220 Ω | D8 – G8 | DATA – Collector Q2 | Remote start |
| Q1 | BC547 | E B4, B B5, C B6, flat side towards row H | GND, Base Q1, Collector Q1 | Remote start |
| Q2 | BC557 | E G5, B G6, C G7, flat side towards row H | +5 V, Base Q2, Collector Q2 | Remote start |

| Solder bridge | Holes |
|---|---|
| GND | A2-A3-A4-A5-A6-A7-A8-A9-B9-B10; A4-B4; A2-B2-B1-C1 |
| +5 V | H2-H3-H4-H5-H6-H7-H8-H9-G9-G10; H5-G5 |
| D10 | D2-E2-E1 |
| DATA | E5-E6-E7-E8-D8-D9-D10 |
| D9 | F1-G1 |
| Base Q1 | D3-D4-D5-C5-B5; D4-E4-F4 |
| Collector Q1 | B6-C6 |
| Base Q2 | G6-F6-F7-F8-F9-E9 |
| Collector Q2 | G7-G8 |

| Connection | Hole |
|---|---|
| C5 5V | H2 |
| C5 GND | B1 |
| C5 D10 | E1 |
| C5 D9 | G1 |
| Capacitor + | H3 |
| Capacitor – | C1 |
| +5 V (bus to the machine) | G10 |
| DATA (bus to the machine) | D10 |
| GND (bus to the machine) | B10 |

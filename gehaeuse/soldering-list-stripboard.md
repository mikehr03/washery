# Soldering list for stripboard

10 x 8 holes, 2.54 mm pitch. Each row (A to H) is one copper strip through columns 1 to 10.
View onto the component side, A1 at the bottom left. The corner holes A1, A10, H1 and H10 stay empty.

Cut the strips (drill away all copper around the hole): **A4, D5, G3**

| Bridge (bare wire, component side) | Holes | Net | For |
|---|---|---|---|
| J1 | F1 – G1 | +5 V | Remote start |
| J2 | B3 – D3 | Base Q1 | Remote start |

| Part | Value | Holes | Nets | For |
|---|---|---|---|---|
| R1 | 4.7 kΩ | A8 – D8 | D10 – DATA | Listening |
| R2 | 10 kΩ | A9 – E9 | D10 – GND | Listening |
| R3 | 4.7 kΩ | A2 – D2 | D9 – Base Q1 | Remote start |
| R4 | 10 kΩ | B1 – E1 | Base Q1 – GND | Remote start |
| R5 | 4.7 kΩ | C6 – G6 | Collector Q1 – Base Q2 | Remote start |
| R6 | 10 kΩ | G2 – G5 | +5 V – Base Q2 | Remote start |
| R7 | 220 Ω | D7 – H7 | DATA – Collector Q2 | Remote start |
| Q1 | BC547 | E E4, B D4, C C4, flat side towards column 10 | GND, Base Q1, Collector Q1 | Remote start |
| Q2 | BC557 | E F9, B G9, C H9, flat side towards column 1 | +5 V, Base Q2, Collector Q2 | Remote start |

| Connection | Hole | For |
|---|---|---|
| C5 5V | F2 | Listening |
| C5 GND | E2 | Listening |
| C5 D10 | A5 | Listening |
| C5 D9 | A3 | Remote start |
| Capacitor + | F3 | Listening |
| Capacitor – | E3 | Listening |
| +5 V (to the machine) | F10 | Listening |
| GND (to the machine) | E10 | Listening |
| DATA (to the machine) | D10 | Listening |

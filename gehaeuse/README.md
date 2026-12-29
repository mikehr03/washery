# Enclosure

[Deutsch](README.de.md)

3D-printed enclosure in two parts, deliberately **without a USB opening**: USB must never be connected inside the machine.
The lettering "KEIN USB 230 V" on the lid means "no USB, 230 V".

![Enclosure with all parts](gehaeuse-komplett-offen.png)

**Installed in one machine so far**, an AEG L6FB4047EP. It fits in the control panel there and the panel closes, see
[where the enclosure goes](../docs/hardware.md#where-the-enclosure-goes). Measure first in other machines.

## Which enclosure

| | **Complete (recommended)** | Small |
|---|---|---|
| File | `washery-gehaeuse-komplett.3mf` | `washery-gehaeuse.3mf` |
| Content | ESP, capacitor, stripboard with reading and starting circuit | ESP, capacitor, two loose resistors |
| Outside L x W x H | 83 x 31 x 16.8 mm | 56 x 31 x 14.8 mm |
| Length with lugs | 97 mm | 70 mm |
| Inside L x W x H | 79 x 27 x 12 mm | 52 x 27 x 10 mm |

![Dimensions](masszeichnung-en.png)

![Layout](lageplan-en.png)

## What fits inside

- XIAO ESP32-C5 without pin headers, the wires are soldered on directly
- Electrolytic capacitor up to 8 x 12 mm (470 or 680 µF, 16 V), lying down. 1000 µF with 10 x 16 mm does not fit.
- Stripboard (or perfboard) with **10 x 8 holes**, 25.4 x 20.3 mm, 1.6 mm thick. Parts at most 7.5 mm above and solder joints at
  most 2 mm below the board. So solder the transistors with about 2 mm of leg.
- Three 22 AWG wires to the outside and the antenna cable

## Soldering plan

The circuit diagrams: [listening](schaltplan-1-mitlesen-en.png) and [remote start](schaltplan-2-fernstart-en.png).

For **stripboard** (copper strips, 2.54 mm pitch). The strips run along the long side.

All parts, wires and cuts are labelled, and the drawings can also be printed in black and white.

**Step 1: cut the strips**

![Step 1: cut the strips](loetplan-streifenraster-1-trennen-en.png)

**Step 2: parts for listening**

![Step 2: listening](loetplan-streifenraster-2-mitlesen-en.png)

**Step 3: additional parts for remote start (later)**

![Step 3: remote start](loetplan-streifenraster-3-fernstart-en.png)

**Check after step 2 and after step 3**

![Check from below](loetplan-streifenraster-4-kontrolle-en.png)

All holes as a list: [soldering-list-stripboard.md](soldering-list-stripboard.md). For listening, the three cuts, R1, R2 and the
capacitor are enough. [Remote start](../docs/remote-start.md) goes onto the same board later, and only then you need the bridges
J1 and J2. The bridges are on the component side. Bare wire is fine as long as it does not touch any component legs. The pin order
E, B, C applies to BC547 and BC557 from common manufacturers, check the datasheet first.

If you have perfboard with separate pads, use [this plan](loetplan-en.png) and [this list](soldering-list-perfboard.md).
**Do not mix** the two plans: on stripboard the perfboard plan causes short circuits. The layout above shows the wires for
stripboard.

| Wire | Length | Colour |
|---|---|---|
| C5 to the board: 5V, GND, D10, D9 | 6 cm each | red, black, any two others |
| Board to the machine: +5 V, GND, DATA | 30 cm each, shorten to suit the connector | red, black, yellow |

## Printing

- Material: **ASA**, alternatively ABS or PETG. PLA softens when warm. No filament with carbon fibres, it can conduct.
- 0.2 mm layer height, 4 walls, 30 % infill, no supports. Both parts are already the right way round in the 3MF file.
- Print ASA and ABS with the enclosure of the printer closed, and with a brim if needed.

## Assembly (Complete)

1. Cut the stripboard to 10 x 8 holes: 10 holes **along** the strips, 8 strips wide. Saw through the next row of holes, file to
   25.4 x 20.3 mm and try it in its compartment. Remove copper burrs between the strips. A slightly ragged edge does not matter.
   If the cut runs into the outer holes, use a continuity tester to check that the outer strip still conducts from end to end.

   ![Stripboard cut to 10 x 8 holes](../docs/assets/hardware/stripboard-cut-en.webp)
2. Cut the strips at A4, D5 and G3: remove all copper around the hole by hand with a 4 mm drill bit. Seen from below the plan is
   mirrored. Use a continuity tester to check that left and right are no longer connected.
3. Solder in R1 (A8 and D8) and R2 (A9 and E9). For remote start, later add J1, J2, R3 to R7, Q1, Q2 and the wire D9.
4. Solder on three wires from the C5: pin 5V to hole F2, pin GND to E2, pin D10 to A5. Pin D9 to A3 only comes with remote start.
   Solder on the capacitor: plus (long leg) to F3, minus (light stripe) to E3. Insulate the legs, extend them with wire if they are
   too short.
5. Solder on three wires to the machine: +5 V to hole F10, GND to E10, DATA to D10 (hole D10 is not pin D10). Then check without
   power that neighbouring strips are not connected, above all E (GND) and F (+5 V). The capacitor causes a short beep, that is
   normal. A continuous tone is a short circuit.
6. Test at your desk, see [hardware](../docs/hardware.md#circuit). Then unplug USB, no USB plug fits once it is in the enclosure.
7. Plug the antenna into the C5 and secure the connector with Kapton tape.
8. Place the C5 on the four corners, USB towards the closed side. Put the capacitor and the board into their compartments.
9. Lay the three wires on the bridge and tighten them with a cable tie (up to 4.8 mm), it runs underneath the bridge. The antenna
   cable runs along the edge into the narrow slot and **not** under the cable tie.
10. If anything rattles, put foam between the part and the lid.
11. Press on the lid until it clicks and put a cable tie into the groove around the enclosure. To open it, use a flat screwdriver in
    the notch on the USB side.
12. Stick it on with foam tape and secure it with cable ties through the lugs. The cables point **down**.

In the small enclosure, R1 and R2 lie loose and insulated next to the C5. Everything else is the same.

The enclosure is not waterproof. The antenna stays outside the enclosure but inside the machine.

## Making changes

All dimensions are at the top of `gehaeuse.py`: `pip install cadquery trimesh networkx lxml`, then `python gehaeuse.py`. The
soldering plan is in `streifenraster.py` (for perfboard in `platine.py`) and is checked against the circuit when you run it.
`zeichnungen.py` creates the drawings and circuit diagrams as SVG, in German and English. The English texts are in
`englisch.py`.

Board outline according to [Seeed](https://wiki.seeedstudio.com/xiao_esp32c5_getting_started/), part heights and button
positions from the measurements of [SlapRF](https://github.com/kaack/SlapRF/tree/HEAD/cases/seeed_xiao_esp32c5). The enclosure
itself is an independent design.

## License

© 2026 Mike Ehrenberg, [CC BY-NC-SA 4.0](LICENSE): remixes are allowed with attribution and under the same license, selling is
not.

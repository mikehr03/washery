# Hardware

[Deutsch](de/hardware.md)

## Safety first

**The electronics of the washing machine are not isolated from the mains.** The 5 V side and GND can also carry mains voltage
to earth.

- Pull the **mains plug** before you touch anything and wait a few minutes. A switched socket is not enough.
- Once the ESP is inside the machine, a **USB cable never** goes near it. Updates then only work over Wi-Fi.
- Measure live parts only with an insulated multimeter and touch nothing else while you do.
- GND of the electronics is neither protective earth nor neutral. Never connect it to either of them.
- The contact with 12 V or more always stays empty.
- The antenna stays entirely inside the machine, its metal is connected to GND.

The parts and the circuit below are for **AEG, Electrolux and Zanussi** (MACS). For Bosch and Siemens see
[Bosch and Siemens](#bosch-and-siemens). This circuit must not be used there.

## State

| Part | State |
|---|---|
| Bus connector on the AEG L6FB4047EP | found, supply and GND measured, DATA confirmed by listening |
| Circuit and soldering plan | listening part built and tested at the desk (3.3 to 3.4 V on D10) and in the machine, remote start part not built |
| Enclosure | installed in the machine, the panel closes |
| Listening on the machine | works, see [tested machines](tested-machines.md) |
| Remote start | draft, not tested |

## Parts

| Part | Purpose |
|---|---|
| Seeed XIAO ESP32-C5 with antenna | listens to the bus |
| R1 4.7 kΩ and R2 10 kΩ | turn 5 V into about 3.4 V |
| C1 electrolytic capacitor 470 µF, 16 V | buffers the current peaks when sending over Wi-Fi |
| Stripboard, 10 x 8 holes | carries R1 and R2, see the [soldering plan](../gehaeuse/README.md#soldering-plan) |
| Plastic enclosure ([to print](../gehaeuse/README.md)), thin wire, heat-shrink tubing | installation and insulation |
| Plug for the bus connector | see [plug](#plug) |

## Circuit

![Circuit diagram for listening](../gehaeuse/schaltplan-1-mitlesen-en.png)

**The order of the contacts differs from board to board.** Always measure it yourself:

| Contact | Reading against GND |
|---|---|
| +5 V | steady, about 5 V |
| DATA | almost 0 V, twitches up briefly every few seconds |
| 12 V | about 9 to 15 V, never use it |

Check at your desk before installing: power the ESP over USB and hold DATA to 5V. D10 must read 3.3 to 3.5 V. Above 3.6 V the
voltage divider is wrong, so do not connect it. The ESP32-C5 only recognises a signal reliably from about 2.5 V, so DATA has
to reach at least 3.7 V on the machine.

This circuit can only read. [Remote start](remote-start.md) needs its own additional circuit and is still a draft.

## Example: AEG L6FB4047EP

These photos and readings come from one machine. Even the same model can contain a different board, so compare the printing and
measure again.

### Finding the board

The bus connector is on the display board behind the control panel, not on the power board at the back. With the top cover
off, the machine looks like this:

![Open washing machine from above, with the power board, mains voltage, water level sensor and control panel labelled](assets/hardware/machine-open-en.webp)

The power board also has an empty connector. Its contacts are about 5 mm apart, it is not the bus and its function is
unknown. The mains cable is right next to it, so leave it alone.

![Empty connector on the power board, next to the mains cable](assets/hardware/power-board-en.webp)

This is the display board from behind, with the control panel detached:

![Display board from behind with J1, X2, ED_J1 and the dial board labelled](assets/hardware/display-board-en.webp)

| Printing on the board label | Value |
|---|---|
| Manufacturer, type | Bitron, PONE S6 WM FL & TL |
| ELUX ANC | A03922610/A |
| App.type | EUI16P60BC |
| Firmware, boot loader | U1B06102, BAAG013 |

### Connector X2

There are three free connectors along the edge of the board. The middle one is the bus. It has no name on the board, we call it
**X2**. A gap for the plug's coding separates contact A from the other three.

![Connector X2 with the contacts D GND, C DATA, B +5 V and A 12 V](assets/hardware/connector-x2-en.webp)

| Contact | Function | Machine on | Machine off, still plugged in | How sure |
|---|---|---|---|---|
| A (single, after the gap) | 12 V, **never connect** | 12.3 V, steady | 6 to 11 V, varies | measured |
| B | +5 V | 5 V, steady | 3 to 4.8 V, varies | measured |
| C | DATA | jumps to about 0.4 V again and again (multimeter average of short pulses) | not measured | confirmed by listening, pulse height not measured |
| D | GND | reference | reference | continuity to the GND contacts of both neighbouring connectors |

Without power, C and D have about 900 Ω between them. This matters for [remote start](remote-start.md#circuit).

Do not use the two neighbouring connectors, ED_J1 with 5 contacts and the one with 4 contacts and no gap. Their function is
unknown.

### Plug

The contacts of X2 are about 2.5 mm apart, which matches the RAST 2.5 system:

![Folding ruler next to connector X2](assets/hardware/connector-x2-pitch-en.webp)

- On this machine the three wires are soldered directly to X2, without a plug.
- A plug that should fit is the **Lumberg 3517-04 K01** with 4 contacts. According to the manufacturer its coding is between contacts 3 and 4,
  which fits the gap in X2. It has **not been tried** on this board yet, and neither has the direction it plugs in.
- The datasheet of the series allows wire from 0.14 to 0.38 mm² with insulation up to 1.6 mm thick.
- After crimping, use a continuity tester to check which wire is on which contact. Contact A stays without a wire.

### Where the enclosure goes

There is room in the control panel between the dial and the detergent drawer. The enclosure fits there and the panel
closes. On your machine, check the depth first, and also the distance to the drum and the moisture at the detergent drawer.

![Printed enclosure in the control panel, between the dial board and the detergent drawer](assets/hardware/mounting-place-en.webp)

## When the machine is off

Some machines only supply a weak, varying voltage when switched off (measured: 3 to 4.8 V). That is not enough for the ESP. The
firmware recognises the drop, sleeps for 30 seconds and tries again instead of restarting all the time. After switching on the
machine, Washery is therefore back after about one minute at the latest. Nothing changes in the circuit.

- If Washery stays away while the machine is **running**, or "Last restart" then says "Low voltage", the current is not
  sufficient. Check cables, solder joints and the capacitor.
- Only update while the machine is awake. The AEG L6FB4047EP also cuts the power in its energy-saving mode, and the update then
  breaks off. Turn the programme dial to keep it awake, and wait a minute before you switch it off, otherwise the ESP returns to the
  old firmware.
- In Home Assistant the values are "unavailable" while the machine is off. A blueprint
  [shows "Aus" (off) instead](setup.md#state-sensor-that-shows-aus-off).

## Other ESPs

The circuit stays the same, only the input pin differs, see [boards](protocols.md#boards).

## Bosch and Siemens

**Not tested on any machine yet.** The D-Bus has three contacts:

| Contact | Voltage | Connection |
|---|---|---|
| DATA | 5 V | to the ESP through a level shifter |
| VBUS | 9 V on washing machines, up to 13.5 V on other appliances | only through a voltage converter, **never to the 5V pin** |
| GND | 0 V | GND |

- The easiest way is a ready-made adapter board such as [BSH-Board](https://github.com/Bouni/BSH-Board) or
  [BaSHi](https://github.com/kiu/BaSHi). They already carry the level shifter and voltage converter.
- The order of the contacts differs from board to board, always measure it yourself.
- Here too the electronics are not safely isolated from the mains. All the warnings above apply.
- More about plugs and adapters: [hn/bsh-home-appliances](https://github.com/hn/bsh-home-appliances#d-bus-adapter).

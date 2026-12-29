# Tested machines

[Deutsch](de/getestete-maschinen.md)

| Machine | Protocol | Board | State |
|---|---|---|---|
| AEG L6FB4047EP (PNC 914913205) | MACS | XIAO ESP32-C5 | works, since 29 December 2026 |
| Bosch, Siemens, Neff, Constructa | D-Bus | none | **never tested on a machine** |

Even the same model can contain a different board. Always [measure it yourself](hardware.md).

## AEG L6FB4047EP

**Confirmed on the machine**, with one complete wash cycle (Easy care, about 2 hours):

- State: ready, running, door unlocking, done, off
- Phases: washing, rinsing, spinning
- Time left and progress
- Programme number, temperature, spin speed
- Door open or closed (bit `08` in the sixth data byte of message `52`), door locked (bit `01` in the same byte, from the
  start until the door unlocks)
- Wash cycles, operating hours, last error code

**Not confirmed yet:**

- Programmes other than Easy care over a whole cycle
- Pause, delayed start, pre-wash and other options, a current error
- [Bluetooth proxy](features.md#bluetooth-proxy) inside the machine and [remote start](remote-start.md)

**Good to know:** "Done" lasted only 9 seconds, then the machine switched itself off, and Washery lost power about two
minutes later. A finish alert should therefore react to the change to "Done", as the
[blueprint](setup.md#adding-it-to-home-assistant-optional) does, and not check the state later.

The machine cuts the power to Washery when it is off and in its energy-saving mode. A
[blueprint](setup.md#state-sensor-that-shows-aus-off) shows "Aus" (off) in Home Assistant instead of "unavailable". For
updates, see [when the machine is off](hardware.md#when-the-machine-is-off).

### Programme numbers

They come from one machine with a German dial. The English names are translations. With the dial at off, the machine sends 0.

| Number | Name on the dial | English |
|---|---|---|
| 1 | Baumwolle | Cotton |
| 2 | Baumwolle Eco | Cotton Eco |
| 3 | Pflegeleicht | Easy care |
| 4 | Leicht bügeln | Easy iron |
| 5 | Feinwäsche | Delicates |
| 6 | Wolle / Seide | Wool / silk |
| 7 | Daunen | Down |
| 8 | Pumpen / Schleudern | Drain / spin |
| 9 | Spülen | Rinse |
| 10 | Anti Allergie | Anti-allergy |
| 11 | Jeans | Jeans |
| 12 | Sportwäsche | Sportswear |
| 13 | Baumwolle 20 Grad | Cotton 20 °C |
| 14 | 20 Minuten - 3KG | 20 minutes, 3 kg |

To enter them all at once, put this line into the entity "Programmnamen" in Home Assistant:

```
1=Baumwolle;2=Baumwolle Eco;3=Pflegeleicht;4=Leicht bügeln;5=Feinwäsche;6=Wolle / Seide;7=Daunen;8=Pumpen / Schleudern;9=Spülen;10=Anti Allergie;11=Jeans;12=Sportwäsche;13=Baumwolle 20 Grad;14=20 Minuten - 3KG
```

## Your machine

Does Washery work with another model, or not? Please [open an issue](https://github.com/mikehr03/washery/issues) with the
model, its PNC and what you see. A recording from the "Bus" page ("Save as file") helps, see
[adding a model](protocols.md#adding-a-model-or-protocol).

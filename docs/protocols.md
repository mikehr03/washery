# Protocols and boards

[Deutsch](de/protokolle.md)

The interface, setup and Home Assistant are the same for all machines. The protocol and the ESP can be swapped.

| Manufacturer | Bus | State |
|---|---|---|
| AEG, Electrolux, Zanussi | MACS | works on an [AEG L6FB4047EP](tested-machines.md), other models untested |
| Bosch, Siemens, Neff, Constructa | D-Bus-2 | tested with reconstructed messages, never on a machine |

Washing machines only. Dryers and dishwashers partly use the same addresses on the D-Bus with a different meaning. The values
would look plausible and be wrong.

## Choosing the manufacturer

- **Ready-made firmware:** the setup in the hotspot asks for it.
- **ESPHome Builder:** `protokoll` in `washery.yaml`, the default is `macs`.
- **Changing it later:** on the web page under System, or in Home Assistant with "Busprotokoll". This choice takes precedence
  over the default. All current values are cleared. The programme names stay, please check them afterwards.

## Protection against mistakes

- **Listening only:** the firmware has no transmit pin. This applies to both protocols.
- **No choice, no values:** Washery listens, reports the protocol it detects and evaluates nothing.
- **A wrong choice is noticed:** if bytes arrive for a minute without a valid message, Washery tries the other settings one
  after the other. If it detects a different protocol, the web page and the device status say so. There are no values then.
  It never switches by itself.
- **Checksum:** only messages that pass it are evaluated. After three valid messages the machine counts as detected and the
  setting stays fixed.
- **Unknown model:** if the messages are valid but their meaning is unknown, Washery says so instead of guessing values.
- **Confirming the wiring:** the setup shows contacts and voltages and only continues after you confirm them.
- **Remote start:** exists only for MACS and only as a separate file. It does not send until the machine is detected.

"Bus detection" (in Home Assistant "Buserkennung", with German values) shows the state:

| Web interface | Home Assistant | Meaning |
|---|---|---|
| Matches | Passt | selected protocol confirmed |
| Matches, but model unknown | Passt, aber Modell unbekannt | readable, but no message with a known meaning |
| Does not match, detected: … | Passt nicht, erkannt: … | wrong manufacturer selected |
| Not selected, detected: … | Nicht gewählt, erkannt: … | choice still missing |
| Nothing readable | Nichts Lesbares | disturbed line, wrong contact or different protocol |
| Waiting for data | Warte auf Daten | nothing or almost nothing arrives |

## Values on the D-Bus

Depending on their year, the machines use one of two address ranges. Washery reads both. Only what is the same in the
recordings of several models has been adopted.

| Value | Range 11/21 | Range 14/26/2A |
|---|---|---|
| State | `11.1001`, `21.1003` | `26.1101` |
| Phase | `21.1003` | `26.1020` |
| Time left | `21.1002`, Washery counts in between | `2A.1600` |
| Door | `21.1000` | `26.1200` |
| Programme number | `11.1006` | `14.1005` |
| Spin speed | `11.1006` | `14.1006` |
| Temperature | `11.1006`, only 20 to 70 °C | no, the models contradict each other |
| Pre-wash, easy iron | `11.1006` | `14.1007` |

Washery does not read error codes, wash cycles, operating hours and delayed start here. Machines with entirely different
addresses, for example the WM14E3A0, are reported as an unknown model.

## Boards

| Board | Chip | Bus on | State |
|---|---|---|---|
| XIAO ESP32-C5 | ESP32-C5 | GPIO10 (D10) | runs in an AEG L6FB4047EP |
| XIAO ESP32-C6 | ESP32-C6 | GPIO18 (D10) | untested |
| XIAO ESP32-C3 | ESP32-C3 | GPIO10 (D10) | untested |
| XIAO ESP32-S3 | ESP32-S3 | GPIO9 (D10) | untested |
| [BSH-Board](https://github.com/Bouni/BSH-Board) | ESP32-C6 | GPIO4 | untested, for D-Bus |
| [BaSHi](https://github.com/kiu/BaSHi) with C3, C6 or S3 Super Mini | depends on the module | GPIO10, GPIO3 or GPIO4 | untested, for D-Bus |

- **Web flasher and releases:** choose the board or take the matching file.
- **ESPHome Builder:** enter the values `platine_name`, `platine`, `chip`, `flash` and `bus_pin` from
  [`firmware/platinen.json`](../firmware/platinen.json) at the top of `washery.yaml`.
- **Other ESP32:** adjust the same five values. It needs Bluetooth and at least 4 MB of flash.
- Only the ESP32-C5 supports 5 GHz Wi-Fi.
- The printed [enclosure](../gehaeuse/README.md) only fits the XIAO ESP32-C5.

## Adding a model or protocol

1. On the "Bus" page, listen to a whole wash cycle and use "Save as file". Note what the machine showed and when.
2. New meanings go into `firmware/washery.yaml`, in `macs_auswerten` or `dbus_auswerten`. Another protocol also needs an
   entry in `bus_einstellen`, a frame check and the choice in both web pages.
3. All protocols fill the same entities (`zustand`, `phase`, `restzeit` and so on), so the interface works without changes.
4. Add a case to `tests/test_auswertung.py` for every new message.
5. Add the model, its programme numbers and what is confirmed to [tested machines](tested-machines.md).

## Sources

The meaning of the D-Bus messages was worked out by the contributors of
[hn/bsh-home-appliances](https://github.com/hn/bsh-home-appliances).
[bsh-dbus-adapter](https://github.com/bruestel/bsh-dbus-adapter) compared them by address range. Both projects are licensed
under GPL-3.0. Washery has not copied any lines from them, but the mapping of addresses, codes and bits comes from these
sources. The MACS evaluation builds on code from
[aeg-dryer-macs-esphome](https://github.com/Olaf-laboratory/aeg-dryer-macs-esphome) (MIT). The meaning of the bytes comes from
[esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs), which states no license. No code was taken
from there. The details are in the [third-party notices](../THIRD-PARTY-NOTICES.md).

Washery itself is licensed under [GPL-3.0](../LICENSE). If you adopt code or recordings from a GPL-3.0 project, leave the
copyright notice in the file and add the origin to the notices. Do not copy anything from projects without a license. If you
want to read many Bosch or Siemens appliances, bsh-dbus-adapter is the better choice.

<div align="center">

<img src="docs/assets/banner-en.png" alt="Washery by Mike Ehrenberg: washing machine for Home Assistant" width="100%">

**Reads what your washing machine is doing and shows it in the browser and in Home Assistant.**
**Runs locally, no cloud.**

[![CI](https://github.com/mikehr03/washery/actions/workflows/ci.yml/badge.svg)](https://github.com/mikehr03/washery/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/mikehr03/washery)](https://github.com/mikehr03/washery/releases)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
[![Enclosure: CC BY-NC-SA 4.0](https://img.shields.io/badge/enclosure-CC%20BY--NC--SA%204.0-lightgrey)](gehaeuse/LICENSE)
[![ESPHome](https://img.shields.io/badge/ESPHome-2026.12-14b8a6)](https://esphome.io)

[Install in the browser](https://mikehr03.github.io/washery/) · [Quick start](#-quick-start) · [Documentation](#-documentation) · [Enclosure](gehaeuse/README.md) · [Changelog](CHANGELOG.md) · [Deutsch](README.de.md)

</div>

---

> [!WARNING]
> **Danger to life.** The electronics inside a washing machine are not isolated from the mains, and
> that includes the 5 V side and GND. Pull the mains plug before you touch anything. Never connect USB
> while the board is wired to the machine. You build this at your own risk.

> [!NOTE]
> **Beta.** Washery runs in one real machine so far, an [AEG L6FB4047EP](docs/tested-machines.md). Other AEG, Electrolux and
> Zanussi models may differ. Support for Bosch and Siemens is **completely untested** on hardware.
> [What is confirmed and what is not](docs/tested-machines.md)

A small ESP32 board sits behind the control panel and listens to the data line between the panel and the main board:
MACS on AEG and Electrolux, D-Bus on Bosch and Siemens. The wiring for AEG and Electrolux:

```
Washing machine                 XIAO ESP32-C5
control panel ◄── MACS ──► main board
                   │
                   └── 4.7k / 10k  ──► D10 ──┬──► own web interface
                                             └──► Home Assistant
```

## ✨ Features

- **[Laundry](docs/features.md#readings)**: state, phase, time left, finish time, progress, programme, temperature,
  spin speed, door and options.
- **Machine**: wash cycles, operating hours, current and last error code with a plain explanation.
- **[Two protocols, one interface](docs/protocols.md)**: choose the manufacturer during setup. If the choice does not match
  what the machine sends, Washery says so and shows no values.
- **Live bus monitor** with sender, receiver and type of every message, useful for adding new models.
- **[Finish alert](docs/setup.md#adding-it-to-home-assistant-optional)** with a reminder, as a Home Assistant
  blueprint. A second blueprint [shows "off" instead of "unavailable"](docs/setup.md#state-sensor-that-shows-aus-off).
- **[Installation in the browser](#three-ways-to-install)** over USB, no other software needed.
- **[Guided setup](docs/setup.md#first-setup-in-the-hotspot)** on your phone, step by step, without internet or an
  app.
- **[Own web interface](docs/features.md#web-interface)** in English and German, with login. No internet needed.
- **[Updates over Wi-Fi](docs/features.md#firmware-update)**, because USB is off limits inside the machine.
- **[Bluetooth proxy](docs/features.md#bluetooth-proxy)** for Home Assistant. Off by default.
- **[Works without Home Assistant](docs/features.md#without-home-assistant)**.
- **[Remote start](docs/remote-start.md)** as a separate, untested experiment with its own circuit. The normal firmware only
  listens and never sends.

The setup, the web interface and the documentation are in English and German. The entity names in Home Assistant are in German.

![Web interface: laundry, machine, bus and system](docs/assets/screenshots/weboberflaeche-en.webp)

*The web interface, shown with made-up values.*

## Machines

| Manufacturer | Bus | State |
|---|---|---|
| AEG, Electrolux, Zanussi with an EWX controller | MACS | **works on an [AEG L6FB4047EP](docs/tested-machines.md)**, other models untested |
| Bosch, Siemens, Neff, Constructa | D-Bus | tested with reconstructed messages, **never on a machine** |

Washing machines only. Dryers and dishwashers reuse the same messages with a different meaning. Bosch and Siemens need an
adapter board, see [hardware](docs/hardware.md#bosch-and-siemens). For other Bosch or Siemens appliances, use
[bsh-dbus-adapter](https://github.com/bruestel/bsh-dbus-adapter).

**Boards:** XIAO ESP32-C5 (runs in the machine), and untested XIAO ESP32-C6, C3 and S3, BSH-Board and BaSHi. See
[protocols and boards](docs/protocols.md#boards).

## 🚀 Quick start

1. Read the [safety notes](docs/hardware.md), get the parts and wire them up.
2. Print the two parts of the [enclosure](gehaeuse/README.md).
3. Install the firmware over USB **at your desk** in one of the [three ways](#three-ways-to-install) below.
4. Connect your phone to the hotspot `Washery` (password `washery-start`) and follow the
   [guided setup](docs/setup.md#first-setup-in-the-hotspot): manufacturer, Wi-Fi and your own web password.
5. If you like, add the discovered device in Home Assistant, best right after the setup.
6. Unplug USB, pull the mains plug of the machine and [connect the board](docs/hardware.md#circuit).

### Three ways to install

| | Web flasher | ESPHome Web | ESPHome Builder |
|---|---|---|---|
| **Best for** | most people | flashing a file you downloaded | changing the configuration |
| **You need** | Chrome, Edge or a current Firefox on a computer | Chrome or Edge on a computer | ESPHome, for example in Home Assistant |
| **How** | [Open the web flasher](https://mikehr03.github.io/washery/), choose your board and click "Install via USB" | Download `washery-….factory.bin` for your board from the [latest release](https://github.com/mikehr03/washery/releases/latest) and install it at [web.esphome.io](https://web.esphome.io) | Use [`firmware/washery.yaml`](firmware/washery.yaml), see [Installation](docs/setup.md#way-3-esphome-builder) |
| **Updates** | over Wi-Fi in the web interface | over Wi-Fi in the web interface | over Wi-Fi from ESPHome |
| **Key for Home Assistant** | assigned by Home Assistant when you add it | the same | your own `washery_api_key` |
| **Address** | `http://washery-xxxxxx.local/` | the same | `http://washery.local/` |

`xxxxxx` stands for the last digits of the MAC address. The setup shows you the full address.

![Guided setup: welcome, Wi-Fi, web password and done](docs/assets/screenshots/einrichtung-en.webp)

*The guided setup, shown with sample values. Not pictured: manufacturer, wiring check, Home Assistant and the final check.*

- **Hotspot:** it opens right away as long as no Wi-Fi is set up, later after 90 seconds without a connection. The address
  there is `http://192.168.4.1`.
- **Login:** user `admin` with the web password you chose during setup. If you skipped that step, it is the value of
  `web_werkspasswort` in `firmware/washery.yaml`.

To look around without a device, download the previews of the [web interface](docs/demo/index.html) and the
[setup](docs/demo/einrichtung.html) and open them in a browser.

## 📚 Documentation

| Build | Use | Connect |
|---|---|---|
| [Hardware, wiring and photos](docs/hardware.md) | [Functions and logic](docs/features.md) | [Blueprint: finish alert](homeassistant/blueprints/fertig-meldung.yaml), [state sensor](homeassistant/blueprints/zustand.yaml) |
| [Enclosure and soldering plan](gehaeuse/README.md) | [Programme names](docs/features.md#programme-names) | [Example automations](homeassistant/automationen.yaml) |
| [Installation and setup](docs/setup.md) | [Web interface](docs/features.md#web-interface) | [Bluetooth proxy](docs/features.md#bluetooth-proxy) |
| [Protocols and boards](docs/protocols.md) | [All options](firmware/washery.yaml) | |
| [Tested machines](docs/tested-machines.md), [photos and readings of an AEG L6FB4047EP](docs/hardware.md#example-aeg-l6fb4047ep) | [Remote start](docs/remote-start.md) | [Logo and banner](docs/assets/README.md) |

## ⚠️ Good to know

- The factory web password and the hotspot password are public, they are in this repository. Set your own web password
  during setup. The web interface uses plain HTTP, so keep it on your internal network.
- Wi-Fi and Bluetooth share one radio. If the Wi-Fi signal is weak, leave the Bluetooth proxy off.
- With the ready-made firmware, Home Assistant assigns the key when you add the device. Until then, anyone in your home
  network could add it, so do it right after the setup.

## Development

The web page lives in `firmware/web/`. After a change run `python3 firmware/web/einbauen.py`, which puts it into
`washery.yaml` and rebuilds the preview. Checks: `python3 tests/check_repo.py` and `python3 tests/test_auswertung.py`.

## Credits

- [esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs) for the meaning of the bytes on EWX controllers
- [aeg-dryer-macs-esphome](https://github.com/Olaf-laboratory/aeg-dryer-macs-esphome) (MIT) for reading the same bus on a dryer. Washery's MACS part is adapted from it
- [bsh-home-appliances](https://github.com/hn/bsh-home-appliances) by Hajo Noerenberg and contributors (GPL-3.0) for the D-Bus protocol and the meaning of its messages
- [bsh-dbus-adapter](https://github.com/bruestel/bsh-dbus-adapter) (GPL-3.0) for comparing the address families and for the idea of a live bus monitor
- [Sensery](https://github.com/mikehr03/sensery) for the design
- Icons: [Material Design Icons](https://pictogrammers.com/library/mdi/) (Apache 2.0)

Washery is an independent hobby project and not connected to any manufacturer.

## 📄 License

- **Enclosure** (everything in `gehaeuse/`): [CC BY-NC-SA 4.0](gehaeuse/LICENSE). Remixes are welcome if you credit Mike
  Ehrenberg and share them under the same license. Selling is not allowed.
- **Everything else**: Copyright (C) 2026 Mike Ehrenberg, [GNU General Public License, version 3](LICENSE) only
  (`GPL-3.0-only`), without any warranty. If you pass on Washery or a changed version, pass on the source under the same
  license. Parts from other projects: [third-party notices](THIRD-PARTY-NOTICES.md).
- **Finished firmware** (`.bin` files): GPL-3.0 as a whole, including the ESPHome runtime. Where to find the source:
  [third-party notices](THIRD-PARTY-NOTICES.md#source-of-a-finished-firmware).

---

<div align="center">

<img src="docs/assets/me-logo.png" width="40" alt="ME"><br>
<sub>Made by <b>Mike Ehrenberg</b> · <a href="https://github.com/mikehr03">github.com/mikehr03</a> · <a href="LICENSE">GPL-3.0</a></sub>

</div>

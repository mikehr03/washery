# Functions and logic

[Deutsch](de/funktionen.md)

The names below are those of the English web interface. The entities in Home Assistant have German names.

## Readings

Which message carries which value depends on the manufacturer. For AEG and Electrolux (MACS):

| Value | Source |
|---|---|
| State, phase, door, lock | message `52` from the main board |
| Programme, temperature, spin speed, options | message `50` |
| Time left, starts in, operating hours, wash cycles | message `56` |
| Error code, last error code | message `57` |

- **Progress** is calculated from the time left and only appears if the ESP has heard the start of the cycle.
- **Done around** is now plus the time left. The machine corrects the time left along the way.
- **Bus connected** switches off when no valid message arrives for 30 seconds.

The meaning of the bytes comes from [esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs). Which
values are confirmed on a real machine is listed under [tested machines](tested-machines.md). Depending on the model, "door open" is bit `02` or bit `08` of message `52`
(`08` observed on an AEG L6FB4047EP). Washery treats either as open. Bosch and Siemens: [values on the D-Bus](protocols.md#values-on-the-d-bus).

## Programme names

The machine only sends numbers, and they differ from model to model.

1. Open the "Machine" page and turn the programme dial slowly through all positions. Every number read appears in the list.
2. Enter the names next to them and tap "Save to device". They then apply everywhere, including Home Assistant, and survive
   restarts and updates. There is room for about 250 characters in total.

In Home Assistant you can also write them into the entity "Programmnamen", as `1=Name;2=Name`. If the format is wrong, the
old names stay and the "Device status" says so.

The numbers of the AEG L6FB4047EP are listed under [tested machines](tested-machines.md#programme-numbers).

## Web interface

The page comes entirely from the device and loads nothing from the internet.

| Page | Content |
|---|---|
| Laundry | state, phase, time left, done around, programme, temperature, spin speed, door, options |
| Machine | wash cycles, operating hours, error codes with explanation, programme names |
| Bus | connection, messages per minute, live monitor, history |
| System | device status, manufacturer, Bluetooth proxy, web password, firmware update, restart, all readings, log |

- **Actions** such as restart or update ask before they run.
- **English and German:** switch at the top right, the default is the language of the browser. Only the display is
  translated, the entities in Home Assistant keep their German names.
- **Live monitor** and history begin when you open the page. "Save as file" stores the raw data, for example to examine a
  new model.
- **Economical:** the device only sends live data while the page is open and visible.
- **Preview without a device:** [web interface](demo/index.html) and [setup](demo/einrichtung.html) with made-up values.
  GitHub only shows the source there, so download the files and open them in a browser.
- **Raw data in Home Assistant:** the entities "Zustand Rohdaten" and "Einstellungen Rohdaten" are disabled by default,
  because they change every few seconds during a wash.
- **Customising:** the sources are `firmware/web/index.html` and `firmware/web/einrichtung.html`, the English texts are in
  `EN` and `MUSTER` in each file. Afterwards run `python3 firmware/web/einbauen.py`. Icons: Material Design Icons
  (Apache 2.0).

## Web interface password

- **Change it:** enter a new password of 8 to 63 characters under System at "Web password", or in Home Assistant. It applies
  at once and survives restarts and updates. The user is always `admin`.
- **Forgotten:** press "Web-Passwort zurücksetzen" in Home Assistant, then the factory password applies again.
- The web interface uses HTTP without encryption, so only enter a new password in your own network.

## Firmware update

With the ready-made firmware, select the file `washery-<version>-<board>.ota.bin` for your board from the
[latest release](https://github.com/mikehr03/washery/releases/latest) under System and install it. This only works once you
have set your own web password. If you use the ESPHome Builder, install from there over Wi-Fi. The section is then missing.

## Bluetooth proxy

With the "Bluetooth proxy" switch, Washery forwards Bluetooth devices (BLE) near it to Home Assistant, for example a
SwitchBot. Up to two active connections at the same time are possible. The proxy is off by default, and the setting survives
a restart.

Wi-Fi and Bluetooth share one radio. If the Wi-Fi is weak, the connection can get worse, so switch the proxy off. Inside the
metal case of the washing machine the range is probably smaller. Listening runs on its own part of the chip with a buffer of
more than one second and should not be disturbed. This has not been checked on real hardware yet. Below 25 kB of free memory
the device status shows a warning.

## Without Home Assistant

Reading, display and settings run entirely on the device. Without Wi-Fi it keeps reading and does not restart. After
90 seconds without Wi-Fi it opens its own hotspot, see [first setup](setup.md#first-setup-in-the-hotspot). The device does
not store a history, you need Home Assistant for that.

## Diagnostics

"Device status" sums up in plain words what is wrong and what helps (Wi-Fi, setup, manufacturer, memory, factory password),
otherwise it says "OK". The "Bus" page shows whether the machine is being read. Whether the selected manufacturer is right is
shown by ["Bus detection"](protocols.md#protection-against-mistakes).

## Remote start

A separate option that has not been tested yet, see [remote start](remote-start.md).

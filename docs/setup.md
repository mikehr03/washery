# Setup

[Deutsch](de/einrichtung.md)

Before you start: [hardware and safety](hardware.md), [enclosure](../gehaeuse/README.md).

**USB only at your desk.** Once the ESP is inside the machine, a USB cable never goes near it.

## Installing the firmware

All three ways use USB the first time. After that comes the [first setup](#first-setup-in-the-hotspot).

### Way 1: web flasher

1. Open <https://mikehr03.github.io/washery/> in Chrome, Edge or a current Firefox on a computer.
2. Choose your board, connect it over USB, click "Install via USB" and select the device. If it is not in the list, hold
   the BOOT button while plugging it in.
3. Tick "Erase device" the first time.

### Way 2: ESPHome Web

1. Download `washery-<version>-<board>.factory.bin` from the [latest release](https://github.com/mikehr03/washery/releases/latest).
2. Open <https://web.esphome.io>, connect the device and install the file.

### Way 3: ESPHome Builder

For your own changes and for updates over Wi-Fi from Home Assistant. Built with ESPHome 2026.12.2.

1. Create a device in the ESPHome Builder and paste the contents of [`washery.yaml`](../firmware/washery.yaml).
2. Create the secret from [`secrets.yaml.example`](../firmware/secrets.yaml.example) in the Builder.
3. Adjust the `substitutions` block at the top (name, hotspot, protocol). For other ESPs also the
   [board](protocols.md#boards).
4. Install over USB the first time, then over Wi-Fi (OTA).

### What is different with the ready-made firmware (ways 1 and 2)

- **Name:** it ends with the last digits of the MAC address, for example `washery-a1b2c3`. The address is then
  `http://washery-a1b2c3.local`.
- **Key:** Home Assistant assigns it when you add the device, every device gets its own. Until then the interface is open
  in your home network, so add the device right after the setup.
- **Updates:** over Wi-Fi in the [web interface](features.md#firmware-update).

## First setup in the hotspot

This works with any phone or computer, without internet and without Home Assistant. You can switch the language (English or
German) at the top right.

1. Connect to the Wi-Fi `Washery`, password `washery-start` (defaults from `hotspot_name` and `hotspot_passwort`).
2. The setup usually opens by itself. If not, open `http://192.168.4.1` in the browser.
3. Set the manufacturer, wiring, Wi-Fi and your own web password step by step. Nothing is applied until you press "Save" at
   the end.
4. The hotspot closes as soon as the connection works. Connect your own device to your home network again and open the
   address shown (`http://<device name>.local`). If that does not work, look up the IP address under the device name in your
   router. Log in with the user `admin`.

- **Manufacturer unknown:** choose "I do not know yet". Washery then only listens and reports what it detects, see
  [protocols](protocols.md).
- **Wrong Wi-Fi password:** the hotspot stays open and you can correct it there.
- **Use without Wi-Fi:** choose the item of the same name. The web interface then runs in the hotspot.
- **New router:** the hotspot opens again after 90 seconds without Wi-Fi. All settings are kept.
- **Fixed Wi-Fi settings:** only with way 3. Uncomment the lines `ssid` and `password` under `wifi` in the configuration and
  put the values into the secrets.

## Adding it to Home Assistant (optional)

Home Assistant finds Washery in your home network by itself (Settings, Devices & services). After way 3 it asks for the key
`washery_api_key`. The entity names are in German.

Finish alert: copy `homeassistant/blueprints/fertig-meldung.yaml` to `config/blueprints/automation/washery/`, reload the
automations and create an automation from it. More examples are in
[`automationen.yaml`](../homeassistant/automationen.yaml).

### State sensor that shows "Aus" (off)

Some machines cut the power to Washery when they switch off, and Home Assistant then shows "unavailable". This blueprint adds
a sensor with a proper state instead:

| Washery | Power reading of a smart plug | Sensor |
|---|---|---|
| online | any | the real state, e.g. "Läuft" (running) or "Fertig" (done) |
| online, nothing read yet | any | "Warte auf Daten" (waiting for data) |
| offline | up to 5 W, or no smart plug | "Aus" (off) |
| offline | more than 5 W | "Nicht erreichbar" (unreachable) |

1. Copy [`zustand.yaml`](../homeassistant/blueprints/zustand.yaml) to `config/blueprints/template/washery/`.
2. Home Assistant only offers template blueprints in YAML. Add this to `configuration.yaml` and adjust the entities:

   ```yaml
   template:
     - use_blueprint:
         path: washery/zustand.yaml
         input:
           zustand: sensor.washery_zustand
           leistung: sensor.waschmaschine_leistung  # smart plug in watts, optional
           schwelle: 5
       name: Waschmaschine
       unique_id: washery_zustand_mit_aus
   ```

3. Reload the template entities under Developer tools, YAML. The first time, restart Home Assistant instead.

After switching on, "Nicht erreichbar" can appear briefly until Washery is back on Wi-Fi. If you prefer a helper in the user
interface, use the template in [`homeassistant/zustand.yaml`](../homeassistant/zustand.yaml).

## First test on the machine

The "Bus" page should say "Listening to the machine". If not:

| Message | Cause |
|---|---|
| The bus is silent | machine off, wrong contact or DATA loose |
| The selected manufacturer does not match | change it under System, see [protocols](protocols.md) |
| Something arrives, but nothing readable | different protocol or disturbed line |

Always pull the mains plug before you check anything. Then enter the [programme names](features.md#programme-names).

## Securing access

The factory password of the web interface (`web_werkspasswort`) is public, so set your own during setup. Until then the
"Device status" reminds you, and updates through the web interface stay locked.

The hotspot password is public as well. Anyone in range while the hotspot is open can change the Wi-Fi of the device. Your
own `hotspot_passwort` gives more protection.

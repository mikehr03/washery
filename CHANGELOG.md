# Changelog

All notable changes to Washery.

## 0.9.0 – beta

First public version. It runs in one real machine so far, an AEG L6FB4047EP. See [tested machines](docs/tested-machines.md) for
what is confirmed. Bosch and Siemens are completely untested on hardware.

- **Firmware** for the XIAO ESP32-C5 with ESPHome: reads the MACS bus of AEG and Electrolux washing machines, listening only.
- **Two protocols**: MACS (AEG, Electrolux, Zanussi) and D-Bus (Bosch, Siemens, Neff, Constructa), chosen during setup. Washery detects a wrong choice and then shows no values.
- **More boards**: ready-made firmware for XIAO ESP32-C5, C6, C3 and S3, BSH-Board and BaSHi. Only the C5 has been tried out.
- **Installation in the browser** with the web flasher, or with a ready-made file through ESPHome Web. The configuration for the ESPHome Builder is included as well.
- **Guided setup** in the device's own hotspot: Wi-Fi, web password, with or without Home Assistant.
- **Web interface** in English and German, with login: time left, cycle, programme, options, error codes, live bus monitor and system. Works without Home Assistant and without internet.
- **Door lock** is shown for the whole wash (bit `01`, checked with one complete wash of an AEG L6FB4047EP).
- **Programme names** can be entered and saved on the device. A wrong format is rejected with a note in the device status.
- **Updates over Wi-Fi** through the web interface or the ESPHome Builder.
- **Bluetooth proxy** for Home Assistant, off by default.
- **Blueprint** for Home Assistant: alert when the laundry is done, with a reminder. No reminder if Washery loses power with the
  machine, because it cannot see the door then.
- **State blueprint** for Home Assistant: a sensor that shows "Aus" (off) instead of "unavailable" when Washery loses power together with the machine.
- **Enclosure** in two printed parts, installed in an AEG L6FB4047EP.
- **Tested machines** with the programme numbers of the AEG L6FB4047EP.
- **Hardware guide** with labelled photos, readings and the bus connector of an AEG L6FB4047EP, circuit diagrams and soldering plans.
- **Documentation** in English, with a German version of every page.
- **License**: GPL-3.0 for everything except the enclosure (CC BY-NC-SA 4.0).
- **Third-party notices** with the sources of the bus knowledge and all components of the finished firmware.
- **Weak supply**: if the machine is off and supplies too little voltage, the device sleeps and retries instead of restarting in a loop.
- **Remote start** as a separate experimental option, locked until your own start command is recorded.


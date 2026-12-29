# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
"""Vergleicht die gebaute Firmware mit THIRD-PARTY-NOTICES.md: Jede gelinkte
Bibliothek muss bekannt sein, jede Version muss stimmen.
Aufruf: python tests/check_lizenzen.py <build-ordner>"""
import re
import sys
from importlib.metadata import version
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
bau = Path(sys.argv[1])
hinweise = (ROOT / "THIRD-PARTY-NOTICES.md").read_text()
zeilen = [zeile for zeile in hinweise.splitlines() if zeile.startswith("| ")]
fehler = []

# Pakete aus dependencies.lock und ihr Name in der Liste
PAKETE = {
    "idf": "ESP-IDF",
    "bblanchon/arduinojson": "ArduinoJson",
    "esphome/libsodium": "libsodium",
    "esphome/noise-c": "noise-c",
    "espressif/mdns": "mDNS",
    "zorxx/multipart-parser": "multipart-parser",
}
# Gelinkte Bibliotheken mit fremdem Code und ihr Name in der Liste
FREMD = {
    "src": "ESPHome",
    "esphome__libsodium": "libsodium",
    "esphome__noise-c": "noise-c",
    "espressif__mdns": "mDNS",
    "zorxx__multipart-parser": "multipart-parser",
    "bt": "TinyCrypt",
    "freertos": "FreeRTOS",
    "http_parser": "http_parser",
    "lwip": "lwIP",
    "mbedtls": "Mbed TLS",
    "wpa_supplicant": "wpa_supplicant",
}
# Teile von ESP-IDF selbst, dazu alles mit esp_ am Anfang
IDF = set(
    "app_update bootloader_support cxx efuse hal heap log main nvs_flash nvs_sec_provider"
    " pthread riscv soc spi_flash vfs xtensa".split()
)
# Fertige Bibliotheken von Espressif und aus dem Compiler: Teil des Pfads
FERTIG = {
    "/components/bt/controller/": "precompiled",
    "/components/esp_coex/lib/": "precompiled",
    "/components/esp_phy/lib/": "precompiled",
    "/components/esp_wifi/lib/": "precompiled",
    "/components/xtensa/": "Xtensa HAL",
    "/libstdc++.a": "libstdc++",
    "/libgcc.a": "libgcc",
}


def zeile_mit(name):
    treffer = [zeile for zeile in zeilen if name in zeile.split("|")[1]]
    if not treffer:
        fehler.append(f"Fehlt in THIRD-PARTY-NOTICES.md: {name}")
    return treffer[0] if treffer else ""


def pruefe_version(name, soll):
    zeile = zeile_mit(name)
    if zeile and soll not in zeile.split("|")[2].split():
        fehler.append(f"{name}: gebaut mit {soll}, in der Liste steht{zeile.split('|')[2]}")


def gelinkt(datei):
    """Alle Bibliotheken, aus denen wirklich etwas in der Firmware landet."""
    text = datei.read_text(errors="replace")
    text = text[text.index("Linker script and memory map") :]
    ergebnis = set()
    # Adresse, Größe, Bibliothek(Objekt). Debug-Angaben haben die Adresse 0.
    for adresse, groesse, pfad in re.findall(r"0x([0-9a-f]+)\s+0x([0-9a-f]+)\s+(\S+\.a)\(\S+\)\s*$", text, re.M):
        if int(adresse, 16) and int(groesse, 16):
            ergebnis.add(pfad)
    return ergebnis


pruefe_version("ESPHome", version("esphome"))
for name, paket in yaml.safe_load((bau / "dependencies.lock").read_text())["dependencies"].items():
    if name not in PAKETE:
        fehler.append(f"Neues Paket, Lizenz prüfen und in die Liste aufnehmen: {name} {paket['version']}")
    elif paket["version"] == "*":  # von ESPHome geladen, Version steht nur dort
        quelle = Path(bau, paket["source"]["path"], "library.properties").read_text()
        pruefe_version(PAKETE[name], re.search(r"^version=(\S+)", quelle, re.M)[1])
    else:
        pruefe_version(PAKETE[name], paket["version"])

bibliotheken = set()
for karte in bau.glob("build/**/*.map"):
    bibliotheken |= gelinkt(karte)
if not any(pfad.startswith("esp-idf/src/") for pfad in bibliotheken):
    fehler.append("Keine Liste der gelinkten Bibliotheken gefunden")
for pfad in sorted(bibliotheken):
    if pfad.startswith("esp-idf/"):
        teil = pfad.split("/")[1]
        if teil in FREMD:
            zeile_mit(FREMD[teil])
        elif teil not in IDF and not teil.startswith("esp_"):
            fehler.append(f"Neue Bibliothek, Lizenz prüfen und in die Liste aufnehmen: {pfad}")
    elif "/picolibc/" in pfad and pfad.endswith("/libc.a"):
        zeile_mit("Picolibc")
    else:
        treffer = [name for stueck, name in FERTIG.items() if stueck in pfad]
        if treffer:
            zeile_mit(treffer[0])
        else:
            fehler.append(f"Neue Bibliothek, Lizenz prüfen und in die Liste aufnehmen: {pfad}")

# Jeder Text in licenses/ gehört zu einem Eintrag
for text in sorted((ROOT / "licenses").iterdir()):
    if f"licenses/{text.name})" not in hinweise:
        fehler.append(f"licenses/{text.name} kommt in THIRD-PARTY-NOTICES.md nicht vor")

print(f"{len(bibliotheken)} gelinkte Bibliotheken geprüft.")
print("\n".join(fehler) or "Lizenzliste vollständig.")
sys.exit(bool(fehler))

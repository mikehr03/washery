# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
"""Prüft die fertige Firmware: passt in den Programmspeicher, überschreibt die
gespeicherten Einstellungen nicht und enthält den Platzhalter-Schlüssel nicht.
Aufruf: python tests/check_firmware.py <firmware.factory.bin> <schlüssel>"""
import base64
import struct
import sys

daten = open(sys.argv[1], "rb").read()
schluessel = sys.argv[2]
fehler = []

# Partitionstabelle bei 0x8000, Einträge zu 32 Byte
teile = {}
for i in range(0x8000, 0x8C00, 32):
    magie, art, unterart, start, groesse, name = struct.unpack("<HBBII16s", daten[i : i + 28])
    if magie != 0x50AA:
        break
    teile[name.rstrip(b"\0").decode()] = (art, unterart, start, groesse)
print({n: f"{s:#x}+{g:#x}" for n, (_, _, s, g) in teile.items()})

nvs = [(s, g) for a, u, s, g in teile.values() if a == 1 and u == 2]
apps = sorted((s, g) for a, _, s, g in teile.values() if a == 0)
if not nvs or not apps:
    fehler.append("Partitionstabelle unvollständig")
else:
    if any(s < len(daten) for s, _ in nvs):
        fehler.append("Ein Update würde die gespeicherten Einstellungen überschreiben")
    start, groesse = apps[0]
    print(f"Programmspeicher: {(len(daten) - start) / groesse:.1%} belegt")
    if len(daten) > start + groesse:
        fehler.append("Firmware ist zu groß")
if schluessel.encode() in daten or base64.b64decode(schluessel) in daten:
    fehler.append("Der Schlüssel steckt in der Firmware")

print("\n".join(fehler) or "Firmware in Ordnung.")
sys.exit(bool(fehler))

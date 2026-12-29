#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
"""Baut die beiden Seiten in washery.yaml ein und erzeugt die Vorschau.

web/index.html       Weboberfläche, Text zwischen R"seite( und )seite"
web/einrichtung.html Einrichtung im Hotspot, Text zwischen R"einr( und )einr"
web/sprache.js       Umschalten auf Englisch, kommt in beide Seiten. Die Seiten sind
                     deutsch geschrieben, die Übersetzungen stehen dort in EN und
                     MUSTER (auch für Texte, die die Firmware schickt).
web/demo.js, web/demo-einrichtung.js
                     Erfundene Werte, nur für die Vorschau. Kommen nie in die Firmware.

Aufruf: python3 firmware/web/einbauen.py [--pruefen]
--pruefen ändert nichts und meldet einen Fehler, wenn etwas nicht eingebaut ist.
"""
import re
import sys
from pathlib import Path

ordner = Path(__file__).parent
wurzel = ordner.parent.parent
lies = lambda pfad: pfad.read_text(encoding="utf-8")
start = lies(ordner / "index.html")
# Das Logo steht nur in index.html.
logo = re.search(r'<svg class="zeichen".*?</svg>\s*<svg class="wort".*?</svg>', start, re.S).group()
seiten = {
    "seite": ("index.html", "demo.js", start),
    "einr": ("einrichtung.html", "demo-einrichtung.js", lies(ordner / "einrichtung.html").replace("[[logo]]", logo)),
}
ziel = wurzel / "firmware" / "washery.yaml"
yaml = lies(ziel)
dateien = {}
for marke, (name, demo, seite) in seiten.items():
    seite = seite.replace("[[sprache]]", lies(ordner / "sprache.js"))
    zeilen = [z.strip() for z in seite.splitlines() if z.strip()]
    # ESPHome verarbeitet den Text der Lambda vor dem Kompilieren.
    for muster, grund in {
        r"//": "ESPHome entfernt // als Kommentar",
        r"/\*": "ESPHome entfernt /* */ als Kommentar",
        r"\$": "$ gilt in ESPHome als Platzhalter",
        r"\bid\(": "id(...) ersetzt ESPHome durch eine Komponente",
        rf"\){marke}\"": "beendet den C++-Text",
    }.items():
        for zeile in zeilen:
            if re.search(muster, zeile):
                sys.exit(f"Nicht erlaubt ({grund}): {zeile[:120]}")
    teile = re.compile(rf'(?<=R"{marke}\()(.*?)(?=\){marke}";)', re.S)
    if len(teile.findall(yaml)) != 1:
        sys.exit(f'Stelle R"{marke}(...) nicht gefunden')
    neu = ("\n" + " " * 12).join(zeilen)
    yaml = teile.sub(lambda _: neu, yaml)
    skript = '<script>\n"use strict";'
    dateien[wurzel / "docs" / "demo" / name] = seite.replace(skript, "<script>\n" + lies(ordner / demo) + "</script>\n" + skript, 1)
    print(f"{name}: {len(chr(10).join(zeilen).encode()) / 1024:.0f} kB")
dateien[ziel] = yaml

if "--pruefen" in sys.argv:
    alt = [str(p.relative_to(wurzel)) for p, t in dateien.items() if not p.exists() or lies(p) != t]
    if alt:
        sys.exit("Nicht aktuell, bitte firmware/web/einbauen.py ausführen: " + ", ".join(alt))
else:
    for pfad, inhalt in dateien.items():
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")

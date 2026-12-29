#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
# Baut die fertige Firmware für eine Platine aus platinen.json:
# firmware/bauen.sh <id> [config|compile] [version]
set -euo pipefail
cd "$(dirname "$0")"
mapfile -t werte < <(python3 - "$1" <<'PY'
import json, sys
for p in json.load(open("platinen.json", encoding="utf-8")):
    if p["id"] == sys.argv[1]:
        for k in ("platine_name", "chip", "platine", "flash", "bus_pin"):
            print("-s", k, p[k], sep="\n")
        break
else:
    sys.exit("Unbekannte Platine: " + sys.argv[1])
PY
)
[ ${#werte[@]} -gt 0 ]
esphome "${werte[@]}" -s version "${3:-0.0.0}" "${2:-compile}" washery.factory.yaml

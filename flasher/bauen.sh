#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
# Baut die Seite des Web-Flashers: flasher/bauen.sh <ordner mit den .factory.bin> <version> <zielordner>
set -euo pipefail
quelle=$1 version=$2 ziel=$3
wurzel=$(cd "$(dirname "$0")/.." && pwd)
tools=10.5.2  # Version von ESP Web Tools

mkdir -p "$ziel/esp-web-tools"
cp "$wurzel/flasher/index.html" "$wurzel/docs/assets/icon.svg" "$wurzel/docs/assets/logo-dark.svg" "$ziel/"

# ESP Web Tools selbst ausliefern, damit die Seite nichts von fremden Servern lädt.
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
(cd "$temp" && npm pack --silent "esp-web-tools@$tools" > /dev/null && tar xzf ./*.tgz)
cp -r "$temp/package/dist/web/." "$temp/package/LICENSE" "$ziel/esp-web-tools/"

# Lizenzen der Firmware mit ausliefern
cp -r "$wurzel/LICENSE" "$wurzel/THIRD-PARTY-NOTICES.md" "$wurzel/licenses" "$ziel/"

# Ein Manifest je Platine, für die es eine Firmware gibt.
# Ohne Improv: Das WLAN wird danach im Hotspot eingerichtet.
python3 - "$quelle" "$version" "$ziel" "$wurzel/firmware/platinen.json" <<'PY'
import json, shutil, sys
from pathlib import Path

quelle, version, ziel, liste = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
platinen = []
for p in json.loads(liste.read_text(encoding="utf-8")):
    datei = quelle / f"washery-{version}-{p['id']}.factory.bin"
    if not datei.exists():
        continue
    shutil.copy(datei, ziel)
    manifest = {
        "name": "Washery",
        "version": version,
        "new_install_prompt_erase": True,
        "new_install_improv_wait_time": 0,
        "builds": [{"chipFamily": p["chipFamily"], "parts": [{"path": datei.name, "offset": 0}]}],
    }
    (ziel / f"manifest-{p['id']}.json").write_text(json.dumps(manifest, indent=2))
    platinen.append({"id": p["id"], "name": p["platine_name"], "pin": p["bus_pin"]})
if not platinen:
    sys.exit("Keine Firmware gefunden in " + str(quelle))
(ziel / "platinen.json").write_text(json.dumps({"version": version, "platinen": platinen}, ensure_ascii=False, indent=2))
PY

# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
"""Prüft das Repo: YAML lesbar, Links und Anker gültig, keine Zugangsdaten
eingecheckt, keine Kameradaten in Bildern, kein Sendepin außer beim Fernstart. Aufruf: python tests/check_repo.py"""
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
fehler = []


class Loader(yaml.SafeLoader):
    """Kennt die eigenen Tags von ESPHome und Home Assistant (!secret, !input ...)."""


Loader.add_multi_constructor("!", lambda loader, suffix, node: str(node.value))


def dateien():
    ausgabe = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    return [ROOT / zeile for zeile in ausgabe.splitlines() if (ROOT / zeile).is_file()]


def anker(datei):
    text = re.sub(r"```.*?```", "", datei.read_text(), flags=re.S)
    ergebnis = set()
    for titel in re.findall(r"^#+ (.*)$", text, re.M):
        ergebnis.add(re.sub(r"[^\w\- ]", "", titel.strip().lower()).replace(" ", "-"))
    return ergebnis


def pruefe_yaml(datei):
    try:
        list(yaml.load_all(datei.read_text(), Loader))
    except yaml.YAMLError as err:
        fehler.append(f"{datei.relative_to(ROOT)}: {err}")


def pruefe_links(datei):
    text = re.sub(r"<!--.*?-->", "", datei.read_text(), flags=re.S)
    for a, b in re.findall(r"\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"", text):
        link = a or b
        if re.match(r"[a-z]+:", link):
            continue
        pfad, _, ziel = link.partition("#")
        datei_ziel = (datei.parent / pfad).resolve() if pfad else datei
        if not datei_ziel.exists():
            fehler.append(f"{datei.relative_to(ROOT)}: Datei fehlt: {link}")
        elif ziel and datei_ziel.suffix == ".md" and ziel not in anker(datei_ziel):
            fehler.append(f"{datei.relative_to(ROOT)}: Abschnitt fehlt: {link}")


def pruefe_geheimnisse(datei):
    if datei.name == "secrets.yaml":
        fehler.append(f"{datei.relative_to(ROOT)}: darf nicht ins Repo")
    # 32 Byte Base64 = ESPHome-API-Schlüssel
    if re.search(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{43}=(?![A-Za-z0-9+/=])", datei.read_text(errors="ignore")):
        fehler.append(f"{datei.relative_to(ROOT)}: sieht nach einem API-Schlüssel aus")


def pruefe_bild(datei):
    # Kameradaten können den Standort enthalten
    if re.search(rb"Exif\0\0|EXIF[\0-\xff]{4}(II|MM)|eXIf(II|MM)|http://ns\.adobe\.com/xap", datei.read_bytes()):
        fehler.append(f"{datei.relative_to(ROOT)}: enthält Kameradaten, vorher entfernen")


for datei in dateien():
    if datei.suffix in {".yaml", ".yml", ".example"}:
        pruefe_yaml(datei)
    if datei.suffix == ".md":
        pruefe_links(datei)
    if datei.suffix in {".jpg", ".jpeg", ".png", ".webp"}:
        pruefe_bild(datei)
    else:
        pruefe_geheimnisse(datei)
    # Auf den Bus der Maschine darf nur die getrennte Option Fernstart schreiben.
    if datei.suffix == ".yaml" and datei.name != "washery.fernstart.yaml" and re.search(r"^\s*tx_pin:|uart\.write|\bwrite_(byte|array|str)\(", datei.read_text(), re.M):
        fehler.append(f"{datei.relative_to(ROOT)}: sendet auf den Bus")

# Die Webseite zeigt die Version aus washery.yaml an.
neueste = re.search(r"^## (\S+)", (ROOT / "CHANGELOG.md").read_text(), re.M).group(1)
if not re.search(rf'^  version: "{re.escape(neueste)}"', (ROOT / "firmware/washery.yaml").read_text(), re.M):
    fehler.append(f"firmware/washery.yaml: version ist nicht {neueste} wie im CHANGELOG")

print("\n".join(fehler) or "Alles in Ordnung.")
sys.exit(bool(fehler))

# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Mike Ehrenberg
"""Prüft die Auswertung der Busnachrichten ohne Gerät: holt die Lambda aus
washery.yaml, übersetzt sie mit nachgebauten Sensoren und spielt Nachrichten ein.
Genauso den Fernstart aus washery.fernstart.yaml mit einer nachgebauten Hauptplatine.
Die Nachrichten sind nachgebaut, außer den als AEG L6FB4047EP bezeichneten.
Aufruf: python tests/test_auswertung.py (braucht g++)"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

yaml = (Path(__file__).resolve().parent.parent / "firmware" / "washery.yaml").read_text(encoding="utf-8")
lambda_ = re.search(r"interval: 20ms\n.*?lambda: \|-\n(.*?)\n\S", yaml, re.S).group(1)
lambda_ = lambda_.replace("${programmnamen}", "1=Eco 40-60;2=Koch/Bunt;12=Wolle").replace("${bus_umschalten}", "true")
fernstart = (Path(__file__).resolve().parent.parent / "firmware" / "washery.fernstart.yaml").read_text(encoding="utf-8")
sender = re.search(r"interval: 25ms\n.*?lambda: \|-\n(.*)", fernstart, re.S).group(1)


def rahmen(ziel, quelle, *daten):
    r = [0xC9, ziel, quelle, len(daten), *daten]
    x = 0
    for b in r:
        x ^= b
    return r + [x]


def zustand(z, phase=0, tuer=0):
    return rahmen(0x2A, 0x21, 0x52, 0, z, phase, 0, tuer, 0, 0)


def zeit(art, wert):
    return rahmen(0x2A, 0x21, 0x56, 3, art, wert >> 8, wert & 255)


def programm(nr, temperatur=40, drehzahl=24, optionen=0, vor=0):
    return rahmen(0x21, 0x2A, 0x50, 3, temperatur, drehzahl, 0, 0, optionen, vor, 0, 0, 0, 0, nr, 0)


def crc16(daten):
    crc = 0
    for b in daten:
        crc ^= b << 8
        for _ in range(8):
            crc = (crc << 1 ^ (0x1021 if crc & 0x8000 else 0)) & 0xFFFF
    return crc


def dbus(ziel, befehl, *daten, antwort=True):
    """Rahmen auf dem D-Bus mit Antwortbyte des Empfängers."""
    r = [len(daten) + 2, ziel, befehl >> 8, befehl & 255, *daten]
    crc = crc16(r)
    return r + [crc >> 8, crc & 255] + ([ziel & 0xF0 | 0x0A] if antwort else [])


# Prüfwert des Verfahrens (CRC16-XMODEM) aus dem Katalog der CRC-Verfahren
assert crc16(b"123456789") == 0x31C3

# Selbst zusammengestelltes Einschalten: Lebenszeichen, unbekannte Nachrichten, Einstellungen, offene Tür
EINSCHALTEN = [
    *dbus(0x0F, 0xE700, 1), *dbus(0x17, 0x2222, 1, 2, 3), *dbus(0x14, 0x7777, 9), *dbus(0x14, 0x1005, 0, 0xFF, 4),
    *dbus(0x14, 0x1006, 120), *dbus(0x14, 0x1007, 0x80, 0, 0), *dbus(0x26, 0x1101, 0, 0, 0), *dbus(0x26, 0x1200, 2, 0, 0, 0),
]

# (Name, Bytes, erwartete Werte danach). Bytes "macs", "dbus" oder "keins" wählt das Protokoll,
# eine Zahl lässt so viele Sekunden vergehen.
FAELLE = [
    ("Bereit, Tür offen", zustand(1, tuer=0x02), {"zustand": "Bereit", "phase": "-", "tuer_offen": 1, "tuer_verriegelt": 0, "fortschritt": "nan"}),
    ("Tür zu", zustand(1), {"tuer_offen": 0, "tuer_verriegelt": 0}),
    # Diese Nachrichten stammen von einer AEG L6FB4047EP
    ("AEG L6FB4047EP, Tür offen", list(bytes.fromhex("C92A2109520001000008004000D0")), {"zustand": "Bereit", "tuer_offen": 1, "tuer_verriegelt": 0}),
    ("AEG L6FB4047EP, Tür zu", list(bytes.fromhex("C92A2109520001000000004000D8")), {"zustand": "Bereit", "tuer_offen": 0, "tuer_verriegelt": 0}),
    ("AEG L6FB4047EP, verriegelt gerade", list(bytes.fromhex("C92A21095200020280130040004A")), {"zustand": "Läuft", "phase": "Waschen", "tuer_offen": 0, "tuer_verriegelt": 1}),
    ("AEG L6FB4047EP, erste Minuten", list(bytes.fromhex("C92A21095200020280150040004C")), {"tuer_offen": 0, "tuer_verriegelt": 1}),
    ("AEG L6FB4047EP, später im Waschgang", list(bytes.fromhex("C92A2109520002020001004000D8")), {"zustand": "Läuft", "tuer_offen": 0, "tuer_verriegelt": 1}),
    ("AEG L6FB4047EP, Spülen", list(bytes.fromhex("C92A2109520002030025004000FD")), {"phase": "Spülen", "tuer_offen": 0, "tuer_verriegelt": 1}),
    ("AEG L6FB4047EP, noch verriegelt", list(bytes.fromhex("C92A2109520006040005004000DE")), {"zustand": "Tür wird entriegelt", "tuer_offen": 0, "tuer_verriegelt": 1}),
    ("AEG L6FB4047EP, entriegelt gerade", list(bytes.fromhex("C92A2109520006040003004000D8")), {"tuer_offen": 0, "tuer_verriegelt": 1}),
    ("AEG L6FB4047EP, Fertig", list(bytes.fromhex("C92A2109520003000000004000DA")), {"zustand": "Fertig", "phase": "-", "tuer_offen": 0, "tuer_verriegelt": 0, "fortschritt": 100}),
    ("Programm 2", programm(2, 60, 28, 0x14, 0x80), {"programm": "Koch/Bunt", "programm_nr": 2, "temperatur": 60, "drehzahl": 1400, "flecken": 1, "extra_spuelen": 1, "leichtbuegeln": 0, "soft_plus": 0, "vorwaesche": 1}),
    ("Programm 12, nicht mit 2 verwechselt", programm(12, 30, 16, 0x21), {"programm": "Wolle", "programm_nr": 12, "leichtbuegeln": 1, "soft_plus": 1, "vorwaesche": 0}),
    ("Programm ohne Namen", programm(7), {"programm": "Programm 7"}),
    ("Restzeit", zeit(0, 100), {"restzeit": 100}),
    ("Start in 95 Minuten", zustand(8) + zeit(1, 570), {"zustand": "Startzeitvorwahl", "startvorwahl": 95}),
    ("Start", zustand(2, 1, 0x10), {"zustand": "Läuft", "phase": "Vorwäsche", "tuer_verriegelt": 1, "startvorwahl": "nan", "fortschritt": 0}),
    ("Restzeit steigt nach dem Wiegen", zeit(0, 120), {"fortschritt": 0}),
    ("Halb fertig", zeit(0, 60), {"restzeit": 60, "fortschritt": 50}),
    ("Pause ändert den Fortschritt nicht", zustand(4, 2, 0x10), {"zustand": "Pause", "phase": "Waschen", "fortschritt": 50}),
    ("Weiter", zustand(2, 4, 0x10) + zeit(0, 30), {"phase": "Schleudern", "fortschritt": 75}),
    ("Falsche Prüfsumme wird verworfen", zustand(9)[:-1] + [0x00], {"zustand": "Läuft"}),
    ("Störbytes davor", [0x00, 0xC9, 0x55] + zeit(3, 846), {"waschgaenge": 846}),
    ("Fehler E20", rahmen(0x2A, 0x21, 0x57, 0, 0x21, 0x21, 0, 0), {"fehler": "E20", "letzter_fehler": "E20"}),
    ("Fehler behoben", rahmen(0x2A, 0x21, 0x57, 0, 0, 0x21, 0, 0), {"fehler": "Keiner", "letzter_fehler": "E20"}),
    ("Fertig", zustand(3), {"zustand": "Fertig", "fortschritt": 100}),
    ("Betriebsstunden", zeit(2, 504), {"stunden": 50.4}),
    ("Eigene Namen", programm(7), {"programm": "Jeans"}),
    ("Eigene Namen ersetzen die Liste", programm(2), {"programm": "Programm 2"}),
    ("Aus", zustand(0x0B), {"zustand": "Aus", "restzeit": "nan", "fortschritt": "nan", "modus": 0, "bestaetigt": 1}),
    ("Bestätigtes MACS bleibt auch bei Störungen", [0x55] * 60, {"modus": 0}),
    ("Zwei Minuten später immer noch", 120, {"modus": 0}),
    # D-Bus, Adressbereich 14/26/2A
    ("D-Bus gewählt, alte Werte sind weg", "dbus", {"zustand": "", "programm": "", "programm_nr": "nan", "stunden": "nan", "tuer_offen": -1, "modus": 1, "bestaetigt": 0}),
    ("MACS-Nachrichten zählen nicht", zustand(2) * 3, {"zustand": "", "bestaetigt": 0}),
    ("D-Bus Einschalten", EINSCHALTEN, {"bestaetigt": 1, "modus_gueltig": 8, "zustand": "Bereit", "programm_nr": 4, "drehzahl": 1200, "temperatur": "nan", "vorwaesche": 1, "leichtbuegeln": 0, "tuer_offen": 1, "tuer_verriegelt": 0}),
    ("D-Bus Falsche Prüfsumme", [*dbus(0x26, 0x1101, 2)[:-2], 0, 0x2A], {"zustand": "Bereit"}),
    ("D-Bus Restzeit", dbus(0x2A, 0x1600, 90), {"restzeit": 90}),
    ("D-Bus ohne Antwortbyte", dbus(0x26, 0x1200, 1, 0, 0, 0, antwort=False) + dbus(0x26, 0x1101, 2, 0, 0), {"zustand": "Läuft", "phase": "-", "tuer_verriegelt": 1, "tuer_offen": 0, "fortschritt": 0}),
    ("D-Bus Spülen", dbus(0x26, 0x1020, 13) + dbus(0x2A, 0x1600, 45), {"phase": "Spülen", "restzeit": 45, "fortschritt": 50}),
    ("D-Bus zählt selbst herunter", 600, {"restzeit": 35}),
    ("D-Bus Pause", dbus(0x26, 0x1101, 0, 0, 0), {"zustand": "Pause", "phase": "Spülen"}),
    ("D-Bus in der Pause steht die Zeit", 600, {"restzeit": 35}),
    ("D-Bus Fertig", dbus(0x26, 0x1101, 2, 0, 0) + dbus(0x26, 0x1101, 1, 0, 0) + dbus(0x26, 0x1101, 0, 0, 0), {"zustand": "Fertig", "phase": "-", "restzeit": 0, "fortschritt": 100}),
    ("D-Bus Tür auf", dbus(0x26, 0x1200, 2, 2, 0, 0), {"zustand": "Bereit", "tuer_offen": 1}),
    ("D-Bus Aus", dbus(0x14, 0x1005, 0, 0xFF, 0), {"zustand": "Aus", "restzeit": "nan"}),
    # D-Bus, Adressbereich 11/21
    ("D-Bus neue Adressen", dbus(0x11, 0x1001, 3) + dbus(0x11, 0x1006, 7, 120, 3, 1, 0, 0x80, 0x80, 0) + dbus(0x21, 0x1000, 0x29, 6) + dbus(0x21, 0x1002, 0x1C, 0x20), {"zustand": "Bereit", "programm": "Jeans", "drehzahl": 1200, "temperatur": 40, "vorwaesche": 1, "leichtbuegeln": 1, "tuer_offen": 0, "tuer_verriegelt": 0, "restzeit": 120}),
    ("D-Bus unklare Temperatur bleibt leer", dbus(0x11, 0x1006, 7, 120, 7, 1, 1, 0, 0, 0), {"temperatur": "nan", "drehzahl": 0}),
    ("D-Bus Tür verriegelt", dbus(0x21, 0x1000, 0x29, 5) + dbus(0x21, 0x1000, 0x22, 0), {"tuer_verriegelt": 1}),
    ("D-Bus Code 5 ohne Waschgang ist nicht fertig", dbus(0x11, 0x1001, 5), {"zustand": "Bereit"}),
    ("D-Bus Phase startet den Lauf", dbus(0x21, 0x1003, 5), {"zustand": "Läuft", "phase": "Waschen"}),
    ("D-Bus Schleudern", dbus(0x21, 0x1003, 26), {"phase": "Schleudern"}),
    ("D-Bus beendet", dbus(0x11, 0x1001, 5), {"zustand": "Fertig", "fortschritt": 100}),
    # Auswahl und Erkennung
    ("Noch nicht gewählt", "keins", {"zustand": "", "modus": 0}),
    ("Ohne Auswahl keine Werte", zustand(2) * 4 + zeit(0, 50), {"zustand": "", "restzeit": "nan", "letzter_rahmen": 0, "modus": 0, "modus_gueltig": 5, "bestaetigt": 0}),
    ("Ohne Auswahl wird weitergesucht", 32, {"modus": 1, "zustand": ""}),
    ("Ohne Auswahl D-Bus erkannt", dbus(0x26, 0x1101, 2, 0, 0) * 3, {"zustand": "", "modus": 1, "modus_gueltig": 3, "bestaetigt": 0}),
    ("MACS gewählt, Maschine spricht D-Bus", "macs", {"modus": 0}),
    ("Falsches Protokoll: erst abwarten", dbus(0x26, 0x1101, 2, 0, 0) * 5, {"modus": 0, "zustand": "", "modus_gueltig": 0}),
    ("Falsches Protokoll: noch keine Minute", 50, {"modus": 0}),
    ("Falsches Protokoll: andere Einstellung probieren", 15, {"modus": 1}),
    ("Falsches Protokoll erkannt, keine Werte", dbus(0x26, 0x1101, 2, 0, 0) * 5, {"modus": 1, "modus_gueltig": 5, "bestaetigt": 0, "zustand": "", "letzter_rahmen": 0}),
    ("Suche kehrt zum gewählten Protokoll zurück", 70, {"modus": 0}),
    ("Stille Leitung bleibt beim gewählten Protokoll", 600, {"modus": 0}),
    ("Richtiges Protokoll nach der Suche", zustand(1) * 3, {"zustand": "Bereit", "bestaetigt": 1}),
]
TEXT = "zustand phase fehler letzter_fehler programm zustand_roh einstellungen_roh".split()
ZAHL = "restzeit startvorwahl fortschritt programm_nr temperatur drehzahl stunden waschgaenge".split()
GANZ = "modus modus_gueltig bestaetigt letzter_rahmen".split()
JA_NEIN = "tuer_offen tuer_verriegelt vorwaesche flecken extra_spuelen leichtbuegeln soft_plus".split()

code = r"""
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <string>
#include <vector>
template<class T> struct S { T state{}; bool da{false}; bool has_state() { return da; } void publish_state(T v) { state = v; da = true; } };
struct JaNein : S<bool> { void invalidate_state() { da = false; } };
struct Zahl : S<float> { Zahl() { state = NAN; } };
struct U { std::deque<uint8_t> q; size_t available() { return q.size(); } bool read_byte(uint8_t *c) { *c = q.front(); q.pop_front(); return true; } } macs_;
uint32_t uhr = 1000; uint32_t millis() { return uhr; }
#define ESP_LOGV(...)
#define ESP_LOGD(...)
#define id(x) (*x##_z)
U *macs_z = &macs_;
std::vector<uint8_t> rx_, *rx_z = &rx_;
std::string pn_, *programmnamen_eigen_z = &pn_; bool bn_, *benennen_z = &bn_; std::vector<uint8_t> zu_, *zuletzt_z = &zu_;
uint32_t a1, a2, a3, a4, *letzter_rahmen_z = &a1, *rahmen_zahl_z = &a2, *empfang_ms_z = &a3, *byte_zahl_z = &a4;
uint32_t a5, a6, a7, a8, a9, b1, b2, *modus_ms_z = &a5, *modus_bytes_z = &a6, *modus_gueltig_z = &a7, *gueltig_ms_z = &a8, *bytes_ohne_z = &a9, *verstanden_z = &b1, *rest_ms_z = &b2;
int modus_, *modus_z = &modus_, rest_ = -1, *rest_s_z = &rest_; bool best_, *bestaetigt_z = &best_; std::string prot_ = "macs", eig_, *protokoll_z = &prot_, *protokoll_eigen_z = &eig_;
int l_, *lauf_z = &l_; float ld_, *lauf_dauer_z = &ld_;
"""
# id(x) liefert in ESPHome bei Sensoren einen Zeiger mit Punkt-Zugriff. Hier reicht ein
# Zeiger: "id(x)." wird unten zu "id(x)->", sonst bleibt der Zeiger, wie er ist.
for namen, typ in ((TEXT, "S<std::string>"), (ZAHL, "Zahl"), (JA_NEIN, "JaNein")):
    for n in namen:
        code += f"{typ} {n}_s, *{n}_p = &{n}_s, **{n}_z = &{n}_p;\n"
        lambda_ = lambda_.replace(f"id({n}).", f"id({n})->")
# Umschalten der Leitung und Wechsel des Protokolls. Die UART selbst fehlt hier.
skript = lambda name: re.search(rf"  - id: {name}\n.*?lambda: \|-\n(.*?)\n(?:      - delay|\n)", yaml, re.S).group(1)
umstellen = re.sub(r"static const uint32_t BAUD.*?flush_input\(\);", "", skript("bus_einstellen"), flags=re.S)
setzen = skript("protokoll_setzen").replace("${bus_umschalten}", "true").replace("id(protokoll_auswahl).update();", "").replace("id(buserkennung).update();", "")
code += "struct Umstellen { void execute(int neu) {\n" + umstellen + "\n} } um_, *bus_einstellen_z = &um_;\n"
code += "void protokoll_setzen(std::string neu) {\n" + setzen + "\n}\n"
code += "bool nf_, *namen_falsch_z = &nf_;\nvoid namen_speichern(std::string neu) {\n" + skript("namen_speichern").replace("id(programmnamen_text).update();", "") + "\n}\n"
code += "void schritt() {\n" + lambda_ + "\n}\nint main() {\n"
# Auf der Webseite gespeicherte Namen haben Vorrang (am Ende geprüft)
for name, daten, _ in FAELLE:
    if name.startswith("Eigene Namen"):
        code += '  pn_ = "7=Jeans";\n'
    if isinstance(daten, str):
        code += f'  protokoll_setzen("{daten}");\n'
    elif isinstance(daten, int):
        code += f"  for (int i = 0; i < {daten}; i++) {{ uhr += 1000; schritt(); }}\n"
    else:
        code += "  for (uint8_t b : std::vector<uint8_t>{" + ",".join(map(str, daten)) + "}) macs_.q.push_back(b);\n  schritt(); uhr += 1000; schritt();\n"
    code += "".join(f'  printf("%s\\x1f", {n}_s.state.c_str());' for n in TEXT)
    code += "".join(f'  printf("%g\\x1f", {n}_s.state);' for n in ZAHL)
    code += "".join(f'  printf("%d\\x1f", (int) id({n}));' for n in GANZ)
    code += "".join(f'  printf("%d\\x1f", {n}_s.da ? {n}_s.state : -1);' for n in JA_NEIN) + '  puts("");\n'
code += "}\n"

# Fernstart: (Name, Startbefehle, Vorbereitung, Verhalten der Leitung, erwarteter Text, gesendete Nachrichten)
START = "51 00 60 00 00 1B 03"
VORWAHL = zustand(8) + zeit(1, 570) + zustand(8)  # drei Nachrichten, damit gilt die Maschine als erkannt
SENDEN = [
    ("Fernstart ohne Befehl gesperrt", "", VORWAHL, "antwort", "Gesperrt: Startbefehl noch nicht aufgenommen", 0),
    ("Fernstart mit Diagnosebefehl gesperrt", "51 00 41", VORWAHL, "antwort", "Gesperrt: Startbefehl nicht erlaubt", 0),
    ("Fernstart an den Motor gesperrt", START + ";12 00 BF 30", VORWAHL, "antwort", "Gesperrt: Startbefehl nicht erlaubt", 0),
    ("Fernstart mit Tippfehler gesperrt", "51 00 6O 00", VORWAHL, "antwort", "Gesperrt: Startbefehl nicht erlaubt", 0),
    ("Fernstart ohne erkannte Maschine", START, zustand(8), "antwort", "Nicht gesendet: Maschine noch nicht erkannt", 0),
    ("Fernstart mit D-Bus gesperrt", START, VORWAHL, "dbus", "Gesperrt: nur für AEG/Electrolux (MACS)", 0),
    ("Fernstart ohne Startzeit", START, zustand(1) * 3, "antwort", "Nicht gesendet: erst an der Maschine eine Startzeit einstellen", 0),
    ("Fernstart bei laufender Wäsche", START, zustand(2, 2, 0x10) * 3, "antwort", "Nicht gesendet: erst an der Maschine eine Startzeit einstellen", 0),
    ("Fernstart mit offener Tür", START, zustand(8, tuer=0x02) * 3, "antwort", "Nicht gesendet: Tür offen oder Fehler", 0),
    ("Fernstart mit offener Tür (Bit 0x08)", START, zustand(8, tuer=0x08) * 3, "antwort", "Nicht gesendet: Tür offen oder Fehler", 0),
    ("Fernstart bei Fehler", START, VORWAHL + rahmen(0x2A, 0x21, 0x57, 0, 0x21, 0x21, 0, 0), "antwort", "Nicht gesendet: Tür offen oder Fehler", 0),
    ("Fernstart bei veraltetem Zustand", START, VORWAHL, "alt", "Nicht gesendet: erst an der Maschine eine Startzeit einstellen", 0),
    ("Fernstart bei belegter Leitung", START, VORWAHL, "belegt", "Nicht gesendet: Leitung ist belegt", 0),
    ("Fernstart klappt", START, VORWAHL, "antwort", "Gestartet", 1),
    ("Fernstart mit zwei Nachrichten", "51 00 62;" + START, VORWAHL, "antwort", "Gestartet", 2),
    ("Fernstart ohne Antwort wird nicht wiederholt", START, VORWAHL, "stumm", "Keine Antwort, bitte an der Maschine nachsehen", 1),
    ("Fernstart mit Störung gibt nach drei Versuchen auf", START, VORWAHL, "stoerung", "Keine Antwort, bitte an der Maschine nachsehen", 3),
    ("Fernstart bestätigt, aber startet nicht", START, VORWAHL, "startet_nicht", "Nicht gestartet, bitte an der Maschine nachsehen", 1),
]
for n in ("fernstart", "zustand", "tuer_offen", "fehler"):
    sender = sender.replace(f"id({n}).", f"id({n})->")
kopf, haupt = code.split("int main() {\n")
kopf = kopf.replace("std::string pn_", """S<std::string> fernstart_s, *fernstart_p = &fernstart_s, **fernstart_z = &fernstart_p;
int ss_, sn_, sv_, *sende_schritt_z = &ss_, *sende_nr_z = &sn_, *sende_versuche_z = &sv_; uint32_t sm_, *sende_ms_z = &sm_;
int anzahl_; bool echo_stoeren_;
std::string pn_""", 1).replace("bool read_byte", """void write_array(const uint8_t *d, size_t n);
  bool read_byte""", 1).replace("std::vector<uint8_t> rx_", "extern int anzahl_; extern bool echo_stoeren_;\nvoid U::write_array(const uint8_t *d, size_t n) { anzahl_++; q.insert(q.end(), d, d + n); if (echo_stoeren_) q[q.size() - 2] |= 0x55, q[q.size() - 1] ^= 1; }\nstd::vector<uint8_t> rx_", 1)


def sender_code(befehl, daten, art):
    liste = lambda d: "{" + ",".join(map(str, d)) + "}"
    teil = kopf.replace("#include <vector>", "#include <vector>\n#include <cctype>\n#include <cstdlib>", 1)
    teil += "void senden() {\n" + sender.replace("${start_nachrichten}", befehl) + "\n}\n"
    # Die Hauptplatine: bestätigt jede Nachricht und läuft nach dem Startbefehl an.
    teil += "int main() {\n  const std::string art = \"" + art + "\";\n  int bestaetigt = 0; bool startet = false; echo_stoeren_ = art == \"stoerung\";\n"
    teil += "  for (uint8_t b : std::vector<uint8_t>" + liste(daten) + ") macs_.q.push_back(b);\n  schritt(); uhr += art == \"alt\" ? 15000 : 1000; schritt(); senden();\n"
    teil += "  if (art == \"dbus\") prot_ = \"dbus\";\n"
    teil += "  ss_ = 1; sn_ = sv_ = 0; sm_ = uhr;\n  for (int i = 0; i < 6000 && ss_ != 0; i++) {\n    if (art == \"belegt\") macs_.q.push_back(0x55);\n    senden();\n"
    teil += "    if (anzahl_ > bestaetigt && (art == \"antwort\" || art == \"startet_nicht\")) { startet = macs_.q.size() > 6 && macs_.q[6] == 0x60; const uint8_t x = macs_.q.back(); for (uint8_t b : {(uint8_t) 0x98, x, (uint8_t) (0x98 ^ x)}) macs_.q.push_back(b); bestaetigt = anzahl_; }\n"
    teil += "    uhr += 25; schritt();\n    if (startet && ss_ == 3 && art == \"antwort\") { for (uint8_t b : std::vector<uint8_t>" + liste(zustand(2, 2, 0x10)) + ") macs_.q.push_back(b); startet = false; }\n  }\n"
    return teil + '  printf("%s\\x1f%d\\n", fernstart_s.state.c_str(), anzahl_);\n}\n'


def ausfuehren(ordner, name, code):
    quelle, programm_ = Path(ordner, name + ".cpp"), Path(ordner, name)
    quelle.write_text(code, encoding="utf-8")
    subprocess.run(["g++", "-std=c++20", "-Wall", "-o", programm_, quelle], check=True)
    return subprocess.run([programm_], capture_output=True, text=True, check=True, timeout=20).stdout


with tempfile.TemporaryDirectory() as ordner:
    ausgabe = ausfuehren(ordner, "t", code).splitlines()
    gesendet = [ausfuehren(ordner, f"s{i}", sender_code(*fall[1:4])) for i, fall in enumerate(SENDEN)]

# Programmnamen: (gesendet, danach gespeichert, abgelehnt)
NAMEN = [
    ("1=Baumwolle;2=Eco 40-60", "1=Baumwolle;2=Eco 40-60", 0),
    (" 01 = Baumwolle ; 2=Wolle / Seide; ", "1=Baumwolle;2=Wolle / Seide", 0),
    ("0=Aus;14=20 Minuten - 3KG", "0=Aus;14=20 Minuten - 3KG", 0),
    ("", "", 0),
    ("Baumwolle", "alt", 1), ("1=Baumwolle;Eco", "alt", 1), ("1=", "alt", 1), ("=Eco", "alt", 1), ("eins=Eco", "alt", 1), ("1000=Eco", "alt", 1),
]
namen_code = kopf + "int main() {\n" + "".join(f'  pn_ = "alt"; namen_speichern("{n}"); printf("%s\\x1f%d\\n", pn_.c_str(), nf_);\n' for n, _, _ in NAMEN) + "}\n"
with tempfile.TemporaryDirectory() as ordner:
    gespeichert = ausfuehren(ordner, "n", namen_code).splitlines()

fehler = 0
for (n, soll, abgelehnt), zeile in zip(NAMEN, gespeichert, strict=True):
    gut = zeile == f"{soll}\x1f{abgelehnt}"
    fehler += not gut
    print("ok    " if gut else "FEHLER", f'Programmnamen "{n}"', "" if gut else zeile)
for (name, _, soll), zeile in zip(FAELLE, ausgabe, strict=True):
    ist = dict(zip(TEXT + ZAHL + GANZ + JA_NEIN, zeile.split("\x1f")))
    falsch = {k: (ist[k], v) for k, v in soll.items() if ist[k] != str(v)}
    fehler += bool(falsch)
    print("FEHLER" if falsch else "ok    ", name, falsch or "")
for (name, _, _, _, text_, anzahl), zeile in zip(SENDEN, gesendet, strict=True):
    gut = zeile == f"{text_}\x1f{anzahl}\n"
    fehler += not gut
    print("ok    " if gut else "FEHLER", name, "" if gut else zeile)
sys.exit(bool(fehler))

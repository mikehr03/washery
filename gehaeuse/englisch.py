"""Englische Texte für Zeichnungen und Lötlisten. Fehlt eine Übersetzung, bricht der Aufruf ab."""
import re

TEXTE = {
    # Maßzeichnung und Lageplan
    "Washery-Gehäuse: Maße in mm": "Washery enclosure: dimensions in mm",
    "Komplett: Mitlesen und Fernstart (dieses drucken)": "Complete: listening and remote start (print this one)",
    "Klein: nur Mitlesen, ohne Platz für den Fernstart": "Small: listening only, no room for remote start",
    "Klein: nur Mitlesen": "Small: listening only",
    "3 Litzen": "3 wires", "Antenne": "Antenna", "Kabelbinder": "Cable tie",
    "Lageplan: Blick von oben ins offene Gehäuse": "Layout: view from above into the open enclosure",
    "Elko C1": "Cap C1", "Streifenraster": "Stripboard", "R1 bis R7, Q1, Q2": "R1 to R7, Q1, Q2", "siehe Lötplan": "see soldering plan",
    # Lochraster
    "Nur für Lochraster mit einzelnen Lötpunkten, 10 x 8 Löcher": "Only for perfboard with separate pads, 10 x 8 holes",
    "NICHT für Streifenraster! Bauteilseite. Dicke Linien: Lötbrücken unten. Mitlesen: nur R1, R2, Elko. Rest: Fernstart.":
        "NOT for stripboard! Component side. Thick lines: solder bridges below. Listening: only R1, R2, cap. Rest: remote start.",
    "frei": "empty", "5V vom C5": "5V from C5", "GND vom C5": "GND from C5", "D10 vom C5": "D10 from C5", "D9 vom C5": "D9 from C5",
    "Elko +": "Cap +", "Elko –": "Cap –", "Elko – (Streifen)": "Cap – (stripe)", "zur Maschine": "to the machine",
    # Zweck
    "Spannungsteiler: macht aus 5 V rund 3,4 V": "voltage divider: turns 5 V into about 3.4 V", "Spannungsteiler, zweite Hälfte": "voltage divider, second half",
    "steuert Q1 an": "drives Q1", "hält Q1 sicher aus": "keeps Q1 off", "steuert Q2 an": "drives Q2", "hält Q2 sicher aus": "keeps Q2 off",
    "begrenzt den Strom beim Senden": "limits the current when sending", "schaltet Q2": "switches Q2", "schaltet DATA auf 5 V": "switches DATA to 5 V",
    "bringt +5 V zu R6": "brings +5 V to R6", "verbindet beide Hälften der Basis Q1": "joins both halves of base Q1",
    "Puffer: langes Bein": "buffer: long leg", "Puffer: kurzes Bein, Streifen am Becher": "buffer: short leg, stripe on the can",
    "Strom für den C5": "power for the C5", "Masse für den C5": "ground for the C5", "Mitlesen, zum Pin D10": "listening, to pin D10",
    "Fernstart, zum Pin D9": "remote start, to pin D9", "Litze zur Maschine": "wire to the machine",
    "Litze 5V": "Wire 5V", "Litze GND": "Wire GND", "Litze D10": "Wire D10", "Litze D9": "Wire D9", "Litze +5 V": "Wire +5 V", "Litze DATA": "Wire DATA",
    "Silberdraht": "bare wire", "vom C5": "from the C5", "am C5": "on the C5",
    "Teil": "Part", "Wert": "Value", "Loch": "Hole", "Wofür": "Purpose", "schon": "already", "drin": "in place",
    # Lötbilder
    "So löten": "How to solder", "So geht es": "How to do it", "Prüfen, ohne Strom": "Check without power",
    "Blick von oben auf die Bauteilseite. Das Kupfer liegt unten. Kästchen mit X: hier ist der Streifen getrennt.":
        "View from above onto the component side. The copper is underneath. Box with X: the strip is cut here.",
    "Trennstelle G3 liegt unter R6": "Cut G3 is underneath R6",
    "Schritt 1: Streifen trennen": "Step 1: cut the strips",
    "Für Mitlesen und Fernstart. Blick von unten auf das Kupfer, Spalte 10 ist links.": "For listening and remote start. View from below onto the copper, column 10 is on the left.",
    "Jede graue Bahn": "Each grey bar", "ist ein Streifen.": "is one strip.",
    "1.  Platine auf 10 x 8 Löcher zuschneiden. Die 10 Löcher liegen entlang der Streifen.": "1.  Cut the board to 10 x 8 holes. The 10 holes run along the strips.",
    "2.  Reihen A bis H und Spalten 1 bis 10 mit Stift anzeichnen, auf beiden Seiten.": "2.  Mark rows A to H and columns 1 to 10 with a pen, on both sides.",
    "3.  Bei A4, D5 und G3 das Kupfer rund um das Loch mit einem 4-mm-Bohrer von Hand wegdrehen.": "3.  At A4, D5 and G3 remove the copper around the hole by hand with a 4 mm drill bit.",
    "4.  Durchgangsprüfer links und rechts der Trennstelle anhalten: Es darf nicht piepen.": "4.  Hold the continuity tester left and right of the cut: it must not beep.",
    "Kontrolle nach Schritt 2 und nach Schritt 3": "Check after step 2 and after step 3",
    "Blick auf das Kupfer, Spalte 10 ist links. An jeder Lötstelle steht, welches Teil dort sitzt.": "View onto the copper, column 10 is on the left. Every joint is labelled with its part.",
    "Schwarzes Quadrat: Mitlesen.   Weißer Kreis: erst für den Fernstart.": "Black square: listening.   White circle: only for remote start.",
    "Basis Q1": "Base Q1", "Kollektor Q1": "Collector Q1", "DATA | Basis Q1": "DATA | Base Q1", "Basis Q2 | +5 V": "Base Q2 | +5 V", "Basis Q2": "Base Q2", "Kollektor Q2": "Collector Q2",
    "Darf nicht dauerhaft piepen:  E gegen F (GND gegen +5 V).  Beim Elko ist ein kurzer Ton normal.": "Must not beep continuously:  E to F (GND to +5 V).  A short beep from the capacitor is normal.",
    "Darf nicht piepen:  A3 gegen A5,  D4 gegen D6,  G2 gegen G4  und Nachbarstreifen untereinander.": "Must not beep:  A3 to A5,  D4 to D6,  G2 to G4  and any two neighbouring strips.",
    "Muss piepen, aber erst nach Schritt 3:  F1 gegen G1  und  B3 gegen D3 (Brücken J1 und J2).": "Must beep, but only after step 3:  F1 to G1  and  B3 to D3 (bridges J1 and J2).",
    "Schritt 2: Teile für das Mitlesen": "Step 2: parts for listening",
    "Nur diese Teile brauchst du zuerst. Die Nummern stehen in der Tabelle darunter.": "You only need these parts at first. The numbers refer to the table below.",
    "•  Widerstände vorher mit dem Multimeter messen. Die Richtung beim Einbau ist egal.": "•  Measure the resistors with a multimeter first. Their direction does not matter.",
    "•  Beine und Litzen von oben durch das Loch stecken, unten auf dem Kupfer anlöten, Rest abkneifen.": "•  Push legs and wires through the hole from above, solder them to the copper below, trim the rest.",
    "•  Beim Elko die Richtung beachten: langes Bein in F3 (+), kurzes Bein in E3 (–). Beine isolieren.": "•  Mind the direction of the capacitor: long leg in F3 (+), short leg in E3 (–). Insulate the legs.",
    "•  Achtung, gleicher Name: DATA kommt in Loch D10 der Platine. Pin D10 am C5 geht an Loch A5.": "•  Careful, same name: DATA goes into hole D10 of the board. Pin D10 on the C5 goes to hole A5.",
    "•  Die Litzen zur Maschine bleiben am anderen Ende noch frei.": "•  Leave the other end of the wires to the machine unconnected for now.",
    "Schritt 3: Zusätzliche Teile für den Fernstart": "Step 3: additional parts for remote start",
    "Erst später, wenn das Mitlesen sicher läuft. Gestrichelt: ist aus Schritt 2 schon drin.": "Only later, once listening works reliably. Dashed: already in place from step 2.",
    "•  Zuerst die Brücken J1 und J2 aus Silberdraht: oben auflegen, unten anlöten. Keine Isolierung nötig.": "•  First the bridges J1 and J2 from bare wire: lay them on top, solder below. No insulation needed.",
    "•  Danach R3 bis R7. Vorher mit dem Multimeter messen, die Richtung ist egal.": "•  Then R3 to R7. Measure them with a multimeter first, their direction does not matter.",
    "•  Q1 und Q2 nicht verwechseln, der Typ steht auf der flachen Seite. Dicker Strich = flache Seite.": "•  Do not swap Q1 and Q2, the type is printed on the flat side. Thick line = flat side.",
    "•  Q1: flache Seite zu Spalte 10.  Q2: flache Seite zu Spalte 1.  Etwa 2 mm Beinlänge lassen.": "•  Q1: flat side towards column 10.  Q2: flat side towards column 1.  Leave about 2 mm of leg.",
    "•  Beinfolge E, B, C vorher im Datenblatt prüfen. Je Bein nur kurz löten.": "•  Check the pin order E, B, C in the datasheet first. Solder each leg only briefly.",
    # Schaltpläne
    "Mitlesen: Schaltplan": "Listening: circuit diagram", "Fernstart: zusätzliche Schaltung (Entwurf, nicht getestet)": "Remote start: additional circuit (draft, not tested)",
    "Waschmaschine": "Washing machine", "bleibt frei, nie anschließen": "stays empty, never connect", "C1 = Elko, puffert Strom": "C1 = electrolytic capacitor, buffers current",
    "R1 und R2 teilen die Spannung": "R1 and R2 divide the voltage", "rund 3,4 V": "about 3.4 V",
    "begrenzt den Strom": "limits the current", "DATA: gleiche Litze wie R1": "DATA: same wire as R1",
}
MUSTER = [
    (r"Oben Draufsicht ohne Deckel, unten Seitenansicht\. Wand (.*), Boden und Deckel je (.*)", r"Top: view from above without lid. Below: side view. Walls \1, base and lid \2 each"),
    (r"außen (.*)", r"outside \1"), (r"innen (.*)", r"inside \1"), (r"mit Ösen (.*)", r"with lugs \1"),
    (r"Rille (.*) breit für Kabelbinder", r"Groove for cable tie, \1 wide"),
    (r"(\S+) an ([A-H]\d+)", r"\1 to \2"), (r"([A-H]\d+) und ([A-H]\d+)", r"\1 and \2"), (r"E in (\w+), B in (\w+), C in (\w+)", r"E in \1, B in \2, C in \3"),
    (r"([A-H]\d+) trennen", r"cut \1"),
]
# Bleibt in beiden Sprachen gleich: Namen von Bauteilen, Löchern, Pins, Netzen und Maße
GLEICH = r"[\d,.+–|x -]*|[A-H]\d*|[RQCJ]\d( [EBC])?|XIAO|ESP32-C5|USB|(Pin |C5 )?([35]V3?|GND|D\d+)( \(GPIO10\))?|DATA|D10 \| D9|\+5 V|12 V|BC5[45]7|[\d,]+ (kΩ|Ω|µF|V|cm)|C1  470 µF, 16 V|[RQ]\d  \S+( k?Ω)?"


def en(t):
    if t in TEXTE: return TEXTE[t]
    neu = t
    for m, e in MUSTER:
        if re.fullmatch(m, t): neu = re.sub(m, e, t); break
    else:
        assert re.fullmatch(GLEICH, t), f"Übersetzung fehlt: {t}"
    return re.sub(r"(\d),(\d)", r"\1.\2", neu)


# Lötlisten: Bausteine, längere zuerst
LISTE = [
    ("# Lötliste für Streifenraster", "# Soldering list for stripboard"), ("# Lötliste für Lochraster", "# Soldering list for perfboard"),
    ("**Nur für Lochraster mit einzelnen Lötpunkten, nicht für Streifenraster.** Dafür gilt loetliste-streifenraster.md.",
     "**Only for perfboard with separate pads, not for stripboard.** For that, use soldering-list-stripboard.md."),
    ("10 x 8 Löcher, Raster 2,54 mm. Jede Reihe (A bis H) ist ein Kupferstreifen durch die Spalten 1 bis 10.",
     "10 x 8 holes, 2.54 mm pitch. Each row (A to H) is one copper strip through columns 1 to 10."),
    ("10 x 8 Löcher. Reihe A bis H, Spalte 1 bis 10, Blick auf die Bauteilseite, A1 unten links.",
     "10 x 8 holes. Rows A to H, columns 1 to 10, view onto the component side, A1 at the bottom left."),
    ("Blick auf die Bauteilseite, A1 unten links. Die Ecklöcher A1, A10, H1 und H10 bleiben frei.",
     "View onto the component side, A1 at the bottom left. The corner holes A1, A10, H1 and H10 stay empty."),
    ("Ecklöcher A1, A10, H1 und H10 bleiben frei.", "The corner holes A1, A10, H1 and H10 stay empty."),
    ("Streifen trennen (Kupfer rund um das Loch ganz wegbohren)", "Cut the strips (drill away all copper around the hole)"),
    ("Brücke (Silberdraht, Bauteilseite)", "Bridge (bare wire, component side)"), ("(Bus zur Maschine)", "(bus to the machine)"), ("(zur Maschine)", "(to the machine)"),
    ("flache Seite zu Spalte", "flat side towards column"), ("flache Seite zu Reihe", "flat side towards row"),
    ("Kollektor", "Collector"), ("Basis", "Base"), ("Elko", "Capacitor"), ("Lötbrücke", "Solder bridge"), ("Anschluss", "Connection"),
    ("Mitlesen", "Listening"), ("Fernstart", "Remote start"), ("Bauteil", "Part"), ("Löcher", "Holes"), ("Netze", "Nets"), ("Netz", "Net"),
    ("Loch", "Hole"), ("Wert", "Value"), ("| Für |", "| For |"),
]


def liste(t):
    for a, b in LISTE: t = t.replace(a, b)
    return re.sub(r"(\d),(\d)", r"\1.\2", t)

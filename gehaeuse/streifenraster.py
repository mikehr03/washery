"""Lötplan für Streifenraster: 10 x 8 Löcher, 8 Streifen (Reihe A bis H) laufen durch alle 10 Spalten.
Spalte 1 liegt zum ESP, Reihe A zur Gehäuseseite ohne Antennenkabel. Blick auf die Bauteilseite.
Beim Aufruf wird der Plan gegen die Schaltung geprüft, einschließlich der durchgehenden Streifen."""
import englisch

SPALTEN, REIHEN = 10, "ABCDEFGH"
ECKEN = {"A1", "A10", "H1", "H10"}          # hier hält das Gehäuse die Platine
R = {  # Name: (Wert, Loch a, Loch b, Netz a, Netz b)
    "R1": ("4,7 kΩ", "A8", "D8", "D10", "DATA"), "R2": ("10 kΩ", "A9", "E9", "D10", "GND"),
    "R3": ("4,7 kΩ", "A2", "D2", "D9", "Basis Q1"), "R4": ("10 kΩ", "B1", "E1", "Basis Q1", "GND"),
    "R5": ("4,7 kΩ", "C6", "G6", "Kollektor Q1", "Basis Q2"), "R6": ("10 kΩ", "G2", "G5", "+5 V", "Basis Q2"),
    "R7": ("220 Ω", "D7", "H7", "DATA", "Kollektor Q2")}
Q = {  # Name: (Typ, E, B, C, Netze E B C, flache Seite zu Spalte)
    "Q1": ("BC547", "E4", "D4", "C4", "GND", "Basis Q1", "Kollektor Q1", 10),
    "Q2": ("BC557", "F9", "G9", "H9", "+5 V", "Basis Q2", "Kollektor Q2", 1)}
K = {  # Anschluss: (Loch, Netz)
    "C5 5V": ("F2", "+5 V"), "C5 GND": ("E2", "GND"), "C5 D10": ("A5", "D10"), "C5 D9": ("A3", "D9"),
    "Elko +": ("F3", "+5 V"), "Elko –": ("E3", "GND"),
    "+5 V": ("F10", "+5 V"), "GND": ("E10", "GND"), "DATA": ("D10", "DATA")}
BRUECKEN = {"J1": ("F1", "G1", "+5 V"), "J2": ("B3", "D3", "Basis Q1")}   # Silberdraht auf der Bauteilseite
TRENN = ["A4", "D5", "G3"]
LESEN = {"R1", "R2"}                        # reicht zum Mitlesen
ERST_FERNSTART = {"C5 D9"}
SOLL = {"R1": {"DATA", "D10"}, "R2": {"D10", "GND"}, "R3": {"D9", "Basis Q1"}, "R4": {"Basis Q1", "GND"},
        "R5": {"Kollektor Q1", "Basis Q2"}, "R6": {"Basis Q2", "+5 V"}, "R7": {"Kollektor Q2", "DATA"},
        "Q1": ("GND", "Basis Q1", "Kollektor Q1"), "Q2": ("+5 V", "Basis Q2", "Kollektor Q2")}


def xy(loch): return int(loch[1:]), REIHEN.index(loch[0]) + 1


def dazwischen(a, b):
    (x, y), (u, v) = xy(a), xy(b)
    assert x == u or y == v, (a, b)
    n = max(abs(u - x), abs(v - y))
    return [f"{REIHEN[y - 1 + (v - y) // n * i]}{x + (u - x) // n * i}" for i in range(1, n)]


def beine(nur_lesen=False):
    """Alle Lötstellen als (Loch, Netz, Bauteil)."""
    p = [(v[i], v[i + 2], k) for k, v in R.items() if not nur_lesen or k in LESEN for i in (1, 2)]
    p += [(*v, k) for k, v in K.items() if not nur_lesen or k not in ERST_FERNSTART]
    if not nur_lesen:
        p += [(v[i], v[i + 3], k) for k, v in Q.items() for i in (1, 2, 3)]
        p += [(v[i], v[2], k) for k, v in BRUECKEN.items() for i in (0, 1)]
    return p


def kupfer(trenn, bruecken):
    """Ordnet jedem Loch seine leitende Insel zu: Streifen, an Trennstellen geteilt, über Brücken verbunden."""
    insel = {}
    for r in REIHEN:
        n = 0
        for s in range(1, SPALTEN + 1):
            if f"{r}{s}" in trenn: n += 1
            else: insel[f"{r}{s}"] = (r, n)
    for a, b, _ in bruecken:
        alt, neu = insel[a], insel[b]
        insel = {h: neu if i == alt else i for h, i in insel.items()}
    return insel


def pruefe(nur_lesen=False):
    for k, v in R.items(): assert {v[3], v[4]} == SOLL[k], k
    for k, v in Q.items(): assert v[4:7] == SOLL[k], k
    p = beine(nur_lesen); loecher = [h for h, _, _ in p]
    assert len(set(loecher)) == len(loecher), "Loch doppelt belegt"
    assert not set(loecher) & (ECKEN | set(TRENN)), "Bein in Ecke oder Trennstelle"
    insel = kupfer(TRENN, [] if nur_lesen else BRUECKEN.values())
    netz_von, insel_von = {}, {}
    for h, n, k in p:
        assert netz_von.setdefault(insel[h], n) == n, f"Kurzschluss bei {h} ({k}): {n} und {netz_von[insel[h]]}"
        assert insel_von.setdefault(n, insel[h]) == insel[h], f"{n} bei {h} ({k}) nicht verbunden"
    # Auf der Bauteilseite: nichts Blankes liegt über einem fremden Bein, Körper überdecken sich nicht
    flaeche = {}
    for k, a, b in [(k, v[1], v[2]) for k, v in R.items()] + [(k, v[0], v[1]) for k, v in BRUECKEN.items()] + [(k, v[1], v[3]) for k, v in Q.items()]:
        for h in [a, *dazwischen(a, b), b]:
            assert flaeche.setdefault(h, k) == k, f"{k} und {flaeche[h]} kreuzen sich bei {h}"
    for h, _, k in beine():
        assert flaeche.get(h, k) == k, f"{k} liegt unter {flaeche[h]}"
    return True


def liste():
    t = ["# Lötliste für Streifenraster", "",
         "10 x 8 Löcher, Raster 2,54 mm. Jede Reihe (A bis H) ist ein Kupferstreifen durch die Spalten 1 bis 10.",
         "Blick auf die Bauteilseite, A1 unten links. Die Ecklöcher A1, A10, H1 und H10 bleiben frei.", "",
         "Streifen trennen (Kupfer rund um das Loch ganz wegbohren): **" + ", ".join(TRENN) + "**", "",
         "| Brücke (Silberdraht, Bauteilseite) | Löcher | Netz | Für |", "|---|---|---|---|"]
    t += [f"| {k} | {a} – {b} | {n} | Fernstart |" for k, (a, b, n) in BRUECKEN.items()]
    t += ["", "| Bauteil | Wert | Löcher | Netze | Für |", "|---|---|---|---|---|"]
    t += [f"| {k} | {w} | {a} – {b} | {na} – {nb} | {'Mitlesen' if k in LESEN else 'Fernstart'} |" for k, (w, a, b, na, nb) in R.items()]
    t += [f"| {k} | {w} | E {e}, B {b}, C {c}, flache Seite zu Spalte {f} | {ne}, {nb}, {nc} | Fernstart |" for k, (w, e, b, c, ne, nb, nc, f) in Q.items()]
    t += ["", "| Anschluss | Loch | Für |", "|---|---|---|"]
    t += [f"| {k}{' (zur Maschine)' if k in ('+5 V', 'DATA', 'GND') else ''} | {h} | {'Fernstart' if k in ERST_FERNSTART else 'Mitlesen'} |" for k, (h, _) in K.items()]
    return "\n".join(t) + "\n"


if __name__ == "__main__":
    print("Mitlesen in Ordnung:", pruefe(True)); print("Komplett in Ordnung:", pruefe())
    open("loetliste-streifenraster.md", "w").write(liste())
    open("soldering-list-stripboard.md", "w").write(englisch.liste(liste()))

"""Lötplan der Lochrasterplatine: 10 x 8 Löcher, Spalte 1 zum ESP, Reihe 1 zur Seite ohne Kabel (y klein).
Prüft, dass jede Verbindung der Schaltung stimmt und sich Netze nirgends berühren."""
import englisch

P = 2.54
R = {  # Name: (Wert, Loch a, Loch b, Netz a, Netz b)
    "R1": ("4,7 kΩ", (2, 5), (5, 5), "D10", "DATA"), "R2": ("10 kΩ", (2, 1), (2, 4), "GND", "D10"),
    "R3": ("4,7 kΩ", (1, 6), (4, 6), "D9", "B1"), "R4": ("10 kΩ", (3, 1), (3, 4), "GND", "B1"),
    "R5": ("4,7 kΩ", (6, 3), (6, 6), "C1", "B2"), "R6": ("10 kΩ", (9, 5), (9, 8), "B2", "5V"),
    "R7": ("220 Ω", (8, 4), (8, 7), "DATA", "C2")}
Q = {"Q1": ("BC547", (4, 2), (5, 2), (6, 2), "GND", "B1", "C1"),   # E, B, C
     "Q2": ("BC557", (5, 7), (6, 7), (7, 7), "5V", "B2", "C2")}
K = {"C5 5V": ((2, 8), "5V"), "C5 GND": ((1, 2), "GND"), "C5 D10": ((1, 5), "D10"), "C5 D9": ((1, 7), "D9"),
     "Elko +": ((3, 8), "5V"), "Elko –": ((1, 3), "GND"),
     "+5 V": ((10, 7), "5V"), "DATA": ((10, 4), "DATA"), "GND": ((10, 2), "GND")}
W = {  # Lötbrücken auf der Unterseite, je Linienzug
    "GND": [[(2, 1), (9, 1), (9, 2), (10, 2)], [(4, 1), (4, 2)], [(2, 1), (2, 2), (1, 2), (1, 3)]],
    "5V": [[(2, 8), (9, 8), (9, 7), (10, 7)], [(5, 8), (5, 7)]],
    "D10": [[(2, 4), (2, 5), (1, 5)]],
    "DATA": [[(5, 5), (8, 5), (8, 4), (10, 4)]],
    "D9": [[(1, 6), (1, 7)]],
    "B1": [[(3, 4), (5, 4), (5, 2)], [(4, 4), (4, 6)]],
    "C1": [[(6, 2), (6, 3)]],
    "B2": [[(6, 7), (6, 6), (9, 6), (9, 5)]],
    "C2": [[(7, 7), (8, 7)]]}
NUR_LESEN = {"R1", "R2"}


def loecher(zug):
    for (a, b), (c, d) in zip(zug, zug[1:]):
        n = max(abs(c - a), abs(d - b))
        assert a == c or b == d
        for i in range(n + 1):
            yield a + (c - a) // n * i, b + (d - b) // n * i


def pruefe():
    netz = {}
    def setze(h, n, wer):
        assert 1 <= h[0] <= 10 and 1 <= h[1] <= 8 and h not in {(1, 1), (1, 8), (10, 1), (10, 8)}, (h, wer)
        assert netz.setdefault(h, n) == n, f"Kurzschluss {h}: {netz[h]} und {n} ({wer})"
    for n, zuege in W.items():
        for z in zuege:
            for h in loecher(z): setze(h, n, "Brücke")
    pins, belegt = [], set()
    for k, v in R.items(): pins += [(v[1], v[3], k), (v[2], v[4], k)]
    for k, v in Q.items(): pins += [(v[i], v[i + 3], k) for i in (1, 2, 3)]
    for k, v in K.items(): pins.append((*v, k))
    for h, n, k in pins:
        assert h not in belegt, (h, k); belegt.add(h); setze(h, n, k)
    for n, zuege in W.items():   # zusammenhängend und alle Pins dran
        teile = [set(loecher(z)) for z in zuege]; m = teile.pop(0)
        while teile:
            t = next(t for t in teile if t & m); teile.remove(t); m |= t
        assert all(h in m for h, nn, _ in pins if nn == n), n
    soll = {frozenset(x) for x in [("DATA", "D10"), ("D10", "GND"), ("D9", "B1"), ("B1", "GND"), ("C1", "B2"), ("B2", "5V"), ("C2", "DATA")]}
    assert {frozenset(v[3:]) for v in R.values()} == soll
    return True


def liste():
    netz = {"B1": "Basis Q1", "C1": "Kollektor Q1", "B2": "Basis Q2", "C2": "Kollektor Q2", "5V": "+5 V"}
    m = lambda x: netz.get(x, x)
    n = lambda h: "ABCDEFGH"[h[1] - 1] + str(h[0])
    t = ["# Lötliste für Lochraster", "", "**Nur für Lochraster mit einzelnen Lötpunkten, nicht für Streifenraster.** Dafür gilt loetliste-streifenraster.md.", "",
         "10 x 8 Löcher. Reihe A bis H, Spalte 1 bis 10, Blick auf die Bauteilseite, A1 unten links.",
         "Ecklöcher A1, A10, H1 und H10 bleiben frei.", "", "| Bauteil | Wert | Löcher | Netze | Für |", "|---|---|---|---|---|"]
    for k, (w, a, b, na, nb) in R.items():
        t.append(f"| {k} | {w} | {n(a)} – {n(b)} | {m(na)} – {m(nb)} | {'Mitlesen' if k in NUR_LESEN else 'Fernstart'} |")
    for k, (w, e, b, c, *nn) in Q.items():
        t.append(f"| {k} | {w} | E {n(e)}, B {n(b)}, C {n(c)}, flache Seite zu Reihe H | {', '.join(map(m, nn))} | Fernstart |")
    t += ["", "| Lötbrücke | Löcher |", "|---|---|"]
    for k, zuege in W.items():
        t.append(f"| {m(k)} | " + "; ".join("-".join(map(n, dict.fromkeys(loecher(z)))) for z in zuege) + " |")
    t += ["", "| Anschluss | Loch |", "|---|---|"] + [f"| {k + (' (Bus zur Maschine)' if k in ('+5 V', 'DATA', 'GND') else '')} | {n(h)} |" for k, (h, _) in K.items()]
    return "\n".join(t) + "\n"


if __name__ == "__main__":
    print("Lötplan in Ordnung:", pruefe())
    open("loetliste.md", "w").write(liste())
    open("soldering-list-perfboard.md", "w").write(englisch.liste(liste()))

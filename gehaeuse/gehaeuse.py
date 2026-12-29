"""Washery-Gehäuse für XIAO ESP32-C5, zwei Widerstände und Elko.

Aufruf: pip install cadquery trimesh networkx lxml && python gehaeuse.py
Erzeugt unterteil.stl, deckel.stl (beide in Drucklage), washery-gehaeuse.3mf und .step,
dazu dasselbe mit dem Zusatz -komplett: länger und höher, mit Platz für eine Lochrasterplatine
mit Lese- und Startschaltung und für einen ESP mit gekürzten Stiftleisten.
Alle Maße in mm. Innenraum: x ab USB-Ende, y ab der Seite ohne Kabel, z ab Innenboden.
Boardmaße: 21,0 x 17,8 laut Seeed, Höhen nach den Messwerten des Projekts kaack/SlapRF.
"""
import cadquery as cq
import trimesh

# --- Bauteile ---
PCB_L, PCB_B, PCB_D = 21.0, 17.8, 1.1
ELKO_D, ELKO_L = 8.0, 12.0
# --- Gehäuse ---
WAND, BODEN, DECKEL = 2.0, 2.4, 2.4
IX, IY, IZ = 52.0, 27.0, 10.0
SPIEL = 0.2
ECKE, HALTER = 1.8, 1.8       # Auflage und Niederhalter an den Platinenecken
AUFLAGE = 3.0                 # Luft unter der Platine für Lötstellen
BX, BY = 4.4, 2.0             # Lage der Platine
NUT_X, NUT_B, NUT_T = 27.2, 5.6, 1.0   # Kabelbinder außen herum
RAST_Z, RAST = 5.6, 0.45      # Rastnase: Höhe im Innenraum, Überstand
RAST_X = [(9, 19), (33, 43)]
LIPPE, LIPPE_H, LIPPE_LUFT = 1.2, 5.4, 0.15
KABEL_Y, KABEL_B = 18.0, 6.2  # drei Litzen 22 AWG nebeneinander
ANT_Y, ANT_B = 8.0, 1.8       # Antennenkabel
AUS_Z = 4.7                   # Unterkante der Auslässe
KABEL_H, ANT_H = 1.9, 1.5
# --- Fach für die Lochrasterplatine, nur Variante "komplett" ---
ZUSATZ = 0.0                  # Verlängerung, 0 = Lesevariante ohne Fach
LR_L, LR_B, LR_D = 25.4, 20.3, 1.6     # Lochraster mit 10 x 8 Löchern
LR_X, LR_Y, LR_Z = 42.0, 2.0, 2.5      # Lage, Luft darunter für Lötstellen
TEXTE = [("WASHERY", 11.6, 0, 4.4), ("KEIN USB", 41.8, 4, 4.4), ("230 V", 41.8, -4, 4.4)]


def variante_komplett():
    """Stellt die Maße auf die Variante mit Lochrasterplatine um."""
    global ZUSATZ, IX, IZ, NUT_X, RAST_Z, RAST_X, TEXTE, AUFLAGE, ECKE, HALTER, KABEL_Y, ANT_Y
    ZUSATZ = 27.0
    IX, IZ = IX + ZUSATZ, 12.0
    AUFLAGE, ECKE, HALTER = 4.5, 1.4, 1.6
    KABEL_Y, ANT_Y = 12.0, 22.0
    RAST_Z = IZ - 4.4
    RAST_X = [(9, 19), (60, 70)]
    NUT_X = 36.0
    TEXTE = [("WASHERY", 15.6, 0, 4.8), ("KEIN USB", 59, 4, 5), ("230 V", 59, -4, 5)]


def lochraster_ecken(z0, z1, tiefe=1.8):
    """Vier Klötze unter bzw. über den Ecken des Lochrasters."""
    return [box(x, x + tiefe, y, y + tiefe, z0, z1)
            for x in (LR_X, LR_X + LR_L - tiefe) for y in (LR_Y, LR_Y + LR_B - tiefe)]


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def keil(x0, x1, y, z, t, richtung):
    """Dreieckige Leiste entlang x, Spitze ragt um t in richtung (+1/-1) y."""
    return (cq.Workplane("YZ").polyline([(y, z - t), (y + richtung * t, z), (y, z + t)]).close()
            .extrude(x1 - x0).translate((x0, 0, 0)))


def ring(x0):
    """Aussparung für den Kabelbinder oben und unten."""
    return x0 - NUT_B / 2, x0 + NUT_B / 2


def unterteil():
    k = box(-WAND, IX + WAND, -WAND, IY + WAND, -BODEN, IZ).edges("|Z").fillet(3)
    # Ösen für Kabelbinder an beiden Enden
    for x0, x1, s0, s1 in [(-WAND - 7, 2, -WAND - 4.6, -WAND - 2.4), (IX - 2, IX + WAND + 7, IX + WAND + 2.4, IX + WAND + 4.6)]:
        o = box(x0, x1, IY / 2 - 7, IY / 2 + 7, -BODEN, 0.6).edges("|Z").fillet(1.9)
        k = k.union(o.cut(box(s0, s1, IY / 2 - 3, IY / 2 + 3, -9, 9)))
    k = k.cut(box(0, IX, 0, IY, 0, IZ + 1).edges("|Z").fillet(1))
    n0, n1 = ring(NUT_X)
    k = k.cut(box(n0, n1, -9, IY + 9, -BODEN - 1, -BODEN + NUT_T))
    # Platine: vier Auflagen, Führungen außen herum
    x0, x1, y0, y1 = BX, BX + PCB_L, BY, BY + PCB_B
    oben = AUFLAGE + PCB_D - 0.1
    for ya, yb, fa, fb in [(y0, y0 + 2.4, 0, y0 - SPIEL), (y1 - 2.4, y1, y1 + SPIEL, y1 + SPIEL + 1.4)]:
        a, b = min(ya, fa), max(yb, fb)
        k = k.union(box(x0 - 1.6, x0 + ECKE, ya, yb, 0, AUFLAGE))
        k = k.union(box(x1 - ECKE, x1 + 1.6, ya, yb, 0, AUFLAGE))
        k = k.union(box(x0 - 1.6, x0 + 1.8, fa, fb, 0, oben)).union(box(x1 - 1.8, x1 + 1.6, fa, fb, 0, oben))
        k = k.union(box(x0 - 1.6, x0 - SPIEL, a, b, 0, oben)).union(box(x1 + SPIEL, x1 + 1.6, a, b, 0, oben))
    # Elko liegend, Anschlüsse zur Kabelseite
    e0 = 29.2
    for x in (e0, e0 + 1.2 + ELKO_D + 0.6):
        k = k.union(box(x, x + 1.2, 1.8, 13, 0, 4.5))
    # Zugentlastung: Brücke, der Kabelbinder läuft unten durch
    bx = 42.5 + ZUSATZ
    br = box(bx, bx + 8, KABEL_Y - 4.5, KABEL_Y + 4.5, 0, AUS_Z)
    k = k.union(br.cut(box(bx + 1.5, bx + 6.5, 0, IY, 0, 2.4)))
    if ZUSATZ:
        for ecke in lochraster_ecken(0, LR_Z):
            k = k.union(ecke)
        lx0, lx1, hoch = LR_X - 0.4, LR_X + LR_L + 0.4, LR_Z + LR_D - 0.2
        ly = LR_Y + LR_B + 0.4
        for x, x2 in ((lx0 - 1.2, lx0 - 1.2), (lx1, lx1 - 3)):
            k = k.union(box(x, x + 1.2, 0, 4.5, 0, hoch)).union(box(x, x + 1.2, ly - 3, ly + 1.2, 0, hoch))
            k = k.union(box(x2, x2 + 4.2, ly, ly + 1.2, 0, hoch))
    # Auslässe, oben offen
    for y, b in [(KABEL_Y, KABEL_B), (ANT_Y, ANT_B)]:
        k = k.cut(box(IX - 0.01, IX + WAND + 1, y - b / 2, y + b / 2, AUS_Z, IZ + 1))
    # Kerbe zum Aufhebeln mit einem flachen Schraubendreher
    k = k.cut(box(-WAND - 1, -0.9, IY / 2 - 5, IY / 2 + 5, IZ - 1.2, IZ + 1))
    for a, b in RAST_X:
        k = k.cut(keil(a - 0.5, b + 0.5, 0, RAST_Z, RAST + 0.1, -1)).cut(keil(a - 0.5, b + 0.5, IY, RAST_Z, RAST + 0.1, 1))
    return k


def deckel(schrift=True):
    """In Einbaulage, Innenseite bei z = IZ."""
    k = box(-WAND, IX + WAND, -WAND, IY + WAND, IZ, IZ + DECKEL).edges("|Z").fillet(3).faces(">Z").edges().chamfer(0.6)
    l, u = LIPPE_LUFT, IZ - LIPPE_H
    k = k.union(box(3, IX - 3, l, l + LIPPE, u, IZ)).union(box(3, IX - 3, IY - l - LIPPE, IY - l, u, IZ))
    k = k.union(box(l, l + LIPPE, 3, IY - 3, u + 1, IZ))
    for a, b in RAST_X:
        k = k.union(keil(a, b, l, RAST_Z, RAST, -1)).union(keil(a, b, IY - l, RAST_Z, RAST, 1))
    # Niederhalter auf die Platinenecken
    unten = AUFLAGE + PCB_D + 0.15
    for ya, yb in [(BY + 0.2, BY + 2.4), (BY + PCB_B - 2.4, BY + PCB_B + 1.2)]:
        k = k.union(box(BX - 1.6, BX + HALTER, ya, yb, unten, IZ)).union(box(BX + PCB_L - HALTER, BX + PCB_L + 1.6, ya, yb, unten, IZ))
    # Niederhalter Elko
    k = k.union(box(30.6, 38.8, 6, 7.2, ELKO_D + 0.6, IZ))
    if ZUSATZ:
        for ecke in lochraster_ecken(LR_Z + LR_D + 0.3, IZ):
            k = k.union(ecke)
    # Zungen verschließen die Auslässe bis auf den Kabelquerschnitt
    for y, b, h in [(KABEL_Y, KABEL_B, KABEL_H), (ANT_Y, ANT_B, ANT_H)]:
        k = k.union(box(IX, IX + WAND, y - b / 2 + 0.15, y + b / 2 - 0.15, AUS_Z + h, IZ))
    n0, n1 = ring(NUT_X)
    k = k.cut(box(n0, n1, -9, IY + 9, IZ + DECKEL - NUT_T, IZ + 9))
    if schrift:
        for txt, x, y, g in TEXTE:
            k = k.cut(cq.Workplane("XY").workplane(offset=IZ + DECKEL - 0.5).center(x, IY / 2 + y)
                      .text(txt, g, 1, kind="bold"))
    return k


def drucklage(d):
    return d.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, IY, IZ + DECKEL))


def ausgabe(zusatz=""):
    u, d = unterteil(), deckel()
    ud, dd = u.translate((0, 0, BODEN)), drucklage(d)
    fein = dict(tolerance=0.02, angularTolerance=0.15)
    cq.exporters.export(ud, f"unterteil{zusatz}.stl", **fein)
    cq.exporters.export(dd, f"deckel{zusatz}.stl", **fein)
    szene = trimesh.Scene()
    for name, y in (("unterteil", 0), ("deckel", IY + 12)):
        netz = trimesh.load(f"{name}{zusatz}.stl")
        netz.apply_translation((0, y, 0))
        szene.add_geometry(netz, node_name=name, geom_name=name)
    szene.export(f"washery-gehaeuse{zusatz}.3mf")
    zus = cq.Assembly()
    zus.add(u, name="unterteil").add(d, name="deckel")
    zus.export(f"washery-gehaeuse{zusatz}.step")


if __name__ == "__main__":
    ausgabe()
    variante_komplett()
    ausgabe("-komplett")

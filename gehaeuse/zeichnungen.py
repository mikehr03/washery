"""Zeichnet Maßzeichnung, Lageplan, Lötpläne und Schaltpläne als SVG aus den Maßen in gehaeuse.py und platine.py,
jeweils auf Deutsch und mit dem Zusatz -en auf Englisch (Texte in englisch.py)."""
import importlib
import englisch
import gehaeuse
import platine as L
import streifenraster as S

GRAU, BLAU, TXT = "#5b6673", "#1f5fa8", "#1b2430"
NETZ = {"5V": "#d3302f", "GND": "#222222", "DATA": "#c79a00", "D10": "#2e8b57", "D9": "#7b3fb5",
        "B1": "#1f77b4", "C1": "#e07b1a", "B2": "#0c9aa8", "C2": "#b0397b"}


class Bild:
    englisch = False
    def __init__(s, b, h): s.b, s.h, s.t = b, h, []
    def add(s, x): s.t.append(x)
    def rect(s, x, y, w, h, f="none", st=GRAU, sw=2, r=0, op=1, dash=""):
        s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}" opacity="{op}" stroke-dasharray="{dash}"/>')
    def line(s, pts, st=GRAU, sw=2, dash="", extra=""):
        s.add(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{st}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash}" {extra}/>')
    def pfad(s, d, st, sw): s.add(f'<path d="{d}" fill="none" stroke="{st}" stroke-width="{sw}" stroke-linecap="round"/>')
    def kreis(s, x, y, r, f, st="none", sw=0): s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>')
    def text(s, x, y, t, g=26, f=TXT, a="middle", w=400, rot=0, halo=False):
        if s.englisch: t = englisch.en(t)
        h = ' paint-order="stroke" stroke="#fff" stroke-width="7" stroke-linejoin="round"' if halo else ""
        s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{g}" fill="{f}" text-anchor="{a}" font-weight="{w}" transform="rotate({rot} {x:.1f} {y:.1f})"{h}>{t}</text>')
    def mass(s, x0, y0, x1, y1, t, ab=0, seite=1):
        """Maßlinie; ab = Länge der Hilfslinien zum Körper."""
        s.line([(x0, y0), (x1, y1)], BLAU, 2, extra='marker-start="url(#p)" marker-end="url(#p)"')
        if y0 == y1:
            for x in (x0, x1): s.line([(x, y0 + 6 * (1 if ab < 0 else -1) * -1), (x, y0 + ab)], BLAU, 1)
            s.text((x0 + x1) / 2, y0 - 9, t, 25, BLAU, w=600, halo=True)
        else:
            for y in (y0, y1): s.line([(x0, y), (x0 + ab, y)], BLAU, 1)
            s.text(x0 - 10 if seite > 0 else x0 + 28, (y0 + y1) / 2, t, 25, BLAU, w=600, rot=-90, halo=True)
    def save(s, n):
        open(n + ("-en" if s.englisch else "") + ".svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.b} {s.h}" width="{s.b}" height="{s.h}" font-family="DejaVu Sans, Arial, sans-serif"><defs><marker id="p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9z" fill="{BLAU}"/></marker></defs><rect width="100%" height="100%" fill="#fff"/>' + "".join(s.t) + "</svg>")


def variante(komplett):
    g = importlib.reload(gehaeuse)
    if komplett: g.variante_komplett()
    return g


def z(v): return f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def koerper(b, g, ox, oy, m):
    """Draufsicht ohne Deckel. Gibt Umrechnung Innenraum -> Bild zurück."""
    X = lambda x: ox + (x + g.WAND + 7) * m
    Y = lambda y: oy + (g.IY + g.WAND - y) * m
    for x0 in (-g.WAND - 7, g.IX + g.WAND):
        b.rect(X(x0), Y(g.IY / 2 + 7), 7 * m, 14 * m, "#dfe3e8", GRAU, 2, 1.9 * m)
        s0 = -g.WAND - 4.6 if x0 < 0 else g.IX + g.WAND + 2.4
        b.rect(X(s0), Y(g.IY / 2 + 3), 2.2 * m, 6 * m, "#fff")
    b.rect(X(-g.WAND), Y(g.IY + g.WAND), (g.IX + 2 * g.WAND) * m, (g.IY + 2 * g.WAND) * m, "#c3cad2", GRAU, 3, 3 * m)
    b.rect(X(0), Y(g.IY), g.IX * m, g.IY * m, "#f3f5f7", GRAU, 2, m)
    for y, w in ((g.KABEL_Y, g.KABEL_B), (g.ANT_Y, g.ANT_B)):
        b.rect(X(g.IX) - 1, Y(y + w / 2), g.WAND * m + 2, w * m, "#fff", GRAU, 2)
    return X, Y


def masszeichnung():
    b = Bild(2000, 2060); m = 14
    b.text(1000, 58, "Washery-Gehäuse: Maße in mm", 40, w=700)
    oy = 130
    for komplett, titel in ((True, "Komplett: Mitlesen und Fernstart (dieses drucken)"), (False, "Klein: nur Mitlesen, ohne Platz für den Fernstart")):
        g = variante(komplett); A = g.IX + 2 * g.WAND; H = g.BODEN + g.IZ + g.DECKEL
        ox = (2000 - (A + 14) * m) / 2
        b.text(1000, oy + 10, titel, 32, w=700)
        b.text(1000, oy + 46, f"Oben Draufsicht ohne Deckel, unten Seitenansicht. Wand {z(g.WAND)}, Boden und Deckel je {z(g.BODEN)}", 24, GRAU)
        X, Y = koerper(b, g, ox, oy + 150, m)
        b.mass(X(-g.WAND), Y(g.IY + g.WAND) - 40, X(g.IX + g.WAND), Y(g.IY + g.WAND) - 40, f"außen {z(A)}", 40)
        b.mass(X(0), Y(g.IY / 2 + 9), X(g.IX), Y(g.IY / 2 + 9), f"innen {z(g.IX)}")
        b.mass(X(-g.WAND - 7), Y(-g.WAND) + 58, X(g.IX + g.WAND + 7), Y(-g.WAND) + 58, f"mit Ösen {z(A + 14)}", -150)
        b.mass(X(-g.WAND - 7) - 50, Y(-g.WAND), X(-g.WAND - 7) - 50, Y(g.IY + g.WAND), f"außen {z(g.IY + 2 * g.WAND)}", 50 + 7 * m)
        b.mass(X(14), Y(0), X(14), Y(g.IY), f"innen {z(g.IY)}")
        b.text(X(g.IX + g.WAND + 8.5), Y(g.KABEL_Y) + (52 if komplett else 8), "3 Litzen", 22, a="start")
        b.text(X(g.IX + g.WAND + 8.5), Y(g.ANT_Y) + 8, "Antenne", 22, a="start")
        sy = Y(-g.WAND) + 150
        Z = lambda h: sy + (g.IZ + g.DECKEL - h) * m
        for x0 in (-g.WAND - 7, g.IX + g.WAND): b.rect(X(x0), Z(0.6), 7 * m, (0.6 + g.BODEN) * m, "#dfe3e8")
        b.rect(X(-g.WAND), Z(g.IZ), A * m, (g.IZ + g.BODEN) * m, "#c3cad2", GRAU, 3)
        b.rect(X(-g.WAND), Z(g.IZ + g.DECKEL), A * m, g.DECKEL * m, "#8fb9e6", GRAU, 3)
        for h in (g.IZ + g.DECKEL, -g.BODEN + g.NUT_T): b.rect(X(g.NUT_X - g.NUT_B / 2), Z(h), g.NUT_B * m, g.NUT_T * m, "#fff", GRAU, 1.5)
        b.rect(X(0), Z(g.IZ), g.IX * m, g.IZ * m, "none", GRAU, 2, 0, 1, "9 7")
        b.mass(X(-g.WAND - 7) - 50, Z(-g.BODEN), X(-g.WAND - 7) - 50, Z(g.IZ + g.DECKEL), f"{z(H)}", 50 + 7 * m)
        b.mass(X(8), Z(0), X(8), Z(g.IZ), f"innen {z(g.IZ)}")
        b.text(X(g.NUT_X), Z(-g.BODEN) + 32, f"Rille {z(g.NUT_B)} breit für Kabelbinder", 22, GRAU)
        oy = Z(-g.BODEN) + 130
    b.h = int(oy - 40); b.save("masszeichnung")


def lageplan():
    b = Bild(2000, 1700); m = 18
    b.text(1000, 58, "Lageplan: Blick von oben ins offene Gehäuse", 40, w=700)
    oy = 100
    for komplett in (True, False):
        g = variante(komplett); ox = (2000 - (g.IX + 18) * m) / 2 - (40 if komplett else 0)
        b.text(1000, oy + 22, "Komplett: Mitlesen und Fernstart (dieses drucken)" if komplett else "Klein: nur Mitlesen", 32, w=700)
        X, Y = koerper(b, g, ox, oy + 60, m)
        bx, by = g.BX, g.BY
        b.rect(X(bx), Y(by + g.PCB_B), g.PCB_L * m, g.PCB_B * m, "#24453a", "#13261f", 2, 6)
        b.rect(X(bx - 2.5), Y(by + 13.37), 7.5 * m, 8.94 * m, "#cfd3d8", GRAU, 2, 14)
        b.rect(X(bx + 5.6), Y(by + 14), 9.6 * m, 9.4 * m, "#cfd3d8", GRAU, 2, 4)
        b.text(X(bx + 10.4), Y(by + 9.4), "XIAO", 24, w=700); b.text(X(bx + 10.4), Y(by + 7.6), "ESP32-C5", 22)
        b.text(X(bx + 1.2), Y(by + 8.4), "USB", 22, w=600)
        pin = lambda i: (X(bx + 10.5 + (i - 3) * 2.54), Y(by + g.PCB_B - 1.3))
        for i, n in enumerate(["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]):
            b.kreis(*pin(i), 9, "#e8c15a")
        ax, ay = X(bx + 19.4), Y(by + 9); b.kreis(ax, ay, 12, "#e8c15a", "#7a6320", 2)
        b.rect(X(30.7), Y(13.8), 8 * m, 12 * m, "#33479e", "#1d2a63", 2, 8)
        b.rect(X(30.7), Y(13.8) + 0, 1.6 * m, 12 * m, "#c9d1f0", "none", 0, 8)
        b.text(X(35.4), Y(3.9), "Elko C1", 22, "#fff", w=600); b.text(X(35.4), Y(2.4), "470 µF", 20, "#fff")
        b.text(X(31.5), Y(6), "–", 34, w=700); b.text(X(37.4), Y(11.6), "+", 34, "#fff", w=700)
        zx = 42.5 + g.ZUSATZ
        b.rect(X(zx), Y(g.KABEL_Y + 4.5), 8 * m, 9 * m, "#aab4bf", GRAU, 2, 3)
        aus = lambda i: Y(g.KABEL_Y + i * 1.85); ende = X(g.IX + g.WAND + 7.5)
        def kabel(p, q, st, sw=.95 * m, h1=0, h2=None):
            mx = (p[0] + q[0]) / 2
            b.pfad(f"M{p[0]:.0f},{p[1]:.0f} C{mx:.0f},{p[1] + h1:.0f} {mx:.0f},{q[1] + (h2 or 0):.0f} {q[0]:.0f},{q[1]:.0f}", st, sw)
        if komplett:
            b.rect(X(g.LR_X), Y(g.LR_Y + g.LR_B), g.LR_L * m, g.LR_B * m, "#d9a868", "#8a6231", 2, 4)
            loch = lambda h: (X(g.LR_X + 1.27 + (h[0] - 1) * 2.54), Y(g.LR_Y + 1.26 + (h[1] - 1) * 2.54))
            for i in range(1, 11):
                for j in range(1, 9): b.kreis(*loch((i, j)), 4, "#a87a3f")
            mitte = X(g.LR_X + g.LR_L / 2); b.rect(mitte - 150, Y(15.7), 300, 122, "#f1dab8", "none", 0, 10)
            b.text(mitte, Y(13.4), "Streifenraster", 26, w=700); b.text(mitte, Y(11.6), "R1 bis R7, Q1, Q2", 23); b.text(mitte, Y(10), "siehe Lötplan", 20)
            schilder = [(X(39.6), Y(17.4), "5V an F2"), (X(42.4), Y(11.6), "GND an E2"), (X(46.5), Y(3.6), "D9 an A3"), (X(56.5), Y(3.6), "D10 an A5")]
            for n, i, st in (("C5 5V", 0, "5V"), ("C5 GND", 1, "GND"), ("C5 D10", 3, "D10"), ("C5 D9", 4, "D9")):
                kabel(pin(i), loch(S.xy(S.K[n][0])), NETZ[st], .55 * m, -34 if i < 2 else -16)
            for n, x in (("Elko –", 32.5), ("Elko +", 36.8)): kabel((X(x), Y(13.8)), loch(S.xy(S.K[n][0])), "#8b93a0", 6, -30)
            for n, i, st in (("+5 V", 1, "5V"), ("GND", 0, "GND"), ("DATA", -1, "DATA")):
                p = loch(S.xy(S.K[n][0])); kabel(p, (X(zx), aus(i)), NETZ[st]); b.line([(X(zx), aus(i)), (ende, aus(i))], NETZ[st], .95 * m)
            b.pfad(f"M{ax:.0f},{ay:.0f} C{X(29):.0f},{Y(12):.0f} {X(33):.0f},{Y(24.7):.0f} {X(42):.0f},{Y(24.7):.0f} L{X(68):.0f},{Y(24.7):.0f} C{X(73):.0f},{Y(24.7):.0f} {X(74):.0f},{Y(g.ANT_Y):.0f} {X(g.IX):.0f},{Y(g.ANT_Y):.0f} L{ende:.0f},{Y(g.ANT_Y):.0f}", "#777", 8)
        else:
            for x, n in ((9.5, "R2"), (18, "R1")):
                b.rect(X(x), Y(24.8), 6.5 * m, 2.4 * m, "#ead2a8", "#8a6231", 2, 12); b.text(X(x + 3.25), Y(23) , n, 22, w=600)
            b.line([pin(3), (X(17), Y(22.4)), (X(17), Y(23.6))], NETZ["D10"], 7); b.line([(X(16), Y(23.6)), (X(18), Y(23.6))], NETZ["D10"], 7)
            b.line([(X(9.5), Y(23.6)), (X(8.6), Y(23.6)), pin(1)], NETZ["GND"], 7)
            for x, q in ((32.5, (X(34.5), Y(17.2))), (36.8, (X(37.5), Y(18)))): b.line([(X(x), Y(13.8)), q], "#8b93a0", 6)
            for i, st, j in ((0, "5V", 0), (1, "GND", -1)):
                kabel(pin(i), (X(zx), aus(j)), NETZ[st], .7 * m, -46 if i == 0 else 36)
                b.line([(X(zx), aus(j)), (ende, aus(j))], NETZ[st], .95 * m)
            kabel((X(24.5), Y(23.6)), (X(zx), aus(1)), NETZ["DATA"], .8 * m); b.line([(X(zx), aus(1)), (ende, aus(1))], NETZ["DATA"], .95 * m)
            b.pfad(f"M{ax:.0f},{ay:.0f} C{X(31):.0f},{Y(12):.0f} {X(40):.0f},{Y(g.ANT_Y):.0f} {X(g.IX):.0f},{Y(g.ANT_Y):.0f} L{ende:.0f},{Y(g.ANT_Y):.0f}", "#777", 8)
        if komplett:
            for x, y, t in schilder: b.text(x, y, t, 20, w=700, halo=True)
        for i, n in enumerate(["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]):
            b.text(pin(i)[0], Y(by + g.PCB_B + .7), n, 16, w=600, halo=True)
        b.line([(X(zx + 4), Y(g.KABEL_Y + 5.4)), (X(zx + 4), Y(g.KABEL_Y - 5.4))], "#fff", 26); b.line([(X(zx + 4), Y(g.KABEL_Y + 5.4)), (X(zx + 4), Y(g.KABEL_Y - 5.4))], "#4a4f57", 20)
        b.text(X(zx + 4), Y(g.KABEL_Y - 7.6) , "Kabelbinder", 20)
        for i, n in ((1, "+5 V" if komplett else "DATA"), (0, "GND" if komplett else "+5 V"), (-1, "DATA" if komplett else "GND")):
            b.text(ende + 10, aus(i) + 8 - i * 4, n, 22, a="start", w=600)
        b.text(ende + 10, Y(g.ANT_Y) + 8, "Antenne", 22, a="start")
        oy = Y(-g.WAND) + 60
    b.h = int(oy); b.save("lageplan")


def loetplan():
    b = Bild(2000, 1560); m = 142; ox, oy = 440, 1400
    H = lambda h: (ox + (h[0] - 1) * m, oy - (h[1] - 1) * m)
    b.text(1000, 58, "Nur für Lochraster mit einzelnen Lötpunkten, 10 x 8 Löcher", 40, w=700)
    b.text(1000, 100, "NICHT für Streifenraster! Bauteilseite. Dicke Linien: Lötbrücken unten. Mitlesen: nur R1, R2, Elko. Rest: Fernstart.", 24, GRAU)
    b.rect(ox - 80, oy - 7 * m - 80, 9 * m + 160, 7 * m + 160, "#f3e3c6", "#8a6231", 3, 12)
    for n, zuege in L.W.items():
        for zug in zuege: b.line([H(h) for h in zug], NETZ[n], 18)
    for i in range(1, 11):
        b.text(H((i, 1))[0], oy + 118, str(i), 26, GRAU, w=600)
        for j in range(1, 9):
            ecke = i in (1, 10) and j in (1, 8)
            if ecke: b.rect(H((i, j))[0] - 48, H((i, j))[1] - 48, 96, 96, "#c3cad2", GRAU, 2, 8); b.text(*[H((i, j))[0], H((i, j))[1] + 8], "frei", 24)
            else: b.kreis(*H((i, j)), 10, "#fff", "#8a6231", 3)
    for j in range(1, 9): b.text(ox - 108, H((1, j))[1] + 9, "ABCDEFGH"[j - 1], 28, GRAU, w=600)
    for k, (wert, a, c, na, nc) in L.R.items():
        (x0, y0), (x1, y1) = H(a), H(c); gruen = k in L.NUR_LESEN
        b.line([(x0, y0), (x1, y1)], "#8b93a0", 7)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; lg, q = 6.5 / 2.54 * m / 1.25, 100
        w, h = (lg, q) if y0 == y1 else (q, lg)
        b.rect(cx - w / 2, cy - h / 2, w, h, "#fffaf0", "#1f9d55" if gruen else "#8a6231", 8 if gruen else 3, 26, .97)
        if y0 == y1: b.text(cx, cy - 6, k, 32, w=700); b.text(cx, cy + 30, wert, 28)
        else: b.text(cx - 8, cy, k, 32, w=700, rot=-90); b.text(cx + 30, cy, wert, 28, rot=-90)
        for p in (H(a), H(c)): b.kreis(*p, 13, "#8b93a0", "#444", 2)
    for k, (typ, e, bb, c, *_ ) in L.Q.items():
        x, y = H(bb); r = 152
        b.add(f'<path d="M{x - r},{y - 46} L{x + r},{y - 46} C{x + r + 14},{y + 88} {x + 90},{y + 142} {x},{y + 142} C{x - 90},{y + 142} {x - r - 14},{y + 88} {x - r},{y - 46}z" fill="#30343a" stroke="#000" stroke-width="3" opacity=".95"/>')
        for p, n in ((e, "E"), (bb, "B"), (c, "C")): px, py = H(p); b.kreis(px, py, 13, "#d5d9de"); b.text(px + (30 if n != "C" else -30), py - 12, n, 26, "#fff", w=700)
        b.text(x, y + 66, k, 32, "#fff", w=700); b.text(x, y + 104, typ, 28, "#fff")
    for k, (h, n) in L.K.items():
        x, y = H(h); b.kreis(x, y, 21, NETZ[n], "#fff", 4)
        links = h[0] <= 3; name = {"C5 5V": "5V vom C5", "C5 GND": "GND vom C5", "C5 D10": "D10 vom C5", "C5 D9": "D9 vom C5", "Elko +": "Elko +", "Elko –": "Elko – (Streifen)"}.get(k, k + " zur Maschine")
        if h[1] == 8: b.line([(x, y), (x, y - 100)], NETZ[n], 7); b.text(x + (12 if k == "Elko +" else 0), y - 112, name, 24, NETZ[n], "start" if k == "Elko +" else "end", 700)
        elif links: b.line([(x, y), (ox - 140, y - 40)], NETZ[n], 7); b.text(ox - 148, y - 36, name.replace(" (Streifen)", ""), 25, NETZ[n], "end", 700)
        else: b.line([(x, y), (x + 100, y)], NETZ[n], 7); b.text(x + 108, y - 2, k, 28, NETZ[n], "start", 700); b.text(x + 108, y + 24, "zur Maschine", 20, NETZ[n], "start")
    b.save("loetplan")


SCHWARZ, KARTE, HELL, TINTE = "#1b2430", "#f7f3ea", "#d5dae0", "#123a6b"
ZWECK = {  # wofür das Teil da ist
    "R1": "Spannungsteiler: macht aus 5 V rund 3,4 V", "R2": "Spannungsteiler, zweite Hälfte",
    "R3": "steuert Q1 an", "R4": "hält Q1 sicher aus", "R5": "steuert Q2 an", "R6": "hält Q2 sicher aus",
    "R7": "begrenzt den Strom beim Senden", "Q1": "schaltet Q2", "Q2": "schaltet DATA auf 5 V",
    "J1": "bringt +5 V zu R6", "J2": "verbindet beide Hälften der Basis Q1",
    "Elko +": "Puffer: langes Bein", "Elko –": "Puffer: kurzes Bein, Streifen am Becher",
    "C5 5V": "Strom für den C5", "C5 GND": "Masse für den C5", "C5 D10": "Mitlesen, zum Pin D10", "C5 D9": "Fernstart, zum Pin D9",
    "+5 V": "Litze zur Maschine", "GND": "Litze zur Maschine", "DATA": "Litze zur Maschine"}
STUFE1 = ["R1", "R2", "C5 5V", "C5 GND", "C5 D10", "Elko +", "Elko –", "+5 V", "GND", "DATA"]
STUFE2 = ["J1", "J2", "R3", "R4", "R5", "R6", "R7", "Q1", "Q2", "C5 D9"]


def name(k):
    if k.startswith("C5 "): return f"Litze {k[3:]}"
    if k in ("+5 V", "GND", "DATA"): return f"Litze {k}"
    return k


def zeile(k):
    """Teil, Wert, Löcher, Zweck für die Tabelle, direkt aus dem Lötplan."""
    if k in S.R: return k, S.R[k][0], f"{S.R[k][1]} und {S.R[k][2]}", ZWECK[k]
    if k in S.Q: return k, S.Q[k][0], f"E in {S.Q[k][1]}, B in {S.Q[k][2]}, C in {S.Q[k][3]}", ZWECK[k]
    if k in S.BRUECKEN: return k, "Silberdraht", f"{S.BRUECKEN[k][0]} und {S.BRUECKEN[k][1]}", ZWECK[k]
    return name(k), "470 µF" if k.startswith("Elko") else "vom C5" if k.startswith("C5") else "30 cm", S.K[k][0], ZWECK[k]


def nummer(b, x, y, n, alt=False):
    b.kreis(x, y, 25, "#fff" if alt else TINTE, TINTE, 3); b.text(x, y + 10, str(n), 28, TINTE if alt else "#fff", w=700)


def tabelle(b, y, namen):
    xs = (90, 150, 410, 670, 1200)
    for x, t in zip(xs[1:], ("Teil", "Wert", "Loch", "Wofür")): b.text(x, y, t, 28, GRAU, "start", 700)
    for i, k in enumerate(namen):
        yy = y + 54 + i * 54
        if i % 2 == 0: b.rect(50, yy - 36, 1900, 54, "#f1f4f7", "none", 0)
        nummer(b, xs[0], yy - 9, i + 1)
        for x, t, w in zip(xs[1:], zeile(k), (700, 400, 700, 400)): b.text(x, yy, t, 30, TXT, "start", w)
    return y + 54 * (len(namen) + 1) + 30


def schritte(b, y, titel, zeilen):
    b.text(60, y, titel, 34, TXT, "start", 700)
    for i, t in enumerate(zeilen): b.text(60, y + 50 + i * 44, t, 29, TXT, "start")
    return y + 50 + len(zeilen) * 44


def platte(b, H, m, unten=False):
    xs = [H(h)[0] for h in ("A1", "A10")]; x0, x1 = min(xs), max(xs); y0, y1 = H("H1")[1], H("A1")[1]
    b.rect(x0 - 76, y0 - 76, x1 - x0 + 152, y1 - y0 + 152, KARTE, "#7a6a4a", 3, 10)
    insel = S.kupfer(S.TRENN, [])
    for r in S.REIHEN:
        for i in sorted({v for v in insel.values() if v[0] == r}):
            sp = [int(h[1:]) for h, v in insel.items() if v == i]
            p, q = sorted((H(f"{r}{min(sp)}")[0], H(f"{r}{max(sp)}")[0]))
            b.rect(p - m * .43, H(f"{r}1")[1] - m * .37, q - p + m * .86, m * .74, "#bcc4cd" if unten else "#e3e7eb", "#8b95a1" if unten else "#c5ccd4", 2, 6)
        b.text(x0 - 104, H(f"{r}1")[1] + 12, r, 36, TXT, w=700)
        for s in range(1, 11):
            h = f"{r}{s}"; x, y = H(h)
            if h in S.ECKEN: b.text(x, y + 9, "frei", 25, GRAU)
            elif h not in S.TRENN: b.kreis(x, y, 9, "#fff", "#7c8792", 2.5)
    for s in range(1, 11): b.text(H(f"A{s}")[0], y1 + 116, str(s), 32, TXT, w=700)
    for t in S.TRENN: kreuz(b, *H(t), 24)


def kreuz(b, x, y, r):
    b.rect(x - r - 6, y - r - 6, 2 * r + 12, 2 * r + 12, "#fff", SCHWARZ, 3, 4)
    for s in (1, -1): b.line([(x - r + 4, y - s * (r - 4)), (x + r - 4, y + s * (r - 4))], SCHWARZ, 7)


def bauteile(b, H, m, stufe):
    """Stufe 1: nur Mitlesen. Stufe 2: Mitlesen blass mit gestricheltem Rand, Fernstart kräftig mit Nummer."""
    nr = {k: i + 1 for i, k in enumerate(STUFE1 if stufe == 1 else STUFE2)}
    neu = lambda k: k in nr
    st = lambda k: SCHWARZ if neu(k) else "#87919d"
    for k, (typ, e, bb, c, *_, seite) in S.Q.items():
        if not neu(k): continue
        x, y = H(bb); s = 1 if seite == 10 else -1; r = 174; f = x + s * 68; g = x - s * 134
        b.add(f'<path d="M{f},{y - r} L{f},{y + r} C{x - s * 60},{y + r + 12} {g},{y + 92} {g},{y} C{g},{y - 92} {x - s * 60},{y - r - 12} {f},{y - r}z" fill="#fff" stroke="{SCHWARZ}" stroke-width="5"/>')
        b.line([(f, y - r), (f, y + r)], SCHWARZ, 13)
        for h, n in ((e, "E"), (bb, "B"), (c, "C")): px, py = H(h); b.kreis(px, py, 13, SCHWARZ); b.text(px + s * 30, py + 11, n, 30, w=700)
        b.text(x - s * 62, y - 4, k, 38, w=700); b.text(x - s * 62, y + 28, typ, 25)
        nummer(b, x - s * 62, y - 66, nr[k])
    for k, (wert, a, c, *_) in S.R.items():
        if stufe == 1 and not neu(k): continue
        (x0, y0), (x1, y1) = H(a), H(c); quer = y0 == y1; q, lg = 92, 2.2 * m
        b.line([(x0, y0), (x1, y1)], st(k), 8); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, h = (lg, q) if quer else (q, lg)
        b.rect(cx - w / 2, cy - h / 2, w, h, "#fff" if neu(k) else "#f3f5f7", st(k), 5 if neu(k) else 3, 24, 1, "" if neu(k) else "10 8")
        if quer: b.text(cx + 24, cy - 3, k, 34, w=700); b.text(cx + 24, cy + 31, wert, 27)
        else: b.text(cx, cy + 4, k, 38, st(k) if not neu(k) else TXT, w=700); b.text(cx, cy + 38, wert.replace(" kΩ", " k") if 0 else wert, 25, GRAU if not neu(k) else TXT)
        if neu(k): nummer(b, *((cx - lg / 2 + 40, cy) if quer else (cx, cy - lg / 2 + 40)), nr[k])
        else: b.text(cx, cy + 74, "schon", 22, GRAU); b.text(cx, cy + 98, "drin", 22, GRAU)
        for h in (a, c): b.kreis(*H(h), 13, st(k))
    if stufe == 2:
        for k, (a, c, n) in S.BRUECKEN.items():
            (x, y), (_, v) = H(a), H(c); b.line([(x, y), (x, v)], SCHWARZ, 20); b.line([(x, y), (x, v)], "#fff", 9)
            for h in (a, c): b.kreis(*H(h), 15, "#fff", SCHWARZ, 5)
            my = (y + v) / 2; tx = x + 42
            nummer(b, tx, my - (0 if k == "J1" else -18), nr[k]); b.text(tx + 32, my + (12 if k == "J1" else 30), k, 34, w=700, a="start", halo=True)
    for k, (h, _) in S.K.items():
        if stufe == 1 and k == "C5 D9": continue
        x, y = H(h); f = st(k); w = 700 if neu(k) else 400
        def ende(ax, ay, tx, anker, z1, z2):
            b.line([(x, y), (ax, ay)], f, 9 if neu(k) else 5, "" if neu(k) else "12 10")
            if neu(k): nummer(b, ax, ay, nr[k])
            b.text(tx, ay - 1, z1, 30, f, anker, w); b.text(tx, ay + 29, z2, 23, GRAU, anker)
        if k in ("+5 V", "GND", "DATA"): ende(x + 118, y, x + 150, "start", k, "zur Maschine")
        elif k in ("C5 5V", "C5 GND"): ende(H("A1")[0] - 165, y + (-44 if k == "C5 5V" else 44), H("A1")[0] - 197, "end", "Pin " + k[3:], "am C5")
        elif k in ("C5 D10", "C5 D9"):
            ay = H("A1")[1] + 176; ende(x, ay, x + 36, "start", "Pin " + k[3:], "am C5")
        elif stufe == 1:
            b.line([(x, y), (x + 100, y)], f, 9); b.rect(x + 100, y - 34, 236, 68, "#fff", f, 4, 10); nummer(b, x + 136, y, nr[k]); b.text(x + 170, y + 11, k, 32, w=700, a="start")
        else: b.text(x, y - 30, k, 25, GRAU, w=600, halo=True)
        b.rect(x - 19, y - 19, 38, 38, f, "#fff", 3, 4)


def oben(datei, titel, unter, stufe, namen, wie):
    b = Bild(2000, 100); m = 142; ox, oy = 375, 1290
    H = lambda h: (ox + (S.xy(h)[0] - 1) * m, oy - (S.xy(h)[1] - 1) * m)
    b.text(1000, 62, titel, 46, w=700); b.text(1000, 112, unter, 29, GRAU); b.text(1000, 154, "Blick von oben auf die Bauteilseite. Das Kupfer liegt unten. Kästchen mit X: hier ist der Streifen getrennt.", 27, GRAU)
    platte(b, H, m); bauteile(b, H, m, stufe)
    if stufe == 2: b.text(H("G3")[0] + 70, H("G3")[1] - 62, "Trennstelle G3 liegt unter R6", 25, w=600, halo=True)
    for s in (3, 5): b.text(H(f"A{s}")[0], oy + 116, str(s), 32, TXT, w=700, halo=True)
    y = tabelle(b, oy + 270, namen); b.h = int(schritte(b, y + 30, "So löten", wie) + 10); b.save(datei)


def trennen():
    b = Bild(2000, 100); m = 142; ox, oy = 361, 1250
    H = lambda h: (ox + (10 - S.xy(h)[0]) * m, oy - (S.xy(h)[1] - 1) * m)
    b.text(1000, 62, "Schritt 1: Streifen trennen", 46, w=700)
    b.text(1000, 112, "Für Mitlesen und Fernstart. Blick von unten auf das Kupfer, Spalte 10 ist links.", 29, GRAU)
    platte(b, H, m, True)
    for t in S.TRENN: x, y = H(t); b.rect(x + 46, y - 30, 190, 60, "#fff", SCHWARZ, 3, 8); b.text(x + 141, y + 11, f"{t} trennen", 28, w=700)
    b.text(ox + 9 * m + 92, H("E1")[1] - 60, "Jede graue Bahn", 25, GRAU, "start"); b.text(ox + 9 * m + 92, H("E1")[1] - 28, "ist ein Streifen.", 25, GRAU, "start")
    y = schritte(b, oy + 200, "So geht es", [
        "1.  Platine auf 10 x 8 Löcher zuschneiden. Die 10 Löcher liegen entlang der Streifen.",
        "2.  Reihen A bis H und Spalten 1 bis 10 mit Stift anzeichnen, auf beiden Seiten.",
        "3.  Bei A4, D5 und G3 das Kupfer rund um das Loch mit einem 4-mm-Bohrer von Hand wegdrehen.",
        "4.  Durchgangsprüfer links und rechts der Trennstelle anhalten: Es darf nicht piepen."])
    b.h = int(y + 10); b.save("loetplan-streifenraster-1-trennen")


def kontrolle():
    b = Bild(2000, 100); m = 142; ox, oy = 361, 1290
    H = lambda h: (ox + (10 - S.xy(h)[0]) * m, oy - (S.xy(h)[1] - 1) * m)
    b.text(1000, 62, "Kontrolle nach Schritt 2 und nach Schritt 3", 46, w=700)
    b.text(1000, 112, "Blick auf das Kupfer, Spalte 10 ist links. An jeder Lötstelle steht, welches Teil dort sitzt.", 29, GRAU)
    b.text(1000, 154, "Schwarzes Quadrat: Mitlesen.   Weißer Kreis: erst für den Fernstart.", 29, TXT, w=700)
    platte(b, H, m, True); frueh = {h for h, _, _ in S.beine(True)}
    beinname = {v[i]: f"{k} {'EBC'[i - 1]}" for k, v in S.Q.items() for i in (1, 2, 3)}
    for h, n, k in S.beine():
        x, y = H(h)
        if h in frueh: b.rect(x - 17, y - 25, 34, 34, SCHWARZ, "#fff", 2, 3)
        else: b.kreis(x, y - 8, 17, "#fff", SCHWARZ, 5)
        b.text(x, y + 41, beinname.get(h, k), 26, w=700, halo=True)
    for r, n in zip(S.REIHEN, ("D10 | D9", "Basis Q1", "Kollektor Q1", "DATA | Basis Q1", "GND", "+5 V", "Basis Q2 | +5 V", "Kollektor Q2")):
        b.text(ox + 9 * m + 90, H(f"{r}1")[1] + 9, n, 25, TXT, "start", 600)
    y = schritte(b, oy + 200, "Prüfen, ohne Strom", [
        "Darf nicht dauerhaft piepen:  E gegen F (GND gegen +5 V).  Beim Elko ist ein kurzer Ton normal.",
        "Darf nicht piepen:  A3 gegen A5,  D4 gegen D6,  G2 gegen G4  und Nachbarstreifen untereinander.",
        "Muss piepen, aber erst nach Schritt 3:  F1 gegen G1  und  B3 gegen D3 (Brücken J1 und J2)."])
    b.h = int(y + 10); b.save("loetplan-streifenraster-4-kontrolle")


def streifenraster_plaene():
    trennen()
    oben("loetplan-streifenraster-2-mitlesen", "Schritt 2: Teile für das Mitlesen", "Nur diese Teile brauchst du zuerst. Die Nummern stehen in der Tabelle darunter.", 1, STUFE1, [
        "•  Widerstände vorher mit dem Multimeter messen. Die Richtung beim Einbau ist egal.",
        "•  Beine und Litzen von oben durch das Loch stecken, unten auf dem Kupfer anlöten, Rest abkneifen.",
        "•  Beim Elko die Richtung beachten: langes Bein in F3 (+), kurzes Bein in E3 (–). Beine isolieren.",
        "•  Achtung, gleicher Name: DATA kommt in Loch D10 der Platine. Pin D10 am C5 geht an Loch A5.",
        "•  Die Litzen zur Maschine bleiben am anderen Ende noch frei."])
    oben("loetplan-streifenraster-3-fernstart", "Schritt 3: Zusätzliche Teile für den Fernstart", "Erst später, wenn das Mitlesen sicher läuft. Gestrichelt: ist aus Schritt 2 schon drin.", 2, STUFE2, [
        "•  Zuerst die Brücken J1 und J2 aus Silberdraht: oben auflegen, unten anlöten. Keine Isolierung nötig.",
        "•  Danach R3 bis R7. Vorher mit dem Multimeter messen, die Richtung ist egal.",
        "•  Q1 und Q2 nicht verwechseln, der Typ steht auf der flachen Seite. Dicker Strich = flache Seite.",
        "•  Q1: flache Seite zu Spalte 10.  Q2: flache Seite zu Spalte 1.  Etwa 2 mm Beinlänge lassen.",
        "•  Beinfolge E, B, C vorher im Datenblatt prüfen. Je Bein nur kurz löten."])
    kontrolle()


def widerstand(b, x, y, stehend=False):
    b.rect(x - (18 if stehend else 55), y - (55 if stehend else 18), 36 if stehend else 110, 110 if stehend else 36, "#fff", SCHWARZ, 5)


def knoten(b, *punkte):
    for x, y in punkte: b.kreis(x, y, 10, SCHWARZ)


def klemme(b, x, y, t, a="end"):
    b.kreis(x, y, 9, "#fff", SCHWARZ, 5); b.text(x + (-20 if a == "end" else 20), y + 12, t, 36, a=a, w=700)


def transistor(b, x, y, pnp):
    """Basis links, Kollektor und Emitter rechts bei x + 28. NPN: Emitter unten. PNP: Emitter oben."""
    b.kreis(x, y, 60, "#fff", SCHWARZ, 5); b.line([(x - 60, y), (x - 20, y)], SCHWARZ, 5); b.line([(x - 20, y - 38), (x - 20, y + 38)], SCHWARZ, 7)
    for s in (-1, 1): b.line([(x - 20, y + s * 16), (x + 28, y + s * 53)], SCHWARZ, 5)
    b.add(f'<path d="M0,0 L-24,-10 L-24,10z" fill="{SCHWARZ}" transform="translate({x - 14} {y - 21}) rotate(142)"/>' if pnp else
          f'<path d="M0,0 L-24,-10 L-24,10z" fill="{SCHWARZ}" transform="translate({x + 24} {y + 50}) rotate(38)"/>')
    b.text(x - 78, y - 14, "B", 26, GRAU); b.text(x + 52, y - 66, "E" if pnp else "C", 26, GRAU); b.text(x + 52, y + 84, "C" if pnp else "E", 26, GRAU)


def schaltplaene():
    L_ = lambda *p: b.line(p, SCHWARZ, 5)
    b = Bild(2000, 1180); b.text(1000, 62, "Mitlesen: Schaltplan", 44, w=700); b.text(250, 160, "Waschmaschine", 34, GRAU)
    b.rect(1450, 170, 470, 830, "#fff", SCHWARZ, 5); b.text(1760, 500, "XIAO", 38, w=700); b.text(1760, 548, "ESP32-C5", 34)
    for y, n, p in ((250, "+5 V", "Pin 5V"), (640, "DATA", "Pin D10 (GPIO10)"), (930, "GND", "Pin GND")):
        L_((260, y), (1450, y)); klemme(b, 260, y, n); b.text(1470, y + 12, p, 34, a="start", w=600)
    klemme(b, 260, 1080, "12 V"); b.text(300, 1092, "bleibt frei, nie anschließen", 34, a="start", w=700)
    L_((520, 250), (520, 420)); L_((520, 444), (520, 610)); b.pfad("M520,610 A30,30 0 0 0 520,670", SCHWARZ, 5); L_((520, 670), (520, 930))
    for y in (420, 444): b.line([(480, y), (560, y)], SCHWARZ, 7)
    b.text(464, 414, "+", 36, w=700); b.text(585, 430, "C1  470 µF, 16 V", 34, a="start", w=600); b.text(585, 472, "C1 = Elko, puffert Strom", 27, GRAU, "start")
    widerstand(b, 900, 640); b.text(900, 598, "R1  4,7 kΩ", 34, w=600); b.text(900, 716, "R1 und R2 teilen die Spannung", 27, GRAU)
    L_((1120, 640), (1120, 930)); widerstand(b, 1120, 790, True); b.text(1158, 802, "R2  10 kΩ", 34, a="start", w=600); b.text(1290, 612, "rund 3,4 V", 27, GRAU)
    knoten(b, (520, 250), (520, 930), (1120, 640), (1120, 930)); b.save("schaltplan-1-mitlesen")

    b = Bild(2000, 1230); b.text(1000, 62, "Fernstart: zusätzliche Schaltung (Entwurf, nicht getestet)", 44, w=700)
    for y, n in ((180, "+5 V"), (1140, "GND")): L_((330, y), (1800, y)); klemme(b, 330, y, n)
    L_((330, 860), (740, 860)); klemme(b, 330, 860, "Pin D9"); b.text(310, 910, "am C5", 27, GRAU, "end"); widerstand(b, 510, 860); b.text(510, 818, "R3  4,7 kΩ", 34, w=600); b.text(480, 920, "steuert Q1 an", 27, GRAU)
    L_((640, 860), (640, 1140)); widerstand(b, 640, 1010, True); b.text(606, 1012, "R4  10 kΩ", 34, a="end", w=600); b.text(606, 1050, "hält Q1 sicher aus", 27, GRAU, "end")
    transistor(b, 800, 860, False); b.text(890, 856, "Q1  BC547", 34, a="start", w=600); b.text(890, 894, "schaltet Q2", 27, GRAU, "start")
    L_((828, 913), (828, 1140)); L_((828, 807), (828, 440), (1240, 440)); widerstand(b, 828, 610, True); b.text(790, 612, "R5  4,7 kΩ", 34, a="end", w=600); b.text(790, 650, "steuert Q2 an", 27, GRAU, "end")
    L_((1080, 180), (1080, 440)); widerstand(b, 1080, 300, True); b.text(1042, 302, "R6  10 kΩ", 34, a="end", w=600); b.text(1042, 340, "hält Q2 sicher aus", 27, GRAU, "end")
    transistor(b, 1300, 440, True); b.text(1390, 436, "Q2  BC557", 34, a="start", w=600); b.text(1390, 474, "schaltet DATA auf 5 V", 27, GRAU, "start")
    L_((1328, 180), (1328, 387)); L_((1328, 493), (1328, 670), (1780, 670)); klemme(b, 1780, 670, "DATA", "start")
    widerstand(b, 1530, 670); b.text(1530, 628, "R7  220 Ω", 34, w=600); b.text(1530, 730, "begrenzt den Strom", 27, GRAU); b.text(1530, 766, "DATA: gleiche Litze wie R1", 27, GRAU)
    knoten(b, (640, 860), (640, 1140), (828, 1140), (1080, 180), (1080, 440), (1328, 180)); b.save("schaltplan-2-fernstart")


if __name__ == "__main__":
    L.pruefe(); S.pruefe(True); S.pruefe()
    for Bild.englisch in (False, True):
        masszeichnung(); lageplan(); loetplan(); streifenraster_plaene(); schaltplaene()

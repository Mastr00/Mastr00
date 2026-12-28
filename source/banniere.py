"""Bannière animée du profil : une journée de Mehdi, dessinée pixel par pixel.

    python source/banniere.py                 -> images/banniere.webp
    python source/banniere.py planche a.png   -> une planche de contrôle

Dépendances : pillow, numpy
"""
import math
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

L, H, ZOOM, DUREE = 320, 150, 4, 80
SOL, ETAGE = 108, 68          # première ligne sous les pieds
ECHELLE = 246
TAU = 2 * math.pi

# Les couleurs de mmsa.app
NOIR, MARINE, CREME = "15131c", "10204b", "fff3dc"
ROUGE, JAUNE, VERT, BLEU, ORANGE = "ef2f45", "ffd42a", "18a558", "2f6bff", "ff8b3d"
GRIS, GRISC, BOIS, BOISF, MENTHE = "7d86a0", "c3cadb", "b8763f", "8a5429", "b9f3d2"


def rgb(c, a=255):
    return int(c[:2], 16), int(c[2:4], 16), int(c[4:], 16), a


class Calque:
    def __init__(self, l=L, h=H):
        self.im = Image.new("RGBA", (l, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def r(self, x, y, l, h, c, a=255):
        x, y = round(x), round(y)
        if l > 0 and h > 0:
            self.d.rectangle((x, y, x + l - 1, y + h - 1), fill=rgb(c, a))

    def p(self, x, y, c, a=255):
        self.d.point((round(x), round(y)), fill=rgb(c, a))

    def l(self, *pts, c, e=1):
        self.d.line([(round(x), round(y)) for x, y in pts], fill=rgb(c), width=e)

    def rond(self, x, y, r, c, bord=None):
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(c) if c else None,
                       outline=rgb(bord) if bord else None)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=rgb(c))

    def motif(self, x, y, lignes, pal):
        for j, ligne in enumerate(lignes):
            for i, k in enumerate(ligne):
                if k in pal:
                    self.p(x + i, y + j, pal[k])

    def copie(self):
        n = Calque.__new__(Calque)
        n.im = self.im.copy()
        n.d = ImageDraw.Draw(n.im)
        return n


POLICE = {
    "2": ("###", "..#", "###", "#..", "###"), "4": ("#.#", "#.#", "###", "..#", "..#"),
    "°": ("##", "##", "..", "..", ".."),
    "5": ("###", "#..", "###", "..#", "###"), "8": ("###", "#.#", "###", "#.#", "###"),
}


def texte(c, x, y, s, coul):
    for k in s:
        c.motif(x, y, POLICE[k], {"#": coul})
        x += len(POLICE[k][0]) + 1


# ------------------------------------------------------------------ scénario
JOURNEE = []      # (x, pieds, action, k, sens)
DEBUT = {}


def rester(x, y, action, n, sens):
    DEBUT.setdefault(action, len(JOURNEE))
    JOURNEE.extend((x, y, action, k, sens) for k in range(n))


def aller(x0, x1, y, v=2.2, action="marche", nom=None):
    DEBUT.setdefault(nom or action, len(JOURNEE))
    n = max(1, round(abs(x1 - x0) / v))
    JOURNEE.extend((x0 + (x1 - x0) * (k + 1) / n, y, action, k, 1 if x1 > x0 else -1) for k in range(n))


def grimper(y0, y1):
    n = round(abs(y1 - y0) / 1.8)
    JOURNEE.extend((ECHELLE, y0 + (y1 - y0) * (k + 1) / n, "grimpe", k, 1) for k in range(n))


VELO = 62
rester(VELO + 22, SOL, "photo", 44, -1)
aller(VELO + 22, 112, SOL)
rester(112, SOL, "meteo", 46, 1)
aller(112, 181, SOL)
rester(181, SOL, "soude", 50, 1)
aller(181, 271, SOL)
rester(271, SOL, "imprime", 42, 1)
aller(271, ECHELLE, SOL)
grimper(SOL, ETAGE)
aller(ECHELLE, 279, ETAGE)
rester(279, ETAGE, "peint", 56, 1)
aller(279, 229, ETAGE)
rester(229, ETAGE, "code", 88, -1)
aller(229, ECHELLE, ETAGE)
grimper(ETAGE, SOL)
aller(ECHELLE, VELO, SOL, 2.7, nom="retour")
aller(VELO, -34, SOL, 3, "velo", "depart")
rester(-60, SOL, "absent", 12, 1)
aller(-34, VELO, SOL, 3, "velo", "arrivee")
aller(VELO, VELO + 22, SOL)
N = len(JOURNEE)

# ------------------------------------------------------------------- lumière
JOUR = ((44, 116, 214), (104, 184, 244), (206, 238, 246)), (1, 1, 1)
SOIR = ((74, 54, 128), (236, 108, 110), (255, 200, 118)), (.95, .73, .68)
NUIT = ((10, 14, 42), (20, 32, 80), (44, 64, 128)), (.42, .50, .82)
AUBE = ((86, 112, 190), (244, 170, 160), (255, 226, 180)), (.90, .81, .86)
_p, _c = DEBUT["peint"], DEBUT["code"]
CLES = [(0, JOUR), (_p - 45, JOUR), (_p + 8, SOIR), (_p + 44, SOIR), (_c + 14, NUIT),
        (_c + 80, NUIT), (DEBUT["retour"] + 14, AUBE), (DEBUT["arrivee"], AUBE), (N, JOUR)]


def melange(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def lumiere(t):
    for (a, A), (b, B) in zip(CLES, CLES[1:]):
        if a <= t < b:
            f = round((t - a) / (b - a) * 16) / 16
            return [melange(p, q, f) for p, q in zip(A[0], B[0])], melange(A[1], B[1], f)


def nuit(t):
    return min(1, max(0, (.88 - lumiere(t)[1][0]) / .46))


def teinte(im, m):
    z = np.asarray(im).astype(float)
    z[..., :3] *= m
    return Image.fromarray(np.clip(z, 0, 255).astype(np.uint8), "RGBA")


yy, xx = np.mgrid[0:H, 0:L]
TRAME = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[yy % 4, xx % 4] / 16
_r = random.Random(21)
ETOILES = [(_r.randrange(L), _r.randrange(74), _r.random()) for _ in range(95)]
HORIZON = 87


def astre(t):
    """Position du soleil et de la lune : (genre, x, y)."""
    if t < _p + 50:
        u = t / (_p + 50)
        return "soleil", 34 + 116 * u, 24 - 10 * math.sin(math.pi * min(1, u * 1.2)) + max(0, u - .66) ** 1.3 * 280
    if _c - 4 <= t < _c + 98:
        u = (t - _c + 4) / 102
        return "lune", 66 + 84 * u, 74 - 58 * math.sin(math.pi * (.06 + .88 * u))
    if t > DEBUT["retour"]:
        u = (t - DEBUT["retour"]) / (N - DEBUT["retour"])
        return "soleil", 14 + 20 * u, 92 - 68 * u
    return None


def ciel(t):
    (a, b, c), _ = lumiere(t)
    f = np.clip(yy / HORIZON, 0, 1) * 2
    q = np.clip(np.floor(f * 7 + TRAME) / 7, 0, 2)[..., None]
    a, b, c = map(np.array, (a, b, c))
    im = np.where(q < 1, a + (b - a) * q, b + (c - b) * (q - 1))
    o = Calque()
    o.im = Image.fromarray(im.astype(np.uint8)).convert("RGBA")
    o.d = ImageDraw.Draw(o.im)
    n = nuit(t)
    if n > .3:
        for i, (x, y, e) in enumerate(ETOILES):
            if e < n and (t // 5 + i * 7) % 19:
                o.p(x, y, "ffffff" if e < .35 else "8fa0dc")
    s = astre(t)
    if s:
        x, y = round(s[1]), round(s[2])
        if s[0] == "soleil":
            bas = y > 52
            o.rond(x, y, 9, "ff9a52" if bas else "ffdf6b")
            o.rond(x, y, 7, "ffd08a" if bas else "fff6c4")
        else:
            o.rond(x, y, 7, "f4f0de")
            for dx, dy, r in ((-3, -2, 1), (2, 2, 2), (2, -3, 1)):
                o.rond(x + dx, y + dy, r, "d3d0bd")
    return o


# ------------------------------------------------------------ décor extérieur
def nuages(t):
    o = Calque()
    for x0, y, g in ((20, 30, 26), (120, 14, 32), (205, 24, 22), (290, 44, 28)):
        x = (x0 + 360 * t / N) % 360 - 36
        for a, b, l, h in ((0, 5, g, 4), (g * .12, 2, g * .42, 5), (g * .42, -1, g * .36, 8)):
            o.d.rounded_rectangle((round(x + a), y + b, round(x + a + l), y + b + h), 2, fill=rgb("ffffff", 240))
        o.l((x + 2, y + 9), (x + g - 2, y + 9), c="c4dcee")
    return o.im


def paysage():
    """Les Alpes, les collines et la vieille ville au bord de la baie."""
    o = Calque()

    def crete(pts, clair, sombre, neige=0):
        ys = np.interp(range(L), *zip(*pts))
        for x in range(L):
            y = int(ys[x] + 1.4 * math.sin(x * .83) + 1.1 * math.sin(x * .37 + 2))
            ombre = x and ys[x] > ys[x - 1]
            o.l((x, y), (x, HORIZON), c=sombre if ombre else clair)
            if y < neige:
                o.l((x, y), (x, min(neige + (x * 5) % 6 - 3, y + 11)), c="cbd8ee" if ombre else "f6f9ff")

    crete([(0, 72), (22, 60), (44, 66), (70, 42), (88, 56), (106, 38), (130, 60), (152, 48), (176, 66), (320, 60)],
          "8ea6d4", "7a92c4", 58)
    crete([(0, 82), (30, 74), (62, 80), (96, 70), (132, 77), (170, 66), (320, 76)], "6a9fa0", "5b8f93")
    crete([(0, 88), (44, 88), (78, 82), (112, 80), (150, 76), (320, 78)], "5f9d6c", "528d61")
    r = random.Random(9)
    x = 92
    while x < 164:
        l, h = r.choice((5, 6, 7)), r.choice((6, 8, 9, 11))
        o.r(x, HORIZON - h, l, h, r.choice(("f2c078", "e8956a", "f6dcae", "e2806a", "efb08c")))
        o.r(x, HORIZON - h, l, 1, "c4523f")
        for j in range(HORIZON - h + 2, HORIZON - 1, 3):
            for i in range(x + 1, x + l - 1, 2):
                o.p(i, j, "7a5a64")
        x += l
    o.r(118, HORIZON - 18, 5, 18, "f6dcae")
    o.r(117, HORIZON - 19, 7, 1, "c4523f")
    o.r(119, HORIZON - 22, 3, 3, "e8956a")
    o.r(119, HORIZON - 15, 3, 3, "7a5a64")
    return o.im


def mer(t):
    o = Calque()
    for j, c in enumerate(("7fd0ee", "4fb2e4", "4fb2e4", "3a9ddb", "3a9ddb", "3a9ddb", "2b87cd", "2b87cd",
                           "2b87cd", "2378bd", "2378bd", "2378bd", "2378bd", "2378bd", "2378bd")):
        o.r(0, HORIZON + j, 172, 1, c)
    o.r(0, HORIZON + 14, 172, 1, "d8f4fb")     # l'écume, puis les galets
    o.r(0, HORIZON + 15, 172, 6, "d9cdb8")
    r = random.Random(4)
    for _ in range(150):
        o.r(r.randrange(172), HORIZON + 15 + r.randrange(6), r.choice((1, 2)), 1, r.choice(("f1e8d6", "b9ad9c", "a3a3ad")))
    for i in range(46):
        x, y, l = r.randrange(172), HORIZON + 1 + r.randrange(13), r.choice((2, 3, 4))
        x += round(2 * math.sin(TAU * t * (12 + i % 5) / N + i))
        if (t // 6 + i) % 4:
            o.r(x, y, l, 1, "a5e2f6" if i % 3 else "ffffff")
    # voilier
    x = 30 + 26 * math.sin(TAU * t / N)
    y = 92 + round(.7 * math.sin(TAU * t * 14 / N))
    o.poly([(x + 1, y - 13), (x + 1, y - 2), (x + 8, y - 2)], "ffffff")
    o.poly([(x - 1, y - 10), (x - 1, y - 2), (x - 5, y - 2)], ROUGE)
    o.l((x, y - 14), (x, y - 1), c=BOISF)
    o.r(x - 5, y - 1, 13, 2, CREME)
    o.r(x - 4, y + 1, 11, 1, BOISF)
    return o


def reflets(o, t):
    s = astre(t)
    if s and s[2] > 40 or s and s[0] == "lune":
        c = "ffd9a0" if s[0] == "soleil" else "e6ecff"
        for j in range(1, 14):
            l = 4 + j // 2
            x = s[1] + 1.2 * math.sin(t * .2 + j * 1.7)
            if (j + t // 8) % 2 and s[1] < 165:
                o.r(x - l / 2, HORIZON + j, l, 1, c, 190)


def pcb():
    """Sous la pelouse, le sol est un circuit imprimé."""
    o = Calque()
    o.r(0, SOL, L, 1, "2f8f4a")
    o.r(0, SOL + 1, L, 2, "62c65a")
    o.r(0, SOL + 3, L, 1, "2f8f4a")
    o.r(0, SOL + 4, L, 4, "7a4f38")
    for x in range(0, L, 5):
        o.r(x + x % 3, SOL + 5 + x % 2, 2, 1, "94654a")
    o.r(0, SOL + 8, L, 1, "e0a83e")
    o.r(0, SOL + 9, L, H, MARINE)
    pistes, c, d = [], "24428a", "3560b4"
    for k in range(3):
        y = 137 + 3 * k
        pistes.append([(0, y), (34 - k, y), (40 - k, y - 6), (92 + k, y - 6), (98 + k, y), (196 - k, y),
                       (202 - k, y - 6), (262 + k, y - 6), (268 + k, y), (L, y)])
    for x, y, dx, dy in ((8, 122, 14, 6), (52, 121, 20, 5), (150, 124, -16, 5), (206, 121, 18, 6),
                         (286, 122, 22, 6), (104, 146, 18, -5), (232, 145, 24, -5)):
        pistes.append([(x, y), (x + dx * .5, y), (x + dx * .5 + math.copysign(dy, dx), y + dy), (x + dx + (8 if dx > 0 else -8), y + dy)])
    for p in pistes:
        o.l(*p, c=c)
    for p in pistes[3:]:
        for x, y in (p[0], p[-1]):
            o.rond(round(x), round(y), 2, MARINE, d)
    for x, y in ((74, 118), (222, 135)):       # puces
        for i in range(5):
            o.r(x + 2 + 4 * i, y - 2, 2, 16, GRISC)
        o.r(x, y, 22, 12, NOIR)
        o.r(x, y, 22, 1, "3a3848")
        o.p(x + 2, y + 9, GRIS)
    o.motif(80, 120, ("O.....O", "WW...WW", "W.W.W.W", "W..O..W", "W.....W", "W.....W"), {"W": CREME, "O": ORANGE})
    for x, y, a, b in ((24, 129, GRISC, NOIR), (126, 128, GRISC, "c79a5a"), (188, 145, GRISC, NOIR), (300, 141, GRISC, "c79a5a")):
        o.r(x, y, 8, 4, a)
        o.r(x + 2, y, 4, 4, b)
    # fondation
    o.r(168, SOL + 1, 152, 6, "a9b2c8")
    o.r(168, SOL + 1, 152, 1, "dfe4ef")
    for x in range(176, 320, 12):
        o.r(x, SOL + 2, 1, 5, GRIS)
    return o


PISTE = [(0, 137), (34, 137), (40, 131), (92, 131), (98, 137), (196, 137), (202, 131), (262, 131), (268, 137), (320, 137)]


def le_long(pts, u):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    u *= sum(seg)
    for a, b, l in zip(pts, pts[1:], seg):
        if u <= l:
            return a[0] + (b[0] - a[0]) * u / l, a[1] + (b[1] - a[1]) * u / l
        u -= l
    return pts[-1]


MAT = 129


def fils(k):
    """Les trois fils de mmsa.app, de la station jusqu'au serveur."""
    pts = [(MAT + k - 1, SOL + 1), (MAT + k - 1, 118 + k)]
    pts += [(x, 119 + 2 * k - 2 + 2 * math.sin((x - MAT) * .22 + k * 1.3)) for x in range(MAT + 3, 168, 2)]
    return pts + [(168 + k, 118), (168 + k, 66 + k), (177, 66 + k)]


FILS = [(fils(0), JAUNE), (fils(1), ROUGE), (fils(2), VERT)]


def jardin():
    o = Calque()
    # palmier
    for y in range(40, SOL + 1):
        x = 13 + round(4 * math.sin((y - 40) / 68 * 1.7))
        l = 4 + (y > 98) + (y > 103)
        o.r(x, y, l, 1, "a8703f")
        o.r(x, y, 1, 1, "c98f58")
        o.r(x + l - 1, y, 1, 1, "7a4a2a")
        if y % 5 == 0:
            o.r(x, y, l, 1, "7a4a2a")
    # chaise bleue de la promenade
    for x in (34, 43):
        o.r(x, SOL - 7, 1, 7, "1c4fb8")
    o.r(33, SOL - 8, 12, 2, BLEU)
    o.r(33, SOL - 17, 2, 10, BLEU)
    for y in (SOL - 16, SOL - 13):
        o.r(34, y, 2, 1, "7fa6ff")
    o.r(35, SOL - 12, 9, 1, BLEU)
    # range-vélo
    for x in (VELO - 9, VELO + 9):
        o.r(x, SOL - 5, 1, 5, GRIS)
    # station météo
    o.r(MAT, SOL - 46, 2, 46, GRISC)
    o.r(MAT + 1, SOL - 46, 1, 46, GRIS)
    o.r(MAT - 3, SOL - 1, 8, 1, GRIS)
    o.r(MAT - 8, SOL - 42, 18, 1, GRIS)
    for j in range(5):                         # abri à persiennes
        o.r(MAT + 4, SOL - 37 + 2 * j, 9, 1, "ffffff")
        o.r(MAT + 5, SOL - 36 + 2 * j, 7, 1, GRISC)
    o.r(MAT + 2, SOL - 32, 2, 1, GRIS)
    o.poly([(MAT + 3, SOL - 16), (MAT + 14, SOL - 23), (MAT + 15, SOL - 21), (MAT + 4, SOL - 14)], "1c4fb8")
    o.l((MAT + 3, SOL - 16), (MAT + 14, SOL - 23), c="7fa6ff")
    o.r(MAT - 7, SOL - 26, 13, 14, CREME)       # boîtier et écran
    o.r(MAT - 7, SOL - 13, 13, 1, "cdbb95")
    o.r(MAT - 6, SOL - 25, 11, 9, NOIR)
    return o


def palmes(o, t):
    cx, cy = 15, 40
    for i, a in enumerate((-172, -150, -122, -94, -62, -34, -10, 14, 168)):
        a = math.radians(a + 3 * math.sin(TAU * t * 9 / N + i))
        pts = [(cx + 25 * u * math.cos(a), cy + 21 * u * math.sin(a) + 17 * u * u) for u in (0, .2, .4, .6, .8, 1)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for s in np.linspace(0, 1, 6):
                x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
                long = 5 if abs(x - cx) < 18 else 3
                o.l((x, y), (x, y + long), c="1f7a45" if i % 2 else "2f9a50")
        o.l(*pts, c="7ccf5e")
    for x, y in ((12, 43), (16, 45), (19, 42)):
        o.rond(x, y, 1, "e59a3a")


def fleurs(o, t):
    for i, x in enumerate((27, 30, 49, 74, 77, 98, 101, 104, 142, 146, 150, 156, 160)):
        h = 6 + (i * 5) % 6
        s = round(.9 * math.sin(TAU * t * 10 / N + i))
        o.l((x, SOL), (x + s, SOL - h), c="2f8f4a")
        for k in range(4):
            o.p(x + s + k % 2, SOL - h - 2 + k, "9a7bea" if i % 4 else JAUNE)
    for x in range(1, 164, 3):
        o.l((x, SOL), (x, SOL - 1 - (x * 7) % 3), c="62c65a" if x % 2 else "2f8f4a")


def station(o, t):
    a = TAU * t * 34 / N                       # anémomètre, girouette
    o.r(MAT - 8, SOL - 46, 1, 4, GRIS)
    for k in range(3):
        x = MAT - 8 + 5 * math.cos(a + k * TAU / 3)
        o.l((MAT - 8, SOL - 46), (x, SOL - 46), c=GRISC)
        o.r(x - 1, SOL - 47, 2, 2, ROUGE)
    v = round(2 * math.sin(TAU * t * 5 / N))
    o.r(MAT + 9, SOL - 46, 1, 4, GRIS)
    o.l((MAT + 5, SOL - 47 + v / 2), (MAT + 13, SOL - 47 - v / 2), c=ORANGE)
    o.r(MAT + 12, SOL - 48 - v / 2, 2, 3, ORANGE)


def rover(t):
    """Le petit robot à quatre roues et son lidar."""
    u = (t * 3 / N) % 1
    x = 92 + 64 * (u * 2 if u < .5 else 2 - u * 2)
    return round(x), 1 if u < .5 else -1


def dessine_rover(o, t):
    x, s = rover(t)
    o.r(x - 5, SOL - 6, 11, 3, BLEU)
    o.r(x - 5, SOL - 6, 11, 1, "7fa6ff")
    o.r(x - 2, SOL - 8, 4, 2, NOIR)
    o.p(x + (1 if (t // 3) % 2 else -1), SOL - 8, ROUGE)
    o.r(x + (5 if s > 0 else -5), SOL - 5, 1, 1, JAUNE)
    for w in (-4, 2):
        o.r(x + w, SOL - 3, 3, 3, NOIR)
        o.p(x + w + (0, 1, 2, 1)[t // 2 % 4], SOL - 3 + (1, 0, 1, 2)[t // 2 % 4], GRISC)


def velo(o, x, k=0.0, sens=1):
    """Le vélo, x au pédalier, avec le TrailNav sur le guidon."""
    def X(v):
        return x + sens * v
    y = SOL - 6
    for w in (-9, 9):
        o.rond(X(w), y, 5, None, NOIR)
        for q in range(2):
            a = k + q * math.pi / 2
            o.l((X(w) - 3 * math.cos(a), y - 3 * math.sin(a)), (X(w) + 3 * math.cos(a), y + 3 * math.sin(a)), c=GRISC)
        o.p(X(w), y, NOIR)
    for a, b in (((-9, 0), (-4, -8)), ((-9, 0), (0, 1)), ((-4, -8), (0, 1)), ((-4, -8), (6, -9)), ((0, 1), (6, -9)), ((9, 0), (6, -11))):
        o.l((X(a[0]), y + a[1]), (X(b[0]), y + b[1]), c=ROUGE)
    o.l((X(-4), y - 8), (X(-5), y - 11), c=GRIS)
    o.l((X(-7), y - 11), (X(-3), y - 11), c=NOIR)
    o.l((X(6), y - 12), (X(9), y - 12), c=NOIR)
    o.r(min(X(6), X(8)), y - 15, 3, 3, NOIR)
    o.p(X(7), y - 14, MENTHE)


# --------------------------------------------------------------- la maison
def toit(o):
    o.poly([(158, 33), (176, 17), (320, 17), (320, 33)], "d9694a")
    for j, y in enumerate(range(18, 33, 3)):
        for x in range(158 + 3 * (j % 2), 320, 6):
            g = 176 - (y - 17) * 18 / 16
            if x > g:
                o.r(x, y, 4, 1, "f0906c")
                o.r(x + 4, y, 1, 3, "b04a36")
    o.l((176, 17), (320, 17), c="f7b08c")
    o.r(158, 32, 162, 2, "a5432f")
    o.poly([(196, 29), (202, 19), (240, 19), (238, 29)], "16357c")
    for i in range(5):
        o.l((202 + i * 9.5, 19), (196 + i * 10.5, 29), c=GRISC)
    o.l((199, 24), (239, 24), c="4c78d8")
    o.r(288, 2, 1, 16, "3a3848")               # antenne LoRa
    o.r(287, 12, 3, 5, NOIR)
    o.r(260, 9, 8, 9, "e8b078")
    o.r(259, 8, 10, 2, "a5432f")


def interieur():
    o = Calque()
    o.r(168, 34, 152, SOL - 33, "f0b45c")       # façade ocre
    o.r(168, 34, 1, SOL - 33, "ffd890")
    o.r(176, 34, 137, 34, "1d3670")
    for x in range(180, 313, 9):
        for y in range(38, 66, 7):
            o.p(x + (y % 2) * 4, y, "2b4a8f")
    o.r(176, 72, 137, 36, "5b7fa6")
    o.r(176, 98, 137, 10, "4c6d93")
    o.r(176, 97, 137, 1, "8fb0cf")
    o.r(168, 68, 152, 4, BOIS)
    o.r(168, 68, 152, 1, "e0a468")
    o.r(168, 71, 152, 1, BOISF)
    o.r(176, SOL, 137, 1, GRISC)
    o.r(168, 82, 8, 26, "4c6d93")               # porte ouverte
    o.r(167, 81, 10, 1, BOISF)
    # trappe et échelle
    o.r(ECHELLE - 7, 68, 15, 4, "1d3670")
    for x in (ECHELLE - 7, ECHELLE + 6):
        o.r(x, 58, 2, SOL - 58, "e0a468")
        o.r(x + 1, 58, 1, SOL - 58, BOISF)
    for y in range(62, SOL, 5):
        o.r(ECHELLE - 5, y, 11, 1, "e0a468")
    # FabLab : outils, tiroirs, établi, oscilloscope
    o.r(188, 74, 26, 12, BOIS)
    o.r(188, 74, 26, 1, "e0a468")
    o.r(191, 76, 1, 7, GRISC); o.r(190, 81, 3, 3, ROUGE)
    o.r(196, 76, 5, 2, GRIS); o.r(198, 78, 1, 6, BOISF)
    o.r(204, 76, 1, 4, GRISC); o.r(203, 80, 3, 4, JAUNE)
    o.r(209, 76, 3, 7, VERT); o.r(210, 77, 1, 5, BOIS)
    o.r(217, 74, 21, 13, "0d1838")
    for i in range(12):
        x, y = 218 + i % 4 * 5, 75 + i // 4 * 4
        o.r(x, y, 4, 3, (ROUGE, JAUNE, BLEU, VERT, ORANGE, CREME)[(i * 5 + i // 4) % 6])
        o.p(x + 2, y + 1, NOIR)
    o.r(188, 94, 46, 2, "e0a468")
    o.r(188, 96, 46, 1, BOISF)
    for x in (190, 230):
        o.r(x, 97, 2, 11, BOISF)
    o.r(212, 98, 15, 10, "0d1838")
    for y in (99, 102, 105):
        o.r(213, y, 13, 2, "2b4a8f"); o.r(218, y, 3, 1, JAUNE)
    o.r(217, 84, 15, 10, CREME); o.r(218, 85, 10, 8, "123a34")
    for y in (86, 88, 91):
        o.p(230, y, ROUGE if y == 86 else NOIR)
    o.r(207, 90, 6, 4, "2b4a8f"); o.p(208, 91, ROUGE)     # station de soudage
    # découpe laser
    o.r(256, 95, 18, 13, ROUGE); o.r(256, 95, 18, 1, "ff8a95"); o.r(256, 106, 18, 2, NOIR)
    o.r(258, 97, 14, 5, "2a1420"); o.r(269, 103, 3, 2, JAUNE)
    # imprimante 3D
    o.r(284, 98, 28, 2, "e0a468"); o.r(284, 100, 28, 1, BOISF)
    for x in (286, 308):
        o.r(x, 101, 2, 7, BOISF)
    o.r(286, 74, 25, 24, NOIR); o.r(289, 77, 19, 17, "2b4a8f")
    o.r(291, 92, 15, 1, GRISC); o.r(303, 95, 5, 2, MENTHE); o.r(296, 72, 5, 2, ORANGE)
    # étage : serveur domotique, bureau
    o.r(177, 46, 7, 22, NOIR)
    for y in range(48, 66, 4):
        o.r(178, y, 5, 3, "3a3848")
    o.r(186, 54, 37, 2, "e0a468"); o.r(186, 56, 37, 1, BOISF)
    for x in (188, 219):
        o.r(x, 57, 2, 11, BOISF)
    o.r(187, 37, 20, 14, NOIR); o.r(195, 51, 4, 3, "3a3848")
    o.r(209, 41, 13, 10, NOIR); o.r(214, 51, 3, 3, "3a3848")
    o.r(203, 53, 12, 1, GRISC)
    # fenêtre
    o.r(254, 37, 19, 17, CREME)
    o.d.rectangle((256, 39, 270, 51), fill=(0, 0, 0, 0))
    o.r(263, 39, 1, 13, CREME); o.r(256, 45, 15, 1, CREME); o.r(253, 54, 21, 1, BOIS)
    # photos suspendues
    o.l((278, 36), (295, 39), (312, 36), c=GRISC)
    for x, y, a, b in ((281, 37, "68b8f4", VERT), (289, 38, ORANGE, "2b87cd"), (298, 38, "f6a0a0", "6b4a8a")):
        o.r(x, y, 6, 6, "ffffff"); o.r(x + 1, y + 1, 4, 2, a); o.r(x + 1, y + 3, 4, 1, b)
    # chevalet
    o.l((294, 48), (290, 67), c=BOIS); o.l((302, 48), (307, 67), c=BOIS); o.l((298, 45), (298, 67), c=BOISF)
    o.r(290, 61, 18, 1, "e0a468")
    o.r(291, 47, 16, 14, "ffffff"); o.r(291, 60, 16, 1, GRISC)
    # support de l'IA-Cam
    o.r(233, 45, 9, 1, "e0a468"); o.r(237, 43, 2, 2, GRIS)
    return o


TABLEAU = Image.new("RGBA", (14, 12))
for _y in range(12):
    for _x in range(14):
        _k = ("4a3680", "7a4a8a", "c25a86", "ec6c6e", "f79a6a", "ffc876", "ffd88a")[_y] if _y < 7 else \
            ("ffb070", "3a6ab0", "2b5a9a", "3a6ab0", "24508c")[_y - 7]
        if (_x - 5) ** 2 + (_y - 5) ** 2 < 6 and _y < 7:
            _k = "fff3b0"
        if _y > 7 and abs(_x - 5) < 2 and _y % 2:
            _k = "ffd88a"
        if 9 <= _x <= 12 and _y == 8 or _x == 10 and 4 <= _y < 8 or _x == 11 and 6 <= _y < 8:
            _k = "2a1c3a"
        TABLEAU.putpixel((_x, _y), rgb(_k))

LOGO = ("OO.....OO", "OWW...WWO", ".WWW.WWW.", ".W.WOW.W.", ".W..O..W.", ".W.....W.", ".W.....W.")
PAL_LOGO = {"O": ORANGE, "W": CREME}


def ecrans(o, t):
    # carte et trace GPS
    o.r(188, 38, 18, 12, MENTHE)
    o.r(188, 46, 18, 4, "7cc4f0"); o.r(188, 41, 7, 1, "ffffff"); o.r(198, 38, 1, 8, "ffffff")
    trace = [(190, 47), (192, 44), (195, 43), (197, 40), (200, 42), (203, 39)]
    u = (t * 7 / N) % 1
    for i in range(int(u * 24) + 1):
        o.p(*le_long(trace, i / 24), ROUGE)
    x, y = le_long(trace, u)
    o.r(x, y, 2, 2, NOIR)
    # code qui défile
    r = random.Random(3)
    lignes = [(r.randrange(3), r.choice((2, 3, 4)), r.choice((2, 3, 4)), r.choice((ORANGE, "7cc4f0", MENTHE)), r.choice((JAUNE, "ffffff"))) for _ in range(16)]
    for j in range(4):
        a, b, c, k, m = lignes[(j + t // 6) % 16]
        o.r(210 + a, 42 + 2 * j, b, 1, k); o.r(211 + a + b, 42 + 2 * j, c, 1, m)


# ------------------------------------------------------------- le personnage
PEAU, PEAU2, CHEV, CHEV2 = "eab690", "cf946f", "211820", "4a363d"
PULL, PULL2, PULL3 = "2a7554", "1b5139", "3c9169"
JEAN, JEAN2 = "5f7cd0", "465da6"
TETE = (
    "....HHHHHHH...",
    "..HHhhhhhHHH..",
    ".HHhhhHHhhhHH.",
    ".HHHHHHHHHHHHH",
    ".HHHHHHsssHHH.",
    ".HHHHsssssssH.",
    ".HHssHHHsHHHs.",
    ".HssKKKsssKKKs",
    ".SKKLLLKsKLLLK",
    ".SsKLeLKKKLeLK",
    "..sKLLLKsKLLLK",
    "..ssKKKsSSKKK.",
    "..tssmsssmss..",
    "...ttsmmmst...",
    "....tttttt....",
)
PAL = dict(H=CHEV, h=CHEV2, s=PEAU, S=PEAU2, K=NOIR, L="dcecf8", e="241a1e", t="b98463", m="a65a4c", o="a65a4c")


def personnage(im, x, y, action, k, sens):
    c = Calque(100, 90)
    ox, oy = 50, 70                            # les pieds
    pas = k * .62
    marche, assis, dos, roule = action == "marche", action == "code", action == "grimpe", action == "velo"
    by = oy - (round(abs(math.sin(pas))) if marche else 0)

    def membre(a, b, col, e=3):
        c.l(a, b, c=col, e=e)

    def bras(main, col, epaule=(0, -14), coude=None):
        e = (ox + epaule[0], by + epaule[1])
        m = (ox + main[0], by + main[1])
        if coude:
            q = (ox + coude[0], by + coude[1])
            membre(e, q, col); membre(q, m, col)
        else:
            membre(e, m, col)
        c.r(m[0] - 1, m[1] - 1, 3, 3, PEAU)

    if assis:
        c.r(ox - 7, oy - 7, 11, 2, "3a3848"); c.r(ox - 8, oy - 18, 2, 12, "3a3848")
        c.r(ox - 2, oy - 5, 2, 4, GRIS); c.r(ox - 5, oy - 1, 8, 1, NOIR)
        by = oy - 1
        membre((ox - 2, oy - 9), (ox + 5, oy - 9), JEAN); membre((ox + 5, oy - 9), (ox + 5, oy - 3), JEAN)
        c.r(ox + 4, oy - 2, 5, 2, ROUGE)
    elif roule:
        by = oy - 9
        a = k * .75
        for s, col in ((math.pi, JEAN2), (0, JEAN)):
            px, py = ox + 3 * math.cos(a + s), oy - 5 + 3 * math.sin(a + s)
            g = (ox + 4 + math.cos(a + s), oy - 11 + 1.5 * math.sin(a + s))
            membre((ox - 4, oy - 17), g, col); membre(g, (px, py - 1), col)
            c.r(px - 1, py, 4, 2, ROUGE)
    elif dos:
        z = 2 if (k // 3) % 2 else 0
        for s, w in ((-2, z), (2, 2 - z)):
            membre((ox + s, oy - 9), (ox + s, oy - 3 - w), JEAN if s < 0 else JEAN2)
            c.r(ox + s - 1, oy - 2 - w, 3, 2, ROUGE)
    else:
        for s, col, ch in ((-1, JEAN2, "b81f33"), (1, JEAN, ROUGE)):
            f = 0 if s > 0 else math.pi
            dx = 5 * math.cos(pas + f) if marche else 2 * s
            dy = max(0, 2.6 * math.sin(pas + f)) if marche else 0
            X, Y = round(ox + dx), round(oy - dy)
            g = (ox + (s + dx) / 2 + (1 if marche else 0), by - 5)
            membre((ox + s, by - 9), g, col); membre(g, (X, Y - 2), col)
            c.r(X - 1, Y - 2, 5, 1, ch); c.r(X - 1, Y - 1, 5, 1, "ffffff")

    # bras arrière
    w = 4 * math.cos(pas)
    if marche:
        bras((-w, -8), PULL2)
    elif action in ("photo", "soude", "imprime") or assis and not 62 <= k < 74:
        bras({"photo": (8, -20), "code": (10, -13), "soude": (8, -14), "imprime": (9, -14)}[action], PULL2)

    # buste ; penché en avant sur le vélo
    if roule:
        for j in range(9):
            c.r(ox - 6 + j * .6, by - 7 - j, 8, 1, PULL); c.r(ox - 6 + j * .6, by - 7 - j, 2, 1, PULL2)
        tx, ty = ox - 4, by - 30
    else:
        c.r(ox - 4, by - 17, 8, 9, PULL); c.r(ox - 4, by - 17, 2, 9, PULL2); c.r(ox - 4, by - 9, 8, 1, PULL2)
        c.r(ox, by - 17, 3, 1, PULL3)
        if not dos:
            c.p(ox + 1, by - 13, "ffffff"); c.p(ox + 2, by - 14, "ffffff")
        tx, ty = ox - 7, by - 31
    if dos:
        c.d.rounded_rectangle((ox - 6, by - 31, ox + 6, by - 21), 4, fill=rgb(CHEV))
        c.r(ox - 7, by - 25, 1, 3, PEAU); c.r(ox + 7, by - 25, 1, 3, PEAU)
        c.r(ox - 3, by - 30, 6, 2, CHEV2); c.r(ox - 3, by - 20, 7, 1, PEAU); c.r(ox - 2, by - 19, 5, 2, PEAU2)
        z = 3 if (k // 3) % 2 else 0
        for s, w2 in ((-5, z), (5, 3 - z)):
            membre((ox + s, by - 15), (ox + s, by - 20 - w2), PULL2, 2)
            c.r(ox + s - 1, by - 22 - w2, 2, 2, PEAU)
    else:
        c.motif(tx, ty, TETE, PAL)
        if k % 41 in (12, 13):                 # clignement
            for x0 in (4, 10):
                c.r(tx + x0, ty + 8, 3, 3, PEAU); c.r(tx + x0, ty + 9, 3, 1, PEAU2)
        if roule:                              # casque
            c.d.pieslice((tx, ty - 2, tx + 13, ty + 12), 180, 360, fill=rgb(CREME))
            c.r(tx, ty + 5, 14, 1, GRISC)
            for i in (3, 6, 9):
                c.r(tx + i, ty - 1, 2, 3, ORANGE)
            c.l((tx + 2, ty + 6), (tx + 5, ty + 14), c=CHEV2)

    # bras avant et ce qu'il tient
    if marche:
        bras((w, -8), PULL)
    elif action == "photo":
        lever = min(1, k / 6, (43 - k) / 6)
        m = (8, -10 - round(11 * lever))
        bras(m, PULL, coude=(5, -11))
        X, Y = ox + m[0], by + m[1] - 3
        c.r(X - 1, Y, 7, 5, NOIR); c.r(X, Y - 1, 3, 1, NOIR); c.r(X + 6, Y + 1, 2, 3, "3a3848"); c.p(X + 7, Y + 2, "7cc4f0")
        c.p(X, Y + 1, ROUGE)
    elif action == "meteo":
        lever = max(0, min(1, (k - 4) / 6, (44 - k) / 5))
        bras((4 + 6 * lever, -8 - 9 * lever), PULL)
    elif action == "soude":
        q = round(1.4 * math.sin(k * .35))
        bras((10 + q, -17), PULL, coude=(5, -12))
        c.l((ox + 11 + q, oy - 18), (ox + 15 + q, oy - 16), c=BLEU, e=2); c.p(ox + 16 + q, oy - 15, "ffffff")
    elif action == "imprime":
        if k < 14:
            bras((12, -14), PULL)
        else:
            m = min(1, (k - 14) / 6)
            bras((10 - m, -14 - 5 * m), PULL)
            c.motif(ox + 6, by - 27 - round(5 * m) + 5, LOGO, PAL_LOGO)
    elif action == "peint":
        q = round(4 * math.sin(k * .42)), round(3 * math.sin(k * .27))
        c.r(ox + 2, by - 11, 6, 3, BOIS); c.p(ox + 3, by - 11, ROUGE); c.p(ox + 5, by - 11, JAUNE); c.p(ox + 7, by - 11, BLEU)
        bras((9 + q[0] / 2, -15 + q[1]), PULL)
        X, Y = ox + 10 + q[0] / 2, by - 16 + q[1]
        c.l((X, Y), (X + 4, Y - 2), c=BOISF); c.p(X + 5, Y - 2, (ROUGE, JAUNE, BLEU)[k // 12 % 3])
    elif action == "code":
        if 62 <= k < 74:                       # ça compile !
            bras((7, -27), PULL, (1, -14)); bras((-9, -27), PULL2, (-4, -14))
        else:
            bras((10, -13 - k // 2 % 2), PULL, coude=(4, -11))
    elif roule:
        membre((ox + 1, by - 13), (ox + 8, by - 10), PULL); c.r(ox + 7, by - 11, 3, 3, PEAU)

    q = c.im if sens > 0 else c.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    X, Y = round(x) - (50 if sens > 0 else 49), round(y) - 70
    im.paste(q, (X, Y), q)


# ------------------------------------------------------------------- bulles
def bulle(o, x, y, l, h, pointe):
    o.r(x + 1, y - 1, l - 2, h + 2, MARINE); o.r(x - 1, y + 1, l + 2, h - 2, MARINE); o.r(x, y, l, h, MARINE)
    o.r(x + 1, y, l - 2, h, CREME); o.r(x, y + 1, l, h - 2, CREME)
    for j in range(3):
        o.r(pointe - 2 + j, y + h + j, 5 - 2 * j, 1, CREME)
        o.p(pointe - 3 + j, y + h + j + (j < 0), MARINE); o.p(pointe + 3 - j, y + h + j, MARINE)
    o.p(pointe, y + h + 3, MARINE)


def soleil_icone(o, x, y):
    o.rond(x, y, 2, JAUNE)
    for a in range(0, 360, 45):
        o.p(x + 4.3 * math.cos(math.radians(a)), y + 4.3 * math.sin(math.radians(a)), ORANGE)


# -------------------------------------------------------------- composition
FIXE = None


def image(t):
    global FIXE
    if FIXE is None:
        ext = pcb()
        ext.im.alpha_composite(jardin().im)
        toit(ext)
        FIXE = paysage(), ext, interieur()
    x, y, action, k, sens = JOURNEE[t]
    n, amb = nuit(t), np.array(lumiere(t)[1])
    dedans = x >= 170
    o = ciel(t)
    im = o.im
    im.alpha_composite(teinte(nuages(t), amb * .55 + .45 * (1 - .8 * n)))
    im.alpha_composite(teinte(FIXE[0], amb))
    im.alpha_composite(teinte(mer(t).im, amb))
    o.d = ImageDraw.Draw(im)
    reflets(o, t)
    if n > .35:                                # la ville s'allume
        r = random.Random(2)
        for i in range(34):
            X, Y = 93 + r.randrange(68), HORIZON - 2 - r.randrange(7)
            if r.random() < n and (t // 9 + i) % 17:
                o.p(X, Y, "ffe08a")

    # dehors
    e = FIXE[1].copie()
    fleurs(e, t); palmes(e, t); station(e, t)
    for pts, c in FILS:
        e.l(*pts[:-3], c=c)
    if action != "velo" and action != "absent":
        velo(e, VELO)
    elif action == "velo":
        velo(e, round(x), k * .5 * sens, sens)
    if not dedans and action != "absent":
        personnage(e.im, x, y, action, k, sens)
    dessine_rover(e, t)
    im.alpha_composite(teinte(e.im, amb))

    # ce qui brille
    X, s = rover(t)
    for a in range(-2, 3):
        d = 5 + (t * 2 + a * 3) % 14
        o.p(X + s * (6 + d), SOL - 7 + a * d * .16, ROUGE)
    texte(o, MAT - 4, SOL - 23, "24", MENTHE) if t % 80 < 40 else texte(o, MAT - 4, SOL - 23, "58", "7cc4f0")
    o.p(MAT + 3, SOL - 15, VERT if t % 16 < 8 else "0d5a30")
    for i in range(5):
        u = (t * 5 / N + i / 5) % 1
        for q in range(4):
            X, Y = le_long(PISTE, max(0, u - q * .006))
            o.p(X, Y, "7fe0ff" if q == 0 else "3f8ae0")
    for j, (pts, c) in enumerate(FILS):
        for i in range(2):
            X, Y = le_long(pts[:-3], (t * 11 / N + i / 2 + j / 3) % 1)
            o.r(X, Y, 2, 1, "ffffff")
    if n > .4:                                 # lucioles
        for i in range(8):
            if (t // 4 + i * 3) % 7 < 4:
                X = 26 + i * 17 + 6 * math.sin(TAU * t * 9 / N + i * 2)
                Y = SOL - 13 - i * 5 % 13 + 4 * math.sin(TAU * t * 7 / N + i)
                o.p(X, Y, "fff3b0")
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    o.p(X + dx, Y + dy, JAUNE, 90)
    o.r(288, 1, 1, 2, ROUGE if t % 14 < 7 else "6a1220")
    w = t % 24 // 5
    if w < 3:
        for a in (0, 180):
            q = 3 + 3 * w
            o.d.arc((288 - q, 4 - q, 288 + q, 4 + q), a - 40, a + 40, fill=rgb("7fe0ff" if n > .4 else "ffffff"))

    # dedans
    m = FIXE[2].copie()
    for pts, c in FILS:
        m.l(*pts[-3:], c=c)
    ecrans(m, t)
    for i, Y in enumerate(range(49, 66, 4)):
        m.p(179, Y, VERT if (t // 3 + i * 5) % 7 else "0d5a30"); m.p(181, Y, ORANGE if (t // 2 + i * 3) % 5 < 2 else "5a3018")
    for i in range(10):
        m.p(218 + i, 89 + round(2.4 * math.sin(i * .9 + t * .45)), "5cf0a0")
    m.r(196, 92, 9, 2, VERT); m.r(199, 91, 3, 1, NOIR)        # la carte à souder
    if DEBUT["soude"] + 38 < t < DEBUT["retour"]:
        m.p(197, 91, ROUGE if t % 8 < 4 else "5a1020"); m.p(204, 91, "7fe0ff" if t % 8 >= 4 else "16357c")
    q = 259 + round(5 + 5 * math.sin(TAU * t * 21 / N))      # laser
    m.r(258, 97, 14, 1, GRIS); m.r(q, 98, 2, 1, GRISC); m.r(q, 99, 1, 2, "ff5a6a"); m.p(q, 101, "ffffff")
    d = DEBUT["imprime"]                                     # l'impression du logo
    fait = 7 if d <= t < d + 14 else 0 if d + 14 <= t < d + 40 else ((t - d - 40) % N) / (N - 40) * 7
    z = min(7, math.ceil(fait))
    for j in range(z):
        m.motif(294, 91 - j, (LOGO[6 - j],), PAL_LOGO)
    bx = 293 + (round(4 + 4 * math.sin(t * .55)) if z < 7 else 9)
    m.r(289, 87 - z, 19, 1, GRISC); m.r(bx, 86 - z, 4, 3, ROUGE); m.p(bx + 1, 89 - z, JAUNE)
    p = t - DEBUT["peint"]                                   # la toile avance ; celle de la veille reste jusqu'à midi
    if p < 0:
        p = min(50, max(0, DEBUT["soude"] + 30 - t) * 2)
    if p:
        a = np.asarray(TABLEAU).copy()
        r = np.random.default_rng(1).random((12, 14)) * .5 + np.linspace(0, .5, 12)[:, None]
        a[..., 3] = np.where(r < p / 50, 255, 0)
        g = Image.fromarray(a, "RGBA")
        m.im.alpha_composite(g, (292, 48))
    m.r(200, 72, 14, 1, "ffffff"); m.r(286, 72, 8, 1, "ffffff")
    m.r(247, 34, 1, 3, NOIR); m.r(244, 37, 7, 2, ORANGE)
    # IA-Cam : la tête pivote vers lui
    v = 1 if not dedans or x > 238 else -1
    haut = y < ETAGE + 4 and dedans
    m.r(235, 39, 6, 5, NOIR); m.r(241 if v > 0 else 234, 40, 1, 3, "7cc4f0"); m.p(236 if v > 0 else 239, 40, ROUGE if t % 10 < 5 else "5a1020")
    if dedans:
        personnage(m.im, x, y, action, k, sens)
    if haut and action != "grimpe":
        a, b, c1, h = round(x) - 9, round(y) - 33, 17, 17
        for X, Y, i, j in ((a, b, 1, 1), (a + c1, b, -1, 1), (a, b + h, 1, -1), (a + c1, b + h, -1, -1)):
            m.l((X, Y), (X + 3 * i, Y), c="6bff8a"); m.l((X, Y), (X, Y + 3 * j), c="6bff8a")
    if action == "soude" and k > 5:
        q = 197 + round(1.4 * math.sin(k * .35))
        if k % 3:
            m.p(q, 91, "ffffff"); m.p(q + k % 3 - 1, 89, JAUNE); m.p(q + 2, 90 - k % 4, ORANGE)
        for i in range(5):
            m.p(q + 1.6 * math.sin(k * .25 + i), 88 - 3 * i - k % 3, "e8eef5", 210 - 38 * i)
    if action == "imprime" and k > 19:
        for i, (dx, dy) in enumerate(((3, -36), (18, -33), (19, -22), (9, -40))):
            if (k // 3 + i) % 3 == 0:
                X, Y = 271 + dx, SOL + dy
                m.p(X, Y, "ffffff")
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    m.p(X + a, Y + b, JAUNE)

    # éclairage des pièces
    a = np.asarray(m.im).astype(float)
    g = np.ones((H, L, 3)) * (1 - n * np.array((.52, .46, .22)))
    allume = np.array((1, .95, .84)) * n + (1 - n)
    if dedans and y <= ETAGE + 14:
        g[34:68, 176:313] = allume
    if dedans and y > ETAGE + 14:
        g[72:109, 168:313] = allume
    for x0, y0, x1, y1 in ((188, 38, 206, 50), (210, 42, 221, 50), (178, 48, 183, 66), (218, 85, 228, 93), (258, 97, 272, 102), (289, 77, 308, 94)):
        g[y0:y1, x0:x1] = 1
    a[..., :3] = np.clip(a[..., :3] * g, 0, 255)
    im.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))

    # bulles
    o.d = ImageDraw.Draw(im)
    if action == "photo":
        if k in (15, 16, 17):                  # flash
            o.rond(round(x) - 13, y - 22, 6 - 2 * (k - 15), "ffffff")
        if k > 19:
            Y = SOL - 62 + max(0, 24 - k)
            X = round(x) - 14
            o.r(X - 1, Y - 1, 26, 25, MARINE); o.r(X, Y, 24, 23, "ffffff")
            o.r(X + 2, Y + 2, 20, 16, "7cc4f0"); o.r(X + 2, Y + 11, 20, 7, "2b87cd")
            o.poly([(X + 2, Y + 11), (X + 8, Y + 5), (X + 12, Y + 9), (X + 16, Y + 6), (X + 21, Y + 11)], "7a92c4")
            o.r(X + 7, Y + 5, 3, 2, "ffffff"); o.r(X + 17, Y + 3, 3, 3, JAUNE)
            o.poly([(X + 7, Y + 11), (X + 7, Y + 15), (X + 11, Y + 15)], "ffffff"); o.r(X + 5, Y + 16, 8, 1, ROUGE)
    if action == "meteo" and k > 9:
        bulle(o, 112, 34, 34, 13, 129)
        soleil_icone(o, 119, 40)
        texte(o, 128, 38, "24°", MARINE)
    if action == "velo" and 6 < x < 300:
        X = min(max(round(x) - 13, 2), 70)
        bulle(o, X, 44, 26, 17, min(max(round(x) + 2 * sens, X + 4), X + 21))
        o.r(X + 2, 46, 22, 13, MENTHE); o.r(X + 2, 55, 22, 4, "7cc4f0"); o.r(X + 14, 46, 1, 9, "ffffff")
        trace = [(X + 4, 56), (X + 8, 52), (X + 11, 53), (X + 15, 48), (X + 21, 50)]
        u = min(1, k / 30)
        for i in range(int(u * 34) + 1):
            o.p(*le_long(trace, i / 34), ROUGE)
        a, b = le_long(trace, u)
        o.r(a, b - 1, 2, 2, NOIR)
    if action == "code" and 60 <= k < 78:
        bulle(o, 214, 18, 14, 11, 224)
        o.l((217, 23), (220, 26), (225, 20), c=VERT, e=2)
    return im.convert("RGB")


def agrandie(t):
    return image(t).resize((L * ZOOM, H * ZOOM), Image.Resampling.NEAREST)


if __name__ == "__main__":
    if sys.argv[1:2] == ["planche"]:
        moments = [int(v) for v in sys.argv[3:]] or [DEBUT["photo"] + 30, DEBUT["meteo"] + 25, DEBUT["soude"] + 20, DEBUT["imprime"] + 26,
                   DEBUT["peint"] - 26, DEBUT["peint"] + 36, DEBUT["code"] + 40, DEBUT["code"] + 66, DEBUT["retour"] + 40, DEBUT["depart"] + 14]
        if len(moments) == 1:
            agrandie(moments[0]).save(sys.argv[2])
        else:
            p = Image.new("RGB", (L * 5 + 6, (H * 5 // 2 + 6) * ((len(moments) + 1) // 2)))
            for i, t in enumerate(moments):
                p.paste(image(t).resize((L * 5 // 2, H * 5 // 2), Image.Resampling.NEAREST), (i % 2 * (L * 5 // 2 + 6), i // 2 * (H * 5 // 2 + 6)))
            p.save(sys.argv[2])
        print(N, "images,", round(N * DUREE / 1000), "s", DEBUT)
    else:
        with Pool(8) as pool:
            images = pool.map(agrandie, range(N), chunksize=16)
        sortie = Path(__file__).resolve().parent.parent / "images" / "banniere.webp"
        images[0].save(sortie, save_all=True, append_images=images[1:], duration=DUREE, loop=0, lossless=True, quality=60, method=3)
        print(N, "images,", sortie.stat().st_size // 1024, "Ko")

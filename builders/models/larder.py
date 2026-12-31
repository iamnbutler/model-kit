"""Fruit, preserves and baking for the pantry and market stalls.

Fruit stands on Y = 0 with its stalk up. Jars show their label towards +Z.
"""

from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from boards import TownSheet, nail, plain, plank
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, unit
from softform import catmull, tube
from town_finish import exterior
from turned import Soft, Turned, curve, even, fillet, lay, leaf, mottle, ramp, skin, smooth

LEAF, STALK = "6f9434", "6b4a2e"


# Pumpkin


def ribs(count, depth, seed=0):
    """Rounded ribs of uneven width with a sharp groove between them."""
    rng = Random(seed)
    k = [rng.uniform(-0.045, 0.045) for _ in range(3)]

    def bend(a):
        return a + k[0] * np.sin(2 * a + 1) + k[1] * np.sin(3 * a) + k[2] * np.sin(5 * a + 2)

    def lobe(a):
        return np.abs(np.sin(count * bend(a) / 2)) ** 0.6

    def shape(a, r, y):
        return r * (1 - depth * (1 - lobe(a))), y - 0.055 * r * (1 - lobe(a)) * (y > 0.04)

    return shape, lobe


def squash(m, r, h, count=10, *, turn=0.0, tone=("f0923a", "e4711f", "b9480f"), seed=0, step=6, rows=2, at=(0, 0, 0)):
    """A ribbed pumpkin body of radius r and height h."""
    shape, lobe = ribs(count, 0.17, seed)
    form = Turned(
        curve([(0.0, 0.07 * h), (0.3 * r, 0.03 * h), (0.62 * r, 0.0), (0.9 * r, 0.17 * h), (r, 0.42 * h), (0.965 * r, 0.67 * h), (0.76 * r, 0.9 * h), (0.47 * r, h), (0.2 * r, 0.94 * h), (0.0, 0.86 * h)], rows),
        shape,
    )
    lit, base, dark = tone

    def colour(a, s, p, n):
        c = ramp(p[..., 1] / h, [(0, dark), (0.2, base), (0.6, base), (0.95, lit)])
        c = lay(c, "a53c0c", 0.95 * (1 - lobe(a)) ** 1.25)
        c = lay(c, "ffc06a", 0.3 * smooth(0.55, 1, lobe(a)) * smooth(0.3, 0.8, p[..., 1] / h))
        c = lay(c, "8f8a34", 0.55 * smooth(0.42 * r, 0.1 * r, np.hypot(p[..., 0], p[..., 2])) * (p[..., 1] > h / 2))
        # The pale side it rested on in the field.
        c = lay(c, "f7c684", 0.6 * smooth(0.5, 1.0, np.cos(a - 3.9)) * smooth(0.6 * h, 0.15 * h, p[..., 1]))
        return c * (1 + 0.045 * mottle(p / r, 3.1, seed))[..., None]

    part = Mesh()
    form.draw(part, count * step, colour)
    m.put(part, V(*at), rot(np.degrees(turn)))
    return form


def pumpkin():
    m = Soft(soft=62, ao=0.07, rough=0.62)
    form = squash(m, 0.224, 0.312, 10, seed=4)
    rng = Random(8)
    for i in range(10):
        # A soft highlight down each rib.
        a = (i + 0.5) * tau / 10 + rng.uniform(-0.05, 0.05)
        form.stroke(m, [(a, 0.74), (a + 0.02, 0.68), (a, 0.6 - 0.05 * rng.random())], 0.0085, "fdb768", 0.0011, steps=3)
    for _ in range(26):
        form.spot(m, rng.uniform(0, tau), rng.uniform(0.42, 0.72), rng.uniform(0.0016, 0.003), "f3a556", 0.0011, 5)
    path = catmull([(0, 0.262, 0), (0.002, 0.297, 0.002), (0.012, 0.335, 0.006), (0.043, 0.366, 0.006), (0.071, 0.378, 0.0)], 3)
    size = np.interp(np.linspace(0, 1, len(path)), [0, 0.2, 0.45, 0.8, 1], [0.05, 0.031, 0.02, 0.0205, 0.025])
    rows, tones, side = [], [], X
    for i, (p, r) in enumerate(zip(path, size)):
        t = i / (len(path) - 1)
        d = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        side = unit(side - d * (side @ d))
        w = np.cross(side, d)
        a = np.arange(15) * tau / 15
        ridge = 0.84 + 0.16 * np.cos(5 * a)
        rows.append([p + (side * cos(q + 0.9 * t) + w * sin(q + 0.9 * t)) * r * k for q, k in zip(a, ridge)])
        tones.append(lay(ramp(np.full(15, t), [(0, "4c6b2f"), (0.4, "6d8240"), (1, "9a9a5e")]), "35501f", 0.8 * (1 - ridge) / 0.32))
    skin(m, rows, tones)
    cut = unit(path[-1] - path[-2])
    ring = np.array(rows[-1])
    m.face([mid(ring, q, 0.8) + cut * 0.0025 for q in ring], "d9c48f", cut)
    skin(m, [ring, [mid(ring, q, 0.8) + cut * 0.0025 for q in ring]], "b9a874")
    return m


def mid(ring, q, t):
    return np.mean(ring, axis=0) * (1 - t) + q * t


# Apples, pears and oranges

APPLE = [(0.0, 0.3), (0.12, 0.27), (0.34, 0.03), (0.6, 0.02), (0.87, 0.36), (1.0, 0.86), (0.99, 1.2), (0.82, 1.54), (0.55, 1.68), (0.29, 1.62), (0.11, 1.42), (0.0, 1.28)]
# Fewer rings for fruit packed in a tray.
PACKED = [(0.0, 0.05), (0.5, 0.02), (0.84, 0.32), (1.0, 0.88), (0.97, 1.26), (0.78, 1.57), (0.5, 1.68), (0.24, 1.58), (0.0, 1.28)]
PEAR = [(0.0, 0.16), (0.14, 0.12), (0.4, 0.0), (0.74, 0.16), (0.98, 0.62), (0.97, 1.05), (0.76, 1.56), (0.52, 2.05), (0.42, 2.46), (0.32, 2.72), (0.12, 2.82), (0.0, 2.76)]
ORANGE = [(0.0, 0.035), (0.1, 0.03), (0.3, 0.02), (0.58, 0.16), (0.82, 0.4), (0.97, 0.74), (1.0, 1.0), (0.95, 1.3), (0.8, 1.58), (0.57, 1.78), (0.32, 1.88), (0.12, 1.87), (0.0, 1.83)]
RED = ("cf2f36", "8f1a2a", "f2b84a")
GREEN = ("93b53a", "5f7f22", "e4d667")


def fruit(m, kind, r, tones, *, n=20, rows=2, at=(0, 0, 0), R=None, seed=0, dots=14, leafy=True, stalk=True, coarse=False, rings=0):
    """One apple, pear or orange. tones are skin, shadow and blush."""
    rng = Random(seed)
    base, dark, blush = tones
    outline = {"apple": APPLE, "pear": PEAR, "orange": ORANGE}[kind]
    form = Turned(np.array(PACKED if coarse else even(curve(outline, 8), rings) if rings else curve(outline, rows)) * r)
    top = form.p[:, 1].max()
    if kind == "apple":
        # Five shallow shoulders, clearest underneath.
        form.shape = lambda a, q, y: (q * (1 + 0.032 * np.cos(5 * a + seed) * (1.1 - y / top)), y)
    elif kind == "pear":
        form.shape = lambda a, q, y: (q * (1 + 0.025 * np.sin(2 * a + seed)), y)
    face = rng.uniform(0, tau)
    streaks = np.array([max(0, rng.uniform(-0.7, 1)) for _ in range(n)])
    part = Mesh()

    def colour(a, s, p, w):
        h = p[..., 1] / top
        c = ramp(h, [(0, dark), (0.35, base), (1, base)])
        side = 0.5 + 0.5 * np.cos(a - face)
        c = lay(c, blush, 0.62 * smooth(0.45, 1, side + 0.25 * mottle(p / r, 1.7, seed)) * smooth(0.12, 0.6, h))
        hub = np.hypot(p[..., 0], p[..., 2]) / r
        if kind == "orange":
            # Pitted peel.
            c = lay(c, "ffc063", 0.35 * smooth(0.5, 1, h))
            c = lay(c, "8c9a3a", 0.35 * smooth(0.34, 0.12, hub) * (h > 0.6))
            return c * (1 + 0.05 * mottle(p / r, 5, seed))[..., None]
        if kind == "apple":
            # Streaks run down from the shoulder, one or two vertices wide.
            wide = streaks[np.arange(a.shape[1]) % len(streaks)]
            c = lay(c, blush, 0.5 * wide * smooth(0.3, 0.8, h) * smooth(0.16, 0.4, hub))
        c = lay(c, "b7a24a" if kind == "apple" else "a8873c", 0.8 * smooth(0.42, 0.1, hub) * (h > 0.6))
        c = lay(c, "4a2c1c", 0.8 * smooth(0.2, 0.05, hub) * (h < 0.3))
        return c * (1 + 0.05 * mottle(p / r, 2.6, seed + 5))[..., None]

    form.draw(part, n, colour)
    lift = 0.012 * r
    for _ in range(dots):
        s = form.height(rng.uniform(0.4, 1.4) * r * (1.4 if kind == "pear" else 1), 0.15, 0.9)
        form.spot(part, rng.uniform(0, tau), s, rng.uniform(0.014, 0.024) * r, lay(rgb(base), blush if kind != "orange" else "c9651a", 0.5), lift, 5)
    hub = form.point(0, 1)[1]
    if kind == "orange":
        if stalk:
            part.lathe(V(0, hub - 0.03 * r, 0), [(0.13 * r, 0), (0.1 * r, 0.05 * r), (0.04 * r, 0.09 * r), (0.0, 0.09 * r)], 7, "7c8a3c", caps=False)
    elif stalk:
        lean, tall = rng.uniform(0.14, 0.26) * r, (0.98 if kind == "apple" else 0.62) * r * (1 if leafy else 0.7)
        tube(part, [(0, hub - 0.04 * r, 0), (0.25 * lean, hub + 0.5 * tall, 0), (lean, hub + tall, 0.02 * r)], [0.055 * r, 0.04 * r, 0.06 * r], ["4f3520", STALK, "8a6238"], 6, 2)
    if leafy:
        root = V(0.07 * r, hub + {"apple": 0.52, "pear": 0.3, "orange": 0.05}[kind] * r, 0.02 * r)
        leaf(part, root, root + V(1.02 * r, 0.12 * r, -0.05 * r), 0.6 * r, LEAF, up=V(-0.2, 0.72, 0.68), arch=0.16)
    m.put(part, V(*at), R)
    return form


def single(kind, r, tones, seed, **kw):
    """One loose fruit. Crates hold dozens, so it stays near 1,000 triangles."""
    m = Soft(soft=70, ao=0.05, rough=0.5)
    fruit(m, kind, r, tones, n=26, rings={"orange": 15, "apple": 18, "pear": 20}[kind], seed=seed, **kw)
    return m


# Preserves


def jar(fill, lid, pieces, emblem):
    """A preserve jar with a printed band. fill is the deep, main and backlit colour."""
    deep, main, glow = fill
    m = Soft(soft=52, ao=0.035, rough=0.42)
    form = Turned(fillet([(0.0, 0.0), (0.079, 0.0), (0.0872, 0.012), (0.0875, 0.07), (0.0875, 0.146), (0.0815, 0.171), (0.069, 0.184), (0.069, 0.19)], [0, 0.007, 0.012, 0, 0.034, 0.02, 0.006, 0], 2))

    def colour(a, s, p, n):
        y = p[..., 1]
        c = ramp(y, [(0.0, glow), (0.009, tint(glow, 1.12)), (0.018, main), (0.06, deep), (0.14, main), (0.163, glow), (0.172, tint(glow, 1.2)), (0.196, tint(glow, 1.1))])
        # Light passes through the sides of the glass.
        c = lay(c, glow, 0.42 * np.abs(np.sin(a - 0.5)) ** 4 * (y > 0.012))
        return c * (1 + 0.07 * mottle(p, 34, 3))[..., None]

    form.draw(m, 30, colour)
    rng = Random(5)
    lo, hi = form.height(0.02, 0.2, 0.96), form.height(0.16, 0.2, 0.96)
    pieces(m, form, rng, lambda y: form.height(y, lo, hi), deep, main)
    for a, w, y0, y1 in ((-0.72, 0.0065, 0.027, 0.06), (-0.72, 0.006, 0.142, 0.163), (-0.58, 0.003, 0.03, 0.05), (1.05, 0.004, 0.024, 0.052)):
        form.stroke(m, [(a, form.height(y0, 0.2, 0.96)), (a, form.height(y1, 0.2, 0.96))], w, tint(glow, 1.45), 0.0013, steps=3, taper=0.55)
    # Paper band, very slightly proud, with a printed line along each edge.
    band = Turned([(0.0874, 0.0652), (0.0889, 0.066), (0.0889, 0.135), (0.0874, 0.1358)])

    def paper(a, s, p, n):
        y = p[..., 1]
        c = ramp(y, [(0.066, "ecd9ae"), (0.1, "fbeecb"), (0.135, "f3e2ba")])
        return c * (1 + 0.025 * mottle(p, 60, 9))[..., None]

    band.draw(m, 30, paper)
    for y in (0.0672, 0.1312):
        Turned([(0.0892, y), (0.0892, y + 0.0026)]).draw(m, 30, tint(main, 1.02))
    emblem(m, band)
    # Lid with a rolled lip, a grip ring and a pressed panel.
    r0 = 0.0808
    top = Turned(fillet([(0.07, 0.187), (0.0824, 0.187), (0.0838, 0.1905), (0.0814, 0.1945), (r0, 0.198), (r0, 0.2125), (0.0745, 0.2222), (0.0575, 0.2224), (0.055, 0.2206), (0.0, 0.221)], [0, 0, 0, 0, 0, 0, 0.007, 0, 0, 0], 2),
                 lambda a, r, y: (r - 0.0012 * (np.cos(22 * a) < 0) * (y > 0.1965) * (y < 0.2135), y))
    lit, gold, shade = lid

    def brass(a, s, p, n):
        c = ramp(p[..., 1], [(0.187, shade), (0.191, lit), (0.195, shade), (0.206, gold), (0.216, lit), (0.223, gold)])
        c = lay(c, shade, 0.5 * (np.cos(22 * a) < 0) * (p[..., 1] > 0.1965) * (p[..., 1] < 0.2135))
        c = lay(c, lit, 0.55 * smooth(0.5, 1, np.cos(a + 0.8)) * smooth(0.2, 0.9, n[..., 1]))
        return lay(c, shade, 0.5 * smooth(0.0558, 0.0545, np.hypot(p[..., 0], p[..., 2])) * smooth(0.05, 0.0555, np.hypot(p[..., 0], p[..., 2])))

    top.draw(m, 44, brass)
    return m


BRASS = ("ffd876", "eeb13d", "b87a24")


def berries(m, form, rng, at, deep, main):
    """Whole fruit pressed against the glass, above and below the label."""
    for i in range(24):
        y = rng.uniform(0.03, 0.054) if i % 2 else rng.uniform(0.145, 0.156)
        a, r = i * tau / 24 + rng.uniform(-0.1, 0.1), rng.uniform(0.006, 0.0105)
        form.spot(m, a, at(y), r, tint(deep, 0.86), 0.0006, 9, 0.9)
        form.spot(m, a - 0.02, at(y + 0.0022), r * 0.5, lay(rgb(deep), main, 0.75), 0.001, 6, 0.7, 0.4)


def peel(m, form, rng, at, deep, main):
    """Curls of peel hanging in the jelly."""
    for i in range(26):
        y = rng.uniform(0.026, 0.056) if i % 2 else rng.uniform(0.144, 0.158)
        a, d = i * tau / 26 + rng.uniform(-0.1, 0.1), rng.choice((-1, 1))
        path = [(a + 0.045 * k, at(y + 0.0042 * d * sin(pi * k / 3) + 0.001 * k)) for k in range(4)]
        form.stroke(m, path, rng.uniform(0.0028, 0.004), rng.choice(("b5520f", "ffc45c", "d06a18")), 0.0008, steps=2, taper=0.6)


def raspberry(m, band):
    """A ripe berry printed in relief on the label."""
    mid_s = band.height(0.1, 0.2, 0.8)
    oval(m, band, mid_s, "fff8e2", "a43a52")
    at = band.point(0, mid_s)
    rng = Random(2)
    rows = ((-0.0165, 1), (-0.0105, 2), (-0.0035, 3), (0.0035, 4), (0.0098, 3))
    for j, (y, count) in enumerate(rows):
        for i in range(count):
            x = (i - (count - 1) / 2) * 0.0088
            bead = Mesh()
            bead.lathe(V(0, 0, 0), [(0.0051, 0.0), (0.004, 0.0036), (0.0, 0.0053)], 7, tint("d0304a", 0.88 + 0.08 * j + rng.uniform(-0.05, 0.05)), axis=Z, caps=False)
            m.put(bead, at + V(x, y, 0.0004 - x * x * 5))
    for s, d in ((-1, 0.011), (0, 0.0125), (1, 0.011)):
        root = at + V(0, 0.0118, 0.0036)
        leaf(m, root, root + V(s * d, 0.0062 + 0.004 * (s == 0), 0.0006), 0.0066, "6b9a3c", up=Z, rows=3, across=2, arch=0.05)


def slice_of_orange(m, band):
    """A cut orange printed in relief on the label."""
    mid_s = band.height(0.1, 0.2, 0.8)
    oval(m, band, mid_s, "fff8e2", "c9691c")
    at = band.point(0, mid_s)
    disc = Mesh()
    disc.lathe(V(0, 0, 0), [(0.0185, 0.0), (0.0185, 0.0018), (0.0172, 0.003), (0.0158, 0.0032)], 24, "f08a22", axis=Z, caps=False)
    disc.lathe(V(0, 0, 0), [(0.0158, 0.0032), (0.0, 0.0034)], 24, "ffe9b8", axis=Z, caps=False)
    for i in range(9):
        a = i * tau / 9
        wedge = [(0.0024, 0), (0.0138, -0.27), (0.0146, 0.0), (0.0138, 0.27)]
        disc.face([V(r * cos(a + b), r * sin(a + b), 0.0042) for r, b in wedge], [tint("ffab3a", 1.08), "f7932a", "ffb347", "f7932a"], Z)
    m.put(disc, at)
    for s in (-1, 1):
        root = at + V(s * 0.004, 0.0165, 0.0022)
        leaf(m, root, root + V(s * 0.0125, 0.0058, 0.0008), 0.0072, "6b9a3c", up=Z, rows=3, across=2, arch=0.05)


def oval(m, band, s, tone, line):
    """A framed panel on the front of the label."""
    for k, c, lift in ((1.0, line, 0.0006), (0.915, tone, 0.0011)):
        ring = [(0.031 * k * cos(a) / 0.0889, s + 0.026 * k * sin(a) * SPAN) for a in np.arange(24) * tau / 24]
        p, n = band.point(*np.array(ring).T, lift), band.normal(*np.array(ring).T)
        hub, w = band.point(0, s, lift), band.normal(0, s)
        for i, j in pairwise([*range(24), 0]):
            m.face([hub, p[i], p[j]], c, w, norm=[w, n[i], n[j]])


SPAN = 0.93 / 0.0715  # Label profile covered by one metre of height.


# Market tray


def tray():
    """Slatted tray with a heap of apples. The long side runs along Z."""
    m = Soft(soft=60, ao=0.06, rough=0.62, paint=TownSheet())
    wood = Random(3)

    for i in range(4):
        plank(m, ((i - 1.5) * 0.119, 0.013, 0), (0.113, 0.014, 0.742), tint("a9673a", wood.uniform(0.9, 1.04)))
    for s in (-1, 1):
        plank(m, (0, 0.006, s * 0.24), (0.478, 0.012, 0.05), "8a4f2c")
        for y, h in ((0.058, 0.062), (0.134, 0.062)):
            plank(m, (s * 0.2425, y, 0), (0.016, h, 0.756), tint("c4793f", wood.uniform(0.93, 1.06)))
        for y, h in ((0.052, 0.076), (0.14, 0.084)):
            plank(m, (0, y, s * 0.3765), (0.5, h, 0.018), tint("bb6f38", wood.uniform(0.95, 1.05)))
        for t in (-1, 1):
            plank(m, (t * 0.219, 0.098, s * 0.35), (0.03, 0.168, 0.034), "8f532e")
            for y in (0.045, 0.071, 0.121, 0.147):
                nail(m, (t * 0.219, y, s * 0.3855), Z * s)
        # Dark hand hold with a worn lip.
        for k, tone, z in ((1.0, "dc9a5c", 0.3858), (0.82, "3c2118", 0.3864)):
            ring = [V(0.052 * k * np.sign(cos(a)) * abs(cos(a)) ** 0.55, 0.142 + 0.0145 * k * np.sign(sin(a)) * abs(sin(a)) ** 0.8, s * z) for a in np.arange(18) * tau / 18]
            m.face(ring, tone, Z * s, norm=Z * s)
    rng = Random(12)
    r = 0.0735
    spots = [((i - 1) * 0.1465, 0.092, (j - 2) * 0.1415) for i in range(3) for j in range(5)]
    spots += [((i - 0.5) * 0.147, 0.202, (j - 1.5) * 0.1415) for i in range(2) for j in range(4)]
    for i, (x, y, z) in enumerate(spots):
        high = i >= 15
        k = rng.uniform(0.95, 1.03)
        tones = RED if rng.random() < 0.8 else ("d8663a", "9a2f26", "f0cf5c")
        R = rot(rng.uniform(0, 360)) @ rot(rng.uniform(-24, 24) if high else rng.uniform(-46, 46), X) @ rot(rng.uniform(-20, 20), Z)
        # Tilt about the middle of the fruit.
        c = V(0, 0.86 * r * k, 0)
        fruit(m, "apple", r * k, tones, n=14, rows=1, coarse=True, at=V(x + rng.uniform(-0.004, 0.004), y, z) + c - R @ c, R=R, seed=i, dots=4 if high else 2, leafy=high and i % 2 == 1)
    return exterior(plain(m))


# Aniseed ring


def ring_biscuit():
    """A crackled ring, 5 cm across, toasted at the edges."""
    m = Soft(soft=75, ao=0.004, rough=0.7)
    n, k = 46, 15
    a = np.arange(n) * tau / n
    q = np.arange(k + 1) * tau / k - pi / 2
    A, Q = np.meshgrid(a, q)
    swell = 1 + 0.055 * np.sin(3 * A + 0.6) + 0.03 * np.sin(7 * A)
    # Flat where it sat on the tray, domed above.
    y = np.where(np.sin(Q) < -0.55, -0.55, np.sin(Q))
    R = 0.01695 + 0.0078 * swell * np.cos(Q) * np.where(np.cos(Q) < 0, 0.96, 1)
    H = (y + 0.55) * 0.0086 * (1 + 0.05 * np.sin(4 * A + 1))
    P = np.stack([R * np.sin(A), H, R * np.cos(A)], axis=-1)
    bump = mottle(P, 330, 2)
    P[..., 1] += bump * 0.00042 * (H > 0.002)
    top = smooth(0.35, 0.95, np.sin(Q))
    c = ramp(top + 0.16 * bump, [(0, "b4681f"), (0.35, "d98f36"), (0.75, "f0bd68"), (1, "f8d48c")])
    c = lay(c, "8f4a16", 0.75 * smooth(0.0032, 0.0, H))
    c = lay(c, "c67a2a", 0.5 * smooth(0.2, 0.6, mottle(P, 160, 7)))
    skin(m, P, c)
    rng = Random(14)

    def on(a, t):
        """Point and normal on the crust. t runs from the inner to the outer edge."""
        g = pi / 2 - (t - 0.5) * 1.9
        s = 1 + 0.055 * sin(3 * a + 0.6) + 0.03 * sin(7 * a)
        r = 0.01695 + 0.0078 * s * cos(g)
        p = V(r * sin(a), (sin(g) + 0.55) * 0.0086 * (1 + 0.05 * sin(4 * a + 1)), r * cos(a))
        return p, unit(V(cos(g) * sin(a), sin(g) * 1.1, cos(g) * cos(a)))

    # Fine cracks where the dough opened in the oven.
    for i in range(13):
        b, t = i * tau / 13 + rng.uniform(-0.15, 0.15), rng.uniform(0.2, 0.55)
        pts = [on(b + 0.05 * j + rng.uniform(-0.03, 0.03), t + 0.12 * j) for j in range(4)]
        for j, ((p, u), (w, v)) in enumerate(pairwise(pts)):
            side = unit(np.cross(u, w - p)) * (0.00026 if j == 1 else 0.00016)
            m.face([p + u * 0.00022 - side, w + v * 0.00022 - side * 0.7, w + v * 0.00022 + side * 0.7, p + u * 0.00022 + side], "a45f1e", u, norm=[u, v, v, u])
    for i in range(17):
        p, u = on(i * tau / 17 + rng.uniform(-0.14, 0.14), rng.uniform(0.18, 0.84))
        d = unit(np.cross(u, V(rng.uniform(-1, 1), rng.uniform(-0.3, 0.3), rng.uniform(-1, 1))))
        seed = Mesh()
        seed.lathe(V(0, 0, 0), [(0.0, -0.00115), (0.00036, -0.0008), (0.0005, -0.0001), (0.00036, 0.0007), (0.0, 0.0013)], 7, "8a5a22", axis=Y, caps=False)
        for f in seed.faces:
            mark = round(np.arctan2(*f[0].mean(0)[[0, 2]]) / tau * 7) % 2
            f[1][:] = rgb_pair(mark)
        m.put(seed, p + u * 0.00022, np.column_stack((unit(np.cross(d, u)), d, u)))
    for i in range(34):
        # Sugar.
        p, u = on(rng.uniform(0, tau), rng.uniform(0.22, 0.8))
        w = 0.00022
        b = unit(np.cross(u, V(1, 0.2, rng.uniform(-1, 1))))
        d = np.cross(u, b)
        tip = p + u * w * 1.7
        base = [p + (b * cos(z) + d * sin(z)) * w * 1.4 for z in (0, tau / 3, 2 * tau / 3)]
        for x, z in pairwise([*base, base[0]]):
            m.face([x, z, tip], "fff3d6", (x + z) / 2 - p)
    return m


def rgb_pair(dark):
    return tint("b98238" if dark else "7a4c1c", 1.0)


MODELS = {
    "mb-fluted-pumpkin": {None: pumpkin},
    "tw-apple-tray": {None: tray},
    "tw-berry-jam": {None: partial(jar, ("7a1c38", "9c2f4c", "cf6a80"), BRASS, berries, raspberry)},
    "tw-marmalade": {None: partial(jar, ("c85f12", "e8871f", "fbb653"), BRASS, peel, slice_of_orange)},
    "coast-anise": {None: ring_biscuit},
    "tw-red-apple": {None: partial(single, "apple", 0.0745, RED, 3)},
    "tw-orchard-apple": {None: partial(single, "apple", 0.0745, GREEN, 6)},
    "tw-pear": {None: partial(single, "pear", 0.0508, ("c9cb3c", "8b9a28", "e2a04a"), 2)},
    "tw-tangerine": {None: partial(single, "orange", 0.0605, ("ec6420", "b8420e", "ff8c36"), 1, leafy=False, dots=26)},
    "tw-leafy-orange": {None: partial(single, "orange", 0.0622, ("f6942c", "cf6312", "ffbd55"), 4, dots=26)},
}

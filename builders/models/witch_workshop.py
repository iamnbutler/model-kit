"""Alchemy, brooms, lights and garden fittings for the witch's hut.

Bench pieces share the scale of the 0.82 m workbench. Glass is opaque and
painted, like the kit's bottles. Clips last eight seconds or divide it.
"""

from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from encampment import flame
from mesh import Mesh, O, V, X, Y, Z, mix, rot, tint, unit
from thimblewick import BOTH, CUT, DARK, GOLD, HONEY, IRON, LINEN, OAK, panel
from town_finish import TownSheet, grain
from softform import catmull, tube
from witch_hut import bundle, crescent
from witchwood import MOSS, PLUM, ROCK, Lit, cast, ivy, limb, mossy, sway

POT, POT_RIM = "3a3348", "51476a"
COPPER, COPPER_LIT = "b5653a", "d98b52"
BRASS = "d9a03f"
WAX, WAX_LIT = "e9dfc6", "fff3d2"
GLASS = {
    "violet": ("5d3a8a", "9a63cf", "d3a9f2"),
    "green": ("2f6a3c", "77bf3c", "d3f27c"),
    "amber": ("9a4a22", "e08a2f", "ffd56e"),
    "blue": ("2c4a86", "4f83c4", "a9d3f0"),
    "rose": ("8a2f5c", "cc5a8e", "f4aecb"),
}


def wooden(m):
    """Give plain brown timber the grain from the building sheet."""
    m.paint = TownSheet()
    for p, c, uv, _, n, group in m.faces:
        if (uv != 6).any():
            continue
        uv[:] = [233, 232]
        r, g, b = c[0]
        if not group and 45 < r < 200 and g < r * 0.8 and b <= g and b > g * 0.3 and np.ptp(p, axis=0).max() > 0.05:
            uv[:] = grain(p, n)
    return m


def ember(m, at, h, r):
    """One candle flame in three painted steps."""
    at = V(*at)
    rows = [(r * 0.3, 0, "ff8f36"), (r * 0.82, h * 0.12, "ffa53c"), (r, h * 0.28, "ffc04a"), (r * 0.78, h * 0.5, "ffdc78"), (r * 0.4, h * 0.76, "ffee9e"), (0, h, "fff6c8")]
    m.lathe(at, rows, 9, "ffd25e", caps=False)


def candle(m, light, at, h, r, seed=0, c=WAX):
    at = V(*at)
    rng = Random(seed)
    m.lathe(at, [(r * 1.5, 0, tint(c, 0.9)), (r * 1.12, r * 0.5, c), (r, r * 0.9, c), (r * 0.98, h, WAX_LIT), (r * 0.8, h + r * 0.06, WAX_LIT), (r * 0.62, h - r * 0.08, tint(c, 1.02)), (r * 0.2, h - r * 0.3, "f7d79a")], 13, c, phase=seed, caps=(False, True))
    for i in range(3):
        a = rng.random() * tau
        d = V(cos(a), 0, sin(a)) * r * 0.98
        top = at + d + Y * h * 0.99
        run = h * rng.uniform(0.3, 0.66)
        m.pipe([top - d * 0.2, top + d * 0.12 - Y * r * 0.3, top + d * 0.1 - Y * run], [r * 0.2, r * 0.25, r * 0.3], WAX_LIT, 6, smooth=True)
    m.cylinder(at + Y * (h - r * 0.4), at + Y * (h + r * 0.45), r * 0.11, DARK, 4, caps=False)
    ember(light, at + Y * (h + r * 0.3), r * 2.7, r * 0.62)


def flicker(period=8, seed=0, n=32):
    rng = Random(seed)
    rows = [(1, 1, 1)] + [(rng.uniform(0.9, 1.07), rng.uniform(0.84, 1.16), rng.uniform(0.9, 1.07)) for _ in range(n - 1)] + [(1, 1, 1)]
    return {"scale": [(period * i / n, *v) for i, v in enumerate(rows)]}


def candles():
    m = Lit("Flicker", soft=50, ao=0.05)
    spots = [((0, 0, 0), 0.21, 0.036, 1), ((0.085, 0, 0.03), 0.13, 0.031, 2), ((-0.078, 0, 0.034), 0.09, 0.034, 3), ((0.02, 0, 0.09), 0.055, 0.029, 4), ((-0.03, 0, -0.075), 0.15, 0.028, 5)]
    m.lathe(V(0.005, 0, 0.01), [(0.16, 0, tint(WAX, 0.86)), (0.15, 0.012, WAX), (0.09, 0.019, WAX_LIT)], 18, WAX)
    lights = []
    for at, h, r, k in spots:
        light = Mesh()
        candle(m, light, V(*at) + Y * 0.012, h, r, k)
        lights.append((V(*at) + Y * (0.012 + h + r * 0.3), light, k))
    for at, light, k in lights:
        m.part(f"Flame {k}", light, "amber", at, flicker(8, k))
    return m


def cauldron(state="bubbling"):
    """A pot-bellied iron cauldron on three feet over split logs."""
    hot = state == "bubbling"
    m, fire, brew = Lit("Brewing", soft=34, ao=0.14), Mesh(), Mesh()
    rng = Random(31)
    for i in range(11):
        a = i * tau / 11
        part = Mesh()
        part.lathe(O, [(0.15, 0), (0.166, 0.08), (0.14, 0.17), (0.08, 0.215)], 6, ROCK[i % 4])
        m.put(part, V(cos(a), 0, sin(a)) * 0.72, rot(-i * 33), V(1, rng.uniform(0.75, 1.1), 1))
        if i % 3 == 0:
            mossy(m, V(cos(a), 0, sin(a)) * 0.89, 0.09, i)
    m.lathe(O, [(0.62, 0.012), (0.5, 0.04), (0.2, 0.06)], 11, "3a2734")
    for i in range(7):
        a = i * tau / 7 + 0.2
        d = V(cos(a), 0, sin(a))
        m.cylinder(d * 0.56 + Y * 0.08, d * 0.12 + Y * 0.19, (0.07, 0.055), OAK if hot else DARK, 6)
        m.cylinder(d * 0.575 + Y * 0.077, d * 0.56 + Y * 0.08, 0.055, HONEY, 6)
    if hot:
        for i in range(9):
            a = i * tau / 9
            flame(fire, V(0.42 * cos(a), 0.11, 0.42 * sin(a)), rng.uniform(0.24, 0.4), 0.1, cos(a) * 0.36)
    y = 0.27
    for i in range(3):
        a = i * tau / 3 + 0.5
        d = V(cos(a), 0, sin(a))
        m.pipe([d * 0.5 + Y * 0.03, d * 0.44 + Y * 0.18, d * 0.34 + Y * 0.4], [0.05, 0.058, 0.08], POT, 6, smooth=False)
    m.lathe(
        Y * y,
        [
            (0.2, 0, tint(POT, 0.8)),
            (0.33, 0.032, tint(POT, 0.88)),
            (0.44, 0.105, POT),
            (0.515, 0.2, POT),
            (0.55, 0.31, tint(POT, 1.06)),
            (0.545, 0.42, tint(POT, 1.1)),
            (0.5, 0.52, tint(POT, 1.14)),
            (0.445, 0.6, tint(POT, 1.1)),
            (0.435, 0.635, POT_RIM),
            (0.475, 0.655, POT_RIM),
            (0.505, 0.685, tint(POT_RIM, 1.08)),
            (0.508, 0.72, tint(POT_RIM, 1.2)),
            (0.49, 0.742, tint(POT_RIM, 1.3)),
            (0.45, 0.742, tint(POT_RIM, 1.2)),
            (0.43, 0.715, POT_RIM),
            (0.4, 0.62, POT),
        ],
        28,
        POT,
        caps=(True, False),
    )
    for i in range(14):
        a = i * tau / 14
        if i % 2:
            m.lathe(Y * (y + 0.62) + V(cos(a), 0, sin(a)) * 0.445, [(0.024, 0), (0.015, 0.02)], 5, BRASS, axis=V(cos(a), 0, sin(a)))
    for s in BOTH:
        ring = [V(s * 0.54, y + 0.5, 0) + V(s * 0.04 * sin(q), -0.09 * cos(q) * 1.1 - 0.03, 0.085 * sin(q)) for q in np.arange(8) * tau / 8]
        m.cylinder((s * 0.5, y + 0.55, 0), (s * 0.57, y + 0.55, 0), 0.045, BRASS, 7)
        m.pipe(ring, 0.017, IRON, 5, closed=True, smooth=False)
    top = y + 0.665
    n = 24
    rim = [V(0.425 * cos(i * tau / n), top, 0.425 * sin(i * tau / n)) for i in range(n)]
    ring = [V(0.24 * cos(i * tau / n + 0.2), top + 0.018, 0.24 * sin(i * tau / n + 0.2)) for i in range(n)]
    dull = not hot
    for i in range(n):
        j = (i + 1) % n
        lo, hi = ("5b8a35", "7da545") if dull else ("74c437", "b5ee5a")
        brew.face([rim[i], rim[j], ring[j], ring[i]], [lo, lo, hi, hi], Y)
        brew.face([ring[i], ring[j], V(0.03, top + 0.03, 0.02)], [hi, hi, "93b858" if dull else "e2ff9a"], Y)
    if hot:
        # Froth bulges over the rim, then runs down in fat drops.
        for a, w, h in ((0.62, 0.075, 0.27), (0.9, 0.055, 0.13), (1.75, 0.065, 0.2), (2.02, 0.05, 0.09), (4.4, 0.07, 0.22)):
            d = V(cos(a), 0, sin(a))
            lip = catmull([d * 0.36 + Y * (top + 0.02), d * 0.47 + Y * (top + 0.085), d * 0.535 + Y * (top + 0.03), d * 0.535 + Y * (top - 0.06), d * 0.555 + Y * (top - 0.07 - h * 0.62), d * 0.565 + Y * (top - 0.07 - h)], 2)
            brew.pipe(lip, np.interp(np.linspace(0, 5, len(lip)), range(6), [w, w * 1.15, w, w * 0.72, w * 0.66, w * 0.92]), [mix_c("8fd63e", "c4f56c", abs(1 - i / 5)) for i in range(len(lip))], 10, smooth=True)
            brew.lathe(lip[-1], [(w * 0.92, 0), (w * 0.86, w * 0.36), (w * 0.56, w * 0.74), (0, w * 0.95)], 10, "8fd63e", axis=-Y)
    paddle = Mesh()
    paddle.cylinder((0.02, top - 0.1, 0.04), (0.52, top + 0.72, 0.12), (0.03, 0.022), HONEY, 6)
    paddle.lathe(V(0.53, top + 0.735, 0.121), [(0.034, -0.03), (0.045, 0.0), (0.02, 0.04)], 6, BRASS, axis=V(0.5, 0.82, 0.08))
    if not hot:
        m.put(paddle)
        m.put(brew)
        return m
    m.part("Fire", fire, "amber", (0, 0.13, 0), flicker(8, 3))
    m.part("Brew", brew, "brew")
    # The paddle stirs from a hub in the brew. Its handle draws a wide circle.
    stir = [(8 * i / 32, 14 * sin(tau * i / 16), 9 * cos(tau * i / 16) - 9, 7 * sin(tau * i / 16)) for i in range(33)]
    m.part("Paddle", paddle, None, (0.05, top + 0.02, 0.04), stir)
    for i in range(7):
        a, r = i * 2.4, 0.09 + 0.036 * i
        at = V(cos(a) * r, top + 0.01, sin(a) * r)
        size = 0.055 + 0.022 * (i % 3)
        orb = Mesh()
        orb.lathe(at, [(size * cos(a), size * sin(a), mix_c("8fdc46", "f0ffc4", 0.3 + 0.5 * a)) for a in np.linspace(-0.5, 1.45, 6)], 12, "b8f45e", caps=(False, True))
        m.part(f"Bubble {i + 1}", orb, "brew", at, bubble(i / 7, 4 if i % 2 else 2.6667, 0.32))
    return m


def bubble(start, life, rise, clip=8):
    """Swell on the surface, lift off and pop. Two or three lives fit in the clip."""
    scale, move = [], []
    n = 48
    for k in range(n + 1):
        f = (start + k * clip / n / life) % 1.0
        g = np.interp(f, [0, 0.5, 0.86, 0.93, 1], [0.04, 0.95, 1.1, 0.04, 0.04])
        h = np.interp(f, [0, 0.55, 0.93, 0.94, 1], [0, 0, rise, 0, 0])
        scale.append((clip * k / n, g, g, g))
        move.append((clip * k / n, 0.03 * sin(f * 6) * (h > 0), h, 0))
    base = move[0][1:]
    return {"scale": scale, "translation": move} if base is not None else {}


def besom(m, at=O, lean=None):
    """A bundle of birch twigs bound to a crooked ash handle."""
    q = Mesh()
    rng = Random(16)
    q.pipe([V(0, 0.5, 0), V(0.018, 0.84, 0.01), V(-0.022, 1.2, 0), V(0.016, 1.56, -0.01)], [0.03, 0.027, 0.029, 0.024], [CUT, HONEY, HONEY, "c07b4a"], 7, smooth=False)
    q.lathe(V(0.016, 1.555, -0.01), [(0.03, 0), (0.036, 0.022), (0.016, 0.055)], 7, BRASS)
    # Three overlapping skirts of twig, each cut to an uneven hem.
    for n, r0, r1, foot, head, c, turn in ((11, 0.12, 0.19, 0.05, 0.42, "7d5230", 0.2), (12, 0.095, 0.165, 0.015, 0.5, "b07a42", 0.5), (10, 0.06, 0.12, 0.0, 0.5, "93602f", 0)):
        for i in range(n):
            a, b = (i - 0.56) * tau / n + turn, (i + 0.56) * tau / n + turn
            mid = (a + b) / 2
            hem = foot + rng.uniform(0, 0.055)
            shade = tint(c, rng.uniform(0.88, 1.2))
            at_ = lambda t, r, y: V(cos(t) * r, y, sin(t) * r * 0.86)
            p = [at_(a, r1, hem + 0.04), at_(mid, r1 * 1.08, hem), at_(b, r1, hem + 0.045)]
            k = [at_(a, r1 * 0.98, 0.21), at_(mid, r1 * 1.1, 0.2), at_(b, r1 * 0.98, 0.21)]
            h = [at_(a, 0.05, head), at_(mid, 0.058, head), at_(b, 0.05, head)]
            out = at_(mid, 1, 0)
            for u, v in ((0, 1), (1, 2)):
                tone = tint(shade, 0.93 if u else 1.07)
                for f in ([p[u], p[v], k[v]], [p[u], k[v], k[u]], [k[u], k[v], h[v]], [k[u], h[v], h[u]]):
                    q.face(f, tone, out)
                    if f[0] is p[u]:
                        q.face([x * V(0.93, 1, 0.93) for x in f], tint(tone, 0.6), -out)
    q.face([V(cos(i * tau / 9) * 0.15, 0.09, sin(i * tau / 9) * 0.13) for i in range(9)], "4f3320", -Y)
    q.lathe(O, [(0.056, 0.47), (0.062, 0.56), (0.04, 0.63)], 9, "93602f", caps=(False, True))
    for y, r, c in ((0.42, 0.1, "7a45a6"), (0.475, 0.082, BRASS), (0.53, 0.076, "7a45a6")):
        q.lathe(Y * y, [(r - 0.014, -0.02), (r, -0.014), (r, 0.014), (r - 0.014, 0.02)], 9, c, caps=False)
    for s in BOTH:
        q.face([V(0.01 * s, 0.42, 0.108), V(0.115 * s, 0.475, 0.125), V(0.105 * s, 0.37, 0.13)], "8f55bd", Z)
        q.face([V(0.01 * s, 0.42, 0.108), V(0.115 * s, 0.475, 0.125), V(0.105 * s, 0.37, 0.13)], "6a3a90", -Z)
        q.face([V(0.006 * s, 0.42, 0.11), V(0.085 * s, 0.24, 0.178), V(0.03 * s, 0.25, 0.182)], "8f55bd", Z)
        q.face([V(0.006 * s, 0.42, 0.11), V(0.085 * s, 0.24, 0.178), V(0.03 * s, 0.25, 0.182)], "6a3a90", -Z)
    m.put(q, V(*at), lean)


def broom(state="standing"):
    if state == "standing":
        m = Lit(ao=0.05)
        besom(m)
        return m
    m, q, dust = Lit("Sweeping", ao=0.05), Mesh(), Mesh()
    besom(q)
    # A little dust and a leaf stay on the ground beneath the enchanted broom.
    for i in range(9):
        a = i * 2.4
        dust.lathe(V(0.24 + 0.05 * i, 0, 0.1 * sin(a)), [(0.02 + 0.004 * (i % 3), 0), (0.0, 0.018)], 5, ("8a6f7d", "a08b9a", MOSS[2])[i % 3])
    m.put(dust)
    n = 32
    sweep = [(4 * i / n, 0.17 * sin(tau * i / n), 0.03 * (1 - cos(2 * tau * i / n)) / 2 + 0.012, 0.015 * sin(2 * tau * i / n)) for i in range(n + 1)]
    lean = [(4 * i / n, 10 * sin(tau * i / n + 0.4), 0, 17 * sin(tau * i / n + 0.35)) for i in range(n + 1)]
    m.part("Broom", q, None, O, {"translation": sweep, "rotation": lean})
    spark = Mesh()
    for i in range(7):
        a = i * 2.4
        p = V(cos(a) * (0.1 + 0.02 * i), 0.26 + 0.19 * i, sin(a) * 0.16)
        w = 0.014 + 0.006 * (i % 3)
        spark.lathe(p, [(0, -w * 2), (w * 0.62, 0), (0, w * 2)], 4, "d8ff8a")
    m.part("Sparks", spark, "brew", O, {"translation": sweep, "rotation": [(4 * i / n, 90 * i / n * 4, 0, 0) for i in range(n + 1)]})
    return m


def bench():
    """A thick plank on turned legs, with a drawer and a rail of hooks."""
    m = Lit(ao=0.12)
    top, w, d = 0.82, 1.7, 0.66
    for i in range(3):
        z = (i - 1) * d / 3
        m.box((0.01 * (i - 1), top - 0.035, z), (w + 0.05 * (i % 2), 0.07, d / 3 - 0.008), tint(HONEY, (0.94, 1.05, 0.98)[i]), b=0.012)
    m.box((0, top - 0.13, 0), (w - 0.16, 0.13, d - 0.1), CUT)
    for x in BOTH:
        for z in BOTH:
            at = V(x * (w / 2 - 0.14), 0, z * (d / 2 - 0.1))
            m.lathe(at, [(0.052, 0), (0.06, 0.05), (0.04, 0.09), (0.056, 0.25), (0.036, 0.42), (0.054, 0.56), (0.05, top - 0.19)], 8, OAK)
            m.box(at + Y * (top - 0.14), (0.12, 0.15, 0.12), OAK)
    m.box((0, 0.2, 0), (w - 0.24, 0.045, d - 0.16), CUT)
    for s in BOTH:
        panel(m, s * 0.33, top - 0.13, d / 2 - 0.022, 0.5, 0.105, 0.03, "3f7046")
        m.lathe(V(s * 0.33, top - 0.13, d / 2 - 0.022), [(0.018, 0), (0.024, 0.02), (0.012, 0.034)], 7, GOLD, axis=Z)
    # Ring stains and a burn in the top.
    for x, z, r, c in ((-0.42, 0.13, 0.055, "7d4a8e"), (0.3, 0.2, 0.05, "6f8a35"), (0.02, 0.16, 0.036, "5c3323")):
        disc_y(m, x, z, top + 0.001, r, c)
    return wooden(m)


def disc_y(m, x, z, y, r, c, inner=0.72):
    n = 12
    for i in range(n):
        a, b = i * tau / n, (i + 1) * tau / n
        m.face([V(x + r * q * cos(t), y + 0.0015, z + r * q * sin(t)) for t, q in ((a, 1), (b, 1), (b, inner), (a, inner))], c, Y)


def flask(m, at, r, kind, *, neck=0.5, fill=0.62, cork=True, light=None):
    """Round-bottomed flask. The liquid is the brighter band below the shoulder."""
    dark, mid, pale = GLASS[kind]
    at = V(*at)
    glass = "b9cdd2"
    y = r * 0.96
    rows = []
    for a in np.linspace(-1.25, 1.12, 11):
        rr, h = r * cos(a), y + r * sin(a)
        rows.append((rr, h, mix_c(dark, mid, (a + 1.25) / 1.6) if a < fill else glass))
    lip = y + r * sin(1.12)
    rows += [(r * 0.3, lip + r * neck, tint(glass, 1.08)), (r * 0.42, lip + r * neck + r * 0.06, "dfeef0"), (r * 0.42, lip + r * neck + r * 0.15, "dfeef0")]
    m.lathe(at, rows, 16, mid)
    yy = y + r * sin(fill) + r * 0.01
    rr = r * cos(fill) + 0.0012
    (light or m).lathe(at + Y * (yy - r * 0.07), [(rr * 1.045, 0, pale), (rr * 0.985, r * 0.1, pale)], 16, pale, caps=False)
    for q in (2.0, 2.35):
        b = q + 0.0
        p = at + V(cos(b) * r * 0.86, y + r * 0.42, sin(b) * r * 0.86)
        m.lathe(p, [(r * 0.085, 0), (0, r * 0.03)], 8, "ffffff", axis=V(cos(b), 0.45, sin(b)))
    if cork:
        m.lathe(at + Y * (lip + r * neck + r * 0.1), [(r * 0.27, 0), (r * 0.33, r * 0.24), (r * 0.29, r * 0.28)], 12, "b98a55")
    return lip + r * neck


def vial(m, at, w, h, kind, light=None):
    dark, mid, pale = GLASS[kind]
    at = V(*at)
    m.lathe(at, [(w * 0.86, 0, dark), (w, h * 0.06, dark), (w, h * 0.52, mid), (w, h * 0.63, "b9cdd2"), (w * 0.95, h * 0.68, "b9cdd2"), (w * 0.76, h * 0.74, "c4d6da"), (w * 0.4, h * 0.8, "cfe0e2"), (w * 0.4, h * 0.94, "cfe0e2"), (w * 0.56, h * 0.95, "dfeef0"), (w * 0.56, h, "dfeef0")], 14, mid, phase=pi / 14)
    m.lathe(at + Y * h * 0.97, [(w * 0.33, 0), (w * 0.42, h * 0.12), (w * 0.36, h * 0.14)], 10, "b98a55")
    # Paper label wrapped on the glass, with a small sign on it.
    def wrap(a, y, lift):
        return at + V(sin(a) * w * lift, y, cos(a) * w * lift)

    for a, b in pairwise(np.linspace(-0.72, 0.72, 5)):
        m.face([wrap(a, h * 0.17, 1.03), wrap(b, h * 0.17, 1.03), wrap(b, h * 0.48, 1.03), wrap(a, h * 0.48, 1.03)], LINEN, wrap((a + b) / 2, 0, 1) - at)
    m.face([wrap(x, h * y, 1.05) for x, y in ((-0.26, 0.325), (0, 0.255), (0.26, 0.325), (0, 0.395))], PLUM, Z)


def squat(m, at, r, h, kind):
    """A square decanter with bevelled shoulders and a glass stopper."""
    dark, mid, pale = GLASS[kind]
    at = V(*at)
    m.lathe(at, [(r * 1.2, 0, dark), (r * 1.3, h * 0.07, dark), (r * 1.3, h * 0.55, mid), (r * 0.98, h * 0.68, "b9cdd2"), (r * 0.42, h * 0.74, "cfe0e2"), (r * 0.42, h * 0.84, "cfe0e2"), (r * 0.6, h * 0.86, BRASS), (r * 0.6, h * 0.9, BRASS)], 4, mid, phase=pi / 4)
    m.lathe(at + Y * h * 0.9, [(r * 0.24, 0, pale), (r * 0.46, h * 0.1, pale), (r * 0.2, h * 0.2, "ffffff")], 6, pale)


def potions(state="shelf"):
    """Bottles in a row for a shelf, or gathered for the bench."""
    m = Lit(soft=46, ao=0.03)
    if state == "shelf":
        x = -0.62
        rng = Random(8)
        for i, (kind, form) in enumerate(zip(("violet", "green", "amber", "blue", "green", "violet", "rose", "green"), "vfsvfsvf")):
            z = rng.uniform(-0.01, 0.02)
            if form == "v":
                vial(m, (x, 0, z), 0.042, rng.uniform(0.19, 0.25), kind)
            elif form == "f":
                flask(m, (x, 0, z), 0.07, kind, neck=0.7)
            else:
                squat(m, (x, 0, z), 0.05, 0.17, kind)
            x += 0.177
        return m
    flask(m, (0, 0, -0.03), 0.105, "violet", neck=0.8)
    vial(m, (0.16, 0, 0.0), 0.047, 0.27, "green")
    squat(m, (-0.165, 0, 0.01), 0.06, 0.2, "amber")
    flask(m, (0.09, 0, 0.12), 0.055, "green", neck=0.6)
    vial(m, (-0.06, 0, 0.13), 0.032, 0.14, "rose")
    return m


def still():
    """Copper alembic, glass condenser coil and a dripping receiver, all on a slate."""
    m, fire, drop = Lit("Distilling", soft=46, ao=0.05), Mesh(), Mesh()
    m.box((0.06, 0.014, 0), (0.78, 0.028, 0.32), "5b5468", b=0.012)
    # Iron ring stand over a small spirit lamp.
    at = V(-0.17, 0.028, 0)
    for i in range(3):
        a = i * tau / 3 + pi / 6
        p = V(cos(a), 0, sin(a))
        m.cylinder(at + p * 0.125, at + p * 0.098 + Y * 0.165, 0.0085, IRON, 5)
    m.lathe(at + Y * 0.16, [(0.09, 0), (0.108, 0.003), (0.108, 0.018), (0.09, 0.02)], 12, IRON, caps=False)
    m.lathe(at, [(0.05, 0), (0.058, 0.012), (0.056, 0.032), (0.036, 0.05), (0.018, 0.056), (0.018, 0.068)], 14, BRASS)
    ember(fire, at + Y * 0.07, 0.085, 0.024)
    m.lathe(
        at + Y * 0.165,
        [(0.062, 0, tint(COPPER, 0.8)), (0.1, 0.02, tint(COPPER, 0.9)), (0.126, 0.055, COPPER), (0.135, 0.095, COPPER), (0.126, 0.135, COPPER_LIT), (0.1, 0.17, COPPER_LIT), (0.06, 0.2, COPPER_LIT), (0.052, 0.225, BRASS), (0.066, 0.232, BRASS), (0.066, 0.25, BRASS), (0.05, 0.256, COPPER_LIT), (0.082, 0.305, COPPER_LIT), (0.074, 0.36, COPPER_LIT), (0.03, 0.4, tint(COPPER_LIT, 1.12))],
        20,
        COPPER,
    )
    for i in range(8):
        a = i * tau / 8
        m.lathe(at + V(cos(a) * 0.13, 0.262, sin(a) * 0.13), [(0.007, 0), (0.004, 0.006)], 5, BRASS, axis=V(cos(a), 0, sin(a)))
    neck = [at + V(0.035, 0.52, 0), at + V(0.1, 0.565, 0), at + V(0.2, 0.55, 0), at + V(0.29, 0.49, 0), at + V(0.335, 0.43, 0)]
    tube(m, neck, [0.03, 0.026, 0.021, 0.017, 0.014], [COPPER_LIT, COPPER_LIT, COPPER, COPPER, BRASS], 11, 3)
    # The coil drops through an open wooden frame.
    c = at + V(0.36, 0, 0)
    turns, n = 4, 40
    coil = [neck[-1]] + [c + V(0.058 * cos(tau * turns * i / n + pi), 0.41 - 0.23 * i / n, 0.058 * sin(tau * turns * i / n + pi)) for i in range(n + 1)]
    coil += [c + V(0.0, 0.16, 0.0), c + V(0.045, 0.142, 0.0)]
    m.pipe(coil, 0.0085, [mix_c("9fc7b8", "a9e066", i / (len(coil) - 1)) for i in range(len(coil))], 5, smooth=False)
    for s in BOTH:
        m.box(c + V(0, 0.22, s * 0.085), (0.026, 0.44, 0.018), CUT)
        m.box(c + V(0, 0.012, s * 0.085), (0.15, 0.024, 0.032), OAK)
    m.box(c + V(0, 0.44, 0), (0.034, 0.024, 0.2), HONEY)
    flask(m, c + V(0.06, 0, 0), 0.056, "green", neck=0.35, fill=0.2, cork=False)
    tip = c + V(0.045, 0.138, 0)
    drop.lathe(tip, [(0, -0.016), (0.0075, -0.009), (0, 0.006)], 6, "c9f76f")
    m.part("Lamp flame", fire, "amber", at + Y * 0.07, flicker(8, 2))
    fall = []
    for i in range(33):
        f = (i / 8) % 1.0
        fall.append((8 * i / 32, 0, -0.045 * max(0, f - 0.5) ** 2 * 4 * (i % 8 != 0), 0))
    swell = [(8 * i / 32, *(3 * [float(np.interp((i / 8) % 1.0, [0, 0.5, 1], [0.1, 1, 1]))])) for i in range(33)]
    m.part("Drip", drop, "brew", tip, {"translation": fall, "scale": swell})
    return m


def spellbook(state="open"):
    """A thick grimoire with brass corners and a moon on the cover."""
    m, glow = Lit(ao=0.03), Mesh()
    cover, page = "5a3478", "f1e3c0"
    if state == "closed":
        m.box((0, 0.012, 0), (0.25, 0.014, 0.33), cover)
        m.box((0.004, 0.047, 0), (0.232, 0.056, 0.31), page)
        for i in range(4):
            m.box((0.005, 0.03 + i * 0.012, 0), (0.234, 0.002, 0.312), "cdb98d")
        m.box((0, 0.083, 0), (0.25, 0.016, 0.33), cover)
        m.box((-0.122, 0.047, 0), (0.022, 0.084, 0.33), tint(cover, 0.86))
        for z in (-0.1, 0, 0.1):
            m.box((-0.128, 0.047, z), (0.022, 0.092, 0.02), tint(cover, 1.25))
        for x in BOTH:
            for z in BOTH:
                m.box((x * 0.106, 0.047, z * 0.146), (0.042, 0.092, 0.042), GOLD)
        part = Mesh()
        crescent(part, (0, 0, 0), 0.06, 0.012)
        m.put(part, V(0.012, 0.094, 0), rot(-90, X))
        for z in (-0.07, 0.07):
            m.box((0.125, 0.048, z), (0.014, 0.094, 0.026), OAK)
            m.box((0.131, 0.05, z), (0.012, 0.03, 0.032), GOLD)
        return m
    for s in BOTH:
        m.box((s * 0.125, 0.01, 0), (0.25, 0.016, 0.33), cover, R=rot(-s * 4, Z))
        xs = np.linspace(0, 0.232, 6)
        ys = [0.022, 0.058, 0.063, 0.058, 0.05, 0.042]
        for (x0, y0), (x1, y1) in pairwise(zip(xs, ys)):
            z = 0.153
            m.face([V(s * x0, y0, -z), V(s * x1, y1, -z), V(s * x1, y1, z), V(s * x0, y0, z)], tint(page, 0.86 + 0.6 * min(x0, 0.24)), Y)
            for k in BOTH:
                m.face([V(s * x0, y0, k * z), V(s * x1, y1, k * z), V(s * x1, 0.016, k * z), V(s * x0, 0.016, k * z)], "d5c194", k * Z)
        m.face([V(s * 0.232, 0.042, -0.153), V(s * 0.232, 0.042, 0.153), V(s * 0.232, 0.016, 0.153), V(s * 0.232, 0.016, -0.153)], "d5c194", s * X)
        for z in BOTH:
            m.box((s * 0.235, 0.017, z * 0.15), (0.04, 0.02, 0.04), GOLD)

    def on(x, z, lift=0.0022):
        q = abs(x)
        return V(x, np.interp(q, np.linspace(0, 0.232, 6), [0.022, 0.058, 0.063, 0.058, 0.05, 0.042]) + lift, z)

    # A ring and star that glow on the left page, a recipe on the right.
    n = 14
    hub = (-0.122, -0.02)
    for i in range(n):
        a, b = i * tau / n, (i + 1) * tau / n
        glow.face([on(hub[0] + r * cos(t), hub[1] + r * sin(t)) for t, r in ((a, 0.078), (b, 0.078), (b, 0.068), (a, 0.068))], "7cc63a", Y)
    pts = [(hub[0] + 0.066 * sin(i * tau * 2 / 5), hub[1] - 0.066 * cos(i * tau * 2 / 5)) for i in range(6)]
    for (x0, z0), (x1, z1) in pairwise(pts):
        d = unit(V(x1 - x0, 0, z1 - z0))
        side = V(-d[2], 0, d[0]) * 0.0032
        for t in range(3):
            p, q = (mix(V(x0, 0, z0), V(x1, 0, z1), (t + e) / 3) for e in (0, 1))
            glow.face([on((p - side)[0], (p - side)[2], 0.003), on((q - side)[0], (q - side)[2], 0.003), on((q + side)[0], (q + side)[2], 0.003), on((p + side)[0], (p + side)[2], 0.003)], "8ed646", Y)
    for i in range(8):
        z = -0.115 + i * 0.03
        x1 = 0.205 - 0.045 * ((i * 5) % 3) / 2
        for a, b in pairwise(np.linspace(0.05, x1, 4)):
            m.face([on(a, z), on(b, z), on(b, z + 0.006), on(a, z + 0.006)], "7d5a68" if i else "7a45a6", Y)
    m.face([on(0.012, 0.03, 0.004), on(0.026, 0.03, 0.004), V(0.03, 0.02, 0.2), V(0.012, 0.02, 0.2)], "4f8a3a", Y)
    m.part("Star circle", glow, "brew")
    return m


def mix_c(a, b, t):
    rgb = lambda c: np.array(list(bytes.fromhex(c)), float)
    return rgb(a) * (1 - min(1, max(0, t))) + rgb(b) * min(1, max(0, t))


def mortar():
    m = Lit(soft=46, ao=0.03)
    m.lathe(O, [(0.062, 0), (0.067, 0.008), (0.062, 0.018), (0.043, 0.03), (0.058, 0.045), (0.078, 0.075), (0.09, 0.11), (0.097, 0.13), (0.094, 0.138), (0.081, 0.137), (0.06, 0.085, "5c556b")], 20, "8c849c")
    m.lathe(Y * 0.083, [(0.063, 0), (0.03, 0.014)], 9, "79a63d", caps=(False, True))
    for i in range(5):
        a = i * 2.4
        m.lathe(V(cos(a) * 0.032, 0.09, sin(a) * 0.032), [(0.012, 0), (0.0, 0.014)], 5, ("a868d8", "c9ec7a")[i % 2])
    m.cylinder((-0.015, 0.09, 0.01), (0.09, 0.225, -0.02), (0.02, 0.013), "a79fb6", 12)
    m.lathe(V(0.09, 0.225, -0.02), [(0.013, 0), (0.021, 0.012), (0.018, 0.026), (0.008, 0.034)], 12, "a79fb6", axis=V(0.105, 0.135, -0.03))
    for i in range(3):
        d = rot(i * 40 - 60) @ X
        p = V(-0.1, 0.004, 0.09) + d * 0.03
        m.face([p - d * 0.05, p + V(-d[2], 0.2, d[0]) * 0.022, p + d * 0.05, p - V(-d[2], -0.2, d[0]) * 0.022], MOSS[1 + i % 2], Y)
    return m


def orb():
    """A seeing glass on a clawed brass stand. A light turns inside."""
    m, light = Lit("Seeing", soft=46, ao=0.04), Mesh()
    m.lathe(O, [(0.105, 0), (0.112, 0.018), (0.096, 0.03)], 22, "4b2c66")
    m.lathe(Y * 0.028, [(0.09, 0), (0.082, 0.012), (0.05, 0.024), (0.056, 0.042), (0.074, 0.054)], 22, BRASS)
    for i in range(4):
        a = i * tau / 4 + 0.4
        d = V(cos(a), 0, sin(a))
        m.pipe([d * 0.06 + Y * 0.06, d * 0.104 + Y * 0.1, d * 0.103 + Y * 0.15, d * 0.088 + Y * 0.163], [0.012, 0.012, 0.009, 0.005], GOLD, 7, smooth=True)
        m.lathe(d * 0.09 + Y * 0.165, [(0.0, -0.009), (0.009, 0), (0.0, 0.009)], 7, tint(GOLD, 1.1))
    c = Y * 0.183
    r = 0.108
    lats, lons = np.linspace(-pi / 2 + 0.12, pi / 2, 15), np.linspace(0, tau, 27)

    def swirl(lon, lat):
        """Bands of mist winding towards the top, over a dark heart."""
        f = 0.5 + 0.5 * sin(2 * lon + 4.2 * lat + 1.3 * sin(3 * lat + lon))
        c = mix_c("24123f", "6d3fa8", 0.25 + 0.75 * f * (0.7 + 0.3 * sin(lat)))
        return c + (mix_c("b486e6", "b486e6", 0) - c) * np.clip((f - 0.5) * 1.5, 0, 0.7)

    for a, b in pairwise(lats):
        for u, v in pairwise(lons):
            q = [(u, a), (v, a), (v, b), (u, b)] if b < pi / 2 else [(u, a), (v, a), (u, b)]
            n = [V(cos(x) * cos(y), sin(y), sin(x) * cos(y)) for x, y in q]
            for t in ((0, 1, 2), (0, 2, 3))[: len(q) - 2]:
                w = np.array([n[k] for k in t])
                light.face([c + n[k] * r for k in t], [swirl(*q[k]) for k in t], w.sum(0), norm=w)
    for i in range(9):
        a, h = i * 2.4 + 0.5, -0.45 + i * 0.13
        q = (1 - h * h) ** 0.5
        n = V(cos(a) * q, h, sin(a) * q)
        light.lathe(c + n * r * 0.985, [(0.0075 if i % 2 else 0.005, 0), (0, 0.003)], 4, "f1ffcf" if i % 2 else "ffffff", axis=n)
    # A window reflected in the glass. It stays put while the mist turns.
    for u0, u1, v0, v1 in ((2.02, 2.3, 0.5, 0.74), (2.34, 2.56, 0.52, 0.76), (2.06, 2.32, 0.26, 0.45)):
        p = [c + V(cos(x) * cos(y), sin(y), sin(x) * cos(y)) * r * 1.012 for x, y in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        m.face(p, "efe2ff", sum(p) / 4 - c)
    m.part("Glass", light, "violet", c, [(i, 45 * i, 0, 0) for i in range(9)])
    return m


def hat():
    """Soft felt with a creased crown, a rolled brim and a mended patch. Rests on its brim or a post top."""
    m = Lit(ao=0.05, soft=70)
    felt, n = "4e3668", 30
    # Brim: underside, rolled edge, then up to the crown.
    rows = []
    for r, y, tone in ((0.136, 0.018, 0.55), (0.2, 0.014, 0.62), (0.286, 0.012, 0.72), (0.305, 0.017, 0.9), (0.309, 0.026, 1.12), (0.3, 0.034, 1.16), (0.27, 0.0345, 1.0), (0.22, 0.033, 0.97), (0.17, 0.034, 0.9), (0.142, 0.038, 0.8)):
        k = (r - 0.13) / 0.18
        ring = []
        for i in range(n):
            a = i * tau / n
            wave = k * k * (0.026 * sin(2 * a + 0.7) + 0.008 * sin(5 * a + 1.3))
            ring.append(V(r * cos(a), y + wave + 0.018 * k * k, r * sin(a)))
        rows.append((ring, [tone + 0.05 * sin(7 * i * tau / n) * k for i in range(n)]))
    spine = catmull([(0, 0.038, 0), (-0.004, 0.12, 0), (-0.008, 0.2, 0.002), (0.0, 0.272, 0.004), (0.03, 0.335, 0.008), (0.08, 0.362, 0.014), (0.13, 0.352, 0.02), (0.168, 0.316, 0.026)], 3)
    size = np.interp(np.linspace(0, 7, len(spine)), range(8), [0.137, 0.12, 0.099, 0.078, 0.058, 0.041, 0.024, 0.006])
    right = X
    for j, (at, r) in enumerate(zip(spine[1:], size[1:]), 1):
        t = j / (len(spine) - 1)
        axis = unit(spine[min(j + 1, len(spine) - 1)] - spine[j - 1])
        right = unit(right - axis * (right @ axis))
        side = np.cross(right, axis)
        ring, tone = [], []
        # Slumped folds gather on the inside of the bend.
        fold = 0.5 + 0.5 * sin(j * 2.1)
        for i in range(n):
            a = i * tau / n
            inner = max(0.0, cos(a - 0.2))
            crease = np.clip((t - 0.3) * 3, 0, 1) * (0.05 + 0.13 * inner) * fold
            dent = 0.05 * sin(3 * a + 5 * t) * sin(pi * min(1, t * 1.4))
            q = r * (1 - crease + dent)
            ring.append(at + (right * cos(a) + side * sin(a)) * q)
            tone.append(0.94 + 0.2 * t - 1.3 * crease + 0.5 * dent)
        rows.append((ring, tone))
    for (a, u), (b, v) in pairwise(rows):
        for i in range(n):
            j = (i + 1) % n
            for f in (((a, u, i), (b, v, i), (b, v, j)), ((a, u, i), (b, v, j), (a, u, j))):
                m.face([p[k] for p, _, k in f], [tint(felt, tone[k]) for _, tone, k in f])
    m.lathe(spine[-1], [(0.007, -0.004), (0.004, 0.008)], 8, tint(felt, 1.2), axis=spine[-1] - spine[-2])
    for lo, mid, hi, r0, r1, c in ((0.04, 0.046, 0.052, 0.141, 0.1405, GOLD), (0.052, 0.07, 0.092, 0.1395, 0.1305, "3f7046"), (0.092, 0.098, 0.104, 0.133, 0.1305, GOLD)):
        m.lathe(V(-0.002, 0, 0), [(r0 - 0.008, lo - 0.001), (r0, lo + 0.001), ((r0 + r1) / 2 + 0.001, mid), (r1, hi - 0.001), (r1 - 0.008, hi + 0.001)], n, c, caps=False)
    buckle = Mesh()
    for half, depth, c in ((V(0.043, 0.041), 0.011, GOLD), (V(0.038, 0.036), 0.015, tint(GOLD, 1.12))):
        inner = V(0.027, 0.025)
        for s in range(4):
            q = [half * k for k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            w = [inner * k for k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            a, b, d, e = q[s], q[(s + 1) % 4], w[(s + 1) % 4], w[s]
            buckle.face([V(*a, depth), V(*b, depth), V(*d, depth), V(*e, depth)], c, Z)
            mid = V(*(a + b), 0)
            buckle.face([V(*a, depth), V(*b, depth), V(*b, 0), V(*a, 0)], tint(c, 0.82), mid)
            buckle.face([V(*e, depth), V(*d, depth), V(*d, 0), V(*e, 0)], tint(c, 0.7), -mid)
    buckle.cylinder((-0.03, 0, 0.013), (0.012, 0, 0.018), 0.0036, tint(GOLD, 1.1), 7)
    m.put(buckle, V(-0.002, 0.072, 0.134), rot(-11, X))
    # A stitched moss-green patch and a sprig tucked under the ribbon.
    skin = cast(m)
    patch = [(-0.062, 0.158), (-0.018, 0.15), (-0.012, 0.196), (-0.056, 0.206)]
    grid = [[(1 - u) * (1 - v) * V(*patch[0]) + u * (1 - v) * V(*patch[1]) + u * v * V(*patch[2]) + (1 - u) * v * V(*patch[3]) for u in np.linspace(0, 1, 6)] for v in np.linspace(0, 1, 6)]
    cloth = [skin(row, 0.0022) for row in grid]
    for a, b in pairwise(cloth):
        for i in range(5):
            m.face([a[i], a[i + 1], b[i + 1]], "5d8248", Z)
            m.face([a[i], b[i + 1], b[i]], "557843", Z)
    edge = [*patch, patch[0]]
    for (x0, y0), (x1, y1) in pairwise(edge):
        out = unit(V((x0 + x1) / 2 + 0.037, (y0 + y1) / 2 - 0.178, 0))
        for f in (0.18, 0.5, 0.82):
            p = V(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)
            a, b = skin([p - out[:2] * 0.006, p + out[:2] * 0.006], 0.0036)
            m.cylinder(a, b, 0.0014, "e9d8a8", 4, caps=False)
    for h, turn, c in ((0.115, 4, "6f9c3e"), (0.09, 34, "4f7f43"), (0.085, -26, "8fb04c")):
        d = rot(turn, X) @ V(0.12, 1, 0.1)
        leaf(m, V(0.132, 0.06, 0.03), d, h, c)
    for i in range(3):
        m.lathe(V(0.143, 0.112 + 0.017 * i, 0.034 + 0.012 * (i % 2)), [(0.003, -0.008), (0.0085, 0), (0.003, 0.008)], 8, "a868d8")
    return m


class Gourd:
    """A ribbed squash whose skin can be cut. Longitude 0 faces +Z, latitude runs from -1.4 to 1.4."""

    def __init__(self, r, squash=0.8, ribs=11, c="c8641f"):
        self.r, self.squash, self.ribs, self.c = r, squash, ribs, c
        self.lift = r * squash * 0.93

    def point(self, lon, lat, inset=1.0):
        groove = abs(cos(self.ribs * lon / 2)) ** 5
        r = self.r * max(cos(lat), 0.0) ** 0.62 * (1 - 0.13 * groove)
        # Both ends dip towards the stalk and the flower scar.
        y = self.r * self.squash * sin(lat) * (1 - 0.1 * abs(sin(lat)) ** 5 - 0.05 * groove)
        return V(sin(lon) * r * inset, self.lift + y * inset, cos(lon) * r * inset)

    def normal(self, lon, lat):
        e = 0.004
        a = self.point(lon + e, lat) - self.point(lon - e, lat)
        b = self.point(lon, min(lat + e, 1.5)) - self.point(lon, max(lat - e, -1.5))
        return unit(np.cross(a, b))

    def tone(self, lon, lat):
        groove = abs(cos(self.ribs * lon / 2)) ** 3
        streak = 0.035 * sin(lon * 47) + 0.02 * sin(lon * 91 + 2)
        return tint(self.c, 0.98 + 0.13 * sin(lat) - 0.27 * groove + streak)

    def draw(self, m, rows=13, step=5, holes=None):
        from shapely import box, constrained_delaunay_triangles

        lats = np.linspace(-1.36, 1.4, rows + 1)
        n = self.ribs * step
        lons = np.linspace(-pi, pi, n + 1)
        for a, b in pairwise(lats):
            for u, v in pairwise(lons):
                shapes = [[(u, a), (v, a), (v, b), (u, b)]]
                if holes is not None:
                    cell = box(u, a, v, b)
                    if holes.intersects(cell):
                        rest = cell.difference(holes)
                        shapes = [list(t.exterior.coords)[:3] for g in getattr(rest, "geoms", [rest]) if g.area > 1e-7 for t in constrained_delaunay_triangles(g).geoms]
                for q in shapes:
                    for k in range(1, len(q) - 1):
                        tri = [q[0], q[k], q[k + 1]]
                        p = [self.point(*x) for x in tri]
                        if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9:
                            w = np.array([self.normal(*x) for x in tri])
                            m.face(p, [self.tone(*x) for x in tri], w.sum(0), norm=w)
        for lat, s in ((lats[0], -1), (lats[-1], 1)):
            hub = V(0, self.point(0.2, lat)[1] - s * self.r * 0.02, 0)
            for u, v in pairwise(lons):
                m.face([self.point(u, lat), self.point(v, lat), hub], tint(self.c, 0.6), s * Y)

    def carve(self, light, holes, lit=True):
        """Thick flesh around each opening and a candle-lit hollow behind it."""
        flesh = ("e08a30", "ffc14a") if lit else ("d07f3c", "7a4426")
        for g in getattr(holes, "geoms", [holes]):
            ring = list(g.exterior.segmentize(0.06).coords)
            mid = V(*g.centroid.coords[0])
            for a, b in pairwise(ring):
                p, q = self.point(*a), self.point(*b)
                r, s = self.point(*b, 0.85), self.point(*a, 0.85)
                inward = self.point(*mid) - (p + q) / 2
                c = [flesh[0], flesh[0], flesh[1], flesh[1]]
                for f in ((0, 1, 2), (0, 2, 3)):
                    light.face([(p, q, r, s)[i] for i in f], [c[i] for i in f], inward)
        lon, lat = np.linspace(-1.05, 1.05, 13), np.linspace(-1.25, 0.66, 11)
        for a, b in pairwise(lat):
            for u, v in pairwise(lon):
                q = [(u, a), (v, a), (v, b), (u, b)]
                # Brightest just above the candle, falling off to the sides.
                glow = [np.clip(1.15 - 0.9 * np.hypot(x * 0.8, y + 0.2), 0, 1) for x, y in q]
                c = [mix_c("c4501a", "ffd24a", g) if lit else mix_c("2c1714", "4a2820", g) for g in glow]
                p = [self.point(*x, 0.8) for x in q]
                for f in ((0, 1, 2), (0, 2, 3)):
                    light.face([p[i] for i in f], [c[i] for i in f], Z)

    def stalk(self, m, seed=0):
        r, top = self.r, self.point(0.2, 1.4)[1]
        path = [V(0, top - r * 0.05, 0), V(0.02 * r, top + 0.16 * r, 0.01 * r), V(0.1 * r, top + 0.33 * r, 0.03 * r), V(0.26 * r, top + 0.45 * r, 0.05 * r)]
        pts = catmull(path, 3)
        n, rings = 10, []
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            u = unit(X - d * (X @ d))
            w = np.cross(u, d)
            q = r * np.interp(t, [0, 0.16, 0.6, 1], [0.3, 0.135, 0.095, 0.13])
            rings.append([p + (u * cos(k * tau / n + t) + w * sin(k * tau / n + t)) * q * (1 if k % 2 else 0.8) for k in range(n)])
        for i, (a, b) in enumerate(pairwise(rings)):
            for k in range(n):
                j = (k + 1) % n
                c = mix_c("3f6238", "8a9a56", i / len(rings))
                for f in ([a[k], a[j], b[j]], [a[k], b[j], b[k]]):
                    m.face(f, tint(c, 1.1 if k % 2 else 0.9), (a[k] + b[j]) / 2 - (sum(a) + sum(b)) / (2 * n))
        m.face(rings[-1], "b7b079", pts[-1] - pts[-2])


def lantern(state="lit"):
    """A carved pumpkin with a leaning grin, a small companion and a curling vine."""
    from shapely import Polygon, union_all

    lit = state == "lit"
    m, fire = Lit("Flicker", ao=0.08, soft=60), Mesh()
    body = Gourd(0.3, 0.8)
    eyes = []
    for s, k in ((-1, 1.08), (1, 0.94)):
        x, y = s * 0.36, 0.2 + 0.02 * s
        lid = [(x - 0.17 * k, y - 0.06), (x - 0.12 * k, y + 0.12 + 0.03 * s), (x, y + 0.2 * k), (x + 0.12 * k, y + 0.12 - 0.03 * s), (x + 0.17 * k, y - 0.06), (x + 0.06 * k, y - 0.13), (x - 0.06 * k, y - 0.13)]
        eyes.append(Polygon(lid).buffer(0.03, quad_segs=2).simplify(0.006))
    nose = Polygon([(-0.055, -0.1), (0.055, -0.1), (0.0, 0.0)]).buffer(0.012, quad_segs=2)
    t = np.linspace(-1, 1, 15)
    top = [(0.64 * q, -0.3 + 0.17 * q * q) for q in t]
    low = [(0.64 * q, -0.3 + 0.17 * q * q - 0.29 * (1 - abs(q) ** 2.6)) for q in t]
    grin = Polygon([*top, *low[-2:0:-1]]).buffer(0.012, quad_segs=2)
    for a, b, y0, y1 in ((-0.27, -0.1, -0.41, 0), (0.17, 0.33, -0.38, 0), (-0.02, 0.15, -0.8, -0.47)):
        grin = grin.difference(Polygon([(a, y0), (b, y0), (b, y1), (a, y1)]).buffer(0.008, quad_segs=2))
    holes = union_all([*eyes, nose, grin])
    body.draw(m, holes=holes)
    body.carve(fire, holes, lit)
    body.stalk(m)
    pal = Gourd(0.13, 0.86, 9, "7d9a45")
    part = Mesh()
    pal.draw(part, 9, 4)
    pal.stalk(part)
    m.put(part, V(0.33, 0, 0.12), rot(24))
    path = [V(0.0, 0.445, 0.01), V(-0.08, 0.475, -0.05), V(-0.2, 0.425, -0.11), V(-0.295, 0.25, -0.12), V(-0.345, 0.07, -0.05), V(-0.4, 0.016, 0.07), V(-0.43, 0.014, 0.17)]
    tube(m, path, [0.011, 0.009, 0.0085, 0.008, 0.007, 0.006, 0.004], [MOSS[1], MOSS[2]], 7, 3)
    coil = [V(-0.3 + 0.022 * cos(q), 0.27 + 0.012 * q, -0.1 + 0.022 * sin(q) + 0.006 * q) for q in np.linspace(0, 12, 22)]
    m.pipe(coil, np.linspace(0.004, 0.0015, 22), MOSS[2], 4)
    for p, d, size, c in ((path[2], V(-0.5, 0.45, 0.75), 0.15, 2), (path[4], V(-0.9, 0.3, 0.15), 0.13, 1), (path[6], V(0.3, 0.12, 1), 0.14, 2)):
        lobed(m, p, d, size, MOSS[c])
    if lit:
        m.part("Candlelight", fire, "amber")
    else:
        m.put(fire)
    return m


def lobed(m, at, d, r, c):
    """A broad five-pointed pumpkin leaf, cupped along its veins."""
    d = unit(V(*d))
    side = unit(np.cross(d, Y))
    up = np.cross(side, d)
    outline = [(0.0, 0.0), (-0.1, 0.24), (0.1, 0.36), (0.22, 0.58), (0.42, 0.42), (0.62, 0.52), (0.74, 0.26), (1.06, 0.0)]
    rib = [(0.0, 0.0), (0.1, 0.0), (0.24, 0.0), (0.4, 0.0), (0.55, 0.0), (0.7, 0.0), (0.86, 0.0), (1.06, 0.0)]

    def put(u, v, s):
        return V(*at) + (d * u + side * s * v + up * (0.3 * v - 0.5 * v * v - 0.16 * u * u)) * r

    for s in BOTH:
        for i in range(7):
            a, b, e, f = outline[i], outline[i + 1], rib[i + 1], rib[i]
            half = [((x0 + x1) / 2, (y0 + y1) / 2) for (x0, y0), (x1, y1) in ((a, f), (b, e))]
            for q in ([a, b, half[1], half[0]], [half[0], half[1], e, f]):
                pts = [put(u, v, s) for u, v in q]
                tones = [tint(c, 1.16 - 0.5 * min(v, 0.5) + 0.05 * (i % 2)) for _, v in q]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    p = [pts[k] for k in tri]
                    if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9:
                        m.face(p, [tones[k] for k in tri], up)
                        m.face([x - up * 0.0015 for x in p], [tint(tones[k], 0.7) for k in tri], -up)


def leaf(m, at, d, r, c):
    d = unit(V(*d))
    side = unit(np.cross(d, Y))
    up = np.cross(side, d)
    rim = [(0, 0), (0.3, 0.42), (0.52, 0.3), (0.72, 0.4), (1.0, 0.0)]
    for s in BOTH:
        pts = [V(*at) + (d * u + side * s * v + up * (0.1 * v)) * r for u, v in rim]
        fold = V(*at) + d * r * 0.5 - up * 0.03 * r
        for a, b in pairwise(pts):
            for k in BOTH:
                m.face([a, b, fold], tint(c, (1.12 if s > 0 else 0.92) * (1 if k > 0 else 0.92)), up * k)


def picket(m, x, h, lean, c, w=0.13):
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2 * 0.94, h - 0.12), (0.012, h), (-w / 2 * 0.94, h - 0.13)]
    R = rot(lean, Z)
    front = [V(x, 0, 0) + R @ V(u, v, 0.026) for u, v in pts]
    back = [p - Z * 0.05 for p in front]
    m.face(front, c, Z)
    m.face(back, tint(c, 0.88), -Z)
    for i in range(1, 5):
        j = (i + 1) % 5
        m.face([front[i], front[j], back[j], back[i]], tint(c, 0.94 if i != 1 else 1.05), front[i] + front[j] - 2 * (V(x, 0, 0) + R @ V(0, h * 0.5, 0.0)))


def fence(state="whole"):
    """Two metres of crooked pickets. Posts stand at X = ±1."""
    m = Lit(ao=0.11)
    rng = Random(5 if state == "whole" else 23)
    for y, dip in ((0.32, 0.02), (0.74, -0.03)):
        for a, b in ((-1, 0.02), (0.02, 1)):
            m.beam((a, y + dip * (a < 0), -0.055), (b, y - dip * (b < 0.5), -0.055), 0.05, 0.085, OAK, Y)
    for x in BOTH:
        m.box((x, 0.52, -0.05), (0.15, 1.04, 0.15), CUT, R=rot(x * 1.5, Z))
        m.lathe(V(x * 0.985, 1.03, -0.05), [(0.1, 0), (0.115, 0.03), (0.07, 0.07), (0.085, 0.1), (0.09, 0.15), (0.04, 0.205)], 7, "6b4787")
    n = 9
    for i in range(n):
        x = -0.83 + i * 1.66 / (n - 1)
        h = 0.93 + 0.12 * sin(i * 1.9) + rng.uniform(-0.05, 0.05)
        lean = rng.uniform(-5, 5)
        if state == "gappy" and i in (3, 6):
            if i == 6:
                picket(m, x, 0.42, -9, tint("6b4a52", 0.9))
            continue
        picket(m, x, h, lean, tint("6b4a52", rng.uniform(0.92, 1.2)))
        for y in (0.32, 0.74):
            m.lathe(V(x - lean * 0.0175 * y, y, 0.026), [(0.012, 0), (0.007, 0.007)], 5, IRON, axis=Z)
    for x, r, i in ((-0.93, 0.11, 0), (-0.4, 0.08, 1), (0.26, 0.09, 0), (0.94, 0.12, 1)):
        mossy(m, V(x, 0, 0.05), r, i)
    return wooden(m)


def gate():
    """A bowed arch with a hanging moon and a gate left ajar. Opens towards +Z."""
    m = Lit("Creak", ao=0.12)
    for s in BOTH:
        pts = [(s * 0.72, 0, 0), (s * 0.68, 0.7, 0.01), (s * 0.76, 1.4, -0.01), (s * 0.7, 2.02, 0), (s * 0.42, 2.44, 0)]
        limb(m, [V(*p) for p in pts], 0.105, 0.07, "7a5560", 7, False)
        for y, c in ((0.16, IRON), (1.86, BRASS)):
            x = np.interp(y, [p[1] for p in pts], [abs(p[0]) for p in pts]) * s
            m.lathe(V(x, y, 0), [(0.105, -0.025), (0.118, -0.02), (0.118, 0.02), (0.105, 0.025)], 8, c, caps=False)
        mossy(m, V(s * 0.72, 0, 0.12), 0.15, 1)
        mossy(m, V(s * 0.86, 0, -0.04), 0.12, 0)
    limb(m, [V(-0.52, 2.36, 0), V(-0.2, 2.53, 0.01), V(0.16, 2.56, 0), V(0.46, 2.42, 0), V(0.72, 2.46, 0), V(0.83, 2.6, 0), V(0.76, 2.71, 0), V(0.67, 2.66, 0)], 0.08, 0.028, "7a5560", 7, False)
    m.cylinder((0, 2.53, 0), (0, 2.34, 0), 0.009, IRON, 4, caps=False)
    crescent(m, (0, 2.17, 0), 0.17, 0.05)
    for i, (x, h, c, bud) in enumerate([(0.34, 0.34, "77648a", "b79ad4")]):
        bundle(m, (x, 2.33 + 0.02 * i, 0.03), h, c, bud, i)
    ivy(m, [
        [V(-0.78, 0.05, 0.1), V(-0.68, 0.7, 0.12), V(-0.8, 1.4, 0.1), V(-0.7, 2.02, 0.1), V(-0.4, 2.44, 0.09), V(-0.05, 2.56, 0.09)],
        [V(-0.72, 0.3, 0.09), V(-0.76, 1.0, 0.11), V(-0.7, 1.7, 0.1)],
    ], 6, 0.12, 0.075, 0.09)
    door = Mesh()
    hinge = V(-0.62, 0, 0.02)
    for i in range(6):
        x = -0.5 + i * 0.2
        picket(door, x, 0.98 + 0.13 * sin(i / 5 * pi), (-2, 3, -1, 2, -3, 1)[i], tint("4f7f4c", (0.95, 1.1, 1.0)[i % 3]), 0.16)
    for y in (0.24, 0.74):
        door.box((0, y, -0.045), (1.16, 0.09, 0.05), CUT)
        door.box((-0.4, y, 0.034), (0.36, 0.05, 0.02), IRON)
    door.beam((-0.5, 0.26, -0.045), (0.48, 0.72, -0.045), 0.07, 0.045, CUT, Z)
    door.lathe(V(0.46, 0.62, 0.03), [(0.03, 0), (0.042, 0.03), (0.02, 0.05)], 7, GOLD, axis=Z)
    hung = Mesh().put(door, V(0, 0.07, 0.0))
    m.part("Gate leaf", Mesh().put(hung, hinge - rot(-34) @ hinge, rot(-34)), None, hinge, sway(8, 6))
    return wooden(m)


def signpost():
    """Three painted boards that disagree about the way."""
    m = Lit(ao=0.09)
    limb(m, [V(0, 0, 0), V(0.05, 0.6, 0), V(-0.03, 1.2, 0.01), V(0.03, 1.78, 0)], 0.085, 0.055, "7a5560", 8, False)
    crown = V(0.03, 1.77, 0)
    m.lathe(crown, [(0.08, 0), (0.09, 0.025), (0.05, 0.05)], 8, BRASS)
    for i, (y, yaw, tilt, w, c, side) in enumerate([(1.5, 16, 4, 0.74, "5a3b78", 1), (1.2, -24, -5, 0.66, "3f7046", -1), (0.93, 8, 3, 0.54, "7a4f86", 1)]):
        q = Mesh()
        x0, x1 = -0.16 * side, w * side
        shape = [(x0, -0.095), (x1 - 0.13 * side, -0.095), (x1, 0.0), (x1 - 0.13 * side, 0.095), (x0, 0.1), (x0 + 0.05 * side, 0.02)]
        for z, k in ((0.03, 1), (-0.02, -1)):
            hub = V((x0 + x1) / 2, 0, z)
            for a, b in pairwise([*shape, shape[0]]):
                q.face([V(*a, z), V(*b, z), hub], c, k * Z)
        for a, b in pairwise([*shape, shape[0]]):
            q.face([V(*a, 0.03), V(*b, 0.03), V(*b, -0.02), V(*a, -0.02)], tint(c, 1.2), V(b[1] - a[1], a[0] - b[0], 0) * side)
        mark = Mesh()
        sign(mark, i)
        q.put(mark, V(w * 0.44 * side, 0.0, 0.032), scale=0.062)
        for u in (0.2, 0.7):
            q.box((w * u * side, -0.066, 0.032), (w * 0.2, 0.012, 0.01), GOLD, skip="z")
        q.lathe(V(0, 0, 0.03), [(0.02, 0), (0.012, 0.014)], 6, IRON, axis=Z)
        m.put(q, V(0.01, y, 0.065), rot(yaw) @ rot(tilt, Z))
    for x, z, r in ((0.09, 0.05, 0.12), (-0.1, 0.04, 0.1), (0.02, -0.1, 0.11)):
        mossy(m, V(x, 0, z), r, int(x * 100))
    return wooden(m)


def sign(m, i):
    """Moon, toadstool and cat's face, about two units across."""
    if i == 0:
        crescent(m, (0, 0, 0), 0.95, 0.2, GOLD)
    elif i == 1:
        m.box((0, -0.5, 0.05), (0.36, 0.8, 0.12), LINEN, skip="z")
        m.face([V(0.95 * cos(a), -0.12 + 0.95 * sin(a), 0.12) for a in np.linspace(0, pi, 8)], GOLD, Z)
    else:
        m.face([V(0.72 * cos(a), -0.15 + 0.62 * sin(a), 0.1) for a in np.arange(10) * tau / 10], GOLD, Z)
        for s in BOTH:
            m.face([V(s * 0.7, 0.05, 0.1), V(s * 0.2, 0.42, 0.1), V(s * 0.66, 0.92, 0.1)], GOLD, Z)
            m.box((s * 0.27, -0.05, 0.12), (0.14, 0.26, 0.05), DARK, skip="z")


def hanging():
    """A caged light on a hooked chain. The pivot is the hook."""
    m, light = Lit("Swing", ao=0.05), Mesh()
    m.lathe(V(0, 0.0, 0), [(0.012, -0.012), (0.018, 0), (0.012, 0.012)], 6, IRON)
    cage = Mesh()
    cage.cylinder((0, 0, 0), (0, -0.2, 0), 0.0075, IRON, 4, caps=False)
    for i in range(3):
        cage.lathe(V(0, -0.045 - i * 0.055, 0), [(0.0, -0.022), (0.015, 0), (0, 0.022)], 4, IRON, phase=i)
    at = V(0, -0.52, 0)
    cage.lathe(at, [(0.05, -0.02, BRASS), (0.1, 0.0, BRASS), (0.105, 0.03, IRON), (0.085, 0.036, IRON)], 6, IRON)
    cage.lathe(at, [(0.115, 0.225, PLUM), (0.14, 0.23, PLUM), (0.09, 0.285, "7d58a0"), (0.03, 0.325, "7d58a0"), (0.03, 0.34, BRASS)], 6, PLUM)
    for i in range(6):
        a = i * tau / 6
        d = V(cos(a), 0, sin(a))
        cage.cylinder(at + d * 0.094 + Y * 0.03, at + d * 0.112 + Y * 0.228, 0.0085, IRON, 4, caps=False)
    light.lathe(at, [(0.066, 0.036, "8fd040"), (0.076, 0.1, "bdf06a"), (0.084, 0.17, "d8fb94"), (0.076, 0.226, "9cdc4e")], 6, "bdf06a")
    m.part("Cage", cage, None, O, sway(4, 0, 3, 6))
    m.part("Light", light, "brew", O, sway(4, 0, 3, 6))
    return m


MODELS = {
    "witch-cauldron": {"bubbling": cauldron, "still": partial(cauldron, "still")},
    "witch-broom": {"standing": broom, "sweeping": partial(broom, "sweeping")},
    "witch-workbench": {None: bench},
    "witch-alembic": {None: still},
    "witch-potions": {"shelf": potions, "bench": partial(potions, "bench")},
    "witch-spellbook": {"open": spellbook, "closed": partial(spellbook, "closed")},
    "witch-mortar": {None: mortar},
    "witch-crystal-ball": {None: orb},
    "witch-candles": {None: candles},
    "witch-hat": {None: hat},
    "witch-pumpkin-lantern": {"lit": lantern, "unlit": partial(lantern, "unlit")},
    "witch-fence": {"whole": fence, "gappy": partial(fence, "gappy")},
    "witch-gate": {None: gate},
    "witch-signpost": {None: signpost},
    "witch-lantern": {None: hanging},
}

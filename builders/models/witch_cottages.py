"""Two quieter homes on the same plot as the hut in witch_hut.py. Doors face +Z.

The hedge cottage keeps the hut's open workshop on +X at the same height. The
stilt cabin leaves 1.9 m of headroom below for the bench and still.
"""

from math import cos, sin, tau
from random import Random

import numpy as np
import streets as s
import thimblewick as t
import town_finish as finish
from mesh import Mesh, V, X, Y, Z, mix, rot, tint
from thimblewick import BOTH, CUT, GOLD, HONEY, LIME, OAK, panel
from witch_hut import DOOR, STONE, bundle, crescent, cushion, lit, planter, stack, stones, warp, workshop
from witchwood import ivy, limb, mossy

HEATHER, LICHEN = "665c79", "5f7463"


def eaves(profile, w, wall_h):
    """Set a swept roof so its boards meet the wall plate."""
    diff = np.interp(w / 2, *np.array(profile[::-1]).T) - 0.123 - wall_h
    return [(x, y - diff) for x, y in profile]


def moss(m, sweep, across, count, seed, lift=0.03):
    rng = Random(seed)
    R = rot(90) if across else np.eye(3)
    for i in range(count):
        side = rng.choice(BOTH)
        j = min(sweep.rows - 1, int(rng.random() ** 1.7 * sweep.rows))
        z = rng.uniform(-sweep.tip, sweep.tip) * 0.94
        p = mix(sweep.point(side, j, z), sweep.point(side, j + 1, z), rng.uniform(0.1, 0.6)) + Y * lift
        cushion(m, R @ p, rng.uniform(0.1, 0.21), i)


def cottage():
    """A low timber house under heather slates. Moss, herbs and one small moon give the owner away."""
    w, d, h = 4.6, 4.0, 2.86
    m = Mesh()
    profile = eaves(s.curve(d / 2 + 0.62, 2.7, 5.55, 8, 0.86), d, h)
    sweep = finish.Sweep(profile, w, HEATHER)
    finish.pitched(m, w, d, profile, HEATHER, LIME, True, 0.05, sweep)
    stones(m, w, d)
    m.box((0, 0.6, 0), (w + 0.12, 0.16, d + 0.12), OAK)
    m.box((0, h - 0.14, 0), (w + 0.17, 0.2, d + 0.17), OAK)
    for x in BOTH:
        for z in BOTH:
            m.box((x * (w / 2 - 0.03), h / 2 + 0.25, z * (d / 2 - 0.03)), (0.25, h - 0.6, 0.25), OAK)
            m.box((x * (w / 2 - 0.03), 0.78, z * (d / 2 - 0.03)), (0.31, 0.26, 0.31), CUT)
    f, r, b, l = (Mesh() for _ in range(4))
    # Front: a round door beneath a slated hood, and a deep kitchen window.
    s.round_door(f, -0.82, 0.18, 1.12, 2.24, DOOR, frame=OAK, stones=True, lattice=False)
    panel(f, -0.82, 0.07, 0.72, 1.6, 0.14, 0.66, STONE)
    panel(f, -0.82, 0.15, 0.6, 1.4, 0.09, 0.56, tint(STONE, 1.16))
    t.window(f, 1.1, 1.62, 1.3, 1.08, None, False, "ffcd79", 2)
    planter(f, 1.1, 0.86, 1.24)
    for x0, x1, y0, y1 in ((0.2, 0.24, 0.68, 2.7), (2.02, 1.96, 0.68, 2.7)):
        f.beam((x0, y0, 0.04), (x1, y1, 0.04), 0.13, 0.13, OAK, Z)
    for k in BOTH:
        finish.cut_beam(f, k * (w / 2 - 0.12), h - 0.82, 0.14, 0.58, 0.48, -k, d=0.16)
    t.lantern(f, -0.02, 1.83, False)
    ivy(f, [
        [V(-2.15, 0.5, 0.16), V(-2.1, 1.1, 0.17), V(-2.18, 1.75, 0.17), V(-2.08, 2.42, 0.17)],
        [V(-2.12, 1.6, 0.16), V(-1.92, 1.95, 0.07), V(-1.8, 2.3, 0.06)],
    ], 3)
    for i, (x, size, c, bud) in enumerate([(0.42, 0.4, "66815a", "9b7cc4"), (1.92, 0.42, "77648a", "b79ad4")]):
        bundle(f, (x, 2.34, 0.44), size, c, bud, i)
    # Gable ends: an attic light with a brass moon leaded into it.
    for a in (r, l):
        t.porthole(a, 0, h + 0.86, 0.12, 0.43, False, True)
        for k in BOTH:
            a.beam((k * 1.38, h - 0.02, 0.05), (k * 0.62, h + 1.42, 0.05), 0.12, 0.12, OAK, Z)
        a.beam((0, h + 1.4, 0.05), (0, h + 2.02, 0.05), 0.12, 0.12, OAK, Z)
        s.rake(a, sweep.profile, d / 2 + 0.6, 0.12)
    crescent(r, (0, h + 1.56, 0.17), 0.12, 0.05, GOLD, 9)
    t.window(l, 1.16, 1.6, 0.88, 1.0, DOOR, False)
    l.beam((1.86, 0.7, 0.04), (0.78, 0.94, 0.04), 0.1, 0.1, CUT, Z, skip="zZ")
    panel(l, 0.46, 1.72, 0.07, 0.13, 2.05, 0.1, OAK)
    t.window(r, -0.62, 1.62, 0.94, 0.86, None, False)
    panel(r, 0.32, 1.6, 0.07, 0.13, 1.95, 0.1, OAK)
    # Back: two unmatched windows and the winter's logs.
    t.window(b, 0.98, 1.62, 1.0, 1.02, DOOR, False)
    t.window(b, -1.12, 1.74, 0.74, 0.74, None, False)
    panel(b, -0.14, 1.72, 0.07, 0.14, 2.1, 0.11, OAK)
    b.beam((-2.0, 0.72, 0.04), (-0.24, 1.14, 0.04), 0.12, 0.11, CUT, Z, skip="zZ")
    s.rack(b, 1.0, 0.1, 1.5, 2, True, 0.44)
    for i, (a, q) in enumerate(((f, d), (r, w), (b, d), (l, w))):
        t.elevation(m, a, i * 90, q / 2)
    hood(m, V(-0.82, 2.36, d / 2), HEATHER)
    stack(m, -w / 2 - 0.36, -0.5, 5.7, "96543c")
    workshop(m, w / 2, HEATHER)
    moss(m, sweep, True, 12, 5)
    return lit(warp(finish.finish(m), h, 0.03, 0.01))


def hood(m, at, tiles):
    """A little pitched canopy on two curved brackets."""
    q = Mesh()
    rng = Random(2)
    for k in BOTH:
        for j in range(3):
            f0, f1 = j / 3, (j + 1) / 3
            x0, x1 = 0.94 * (1 - f0), 0.94 * (1 - f1)
            y0, y1 = 0.02 + 0.6 * f0**1.25, 0.02 + 0.6 * f1**1.25
            for i in range(2):
                z0, z1 = -0.05 + 0.44 * i, 0.39 + 0.44 * i
                p = [V(k * x0, y0 + 0.05, z0), V(k * x0, y0 + 0.05, z1), V(k * x1, y1 + 0.006, z1), V(k * x1, y1 + 0.006, z0)]
                shade = tint(tiles, rng.choice((0.92, 1.0, 1.1)))
                q.face(p, shade, Y, uv=finish.uvbox(5.25 + 41 * rng.randrange(5), 42 * rng.randrange(3) + 1, 40, 38))
                q.face([p[0], p[1], p[1] - Y * 0.055, p[0] - Y * 0.055], tint(shade, 0.84), k * X)
            q.face([V(k * x0, y0 + 0.05, 0.83), V(k * x1, y1 + 0.03, 0.83), V(k * x1, y1 - 0.13, 0.83), V(k * x0, y0 - 0.1, 0.83)], OAK, Z)
            q.face([V(k * x0, y0 - 0.1, -0.05), V(k * x0, y0 - 0.1, 0.83), V(k * x1, y1 - 0.13, 0.83), V(k * x1, y1 - 0.13, -0.05)], CUT, -Y)
        q.beam((k * 0.78, -0.52, 0.02), (k * 0.78, -0.02, 0.62), 0.1, 0.1, OAK, X)
        q.box((k * 0.78, -0.24, 0.03), (0.12, 0.66, 0.12), CUT)
    q.beam((0, 0.63, -0.05), (0, 0.63, 0.85), 0.13, 0.11, tint(tiles, 0.86))
    crescent(q, (0, 0.27, 0.8), 0.12, 0.045, GOLD, 9)
    m.put(q, at)


FLOOR = 2.12


def cabin():
    """Boarded rooms on six bog-oak trunks, with a balcony, side stair and stovepipe."""
    w, d, h = 3.5, 3.0, 2.2
    m = Mesh()
    back = -0.42
    # Six trunks. Each keeps its own bend and stands on splayed roots.
    rng = Random(18)
    for x in (-1.72, 1.72):
        for z in (-1.72, 0.55, 2.2):
            q = V(rng.uniform(-0.12, 0.12), 0, rng.uniform(-0.1, 0.1))
            tall = FLOOR - 0.1
            path = [V(x * 1.12, 0, z) + q * 0.4, V(x * 1.05, 0.6, z) + q, V(x, 1.35, z) - q * 0.7, V(x * 0.98, tall, z)]
            limb(m, path, 0.2, 0.135, "7a5560", 8, False)
            for k in range(5):
                a = k * tau / 5 + x + z
                e = V(cos(a), 0, sin(a))
                limb(m, [path[0] + e * 0.08 + Y * 0.32, path[0] + e * 0.24 + Y * 0.12, path[0] + e * rng.uniform(0.38, 0.5) + Y * 0.02], 0.1, 0.02, "6b4a55", 5, False)
            for k in BOTH:
                if (z > 2 and k > 0) or (z < -1.5 and k < 0):
                    continue
                limb(m, [V(x, 1.42, z), V(x, 1.74, z + k * 0.2), V(x, tall, z + k * 0.6)], 0.075, 0.055, "6b4a55", 5, False)
            mossy(m, path[0] + V(0.16, 0, 0.2), 0.16, k)
    for z in (-1.8, 0.55, 2.24):
        m.box((0, FLOOR - 0.15, z), (4.15, 0.19, 0.19), OAK)
    for i in range(12):
        z = -2.0 + (i + 0.5) * 4.6 / 12
        m.box((0.012 * (-1) ** i, FLOOR - 0.02, z), (4.3, 0.075, 4.6 / 12 - 0.02), tint(CUT, (0.94, 1.08, 1.0)[i % 3]))
    house = Mesh()
    profile = eaves(s.curve(w / 2 + 0.55, 2.1, 4.35, 7, 0.62), w, h)
    sweep = finish.Sweep(profile, d + 0.3, LICHEN)
    finish.pitched(house, w, d, profile, LICHEN, "8a5b4c", False, 0.02, sweep)
    f, r, b, l = (Mesh() for _ in range(4))
    sides = ((f, w, d), (r, d, w), (b, w, d), (l, d, w))
    for i, (a, span, _) in enumerate(sides):
        n = round(span / 0.27)
        for k in range(n):
            x = span * ((k + 0.5) / n - 0.5)
            top = h - 0.05
            if i % 2 == 0:
                top = float(np.interp(abs(x), *np.array(profile[::-1]).T)) - 0.34
            panel(a, x, top / 2, 0.035, span / n - 0.016, top, 0.05, tint("7b4c45", (1.0, 0.9, 1.1, 0.95)[(k * 3 + i) % 4]))
        for y in (0.12, h - 0.16):
            panel(a, 0, y, 0.1, span + 0.12, 0.17, 0.11, OAK)
        for k in BOTH:
            panel(a, k * (span / 2 - 0.05), h / 2, 0.11, 0.18, h, 0.12, OAK)
    # Front door to the left, a warm window to the right and a round attic light.
    s.round_door(f, -0.78, 0.04, 0.94, 1.98, DOOR, frame=OAK, lattice=False)
    t.window(f, 0.78, 1.14, 0.96, 0.96, None, False, "ffcd79", 2)
    planter(f, 0.78, 0.46, 0.94)
    t.porthole(f, 0, h + 0.66, 0.11, 0.34, False, False)
    s.rake(f, sweep.profile, w / 2 + 0.5, 0.24)
    t.lantern(f, -0.08, 1.52, False)
    for i, (x, size, c, bud) in enumerate([(1.42, 0.36, "66815a", "9b7cc4")]):
        bundle(f, (x, 2.0, 0.24), size, c, bud, i)
    t.window(r, 0.5, 1.16, 0.84, 0.86, DOOR, False)
    r.beam((-1.36, 0.24, 0.05), (-0.16, 1.96, 0.05), 0.11, 0.1, CUT, Z)
    t.window(l, -0.5, 1.2, 0.8, 0.8, None, False)
    l.beam((1.36, 0.24, 0.05), (0.2, 1.96, 0.05), 0.11, 0.1, CUT, Z)
    t.window(b, 0.66, 1.18, 0.86, 0.84, DOOR, False)
    t.porthole(b, 0, h + 0.62, 0.11, 0.3, False, True)
    s.rake(b, sweep.profile, w / 2 + 0.5, 0.24)
    ivy(b, [[V(-1.5, 0.05, 0.16), V(-1.56, 0.7, 0.17), V(-1.44, 1.3, 0.17), V(-1.5, 1.8, 0.17)]], 8, 0.14, 0.1)
    for i, (a, _, reach) in enumerate(sides):
        t.elevation(house, a, i * 90, reach / 2)
    moss(house, sweep, False, 11, 8)
    # A bent stovepipe with a rain cap leans out of the back pitch.
    pipe = [V(0.86, 3.05, -0.6), V(0.88, 3.72, -0.6), V(1.06, 4.06, -0.62), V(1.04, 4.62, -0.6)]
    for p, q in zip(pipe, pipe[1:]):
        house.cylinder(p, q, 0.115, "4b4157", 8)
    for p in pipe[1:3]:
        house.lathe(p, [(0.13, -0.05), (0.148, 0), (0.13, 0.05)], 8, "62566f")
    house.lathe(pipe[0], [(0.27, -0.1), (0.25, 0.02), (0.13, 0.1)], 8, "62566f")
    house.lathe(pipe[-1], [(0.12, 0.0), (0.12, 0.04), (0.25, 0.08), (0.05, 0.24)], 8, "62566f")
    m.put(house, V(0, FLOOR + 0.02, back))
    balcony(m)
    return lit(warp(finish.finish(m), FLOOR + h, 0.022, 0.0))


def balcony(m):
    """Uneven rails, and a stair that lands on the left."""
    rng = Random(4)
    y = FLOOR
    z1 = 2.46
    for x in (-2.02, -0.7, 0.7, 2.02):
        m.box((x, y + 0.46, z1), (0.12, 0.98, 0.12), OAK, R=rot(rng.uniform(-3, 3), Z))
        m.box((x, y + 0.98, z1), (0.17, 0.07, 0.17), HONEY)
    m.beam((-2.1, y + 0.84, z1), (2.1, y + 0.8, z1), 0.1, 0.09, CUT, Y)
    m.beam((-2.1, y + 0.2, z1), (2.1, y + 0.22, z1), 0.08, 0.08, CUT, Y)
    for i in range(15):
        x = -1.86 + i * 3.72 / 14
        if min(abs(x - q) for q in (-0.7, 0.7)) < 0.09:
            continue
        m.box((x, y + 0.52, z1 + 0.05), (0.09, 0.8 + rng.uniform(-0.05, 0.08), 0.035), tint("6b4a52", rng.uniform(0.95, 1.2)), R=rot(rng.uniform(-6, 6), Z))
    m.box((2.02, y + 0.46, 1.32), (0.12, 0.98, 0.12), OAK)
    m.beam((2.02, y + 0.8, z1), (2.02, y + 0.82, 1.3), 0.09, 0.1, CUT, Y)
    m.beam((2.02, y + 0.22, z1), (2.02, y + 0.22, 1.3), 0.08, 0.08, CUT, Y)
    for i in range(3):
        m.box((2.07, y + 0.52, 1.62 + i * 0.28), (0.035, 0.84, 0.09), tint("6b4a52", rng.uniform(0.95, 1.2)), R=rot(rng.uniform(-6, 6), X))
    # Ten treads climb along +X to the open left edge of the balcony.
    n, x0, x1, z = 10, -4.42, -2.12, 1.86
    for k in BOTH:
        m.beam((x0 - 0.08, 0.05, z + k * 0.47), (x1 + 0.04, y - 0.1, z + k * 0.47), 0.09, 0.2, OAK, Y)
    for i in range(n):
        f = (i + 0.5) / n
        m.box((x0 + (x1 - x0) * f, y * (i + 1) / (n + 0.6), z + rng.uniform(-0.03, 0.03)), (0.29, 0.065, 1.08), tint(CUT, rng.uniform(0.92, 1.16)), R=rot(rng.uniform(-3, 3)))
    for i, f in enumerate((0.03, 0.5, 0.97)):
        x, base = x0 + (x1 - x0) * f, y * f
        m.box((x, base + 0.5, z + 0.5), (0.1, 1.0, 0.1), OAK, R=rot(rng.uniform(-4, 4), Z))
    m.beam((x0, 0.92, z + 0.5), (x1 + 0.05, y + 0.9, z + 0.5), 0.09, 0.09, CUT, Y)
    m.box((x0 - 0.2, 0.05, z), (0.6, 0.12, 1.2), STONE, b=0.08)


MODELS = {"witch-hedge-cottage": {None: cottage}, "witch-stilt-cabin": {None: cabin}}

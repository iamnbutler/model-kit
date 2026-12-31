"""A crooked cabin wearing a shingled witch's hat. The door faces +Z.

The walls are set out square and then leaned with warp(), so the joinery
stays seated in the plaster. An open workshop stands against the +X wall.
Its floor is clear for the workbench and still in witch_workshop.py.
"""

from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
import streets as s
import thimblewick as t
import town_finish as finish
from mesh import Mesh, V, X, Y, Z, mix, rgb, rot, tint, unit
from thimblewick import BOTH, CUT, DARK, GOLD, HONEY, IRON, LIME, OAK, panel
from witchwood import ROCK, Lit, ivy, mossy

W, D, H = 4.5, 4.0, 3.1
TILES = "6d4d8c"
BAND, DOOR = "3f7046", "2e6a44"
STONE = "81778f"

# Height, half width, half depth and the bend of the hat, course by course.
HAT = [
    (2.72, 2.98, 2.72, 0.0),
    (2.98, 2.52, 2.27, 0.0),
    (3.38, 2.1, 1.88, -0.01),
    (3.9, 1.73, 1.56, -0.03),
    (4.48, 1.42, 1.3, -0.07),
    (5.06, 1.15, 1.07, -0.12),
    (5.64, 0.91, 0.86, -0.16),
    (6.2, 0.7, 0.67, -0.16),
    (6.72, 0.52, 0.5, -0.08),
    (7.18, 0.375, 0.365, 0.12),
    (7.52, 0.265, 0.26, 0.42),
    (7.68, 0.175, 0.17, 0.8),
    (7.58, 0.1, 0.1, 1.16),
    (7.3, 0.035, 0.035, 1.38),
]


def spine(j):
    y, _, _, x = HAT[j]
    return V(x, y, 0.05 * sin(j * 0.7))


def tangent(j):
    a, b = max(0, j - 1), min(len(HAT) - 1, j + 1)
    return unit(spine(b) - spine(a))


def ring(j, corner):
    """A square course at the eaves, easing into a round one at the point."""
    corner %= 4
    side, u = divmod(corner, 1.0)
    _, a, b, _ = HAT[j]
    q = side * pi / 2 + pi / 4
    p, r = V(cos(q), 0, sin(q)) * 2**0.5, V(cos(q + pi / 2), 0, sin(q + pi / 2)) * 2**0.5
    square = mix(p, r, u)
    angle = q + u * pi / 2
    curve = V(cos(angle), 0, sin(angle)) * 1.06
    soft = np.clip((j - 1.0) / 6.0, 0, 1) ** 0.8
    flat = mix(square, curve, soft) * V(a, 0, b)
    axis = tangent(j)
    tilt = np.clip((j - 6) / 3.0, 0, 1)
    up = unit(mix(Y, axis, tilt))
    right = unit(np.cross(up, Z))
    p = spine(j) + right * flat[0] + np.cross(right, up) * flat[2]
    if j < 3:
        lift = (0.17, 0.08, 0.02)[j]
        p = p + Y * (lift * (2 * abs(u - 0.5)) ** 2.4 - lift * 0.42 + 0.021 * sin(corner * 9 + j * 2.1))
    return p


def hat(m):
    rng = Random(3)
    lift = Y * 0.052
    for j in range(len(HAT) - 1):
        n = 4 if j < 5 else 2
        width = HAT[j][1] * 2 / n
        count = max(1, min(5, round(width / 0.4)))
        up = unit(mix(Y, tangent(j), np.clip((j - 6) / 3, 0, 1)))
        for k in range(4 * n):
            a, b = k / n, (k + 1) / n
            p, q = ring(j, a), ring(j, b)
            out = unit(p + q - 2 * spine(j))
            # Run the head of each shingle up under the course above.
            k2 = min(j + 2, len(HAT) - 1)
            l, r = (mix(ring(j + 1, u), ring(k2, u), 0.16 if j < 9 else 0) for u in (a, b))
            # Offset each corner along its own radius so neighbours share an edge.
            pe, qe = (v + unit(v - spine(j)) * 0.03 + (lift if j < 7 else 0) for v in (p, q))
            shade = tint(TILES, rng.choice((0.9, 0.97, 1.03, 1.1, 1.0)))
            top = [pe, qe, r, l]
            uv = finish.uvbox(
                5.25 + 41 * (rng.randrange(0, 6 - count) + 0.5 * (j % 2)),
                42 * rng.randrange(3) + 1,
                41 * count - 1,
                38,
            )
            finish.fold(m, top, shade, out + up, uv)
            m.face([pe, qe, q - up * 0.03, p - up * 0.03], tint(shade, 0.84), out)
    # Fascia, soffit and rafter feet under the brim.
    for k in range(16):
        a, b = ring(0, k / 4), ring(0, (k + 1) / 4)
        out = (a + b) * V(1, 0, 1)
        m.face([a, b, b - 0.17 * Y, a - 0.17 * Y], OAK, out)
        inner = [V(p[0] * 0.72, H - 0.12, p[2] * 0.7) for p in (a, b)]
        m.face([a - 0.17 * Y, b - 0.17 * Y, inner[1], inner[0]], CUT, -Y)
    for k in range(4):
        for u in (0.14, 0.38, 0.62, 0.86):
            a = ring(0, k + u) - 0.13 * Y
            m.beam(a * V(0.985, 1, 0.985), V(a[0] * 0.74, H - 0.15, a[2] * 0.72), 0.12, 0.13, OAK, Y)
    point = ring(len(HAT) - 1, 0)
    tip = spine(len(HAT) - 1)
    m.lathe(tip - tangent(12) * 0.06, [(0.062, 0), (0.07, 0.05), (0.03, 0.1)], 6, GOLD, axis=tangent(12))
    return point


def hatband(m):
    """A wide green ribbon with brass edges and a buckle, two courses above the dormer."""

    def loop(y, grow):
        ys = [h[0] for h in HAT]
        j = int(np.searchsorted(ys[:9], y)) - 1
        f = (y - ys[j]) / (ys[j + 1] - ys[j])
        c = mix(spine(j), spine(j + 1), f)
        pts = []
        for k in range(16):
            p = mix(ring(j, k / 4), ring(j + 1, k / 4), f)
            pts.append(p + unit((p - c) * V(1, 0, 1)) * grow)
        return pts

    for lo, hi, g, c in ((5.0, 5.07, 0.105, GOLD), (5.07, 5.41, 0.085, BAND), (5.41, 5.48, 0.105, GOLD)):
        a, b = loop(lo, g), loop(hi, g)
        for i in range(16):
            j = (i + 1) % 16
            mid = (a[i] + a[j]) * V(1, 0, 1)
            m.face([a[i], a[j], b[j], b[i]], tint(c, 0.93 + 0.1 * (i % 2)), mid)
            m.face([b[i], b[j], b[j] - mid * 0.09, b[i] - mid * 0.09], tint(c, 1.1), Y)
            m.face([a[i], a[j], a[j] - mid * 0.09, a[i] - mid * 0.09], tint(c, 0.7), -Y)
    part = Mesh()
    for u, v, w, h in ((-0.25, 0, 0.1, 0.62), (0.25, 0, 0.1, 0.62), (0, 0.26, 0.6, 0.1), (0, -0.26, 0.6, 0.1)):
        part.box((u, v, 0), (w, h, 0.09), GOLD)
    part.box((0.02, 0, 0.03), (0.42, 0.07, 0.07), GOLD)
    m.put(part, V(-0.13, 5.24, 1.13), rot(-24, X))


def crescent(m, at, r, thick=0.06, c=GOLD, n=11):
    outer = [V(cos(a), sin(a), 0) * r for a in np.linspace(0.62, tau - 0.62, n)]
    inner = [V(0.33 * r, 0, 0) + V(cos(a), sin(a), 0) * r * 0.76 for a in np.linspace(0.84, tau - 0.84, n)]
    inner[0], inner[-1] = outer[0], outer[-1]
    part = Mesh()
    for i in range(n - 1):
        for side in BOTH:
            z = side * Z * thick / 2
            for tri in ([outer[i], outer[i + 1], inner[i + 1]], [outer[i], inner[i + 1], inner[i]]):
                if np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) > 1e-6:
                    part.face([p + z for p in tri], c, z)
        z = Z * thick / 2
        a, b = outer[i], outer[i + 1]
        part.face([a - z, b - z, b + z, a + z], tint(c, 0.84), a + b)
        a, b = inner[i], inner[i + 1]
        part.face([a - z, b - z, b + z, a + z], tint(c, 0.7), V(0.33 * r, 0, 0) * 2 - a - b)
    m.put(part, V(*at))


def bundle(m, at, h, colour, bud, seed=0):
    """A sheaf of drying herbs, tied at the stems and hung head-down."""
    rng = Random(seed + 40)
    at = V(*at)
    m.cylinder(at + Y * 0.14, at - Y * 0.1, 0.009, HONEY, 3, caps=False)
    m.lathe(at - Y * 0.15, [(0.03, 0), (0.034, 0.03), (0.022, 0.07)], 6, "c9a56a")
    for i in range(10):
        a = i * 2.4 + seed
        d = V(cos(a), 0, sin(a))
        reach = (0.035 + 0.075 * (i % 4) / 3) * (0.7 + h)
        knee = at + d * reach * 0.55 - Y * h * rng.uniform(0.5, 0.6)
        tip = at + d * reach - Y * h * rng.uniform(0.86, 1.06)
        side = np.cross(Y, d) * rng.uniform(0.018, 0.03)
        root = at - Y * 0.12 + d * 0.012
        c = tint(colour, rng.uniform(0.82, 1.18))
        fold = knee + d * 0.014
        for k in BOTH:
            m.face([root, knee + side * k, fold], tint(c, 0.86), d)
            m.face([knee + side * k, tip, fold], tint(c, 1.08), d)
        if i % 3 == 0:
            m.lathe(tip + Y * 0.03, [(0.0, -0.055), (0.017, -0.02), (0.012, 0.02), (0.0, 0.045)], 5, tint(bud, 0.82))


def planter(m, x, y, w, seed=5):
    """A boarded window box of lavender over low, grey-green leaves."""
    rng = Random(seed)
    panel(m, x, y, 0.354, w + 0.09, 0.232, 0.33, CUT)
    panel(m, x, y + 0.128, 0.38, w + 0.14, 0.064, 0.36, HONEY)
    for k in BOTH:
        panel(m, x + k * w * 0.325, y - 0.149, 0.245, 0.105, 0.204, 0.23, OAK)
    n = round(w / 0.1)
    for i in range(n):
        u = x + w * ((i + 0.5) / n - 0.5) * 0.94
        root = V(u, y + 0.14, 0.2 + 0.07 * ((i * 5) % 3 - 1))
        for k in range(2):
            d = V(rng.uniform(-1, 1), 0, rng.uniform(0.1, 1))
            side = unit(np.cross(Y, d)) * 0.016
            tip = root + d * 0.08 + Y * rng.uniform(0.04, 0.1)
            m.face([root - side, root + side, tip], tint("5f7f58", rng.uniform(0.85, 1.15)), Y + d)
        lean = V(rng.uniform(-0.05, 0.05), rng.uniform(0.13, 0.22), rng.uniform(-0.02, 0.06))
        head = root + lean
        m.cylinder(root, head, 0.006, "5f7f58", 3, caps=False)
        tone = tint(rng.choice(("8a68b8", "9b7cc4", "7a5aa6")), rng.uniform(0.94, 1.08))
        m.lathe(head, [(0.012, -0.02), (0.02, 0.02), (0.013, 0.065), (0.0, 0.1)], 5, tone, axis=lean)


def stack(m, x=-W / 2 - 0.33, z=-0.52, tall=5.55, pot="7a4f9c"):
    """Fieldstone chimney built outside the wall, one uneven course at a time."""
    rng = Random(12)
    y, i = 0.0, 0
    while y < tall:
        h = rng.uniform(0.3, 0.44)
        w = float(np.interp(y, [0, 1.45, 2.3, 5.6], [1.22, 1.14, 0.76, 0.62]))
        d = float(np.interp(y, [0, 1.45, 2.3, 5.6], [1.52, 1.42, 0.8, 0.64]))
        off = V(rng.uniform(-0.035, 0.035) - 0.09 * sin(y * 0.9), 0, rng.uniform(-0.035, 0.035) + 0.07 * sin(y))
        R = rot(rng.uniform(-5, 5))
        c = V(x, y + h / 2, z) + off
        if d > 1:
            f = rng.uniform(0.4, 0.62)
            for a, b in ((-0.5, f - 0.5), (f - 0.5, 0.5)):
                m.box(c + R @ Z * d * (a + b) / 2, (w, h - 0.016, d * (b - a) - 0.018), tint(rng.choice(ROCK), rng.uniform(0.9, 1.12)), R=R, b=0.055, skip="yY" if y < 1.2 else "y")
        else:
            m.box(c, (w, h - 0.014, d), tint(ROCK[i % 4], rng.uniform(0.9, 1.12)), R=R, b=0.055, skip="y" if y > 5 or i % 2 else "yY")
        y += h
        i += 1
    # A mortar core behind the open joints.
    m.box((x, 0.72, z), (1.0, 1.4, 1.26), "4f4658", skip="yY")
    m.box((x - 0.05, tall / 2 + 0.7, z), (0.44, tall - 1.4, 0.46), "4f4658", skip="yY")
    top = V(x - 0.09 * sin(y * 0.9), y, z + 0.07 * sin(y))
    m.box(top + Y * 0.055, (0.86, 0.13, 0.88), tint(STONE, 0.86), b=0.05)
    m.lathe(top + Y * 0.12, [(0.24, 0), (0.19, 0.42), (0.25, 0.45), (0.25, 0.56), (0.17, 0.56), (0.16, 0.3, IRON)], 8, pot, caps=(False, True))
    for dx, dz, r in ((0.3, 0.2, 0.13), (-0.28, 0.26, 0.11)):
        mossy(m, top + V(dx, 0.1, dz), r, 1)
    return top + Y * 0.66


def dormer(m):
    q = Mesh()
    y = 3.08
    s.pitched(q, 1.36, 2.2, 2.52, s.curve(0.98, y + 0.42, y + 1.58, 4, 0.3), s.palette(TILES), LIME, bottom=y - 0.2)
    wall = Mesh()
    t.porthole(wall, 0, y + 0.66, 0.1, 0.4, False, False)
    for k in BOTH:
        panel(wall, k * 0.62, y + 0.3, 0.07, 0.13, 0.94, 0.1, OAK)
    panel(wall, 0, y + 0.06, 0.12, 1.5, 0.13, 0.17, CUT)
    s.rake(wall, s.curve(0.98, y + 0.42, y + 1.58, 4, 0.3), 0.98, 0.115)
    t.elevation(q, wall, 0, 1.1)
    m.put(q, V(0.1, 0, 1.2))
    crescent(m, (0.1, y + 1.7, 2.38), 0.14, 0.055)


def workshop(m, x0=W / 2, tiles=TILES):
    """A lean-to on three crooked posts with a boarded back and two bottle shelves."""
    x1 = x0 + 2.46
    z0, z1 = -1.72, 1.62
    m.box(((x0 + x1) / 2, 0.07, (z0 + z1) / 2), (x1 - x0 + 0.1, 0.14, z1 - z0 + 0.14), STONE)
    for i in range(7):
        u = z0 + (i + 0.5) * (z1 - z0) / 7
        m.box(((x0 + x1) / 2 + 0.02, 0.155, u), (x1 - x0, 0.05, (z1 - z0) / 7 - 0.02), tint(CUT, (0.92, 1.04, 0.98)[i % 3]), skip="y")
    high, low = 2.72, 2.12
    rows = 4
    for z in (z0 + 0.12, z1 - 0.12):
        m.box((x1 - 0.14, 0.98, z), (0.19, 1.8, 0.19), OAK)
        m.box((x1 - 0.14, 0.27, z), (0.29, 0.3, 0.29), STONE)
        m.box((x1 - 0.14, 1.72, z), (0.25, 0.09, 0.25), GOLD)
        m.beam((x0, high - 0.24, z), (x1 + 0.1, low - 0.17, z), 0.13, 0.15, OAK, Y)
        m.beam((x1 - 0.18, 1.48, z), (x1 - 0.66, 1.94, z), 0.09, 0.1, CUT, Z)
    m.box((x1 - 0.14, 1.89, (z0 + z1) / 2), (0.17, 0.16, z1 - z0 + 0.3), CUT)
    for k in BOTH:
        z = z1 - 0.2 if k > 0 else z0 + 0.2
        m.beam((x1 - 0.14, 1.45, z), (x1 - 0.14, 1.84, z - k * 0.5), 0.09, 0.1, CUT, X)
    # Shingles over the slope with a sagging outer edge.
    rng = Random(21)
    zs = np.linspace(z0 - 0.34, z1 + 0.34, 5)

    def deck(j, i):
        f = j / rows
        sag = 0.09 * (1 - f) * sin(pi * i / 4) ** 2
        return V(x1 + 0.36 + (x0 - x1 - 0.36) * f, low - 0.08 + (high - low + 0.1) * f - sag, zs[i])

    n = unit(V(high - low, x1 - x0, 0))
    for j in range(rows):
        for i in range(4):
            p, q, r, l = deck(j, i), deck(j, i + 1), deck(j + 1, i + 1), deck(j + 1, i)
            shade = tint(tiles, rng.choice((0.9, 0.98, 1.05, 1.1)))
            uv = finish.uvbox(5.25 + 41 * (rng.randrange(0, 4) + 0.5 * (j % 2)), 42 * rng.randrange(3) + 1, 81, 38)
            finish.fold(m, [p + n * 0.055, q + n * 0.055, r + n * 0.005, l + n * 0.005], shade, n, uv)
            m.face([p + n * 0.055, q + n * 0.055, q - n * 0.02, p - n * 0.02], tint(shade, 0.84), X)
            if not j:
                m.face([p - n * 0.02, q - n * 0.02, q - n * 0.13, p - n * 0.13], OAK, X)
            m.face([p - n * 0.13, q - n * 0.13, r - n * 0.13, l - n * 0.13], CUT, -n)
        for i, k in ((0, -1), (4, 1)):
            p, r = deck(j, i), deck(j + 1, i)
            m.face([p + n * 0.055, r + n * 0.02, r - n * 0.14, p - n * 0.14], OAK, k * Z)
    # Boards at the back, shelves on the inside.
    wall = Mesh()
    for i in range(8):
        w = (x1 - x0 - 0.2) / 8
        h = 1.95 - 0.03 * (i % 3)
        panel(wall, -(x1 - x0 - 0.2) / 2 + w * (i + 0.5), h / 2 + 0.16, 0, w - 0.018, h, 0.07, tint(OAK, (1.1, 0.96, 1.2)[i % 3]))
        wall.plane(V(-(x1 - x0 - 0.2) / 2 + w * (i + 0.5), h / 2 + 0.16, -0.07), w - 0.018, h, tint(OAK, 0.9), -Z)
    for y in (0.45, 1.86):
        panel(wall, 0, y, 0.045, x1 - x0 - 0.2, 0.1, 0.05, CUT)
        panel(wall, 0, y, -0.06, x1 - x0 - 0.2, 0.1, 0.05, CUT)
    for y in (1.36, 1.72):
        wall.box((0.1, y, 0.13), (1.5, 0.045, 0.24), HONEY)
        for k in BOTH:
            wall.beam((0.1 + k * 0.62, y - 0.16, 0.01), (0.1 + k * 0.62, y - 0.02, 0.2), 0.045, 0.05, OAK, X)
    m.put(wall, V((x0 + x1) / 2 - 0.02, 0, z0 + 0.12))


def stones(m, w, d):
    """An uneven rubble footing. Each block stands a little proud of the next."""
    rng = Random(6)
    for i in range(4):
        span, reach = (w, d) if i % 2 == 0 else (d, w)
        R = rot(i * 90)
        for row, h in ((0, 0.29), (1, 0.24)):
            n = round(span / (0.62 if row else 0.74))
            edges = np.linspace(-span / 2 - 0.06, span / 2 + 0.06, n + 1)
            edges[1:-1] += [rng.uniform(-0.09, 0.09) for _ in edges[1:-1]]
            for a, b in pairwise(edges):
                p = rng.uniform(0.045, 0.11) - 0.022 * row
                m.box(
                    R @ V((a + b) / 2, 0.145 + row * 0.265, reach / 2 - 0.06 + p),
                    (b - a - 0.02, h, 0.17),
                    tint(rng.choice(ROCK), rng.uniform(0.9, 1.14)),
                    R=R,
                    skip="zy",
                )


def frame(m):
    m.box((0, H / 2 + 0.05, 0), (W, H - 0.1, D), LIME, skip="y")
    stones(m, W, D)
    m.box((0, 0.6, 0), (W + 0.12, 0.16, D + 0.12), OAK)
    m.box((0, H - 0.18, 0), (W + 0.17, 0.2, D + 0.17), OAK)
    for x in BOTH:
        for z in BOTH:
            m.box((x * (W / 2 - 0.03), H / 2 + 0.28, z * (D / 2 - 0.03)), (0.25, H - 0.6, 0.25), OAK)
            m.box((x * (W / 2 - 0.03), 0.78, z * (D / 2 - 0.03)), (0.31, 0.26, 0.31), CUT)


def front(a):
    s.round_door(a, -0.82, 0.18, 1.16, 2.4, DOOR, frame=OAK, stones=True, lattice=False)
    # A flap at the foot of the door, just large enough for the cat.
    s.arch(a, -0.68, 0.19, 0.16, 0.36, 0.17, 0.04, DARK, 7)
    s.arch(a, -0.68, 0.2, 0.125, 0.35, 0.185, 0.02, tint(DOOR, 1.35), 7)
    panel(a, -0.82, 0.07, 0.72, 1.66, 0.14, 0.66, STONE)
    panel(a, -0.82, 0.15, 0.6, 1.46, 0.09, 0.56, tint(STONE, 1.16))
    t.window(a, 1.12, 1.68, 1.16, 1.2, None, False, "ffcd79", 3)
    # The box keeps its lip clear of the flowers on the higher sill.
    planter(a, 1.12, 0.85, 1.14)
    for x0, x1, y0, y1 in ((1.93, 1.86, 0.68, 2.82), (0.28, 0.32, 0.68, 2.9)):
        a.beam((x0, y0, 0.04), (x1, y1, 0.04), 0.13, 0.13, OAK, Z)
    panel(a, 1.12, 2.5, 0.08, 1.6, 0.12, 0.11, CUT)
    finish.cut_beam(a, -W / 2 + 0.12, H - 0.86, 0.14, 0.6, 0.5, 1, d=0.16)
    finish.cut_beam(a, W / 2 - 0.12, H - 0.86, 0.14, 0.6, 0.5, -1, d=0.16)
    t.lantern(a, -0.02, 1.98, False)
    ivy(a, [
        [V(-2.12, 0.5, 0.16), V(-2.06, 1.1, 0.17), V(-2.14, 1.75, 0.17), V(-2.04, 2.5, 0.17)],
        [V(-2.1, 1.7, 0.16), V(-1.86, 2.1, 0.07), V(-1.72, 2.48, 0.06)],
        [V(-2.08, 0.9, 0.16), V(-1.86, 1.12, 0.06), V(-1.78, 1.42, 0.05)],
    ], 3)
    for i, (x, h, c, bud) in enumerate([(0.4, 0.46, "66815a", "9b7cc4"), (0.64, 0.38, "77648a", "b79ad4"), (1.86, 0.44, "7f8d5c", "cbb98a")]):
        bundle(a, (x, 2.5, 0.52), h, c, bud, i)


def left(a):
    """Local +X runs towards the front door on this side."""
    t.window(a, 1.12, 1.66, 0.94, 1.08, DOOR, False)
    a.beam((1.86, 0.7, 0.04), (0.72, 0.98, 0.04), 0.1, 0.1, CUT, Z, skip="zZ")
    a.beam((-1.86, 0.7, 0.03), (-1.3, 2.86, 0.03), 0.12, 0.11, OAK, Z, skip="zZ")
    panel(a, 0.44, 1.78, 0.07, 0.13, 2.2, 0.1, OAK)


def right(a):
    t.window(a, -0.62, 1.7, 0.94, 0.92, None, False)
    panel(a, 0.32, 1.65, 0.07, 0.13, 2.0, 0.1, OAK)
    a.beam((1.86, 0.7, 0.03), (0.42, 1.5, 0.03), 0.11, 0.1, CUT, Z, skip="zZ")


def back(a):
    t.window(a, 0.9, 1.72, 1.02, 1.12, DOOR, False)
    t.porthole(a, -0.95, 1.86, 0.12, 0.42, False, True)
    panel(a, 0, 1.76, 0.07, 0.14, 2.24, 0.11, OAK)
    a.beam((-1.95, 0.7, 0.04), (-0.12, 1.32, 0.04), 0.12, 0.11, CUT, Z, skip="zZ")
    a.beam((1.98, 2.86, 0.04), (1.62, 0.72, 0.04), 0.12, 0.11, OAK, Z, skip="zZ")
    s.rack(a, 1.05, 0.1, 1.5, 2, True, 0.46)
    ivy(a, [[V(-2.08, 0.5, 0.16), V(-2.14, 1.2, 0.17), V(-2.02, 1.9, 0.17), V(-2.08, 2.4, 0.17)]], 8, 0.15, 0.13)


def cushion(m, p, r, i):
    c = ("3b6a40", "4c7a45", "5d8a49")[i % 3]
    rim = [p + V(cos(a), 0, sin(a)) * r - Y * 0.03 for a in np.arange(5) * tau / 5 + i]
    top = p + Y * r * 0.52
    for a, b in pairwise(rim + rim[:1]):
        m.face([a, b, top], [tint(c, 0.82), tint(c, 0.82), tint(c, 1.18)], Y)


def growth(m):
    """Moss on the wet side of the hat, with a pair of toadstools on the brim."""
    rng = Random(44)
    for i in range(13):
        j = rng.choice((0, 0, 0, 0, 1, 1, 2))
        c = rng.gauss((3.1, 1.75)[i % 2], 0.24)
        p = mix(ring(j, c), ring(j + 1, c), rng.uniform(0.05, 0.6)) + Y * 0.035
        cushion(m, p, rng.uniform(0.1, 0.2), i)
    for c, r in ((0.88, 0.12), (0.94, 0.08)):
        p = mix(ring(1, c), ring(2, c), 0.25) + Y * 0.03
        m.cylinder(p, p + Y * r * 1.5, (r * 0.3, r * 0.22), "efe3d2", 5, caps=False)
        m.lathe(p + Y * r * 1.35, [(r, 0, "97b84a"), (r * 0.8, r * 0.5, "a9cc55"), (r * 0.2, r * 0.8, "cfe77f")], 7, "a9cc55")


def warp(m, top=H, lean=0.052, flare=0.014):
    """Lean the walls to the left and spread them slightly under the eaves."""
    out = []
    for p, c, uv, norm, n, g in m.faces:
        h = np.clip(p[:, 1], 0, top)
        q = p.copy()
        q[:, 0] = p[:, 0] * (1 + flare * h) - lean * h
        q[:, 2] = p[:, 2] * (1 + flare * h)
        out.append((q, c, uv, norm, unit(np.cross(q[1] - q[0], q[-1] - q[0])), g))
    m.faces = out
    return m


def lit(m):
    """Give the glazing its own softly glowing material."""
    ends = (rgb("ffdf77"), rgb("f3a741"))
    lamps, rest = [], []
    for f in m.faces:
        warm = all(min(np.linalg.norm(c - e) for e in ends) < 1.5 for c in f[1])
        (lamps if warm else rest).append(f)
    out = Lit(ao=0.19, paint=m.paint)
    out.faces = rest
    glass = Mesh()
    glass.faces = lamps
    return out.part("Lit windows", glass, "amber")


def hut():
    m = Mesh()
    frame(m)
    for i, build in enumerate((front, right, back, left)):
        a = Mesh()
        build(a)
        t.elevation(m, a, i * 90, (W if i % 2 else D) / 2)
    hat(m)
    hatband(m)
    dormer(m)
    stack(m)
    workshop(m)
    growth(m)
    # The moon swings from the very tip.
    tip = spine(len(HAT) - 1)
    m.cylinder(tip - Y * 0.02, tip - Y * 0.24, 0.012, IRON, 5, caps=False)
    crescent(m, tip - V(0, 0.45, 0), 0.22, 0.07)
    return lit(warp(finish.finish(m)))


def smoke():
    """Six puffs that rise, swell and thin out. The loop lasts eight seconds."""
    m = Lit("Smoke", soft=70, ao=0)
    n, count, clip = 24, 6, 8
    for i in range(count):
        puff = Mesh()
        for dx, dy, dz, r in ((0, 0, 0, 0.3), (0.2, 0.05, 0.06, 0.21), (-0.17, 0.08, -0.07, 0.2), (0.03, 0.2, 0.08, 0.2)):
            puff.lathe(
                V(dx, dy - r, dz),
                [(r * max(cos(a), 0.02), r * (1 + sin(a)), mix(rgb("8f78ad"), rgb("e6dcf1"), 0.5 + 0.5 * sin(a))) for a in np.linspace(-1.5, 1.5, 7)],
                12,
                "b8a4d0",
                phase=dx * 9 + i,
            )
        start = i / count
        where, size = [], []
        for k in range(n + 1):
            f = (start + k / n) % 1.0
            if k == n and start == 0:
                f = 0.0
            grow = np.interp(f, [0, 0.12, 0.6, 0.94, 1], [0.02, 0.42, 1.0, 0.72, 0.02])
            where.append((clip * k / n, 0.52 * f + 0.22 * sin(f * 9 + 0.4) * f, 2.7 * f, 0.18 * sin(f * 7) * f))
            size.append((clip * k / n, grow, grow, grow))
        # Jump back to the flue while the puff is too small to see.
        m.part(f"Puff {i + 1}", puff, None, (0, 0, 0), {"translation": where, "scale": size})
    return m


MODELS = {"witch-hut": {None: hut}, "witch-chimney-smoke": {None: smoke}}

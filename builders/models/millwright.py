"""Faceted towers, relief masonry and a mill rigged in the XY plane.

The canvas mill keeps the original sail pitch, swept radius, thickness,
axle and handedness. Rebuild with exteriors.py.
"""

from itertools import pairwise
from math import atan, cos, degrees, pi, sin, tau

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, rot, tint
from streets import MovingBuilding, palette, round_door
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    JADE,
    LIGHT,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    boards,
    disc,
    flowerbox,
    lantern,
    panel,
    stud,
    window,
)

MODELS = ("canvas-sail-windmill",)
AXLE = V(0, 4.755, 1.35)
SIDES = 12
SLOPE = 0.4 / 4.3
FACE = cos(pi / SIDES)


def states(key):
    return (None,)


def ring(m, y, r, h, upper, colour, n=SIDES, *, bottom=False, top=False):
    m.lathe(Y * y, [(r, 0), (upper, h)], n, colour, phase=pi / n, caps=(bottom, top))


def bond(m, y, r, h, upper, tones, n=SIDES, *, count=2, stagger=False, gap=0.006, depth=0.034):
    """Lay a sloping course around a polygon, with half stones at alternating corners.

    Build on each flat face. Butt both returns together at a corner.
    """
    a = pi / n
    stops = [0] + [(j + 0.5) / count for j in range(count)] + [1] if stagger else np.linspace(0, 1, count + 1)

    def inset(p):
        # Mitre the returns towards the tower axis.
        return p - (p - Y * p[1]) * (depth / (r * cos(a)))

    for j in range(n):
        turn = rot(360 * j / n)
        normal = turn @ Z
        for i, (low, high) in enumerate(pairwise(stops)):
            col = tones[(j * 11 + i * 3 + round(y * 33)) % len(tones)]
            pts = [
                turn @ V(span * sin(a) * (2 * t - 1) + inset, q, span * cos(a))
                for q, span in [(y, r), (y + h, upper)]
                for t, inset in ((low, gap), (high, -gap))
            ]
            p, q, u, v = pts
            m.face([p, q, v, u], col, normal)
            for a1, b1, direction in ((p, u, -1), (q, v, 1)):
                m.face([a1, b1, inset(b1), inset(a1)], tint(col, 0.841), turn @ X * direction)
            for a1, b1, direction in ((p, q, -1), (u, v, 1)):
                m.face([a1, b1, inset(b1), inset(a1)], tint(col, 0.904), Y * direction)


def foot(m):
    ring(m, 0, 1.5, 0.085, 1.5, "967154", bottom=True, top=True)
    ring(m, 0.065, 1.454, 0.263, 1.338, "915539", top=True)
    for i in range(2):
        bond(
            m,
            0.091 + 0.111 * i,
            1.486 - 0.047 * i,
            0.102,
            1.44 - 0.047 * i,
            ("c3916d", "cfa078", "deac7b", "cb9c74", "bb8c69"),
            stagger=bool(i),
            depth=0.062,
        )
    ring(m, 0.297, 1.429, 0.063, 1.389, "e0b783", top=True, bottom=True)
    # Steps beneath the narrow street entrance stop below the low tip of a sail.
    for yaw in (0, 180):
        step = Mesh()
        for i in range(2):
            panel(step, 0, 0.068 + i * 0.115, 1.49 - i * 0.045, 1.079 - i * 0.094, 0.118, 0.466, STONE)
            panel(step, 0, 0.111 + i * 0.115, 1.5 - i * 0.042, 1.101 - i * 0.094, 0.043, 0.474, "e7c18e")
        m.put(step, R=rot(yaw))


def radius(y):
    return 1.18 - SLOPE * (y - 0.355)


def seat(m, piece, y, angle, scale=1):
    """Fit a flat detail to the batter and local normal of the wall."""
    turn = rot(angle)
    # Each piece is made against a flat wall at Z=0. Lengthen the hidden
    # backs of the reveals to reach the next facet under the outer shutters.
    for points, *_ in piece.faces:
        points[points[:, 2] < 0, 2] -= 0.267
    m.put(piece, Y * y + turn @ Z * (radius(y) * FACE), turn @ rot(-degrees(atan(SLOPE * FACE)), X), scale)


def tower(m):
    foot(m)
    ring(m, 0.355, 1.18, 4.3, 0.78, "f5d79d")
    for y, h, c, w in [
        (0.377, 0.122, "c48758", 0.044),
        (2.154, 0.116, CUT, 0.051),
        (2.266, 0.049, HONEY, 0.059),
        (4.145, 0.158, CUT, 0.044),
        (4.294, 0.16, OAK, 0.081),
    ]:
        ring(m, y, radius(y) + w, h, radius(y + h) + w, c, top=True, bottom=True)
    for j in range(SIDES):
        wall = Mesh()
        panel(wall, 0, 0, 0.083, 0.113, 0.366, 0.166, CUT)
        stud(wall, 0, -0.106, 0.102, 0.028)
        seat(m, wall, 4.291, 30 * j + 15)
    for angle in (60, 120, 240, 300):
        w = Mesh()
        window(w, 0, 0, 0.724, 1.038, JADE, False, "ffcc6e" if angle < 180 else "83adb7")
        if angle in (60, 300):
            flowerbox(w, 0, -0.758, 0.932, True, blooms=[RED, LIGHT, "ff862e"])
        seat(m, w, 1.397, angle, 0.694)
    for angle in (0, 90, 270):
        w = Mesh()
        window(w, 0, 0, 0.739, 1.031, TEAL, False, "ffd17b" if angle != 270 else "74a6b1")
        seat(m, w, 3.023, angle, 0.696)
    for angle in (30, 90, 150, 210, 270, 330):
        # Small runs of exposed clay under the limewash.
        for j in range(3):
            w = Mesh()
            w.plane(V(0, 0, 0.011), 0.179, 0.078, ("bf7042", "d18b54", "cb7c4f")[j])
            y = (0.63 if angle % 90 else 1.097) + j * 0.091
            seat(m, w, y, angle)
    door = Mesh()
    round_door(door, 0, 0, 1.06, 2.257, TEAL, stones=True)
    seat(m, door, 0.362, 0, (0.65, 0.682, 0.501))
    lamp = Mesh()
    lantern(lamp, 0, 0, False)
    seat(m, lamp, 1.77, 30, 0.546)
    back = Mesh()
    round_door(back, 0, 0, 1.029, 2.125, "8c4127")
    seat(m, back, 0.36, 180, 0.673)
    loading(m)


def loading(m):
    """A timber loading hatch with a short hoist on the sheltered side."""
    rear = Mesh()
    panel(rear, 0, 0, 0.067, 0.698, 0.947, 0.195, OAK)
    boards(rear, 0, 0, 0.099, 0.619, 0.851, TEAL, 6)
    rear.beam((-0.26, -0.361, 0.11), (0.26, 0.361, 0.11), 0.065, 0.043, CUT, Z)
    for s in BOTH:
        panel(rear, 0, s * 0.363, 0.147, 0.652, 0.077, 0.083, CUT)
        panel(rear, 0, s * 0.488, 0.131, 0.839, 0.092, 0.221, OAK)
        for x in (-0.237, 0.234):
            stud(rear, x, s * 0.361, 0.166, 0.025)
    seat(m, rear, 3.077, 180)
    m.box((0, 3.899, -1.048), (0.142, 0.132, 0.726), OAK)
    m.beam((0, 3.648, -0.816), (0, 3.851, -1.239), 0.099, 0.106, CUT, X)
    m.box((0, 3.903, -1.329), (0.163, 0.161, 0.074), IRON)
    m.cylinder((0, 3.882, -1.33), (0, 2.796, -1.33), 0.017, HONEY, 5)
    m.cylinder((0, 2.856, -1.33), (0, 2.721, -1.33), 0.057, IRON, 7)
    curve = [V(0, 2.734 + 0.109 * cos(a), -1.384 + 0.066 * sin(a)) for a in np.linspace(pi / 2, 1.69 * pi, 9)]
    m.pipe(curve, 0.018, IRON, 5, ref=X)


def cap(m):
    ring(m, 4.448, 0.902, 0.137, 0.947, DARK, top=True, bottom=True)
    ring(m, 4.562, 0.976, 0.109, 0.976, CUT, top=True, bottom=True)
    # Return each course under its lower lip. Slightly concave eaves like
    # the grain store roofs, with the same seam carried round the back.
    tiles = palette("b24324")

    def point(i):
        t = i / 6
        return 1.019 - 0.855 * t, 4.651 + 0.916 * t - 0.277 * t * (1 - t)

    for i in range(6):
        lo, y = point(i)
        hi, v = point(i + 1)
        lip = 0.042
        ring(m, y, lo, lip, lo, "8a351e", bottom=True)
        for j in range(SIDES):
            a, b = (j - 0.5) * tau / SIDES, (j + 0.5) * tau / SIDES
            p, q = V(sin(a), 0, cos(a)), V(sin(b), 0, cos(b))
            c = tiles[(i * 5 + j * 3 + j // 4) % len(tiles)]
            m.face(
                [Y * (y + lip) + k * lo for k in (p, q)] + [Y * v + k * hi for k in (q, p)],
                [tint(c, 1.122)] * 2 + [tint(c, 0.846)] * 2,
                Y,
            )
    ring(m, 5.537, 0.2, 0.078, 0.18, OAK, top=True, bottom=True)
    m.lathe(V(0, 5.598, 0), [(0.139, 0), (0.138, 0.048), (0.105, 0.11), (0.043, 0.157)], 9, GOLD)
    m.cylinder((0, 4.755, 0.63), (0, 4.755, 1.217), 0.12, IRON, 10, caps=(False, True))
    for z in (1.048, 1.145):
        m.cylinder((0, 4.755, z), (0, 4.755, z + 0.057), 0.157, HONEY, 10)


def sail():
    """Turn the cloth around each batten. The stripes are part of the linen."""
    m = Mesh()
    for a, b, c in (
        (0.206, 0.404, OAK),
        (0.404, 0.48, IRON),
        (0.48, 0.565, OAK),
        (0.565, 0.641, IRON),
        (0.641, 3.301, OAK),
        (3.301, 3.377, HONEY),
        (3.377, 3.4, OAK),
    ):
        m.box(((a + b) * 0.5, 0, 0), (b - a, 0.12, 0.08), c, skip="x" if b == 3.4 else "xX")
    m.box((2.05, -0.95, 0.05), (2.6, 0.04, 0.05), CUT)
    for i in range(5):
        x = 0.85 + i * 0.6
        m.box((x, -0.489, 0.041), (0.04, 0.93, 0.055), CUT)
        disc(m, x, -0.025, 0.073, 0.023, GOLD, 6, 0.051)
    # Stitch a shallow curve between the two spars. Both sides are painted.
    runs = [
        (0.84, LINEN),
        (1.45, "edd7ab"),
        (2.05, LINEN),
        (2.65, "f1dbad"),
        (2.843, "b73724"),
        (2.927, "ffc760"),
        (3.046, "ba4227"),
        (3.132, LINEN),
        (3.262, None),
    ]
    profile = [(-0.048, 0.032), (-0.495, 0.021), (-0.949, 0.033)]
    for (a, c), (b, _) in pairwise(runs):
        for (y, z), (v, w) in pairwise(profile):
            pts = [V(a, y, z), V(b, y, z), V(b, v, w), V(a, v, w)]
            m.face(pts, [tint(c, 0.957)] * 2 + [c] * 2, Z)
            m.face(pts, tint(c, 0.941), -Z)
    return m


def canvas():
    m = MovingBuilding("Sails turning", ao=0.119)
    tower(m)
    cap(m)
    m.joint(len(m.faces), "Sail axle", AXLE, [(2 * i, 0, 0, -90 * i) for i in range(5)])
    cloth = sail()
    for i in range(4):
        m.put(cloth, AXLE, rot(90 * i - degrees(0.32), Z))
    boss = Mesh()
    boss.lathe(O, [(0.161, -0.157), (0.243, -0.081), (0.251, 0.051), (0.214, 0.114)], 12, CUT, axis=Z)
    disc(boss, 0, 0, 0.135, 0.205, INK, 12, 0.037)
    disc(boss, 0, 0, 0.151, 0.139, GOLD, 12, 0.028)
    disc(boss, 0, 0, 0.17013, 0.086, OAK, 8, 0.026)
    for a in range(0, 360, 45):
        p = rot(a, Z) @ X * 0.172
        stud(boss, p[0], p[1], 0.149, 0.019)
    m.put(boss, AXLE)
    return m


def build(key, state):
    return canvas()

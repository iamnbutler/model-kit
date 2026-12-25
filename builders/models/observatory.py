"""The observatory on its original offset axis.

The drum has eight sides. Twelve radial bays above it share a pane, a
corbel, a star pennant and one standing seam on the copper dome.
"""

from itertools import pairwise
from math import cos, pi, sin, tau

import numpy as np
from mesh import Mesh, O, Paint, V, X, Y, Z, rot, tint, uvbox
from streets import MovingBuilding, round_door
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    LIGHT,
    OAK,
    RED,
    TEAL,
    disc,
    elevation,
    panel,
    window,
)

MODELS = ("tw-copper-dome-observatory",)
ORIGIN = V(0, 0, -0.10367623329162612)
PIVOT = ORIGIN + Y * 8.346999988675117
BLUE = "263c67"
MIDNIGHT = "1b2039"
REACH = 2.13
CAP = 9.348156


def states(key):
    return ("near", "distant")


def star(m, x, y, z, r):
    # Four points with a single raised centre and alternating bright edges.
    def point(i):
        a = i * pi / 4
        return V(x, y, z) + V(0.833 * cos(a), sin(a), 0) * r * (0.316 if i % 2 else 1)

    for i in range(8):
        m.face([point(i), point(i + 1), V(x, y, z + 0.024)], GOLD if i % 2 else LIGHT, Z)


def stone():
    """Paint each block once for the eight wall panels."""
    p = Paint(272, 176)
    shades = ("cf9f79", "d4ae85", "be896a", "e0b991", "bd8f74", "e1b78b", "b9835c")
    p.fill((13, 10, 260, 165), "895d48")
    for j in range(4):
        for i in range(5):
            x = 15 + 61 * i - 30 * (j % 2)
            y = 12 + 38 * j
            c = shades[(i * 3 + j * 4 + j // 2) % len(shades)]
            p.fill((x, y, x + 59, y + 36), c)
            p.fill((x, y, x + 59, y + 2), tint(c, 1.133))
            p.fill((x, y + 32, x + 59, y + 36), tint(c, 0.859))
    return p


def band(m, reach, y, h, n, c):
    m.cylinder(Y * y, Y * (y + h), reach / cos(pi / n), c, n, phase=pi / n)


def nest(m, x, y, colour, far):
    """A little bird box with a perch and a folded gable cap."""
    panel(m, x, y + 0.286, 0.435, 0.484, 0.588, 0.469, colour)
    panel(m, x, y - 0.021, 0.53, 0.606, 0.078, 0.566, OAK)
    if not far:
        m.beam((x, y - 0.308, -0.03), (x, y - 0.058, 0.342), 0.095, 0.102, CUT, X)
    # Close the little gable under both bargeboards.
    gable = [V(x - 0.242, y + 0.566, 0.443), V(x, y + 0.785, 0.443), V(x + 0.242, y + 0.566, 0.443)]
    m.face(gable, CUT, Z)
    for a, b in pairwise(gable):
        m.face([a, b, b - 0.458 * Z, a - 0.458 * Z], CUT, Y)
    m.face([gable[0], gable[2], V(x + 0.242, y + 0.566, 0.42), V(x - 0.242, y + 0.566, 0.42)], OAK, -Y)
    for s in BOTH:
        a = V(x, y + 0.827, 0.537)
        b = V(x + 0.339 * s, y + 0.558, 0.537)
        depth = 0.551 * Z
        m.face([a, b, b - depth, a - depth], BLUE, Y)
        m.face([a - Y * 0.068, b - Y * 0.068, b - Y * 0.068 - depth, a - Y * 0.068 - depth], MIDNIGHT, -Y)
        m.face([a, b, b - Y * 0.068, a - Y * 0.068], MIDNIGHT, Z)
        m.face([b, b - depth, b - depth - Y * 0.068, b - Y * 0.068], MIDNIGHT, X * s)
    disc(m, x, y + 0.369, 0.449, 0.109, MIDNIGHT, 9, 0.033)
    disc(m, x, y + 0.188, 0.582, 0.037, GOLD, 6, 0.168)


def base(m, far):
    r = REACH / cos(pi / 8)
    # Give each wall the full running bond. The dark ring closes the base.
    for j in range(8):
        turn = rot(45 * j)
        m.plane(
            turn @ Z * REACH + Y * 0.608,
            2 * r * sin(pi / 8),
            1.216,
            "ffffff",
            turn @ Z,
            turn @ X,
            uvbox(15, 12, 244, 152),
        )
    m.lathe(O, [(r, 1.216), (r, 3.455)], 8, "ecc685", phase=pi / 8, caps=(False, True))
    for y, h, d, col in [
        (0, 0.116, 0.034, DARK),
        (1.138, 0.146, 0.069, CUT),
        (3.053, 0.129, 0.087, OAK),
        (3.337, 0.135, 0.11, DARK),
    ]:
        band(m, REACH + d, y, h, 8, col)
    for i in range(8):
        turn = rot(i * 45 + 22.5)
        m.box(turn @ Z * r + Y * 2.319, (0.168, 2.288, 0.169), OAK, R=turn)
        if not far:
            m.box(turn @ Z * r + Y * 3.214, (0.216, 0.278, 0.207), CUT, R=turn)
        wall = Mesh()
        if i == 0:
            # Keep the projecting sill and add the missing risers at the street.
            for j in range(4):
                reach = 0.5 - 0.076 * j
                w = 1.67 - j * 0.031
                foot = 0.1735 * j
                # Stop the first riser at the edge of the octagonal toe.
                inset = 0.034 if not j else -0.02
                wall.box(
                    (0, foot + 0.069, (reach + inset - 0.009) / 2),
                    (w - 0.02, 0.138, reach - inset - 0.009),
                    "a88465",
                    skip="z",
                )
                panel(wall, 0, foot + 0.15575, reach, w, 0.0355, reach + 0.018, "d3ae83")
            round_door(wall, 0, 0.694, 1.219, 2.848, BLUE, far, frame=OAK)
            star(wall, 0, 1.433, 0.155, 0.173)
        elif i in (1, 7):
            s = 1 if i == 1 else -1
            nest(wall, -s * 0.392, 1.591, TEAL, far)
            nest(wall, s * 0.392, 2.028, "bc5930", far)
        else:
            window(wall, 0, 2.149, 1.036, 1.323, TEAL, far, "ffd478")
        elevation(m, wall, 45 * i, REACH)
    m.lathe(O, [(2.306, 3.435), (2.422647, 3.491), (2.422647, 3.572), (2.32, 3.672), (2.32, 3.745)], 24, OAK)
    band(m, 2.358, 3.576, 0.082, 24, HONEY)


def gallery(m, far):
    n = 12
    a = pi / n
    # The luminous windows are the walls of the lantern, all the way around.
    m.lathe(O, [(1.76 / cos(a), 3.689, "cc733b"), (1.76 / cos(a), 5.476, "ffec9a")], n, LIGHT, phase=a, caps=False)
    for j in range(n):
        turn = rot(30 * j)
        bay = Mesh()
        for y, h, d in [(4.107, 0.127, 1.819), (4.981, 0.055, 1.792)]:
            panel(bay, 0, y, d, 0.979, h, 0.113, OAK)
        if not far:
            panel(bay, 0, 4.712, 1.781, 0.041, 1.158, 0.069, CUT)
        bay.box((0.471, 4.58, 1.758), (0.135, 1.839, 0.142), DARK, R=rot(15))
        bay.beam((0.474, 4.851, 1.76), (0.581, 5.474, 2.164), 0.097, 0.134, OAK, X)
        bay.box((0, 4.267, 2.138), (1.142, 0.104, 0.099), OAK, skip="xX")
        bay.box((0.574, 4.027, 2.137), (0.101, 0.605, 0.138), CUT, R=rot(15), skip="y")
        if not far:
            bay.lathe(V(0.574, 4.299, 2.137), [(0.058, 0), (0.088, 0.069), (0, 0.18)], 6, GOLD, caps=False)
        # Fold double-faced cloth over the rail. Hang the point clear below it.
        corner = [
            V(x, y, z)
            for x, y, z in [
                (-0.402, 4.278, 2.172),
                (0.402, 4.278, 2.172),
                (0.402, 4.252, 2.201),
                (-0.402, 4.252, 2.201),
            ]
        ]
        bay.face(corner, TEAL, Y)
        bay.face(corner, INK, -Y)
        pts = [V(-0.402, 4.252, 2.201), V(0.402, 4.252, 2.201), V(0, 3.773, 2.201)]
        bay.face(pts, TEAL, Z)
        bay.face(pts, INK, -Z)
        star(bay, 0, 4.096, 2.213, 0.123)
        m.put(bay, R=turn)
    m.lathe(O, [(2.154, 5.403), (2.222, 5.499), (2.222, 5.564)], 24, BLUE)


def dome(m, far):
    """One shell. Each rib is a fold between two sheets of copper.

    The dark opening behind the telescope is integral to the shell, bounded
    by the two adjacent brass seams. Never stack a second roof over it.
    """
    profile = [
        (2.338, 5.605),
        (2.147, 5.818),
        (2.078, 6.098),
        (1.99, 6.379),
        (1.842, 6.654),
        (1.657, 6.908),
        (1.412, 7.109),
        (1.137, 7.265),
        (0.805, 7.366),
        (0.488, 7.516),
        (0.278, 7.779),
    ]
    if far:
        profile = [profile[i] for i in (0, 1, 3, 5, 7, 8, 9, 10)]
    plates = ("24776d", "338677", "328e80", "267f78", "247870", "39887a", "297c75")
    marks = [(0, 1.019), (1, 1), (15, 1), (29, 1), (30, 1.019)]
    if far:
        marks = marks[:2] + marks[-2:]
    for sector in range(12):
        for k, ((a, r1), (b, r2)) in enumerate(pairwise(marks)):
            u = rot(30 * sector + a) @ Z * r1
            v = rot(30 * sector + b) @ Z * r2
            seam = k in (0, len(marks) - 2)
            # The brass rim shares the eave vertices on every facet.
            rim = [p * profile[0][0] + Y * 5.605 for p in (u, v)]
            bottom = [p - Y * 0.062 for p in rim]
            m.face([*bottom, *reversed(rim)], GOLD, u + v)
            m.face([*bottom, v * 2.102 + Y * 5.543, u * 2.102 + Y * 5.543], HONEY, -Y)
            for j, ((r, y), (s, h)) in enumerate(pairwise(profile)):
                c = plates[(k * 4 + sector * 3 + j // 2) % len(plates)]
                if seam:
                    c = "8bc39d" if not k else "489880"
                if sector == 1 and j > 0 and h <= 7.516:
                    c = GOLD if seam else MIDNIGHT
                elif j == 0 and not seam:
                    c = "256961"
                m.face(
                    [r * u + y * Y, r * v + y * Y, s * v + h * Y, s * u + h * Y],
                    [tint(c, 0.914)] * 2 + [tint(c, 1.056)] * 2,
                    u + v,
                )
        if sector != 1:
            emblem = Mesh()
            star(emblem, 0, 0, 0, 0.142 if sector % 2 else 0.096)
            turn = rot(15 + 30 * sector)
            m.put(emblem, turn @ Z * (2.076 if far else 2.139) + Y * 5.961, turn @ rot(-15, X))
    band(m, 0.331, 7.729, 0.124, 16, HONEY)
    m.lathe(Y * 7.818, [(0.244, 0), (0.166, 0.115), (0.108, 0.322)], 9, GOLD)


def telescope(m, far):
    """Flared brass sleeve and a recessed lens, pointing 45 degrees east."""
    p = rot(45) @ V(0, 6.25, 1.344)
    axis = rot(45) @ rot(-43, X) @ Z
    rings = [
        (0.352, 0, HONEY),
        (0.392, 0.341),
        (0.414, 0.365, GOLD),
        (0.414, 0.453),
        (0.331, 0.483, HONEY),
        (0.305, 1.017),
        (0.369, 1.063, OAK),
        (0.37, 1.153),
        (0.416, 1.188, GOLD),
        (0.423, 1.425),
        (0.341, 1.425),
        (0.339, 1.367, MIDNIGHT),
    ]
    if far:
        rings = [rings[i] for i in (0, 2, 3, 4, 6, 8, 9, 10, 11)]
    n = 10 if far else 14
    m.lathe(p, rings, n, "cf8335", axis=axis, caps=False)
    m.cylinder(p + axis * 1.301, p + axis * 1.385, 0.333, "235679", n, caps=(False, True))
    if not far:
        patch = Mesh()
        patch.face([V(-0.211, 0.087, 0), V(-0.092, 0.224, 0), V(0.03, 0.204, 0), V(-0.102, 0.077, 0)], "a4f0e0", Z)
        m.put(patch, p + axis * 1.397, rot(45) @ rot(-43, X))


def crescent(m, far):
    # The two arcs meet at sharp tips. Keep the sky between them and the star.
    y0 = CAP - 0.352
    steps = 8 if far else 14
    angles = [51, 69] + list(np.linspace(90, 270, steps + 1)) + [291, 309]

    def arc(a):
        q = a * pi / 180
        p = V(0.352 * cos(q), y0 + 0.352 * sin(q), 0.034)
        if a in (51, 309):
            return p, p
        # Trace the inner circle between the same endpoints as the outer one.
        u = 0.352 * cos(51 * pi / 180) - 0.112
        v = 0.352 * sin(51 * pi / 180)
        first = np.arctan2(v, u)
        inner = first + (a - 51) * (tau - 2 * first) / 258
        return p, V(0.112, y0, 0.034) + np.hypot(u, v) * V(cos(inner), sin(inner), 0)

    for a, b in pairwise(angles):
        p, u = arc(a)
        q, v = arc(b)
        edges = [p, q] + ([] if b == 309 else [v]) + ([] if a == 51 else [u])
        depth = 0.068 * Z
        m.face(edges, GOLD, Z)
        m.face([pt - depth for pt in edges], GOLD, -Z)
        m.face([p, q, q - depth, p - depth], LIGHT, V(q[1] - p[1], p[0] - q[0], 0))
        m.face([u, v, v - depth, u - depth], HONEY, V(u[1] - v[1], v[0] - u[0], 0))
    m.cylinder((0.134, y0 + 0.075, 0), (0.134, y0 + 0.306, 0), 0.008, GOLD, 5, caps=False)
    for s in BOTH:
        flash = Mesh()
        star(flash, s * 0.134, y0, 0, 0.131)
        m.put(flash, R=rot(90 - 90 * s))


def orrery(m, far):
    # A tilted hoop about the needle. Keep the original planet colours,
    # right-handed turn and timing of every eighth of a revolution.
    m.cylinder(ORIGIN + Y * 8.11, ORIGIN + Y * 8.671, 0.039, HONEY, 8)
    keys = [(i * tau / (8 * 0.39), 45 * i, 0, 0) for i in range(9)]
    m.joint(len(m.faces), "Orbit", PIVOT, keys)
    n = 16 if far else 24
    path = [PIVOT + V(0.661 * cos(a), 0.137 * sin(a), 0.562 * sin(a)) for a in np.arange(n) * tau / n]
    m.pipe(path, 0.024, GOLD, 4, ref=Y, closed=True, smooth=False)
    for x, r, c in [(-0.661, 0.101, RED), (0.661, 0.157, TEAL), (0, 0.192, GOLD)]:
        shape = (
            [(0, -r), (r, 0), (0, r)]
            if far
            else [(0, -r), (0.843 * r, -0.578 * r), (r, 0), (0.843 * r, 0.578 * r), (0, r)]
        )
        m.lathe(PIVOT + X * x, shape, 6 if far else 8, c)


def build(key, state):
    far = state == "distant"
    m = MovingBuilding("Orbit", ao=0.122, paint=stone())
    structure = Mesh()
    for part in [base, gallery, dome, telescope, crescent]:
        part(structure, far)
    m.put(structure, ORIGIN)
    orrery(m, far)
    return m

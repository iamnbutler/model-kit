"""Beckford street furniture and rowing skiff. All measurements in metres.

python builders/models/beck_furniture.py -o _work/beckford-props [beck-tree-seat ...]
The output folders accept the gallery's WebP previews directly.
"""

import argparse
import json
import math
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import itertools

from beck_fountain import fountain
from mesh import Mesh, O, Paint, V, X, Y, Z, blend, mix, rot, tint, unit, uvbox
from smalltype import caps
from thimblewick import BOTH

IRON, RIM, DARK = "233a39", "507570", "20272c"
BRASS, GOLD, GILT = "a16734", "df9c46", "f6c363"
OAK, BUTT, HONEY = "98512b", "673625", "b8753d"
CREAM, PALE = "ffe1a3", "fff2cf"
MOSS, CORAL, RED = "236756", "d54534", "932e29"


def spike(m, pos, r, c=GOLD, axis=Y, n=8):
    m.lathe(
        pos,
        [(r, 0), (0.83 * r, 0.46 * r), (0.41 * r, 0.77 * r), (0, 0.88 * r)],
        n,
        c,
        axis=axis,
        caps=False,
    )


def curl(m, at, radius, start, sweep, thickness, c=IRON, fine=True):
    """A tapering smith's scroll in the XY plane."""
    count = max(9, int(abs(sweep) * 4)) if fine else 12
    path = []
    for i in range(count + 1):
        t = i / count
        angle = start + sweep * t
        path.append(at + V(cos(angle), sin(angle), 0) * radius * (1 - 0.78 * t))
    m.pipe(path, np.linspace(thickness, 0.63 * thickness, len(path)), c, 6 if fine else 4, ref=Z)
    if not fine:
        return path[0]
    m.cylinder(path[-1] - Z * thickness, path[-1] + Z * thickness, 1.18 * thickness, c)
    spike(m, path[-1] + Z * thickness, thickness * 0.73, BRASS, Z)
    return path[0]


def post(m, tall=False):
    """A fluted casting with a square plinth and a collar of pressed leaves."""
    r = 0.156 if tall else 0.115
    h = 0.98 if tall else 0.61
    m.box((0, 0.033, 0), (r * 2.3, 0.066, r * 2.3), DARK, b=0.035)
    for i in BOTH:
        for j in BOTH:
            spike(m, V(i * r * 0.83, 0.066, j * r * 0.83), 0.017, BRASS, n=6)
    m.lathe(
        O,
        [
            (1.07 * r, 0.066, DARK),
            (r, 0.10, IRON),
            (r, 0.128, RIM),
            (0.89 * r, 0.14, IRON),
            (0.76 * r, 0.205, IRON),
            (0.72 * r, h - 0.06, IRON),
            (0.84 * r, h - 0.025, RIM),
            (0.86 * r, h, IRON),
            (0.82 * r, h + 0.022, IRON),
            (0.68 * r, h + 0.038, BRASS),
            (0.68 * r, h + 0.053, GOLD),
            (0.81 * r, h + 0.06, IRON),
            (0.81 * r, h + 0.08, RIM),
            (0.57 * r, h + 0.109, IRON),
        ],
        12,
        IRON,
        caps=(False, True),
    )
    for i in range(12):
        a = i * tau / 12
        d = X * cos(a) + Z * sin(a)
        t = Z * cos(a) - X * sin(a)
        lo = d * (0.76 * r) + Y * 0.203
        hi = d * (0.737 * r) + Y * (h - 0.052)
        m.pipe([lo, lo + Y * 0.041, hi - Y * 0.04, hi], [0, 0.012, 0.009, 0], "315450", 5, ref=t)
        if i % 2 == 0:
            tip = d * (0.76 * r) + Y * (h - 0.132)
            foot = d * (0.847 * r) + Y * (h - 0.022)
            mid = 0.44 * tip + 0.56 * foot
            for k in BOTH:
                m.face([tip, mid + k * 0.021 * t, foot, mid + 0.012 * d], [RIM, IRON, RIM, RIM], d)


def bollard():
    m = Mesh(ao=0.075, metal=0.23, rough=0.56)
    post(m)
    m.lathe(
        (0, 0.719, 0),
        [
            (0.06, 0),
            (0.086, 0.012),
            (0.098, 0.041),
            (0.091, 0.047, BRASS),
            (0.083, 0.057, GOLD),
            (0.063, 0.092),
            (0.033, 0.107),
            (0.011, 0.12),
            (0.0, 0.137),
        ],
        12,
        IRON,
        caps=False,
    )
    for j in range(12):
        a = j * tau / 12
        spike(m, V(0.088 * cos(a), 0.051 + 0.719, 0.088 * sin(a)), 0.007, GILT, V(cos(a), 0.28, sin(a)))
    return m


def lantern(lit=True):
    """Four graduated panes in a folded copper roof, with a fork at the foot."""
    m = Mesh(ao=0.09, rough=0.56)
    post(m, True)
    m.lathe(
        O,
        [
            (0.087, 1.089, IRON),
            (0.075, 1.135, RIM),
            (0.066, 1.158, IRON),
            (0.049, 2.444, IRON),
            (0.082, 2.479),
            (0.083, 2.49, RIM),
            (0.079, 2.526, IRON),
            (0.057, 2.55, BRASS),
            (0.058, 2.574, GOLD),
            (0.092, 2.594, RIM),
            (0.09, 2.621, IRON),
            (0.066, 2.646),
        ],
        12,
        IRON,
        caps=False,
    )
    m.cylinder((-0.48, 2.352, 0), (0.48, 2.352, 0), 0.027, IRON, 10)
    for k in BOTH:
        m.cylinder((k * 0.466, 2.352, 0), (k * 0.491, 2.352, 0), 0.04, BRASS, 8)
        spike(m, V(k * 0.485, 2.352, 0), 0.04, BRASS, X * k)
        m.cylinder((k * 0.402, 2.352, 0), (k * 0.438, 2.352, 0), 0.04, RIM)
        shoe = Mesh()
        anchor = curl(shoe, V(0.230, 2.238, 0), 0.114, pi / 2, -tau * 1.13, 0.014)
        shoe.beam((0.036, 2.008, 0), anchor, 0.026, 0.028, IRON, Z)
        m.put(shoe, R=rot(90 - 90 * k))
    # Square lamp with tapered, amber glass and a lighter centre on each face.
    m.box((0, 2.681, 0), (0.31, 0.077, 0.31), DARK, b=0.026)
    m.box((0, 2.727, 0), (0.355, 0.035, 0.355), IRON, b=0.016)
    m.box((0, 3.308, 0), (0.625, 0.048, 0.625), RIM, b=0.025)
    m.box((0, 3.358, 0), (0.678, 0.063, 0.678), IRON, b=0.036)
    m.box((0, 3.384, 0), (0.706, 0.022, 0.706), BRASS, b=0.022)
    glass = ("ff9e27", "fff6ac", "ffc443") if lit else ("547682", "afc9c0", "658293")
    for i in range(4):
        pane = Mesh()

        def point(s, t):
            z = 0.16 + 0.127 * t
            return V(s * z, 2.735 + 0.562 * t, z)

        for t0, t1, c0, c1 in ((0, 0.41, glass[0], glass[1]), (0.41, 1, glass[1], glass[2])):
            for k in BOTH:
                pane.face(
                    [point(k, t0), point(0, t0), point(0, t1), point(k, t1)],
                    [tint(c0, 0.86), c0, c1, tint(c1, 0.9)],
                    Z,
                )
        pane.cylinder(point(1, 0), point(1, 1), 0.024, IRON, 7)
        pane.pipe(
            [
                point(s, t) + 0.009 * Z
                for s, t in (
                    (-1, 0.67),
                    (-0.72, 0.88),
                    (-0.46, 0.9),
                    (-0.29, 0.946),
                    (0, 0.893),
                    (0.29, 0.946),
                    (0.46, 0.9),
                    (0.72, 0.88),
                    (1, 0.67),
                )
            ],
            0.009,
            BRASS,
            5,
            ref=Z,
        )
        spike(pane, point(0, 0.887) + 0.007 * Z, 0.023, GOLD, Z)
        for j in (-1, 0, 1):
            spike(pane, V(j * 0.207, 3.355, 0.339), 0.016, BRASS, Z, n=6)
        m.put(pane, R=rot(i * 90))
    # The cap is a square truncated pyramid with folded ribs.
    m.lathe(
        (0, 3.395, 0),
        [(0.48, 0, IRON), (0.351, 0.048, "39564d"), (0.146, 0.202, IRON)],
        4,
        IRON,
        phase=pi / 4,
        caps=(False, True),
    )
    for j in BOTH:
        for k in BOTH:
            m.pipe(
                [V(j * a, y, k * a) for a, y in ((0.336, 3.395), (0.248, 3.443), (0.099, 3.596))],
                0.014,
                RIM,
                6,
            )
    m.lathe(
        O,
        [
            (0.092, 3.597),
            (0.095, 3.659),
            (0.133, 3.686, RIM),
            (0.059, 3.746),
            (0.047, 3.761, BRASS),
            (0.062, 3.821, GOLD),
            (0.016, 3.883, GILT),
            (0, 3.913, BRASS),
        ],
        10,
        IRON,
        caps=False,
    )
    return m


def tree_seat(half=False):
    """Radial oak staves on eight forged legs. A 1.8 m opening clears roots."""
    m = Mesh(ao=0.14)
    count = 4 if half else 8
    pitch = pi / 4

    def wedge(radius, height, width, thick, c, lean=0):
        seg = Mesh()

        # Two arcs with matching mitres, leaving just a sliver for drainage.
        def point(k, side, top):
            r = radius + side * width / 2 + lean * top * thick / 2
            return V(k * (r * math.tan(pi / 8) - 0.006), height + top * thick / 2, r)

        for a in BOTH:
            p, q, r, s = [point(k, a, j) for k, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            seg.face([p, q, r, s], [tint(c, 0.84), tint(c, 0.90), c, c], Z * a)
            seg.face(
                [point(k, j, a) for k, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))],
                [c, tint(c, 0.935), c, tint(c, 1.08)],
                Y * a,
            )
            seg.face(
                [point(a, k, j) for k, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], tint(c, 0.75), X * a
            )
        return seg

    for i in range(count):
        angle = (i - (count - 1) / 2) * 45
        orient = rot(angle)
        seg = Mesh()
        for j in range(5):
            r = 1.055 + 0.105 * j
            seg.put(wedge(r, 0.436, 0.097, 0.061, tint(HONEY, 1 - 0.044 * ((i + 2 * j) % 4))))
            for k in BOTH:
                foot = V(k * r * math.tan(pitch / 2) * 0.929, 0.465, r)
                seg.cylinder(foot, foot + 0.008 * Y, (0.013, 0), BRASS, 5, caps=False)
        for j in range(3):
            h = 0.594 + j * 0.14
            r = 1.021 - (h - 0.44) * 0.176
            seg.put(wedge(r, h, 0.047, 0.125, tint(OAK, 1 + 0.095 * ((i + j) % 3)), -0.176))
        seg.put(wedge(0.93, 0.982, 0.087, 0.055, HONEY, -0.176))
        seg.put(wedge(1.418, 0.352, 0.046, 0.109, IRON))
        seg.put(wedge(1.074, 0.352, 0.046, 0.109, IRON))
        m.put(seg, R=orient)
    leg = Mesh()
    for r in (1.112, 1.551):
        leg.box((0, 0.025, r), (0.124, 0.05, 0.124), IRON, b=0.024)
        leg.lathe(
            V(0, 0.05, r),
            [
                (0.047, 0),
                (0.048, 0.034, RIM),
                (0.029, 0.061, IRON),
                (0.024, 0.222),
                (0.043, 0.262),
                (0.044, 0.319, RIM),
            ],
            8,
            IRON,
            caps=False,
        )
    leg.box((0, 0.38, 1.333), (0.087, 0.054, 0.543), IRON, b=0.009)
    leg.beam((0, 0.372, 1.118), (0, 1.012, 0.973), 0.06, 0.061, IRON, X)
    for k in BOTH:
        piece = Mesh()
        a = curl(piece, V(0.151, 0.283, 0), 0.094, pi / 2, -tau * 1.08, 0.013, fine=False)
        piece.beam((0.027, 0.128, 0), a, 0.024, 0.021, IRON, Z)
        leg.put(piece, at=(0, 0, 1.3315 - k * 0.221), R=rot(-90 * k))
    for j in range(3):
        h = 0.594 + j * 0.14
        spike(leg, V(0, h, 1.144 - (h - 0.372) * 0.145 / 0.64), 0.018, BRASS, Z, n=5)
    for i in range(count + int(half)):
        m.put(leg, R=rot((i - count / 2) * 45))
    return m


def chalk_art(design):
    """Letter and illustrate the two faces by hand on one slate."""
    p = Paint(384, 512)
    p.grad((18, 18, 378, 507), "24413d", "172525")
    rng = np.random.default_rng(76)
    for _ in range(310):
        x, y = rng.uniform(22, 365), rng.uniform(22, 506)
        c = tint(blend("24413d", "172525", y / 510), rng.uniform(0.88, 1.14))
        p.line([(x, y), (min(x + rng.uniform(1, 35), 372), y + rng.random())], c, rng.random() * 2)
    if design == "plain":
        return p
    aqua = "9bd7c8"
    peach = "ffa26f"

    def label(words, y, h, w, c=PALE, **opts):
        caps(p, words, (198, y), h, c, width=w, **opts)

    p.line([(64, 67), (48, 67), (48, 100)], CREAM, 2.3)
    p.line([(332, 67), (348, 67), (348, 100)], CREAM, 2.3)
    for j in BOTH:
        x = 198 + j * 99
        p.line([(x, 431), (x + 44 * j, 431), (x + 44 * j, 401)], aqua, 2)
        for y in (77, 429):
            x = 198 + j * 127
            p.oval((x - 3, y - 3, x + 3, y + 3), peach)

    def waves(y):
        for dx in (-63, 0, 63):
            p.line([(198 + dx + t, y + 4.5 * cos(t * pi / 31)) for t in range(-31, 32, 2)], aqua, 3)

    if design == "clock":
        label("CLOCK", 109, 52, 218, CREAM, serif=True, bold=1.26)
        # A watch with a winding crown and the time from the shop clock.
        p.oval((183, 157, 213, 186), peach)
        p.oval((188, 162, 208, 181), IRON)
        p.line([(198, 178), (198, 197)], peach, 9)
        for r, colour in ((75, peach), (68, DARK), (63, CREAM), (60, IRON)):
            p.oval((198 - r, 252 - r, 198 + r, 252 + r), colour)
        for i in range(12):
            t = i * tau / 12
            p.line(
                [(198 + k * sin(t), 252 - k * cos(t)) for k in (54, 39 if i % 3 == 0 else 46)], PALE, 4
            )
        p.line([(171, 233), (198, 252), (233, 232)], PALE, 6)
        p.oval((191, 245, 205, 259), peach)
        for side in BOTH:
            for j in range(3):
                x = 198 + side * (87 + j)
                y = 226 + j * 24
                p.line([(x, y), (x + side * (35 - j * 7), y - 8)], aqua, 4)
        label("REPAIRS", 372, 46, 244, aqua, serif=True, bold=1.32)
        label("WATCHES TOO", 416, 20, 183, PALE)
    elif design == "tailor":
        label("FINE", 87, 29, 137, peach, tracking=2.7)
        label("TAILORING", 146, 43, 264, CREAM, serif=True, bold=1.28)
        # A fitted waistcoat with lapels, pearl buttons and gilt welt pockets.
        outline = [
            (0, 309),
            (36, 334),
            (82, 318),
            (70, 275),
            (76, 248),
            (61, 236),
            (57, 196),
            (32, 186),
            (0, 248),
        ]
        for s in BOTH:

            def half(points, side=s):
                return [(198 + side * x, y) for x, y in points]

            p.poly(half(outline), aqua)
            p.line(half(outline), PALE, 3)
            p.poly(half([(0, 246), (33, 186), (42, 211), (32, 214), (39, 222), (0, 263)]), CREAM)
            p.line(half([(27, 285), (54, 280)]), DARK, 7)
            p.line(half([(27, 283), (54, 278)]), CREAM, 3)
        p.line([(198, 255), (198, 309)], IRON, 3)
        for y in (261, 281, 301):
            p.oval((189, y - 5, 199, y + 5), DARK)
            p.oval((190, y - 4, 197, y + 3), CREAM)
        label("ALTERATIONS", 381, 31, 259, PALE)
        label("AND REPAIRS", 416, 22, 187, peach)
    elif design == "supper":
        label("RIVER", 89, 31, 152, aqua, tracking=3.4)
        label("SUPPER", 155, 62, 258, CREAM, serif=True, bold=1.38)
        # A curled trout with a copper belly, little adipose fin and a forked tail.
        fish = [
            (66, 260),
            (88, 239),
            (142, 221),
            (197, 223),
            (251, 241),
            (279, 255),
            (324, 229),
            (311, 261),
            (321, 293),
            (276, 268),
            (229, 288),
            (172, 296),
            (107, 283),
            (87, 270),
            (69, 270),
            (79, 263),
        ]
        p.poly([(140, 227), (177, 201), (206, 206), (196, 232)], peach)
        p.poly([(212, 285), (227, 304), (254, 277)], peach)
        p.poly([(245, 245), (262, 232), (267, 251)], peach)
        p.poly(fish, aqua)
        p.poly(
            [(99, 271), (138, 273), (189, 277), (252, 271), (218, 288), (171, 294), (121, 282)], CREAM
        )
        p.line(fish + fish[:1], PALE, 3)
        p.line([(120, 233), (125, 251), (115, 270)], IRON, 4)
        p.oval((89, 243, 104, 258), DARK)
        p.oval((95, 245, 99, 249), PALE)
        p.line([(127, 264), (157, 255), (145, 272), (129, 267)], IRON, 3)
        for x, y in ((139, 239), (154, 246), (177, 235), (199, 241), (211, 255), (235, 259), (183, 260)):
            p.oval((x - 3, y - 3, x + 3, y + 3), IRON)
        label("FRESH TROUT", 353, 33, 262, PALE, slant=0.7)
        label("LEMON CAKE", 397, 25, 203, peach)
    else:
        label("ROW", 89, 30, 115, peach, tracking=3)
        label("BOATS", 153, 54, 226, CREAM, serif=True, bold=1.3)
        for k in BOTH:
            p.line([(198 + k * 86, 299), (198 - k * 94, 204)], PALE, 6.5)
            p.poly([(198 + k * u, v) for u, v in ((40, 280), (49, 259), (101, 284), (91, 309))], peach)
            p.line([(198 + k * 83, 276), (198 + k * 71, 297)], CREAM, 7)
        waves(319)
        label("FOR HIRE", 369, 40, 234, aqua, bold=1.24)
        label("BY THE HOUR", 416, 20, 174, PALE)
    waves(454)
    return p


def board(design="supper"):
    """Two hinged oak frames, chalk ledges and folding brass stays."""
    m = Mesh(ao=0.083, paint=chalk_art(design))
    angle = 14
    side = Mesh()
    # Local Y is along a leg. Bevel the feet against the ground after tilting.
    for k in BOTH:
        x = k * 0.306
        for sign in BOTH:
            side.box(
                (x + sign * 0.0165, 0.562, 0),
                (0.033, 1.084, 0.058),
                HONEY if sign == k else OAK,
                skip="x" if sign == 1 else "X",
            )
        side.box((x, 0.025, 0), (0.078, 0.055, 0.07), BUTT, b=0.006)
        for y in (0.21, 0.263, 1.038, 1.081):
            spike(side, V(x, y, 0.028), 0.011, GOLD, Z, n=6)
    side.box((0, 0.231, 0), (0.546, 0.092, 0.049), OAK)
    side.box((0, 1.054, 0), (0.546, 0.101, 0.049), HONEY)
    # Both slate and frame have a back face for views through the open sides.
    side.box(
        (0, 0.641, 0),
        (0.546, 0.729, 0.028),
        "ffffff",
        uvs={"Z": uvbox(25, 28, 346, 470)},
        tones={"z": "263833", "X": DARK, "x": DARK, "Y": DARK, "y": DARK},
    )
    side.box((0, 0.284, 0.024), (0.546, 0.021, 0.018), HONEY)
    side.box((0, 0.997, 0.024), (0.546, 0.021, 0.018), OAK)
    side.box((0, 0.223, 0.056), (0.597, 0.032, 0.079), HONEY, b=0.013)
    side.box((0, 0.229, 0.096), (0.597, 0.035, 0.012), BUTT)
    if design != "plain":
        side.cylinder((0.121, 0.249, 0.079), (0.231, 0.249, 0.079), 0.011, PALE, 7)
    lift = 0.0025 * cos(math.radians(angle)) + 0.035 * sin(math.radians(angle))
    spread = 0.038 + 1.104 * sin(math.radians(angle))
    for k in BOTH:
        m.put(side, at=(0, lift, k * spread), R=rot(90 - 90 * k) @ rot(-angle, X))
        m.cylinder((k * 0.253, 1.082, 0), (k * 0.345, 1.082, 0), 0.032, DARK, 10)
        spike(m, V(0.345 * k, 1.082, 0), 0.017, BRASS, X * k)
        for s in BOTH:
            m.beam(
                (k * (0.352 + s * 0.005), 0.482, s * 0.190),
                (k * (0.352 + s * 0.005), 0.448, -s * 0.02),
                0.009,
                0.029,
                BRASS,
                X,
            )
            m.cylinder((0.319 * k, 0.482, s * 0.19), (0.369 * k, 0.482, s * 0.19), 0.014, BRASS, 8)
        spike(m, V(k * 0.36, 0.452, 0), 0.017, GOLD, X * k)
    return m


def skiff(trim="hire"):
    """A lapstrake hull, with a wineglass stern and a fine, upswept stem.

    The plank seams follow the flare at each station. Successive courses
    overlap at the lower edge so the facets catch light at the waterline.
    """
    m = Mesh(ao=0.14, rough=0.56)
    # Station X, half-breadth at the gunwale, bottom Y, gunwale Y.
    stations = np.array(
        [
            (-2.13, 0.295, -0.022, 0.357),
            (-1.86, 0.419, -0.083, 0.325),
            (-1.52, 0.52, -0.139, 0.297),
            (-1.11, 0.6, -0.172, 0.283),
            (-0.6, 0.643, -0.189, 0.268),
            (0, 0.653, -0.195, 0.263),
            (0.48, 0.629, -0.185, 0.274),
            (0.95, 0.553, -0.157, 0.294),
            (1.36, 0.425, -0.11, 0.322),
            (1.72, 0.27, -0.039, 0.366),
            (2.04, 0.082, 0.054, 0.432),
            (2.145, 0.014, 0.10, 0.47),
        ]
    )
    navy = "1c4858"
    seam = "283841"
    cream = "ffe0ae"

    def at(x, t, k=1, extra=0):
        w, b, h = [np.interp(x, stations[:, 0], v) for v in stations.T[1:]]
        width = np.interp(t, [0, 0.19, 0.38, 0.62, 1], [0.42, 0.657, 0.812, 0.927, 1])
        return V(x, b + (h - b) * t, k * (w * width + extra))

    xs = stations[:, 0]

    def strip(a, b, c, side):
        for i in range(len(a) - 1):
            m.face((a[i], a[i + 1], b[i + 1], b[i]), c, side)

    for k in BOTH:
        floor = [at(x, 0, k) for x in xs]
        strip(floor, [p * V(1, 1, 0) for p in floor], "16303c", -Y)
        strip([p + 0.032 * Y for p in floor], [p * V(1, 1, 0) + 0.032 * Y for p in floor], OAK, Y)
        # The outer lap edges are individual ledges.
        last = floor
        for j, c in enumerate(("21566b", "2b6e7e", "398091", "417f89", navy, cream)):
            low = [at(x, j / 6, k, 0.012 if j else 0.0) for x in xs]
            top = [at(x, (j + 1) / 6, k) for x in xs]
            if j:
                strip(last, low, seam, -Y)
            strip(low, top, [tint(c, 0.86), tint(c, 0.86), c, c], k * Z)
            last = top
        for j in range(4):
            a = [
                at(x, j / 4, k, -0.026 if x < 2.1 else -0.004) + Y * (0.032 if j == 0 else 0) for x in xs
            ]
            b = [at(x, (j + 1) / 4, k, -0.026 if x < 2.1 else -0.004) for x in xs]
            strip(a, b, tint(HONEY, 0.81 + j * 0.045), -k * Z)
        # Rounded oak gunwales, inlaid rubbing strakes.
        rail = [at(x, 1, k, -0.008) for x in xs]
        m.pipe(rail, 0.034, OAK, 8, ref=Y, smooth=False)
        m.pipe([at(x, 0.81, k, 0.009) for x in xs], 0.014, BRASS, 6, ref=Y)
        m.pipe([at(x, 0.925, k, 0.001) for x in xs], 0.009, RED, 5, ref=Y)
        m.pipe([at(x, 0.68, k, -0.036) for x in xs[1:-1]], 0.021, BUTT, 6, ref=Y)
        for x in xs[1:-2]:
            m.pipe(
                [at(x, u, k, -0.033) + Y * (0.03 if not u else 0) for u in (0, 0.25, 0.5, 0.75, 1)],
                0.018,
                BUTT,
                5,
                ref=X,
            )
        for x in (-0.4, 1.06):
            seat = at(x, 1, k, -0.014)
            m.cylinder(seat, seat + 0.104 * Y, 0.016, BRASS, 7)
            m.pipe(
                [
                    seat + V(0.07 * cos(a), 0.126 + 0.07 * sin(a), 0)
                    for a in np.linspace(0.19, -pi - 0.19, 9)
                ],
                0.012,
                GOLD,
                6,
                ref=Z,
            )
    # Keel, stem and transom.
    m.pipe(
        [V(x, y, 0) for x, _, y, _ in stations] + [V(2.16, 0.46, 0), V(2.134, 0.537, 0)],
        0.037,
        BUTT,
        7,
        ref=Z,
    )
    for x in (-2.13, 2.145):
        sign = np.sign(x)
        for j in range(6):
            b = at(x, j / 6)
            a = at(x, (j + 1) / 6)
            m.face([b, a, a * V(1, 1, -1), b * V(1, 1, -1)], tint(OAK, 0.83 + j * 0.043), X * sign)
            offset = -sign * 0.026 * X
            m.face([p + offset for p in (b, a, a * V(1, 1, -1), b * V(1, 1, -1))], BUTT, -X * sign)
        r = at(x, 1)
        m.cylinder(r, r * V(1, 1, -1), 0.033, HONEY, 8)
    x = -2.134
    m.box((x, 0.218, 0), (0.025, 0.113, 0.486), navy, b=0.009)
    for k in BOTH:
        spike(m, V(x - 0.012, 0.218, k * 0.198), 0.02, GOLD, -X)
    m.box((x - 0.02, 0.218, 0), (0.022, 0.056, 0.056), GOLD, R=rot(45, X))
    # Floorboards share the same section cuts so they do not overlap at bends.
    for j in range(-2, 3):
        c = tint(HONEY, 1 - 0.05 * (j % 3))
        # The two wing boards stop short where the clinker hull narrows.
        limit = 1.141 if abs(j) == 2 else 1.36
        base = [at(min(limit, x), 0, 0) + V(0, 0.065, j * 0.106) for x in xs[2:9]]
        if not j:
            for p in base[1::2]:
                m.box(p - 0.02 * Y, (0.055, 0.038, 0.506), BUTT)

        def row(edge, upper, base=base):
            return [p + V(0, 0.0145 * upper, edge * 0.0505) for p in base]

        for k in BOTH:
            strip(row(k, -1), row(k, 1), c, k * Z)
            strip(row(-1, k), row(1, k), c, k * Y)
            m.face(
                [row(a, b)[0 if k < 0 else -1] for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))],
                BUTT,
                k * X,
            )
    for x in (-1.655, -0.764, 0.642, 1.5):
        for k in BOTH:
            p = at(x, 0.65, k, -0.061)
            m.beam(p - Y * 0.008, p * V(1, 1, 0.46) - Y * 0.20, 0.044, 0.057, BUTT, X)
        for j in range(-1, 2):
            p = at(x + j * 0.086, 0.676, 1, -0.026)
            m.box((p[0], at(x, 0.676)[1], 0), (0.082, 0.038, p[2] * 2), tint(HONEY, 1 - 0.068 * abs(j)))
    # Foredeck and a small brass mooring eye.
    rim = [at(x, 0.987, 1, -0.011) for x in xs[-3:]]
    strip(rim, [p * V(1, 1, -1) for p in rim], HONEY, Y)
    m.cylinder(rim[0], rim[0] * V(1, 1, -1), 0.025, BUTT, 7)
    m.pipe(
        [V(1.9 + 0.059 * cos(a), 0.404 + 0.062 * sin(a), 0) for a in np.linspace(-0.31, pi + 0.31, 11)],
        0.012,
        GOLD,
        6,
        ref=Z,
    )
    if trim == "hire":
        for k in BOTH:
            oar = Mesh()
            oar.lathe(
                O,
                [
                    (0.023, -1.45),
                    (0.02, -1.235),
                    (0.033, -1.214),
                    (0.031, -0.54),
                    (0.043, -0.52, BUTT),
                    (0.043, -0.38, BUTT),
                    (0.03, -0.37, HONEY),
                    (0.023, 0.60),
                    (0.028, 0.885),
                ],
                8,
                HONEY,
                axis=X,
            )
            # Flattened, spoon-shaped blade with a painted tip.
            past = None
            for x, w, d, c in (
                (0.82, 0.026, 0.024, OAK),
                (1.06, 0.074, 0.027, HONEY),
                (1.257, 0.095, 0.023, cream),
                (1.30, 0.095, 0.023, navy),
                (1.4, 0.088, 0.014, navy),
                (1.435, 0.073, 0.011, navy),
            ):
                ring = [V(x, d * sin(a), w * cos(a)) for a in np.arange(8) * tau / 8]
                if past:
                    for j in range(8):
                        oar.face(
                            [past[j - 1], past[j], ring[j], ring[j - 1]],
                            c,
                            ring[j - 1] + ring[j] - X * x * 2,
                        )
                else:
                    oar.face(ring, OAK, -X)
                past = ring
            oar.face(ring, navy, X)
            m.put(oar, at=(-0.04, 0.177, k * 0.163), R=rot(-k * 3) @ rot(0.15, Z))
    return m


def urn(state="planted"):
    """Ribbed salt-glaze jardinière, zonal geraniums and trailing ivy."""
    far = state.endswith("-distant")
    bloom = state.startswith("planted")
    m = Mesh(ao=0.09, both=far)
    blue, glint, foot = "25777a", "62af9f", "194358"
    rim = [
        (0.188, 0, foot),
        (0.198, 0.037, blue),
        (0.153, 0.076, foot),
        (0.147, 0.104),
        (0.217, 0.16, blue),
        (0.287, 0.29),
        (0.292, 0.366),
        (0.276, 0.413, glint),
        (0.263, 0.428),
        (0.263, 0.452, foot),
        (0.308, 0.468),
        (0.314, 0.492, glint),
        (0.307, 0.523, blue),
        (0.262, 0.526),
        (0.248, 0.51, glint),
        (0.255, 0.47, blue),
    ]
    inner = [(0.25, 0.382, foot), (0.222, 0.254, blue), (0.141, 0.133, foot)]
    if far:
        rim = [rim[i] for i in (0, 1, 3, 5, 7, 11, 13, 15)]
    m.lathe(O, rim + ([] if bloom else inner), 10 if far else 20, blue, caps=(True, not bloom))
    for i in range(0 if far else 20):
        a = (i + 0.5) * tau / 20
        d = V(cos(a), 0, sin(a))
        # Raised, drop-shaped flutes follow the curve of the throwing.
        m.pipe(
            [
                d * r + Y * y
                for r, y in ((0.19, 0.14), (0.215, 0.16), (0.282, 0.29), (0.288, 0.366), (0.27, 0.413))
            ],
            [0, 0.013, 0.024, 0.022, 0],
            ["1c555e", blue, blue, "43978e", glint],
            5,
            ref=Y,
        )
        spike(m, d * 0.305 + Y * 0.493, 0.015, CREAM if i % 2 else GILT, d, n=5)
    if not bloom:
        return m
    m.lathe(O, [(0.262, 0.466), (0.234, 0.488), (0.11, 0.508)], 18, "493126", caps=(False, True))

    def leaf(base, tip, d, w, c, ivy=False):
        # Closed folded leaves for the low view from the pavement.
        across = unit(np.cross(tip - base, d))
        normal = unit(np.cross(across, tip - base))
        center = mix(base, tip, 0.53) + normal * w * 0.37
        if far:
            for s in BOTH:
                m.face((base, center + s * across * w, tip), tint(c, 1 + s * 0.09), normal)
            return
        for s in BOTH:
            outside = [base]
            if ivy:
                outside.extend(
                    [mix(base, tip, 0.24) + s * w * across, mix(base, tip, 0.43) + s * w * 0.58 * across]
                )
            else:
                outside.extend(
                    [mix(base, tip, 0.12) + s * w * 0.72 * across, mix(base, tip, 0.48) + s * w * across]
                )
            outside.extend([mix(base, tip, 0.70) + s * w * 0.78 * across, tip])
            for a, b in itertools.pairwise(outside):
                m.face((a, b, center), [c, tint(c, 1.11), tint(c, 1 + 0.16 * s)], normal)
                m.face((a, b, center - normal * 0.012), tint(c, 0.72), -normal)

    for k in range(3):
        a = k * tau / 3 + 1
        path = [
            V(
                (0.142 + 0.209 * min(1, i / 3)) * sin(a + 0.35 * sin(i)),
                0.482 + 0.132 * sin(min(i / 5, 1) * pi) - 0.070 * max(0, i - 5),
                (0.142 + 0.209 * min(1, i / 3)) * cos(a + 0.35 * sin(i)),
            )
            for i in range(9 + k)
        ]
        m.pipe(path, np.linspace(0.013, 0.005, len(path)), "47672d", 4, ref=X)
        for i, p in enumerate(path[3:]):
            f = a + (-1) ** i * 0.98
            leaf(
                p,
                p + V(0.114 * sin(f), -0.088, 0.114 * cos(f)),
                V(sin(a), 0.27, cos(a)),
                0.066,
                ("3c7035", "728932", "739f40")[i % 3],
                True,
            )
    for j in range(16):
        a = 2.399963 * j
        d = V(cos(a), 0, sin(a))
        p = 0.107 * d + 0.496 * Y
        c = p + (0.11 + 0.013 * cos(a * 3)) * d + Y * (0.111 + 0.064 * sin(3.1 * j))
        m.cylinder(p, c, 0.011, "3f6433", 4)
        leaf(
            c,
            c + 0.17 * d + Y * (0.118 * sin(5 * a) + 0.026),
            Y,
            0.086,
            ("325235", "48742b", "637c34", "2f683e")[j % 4],
        )
    for j in range(7):
        a = j * tau / 7
        d = V(cos(a), 0, sin(a))
        b = 0.083 * d + 0.474 * Y
        head = (0.204 + 0.048 * cos(a * 2)) * d + Y * (0.791 + 0.072 * cos(a * 3))
        m.pipe([b, 0.112 * d + Y * 0.651, head], (0.014, 0.011, 0.007), "4d702f", 5)
        if far:
            # Keep all seven heads in silhouette, one folded cup per umbel.
            m.lathe(
                head,
                [(0, -0.021), (0.101, 0.034), (0.08, 0.075, CORAL), (0, 0.054, "ec6e4c")],
                6,
                RED,
                axis=unit(Y + d * 0.405),
                caps=False,
            )
            continue
        # Each umbel has five florets tilted out from the top of the stem.
        for l in range(5):
            b = a + l * tau / 5
            n = unit(V(cos(b), 1.12, sin(b)) + 0.48 * d)
            center = head + 0.054 * n
            color = ("c72b33", "e33932", "a61930", "ec5538", "d7182b")[(j + 2 * l) % 5]
            m.lathe(
                center,
                [
                    (0, -0.067, RED),
                    (0.052, -0.002, color),
                    (0.044, 0.033, blend(color, "ffbc86", 0.22)),
                    (0.021, 0.028, CORAL),
                    (0, 0.021, "ffcf6d"),
                ],
                6,
                color,
                axis=n,
                caps=False,
            )
    return m


def fish_sign():
    """Two carved faces and a soldered hanging frame. The wall lies at Z=0."""
    m = Mesh(ao=0.095)
    # Work in the XY plane before turning the bracket out from the shop.
    h = Mesh()
    h.box((0.027, 0, 0), (0.054, 0.667, 0.124), IRON, b=0.021)
    for k in BOTH:
        spike(h, V(0.054, k * 0.281, 0), 0.026, BRASS, X)
    h.box((0.663, 0, 0), (1.242, 0.046, 0.041), DARK, b=0.01)
    h.lathe(
        V(1.263, 0, 0),
        [
            (0.026, 0),
            (0.044, 0.019, BRASS),
            (0.031, 0.057, GOLD),
            (0.012, 0.101, BRASS),
            (0, 0.122, GOLD),
        ],
        8,
        GOLD,
        axis=X,
        caps=False,
    )
    curl(h, V(0.313, 0.240, 0), 0.24, -pi / 2, tau * 1.18, 0.02)
    curl(h, V(0.967, 0.143, 0), 0.143, -pi / 2, tau * 1.25, 0.016)
    h.pipe(
        [
            (0.051, 0.214, 0),
            (0.163, 0.351, 0),
            (0.274, 0.413, 0),
            (0.422, 0.418, 0),
            (0.566, 0.357, 0),
            (0.746, 0.182, 0),
            (0.834, 0.134, 0),
        ],
        0.016,
        IRON,
        6,
        ref=Z,
    )
    h.beam((0.028, -0.227, 0), (0.285, 0, 0), 0.03, 0.036, IRON, Z)
    for x in (0.392, 1.01):
        h.cylinder((x, 0, 0), (x, -0.251, 0), 0.014, IRON, 7)
        h.pipe(
            [V(x + 0.037 * cos(a), -0.064 + 0.044 * sin(a), 0) for a in np.arange(12) * tau / 12],
            0.008,
            BRASS,
            5,
            ref=Z,
            closed=True,
        )
        h.box((x, -0.247, 0), (0.06, 0.096, 0.08), BRASS)
    # Shaped boards with an ogee foot and a double gold rule.
    outline = [
        (0, 0.292),
        (0.095, 0.256),
        (0.369, 0.246),
        (0.409, 0.193),
        (0.467, 0.172),
        (0.483, -0.139),
        (0.407, -0.172),
        (0.38, -0.219),
        (0.159, -0.241),
        (0.098, -0.276),
        (0, -0.307),
    ]
    rim = [
        V(0.702 + s * x, -0.496 + y, 0)
        for s in BOTH
        for x, y in (outline if s < 0 else outline[::-1])[:-1]
    ]
    for k in BOTH:
        center = V(0.702, -0.496, 0.031 * k)
        outer = [p + Z * 0.031 * k for p in rim]
        border = [center + (p - center) * 0.923 + 0.01 * k * Z for p in outer]
        for i, p in enumerate(outer):
            h.face((p, outer[i - 1], center), "173e46", Z * k)
            if k == 1:
                h.face(
                    (p, outer[i - 1], outer[i - 1] - Z * 0.062, p - Z * 0.062),
                    BUTT,
                    np.cross(p - outer[i - 1], Z),
                )
        h.pipe(outer, 0.021, BRASS, 6, ref=Z, closed=True)
        h.pipe(border, 0.009, GOLD, 5, ref=Z, closed=True)
        for x in (0.392, 1.01):
            spike(h, V(x, -0.307, 0.03 * k), 0.017, GILT, k * Z, 6)
        # Gilt fish in relief. Fins, tail and dots stand proud of the paint.
        body = [
            (-0.334, 0.012),
            (-0.249, 0.074),
            (-0.135, 0.108),
            (-0.027, 0.1),
            (0.084, 0.067),
            (0.186, 0.012),
            (0.264, 0.038),
            (0.324, 0.081),
            (0.295, 0.011),
            (0.336, -0.071),
            (0.246, -0.042),
            (0.175, -0.019),
            (0.061, -0.074),
            (-0.068, -0.101),
            (-0.167, -0.086),
            (-0.257, -0.053),
            (-0.315, -0.014),
        ]

        def plate(points, z, k=k):
            c = V(0.702, -0.496, k * z)
            edge = [c + V(x, y, 0) for x, y in points]
            for i, p in enumerate(edge):
                h.face(
                    [p, edge[i - 1], edge[i - 1] - Z * k * (z - 0.028), p - Z * k * (z - 0.028)],
                    BRASS,
                    np.cross(Z, p - edge[i - 1]),
                )
            return edge

        edge = plate(body, 0.067)
        for i, p in enumerate(edge):
            mid = V(0.702 + (-0.065 if i <= 5 or i >= 12 else 0.224), -0.493, k * 0.092)
            h.face((p, edge[i - 1], mid), [GOLD, GOLD, CREAM], k * Z)
            if i in (6, 12):
                h.face(
                    (edge[i - 1], V(0.637, -0.493, k * 0.092), V(0.926, -0.493, k * 0.092)), GILT, k * Z
                )
        for shape in (
            [(-0.18, 0.08), (-0.07, 0.166), (0.037, 0.143), (0.012, 0.074)],
            [(0.021, -0.058), (0.097, -0.13), (0.142, -0.041)],
        ):
            h.face(plate(shape, 0.052), CORAL, k * Z)
        spike(h, V(0.46, -0.473, 0.076 * k), 0.023, DARK, k * Z)
        for x, y in ((0.584, 0.008), (0.636, 0.049), (0.681, -0.01), (0.756, 0.011)):
            h.cylinder((x, -0.496 + y, 0.064 * k), (x, -0.496 + y, 0.091 * k), 0.011, BRASS, 7)
            spike(h, V(x, -0.496 + y, 0.089 * k), 0.012, GOLD, k * Z, 6)
    m.put(h, R=rot(-90))
    return m


def entries():
    # Alternate states share the same origin. Each tuple contains key, caption,
    # detail for the picker and the argument to the corresponding mesh function.
    yield (
        "kingfisher-fountain",
        "Kingfisher fountain",
        "Garden",
        fountain,
        "An enamel kingfisher perches above two brass taps. The lower trough gives dogs a drink.",
        "fountain drinking water kingfisher basin dog trough bird iron town garden",
        {
            "Origin": "Centre of the stone base at pavement level",
            "Bowls": "Main basin on +Z, low trough on −Z",
        },
        (32, 19),
        [
            ("running", "Running", "Water falls into both bowls, sending out rings.", True),
            ("dry", "Dry", "Two empty bowls with bronze drains.", False),
        ],
    )
    yield (
        "acorn-post",
        "Acorn street bollard",
        "Hardware",
        bollard,
        "A fluted cast-iron post with a brass collar and a little acorn finial.",
        "bollard post iron street footpath barrier acorn brass pavement",
        {"Origin": "Centre of the square base at pavement level"},
        (26, 13),
        [],
    )
    yield (
        "gas-standard",
        "Scrollwork street lamp",
        "Lighting",
        lantern,
        "Four panes sit beneath a folded cap. Two iron scrolls brace the ladder bar.",
        "gas lamp light post lantern street victorian iron amber night",
        {"Origin": "Centre of the foot at pavement level", "Bar": "Runs along X"},
        (32, 10),
        [
            ("lit", "Amber", "Warm amber glass with a pale centre.", True),
            ("unlit", "Unlit", "Cool blue panes for daylight.", False),
        ],
    )
    yield (
        "tree-seat",
        "Octagonal tree seat",
        "Furniture",
        tree_seat,
        "An oak seat winds around the trunk on eight pairs of scroll feet.",
        "bench tree park circular round public square oak seat garden",
        {
            "Origin": "Ground at the centre of the trunk",
            "Opening": "Allow up to 1.75 m across at backrest height",
        },
        (19, 31),
        [
            ("ring", "Full circle", "Eight sections with mitred corners.", False),
            ("half", "Half circle", "Four sections on the +Z side, with both ends supported.", True),
        ],
    )
    yield (
        "slate-board",
        "Quayside chalkboard",
        "Signs & decor",
        board,
        "A hinged pair of oak frames with a chalk ledge, brass stays and hand lettering on both sides.",
        "chalkboard sandwich board sign menu supper inn fish pub boat hire a-frame clock repairs tailor shop",
        {"Origin": "On the ground between the feet", "Faces": "Readable from both +Z and −Z"},
        (24, 12),
        [
            ("supper", "River supper", "A hand-drawn trout above the inn’s menu.", "supper"),
            ("hire", "Boats for hire", "Crossed oars mark the boat hire stand.", "hire"),
            ("plain", "Blank", "Two clean slates for a new message.", "plain"),
            ("clock", "Clock repairs", "A pocket watch set to ten past ten.", "clock"),
            (
                "tailor",
                "Fine tailoring",
                "A waistcoat above an offer of alterations and repairs.",
                "tailor",
            ),
        ],
    )
    yield (
        "skiff",
        "Kingfisher rowing skiff",
        "Transport",
        skiff,
        "A clinker-built pleasure boat with blue strakes, a slim gold rubbing rail and varnished thwarts.",
        "river boat rowing skiff oar clinker rowboat blue boatyard punt",
        {"Origin": "Waterline at midships", "Bow": "Toward +X", "Berth": "Allow 4.6 m by 1.5 m"},
        (23, 25),
        [
            ("hire", "With oars", "A pair of ash oars with blue tips rest across the thwarts.", "hire"),
            ("bare", "Bare boat", "The same hull with the oars ashore.", "bare"),
        ],
    )
    yield (
        "flower-urn",
        "Geranium street planter",
        "Garden",
        urn,
        "Scarlet geranium heads and trailing ivy spill over a fluted pot with a turquoise glaze.",
        "planter garden pot flower geranium red street ivy doorstep urn ceramic",
        {"Origin": "Centre of the foot at ground level"},
        (34, 22),
        [
            ("planted", "In bloom", "Red geraniums and three ivy trails.", "planted"),
            ("empty", "Empty", "A glazed vessel ready to plant.", "empty"),
            (
                "planted-distant",
                "In bloom · distant",
                "The same geraniums with simple flower heads.",
                "planted-distant",
            ),
            (
                "empty-distant",
                "Empty · distant",
                "A simple glazed bowl without the fluting.",
                "empty-distant",
            ),
        ],
    )
    yield (
        "trout-sign",
        "Gilt trout hanging sign",
        "Signs & decor",
        fish_sign,
        "A carved trout on both faces of a cut board, hung from a scrolled iron bracket.",
        "trout fish sign hanging wall pub inn brass gold bracket shop iron river",
        {
            "Origin": "Wall at the centre of the mounting plate",
            "Projection": "Out along +Z",
            "Faces": "Along the street on ±X",
        },
        (-66, 9),
        [],
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("ids", nargs="*")
    args = ap.parse_args()
    items = {"beck-" + e[0]: e[1:] for e in entries()}
    unknown = set(args.ids) - items.keys()
    if unknown:
        ap.error("unknown model ID " + ", ".join(sorted(unknown)))
    for key in args.ids or items:
        name, cat, build, description, tags, placement, angles, states = items[key]
        dest = args.output / key
        dest.mkdir(parents=True, exist_ok=False)
        row = {
            "id": key,
            "name": name,
            "category": cat,
            "kind": "model",
            "origin": "original",
            "scale": "Metres, Y up.",
            "createdFor": "Model Kit",
            "credit": "Model Kit workshop",
            "source": "Model Kit workshop",
            "license": "CC0-1.0",
            "provenance": "Original work by Codex for Model Kit. Editable in builders/models/beck_furniture.py.",
            "description": description,
            "tags": ["beckford", *tags.split(), "low-poly", "stylized"],
            "placement": placement,
            "preview": dict(zip(("azimuth", "elevation"), angles)),
        }
        if states:
            row.update(
                defaultState=states[0][0],
                states=[{"id": s, "name": n, "description": d} for s, n, d, _ in states],
            )
        if build is urn:
            for source in row["states"][:2]:
                source["lods"] = [source["id"] + "-distant"]
        for i, (state, _, _, arg) in enumerate(states or [(None, None, None, None)]):
            mesh = build() if arg is None else build(arg)
            target = dest / ("states/" + state + ".glb" if i else "model.glb")
            target.parent.mkdir(exist_ok=True)
            data = mesh.glb(name, clip_name="Water rings") if build is fountain else mesh.glb(name)
            target.write_bytes(data)
            span = np.vstack([f[0] for f in mesh.faces])
            print(
                key,
                state or "",
                sum(len(f[0]) - 2 for f in mesh.faces),
                len(data),
                span.min(0).round(4),
                span.max(0).round(4),
            )
        (dest / "metadata.json").write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

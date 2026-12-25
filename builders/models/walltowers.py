"""Defensive towers, centred on World Kit wall joints. Walks run along X.

python builders/models/walltowers.py -o _work/walltowers
Caps use the same ground datum as their hosts. Positive Z is the town side.
"""

import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from mesh import Mesh, V, X, Y, Z, rot, tint
from shapely.geometry import Polygon, box
from streets import palette, pitched
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    IRON,
    LIME,
    OAK,
    RED,
    TEAL,
    disc,
    elevation,
    flowerbox,
    lantern,
    panel,
    window,
)
from towerworks import lozenge, parapet
from watchtowers import (
    FOOT,
    SHADE,
    SLATES,
    TRIM,
    cone,
    course,
    export,
    finial,
    merlons,
    portal,
    shaft,
    slit,
)

WALL = "bcaa99"
PLUM = "76615f"


def walk(m, r, n, offset, y, height, turn=False, tall=False):
    """Split the upper storey around the walk. Continue the tunnel through a turn."""
    h = height
    t = pi / n
    shape = Polygon(
        [(r * sin(t + 2 * t * i) / cos(t), r * cos(t + 2 * t * i) / cos(t)) for i in range(n)]
    )
    lo, hi = (0.54, 2.668) if tall else (0.398, 1.51)
    a, b = lo - offset, hi - offset
    path = box(-5, a, 5, b) if not turn else box(-5, a, -a, b).union(box(-b, a, -a, 5))
    course(m, y - 0.158, 0.158, r + 0.045, SHADE, n)
    for section in shape.difference(path).geoms:
        # GEOS returns exterior rings clockwise in plan. Point toward the free side.
        for (x, z), (xx, zz) in pairwise(section.exterior.coords):
            p, q = V(x, y, z), V(xx, y, zz)
            u = V(z - zz, 0, xx - x)
            if section.exterior.is_ccw:
                u = -u
            count = max(1, round(h / 0.437))
            width = max(1, round(((xx - x) ** 2 + (zz - z) ** 2) ** 0.5 / 0.91))
            for j in range(count):
                k = width + j % 2
                for i in range(k):
                    v = (q - p) / k
                    w = Y * h / count
                    o = p + i * v + j * w
                    c = tint(WALL, [0.921, 0.984, 1.037, 1][(i + 2 * j) % 4])
                    m.face([o, o + v, o + v + w, o + w], [tint(c, 0.946), tint(c, 0.946), c, c], u)
                    m.face(
                        [
                            o + u * 0.002,
                            o + v + u * 0.002,
                            o + v + w * 0.043 + u * 0.002,
                            o + w * 0.043 + u * 0.002,
                        ],
                        SHADE,
                        u,
                    )
    course(m, y + h, 0.133, r + 0.062, FOOT, n)


def badge(f, y):
    for size, z, c in [(0.331, 0.081, PLUM), (0.274, 0.112, GOLD), (0.229, 0.138, RED)]:
        points = [
            V(x * size, y + t * size, z)
            for x, t in [(-1, 1), (1, 1), (0.94, -0.34), (0, -1.29), (-0.94, -0.34)]
        ]
        f.face(points, c, Z)
        for a, b in pairwise(points + points[:1]):
            f.face([a, b, b - 0.056 * Z, a - 0.056 * Z], c, V(b[1] - a[1], a[0] - b[0], 0) * -1)
    panel(f, 0, y, 0.161, 0.064, 0.399, 0.039, GOLD)
    panel(f, 0, y + 0.046, 0.169, 0.326, 0.059, 0.034, GOLD)


def banner(f, y):
    f.cylinder((-0.524, y, 0.168), (0.524, y, 0.168), 0.047, CUT, 8)
    for s in BOTH:
        panel(f, s * 0.427, y, 0.193, 0.091, 0.119, 0.217, IRON)
        disc(f, s * 0.427, y, 0.225, 0.057, GOLD, 7)
    for z, w, h, c in [(0.17, 0.373, 1.149, GOLD), (0.182, 0.327, 1.076, "a02637")]:
        f.face(
            [V(x * w, y + v * h, z) for x, v in ((-1, 0), (1, 0), (1, -0.734), (0, -1), (-1, -0.734))],
            c,
            Z,
        )
    lozenge(f, y - 0.445, 0.199, 0.279)


def blockhouse(drum=False, turn=False, tall=False):
    m = Mesh()
    r = 2.3 if drum else (2 if turn else 2.225) if tall else 1.78
    z = (0.75 if turn else 0.4) if drum else (1.5 if turn else 1.06) if tall else 0.6
    n = 12 if drum else 4
    y = 9.35 if tall else 4.2
    deck = 12.8 if tall else 7.44 if drum else 6.416
    course(m, 0, 0.335, r + 0.344 if drum else r + 0.125, PLUM, n)
    course(m, 0.335, 0.713, r + (0.344 if drum else 0.125), SHADE, n, r)
    shaft(m, r, 1.048, y - 0.153, n, WALL)
    walk(m, r, n, z, y, 2.28 if tall else 2.008, turn, tall)
    if tall or drum:
        shaft(m, r, y + (2.41 if tall else 2.14), deck, n, WALL)
    if tall:
        course(m, 4.268, 0.197, r + 0.092, TRIM, n)
    course(m, deck - 0.098, 0.184, r + 0.111, TRIM, n)
    parapet(m, deck + 0.079, r + 0.09, 0.31, n, 0.411, SHADE)
    merlons(
        m, r + 0.085, deck + 0.389, 1 if drum else 4, n, 0.376, 0.426 if not (tall or drum) else 0.581
    )
    for i in range(n):
        f = Mesh()
        angle = i * 360 / n
        # The diagonal door looks into the yard on return towers.
        if (not turn and i != 0) or (turn and (i not in (n - 1, n - 2) if drum else i not in (0, 3))):
            slit(f, 0, 2.326, 1.109)
        if i == 2 and not drum:
            for s in BOTH:
                slit(f, s * 0.963, 2.312, 0.713)
        if i == n // 2 or (turn and i == n // 4):
            badge(f, y + 1.13)
        if i == 0 and not turn:
            banner(f, y + 1.751)
        if tall:
            slit(f, 0, 6.664, 1.336)
            if i == 2 or (i == 0 and not turn):
                for s in BOTH:
                    slit(f, s * 1.061, 10.639, 0.954)
        elevation(m, f, angle, r)
    f = Mesh()
    portal(f, 0.544, 0.197, CUT)
    panel(f, 0, 0.68, 0.016, 1.464, 1.36, 0.468, SHADE)
    f.cylinder((0, 1.489, -0.66), (0, 1.489, 0.023), 0.736, SHADE, 14)
    lantern(f, 0.98, 2.035, False)
    panel(f, 0.98, 2.225, 0.011, 0.119, 0.348, 0.697, OAK)
    reach = r + (0.349 if drum else 0.148)
    if turn:
        reach = r * (1.13 if drum else 1.52)
        if tall:
            panel(f, 0, 0.859, -0.014, 1.45, 1.718, 1.227, SHADE)
            f.cylinder((0, 1.471, -1.165), (0, 1.471, -0.037), 0.728, SHADE, 14)
            panel(f, 0.98, 2.225, -0.615, 0.119, 0.348, 0.821, OAK)

    elevation(m, f, -45 if turn else 0, reach)
    return Mesh().put(m, V(-z if turn else 0, 0, z))


def room(gable):
    m = Mesh()
    for s in BOTH:
        for j in range(4):
            x = (j - 1.5) * 0.931
            m.box((x, 7.381, s * 1.878), (0.216, 0.211, 0.556), OAK)
            m.box((s * 1.878, 7.381, x), (0.557, 0.211, 0.216), OAK)
    m.box((0, 7.528, 0), (4.25, 0.204, 4.25), DARK)
    if gable:
        pitched(
            m,
            4.054,
            4.054,
            4.754,
            [(2.403 * (1 - i / 8), 10.338 + i * 0.267) for i in range(9)],
            SLATES,
            LIME,
            True,
            bottom=7.604,
        )
    else:
        m.box((0, 8.975, 0), (4.054, 2.78, 4.054), LIME)
        cone(m, 2.341, 10.435, 2.437, 4, 8, SLATES, True)
        finial(m, 12.76, 0.764)
    for i in range(4):
        f = Mesh()
        for x in (-1.926, -0.719, 0.719, 1.926):
            panel(f, x, 8.988, 0.099, 0.151, 2.733, 0.136, OAK)
        for y in (7.713, 8.438, 10.198):
            panel(f, 0, y, 0.108, 4.054, 0.148, 0.146, CUT)
        window(f, 0, 9.305, 1.193, 1.326, TEAL if not i % 2 else None)
        if not i % 2:
            flowerbox(f, 0, 8.425, 1.281, True)
        for s in BOTH:
            f.beam((s * 1.847, 8.49, 0.06), (s * 0.789, 10.191, 0.06), 0.117, 0.14, OAK, Z)
        if gable and i % 2:
            panel(f, 0, 11.19, 0.111, 0.157, 2.037, 0.167, OAK)
            panel(f, 0, 11.223, 0.928, 0.18, 0.174, 1.01, CUT)
            f.beam((0, 10.455, 0.131), (0, 11.179, 0.758), 0.119, 0.119, OAK, X)
            f.cylinder((0, 11.012, 0.83), (0, 11.357, 0.83), 0.063, IRON, 7)
        elevation(m, f, i * 90, 2.027)
    return Mesh().put(m, 0.6 * Z)


def spike():
    m = Mesh()
    course(m, 6.5, 1.03, 1.41, SHADE)
    cone(m, 2.019, 7.576, 5.886, 4, 16, SLATES, True)
    finial(m, 13.33, 1.47)
    # Timber lucarne on the field slope, returned into the slate.
    f = Mesh()
    pitched(
        f,
        0.922,
        0.807,
        1.009,
        [(0.59, 9.389), (0.295, 9.621), (0, 9.853)],
        palette("745262"),
        LIME,
        bottom=8.261,
    )
    m.put(f, V(0, 0, -1.493), rot(180))
    d = Mesh()
    window(d, 0, 8.858, 0.531, 0.757)
    m.put(d, -Z * 1.912, rot(180))
    return Mesh().put(m, 0.6 * Z)


def conical(turn):
    m = Mesh()
    course(m, 7.526, 1.186, 1.768, SHADE, 12)
    cone(m, 2.514, 8.749, 4.576, 12, 13, SLATES)
    finial(m, 13.216, 1.484, True)
    return Mesh().put(m, V(-0.75, 0, 0.75) if turn else Z * 0.4)


def breach():
    m = Mesh()
    rng = Random(56)
    for i in range(4):
        f = Mesh()
        # Each leaf stops at the next wall's inner face, including at the breach.
        for j in range(11):
            for k in range(4):
                x = (k - 1.5) * 0.831 + 0.213
                last = ((6, 0, -1, 4), (5, 7, 8, 9), (9, 10, 8, 8), (7, 6, 7, 6))[i][k]
                if j > last:
                    continue
                f.box(
                    (x, 0.229 + j * 0.462, 0),
                    (0.823, 0.453, 0.459),
                    tint(WALL if j > 1 else FOOT, rng.uniform(0.87, 1.069)),
                    b=0.042,
                )
                if j == last and j > 1:
                    f.box(
                        (x + 0.091, 0.455 + j * 0.462, 0.024),
                        (0.461, 0.184, 0.364),
                        FOOT,
                        R=rot(9 * k + 13),
                    )
        if i:
            s = Mesh()
            slit(s, -0.131, 2.098, 0.975)
            f.put(s, 0.231 * Z)
        for j in range(4):
            x = (j - 1.5) * 0.831 + 0.213
            if i and j % 2 == 0:
                for a in (-25, 8, 32):
                    u = V(x, 2.34, 0.193)
                    f.face(
                        [u + V(-0.09, 0, 0), u + V(0.08, 0, 0), u + rot(a, Z) @ V(0.12, -0.637, 0.188)],
                        "648237",
                        Z,
                    )
        # Place slits on the outer skin.
        elevation(m, f, i * 90, 1.667)
    for i in range(28):
        a = rng.random() * 360
        p = rot(a) @ Z * rng.choice((1.233, 2.143, 2.44))
        w = rng.uniform(0.18, 0.434)
        m.box(
            p + Y * w * 0.365,
            (w * 1.379, 0.73 * w, w),
            rng.choice((SHADE, TRIM, WALL)),
            b=0.057,
            R=rot(3 * a),
        )
        if i % 4 == 0:
            for j in range(5):
                v = rot(j * 72) @ Z * 0.126
                m.face([p + v, p + v + X * 0.071, p + v * 2.2 + Y * rng.uniform(0.28, 0.62)], "628249", Y)
    return Mesh().put(m, 0.6 * Z)


def models():
    square = blockhouse()
    rooms = {"hipped": room(False), "gabled": room(True), "spike": spike()}
    yield (
        "square-wall-tower",
        {"battlements": square, **{k: Mesh().put(square).put(v) for k, v in rooms.items()}},
    )
    yield "square-tower-top", rooms
    yield (
        "high-wall-tower",
        {"straight": blockhouse(tall=True), "corner": blockhouse(turn=True, tall=True)},
    )
    for turn, key in [(False, "round-wall-tower"), (True, "round-corner-tower")]:
        drum = blockhouse(True, turn)
        yield key, {"cone": Mesh().put(drum).put(conical(turn)), "battlements": drum}
    yield "drum-tower-roof", {"straight": conical(False), "corner": conical(True)}
    yield "ruined-wall-tower", {"ruin": breach()}


if __name__ == "__main__":
    export(models)

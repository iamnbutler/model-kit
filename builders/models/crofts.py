"""Minebound houses, in metres at the original floor centres.

The ridge runs along Z. On The Sheaf the street is to the west. The
small amount of masonry below grade belongs to the original foundations.
"""

from itertools import pairwise
from math import cos, sin
from typing import NamedTuple

import numpy as np
import thimblewick as t
from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import badge, brace, curve, flashing, palette, pitched, rack, rake
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LINEN,
    OAK,
    STONE,
    TEAL,
    panel,
)


class Croft(NamedTuple):
    width: float
    depth: float
    half_roof: float
    half_run: float
    eave: float
    height: float
    buried: float
    doorstep: float
    door: float
    stack: tuple
    plaster: str
    tiles: str
    paint: str


MODELS = {
    "mb-dyers-house": Croft(
        5.28,
        6.72,
        3.215736,
        3.857284,
        2.361,
        6.12072,
        0.066762,
        4.437603,
        -0.82,
        (0.61, 1.67),
        "eeb27e",
        "584883",
        "286b92",
    ),
    "mb-heather-end": Croft(
        4.48,
        6.17,
        2.815929,
        3.581547,
        2.112,
        5.519344,
        0.066293,
        3.801575,
        0.76,
        (0.612, 1.385),
        "edd19a",
        "306972",
        "a03b30",
    ),
    "mb-orchard-croft": Croft(
        4.42,
        5.23,
        2.787164,
        3.111545,
        2.14,
        5.690732,
        0.07083,
        3.344558,
        0.73,
        (0.614, -1.484),
        "ffe0a9",
        "286a55",
        "588238",
    ),
    "mb-quince-hearth": Croft(
        4.99,
        5.64,
        3.072982,
        3.317108,
        2.436,
        6.280804,
        0.059532,
        3.986,
        -0.91,
        (0.586, -1.293),
        "ecad57",
        "365883",
        TEAL,
    ),
    "mb-the-sheaf": Croft(
        4.68,
        6.78,
        2.915516,
        3.887194,
        2.292,
        5.820951,
        0.065164,
        3.097088,
        0.83,
        (-0.608, -2.188),
        "edc189",
        "a33134",
        "20656a",
    ),
}

ROCK = ["957b6e", "706674", "a88270", "b09a82", "816864", "866961"]


def states(key):
    return [None]


def footings(m, c):
    """Broken bond in two courses. Keep the door opening clear of the top stones."""
    w, d = c.width, c.depth
    m.box((0, (0.201 - c.buried) / 2, 0), (w + 0.09, 0.201 + c.buried, d + 0.09), "77635e")
    west = c is MODELS["mb-the-sheaf"]
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        span, depth = (d, w) if angle % 180 else (w, d)
        if angle == (-90 if west else 0):
            runs = ((-span / 2, c.door - 0.646), (c.door + 0.646, span / 2))
        else:
            runs = ((-span / 2, span / 2),)
        for a, b in runs:
            mid = (a + b) / 2
            panel(wall, mid, 0.312, 0.038, b - a, 0.279, 0.058, "766057")
            for j in range(2):
                n = max(1, round((b - a) / 0.637) + j)
                y = 0.116 + 0.222 * j
                for i in range(n):
                    u = a + (b - a) * (i + 0.5) / n
                    q = 0.081 + 0.018 * sin(i * 9 + j * 6 + angle)
                    panel(
                        wall,
                        u,
                        y,
                        q,
                        (b - a) / n - 0.019,
                        0.206,
                        0.073,
                        ROCK[(2 * i + j + angle // 90) % len(ROCK)],
                    )
        t.elevation(m, wall, angle, depth / 2)
    for sx in BOTH:
        for sz in BOTH:
            m.box((sx * (w / 2 - 0.035), 0.242, sz * (d / 2 - 0.035)), (0.31, 0.489, 0.31), STONE)


def steps(m, c, reach):
    x = c.door
    panel(m, x, 0.064, reach, 1.538, 0.143, reach - 0.087, STONE)
    panel(m, x, 0.14, reach - 0.056, 1.591, 0.087, reach + 0.027, "d7b793")
    panel(m, x, 0.209, reach - 0.242, 1.333, 0.091, reach - 0.188, "b38f74")


def loft(m, profile, c, foot, rear):
    """Weatherboards in the rear triangle, an open timber frame on the street."""
    rake(m, profile, c.width / 2, z=0.15)
    peak = profile[-1][1]
    top = peak - 0.34
    base = foot + 0.026
    if not rear and c is MODELS["mb-quince-hearth"]:
        # Above the porch, the tie meets the rafters clear of the little roof.
        base = 3.301
        panel(m, 0, 3.227, 0.109, 4.118, 0.172, 0.138, OAK)
    height = top - base
    h = base + height * 0.345
    if rear or c in (MODELS["mb-dyers-house"], MODELS["mb-the-sheaf"]):
        for j in range(-7, 8):
            pitch = c.width / 16
            x = pitch * j
            lo, hi = x - pitch / 2 + 0.006, x + pitch / 2 - 0.006

            def edge(u):
                return V(u, peak - 0.231 - abs(u) * (peak - profile[0][1]) / c.half_roof, 0.044)

            a, b = edge(lo), edge(hi)
            low = [V(lo, base - 0.051, 0.044), V(hi, base - 0.051, 0.044)]
            m.face([*low, b, a], tint(CUT, (0.87, 1, 0.96, 1.074)[j % 4]), Z)
            for point, end, sign in zip(low, (a, b), BOTH):
                m.face([point, end, end - Z * 0.061, point - Z * 0.061], OAK, X * sign)
    for s in BOTH:
        panel(m, s * 0.53, base + height * 0.4, 0.127, 0.118, height * 0.877, 0.161, OAK)
        brace(m, (s * c.width * 0.36, base - 0.061), (s * 0.51, base + height * 0.644), z=0.016)
    panel(m, 0, (top + h + 0.421) / 2, 0.121, 0.171, top - h - 0.353, 0.161, OAK)
    if (c in (MODELS["mb-dyers-house"], MODELS["mb-heather-end"])) or (rear and c == MODELS["mb-the-sheaf"]):
        panel(m, 0, h, 0.099, 1.039, 0.719, 0.156, OAK)
        panel(m, 0, h, 0.128, 0.902, 0.611, 0.059, DARK)
        for i in range(-2, 3):
            m.box((0, h + i * 0.114, 0.152), (0.865, 0.1, 0.071), c.paint, R=rot(-17, X), skip="z")
    else:
        t.light(m, 0, h, 0.132, 0.968, 0.761, "ffcb6b", 2, 2)
    panel(m, 0, h - 0.415, 0.231, 1.259, 0.115, 0.278, HONEY)
    panel(m, 0, h + 0.411, 0.176, 1.163, 0.122, 0.202, CUT)


def pick(m, x):
    """Brass pick on a shield-shaped plate, fitted to the workshop door."""
    for r, z, color in ((0.42, 0.157, GOLD), (0.373, 0.181, INK)):
        outline = [
            V(x + a * r, 1.594 + b * r, z)
            for a, b in ((-1, 0.931), (1, 0.931), (1, -0.467), (0, -1.066), (-1, -0.467))
        ]
        m.face(outline, color, Z)
        for a, b in zip(outline, outline[1:] + outline[:1]):
            m.face([a, b, b - Z * 0.061, a - Z * 0.061], color, V(a[0] + b[0] - 2 * x, a[1] + b[1] - 3.188, 0))
    m.beam((x - 0.215, 1.357, 0.202), (x + 0.194, 1.795, 0.202), 0.068, 0.066, GOLD, Z)
    arc = [V(x - 0.16 + 0.428 * cos(a), 1.341 + 0.426 * sin(a), 0.241) for a in np.linspace(0.068, 1.533, 7)]
    m.pipe(arc, 0.043, GOLD, 5)
    for s in BOTH:
        t.stud(m, x + s * 0.31, 1.86, 0.207, 0.026)


def entrance(m, c, reach):
    x = c.door
    steps(m, c, reach)
    if c is MODELS["mb-heather-end"]:
        panel(m, x, 1.214, 0.068, 1.223, 2.019, 0.099, DARK)
        t.boards(m, x, 1.205, 0.113, 1.026, 1.941, c.paint, 6)
        panel(m, x, 2.237, 0.169, 1.381, 0.147, 0.207, CUT)
        pick(m, x)
        panel(m, x - 0.285, 0.486, 0.159, 0.41, 0.085, 0.091, IRON)
        t.disc(m, x + 0.341, 0.985, 0.224, 0.063, GOLD, 7, 0.133)
    else:
        panel(m, x, 1.228, 0.077, 1.257, 1.993, 0.113, OAK)
        t.boards(m, x, 1.228, 0.107, 1.025, 1.941, c.paint, 6)
        panel(m, x, 2.276, 0.163, 1.413, 0.139, 0.193, CUT)
        t.porthole(m, x, 1.824, 0.161, 0.25)
        t.straps(m, x, 1.115, 1.025)
    a = -1.139 if c is MODELS["mb-the-sheaf"] else -1.032 if x > 0 else 1.096
    t.window(m, a, 1.458, 1.226, 1.05, c.paint)
    if c is not MODELS["mb-the-sheaf"]:
        t.flowerbox(m, a, 0.708, 1.251, blooms=["d13c3b", "ffd34f", "fff1ca"])
    else:
        t.lantern(m, x + 0.848, 1.792, False)


def canopy(m, c):
    """A slope of painted boards on braced posts in front of the dyer's door."""
    reach = 0.989
    for s in BOTH:
        p = V(s * 2.201, 0, 0.803)
        m.box(p + 1.223 * Y, (0.151, 2.411, 0.132), OAK)
        m.box(p + 0.142 * Y, (0.239, 0.281, 0.246), STONE)
        m.box(p + 2.126 * Y, (0.202, 0.089, 0.207), c.paint)
        m.beam(p + Y * 1.828, p + V(-s * 0.472, 2.264, 0), 0.103, 0.112, CUT, Z)
    m.box((0, 2.265, 0.81), (4.755, 0.161, 0.171), OAK)
    for i in range(16):
        x = (i - 7.5) * 0.305
        m.beam(
            (x, 2.642, -0.058),
            (x, 2.357, reach),
            0.305,
            0.092,
            tint("995539", (0.941, 1.058, 1, 0.872)[i % 4]),
            X,
            skip="xX" if i not in (0, 15) else "",
        )
    panel(m, 0, 2.345, 1.032, 4.965, 0.128, 0.121, CUT)
    for s in BOTH:
        t.stud(m, s * 2.201, 2.347, 1.055, 0.048)


def drying_rail(m, x):
    """Dipped cloth folded over a wooden rail outside the dye room."""
    y = 2.055
    for s in BOTH:
        panel(m, x + s * 0.919, y, 0.393, 0.114, 0.122, 0.453, OAK)
    m.cylinder((x - 1.061, y, 0.316), (x + 1.061, y, 0.316), 0.047, CUT, 8)
    for j, color in enumerate(("b53741", "e99732", "205e80", "6b3d87")):
        u = x + (j - 1.5) * 0.429
        h = (0.84, 1.14, 0.699, 0.944)[j]
        path = [
            (-0.19, y - h * 0.712),
            (-0.066, y),
            (-0.032, y + 0.061),
            (0.031, y + 0.061),
            (0.068, y),
            (0.072, y - h + 0.179),
            (0.068, y - h + 0.111),
            (0.064, y - h),
        ]
        for i, ((z, a), (zz, b)) in enumerate(pairwise(path)):
            dye = LINEN if i == 5 else tint(color, 0.86 if i == 0 else 1)
            for k in range(3):
                l, r = u - 0.186 + k * 0.124, u - 0.186 + (k + 1) * 0.124

                def fold(v, d, u=u):
                    return V(v, d[1], 0.316 + d[0] + 0.034 * abs(v - u))

                pts = [fold(l, (z, a)), fold(r, (z, a)), fold(r, (zz, b)), fold(l, (zz, b))]
                n = V(0, zz - z, a - b)
                m.face(pts, tint(dye, (0.912, 1, 0.939)[k]), n)
                m.face(pts, tint(dye, 0.78), -n)


def porch(m, x, tiles):
    """An open porch under a separate gable, the tie beam carried on two posts."""
    reach = 1.317331
    hood = Mesh()
    t.roof(hood, reach + 0.213, curve(1.19, 2.331, 2.985, 4), tiles)
    m.put(hood, V(x, 0, (reach - 0.213) / 2))
    for s in BOTH:
        p = V(x + s * 0.814, 0, 1.031)
        m.box(p + Y * 1.247, (0.149, 2.475, 0.149), OAK)
        m.box(p + Y * 0.173, (0.259, 0.346, 0.229), STONE)
        m.box(p + Y * 0.38, (0.206, 0.091, 0.203), TEAL)
        m.beam(p + Y * 1.862, p + V(-s * 0.441, 2.34, 0), 0.109, 0.128, CUT, Z)
        m.beam(p + Y * 1.855, p + V(0, 2.319, -0.486), 0.107, 0.113, CUT, X)
        panel(m, p[0], 2.322, 1.131, 0.127, 0.154, 1.197, OAK)
    m.box((x, 2.33, 1.06), (1.948, 0.164, 0.21), CUT)
    m.box((x, 2.606, 1.052), (0.117, 0.442, 0.119), OAK)
    badge(m, x, 2.59, 1.172, 0.133, TEAL)


def wing(m, c):
    """A perpendicular apple store. Bury the rear verge below the main slope."""
    shed = Mesh()
    centre = 2.667
    z = 1.28
    profile = curve(1.721, 1.851, 3.283, 5)
    foot = pitched(shed, 2.696, 2 * z, 2 * (4.29089 - centre), profile, palette(c.tiles), c.plaster)
    shed.box((0, 0.16, 0), (2.782, 0.32, 2.656), STONE)
    shed.box((0, foot - 0.087, 0), (2.795, 0.141, 2.683), OAK)
    front = Mesh()
    rake(front, profile, 1.348)
    for s in BOTH:
        panel(front, s * 1.234, foot / 2 + 0.066, 0.136, 0.207, foot - 0.144, 0.186, OAK)
        t.boards(front, s * 0.519, 1.18, 0.105, 1.026, 1.724, "864630", 5)
        brace(front, (s * 0.974, 0.435), (s * 0.094, 1.927), CUT, z=0.092)
        for y in (0.515, 1.922):
            panel(front, s * 0.923, y, 0.178, 0.341, 0.086, 0.093, IRON)
            t.stud(front, s * 0.824, y, 0.199, 0.035)
        t.disc(front, s * 0.128, 1.191, 0.222, 0.055, GOLD, 7, 0.135)
    panel(front, 0, 2.112, 0.159, 2.367, 0.152, 0.208, OAK)
    badge(front, 0, 2.524, 0.119, 0.222, c.paint)
    t.elevation(shed, front, 0, z)
    for s in BOTH:
        wall = Mesh()
        t.window(wall, -s * 0.479, 1.231, 0.884, 0.816)
        panel(wall, -s * 1.203, foot / 2 + 0.071, 0.085, 0.166, foot - 0.155, 0.139, CUT)
        t.elevation(shed, wall, s * 90, 1.348)
    m.put(shed, X * centre, rot(90))


def dormer(m, c):
    """The west-facing eyebrow. Its apron wraps over the joint with the main roof."""
    face = Mesh()
    wall = 1.439
    face.box((0, 3.397, -0.83), (wall, 1.028, 1.66), c.plaster, skip="yYz")
    g = Mesh()
    t.gable(g, wall, 3.911, 4.323, 1.66, cream=c.plaster)
    face.put(g, -Z * 0.83)
    t.light(face, 0, 3.581, 0.114, 1.166, 0.625, "ffd676", 3, 1)
    for s in BOTH:
        panel(face, s * 0.649, 3.585, 0.143, 0.131, 0.772, 0.182, OAK)
    panel(face, 0, 3.922, 0.175, 1.454, 0.116, 0.222, OAK)
    panel(face, 0, 3.222, 0.194, 1.567, 0.114, 0.254, HONEY)
    hood = Mesh()
    t.roof(hood, 2.216, curve(0.979, 3.845, 4.461, 4), palette(c.tiles))
    face.put(hood, -Z * 0.842)
    badge(face, 0, 4.347, 0.302, 0.116, c.paint)
    a, b = V(0, 3.235, -0.106), V(0, 2.856, 0.292)
    edge = b - Y * 0.214
    v = X * 0.755
    face.face([a - v, b - v, b + v, a + v], IRON, Y)
    face.face([b - v, b + v, edge + v, edge - v], IRON, Z)
    for s in BOTH:
        face.face([a + s * v, b + s * v, edge + s * v, a + s * v - Y * 0.213], IRON, X * s)
    m.put(face, V(-2.02, 0, -1.04), rot(-90))


def barn_sign(m, x):
    """Three golden ears of wheat bound together on a red board."""
    t.disc(m, x, 1.444, 0.127, 0.41, OAK, 12, 0.174)
    t.disc(m, x, 1.444, 0.163, 0.354, "a73731", 12, 0.068)
    for i in (-1, 0, 1):
        p = V(x, 1.382, 0.19 + i * 0.012)
        r = rot(27 * i, Z)
        m.beam(p - r @ Y * 0.176, p + r @ Y * 0.295, 0.019, 0.027, GOLD, Z)
        for s in BOTH:
            for j in range(3):
                a = p + r @ Y * (0.063 + 0.075 * j) + Z * (0.015 + j * 0.006 + s * 0.004)
                b = a + r @ V(s * 0.061, 0.067, 0)
                m.beam(a, b, 0.031, 0.046, LINEN if s == -1 else GOLD, Z)
    panel(m, x, 1.385, 0.256, 0.212, 0.06, 0.067, "ed9e43")


def stack(m, c, profile):
    """Brick courses below a banded cap with a recessed square opening."""
    x, z = c.stack
    low = flashing(m, profile, x, z, 0.684)
    top = c.height - 0.215
    t.chimney(m, x, z, low, top, 0.684)
    m.box((x, top - 0.315, z), (0.754, 0.053, 0.754), HONEY)
    for j in range(4):
        r = rot(j * 90)
        m.box(V(x, top + 0.093, z) + r @ V(0.076, 0, 0.302), (0.604, 0.196, 0.152), CUT, R=r)
        m.box(V(x, c.height - 0.026, z) + r @ V(0.098, 0, 0.307), (0.614, 0.052, 0.196), t.SLATE, R=r)


def apples(m):
    """Crate with slatted sides and two rows of russets."""
    tray = Mesh()
    tray.box((0, 0.331, 0), (1.12, 0.111, 0.582), OAK)
    for side in BOTH:
        tray.box((side * 0.53, 0.483, 0), (0.077, 0.362, 0.542), CUT)
        for j in range(2):
            tray.box((0, 0.424 + j * 0.137, side * 0.262), (1.105, 0.112, 0.044), HONEY)
    for j in range(2):
        for i in range(4):
            p = V((i - 1.5) * 0.231, 0.602 + 0.026 * cos(i * 7 + j), 0.108 * (-1) ** j)
            color = ["c43126", "e5a725", "932127", "e45722"][(i + 2 * j) % 4]
            tray.lathe(p, [(0.056, -0.104), (0.115, 0), (0.082, 0.086), (0.019, 0.069)], 6, color)
            tray.beam(p + Y * 0.059, p + V(0.021, 0.144, 0), 0.023, 0.027, OAK, Z)
            a, b = p + Y * 0.115, p + V(0.128, 0.151, 0)
            for s in BOTH:
                tray.face([a, b, p + V(0.061, 0.142, 0.043 * s)], "709633", Y)
    for s in BOTH:
        x = s * 0.366
        tray.box((x, 0.191, 0), (0.159, 0.234, 0.517), CUT)
        for j in BOTH:
            tray.box((x, 0.091, j * 0.166), (0.183, 0.183, 0.146), OAK)
    m.put(tray, V(3.214, 0, 1.81), rot(-8))


def skeins(m, x):
    """Small loops of coloured wool hanging from the inside of the front beam."""
    m.cylinder((x - 0.378, 2.188, 0.759), (x + 0.352, 2.188, 0.759), 0.039, HONEY, 7)
    for i, col in enumerate(("cf3942", "ffa82e", "285c77")):
        u = x + (i - 1) * 0.196
        y = 1.279 + i * 0.106
        # Two round bends joined by straight lengths. Sweep a hexagonal yarn
        # section around the nail at the top and the loose loop below.
        arc = np.linspace(0, np.pi, 7)
        path = [(a, h) for h in (2.158, y) for a in arc + (np.pi if h == y else 0)]
        rings = []
        for theta, h in path:
            r = V(cos(theta), sin(theta), 0)
            center = V(u, h, 0.783)
            rings.append(
                [center + r * (0.054 + 0.036 * cos(q)) + Z * 0.042 * sin(q) for q in np.arange(6) * np.pi / 3]
            )
        for a, b in zip(rings, rings[1:] + rings[:1]):
            for k in range(6):
                m.face([a[k], a[k - 1], b[k - 1], b[k]], col)
        m.cylinder((u, 1.841, 0.787), (u, 1.919, 0.787), 0.091, LINEN, 7)


def climbing(m, x, base, top, z, fruit):
    points = [
        V(x + 0.066 * sin(1.18 * i), base + (top - base) * i / 10, z + 0.031 * cos(1.18 * i)) for i in range(11)
    ]
    t.vine(m, points, berry=fruit)


def hand_tools(m, x):
    """A mattock and shovel on two pegs, like the tools at the forge."""
    panel(m, x, 1.497, 0.128, 0.944, 0.124, 0.164, CUT)
    for i, s in enumerate(BOTH):
        u = x + s * 0.199
        m.cylinder((u, 1.486, 0.092), (u, 1.486, 0.286), 0.043, IRON, 6)
        m.cylinder((u, 0.439, 0.183), (u, 1.664, 0.183), 0.042, HONEY, 7)
        if i:
            panel(m, u, 1.594, 0.253, 0.426, 0.16, 0.134, IRON)
            panel(m, u - 0.159, 1.508, 0.274, 0.146, 0.249, 0.181, "686270")
        else:
            panel(m, u, 1.588, 0.251, 0.352, 0.124, 0.137, IRON)
            pts = [
                V(u + dx, y, 0.224)
                for dx, y in [(-0.175, 0.651), (-0.134, 0.36), (0, 0.203), (0.134, 0.36), (0.175, 0.651)]
            ]
            m.face(pts, "7c7682", Z)
            m.face([p - 0.052 * Z for p in pts], IRON, -Z)
            for a, b in zip(pts, pts[1:] + pts[:1]):
                m.face([a, b, b - Z * 0.052, a - Z * 0.052], IRON, V(b[1] - a[1], a[0] - b[0], 0))


def anvil(m, x):
    """A coopered stump with a horned anvil, under the tool pegs."""
    at = V(x, 0, 0.308)
    m.lathe(at, [(0.244, 0.019), (0.225, 0.295), (0.237, 0.576)], 9, CUT)
    for h in (0.144, 0.468):
        m.cylinder(at + Y * h, at + Y * (h + 0.054), 0.249, IRON, 9)
    for y, h, w, d in ((0.626, 0.121, 0.485, 0.289), (0.754, 0.169, 0.321, 0.216), (0.879, 0.159, 0.629, 0.277)):
        m.box(at + Y * y, (w, h, d), IRON, b=0.026)
    m.box(at + Y * 0.983, (0.642, 0.075, 0.287), "717685", b=0.016)
    m.lathe(
        at + V(0.29, 0.913, 0),
        [(0.117, 0), (0.088, 0.164), (0.019, 0.362)],
        7,
        "655e6b",
        axis=X,
        caps=(False, True),
    )
    for s in BOTH:
        m.box(at + V(s * 0.153, 0.583, 0.16), (0.074, 0.093, 0.071), HONEY)


def build(key, state):
    c = MODELS[key]
    dyer = key == "mb-dyers-house"
    orchard = key == "mb-orchard-croft"
    sheaf = key == "mb-the-sheaf"
    m = Mesh(ao=0.154)
    w, d = c.width, c.depth
    profile = curve(c.half_roof, c.eave, c.height - 0.914, 8)
    tiles = palette(c.tiles)
    foot = pitched(m, w, d, c.half_run * 2 - 0.056, profile, tiles, c.plaster)
    footings(m, c)
    setback = 0.155 if key == "mb-quince-hearth" else 0
    m.box((0, foot - 0.077, -setback / 2), (w + 0.229, 0.171, d + 0.226 - setback), OAK)
    for s in BOTH:
        for v in BOTH:
            m.box((s * (w / 2 - 0.028), foot / 2 + 0.074, v * (d / 2 - 0.028)), (0.212, foot - 0.191, 0.211), OAK)
            m.box((s * (w / 2 - 0.028), 0.504, v * (d / 2 - 0.028)), (0.246, 0.102, 0.249), CUT)
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        if not angle % 180:
            loft(wall, profile, c, foot, angle == 180)
        if angle == (-90 if sheaf else 0):
            entrance(wall, c, c.doorstep - (w if sheaf else d) / 2)
            if dyer:
                canopy(wall, c)
                skeins(wall, -1.748)
                t.lantern(wall, 0.089, 1.964, False)
            if key == "mb-quince-hearth":
                porch(wall, c.door, tiles)
                climbing(wall, c.door + 0.814, 0.468, 2.218, 1.105, "ffb717")
            if orchard:
                climbing(wall, 1.773, 0.406, 2.197, 0.148, "c63625")
            if key == "mb-heather-end":
                t.lantern(wall, 1.721, 1.838, False)
            if sheaf:
                barn_sign(wall, 2.476)
        elif not angle % 180:
            if key == "mb-heather-end":
                hand_tools(wall, 1.639)
            t.window(wall, 0.146, 1.447, 1.315, 1.051, c.paint)
            for s in BOTH:
                brace(wall, (s * (w / 2 - 0.068), foot - 0.913), (s * (w / 2 - 0.821), foot - 0.104), z=0.011)
            if sheaf:
                for sign in BOTH:
                    panel(wall, sign * 1.57, (foot + 0.387) / 2, 0.122, 0.117, foot - 0.489, 0.158, CUT)
                    brace(wall, (sign * 1.532, 0.461), (sign * 2.276, 0.954), z=0.004)
            if not sheaf or angle == 0:
                t.flowerbox(wall, 0.146, 0.732, 1.074, True)
        elif orchard and angle == 90:
            continue
        else:
            for s in BOTH:
                brace(wall, (s * (d / 2 - 0.067), foot - 0.941), (s * (d / 2 - 0.845), foot - 0.091), z=0.007)
            if angle == 90:
                for side in BOTH:
                    t.window(wall, side * d * 0.199, 1.401, 1.027, 0.953, c.paint)
                if dyer:
                    t.flowerbox(wall, -1.338, 0.706, 1.014, True, blooms=["e74f52", "ffb22c", "f78c9d"])
                if sheaf:
                    for side in BOTH:
                        t.flowerbox(
                            wall, side * d * 0.199, 0.658, 1.211, True, blooms=["ed9c20", "e0511a", "ffdd71"]
                        )
                if key == "mb-quince-hearth":
                    climbing(wall, 0, 0.524, 2.498, 0.193, "ffba1f")
                panel(wall, 0, (foot + 0.414) / 2, 0.119, 0.136, foot - 0.473, 0.141, CUT)
            else:
                t.window(wall, d * 0.197, 1.447, 1.178, 1.048, c.paint)
                if dyer:
                    drying_rail(wall, -1.286)
                elif key == "mb-heather-end":
                    hand_tools(wall, -1.94)
                    anvil(wall, -0.726)
                else:
                    rack(wall, -d * 0.209, 0.33, 1.181, rows=3, far=True)
        if not angle % 180:
            t.disc(wall, 0, profile[-1][1] - 0.078, c.half_run - d / 2, 0.089, GOLD, 8, 0.062)
        t.elevation(m, wall, angle, w / 2 if angle % 180 else d / 2)
    stack(m, c, profile)
    if orchard:
        wing(m, c)
        apples(m)
    if sheaf:
        dormer(m, c)
    return m

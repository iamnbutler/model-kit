"""Farmyard stock, coops and tools on the World Kit field grid.

Animals look along X. The henhouse ramp descends towards -Z. The
separate birds can be placed on the ramp or scattered on the ground.
"""

from functools import partial
from itertools import pairwise
from math import pi
from random import Random

from mesh import Mesh, V, X, Y, Z, rot, tint, unit
from numpy import column_stack, cross
from streets import curve, pitched
from thimblewick import (
    BOTH,
    CLAY,
    CUT,
    DARK,
    GOLD,
    HONEY,
    IRON,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    disc,
    panel,
    stud,
    truss,
)


def model():
    return Mesh(ao=0.136, rough=0.825)


def seated(m):
    low = min(p[:, 1].min() for p, *_ in m.faces)
    return model().put(m, -Y * low)


def plump(m, where, span, colour, n=8, turn=None):
    part = Mesh()
    part.lathe(
        V(0, 0, 0),
        [(0.39, -1), (0.84, -0.66), (1, -0.09), (0.925, 0.48), (0.635, 0.87), (0.253, 1)],
        n,
        colour,
        phase=pi / n,
    )
    m.put(part, V(*where), R=turn, scale=span)


def feather(m, start, end, w, c, axis=Z):
    line = unit(V(*end) - V(*start))
    length = sum((x - y) ** 2 for x, y in zip(end, start)) ** 0.5
    p = Mesh()
    p.lathe(V(0, 0, 0), [(0.25, 0), (0.87, 0.23), (1, 0.61), (0.59, 0.88), (0.12, 1)], 5, c)
    # Long dimension in the direction of the quill.
    side = unit(axis - line * (axis @ line))
    m.put(p, V(*start), column_stack((side, line, cross(side, line))), [w, length, w * 0.43])


def fowl(white=False, rooster=False):
    m = model()
    body = "fff3d4" if white else ("244947" if rooster else "b85129")
    wing = "e4bb8a" if white else ("1f4548" if rooster else "8c3520")
    bib = "ffe5af" if white else ("c44b22" if rooster else "de7c34")
    height = 0.042 if rooster else 0
    plump(m, (-0.018, 0.186 + height, 0), (0.151, 0.097, 0.107), body, 10, rot(-9, Z))
    plump(m, (0.070, 0.242 + height, 0), (0.077, 0.095, 0.081), bib, 9, rot(-19, Z))
    for i in BOTH:
        plump(m, (-0.023, 0.184 + height, 0.072 * i), (0.111, 0.063, 0.047), wing, 8, rot(-11, Z))
        for j in range(3):
            feather(
                m,
                (-0.012 - j * 0.018, 0.174 + height, 0.106 * i),
                (-0.088 - j * 0.022, 0.16 + j * 0.024 + height, 0.095 * i),
                0.018,
                tint(wing, 1.12 + j * 0.09),
                axis=Y,
            )
        m.cylinder((0.0, 0.039, 0.044 * i), (-0.017, 0.145 + height, 0.044 * i), 0.0132, "d68729", 6)
        for toe in (-1, 0, 1):
            m.cylinder(
                (0, 0.039, 0.044 * i),
                (0.071 - 0.022 * abs(toe), 0.009, 0.044 * i + toe * 0.034),
                (0.011, 0.008),
                "e9952b",
                5,
            )
        m.cylinder((0, 0.039, 0.044 * i), (-0.039, 0.009, 0.044 * i), (0.011, 0.006), "d68526", 5)
    for i in (-2, -1, 0, 1, 2):
        feather(
            m,
            (-0.088, 0.182 + height, i * 0.012),
            (-0.219 + abs(i) * 0.018, 0.329 + height - abs(i) * 0.043, i * 0.039),
            0.028,
            ("143839" if rooster else "54433a") if i % 2 == 0 else wing,
            axis=Y,
        )
    if rooster:
        for i in BOTH:
            feather(m, (-0.119, 0.251, i * 0.027), (-0.239, 0.429, i * 0.052), 0.044, "256669", axis=Y)
            feather(m, (-0.22, 0.412, i * 0.055), (-0.313, 0.31, i * 0.069), 0.026, "173e44", axis=Y)
    head = V(0.106, 0.324 + height, 0)
    plump(m, head, (0.065, 0.071, 0.065), bib, 10)
    for i in BOTH:
        plump(m, head + V(0.025, 0.011, i * 0.057), (0.012, 0.014, 0.009), "302324", 7)
        plump(m, head + V(0.028, 0.015, i * 0.064), (0.004, 0.004, 0.003), "fff9ea", 5)
        plump(m, head + V(0.041, -0.049, i * 0.02), (0.017, 0.028, 0.014), RED, 6)
    for i in (-1, 0, 1):
        plump(
            m,
            head + V(i * 0.026, 0.071 - 0.009 * i * i, 0),
            (0.021, 0.041 if rooster else 0.027, 0.018),
            RED,
            7,
            rot(-13 * i, Z),
        )
    m.cylinder(head + X * 0.046, head + V(0.118, -0.013, 0), (0.027, 0.003), GOLD, 5)
    return seated(m)


def pig(spotted=False):
    m = model()
    rose = "ed9780" if not spotted else "f0ae87"
    flank = "e48977" if not spotted else "473432"
    plump(m, (-0.065, 0.413, 0), (0.534, 0.308, 0.32), rose, 12)
    if spotted:
        for points, tones, *_ in m.faces:
            x, y, z = points.mean(axis=0)
            if (
                (x < -0.219 and y > 0.36)
                or (0.012 < x < 0.247 and 0.335 < y < 0.616)
                or (y > 0.647 and x > 0.106)
            ):
                tones[:] = tint(flank, 0.9 + 0.12 * y)
    plump(m, (0.389, 0.428, 0), (0.304, 0.273, 0.281), rose, 10, rot(-9, Z))
    for s in BOTH:
        for i in BOTH:
            x = 0.308 * i - 0.017
            z = s * 0.173
            m.lathe(
                V(x, 0, z),
                [
                    (0.062, 0, "563834"),
                    (0.078, 0.053, "623e3b"),
                    (0.068, 0.075, "b66359"),
                    (0.095, 0.223, rose),
                    (0.109, 0.319, rose),
                ],
                8,
                rose,
                phase=0.27,
            )
        plump(m, (0.55, 0.496, s * 0.212), (0.034, 0.035, 0.032), "372428", 7)
        plump(m, (0.564, 0.507, s * 0.237), (0.011, 0.011, 0.009), LINEN, 6)
        m.cylinder(
            (0.338, 0.552, s * 0.155),
            (0.327, 0.789, s * 0.284),
            (0.12, 0.032),
            flank if s == 1 else "bd6251",
            5,
        )
        m.cylinder((0.391, 0.61, s * 0.179), (0.361, 0.776, s * 0.264), (0.067, 0.011), "de7d6c", 5)
    plump(m, (0.674, 0.38, 0), (0.101, 0.111, 0.152), "cd6e66", 10)
    for s in BOTH:
        m.cylinder((0.744, 0.39, s * 0.044), (0.771, 0.39, s * 0.044), (0.022, 0.019), "713c3c", 7)
    curl = [
        (-0.523, 0.49, 0),
        (-0.641, 0.543, 0.01),
        (-0.681, 0.625, 0.033),
        (-0.64, 0.667, 0.044),
        (-0.59, 0.621, 0.052),
        (-0.658, 0.581, 0.059),
        (-0.723, 0.628, 0.048),
    ]
    for a, b in pairwise(curl):
        m.cylinder(a, b, 0.015, "bd6052", 6)
    return m


def henhouse():
    m = model()
    for s in BOTH:
        for t in BOTH:
            m.box((s * 0.964, 0.346, t * 0.877), (0.208, 0.692, 0.222), OAK)
        m.box((s * 0.937, 0.689, 0), (0.318, 0.204, 2.06), DARK)
    m.box((0, 0.781, 0), (2.287, 0.186, 2.114), CUT, b=0.026)
    pitched(m, 2.16, 2, 2.476, curve(1.412, 2.253, 3.047, 5, 0.325), CLAY, HONEY, bottom=0.853)
    for turn in (0, 180):
        gable = Mesh()
        for side in BOTH:
            gable.box((0.988 * side, 1.49, 1.043), (0.166, 1.407, 0.136), OAK)
        gable.box((0, 2.178, 1.069), (2.186, 0.129, 0.134), CUT)
        truss(gable, 1.81, 2.254, 2.683)
        if turn == 0:
            panel(gable, 0, 1.348, 1.067, 0.847, 0.987, 0.108, "39221d")
            for side in BOTH:
                panel(gable, side * 0.495, 1.423, 1.144, 0.142, 1.234, 0.182, OAK)
            panel(gable, 0, 1.968, 1.177, 1.216, 0.171, 0.191, OAK)
            panel(gable, 0, 1.864, 1.128, 0.837, 0.074, 0.101, TEAL)
        else:
            gable.box((0, 1.395, 1.056), (1.643, 1.032, 0.154), DARK)
            for i in range(6):
                panel(
                    gable,
                    (i - 2.5) * 0.266,
                    1.395,
                    1.175,
                    0.253,
                    0.986,
                    0.058,
                    tint(CUT, 1.06 + 0.07 * (i % 3)),
                )
            for t in BOTH:
                panel(gable, 0, 1.386 + t * 0.314, 1.245, 1.723, 0.134, 0.122, TEAL)
        disc(gable, 0, 2.424, 1.182, 0.142, LINEN, 10, 0.18)
        disc(gable, 0, 2.424, 1.207, 0.098, IRON, 10, 0.047)
        m.put(gable, R=rot(turn))
    for s in BOTH:
        wall = Mesh()
        wall.box((0, 1.682, 1.097), (1.32, 0.518, 0.111), DARK)
        for i in range(6):
            panel(wall, (i - 2.5) * 0.214, 1.684, 1.216, 0.15, 0.421, 0.136, TEAL)
        m.put(wall, R=rot(90 * s))
    a, b = V(0, 0.807, 1.08), V(0, 0.079, 2.788)
    m.beam(a, b, 0.917, 0.134, CUT, ref=X)
    for j in range(7):
        q = a + (b - a) * (0.103 + 0.137 * j)
        m.box(q + 0.094 * Y, (0.992, 0.101, 0.113), HONEY, b=0.014)
    return model().put(m, R=rot(180), scale=0.45)


def billet(m, x, y, front, length, radius, seed, rings=True):
    """Sawn firewood. The cambium ring and heartwood are in the end cap."""
    bark = ("633c2f", "82402e", "5d382e", "733d2a")[seed % 4]
    c = tint("eaa45f", 0.925 + (seed % 5) * 0.029)
    profile = [
        (0.96 * radius, -length, bark),
        (radius, -0.014, bark),
        (0.967 * radius, 0, bark),
        (0.887 * radius, 0, c),
    ]
    if rings:
        profile.extend(((0.63 * radius, 0, c), (0.55 * radius, 0, "b96737"), (0.49 * radius, 0, c)))
    m.lathe(V(x, y, front), profile, 8, c, axis=Z, phase=(seed % 3 - 1) * 0.079)


def woodpile(full=True):
    """Shingled woodshed. Open along -Z, with its sill 0.18 m above grade."""
    m = model()
    for x in (-1.16, 1.16):
        for z in (-0.448, 0.446):
            hi = 1.88 - z * 0.303
            m.box((x, 0.082, z), (0.236, 0.164, 0.227), STONE, b=0.023)
            m.box((x, 0.5 * hi + 0.061, z), (0.166, hi - 0.122, 0.207), OAK, b=0.017)
            m.box((x, 0.228, z), (0.192, 0.093, 0.231), IRON, b=0.016)
        for i in range(4):
            m.box((x, 0.416 + i * 0.336, 0), (0.112, 0.171, 1.012), tint(CUT, 0.961 + 0.047 * (i % 3)))
        m.beam((x, 1.566, 0.647), (x, 1.959, -0.655), 0.161, 0.132, CUT, ref=X)
    for i in range(11):
        m.box(
            ((i - 5) * 0.198, 1.048, -0.462),
            (0.188, 1.78, 0.108),
            tint(HONEY, 0.78 + 0.055 * ((7 * i) % 5)),
        )
    for z in (-0.453, 0.408):
        m.box((0, 0.096, z), (2.298, 0.158, 0.159), DARK)
        m.box((0, 1.694 - z * 0.302, z), (2.532, 0.132, 0.17), OAK)
    for i in range(6):
        m.box((0, 0.181, (i - 2.5) * 0.159), (2.149, 0.084, 0.153), CUT)
    for s in BOTH:
        m.beam((0.813 * s, 1.579, 0.428), (1.144 * s, 1.222, 0.428), 0.106, 0.118, HONEY, ref=Z)
        stud(m, s * 1.158, 1.529, 0.542, 0.04)
        stud(m, s * 1.152, 0.239, 0.577, 0.029)
    roof = Mesh()
    roof.box((0, 0, 0), (2.808, 0.084, 1.38), DARK)
    for i in range(5):
        z = (i - 2) * 0.278
        roof.box((0, 0.062, z), (2.771, 0.075, 0.313), CLAY[i], R=rot(-7, X))
    for s in BOTH:
        roof.box((s * 1.407, 0.028, 0), (0.093, 0.182, 1.47), OAK)
    roof.box((0, 0.092, -0.65), (2.824, 0.127, 0.113), CUT)
    m.put(roof, V(0, 1.867, 0), rot(16, X))
    if full:
        rng = Random(84)
        for row, n in enumerate((7, 6, 7, 6, 4)):
            for i in range(n):
                x = (i - 3 + 0.5 * (row % 2) + (1 if n == 4 else 0)) * 0.295
                z = rng.uniform(0.422, 0.554)
                billet(m, x, 0.368 + row * 0.248, z, z + 0.351, 0.148, 11 * row + i)
    return model().put(m, R=rot(180))


def barrow(loaded=False):
    """Barrow with a single iron tyre, resting on the wheel and two feet."""
    m = model()
    hub = V(0.608, 0.203, 0)
    m.lathe(
        hub,
        [
            (0.154, -0.034, CUT),
            (0.194, -0.034, CUT),
            (0.203, -0.031, IRON),
            (0.203, 0.031, IRON),
            (0.194, 0.034, CUT),
            (0.154, 0.034, CUT),
            (0.154, -0.034, CUT),
        ],
        16,
        CUT,
        axis=Z,
        caps=False,
    )
    for i in range(4):
        q = rot(22.5 + 45 * i, Z)
        m.box(hub, (0.342, 0.025, 0.026), HONEY, R=q)
    m.cylinder(hub - 0.078 * Z, hub + 0.078 * Z, 0.056, OAK, 10)
    m.cylinder(hub - 0.201 * Z, hub + 0.201 * Z, 0.027, IRON, 8)
    for side in BOTH:
        a = V(-0.689, 0.391, side * 0.295)
        b = V(0.657, 0.193, side * 0.118)
        m.beam(a, b, 0.057, 0.066, CUT, ref=Z)
        m.cylinder(a - 0.049 * unit(b - a), a + 0.207 * unit(b - a), 0.041, TEAL, 8)
        m.cylinder(a + 0.156 * unit(b - a), a + 0.194 * unit(b - a), 0.048, GOLD, 8)
        m.box((-0.273, 0.188, side * 0.245), (0.063, 0.351, 0.06), OAK)
        m.box((-0.273, 0.0295, side * 0.245), (0.075, 0.059, 0.069), IRON)
        m.beam((-0.273, 0.07, side * 0.245), (0.011, 0.293, side * 0.202), 0.04, 0.042, HONEY, ref=Z)
    for x in (-0.32, 0.23):
        m.box((x, 0.35 - 0.064 * x, 0), (0.078, 0.083 + 0.128 * x, 0.617), OAK)
    for i in range(5):
        m.box((-0.037, 0.406, (i - 2) * 0.108), (0.77, 0.049, 0.105), tint(HONEY, 0.94 + 0.033 * i))
    for s in BOTH:
        for i in range(2):
            y = 0.462 + 0.103 * i
            m.box(
                (-0.037, y, s * (0.281 + i * 0.034)),
                (0.855 + 0.088 * i, 0.105, 0.041),
                tint(CUT, 1 + 0.133 * i),
                R=rot(18 * s, X),
            )
            m.box(
                (-0.037 + s * (0.393 + i * 0.042), y, 0),
                (0.045, 0.108, 0.542 + i * 0.069),
                tint(HONEY, 0.95 + 0.109 * i),
                R=rot(-22 * s, Z),
            )
        m.box((-0.037, 0.626, s * 0.336), (0.967, 0.047, 0.053), TEAL, b=0.007)
        for e in BOTH:
            m.box((-0.037 + e * 0.316, 0.515, s * 0.334), (0.044, 0.208, 0.034), IRON, R=rot(18 * s, X))
            for j in BOTH:
                m.cylinder(
                    (-0.037 + e * 0.316, 0.515 + j * 0.052, s * (0.34 + j * 0.017)),
                    (-0.037 + e * 0.316, 0.515 + j * 0.052, s * (0.359 + j * 0.017)),
                    0.011,
                    GOLD,
                    6,
                )
    if loaded:
        for row, n in enumerate((5, 4, 3)):
            for i in range(n):
                x = -0.037 + (i - 0.5 * (n - 1)) * 0.142
                z = 0.231 + 0.016 * ((i * 3 + row) % 4)
                billet(m, x, 0.500 + row * 0.12, z, z + 0.216, 0.0717, i + row * 5)
    return m


def travis():
    """The horse stands at the frame pivot, both pointing along +X."""
    m = model()
    for s in BOTH:
        x = 1.106 * s
        m.box((x, 1.842, 0), (0.153, 0.158, 1.424), CUT, b=0.025)
        z = 0.562 * s
        m.box((0, 0.077, z), (2.546, 0.154, 0.25), OAK, b=0.041)
        for t in BOTH:
            m.box((x, 1.041, 0.562 * t), (0.178, 1.87, 0.18), CUT, b=0.023)
            m.box((x, 1.961, 0.562 * t), (0.189, 0.118, 0.195), TEAL, b=0.025)
            for y in (0.221, 1.708):
                m.box((x, y, 0.562 * t), (0.213, 0.094, 0.217), IRON, b=0.028)
                m.cylinder((x, y, 0.644 * t), (x, y, 0.69 * t), 0.027, GOLD, 6)
            m.beam((x, 0.572, 0.567 * t), (x * 0.69, 0.142, 0.567 * t), 0.086, 0.121, HONEY, ref=Z)
        for level, h in enumerate((0.625, 1.136)):
            m.box((0, h, z), (2.118, 0.129, 0.118), [OAK, HONEY][level])
            for t in BOTH:
                m.box((1.009 * t, h, 0.63 * s), (0.269, 0.055, 0.031), IRON)
                for dx in (-0.086, 0.086):
                    m.cylinder(
                        (1.009 * t + dx, h, 0.633 * s), (1.009 * t + dx, h, 0.659 * s), 0.017, GOLD, 6
                    )
    # Windlass and two leather slings hung on the outside of the rail.
    m.cylinder((-1.244, 1.359, -0.555), (1.328, 1.359, -0.555), 0.071, OAK, 10)
    for s in BOTH:
        x = -0.099 + s * 0.39
        m.cylinder((x - 0.08, 1.359, -0.555), (x + 0.08, 1.359, -0.555), 0.092, IRON, 10)
        sling = [
            V(x, 1.44, -0.555),
            V(x, 1.374, -0.65),
            V(x, 1.18, -0.731),
            V(x, 0.595, -0.802),
            V(x, 0.459, -0.768),
            V(x, 0.434, -0.726),
            V(x, 0.553, -0.701),
            V(x, 1.139, -0.653),
        ]
        belt = Mesh()
        belt.pipe([v - x * X for v in sling], 0.02, "973f2b", 4, ref=X, phase=pi / 4, smooth=False)
        m.put(belt, x * X, scale=(3.82, 1, 1))
        m.box((x, 1.041, -0.762), (0.14, 0.077, 0.043), GOLD)
        m.box((x, 1.048, -0.79), (0.104, 0.037, 0.017), DARK)
        m.cylinder((s * 1.198, 1.359, -0.555), (s * 1.235, 1.359, -0.555), 0.101, IRON, 10)
    m.cylinder((1.259, 1.182, -0.706), (1.259, 1.539, -0.404), 0.029, HONEY, 7)
    # Low block and padded fork for a lifted hoof.
    m.box((0.627, 0.177, 0.828), (0.152, 0.354, 0.148), CUT, b=0.019)
    m.box((0.627, 0.089, 0.787), (0.315, 0.121, 0.458), OAK, b=0.03)
    m.box((0.627, 0.366, 0.829), (0.313, 0.089, 0.197), "ac4a29", b=0.023)
    for s in BOTH:
        m.box((0.627 + s * 0.113, 0.403, 0.829), (0.073, 0.107, 0.17), DARK, R=rot(-s * 25, Z))
    return m


def grindstone():
    m = model()
    h = 0.604
    for s in BOTH:
        z = s * 0.159
        m.box((0, 0.041, z), (0.565, 0.082, 0.105), DARK, b=0.015)
        for t in BOTH:
            m.beam((t * 0.217, 0.053, z), (t * 0.044, h, z), 0.075, 0.077, CUT, ref=Z)
        m.box((0, 0.513, z), (0.392, 0.086, 0.098), HONEY)
        m.box((0, 0.58, z), (0.152, 0.138, 0.089), OAK, b=0.017)
        m.box((0, 0.649, z), (0.143, 0.037, 0.108), IRON, b=0.012)
        m.box((s * 0.187, 0.113, 0), (0.074, 0.065, 0.345), OAK)
        for t in BOTH:
            m.cylinder((0.122 * t, 0.513, 0.191 * s), (0.122 * t, 0.513, 0.219 * s), 0.019, GOLD, 6)
    # Whetstone bevels round into a thin ring of fresh-cut grit.
    m.lathe(
        V(0, h, 0),
        [
            (0.207, -0.081, "ad8c70"),
            (0.267, -0.081, "debd93"),
            (0.292, -0.071, "d8c3a6"),
            (0.303, -0.055, "ebd7ac"),
            (0.303, 0.055, "f3e1bf"),
            (0.292, 0.071, "d8c3a6"),
            (0.267, 0.081, "debd93"),
            (0.207, 0.081, "ad8c70"),
        ],
        18,
        STONE,
        axis=Z,
    )
    m.cylinder((0, h, -0.239), (0, h, 0.257), 0.039, IRON, 10)
    for s in BOTH:
        m.cylinder((0, h, 0.069 * s), (0, h, 0.104 * s), 0.098, IRON, 12)
        m.cylinder((0, h, 0.098 * s), (0, h, 0.119 * s), 0.065, HONEY, 8)
    m.beam((0, h, 0.239), (0.143, h - 0.146, 0.239), 0.039, 0.054, IRON, ref=Z)
    m.cylinder((0.143, h - 0.146, 0.209), (0.143, h - 0.146, 0.416), 0.03, TEAL, 8)
    disc(m, 0.143, h - 0.146, 0.426, 0.038, GOLD, 8, 0.025)
    disc(m, 0, h, 0.269, 0.027, GOLD, 8, 0.026)
    # Oak trough below the wheel.
    m.box((0, 0.263, 0), (0.486, 0.065, 0.288), CUT, b=0.011)
    for s in BOTH:
        m.box((0.231 * s, 0.311, 0), (0.038, 0.123, 0.263), CUT)
        m.box((0, 0.327, 0.103 * s), (0.444, 0.126, 0.03), OAK)
    m.box((0, 0.307, 0), (0.434, 0.038, 0.19), "347773")
    return m


def farrier_rack():
    """Peg rail, two hammers, pincers and rake."""
    m = model()
    for s in BOTH:
        x = 0.593 * s
        m.box((x, 0.048, 0), (0.148, 0.096, 0.663), OAK, b=0.018)
        m.box((x, 0.805, -0.031), (0.109, 1.511, 0.125), CUT, b=0.018)
        m.box((x, 1.532, -0.031), (0.133, 0.136, 0.152), TEAL, b=0.024)
        m.beam((x, 0.081, 0.282), (x, 0.482, 0.015), 0.061, 0.059, HONEY, ref=X)
        m.beam((x, 0.081, -0.288), (x, 0.482, -0.05), 0.061, 0.059, HONEY, ref=X)
    m.box((0, 0.156, 0), (1.172, 0.104, 0.28), DARK)
    for i, y in enumerate((0.478, 1.232, 1.382)):
        m.box((0, y, -0.026), (1.392, 0.132, 0.081), tint(HONEY, 1 - 0.095 * i))
        for s in BOTH:
            stud(m, 0.59 * s, y, 0.059, 0.026)
    for j, x in enumerate((-0.411, -0.136, 0.136, 0.411)):
        for d in BOTH:
            m.cylinder((x + 0.052 * d, 1.251, 0.003), (x + 0.052 * d, 1.274, 0.252), 0.018, IRON, 8)
            disc(m, x + 0.052 * d, 1.284, 0.258, 0.025, GOLD, 7, 0.036)
        if j <= 1:
            m.cylinder((x, 0.549 - 0.265 * j, 0.15), (x, 1.417, 0.15), 0.032, CUT, 8)
            m.cylinder((x, 0.519 - 0.265 * j, 0.15), (x, 0.757 - 0.265 * j, 0.15), 0.038, [TEAL, RED][j], 8)
            m.box((x, 1.343, 0.149), (0.229, 0.119, 0.124), IRON, b=0.025)
            for d in BOTH:
                m.box((x + d * 0.108, 1.343, 0.15), (0.038, 0.099, 0.107), "88808a", b=0.012)
        elif j == 2:
            for d in BOTH:
                jaw = [
                    (x + 0.083 * d, 0.55),
                    (x - 0.047 * d, 1.295),
                    (x - 0.091 * d, 1.371),
                    (x - 0.019 * d, 1.46),
                ]
                m.pipe([(a, b, 0.15 + 0.019 * d) for a, b in jaw], 0.021, IRON, n=6, ref=Z, smooth=False)
            disc(m, x, 1.025, 0.201, 0.044, GOLD, 8, 0.098)
        else:
            m.cylinder((x, 0.233, 0.15), (x, 1.329, 0.15), 0.026, CUT, 8)
            m.box((x, 1.303, 0.15), (0.216, 0.042, 0.056), IRON)
            for i in range(4):
                m.box((x + (i - 1.5) * 0.058, 1.402, 0.155), (0.023, 0.187, 0.033), IRON)
    return m


MODELS = {
    "wk-chicken": {"russet": fowl, "cream": partial(fowl, True), "rooster": partial(fowl, False, True)},
    "wk-pig": {"pink": pig, "spotted": partial(pig, True)},
    "wk-henhouse": {None: henhouse},
    "wk-log-store": {"stacked": woodpile, "empty": partial(woodpile, False)},
    "wk-wheelbarrow": {"empty": barrow, "firewood": partial(barrow, True)},
    "wk-shoeing-frame": {None: travis},
    "wk-grindstone": {None: grindstone},
    "wk-farrier-rack": {None: farrier_rack},
}

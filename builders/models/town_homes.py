"""Freestanding homes for the village. Rebuild with town_life.py."""

import streets as s
import thimblewick as t
from mesh import Mesh, V, X, Z, rot, tint
from shops import shop_door
from thimblewick import (
    BOTH,
    CUT,
    HONEY,
    INK,
    LIGHT,
    LIME,
    OAK,
    STONE,
    TEAL,
    disc,
    flowerbox,
    lantern,
    panel,
    porthole,
    window,
)
from town_civic import archlight
from town_finish import cap
from town_parts import (
    BERRY,
    BLUE,
    BRICK,
    CLAY,
    COOL,
    COPPER,
    GREEN,
    PLUM,
    ROSE,
    SAGE,
    SAND,
    SLATE,
    WARM,
    Block,
    canopy,
    entry,
    pilaster,
    row,
    sash,
    service,
)
from town_trades import stair


def bay(a, x, c=TEAL):
    """Box bay with two narrow return lights and a three-sided hood."""
    m = Mesh()
    m.box((0, 1.187, 0.332), (2.176, 2.348, 0.836), c)
    m.box((0, 0.183, 0.42225), (2.289, 0.366, 0.7175), STONE)
    t.light(m, 0, 1.496, 0.788, 1.959, 1.544, WARM, 3, 2)
    for j in BOTH:
        side = Mesh()
        t.light(side, -j * 0.411, 1.496, 0.047, 0.591, 1.544, COOL, 1, 2)
        t.elevation(m, side, j * 90, 1.088)
    panel(m, 0, 0.651, 0.89, 2.289, 0.121, 0.941, HONEY)
    hood = Mesh()
    cap(hood, 2.611, 1.964, 2.542, 0.543, SLATE, rows=3)
    m.put(hood, 0.1 * Z)
    a.put(m, x * X)


def villa(*, plan=False):
    b = Block(8.628, 5.991, 6.156, 2.145, SLATE, LIME, "hip", bands=(3.421,))
    if not plan or plan == "neglected":
        b.knees(b.f, b.r, b.l, b.b, reach=0.799, rise=0.691)
    for k in BOTH:
        bay(b.f, k * 2.526, TEAL)
        sash(
            b.f,
            k * 2.526,
            4.767,
            1.368,
            1.49,
            paint=TEAL,
            box=True,
            loose=19 if k > 0 and plan in ("neglected", "derelict") else 0,
        )
        b.stack(k * 2.757, -0.151)
    archlight(b.f, 0, 4.003, 0.584, 4.942)
    s.round_door(b.f, 0, 0.171, 1.396, 2.722, BERRY, stones=True)
    b.f.box((0, 0.091, 0.617), (2.527, 0.182, 1.101), STONE)
    canopy(b.f, 0, 2.319, 2.942, 1.508, COPPER, (-1.019, 1.019), 0.338)
    service(b, xs=(-2.527, 2.527), side=(-1.383, 1.383))
    for a in b.sides:
        row(a, (-1.383, 1.383), 4.781, 1.092, 1.509)
    row(b.b, (-2.527, 0, 2.527), 4.781, 1.241, 1.532)
    return b if plan else b.finish()


def dormer(m, x, z, y, c):
    q = Mesh()
    s.pitched(
        q,
        1.498,
        2.452,
        2.733,
        s.curve(0.948, y + 0.938, y + 1.612, 4),
        s.palette(c),
        LIME,
        bottom=y - 0.196,
    )
    wall = Mesh()
    window(wall, 0, y + 0.398, 1.038, 0.771)
    t.elevation(q, wall, 0, 1.226)

    m.put(q, V(x, 0, z - 1.226))


def duplex():
    b = Block(9.411, 5.581, 3.649, 2.876, CLAY, SAND, sweep=0.951)
    b.knees(b.f, b.r, b.l, b.b, reach=0.677, rise=0.686)
    for k, c in ((-1, TEAL), (1, BERRY)):
        entry(b.f, k * 1.086, c, "shop")
        sash(b.f, k * 3.194, 1.629, 1.394, 1.426, paint=c, box=True)
        canopy(b.f, k * 1.086, 1.924, 2.853, 0.847, SLATE, fall=0.252)
        entry(b.b, -k * 1.042, c, "service")
        sash(b.b, -k * 3.19, 1.524, 1.306, 1.322, paint=c)
        dormer(b.m, k * 2.377, 2.633, 3.883, CLAY)
    pilaster(b.f, 0, 3.495)
    b.stack(0, -0.453)
    b.attic()
    for side in b.sides:
        row(side, (-1.304, 1.304), 1.72, 1.163, 1.48)
    return b.finish()


def balustrade(a, x, y, z, w, c=INK, n=9):
    for i in range(n):
        u = x + (i / (n - 1) - 0.5) * w
        a.box((u, y + 0.418, z), (0.071, 0.854, 0.076), c, skip="yY")
    a.box((x, y + 0.818, z), (w + 0.164, 0.118, 0.137), HONEY)
    a.box((x, y + 0.177, z), (w + 0.083, 0.087, 0.093), CUT)


def boarding_house():
    b = Block(7.73, 5.23, 8.329, 1.633, PLUM, SAGE, bands=(2.885, 5.57), rows=6)
    b.knees(b.r, b.l, b.b, reach=0.741, rise=0.639)
    a = b.f
    entry(a, 0, BERRY)
    entry(b.b, 0, INK, "service")
    for j, y in enumerate((1.444, 4.26, 6.976)):
        for w in b.sides:
            row(w, (-1.202, 1.202), y, 1.067, 1.331, c=WARM if j != 1 else COOL)
        row(b.b, (-2.338, 2.338), y)
        row(a, (-2.36, 2.36), y, 1.558, 1.521)
        if j:
            sash(b.b, 0, y, 1.011, 1.312, COOL)
            base = 2.835 + (j - 1) * 2.691
            panel(a, 0, base, 1.286, 7.566, 0.194, 1.352, CUT)
            t.door(a, 0, base + 0.094, 1.074, 2.085, BERRY, True)
            balustrade(a, 0, base + 0.071, 1.149, 7.123, n=21)
            for k in BOTH:
                panel(a, k * 3.547, base + 0.875, 1.179, 0.119, 0.124, 1.227, HONEY)
    for x in (-3.592, -1.17, 1.17, 3.592):
        a.box((x, 4.09, 1.088), (0.16, 7.9, 0.155), INK)
        a.box((x, 0.241, 1.088), (0.27, 0.482, 0.268), STONE)
        for v in (2.557, 5.266, 7.912):
            a.box((x, v, 1.088), (0.257, 0.18, 0.231), HONEY)
    canopy(a, 0, 7.71, 7.981, 1.415, PLUM, fall=0.23, rows=3)
    b.attic()
    b.stack(-2.437, -0.643, False)
    for x in (-2.338, 2.338):
        flowerbox(b.b, x, 3.412, 1.092, True)
    for x in (-1.502, 1.502):
        lantern(a, x, 2.059, True)
    return b.finish()


def courtyard():
    b = Block(12.677, 4.567, 8.146, 1.46, CLAY, ROSE, "hip", bands=(2.816, 5.449), rows=5)
    b.knees(b.b, b.r, b.l, reach=0.681, rise=0.559)
    for j in range(3):
        y = 1.51 + 2.61 * j
        row(b.b, (-4.664, -2.343, 2.343, 4.664), y)
        row(b.f, (-1.67, 1.67), y)
        if j:
            sash(b.f, 0, y, 0.848, 1.168, COOL)
            sash(b.b, 0, y, 0.842, 1.119)
        else:
            entry(b.f, 0, BLUE)
            lantern(b.f, -0.956, 2.128, True)
            entry(b.b, 0, INK, "service")
        if j == 2:
            row(b.f, (-4.586, 4.586), y + 0.258, 1.561, 1.213)
        for side in b.sides:
            sash(side, 0, y, 1.305, 1.191)
    m = b.finish()
    for k in BOTH:
        wing = Block(3.472, 4.781, 5.216, 1.112, CLAY, LIME, "hip", bands=(2.717,), rows=4)
        for j in range(2):
            y = 1.452 + 2.471 * j
            sash(wing.f, 0, y, 1.434, 1.239, paint=BLUE, box=j == 0)
            sash(wing.r if k > 0 else wing.l, 0, y, 1.21, 1.212)
            inside = wing.l if k > 0 else wing.r
            if j:
                sash(inside, 0, y, 1.133, 1.173)
            else:
                entry(inside, 0, BLUE, "service")
        m.put(wing.finish(), V(k * 4.496, 0.006, 4.493))
    return m


def stair_house():
    b = Block(5.49, 6.59, 5.717, 1.846, SLATE, SAND, "gable", bands=(2.889,))
    b.knees(b.f, b.l, b.b, reach=0.591, rise=0.62)
    a = b.f
    entry(a, -1.416, GREEN)
    sash(a, 1.063, 1.574, 1.27, 1.367, paint=GREEN, box=True)
    row(a, (-1.217, 1.217), 4.263, 1.246, 1.442, paint=GREEN)
    b.attic()
    entry(b.b, 0, GREEN, "service")
    row(b.b, (-1.537, 1.537))
    row(b.b, (-1.169, 1.169), 4.26)
    for y in (1.61, 4.29):
        row(b.l, (-2.037, 0, 2.037), y, 1.068, 1.282)
    # Run the stair along the side street, with a separate upper entrance.
    a = b.r
    row(a, (-2.02, 0, 2.02), 1.455, 0.896, 1.12, c=COOL)
    row(a, (0.16, 2.032), 4.266, 1.063, 1.235)
    t.door(a, -2.113, 2.942, 1.14, 2.201, GREEN)
    panel(a, -2.126, 2.847, 1.648, 2.198, 0.202, 1.677, OAK)
    stair(a, -1.03, 2.94)
    balustrade(a, -2.125, 2.941, 1.513, 1.895, n=7)
    panel(a, -3.069, 3.755, 1.604, 0.124, 0.136, 1.626, HONEY)
    for j in range(5):
        a.box((-3.069, 3.344, 0.223 + j * 0.278), (0.077, 0.835, 0.068), INK)
    for x in (-3.066, -1.196):
        a.beam((x, 2.124, 1.595), (x, 2.812, 0.961), 0.11, 0.121, CUT, X)
    canopy(a, -2.112, 2.251, 5.163, 1.768, COPPER, (-3.066, -1.196), 0.317)
    b.stack(0.928, -2.144)
    flowerbox(b.b, 1.169, 3.419, 1.112, True)
    return b.finish()


def manor():
    b = Block(11.426, 6.489, 6.339, 2.261, PLUM, LIME, "hip", bands=(3.252,), rows=6)
    b.knees(b.b, *b.sides, reach=0.816, rise=0.778)
    entry(b.f, 0, BERRY, w=1.407)
    entry(b.b, 0, BERRY, "service")
    for j in range(2):
        y = 1.647 + 3.071 * j
        row(b.b, (-4.474, -2.259, 2.259, 4.474), y, 1.184, 1.539)
        if j:
            sash(b.b, 0, y, 1.423, 1.611)
        for side in b.sides:
            row(side, (-1.494, 1.494), y, 1.197, 1.532)
    for k in BOTH:
        archlight(b.f, k * 1.239, 3.788, 0.593, 5.031)
        b.stack(k * 3.663, -0.867, False)
        lantern(b.f, k * 1.229, 2.023, True)
    canopy(b.f, 0, 4.106, 2.747, 1.939, PLUM, (-1.698, 1.698), 0.482)
    m = b.finish()
    for k in BOTH:
        pavilion = Block(3.471, 3.642, 6.758, 3.239, PLUM, SAND, "hip", bands=(3.246,), rows=6)
        for y in (1.688, 4.843):
            sash(pavilion.f, 0, y, 1.386, 1.81, paint=BERRY)
            for side in pavilion.sides:
                sash(side, -k * 0.046, y, 1.008, 1.573)
        m.put(pavilion.finish(), V(k * 4.039, 0.008, 4.528))
    return m


def bungalow(*, plan=False):
    b = Block(8.329, 5.688, 3.427, 1.836, "55786c", SAGE, "hip")
    if not plan or plan == "neglected":
        b.knees(b.b, b.r, b.l, reach=0.639, rise=0.543)
    a = b.f

    shop_door(a, -0.687, 0.218, TEAL, False)
    sash(a, -2.603, 1.613, 1.217, 1.361, paint=TEAL)
    row(a, (1.214, 2.957), 1.631, 1.262, 1.387, box=True)
    canopy(a, 0, 8.406, 2.631, 1.952, "57776b", (-3.957, -1.67, 0.314, 3.978), 0.48, rows=5, base=0.141)
    panel(a, 0, 0.076, 2.04, 8.381, 0.152, 1.976, STONE)
    for i in range(7):
        a.box((0, 0.179, 0.223 + i * 0.268), (8.297, 0.076, 0.262), tint(HONEY, 0.901 + i % 3 * 0.048))
    balustrade(a, -2.82, 0.216, 1.754, 2.098, TEAL)
    balustrade(a, 2.147, 0.216, 1.754, 3.464, TEAL, 14)
    # Two pots frame the gap in the porch railing.
    for x in (-1.353, -0.029):
        s.pot(a, V(x, 0.217, 1.762), 0.531, 0.218, BRICK)
    for k in BOTH:
        if plan in ("derelict", "overgrown"):
            continue
        x = -3.957 if k < 0 else 3.978
        t.vine(
            a,
            [
                V(x + u, h, 1.888)
                for u, h in (
                    (0, 0.53),
                    (0.064, 0.813),
                    (-0.056, 1.071),
                    (0.057, 1.346),
                    (-0.047, 1.638),
                    (0.071, 1.969),
                    (0, 2.268),
                    (-k * 0.276, 2.399),
                    (-k * 0.546, 2.341),
                )
            ],
            berry=BERRY,
        )
    service(b, xs=(-2.397, 2.397), side=(-1.374, 1.374))
    for side in b.sides:
        flowerbox(side, -1.374, 0.711, 1.013)
    b.stack(2.511, -0.591)
    return b if plan else b.finish()


def studio():
    b = Block(4.29, 5.327, 5.51, 2.414, COPPER, ROSE, "gable", bands=(2.94,), sweep=-0.301)
    b.knees(b.b, b.l, reach=0.698, rise=0.673)
    row(b.f, (-0.963, 0.963), 1.493, 1.119, 1.319, paint=BLUE)
    row(b.l, (-1.236, 1.236))
    row(b.l, (-1.236, 1.236), 4.257, 1.234, 1.483)
    row(b.b, (-0.952, 0.952), 4.271, 1.089, 1.361)
    row(b.b, (-0.952, 0.952), 1.516, 0.992, 1.192)
    b.attic([b.b])
    # A broad north-facing studio light under a curved gable.
    t.light(b.f, 0, 4.231, 0.114, 3.494, 2.054, COOL, 6, 3)
    panel(b.f, 0, 3.191, 0.265, 3.831, 0.128, 0.292, BLUE)
    porthole(b.f, 0, 6.407, 0.105, 0.713, False, False)
    panel(b.f, 0, 6.407, 0.251, 0.084, 1.166, 0.065, OAK)
    b.stack(-0.93, -1.493)
    w = Block(3.283, 4.371, 3.604, 1.258, SLATE, LIME, "hip")
    entry(w.f, 0, BLUE)
    row(w.r, (-0.976, 0.976), 1.677, 0.97, 1.288, box=True)
    sash(w.b, 0, 1.588, 1.284, 1.474)
    m = b.finish()
    m.put(w.finish(), V(3.696, 0.006, -0.127))
    # A miniature landscape in a frame on the easel.
    a = Mesh()
    for k in BOTH:
        a.beam((k * 0.619, 0.025, 0.09), (0, 1.933, 0.076), 0.073, 0.084, CUT, Z)
    a.beam((0, 0.026, -0.531), (0, 1.861, 0.088), 0.087, 0.077, CUT, X)
    for x, z in ((-0.619, 0.09), (0.619, 0.09), (0, -0.531)):
        a.box((x, 0.027, z), (0.11, 0.054, 0.104), OAK)
    a.box((0, 1.167, 0.196), (1.266, 0.991, 0.162), OAK)
    a.box((0, 0.657, 0.182), (1.474, 0.1, 0.302), HONEY)
    a.plane(V(0, 1.167, 0.281), 1.107, 0.857, "83c3cb")
    disc(a, 0.222, 1.381, 0.292, 0.128, LIGHT, 10, 0.026)
    a.face([V(x, y, 0.298) for x, y in ((-0.55, 0.753), (-0.075, 1.326), (0.552, 0.753))], GREEN, Z)
    a.face(
        [V(x, y, 0.302) for x, y in ((-0.553, 0.748), (-0.553, 1.049), (0.553, 0.919), (0.553, 0.748))],
        "88a740",
        Z,
    )
    m.put(a, V(-1.018, 0, 3.462), rot(16))
    return m


PLANS = [
    (
        "villa",
        villa,
        "Double-fronted villa",
        "villa house residential bay windows shutters",
        "Two glazed bays and paired chimney pots frame the arched entrance to a tall family home.",
        (28, 16),
    ),
    (
        "duplex",
        duplex,
        "Dormer duplex",
        "duplex two family house residential semidetached",
        "Two separate front doors and twin dormer windows share a sweeping clay roof.",
        (-25, 18),
    ),
    (
        "boarding-house",
        boarding_house,
        "Boarding house",
        "boarding house lodging guest rooms balconies residential",
        "Deep timber galleries shelter the front doors of this three-storey lodging house.",
        (27, 15),
    ),
    (
        "courtyard-flats",
        courtyard,
        "Courtyard flats",
        "courtyard apartments housing flats residential",
        "Low wings enclose a shared entrance court in front of a three-storey block of flats.",
        (20, 23),
    ),
    (
        "stair-house",
        stair_house,
        "Side stair house",
        "house stair flats residential housing",
        "An outside stair leads from the lane to a sheltered landing for the upper flat.",
        (58, 16),
    ),
    (
        "manor",
        manor,
        "Garden manor",
        "manor mansion estate country house residential",
        "Steep pavilion roofs rise on either side of the sheltered entrance court.",
        (22, 16),
    ),
    (
        "garden-bungalow",
        bungalow,
        "Garden bungalow",
        "bungalow veranda house garden porch residential",
        "A low green hip roof extends out over a railed veranda with window boxes and clay pots.",
        (-31, 19),
    ),
    (
        "artist-house",
        studio,
        "Artist’s house",
        "artist studio house painting easel residential",
        "A landscape on a wooden easel stands below the big studio window and round attic light.",
        (-29, 16),
    ),
]

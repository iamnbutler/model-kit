"""A two-sided oak and plaster shell for a cutaway inn. Floor tiles centre on the grid.
Wall centres sit half a tile from the floor centres. Mount perpendicular walls at 90°.
"""

import itertools

from handpaint import ease, lay, noise, np, ramp, shade, spin
from inn import model
from inn_finish import DARK, OAK, Piece, board, stone, stud

FLAGS = ("696976", "727583", "696977", "7e7d85", "767480", "7a7680", "6c6d77")
PUCE = ("8c5541", "965738", "884c32", "7c4730", "93563a", "8b5039")


def lime(s):
    n = noise(s.w, 2.2, 4, 3)
    shade_line = ease(1.38, 1.65, s.y) + ease(0.22, 0, s.y)
    c = shade(s.fill("e0cdaa"), 0.042 * n + 0.019 * noise(s.p, 29, 8))
    c = lay(c, "a6846b", 0.23 * ease(0.71, 1.1, n + 0.035 * noise(s.w, 11, 1)))
    return lay(c, "766077", 0.29 * shade_line)


def pane(s):
    """Soft pale sky seen through old amber glass, deeper in the glazing rebates."""
    x, y = s.p[:, 0], s.p[:, 1]
    a = (x + 0.375) / 0.25
    b = y / 0.3
    r = np.minimum(abs(a - np.round(a)), abs(b - np.round(b)))
    q = noise(s.w, 1.7, 2) * 0.13 + noise(s.w, 13, 2) * 0.046
    c = ramp(y + q, (0, "b96332"), (0.46, "eda246"), (0.87, "f7c874"), (1.22, "ffe8a2"))
    c = lay(c, "91402b", 0.67 * ease(0.19, 0.012, r))
    return lay(c, "fff3cc", 0.19 * ease(0.09, 0.06, abs(x * 0.72 + y - 0.88)))


def panel(m):
    for j in range(6):
        m.box(((j - 2.5) / 6, 0.046, 0.037), (1 / 6, 0.462, 0.032), board(PUCE[j], "y", j + 8, True), 0.004)
    for y in (0.0, 0.444):
        m.box((0, y, 0.038), (1, 0.077, 0.044), board(DARK), 0.005)
    m.box((0, 0.495, 0.046), (0.994, 0.033, 0.028), board("aa6538"), 0.004)


def sash(m):
    for x in (-0.375, 0.375):
        m.box((x, 0.643, 0.03), (0.064, 1.313, 0.055), board(DARK, "y", 4), 0.006)
    for x in (-0.125, 0.125):
        m.box((x, 0.703, 0.025), (0.031, 1.204, 0.046), board("74412b", "y", 1), 0.004)
    for i in range(1, 4):
        m.box((0, 0.69 + i * 0.3, 0.022), (0.75, 0.026, 0.039), board("653926", "x", i), 0.003)
    for h in (0.644, 1.874):
        m.box((0, h, 0.032), (0.874, 0.083, 0.036), board(OAK, "x", 5, True), 0.007)
        for x in (-0.374, 0.374):
            stud(m, (x, h + 0.041, 0.049), 0.018, gold=False)
    m.box((0, 0.611, 0.038), (0.919, 0.042, 0.043), board("a4673a"), 0.005)


@model(
    "wall",
    "Inn wall",
    "Architecture/Walls",
    "wall window",
    "wood plaster stone",
    (25, 14),
    "A metre of double-sided wall. Centre it on the edge of a tile. Both faces have 6 cm of relief "
    "from the centreline. Posts cover the ends at corners.",
    states={
        "plaster": "Lime plaster between oak rails with a low panelled dado.",
        "window": "Twelve warm leaded panes set above the panelling.",
        "stone": "Cool ashlar, with deep joints to catch the firelight.",
        "doorway": "A clear opening 0.94 m wide to walk through, with an oak head and jambs.",
    },
)
def wall(state):
    m = Piece(512, ao=0.085)
    m.box((0, 2.02, 0), (1, 0.18, 0.12), board("70412f", "x", 6, True), 0.009)
    m.socket("beam", (0, 2.02, 0))
    if state == "stone":
        m.box((0, 0, 0), (0.973, 2.035, 0.071), stone(8, "4d4753"), 0.007, density=0.4)
        for j in range(8):
            ends = (-0.5, 0.07, 0.5) if j % 2 else (-0.5, -0.316, -0.013, 0.334, 0.5)
            for i, (a, b) in enumerate(itertools.pairwise(ends)):
                seed = i + j * 7
                m.box(
                    ((a + b) / 2, j * 0.2525, 0),
                    (b - a, 0.2525, 0.12 - 0.002 * (seed % 3)),
                    stone(seed, FLAGS[(i * 3 + j * 2) % 7]),
                    0.017,
                )
        m.socket("shelf", (0, 1.24, 0.06))
        return m
    for side in (-1, 1):
        x = 0.485 if state == "doorway" else 0.48
        m.box((side * x, 0, 0), (2 * (0.5 - x), 2.024, 0.116), board("76422e", "y", side + 2, True), 0.006)
    if state == "doorway":
        m.socket("threshold", (0, 0, 0))
        return m
    m.box((0, 0, 0), (0.932, 0.5, 0.061), board(DARK), 0.003, density=0.4)
    if state == "plaster":
        m.box((0, 0.486, 0), (0.935, 1.538, 0.08), lime, 0.007)
        m.socket("shelf", (0, 1.24, 0.04))
        m.socket("lamp", (0, 1.66, 0.04))
    else:
        m.box((0, 0.703, 0), (0.75, 1.2, 0.023), pane, 0.003, mat="glow", density=1.23)
        for x in (-0.413, 0.413):
            m.box((x, 0.59, 0), (0.103, 1.422, 0.078), lime, 0.005)
        for y, h in ((0.478, 0.221), (1.883, 0.146)):
            m.box((0, y, 0), (0.942, h, 0.077), lime, 0.006)
    for yaw in (0, 180):
        with m.at(R=spin(yaw)):
            panel(m)
            if state == "window":
                sash(m)
            else:
                for side in (-1, 1):
                    m.beam(
                        (side * 0.467, 1.669, 0.032),
                        (side * 0.158, 2.033, 0.032),
                        0.079,
                        0.05,
                        board("77442f", "y", 6),
                    )
    return m


@model(
    "floor",
    "Inn floor tile",
    "Architecture/Floors & ceilings",
    "floor tile",
    "wood stone",
    (23, 48),
    "Square metre tile with its pivot on the walking surface. Repeat on whole metres.",
    states={
        "boards": "Wide chestnut boards with knots, split grain and dark peg marks.",
        "flags": "Cool worn flagstones with clipped joints.",
    },
)
def floor(state):
    m = Piece(384, ao=0.054)
    m.box((0, -0.1, 0), (0.989, 0.062, 0.989), stone(5, "443843"), 0.004, density=0.35)
    if state == "flags":
        for i in range(3):
            ends = (-0.5, -0.263, 0.25, 0.5) if i == 1 else (-0.5, 0.04 - i * 0.041, 0.5)
            for j, (a, b) in enumerate(itertools.pairwise(ends)):
                m.box(
                    ((a + b) * 0.5, -0.055, (i - 1) / 3),
                    (b - a, 0.055, 1 / 3),
                    stone(3 * i + j, FLAGS[(j + 3 * i) % 7]),
                    0.009,
                )
    else:
        for j in range(5):
            timber = board(PUCE[j], "x", j + 1, j % 2 == 0)

            def floorboard(s, paint=timber):
                c = paint(s)
                d = np.hypot(abs(s.x) - 0.45, abs(s.z) - 0.061)
                c = lay(c, "e5ac66", 0.68 * ease(0.019, 0.007, d))
                return lay(c, "382734", 0.86 * ease(0.014, 0.006, d))

            m.box((0, -0.057, (j - 2) * 0.2), (1, 0.057, 0.2), floorboard, 0.005)
    m.socket("floor", (0, 0, 0))
    return m


@model(
    "post",
    "Pegged inn post",
    "Architecture/Columns & beams",
    "post column",
    "wood iron stone",
    (25, 16),
    "A pegged oak upright with a stone shoe. Centre on the join of two walls or the corner of a room.",
)
def post():
    m = Piece(320, ao=0.06)
    m.box((0, 0, 0), (0.211, 0.212, 0.211), stone(7, "71646a"), 0.014)
    m.box((0, 0.191, 0), (0.169, 1.97, 0.169), board("7a462d", "y", 16, True), 0.012)
    for y in (0.197, 1.869):
        m.box((0, y, 0), (0.186, 0.088, 0.186), stone(7, "423940"), 0.006)
        for n in range(4):
            with m.at(R=spin(n * 90)):
                stud(m, (0, y + 0.043, 0.091), 0.017)
    m.box((0, 1.95, 0), (0.202, 0.25, 0.202), board(DARK, "y", 9), 0.014)
    m.box((0, 2.073, 0), (0.224, 0.056, 0.224), board(OAK), 0.006)
    m.socket("capital", (0, 2.2, 0))
    return m


@model(
    "lintel",
    "Tavern service beam",
    "Architecture/Columns & beams",
    "beam lintel",
    "wood iron brass",
    (19, 17),
    "An overhead oak beam between posts. Lay it along X. The main beam clears 1.99 m. "
    "Hang a lamp or utensils at the underside socket.",
)
def lintel():
    m = Piece(320, ao=0.05)
    m.box((0, 1.99, 0), (1, 0.21, 0.162), board("854a2e", "x", 2, True), 0.01)
    for x in (-0.387, 0.387):
        m.box((x, 1.982, 0), (0.076, 0.218, 0.184), stone(0, "483b41"), 0.005)
        for yaw in (0, 180):
            with m.at(R=spin(yaw)):
                stud(m, (x, 2.086, 0.09), 0.022)
    m.socket("underside", (0, 1.99, 0))
    return m

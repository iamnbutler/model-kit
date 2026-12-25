"""Civic landmarks. Rebuild with town_life.py."""

from math import cos, pi, sin

import streets as s
import thimblewick as t
from mesh import Mesh, V, Y, Z, rot
from thimblewick import (
    BOTH,
    CUT,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIGHT,
    LIME,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    disc,
    lantern,
    panel,
    porthole,
)
from town_finish import cap, cut_beam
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
    badge,
    canopy,
    entry,
    line,
    pilaster,
    row,
    sash,
    service,
)


def archlight(a, x, base=1, r=0.622, spring=2.65, c=WARM):
    s.arch(a, x, base, r + 0.119, spring, 0.094, 0.146, OAK)
    s.arch(a, x, base + 0.066, r, spring, 0.118, 0.063, c)
    panel(a, x, base, 0.208, 2 * r + 0.392, 0.126, 0.238, CUT)
    panel(a, x, (base + spring) / 2, 0.153, 0.065, spring - base, 0.072, OAK)
    for v in ((base + spring) / 2, spring):
        panel(a, x, v, 0.176, r * 2 + 0.094, 0.075, 0.066, OAK)
    for j in (-1, 0, 1):
        a.beam(
            (x, spring, 0.137 + j * 0.006),
            (x + j * 0.709 * r, spring + r * (0.71 if j else 1), 0.137 + j * 0.006),
            0.048,
            0.036,
            OAK,
            Z,
        )


def school():
    b = Block(10.2, 5.16, 3.792, 2, CLAY, SAND, sweep=0.2)
    for x in (-4, -2.235, 2.235, 4):
        archlight(b.f, x, 0.865, 0.583, 2.392)
    row(b.b, (-4, -2.09, 2.09, 4), 1.894, 1.24, 1.997)
    entry(b.b, 0, GREEN, "service")
    for a in b.sides:
        row(a, (-1.15, 1.15), 1.879, 1.36, 1.957)
    for k in BOTH:
        pilaster(b.f, k * 3.13, 3.62)
        cut_beam(b.f, k * 4.985, 2.789, 0.173, 0.821, 0.891, -k)
        cut_beam(b.f, k * 3.139, 2.841, 0.166, 0.804, 0.799, k)
        cut_beam(b.f, k * 3.139, 2.841, 0.166, 0.804, 0.799, -k)
    b.attic()
    b.stack(-4.14, 0.293, False)
    porch = Block(2.58, 2.44, 3.433, 1.43, SLATE, LIME, "gable", rows=4)
    entry(porch.f, 0, GREEN, w=1.37)
    for a in porch.sides:
        sash(a, -0.08, 1.847, 0.6, 1.144)
    panel(porch.f, 0, 2.89, 0.145, 1.847, 0.49, 0.173, CUT)
    panel(porch.f, 0, 2.89, 0.168, 1.707, 0.37, 0.077, INK)
    for i, c in enumerate((RED, GOLD, "69b998", COOL, LINEN)):
        panel(porch.f, (i - 2) * 0.295, 2.89, 0.196, 0.194, 0.221, 0.067, c)
    porthole(porch.f, 0, 3.874, 0.099, 0.321, True)
    for k in BOTH:
        cut_beam(porch.f, k * 1.179, 2.648, 0.133, 0.674, 0.342, -k, CUT)
    m = b.finish()
    m.put(porch.finish(), V(0, 0.008, 3.301))
    # Open bell frame straddles the porch ridge
    for u in BOTH:
        for v in BOTH:
            m.box((u * 0.52, 4.976, 3.367 + v * 0.457), (0.129, 1.564, 0.137), OAK)
    m.box((0, 5.642, 3.367), (1.229, 0.174, 1.174), CUT)
    m.lathe(
        V(0, 4.976, 3.367),
        [(0.317, 0), (0.312, 0.086), (0.224, 0.184), (0.17, 0.452), (0.081, 0.545), (0.056, 0.75)],
        10,
        GOLD,
    )
    m.cylinder(V(0, 4.896, 3.367), V(0, 5.032, 3.367), 0.076, IRON)
    hood = Mesh()
    cap(hood, 1.526, 1.426, 5.877, 0.678, SLATE, rows=3)
    m.put(hood, 3.367 * Z)
    return m


def volume(a):
    for k in BOTH:
        a.face(
            [
                V(k * x, y, 0.111)
                for x, y in ((0.032, -0.49), (0.623, -0.289), (0.623, 0.493), (0.032, 0.28))
            ],
            LINEN,
            Z,
        )
        line(a, k * 0.048, -0.561, k * 0.674, -0.332, GOLD, 0.061, 0.126)
        for y in (-0.2, 0.025, 0.24):
            line(a, k * 0.151, y - 0.105, k * 0.477, y, BRICK, 0.044, 0.137)


def library():
    b = Block(8.2, 6.09, 5.231, 2.12, COPPER, ROSE, "hip", bands=(3.718,))
    b.knees(*b.sides, reach=0.421, rise=0.316)
    a = b.f
    for k in BOTH:
        archlight(a, 2.516 * k, 0.737, 0.871, 2.48)
        pilaster(a, k * 1.348, 5.063)
        for i, c in enumerate((INK, BERRY, HONEY, BLUE, RED, TEAL, "896037", INK)):
            panel(
                a,
                k * 2.516 + (i - 3.5) * 0.185,
                1.031 + i % 3 * 0.0265,
                0.217,
                0.153,
                0.484 + i % 3 * 0.053,
                0.123,
                c,
            )
            panel(a, k * 2.516 + (i - 3.5) * 0.185, 1.024, 0.231, 0.129, 0.041, 0.032, LIGHT)
        row(a, [k * 2.549], 4.375, 1.41, 0.782)
    s.round_door(a, 0, 0.148, 1.453, 2.734, BERRY, stones=True)
    a.box((0, 0.074, 0.358), (1.91, 0.148, 0.584), STONE)
    panel(a, 0, 3.086, 0.317, 2.28, 0.159, 0.339, CUT)
    badge(a, 0, 4.108, 0.744, INK, volume, 0.238)
    for a in b.sides:
        for x in (-1.827, 0, 1.827):
            archlight(a, x, 0.866, 0.586, 2.479, COOL if x == 0 else WARM)
        row(a, (-1.828, 0, 1.828), 4.38, 1.1, 0.662)
    row(b.b, (-2.627, 2.627), 1.918, 1.45, 2)
    row(b.b, (-2.627, 0, 2.627), 4.393, 1.384, 0.716)
    entry(b.b, 0, BERRY, "service")
    return b.finish()


def scales(a):
    line(a, 0, -0.47, 0, 0.63, GOLD, 0.097)
    line(a, -0.636, 0.284, 0.636, 0.284, LIGHT, 0.087, 0.173)
    line(a, -0.362, -0.484, 0.362, -0.484, GOLD, 0.11, 0.21)
    for k in BOTH:
        x = 0.443 * k
        for j in BOTH:
            line(a, x, 0.263, x + 0.204 * j, -0.159, LINEN, 0.033, 0.186 + j * 0.005)
        a.face(
            [
                V(x + u, v, 0.221)
                for u, v in ((-0.262, -0.141), (-0.138, -0.315), (0.138, -0.315), (0.262, -0.141))
            ],
            GOLD,
            Z,
        )


def bank():
    b = Block(7.625, 5.887, 4.4, 1.987, SLATE, SAND, "gable", wood="916149")
    for a in b.sides:
        for x in (-1.822, 0, 1.822):
            archlight(a, x, 1.096, 0.581, 2.877, COOL)
    for a in b.ends:
        for k in BOTH:
            archlight(a, k * 2.37, 0.936, 0.608, 2.837)
    entry(b.b, 0, INK, "service")
    b.attic([b.b])
    a = b.f
    s.round_door(a, 0, 0.303, 1.55, 3.072, INK, stones=True)
    for x in (-3.419, -1.359, 1.359, 3.419):
        a.lathe(
            V(x, 0.282, 0.786),
            [
                (0.34, 0),
                (0.34, 0.184),
                (0.259, 0.27),
                (0.259, 0.394),
                (0.22, 0.428),
                (0.187, 3.119),
                (0.284, 3.19),
                (0.284, 3.322),
            ],
            10,
            "ebcf9c",
        )
        a.box((x, 3.693, 0.786), (0.689, 0.257, 0.689), LINEN)
    for y, w, z, c in (
        (0.0815, 8.063, 1.781, STONE),
        (0.225, 7.797, 1.411, "cfb192"),
        (3.892, 7.747, 1.265, "bb8a61"),
        (4.053, 7.921, 1.329, LINEN),
    ):
        panel(a, 0, y, z, w, 0.163, z - 0.0635 if y < 0.1 else z + 0.046, c)
    # Project a stone pediment out to the colonnade.
    t.gable(a, 7.951, 4.11, 5.979, 2.563, cream="ddb785")
    for k in BOTH:
        a.beam((k * 4.024, 4.091, 1.304 + k * 0.006), (0, 5.996, 1.304 + k * 0.006), 0.169, 0.164, LINEN, Z)
    badge(a, 0, 4.866, 0.66, INK, scales, 1.436)
    return b.finish()


def cross(a):
    panel(a, 0, 0, 0.157, 0.388, 1.317, 0.099, "fff6cd")
    panel(a, 0, 0, 0.181, 1.313, 0.392, 0.106, "fff6cd")


def surgery():
    b = Block(5.47, 4.748, 5.652, 1.689, PLUM, LIME, "hip", bands=(2.956,))
    b.knees(b.f, b.l, b.b, reach=0.468, rise=0.415)
    service(b, c=GREEN, side=())
    row(b.l, (-1.091, 1.091), c=COOL)
    for a in b.walls:
        row(a, (-1.198, 1.198), 4.255, 1.105, 1.283, paint=GREEN)
    b.stack(-1.18, -0.484)
    row(b.f, (-1.1, 1.1), 1.584, 1.394, 1.304, box=True)
    w = Block(3.972, 5.824, 3.026, 1.863, PLUM, SAGE, "gable")
    entry(w.f, 0, GREEN, w=1.293)
    lantern(w.f, 1.156, 2.053, True)
    badge(w.f, 0, 3.526, 0.615, GREEN, cross)
    row(w.r, (-1.765, 0, 1.765), 1.644, 1.065, 1.26, c=COOL)
    row(w.b, (-0.862, 0.862))
    w.attic([w.b], 0.262)
    m = b.finish()

    m.put(w.finish(), V(4.597, 0.007, 0.06))
    return m


def star(a):
    for i in range(8):
        p = [
            V(r * sin(j * pi / 8), r * cos(j * pi / 8), 0.115)
            for j, r in ((2 * i, 0.752), (2 * i + 1, 0.371), (2 * i + 2, 0.752))
        ]
        a.face([V(0, 0, 0.115), *p[:2]], LIGHT, Z)
        a.face([V(0, 0, 0.115), *p[1:]], GOLD, Z)
    disc(a, 0, 0, 0.162, 0.246, BLUE, 10, 0.076)


def police():
    b = Block(5.632, 5.18, 5.662, 1.8, SLATE, BRICK, "gable", bands=(2.955,))
    b.knees(b.f, b.b, *b.sides, reach=0.551, rise=0.465)
    a = b.f
    entry(a, 0, BLUE)
    row(a, (-1.822, 1.822), 1.665, 0.935, 1.391)
    row(a, (-1.822, 0, 1.822), 4.272, 1.049, 1.522)
    badge(a, 0, 6.226, 0.555, BLUE, star)
    canopy(a, 0, 2.168, 2.572, 0.917, BLUE, fall=0.281)
    for k in BOTH:
        u = k * 1.009
        panel(a, u, 2.114, 0.486, 0.097, 0.084, 0.512, IRON)
        a.lathe(
            V(u, 1.776, 0.382),
            [(0.089, 0), (0.188, 0.093, "146fc2"), (0.202, 0.326, "61cbea"), (0.203, 0.364, IRON)],
            7,
            IRON,
        )
    for end in (*b.sides, b.b):
        for x in (-1.18, 1.18):
            sash(end, x, 4.227, 1.169, 1.303)
            sash(end, x, 1.965, 1.181, 0.826, COOL)
            for j in (-2, -1, 1, 2):
                panel(end, x + j * 0.196, 1.965, 0.185, 0.054, 0.897, 0.112, IRON)
    b.attic([b.b], 0.264)
    b.stack(-1.192, -1.47, False)
    return b.finish()


def bandstand():
    m = Mesh(ao=0.187)
    # Half a facet forward places the stair square to the apron.
    m.lathe(
        V(0, 0, 0),
        [
            (3.037, 0),
            (3.037, 0.278),
            (2.946, 0.335, CUT),
            (2.946, 0.502),
            (3.086, 0.55, HONEY),
            (3.086, 0.654),
        ],
        8,
        STONE,
        phase=pi / 8,
    )
    for i in range(3):
        m.box((0, 0.09 * (i + 1) + i * 0.004, 3.54 - i * 0.31), (2.178, 0.18 * (i + 1), 0.31), STONE)
    for i in range(8):
        a = Mesh()
        x = 1.05
        a.box((-x, 2.027, 0), (0.144, 2.822, 0.144), TEAL)
        for y in (0.814, 1.442, 3.152):
            a.box((-x, y, 0), (0.201, 0.118, 0.209), GOLD if y > 1 else INK)
        for k in BOTH:
            a.beam((k * x, 2.685, 0), (k * 0.417, 3.334, 0), 0.112, 0.121, TEAL, Z)
        a.box((0, 3.381, 0.012), (2.114, 0.177, 0.197), INK)
        if i:
            for j in range(-4, 5):
                a.box((j * 0.209, 1.016, 0.004), (0.068, 0.754, 0.072), TEAL)
            for y in (1.411, 0.805):
                a.box((0, y, 0.007), (2.016, 0.091, 0.111), CUT)
        t.elevation(m, a, 45 * i, 2.535)
    m.lathe(
        V(0, 3.413, 0),
        [
            (3.324, 0),
            (3.338, 0.15),
            (3.358, 0.245, COPPER),
            (2.59, 0.473),
            (1.647, 0.976),
            (0.758, 1.694),
            (0.22, 2.242),
            (0.114, 2.41, GOLD),
            (0.197, 2.574),
            (0.037, 2.798),
        ],
        8,
        INK,
        phase=pi / 8,
    )
    for i in range(8):
        v = rot(45 * i + 22.5) @ Z
        m.pipe(
            [
                v * r + Y * h
                for r, h in ((3.326, 3.65), (2.59, 3.895), (1.648, 4.398), (0.756, 5.115), (0.188, 5.682))
            ],
            0.048,
            INK,
            5,
        )
    return m


PLANS = [
    (
        "school",
        school,
        "Bell porch school",
        "school classroom education bell",
        "An open bell frame straddles the entrance ridge between two banks of tall classroom windows.",
        (27, 16),
    ),
    (
        "library",
        library,
        "Public library",
        "library books reading education",
        "Two arched windows showcase rows of books beneath the reading room clerestory.",
        (-32, 16),
    ),
    (
        "bank",
        bank,
        "Savings bank",
        "bank money finance columns",
        "A columned stone portico carries a gilded balance over the vault doors.",
        (27, 15),
    ),
    (
        "surgery",
        surgery,
        "Doctor’s surgery",
        "doctor surgery clinic medical health",
        "A green cross marks the gabled clinic next to the doctor’s two-storey home.",
        (25, 17),
    ),
    (
        "police-station",
        police,
        "Police station",
        "police station constable jail",
        "Blue lanterns flank the charge office. Barred cell windows face the back and side lanes.",
        (31, 14),
    ),
    (
        "bandstand",
        bandstand,
        "Octagonal bandstand",
        "bandstand gazebo music park pavilion",
        "Eight braced posts support a sweeping copper canopy over an open timber stage.",
        (21, 17),
    ),
]

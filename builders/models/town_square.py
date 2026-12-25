"""The square and the railway. Rebuild with town_life.py."""

from math import cos, pi, sin

import streets as s
from mesh import Mesh, V, Y, Z, tint
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIGHT,
    LIME,
    LINEN,
    RED,
    STONE,
    TEAL,
    disc,
    flowerbox,
    lantern,
    panel,
)
from town_parts import (
    BERRY,
    BRICK,
    CLAY,
    COOL,
    COPPER,
    GREEN,
    ROSE,
    SAND,
    SLATE,
    WARM,
    Block,
    badge,
    canopy,
    cart_gate,
    entry,
    fruit,
    line,
    pilaster,
    row,
    sash,
    service,
    store,
)


def envelope(a):
    panel(a, 0, 0, 0.154, 1.32, 0.85, 0.077, LINEN)
    for k in BOTH:
        line(a, 0, -0.11, k * 0.62, 0.37, BERRY, 0.072, 0.186 + k * 0.007)


def post_office(*, plan=False):
    b = Block(5.35, 4.55, 3.17, 2.16, SLATE, SAND, "gable", sweep=0.71)
    if not plan or plan == "neglected":
        b.knees(b.l, b.r, b.b, reach=0.648, rise=0.518)
    a = b.f
    entry(a, 0, BERRY, w=1.21)
    for k in BOTH:
        sash(a, k * 1.711, 1.65, 0.94, 1.34, paint=BERRY, loose=-12 if k < 0 and plan == "neglected" else 0)
        pilaster(a, k * 0.881, 2.99)
    badge(a, 0, 3.85, 0.716, BERRY, envelope, 0.254)
    for k in BOTH:
        a.beam((k * 1.04, 3.05, 0.036), (k * 1.49, 3.54, 0.036), 0.127, 0.118, CUT, Z)
    lantern(a, 0.89, 2.21, False)
    # Cast iron pillar box with a rolled lip and collection plate
    p = V(-1.74, 0, 0.684)
    a.lathe(
        p,
        [
            (0.345, 0),
            (0.345, 0.186),
            (0.293, 0.257, RED),
            (0.293, 1.171),
            (0.345, 1.196),
            (0.345, 1.28),
            (0.398, 1.303),
            (0.382, 1.392),
            (0.111, 1.486),
            (0.076, 1.577),
        ],
        12,
        RED,
    )
    a.lathe(p, [(0.352, 0.016), (0.352, 0.222), (0.301, 0.277)], 12, IRON)
    for y, c, w, h, z in (
        (1.04, DARK, 0.452, 0.135, 0.328),
        (1.126, GOLD, 0.515, 0.052, 0.377),
        (0.709, LINEN, 0.27, 0.312, 0.31),
        (0.766, BERRY, 0.205, 0.044, 0.327),
    ):
        panel(a, p[0], y, p[2] + z, w, h, 0.166 if z < 0.32 else 0.158, c)
    flowerbox(a, 1.711, 0.755, 1.21)
    service(b, c=BERRY)
    b.attic([b.b])
    b.stack(-0.975, -1.41, False)
    return b if plan else b.finish()


def seat(a, x, z, w=1.79):
    for k in BOTH:
        u = x + k * (w / 2 - 0.19)
        a.box((u, 0.209, z), (0.115, 0.418, 0.508), INK)
        a.box((u, 0.635, z - 0.24), (0.099, 0.62, 0.093), INK)
    for j in range(3):
        a.box((x, 0.464, z + (j - 1) * 0.163), (w, 0.105, 0.155), tint(HONEY, 0.91 + j * 0.048))
    for y in (0.683, 0.876):
        a.box((x, y, z - 0.168), (w, 0.167, 0.08), CUT)


def station():
    # The booking hall stands proud of the low platform wings.
    b = Block(4.45, 5.55, 4.28, 1.88, CLAY, LIME, "gable", bands=(3.075,))
    b.knees(b.f, b.b, reach=0.54, rise=0.525)
    b.stack(-0.82, -1.64)
    s.clock_face(b.f, V(0, 4.655, 0.107), 0.763, 10, 11, INK)
    panel(b.f, 0, 3.584, 0.184, 3.52, 0.602, 0.21, TEAL)
    for i in range(-3, 4):
        panel(b.f, i * 0.455, 3.584, 0.207, 0.345, 0.372, 0.057, LIGHT if not i else WARM)
    for j, a in enumerate(b.ends):
        for k in BOTH:
            entry(a, k * 0.742, TEAL, "shop", 0.957)
            lantern(a, k * 1.76, 2.164, True)
    row(b.b, (-1.09, 1.09), 3.67, 0.87, 0.621)
    b.attic([b.b])
    for a in b.sides:
        row(a, (-1.74, 0, 1.74), 3.729, 0.84, 0.545)
    m = b.finish()
    for k in BOTH:
        wing = Block(4.175, 4.35, 3.115, 1.02, CLAY, SAND, "hip", rows=4)
        # Pitch the inner hips down before the high clerestory.
        for a in wing.ends:
            row(a, (-0.875, 0.875), 1.695, 1.147, 1.307)
        row(wing.r if k > 0 else wing.l, (-0.964, 0.964), 1.629, 1.095, 1.367)
        canopy(wing.f, 0, 4.143, 2.689, 2.54, SLATE, (-1.79, 1.79), 0.332)
        seat(wing.f, 0, 0.978, 2.49)
        m.put(wing.finish(), V(k * 4.268, 0.004, 0))
    # Broad stone passenger platform and high-contrast edge strip.

    platform = Mesh(ao=0.19)
    platform.box((0, 0.145, 0.79), (13.86, 0.29, 8.26), STONE)
    platform.box((0, 0.306, 0.79), (13.98, 0.098, 8.34), "c7ae93")
    platform.box((0, 0.342, 4.837), (13.94, 0.044, 0.23), LIGHT)
    platform.box((0, 0.109, -3.67), (3.57, 0.218, 0.656), STONE)
    platform.put(m, 0.355 * Y)
    return platform


def apartments(*, plan=False):
    b = Block(8.2, 5.85, 8.57, 2.125, SLATE, ROSE, "mansard", bands=(2.92, 5.7))
    for x in (-2.785, 2.785):
        b.stack(x, -0.435)
    for a in b.walls:
        for j, y in enumerate((1.59, 4.41, 7.18)):
            if a in b.sides:
                row(a, (-1.336, 1.336), y, 1.016, 1.366, c=COOL if j == 1 else WARM)
                continue
            if not j:
                entry(a, 0, INK, "shop" if a is b.f else "service", 1.19)
            else:
                sash(a, 0, y, 0.918, 1.31, COOL)
            for k in BOTH:
                x = k * 2.492
                if a is b.f and j:
                    sash(a, x, y - 0.192, 1.442, 1.867)
                    from rows import rail

                    rail(a, x, y - 1.186, 2.166, True)
                else:
                    sash(
                        a,
                        x,
                        y,
                        1.415,
                        1.408,
                        paint=TEAL if a is b.f else None,
                        loose=-18 if a is b.f and k < 0 and plan == "neglected" else 0,
                    )
    for k in BOTH:
        pilaster(b.f, k * 1.151, 8.395)
        flowerbox(b.f, k * 2.492, 0.674, 1.42, True)
    canopy(b.f, 0, 2.129, 2.58, 0.951, COPPER, fall=0.354, rows=3)
    return b if plan else b.finish()


def apple(a):
    for k in BOTH:
        disc(a, k * 0.192, -0.123, 0.171 + k * 0.01, 0.413, "dc3a2a", 9, 0.084)
    line(a, -0.05, 0.104, 0.115, 0.638, CUT, 0.104, 0.202)
    a.face(
        [V(-0.036, 0.421, 0.25), V(-0.435, 0.404, 0.25), V(-0.543, 0.665, 0.25), V(-0.16, 0.646, 0.25)],
        "a7c83d",
        Z,
    )
    disc(a, -0.294, 0.039, 0.212, 0.072, LIGHT, 7, 0.061)


def grocery(*, plan=False):
    b = Block(7.11, 4.94, 5.49, 2.078, CLAY, LIME, bands=(3.017,))
    if not plan or plan == "neglected":
        b.knees(b.b, *b.sides, reach=0.612, rise=0.53)
    a = b.f
    entry(a, -2.478, TEAL, "shop")
    store(a, 0.854, 4.417, TEAL, 0.868, 1.431)
    s.blind(a, 0.901, 4.837, 2.671, 1.409, GREEN)
    if not plan:
        fruit(a, 0.852, 0.727, 4.484, [RED, "ee9121", "9cb83e"])
    lantern(a, -1.768, 2.014, True)
    for x in (-2.274, 2.274):
        sash(
            a,
            x,
            4.265,
            1.235,
            1.323,
            paint=TEAL,
            loose=-19 if x < 0 and plan in ("neglected", "derelict") else 0,
        )
    badge(a, 0, 4.214, 0.806, INK, apple, 0.229)
    for k in BOTH:
        pilaster(a, k * 1.117, 5.308, y=3.124)
    row(b.l, (-1.13, 1.13))
    store(b.r, 0, 3.297, TEAL, 0.573, 1.81)
    for side in b.sides:
        row(side, (-1.101, 1.101), 4.235)
    b.attic()
    row(b.b, (-2.257, 0, 2.257), 4.241)
    cart_gate(b.b, -1.493, 2.688, 2.453, CUT)
    row(b.b, (1.845,), w=1.41)
    b.stack(2.237, -0.542, False)
    return b if plan else b.finish()


def flame(a):
    for h, c, z in ((1, "f45123", 0.116), (0.591, "ffd53f", 0.132)):
        path = [
            (-0.502, 0.089),
            (-0.022, 0.73),
            (0.189, 0.084),
            (0.459, 0.322),
            (0.536, -0.152),
            (0.405, -0.457),
            (-0.038, -0.637),
            (-0.41, -0.421),
        ]
        pts = [V(x * h, (y + 0.594) * h - 0.594, z) for x, y in path]
        for i, p in enumerate(pts):
            a.face([V(0, -0.214 * h - 0.594 * (1 - h), z), pts[i - 1], p], c, Z)


def fire_station():
    b = Block(7.78, 5.85, 3.81, 1.94, SLATE, BRICK, bands=())
    for x in (-1.768, 1.768):
        cart_gate(b.f, x, 2.975, 3.048, RED)
    for x in (-3.53, 0, 3.53):
        pilaster(b.f, x, 3.67)
    entry(b.b, 0, RED, "service")
    row(b.b, (-2.23, 2.23), 1.928, 1.369, 1.754)
    row(b.l, (-1.72, 0, 1.72), 1.886, 1.07, 1.897)
    b.attic([b.l])
    m = b.finish()
    hose = Block(2.863, 6.231, 6.645, 1.602, SLATE, BRICK, "hip", bands=(3.805, 5.54), post_inset=0.063)
    entry(hose.f, 0, BERRY)
    badge(hose.f, 0, 3.058, 0.535, INK, flame, 0.189)
    row(hose.r, (-1.734, 0, 1.734), 1.869, h=1.754)
    for a in hose.walls:
        if a is not hose.l:
            row(a, (-1.7, 0, 1.7) if a is hose.r else (0,), 4.669, 1.244, 0.99)
        for x in (0,) if a in hose.ends else (-1.746, 0, 1.746):
            panel(a, x, 6, 0.068, 1.43, 0.657, 0.092, IRON)
            for j in range(4):
                panel(a, x, 5.791 + 0.136 * j, 0.131, 1.346, 0.073, 0.092, CUT)
    sash(hose.b, 0, 1.85, 1.376, 1.838)
    m.put(hose.finish(), V(5.229, 0.005, 0))
    return m


def daisy(a):
    for i in range(8):
        disc(
            a,
            0.437 * cos(pi * i / 4),
            0.437 * sin(pi * i / 4),
            0.161 + (i % 2) * 0.011,
            0.205,
            LINEN,
            7,
            0.092,
        )
    disc(a, 0, 0, 0.218, 0.309, GOLD, 10, 0.156)


def florist(*, plan=False):
    b = Block(4.817, 4.486, 3.351, 2.263, COPPER, ROSE, "gable", sweep=1.407)
    if not plan or plan == "neglected":
        b.knees(b.f, b.b, *b.sides, reach=0.496, rise=0.413)
    a = b.f
    entry(a, 1.413, GREEN)
    store(a, -0.743, 2.291, GREEN, 0.748, 1.433)
    s.blind(a, -0.787, 2.779, 2.705, 1.104, "d2516c", 7)
    flowerbox(a, -0.7873, 0.498, 2.371, pots=True)
    badge(a, 0, 4.037, 0.642, GREEN, daisy, 0.217)
    for k in BOTH:
        for i in (1, 2):
            panel(
                a,
                k * (0.437 + i * 0.428),
                3.33 + (0.55 if i == 1 else 0.309) / 2,
                0.09,
                0.105,
                0.55 if i == 1 else 0.309,
                0.14,
                CUT,
            )
    row(b.b, (-1.359, 1.359), 1.567, 0.872)
    entry(b.b, 0, GREEN, "service", 0.906)
    b.attic([b.b])
    for side in b.sides:
        row(side, (-1.076, 1.076), 1.69, 1.28, 1.549, box=True)
    # Two stepped plant benches, the near one low enough to see over.
    for i in range(2):
        q = Mesh()
        flowerbox(q, 0, 0.493 - i * 0.126, 1.98, False, bool(i), ["fa426b", "ffd63d", "ffffff", "9b63c0"])
        q.box((0, 0.156, 0.179), (2.012, 0.311, 0.334), CUT)
        if not i:
            q.box((0, 0.334, 0.157), (2.04, 0.168, 0.322), HONEY)
        a.put(q, V(-0.761, 0, 0.407 + i * 0.436))
    return b if plan else b.finish()


PLANS = [
    (
        "post-office",
        post_office,
        "Post office",
        "post office mail postal envelope letterbox service",
        "A brass-edged envelope crowns the sorting room. A red pillar box stands beside the arched public entrance.",
        (26, 17),
    ),
    (
        "train-station",
        station,
        "Passenger train station",
        "passenger train station railway platform depot clock",
        "A clock above the booking hall overlooks two sheltered waiting areas on a raised platform.",
        (-25, 16),
    ),
    (
        "apartments",
        apartments,
        "Mansard apartments",
        "apartments flats balconies housing residential",
        "Three floors of flats have iron balconies, paired chimney stacks and a blue mansard roof.",
        (28, 16),
    ),
    (
        "grocery",
        grocery,
        "Village grocery",
        "grocery store shop fruit vegetable greengrocer",
        "Bins of fruit sit under a striped blind below the apple emblem. A pair of delivery doors opens at the back.",
        (28, 17),
    ),
    (
        "fire-station",
        fire_station,
        "Fire station",
        "fire station brigade engine garage emergency",
        "A brick firehouse with red engine doors and a tall louvred hose drying room.",
        (26, 16),
    ),
    (
        "florist",
        florist,
        "Florist",
        "florist flowers plant nursery gardening shop",
        "A daisy medallion, a pink striped blind and stepped benches of blooms frame this little flower shop.",
        (-28, 18),
    ),
]

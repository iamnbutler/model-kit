"""The shopping street. Rebuild with town_life.py."""

import streets as s
from mesh import Mesh, V, X, Y, Z, rot, tint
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
    TEAL,
    disc,
    flowerbox,
    panel,
)
from town_civic import archlight, volume
from town_parts import (
    BERRY,
    BLUE,
    BRICK,
    CLAY,
    COOL,
    COPPER,
    GREEN,
    PLUM,
    SAGE,
    SAND,
    SLATE,
    Block,
    badge,
    canopy,
    entry,
    line,
    row,
    sash,
    service,
    store,
)


def blade(a, x, h, c, motif):
    """A double-sided hanging sign, with two iron straps pinned into the arm."""
    panel(a, x, h, 1.421, 0.131, 0.136, 1.474, CUT)
    a.beam((x, h - 0.314, 0), (x, h, 0.508), 0.079, 0.076, IRON, X)
    for k in BOTH:
        a.box((x, h - 0.241, 0.866 + k * 0.215), (0.066, 0.393, 0.048), IRON)
        q = Mesh()
        badge(q, 0, 0, 0.457, c, motif, 0.056, hanging=True)
        a.put(q, V(x, h - 0.79, 0.866), rot(k * 90))


def display(a, x, y, w, stock, z=0.27):
    panel(a, x, y, z + 0.076, w, 0.078, z + 0.094, CUT)
    dx = (w - 0.126) / len(stock)
    for i, c in enumerate(stock):
        h = 0.307 + (i % 3) * 0.041
        u = x + dx * (i + 0.5 - len(stock) / 2)
        panel(a, u, y + 0.037 + h / 2, z, dx - 0.015, h, 0.116, c)
        a.plane(V(u, y + 0.128, z + 0.008), dx - 0.02, 0.034, LIGHT)


def bookshop(*, plan=False):
    b = Block(4.316, 5.024, 5.636, 2.55, PLUM, SAND, "gable", bands=(3.044,), sweep=1.174)
    if not plan or plan == "neglected":
        b.knees(b.f, b.l, b.r, reach=0.591, rise=0.499, inset=0.144)
    a = b.f
    entry(a, -1.179, INK, "shop", 0.937)
    store(a, 0.805, 1.857, INK, 0.621, 1.919)
    books = [BERRY, HONEY, BLUE, GREEN, "693f2e", RED, COPPER, PLUM, TEAL, CUT]
    for i in range(3):
        if not plan:
            display(a, 0.806, 0.716 + i * 0.563, 1.822, books[i:] + books[:i])
    blade(a, -1.879, 3.423, INK, volume)
    for x in (-0.938, 0.938):
        sash(
            a,
            x,
            4.357,
            1.103,
            1.394,
            paint=TEAL,
            loose=14 if plan in ("neglected", "derelict") and x > 0 else 0,
        )
    flowerbox(a, 0.938, 3.446, 1.181, True)
    for side in b.sides:
        row(side, (-1.142, 1.142), 4.347)
    row(b.b, (-0.93, 0.93), 4.34)
    service(b, xs=(-1.359, 1.359), side=(-1.175, 1.175))
    b.attic()
    b.stack(0.842, -1.507)
    return b if plan else b.finish()


def cup(a):
    disc(a, 0.373, 0.01, 0.164, 0.257, LINEN, 10, 0.105)
    disc(a, 0.373, 0.01, 0.179, 0.143, BERRY, 9, 0.083)
    a.face(
        [V(u, v, 0.214) for u, v in ((-0.548, 0.191), (0.332, 0.191), (0.205, -0.37), (-0.418, -0.37))],
        LINEN,
        Z,
    )
    panel(a, -0.069, -0.478, 0.183, 1.187, 0.102, 0.105, GOLD)
    for x in (-0.228, 0.039):
        line(a, x, 0.369, x + 0.071, 0.643, LIGHT, 0.063)


def cafe():
    b = Block(7.818, 4.974, 3.718, 1.248, COPPER, LIME, "hip")
    b.knees(b.f, b.b, *b.sides, reach=0.647, rise=0.589)
    a = b.f
    entry(a, 0, BERRY, "shop", 1.168)
    for k in BOTH:
        store(a, k * 2.25, 2.369, TEAL, 0.696, 1.698)
        s.blind(a, k * 2.25, 2.853, 2.839, 1.184, BERRY, 7)
        # Round pedestal tables and a pair of short bentwood stools
        a.lathe(
            V(k * 2.271, 0, 0.829),
            [
                (0.347, 0),
                (0.347, 0.079),
                (0.088, 0.193),
                (0.084, 0.679),
                (0.501, 0.715, HONEY),
                (0.501, 0.811),
            ],
            10,
            IRON,
        )
        for j in BOTH:
            x = k * 2.271 + j * 0.794
            a.lathe(
                V(x, 0, 1.034),
                [(0.22, 0), (0.143, 0.099), (0.105, 0.329), (0.251, 0.416, BERRY), (0.245, 0.48)],
                8,
                CUT,
            )
            a.lathe(
                V(k * 2.271 + j * 0.242, 0.81, 0.847),
                [
                    (0.116, 0),
                    (0.116, 0.03),
                    (0.075, 0.045),
                    (0.096, 0.197),
                    (0.078, 0.2),
                    (0.078, 0.167, DARK),
                ],
                9,
                LINEN,
            )
    badge(a, 0, 3.131, 0.406, BERRY, cup)
    for side in b.sides:
        for x in (-1.137, 1.137):
            archlight(side, x, 0.801, 0.732, 2.295)
    row(b.b, (-2.369, 2.369), 1.716, 1.636, 1.635)
    entry(b.b, 0, TEAL, "service")
    b.stack(-2.272, -0.417, False)
    return b.finish()


def fish(a):
    a.face(
        [
            V(x, y, 0.122)
            for x, y in (
                (-0.706, 0),
                (-0.355, -0.296),
                (0.103, -0.315),
                (0.464, 0),
                (0.125, 0.321),
                (-0.28, 0.325),
            )
        ],
        COOL,
        Z,
    )
    a.face([V(x, y, 0.142) for x, y in ((0.328, 0), (0.677, -0.319), (0.677, 0.319))], LINEN, Z)
    disc(a, -0.329, 0.087, 0.164, 0.081, INK, 7, 0.09)


def fishmonger():
    b = Block(6.481, 4.555, 3.348, 1.685, SLATE, SAGE, sweep=-0.62)
    a = b.f
    entry(a, 2.197, BLUE)
    store(a, -0.904, 3.78, BLUE, 0.914, 1.388)
    canopy(a, -0.855, 4.4, 2.512, 1.713, COPPER, (-2.872, 1.156), 0.483)
    blade(a, 2.899, 3.042, INK, fish)
    # Three trays on a zinc-topped counter. Six whole fish with forked tails.
    a.box((-0.833, 0.424, 0.858), (3.597, 0.848, 0.919), INK)
    for i in range(4):
        panel(a, -0.833, 0.114 + i * 0.19, 1.344, 3.559, 0.164, 0.066, tint(BLUE, 1 + 0.056 * (i % 2)))
    a.box((-0.833, 0.872, 0.858), (3.661, 0.124, 0.987), COOL)
    for i in range(3):
        u = -0.833 + (i - 1) * 1.183
        a.box((u, 0.941, 0.858), (1.127, 0.07, 0.876), LINEN)
        for k in BOTH:
            q = V(u, 0.994, 0.858 + k * 0.199)
            a.lathe(
                q,
                [
                    (0.117, -0.48),
                    (0.03, -0.309),
                    (0.165, -0.068),
                    (0.174, 0.158),
                    (0.096, 0.345),
                    (0.016, 0.411),
                ],
                6,
                ("5c8299", "c66647", "648f86")[i],
                axis=X,
            )
            a.cylinder(q + X * 0.261 + Y * 0.086, q + X * 0.261 + Y * 0.155, 0.036, IRON, 6)
    service(b, c=BLUE)
    b.attic()
    return b.finish()


def scissors(a):
    for k in BOTH:
        disc(a, k * 0.298, -0.329, 0.17, 0.242, GOLD, 12, 0.099)
        disc(a, k * 0.298, -0.329, 0.184, 0.146, PLUM, 10, 0.046)
        line(a, k * 0.2, -0.219, -k * 0.412, 0.613, LINEN, 0.116, 0.211 + k * 0.008)
    disc(a, 0, 0.041, 0.266, 0.106, GOLD, 8, 0.092)


def tailor():
    b = Block(5.825, 4.693, 5.777, 1.971, PLUM, LIME, "mansard", bands=(3.167,))
    b.knees(b.f, b.b, *b.sides, reach=0.764, rise=0.712)
    a = b.f
    entry(a, 1.889, PLUM, "shop")
    store(a, -0.783, 3.157, PLUM, 0.576, 1.916)
    # A run of patterned cloth bolts and large wooden spools.
    for i, c in enumerate((GREEN, RED, BLUE, HONEY, "af6389", TEAL)):
        x = -2.046 + i * 0.5
        h = 1.084 + 0.216 * (i % 3)
        a.lathe(V(x, 0.638, 0.317), [(0.164, 0), (0.164, h), (0.09, h, LINEN), (0.073, h + 0.082)], 8, c)
        for v in (0.34, 0.432):
            a.cylinder(V(x, v + 0.54, 0.317), V(x, v + 0.598, 0.317), 0.174, LIGHT, 8)
    s.blind(a, -0.783, 3.648, 2.869, 0.914, PLUM, 9)
    badge(a, 0, 4.509, 0.752, PLUM, scissors, 0.226)
    row(a, (-1.89, 1.89), 4.509, 1.022, 1.379, paint=PLUM)
    for end in (*b.sides, b.b):
        row(end, (-1.163, 1.163), 4.478)
    service(b, c=PLUM)
    b.stack(1.362, -0.818)
    return b.finish()


def cleaver(a):
    a.face(
        [V(x, y, 0.123) for x, y in ((-0.589, 0.56), (0.237, 0.37), (0.089, -0.24), (-0.699, -0.079))],
        LINEN,
        Z,
    )
    line(a, 0.156, -0.141, 0.648, -0.273, HONEY, 0.197, 0.141)
    disc(a, -0.437, 0.368, 0.16, 0.074, IRON, 7, 0.092)


def butcher():
    b = Block(5.467, 5.227, 3.249, 2.101, CLAY, "efd9aa", "gable")
    b.knees(b.f, *b.sides, reach=0.62, rise=0.553)
    a = b.f
    badge(a, 0, 3.913, 0.648, BERRY, cleaver)
    for x in (-1.689, 1.689):
        store(a, x, 1.463, BERRY, 0.699, 1.632)
        # Linked sausages hanging from hooks.
        for i in range(3):
            u = x + (i - 1) * 0.4
            panel(a, u, 2.241, 0.284, 0.035, 0.328, 0.21, IRON)
            for j in range(2 + i % 2):
                a.lathe(
                    V(u, 2.133 - 0.367 * j, 0.284),
                    [(0.038, -0.365), (0.116, -0.274), (0.108, -0.069), (0.04, 0)],
                    6,
                    "bf4d35",
                )
    entry(a, 0, BERRY)
    s.blind(a, 0, 5.168, 2.814, 1.004, RED, 13, 0.257)
    service(b, c=BERRY)
    b.attic([b.b])
    b.stack(-1.422, -1.204, False)
    return b.finish()


def churn(a, x, y, z):
    a.lathe(
        V(x, y, z),
        [
            (0.242, 0),
            (0.255, 0.068),
            (0.222, 0.488),
            (0.176, 0.559),
            (0.171, 0.663),
            (0.204, 0.689),
            (0.204, 0.757),
            (0.067, 0.771),
        ],
        10,
        "94adb4",
    )
    for v, r in ((0.097, 0.26), (0.46, 0.234), (0.75, 0.211)):
        a.cylinder(V(x, y + v, z), V(x, y + v + 0.039, z), r, INK, 10)
    for k in BOTH:
        a.box((x + k * 0.221, y + 0.562, z), (0.154, 0.071, 0.073), IRON)


def dairy():
    b = Block(7.081, 4.269, 3.302, 1.611, SLATE, SAND)
    b.knees(b.b, *b.sides, reach=0.653, rise=0.637)
    a = b.f
    entry(a, -0.45, BLUE, "shop")
    # Churn return shelf under the low loading porch.
    canopy(a, -2.316, 2.149, 2.577, 1.185, SLATE, (-3.22, -1.434), 0.373)
    panel(a, -2.323, 0.341, 0.812, 1.51, 0.665, 0.853, CUT)
    panel(a, -2.323, 0.724, 0.868, 1.555, 0.136, 0.896, HONEY)
    for x in (-2.662, -1.99):
        churn(a, x, 0.79, 0.516)
    store(a, 1.786, 2.607, BLUE, 0.687, 1.635)
    for j in range(2):
        panel(a, 1.786, 0.801 + j * 0.662, 0.448, 2.556, 0.093, 0.493, CUT)
        for i in range(7):
            a.lathe(
                V(0.683 + 0.367 * i, 0.844 + j * 0.662, 0.31),
                [
                    (0.109, 0),
                    (0.118, 0.241),
                    (0.067, 0.354),
                    (0.067, 0.423),
                    (0.083, 0.434, BERRY if j else BLUE),
                    (0.083, 0.475),
                ],
                7,
                "fff2cd",
            )
    s.blind(a, 1.786, 3.021, 2.724, 0.86, BLUE, 7)
    service(b, c=BLUE, side=(-0.959, 0.959))
    b.attic()
    return b.finish()


def notes(a):
    for k in BOTH:
        disc(a, k * 0.353 - 0.087, -0.305 + 0.115 * k, 0.165, 0.218, GOLD, 10, 0.079)
        panel(a, k * 0.353, 0.033 + 0.115 * k, 0.175, 0.1, 0.837, 0.086, GOLD)
    line(a, -0.389, 0.326, 0.389, 0.58, LIGHT, 0.193, 0.205)


def music():
    b = Block(5.028, 5.334, 6.072, 1.869, COPPER, BRICK, "gable", sweep=-1.46, bands=(3.444,))
    b.knees(b.f, b.b, reach=0.536, rise=0.551)
    a = b.f
    entry(a, -1.485, INK, "shop")
    store(a, 0.691, 2.539, INK, 0.748, 1.862)
    for i, c in enumerate((HONEY, BERRY, "cd8137")):
        x = i * 0.762 - 0.062
        disc(a, x, 1.094, 0.355, 0.316, c, 12, 0.206)
        disc(a, x, 1.437, 0.348, 0.252, c, 12, 0.201)
        disc(a, x, 1.301, 0.366, 0.104, DARK, 9, 0.062)
        panel(a, x, 1.892, 0.33, 0.135, 1.034, 0.133, DARK)
        panel(a, x, 2.348, 0.335, 0.183, 0.261, 0.142, c)
        panel(a, x, 1.028, 0.376, 0.198, 0.067, 0.077, CUT)
        for k in BOTH:
            panel(a, x + k * 0.032, 1.662, 0.384, 0.016, 1.25, 0.066, LIGHT)
    # A deep piano keyboard across the fascia
    panel(a, 0, 3.006, 0.305, 4.352, 0.532, 0.337, IRON)
    for i in range(22):
        u = (i - 10.5) * 0.19
        panel(a, u, 3.006, 0.349, 0.178, 0.447, 0.062, LINEN)
        if i % 7 not in (2, 6) and i != 21:
            panel(a, u + 0.093, 3.088, 0.417, 0.097, 0.273, 0.114, IRON)
    badge(a, 0, 6.69, 0.613, INK, notes, 0.219)
    for x in (-1.145, 1.145):
        archlight(a, x, 3.856, 0.683, 4.919)
    service(b, xs=(-1.493, 1.493), c=INK)
    for side in (*b.sides, b.b):
        row(side, (-1.198, 1.198), 4.759, 1.222, 1.431)
    b.attic([b.b])
    return b.finish()


PLANS = [
    (
        "bookshop",
        bookshop,
        "Bookshop",
        "bookshop books stationery store shop",
        "Three shelves of coloured bindings and an open book sign mark a narrow shop with a garret.",
        (-34, 15),
    ),
    (
        "cafe",
        cafe,
        "Pavement café",
        "cafe coffee tea restaurant shop",
        "Coffee cups sit on two round tables under burgundy blinds.",
        (28, 22),
    ),
    (
        "fishmonger",
        fishmonger,
        "Fishmonger",
        "fishmonger fish seafood shop",
        "A zinc counter of fresh fish sits in the shade of a deep copper hood.",
        (37, 21),
    ),
    (
        "tailor",
        tailor,
        "Tailor’s shop",
        "tailor shop fabric sewing scissors cloth",
        "A gilded pair of shears hangs over bolts of cloth and a plum striped valance.",
        (-27, 16),
    ),
    (
        "butcher",
        butcher,
        "Butcher’s shop",
        "butcher meat sausage shop",
        "Strings of sausages hang in the two windows below a cleaver sign.",
        (28, 17),
    ),
    (
        "dairy-shop",
        dairy,
        "Dairy shop",
        "dairy milk churn shop store",
        "Milk bottles with red and blue tops line two shelves beside a sheltered churn return.",
        (-28, 17),
    ),
    (
        "music-shop",
        music,
        "Music shop",
        "music shop piano instrument records",
        "A piano keyboard fascia separates the shop window from the arched practice room windows.",
        (25, 16),
    ),
]

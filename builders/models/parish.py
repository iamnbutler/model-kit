"""World Kit's chapel plot and churchyard. The finished entrance faces +Z.

The long walls use the original four-bay pitch. Side gables, door, ridge
furniture and yard fittings can be edited or used separately.
"""

from itertools import pairwise
from math import cos, pi, sin, tau

from mesh import Mesh, V, Y, Z, rot, tint
from streets import arch, curve, palette, pitched, round_door
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    INK,
    IRON,
    LIGHT,
    LINEN,
    OAK,
    STONE,
    TEAL,
    disc,
    elevation,
    lantern,
    panel,
    roof,
    stud,
    truss,
    vine,
)

LIMESTONE = "d6bd96"
SAND = ("b89879", "c8a98a", "d1b089", "b99174", "c19d7b")
ASH = ("867163", "997d6b", "846858", "9c8272", "896c61")
MORTAR = "73594b"
SUN = "ffd078"
MADDER = "a8342a"
DEEP = "283e48"
PATINA = "32756f"
GLASS = "48938c"
COPPER = "c37742"
BRASS = "e9a637"
ROOF = palette("336467")


def mesh():
    return Mesh(ao=0.32, rough=0.81)


def carving(m, points, front, back, paint):
    """Convex cutout in the XY plane. Give the rim its own value."""
    edge = [V(x, y, front) for x, y in points]
    lip = (front - back) * Z
    m.face(edge, paint, Z)
    m.face([q - lip for q in edge], paint, -Z)
    for a, b in pairwise(edge + edge[:1]):
        m.face([a, b, b - lip, a - lip], tint(paint, 0.82), V(b[1] - a[1], a[0] - b[0], 0))


def stone_foot(m, w, d, h=0.48, base=0):
    m.box((0, base + 0.46 * h, 0), (w + 0.19, 0.92 * h, d + 0.19), MORTAR, b=0.105)
    m.box((0, base + 0.85 * h, 0), (w + 0.255, 0.30 * h, d + 0.255), SAND[0], b=0.125)


def corners(m, w, d, low, top, step=0.56, colors=SAND):
    """Alternating long and short returns, with a vertical mortar joint."""
    count = max(1, round((top - low) / step))
    h = (top - low) / count
    for i in range(count):
        dx, dz = (0.222, 0.334) if i % 2 else (0.334, 0.222)
        for x in BOTH:
            for z in BOTH:
                m.box(
                    (x * (w / 2 - dx / 2 + 0.067), low + h * (i + 0.5), z * (d / 2 - dz / 2 + 0.067)),
                    (dx, h - 0.028, dz),
                    colors[(i * 2 + x - z) % len(colors)],
                    skip=("x" if x > 0 else "X") + ("z" if z > 0 else "Z"),
                )


def lancet(m, x, y, w, h, plain=False, lit=True):
    """Lead strips, three panes and a cut jewel under a pointed stone hood."""
    r = w / 2
    a = y + h - 0.665 * w
    b = y + h - 0.229 * w

    def pane(q, bottom, top):
        return [
            (x + q, bottom),
            (x + q, a),
            (x + q * 0.64, b),
            (x, top),
            (x - q * 0.64, b),
            (x - q, a),
            (x - q, bottom),
        ]

    carving(m, pane(r + 0.114, y - 0.067, y + h + 0.154), 0.096, -0.044, MORTAR)
    carving(m, pane(r + 0.041, y - 0.026, y + h + 0.063), 0.121, 0.072, DEEP)
    face = pane(r, y, y + h)
    colors = (
        [GLASS, GLASS, SUN, LIGHT, SUN, GLASS, GLASS]
        if lit
        else [INK, TEAL, GLASS, LINEN, GLASS, TEAL, INK]
    )
    m.face([V(u, v, 0.136) for u, v in face], colors, Z)
    m.plane(V(x, (a + y) / 2 + 0.066, 0.15), 0.049, a - y + 0.153, DEEP)
    for t in (0.31, 0.68):
        m.plane(V(x, y + (a - y) * t, 0.157), w, 0.053, DEEP)
    panel(m, x, y - 0.069, 0.19, w + 0.356, 0.128, 0.221, SAND[1])
    if not plain:
        for s in BOTH:
            p = V(x + s * r, a, 0.158 + s * 0.006)
            q = V(x + s * 0.009, a + 0.134 * w, 0.158 + s * 0.006)
            m.beam(p, q, 0.043, 0.046, DEEP, Z)
        m.plane(V(x, a + 0.239 * w, 0.202), 0.165 * w, 0.167 * w, BRASS)
        stud(m, x, a + 0.237 * w, 0.224, 0.062 * w)
        panel(m, x, y + h + 0.04, 0.147, 0.15, 0.213, 0.089, LIMESTONE)


def rose(m, x, y, r):
    """Eight backlit petals on a recessed stone surround."""
    for offset, rad, color in [(0.107, 1.0, MORTAR), (0.132, 0.894, SAND[2]), (0.149, 0.79, INK)]:
        disc(m, x, y, offset, r * rad, color, 16, 0.134)
    for j in range(8):
        a = tau * j / 8
        q = V(x, y, 0.168)
        pts = [
            q + V(r * d * sin(a + u), r * d * cos(a + u), 0)
            for d, u in [(0.189, 0), (0.46, -0.315), (0.717, -0.153), (0.717, 0.153), (0.46, 0.315)]
        ]
        m.face(pts, [GLASS, LIGHT, SUN, SUN, LIGHT] if j % 2 else [LINEN, PATINA, GLASS, GLASS, PATINA], Z)
    disc(m, x, y, 0.194, 0.166 * r, GOLD, 8, 0.067)


def ridge_cross():
    m = mesh()
    m.box((0, 0.104, 0), (0.419, 0.208, 0.309), MORTAR, b=0.057)
    m.box((0, 0.213, 0), (0.326, 0.089, 0.275), SAND[2])
    m.box((0, 0.633, 0), (0.125, 0.883, 0.119), IRON)
    m.box((0, 0.787, 0), (0.644, 0.132, 0.104), IRON)
    for s in BOTH:
        p = Mesh()
        panel(p, 0, 0.652, 0.072, 0.044, 0.763, 0.029, GOLD)
        panel(p, 0, 0.788, 0.081, 0.565, 0.049, 0.033, GOLD)
        stud(p, 0, 0.79, 0.111, 0.077)
        elevation(m, p, 90 - 90 * s, 0)
    for x, y in [(0, 1.069), (0.292, 0.786), (-0.292, 0.786)]:
        m.box((x, y, 0), (0.151, 0.16, 0.201), BRASS)
    return m


def bell(m, at, r, segments=12):
    """A flared skirt with an open lip, a crown and a hanging clapper."""
    profile = [(0.86, 0), (0.685, 0.18), (0.545, 0.62), (0.51, 1.13), (0.23, 1.28)]
    m.lathe(at, [(x * r, y * r) for x, y in profile], segments, "73402a", caps=(False, True))
    section = [
        (0.86, 0.0, "934f30"),
        (1, 0.0, BRASS),
        (1, 0.11, LIGHT),
        (0.78, 0.32, BRASS),
        (0.67, 0.63, "c48238"),
        (0.618, 1.19, "cd8435"),
        (0.462, 1.38, "ffcb51"),
        (0.28, 1.44, BRASS),
    ]
    m.lathe(at, [(x * r, y * r, c) for x, y, c in section], segments, GOLD, caps=(False, True))
    m.cylinder(at + 0.43 * r * Y, at + 0.503 * r * Y, 0.781 * r, GOLD, segments, caps=False)
    m.cylinder(at + 1.32 * r * Y, at + 1.77 * r * Y, 0.174 * r, CUT, 8)
    m.cylinder(at - 0.24 * r * Y, at + 1.35 * r * Y, 0.079 * r, IRON, 6)
    m.lathe(at, [(0.067 * r, -0.355 * r), (0.23 * r, -0.197 * r), (0.12 * r, -0.005 * r)], 8, MORTAR)


def bellcote():
    m = mesh()
    m.box((0, 0.1, 0), (1.366, 0.2, 0.638), MORTAR)
    m.box((0, 0.206, 0), (1.404, 0.109, 0.689), SAND[2])
    for s in BOTH:
        m.box((s * 0.481, 0.729, 0), (0.201, 1.026, 0.437), SAND[1])
        for v in (0.31, 1.109):
            m.box((s * 0.481, v, 0), (0.26, 0.146, 0.555), MORTAR)
        m.beam((s * 0.49, 0.815, -0.101), (s * 0.206, 1.224, -0.101), 0.1, 0.135, CUT)
    m.box((0, 1.194, 0), (1.381, 0.12, 0.552), OAK)
    pitched(m, 1.143, 0.437, 0.854, curve(0.753, 1.262, 1.641, 3), ROOF, LIMESTONE, far=True, bottom=1.178)
    m.put(ridge_cross(), V(0, 1.67, 0), scale=0.477)
    bell(m, V(0, 0.623, 0), 0.315, 10)
    return m


def entrance():
    m = mesh()
    round_door(m, 0, 0.035, 1.34, 2.718, TEAL, stones=True)
    # Give a freestanding door the same arched back as the oak front.
    rear = Mesh()
    arch(rear, 0, 0.025, 0.795, 2.048, 0.075, 0.152, OAK)
    arch(rear, 0, 0.044, 0.667, 2.048, 0.098, 0.045, CUT)
    for h in (0.385, 1.658):
        panel(rear, 0, h, 0.131, 1.27, 0.119, 0.069, DARK)
    elevation(m, rear, 180, 0)
    for x in BOTH:
        m.box((x * 0.724, 0.164, 0), (0.24, 0.328, 0.305), SAND[1])
    return m


def lychgate(opened=False):
    m = mesh()
    for s in BOTH:
        x = s * 1.087
        m.box((x, 0.142, 0), (0.468, 0.284, 0.521), MORTAR, b=0.046)
        m.box((x, 0.331, 0), (0.425, 0.141, 0.482), SAND[1])
        m.box((x, 1.324, 0), (0.212, 2.144, 0.269), OAK)
        m.box((x, 2.256, 0), (0.322, 0.183, 1.947), CUT)
        for t in BOTH:
            m.beam((x, 1.615, t * 0.028), (x, 2.225, t * 0.701), 0.146, 0.139, OAK)
            m.box((x, 2.298, t * 0.872), (0.351, 0.227, 0.126), BRASS)
        leaf = Mesh()
        for y in (0.326, 1.291):
            leaf.box((0.486, y, 0), (0.955, 0.124, 0.139), OAK)
        for i in range(5):
            h = 1.18 + 0.137 * cos(i * pi / 4)
            leaf.box(
                (0.099 + 0.191 * i, h / 2 + 0.209, 0), (0.154, h, 0.107), tint(TEAL, 1 + 0.059 * sin(5 * i))
            )
        for t in BOTH:
            leaf.beam((0.075, 0.325, t * 0.064), (0.897, 1.292, t * 0.064), 0.066, 0.082, CUT, Z)
            for u in (0.137, 0.825):
                for v in (0.326, 1.291):
                    leaf.cylinder((u, v, t * 0.055), (u, v, t * 0.121), 0.038, GOLD, 6)
        leaf.box((0.039, 0.791, 0), (0.085, 1.133, 0.164), IRON)
        m.put(leaf, V(s * 0.971, 0.212, 0), rot(-90 if opened else 0), scale=(1 if opened else -s, 1, 1))
    for t in BOTH:
        m.box((0, 2.372, t * 0.593), (2.607, 0.143, 0.149), OAK)
        p = Mesh()
        truss(p, 2.49, 2.341, 3.271, False)
        disc(p, 0, 2.639, 0.127, 0.162, TEAL)
        stud(p, 0, 2.639, 0.159, 0.094)
        elevation(m, p, 90 - 90 * t, 0.577)
    roof(m, 2.098, curve(1.46, 2.396, 3.438, 6), palette("a54929"))
    m.box((0, 2.588, 0), (0.127, 0.682, 1.364), OAK)
    for t in BOTH:
        m.box((0, 2.954, t * 0.609), (0.111, 0.681, 0.149), OAK)
    return m


def front_wall(m, far=False):
    for s in BOTH:
        lancet(m, 2.5 * s, 0.789, 0.784, 2.136, far)
        if not far:
            lantern(m, s * 1.122, 2.072, True)
    round_door(m, 0, 0.226, 1.435, 2.885, TEAL, far, stones=not far)
    panel(m, 0, 0.116, 0.634, 1.996, 0.192, 0.567, STONE)
    panel(m, 0, 0.189, 0.568, 1.913, 0.085, 0.589, "d6b996")


def chapel(far=False):
    m = mesh()
    prof = curve(4.182, 3.481, 7.013, 8 if far else 11)
    pitched(m, 10, 7.5, 10.857, prof, ROOF, LIMESTONE, across=True, far=far)
    stone_foot(m, 10, 7.5)
    if not far:
        corners(m, 10, 7.5, 0.421, 3.648, 0.53)
    for i in range(4):
        side = Mesh()
        gable = i % 2
        w = 7.5 if gable else 10
        for x in (-w / 2 + 0.279, w / 2 - 0.279):
            panel(side, x, 1.981, 0.17, 0.323, 3.312, 0.247, SAND[0])
            panel(side, x, 0.571, 0.234, 0.429, 0.336, 0.287, MORTAR)
            panel(side, x, 3.281, 0.216, 0.451, 0.236, 0.254, SAND[2])
        if not i:
            front_wall(side, far)
        else:
            for x in [-1.269, 1.269] if gable else [-2.5, 0, 2.5]:
                lancet(side, x, 0.768, 0.787, 2.216, far, i != 2 or x == 0)
        panel(side, 0, 3.525, 0.123, w + 0.036, 0.176, 0.193, MORTAR)
        if gable:
            rose(side, 0, 4.683, 0.759 if not far else 0.634)
            for s in BOTH:
                side.beam(
                    (3.552 * s, 3.686, 0.018 + s * 0.012),
                    (0, 6.674, 0.018 + s * 0.012),
                    0.122,
                    0.164,
                    CUT,
                    Z,
                )
        else:
            for x in (-3.75, -1.25, 1.25, 3.75):
                if not far:
                    panel(side, x, 1.896, 0.079, 0.112, 3.101, 0.132, SAND[1])
            if i == 0 and not far:
                vine(
                    side,
                    [
                        V(-4.368 + j * 0.206, 3.52 - 0.098 * j - 0.131 * sin(0.74 * j), 0.157)
                        for j in range(7)
                    ],
                    far=True,
                )
        elevation(m, side, i * 90, 5 if gable else 3.75)
    m.put(bellcote(), V(-4.717, 6.995, 0), rot(90))
    m.put(ridge_cross(), V(4.82, 7.029, 0), rot(90))
    return m


def gable(entry=True):
    """A complete gable wall, for reuse on a 7.5 m nave."""
    m = mesh()
    edge = [(-3.75, 0), (3.75, 0), (3.75, 4.83), (0, 8.053), (-3.75, 4.83)]
    carving(m, edge, 0, -0.415, LIMESTONE)
    for s in BOTH:
        m.box((s * 3.562, 2.406, -0.192), (0.439, 4.760, 0.568), SAND[0])
        for j in range(8):
            m.box((s * 3.564, 0.301 + j * 0.582, -0.165), (0.532, 0.561, 0.586), SAND[(j + 2) % 5])
        m.beam((0, 8.028, -0.112 + s * 0.01), (s * 4.14, 4.444, -0.112 + s * 0.01), 0.584, 0.211, OAK, Z)
    prof = curve(4.203, 4.542, 8.176, 11)
    roof(m, 0.964, prof, palette("a04d2e"))
    if entry:
        front_wall(m)
        m.put(bellcote(), V(0, 8.193, 0))
    else:
        for s in BOTH:
            lancet(m, 2.291 * s, 0.981, 0.767, 2.931)
        lancet(m, 0, 0.885, 1.061, 3.231)
    rose(m, 0, 5.682, 0.977)
    for s in BOTH:
        panel(m, 2.496 * s, 0.271, 0.157, 2.413 if entry else 2.468, 0.516, 0.259, MORTAR)
    back = Mesh()
    truss(back, 7.436, 4.711, 7.906, False)
    panel(back, 0, 4.676, 0.117, 7.51, 0.171, 0.166, OAK)
    for s in BOTH:
        panel(back, s * 2.471, 2.341, 0.094, 0.146, 4.618, 0.17, CUT)
    rose(back, 0, 5.682, 0.881)
    if entry:
        round_door(back, 0, 0.143, 1.35, 2.808, OAK, True)
    else:
        lancet(back, 0, 0.877, 1.054, 3.18, True)
    elevation(m, back, 180, 0.415)
    return m


def yard_wall(style="coping"):
    """A 2.50 m span with dressed faces on both sides and a dry joint on X."""
    m = mesh()
    if style == "post":
        for y, w, h, c in [
            (0.109, 0.637, 0.218, MORTAR),
            (0.578, 0.527, 0.831, SAND[1]),
            (0.978, 0.601, 0.151, MORTAR),
            (1.088, 0.678, 0.111, SAND[2]),
        ]:
            m.box((0, y, 0), (w, h, w), c, b=0.045)
        m.lathe(V(0, 1.127, 0), [(0.421, 0), (0.099, 0.181)], 4, STONE, phase=pi / 4)
        return m
    m.box((0, 0.411, 0), (2.446, 0.822, 0.376), MORTAR)
    for j in range(4):
        count = 4 + j % 2
        for i in range(count):
            x = 2.5 * ((i + 0.5) / count - 0.5)
            c = (ASH if style == "slate" else SAND)[(i + j * 3) % 5]
            for t in BOTH:
                m.box(
                    (x, 0.108 + j * 0.202, t * 0.169),
                    (2.5 / count - 0.018, 0.185, 0.131),
                    c,
                    skip="z" if t > 0 else "Z",
                )
    for i in range(5):
        c = (MORTAR, ASH[1], ASH[0], ASH[3], MORTAR)[i]
        x = i * 0.5 - 1
        m.box((x, 0.864, 0), (0.49, 0.118, 0.532), c)
        m.box((x, 0.973, 0), (0.461, 0.141, 0.459), tint(c, 1.232), b=0.035)
    if style == "ivy":
        vine(
            m, [V(-1.063 + i * 0.187, 0.829 + 0.099 * sin(i * 0.94), 0.274) for i in range(12)], berry=BRASS
        )
        vine(m, [V(0.361 + 0.065 * cos(i * 1.175), 0.872 - 0.127 * i, 0.249) for i in range(6)], far=True)
    return m


def marker(style):
    m = mesh()
    if style == "slab":
        m.box((0, 0.069, 0), (0.78, 0.138, 1.487), MORTAR, b=0.088)
        m.box((0, 0.153, 0), (0.692, 0.09, 1.391), SAND[1], b=0.099)
        m.box((0, 0.196, 0), (0.611, 0.072, 1.302), LIMESTONE, b=0.062)
        m.box((0, 0.236, 0), (0.087, 0.029, 0.861), ASH[2])
        m.box((0, 0.237, -0.172), (0.401, 0.041, 0.082), ASH[2])
        return m
    m.box((0, 0.064, 0), (0.671, 0.128, 0.422), ASH[2], b=0.054)
    m.box((0, 0.144, 0), (0.592, 0.081, 0.334), SAND[0], b=0.041)
    if style == "cross":
        m.box((0, 0.592, 0), (0.181, 0.893, 0.168), LIMESTONE, b=0.018)
        m.box((0, 0.783, 0), (0.583, 0.152, 0.154), SAND[2])
        for s in BOTH:
            p = Mesh()
            disc(p, 0, 0.786, 0.12, 0.131, MORTAR, 8, 0.065)
            disc(p, 0, 0.786, 0.137, 0.087, SAND[1], 8, 0.05)
            elevation(m, p, 90 - 90 * s, 0)
    else:
        h = 0.725 if style == "slate" else 0.6
        r = 0.278
        points = (
            [(r, 0.132)]
            + [(r * cos(i * pi / 10), h + r * sin(i * pi / 10)) for i in range(11)]
            + [(-r, 0.132)]
        )
        carving(m, points, 0.111, -0.111, "7b7475" if style == "slate" else LIMESTONE)
        disc(m, 0, h, 0.126, 0.136, MORTAR, 10, 0.043)
        for a in range(6):
            k = rot(60 * a, Z)
            m.face(
                [
                    V(0, h, 0.138) + k @ q
                    for q in (V(0, 0.018, 0), V(0.025, 0.066, 0), V(0, 0.114, 0), V(-0.025, 0.066, 0))
                ],
                SAND[2],
                Z,
            )
        for i in range(3):
            m.plane(V(0, h - 0.21 - i * 0.07, 0.123), (0.281, 0.242, 0.164)[i], 0.021, MORTAR)
    return m


def yard_path():
    """A single 2.5 m stretch of flat walking stones."""
    m = mesh()
    for j in range(5):
        edges = [-0.721, -0.19, 0.216, 0.721] if j % 2 == 0 else [-0.721, 0.099, 0.721]
        for i, (a, b) in enumerate(pairwise(edges)):
            c = (SAND[1], SAND[0], SAND[2], STONE, ASH[3], SAND[3])[(j * 2 + i) % 6]
            m.box(
                ((a + b) / 2, 0.011, j * 0.5 - 1),
                (b - a - 0.024, 0.064 + 0.005 * ((i + j) % 3), 0.472),
                c,
                b=0.061,
            )
    return m


MODELS = {
    "wk-churchyard-wall": {
        "coping": yard_wall,
        "slate": lambda: yard_wall("slate"),
        "ivy": lambda: yard_wall("ivy"),
    },
    "wk-coping-pier": {None: lambda: yard_wall("post")},
    "wk-churchyard-marker": {k: lambda k=k: marker(k) for k in ("round", "cross", "slab", "slate")},
    "wk-flagstone-walk": {None: yard_path},
    "wk-parish-chapel": {"near": chapel, "distant": lambda: chapel(True)},
    "wk-chapel-gable": {"entrance": gable, "east": lambda: gable(False)},
    "wk-chapel-door": {None: entrance},
    "wk-lychgate": {"open": lambda: lychgate(True), "closed": lychgate},
    "wk-bellcote": {None: bellcote},
    "wk-ridge-cross": {None: ridge_cross},
}

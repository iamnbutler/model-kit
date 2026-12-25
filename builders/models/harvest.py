"""Harvest props on World Kit's field grid. The fronts face +Z.

Gate leaves swing about the left post. Full panels occupy a 2.5 m run.
Use a half bay for the wicket. The wattle meshes share their weaving pattern.
"""

from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

from mesh import Mesh, V, X, Y, Z, rot, tint, unit
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    IRON,
    LINEN,
    OAK,
    RED,
    TEAL,
    disc,
    stud,
)

STRAW = "d28731"
GRAIN = "edb34e"
BUTTER = "ffd677"
ASH = "c6854e"
SAGE = "486446"
TWILL = "296381"


def rough():
    return Mesh(ao=0.21, rough=0.86)


def pointed(m, x, z, h, r, c):
    m.box((x, (h - 0.1) / 2, z), (r, h - 0.1, r), c, skip="Y")
    ring = [V(x + a * r * 0.5, h - 0.1, z + b * r * 0.5) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    cap = [V(x + (p[0] - x) * 0.5, h, z + (p[2] - z) * 0.5) for p in ring]
    for i in range(4):
        m.face(
            [ring[i - 1], ring[i], cap[i], cap[i - 1]],
            tint(c, 1.17),
            ring[i] + ring[i - 1] - V(x, h - 0.1, z) * 2,
        )
    m.face(cap, tint(c, 1.4), Y)


def wattle(m, w, n, bottom, top):
    pitch = w / (n - 1)
    for i in range(n):
        x = pitch * i - w / 2
        wood = (OAK, CUT, ASH)[i % 3]
        m.cylinder((x, bottom, 0), (x, top + 0.019 * cos(i * 2.1), 0), (0.041, 0.028), wood, 6)
    # Each strip alternates between the near and far faces of the uprights.
    for row in range(12):
        y = bottom + (top - bottom) * (0.072 + row * 0.072)
        for i in range(n - 1):
            if row in (9, 10) and abs(i + 0.5 - (n - 1) / 2) < 1:
                continue
            tone = (HONEY, ASH, "ae6432", "ce8b4c")[row % 4]
            a = V((i + 0.0) * pitch - w / 2, y, (-1) ** (i + row) * 0.042)
            b = V((i + 1) * pitch - w / 2, y, -a[2])
            # Slice each end on the upright's X plane, so the next strip joins flush.
            face = (V(0, -0.020, -0.016), V(0, 0.020, -0.016), V(0, 0.020, 0.016), V(0, -0.020, 0.016))
            for d, e in pairwise(face + face[:1]):
                m.face([a + d, a + e, b + e, b + d], tone, d + e)
            if not i or row in (9, 10) and i == (n + 1) // 2:
                m.face([a + d for d in face], tone, -X)
            if i == n - 2 or row in (9, 10) and i == (n - 5) // 2:
                m.face([b + d for d in face], tone, X)


def rail(woven):
    m = rough()
    if woven:
        wattle(m, 2.392, 11, 0, 1.007)
        for s in BOTH:
            for y in (0.184, 0.79):
                m.cylinder((s * 1.196, y, 0), (s * 1.196, y + 0.062, 0), 0.051, "81502f", 7)
    else:
        for s in BOTH:
            pointed(m, s * 1.166, 0, 1.175, 0.168, OAK)
        for i in range(3):
            y = 0.313 + i * 0.329
            m.box((0, y, 0.072), (2.464, 0.128, 0.104), CUT if i == 1 else HONEY)
            for s in BOTH:
                disc(m, 1.166 * s, y, 0.138, 0.027, IRON, 6, 0.032)
        m.beam((-1.123, 0.307, -0.067), (1.123, 0.961, -0.067), 0.084, 0.073, CUT, ref=Y)
    return m


def gate(half=False, opened=False):
    m = rough()
    span, top = (1.25, 1.115) if half else (2.5, 1.25)
    post = 0.127 if half else 0.175
    left = -(span - post - 0.026) * 0.5
    for s in BOTH:
        x = -left * s
        pointed(m, x, 0, top, post, OAK)
        m.box((x, top - 0.137, 0), (post + 0.022, 0.061, post + 0.022), IRON, b=0.025)
        stud(m, x, top - 0.136, post * 0.5 + 0.026, 0.027)
    # In the open state the iron knuckle stays on the post axis.
    axis = V(left + post / 2 + 0.032, 0, 0.095)
    leaf = Mesh()
    w = span - 2 * post - 0.101
    for i in (0, 1):
        leaf.box(
            (0.063 + i * (w - 0.126), 0.559 if half else 0.572, 0.0),
            (0.115, 0.829 if half else 0.905, 0.105),
            CUT,
        )
    if half:
        fill = Mesh()
        wattle(fill, w - 0.223, 5, 0.16, 0.895)
        leaf.put(fill, V(w / 2, 0, -0.016))
        leaf.box((w / 2, 0.944, 0), (w + 0.017, 0.088, 0.118), HONEY)
    else:
        for i in range(5):
            y = 0.215 + i * 0.185
            leaf.box((w * 0.5, y, 0.071), (w, 0.094, 0.064), ASH if i % 2 == 0 else HONEY)
        leaf.beam((0.081, 0.196, -0.05), (w - 0.081, 0.981, -0.05), 0.115, 0.068, CUT, ref=Y)
    for y in (0.215, 0.955):
        m.box((left + 0.045, y, 0.091), (post + 0.072, 0.051, 0.049), IRON)
        m.cylinder(axis + (y - 0.066) * Y, axis + (y + 0.07) * Y, 0.039, IRON)
        m.cylinder(axis + (y + 0.061) * Y, axis + (y + 0.092) * Y, 0.044, GOLD)
        leaf.box((0.194, y, 0.087 if half else 0.111), (0.376, 0.071, 0.046), IRON, b=0.012)
        for x in (0.084, 0.317):
            stud(leaf, x, y, 0.118 if half else 0.151, 0.022)
        if not half:
            for x in (w - 0.058, w - 0.205):
                disc(leaf, x, y, 0.114, 0.02, IRON, 6, 0.02)
    leaf.box((w - 0.061, 0.763, 0.081), (0.097, 0.131, 0.105), IRON)
    leaf.box((w - 0.06, 0.773, 0.153), (0.056, 0.064, 0.076), GOLD, b=0.014)
    leaf.box((w + 0.014, 0.762, 0.096), (0.169, 0.043, 0.043), IRON)
    m.box((-left - 0.016, 0.764, 0.157), (0.101, 0.148, 0.103), DARK, b=0.012)
    m.box((-left - 0.016, 0.764, 0.21), (0.084, 0.069, 0.032), GOLD, b=0.008)
    m.put(leaf, axis, rot(-82 if opened else 0))
    return m


def scarecrow(blue=False):
    m = rough()
    coat = TWILL if blue else SAGE
    hat = "ad4632" if blue else STRAW
    m.box((0, 0.844, 0), (0.099, 1.688, 0.102), CUT, b=0.011)
    m.lathe(
        V(0, 0, 0),
        [(0.211, 0.698), (0.257, 0.754), (0.186, 1.012), (0.246, 1.322), (0.206, 1.442), (0.091, 1.506)],
        10,
        coat,
        phase=pi / 10,
    )
    m.lathe(V(0, 0.972, 0), [(0.209, 0), (0.204, 0.069)], 10, DARK, phase=pi / 10)
    m.box((0, 1.006, 0.191), (0.104, 0.091, 0.046), GOLD)
    m.box((0, 1.007, 0.216), (0.061, 0.055, 0.023), OAK)
    m.box((0, 1.342, 0), (1.429, 0.073, 0.074), OAK)
    for s in BOTH:
        a, b = V(s * 0.124, 1.352, 0), V(s * 0.599, 1.288, 0)
        axis = unit(b - a)
        m.lathe(
            a,
            [(0.152, 0), (0.119, 0.162), (0.107, 0.272), (0.133, 0.439), (0.115, 0.496)],
            8,
            coat,
            axis=axis,
        )
        m.cylinder(a + axis * 0.397, a + axis * 0.457, 0.138, tint(coat, 1.44), 8)
        for i in range(9):
            off = V(0, cos(tau * i / 9), sin(tau * i / 9))
            m.cylinder(
                b + off * 0.058 - axis * 0.047,
                b + off * 0.121 + axis * (0.13 + 0.046 * sin(i * 2.8)),
                (0.019, 0.006),
                GRAIN if i % 3 else BUTTER,
                5,
            )
    for i in range(15):
        d = rot(24 * i) @ Z
        m.cylinder(
            Y * 0.753 + d * 0.185,
            Y * (0.624 + 0.049 * cos(i * 10)) + d * 0.251,
            (0.023, 0.009),
            GRAIN if i % 2 else BUTTER,
            4,
        )
    for i, z in enumerate((0.207, 0.224, 0.245)):
        disc(m, 0, 1.12 + i * 0.091, z, 0.026, LINEN, 7)
    for i in range(3):
        m.box(
            (0.081 + i * 0.024, 0.85, 0.195 - i * 0.013),
            (0.021, 0.103, 0.027),
            ("c78a48", "884931", "da944c")[i],
            R=rot(32),
        )
    m.lathe(
        Y * 1.458, [(0.104, -0.054), (0.216, 0.043), (0.192, 0.111), (0.137, 0.137)], 10, RED, phase=0.32
    )
    for i in range(2):
        m.beam(
            (-0.056, 1.545, 0.16),
            (-0.207 - i * 0.106, 1.164 + i * 0.107, 0.261),
            0.093,
            0.043,
            RED if i == 0 else "d43931",
            ref=X,
        )
    m.lathe(
        Y * 1.553,
        [
            (0.104, 0.004, "ca8e51"),
            (0.216, 0.103, "e4ac66"),
            (0.226, 0.285, LINEN),
            (0.169, 0.364, "e8b577"),
        ],
        12,
        LINEN,
        phase=pi / 12,
    )
    for s in BOTH:
        disc(m, s * 0.088, 1.776, 0.213, 0.032, DARK, 8, 0.046)
        disc(m, s * 0.088 - 0.009, 1.787, 0.224, 0.009, LINEN, 6, 0.016)
    m.cylinder(V(0, 1.721, 0.192), V(-0.007, 1.682, 0.307), (0.048, 0.007), "e77429", 7)
    for i in range(5):
        x = (i - 2) * 0.033
        m.box(
            (x, 1.649 + 0.017 * (i - 2) ** 2 / 4, 0.214 - abs(x) * 0.28),
            (0.026, 0.012, 0.033),
            DARK,
            R=rot((i - 2) * 12, Z),
        )
    hatmesh = Mesh()
    hatmesh.lathe(
        V(0, 0, 0),
        [(0.366, -0.033), (0.392, 0.009), (0.228, 0.048), (0.191, 0.071), (0.148, 0.253), (0.101, 0.265)],
        12,
        hat,
    )
    hatmesh.lathe(V(0, 0, 0), [(0.201, 0.061), (0.19, 0.116)], 12, "2c3545" if blue else TEAL)
    m.put(hatmesh, V(0, 1.88, 0), rot(7 if blue else -6, Z))
    return m


def hayrick(long=False):
    """A wind-combed stack. Faceted ledges break up the straw without a texture."""
    m = rough()
    rng = Random(71)
    profile = [
        (0.85, 0, "b26725"),
        (0.904, 0.22, "d28634"),
        (0.886, 0.62, GRAIN),
        (0.96, 0.636, STRAW),
        (0.892, 1.15, BUTTER),
        (0.998, 1.173, "d79532"),
        (0.863, 1.527, GRAIN),
        (0.92, 1.568, "e19736"),
        (0.611, 1.949, "f0bb52"),
        (0.672, 1.971, "df9635"),
        (0.37, 2.277, GRAIN),
        (0.038, 2.462, "ffd477"),
    ]
    n = 20
    m.lathe(V(0, 0, 0), profile, n, STRAW, phase=pi / n)
    for j in range(n):
        a = tau * j / n
        d = V(cos(a), 0, sin(a))
        side = V(-sin(a), 0, cos(a))
        for num in (3, 5, 7, 9):
            r, h, _ = profile[num]
            for i in range(3):
                pos = d * (r * 0.974) + side * r * (i - 1) * 0.099 + Y * (h + 0.009)
                m.cylinder(
                    pos,
                    pos + d * rng.uniform(0.016, 0.039) - Y * rng.uniform(0.049, 0.131),
                    (0.022, 0.008),
                    rng.choice((GRAIN, BUTTER, "e89735")),
                    4,
                )
    for i in BOTH:
        m.cylinder((0.095 * i, 2.185, 0), (0.081 * i, 2.57, 0.038), 0.038, HONEY, 6)
    if long:
        return rough().put(m, scale=[1.505, 0.736, 0.864])
    return m


def skep(m, x, y, cover):
    pt = V(x, y, 0)
    profile = [(0.205, 0, "a15b2d")]
    for i in range(8):
        r = 0.222 - 0.00204 * i * i
        profile.extend(
            [(r, 0.031 + i * 0.067, (GRAIN, "f4bc60")[i % 2]), (r - 0.015, 0.067 + i * 0.067, "bf7429")]
        )
    profile.append((0.043, 0.575, BUTTER))
    m.lathe(pt, profile, 16, GRAIN, phase=pi / 16)
    m.box((x, y + 0.074, 0.202), (0.106, 0.083, 0.045), DARK, b=0.01)
    m.box((x, y + 0.034, 0.256), (0.182, 0.033, 0.12), CUT)
    if cover:
        m.lathe(
            pt,
            [(0.26, 0.392, CUT), (0.314, 0.409, GRAIN), (0.157, 0.603, "ffd276"), (0.07, 0.668, STRAW)],
            14,
            GRAIN,
        )
        m.cylinder(pt + 0.654 * Y, pt + 0.725 * Y, (0.069, 0.05), OAK, 8)


def apiary(pair=False):
    m = rough()
    w = 1.67 if pair else 0.563
    for i in BOTH:
        for s in BOTH:
            a = V(i * (w * 0.5 - 0.052), 0.014, s * 0.188)
            b = V(i * (w * 0.5 - 0.094), 0.295, s * 0.139)
            m.beam(a, b, 0.086, 0.089, CUT, ref=X)
        m.box((0, 0.242, 0.142 * i), (w - 0.076, 0.069, 0.079), OAK)
    for i in range(4):
        m.box((0, 0.309, (i - 1.5) * 0.123), (w, 0.063, 0.116), HONEY if i % 2 else ASH, b=0.013)
    for x in (-0.469, 0.469) if pair else (0,):
        skep(m, x, 0.34, not pair)
    return rough().put(m, -Y * min(p[:, 1].min() for p, *_ in m.faces))


def threshing_floor():
    m = rough()
    rng = Random(196)
    m.cylinder((0, -0.029, 0), (0, 0.061, 0), 2.447, "7a6053", 44)
    m.cylinder((0, 0.053, 0), (0, 0.109, 0), 0.433, "d5ba91", 12, phase=pi / 12)
    for j, (r, w, n) in enumerate(
        ((0.45, 0.42, 14), (0.89, 0.469, 20), (1.38, 0.431, 26), (1.835, 0.405, 32), (2.262, 0.231, 36))
    ):
        kerb = j == 4
        for i in range(n):
            a = (i + j * 0.37) * tau / n
            start = V(cos(a), 0, sin(a))
            b = a + tau / n - 0.018 / r
            stop = V(cos(b), 0, sin(b))
            height = rng.uniform(0.178, 0.259) if kerb else 0.111
            c = rng.choice(
                ("ac8367", "996a52", "b88760") if kerb else ("d2a979", "e1bd90", "d7b083", "deb88c")
            )
            base = [start * (r + 0.005), start * (r + w), stop * (r + w), stop * (r + 0.005)]
            m.face(base, tint(c, 0.7), -Y)
            m.face([p + Y * height for p in base], c, Y)
            for k, (q, v) in enumerate(pairwise(base + base[:1])):
                m.face(
                    [q, v, v + Y * height, q + Y * height], tint(c, 0.79), V(v[2] - q[2], 0, q[0] - v[0])
                )
    for i in range(94):
        a = rng.uniform(0, tau)
        r = rng.uniform(1.05, 2.119)
        x, z = r * cos(a), r * sin(a)
        m.box(
            (x, 0.113, z),
            (0.151, 0.012, 0.022),
            rng.choice((STRAW, GRAIN, BUTTER)),
            R=rot(rng.randrange(165)) @ rot(rng.uniform(-4, 4), Z),
        )
    return m


def flail():
    m = rough()
    m.cylinder((-0.935, 0.035, 0), (0.388, 0.035, 0), (0.035, 0.03), HONEY, 9)
    m.cylinder((0.238, 0.035, 0), (0.377, 0.035, 0), 0.041, OAK, 9)
    m.cylinder((0.377, 0.038, 0), (0.505, 0.058, -0.079), 0.026, DARK, 7)
    tail = V(0.496, 0.056, -0.064)
    end = V(0.917, 0.056, -0.44)
    m.cylinder(tail, end, (0.048, 0.056), CUT, 9)
    for f in (0.063, 0.896):
        m.cylinder(tail + (end - tail) * f, tail + (end - tail) * (f + 0.054), 0.061, IRON, 9)
    return rough().put(m, -Y * min(p[:, 1].min() for p, *_ in m.faces))


MODELS = {
    "wk-field-rail": {None: partial(rail, False)},
    "wk-wattle-hurdle": {None: partial(rail, True)},
    "wk-field-gate": {"closed": gate, "open": partial(gate, False, True)},
    "wk-wicket": {"closed": partial(gate, True), "open": partial(gate, True, True)},
    "wk-scarecrow": {"straw": scarecrow, "blue": partial(scarecrow, True)},
    "wk-hayrick": {"round": hayrick, "long": partial(hayrick, True)},
    "wk-bee-skep": {"hood": apiary, "pair": partial(apiary, True)},
    "wk-threshing-floor": {None: threshing_floor},
    "wk-threshing-flail": {None: flail},
}

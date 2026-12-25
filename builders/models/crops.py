"""Market garden tiles. A crop and its ridges share the centre of a 2.5 m square.

Rows run along X. The crowns of the ridges are 10 cm above grade.
Plant positions persist from one growing stage to the next.
"""

from functools import partial
from itertools import pairwise
from math import cos, sin, tau
from random import Random

from mesh import Mesh, V, X, Y, Z, rot, tint, unit
from thimblewick import BOTH, CUT, HONEY, OAK

MOSS = "5b843c"
MINT = "a0c650"
LAUREL = "346635"
STRAW = "efb447"
HUSK = "ffda73"
ROW = (-1, -0.5, 0, 0.5, 1)


def garden():
    return Mesh(rough=0.85, ao=0.14)


def leaf(m, p, d, w, c, bend=0.03):
    """A folded leaf with a lighter turned edge and a shaded underside."""
    cross = unit(V(-d[2], 0, d[0]))
    up = unit(V(0, 1, 0) - unit(d) * unit(d)[1])
    hub = p + d * 0.52 + Y * bend
    rim = [p, hub + w * cross, p + d, hub - w * cross]
    for a, b in pairwise(rim + rim[:1]):
        m.face([a, b, hub + up * w * 0.27], [c, tint(c, 1.09), tint(c, 0.89)], up)
        m.face([a, b, hub - up * w * 0.19], tint(c, 0.73), -up)


def sprig(m, p, a, r, h, w, c):
    d = V(r * cos(a), h, r * sin(a))
    leaf(m, p, d, w, c, r * 0.21)


def furrows(rough=False):
    m = garden()
    rng = Random(14)
    earth = "714033"
    profile = [
        (-0.25, 0.014),
        (-0.17, 0.048),
        (-0.107, 0.092),
        (-0.031, 0.1),
        (0.074, 0.10),
        (0.186, 0.042),
        (0.25, 0.014),
    ]
    for j, z in enumerate(ROW):
        for i, ((a, h), (b, t)) in enumerate(pairwise(profile)):
            for k in range(5):
                x = -1.25 + k * 0.5
                q = V(x, h, z + a)
                v = V(0, t - h, b - a)
                s = (0.82, 0.97, 1.07, 1.05, 1.01, 0.81)[i]
                m.face(
                    [q, q + v, q + v + 0.5 * X, q + 0.5 * X],
                    tint("97583b", s * rng.uniform(0.958, 1.035)),
                    Y,
                )
        for side in BOTH:
            for (a, h), (b, t) in pairwise(profile):
                x = side * 1.25
                m.face(
                    [V(x, -0.06, z + a), V(x, h, z + a), V(x, t, z + b), V(x, -0.06, z + b)],
                    earth,
                    X * side,
                )
    for side in BOTH:
        m.plane(V(0, -0.023, side * 1.25), 2.5, 0.074, earth, Z * side)
    m.plane(V(0, -0.06, 0), 2.5, 2.5, "64392f", -Y)
    stones = []
    for i in range(65 if rough else 35):
        r = rng.uniform(0.017, 0.046)
        pt = V(
            rng.uniform(-1.18, 1.18),
            0.013,
            rng.choice((-0.75, -0.25, 0.25, 0.75)) + rng.uniform(-0.05, 0.05),
        )
        if any((pt[0] - px) ** 2 + (pt[2] - pz) ** 2 < (r + other) ** 2 for px, pz, other in stones):
            continue
        stones.append((pt[0], pt[2], r))
        m.lathe(
            pt,
            [(r * 0.84, -0.008), (r, 0.013), (r * 0.62, r * 0.96 + 0.017)],
            5,
            rng.choice(("83462c", "af6c45", "b8875f") if not rough else ("998174", "b18b70", "c0a47e")),
            phase=i,
        )
    if rough:
        for i in range(15):
            p = V(rng.uniform(-1.11, 1.11), 0.01, rng.choice((-0.75, -0.25, 0.25, 0.75)))
            for j in range(3):
                sprig(m, p, i + 2.1 * j, 0.086, 0.094 + j * 0.029, 0.017, MOSS)
    return m


def roots(kind, stage):
    m = garden()
    cabbage = kind == "cabbage"
    rng = Random(22 if cabbage else 83)
    for z in ROW:
        for x in ROW:
            p = V(x + rng.uniform(-0.041, 0.041), 0.085, z + rng.uniform(-0.035, 0.035))
            angle = rng.uniform(0, tau)
            size = rng.uniform(0.86, 1.07)
            if stage and cabbage:
                r = (0.08 if stage == 1 else 0.14) * size
                m.lathe(
                    p,
                    [
                        (r * 0.36, 0.005, "3f7c4a"),
                        (r, r * 0.94, "72a950"),
                        (r * 0.75, r * 1.46, "b0d472"),
                        (r * 0.25, r * 1.68, "d0df8a"),
                    ],
                    8,
                    MOSS,
                    phase=angle,
                )
            if stage == 2 and not cabbage:
                r = 0.102 * size
                m.lathe(
                    p,
                    [
                        (0.022, -0.057, "fff0bc"),
                        (r, 0.017, "fff1d2"),
                        (r, 0.069, "be5b7e"),
                        (0.06, 0.092, "8a395f"),
                    ],
                    8,
                    "ffeecc",
                    phase=angle,
                )
            anchor = p + Y * (0.063 if stage == 2 and not cabbage else 0.009)
            n = (3, 6, 9)[stage]
            for j in range(n):
                a = angle + j * 2.4
                width = (0.032, 0.061, 0.087)[stage] * size
                radius = (0.088, 0.16, 0.205)[stage] * size
                if cabbage:
                    w = width * (1.08 if j < 5 else 0.92)
                    sprig(
                        m,
                        anchor,
                        a,
                        radius * (1.02 if j < 5 else 0.76),
                        width * (1.18 + (j % 4) * 0.31),
                        w,
                        ("498653", "549a62", "85b45f", "68a365")[j % 4],
                    )
                else:
                    sprig(
                        m,
                        anchor,
                        a,
                        radius * (0.72 + 0.11 * (j % 4)),
                        width * (1.48 + (j % 3) * 0.59),
                        width * 0.66,
                        ("68952f", "9abb44", "6e9d3c")[j % 3],
                    )
    return m


def stook():
    m = garden()
    for j in range(8):
        a = j * tau / 8
        d = V(cos(a), 0, sin(a))
        foot = d * 0.24
        line = unit(Y - 0.31 * d)
        tip = 0.817 + 0.038 * sin(5 * a)
        m.lathe(
            foot,
            [
                (0.103, 0.034, "bf752b"),
                (0.078, 0.233, STRAW),
                (0.052, 0.445, "e0a341"),
                (0.1, 0.67, HUSK),
                (0.066, tip - 0.031, "ffc959"),
                (0.009, tip + 0.071, "d78f37"),
            ],
            6,
            STRAW,
            axis=line,
            phase=j,
        )
        m.cylinder(
            foot + line * 0.604 + d * 0.08,
            foot + line * (tip + 0.076) + d * 0.141,
            (0.026, 0.006),
            "db8d36",
            5,
        )
        m.cylinder(
            foot + line * 0.617 + d * 0.077,
            foot + line * (tip + 0.121) + d * 0.079,
            (0.018, 0.002),
            "ffe18c",
            4,
        )
        m.cylinder(foot + line * 0.31, foot + line * 0.357, 0.085, "91492c", 7)
    m.lathe(V(0, 0, 0), [(0.154, 0.52), (0.158, 0.562), (0.124, 0.592)], 10, "905730")
    return m


def cereal(kind, stage):
    m = garden()
    ripe = stage == 2
    barley = kind == "barley"
    rng = Random(42 if barley else 46)
    for i, z in enumerate(ROW):
        for j in range(13):
            a = rng.uniform(0, tau)
            l = rng.uniform(0.84, 1.12)
            p = V((j - 6) * 0.181 + rng.uniform(-0.035, 0.035), 0.087, z + rng.uniform(-0.067, 0.067))
            if not stage:
                for k in range(3 if barley else 4):
                    sprig(
                        m,
                        p,
                        a + k * 2.24,
                        0.096 if barley else 0.071,
                        (0.089 if barley else 0.13) * l * (1 + k * 0.085),
                        0.022 if barley else 0.017,
                        ("519554", "9ab444")[j % 2] if barley else (MOSS, MINT)[(j + k) % 2],
                    )
                continue
            if ripe and barley:
                m.cylinder(p, p + V(0.017, 0.098 * l, 0), (0.023, 0.017), "cc8936", 4)
                continue
            h = (0.615 if ripe else 0.329 if barley else 0.387) * l
            top = p + V(0.087 * cos(a), h, 0.076 * sin(a))
            hue = (
                (STRAW, "e6a63d", "e2ad4b", "f1bd4c")[(i + j) % 4]
                if ripe
                else ("7aa349", "6f9a3b", "94b544")[j % 3]
            )
            m.cylinder(p, top, (0.022, 0.011), hue, 4)
            for k in range(3):
                sprig(
                    m,
                    p + (top - p) * (0.11 + 0.22 * k),
                    a + k * 2.8,
                    0.136,
                    h * 0.38,
                    0.028,
                    tint(hue, 0.82 + 0.08 * k),
                )
            ear = unit(V(0.71 if barley else 0.27, 1, 0.24 * sin(a)))
            m.lathe(
                top - 0.019 * ear,
                [
                    (0.021, 0, hue),
                    (0.052, 0.081, HUSK if ripe else MINT),
                    (0.043, 0.151, "e9a337" if ripe else "8cba44"),
                    (0, 0.214, "ffe491" if ripe else "c4d875"),
                ],
                5,
                hue,
                axis=ear,
                phase=j,
            )
            if barley:
                for side in BOTH:
                    m.cylinder(
                        top + 0.104 * ear + 0.033 * Z * side,
                        top + 0.237 * ear + 0.057 * Z * side,
                        (0.009, 0),
                        "c5ce63",
                        4,
                    )
    if ripe and barley:
        for i in BOTH:
            for j in BOTH:
                m.put(stook(), V(0.57 * i, 0.068, 0.51 * j), rot(i * 17 + j * 5), scale=0.74)
    return m


def flax(stage):
    m = garden()
    rng = Random(73)
    for z in ROW:
        for i in range(9):
            p = V((i - 4) * 0.265 + rng.uniform(-0.059, 0.059), 0.086, z + rng.uniform(-0.053, 0.053))
            a = rng.uniform(0, tau)
            tone = (MOSS, "5b943e", "bd802f")[stage]
            tip = p + V(
                0.062 * cos(a), (0.127, 0.518, 0.62)[stage] * rng.uniform(0.83, 1.069), 0.069 * sin(a)
            )
            m.cylinder(p, tip, (0.016, 0.008), tone, 4)
            for n in range(5):
                sprig(
                    m, p + (tip - p) * (0.13 + 0.12 * n), a + n * 2.4, 0.085, 0.088, 0.017, tint(tone, 1.24)
                )
            if stage == 1:
                flower = Mesh()
                for k in range(5):
                    v = rot(k * 72) @ X
                    leaf(
                        flower,
                        V(0, 0, 0),
                        v * 0.089 + Y * 0.014,
                        0.034,
                        ("7fa3ee", "6289d9", "7497ea")[i % 3],
                        0.0005,
                    )
                flower.cylinder(V(0, -0.012, 0), V(0, 0.025, 0), (0.026, 0.018), "ffdc5c", 6)
                m.put(flower, tip, rot(a * 57) @ rot(17 + i % 4 * 6, Z))
            elif stage == 2:
                for j in BOTH:
                    end = tip + V(j * 0.05, 0.039 + 0.02 * j, 0)
                    m.cylinder(tip - Y * 0.035, end, 0.008, tone, 4)
                    m.lathe(
                        end, [(0.011, -0.012), (0.042, 0.027), (0.032, 0.064), (0.007, 0.08)], 6, "dfad4e"
                    )
    return m


def vine_fruit(m, p, r, tone):
    # Ribbed, continuous skin. The stalk enters the recessed crown.
    ribs = 18
    previous = None
    for radius, height, t in (
        (0.34, 0, 0.64),
        (0.86, 0.18, 0.8),
        (1, 0.75, 0.99),
        (0.86, 1.21, 1.04),
        (0.52, 1.39, 1.08),
        (0.184, 1.27, 0.84),
    ):
        ring = [
            p + r * ((1 - 0.116 * (k % 2)) * radius * (rot(k * 360 / ribs) @ X) + Y * height)
            for k in range(ribs)
        ]
        if previous is None:
            for k in range(ribs):
                m.face([p, ring[k - 1], ring[k]], tint(tone, 0.64), -Y)
        else:
            for k in range(ribs):
                q = 1 - 0.101 * (k % 2)
                m.face(
                    [previous[k - 1], previous[k], ring[k], ring[k - 1]],
                    tint(tone, t * q),
                    ring[k] - p - Y * r * height,
                )
        previous = ring
    for k in range(ribs):
        m.face([p + Y * r * 1.16, ring[k - 1], ring[k]], tint(tone, 0.75), Y)
    m.cylinder(p + Y * 0.97 * r, p + Y * r * 1.55 + X * r * 0.21, (r * 0.19, r * 0.097), "698134", 6)


def pumpkins(stage):
    m = garden()
    for i, x in enumerate((-0.82, 0, 0.82)):
        for j, z in enumerate((-0.55, 0.55)):
            s = 1 if (i + j) % 2 else -1
            p = V(x, 0.079, z)
            if stage:
                runner = [p, p + V(0.113 * s, 0.068, 0.23), p + V(0.185 * s, 0.042, 0.33)]
                for a, b in pairwise(runner):
                    m.cylinder(a, b, 0.022, MOSS, 5)
                vine_fruit(
                    m,
                    p + V(0.159 * s, 0.017, 0.29),
                    (0.113 if stage == 1 else 0.236) * (1 - 0.061 * ((i + j) % 3)),
                    "f37a28" if stage == 2 else "4a9a45",
                )
            for n in range(3 + stage * 4):
                rad = (0.138, 0.235, 0.298)[stage]
                angle = n * 2.4 + i + j
                root = p + V(0.061 * cos(angle), 0.059, 0.064 * sin(angle)) * stage
                if stage:
                    m.cylinder(p, root, 0.014, MOSS, 5)
                sprig(
                    m,
                    root,
                    angle,
                    rad,
                    rad * (0.26 + 0.104 * (n % 3)),
                    rad * 0.371,
                    ("88a834", "66923a", "39773b", "457634")[(n + j) % 4],
                )
    return m


def trellis(kind, stage):
    m = garden()
    hops = kind == "hops"
    for s in BOTH:
        h = 3.42 if hops else 1.21
        rise = V(0, h, -s * (0.42 if hops else 0))
        for x in (-0.625, 0.625):
            p = V(x, 0.07, 0.5 * s)
            end = p + rise
            m.cylinder(p, end, (0.065, 0.04), OAK, 7)
            m.cylinder(end - 0.131 * Y, end - 0.064 * Y, 0.054, HONEY, 7)
            for j in range((5, 13, 18)[stage] if hops else (3, 6, 8)[stage]):
                a = j * 2.12 + x
                d = V(cos(a), 0, sin(a))
                pos = p + rise * (0.045 + j * (0.052 if hops else 0.114))
                hub = pos + d * 0.081
                following = (
                    p + rise * (0.045 + (j + 1) * (0.052 if hops else 0.114)) + rot(-121.47) @ d * 0.081
                )
                m.cylinder(hub, following, 0.021, LAUREL, 5)
                m.cylinder(pos, hub, 0.02, LAUREL, 5)
                for k in BOTH:
                    sprig(
                        m,
                        hub,
                        a + k * 0.55,
                        0.208 if hops else 0.181,
                        0.103,
                        0.083,
                        ("6c9c39", "427b3b", "8bb340")[(j + k) % 3],
                    )
                if stage == 2 and j % 3 == 1:
                    fruit = hub + 0.139 * d
                    m.cylinder(hub, fruit, 0.015, MOSS, 5)
                    if hops:
                        m.lathe(
                            fruit,
                            [
                                (0.004, -0.189, "aaba4a"),
                                (0.057, -0.108, "b3d167"),
                                (0.047, -0.033, "d5e77a"),
                                (0.01, 0, MOSS),
                            ],
                            6,
                            MINT,
                        )
                    else:
                        for k in range(4):
                            dpos = fruit - Y * 0.078 + (rot(120 * k) @ X * 0.042 if k < 3 else -Y * 0.076)
                            m.lathe(
                                dpos,
                                [(0, -0.064), (0.06, -0.021), (0.051, 0.031), (0, 0.064)],
                                6,
                                ("715078", "502e56", "865675", "572e57")[k],
                            )
        if hops:
            m.cylinder(V(-1.25, h - 0.014, s * 0.096), V(1.25, h - 0.014, s * 0.096), 0.025, CUT, 5)
        else:
            for ht in (0.45, 0.97):
                m.cylinder(V(-1.25, ht, s * 0.533), V(1.25, ht, s * 0.533), 0.015, "715537", 5)
    if hops:
        for i in BOTH:
            m.cylinder(V(0.625 * i, h - 0.03, -0.179), V(0.625 * i, h - 0.03, 0.179), 0.045, CUT, 7)
    return m


def plot(kind, stage):
    if kind in ("wheat", "barley"):
        return cereal(kind, stage)
    if kind in ("cabbage", "turnip"):
        return roots(kind, stage)
    if kind == "pumpkin":
        return pumpkins(stage)
    if kind == "flax":
        return flax(stage)
    return trellis(kind, stage)


CROPS = ("wheat", "barley", "flax", "pumpkin", "cabbage", "turnip", "hops", "vine")
MODELS = {
    "wk-furrow": {"tilled": furrows, "stony": partial(furrows, True)},
    "wk-stook": {None: stook},
    **{
        "wk-" + kind + "-plot": {
            state: partial(plot, kind, i) for state, i in (("ripe", 2), ("young", 0), ("growing", 1))
        }
        for kind in CROPS
    },
}

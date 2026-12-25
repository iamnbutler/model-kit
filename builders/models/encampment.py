"""World Kit field camp. Tent doors and the hearth face -Z.
Roof runs are cut in gores over a shallow curve. All dimensions are in metres.
"""

from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

from castle_yard import STEEL, ball, helm
from mesh import Mesh, V, X, Y, Z, rot, tint, unit
from revolving import join, split
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIGHT,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    disc,
    panel,
    stud,
)
from watchtowers import arch

BISCUIT = "deb47d"
OCHRE = "c6782d"
ROPE = "b27b48"
RUSSET = "9c3b31"


def front(m, cloth=False):
    return Mesh(ao=0.21, both=cloth).put(m, R=rot(180))


def seated(m):
    base = min(p[:, 1].min() for p, *_ in m.faces)
    return Mesh(ao=0.166).put(m, -base * Y)


def guy(m, tie, x, z):
    """Spliced linen line over a turned peg with a painted tip."""
    foot = V(x, 0, z)
    pole = unit(V(x * 0.076, 1, z * 0.067))
    m.cylinder(foot + 0.021 * (1 - pole[1] ** 2) ** 0.5 * Y, foot + pole * 0.201, (0.021, 0.028), CUT, 7)
    m.cylinder(foot + pole * 0.161, foot + pole * 0.216, 0.032, RUSSET, 7)
    peg = foot + pole * 0.123
    m.cylinder(peg - 0.021 * Y, peg + 0.022 * Y, 0.035, BISCUIT, 8)
    m.cylinder(peg, tie, 0.0095, ROPE, 5)
    m.cylinder(peg + 0.07 * (tie - peg), peg + 0.13 * (tie - peg), 0.019, HONEY, 6)


def quilt(m, colour):
    """A single bedroll aired flat. The head is at -Z."""
    m.box((0, 0.019, 0), (0.768, 0.038, 1.841), OAK, b=0.077)
    m.box((0, 0.056, 0.002), (0.706, 0.081, 1.758), BISCUIT, b=0.071)
    m.box((0, 0.105, 0.167), (0.743, 0.078, 1.461), colour, b=0.055)
    for j in range(3):
        z = 0.387 + j * 0.091
        m.box((0, 0.112, z), (0.755, 0.081, 0.056), GOLD if j == 1 else LINEN, b=0.012)
    m.box((0, 0.123, -0.47), (0.766, 0.131, 0.225), tint(colour, 0.748), b=0.031)
    m.box((0, 0.134, -0.699), (0.511, 0.117, 0.309), LINEN, b=0.076)
    m.box((0, 0.192, -0.701), (0.39, 0.037, 0.236), "f5d49d", b=0.069)


def bedroll(green=False):
    m = Mesh(ao=0.108)
    quilt(m, TEAL if green else RED)
    return m


def campaign_cot(m):
    for s in BOTH:
        m.box((s * 0.322, 0.252, 0), (0.074, 0.092, 2), OAK)
        for t in BOTH:
            m.box((s * 0.322, 0.208, t * 0.92), (0.084, 0.416, 0.091), CUT, b=0.01)
            m.box((s * 0.322, 0.404, t * 0.92), (0.093, 0.052, 0.103), HONEY)
        m.box((0, 0.259, s * 0.885), (0.693, 0.078, 0.063), OAK)
    m.put(bedroll(True), Y * 0.294, scale=(0.84, 0.93, 0.909))


def map_case(m):
    """Small folding desk with curled chart edges, route and compass."""
    for s in BOTH:
        for t in BOTH:
            m.beam(
                (s * 0.245, 0.009, t * 0.387 + s * 0.031),
                (-s * 0.261, 0.722, t * 0.387 + s * 0.031),
                0.061,
                0.053,
                CUT,
                ref=Z,
            )
        m.cylinder((0, 0.355, s * 0.312), (0, 0.355, s * 0.462), 0.027, IRON, 8)
        m.box((0, 0.685, s * 0.366), (0.636, 0.083, 0.054), OAK)
    m.box((0, 0.745, 0), (0.699, 0.08, 0.993), HONEY, b=0.03)
    m.box((0, 0.798, 0), (0.484, 0.016, 0.649), LINEN, b=0.018)
    for s in BOTH:
        m.cylinder((-0.249, 0.829, s * 0.319), (0.249, 0.829, s * 0.319), 0.031, BISCUIT, 8)
    m.pipe(
        [(x, 0.812, z) for x, z in [(-0.181, -0.17), (-0.069, -0.065), (-0.106, 0.081), (0.16, 0.144)]],
        0.011,
        RED,
        5,
    )
    for x, z in [(-0.181, -0.17), (-0.069, -0.065), (-0.106, 0.081), (0.16, 0.144)]:
        m.cylinder((x, 0.804, z), (x, 0.834, z), 0.018, OAK, 6)
    m.cylinder((0.199, 0.783, 0.415), (0.199, 0.833, 0.415), 0.072, GOLD, 10)
    m.cylinder((0.199, 0.826, 0.415), (0.199, 0.842, 0.415), 0.054, TEAL, 10)
    m.box((0.199, 0.847, 0.415), (0.02, 0.016, 0.085), LINEN, R=rot(-27))


def stores(m):
    m.box((0, 0.183, 0), (0.767, 0.366, 0.412), CUT, b=0.019)
    m.box((0, 0.396, 0), (0.792, 0.109, 0.437), HONEY, b=0.028)
    for d in BOTH:
        m.box((0.239 * d, 0.245, 0), (0.063, 0.433, 0.452), IRON)
        for h in (0.106, 0.4):
            stud(m, 0.239 * d, h, 0.238, 0.016)
    m.box((0, 0.343, 0.222), (0.119, 0.123, 0.043), GOLD, b=0.008)
    disc(m, 0, 0.34, 0.254, 0.026, IRON, 8, 0.029)


def tents(wall=False, closed=False):
    m = Mesh()
    w, d, apex, knee = (1.25, 1.55, 2.454, 0.96) if wall else (0.933, 0.95, 1.728, 0.08)
    trim = TEAL if wall else RUSSET
    canvas = "f1cc8e" if wall else "f5dba3"

    # Canvas ridge and hem lines share vertices, including at the door.
    def cloth(s, u, v):
        slack = 1 - v * v
        return V(
            s * (w * u - 0.042 * sin(pi * u) * slack),
            apex + (knee - apex) * u - slack * (0.057 + 0.026 * sin(pi * u)),
            v * d,
        )

    course = (0, 0.058, 0.11, 0.422, 0.748, 0.889, 0.945, 1)
    run = (-1, -0.948, -0.5, 0, 0.5, 0.948, 1)
    for s in BOTH:
        for i, (u, uu) in enumerate(pairwise(course)):
            for j, (v, vv) in enumerate(pairwise(run)):
                c = (
                    trim
                    if i in (0, 5) or j in (0, 5)
                    else (HONEY if i == 6 else tint(canvas, 1 - 0.043 * (j % 2)))
                )
                a, b, p, q = cloth(s, u, v), cloth(s, u, vv), cloth(s, uu, vv), cloth(s, uu, v)
                m.face([a, b, p], c, Y)
                m.face([a, p, q], c, Y)
        if wall:
            for j, (v, vv) in enumerate(pairwise(run)):
                a, b = cloth(s, 1, v), cloth(s, 1, vv)
                low, high = V(w * s, 0.04, v * d), V(w * s, 0.04, vv * d)
                c = trim if j in (0, 5) else tint(canvas, 0.911 - 0.025 * (j % 2))
                m.face([a - 0.109 * Y, b - 0.109 * Y, high, low], c, s * X)
                m.face([a, b, b - 0.109 * Y, a - 0.109 * Y], trim, s * X)
            m.box((s * w, 0.099, 0), (0.044, 0.18, 2 * d - 0.004), trim)
        else:
            m.box((s * w, 0.051, 0), (0.041, 0.087, 2 * d - 0.006), trim)
        for v in (-1, 0, 1):
            tie = cloth(s, 1 if wall else 0.792, v)
            m.cylinder(tie - X * 0.041, tie + X * 0.041, 0.028, CUT, 6)
            guy(m, tie, s * (w + 0.502 if wall else 1.242), d * v * 1.125)
        if wall:
            for e in BOTH:
                m.cylinder((s * (w - 0.025), 0.034, e * d), (s * (w - 0.025), 1.011, e * d), 0.044, OAK, 7)
        else:
            for e in BOTH:
                pole = V(-s * 0.156, 2.01, e * (d + 0.046) + s * 0.023)
                base = V(s * 0.897, 0.018, e * (d + 0.046) + s * 0.023)
                m.cylinder(base, pole, 0.034, CUT, 8)
                m.cylinder(pole, pole + 0.039 * unit(pole - base), 0.039, IRON, 8)
    # Stretched rear wall, rolled front flaps and weatherproof door.
    for end in BOTH:
        z = d * end
        if wall:
            m.cylinder((0, 0.032 if end < 0 else 1.946, z), (0, 2.685, z), 0.058, CUT, 8)
            m.lathe(
                V(0, 2.593, z),
                [(0.088, 0), (0.094, 0.041), (0.055, 0.129), (0.073, 0.159), (0, 0.237)],
                8,
                GOLD,
            )
            # Twin guy lines leave the path through the door clear.
            for s in BOTH:
                guy(m, V(0, 2.562, z), s * 0.903, end * 2.473)
        else:
            m.cylinder((0, 1.763, z - 0.105), (0, 1.763, z + 0.104), 0.054, OAK, 8)
            m.cylinder((0, 1.763, z - 0.076), (0, 1.763, z + 0.065), 0.066, BISCUIT, 8)
            if end < 0:
                guy(m, V(0, apex + 0.044, z), 0, -1.487)
            else:
                for s in BOTH:
                    guy(m, V(0, apex + 0.044, z), s * 0.777, 1.487)
        a, b, c = (V(0, apex, z), V(w, knee, z), V(-w, knee, z))
        if end < 0 or closed:
            m.face([a, b, c], canvas, end * Z)
        if end < 0 or closed:
            m.plane(V(0, knee / 2, z), w * 2, knee, canvas, end * Z)
            m.box((0, 0.064, z), (w * 2, 0.128, 0.026), trim)
        if wall:
            if end < 0:
                m.box((0, knee + 0.018, z), (2 * w + 0.02, 0.082, 0.076), trim)
                m.box((0, 1.48, z), (0.151, 1.764, 0.095), trim)
                continue
            height = 1.92
            width = w * (apex - height) / (apex - knee)
            m.face([a, V(width, height, z), V(-width, height, z)], canvas, Z)
            m.box((0, height, z), (0.992, 0.083, 0.117), CUT, b=0.021)
            disc(m, 0, 2.151, z + 0.056, 0.134, trim, 10, 0.119)
            stud(m, 0, 2.151, z + 0.109, 0.086)
        if end < 0:
            continue
        if closed:
            m.box((0, 0.847, z + 0.013), (0.089, 1.659, 0.029), trim)
            for i in range(6):
                p = V(0, 0.183 + 0.217 * i, z + 0.04)
                for s in BOTH:
                    m.beam(
                        p + V(-0.074, s * 0.056, 0.007 * s),
                        p + V(0.074, -s * 0.056, 0.007 * s),
                        0.014,
                        0.017,
                        OAK,
                        ref=Z,
                    )
        else:
            for s in BOTH:
                if wall:
                    inner = V(s * width, height, z)
                    corner = V(s * w, knee, z)
                    lower = V(s * 1.027, 0.694, z + 0.098)
                    bottom = V(s * 0.654, 0.027, z)
                    low = V(s * w, 0, z)
                    m.face([inner, corner, lower], canvas, Z)
                    m.face([corner, low, lower], tint(canvas, 0.94), Z)
                    m.face([lower, low, bottom], canvas, Z)
                    m.cylinder(inner, lower, 0.033, trim, 7)
                    m.cylinder(lower, bottom, 0.032, trim, 7)
                    m.box((s * 1.132, 0.698, z + 0.089), (0.316, 0.088, 0.128), trim, b=0.013)
                    stud(m, s * 1.156, 0.698, z + 0.169, 0.039)
                    m.beam(
                        (s * 1.218, 0.899, z - 0.027),
                        (s * 0.372, height, z - 0.042),
                        0.074,
                        0.062,
                        CUT,
                        ref=Z,
                    )
                else:
                    outer = V(s * 0.901, 0.063, z)
                    inner = V(s * 0.534, 0.018, z + 0.026)
                    fold = V(s * 0.647, 0.636, z + 0.042)
                    m.face([a, outer, fold], tint(canvas, 0.9), Z)
                    m.face([fold, outer, inner], canvas, Z)
                    m.pipe([a, fold, inner], 0.026, trim, 6)
                    m.beam(
                        (s * 0.528, 0.623, z + 0.066),
                        (s * 0.709, 0.679, z + 0.066),
                        0.027,
                        0.047,
                        TEAL,
                        ref=Z,
                    )
    m.box((0, 0.027, 0), (w * 1.98, 0.054, d * 2 - 0.028), "684632", b=0.012)
    if wall:
        cot, desk, chest = Mesh(), Mesh(), Mesh()
        campaign_cot(cot)
        map_case(desk)
        stores(chest)
        m.put(cot, V(-0.719, 0.054, -0.28))
        m.put(desk, V(0.738, 0.054, 0.34))
        m.put(chest, V(0.113, 0.054, -0.985))
        m.lathe(
            V(0.839, 0.054, -1.156),
            [
                (0.221, 0),
                (0.221, 0.066),
                (0.166, 0.126),
                (0.198, 0.379),
                (0.222, 0.409),
                (0.218, 0.459),
                (0.101, 0.49),
            ],
            10,
            IRON,
        )
        m.cylinder((0.839, 0.504, -1.156), (0.839, 2.761, -1.156), 0.09, IRON, 9)
        collar = Mesh()
        collar.cylinder(-0.031 * Y, 0.037 * Y, 0.226, IRON, 10)
        collar.cylinder(0.033 * Y, 0.061 * Y, 0.199, STEEL, 10)
        for i in range(8):
            off = V(0.164 * cos(i * pi / 4), 0, 0.164 * sin(i * pi / 4))
            collar.cylinder(off + 0.05 * Y, off + 0.078 * Y, 0.013, GOLD, 6)
        m.put(collar, V(0.839, 1.408, -1.156), rot(-49, Z))
        m.cylinder((0.839, 2.701, -1.156), (0.839, 2.796, -1.156), 0.154, OAK, 9)
    elif not closed:
        m.put(bedroll(), 0.054 * Y, scale=(0.913, 0.94, 0.927))
    return front(m, True)


class Embers(Mesh):
    """Only the hot coals and flames emit light."""

    def glb(self, name):
        doc, body = split(super().glb(name))
        doc.pop("animations")
        doc["materials"].append(
            {
                "name": "Cinders",
                "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1},
                "emissiveFactor": [0.52, 0.055, 0.008],
            }
        )
        doc["meshes"][-1]["primitives"][0]["material"] = 1
        return join(doc, body)


def warm(m, fire, lit):
    if not lit:
        return front(m)
    out = Embers(ao=0.149)
    out.put(m, R=rot(180))
    out.joint(len(out.faces), "Hot coals", V(0, 0, 0), [])
    out.put(fire, R=rot(180))
    return out


def flame(m, base, height, r, lean):
    # The tip reverses its curl a little above the yellow core.
    rings = (
        (0, 0.5, 0, "bc2413"),
        (0.242, 1, -0.012, "fc571b"),
        (0.54, 0.651, 0.31, "ffc32e"),
        (0.741, 0.374, 0.19, "fff396"),
        (1, 0, 0.517, "ffd074"),
    )
    for (y, w, x, c), (h, r2, u, t) in pairwise(rings):
        for i in range(6):
            a = base + Y * (height * y) + X * (x * height * lean)
            b = base + Y * (height * h) + X * (u * height * lean)
            e = rot(i * 60) @ X
            f = rot(i * 60 + 60) @ X
            m.face([a + e * w * r, a + f * w * r, b + f * r2 * r], [c, c, t], e + f)
            if r2:
                m.face([a + e * w * r, b + f * r2 * r, b + e * r2 * r], [c, t, t], e + f)


def hearth(lit=True):
    m, fire = Mesh(), Mesh()
    rng = Random(268)
    for i in range(12):
        a = i * tau / 12
        x, z = cos(a) * 0.527, sin(a) * 0.527
        stone = Mesh()
        stone.lathe(
            V(0, 0, 0),
            [(0.125, 0), (0.14, 0.084), (0.122, 0.154), (0.081, 0.193)],
            6,
            ("7b6252", "996e56", "ae8971", "927965")[i % 4],
        )
        m.put(stone, V(x, 0, z), rot(-i * 30), scale=(1, rng.uniform(0.78, 1.14), 1.047))
    m.lathe(V(0, 0, 0), [(0.437, 0.014), (0.45, 0.033), (0.378, 0.067)], 12, "48282a")
    for i in range(9):
        a = i * tau / 9
        p = V(0.365 * cos(a), 0.096, 0.365 * sin(a))
        m.cylinder(p, 0.279 * p + 0.156 * Y, (0.072, 0.056), DARK if not lit else "693024", 7)
        m.cylinder(
            p - 0.011 * unit(0.279 * p + 0.156 * Y - p),
            p + 0.017 * unit(0.279 * p + 0.156 * Y - p),
            0.057,
            CUT,
            7,
        )
        if lit:
            flame(
                fire,
                V(0.19 * cos(a), 0.156, 0.19 * sin(a)),
                (0.316 if i % 3 == 0 else rng.uniform(0.11, 0.244)),
                0.075,
                cos(a) * 0.39,
            )
            fire.cylinder(p * 0.878 + 0.029 * Y, p * 0.718 + 0.055 * Y, 0.063, "ff7924", 6)
    if lit:
        flame(fire, V(-0.048, 0.171, -0.054), 0.412, 0.139, 0.234)
        flame(fire, V(0.046, 0.16, 0.067), 0.317, 0.123, -0.228)
    for i in range(3):
        offset = rot(i * 120 + 60) @ Z
        root = 0.747 * offset
        point = -0.072 * offset + Y * 1.63
        m.cylinder(root + Y * 0.01541, point, (0.034, 0.023), IRON, 7)
    m.lathe(V(0, 0, 0), [(0.064, 1.406), (0.05, 1.54)], 8, HONEY)
    for i in range(3):
        m.cylinder(Y * (1.415 + i * 0.045), Y * (1.442 + i * 0.045), 0.069 - 0.005 * i, GOLD, 8)
    # A bail arcs up to a short length of chain.
    for i in range(5):
        ring = [V(0.031 * sin(j * pi / 4), 1.38 - 0.059 * i + 0.054 * cos(j * pi / 4), 0) for j in range(8)]
        chain = Mesh()
        chain.pipe(ring, 0.009, IRON, 5, closed=True)
        m.put(chain, R=rot(i * 90))
    m.pipe(
        [V(0.238 * cos(i * pi / 12), 0.835 + 0.285 * sin(i * pi / 12), 0) for i in range(13)],
        0.016,
        IRON,
        6,
    )
    m.lathe(
        V(0, 0, 0),
        [
            (0.138, 0.573),
            (0.211, 0.624),
            (0.238, 0.743),
            (0.211, 0.836),
            (0.226, 0.865),
            (0.218, 0.895),
            (0.193, 0.894),
            (0.194, 0.784),
        ],
        14,
        "3f3640",
    )
    m.cylinder(Y * 0.788, Y * 0.827, 0.192, "aa4e25", 14)
    for i in range(7):
        a = i * tau / 7
        m.box(
            (0.128 * cos(a), 0.833, 0.128 * sin(a)),
            (0.053, 0.024, 0.045),
            [OCHRE, LIGHT, "52884b"][i % 3],
            R=rot(46 * i),
        )
    for s in BOTH:
        m.cylinder(X * 0.19 * s + Y * 0.834, X * 0.253 * s + Y * 0.834, 0.034, GOLD, 8)
    return warm(m, fire, lit)


def oven(lit=True):
    m, fire = Mesh(), Mesh()
    at = V(0, 0, -0.075)
    m.lathe(
        at,
        [(0.552, 0), (0.558, 0.647), (0.526, 0.722), (0.456, 0.814), (0.293, 0.959), (0.11, 1.007)],
        14,
        "a2482f",
    )
    m.lathe(at, [(0.596, 0.574), (0.617, 0.612), (0.594, 0.674)], 14, HONEY)
    block = ("916b5d", "cb9c74", "be906f", "ab8174")
    for j in range(4):
        for i in range(13):
            theta = (i + 0.5 * (j % 2)) * 360 / 13
            piece = Mesh()
            piece.box((0, 0.074 + 0.144 * j, 0.537), (0.247, 0.135, 0.118), block[(i + 3 * j) % 4], b=0.019)
            m.put(piece, at, rot(theta))
    stack = at - 0.173 * Z
    m.lathe(
        stack,
        [
            (0.216, 0.752),
            (0.179, 1.525),
            (0.222, 1.602),
            (0.211, 1.671),
            (0.13, 1.671),
            (0.13, 1.471, "452e26"),
        ],
        10,
        "91422e",
    )
    for i in range(4):
        m.cylinder(
            stack + (0.947 + i * 0.148) * Y,
            stack + (0.975 + i * 0.148) * Y,
            0.213 - i * 0.006,
            "703833",
            10,
        )
    for s in BOTH:
        m.box((s * 0.157, 1.735, -0.253), (0.086, 0.194, 0.154), OAK)
    m.cylinder(stack + 1.819 * Y, stack + 1.914 * Y, (0.283, 0.196), STONE, 8)
    m.box((0, 0.098, 0.598), (0.863, 0.168, 0.473), STONE, b=0.072)
    m.box((0, 0.031, 0.649), (0.742, 0.062, 0.243), "7a6251", b=0.021)
    arch(m, 0, 0.178, 0.249, 0.253, 0.685, STONE, 11, 0.105, 0.269)
    m.box((0, 0.296, 0.509), (0.497, 0.247, 0.132), DARK)
    disc(m, 0, 0.417, 0.575, 0.251, DARK, 14, 0.181)
    for x in (-0.138, 0, 0.138):
        m.cylinder((x, 0.246, 0.743), (x, 0.246, 0.572), 0.065, DARK, 8)
        disc(m, x, 0.246, 0.754, 0.047, CUT, 8, 0.022)
        if lit:
            flame(fire, V(x, 0.278, 0.626), 0.252 if x else 0.373, 0.071, -x * 0.8)
    return warm(m, fire, lit)


def armour():
    """A borrowed guard helm above a belted jack and a scalloped hem."""
    m = Mesh()
    m.box((0, 0.051, 0), (0.833, 0.102, 0.14), OAK, b=0.016)
    m.box((0, 0.113, 0), (0.154, 0.096, 0.676), CUT, b=0.016)
    for end in BOTH:
        m.box((0, 0.074, end * 0.263), (0.123, 0.148, 0.104), DARK, b=0.018)
    m.box((0, 0.826, 0), (0.116, 1.507, 0.106), HONEY, b=0.019)
    m.box((0, 1.304, 0), (0.857, 0.093, 0.115), CUT, b=0.013)
    body = Mesh()
    body.lathe(
        V(0, 0, 0),
        [
            (0.306, 0.537, INK),
            (0.319, 0.583, TEAL),
            (0.266, 0.891, TEAL),
            (0.254, 1.113, STEEL),
            (0.331, 1.214, "98909a"),
            (0.316, 1.297, STEEL),
            (0.173, 1.397, IRON),
            (0.162, 1.43, GOLD),
        ],
        12,
        STEEL,
    )
    for y, r in [(0.646, 0.313), (0.718, 0.299), (0.799, 0.291), (0.877, 0.282)]:
        body.lathe(Y * y, [(r, 0), (r + 0.015, 0.025), (r - 0.023, 0.073)], 12, "777683")
    body.cylinder(0.927 * Y, 1.016 * Y, (0.281, 0.274), DARK, 12)
    for d in BOTH:
        body.cylinder((d * 0.271, 1.263, 0), (d * 0.438, 0.891, 0), (0.132, 0.11), STEEL, 9)
        body.cylinder((d * 0.421, 0.929, 0), (d * 0.447, 0.861, 0), 0.117, GOLD, 9)
        body.cylinder((d * 0.311, 1.221, 0), (d * 0.392, 1.096, 0), (0.174, 0.151), IRON, 9)
    m.put(body, scale=(1, 1, 0.599))
    panel(m, 0, 0.975, 0.187, 0.142, 0.107, 0.053, GOLD)
    panel(m, 0, 0.975, 0.201, 0.089, 0.062, 0.024, DARK)
    for d in BOTH:
        m.box((d * 0.127, 1.212, 0.161), (0.093, 0.347, 0.052), CUT, R=rot(-d * 28, Z))
        stud(m, d * 0.097, 1.172, 0.207, 0.029)
    helm(m, 1.439, "7e7885")
    return front(m)


def round_shield(paint=RED):
    """Set upright on its rim. The painted face looks towards -Z."""
    m = Mesh()
    m.lathe(
        Y * 0.307,
        [
            (0.251, -0.044, OAK),
            (0.291, -0.044, CUT),
            (0.307, -0.025, IRON),
            (0.307, 0.021, STEEL),
            (0.292, 0.037, IRON),
            (0.264, 0.037, GOLD),
            (0.252, 0.041, paint),
            (0.061, 0.068, paint),
        ],
        16,
        paint,
        axis=Z,
    )
    for i in range(8):
        a = i * pi / 4
        stud(m, 0.266 * cos(a), 0.307 + 0.266 * sin(a), 0.056, 0.014)
    m.lathe(
        V(0, 0.307, 0.049),
        [(0.096, 0.009), (0.105, 0.023), (0.083, 0.037), (0.059, 0.074), (0, 0.094)],
        12,
        GOLD,
        axis=Z,
    )
    for s in BOTH:
        m.box((s * 0.113, 0.307, -0.055), (0.062, 0.326, 0.048), OAK, b=0.011)
        m.cylinder((0, 0.307 + s * 0.108, -0.037), (0, 0.307 + s * 0.108, -0.116), 0.022, IRON, 7)
    m.cylinder((0, 0.177, -0.111), (0, 0.437, -0.111), 0.026, CUT, 8)
    return front(m)


def spears():
    m = Mesh()
    for i in range(5):
        angle = rot(72 * i + 9)
        a = angle @ V(0.447, 0.009, 0)
        b = angle @ V(-0.144, 1.974, 0.085)
        q = unit(b - a)
        m.cylinder(a + q * 0.057, b, 0.024, CUT if i % 2 else HONEY, 7)
        m.cylinder(a, a + q * 0.156, 0.032, IRON, 7)
        m.lathe(
            b,
            [
                (0.036, -0.101, IRON),
                (0.036, -0.012, IRON),
                (0.042, -0.011, GOLD),
                (0.042, 0.021, GOLD),
                (0.088, 0.086, STEEL),
                (0, 0.284, "aeb3c0"),
            ],
            6,
            STEEL,
            axis=q,
        )
    for i in range(4):
        m.cylinder(
            Y * (1.492 + i * 0.035),
            Y * (1.521 + i * 0.035),
            (0.125 - 0.006 * i, 0.117 - 0.006 * i),
            ROPE,
            10,
        )
    return seated(front(m))


def baggage():
    m = Mesh()
    m.box((0, 0.201, 0), (0.438, 0.402, 0.291), "8e5538", b=0.047)
    m.box((0, 0.253, -0.034), (0.454, 0.371, 0.295), HONEY, b=0.044)
    m.box((0, 0.374, 0.056), (0.473, 0.136, 0.244), CUT, b=0.046)
    m.box((0, 0.173, 0.158), (0.276, 0.258, 0.169), BISCUIT, b=0.041)
    m.box((0, 0.23, 0.179), (0.304, 0.099, 0.176), HONEY, b=0.026)
    disc(m, 0, 0.212, 0.281, 0.032, GOLD, 8, 0.023)
    m.lathe(
        V(0, 0.52, 0),
        [
            (0.083, -0.368),
            (0.112, -0.334),
            (0.108, -0.192),
            (0.119, -0.143),
            (0.111, 0.326),
            (0.088, 0.371),
        ],
        10,
        RED,
        axis=X,
    )
    for s in BOTH:
        x = 0.173 * s
        m.cylinder((x - 0.033, 0.52, 0), (x + 0.033, 0.52, 0), 0.127, OAK, 10)
        m.cylinder((0.278 * s, 0.52, 0), (0.308 * s, 0.52, 0), 0.119, LINEN, 10)
        m.box((x, 0.308, 0.161), (0.049, 0.476, 0.068), OAK, b=0.011)
        m.box((x, 0.305, 0.197), (0.068, 0.064, 0.023), GOLD)
        m.pipe(
            [
                V(x, 0.406, -0.119),
                V(x, 0.351, -0.241),
                V(x, 0.206, -0.276),
                V(x, 0.105, -0.248),
                V(x, 0.078, -0.106),
            ],
            0.022,
            DARK,
            6,
        )
    return front(m)


def barrel_stand():
    m = Mesh()
    for s in BOTH:
        m.box((s * 0.251, 0.182, 0), (0.086, 0.364, 0.564), OAK, b=0.014)
        m.box((s * 0.251, 0.111, 0), (0.109, 0.089, 0.58), HONEY, b=0.011)
    for s in BOTH:
        m.box((0, 0.261, s * 0.138), (0.516, 0.072, 0.083), CUT)
    for i in range(4):
        m.box(
            (0, 0.389, (i - 1.5) * 0.166), (0.718, 0.062, 0.159), tint(CUT, 0.94 + 0.064 * (i % 3)), b=0.009
        )
    return m


def pail():
    m = Mesh(ao=0.064)
    m.lathe(V(0, 0, 0), [(0.126, 0), (0.167, 0.241), (0.147, 0.241), (0.108, 0.026, CUT)], 14, HONEY)
    for i in range(14):
        a = i * tau / 14
        p = V(cos(a), 0, sin(a))
        m.cylinder(p * 0.123 + 0.006 * Y, p * 0.163 + 0.237 * Y, 0.006, DARK, 5)
    for r, y in ((0.14, 0.029), (0.166, 0.192)):
        m.lathe(
            Y * y,
            [(r - 0.014, 0.002), (r, 0), (r + 0.005, 0.029), (r - 0.009, 0.028)],
            14,
            IRON,
            caps=False,
        )
    for d in BOTH:
        m.cylinder((0.148 * d, 0.188, 0), (0.188 * d, 0.188, 0), 0.023, GOLD, 7)
    m.pipe(
        [V(0.179 * cos(i * pi / 12), 0.191 + 0.179 * sin(i * pi / 12), 0) for i in range(13)],
        0.009,
        IRON,
        6,
    )
    m.cylinder((-0.067, 0.365, 0), (0.067, 0.365, 0), 0.019, CUT, 8)
    return m


def company_standard():
    m = Mesh()
    m.box((0, 0.042, 0), (0.117, 0.084, 0.867), CUT, b=0.017)
    m.box((0, 0.096, 0), (0.863, 0.09, 0.126), OAK, b=0.014)
    for s in BOTH:
        m.box((s * 0.326, 0.032, 0), (0.124, 0.064, 0.106), DARK)
        m.box((s * 0.283, 0.171, 0), (0.253, 0.126, 0.294), STONE, b=0.056)
        m.box((s * 0.276, 0.182, 0), (0.056, 0.147, 0.319), IRON)
        m.box((0, 0.109, s * 0.281), (0.269, 0.094, 0.178), "8f776b", b=0.023)
        m.box((0, 0.118, s * 0.281), (0.294, 0.113, 0.044), IRON)
    m.cylinder(0.127 * Y, 2.906 * Y, (0.069, 0.044), OAK, 9)
    for h in (0.168, 0.794, 2.62, 2.848):
        m.cylinder(Y * h, Y * (h + 0.057), 0.074, IRON, 9)
    m.lathe(2.891 * Y, [(0.069, 0), (0.088, 0.047), (0.066, 0.102), (0, 0.211)], 8, GOLD)
    m.cylinder((-0.447, 2.731, 0.041), (0.447, 2.731, 0.041), 0.037, CUT, 8)
    for s in BOTH:
        x = 0.44 * s
        ball(m, V(x, 2.731, 0.041), 0.057, GOLD)
        m.cylinder((x, 2.734, 0.041), (x, 2.322, 0.044), 0.011, HONEY, 5)
        m.lathe(V(x, 2.312, 0.044), [(0.049, -0.092), (0.029, 0), (0.036, 0.026), (0.014, 0.045)], 8, LIGHT)
        m.box((0.245 * s, 2.697, 0.092), (0.117, 0.168, 0.044), LINEN)
        stud(m, 0.245 * s, 2.705, 0.127, 0.026)

    def fabric(u, v):
        bottom = 1.207 + 0.307 * (1 - abs(u))
        return V(
            0.359 * u,
            2.669 * (1 - v) + bottom * v,
            0.105 + 0.136 * v + 0.048 * sin(u * 8 + 0.6) * (0.127 + v),
        )

    cols = (-1, -0.897, -0.5, -0.226, 0, 0.226, 0.5, 0.897, 1)
    rows = (0, 0.034, 0.434, 0.804, 0.958, 1)
    for i, (u, r) in enumerate(pairwise(cols)):
        for j, (a, b) in enumerate(pairwise(rows)):
            color = LINEN if i in (0, 7) or j in (0, 4) else tint(RED, 1 - 0.15 * (i % 2))
            p, q, x, y = fabric(u, a), fabric(r, a), fabric(r, b), fabric(u, b)
            m.face([p, q, x], color, Z)
            m.face([x, y, p], color, Z)
    return front(m, True)


def clearing():
    """The campsite's 3.2 m clearing and approach, on a four-by-four grid of 4 m tiles."""
    from mesh import Paint

    paint = Paint(512, 512, ss=2)
    rng = Random(941)

    def px(x, z):
        return 256 + 30 * x, 256 + 30 * z

    def patch(x, z, a, b, colour, strength=0.13, n=12):
        points = []
        for i in range(n):
            t = i * tau / n
            r = 1 + rng.uniform(-strength, strength)
            points.append(px(x + cos(t) * a * r, z + sin(t) * b * r))
        paint.poly(points, colour)

    paint.fill((9, 9, 503, 503), "637f48")
    # Broken-up sward with groups of clover and fine grass marks.
    for _ in range(332):
        x, z = rng.uniform(-8, 8), rng.uniform(-8, 8)
        r = rng.uniform(0.34, 1.32)
        patch(x, z, r, 0.743 * r, tint("637f48", rng.uniform(0.913, 1.084)), 0.26)
    for _ in range(1290):
        x, z = px(rng.uniform(-8, 8), rng.uniform(-8, 8))
        colour = rng.choice(["57733e", "617840", "91a653", "7f9942"])
        for i in range(rng.randint(2, 4)):
            a = x + i * 2
            paint.line([(a, z), (a + rng.uniform(-2, 1.5), z - rng.uniform(1.3, 4.2))], colour, 1.2)
    for _ in range(88):
        x, z = rng.uniform(-7.8, 7.8), rng.uniform(-7.8, 7.8)
        for i in range(5):
            u, v = x + rng.uniform(-0.2, 0.2), z + rng.uniform(-0.17, 0.17)
            patch(u, v, 0.053, 0.038, "657832", n=7)
            patch(u - 0.013, v - 0.014, 0.034, 0.026, rng.choice(["efce6d", "e0dc94", "b7bf69"]), n=6)

    # Worn earth and path share a frayed edge. Both end at the grass surface.
    path = [(0.054, 2.3), (-0.18, 3.62), (0.044, 4.29), (0.12, 5.78), (0.48, 6.84), (0.6, 7.64), (0.6, 8.3)]
    outline = []
    for j in range(56):
        a = tau * j / 56
        r = 3.2 + 0.159 * sin(3 * a) + 0.17 * cos(7 * a) + rng.uniform(-0.145, 0.145)
        outline.append((r * cos(a), r * sin(a)))
    for margin, c in [
        (0.284, "8c914b"),
        (0.176, "968349"),
        (0.098, "a7854b"),
        (0.033, "a58156"),
        (-0.092, "b89364"),
    ]:
        paint.line([px(x, z) for x, z in path], c, (1 + margin * 1.53) * 30)
        paint.poly([px(x * (1 + margin / 3.2), 0.4 + z * (1 + margin / 3.2)) for x, z in outline], c)
    for _ in range(260):
        x, z = rng.uniform(-3.28, 3.28), rng.uniform(-2.9, 7.96)
        if x * x + (z - 0.4) ** 2 > 8.3 and (z < 2.9 or abs(x - (z - 3) * 0.11) > 0.36):
            continue
        r = rng.uniform(0.09, 0.37)
        patch(x, z, r, 0.54 * r, rng.choice(["ba925f", "b78e58", "c59f6b"]), 0.24, n=7)
    for _ in range(270):
        a, b = rng.choice(outline)
        q = rng.uniform(0.92, 1.16)
        r = rng.uniform(0.036, 0.132)
        patch(a * q, 0.4 + b * q, r, 0.69 * r, rng.choice(["698244", "9b9046", "aa864e", "b18c5e"]), n=6)
    for _ in range(270):
        a = tau * rng.random()
        r = 3.14 * rng.random() ** 0.5
        x, z = r * cos(a), r * sin(a) + 0.4
        if rng.random() < 0.13:
            z = rng.uniform(3.32, 8)
            x = (z - 3) * 0.11 + rng.uniform(-0.46, 0.46)
        s = rng.uniform(0.016, 0.07)
        patch(x, z, s, s * 0.83, "9e754b", n=6)
        patch(x - 0.013, z - 0.017, s * 0.84, s * 0.67, rng.choice(["dab47d", "af8760", "d6ab6c"]), n=5)

    paint.fill((0, 0, 13, 13), "ffffff")
    m = Mesh(paint=paint)
    corners = [(-8, -8), (-8, 8), (8, 8), (8, -8)]
    top = [V(x, 0, z) for x, z in corners]
    m.face(top, "ffffff", Y, uv=[px(*p) for p in corners])
    for a, b in pairwise(top + top[:1]):
        for j, k, c in [(0, 0.092, "526b40"), (0.092, 0.27, "906041"), (0.27, 0.35, "5c4032")]:
            m.face([a - j * Y, b - j * Y, b - k * Y, a - k * Y], c, a + b)
    m.face([p - 0.35 * Y for p in top], "574136", -Y)
    return m


MODELS = {
    "wk-camp-clearing": {None: clearing},
    "wk-ridge-tent": {"open": tents, "laced": partial(tents, False, True)},
    "wk-wall-tent": {None: partial(tents, True)},
    "wk-bedroll": {"red": bedroll, "green": partial(bedroll, True)},
    "wk-camp-hearth": {"lit": hearth, "cold": partial(hearth, False)},
    "wk-bread-oven": {"lit": oven, "cold": partial(oven, False)},
    "wk-armour-stand": {None: armour},
    "wk-round-shield": {
        "red": round_shield,
        "blue": partial(round_shield, "315c86"),
        "linen": partial(round_shield, "eadcb8"),
    },
    "wk-piled-spears": {None: spears},
    "wk-marching-pack": {None: baggage},
    "wk-barrel-stand": {None: barrel_stand},
    "wk-wooden-pail": {None: pail},
    "wk-company-standard": {None: company_standard},
}

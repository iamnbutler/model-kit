"""Open masonry arches and independent gate fittings. The field is toward -Z.

python builders/models/gateworks.py -o _work/gates
Align doors, portcullis, barbican and bridge by the gatehouse ground pivot.
"""

import sys
from itertools import pairwise
from math import cos, pi, sin, sqrt
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from curtains import ashlar, crenel, walk
from mesh import Mesh, V, X, Y, Z, rot, tint
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    IRON,
    OAK,
    TEAL,
    lantern,
    panel,
    window,
)
from towerworks import parapet
from walltowers import PLUM, WALL, badge
from watchtowers import (
    FOOT,
    SHADE,
    TRIM,
    course,
    export,
    merlons,
    shaft,
    slit,
    stonework,
)


def half(w, r, h, top, z, d, band=0.244):
    """Right jamb with a quarter ring, spandrels, soffit and teeth on each face."""
    m = Mesh()
    width = w - r
    post = Mesh()
    if width > 4:
        post.box((0, top / 2, z + d / 2), (width, top, d), WALL, skip="Z")
        f = Mesh()
        stonework(f, width, 0, top, WALL, False, 0.687)
        post.put(f, Z * (z + d + 0.005))
    else:
        ashlar(post, width, 0, top, d, z)
    m.put(post, X * (r + width / 2))
    for y, a, c in [(0.214, 0.428, FOOT), (h - 0.083, 0.172, TRIM)]:
        m.box((r + width * 0.5, y, z + d / 2), (width + 0.047, a, d + 0.139), c)
    steps = 9
    p = Y * h
    arc = [V(sin(i * pi / 2 / steps), cos(i * pi / 2 / steps), 0) for i in range(steps + 1)]
    for j, (a, b) in enumerate(pairwise(arc)):
        u, v = p + r * a, p + r * b
        m.face([u + z * Z, v + z * Z, v + (z + d) * Z, u + (z + d) * Z], SHADE, -a)
        for s in BOTH:
            q = (z + (d if s > 0 else 0)) * Z
            m.face([u + q, v + q, V(v[0], top, q[2]), V(u[0], top, q[2])], WALL, s * Z)
            f = q + s * Z * (0.127 if j else 0.18)
            k = r + band * (1 if j else 1.217)
            l, t = p + a * k, p + b * k
            c = tint(TRIM, [0.972, 0.89, 1, 0.919][j % 4])
            m.face([u + f, v + f, t + f, l + f], c, s * Z)
            m.face([u + q, v + q, v + f, u + f], c, -a)
            m.face([l + q, t + q, t + f, l + f], c, a)
            if not j:
                m.face([v + q, v + f, t + f, t + q], c, X)
            if j == steps - 1:
                m.face([v + q, v + f, t + f, t + q], c, -Y)
        m.face([V(u[0], top, z), V(v[0], top, z), V(v[0], top, z + d), V(u[0], top, z + d)], WALL, Y)
    m.plane(V(0, (top + h + r) * 0.5, z + d / 2), d, top - h - r, WALL, -X)
    for s in BOTH:
        for j in range(round(h / 0.455)):
            hh = h / round(h / 0.455)
            m.box(
                (r + band * 0.5 + 0.013, hh * (j + 0.5), z + (d if s > 0 else 0) + s * 0.037),
                (band, hh - 0.017, 0.141),
                tint(SHADE, [1.12, 1.085, 1.187][j % 3]),
            )
    return m


def paired(m):
    return Mesh().put(m).put(m, scale=(-1, 1, 1))


def lane(narrow=False, piers=False):
    h, r, w, y = (1.9, 0.9, 1.25, 3.85) if narrow else (1.4, 1.8, 2.5, 4.6)
    m = half(w, r, h, y - 0.134, 0, 0.9, 0.185 if narrow else 0.267)
    m.box((w / 2, y - 0.084, 0.45), (w, 0.168, 1.062), TRIM)
    m.box((w / 2, y - 0.271, 0.45), (w, 0.084, 0.978), SHADE)
    if piers:
        x = w - 0.341
        m.box((x, y / 2, 0.45), (0.691, y, 1.144), SHADE)
        for j in range(8):
            m.box((x, 0.273 + j * 0.537, 0.45), (0.701, 0.509, 1.16), tint(WALL, [1, 0.92, 1.04][j % 3]))
        m.box((x, y - 0.074, 0.45), (0.779, 0.207, 1.27), TRIM)
        m.lathe(
            V(x, y, 0.45),
            [(0.244, 0), (0.164, 0.11), (0.264, 0.28), (0.247, 0.412), (0.131, 0.538), (0.061, 0.566)],
            10,
            FOOT,
        )
    return m


def stretch(mode, w=2.5, h=3.2, top=4.6, z=0, d=0.9):
    m = Mesh()
    ashlar(m, w, h + 0.191, top - 0.165, d, z)
    k = 7 if w > 2 else 5
    for j in range(k):
        m.box(
            (w * ((j + 0.5) / k - 0.5), h + 0.129, z + d / 2),
            (w / k - 0.016, 0.258, d + 0.136),
            tint(TRIM, 0.919 + 0.081 * (j % 2)),
        )
    m.box((0, top - 0.082, z + d / 2), (w, 0.164, d + 0.149), TRIM)
    for s in BOTH:
        if mode == "key":
            m.box((0, h + 0.252, z + d / 2), (0.336, 0.513, d + 0.254), TRIM)
            f = Mesh()
            badge(f, 0 if w < 2 else h + 0.813)
            if w < 2:
                m.put(f, (0, h + 0.669, z + (d if s > 0 else 0)), rot(180 if s < 0 else 0), 0.593)
            else:
                m.put(f, (0, 0, z + (d if s > 0 else 0)), rot(180 if s < 0 else 0))
        if mode == "worn":
            m.box((-0.37, h + 0.704, z + d / 2), (0.51, 0.23, d + 0.077), FOOT)
    return m


def gate():
    m = paired(half(2.5, 1.3, 2.19, 4.052, -0.703, 2.807))
    m.box((0, 4.103, 0.699), (5, 0.19, 3.012), TRIM)
    # A through passage separates the front windlass chamber from the rear wall.
    for z, d in [(-0.692, 1.102), (1.541, 0.563)]:
        ashlar(m, 4.993, 4.192, 6.302, d, z)
    m.box((0, 6.372, 0.693), (5, 0.158, 3.038), FOOT)
    for s in BOTH:
        z = 0.699 + s * 1.271
        m.box((0, 6.623, z), (4.993, 0.384, 0.399), WALL)
        for i in range(4):
            crenel(m, (i - 1.5) * 1.25, 6.818, 0.775, i in (1, 2), z)
        f = Mesh()
        for x in BOTH:
            slit(f, x * 1.694, 5.125, 1.019)
            lantern(f, x * 1.989, 2.89, False)
        badge(f, 5.973)
        m.put(f, (0, 0, 2.11 if s > 0 else -0.713), rot(0 if s > 0 else 180))
        m.box((s * 2.276, 6.648, 0.703), (0.427, 0.439, 2.116), WALL)
        crenel(m, s * 2.267, 6.864, 0.386, False, 0.709)
    return m


def doors(opened):
    leaf = Mesh()
    for j in range(8):
        a, b = j * 0.1595, (j + 1) * 0.1595

        def peak(t):
            return 2.19 + sqrt(1.293**2 - (1.284 - t) ** 2)

        def polygon(l, r, z):
            return [V(l, 0, z), V(r, 0, z), V(r, peak(r), z), V(l, peak(l), z)]

        A, B = polygon(a, b, -0.057), polygon(a, b, 0.057)
        for i, side in enumerate((-Y, X, Y, -X)):
            u = (i + 1) % 4
            leaf.face([A[i], A[u], B[u], B[i]], OAK, side)
        for s in BOTH:
            leaf.face(polygon(a, b, 0.057 * s), OAK, s * Z)
            leaf.face(
                polygon(a + 0.009, b - 0.009, 0.069 * s), tint(HONEY, [0.966, 0.895, 1.023][j % 3]), s * Z
            )
    for s in BOTH:
        for y in (0.338, 1.946):
            leaf.box((0.577, y, 0.077 * s), (1.151, 0.127, 0.054), IRON)
            for x in (0.151, 0.55, 1.012):
                leaf.cylinder((x, y, s * 0.091), (x, y, s * 0.136), 0.044, GOLD, 7)
        leaf.cylinder((1.044, 1.166, 0.037 * s), (1.044, 1.166, 0.145 * s), 0.098, IRON, 9)
        leaf.cylinder((1.044, 1.166, 0.132 * s), (1.044, 1.166, 0.178 * s), 0.072, GOLD, 9)
    leaf.beam((0.067, 0.457, 0.082), (1.134, 1.817, 0.082), 0.092, 0.121, OAK, Z)
    return paired(Mesh().put(leaf, V(-1.213 if opened else -1.284, 0, 0.608), rot(-90 if opened else 0)))


def grate(raised):
    m = Mesh()
    for i in range(-3, 4):
        x = i * 0.395
        m.box((x, 1.856, -0.448), (0.131, 3.27, 0.117), OAK)
        m.lathe(V(x, 0, -0.448), [(0, 0), (0.104, 0.249), (0.104, 0.366)], 4, IRON, phase=pi / 4)
    for i in range(5):
        y = 0.472 + 0.62 * i
        m.box((0, y, -0.519), (2.706, 0.132, 0.081), CUT)
        for j in range(-3, 4):
            m.cylinder((0.395 * j, y, -0.549), (0.395 * j, y, -0.599), 0.045, IRON, 6)
    return Mesh().put(m, 2.18 * Y if raised else (0, 0, 0))


def bridge(raised):
    m = Mesh()
    deck = Mesh()
    for i in range(22):
        deck.box(
            (0, 0, -(i + 0.5) * 0.257), (2.578, 0.149, 0.248), tint(CUT, [1, 1.173, 0.971, 1.069][i % 4])
        )
    for s in BOTH:
        deck.box((1.057 * s, -0.092, -2.825), (0.186, 0.125, 5.658), OAK)
        for y in (0.299, 2.8, 5.376):
            deck.box((0, 0.083, -y), (2.603, 0.047, 0.171), IRON)
            for x in BOTH:
                deck.cylinder((x * 1.058, 0.102, -y), (x * 1.058, 0.139, -y), 0.049, GOLD, 7)
        for i in range(3):
            deck.box((1.064 * s, -0.166, -0.294 - 2.54 * i), (0.265, 0.044, 0.238), IRON)
    m.put(deck, V(0, 0.082, -0.974), rot(90 if raised else 0, X))
    for s in BOTH:
        a = V(s * 1.166, 4.616, -0.689)
        b = V(s * 1.166, 5.47, -0.874) if raised else V(s * 1.166, 0.167, -6.324)
        m.cylinder(a, b, 0.039, IRON, 7)
        m.cylinder((1.032 * s, 0.084, -0.979), (1.411 * s, 0.084, -0.979), 0.098, IRON, 8)
        m.box((1.364 * s, 0.111, -0.831), (0.135, 0.203, 0.416), FOOT)
    return m


def drum(r, h):
    m = Mesh()
    course(m, 0, 0.476, r + 0.237, PLUM, 12)
    course(m, 0.476, 0.66, r + 0.219, SHADE, 12, r)
    if h < 10:
        shaft(m, r, 1.136, h, 12, WALL)
    else:
        course(m, 1.136, h - 1.136, r, WALL, 12)
        for i in range(12):
            f = Mesh()
            stonework(f, 2 * r * 0.267949, 1.136, h - 1.136, WALL, False, 1.139)
            m.put(f, rot(i * 30) @ Z * (r + 0.006), rot(i * 30))
    for y in (h * 0.471, h - 0.3):
        course(m, y, 0.185, r + 0.074, TRIM, 12)
    parapet(m, h - 0.021, r + 0.054, 0.41, 12, 0.394, WALL)
    merlons(m, r + 0.044, h + 0.389, 1, 12, 0.34, 0.574)
    for i in range(0, 12, 3 if h > 10 else 2):
        f = Mesh()
        slit(f, 0, 1.942, 0.891)
        slit(f, 0, h - 0.991, 0.976)
        m.put(f, rot(i * 30) @ Z * r, rot(i * 30))
    return m


def barbican():
    m = paired(half(2.887, 1.304, 1.771, 3.43, -7.646, 1.304))
    m.box((0, 3.486, -7.012), (5.881, 0.155, 1.482), TRIM)
    m.box((0, 3.807, -7.656), (4.482, 0.58, 0.469), WALL)
    m.box((0, 4.133, -7.624), (4.517, 0.134, 0.565), TRIM)
    for j in (-1, 0, 1):
        crenel(m, j * 1.137, 4.203, 0.75, True, -7.616)
        m.box((j * 0.759, 3.399, -7.814), (0.249, 0.409, 0.489), SHADE)
    t = drum(1.374, 5.797)
    for s in BOTH:
        m.put(t, V(2.862 * s, 0, -6.847))
        wing = Mesh()
        ashlar(wing, 5.492, 0, 3.389, 1.112)
        walk(wing, 5.492, 3.514, 4, True, d=1.103)
        for i in (-1, 0, 1):
            q = Mesh()
            slit(q, 1.667 * i, 1.873)
            wing.put(q, 1.112 * Z)
        # Turn the parapet to the field edge of each flanking wall.
        f = Mesh()
        f.put(wing, -0.556 * Z)
        m.put(f, V(s * 2.121, 0, -3.431), rot(-s * 90))
    return m


def watergate():
    m = Mesh()
    for s in BOTH:
        f = Mesh()
        ashlar(f, 1.25, -0.593, 4.09, 1.606)
        f.box((0, 0.25, 0.803), (1.281, 0.743, 1.851), FOOT)
        m.put(f, X * s * 3.125)
        for i in range(4):
            m.box(
                (s * (2.27 - 0.28 * i), 2.286 + i * 0.258, 0.795),
                (0.559, 0.576, 1.781),
                tint(SHADE, 1 + i * 0.046),
            )
    ashlar(m, 5.02, 3.212, 4.04, 1.606)
    walk(m, 7.5, 4.2, 6, True)
    for i in range(-6, 7):
        m.box((0.385 * i, 2.067, 0.352), (0.106, 2.349, 0.118), IRON)
        m.lathe(V(i * 0.385, 0.689, 0.352), [(0, 0), (0.094, 0.216), (0.071, 0.281)], 5, FOOT)
    for y in (1.114, 1.941):
        m.box((0, y, 0.291), (5.081, 0.134, 0.123), PLUM)
        for i in range(-6, 7):
            m.cylinder((0.385 * i, y, 0.237), (0.385 * i, y, 0.186), 0.034, GOLD, 6)
    return m


def moatedge(w):
    m = Mesh()
    ashlar(m, w, -0.596, -0.073, 0.419, -0.369)
    m.box((0, -0.036, -0.151), (w, 0.149, 0.514), TRIM)
    return m


def cityside():
    m = half(7.5, 3, 4, 7.45, 1.085, 3.694, 0.413)
    m.put(drum(2.364, 12.849), V(5.286, 0, -0.697))
    block = Mesh()
    ashlar(block, 7.5, 7.447, 9.153, 3.696, 1.087)
    block.box((0, 9.238, 2.95), (7.5, 0.224, 4.016), TRIM)
    room = Mesh()
    ashlar(room, 6.949, 9.331, 10.784, 3.673, 1.092)
    block.put(room, -X * 0.2755)
    block.box((0, 10.89, 2.945), (7.493, 0.227, 3.984), SHADE)
    block.box((0, 11.33, 2.932), (7.49, 0.668, 3.749), WALL)
    for j in range(6):
        for z in (1.249, 4.59):
            crenel(block, 1.25 * (j - 2.5), 11.663, 0.779, False, z)
    m.put(block, 3.75 * X)
    for x in (1.312, 3.771, 6.221):
        f = Mesh()
        window(f, x, 10.062, 0.797, 1.112, TEAL, True)
        m.put(f, 4.769 * Z)
    f = Mesh()
    slit(f, -1.618, 9.997, 0.96)
    m.put(f, Z * 1.091, rot(180))
    f = Mesh()
    panel(f, 0, 10.049, 0.09, 1.028, 1.445, 0.124, DARK)
    for i in range(6):
        panel(f, (i - 2.5) * 0.149, 10.036, 0.111, 0.139, 1.396, 0.063, CUT)
    m.put(f, V(6.964, 0, 2.921), rot(90))
    for i in range(6):
        m.box((0.25 + i * 0.5, 6.714, 1.419), (0.136, 1.429, 0.154), IRON)
    m.box((1.528, 6.307, 1.331), (3.056, 0.138, 0.148), OAK)
    return m


def crest():
    m = Mesh()
    f = Mesh()
    badge(f, 0)
    f.face(
        [
            V(0.331 * x, 0.331 * t, 0.026)
            for x, t in [(-1, 1), (1, 1), (0.94, -0.34), (0, -1.29), (-0.94, -0.34)]
        ],
        PLUM,
        -Z,
    )
    m.put(f, V(0, 9.006, 1.125), rot(180), scale=1.795)
    return m


def cityspan(key):
    m = Mesh()
    ashlar(m, 2.5, 7, 11.665, 3.69, 1.09)
    for y in (9.246, 10.916):
        m.box((0, y, 2.931), (2.5, 0.188, 3.99), TRIM)
    for s in BOTH:
        for z in (1.249, 4.59):
            crenel(m, s * 0.625, 11.663, 0.777, False, z)
    f = Mesh()
    window(f, 0, 10.062, 0.797, 1.112, TEAL, True)
    m.put(f, 4.763 * Z)
    for i in range(-2, 3):
        m.box((i * 0.5, 6.628, 1.432), (0.136, 1.256, 0.154), IRON)
    m.box((0, 6.307, 1.331), (2.5, 0.138, 0.148), OAK)
    if key:
        m.put(crest())
    return m


def halves(a, w):
    return {"left": Mesh().put(a, w * 0.5 * X, scale=(-1, 1, 1)), "right": Mesh().put(a, -w * 0.5 * X)}


def models():
    husk = gate()
    blocked = Mesh().put(husk)
    ashlar(blocked, 2.628, 0, 3.503, 2.77, -0.682, FOOT)
    for s in BOTH:
        for i in range(4):
            blocked.box(
                (s * 0.68, 0.109 + i * 0.195, -0.731),
                (0.971 - i * 0.178, 0.23, 0.38),
                tint(SHADE, 0.94 + i * 0.054),
                R=rot(7 * i),
            )
    yield "town-gatehouse", {"passage": husk, "sealed": blocked}
    yield "gate-leaves", {"open": doors(True), "closed": doors(False)}
    yield "portcullis", {"raised": grate(True), "lowered": grate(False)}
    yield "drawbridge", {"down": bridge(False), "up": bridge(True)}
    yield "barbican", {"complete": barbican()}
    yield "water-gate", {"grille": watergate()}
    yield (
        "moat-edge",
        {
            "standard": moatedge(2.5),
            "short": moatedge(1.25),
            "corner": Mesh().put(moatedge(0.576), V(-0.186, 0, 0.337)),
        },
    )
    a = cityside()
    yield "city-gate", {"complete": paired(a).put(crest())}
    yield (
        "city-gate-section",
        {**halves(a, 7.5), "middle": cityspan(False), "keystone": cityspan(True), "crest": crest()},
    )
    w, n, p = lane(), lane(True), lane(piers=True)
    yield "lane-arch", {"wide": paired(w), "narrow": paired(n), "piers": paired(p)}
    yield (
        "lane-arch-section",
        {
            **halves(w, 2.5),
            "middle": stretch("plain"),
            "worn": stretch("worn"),
            "keystone": stretch("key"),
            **{"pier-" + k: v for k, v in halves(p, 2.5).items()},
        },
    )
    yield (
        "narrow-arch-section",
        {
            **halves(n, 1.25),
            "middle": stretch("plain", 1.25, 2.8, 3.85),
            "keystone": stretch("key", 1.25, 2.8, 3.85),
        },
    )


if __name__ == "__main__":
    export(models)

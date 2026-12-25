"""The harbour in metres. The arcade floor is the origin of Lodgings above the baths."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
import thimblewick as t
from mesh import Mesh, Paint, V, X, Y, Z, rot, tint, uvbox
from streets import arch, badge, clock_face, palette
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
    panel,
)

MODELS = ("coast-belfry", "coast-pensione", "coast-baths")


def states(key):
    if key == "coast-pensione":
        return ("near", "rose", "ochre", "distant")
    if key == "coast-belfry":
        return ("near", "distant")
    return [None]


def hips(m, a, b, eave, peak, ridge, tiles, rows=7, far=False):
    """Hipped tile courses, from an eave rectangle to a short ridge or point.

    Both slopes at a hip use the same two heights at every corner. Fold the
    arris instead of running one roof through the face of the next one.
    """
    m.box((0, eave - 0.089, 0), (2 * a, 0.178, 2 * b), OAK, skip="Y")
    rise = peak - eave
    for angle in (0, 90, 180, -90):
        front = angle % 180 == 0
        half = a if front else b
        depth = b if front else a
        top = ridge if front else 0
        z = 0 if front else ridge
        wall = Mesh()
        for j in range(rows):
            low = j / rows
            high = (j + 1) / rows
            span = half * (1 - low) + top * low
            end = half * (1 - high) + top * high
            heel = V(0, eave + rise * low, depth * (1 - low) + z * low)
            head = V(0, eave + rise * high, depth * (1 - high) + z * high)
            lip = 0.068 if j else 0.052
            left, right = heel - X * span, heel + X * span
            wall.face([left, right, right + Y * lip, left + Y * lip], tint(tiles[j % len(tiles)], 0.653), Z)
            heel += Y * lip
            n = max(1, round(2 * span / 0.546)) if not far else 1
            for k in range(n):
                u, v = 2 * k / n - 1, 2 * (k + 1) / n - 1
                c = tiles[(3 * j + k * 5 + k // 3) % len(tiles)]
                pts = [heel + span * u * X, heel + span * v * X, head + end * v * X]
                if end > 0:
                    pts.append(head + end * u * X)
                wall.face(pts, [tint(c, 1.086)] * 2 + [tint(c, 0.871)] * (len(pts) - 2), Y)
        m.put(wall, R=rot(angle))
    # A ridge cap sits down into the last pair of courses.
    if ridge > 0:
        m.cylinder(V(-ridge, peak, 0), V(ridge, peak, 0), 0.113, tiles[1], 8)


def arcade(m, x, half, spring, top, z, d, stone, edge, segments=14):
    """An open arch with a curved soffit and separate wedge stones."""
    radius = half + 0.164
    for j in range(segments):
        t0, t1 = j * pi / segments, (j + 1) * pi / segments

        def endpoint(angle, r, depth):
            return V(x + r * cos(angle), spring + r * sin(angle), depth)

        a = endpoint(t0, half, z)
        b = endpoint(t1, half, z)
        c = V(b[0], top, z)
        e = V(a[0], top, z)
        m.face([a, b, c, e], stone, Z)
        m.face([p - Z * d for p in (a, b, c, e)], stone, -Z)
        m.face([a, b, b - Z * d, a - Z * d], tint(stone, 0.836), V(x, spring, z) - (a + b) / 2)
        stone_r = radius + (0.058 if j == segments // 2 else 0)
        low, high = t0 + 0.005, t1 - 0.005
        pts = [
            endpoint(angle, r, z + 0.076)
            for angle, r in [(low, half - 0.018), (low, stone_r), (high, stone_r), (high, half - 0.018)]
        ]
        m.face(pts, tint(edge, (0.992, 0.945, 1.044)[j % 3]), Z)
        for a, b in pairwise(pts + pts[:1]):
            m.face([a, b, b - Z * 0.094, a - Z * 0.094], edge, V(b[1] - a[1], a[0] - b[0], 0))


def bell(m, far):
    """Bronze harbour bell with an open mouth, yoke and clapper."""
    m.box((0, 18.534, 0), (4.088, 0.255, 0.244), OAK)
    m.box((0, 17.871, 0), (0.152, 1.29, 0.168), IRON)
    m.box((0, 17.263, 0), (1.018, 0.276, 0.257), CUT)
    # Trace from the hollow throat around the lip and up the outside.
    m.lathe(
        V(0, 15.387, 0),
        [
            (0.185, 1.811),
            (0.375, 1.706),
            (0.435, 1.449),
            (0.487, 1.406, GOLD),
            (0.509, 1.309),
            (0.54, 0.798),
            (0.63, 0.442),
            (0.765, 0.192),
            (0.914, 0.092, GOLD),
            (0.938, 0),
            (0.792, -0.065),
            (0.664, 0.158, "7a4527"),
            (0.44, 0.914, "633322"),
        ][::-1],
        10 if far else 16,
        "c17632",
        caps=(True, True),
    )
    m.cylinder((0, 15.037, 0), (0, 16.435, 0), 0.059, IRON, 7)
    m.lathe(V(0, 14.994, 0), [(0.041, -0.134), (0.164, 0), (0.107, 0.13)], 8, GOLD)


def belfry(far):
    m = Mesh(ao=0.245)
    plaster = "edaf63"
    stone = "f4d49e"
    red = palette("c44f27")
    m.box((0, 7.203, 0), (4.44, 14.314, 4.44), plaster)
    for y, w, h, c in [
        (0.316, 4.878, 0.632, STONE),
        (0.661, 4.816, 0.142, stone),
        (4.86, 4.576, 0.159, CUT),
        (4.988, 4.663, 0.115, stone),
        (9.682, 4.646, 0.268, stone),
        (9.862, 4.714, 0.103, OAK),
        (13.985, 4.85, 0.336, stone),
        (14.188, 4.926, 0.124, CUT),
        (14.371, 5, 0.242, stone),
        (18.825, 5.14, 0.337, stone),
        (19.11, 5.203, 0.263, CUT),
    ]:
        m.box((0, y, 0), (w, h, w), c)
    for sx in BOTH:
        for sz in BOTH:
            m.box((sx * 2.093, 7.132, sz * 2.093), (0.406, 13.928, 0.406), OAK)
            m.box((sx * 1.826, 16.53, sz * 1.826), (0.746, 4.264, 0.746), stone)
            for y, h, w, c in [
                (14.717, 0.456, 0.874, CUT),
                (14.973, 0.115, 0.911, stone),
                (17.051, 0.253, 0.911, CUT),
                (17.212, 0.134, 0.99, stone),
            ]:
                m.box((sx * 1.826, y, sz * 1.826), (w, h, w), c)
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        for s in BOTH:
            panel(wall, s * 1.826, 7.159, 0.15, 0.318, 13.606, 0.199, stone)
            if not far:
                for y in (1.18, 8.946, 10.382, 13.402):
                    panel(wall, s * 1.826, y, 0.211, 0.481, 0.241, 0.274, CUT)
        if angle == 0:
            arch(wall, 0, 0.089, 0.704, 1.699, 0.258, 0.311, OAK)
            arch(wall, 0, 0.132, 0.539, 1.699, 0.297, 0.177, TEAL)
            for y in (0.513, 1.615):
                panel(wall, -0.384, y, 0.326, 0.231, 0.079, 0.121, IRON)
                if not far:
                    t.stud(wall, -0.325, y, 0.344, 0.031)
            panel(wall, 0, 0.142, 0.427, 1.514, 0.238, 0.473, "dcc596")
            panel(wall, 0, 1.181, 0.326, 0.052, 2.065, 0.16, HONEY)
            t.disc(wall, 0.323, 1.031, 0.391, 0.074, GOLD, 8, 0.142)
        for y in (3.459 if not angle else 3, 7):
            t.window(wall, 0, y, 1.145, 1.566, None if far else TEAL, far)
        if not far:
            badge(wall, 0, 8.672, 0.079, 0.362, TEAL)
        clock_face(wall, V(0, 11.878, 0.073), 1.419, 6, 52, TEAL, far)
        for s in BOTH:
            for k in BOTH:
                if not far:
                    p = V(s * 1.346, 11.878 + k * 1.442, 0.027)
                    for z, r, col in [(0, 0.145, TEAL), (0.025, 0.074, GOLD)]:
                        wall.face([p + Z * z + delta * r for delta in (X, Y, -X, -Y)], col, Z)
        t.elevation(m, wall, angle, 2.22)
        upper = Mesh()
        arcade(upper, 0, 1.453, 17.083, 18.709, 2.199, 0.746, stone, "e0b57c", 9 if far else 15)
        m.put(upper, R=rot(angle))
    bell(m, far)
    cap = Mesh()
    a, b, at = (2.6585, 2.6585, 0) if far else (2.7243175, 2.727129, 0.0034285)
    hips(cap, a, b, 19.367, 21.254, 0, red, 4 if far else 6, far)
    m.put(cap, X * at)
    m.lathe(
        V(0, 21.009, 0),
        [
            (0.37, 0),
            (0.261, 0.358),
            (0.099, 0.47),
            (0.087, 0.686),
            (0.211, 0.836, GOLD),
            (0.129, 1.005, GOLD),
            (0.041, 1.116),
            (0.026, 1.494, GOLD),
            (0, 1.596, GOLD),
        ],
        9,
        TEAL,
    )
    return m


def paint_sheet():
    """Glass, slatted shutters and a fan-shaped mosaic on one small sheet."""
    ink = Paint(320, 272)
    for j in (0, 1):
        x = 13 + 99 * j
        edge = "572d22"
        ink.fill((x, 14, x + 92, 183), edge)
        for i in range(2):
            for k in range(3):
                left, base = x + 6 + i * 42, 20 + k * 54
                a, b = (("fff0aa", "ffc374"), ("92b8bc", "598099"))[j]
                ink.grad((left, base, left + 38, base + 49), a, b)
                ink.fill((left, base, left + 38, base + 4), "eab069" if not j else "4d7585")
                ink.poly(
                    [(left + 1, base + 5), (left + 12, base + 5), (left + 1, base + 17)],
                    "fff0ba" if not j else "acd1d1",
                )
    ink.fill((218, 14, 265, 183), "ffffff")
    for i in range(11):
        y = 23 + i * 13
        ink.fill((223, y, 260, y + 5), "9a9999")
        ink.fill((224, y + 4, 260, y + 9), "dedede")
    for y in (34, 156):
        ink.fill((220, y, 256, y + 7), "534f4f")
    # A single dressed block. The quay lays and tints each stone separately.
    ink.fill((271, 12, 319, 42), "a59388")
    ink.fill((275, 15, 316, 39), "e9d9ce")
    ink.fill((276, 16, 315, 37), "ffffff")
    ink.fill((276, 18, 315, 37), "f7f7f7")
    ink.fill((12, 197, 296, 263), "f6e1ad")
    for y in (205, 236, 267):
        for x in range(16, 334, 47):
            center = x - 23 if y == 236 else x
            if center < 12 or center > 297:
                continue
            for i in range(7):
                a, b = (i + 0.039) * pi / 7, (i + 0.958) * pi / 7
                ink.poly(
                    [
                        (center, y),
                        (center + 22 * cos(a), y - 24 * sin(a)),
                        (center + 22 * cos(b), y - 24 * sin(b)),
                    ],
                    ("256565", "68a595", "d0923c")[i % 3],
                )
    return ink


def casement(m, x, y, paint, lit, detail):
    """Cut stone head, warm panes, folded shutters and a projecting sill."""
    u = 13 if lit else 112
    w, h = 1.19, 1.898
    panel(m, x, y, 0.104, w, h, 0.131, OAK, tones={"Z": "ffffff"}, uvs={"Z": uvbox(u, 14, 92, 169)})
    for s in BOTH:
        a = x + s * 0.846
        panel(m, a, y, 0.073, 0.401, h, 0.102, paint, uvs={"Z": uvbox(218, 14, 47, 169)})
        if detail:
            m.plane(V(a + s * 0.116, y + 0.695, 0.094), 0.055, 0.055, GOLD)
            m.plane(V(a + s * 0.116, y - 0.692, 0.094), 0.055, 0.055, GOLD)
    if detail:
        panel(m, x, y, 0.131, 0.054, h - 0.084, 0.056, OAK)
        panel(m, x, y + 0.971, 0.139, 1.428, 0.113, 0.159, CUT)
    panel(m, x, y - 0.98, 0.197, 1.445, 0.131, 0.229, "e1bc87")


def railing(m, x, y, z, w, h, far, colour=IRON):
    m.box((x, y + h, z), (w + 0.132, 0.099, 0.123), CUT)
    m.box((x, y + 0.178, z), (w + 0.057, 0.053, 0.114), colour)
    n = round(w / (0.423 if far else 0.251))
    for i in range(n + 1):
        u = x + w * (i / n - 0.5)
        size = 0.079 if i in (0, n) else 0.043
        m.box((u, y + h * 0.487, z), (size, h, size), colour, skip="yY")
        if not far and i % 3 == 0:
            m.box((u, y + h * 0.638, z + 0.042), (0.115, 0.115, 0.065), GOLD, R=rot(45, Z))


def balcony(m, detail):
    """The existing two urns in Seafront lodgings stand at y=3.518, z=3.98."""
    m.box((0, 3.421, 3.859), (7.59, 0.194, 1.07), "e8ca95")
    railing(m, 0, 3.514, 4.286, 7.348, 0.955, not detail)
    for s in BOTH:
        for dx in (1.291, 3.419):
            m.beam((s * dx, 2.824, 3.415), (s * dx, 3.355, 4.177), 0.158, 0.138, CUT, X)
        m.box((s * 3.674, 4.469, 3.845), (0.072, 0.073, 0.969), CUT)
        for z in (3.611, 3.916):
            m.box((s * 3.674, 3.966, z), (0.058, 0.97, 0.054), IRON, skip="yY")


def double_door(m, detail):
    panel(m, 0, 1.419, 0.134, 1.774, 2.801, 0.168, CUT)
    for s in BOTH:
        x = s * 0.35
        panel(m, x, 1.30225, 0.229, 0.692, 2.6135, 0.137, TEAL)
        if detail:
            for y, h in ((0.651, 0.872), (1.865, 1.103)):
                panel(m, x, y, 0.246, 0.555, h, 0.058, INK)
                panel(m, x, y, 0.266, 0.443, h - 0.126, 0.081, TEAL)
            t.disc(m, s * 0.136, 1.209, 0.346, 0.075, GOLD, 8, 0.129)
    panel(m, 0, 2.847, 0.236, 2.046, 0.137, 0.283, "ffe0a7")
    panel(m, 0, 0.088, 0.534, 1.941, 0.153, 0.56, "dab189")


def roof_stack(m):
    # The stone flue straddles a hip. Break the metal skirt at that same
    # diagonal so the lower corners sit down over all the tile lips.
    x, z = -2.57, -1.488
    m.box((x, 9.964, z), (0.724, 1.734, 0.64), "c87d4c")
    m.box((x, 10.704, z), (0.851, 0.088, 0.761), OAK)
    m.box((x, 10.8615, z), (0.959, 0.22, 0.863), "f8c48b")
    for i in (-1, 0, 1):
        m.plane(V(x + i * 0.227, 10.612, z + 0.337), 0.168, 0.167, DARK)

    def edge(p):
        u, v = p
        return V(u, 10.843 - 1.792 * max(abs(v), abs(u) - 0.88) / 3.77, v)

    pts = [(x - 0.474, z - 0.447), (x + 0.474, z - 0.447), (x + 0.474, z + 0.447), (x - 0.474, z + 0.447)]
    for a, b in pairwise(pts + pts[:1]):
        t0, t1 = a[0] - a[1] + 0.88, b[0] - b[1] + 0.88
        path = [edge(a)]
        if t0 * t1 < 0:
            path.append(edge(np.array(a) + (np.array(b) - a) * t0 / (t0 - t1)))
        path.append(edge(b))
        for u, v in pairwise(path):
            m.face([u, v, edge((x, z))], IRON, Y)
            m.face([u, v, v - Y * 0.214, u - Y * 0.214], IRON, (u + v) * V(0.5, 0, 0.5) - V(x, 0, z))


def pension(state, arcaded=False):
    far = state == "distant"
    detail = not (far or arcaded)
    m = Mesh(ao=0.207, paint=paint_sheet())
    plaster = {"near": "f3cb91", "rose": "df8c71", "ochre": "e5a443", "distant": "f3cb91"}[state]
    paint = {"near": "166258", "rose": "265768", "ochre": "3c7146", "distant": "166258"}[state]
    m.box((0, 4.488, 0), (8.55, 8.916, 6.79), plaster)
    for y, h, w, d, col in [
        (0.267, 0.534, 8.73, 6.9, STONE),
        (3.061, 0.16, 8.811, 7.046, OAK),
        (3.179, 0.092, 8.88, 7.105, HONEY),
        (5.952, 0.176, 8.791, 7.038, CUT),
        (8.467, 0.156, 8.74, 6.982, OAK),
        (8.771, 0.283, 8.87, 7.132, "f8d391"),
    ]:
        m.box((0, y, 0), (w, h, d), col)
    for sx in BOTH:
        for sz in BOTH:
            p = V(sx * 4.193, 0, sz * 3.309)
            m.box(p + Y * 4.429, (0.32, 8.701, 0.323), CUT)
            if detail:
                for j in range(5):
                    m.box(p + Y * (0.689 + j * 0.362), (0.43 - (j % 2) * 0.067, 0.335, 0.416), "dfb781")
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        cols = (-1.501, 1.501) if angle % 180 else (-2.677, 0, 2.677)
        for j in range(3):
            for i, x in enumerate(cols):
                if not angle and not j and not x:
                    double_door(wall, not far)
                    continue
                y = 1.661 + 2.81 * j
                casement(wall, x, y, paint, (i + j + angle // 90) % 4 != 1, detail)
        if detail:
            if angle == 0:
                for s in BOTH:
                    t.flowerbox(wall, s * 2.677, 6.047, 1.217, True, blooms=[RED, LINEN, "ed4c3d"])
                    t.lantern(wall, s * 1.346, 2.16, True)
            if angle == 180:
                flowers = Mesh()
                t.flowerbox(flowers, 0, 3.207, 1.127, True, blooms=[LINEN, RED, "f7962c"])
                wall.put(flowers, scale=(1, 1, 0.925))
        t.elevation(m, wall, angle, 4.275 if angle % 180 else 3.395)
    balcony(m, detail)
    cap = Mesh()
    a, b, u = (4.585, 3.705, 0) if far else (4.647767, 3.770119, 0.00327)
    hips(cap, a, b, 8.984, 10.74, 0.88, palette("c4532b"), 5 if far else 7, not detail)
    m.put(cap, X * u)
    roof_stack(m)
    return m


def quay(m):
    """Blockwork with iron mooring eyes and two timber rubbing posts."""
    m.box((0, -1.90871, -3.47), (8.784, 3.6, 6.836), "856858", skip="xXzZ")
    stones = ("b9997a", "a78068", "b3896a", "c89e79", "b48d73", "c49a7d")
    for angle in (0, 90, 180, -90):
        side = angle % 180
        w = 6.836 if side else 8.784
        wall = Mesh()
        n = 7 if side else 9
        course = 3.6 / 7
        for j in range(7):
            for i in range(n + j % 2):
                u = max(-0.5, (i - (j % 2) * 0.5) / n - 0.5)
                v = min(0.5, (i + 1 - (j % 2) * 0.5) / n - 0.5)
                colour = tint(stones[(i * 5 + j * 3 + (i + j) // 3) % 6], min(1, 0.726 + j * 0.077))
                wall.plane(
                    V(w * (u + v) / 2, -3.70871 + (j + 0.5) * course, 0),
                    w * (v - u),
                    course,
                    colour,
                    uv=uvbox(274.6, 14.9, 41.7, 24.3),
                )
        t.elevation(m, wall, angle, 4.392 if side else 3.418, -3.47)
    m.box((0, -0.122, -3.494), (8.95, 0.208, 7.17), "efc793")
    for s in BOTH:
        x = s * 3.11
        m.box((x, -2.333, 0.081), (0.376, 2.632, 0.597), CUT, b=0.047)
        for y in (-1.371, -3.231):
            m.box((x, y, 0.081), (0.424, 0.144, 0.638), IRON, b=0.057)
            t.stud(m, x, y, 0.424, 0.047)
        m.cylinder((x, -0.621, -0.144), (x, -0.621, 0.477), 0.083, IRON, 8)
        ring = [
            V(x + 0.188 * cos(a), -0.799 + 0.188 * sin(a), 0.383)
            for a in np.linspace(0, 2 * pi, 12, endpoint=False)
        ]
        m.pipe(ring, 0.041, IRON, 5, closed=True, ref=Z, smooth=False)


def loggia(m):
    """Three through arches and a floor of fan tiles at promenade height."""
    m.box((0, -0.048, -1.421), (8.784, 0.096, 3.128), LINEN, skip="Y")
    for i in range(6):
        for j in range(2):
            m.plane(
                V(1.464 * (i - 2.5), 0, -0.639 - 1.564 * j),
                1.464,
                1.564,
                "ffffff",
                Y,
                X,
                uv=uvbox(39, 205, 94, 62),
            )
    for x in (-2.928, 0, 2.928):
        arcade(m, x, 1.18, 1.99, 3.508, 0.345, 0.69, "e3b77a", "ffe1aa", 13)
    for x in (-4.392, -1.464, 1.464, 4.392):
        outer = abs(x) > 4
        w = 0.284 if outer else 0.568
        if outer:
            x -= np.sign(x) * w / 2
        m.box((x, 1.751, 0), (w, 3.502, 0.69), "e3b77a")
        for y, h, c in (
            (0.145, 0.29, STONE),
            (0.313, 0.102, "ffe0ab"),
            (1.875, 0.111, CUT),
            (1.977, 0.152, LINEN),
        ):
            extra = 0.128 if c in (LINEN, "ffe0ab") else 0.094
            m.box((x, y, 0), (w + extra, h, 0.69 + extra), c)
        panel(m, x, 1.096, 0.368, 0.175, 1.461, 0.062, TEAL)
        for j in range(6):
            y = 0.495 + j * 0.241
            p = V(x, y, 0.384)
            m.face(
                [p + a * b for a, b in [(Y, 0.091), (X, 0.067), (-Y, 0.091), (-X, 0.067)]],
                GOLD if j % 2 else LINEN,
                Z,
            )
    m.box((0, 3.493, -3.002), (8.891, 0.139, 7.831), OAK)
    m.box((0, 3.588, -2.957), (8.834, 0.144, 7.838), "f4cc8c")
    railing(m, 0, 3.66, 0.902, 8.639, 1.033, True, TEAL)
    for s in BOTH:
        m.box((s * 4.318, 4.693, 0.376), (0.094, 0.079, 1.098), CUT)
        for z in (0.207, 0.563):
            m.box((s * 4.318, 4.17, z), (0.064, 1.044, 0.064), TEAL, skip="yY")


def sun_light(m, x, door=False):
    spring = 2.037
    bottom = 0.033 if door else 0.724
    radius = 0.606 if door else 0.721
    arch(m, x, bottom, radius + 0.134, spring, 0.077, 0.121, CUT)
    arch(m, x, spring - 0.01 if door else bottom + 0.101, radius, spring, 0.1, 0.047, LIGHT)
    for angle in (30, 60, 90, 120, 150):
        m.beam(V(x, spring, 0.117), V(x, spring, 0.117) + rot(angle, Z) @ X * radius, 0.051, 0.049, OAK, Z)
    panel(m, x, spring, 0.159, radius * 2 + 0.132, 0.096, 0.106, OAK)
    t.disc(m, x, spring, 0.18, 0.128, GOLD, 10, 0.093)
    if door:
        t.boards(m, x, 1.049, 0.148, radius * 2, 1.929, TEAL, 7)
        t.straps(m, x, 1.141, radius * 1.817, False)
        panel(m, x, 0.067, 0.429, 1.603, 0.134, 0.49, "d7b689")
    else:
        for s in BOTH:
            panel(m, x + s * 0.229, 1.424, 0.138, 0.048, 1.247, 0.054, OAK)
        panel(m, x, 1.345, 0.156, radius * 2 + 0.048, 0.049, 0.068, OAK)
        panel(m, x, bottom, 0.211, 1.914, 0.115, 0.246, CUT)


class Lodging(Mesh):
    """Keep the upper floor's own origin when baking the two static meshes."""

    def glb(self, name):
        from revolving import join, split

        doc, body = split(super().glb(name))
        del doc["animations"]
        return join(doc, body)


def baths():
    m = Lodging(ao=0.17, paint=paint_sheet())
    quay(m)
    loggia(m)
    m.box((0, 1.718, -4.8325), (8.778, 3.508, 4.043), "eac18c")
    for s in BOTH:
        for z in (-2.921, -6.744):
            m.box((s * 4.292, 1.709, z), (0.282, 3.429, 0.289), CUT)
    front = Mesh()
    for x in (-2.928, 0, 2.928):
        sun_light(front, x, not x)
    ring = [
        V(1.097 + 0.245 * cos(a), 0.756 + 0.245 * sin(a), 0.134)
        for a in np.linspace(0, 2 * pi, 16, endpoint=False)
    ]
    front.pipe(ring, 0.079, [RED, RED, LINEN, LINEN] * 4, 6, closed=True, ref=Z, smooth=False)
    panel(front, 1.097, 1.03, 0.151, 0.072, 0.223, 0.179, OAK)
    m.put(front, -2.811 * Z)
    rear = Mesh()
    t.door(rear, 0, 0.137, 1.113, 2.166, TEAL, True)
    panel(rear, 0, 0.068, 0.327, 1.664, 0.173, 0.397, STONE)
    for s in BOTH:
        t.window(rear, s * 2.674, 1.663, 1.337, 1.546, TEAL, True)
        side = Mesh()
        t.window(side, 0, 1.663, 1.566, 1.546, TEAL, True)
        t.elevation(m, side, s * 90, 4.389, -4.8325)
    t.elevation(m, rear, 180, 6.854)
    pivot = V(0, 3.66, -3.421)
    m.joint(len(m.faces), "Seaside lodging", pivot, [])
    m.put(pension("near", arcaded=True), pivot)
    return m


def build(key, state):
    if key == "coast-belfry":
        return belfry(state == "distant")
    if key == "coast-baths":
        return baths()
    return pension(state)

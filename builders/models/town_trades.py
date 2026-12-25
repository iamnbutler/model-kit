"""Workshop buildings and railway yard. Rebuild with town_life.py."""

import itertools

import numpy as np
import streets as s
import thimblewick as t
from mesh import Mesh, V, Y, Z, rot, tint
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIME,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    disc,
    lantern,
    panel,
)
from town_civic import archlight
from town_parts import (
    BLUE,
    BRICK,
    CLAY,
    COOL,
    COPPER,
    GREEN,
    SAGE,
    SAND,
    SLATE,
    WARM,
    Block,
    badge,
    canopy,
    cart_gate,
    entry,
    line,
    pilaster,
    row,
    sash,
    service,
    store,
)


def wheel(a, x, y, z, r, tyre=IRON, n=12, cycle=False):
    """Pinned hub, spoke tenons and a continuous rim."""
    p = Mesh()
    w = 0.069 if cycle else 0.15
    for j in range(n // 2):
        v = rot(360 * j / n, Z) @ Y
        p.beam(
            -v * 0.99 + Z * j * 0.006,
            v * 0.99 + Z * j * 0.006,
            0.033 if cycle else 0.091,
            0.048 if cycle else 0.084,
            STONE if cycle else HONEY,
            Z,
        )
    p.lathe(V(0, 0, 0), [(0.175, -0.117), (0.186, 0.128), (0.113, 0.181, GOLD)], 8, CUT, axis=Z)
    ring = [rot(i * 15, Z) @ Y * (1 - w / 2) for i in range(24)]
    p.pipe(ring, w / 2, tyre, 6, closed=True, ref=Z)
    a.put(p, V(x, y, z), scale=r)


def bicycle(a):
    for k in BOTH:
        wheel(a, k * 0.573, 0.364, 0.047, 0.364, n=10, cycle=True)
    points = [
        (-0.573, 0.364),
        (-0.257, 0.794),
        (0.372, 0.794),
        (-0.034, 0.339),
        (-0.573, 0.364),
        (-0.034, 0.339),
        (-0.294, 0.898),
    ]
    for i, (p, q) in enumerate(itertools.pairwise(points)):
        if i != 4:
            line(a, *p, *q, RED, 0.055, 0.098 + i * 0.006)
    line(a, 0.573, 0.364, 0.247, 1.046, TEAL, 0.067, 0.067)
    line(a, 0.251, 1.011, 0.444, 1.118, IRON, 0.051, 0.089)
    a.box((0.444, 1.113, 0.074), (0.045, 0.053, 0.43), CUT)
    a.box((-0.28, 0.912, 0.059), (0.246, 0.087, 0.165), CUT)
    disc(a, -0.034, 0.333, 0.168, 0.118, IRON, 8, 0.106)


def cycles():
    b = Block(5.874, 4.473, 3.366, 1.528, SLATE, SAND, "gable", sweep=-0.443)
    b.knees(b.l, b.r, b.b, reach=0.735, rise=0.524)
    entry(b.f, 1.862, TEAL, "shop", 1.169)
    store(b.f, -0.894, 2.944, TEAL, 0.517, 1.972)
    s.blind(b.f, -0.895, 3.473, 2.816, 0.979, TEAL, 9)
    wheel(b.f, 0, 3.909, 0.174, 0.548, INK, 14)
    panel(b.f, 0, 3.91, 0.167, 0.139, 0.128, 0.21, CUT)
    # Repair stand under the front blind, clamped to the seat tube.
    p = Mesh()
    bicycle(p)
    b.f.put(p, V(-0.909, 0.313, 0.688))
    b.f.box((-1.137, 0.476, 0.478), (0.102, 0.891, 0.124), IRON)
    b.f.box((-1.137, 0.062, 0.521), (0.883, 0.124, 0.432), INK)
    b.f.box((-1.137, 0.962, 0.621), (0.13, 0.119, 0.402), IRON)
    service(b)
    b.attic([b.b], 0.278)
    return b.finish()


def wheelwright(*, plan=False):
    b = Block(6.754, 5.128, 3.664, 2.32, CLAY, LIME, "gable", sweep=0.609)
    if not plan or plan == "neglected":
        b.knees(b.f, b.b, reach=0.675, rise=0.46)
    a = b.f
    cart_gate(a, -1.323, 3.103, 2.81, CUT)
    entry(a, 1.946, GREEN, "service")
    wheel(a, 0, 4.458, 0.135, 0.839, IRON)
    disc(a, 0, 4.458, 0.152, 0.16, DARK, 8, 0.22)
    canopy(b.r, 0, 4.824, 2.384, 1.792, SLATE, (-2.087, 2.087), 0.598)
    for j in range(2):
        r = 0.762 + j * 0.148
        wheel(b.r, (j - 0.5) * 1.97, r, 0.566, r, CUT)
    for y in (0.184, 1.003):
        panel(b.r, 0, y, 0.53, 3.94, 0.129, 0.564, OAK)
    row(b.l, (-1.336, 1.336), 1.748, 1.301, 1.476, paint=GREEN)
    row(b.b, (-2.27, 0, 2.27), 1.686, 1.269, 1.457)
    b.attic([b.b])
    b.stack(-1.865, -1.546, False)
    return b if plan else b.finish()


def pressmark(a):
    # Serif A like a piece of movable type.
    for k in BOTH:
        line(a, k * 0.426, -0.449, 0, 0.569, LINEN, 0.127, 0.16 + k * 0.014)
        panel(a, k * 0.431, -0.484, 0.254, 0.353, 0.11, 0.113, LINEN)
    panel(a, 0, -0.136, 0.251, 0.62, 0.078, 0.136, GOLD)


def stack(m, x, z, h, y=0.067):
    """Battered brick flue with terracotta coping and iron ties."""
    m.lathe(
        V(x, y, z),
        [
            (0.731, 0),
            (0.731, 0.576),
            (0.576, 0.742),
            (0.372, h - 0.456),
            (0.474, h - 0.341),
            (0.474, h),
            (0.348, h),
            (0.348, h - 0.271, IRON),
        ],
        10,
        BRICK,
    )
    for fraction in (0.257, 0.569, 0.788, 0.943):
        r = 0.61 - 0.208 * fraction
        m.cylinder(V(x, y + fraction * h, z), V(x, y + fraction * h + 0.086, z), r, IRON, 10)


def printworks():
    b = Block(7.831, 6.085, 3.782, 0.16, SLATE, BRICK, "flat")
    # Two north-light roofs. Glazing fills the upright face of each sawtooth.
    m = b.m
    for i in range(2):
        x = -3.914 + i * 3.914
        lo, hi = 3.83, 5.116
        for k in BOTH:
            z = k * 3.038
            m.face([V(x, lo, z), V(x + 3.912, lo, z), V(x + 3.912, hi, z)], SAND, k * Z)
            m.beam((x, lo, z), (x + 3.912, hi, z), 0.155, 0.153, OAK, Z)
            m.box((x + 3.855, (lo + hi) / 2, z), (0.123, hi - lo, 0.165), CUT)
        for j in range(9):
            m.box(
                (x + (j + 0.5) * 0.435, lo + 0.086 + (j + 0.5) * 0.143, 0),
                (0.47, 0.148, 6.428 + j * 0.012),
                tint(SLATE, 0.904 + j % 3 * 0.068),
                R=rot(23, Z),
            )
        q = Mesh()
        t.light(q, 0, 4.495, 0.063, 6.087, 1.271, COOL, 9, 2)
        t.elevation(m, q, 90, x + 3.882)
    stack(m, -2.694, -1.776, 7.813)
    cart_gate(b.f, -2.072, 2.633, 2.875, INK)
    for u in (0.674, 2.617):
        archlight(b.f, u, 0.931, 0.695, 2.509)
    badge(b.f, -2.035, 3.788, 0.408, INK, pressmark)
    for a in b.sides:
        row(a, (-1.864, 0, 1.864), 1.912, 1.228, 1.855)
    entry(b.b, 0, INK, "service")
    row(b.b, (-2.51, 2.51), 1.812, 1.625, 1.76)
    return b.finish()


def joinery():
    b = Block(8.432, 4.712, 3.225, 1.449, "55706b", SAND, sweep=0.399)
    cart_gate(b.f, 2.29, 2.639, 2.719, TEAL)
    canopy(b.f, -1.68, 4.952, 2.462, 2.096, CLAY, (-3.859, 0.485), 0.512, 5)
    row(b.f, (-2.636, -0.67), 1.664, 1.412, 1.306)
    a = b.f
    # Plank bench, outboard vice, a hand plane and lumber underneath.
    for x in (-3.099, -0.385):
        for z in (0.597, 1.184):
            a.box((x, 0.434, z), (0.163, 0.868, 0.16), CUT)
    for j in range(4):
        a.box((-1.706, 0.891, 0.537 + 0.244 * j), (3.464, 0.173, 0.234), tint(HONEY, 0.908 + j * 0.056))
    for j in range(3):
        a.box(
            (-1.578 + 0.127 * j, 0.064 + j * 0.128, 0.907),
            (3.234 - j * 0.166, 0.128, 0.368),
            tint(SAND, 1 - j * 0.126),
        )
    a.box((-0.693, 0.814, 1.454), (0.69, 0.267, 0.227), CUT)
    a.cylinder(V(-0.693, 0.824, 1.511), V(-0.693, 0.824, 1.689), 0.113, IRON, 8)
    a.cylinder(V(-0.693, 0.537, 1.642), V(-0.693, 1.133, 1.642), 0.047, HONEY, 7)
    a.box((-2.177, 1.054, 1.011), (0.64, 0.151, 0.176), IRON)
    a.box((-2.306, 1.172, 1.011), (0.127, 0.256, 0.132), CUT, R=rot(16, Z))
    # Wall-mounted spare saw, with a contrasting inset boss.
    for i in range(14):
        v = rot(i * 360 / 14, Z)
        b.l.box(v @ V(0, 0.539, 0) + V(0, 3.716, 0.048), (0.185, 0.152, 0.089), STONE, R=v)
    disc(b.l, 0, 3.716, 0.118, 0.54, STONE, 16, 0.141)
    disc(b.l, 0, 3.716, 0.159, 0.139, IRON, 9, 0.112)
    row(b.l, (-1.119, 1.119))
    row(b.r, (-1.119, 1.119))
    b.attic([b.r], 0.273)
    row(b.b, (-2.847, -1.061, 1.029))
    entry(b.b, 2.903, TEAL, "service")
    return b.finish()


def stair(a, x, y, z=1.087, reach=4.372, width=1.064):
    """External stair ascending to the left, starting at the landing edge x."""
    n = 16
    pitch = reach / n
    for i in range(n):
        a.box(
            (x + (i + 0.5) * pitch, y * (1 - i / n) - 0.064, z),
            (pitch + 0.027, 0.128, width),
            tint(CUT, 1 + 0.108 * (i % 2)),
        )
    for k in BOTH:
        side = z + k * (width / 2 - 0.117)
        for v, w, c in ((-0.192, 0.167, OAK), (0.872, 0.087, HONEY)):
            a.beam(
                (x, y + v, side),
                (x + reach - (0.451 if v < 0 else 0), v + (0.303 if v < 0 else 0), side),
                w,
                w,
                c,
                Z,
            )
        for i in range(0, n + 1, 4):
            h = y * (1 - i / n)
            a.box((x + i * pitch, h + 0.462, side), (0.091, 0.924 if i < n else 0.833, 0.104), INK)
        a.box((x + reach - 0.074, 0.103, side), (0.214, 0.206, 0.212), STONE)


def signal_box(*, plan=False):
    b = Block(6.553, 3.331, 5.631, 1.153, COPPER, SAND, "hip", bands=(2.889, 3.419))
    for a in b.sides:
        row(a, (-0.722, 0.722), 1.549, 0.798, 0.928)
        t.light(a, 0, 4.46, 0.117, 2.849, 1.69, COOL, 5, 2)
    entry(b.b, 0, INK, "service")
    row(b.b, (-1.987, 1.987), 1.654, 1.188, 1.046)
    t.light(b.b, 0, 4.47, 0.114, 5.957, 1.637, WARM, 9, 2)
    a = b.f
    t.door(a, -2.247, 2.946, 1.032, 2.146, TEAL)
    t.light(a, 0.848, 4.47, 0.121, 4.373, 1.631, COOL, 7, 2)
    row(a, (-2.211, 0, 2.211), 1.648, 0.872, 1.042)
    panel(a, -2.16, 2.824, 1.676, 2.306, 0.211, 1.706, CUT)
    stair(a, -1.015, 2.939)
    for x in (-3.131, -1.193):
        a.box((x, 1.452, 1.404), (0.157, 2.762, 0.163), OAK)
        a.box((x, 0.187, 1.404), (0.267, 0.374, 0.287), STONE)
    for j in range(9):
        a.box((-3.168 + j * 0.263, 3.378, 1.557), (0.079, 0.884, 0.079), INK)
    a.box((-2.158, 3.823, 1.557), (2.293, 0.113, 0.128), HONEY)
    a.box((-3.193, 3.814, 0.76), (0.126, 0.109, 1.593), CUT)
    # Track-facing semaphore, hung off the end of the landing.
    a.cylinder(V(-3.118, 2.914, 1.398), V(-3.118, 5.564, 1.398), 0.083, IRON)
    a.box((-3.658, 5.126, 1.518), (1.481, 0.267, 0.133), RED, R=rot(13, Z))
    a.box((-4.047, 5.036, 1.52), (0.238, 0.282, 0.159), LINEN, R=rot(13, Z))
    disc(a, -3.118, 5.251, 1.674, 0.191, INK, 10, 0.242)
    disc(a, -3.118, 5.251, 1.701, 0.129, "96b93a", 10, 0.047)
    return b if plan else b.finish()


def engine_shed(*, plan=False):
    b = Block(6.866, 9.767, 4.793, 1.872, SLATE, BRICK, "gable")
    # Broad radius head and fanlight above the paired engine doors.
    s.arch(b.f, 0, 0.152, 2.545, 2.971, 0.122, 0.137, DARK)
    s.arch(b.f, 0, 0.162, 2.33, 2.971, 0.15, 0.077, COOL)
    for j in range(-2, 3):
        v = rot(27 * j, Z) @ Y
        b.f.beam(V(0, 2.971, 0.173), V(0, 2.971, 0.173) + 2.334 * v, 0.093, 0.084, OAK, Z)
    gate = Mesh()
    cart_gate(gate, 0, 4.775, 3.565, TEAL, 0.133)
    b.f.put(gate, 0.168 * Z)
    for k in BOTH:
        b.f.box((k * 0.743, 0.082, 1.032), (0.124, 0.056, 2.095), IRON)
        pilaster(b.f, k * 2.92, 4.616)
    for z in (0.566, 1.013, 1.469, 1.928):
        b.f.box((0, 0.035, z), (2.311, 0.07, 0.158), CUT)
    for a in b.sides:
        for x in (-3.553, -1.177, 1.177, 3.553):
            archlight(a, x, 1.256, 0.801, 3.081)
        for x in (-2.344, 0, 2.344):
            pilaster(a, x, 4.612)
    entry(b.b, 0, TEAL, "service")
    row(b.b, (-2.121, 2.121), 2.39, 1.277, 2.186)
    b.attic([b.b])
    p = b.peak
    b.m.box((0, p - 0.133, 0), (1.568, 1.463, 7.733), OAK)
    b.m.box((0, p + 0.631, 0), (1.984, 0.186, 8.167), SLATE)
    for k in BOTH:
        for j in range(4):
            b.m.box((k * 0.811, p + 0.019 + j * 0.138, 0), (0.136, 0.069, 7.612), HONEY)
    return b if plan else b.finish()


def coach_house():
    b = Block(8.528, 5.889, 4.527, 2.094, "9d4836", SAND, "hip", bands=(3.201,))
    b.knees(b.r, b.l, reach=0.62, rise=0.611)
    for a in b.ends:
        for k in BOTH:
            if a is b.f:
                cart_gate(a, k * 2.021, 3.187, 2.758, GREEN)
            else:
                row(a, [k * 2.556], 1.778, 1.472, 1.374)
            row(a, [k * 2.382], 3.842, 1.14, 0.684)
    entry(b.b, 0, GREEN, "service")
    for a in b.sides:
        row(a, (-1.478, 1.478), 1.663, 1.23, 1.327, paint=GREEN)
        row(a, (-1.478, 1.478), 3.842, 1.072, 0.627)
    # Loft dormer with a projecting lifting beam and pulley.
    loft = Mesh()
    s.pitched(
        loft, 2.032, 2.337, 2.643, s.curve(1.212, 4.987, 6.076, 4), s.palette(SLATE), LIME, bottom=3.297
    )
    panel(b.f, 0, 3.339, 0.567, 2.134, 0.112, 0.618, OAK)
    b.f.put(loft, V(0, 0, -0.628))
    q = Mesh()
    t.boards(q, 0, 4.171, 0.085, 1.454, 1.482, CUT, 8)
    for v in (3.594, 4.744):
        panel(q, 0, v, 0.13, 1.496, 0.173, 0.122, HONEY)
    panel(q, 0, 3.382, 0.351, 1.858, 0.144, 0.385, OAK)
    panel(q, 0, 5.223, 1.021, 0.163, 0.179, 1.077, OAK)
    q.cylinder(V(0, 5.161, 0.874), V(0, 4.806, 0.874), 0.033, IRON, 6)
    q.cylinder(V(-0.074, 4.788, 0.874), V(0.074, 4.788, 0.874), 0.126, GOLD, 10)
    b.f.put(q, V(0, 0, 0.5405))
    lantern(b.f, 0, 2.377, False)
    return b.finish()


def cask(a, x, y, z, r):
    p = Mesh()
    p.lathe(
        V(0, 0, 0),
        [(0.831, 0), (0.991, 0.727), (0.991, 1.118), (0.831, 1.845), (0.749, 1.845), (0.749, 1.828)],
        12,
        HONEY,
    )
    for h, v in ((0.205, 0.904), (0.894, 1.015), (1.523, 0.923)):
        p.lathe(V(0, 0, 0), [(v, h), (v, h + 0.116)], 12, IRON, caps=False)
    a.put(p, V(x, y, z), scale=r)


def cooperage():
    b = Block(5.926, 5.312, 3.423, 2.736, "8e4a38", LIME, "gable", sweep=0.86)
    b.knees(b.f, b.b, reach=0.648, rise=0.474)
    a = b.f
    cart_gate(a, -1.267, 2.532, 2.728, CUT)
    sash(a, 1.487, 1.957, 1.616, 0.995)
    panel(a, 0, 4.461, 0.109, 1.778, 1.819, 0.144, OAK)
    t.boards(a, 0, 4.458, 0.146, 1.501, 1.596, CUT, 8)
    for h in (3.867, 5.054):
        panel(a, 0, h, 0.193, 1.628, 0.112, 0.081, IRON)
    for k in BOTH:
        a.beam((k * 2.18, 3.274, 0.046), (k * 1.16, 4.584, 0.046), 0.143, 0.168, OAK, Z)
    canopy(b.r, 0, 5.146, 2.334, 1.87, SLATE, (-2.219, 2.219), 0.588)
    for i in range(4):
        cask(b.r, -1.544 + 1.029 * i, 0, 0.704, 0.456)
    for i in (-1, 1):
        cask(b.r, i * 0.519, 0.837, 0.698, 0.373)
    for i in (1, 2):
        cask(a, 0.127 + i * 0.995, 0, 0.657, 0.461)
    row(b.l, (-1.286, 1.286), 1.656, 1.287, 1.249, paint=TEAL)
    row(b.b, (-1.69, 1.69))
    entry(b.b, 0, TEAL, "service")
    b.attic([b.b])
    return b.finish()


def laundry():
    b = Block(7.589, 4.308, 3.136, 1.524, COPPER, SAGE, "hip")
    entry(b.f, 2.65, BLUE, "shop")
    row(b.f, (-2.31, 0.372), 1.592, 1.89, 1.483)
    service(b, c=BLUE, side=(-0.973, 0.973), xs=(-2.438, 2.438))
    stack(b.m, -2.796, -1.144, 6.899)
    # A sagging line of folded linen and towels clipped over the return.
    a = b.f
    for k in BOTH:
        x = -0.917 + k * 2.457
        a.box((x, 1.417, 1.331), (0.13, 2.434, 0.129), OAK)
        a.box((x, 0.174, 1.331), (0.264, 0.348, 0.272), STONE)
        a.box((x, 2.512, 1.331), (0.213, 0.137, 0.192), HONEY)
        panel(a, x, 2.347, 1.368, 0.089, 0.106, 1.434, CUT)

    def y(x):
        return 2.292 + 0.161 * (x / 2.457) ** 2

    a.pipe([V(-0.917 + u, y(u), 1.331) for u in np.linspace(-2.46, 2.46, 17)], 0.028, IRON, 5)
    for j, c in enumerate((LINEN, BLUE, LINEN, RED, COOL)):
        x = (j - 2) * 0.889
        h = 1.164 if j % 2 == 0 else 0.766
        for i in range(5):
            u = x + (i - 2) * 0.147
            a.box(
                (u - 0.917, y(u) - h / 2, 1.333),
                (0.1465, h, 0.062 + 0.022 * (i % 2)),
                tint(c, 0.924 + i % 2 * 0.076),
            )
        for k in BOTH:
            u = x + 0.269 * k
            a.box((u - 0.917, y(u), 1.33), (0.066, 0.173, 0.129), HONEY)
        for v in (0.082, 0.162):
            panel(a, x - 0.917, y(x) - h + v, 1.392, 0.704, 0.041, 0.073, BLUE if j % 2 == 0 else LINEN)
    return b.finish()


PLANS = [
    (
        "bicycle-repair",
        cycles,
        "Bicycle repair shop",
        "bicycle cycle bike repair workshop",
        "A red bicycle rests on a repair stand below a spoked wheel in the gable.",
        (-29, 14),
    ),
    (
        "wheelwright",
        wheelwright,
        "Wheelwright",
        "wheelwright wagon wheels cart workshop",
        "A wheel hangs above double doors. Two more rest against the racks under the side roof.",
        (41, 16),
    ),
    (
        "printworks",
        printworks,
        "Printworks",
        "printing printworks factory workshop typography press",
        "A letterpress emblem marks the loading doors beneath twin sawtooth roof lights.",
        (33, 17),
    ),
    (
        "joinery",
        joinery,
        "Joinery workshop",
        "joinery carpenter workshop woodwork saw bench",
        "A timber canopy covers a carpenter’s bench with a vice, hand plane and plank storage.",
        (-37, 16),
    ),
    (
        "signal-box",
        signal_box,
        "Railway signal box",
        "signal box railway train semaphore",
        "A red semaphore arm rises from the landing outside a glazed control room.",
        (-32, 16),
    ),
    (
        "engine-shed",
        engine_shed,
        "Railway engine shed",
        "railway train locomotive engine depot shed",
        "Short rails lead up to an arched engine bay beneath a long ridge ventilator.",
        (32, 17),
    ),
    (
        "coach-house",
        coach_house,
        "Coach house",
        "coach carriage house transport workshop garage",
        "Two carriage bays share an upper loading door with a pulley on a timber beam.",
        (29, 16),
    ),
    (
        "cooperage",
        cooperage,
        "Cooperage",
        "barrel cask cooper workshop",
        "Hooped wooden casks line a sheltered loading bay beside a steep gabled cooper’s shop.",
        (38, 17),
    ),
    (
        "laundry",
        laundry,
        "Steam laundry",
        "laundry washing clothes textiles workplace",
        "A tall boiler flue rises above the washroom. Two oak posts support a line of fresh towels.",
        (29, 16),
    ),
]

"""Grass plots from the World Kit hamlet and green. Origin at the centre
of the walking surface. Paint adjoining tracks into one sheet so the arms
meet at grade. Paths and verges are specified in metres, in the XZ plane.
"""

from itertools import pairwise
from math import cos, pi, sin
from random import Random

from mesh import Mesh, Paint, V, Y, Z, tint

MODELS = {"wk-hamlet-lane": ("near",), "wk-common-ground": ("near",)}

LANE = [(-27, -0.6), (-16, 0.4), (-6, -0.4), (4, 0.8), (14, -0.2), (27, 1.2)]
LOOP = [(-9.5, -8), (0, -8.6), (9.5, -8), (10, 0), (9.4, 8.4), (0, 9), (-9.6, 8.2), (-10.2, 0), (-9.5, -8)]
HOMES = [
    [(-16.87, -11.69), (-16.52, -7), (-16.1, -4.45), (-15.7, 0.23)],
    [(2.31, -9.89), (2.44, -7), (3.21, -3.43), (3.6, 0.8)],
    [(22.36, -8.11), (22.81, -5.69), (23.38, -3), (23.27, 0.78)],
    [(-10.84, 10.99), (-10.68, 6), (-9.86, 3.62), (-9.81, 0)],
    [(10.81, 10.37), (10.72, 8.09), (11.82, 4.28), (11.91, 0.1)],
]
GREEN = [
    [(0.59, -15.49), (0.86, -13.33), (2.39, -8.57)],
    [(-16.88, 0.47), (-13.22, 0.18), (-9.95, -0.26)],
    [(13.66, 2.21), (11.71, 2.34), (9.6, 2.81)],
    [(-2.43, 17.26), (-2.47, 13.61), (-3.65, 8.68)],
]


def build(key, state):
    common = key == "wk-common-ground"
    w, d = (58, 56) if common else (54, 46)
    rng = Random(54 if common else 74)
    grass = "668b48"
    unit = 18

    def px(x, z):
        return (20 + unit * (x + w / 2), 20 + unit * (z + d / 2))

    paint = Paint(w * unit + 40, d * unit + 40, ss=2)
    paint.fill((12, 12, w * unit + 31, d * unit + 31), grass)
    for _ in range(275):
        x, y = px(rng.uniform(-0.5, 0.5) * w, rng.uniform(-0.5, 0.5) * d)
        r = rng.uniform(12, 95)
        paint.poly(
            [(max(13, x + r * cos(i * pi / 5)), max(13, y + 0.74 * r * sin(i * pi / 5))) for i in range(10)],
            tint(grass, rng.uniform(0.958, 1.043)),
        )
    for _ in range(1950):
        x, y = px(rng.uniform(-0.5, 0.5) * w, rng.uniform(-0.5, 0.5) * d)
        col = tint(grass, rng.uniform(0.781, 1.196))
        for j in range(3):
            v = x + j * 3
            paint.line([(v, y), (v + rng.uniform(-2, 2), y - rng.uniform(2, 6))], col, 1.9)
    # Worn yards beside the byres and the workshop, with daisies in the long grass.
    for _ in range(160):
        x, y = px(rng.uniform(-0.48, 0.48) * w, rng.uniform(-0.48, 0.48) * d)
        for j in range(5):
            a, b = x + rng.uniform(-12, 12), y + rng.uniform(-9, 9)
            r = rng.uniform(0.73, 2.27)
            paint.oval((a - r, b - r, a + r, b + r), rng.choice(["dde6bb", "ffc759", "ffe6aa"]))
    yards = (
        [(-6, -18, 3, 6), (-19, 6, 5, 2.4), (18, -7.5, 4.3, 2.3), (-7, 20, 3.6, 2.4), (-5, -4, 1.85, 1.66)]
        if common
        else [
            (7.5, -12.6, 2.7, 5),
            (-10, 17.9, 5, 1.94),
            (5, 13, 2.6, 4.8),
            (-13.4, -18.6, 3, 2.14),
            (18.5, -9, 2.53, 1.1),
        ]
    )
    for x, z, a, b in yards:
        u, v = px(x, z)
        for r, c in [(1.08, "728546"), (1, "95804f"), (0.94, "b08a5c")]:
            paint.poly(
                [(u + a * unit * r * cos(j * pi / 9), v + b * unit * r * sin(j * pi / 9)) for j in range(18)],
                c,
            )
        for j in range(84):
            dx, dy = rng.uniform(-a, a) * unit, rng.uniform(-b, b) * unit
            if (dx / a) ** 2 + (dy / b) ** 2 < unit**2:
                paint.oval((u + dx - 2, v + dy - 1, u + dx + 2, v + dy + 1), rng.choice(["bf9963", "987750"]))
    # Parallel vegetable drills with dark soil and little paired leaves.
    for x, z in [(-15, -16), (15, 15), (-17, 13), (12, -19)] if common else [(-4, -6), (19, 17), (-20, 12)]:
        for j in range(4):
            u, v = px(x, z + j * 0.937)
            paint.fill((u - 63, v - 7, u + 63, v + 7), "6a573b")
            paint.fill((u - 62, v - 4, u + 62, v + 5), "91623f")
            for i in range(12):
                a = u + (i - 5.5) * 10.27
                b = v + rng.uniform(-1, 1)
                paint.oval((a - 4, b - 2, a + 4, b + 5), "534837")
                paint.oval((a - 4, b - 4, a + 1, b + 2), "72903a")
                paint.oval((a - 1, b - 2, a + 4, b + 3), "a6b849")
                if j % 2:
                    paint.oval((a - 1, b - 2, a + 2, b + 1), "d77532")
    roads = [(2.4, LOOP) if common else (3.4, LANE)]
    roads.extend((1.23, line) for line in (GREEN if common else HOMES))
    for scale, color in [(1.24, "89944d"), (1.09, "a28958"), (1, "bd995f"), (0.78, "ceb075")]:
        for width, path in roads:
            p = [px(*v) for v in path]
            paint.line(p, color, unit * width * scale)
            for x, y in p[1:-1]:
                r = unit * width * scale / 2
                paint.oval((x - r, y - r, x + r, y + r), color)
    for width, path in roads:
        for (a, b), (c, e) in pairwise(path):
            length = ((a - c) ** 2 + (b - e) ** 2) ** 0.5
            for _ in range(round(length * width * 2.4)):
                u = rng.random()
                v = width * rng.uniform(-0.57, 0.57) / length
                x, y = px(a + (c - a) * u + v * (e - b), b + (e - b) * u - v * (c - a))
                r = rng.uniform(1, 4)
                paint.oval(
                    (x - r, y - r * 0.63, x + r, y + r * 0.63), rng.choice(["e3c991", "cca069", "c4975b"])
                )
    # Flat flags at the mouths of the footpaths.
    for _, path in roads[1:]:
        (a, b), (c, e) = path[:2]
        length = ((c - a) ** 2 + (e - b) ** 2) ** 0.5
        for j in range(4):
            u = (j + 0.5) * 0.497 / length
            x, y = px(a + u * (c - a), b + u * (e - b))
            for r, col in ((1, "987751"), (0.86, "d9bf96")):
                paint.poly(
                    [
                        (
                            x + r * (dx * (c - a) + dy * (e - b)) / length,
                            y + r * (dx * (e - b) - dy * (c - a)) / length,
                        )
                        for dx, dy in [(-4, -7), (-3, -8), (3, -8), (4, 4), (3, 8), (-4, 8)]
                    ],
                    col,
                )
    # One continuous top and two bands of cut ground beneath.
    m = Mesh(paint=paint)
    outline = [(x * w / 2, z * d / 2) for x, z in [(-1, -1), (-1, 1), (1, 1), (1, -1)]]
    top = [V(x, 0, z) for x, z in outline]
    m.face(top, "ffffff", Y, uv=[px(*p) for p in outline])
    for a, b in pairwise(top + top[:1]):
        for h, k, col in [(0, 0.19, "648c47"), (0.19, 0.57, "906140"), (0.57, 0.68, "614532")]:
            m.face([a - h * Y, b - h * Y, b - k * Y, a - k * Y], col, a + b)
    m.face([v - 0.68 * Y for v in top], "543c32", -Y)
    # Raised field grass catches the light at the verge.
    for x, z in (
        [
            (-8, -11),
            (7, -12),
            (10.4, 10.1),
            (12.6, -5.8),
            (-10.8, 9.96),
            (-8.1, 4),
            (5, 6.7),
            (-6, -5.7),
            (-13.4, -4.11),
            (-4.3, 12.3),
        ]
        if common
        else [
            (-22.6, 3.7),
            (-13.4, -3.35),
            (-4.3, 2.45),
            (1.6, 3.52),
            (11.1, -3.8),
            (6, 3.47),
            (17.2, 3.6),
            (24.6, -3.8),
            (-19, 8.1),
            (16, -6.4),
        ]
    ):
        for j in range(3):
            p = V(x + rng.uniform(-0.49, 0.49), -0.013, z + rng.uniform(-0.38, 0.38))
            for k in range(3):
                a = j + 2.04 * k
                base = 0.077 * V(cos(a), 0, sin(a))
                tip = V(0.173 * sin(a), rng.uniform(0.19, 0.46), -0.173 * cos(a))
                for side in (Z, -Z):
                    m.face([p - base, p + base, p + tip], ["608732", "5a773a", "9fbb48"], side)
    return m

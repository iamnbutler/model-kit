"""World Kit wall runs. Field face at Z=0, clear walk toward +Z.

python builders/models/curtains.py -o _work/walls
Spans use a 2.5 m pitch. Set the uphill neighbour 1.2 m higher.
Insert fittings on the span line with the same heading as their hosts.
"""

import sys
from math import atan, degrees
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from mesh import Mesh, V, X, Y, Z, rot, tint
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    HONEY,
    IRON,
    OAK,
    panel,
    window,
)
from walltowers import PLUM, WALL, badge, banner
from watchtowers import (
    FOOT,
    SHADE,
    SLATES,
    TRIM,
    arch,
    course,
    export,
    merlons,
    portal,
    slit,
    stonework,
)


def ashlar(m, w, lo, hi, d, front=0, c=WALL):
    h = hi - lo
    m.box((0, (lo + hi) / 2, front + d / 2), (w - 0.006, h, d), c, skip="zZ")
    for s in BOTH:
        f = Mesh()
        stonework(f, w, lo, h, c, False)
        m.put(f, (0, 0, front + d * (s + 1) / 2), rot(0 if s > 0 else 180))


def batter(m, w, h, deep=0.57, foot=0.11, back=0):
    """Continuous inclined apron between a straight toe and set-off."""
    m.box((0, 0.143, (back - deep) / 2), (w, 0.286, back + deep), PLUM)
    for s in BOTH:
        a, b = s * X * w / 2, s * X * w / 2
        m.face(
            [
                a + Y * 0.286 - deep * Z,
                b + Y * h - foot * Z,
                a + h * Y + back * Z,
                a + 0.286 * Y + back * Z,
            ],
            SHADE,
            a,
        )
    m.face(
        [V(s * w / 2, y, z) for y, z, k in [(0.286, -deep, 1), (h, -foot, -1)] for s in (k, -k)],
        SHADE,
        -Z,
    )
    m.box((0, h, (0.03 - foot) / 2), (w, 0.117, foot + 0.141), TRIM)


def buttress(m, x=0, h=3.77, d=0.625, w=0.741):
    for i, (y, b) in enumerate(((0, 0.16), (0.16, 0.565), (0.565, 0.97))):
        dep = d * (1 - i * 0.202)
        span = w * (1 - i * 0.092)
        m.box(
            (x, h * (y + b) / 2, -dep * 0.5 + 0.051),
            (span, h * (b - y), dep + 0.063),
            FOOT if not i else SHADE,
        )
        m.box((x, h * b, -dep * 0.5 + 0.048), (span + 0.056, 0.133, dep + 0.113), TRIM)
        if i:
            for j in range(4):
                m.box((x, h * (y + (b - y) * (j + 0.5) / 4), -dep + 0.018), (span, 0.065, 0.052), FOOT)


def crenel(m, x, y, w=0.731, loop=False, z=0.181):
    m.box((x, y + 0.376, z), (w, 0.752, 0.396), WALL)
    m.box((x, y + 0.797, z), (w + 0.058, 0.136, 0.469), TRIM)
    if loop:
        m.box((x, y + 0.391, z - 0.202), (0.091, 0.564, 0.062), PLUM)
        m.box((x, y + 0.473, z - 0.21), (0.317, 0.083, 0.063), PLUM)


def walk(m, w, y, count=2, loop=False, worn=False, d=1.612):
    m.box((0, y - 0.095, d / 2), (w, 0.19, d + 0.181), SHADE)
    m.box((0, y - 0.165, d / 2), (w, 0.069, d + 0.206), TRIM)
    for i in range(count * 2):
        m.box(
            (w * ((i + 0.5) / (count * 2) - 0.5), y - 0.018, d / 2),
            (w / (count * 2) - 0.018, 0.055, d + 0.148),
            tint(WALL, [1.09, 1.024, 1.06][i % 3]),
        )
    if d > 0.5:
        m.box((0, y + 0.088, d - 0.035), (w, 0.176, 0.198), TRIM)
    m.box((0, y + 0.409, 0.181), (w, 0.818, 0.397), WALL)
    for j in range(2):
        for i in range(count + 1 + j):
            pitch = w / (count + 1 + j)
            m.box(
                (pitch * (i + 0.5) - w / 2, y + 0.199 + j * 0.398, -0.024),
                (pitch - 0.019, 0.379, 0.036),
                tint(WALL, [1.08, 1, 0.968][(i + j) % 3]),
            )
    m.box((0, y + 0.831, 0.181), (w, 0.103, 0.453), TRIM)
    for i in range(count):
        x = w * ((i + 0.5) / count - 0.5)
        if worn and not i:
            m.box((x, y + 0.152, 0.894), (0.487, 0.286, 0.438), SHADE, R=rot(28), b=0.062)
        else:
            crenel(m, x, y + 0.883, loop=loop)


def wallskin(m, w, h, mode, d=1.6, talus=False):
    ashlar(m, w, 0.471, h, d)
    m.box((0, 0.238, d / 2), (w, 0.476, d + 0.232), PLUM)
    m.box((0, 0.499, d / 2), (w, 0.108, d + 0.194), SHADE)
    if talus:
        batter(m, w, 1.625)
    f = Mesh()
    if mode in ("slit", "barred", "mullion"):
        if mode == "slit":
            for s in BOTH:
                slit(f, s * 0.582, h * 0.631, 1.147)
                if h > 6:
                    slit(f, s * 0.582, 2.133, 1.123)
        elif mode == "mullion":
            window(f, 0, 2.124, 0.941, 0.749)
            panel(f, 0, 2.124, 0.141, 0.133, 0.855, 0.196, TRIM)
        else:
            panel(f, 0, 2.181, 0.058, 0.621, 0.721, 0.091, DARK)
            for i in (-1, 0, 1):
                panel(f, 0.175 * i, 2.181, 0.121, 0.064, 0.812, 0.099, IRON)
            for s in BOTH:
                panel(f, 0, 2.181 + s * 0.372, 0.166, 0.772, 0.119, 0.19, TRIM)
    elif mode in ("drain", "worn"):
        panel(f, 0.381, h - 0.322, 0.479, 0.401, 0.269, 0.533, SHADE)
        panel(f, 0.381, h - 0.316, 0.488, 0.268, 0.137, 0.034, PLUM)
        for i in range(6):
            panel(f, 0.315 - (i % 2) * 0.139, 1.914 + 0.28 * i, 0.048, 0.468, 0.21, 0.067, FOOT)
    elif mode == "garderobe":
        panel(f, 0, 2.973, 0.782, 1.123, 1.994, 0.843, SHADE)
        for s in BOTH:
            f.beam((s * 0.432, 1.365, 0.051), (s * 0.432, 2.135, 0.667), 0.21, 0.188, FOOT, X)
        panel(f, 0, 3.886, 0.844, 1.263, 0.163, 0.922, TRIM)
        v = Mesh()
        slit(v, 0, 2.99)
        f.put(v, 0.782 * Z)
    elif mode == "door":
        portal(f, 0.541, 0.179, CUT)
        panel(f, 0, 0.754, 0.022, 1.436, 1.508, 0.221, SHADE)
        f.cylinder((0, 1.501, -0.196), (0, 1.501, 0.021), 0.704, SHADE, 16)
        f = Mesh().put(f, 0.121 * Z)
    elif mode != "empty":
        for x in BOTH:
            for y in (h * 0.49, h * 0.803):
                panel(f, x * min(0.616, w * 0.31), y, 0.031, 0.149, 0.127, 0.072, PLUM)
    m.put(f, R=rot(180))


def shed(m, w, start, end, y, rise, rows=7):
    d = (end - start) / rows
    angle = degrees(atan(rise / (end - start)))
    m.beam((0, y - 0.116, start), (0, y + rise - 0.116, end), w, 0.202, OAK, X)
    for j in range(rows):
        for i in range(4):
            m.box(
                (w * ((i + 0.5) / 4 - 0.5), y + rise * (j + 0.5) / rows, start + d * (j + 0.5)),
                (w / 4, 0.097, (d * d + (rise / rows) ** 2) ** 0.5 + 0.033),
                SLATES[(j + 2 * i) % 6],
                R=rot(-angle + 6, X),
            )


def span(mode, castle=False, high=False):
    m = Mesh()
    w = 1.25 if mode == "half" else 2.5
    d = 3 if high else 1.6
    y = 9.35 if high else 4.2
    if mode.startswith("house"):
        f = Mesh()
        wallskin(f, 1.94, 4.05, "plain", talus=castle)
        walk(f, 1.94, y, 1)
        f.box((0.782, 4.61, 0.995), (0.351, 0.82, 1.256), WALL)
        f.box((0.769, 5.036, 1.006), (0.397, 0.119, 1.289), TRIM)
        m.put(f, -0.28 * X)
        u = Mesh()
        wallskin(u, 0.56, 3.3, "empty", talus=castle)
        m.put(u, X * 0.97)
        return Mesh().put(m, scale=(-1, 1, 1)) if mode == "house-left" else m
    if mode.startswith("step"):
        wallskin(m, 2.5, 4.028, "plain", talus=castle)
        for s in BOTH:
            f = Mesh()
            y = 4.2 if s < 0 else 5.4
            if s > 0:
                ashlar(f, 1.25, 4.018, 5.213, 0.392)
            walk(f, 1.25, y, 1, d=0.423)
            m.put(f, s * 0.625 * X)
        for i in range(5):
            h = 4.2 + i * 0.24
            m.box((-1 + i * 0.5, (h + 4) / 2, 1.05), (0.5, h - 4, 1.121), SHADE)
            m.box((-1 + i * 0.5, h - 0.021, 1.05), (0.499, 0.066, 1.137), TRIM)
            m.box((-1 + i * 0.5, h, 1.592), (0.498, 0.322, 0.157), WALL)
        return Mesh().put(m, scale=(-1, 1, 1)) if mode == "step-down" else m
    wallskin(m, w, y - 0.171, mode, d, castle)
    walk(m, w, y, 1 if w < 2 else 2, mode == "slit" or high, mode == "worn", d)
    if mode in ("left", "right"):
        buttress(m, (-1 if mode == "left" else 1) * 0.822, d=0.735)
    if high:
        if w > 2:
            f = Mesh()
            arch(f, 0, 0.55, 0.869, 2.136, 0.146, TRIM, 9, 0.199, fill=SHADE)
            f.plane(V(0, 1.652, 0.053), 1.604, 2.051, FOOT)
            banner(f, 2.536)
            m.put(f, 3 * Z)
        m.box((0, 4.394, 1.5), (w, 0.175, 3.174), TRIM)
        for z in (0.122, 2.819):
            top = 11.283 + z * 0.224
            m.box((0, top, z), (w, 0.174, 0.177), DARK)
            m.box((0, (top + y) / 2, z), (0.155, top - y, 0.152), CUT)
            for s in BOTH:
                m.beam((0, top - 0.617, z), (s * w * 0.292, top, z), 0.12, 0.129, OAK, Z)
        shed(m, w, -0.171, 3.165, 11.401, 0.724)
    return m


def house(mode, castle):
    m = Mesh()
    wallskin(m, 2.5, 3.179, mode, 1.25, castle)
    m.box((0, 3.219, 0.622), (2.5, 0.162, 1.441), OAK)
    for x in BOTH:
        m.box((x * 0.871, 2.456, -0.098), (0.212, 0.228, 0.281), SHADE)
        m.beam((x * 0.871, 2.491, -0.141), (x * 0.871, 3.235, -0.418), 0.125, 0.157, CUT, X)
        m.box((x * 0.871, 3.211, -0.225), (0.15, 0.167, 0.493), DARK)
    return m


def footing(i, k):
    h = i * 1.2
    m = Mesh()
    ashlar(m, 2.5, 0.006, h - 0.017, 2.195, -0.575)
    for j in range(i):
        m.box((0, 1.2 * j + 0.067, 0.427), (2.493, 0.134, 2.586), FOOT)
    m.box((0, h - 0.069, 0.499), (2.492, 0.138, 2.324), TRIM)
    if k == "b":
        buttress(m, h=h - 0.093, d=1.042)
    if k == "c":
        f = Mesh()
        arch(f, 0, 0.119, 0.304, 0.324, 0.226, SHADE, 7, 0.16, fill=PLUM)
        for x in (-0.15, 0, 0.15):
            panel(f, x, 0.375, 0.093, 0.046, 0.516, 0.079, IRON)
        panel(f, 0, 0.147, 0.449, 0.746, 0.109, 0.496, FOOT)
        m.put(f, -0.582 * Z, rot(180))
    return m


def stairs(high=False):
    m = Mesh()

    def flight(z, lo, h, n, s):
        for i in range(n):
            a = h * (i + 1) / n
            x = s * (-3.75 + 6.493 * (i + 0.5) / n)
            w = 6.493 / n
            m.box((x, (lo + a) / 2, z), (w, a + lo, 1.163), tint(WALL, 1 - 0.053 * (i % 3)))
            m.box((x, a + lo - 0.07, z), (w + 0.021, 0.142, 1.216), TRIM)
        for j in range(round((lo + h) / 0.417)):
            y = 0.409 * j + 0.206
            start = -3.75 + 6.493 * max(0, (y + 0.21 - lo) / h)
            end = 3.75
            if start > end - 0.1:
                continue
            k = max(1, round((end - start) / 0.82) + j % 2)
            for i in range(k):
                pitch = (end - start) / k
                m.plane(
                    V(s * (start + (i + 0.5) * pitch), y, z + 0.592),
                    pitch - 0.018,
                    0.391,
                    tint(WALL, [0.869, 0.916, 1][(i + 2 * j) % 3]),
                )
        m.box((s * 3.247, (h + lo) / 2, z), (1.006, lo + h, 1.168), SHADE)
        m.box((s * 3.247, h + lo - 0.068, z), (1.007, 0.139, 1.213), TRIM)

    if high:
        flight(4.813, 0, 4.78, 23, 1)
        flight(3.619, 4.78, 4.77, 23, -1)
        m.box((-3.234, 9.48, 2.94), (0.977, 0.14, 0.462), TRIM)
    else:
        flight(2.191, 0, 4.4, 22, 1)
        m.box((3.249, 4.329, 1.435), (1.002, 0.145, 0.396), TRIM)
    return m


def hoarding(mode):
    m = Mesh()
    for s in BOTH:
        x = 0.741 * s
        m.box((x, 5.429, -0.541), (0.144, 0.196, 2.04), OAK)
        m.beam((x, 3.845, 0.031), (x, 5.418, -1.32), 0.182, 0.166, CUT, X)
        m.box((x, 5.927, 1.389), (0.151, 3.461, 0.168), OAK)
        m.box((x, 6.251, -1.417), (0.139, 1.672, 0.133), OAK)
    for j in range(6):
        m.box((0, 5.549, -0.252 - j * 0.226), (2.5, 0.093, 0.218), CUT)
    for j in range(14):
        x = 2.5 * ((j + 0.5) / 14 - 0.5)
        if mode == "repair" and j == 3:
            continue
        spans = [(5.452, 6.077), (6.54, 7.09)] if j in (4, 9) else [(5.452, 7.09)]
        for a, b in spans:
            m.box((x, (a + b) / 2, -1.506), (0.169, b - a, 0.11), tint(CUT, [1, 0.924, 1.086][j % 3]))
    for y in (5.607, 6.95):
        m.box((0, y, -1.58), (2.5, 0.14, 0.091), OAK)
        for s in BOTH:
            m.cylinder((s * 0.741, y, -1.628), (s * 0.741, y, -1.678), 0.053, IRON, 6)
    if mode == "repair":
        for i in range(2):
            m.box((-0.617, 6.049 + i * 0.239, -1.602), (0.944, 0.189, 0.133), HONEY, R=rot(11, Z))
    if mode in ("left", "right"):
        x = -1.181 if mode == "left" else 1.181
        for j in range(8):
            m.box(
                (x, 6.228 + j * 0.038, -1.402 + j * 0.194),
                (0.122, 1.494 + j * 0.076, 0.185),
                tint(CUT, 1 - 0.103 * (j % 2)),
            )
    shed(m, 2.5, -1.72, 1.611, 7.188, 0.576)
    return m


def end(high):
    m = Mesh()
    d = 3 if high else 1.6
    y = 11.739 if high else 5.079
    ashlar(m, 1.063, 0, y, d + 0.382, -0.191)
    m.box((0, 0.299, d / 2), (1.182, 0.598, d + 0.519), FOOT)
    for j in [4.362, 9.237, y] if high else [4.025, y]:
        m.box((0, j, d / 2), (1.19, 0.143, d + 0.522), TRIM)
    if high:
        shed(m, 1.2, -0.268, 3.268, 11.821, 0.355)
    else:
        for z in (0.134, 1.392):
            crenel(m, 0, 5.09, 0.839, True, z)
    for s in BOTH:
        f = Mesh()
        stonework(f, d + 0.375, 0.598, y - 0.612, WALL, False)
        m.put(f, V(s * 0.542, 0, d / 2), rot(s * 90))
    for i in range(3 if high else 1):
        f = Mesh()
        slit(f, 0, 2.412 + 3.136 * i)
        m.put(f, -0.194 * Z, rot(180))
    return m


def broken(level):
    m = Mesh()
    rng = Random(level)
    steps = [10, 8, 6, 9][level]
    for i in range(4):
        x = 0.625 * (i - 1.5)
        n = steps - ([0, 1, 2, 4][i] if level == 3 else (i + level) % 3)
        for j in range(n):
            m.box(
                (x, j * 0.458 + 0.229, 0.812),
                (0.619, 0.453, 1.626),
                tint(WALL if j else FOOT, rng.uniform(0.864, 1.055)),
                b=0.046,
            )
        for j in range(n):
            for side in BOTH:
                m.plane(
                    V(x, j * 0.458 + 0.229, 0.812 + side * 0.819),
                    0.59,
                    0.425,
                    tint(WALL if j else PLUM, rng.uniform(0.849, 1.068)),
                    side * Z,
                )
        for z in [0.226, 0.739, 1.26]:
            m.box(
                (x, 0.458 * n + 0.062, z),
                (0.502, rng.uniform(0.141, 0.465), 0.442),
                SHADE,
                R=rot(rng.uniform(-23, 23)),
            )
    return m


def fittings():
    for mode in ("post", "high-post", "joint", "wide-joint", "outer", "inner", "high-inner"):
        m = Mesh()
        if mode.endswith("post"):
            buttress(
                m,
                h=8.73 if mode.startswith("high") else 3.89,
                d=1.231 if mode.startswith("high") else 0.961,
            )
        elif mode.endswith("joint"):
            w = 1.592 if mode.startswith("wide") else 1.106
            ashlar(m, w, 0, 4.195, 1.741, -0.116)
            buttress(m, d=0.801)
            walk(m, w, 4.2, 1, True)
            m.box((0, 1.928, 1.794), (0.614, 3.83, 0.531), SHADE)
        elif mode == "outer":
            course(m, 0, 4.211, 0.592, WALL)
            course(m, 0, 0.618, 0.683, FOOT)
            course(m, 3.954, 0.14, 0.662, TRIM)
            for a in (90, 180):
                f = Mesh()
                slit(f, 0, 2.194, 1.176)
                m.put(f, rot(a) @ Z * 0.593, rot(a))
                f = Mesh()
                badge(f, 5.604)
                m.put(f, rot(a) @ Z * 0.829, rot(a))
            course(m, 4.209, 0.685, 0.607, FOOT, 8, 0.827)
            course(m, 4.894, 1.415, 0.829, WALL, 8)
            course(m, 6.309, 0.185, 0.88, TRIM, 8)
            merlons(m, 0.84, 6.494, 1, 8, 0.235, 0.638)
        else:
            high = mode != "inner"
            w = 3.01 if high else 1.61
            v = Mesh()
            ashlar(v, w, 0, 9.35 if high else 4.2, w)
            walk(v, w, 9.35 if high else 4.2, 2 if high else 1, True, d=w)
            if high:
                v.box((0, 10.517, 2.89), (0.148, 2.443, 0.156), OAK)
                shed(v, w, -0.136, 3.16, 11.402, 0.723)
            m.put(v, -X * w / 2)
        yield mode, m


def models():
    modes = ["plain", "slit", "drain", "half", "step-up", "step-down", "house-left", "house-right"]
    yield "town-wall", {k: span(k) for k in modes}
    yield (
        "curtain-wall",
        {
            k: span(k, True)
            for k in [
                "plain",
                "slit",
                "worn",
                "garderobe",
                "left",
                "right",
                "step-up",
                "step-down",
                "house-left",
                "house-right",
            ]
        },
    )
    yield "high-wall", {k: span(k, high=True) for k in modes[:4]}
    yield (
        "wall-house-base",
        {
            ("curtain-" if v else "") + k: house(k, v)
            for v in (False, True)
            for k in ["plain", "barred", "mullion"] + ([] if v else ["door"])
        },
    )
    yield "wall-footing", {f"h{12 * i}-{k}": footing(i, k) for i in (1, 2, 3) for k in "abc"}
    yield "wall-end", {"standard": end(False), "high": end(True)}
    yield "wall-fitting", dict(fittings())
    yield (
        "wall-stair",
        {
            ("high-" if h else "") + k: Mesh().put(stairs(h), scale=(s, 1, 1))
            for h in (False, True)
            for s, k in [(1, "left"), (-1, "right")]
        },
    )
    yield "wall-hoarding", {k: hoarding(k) for k in ("slots", "repair", "left", "right")}
    yield "ruined-wall", {k: broken(i) for i, k in enumerate(("high", "middle", "low", "end"))}


if __name__ == "__main__":
    export(models)

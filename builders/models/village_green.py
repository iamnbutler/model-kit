"""Fittings for the common. Each model is independently placeable at Y=0.
The well follows the three World Kit parts at one origin, winch along X.
The goose group stands on the grassy bank, separate from the water.
"""

from math import cos, pi, sin, tau

import thimblewick as t
from mesh import Mesh, V, X, Y, Z, rot, tint
from thimblewick import BOTH, CUT, DARK, HONEY, IRON, OAK, STONE, TEAL, panel
from village import ROCK

MODELS = {
    "wk-green-well": ("near", "distant"),
    "wk-goose-pond": ("near", "distant"),
    "wk-village-geese": ("near", "distant"),
    "wk-village-noticeboard": ("near",),
    "wk-village-stocks": ("near",),
}


def little_roof(m, length, y, scale, far=False):
    roof = Mesh()
    t.roof(roof, length / scale, [(1.6, 0), (1.138, 0.252), (0.617, 0.589), (0, 1.04)], t.CLAY, far)
    m.put(roof, y * Y, rot(90), scale=scale)


def well(m, far):
    # A ring of voussoirs with a through opening and dressed coping.
    for j, (r, y) in enumerate([(0.774, 0), (0.762, 0.233), (0.778, 0.466), (0.85, 0.696)]):
        n = 10 if far else 14
        h = 0.124 if j == 3 else 0.246
        for i in range(n):
            a = (i + 0.5 * (j % 2)) * tau / n
            b = a + tau / n
            u, v = V(cos(a), 0, sin(a)), V(cos(b), 0, sin(b))
            lo = [y * Y + x * q for x, q in [(u, r), (v, r), (v, 0.56), (u, 0.56)]]
            hi = [p + h * Y for p in lo]
            color = ROCK[(i * 7 + j * 3) % 6] if j < 3 else ("796d68", "897873", "8a7869")[i % 3]
            for k, side in [(0, u + v), (2, -u - v)]:
                l = k + 1
                m.face([lo[k], lo[l], hi[l], hi[k]], color, side)
            m.face(hi, color, Y)
            m.face(lo, color, -Y)
    m.cylinder((0, 0.018, 0), (0, 0.511, 0), 0.562, "235862", 14)
    for s in BOTH:
        x = s * 0.916
        m.box((x, 1.149, 0), (0.178, 2.298, 0.17), OAK)
        m.box((x, 0.129, 0), (0.234, 0.258, 0.259), CUT)
        m.box((x, 0.847, 0), (0.196, 0.221, 0.207), TEAL)
        t.stud(m, x, 0.847, 0.126, 0.039)
        m.box((x, 1.815, 0), (0.178, 0.131, 1.179), CUT)
        for side in BOTH:
            m.beam((x, 1.548, 0), (x, 1.817, 0.491 * side), 0.095, 0.083, HONEY, X)
        for y in (0.269, 1.534):
            m.box((x, y, 0), (0.196, 0.087, 0.194), IRON)
            if not far:
                t.stud(m, x, y, 0.119, 0.029)
    m.cylinder((-1.067, 1.516, 0), (1.101, 1.516, 0), 0.071, CUT, 10)
    m.box((1.084, 1.397, 0), (0.083, 0.329, 0.067), IRON)
    m.cylinder((1.091, 1.264, 0), (1.317, 1.264, 0), 0.043, HONEY, 8)
    for i in range(-3, 4):
        m.cylinder(
            (i * 0.063 - 0.031, 1.516, 0), (i * 0.063 + 0.031, 1.516, 0), 0.097, "c99250", 8, caps=not far
        )
    m.cylinder((0, 1.506, 0.084), (0, 1.237, 0.084), 0.026, "ba803f", 5)
    bucket = V(0, 0.712, 0.084)
    m.lathe(bucket, [(0.163, 0), (0.212, 0.337), (0.179, 0.337), (0.142, 0.054, DARK)], 8, CUT)
    for y, r in [(0.059, 0.181), (0.264, 0.213)]:
        m.cylinder(bucket + y * Y, bucket + (y + 0.043) * Y, r, IRON, 8, caps=False)
    m.pipe(
        [
            bucket + V(x, y, 0)
            for x, y in [
                (-0.19, 0.293),
                (-0.192, 0.446),
                (-0.123, 0.526),
                (0.123, 0.526),
                (0.192, 0.446),
                (0.19, 0.293),
            ]
        ],
        0.019,
        IRON,
        4,
        ref=Z,
    )
    little_roof(m, 2.36, 1.915, 0.453, far)


def pond(m, far):
    # A shallow, irregular bank above grade. Each radius runs back to the
    # centre, so the island can be placed independently of the shore shape.
    n = 24 if far else 40

    def ring(i, r, y):
        a = i * tau / n
        q = 1 + 0.058 * sin(3 * a) + 0.053 * sin(5 * a) - 0.23 * max(0, -sin(a) - 0.57) ** 2 * 4
        return V(3.49 * q * r * cos(a), y, 2.145 * q * r * sin(a))

    for i in range(n):
        a, b = ring(i, 0.878, 0.119), ring(i + 1, 0.878, 0.119)
        m.face([a, b, 0.119 * Y], ["479d9a", "479d9a", "247083"], Y)
        for start, end, col in [
            ((0.878, 0.119), (0.891, 0.204), "897456"),
            ((0.891, 0.204), (0.944, 0.224), "92ab45"),
            ((0.944, 0.224), (1, 0), "699243"),
        ]:
            m.face(
                [ring(i, *start), ring(i + 1, *start), ring(i + 1, *end), ring(i, *end)],
                tint(col, 1 + 0.073 * sin(4 * i)),
                Y,
            )
        m.face([ring(i, 1, 0), ring(i + 1, 1, 0), V(0, 0, 0)], "654633", -Y)
    island = V(1.459, 0.117, 0.203)
    m.lathe(island, [(0.597, 0), (0.552, 0.164), (0.436, 0.242, "7c9b38")], 9, "827251", caps=(False, True))
    for j, at in enumerate(
        [island + 0.23 * Y, ring(6, 0.926, 0.177), ring(n - 3, 0.925, 0.162), ring(1, 0.911, 0.176)]
    ):
        m.lathe(at, [(0.179, 0), (0.248, 0.092), (0.139, 0.221)], 6, ROCK[(j + 2) % 6])
        for i in range(3 if far else 7):
            a = tau * i / 7
            p = at + V(0.184 * cos(a), -0.079, 0.171 * sin(a))
            q = p + V(0.151 * cos(a), 0.415 + 0.129 * sin(5 * i), 0.13 * sin(a))
            k = V(-0.054 * sin(a), 0, 0.055 * cos(a))
            for s in BOTH:
                m.face([p - k, p + k, q], "718939" if i % 2 else "a0ab42", s * (q - p - Y))
    for i in range(10):
        x, z = -1.55 + 0.896 * cos(i * 2.215), 1.055 * sin(6.82 * i)
        m.plane(V(x, 0.129, z), 0.336 + 0.199 * sin(i), 0.045, "a7d8bf", Y)
    if not far:
        for j in range(7):
            p = V(0.53 * cos(j * 2.24), 0.13 + 0.001 * j, 1.158 + 0.294 * sin(j * 2.24))
            m.cylinder(p - 0.014 * Y, p, 0.143, "679545", 7, caps=(False, True))
            if j in (2, 4):
                m.lathe(p, [(0.033, 0), (0.093, 0.078), (0.039, 0.087)], 6, "fff0be")


def geese(m, far):
    white = "ffefd9"
    for j, (x, z, angle) in enumerate([(-0.39, -0.179, 41), (0.013, 0.216, 78), (0.341, -0.184, -21)]):
        bird = Mesh()
        for s in BOTH:
            bird.cylinder((s * 0.058, 0, 0), (s * 0.058, 0.174, 0), 0.013, "d7822b", 4, caps=False)
            if not far:
                bird.box((s * 0.058, 0.013, 0.027), (0.07, 0.026, 0.09), "df8323")
        n = 5 if far else 7
        bird.lathe(
            V(0, 0.217, 0),
            [(0.01, -0.265), (0.112, -0.092), (0.101, 0.106), (0.026, 0.173)],
            n,
            white,
            axis=Z,
        )
        bird.pipe(
            [V(0, 0.249, 0.101), V(0, 0.352, 0.149), V(0, 0.494, 0.148)],
            [0.061, 0.043, 0.042],
            white,
            n,
            ref=X,
        )
        bird.lathe(V(0, 0.481, 0.15), [(0.042, -0.053), (0.075, 0.009), (0.04, 0.068)], n, white)
        bird.lathe(V(0, 0.479, 0.191), [(0.043, 0), (0.012, 0.101)], 5, "ee9319", axis=Z)
        for s in BOTH:
            bird.box((s * 0.056, 0.505, 0.173), (0.013, 0.023, 0.022), DARK)
            if not far:
                bird.lathe(
                    V(s * 0.081, 0.225, 0),
                    [(0.01, -0.178), (0.056, -0.02), (0.026, 0.08)],
                    6,
                    "e8d9c5",
                    axis=Z,
                )
        m.put(bird, V(x, 0, z), rot(angle))


def notice(m):
    for s in BOTH:
        m.box((s * 0.69, 1.079, 0), (0.149, 2.158, 0.166), CUT)
        m.box((s * 0.69, 0.113, 0), (0.225, 0.226, 0.241), STONE)
    t.boards(m, 0, 1.368, 0.061, 1.367, 1.064, OAK, 7)
    m.box((0, 1.347, -0.024), (1.364, 1.053, 0.079), DARK)
    for i in range(7):
        m.plane(V((i - 3) * 0.192, 1.361, -0.068), 0.18, 1.054, tint(CUT, 1 + 0.092 * cos(i * 4)), -Z)
    m.beam((-0.69, 0.806, -0.096), (0.69, 1.899, -0.096), 0.106, 0.106, OAK, Z)
    for y in (0.816, 1.883):
        m.box((0, y, 0), (1.642, 0.098, 0.221), HONEY)
    for j, (x, y, a) in enumerate([(-0.288, 1.404, 7), (0.226, 1.279, -5)]):
        note = Mesh()
        panel(note, 0, 0, 0.091, 0.424, 0.644, 0.047, "ffda98" if not j else "ffedbe")
        for i in range(4):
            note.plane(V(0, 0.149 - 0.069 * i, 0.101), 0.181 if i == 3 else 0.31, 0.023, OAK)
        t.disc(note, 0.084, -0.19, 0.122, 0.069, "b52734", 7)
        t.stud(note, 0, 0.253, 0.117, 0.028)
        m.put(note, V(x, y, 0), rot(a, Z))
    little_roof(m, 1.84, 1.983, 0.211, True)


def stocks(m):
    for s in BOTH:
        m.box((s * 0.708, 0.083, 0), (0.214, 0.166, 0.69), CUT)
        m.box((s * 0.708, 0.369, 0), (0.151, 0.552, 0.147), OAK)
        m.box((s * 0.708, 0.556, 0), (0.175, 0.068, 0.172), IRON)
        t.stud(m, s * 0.708, 0.551, 0.115, 0.037)
    # Cut two circular openings all the way through the hinged boards.
    for s in BOTH:
        for j in range(8):
            u = pi * j / 8
            v = u + pi / 8
            for k in BOTH:

                def pt(a, s=s, k=k):
                    return V(s * 0.229 + 0.106 * cos(a), 0.357 + k * 0.106 * sin(a), 0.062)

                a, b = pt(u), pt(v)
                c, d = V(b[0], 0.357 + k * 0.199, 0.062), V(a[0], 0.357 + k * 0.199, 0.062)
                m.face([a, b, c, d], CUT, Z)
                m.face([p - 0.124 * Z for p in [a, b, c, d]], OAK, -Z)
                m.face([a, b, b - 0.124 * Z, a - 0.124 * Z], DARK, -k * Y)
        m.box((s * 0.488, 0.357, 0), (0.306, 0.398, 0.124), CUT)
        for y in (0.279, 0.445):
            panel(m, s * 0.548, y, 0.086, 0.235, 0.067, 0.031, IRON)
            t.stud(m, s * 0.467, y, 0.105, 0.019)
    m.box((0, 0.357, 0), (0.246, 0.398, 0.124), CUT)
    for y in (0.167, 0.554):
        m.box((0, y, 0), (1.285, 0.038, 0.15), HONEY)


def build(key, state):
    m = Mesh(ao=0.243)
    if key == "wk-village-noticeboard":
        notice(m)
    elif key == "wk-village-stocks":
        stocks(m)
    else:
        {"wk-green-well": well, "wk-goose-pond": pond, "wk-village-geese": geese}[key](m, state == "distant")
    return m

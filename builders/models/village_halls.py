"""World Kit farm and civic buildings, rebuilt on the 2.5 m village grid.
The barn has an open wagon bay and a boarded inner face on its rear doors.
The market arcade is open in both directions. Steps stand clear of the granary.
"""

from math import cos, pi, sin

import thimblewick as t
from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import badge, brace, clock_face
from thimblewick import BOTH, CUT, DARK, GOLD, HONEY, IRON, OAK, STONE, TEAL, panel
from village import COB, ROCK, SLATES, TILES, blocks, tiled
from village_timber import cross_gable, framed, storey

MODELS = {f"wk-{k}": ("near", "distant") for k in ("granary", "tithe-barn", "market-hall")}


def granary(m, far):
    for x in (-2.04, 0, 2.04):
        for z in (-2.04, 0, 2.04):
            m.lathe(
                V(x, 0, z),
                [(0.374, 0), (0.317, 0.142), (0.196, 0.697), (0.451, 0.705), (0.435, 0.836), (0.31, 0.943)],
                8,
                ROCK[(int(x + z) + 4) % 6],
                caps=True,
            )
    m.box((0, 1.007, 0), (5.234, 0.26, 5.234), DARK)
    for angle in (0, 180, 90, -90):
        wall = Mesh()
        t.boards(wall, 0, 2.699, 0.028, 5, 3.28, "8c5036", 18 if not far else 11)
        for y, c in [(1.235, CUT), (3.512, OAK), (4.196, HONEY)]:
            panel(wall, 0, y, 0.126, 5.206, 0.176, 0.21, c)
        for x in (-2.461, -0.921, 0.921, 2.461):
            panel(wall, x, 2.7, 0.144, 0.185, 3.227, 0.198, OAK)
            if not far:
                for y in (1.246, 3.502):
                    t.stud(wall, x, y, 0.167, 0.048)
        for s in BOTH:
            brace(wall, (2.406 * s, 3.428), (0.987 * s, 1.297), CUT, 0.071, 0.197)
        if not angle:
            sub = Mesh()
            t.door(sub, 0, 1.166, 1.522, 2.211, "96372c", far)
            m.put(sub, 2.588 * Z)
            # Gilded ear of grain over the threshold.
            panel(wall, 0, 3.848, 0.089, 0.043, 0.578, 0.076, GOLD)
            for s in BOTH:
                for i in range(3):
                    brace(wall, (0, 3.654 + 0.128 * i), (0.196 * s, 3.809 + 0.128 * i), GOLD, 0.091, 0.083)
        else:
            t.window(wall, 0, 2.541, 1.371, 1.329, TEAL, far)
            for i in (-1, 0, 1):
                panel(wall, i * 0.324, 2.537, 0.179, 0.042, 1.252, 0.079, IRON)
        if abs(angle) == 90:
            t.truss(wall, 5, 4.312, 6.394, False)
            panel(wall, 0, 5.073, 0.086, 1.076, 1.109, 0.141, DARK)
            for j in range(5):
                wall.box((0, 4.686 + j * 0.197, 0.098), (0.93, 0.121, 0.263), HONEY, R=rot(24, X))
        t.elevation(m, wall, angle, 2.5)
    t.gable(m, 5, 4.276, 6.506, 5, True, COB)
    tiled(m, 5.968, 2.5, 4.311, TILES, far=far)
    for i in range(6):
        z = 4.784 - 0.343 * i
        m.box((0, 0.13 + i * 0.182, z), (1.831, 0.142, 0.367), tint(CUT, 1 + 0.096 * cos(i)))
        if not far:
            for s in BOTH:
                m.plane(V(s * 0.688, 0.205 + i * 0.182, z), 0.079, 0.083, IRON, Y)
    for s in BOTH:
        x = 0.693 * s
        m.beam((x, 0.094, 4.768), (x, 0.961, 3.054), 0.167, 0.193, OAK, X)
        m.box((x, 0.045, 4.776), (0.247, 0.09, 0.211), STONE)
        for z, h in ((3.051, 1.025), (4.157, 0.381)):
            m.box((x, h / 2, z), (0.179, h, 0.165), OAK)
            m.box((x, 0.063, z), (0.261, 0.126, 0.243), STONE)


def leaf(m, x, angle, far):
    door = Mesh()
    door.box((0, 1.571, 0), (2.312, 3.069, 0.119), DARK)
    t.boards(door, 0, 1.576, 0.083, 2.312, 3.018, "8d4b33", 6 if not far else 4)
    for y in (0.246, 1.653, 2.878):
        panel(door, 0, y, 0.175, 2.337, 0.181, 0.128, OAK)
        panel(door, 0, y, 0.208, 2.234, 0.074, 0.079, IRON)
        if not far:
            for u in (-0.91, 0.91):
                t.stud(door, u, y, 0.233, 0.052)
    for j in range(2):
        brace(door, (-1.061, 0.326 + 1.325 * j), (1.061, 1.565 + 1.211 * j), CUT, 0.075, 0.151)
    # The inside of an open leaf faces the lane when swung back.
    for i in range(7):
        door.plane(V((i - 3) * 0.326, 1.584, -0.069), 0.308, 3.016, tint(CUT, 1 + 0.067 * sin(i * 6.9)), -Z)
    for y in (0.33, 2.765):
        door.box((0, y, -0.116), (2.323, 0.14, 0.137), DARK)
        for u in (-0.881, 0.881):
            door.plane(V(u, y, -0.192), 0.078, 0.078, GOLD, -Z)
    door.beam((-1.081, 0.373, -0.093), (1.081, 2.732, -0.093), 0.066, 0.129, OAK, Z)
    hinge = V(x, 0, 0.28)
    r = rot(angle)
    m.put(door, hinge + r @ V(1.161 if x < 0 else -1.161, 0, 0), r)


def barn(m, far):
    # Leave the wagon entrance clear through to the inner doors.
    m.box((0, 0.038, 0), (12.5, 0.076, 7.5), "776156")
    m.box((0, 3.309, 0), (12.534, 0.173, 7.548), OAK)
    for angle in (0, 180, 90, -90):
        wall = Mesh()
        side = abs(angle) == 90
        reach = 6.25 if side else 3.75
        for u in [0] if side else [-4.289, 4.289]:
            part = Mesh()
            width = 7.5 if side else 3.922
            part.box((0, 1.634, -0.122), (width, 3.268, 0.244), "847168")
            blocks(part, width, 3.26, 0, 0.018, 0.96 if not far else 1.38, 7 if not far else 5)
            panel(part, 0, 0.209, 0.117, width, 0.406, 0.161, "8a7467")
            for x in [-1.247, 1.247] if side else [-0.515 if u > 0 else 0.515]:
                panel(part, x, 1.841, 0.058, 0.572, 1.749, 0.091, "776454")
                panel(part, x, 1.85, 0.075, 0.299, 1.515, 0.036, "312934")
                for s in BOTH:
                    panel(part, x, 1.841 + s * 0.823, 0.141, 0.653, 0.16, 0.167, STONE)
            wall.put(part, u * X)
        if side:
            t.truss(wall, 7.5, 3.374, 6.322, True)
            for s in BOTH:
                brace(wall, (s * 1.793, 3.398), (0, 5.733), OAK, 0.032, 0.18)
        else:
            for s in BOTH:
                panel(wall, s * 2.485, 1.68, 0.226, 0.312, 3.36, 0.501, OAK)
                leaf(wall, s * 2.336, 0 if angle else s * 124, far)
            if angle:
                wall.box((0, 1.567, 0.262), (0.119, 3.114, 0.274), DARK)
            panel(wall, 0, 3.184, 0.269, 5.498, 0.286, 0.544, CUT)
        for x in [-2.65, 2.65] if side else ([-5, 5] if not angle else [-5, 5, -2.806, 2.806]):
            for j in range(4):
                dep = 0.77 - 0.118 * j
                panel(wall, x, 0.401 + 0.746 * j, dep, 0.636 - 0.058 * j, 0.802, dep + 0.034, ROCK[j + 1])
                panel(
                    wall, x, 0.774 + 0.746 * j, dep + 0.048, 0.723 - 0.058 * j, 0.123, dep + 0.072, "c0a891"
                )
        t.elevation(m, wall, angle, reach)
    for x in (-4.723, -2.277, 0, 2.277, 4.723):
        m.box((x, 3.091, 0), (0.22, 0.281, 7.335), CUT)
    for x in (-2.576, 2.576):
        m.box((x, 1.661, 0), (0.224, 3.245, 0.224), OAK)
        for z in (-1.751, 1.751):
            m.beam((x, 2.103, 0), (x, 3.154, z), 0.163, 0.227, OAK, X)
    t.gable(m, 7.5, 3.364, 6.415, 12.5, True, COB)
    tiled(m, 13.422, 3.75, 3.356, SLATES, 9, 3.161, far=far)
    cross_gable(m, 4.357, 3.372, 2.164, SLATES, far, COB)


def arcade(m, angle, count, reach, far):
    """Stone soffits and spandrels meet at the same radial cuts."""
    wall = Mesh()
    n = 6 if far else 9
    for i in range(count):
        x = 2.5 * (i - (count - 1) / 2)
        for j in range(n):

            def edge(k, x=x):
                a = pi * (k / n - 0.5)
                return V(x + 1.047 * sin(a), 1.864 + 1.038 * cos(a), 0.219)

            a, b = edge(j), edge(j + 1)
            c, d = V(b[0], 3.158, 0.219), V(a[0], 3.158, 0.219)
            shift = 0.438 * Z
            wall.face([a, b, c, d], ROCK[(i * 4 + j) % 6], Z)
            wall.face([v - shift for v in [a, b, c, d]], "977969", -Z)
            wall.face([a, b, b - shift, a - shift], "957665", -Y)
            if not far:
                wall.face(
                    [a + 0.023 * Z, b + 0.023 * Z, b + 0.023 * Z + 0.181 * Y, a + 0.023 * Z + 0.181 * Y],
                    "dec19b" if j != 4 else "ffdda1",
                    Z,
                )
        for s in BOTH:
            wall.box((x + 1.1485 * s, 2.536, 0), (0.203, 1.345, 0.438), STONE)
    t.elevation(m, wall, angle, reach)


def turret(m):
    m.box((0, 0.233, 0), (1.988, 1.368, 1.84), DARK)
    m.box((0, 1.414, 0), (1.786, 1.482, 1.682), TEAL)
    for y, c in [(0.798, CUT), (2.12, OAK), (2.296, GOLD)]:
        m.box((0, y, 0), (2.027, 0.158 if c != GOLD else 0.098, 1.976), c)
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        if not angle:
            clock_face(wall, V(0, 1.459, 0.073), 0.618, 10, 9, TEAL, True)
        else:
            panel(wall, 0, 1.441, 0.067, 0.981, 0.947, 0.093, DARK)
            for j in range(4):
                wall.box((0, 1.141 + j * 0.197, 0.067), (0.919, 0.105, 0.156), CUT, R=rot(25, X))
        t.elevation(m, wall, angle, 0.889 if angle % 180 else 0.841)
    for s in BOTH:
        for j in BOTH:
            m.box((0.852 * s, 1.491, 0.831 * j), (0.144, 1.228, 0.145), CUT)
    m.lathe(
        V(0, 2.341, 0), [(1.58, 0), (1.619, 0.146), (0.853, 0.676), (0.096, 1.926)], 4, SLATES, phase=pi / 4
    )
    m.cylinder((0, 4.201, 0), (0, 4.951, 0), 0.052, IRON, 6)
    m.lathe(V(0, 4.294, 0), [(0.082, 0), (0.179, 0.157), (0.084, 0.283)], 7, GOLD)
    for s in BOTH:
        m.face([V(0, 4.885, 0), V(0.82, 4.722, 0), V(0, 4.58, 0)], GOLD, Z * s)


def hall(m, far):
    for angle in (0, 180, 90, -90):
        side = abs(angle) == 90
        n = 3 if side else 4
        reach = 4.784 if side else 3.534
        arcade(m, angle, n, reach, far)
        wall = Mesh()
        framed(wall, n * 2.5, n, 3.3, 2.89, "wsw" if side else "swws", TEAL, far or angle != 0)
        if side:
            t.truss(wall, 7.5, 6.19, 9.221, False)
            t.porthole(wall, 0, 7.221, 0.131, 0.52, True)
        t.elevation(m, wall, angle, 5 if side else 3.75)
    for i in range(5):
        for j in range(4):
            if i not in (0, 4) and j not in (0, 3):
                continue
            x = (i - 2) * (2.392 if i in (0, 4) else 2.5)
            z = (j - 1.5) * (2.356 if j in (0, 3) else 2.5)
            for y, width, h, c in [
                (0.18, 0.748, 0.36, "866f63"),
                (0.416, 0.631, 0.135, STONE),
                (1.169, 0.491, 1.429, "bea996"),
                (1.827, 0.679, 0.241, STONE),
            ]:
                m.box((x, y, z), (width, h, width), c)
    m.box((0, 3.21, 0), (10.207, 0.251, 7.713), STONE)
    storey(m, 10, 7.5, 3.3, 2.89, COB)
    t.gable(m, 7.5, 6.19, 9.28, 10, True, COB)
    tiled(m, 10.964, 3.75, 6.19, TILES, 9, 3.176, far=far)
    for s in BOTH:
        # Matching merchant pennants hang from the outside corner posts.
        flag = Mesh()
        panel(flag, 0, 4.074, 1.17, 0.084, 0.092, 1.235, IRON)
        flag.beam((0, 3.694, 0.034), (0, 4.074, 0.536), 0.058, 0.058, IRON, X)
        flag.box((0, 3.411, 0.643), (0.068, 1.293, 0.868), TEAL)
        for side in BOTH:
            cloth = Mesh()
            cloth.face([V(-0.434, 2.769, 0.034), V(0.434, 2.769, 0.034), V(0, 2.343, 0.034)], TEAL, Z)
            badge(cloth, 0, 3.379, 0.076, 0.347, TEAL)
            m.put(cloth, V(4.784 * s, 0, 4.393), rot(90 * side))
        m.put(flag, V(4.784 * s, 0, 3.75))
    clock = Mesh()
    turret(clock)
    m.put(clock, V(-1.25, 8.957, 0))


def build(key, state):
    m = Mesh(ao=0.763)
    {"wk-granary": granary, "wk-tithe-barn": barn, "wk-market-hall": hall}[key](m, state == "distant")
    return m

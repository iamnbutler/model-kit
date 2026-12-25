"""World Kit rural ranges. The main ridge runs along X. A range's ends are
its −X and +X gables. Join the dairy and kitchen from behind, with the
ridge tucked into the main slope. The crosswing keeps the source L origin.
"""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
import thimblewick as t
from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import badge, brace, flashing, rack
from thimblewick import BOTH, CUT, DARK, HONEY, OAK, STONE, TEAL, panel
from village import COB, SLATES, TILES, cladding, entry, stack, tiled

MODELS = {
    f"wk-{k}": ("near", "distant")
    for k in (
        "cob-cottage",
        "catslide-cottage",
        "longhouse",
        "crosswing-cottage",
        "rubble-cottage",
        "board-cottage",
    )
}


def thatch(m, left, right, h, far, *, slide=False, sag=0, hip=False):
    """Comb the straw up from a rolled hem. The raised ridge follows the
    sag of the common rafters. The hip shortens successive courses at one end.
    """
    width = right - left
    n = round(width / (1.2 if far else 0.433))
    for s in BOTH:
        back = slide and s < 0
        reach = 5.54 if back else 3.09
        drop = 1.09 if back else 0
        # (distance from ridge, height over wall, thickness of ridge cap)
        section = [
            (0, 1.94, 0),
            (reach - 0.12, -0.48 - drop, 0),
            (reach + 0.02, -0.34 - drop, 0),
            (reach, -0.095 - drop, 0),
            (reach - 0.28, 0.206 - drop, 0),
            (2.38 if back else 1.58, 1.44, 0),
            (0.56, 2.31, 0),
            (0.59, 2.41, 1),
            (0.22, 2.69, 0),
            (0, 2.73, 0),
        ]

        def point(i, j, section=section, reach=reach, s=s):
            r, y, cap = section[j]
            u = i / n
            end = min(1, r / reach)
            inset = (1 - end) * 2.43 if hip else 0
            x = left + inset + (width - inset) * u
            wobble = 0.027 * sin(8 * i + 5 * s) if i else 0
            y += wobble * end + cap * 0.052 * cos(i * pi)
            y -= sag * (1 - end * 0.74) * sin(pi * u)
            return V(x, h + y, s * (r + wobble * end))

        for j, shade in enumerate((0.57, 0.77, 0.87, 1, 1, 0.99, 0.71, 1.045, 1.065)):
            for i in range(n):
                a, b, c, d = point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)
                col = tint("c18843", shade * (1 + 0.049 * sin(i * 4.32 + s)))
                face = -Y if j == 0 else s * Z if j < 3 or j == 6 else Y
                m.face([a, b, c, d], [tint(col, 0.918), tint(col, 0.918), col, col], face)
                if not far and j in (4, 5) and i % 3:
                    p = 0.66 * a + 0.34 * b
                    q = 0.66 * d + 0.34 * c
                    k = 0.014 * (s * Z + Y)
                    m.face(
                        [p + k, p + k + 0.032 * X, p + (q - p) * (0.33 + 0.14 * sin(i)) + k],
                        tint(col, 1.15),
                        Y,
                    )
            for side, i in [(-1, 0), (1, n)]:
                a, b = point(i, j), point(i, j + 1)
                if hip and side < 0:
                    # Two sides of the hip meet at the centre of the rear eave.
                    tip = lambda p: V(p[0], p[1], 0)
                    edge = [a, b, tip(b), tip(a)]
                    if j == 0:
                        edge.pop()
                    if j == 8:
                        edge.pop(2)
                    m.face(edge, tint("bf8242", shade), -Y if not j else -X)
                    continue
                if not j:
                    continue
                # Fan back to the pitched soffit, with a rolled return at the ridge.
                m.face([a, b, point(i, 0)], "af7139" if j < 7 else "d1974e", side * X)


def porch(m, x, far):
    sub = Mesh()
    for s in BOTH:
        u = s * 1.13
        sub.box((u, 1.116, 1.34), (0.155, 2.232, 0.155), OAK)
        sub.box((u, 0.152, 1.34), (0.257, 0.304, 0.257), STONE)
        sub.box((u, 0.353, 1.34), (0.217, 0.101, 0.217), CUT)
        sub.box((u, 2.276, 0.71), (0.176, 0.196, 1.57), CUT)
        sub.beam((u, 1.78, 1.34), (u, 2.223, 0.84), 0.1, 0.125, OAK, X)
        sub.box((s * 0.985, 0.533, 0.753), (0.375, 0.115, 1.16), HONEY)
        for z in (0.242, 1.21):
            sub.box((s * 0.985, 0.24, z), (0.169, 0.48, 0.163), CUT)
    panel(sub, 0, 2.314, 1.49, 2.48, 0.163, 0.218, OAK)
    for s in BOTH:
        brace(sub, (s * 1.13, 2.31), (0, 3.11), CUT, 1.411, 0.133)
    sub.box((0, 2.71, 1.361), (0.128, 0.79, 0.146), OAK)
    badge(sub, 0, 2.687, 1.506, 0.157, TEAL)
    roof = Mesh()
    t.roof(roof, 1.85, [(1.453, 2.37), (0.98, 2.64), (0.52, 2.978), (0, 3.36)], t.CLAY, far)
    sub.put(roof, 0.774 * Z)
    m.put(sub, x * X)


def eyebrow(m, x):
    # Curved brow carried forward over a little loft light.
    p = V(x, 4.105, 2.756)
    sub = Mesh()
    sub.box((0, -0.063, -0.69), (1.424, 1.224, 1.38), COB)
    t.window(sub, 0, 0, 1.12, 0.71)
    for j in range(10):

        def arch(i):
            u = (i - 5) / 5
            return V(1.47 * u, 0.77 - 1.26 * u * u, 0.27)

        a, b = arch(j), arch(j + 1)
        c, d = V(b[0] * 0.41, 1.26, -1.631), V(a[0] * 0.41, 1.26, -1.631)
        sub.face([a, b, c, d], tint("d3984d", 1 + 0.047 * sin(j * 4)), Y)
        sub.face([a, b, b - 0.19 * Y, a - 0.19 * Y], "a76733", Z)

        sub.face([a - 0.19 * Y, b - 0.19 * Y, c - 0.19 * Y, d - 0.19 * Y], OAK, -Y)
        sub.face([a - 0.14 * Y - 0.25 * Z, b - 0.14 * Y - 0.25 * Z, V(0, -0.69, 0.02)], COB, Z)
    m.put(sub, p)


def lean_to(m, side, far):
    shed = Mesh()
    shed.box((0, 1.067, 1.24), (5, 2.134, 2.52), DARK)
    for angle in (0, -90, 90):
        wall = Mesh()
        w = 5 if not angle else 2.5
        for i in range(round(w / 0.32)):
            pitch = w / round(w / 0.32)
            wall.plane(
                V((i + 0.5) * pitch - w / 2, 1.066, 0.016),
                pitch - 0.023,
                2.132,
                tint("90533b", 1 + 0.07 * sin(i * 5)),
            )
        if angle:
            wall.face(
                [V(-side2 * 1.25, 2.12, 0.015) for side2 in BOTH] + [V(np.sign(angle) * 1.25, 3.11, 0.015)],
                CUT,
                Z,
            )
            t.window(wall, 0, 1.24, 1, 0.9)
        else:
            entry(wall, -1.21, TEAL, True)
            t.window(wall, 1.19, 1.261, 1.24, 0.966)
        for s in BOTH:
            panel(wall, s * (w / 2 - 0.06), 1.12, 0.113, 0.147, 2.24, 0.163, OAK)
        shed.put(wall, V(0, 0, 2.5 if not angle else 1.25) + np.sign(angle) * 2.5 * X, rot(angle))
    for i in range(7):
        shed.box(
            (0, 3.117 - 0.166 * i, 0.09 + 0.418 * i),
            (5.45, 0.158, 0.503),
            tint(SLATES, 1 - 0.05 * (i % 3)),
            R=rot(19.6, X),
        )
    for s in BOTH:
        shed.beam((s * 2.69, 3.12, -0.11), (s * 2.69, 2.02, 2.89), 0.128, 0.207, CUT, X)
    m.put(shed, side * 3.75 * X, rot(side * 90))


def bake_oven(m):
    sub = Mesh()
    sub.box((0, 0.54, 0.52), (1.39, 1.08, 1.12), "8b7160", b=0.094)
    sub.box((0, 1.066, 0.52), (1.55, 0.157, 1.25), STONE)
    sub.lathe(
        V(0, 1.14, 0.521), [(0.75, 0), (0.704, 0.28), (0.503, 0.587), (0.21, 0.74), (0, 0.762)], 10, "b65535"
    )
    from streets import arch

    arch(sub, 0, 1.135, 0.417, 1.363, 1.209, 0.42, OAK)
    arch(sub, 0, 1.135, 0.307, 1.347, 1.227, 0.07, DARK)
    m.put(sub, V(-5, 0, 1.43), rot(-90))


def range_house(m, w, h, style, paint, front, rear, ends, far, *, slide=False, sag=0, hip=False, extension=0):
    """Letters mark a window, shuttered sash, flower box, entrance, porch,
    rose arbor, byre gate or wood rack. Positions are local to each wall.
    """
    straw = style not in ("boards", "slate")
    surface = "stone" if style == "slate" else style
    plaster = {"boards": "503536", "stone": "81726c"}.get(surface, surface)
    back = 5 if slide else 2.5
    eave = h - 0.012 if straw else h + 0.112
    peak = h + (2.06 if straw else 2.14)
    for angle, reach, items in [
        (0, 2.5, front),
        (180, back, rear),
        (-90, w / 2, ends[0]),
        (90, w / 2, ends[1]),
    ]:
        wall = Mesh()
        end = abs(angle) == 90
        length = back + 2.5 if end else w
        shift = (back - 2.5) / 2 * np.sign(angle) if end else 0
        sill = eave - (1.08 if slide and angle == 180 else 0)
        height = eave - 1.08 if slide and end else sill
        wall.plane(V(shift, height / 2, 0), length, height, plaster)
        if end and not (hip and angle == -90):
            a, b = shift - length / 2, shift + length / 2
            if slide:
                x = np.sign(angle) * -2.5
                wall.face([V(x, height, 0), V(x, eave, 0), V(0, peak, 0)], plaster, Z)
            wall.face(
                [V(a, height, 0), V(b, height, 0), V(0, peak, 0)], COB if surface == "stone" else plaster, Z
            )
        if items is None:
            t.elevation(m, wall, angle, reach)
            continue
        skin = Mesh()
        cladding(skin, length, height, surface, far=far)
        wall.put(skin, shift * X)
        if not (slide and end):
            panel(wall, shift, height - 0.083, 0.116, length, 0.18, 0.152, OAK)
        for s in BOTH:
            x = shift + s * (length / 2 - 0.084)
            panel(wall, x, height / 2, 0.098, 0.18, height, 0.159, OAK)
            panel(wall, x, 0.262, 0.118, 0.224, 0.446, 0.205, CUT)
        if end and not (hip and angle == -90):
            if slide:
                for x, y in [(np.sign(angle) * 5, height), (-np.sign(angle) * 2.5, eave)]:
                    brace(wall, (x, y - 0.12), (0, peak - 0.13), OAK, 0.032, 0.178)
            else:
                t.truss(wall, 5, height - 0.073, peak - 0.075, king=False)
            if h > 3 and not far and "p" not in dict(items).values():
                t.porthole(wall, 0, eave + 0.677, 0.117, 0.417, True)
            else:
                panel(wall, 0, (height + peak) / 2, 0.092, 0.159, peak - height, 0.139, OAK)
        for x, code in items:
            if code in "dprg":
                entry(wall, x, paint, h < 3 or code == "g")
                if code == "p":
                    porch(wall, x, far)
                if code == "r" and not far:
                    for s in BOTH:
                        t.vine(
                            wall,
                            [
                                V(x + s * dx, y, 0.155)
                                for dx, y in [
                                    (1.13, 0.26),
                                    (0.97, 0.73),
                                    (1.16, 1.17),
                                    (1, 1.5),
                                    (1.076, 2),
                                    (0.75, 2.45),
                                    (0.48, 2.625),
                                    (0.143, 2.744),
                                ]
                            ],
                        )
            elif code == "l":
                t.lantern(wall, x, 1.963, far)
            elif code == "a":
                rack(wall, x, 0.278, 1.78, 2, far)
                for s in BOTH:
                    panel(wall, x + s * 0.661, 0.138, 0.285, 0.179, 0.276, 0.29, CUT)
            elif code == "c":
                for s in BOTH:
                    for p, q in pairwise(
                        [(s * 2.12, 0.27), (s * 1.68, 2.51), (s * 1.1, 3.64), (0, peak - 0.103)]
                    ):
                        brace(wall, p, q, CUT, 0.125, 0.221)
            else:
                low = h < 3 or (height < 2.55 and (not end or abs(x) > 2.5))
                f = 1.263 if low else 1.677
                t.window(
                    wall,
                    x,
                    f,
                    1.091 if low else 1.292,
                    0.849 if low else 1.257,
                    paint if code in "sf" else None,
                    far,
                )
                if code == "f" and not far:
                    t.flowerbox(wall, x, f - 0.849, 1.28, far)
        t.elevation(m, wall, angle, reach)
    m.plane(V(0, 0, (2.5 - back) / 2), w, 2.5 + back, DARK, -Y)
    if straw:
        thatch(
            m,
            -w / 2 - 0.434 + min(0, extension),
            w / 2 + 0.434 + max(0, extension),
            h,
            far,
            slide=slide,
            sag=sag,
            hip=hip,
        )
    else:
        return tiled(
            m,
            w + 0.84 + abs(extension),
            2.5,
            h,
            TILES if style == "boards" else SLATES,
            far=far,
            offset=extension / 2,
        )


def build(key, state):
    far = state == "distant"
    m = Mesh(ao=0.66)

    def house(width, style, paint, front, rear, left, right, *, height=3.3, at=(0, 0, 0), angle=0, **kw):
        part = Mesh()
        roof = range_house(part, width, height, style, paint, front, rear, (left, right), far, **kw)
        m.put(part, V(*at), rot(angle))
        return roof

    def gable_stack(x):
        m.box((x, 1.27, 0), (1.082, 2.54, 1.053), "91807b", b=0.08)
        m.box((x, 2.532, 0), (1.17, 0.134, 1.16), STONE)
        if not far:
            from village import blocks

            for angle in (0, 180, 90 if x > 0 else -90):
                base = Mesh()
                blocks(base, 0.923, 2.48, 0.014, 0.018, 0.5, 6)
                m.put(base, V(x, 0, 0) + rot(angle) @ Z * (0.54 if abs(angle) == 90 else 0.526), rot(angle))
        stack(m, x, 2.53, 6.61, twin=True, far=far)

    if key == "wk-cob-cottage":
        house(
            10,
            "ffe7c2",
            "276858",
            [(-3.26, "f"), (0, "p"), (3.27, "s")],
            [(-3.23, "w")],
            [],
            [(0, "s")],
            sag=0.223,
        )
        house(
            5.064,
            COB,
            "975332",
            [(0, "g")],
            [(0, "w")],
            None,
            [(0, "w")],
            at=(-1.25, 0, -4.968),
            angle=90,
            height=2.237,
            extension=-1.1,
        )
        eyebrow(m, -2.926)
        gable_stack(-5.197)
        bake_oven(m)
    elif key == "wk-catslide-cottage":
        house(
            10,
            "efb759",
            "1d6660",
            [(-3.15, "s"), (0, "r"), (3.08, "f")],
            [(-3.41, "w"), (-0.498, "g"), (2.95, "s")],
            [(-3.49, "w"), (0.16, "w")],
            [(3.47, "w")],
            slide=True,
        )
        gable_stack(5.176)
    elif key == "wk-longhouse":
        house(
            5,
            COB,
            "914235",
            [(-1.11, "f"), (1.262, "w")],
            [(0.482, "d"), (-1.423, "l")],
            [(0, "c"), (0, "s")],
            [],
            at=(-2.5, 0, 0),
        )
        house(
            5,
            "d7ab74",
            TEAL,
            [(-1.15, "g"), (1.197, "w")],
            [(0, "w")],
            None,
            [(0, "g")],
            height=2.276,
            at=(2.5, 0, 0),
        )
        stack(m, -1.09, 5.13, 6.683, far=far)
    elif key == "wk-crosswing-cottage":
        house(
            6.25,
            "stone",
            "486453",
            [(-1.391, "s"), (1.226, "f")],
            [(0, "w")],
            [],
            None,
            at=(-3.125, 0, 0),
            extension=1.97,
        )
        house(
            8.75,
            "d9896a",
            "245457",
            [(3.256, "w")],
            [(-2.558, "w"), (0.399, "s"), (3.201, "w")],
            [(0, "w")],
            [(0, "p")],
            height=3.57,
            at=(2.5, 0, 0.625),
            angle=-90,
            hip=True,
        )
        gable_stack(-6.423)
    elif key == "wk-rubble-cottage":
        house(
            7.5,
            "slate",
            "a52e30",
            [(-2.396, "f"), (0, "d"), (1.142, "l"), (2.509, "w")],
            [(-1.623, "s"), (1.683, "w")],
            [(1.44, "w")],
            [],
        )
        lean_to(m, 1, far)
        gable_stack(-3.973)
    elif key == "wk-board-cottage":
        roof = house(
            7.5, "boards", "af3034", [(-2.316, "s"), (0, "d"), (0.992, "l"), (2.317, "f")], [], [], [(0, "s")]
        )
        house(
            6.267,
            "boards",
            "a63232",
            [(-1.694, "w"), (1.371, "s")],
            [(1.328, "d")],
            None,
            [(0, "w")],
            at=(0, 0, -5.617),
            angle=90,
            height=3.11,
            extension=-2.04,
        )
        lean_to(m, -1, far)
        stack(m, 2.477, flashing(m, roof, 2.477, -0.752, 0.73, True), 6.058, -0.752, True, far)
    return m

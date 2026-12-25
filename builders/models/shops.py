"""Street trades and the town hall. Rebuild with exteriors.py."""

from math import cos, pi, sin, tau

import numpy as np
import thimblewick as t
from mesh import Mesh, Paint, V, X, Y, Z, rot, tint, uvbox
from streets import (
    MovingBuilding,
    badge,
    blind,
    brace,
    clock_face,
    curve,
    palette,
    pitched,
    rake,
    round_door,
    threshold,
)
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIGHT,
    LIME,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    disc,
    elevation,
    light,
    panel,
    porthole,
    stud,
    window,
)


def states(key):
    return ("near", "distant")


def loaf(m, x, y, z, w, far=False, seed=0):
    body = Mesh()
    c = ["bd5d23", "cc7731", "a95024", "cd7433"][seed % 4]
    body.lathe(
        V(0, 0, 0), [(0.811, 0), (1, 0.387), (0.575, 0.841, "e08a35")], 5 if far else 6, c, caps=(False, True)
    )
    if not far:
        # A row of short cuts on the sloping facet of the upper crust.
        for u in (-0.214, 0, 0.214):
            body.face(
                [
                    V(u + k, y, 0.919 - 0.811 * (y - 0.387))
                    for k, y in [(-0.098, 0.472), (-0.043, 0.472), (0.069, 0.776), (0.018, 0.776)]
                ],
                "ffca73",
                Z,
            )
    m.put(body, V(x, y, z), scale=(w * 0.5, w * 0.607, 0.224))


def crockery(m, at, size, kind, far):
    blue = "21557a"
    c = (LINEN, blue, "ede4c2", TEAL)[kind % 4]
    trim = blue if kind % 2 == 0 else LIGHT
    shape = Mesh()
    if kind % 3 == 1:
        shape.lathe(
            V(0, 0, 0),
            [
                (0.125, 0),
                (0.212, 0.163),
                (0.198, 0.269),
                (0.195, 0.288, trim),
                (0.183, 0.326, trim),
                (0.179, 0.346),
                (0.096, 0.444),
                (0.114, 0.532),
                (0.061, 0.532),
                (0, 0.451, DARK),
            ],
            5 if far else 6,
            c,
            caps=False,
        )
    else:
        # Shallow porcelain teacups, each on a separate saucer.
        shape.lathe(
            V(0, 0, 0),
            [
                (0.239, 0),
                (0.286, 0.057),
                (0.138, 0.064),
                (0.204, 0.224, c),
                (0.208, 0.262, trim),
                (0.172, 0.262),
                (0.137, 0.103, "8a533c"),
            ],
            5 if far else 6,
            c,
            caps=(False, True),
        )
        if not far:
            shape.pipe(
                [V(0.131 + 0.124 * cos(a), 0.166 + 0.074 * sin(a), 0) for a in np.linspace(-pi / 2, pi / 2, 5)],
                0.023,
                c,
                3,
                caps=False,
            )
    m.put(shape, at, scale=size)


def showcase(m, x, y, w, far, bread=False, reach=0.669):
    """An inset cabinet. Keep the merchandise behind the stops and in front of the dark lining."""
    paint = OAK if bread else TEAL
    panel(m, x, y + 1.346, reach - 0.5, w - 0.105, 2.413, reach - 0.461, DARK)
    for s in BOTH:
        panel(m, x + s * (w / 2 - 0.107), y + 1.386, reach - 0.057, 0.177, 2.681, reach, CUT if bread else TEAL)
        panel(m, x + s * (w / 2 - 0.107), y + 2.417, reach - 0.019, 0.239, 0.134, reach + 0.036, paint)
    panel(m, x, y + 0.392, reach - 0.082, w - 0.244, 0.664, reach - 0.007, paint)
    for i in range(3):
        u = x + (i - 1) * (w - 0.39) / 3
        panel(m, u, y + 0.402, reach - 0.055, (w - 0.524) / 3, 0.461, 0.089, DARK if bread else INK)
        if not far:
            panel(m, u, y + 0.402, reach - 0.033, (w - 0.772) / 3, 0.363, 0.066, CUT if bread else TEAL)
    for h, depth in [(0.078, reach), (0.746, reach + 0.042), (2.538, reach), (2.789, reach + 0.054)]:
        panel(m, x, y + h, depth, w + 0.066, 0.132, depth + 0.015, CUT if bread else paint)
    panel(m, x, y + 1.553, reach - 0.102, w - 0.265, 0.075, reach - 0.052, HONEY if bread else CUT)
    for row in range(2):
        n = (4 if w > 3.44 else 3) if bread else (3 if far else 4)
        for i in range(n):
            u = x + (w - 0.486) * ((i + 0.5) / n - 0.5)
            v = y + (0.812 if not row else 1.591)
            if bread:
                loaf(m, u, v, reach - 0.312, (w - 0.548) / n, far, i + row * 2)
            else:
                crockery(m, V(u, v, reach - 0.303), 0.965 if (i + row) % 3 == 1 else 0.883, i + 4 * row, far)
    for s in BOTH:
        panel(
            m,
            x + s * (w - 0.486) / (6 if (far and not bread) or (bread and w < 3.44) else 4),
            y + 1.624,
            reach - 0.039,
            0.048,
            1.74,
            0.087,
            paint,
        )
    if not far and bread:
        panel(m, x, y + 2.678, reach - 0.178, w - 0.12, 0.206, reach - 0.098, paint)
        for i in range(5):
            m.plane(V(x + (i - 2) * w / 6, y + 2.692, reach - 0.153), 0.06, 0.06, GOLD)


def trade_sign(m, x, height, reach, bread, far):
    """Twin-sided enamel shop sign, hung perpendicular to the street."""
    at = V(x, height, reach)
    bar = height + 0.767
    panel(m, x, bar, reach + 0.323, 0.092, 0.097, reach + 0.391, IRON)
    m.beam((x, bar - 0.529, 0.032), (x, bar, 0.497), 0.079, 0.08, IRON, X)
    for sign in BOTH:
        panel(m, x, height + 0.6, reach + sign * 0.186, 0.052, 0.364, 0.042, IRON)
    m.cylinder(at - X * 0.078, at + X * 0.078, 0.439, GOLD, 12 if far else 16, ref=Z)
    for s in BOTH:
        side = Mesh()
        disc(side, 0, 0, 0.103, 0.397, INK, 12 if far else 16, 0.043)
        if bread:
            side.face([V(0.28 * cos(a), 0.128 * sin(a), 0.126) for a in np.linspace(0, tau, 17)[:-1]], "ef9c30", Z)
            for k in range(-1, 2):
                u = k * 0.124
                side.face(
                    [
                        V(u - 0.056, 0.016, 0.148),
                        V(u - 0.039, 0.088, 0.148),
                        V(u + 0.044, 0.081, 0.148),
                        V(u + 0.029, 0.044, 0.148),
                    ],
                    LINEN,
                    Z,
                )
        else:
            disc(side, 0.159, 0.031, 0.128, 0.088, LINEN, 10, 0.029)
            disc(side, 0.159, 0.031, 0.154, 0.046, INK, 8, 0.041)
            side.face(
                [
                    V(a, b, 0.173)
                    for a, b in [
                        (-0.199, 0.132),
                        (0.162, 0.132),
                        (0.13, -0.037),
                        (0.06, -0.103),
                        (-0.117, -0.103),
                        (-0.173, -0.047),
                    ]
                ],
                LINEN,
                Z,
            )
            side.plane(V(-0.021, -0.153, 0.136), 0.439, 0.042, GOLD)
            side.plane(V(-0.022, 0.07, 0.189), 0.304, 0.032, "46758c")
        m.put(side, at, rot(s * 90))


def shop_door(m, x, base, paint, far, width=1.0, height=2.016):
    """A painted shop door with a brass letter slot and a glazed transom."""
    y = base + height / 2
    panel(m, x, y, 0.115, width + 0.276, height + 0.094, 0.138, OAK)
    if far:
        panel(m, x, y, 0.15, width, height, 0.084, paint)
    else:
        t.boards(m, x, y, 0.15, width, height, paint, 6)
    light(m, x, base + height - 0.416, 0.205, width - 0.141, 0.635, "ffda81", 2, 1)
    panel(m, x, y - 0.122, 0.215, 0.348, 0.068, 0.087, GOLD)
    disc(m, x - width * 0.376, y - 0.137, 0.246, 0.062, GOLD, 8, 0.102)
    panel(m, x, y - 0.684, 0.203, width - 0.073, 0.111, 0.084, INK if paint == TEAL else OAK)
    light(m, x, base + height + 0.239, 0.143, width + 0.19, 0.464, "fed399", 3 if not far else 1, 1)
    panel(m, x, base + height + 0.524, 0.237, width + 0.482, 0.121, 0.254, CUT)


def passage(m, w, h, far):
    """Cut through the pottery shop frontage, with a recessed entry and till."""
    # Local origin at pavement level on the front wall.
    a, b = -0.712, 0.427
    for lo, hi in ((-w / 2, a), (b, w / 2)):
        m.plane(V((lo + hi) / 2, h * 0.5, 0), hi - lo, h, LIME)
    for x, s in ((a, 1), (b, -1)):
        m.plane(V(x, h * 0.5, -0.585), 1.17, h, OAK, X * s)
        panel(m, x, 1.461, 0.216, 0.179, 2.819, 0.293, TEAL)
    m.plane(V(-0.14, 0.156, -0.582), 1.164, 1.178, STONE, Y)
    m.plane(V(-0.14, 0.078, 0), 1.164, 0.156, STONE)
    m.plane(V(-0.14, 2.967, 0.024), 1.163, 0.701, OAK)
    m.plane(V(-0.14, 2.61, -0.586), 1.164, 1.195, OAK, -Y)
    m.plane(V(-0.14, 1.393, -1.17), 1.164, 2.58, DARK)
    panel(m, -0.14, 0.543, -0.736, 1.148, 0.764, 0.462, CUT)
    panel(m, -0.14, 0.959, -0.65, 1.148, 0.109, 0.559, HONEY)
    light(m, -0.14, 2.686, 0.182, 1.18, 0.421, "ffcd7d", 3, 1)
    if not far:
        crockery(m, V(-0.183, 1.014, -0.924), 0.77, 1, False)


def sash(m, x, y, w, h, paint, far, rows=2):
    """Timber sash with thin lead bars. Lay only the bars flat against the glass."""
    panel(m, x, y, 0.091, w, h, 0.134, DARK)
    col = "f9c273" if x > -0.5 else "ffdc91"
    m.plane(V(x, y, 0.112), w - 0.144, h - 0.154, [tint(col, 0.85)] * 2 + [col] * 2)
    m.plane(V(x, y, 0.141), 0.063, h - 0.09, OAK)
    for j in range(1, rows):
        m.plane(V(x, y + h * (j / rows - 0.5), 0.159), w - 0.088, 0.064, OAK)
    panel(m, x, y - h * 0.5 - 0.051, 0.216, w + 0.212, 0.137, 0.24, CUT)
    panel(m, x, y + h * 0.5 + 0.053, 0.154, w + 0.189, 0.139, 0.185, OAK)
    if paint:
        for s in BOTH:
            u = x + s * (w / 2 + 0.213)
            panel(m, u, y, 0.077, 0.317, h, 0.116, paint)
            if not far:
                for k in BOTH:
                    v = y + k * 0.314 * h
                    m.plane(V(u, v, 0.097), 0.312, 0.092, IRON)
                    m.plane(V(u + s * 0.089, v, 0.121), 0.053, 0.053, GOLD)


def tall(far, bread=False):
    """Two storeys on the original offset plots. The bakery occupies the corner."""
    m = Mesh(ao=0.181)
    cx, z, w, d, h = (-0.2475, -0.482086, 6.3, 6.58, 6.51) if bread else (0.16812, -0.43325, 7.36, 6.78, 6.36)
    plaster = "efbd86" if bread else "f2ce97"
    paint = "96472c" if bread else TEAL
    half = 3.903 if bread else 3.988
    length = 7.026 if bread else 7.996
    profile = curve(half, h + 0.046, 9.108 if bread else 9.039, 8)
    foot = pitched(
        m, w, d, length, profile, t.CLAY if bread else palette("465a79"), plaster, True, far, bottom=3.31
    )
    m.box((0, 1.655, 0), (w, 3.31, d), plaster, skip="Y" if bread else "YZ")
    # Keep the open passage and its step clear of continuous wall courses.
    for y, height, depth, color in ((3.356, 0.219, 0.208, OAK), (foot - 0.167, 0.208, 0.197, CUT)):
        m.box((0, y, 0), (w + depth, height, d + depth), color)
    for s in BOTH:
        for u in BOTH:
            p = V(s * (w / 2 - 0.031), foot / 2, u * (d / 2 - 0.031))
            m.box(p + Y * 0.053, (0.226, foot - 0.106, 0.226), OAK)
            m.box(p * V(1, 0, 1) + Y * 0.237, (0.299, 0.416, 0.299), STONE)
            m.box(p * V(1, 0, 1) + Y * 0.481, (0.266, 0.098, 0.266), CUT)
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        width = w if angle % 180 == 0 else d
        if angle or bread:
            panel(wall, 0, 0.163, 0.058, width - 0.059, 0.298, 0.076, STONE)
            panel(wall, 0, 0.405, 0.047, width - 0.071, 0.204, 0.078, CUT)
        # The side gables use an attic light and two braced casement bays.
        if angle in (90, -90):
            rake(wall, [profile[0], profile[-1]], d / 2 - 0.044)
            porthole(wall, 0, foot + 0.843, 0.139, 0.464, far, angle == 90)
            for s in BOTH:
                brace(wall, (s * 2.219, foot - 0.163), (s * 1.097, foot + 1.396), z=0.016, width=0.153)
                sash(wall, s * 1.496, 4.824, 1.201, 1.414, paint, far, rows=2 if far else 3)
            panel(wall, 0, (foot + 3.35) / 2, 0.08, 0.151, foot - 3.35, 0.109, CUT)
        else:
            for j in (-1, 0, 1):
                sash(
                    wall,
                    j * w / 3,
                    4.795 if bread else 4.855,
                    1.184,
                    1.689,
                    TEAL if not bread or j == 0 else None,
                    far,
                    rows=2 if far else 3,
                )
            if bread:
                for s in BOTH:
                    panel(wall, s * 1.058, (foot + 3.37) / 2, 0.073, 0.168, foot - 3.37, 0.092, OAK)
                    brace(wall, (s * 1.11, 3.401), (s * 1.408, foot - 0.048), z=0.005, width=0.133)
        if angle == 0:
            if bread:
                shop_door(wall, -1.771, 0.205, TEAL, far, 0.993, 1.957)
                threshold(wall, -1.771, 1.281, 1.217086, 0.205)
                showcase(wall, 0.941, 0.209, 3.688, far, True)
                panel(wall, 0.941, 3.127, 0.704, 3.801, 0.158, 0.74, CUT)
                awning = Mesh()
                blind(
                    awning, 0.941, 3.746, 3.186, 0.878501 if far else 0.910172, "d87025", 9, 0.389, far, jamb=-0.11
                )
                wall.put(awning, Z * 0.68)
                trade_sign(wall, 3.075, 2.771, 1.063, True, far)
            else:
                passage(wall, w, 3.31, far)
                shop_door(wall, -1.514, 0.145, TEAL, far, 1, 1.896)
                threshold(wall, -1.514, 1.179, 1.043, 0.145)
                threshold(wall, 0.096, 1.670, 1.382, 0.173)
                threshold(wall, 1.701, 1.173, 1.493, 0.145)
                showcase(wall, 1.928, 0.064, 3.157, far)
                trade_sign(wall, -2.82, 2.291, 0.906, False, far)
                # The two shorter blinds have independent inner brackets below the head.
                for x, bottom in [(2.012, 2.111), (2.2575, 2.266)]:
                    panel(wall, x, (bottom + 2.824) / 2, 0.641, 0.098, 2.824 - bottom, 0.128, TEAL)
                for u, span, drop, proj in [(1.246, 1.76, 0.351, 1.344), (2.845, 1.403, 0.194, 1.094)]:
                    awning = Mesh()
                    blind(
                        awning,
                        u,
                        span,
                        2.898,
                        proj - 0.68,
                        RED,
                        5,
                        drop,
                        far,
                        "ce342f",
                        ends=(-1,) if u < 2 else (1,),
                        jamb=-0.11,
                    )
                    wall.put(awning, Z * 0.68)
                panel(wall, 0, 3.115, 0.364, w + 0.03, 0.499, 0.41, TEAL)
                panel(wall, 0, 3.308, 0.384, w + 0.08, 0.048, 0.137, GOLD)
                panel(wall, 0, 2.894, 0.399, w + 0.113, 0.072, 0.159, INK)
                panel(wall, 0.274, 2.42, 0.101, 0.325, 0.112, 0.156, OAK)
                t.lantern(wall, 0.173, 2.109, far)
        elif angle == 180:
            t.door(wall, 0, 0.172, 1.126, 2.301, paint, far)
            threshold(wall, 0, 1.439, 0.626 if bread else 0.6265, 0.172)
            for s in BOTH:
                sash(wall, s * w * 0.312, 1.83, 1.305, 1.271, paint, far)
                brace(wall, (s * (w / 2 - 0.214), 0.423), (s * w * 0.24, 1.107))
        elif bread and angle == 90:
            showcase(wall, -1.275, 0.227, 3.064, far, True)
            shop_door(wall, 1.261, 0.197, paint, far, 0.934, 1.928)
            threshold(wall, 1.261, 1.256, 0.858, 0.197)
        else:
            sash(wall, -0.526 if angle == 90 else 0.739, 1.817, 1.84, 1.409, paint, far)
            for s in BOTH:
                brace(wall, (s * (d / 2 - 0.123), 1.991), (s * 2.03, 3.329))
            if bread:
                box = Mesh()
                t.flowerbox(box, 0.739, 0.818, 1.662, far)
                wall.put(box, scale=(1, 1, 0.912))
            if not bread and angle == -90:
                lamp = Mesh()
                t.lantern(lamp, 0, 2.22, far)
                wall.put(lamp, V(-1.68, 0, 0.23632))
                panel(wall, -1.68, 2.451, 0.521, 0.089, 0.093, 0.561, IRON)
                panel(wall, 0.74, 0.918, 0.287, 2.045, 0.111, 0.303, CUT)
                for u in (-0.012, 1.483):
                    panel(wall, u, 0.721, 0.19, 0.138, 0.289, 0.217, OAK)
            else:
                porthole(wall, 2.116 if not bread else -1.748, 1.946, 0.123, 0.459, far)
        elevation(m, wall, angle, w / 2 if angle % 180 else d / 2)
    x = -0.3085 if bread else -1.391
    stack = 10.6034 if bread else 10.5364
    t.chimney(m, x, -0.35, 8.493, stack - 0.45, 0.731, far, True)
    return Mesh(ao=0.181).put(m, V(cx, 0, z))


def swallow(m, z):
    # Fold the wings at their long spar. The forked tail sits above the weathercock ball.
    body = V(0, 7.136, z)
    m.lathe(body, [(0.031, -0.144), (0.145, -0.057), (0.118, 0.127), (0.075, 0.203), (0, 0.278)], 7, GOLD, axis=Z)
    for s in BOTH:
        tip = V(s * 0.671, 7.626, z - 0.016)
        elbow = body + V(s * 0.323, 0.049, 0.032)
        root = body + V(s * 0.055, -0.023, 0.107)
        leading = body + V(s * 0.342, 0.325, 0.107)
        for pts in [
            [root, elbow, leading],
            [elbow, tip, leading],
            [body + X * s * 0.107, body + V(0.237 * s, -0.274, -0.221), body - Z * 0.078 - Y * 0.089],
        ]:
            m.face(pts, "ffd35f", Z)
            m.face(pts, "d99022", -Z)
    m.cylinder(V(0, 6.574, z), body, 0.038, OAK)
    m.lathe(V(0, 6.788, z), [(0, -0.148), (0.142, 0), (0, 0.148)], 8, GOLD)


def turret(m, z, far):
    center = 1.478
    reach = (2.909231 if far else 2.901832) - z - center
    wall = Mesh()
    wall.box((0, 4.478, 0), (2.198, 2.374, 1.93), LINEN)
    for s in BOTH:
        for j in BOTH:
            wall.box((s * 1.047, 4.479, j * 0.959), (0.182, 2.418, 0.172), OAK)
        side = Mesh()
        # Low louvres at the bell room between the clock and the roof.
        panel(side, 0.359, 4.926, 0.078, 0.633, 0.643, 0.114, DARK)
        for j in range(4):
            panel(side, 0.359, 4.732 + 0.124 * j, 0.122, 0.612, 0.067, 0.063, TEAL)
        elevation(wall, side, 90 * s, 1.099)
    for y, w, d, h, color in [
        (3.399, 2.373, 2.122, 0.181, OAK),
        (3.49, 2.433, 2.19, 0.081, CUT),
        (5.592, 2.348, 2.066, 0.203, TEAL),
        (5.689, 2.441, 2.149, 0.067, GOLD),
    ]:
        wall.box((0, y, 0), (w, h, d), color)
    panel(wall, 0, 3.753, 1.201, 2.379, 0.128, 0.424, OAK)
    panel(wall, 0, 3.827, 1.147, 2.313, 0.068, 0.387, HONEY)
    clock_face(wall, V(0, 4.679, 1.069), 0.797, 12, 5, TEAL, far)
    cap = V(0, 5.697, 0)
    cover = Mesh()
    cover.lathe(
        cap,
        [
            (reach * 0.989, 0),
            (reach, 0.058, GOLD),
            (reach, 0.102),
            (reach, 0.167),
            (reach * 0.747, 0.303),
            (reach * 0.754, 0.347),
            (reach * 0.467, 0.516),
            (reach * 0.471, 0.56),
            (0.173, 0.806),
            (0.113, 0.915),
        ],
        12,
        "166862",
    )
    wall.put(cover, scale=(1.173, 1, 1))
    wall.lathe(cap, [(0.205, 0.791), (0.208, 0.849), (0.119, 0.941), (0.065, 0.976)], 8, GOLD)
    m.put(wall, Z * center)
    swallow(m, center)


def standard(m, x, far):
    # Cut the pennant to a swallowtail with an exposed brass tip.
    for s in BOTH:
        q = [V(x, 3.277, 0.497), V(x + s * 0.209, 3.277, 0.497), V(x + s * 0.209, 1.67, 0.497), V(x, 1.901, 0.497)]
        m.face(q, TEAL, Z)
        m.face(q, INK, -Z)
    m.cylinder((x - 0.327, 3.234, 0.499), (x + 0.327, 3.234, 0.499), 0.046, CUT, 7)
    m.beam((x, 3.24, 0.005), (x, 3.24, 0.493), 0.084, 0.081, OAK)
    badge(m, x, 2.666, 0.536, 0.222, INK)
    if not far:
        for s in BOTH:
            m.plane(V(x + s * 0.178, 2.456, 0.525), 0.022, 1.462, GOLD)


def garland(m, x, s, far):
    tips = [V(x - i * 0.139 * s, 2.947 + 0.041 * cos(1.43 * i), 0.823) for i in range(6 if far else 8)]
    row = [
        V(x + s * (0.135 + 0.044 * sin(i * 2)), 2.911 - 0.131 * i, 0.878 + 0.011 * i)
        for i in range(5 if far else 7)
    ]
    m.beam(tips[0], (x, 3.107, 0.521), 0.062, 0.078, CUT, X)
    t.vine(m, list(reversed(tips)) + row, far, RED if s == 1 else "e85764")


def cottage_shop(far, hall):
    # The hall and the rose shop share a four-metre-deep timber frame.
    m = Mesh(ao=0.154)
    z = -0.101 if hall else -0.162
    w, d = 5.72, 4
    half = 2.800832 if hall else 2.800745
    if far:
        half = 2.647008 if hall else 2.646922
    peak = 5.542 if hall else 5.713
    profile = curve(half, 3.506 if hall else 3.278, peak, 9 if hall else 8, 1.017)
    tiles = palette("26756e" if hall else "b73c41")
    paint = TEAL if hall else "942742"
    plaster = "f1d69d" if hall else "f2ba98"
    foot = pitched(m, w, d, 6.34, profile, tiles, plaster, True, far)
    t.timber(m, w, foot - 0.1, d, far=far)
    for s in BOTH:
        side = Mesh()
        rake(side, profile, 1.959)
        for j in BOTH:
            brace(side, (j * 1.579, foot - 0.207), (j * 0.693, foot + (peak - foot) * 0.481), z=0.018)
        if hall:
            porthole(side, 0, foot + 0.584, 0.122, 0.391, far, False)
            window(side, -0.439, 1.774, 1.339, 1.382, paint, far)
            panel(side, 0, 0.897, 0.061, 3.841, 0.131, 0.078, CUT)
            if s == 1:
                # Frame the village notices and put a little cover above the board.
                panel(side, 1.06, 1.978, 0.109, 0.899, 1.278, 0.132, DARK)
                panel(side, 1.06, 2.622, 0.241, 1.079, 0.137, 0.291, CUT)
                for i in (-1, 1):
                    panel(side, 1.06 + 0.187 * i, 1.966 + 0.098 * i, 0.148, 0.311, 0.673, 0.074, LINEN)
                    stud(side, 1.06 + 0.187 * i, 2.217 + 0.098 * i, 0.166, 0.027)
                    if not far:
                        for j in range(3):
                            side.plane(
                                V(1.06 + 0.183 * i, 2.043 + 0.098 * i - j * 0.099, 0.167),
                                0.201 - 0.026 * j,
                                0.026,
                                HONEY,
                            )
            else:
                lamp = Mesh()
                t.lantern(lamp, 1.136, 2.039, far)
                side.put(lamp, scale=(1, 1, 0.719))
            for j in BOTH:
                brace(side, (j * 1.742, 0.393), (j * 0.449, 0.885), z=0.009)
        else:
            # Paired lights set beneath a round rose window.
            porthole(side, 0, foot + 0.567, 0.132, 0.433, far)
            for j in BOTH:
                window(side, j * 0.827, 1.772, 1.056, 1.254, None, far)
                brace(side, (j * 1.72, 0.39), (j * 0.326, 1.011), z=0.008)
            panel(side, 0, foot / 2, 0.103, 0.139, foot - 0.319, 0.108, OAK)
            if s == 1:
                t.vine(
                    side,
                    [V(0.038 * cos(i), 1.056 + 0.202 * i, 0.13) for i in range(6 if far else 9)],
                    far,
                    "ba2039",
                )
        elevation(m, side, s * 90, w / 2)
    front, back = Mesh(), Mesh()
    round_door(front, 0, 0.17, 1.259, 2.692, paint, far)
    threshold(front, 0, 1.491, 0.605, 0.17)
    t.lantern(front, 0.886, 2.159, far)
    for s in BOTH:
        x = s * 1.729
        light(front, x, 1.788, 0.099, 1.665, 1.554, "ffce80", 3, 2)
        panel(front, x, 2.596, 0.185, 1.819, 0.151, 0.21, OAK)
        panel(front, x, 0.601, 0.101, 1.696, 0.498, 0.149, paint)
        t.flowerbox(front, x, 0.869, 1.714, far, True, blooms=(RED, "ffbf21", "ffe5b5", "ef5558"))
        if hall:
            standard(front, s * 2.601, far)
            front.beam((s * 0.983, 2.593, 0.051), (s * 0.983, 3.388, 0.469), 0.147, 0.148, OAK, X)
        else:
            garland(front, s * 2.703, s, far)
    if hall:
        turret(m, z, far)
        for x in (-1.243, 1.243):
            window(back, x, 1.869, 1.446, 1.504, paint, far)
            brace(back, (x * 2.083, 0.417), (x * 0.599, 1.007))
        panel(back, 0, 1.886, 0.071, 0.181, 3.077, 0.124, OAK)
        badge(back, 0, 2.495, 0.117, 0.2, paint)
    else:
        blind(front, 0, 5.652, 3.159, 1.124745, RED, 13, 0.478, far)
        t.door(back, 1.807, 0.162, 1.062, 2.26, paint, far)
        threshold(back, 1.807, 1.32, 0.493, 0.162)
        window(back, -0.932, 1.891, 1.989, 1.207, paint, far)
        t.flowerbox(back, -0.932, 1.06, 1.971, True, blooms=("c62946", "f5894e", "fff4ce"))
        panel(back, 0.704, 1.764, 0.075, 0.177, 2.909, 0.112, CUT)
    elevation(m, front, 0, 2)
    elevation(m, back, 180, 2)
    t.chimney(m, -1.97, -0.491, 4.893, 6.563 if hall else 6.393, 0.614, far)
    return Mesh(ao=0.154).put(m, z * Z)


def felt_hat(m, at, index, far, sign=False):
    """A rolled brim, grosgrain band and a feather for the tall shop-window hats."""
    color, band = [
        ("b42742", GOLD),
        (TEAL, "fff1ce"),
        ("3f3044", RED),
        ("d9672b", "9b2c41"),
        ("edab34", "a31e39"),
    ][index]
    n = (10 if far else 16) if sign else (6 if far else 9)
    h = (0.296, 0.483, 0.589, 0.367, 0.447)[index]
    brim = 0.47 if sign else 0.315
    r = brim * (0.68 if sign else 0.617)
    size = r * (1.076 if index == 2 else 0.826)
    m.lathe(
        at,
        [
            (brim, 0),
            (brim, 0.059),
            (r, 0.064),
            (r, 0.079, band),
            (r, 0.147, band),
            (r, 0.157),
            (size, h * 0.891),
            (size * 0.782, h),
        ],
        n,
        color,
    )
    if not far and index in (1, 3):
        p = at + V(r * 0.815, 0.123, r * 0.53)
        q = p + V(0.118, 0.447, 0.039)
        for s in BOTH:
            mid = (p + q) / 2 + V(0.071 * s, -0.051 * s, 0.018)
            for side in BOTH:
                m.face([p, mid, q], LINEN if s > 0 else GOLD, side * Z)
        disc(m, p[0], p[1], p[2] + 0.044, 0.053, GOLD, 6, 0.068)


def roundel(m, far):
    center = V(0, 4.255, 0.154)
    disc(m, 0, center[1], 0.154, 0.871, OAK, 20, 0.178)
    disc(m, 0, center[1], 0.184, 0.777, "ffca67", 20, 0.061)
    for j in range(8):
        r = rot(45 * j, Z)
        m.box(center + r @ (X * 0.484) + Z * 0.072, (0.574, 0.063, 0.065), OAK, R=r, skip="z")
        if not far:
            x, y, z = center + r @ (X * 0.821)
            stud(m, x, y, z + 0.022, 0.037)
    disc(m, 0, center[1], 0.284, 0.247, "942443", 12, 0.116)
    for j in range(4):
        r = rot(90 * j, Z)
        m.face(
            [
                center + Z * 0.155 + r @ p
                for p in (V(-0.066, 0.066, 0), V(0, 0.218, 0), V(0.066, 0.066, 0), V(0, 0, 0))
            ],
            GOLD,
            Z,
        )


def shingles():
    # The scalloped butt is drawn on the actual tile. No second surface on the roof.
    ink = Paint(160, 144)
    ink.fill((18, 8, 154, 140), "f6f2ef")
    ink.oval((21, 41, 151, 137), "d5c6bf")
    ink.oval((21, 31, 151, 128), "fffcf6")
    ink.fill((20, 13, 152, 82), "ffffff")
    return ink


def milliner(far):
    paint = "9f2043"
    center = V(0.340456, 0, -0.605)
    peak = (6.610344 if far else 6.606216) - 0.124
    profile = curve(2.889088, 3.197, peak, 10, 1.888)
    shell = Mesh()
    w, d = 5.32, 4.04
    foot = pitched(
        shell,
        w,
        d,
        4.6,
        profile,
        palette("993044"),
        "8ccbb4",
        far=far,
        tile_uv=None if far else uvbox(22, 19, 128, 116),
    )
    t.timber(shell, w, foot - 0.082, d, far=far)
    # The plinth and posts carry the old back line. Recess the service wall into it.
    shell.box((0, 0.11, -2.113), (5.399, 0.154, 0.316), STONE)
    for a, b in [(-2.697, -2.055), (-0.667, 2.697)]:
        shell.box((-(a + b) / 2, 0.319, -2.109), (b - a, 0.321, 0.306), STONE)
    for s in BOTH:
        shell.box((s * 2.61, foot / 2, -2.112), (0.197, foot - 0.211, 0.287), OAK)
        shell.box((s * 2.61, 0.34, -2.123), (0.261, 0.327, 0.312), CUT)
    for s in BOTH:
        wall = Mesh()
        rake(wall, profile, w / 2 - 0.025)
        if s == 1:
            roundel(wall, far)
            round_door(wall, 0, 0.181, 1.223, 2.661, paint, far)
            threshold(wall, 0, 1.364, 0.556, 0.181)
            panel(wall, 0, 5.528, 0.067, 0.14, 1.605, 0.092, OAK)
        else:
            window(wall, 0, 4.218, 1.009, 0.971, TEAL, far)
            t.door(wall, -1.361, 0.196, 1.114, 2.376, TEAL, far)
            threshold(wall, -1.361, 1.393, 0.271, 0.196)
            sash(wall, 1.263, 1.776, 1.383, 1.394, paint, far)
            panel(wall, 0, 1.727, 0.062, 0.134, 2.739, 0.116, OAK)
        for j in BOTH:
            brace(wall, (j * 2.169, foot - 0.145), (j * 1.049, foot + 1.295), z=0.012)
            panel(wall, j * 1.019, foot + 0.721, 0.069, 0.144, 1.656, 0.102, OAK)
        elevation(shell, wall, 0 if s == 1 else 180, d / 2)
        cheek = Mesh()
        for j in BOTH:
            sash(cheek, j * 0.924, 1.808, 1.155, 1.393, None, far)
            brace(cheek, (j * 1.776, 0.394), (j * 0.273, 1.029), z=0.009)
        panel(cheek, 0, 1.711, 0.073, 0.142, 2.718, 0.101, OAK)
        elevation(shell, cheek, s * 90, w / 2)
    for s in BOTH:
        shop = Mesh()
        panel(shop, 0, 1.821, 0.103, 1.671, 1.959, 0.134, DARK)
        shop.plane(V(0, 1.831, 0.132), 1.503, 1.781, ["eeaa60"] * 2 + ["ffe39f"] * 2)
        panel(shop, 0, 0.503, 0.604, 1.709, 0.784, 0.652, OAK)
        panel(shop, 0, 0.505, 0.636, 1.541, 0.587, 0.144, TEAL)
        panel(shop, 0, 0.506, 0.654, 1.422, 0.444, 0.071, INK)
        panel(shop, 0, 0.507, 0.675, 1.321, 0.344, 0.092, TEAL)
        badge(shop, 0, 0.511, 0.714, 0.151, paint)
        panel(shop, 0, 0.906, 0.796, 1.854, 0.15, 0.842, "dbc193")
        for j in BOTH:
            panel(shop, j * 0.807, 1.912, 0.663, 0.095, 1.911, 0.741, TEAL)
            x = j * 0.371
            y = 1.271 + 0.139 * (j == 1)
            shop.cylinder((x, 0.987, 0.441), (x, y + 0.003, 0.441), 0.038, CUT, 6, caps=False)
            shop.cylinder((x, 0.974, 0.441), (x, 1.053, 0.441), 0.126, HONEY, 6, caps=(False, True))
            felt_hat(shop, V(x, y, 0.441), (s + 1) + (j == 1), far)
        panel(shop, 0, 2.811, 0.691, 1.748, 0.153, 0.734, CUT)
        cloth = Mesh()
        blind(cloth, 0, 1.705, 2.841, 0.524, paint, 7, 0.327, far, ends=(1,) if s == -1 else BOTH, inset=0.058)
        shop.put(cloth, Z * 0.657)
        shell.put(shop, V(s * 1.674, 0, d / 2))
    result = MovingBuilding("Swing", ao=0.148, paint=None if far else shingles())
    result.put(shell, center)
    pivot = V(-2.759544, 2.95, 2.435)
    elbow = V(-2.757, 2.95, 1.539)
    result.beam((-2.184, 2.95, 1.539), elbow, 0.085, 0.085, OAK)
    result.beam(elbow, pivot + Z * 0.051, 0.068, 0.068, CUT)
    result.beam((-2.269, 2.603, 1.483), elbow, 0.072, 0.077, OAK)
    result.cylinder(pivot, pivot + 0.096 * Z, 0.073, GOLD, 8)
    result.joint(
        len(result.faces),
        "Swing",
        pivot,
        [(3.3069396 * i / 48, 0, 0, 4.411775 * sin(tau * i / 48)) for i in range(49)],
    )
    result.cylinder(pivot - Y * 0.191, pivot, 0.024, IRON, 6, caps=False)
    felt_hat(result, pivot - 0.596 * Y, 4, far, True)
    return result


MODELS = {
    "tw-pottery-shop": lambda far: tall(far),
    "tw-corner-bakery": lambda far: tall(far, True),
    "tw-clock-tower-town-hall": lambda far: cottage_shop(far, True),
    "tw-rose-awning-shop": lambda far: cottage_shop(far, False),
    "tw-milliners-hat-shop": milliner,
}


def build(key, state):
    return MODELS[key](state == "distant")

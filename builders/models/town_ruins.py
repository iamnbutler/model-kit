"""Partial collapses with wall thickness, open lights and freely visible rooms.

The four runs go clockwise from the left front corner. Interior points
measure a fraction of that run and a standing height in metres.
"""

from itertools import pairwise
from math import cos, pi, sin
from random import Random

import numpy as np
import town_finish as finish
import town_parts as parts
import town_square as square
import town_trades as trades
from mesh import Mesh, V, X, Y, Z, mix, rgb, rot, tint, unit
from shapely import Polygon, box, constrained_delaunay_triangles, orient_polygons
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    OAK,
    STONE,
    TEAL,
    disc,
    panel,
)
from town_patina import (
    CLINKER,
    SLATS,
    clinker,
    crack,
    glass,
    missing_render,
    moss,
    scramble,
    tuft,
    wash,
)

PROFILES = {
    "post-office": (
        [3.17, 0.774, 1.211, 3.17],
        [(0.23, 4.08), (0.49, 5.36), (0.662, 4.13), (0.713, 2.3), (0.812, 0.694)],
        [(0.21, 1.504), (0.483, 0.567), (0.851, 0.731)],
        [(0.31, 2.145), (0.5, 1.48), (0.72, 3.46)],
        [(0.36, 2.859), (0.541, 3.27)],
    ),
    "grocery": (
        [5.468, 0.552, 2.997, 5.49],
        [(0.292, 5.197), (0.378, 3.045), (0.475, 2.506), (0.517, 0.994), (0.848, 0.523)],
        [(0.24, 1.24), (0.54, 0.725), (0.622, 2.147)],
        [(0.203, 3.671), (0.335, 3.955), (0.684, 4.184), (0.844, 5.49)],
        [(0.32, 6.21), (0.51, 7.23), (0.78, 5.979)],
    ),
    "engine-shed": (
        [4.67, 3.081, 0.817, 4.657],
        [(0.23, 5.303), (0.52, 6.006), (0.741, 5.478), (0.934, 4.406)],
        [(0.117, 2.655), (0.216, 1.338), (0.35, 0.832), (0.655, 1.48), (0.855, 0.704)],
        [(0.256, 1.592), (0.424, 1.178), (0.617, 2.701), (0.756, 3.8)],
        [(0.143, 4.78), (0.281, 2.357), (0.499, 3.21), (0.719, 4.793)],
    ),
    "garden-bungalow": (
        [0.829, 3.367, 3.42, 1.799],
        [(0.171, 0.416), (0.252, 1.41), (0.427, 1.016), (0.544, 2.879), (0.863, 3.38)],
        [(0.267, 3.428), (0.522, 2.23), (0.763, 3.277)],
        [(0.339, 3.43), (0.539, 2.876), (0.638, 3.257), (0.774, 1.556)],
        [(0.271, 1.175), (0.478, 0.778), (0.81, 1.054)],
    ),
    "signal-box": (
        [4.578, 1.12, 2.421, 4.243],
        [(0.288, 4.143), (0.452, 3.384), (0.508, 2.893), (0.711, 0.787)],
        [(0.29, 0.717), (0.667, 1.647)],
        [(0.165, 2.819), (0.52, 1.646), (0.631, 2.761), (0.792, 3.909)],
        [(0.329, 4.263), (0.622, 3.326)],
    ),
    "bookshop": (
        [3.97, 3.189, 5.548, 1.518],
        [(0.222, 3.548), (0.516, 2.981), (0.719, 1.324), (0.889, 1.751)],
        [(0.201, 4.516), (0.42, 4.127), (0.601, 4.716), (0.837, 5.53)],
        [(0.334, 6.971), (0.441, 4.007), (0.624, 2.534), (0.758, 1.083)],
        [(0.212, 1.249), (0.545, 0.742), (0.76, 2.142), (0.874, 3.773)],
    ),
    "florist": (
        [0.558, 3.318, 3.32, 1.858],
        [(0.308, 0.659), (0.412, 1.068), (0.615, 2.69), (0.786, 3.579)],
        [(0.198, 2.112), (0.363, 3.35), (0.883, 3.335)],
        [(0.225, 4.032), (0.451, 3.614), (0.596, 2.366), (0.78, 1.873)],
        [(0.268, 1.399), (0.571, 0.887), (0.768, 0.483)],
    ),
    "apartments": (
        [8.447, 1.13, 5.53, 8.486],
        [(0.191, 8.536), (0.293, 6.092), (0.401, 5.689), (0.49, 3.41), (0.726, 1.05)],
        [(0.239, 0.719), (0.381, 2.616), (0.689, 2.302), (0.829, 3.782)],
        [(0.221, 6.201), (0.401, 7.435), (0.611, 5.893), (0.747, 7.496)],
        [(0.253, 8.361), (0.446, 7.042), (0.571, 8.511)],
    ),
    "villa": (
        [6.141, 1.61, 3.529, 5.619],
        [(0.298, 6.137), (0.449, 4.949), (0.58, 3.995), (0.728, 1.724)],
        [(0.122, 1.952), (0.243, 0.908), (0.532, 0.63), (0.744, 2.758)],
        [(0.323, 2.425), (0.5, 3.828), (0.839, 4.926)],
        [(0.214, 5.881), (0.622, 5.4), (0.797, 6.103)],
    ),
    "wheelwright": (
        [3.653, 2.549, 0.859, 3.128],
        [(0.255, 3.422), (0.426, 3.634), (0.521, 3.077), (0.763, 1.797)],
        [(0.132, 1.824), (0.582, 0.551), (0.794, 1.11)],
        [(0.195, 0.73), (0.455, 2.309), (0.697, 1.716), (0.843, 3.332)],
        [(0.365, 3.656), (0.69, 2.897), (0.842, 3.557)],
    ),
}


class Wall:
    thickness = 0.254

    def __init__(self, b, key, j, rng):
        self.w = b.w if j % 2 == 0 else b.d
        self.half = self.w / 2
        self.h = b.h
        self.at = (b.d if j % 2 == 0 else b.w) / 2
        self.m = Mesh()
        self.rng = rng
        self.material = b.wall_color
        corners, *runs = PROFILES[key]
        self.left, self.right = corners[j], corners[(j + 1) % 4]
        axis = [(0, self.left), *runs[j], (1, self.right)]
        self.edge = axis
        points = [(-self.half, 0.255), (self.half, 0.255)]
        top = [(-self.half, self.left)]
        for (a, u), (d, v) in pairwise(axis):
            steps = max(1, round((d - a) * self.w / 0.327))
            for k in range(steps):
                t = a + (d - a) * k / steps
                x = (t - 0.5) * self.w
                if k > 0 or a > 0:
                    y = max(0.394, u + (v - u) * k / steps + rng.uniform(-0.146, 0.146))
                    top.append((x + 0.008, y))
                top.append((x + self.w * (d - a) / steps - 0.025, top[-1][1] + rng.uniform(-0.042, 0.033)))
        top[-1] = (self.half, self.right)
        top = [
            top[0],
            (-self.half + 0.273, self.left),
            *[p for p in top[1:-1] if abs(p[0]) < self.half - 0.298],
            (self.half - 0.273, self.right),
            top[-1],
        ]
        self.top = top
        self.hull = Polygon([*points, *reversed(top)])
        self.shapes = []

    def position(self, t):
        return (t - 0.5) * self.w

    def level(self, x):
        return float(np.interp(x, *np.array(self.top).T))

    def light(self, x, w, y, h, r=0, glazing=True):
        bottom = y
        crown = y + h
        if bottom < 0.35:
            bottom = 0.109
        spring = crown - r
        outline = [(x - w / 2, bottom), (x + w / 2, bottom)]
        if r:
            outline += [(x + w / 2 * cos(i * pi / 10), spring + r * sin(i * pi / 10)) for i in range(11)]
        else:
            outline += [(x + w / 2, crown), (x - w / 2, crown)]
        opening = Polygon(outline)
        if self.hull.intersection(opening).area < 0.109:
            return
        self.shapes.append((x, w, y, h, r, glazing))
        self.hull = self.hull - opening

    def walls(self):
        # Miter the two exposed faces at each joint. The open returns around
        # blasted-out windows follow the same cut as the plaster.
        m = self.m
        rng = self.rng
        thick = self.thickness

        def front(x, y):
            return V(x, y, 0)

        def rear(x, y):
            return V(min(self.half - thick, max(-self.half + thick, x)), y, -thick)

        parts0 = [self.hull] if self.hull.geom_type == "Polygon" else list(self.hull.geoms)
        self.pieces = []
        for piece in parts0:
            if (
                piece.area < 0.018
                or piece.bounds[1] > 0.259
                and min(abs(piece.bounds[0] + self.half), abs(piece.bounds[2] - self.half)) > 0.001
            ):
                continue
            self.pieces.append(piece)
            outer = orient_polygons(piece)
            for a, side, colour in ((front, Z, self.material), (rear, -Z, tint(self.material, 0.732))):
                # Clip the inner plaster to the inside corners before triangulation.
                region = (
                    outer
                    if a == front
                    else outer.intersection(box(-self.half + thick, 0.248, self.half - thick, 16))
                )
                for tri in constrained_delaunay_triangles(region).geoms:
                    p = [a(x, y) for x, y in list(tri.exterior.coords)[:3]]
                    if tri.area > 1e-8:
                        m.face(p, colour, side)
            for path in (outer.exterior, *outer.interiors):
                for (x, y), (u, v) in pairwise(path.coords):
                    if abs(x - u) < 0.00001 and abs(x) > self.half - 0.0001:
                        continue
                    if max(y, v) < 0.26:
                        continue
                    normal = V(v - y, x - u, 0)
                    col = rng.choice(CLINKER) if normal[1] > 0.001 else "856043"
                    p = [front(x, y), front(u, v), rear(u, v), rear(x, y)]
                    if np.allclose(p[2], p[3]):
                        m.face(p[:3], col, normal)
                    else:
                        finish.fold(m, p, col, normal)
        self.frames()

    def frames(self):
        m = self.m
        for x, w, y, h, r, window in self.shapes:
            # A surviving jamb can finish at a jagged edge, independently
            # of its partner across the void.
            a, b = x - w * 0.5, x + w * 0.5
            standing = lambda u: self.level(min(self.half, max(-self.half, u)))
            spring = y + h - r
            end = min(standing(a), standing(b))
            top = standing(x)
            if y > 0.4 and max(standing(a), standing(b)) > y + 0.02:
                panel(m, x, y - 0.028, 0.113, w + 0.226, 0.117, 0.407, CUT)
            for k in BOTH:
                u = x + k * (w / 2 + 0.043)
                v = min(standing(u) + 0.083, spring + 0.08)
                if v > y + 0.11:
                    m.box((u, (y + v) / 2, -0.071), (0.134, v - y, 0.327), OAK)
            if end > spring and top > y + h - 0.09:
                if r:
                    for i in range(10):

                        def arc(k, d, x=x, w=w, spring=spring, r=r):
                            angle = k * pi / 10
                            return V(x + (w / 2 + d) * cos(angle), spring + (r + d) * sin(angle), 0.11)

                        p = [arc(i, -0.026), arc(i + 0.993, -0.026), arc(i + 0.993, 0.132), arc(i, 0.132)]
                        c = tint(CUT, (0.963, 1.129, 0.926, 1.013)[i % 4])
                        m.face(p, c, Z)
                        m.face([q - 0.411 * Z for q in p], tint(c, 0.877), -Z)
                        for j in (0, 2):
                            u, v = p[j], p[j + 1]
                            m.face(
                                [u, v, v - Z * 0.411, u - Z * 0.411],
                                c,
                                (1 if j else -1) * (u + v - V(2 * x, 2 * spring, 0.22)),
                            )
                        for j in (1, 3):
                            u, v = p[j], p[(j + 1) % 4]
                            m.face(
                                [u, v, v - Z * 0.411, u - Z * 0.411],
                                tint(c, 0.69),
                                V((u - v)[1], (v - u)[0], 0),
                            )
                else:
                    panel(m, x, spring + 0.039, 0.139, w + 0.282, 0.162, 0.427, OAK)
            if not window:
                continue
            if end > spring and top > spring:
                if self.rng.random() < 0.62:
                    m.box((x, y + (spring - y) / 2, -0.04), (0.062, spring - y, 0.116), CUT)
                m.box((x, y + 0.613 * (spring - y), -0.05), (w + 0.015, 0.081, 0.109), OAK)
                v = y + 0.019
                u = min(w * 0.45, 0.374)
                m.face(
                    [V(a + 0.014, v, -0.083), V(a + u, v, -0.083), V(a + 0.041, v + h * 0.26, -0.083)],
                    "699694",
                    Z,
                )
                m.face(
                    [V(a + 0.014, v, -0.083), V(a + u, v, -0.083), V(a + 0.041, v + h * 0.26, -0.083)],
                    "43585b",
                    -Z,
                )
            elif end > y + 0.318:
                m.beam((a, y + 0.325, -0.049), (a + w * 0.578, y + 0.527, -0.049), 0.101, 0.084, OAK, Z)


def rack(m, w, d, y, hand, rng, base):
    """Splintered floor planks project past the surviving joists."""
    u = hand * (w / 2 - 0.287)
    pitch = (d - 0.461) / 7
    for i in range(7):
        z = pitch * (i - 3)
        span = w * (0.291 + 0.301 * i / 7) + rng.uniform(-0.322, 0.56)
        m.box((u - hand * span / 2, y - 0.189, z), (span, 0.208, 0.174), OAK)
        if i == 2:
            m.box((u - hand * span * 0.487, y - 0.236, z), (0.227, 0.28, 0.217), CUT)
        for k in BOTH:
            length = span + rng.uniform(-0.252, 0.193)
            m.box(
                (u - hand * length / 2, y - 0.057, z + k * pitch * 0.25),
                (length, 0.114, pitch * 0.495),
                rng.choice(SLATS),
            )
    # A beam across the broken end bearing on the rear and front posts.
    x = u - hand * w * 0.261
    m.box((x, y - 0.376, 0), (0.237, 0.247, d - 0.25), CUT)
    for k in BOTH:
        m.box((x, (y - 0.409 + base) / 2, k * (d / 2 - 0.364)), (0.21, y - 0.409 - base, 0.207), OAK)


def room(m, b, key, hand, rng):
    # Dark flagstones sit just proud of the base course.
    finish.ashlar(m, b.w + 0.127, b.d + 0.127, 0.28, 0.14)
    x0 = b.w * 0.5 - 0.234
    z0 = b.d * 0.5 - 0.239
    for i in range(10):
        z = z0 * ((i + 0.5) * 0.2 - 1)
        m.box(
            (0, 0.305, z), (x0 * 2, 0.073, 0.198 * z0), rng.choice(("76665b", "816754", "867160", "977c67"))
        )
    upper = {
        "grocery": [3.016],
        "bookshop": [3.044],
        "apartments": [2.917, 5.702],
        "villa": [3.417],
        "signal-box": [2.923],
    }
    base = 0.267
    for y in upper.get(key, []):
        rack(m, b.w, b.d, y, hand, rng, base)
        base = y - 0.017
    if key == "engine-shed":
        for k in BOTH:
            m.box((k * 0.743, 0.411, 0.029), (0.111, 0.079, b.d - 0.126), IRON)
        for j in range(16):
            m.box((0, 0.357, z0 * ((j + 0.5) / 8 - 1)), (2.303, 0.063, 0.172), CUT)
    # A small pile, with the ends of several joists among whole and half bricks.
    for i in range(2):
        x, z = hand * x0 * rng.uniform(-0.676, 0.753), z0 * rng.uniform(-0.73, 0.671)
        for j in range(8):
            angle = j * 2.399
            a = rot(rng.uniform(0, 180))
            h = rng.uniform(0.083, 0.217)
            f = 0.319 + 0.041 * j
            m.box(
                (x + f * sin(angle), 0.335 + h / 2, z + f * cos(angle)),
                (rng.uniform(0.206, 0.418), h, rng.uniform(0.14, 0.325)),
                rng.choice(CLINKER),
                R=a @ rot((-1) ** j * (j + 2), X),
            )
        m.box(
            (x, 0.41, z), (1.28, 0.153, 0.239), rng.choice(SLATS), R=rot(rng.uniform(-69, 68)) @ rot(5, Z)
        )
    if key not in ("signal-box", "apartments"):
        m.beam((hand * x0, 0.943, -z0 * 0.813), (hand * x0 * 0.169, 0.391, -0.28), 0.16, 0.193, CUT, Y)


def remnant(a, edge, span, slope, run, tiles, rng):
    """Torn end of the original roof with the timber visible below it.
    Draw in wall coordinates, with the intact end at the high corner.
    """
    m = a.m
    start = edge * (a.half + 0.264)
    width = abs(run)
    n = max(4, round(width / 0.547))
    rows = max(4, round(span / 0.417))

    def p(i, j):
        t = j / rows
        u = i / n
        x = start - edge * width * u
        y = a.h + 0.047 + t * slope - 0.161 * t * (1 - t) - 0.083 * u - 0.088 * u * u
        return V(x, y, 0.308 - (span + 0.308) * t)

    for i in range(n + 1):
        stop = rows if i < n - 1 else rows - 1
        f = p(i, 0) - Y * 0.147
        q = p(i, stop) - Y * 0.218
        m.beam(f, q, 0.167, 0.166, CUT if i in (0, n - 2) else OAK, X)
        if i == n:
            continue
        for j in range(rows):
            if (i == n - 1 and j not in (2, 3)) or (i == n - 2 and j == 3) or (i + j) % 13 == 7:
                continue
            t = [p(i, j), p(i + 1, j), p(i + 1, j + 1) - Y * 0.058, p(i, j + 1) - Y * 0.058]
            finish.shingle(m, t, finish.glaze(tiles), i, j, 1)
            for k in (0, 1, 3):
                u, v = t[k], t[(k + 1) % 4]
                norm = Z if k == 0 else X * edge * (1 if k == 3 else -1)
                m.face([u, v, v - Y * 0.091, u - Y * 0.091], tint(tiles, 0.614), norm)
            finish.fold(m, [u - Y * 0.091 for u in t], OAK, -Y)
    # A partly seated ridge, a cross piece and the broken end of the beam.
    u = p(0, rows) - Y * 0.203
    v = p(n - 1, rows) - Y * 0.223
    m.beam(u, v, 0.243, 0.253, CUT, Y)
    m.beam(p(0, 0) - Y * 0.179, p(n, 0) - Y * 0.124, 0.157, 0.164, OAK, Y)
    m.box((v[0], (v[1] + 0.321) / 2, v[2]), (0.204, v[1] - 0.301, 0.224), OAK)
    m.beam(v - Y * 1.109, v + edge * X * 0.859, 0.138, 0.149, CUT, Z)
    m.beam(v - Y * 1.23, v + Z * 0.958 - Y * 0.612, 0.108, 0.146, OAK, X)
    # The far rafter sits in a surviving principal truss.
    root = mix(p(0, 0), p(1, 0), 0.473) - Y * 0.223 - Z * 0.334
    m.beam(root, u, 0.232, 0.181, CUT, X)
    heel = V(root[0], root[1], v[2])
    m.beam(root, heel, 0.193, 0.208, OAK, X)
    m.beam(heel, u, 0.157, 0.147, OAK, X)
    m.beam(heel, heel + Z * 0.516 + Y * 0.462, 0.141, 0.145, CUT, X)
    post = mix(p(n, 0), p(n, rows), 0.078)
    m.beam(post - Y * 0.21, V(post[0], 0.309, -0.158), 0.185, 0.201, OAK, Z)
    m.beam(post - Y * 1.085, mix(post, q, 0.294), 0.126, 0.145, CUT, X)
    moss(m, p(1, 2), 0.142, 14, unit(Y + Z * 0.558))


def entrance(a, x, w, y, h, c, angle=43):
    """One warped door leaf hangs from the original west jamb."""
    q = Mesh()
    n = max(3, round(w / 0.241))
    for i in range(n):
        height = h * (0.967 + rnd(i))
        q.box(
            (w * (i + 0.5) / n, height / 2, 0),
            (w / n - 0.013, height, 0.092),
            tint(c, (0.826, 1.07, 1.02)[i % 3]),
        )
    for v in (0.28, h - 0.341):
        q.box((w * 0.47, v, 0.071), (w * 0.898, 0.119, 0.081), OAK)
        q.box((w * 0.187, v, 0.127), (w * 0.367, 0.078, 0.057), IRON)
    q.beam((0.085, 0.324, -0.068), (w - 0.134, h - 0.34, -0.068), 0.082, 0.118, CUT, Z)
    disc(q, w - 0.158, 1.024, 0.112, 0.069, GOLD, 6, 0.095)
    a.put(q, V(x, y, 0.051), rot(-angle))


def rnd(i):
    return (0, 0.052, -0.081, 0.067, -0.144)[i % 5]


def fracture(a, rng):
    """The mortar course shows through in the broken ends of the wall.
    Support riven plaster on a few courses of red core brick."""
    m = a.m
    for i, ((x, y), (u, v)) in enumerate(pairwise(a.top)):
        width = u - x
        if width < 0.18 or max(y, v) < 0.663 or (i + 1) % 5 == 0:
            continue
        if not any(
            p.intersection(box(x + 0.019, min(y, v) - 0.072, u - 0.018, max(y, v) + 0.009)).area
            > width * 0.047
            for p in a.pieces
        ):
            continue
        if i % 3:
            # A few half bricks remain proud of the ragged bed joint.
            z = 0.127 + rng.uniform(-0.004, 0.004)
            h = rng.uniform(0.082, 0.152)
            m.box(
                ((x + u) / 2, (y + v) * 0.5 + 0.013, -z),
                (width * 0.811, h, 0.321),
                rng.choice(CLINKER),
                R=rot(rng.uniform(-7, 6), Z),
            )
        elif i % 2:
            moss(m, V((x + u) / 2, max(y, v), -0.11), 0.117, i)
        x0 = 0.49 * x + 0.51 * u
        top = 0.47 * y + 0.53 * v
        h = rng.uniform(0.18, 0.713)
        patch = Polygon(
            [
                (x + 0.012, y - 0.012),
                (u - 0.017, v - 0.027),
                (u - 0.073, v - 0.095),
                (x0 + 0.017, top - h),
                (x + 0.014, y - 0.221),
            ]
        )
        if not patch.is_valid:
            continue
        for face in a.pieces:
            fall = face.intersection(patch)
            if fall.area < 0.018:
                continue
            for tri in constrained_delaunay_triangles(fall).geoms:
                if tri.area < 1e-8:
                    continue
                pts = [V(px, py, 0.008) for px, py in list(tri.exterior.coords)[:3]]
                m.face(pts, tint(a.material, 0.674), Z)
                m.face([p - Z * (0.016 + a.thickness) for p in pts], "815144", -Z)
    for k in BOTH:
        x = a.half * k
        u = x - k * 0.48
        target = a.level(u)
        if target > 2.439:
            m.beam(
                (x - k * 0.09, target - 0.905, -0.292),
                (x - k * 0.708, target - 0.077, -0.296),
                0.128,
                0.15,
                CUT,
                Z,
            )
        if target > 0.975:
            v = rng.uniform(0.331, 0.811)
            m.beam((x - k * 0.109, 0.411, -0.301), (x - k * 0.644, 0.411 + v, -0.31), 0.12, 0.099, OAK, Z)


def wreckage(m, b, hand, rng, key):
    """Scatter around the foot of the breach and rest the largest beams
    between two physical supports. Leave a route through the main doors."""
    a, b0 = b.w / 2 - 0.271, b.d / 2 - 0.277
    for s in BOTH:
        x = -hand * a * (0.592 if s == 1 else 0.69)
        z = b0 * (0.673 if s == 1 else -0.628)
        origin = V(x, 0.323, z)
        for j in range(5):
            r = 0.481 - 0.048 * j
            angle = j * 2.412
            p = origin + V(0.376 * cos(angle), 0.005, 0.443 * sin(angle))
            colour = rng.choice(("95674d", "93634a", "806553", "a46347", "9d8769"))
            q = Mesh()
            q.lathe(V(0, 0, 0), [(r, -0.021), (r * 0.851, r * 0.612), (r * 0.429, r * 0.883)], 5, colour)
            m.put(q, p, rot(43 * j), (1, 1, 0.813))
        for j in range(8):
            angle = j * 2.388
            q = origin + V(0.578 * cos(angle), 0.163 + 0.107 * (j % 2), 0.368 * sin(angle))
            m.box(q, (0.403, 0.143, 0.226), rng.choice(CLINKER), R=rot(j * 54) @ rot(-26 + j * 8, X))
        for j in range(2):
            length = min(a, 1.482) + 0.198 * j
            pos = origin + Y * (0.267 + j * 0.058)
            m.box(pos, (length, 0.116, 0.227), rng.choice(SLATS), R=rot(23 + j * 61) @ rot(16, Z))
        tuft(m, rng, V(-hand * a * 0.827, 0.328, z * 0.62), 0.732, 8)
    # Fallen tie with broken rafters, still fixed at its good end.
    x = -hand * a * 0.512
    u = V(hand * (a + 0.159), max(1.233, min(b.h - 0.271, 2.243)), -b0 * 0.857)
    v = V(x, 0.445, -b0 * 0.326)
    m.beam(u, v, 0.21, 0.239, OAK, Y)
    bearing = u - X * hand * 0.215
    m.box((bearing[0], (bearing[1] + 0.311) / 2, bearing[2]), (0.225, bearing[1] - 0.251, 0.211), CUT)
    m.beam(mix(u, v, 0.322), mix(u, v, 0.322) + V(0.591 * hand, 0.316, 0.982), 0.169, 0.138, CUT, X)
    m.beam(mix(u, v, 0.663), mix(u, v, 0.663) + V(-0.618 * hand, -0.576, 1.633), 0.171, 0.157, CUT, X)
    if key not in ("signal-box", "engine-shed", "apartments"):
        # A section of tiles snagged on the timber, on the ground end.
        along = unit(v - u)
        for j in range(3):
            pos = mix(u, v, 0.533 + j * 0.106) + Y * 0.193
            wide = 0.872 - 0.115 * j
            p = [
                pos + Z * wide,
                pos - Z * 0.348,
                pos - Z * 0.348 - along * 0.331 - Y * 0.041,
                pos + Z * wide - along * 0.331 - Y * 0.041,
            ]
            finish.shingle(m, p, finish.glaze(b.tiles), j, j, 2)
            m.face([p[0], p[1], p[1] - Y * 0.106, p[0] - Y * 0.106], tint(b.tiles, 0.711), along)
            m.face([q - Y * 0.106 for q in p], DARK, -Y)
            m.face([p[3], p[0], p[0] - Y * 0.106, p[3] - Y * 0.106], CUT, Z)
    for i in range(3):
        p = V(-hand * (a + 0.249), 0.396, -b0 * 0.179 + i * 0.263)
        m.beam(p, p + V(hand * 0.706, 0.041, 0), 0.093, 0.161, CUT, Y)


def front(key, spec, b, wall, rng):
    a = wall.m
    if key not in ("signal-box", "engine-shed", "garden-bungalow"):
        panel(a, spec.door, 0.112, 0.642, spec.wood + 0.311, 0.224, 0.576, STONE)
        panel(a, spec.door, 0.261, 0.385, spec.wood + 0.097, 0.083, 0.432, "b39572")
    if key == "post-office":
        # The enamel survives where the gable is still standing.
        q = Mesh()
        parts.badge(q, 0, 0, 0.716, parts.BERRY, square.envelope, 0.21)
        a.put(q, V(0, 3.85, 0), rot(-11, Z))
        for p in b.f.faces:
            pts = p[0]
            if pts[:, 2].min() > 0.25 and pts[:, 0].max() < -1.216 and pts[:, 1].max() < 1.68:
                q0 = Mesh()
                q0.faces.append(p)
                r = rot(24, Z)
                pivot = V(-1.74, 0, 0.684)
                a.put(q0, pivot - r @ pivot + Y * 0.141, r)
        entrance(a, -0.606, 1.107, 0.311, 1.77, parts.BERRY)
        wall.m.beam(V(-2.568, 3.097, 0.083), V(0.81, 3.085, 0.083), 0.142, 0.173, OAK, Z)
        wall.m.beam(V(-2.581, 3.195, 0.049), V(-0.076, 5.114, 0.049), 0.152, 0.223, OAK, Z)
    elif key == "grocery":
        parts.fruit(a, 0.852, 0.724, 4.484, [])
        for x in (-1.021, 0.54, 2.742):
            a.box((x, 0.032, 0.696), (0.131, 0.064, 0.73), OAK)
        q = Mesh()
        parts.badge(q, 0, 0, 0.806, INK, square.apple, 0.199)
        a.put(q, V(0.873, 0.818, 1.298), rot(-19, X) @ rot(-31, Z))
        a.beam((-1.817, 2.603, 0.072), (-0.323, 1.161, 1.182), 0.099, 0.131, OAK, X)
        a.beam((-1.892, 2.692, 0.038), (-0.625, 1.564, 1.192), 0.093, 0.11, CUT, X)
        for i in range(4):
            a0 = -1.573 + 0.348 * i
            u = V(a0, 2.625, 0.012)
            v = V(-0.591 + 0.411 * i, 1.157 + 0.113 * (i % 2), 1.14)
            p = [u, u + X * 0.348, v + X * 0.348, v]
            finish.fold(a, p, (parts.GREEN, "b4a679")[i % 2], Y + Z)
            finish.fold(a, [x - Y * 0.022 for x in p], DARK, -Y - Z)
    elif key == "engine-shed":
        for k in BOTH:
            a.beam((k * 0.743, 0.411, -0.074), (k * 0.743, 0.082, 2.074), 0.124, 0.068, IRON, X)
        for z in (0.566, 1.013, 1.469, 1.928):
            h = 0.416 - z * 0.153
            a.box((0, h / 2, z), (2.311, h, 0.158), CUT)
        for k in (-2, -1, 1):
            p = rot(k * 27, Z) @ Y
            a.beam(V(0.1, 3.074, 0.012) + 1.247 * p, V(0, 2.971, 0.041) + 2.371 * p, 0.099, 0.103, OAK, Z)
        entrance(a, -2.378, 2.174, 0.292, 2.598, TEAL, 35)
        for x in (-2.92, 2.92):
            parts.pilaster(a, x, min(4.62, wall.level(x) + 0.191))
    elif key == "garden-bungalow":
        panel(a, 0, 0.076, 2.04, 8.381, 0.152, 1.976, STONE)
        for i in range(7):
            a.box(
                (0.098 * (i % 2), 0.179, 0.223 + i * 0.268),
                (8.151 - 0.45 * (i == 4), 0.076, 0.262),
                rng.choice(SLATS),
            )
        parts.canopy(a, 2.222, 4.094, 2.631, 1.952, "57776b", (0.419, 3.972), 0.442, rows=4, base=0.141)
        from town_homes import balustrade

        balustrade(a, 2.151, 0.216, 1.754, 3.471, TEAL, 9)
        a.beam((0.321, 2.441, 1.823), (-3.891, 0.323, 1.738), 0.135, 0.158, CUT, Z)
        a.box((-3.937, 0.815, 1.802), (0.156, 1.204, 0.156), INK)
        for j in range(3):
            tuft(a, rng, V(-2.166 + 0.69 * j, 0.217, 1.457), 0.629)
    elif key == "signal-box":
        # Keep the signal, landing and staircase, with a handful of lost treads.
        for f in b.f.faces:
            p = f[0]
            if p[:, 2].max() < 0.523:
                continue
            if (
                p[:, 1].max() < 2.46
                and p[:, 0].min() > 0.49
                and p[:, 0].max() < 1.611
                and np.ptp(p[:, 2]) > 0.9
            ):
                continue
            if p[:, 1].max() > 4.67 and p[:, 2].min() > 1.409:
                q = Mesh()
                q.faces.append(f)
                center = V(-3.118, 5.251, 1.52)
                r = rot(54, Z)
                a.put(q, center - r @ center, r)
            else:
                a.faces.append(f)
        a.box((-2.471, 4.866, 0.071), (2.086, 0.177, 0.202), OAK, R=rot(-12, Z))
        for x in (-3.141, -1.615):
            a.box((x, 4.291, 0.024), (0.154, 1.548, 0.178), CUT)
    elif key == "bookshop":
        from town_civic import volume

        a.beam((-1.879, 3.358, -0.046), (-1.879, 3.102, 1.264), 0.103, 0.147, CUT, X)
        a.beam((-1.88, 2.976, -0.042), (-1.88, 3.256, 0.518), 0.117, 0.103, IRON, X)
        a.cylinder((-1.879, 3.153, 0.98), (-1.879, 2.669, 0.98), 0.032, IRON, 5)
        a.box((-1.895, 2.689, 0.991), (0.107, 0.226, 0.127), IRON)
        q = Mesh()
        parts.badge(q, 0, 0, 0.457, INK, volume, 0.059, hanging=True)
        a.put(q, V(-1.89, 2.328, 1.046), rot(-53) @ rot(31, Z))
        entrance(a, -1.639, 0.791, 0.298, 1.827, INK, 49)
        for y in (0.664, 1.751):
            panel(a, 0.806, y, 0.282, 2.082, 0.087, 0.394, CUT)
    elif key == "florist":
        q = Mesh()
        parts.badge(q, 0, 0, 0.642, parts.GREEN, square.daisy, 0.182)
        a.put(q, V(1.993, 0.642, 0.552), rot(-13, X) @ rot(45, Z))
        panel(a, -0.787, 0.341, 0.675, 2.47, 0.551, 0.524, CUT)
        for i in range(4):
            q = Mesh()
            q.lathe(
                V(0, 0, 0),
                [
                    (0.134, 0),
                    (0.176, 0.303),
                    (0.201, 0.324),
                    (0.184, 0.359),
                    (0.139, 0.36),
                    (0.119, 0.121, DARK),
                ],
                7,
                "af5833",
            )
            a.put(q, V(-1.642 + i * 0.552, 0.617, 0.411))
            if i == 2:
                tuft(a, rng, V(-1.642 + i * 0.552, 0.723, 0.411), 0.671)
    elif key == "apartments":
        from rows import rail

        for y in (3.032, 5.802):
            rail(a, -2.492, y, 2.166, True)
        parts.pilaster(a, -1.151, 5.972)
        entrance(a, -0.588, 0.931, 0.304, 1.93, INK)
    elif key == "villa":
        from town_homes import bay

        bay(a, -2.526, TEAL)
        for _, _, _, _, _, c in glass(a):
            c[:] = rgb("423732")
        a.box((-1.019, 1.52, 1.327), (0.181, 2.914, 0.177), INK)
        a.beam((-1.092, 2.908, 1.316), (1.138, 0.211, 1.39), 0.233, 0.18, CUT, Z)
        a.beam((-1.034, 2.913, 1.32), (-1.034, 3.346, -0.027), 0.184, 0.158, OAK, X)
        entrance(a, -0.683, 1.237, 0.328, 2.068, parts.BERRY, 64)
    elif key == "wheelwright":
        entrance(a, -2.835, 1.391, 0.318, 2.094, CUT, 41)
        q = Mesh()
        trades.wheel(q, 0, 0.829, 0.004, 0.839, IRON, n=8)
        a.put(q, V(0.719, 0.044, 0.742), rot(-22) @ rot(-17, X))
        a.box((-1.143, 3.019, 0.037), (3.974, 0.187, 0.178), OAK, R=rot(-5, Z))


def cuts(key, b, spec, j, a):
    if not j:
        base = 2.914 if key == "signal-box" else 0.231
        height = {"engine-shed": 5.085, "wheelwright": 2.663, "villa": 2.427, "post-office": 2.219}.get(
            key, 2.078
        )
        arch = {"engine-shed": 2.323, "post-office": 0.604, "villa": 0.678, "florist": 0.507}.get(key, 0)
        a.light(spec.door, spec.wood, base, height, arch, False)
        if key == "villa":
            a.light(2.526, 1.915, 0.766, 1.544)
    if j == 2 and key not in ("wheelwright", "engine-shed", "bookshop", "grocery"):
        a.light(0, 1.039, 0.231, 1.992, 0, False)
    if key == "engine-shed" and j % 2:
        for x in (-3.553, -1.177, 1.177, 3.553):
            a.light(x, 1.602, 1.256, 2.618, 0.801)
    else:
        for x, y, z, w, h, c in glass(b.walls[j]):
            if z > 0.211 or z > 0.19 and j == 2 or w > 3.7 or min(h, w) < 0.519:
                continue
            if j % 2 == 0 and abs(x) < 0.683 and y < 2.25 and (j == 2 or abs(x - spec.door) < 0.744):
                continue
            if key == "signal-box" and y > 3:
                continue
            a.light(x, w, y - h / 2, h)


def collapse(key, spec, b):
    rng = Random(spec.seed + 125)
    m = Mesh(ao=0.271)
    hand = 1 if key in ("bookshop", "florist", "garden-bungalow") else -1
    room(m, b, key, hand, rng)
    wreckage(m, b, hand, rng, key)
    if key in ("garden-bungalow", "villa", "wheelwright"):
        # A brick flue often survives after the timbers around it have gone.
        x, z, height = {
            "garden-bungalow": (2.511, -0.591, 4.785),
            "villa": (-2.757, -0.151, 7.47),
            "wheelwright": (-1.865, -1.546, 4.848),
        }[key]
        finish.stack(m, x, z, 0.297, height, key == "garden-bungalow")
        for y in (0.431, 0.723):
            m.box((x, y, z), (0.966 - (y - 0.431), 0.316, 0.953 - (y - 0.431)), STONE)
        m.beam((x, height - 1.34, z), (x - 0.731, height - 2.348, z - 0.021), 0.181, 0.159, CUT, Z)
    if key == "wheelwright":
        # The north truss and part of the cartwheel hoist remain.
        for z in (-1.213, 1.485):
            heel = V(-3.243, 3.515, z)
            peak = V(-0.543, 5.561, z - 0.13)
            m.beam(heel, peak, 0.244, 0.213, CUT, Z)
            m.beam(heel, V(1.325, 3.391, z), 0.187, 0.192, OAK, Z)
            m.beam(V(-0.524, 3.43, z), peak, 0.243, 0.217, OAK, Z)
            m.beam(peak, V(0.867, 4.277, z + 0.123), 0.182, 0.214, CUT, Z)
            m.beam(V(0.461, 4.59, z + 0.064), V(1.201, 3.312, z), 0.159, 0.173, CUT, Z)
            m.beam(V(1.169, 0.307, z), V(1.156, 3.386, z), 0.214, 0.193, OAK, Z)
        m.beam((-0.564, 5.483, -1.86), (-0.517, 5.608, 1.968), 0.243, 0.235, CUT, X)
        m.beam((1.143, 3.489, -1.375), (1.143, 3.326, 1.638), 0.216, 0.165, CUT, X)
        for i in range(6):
            m.beam(
                (-3.27 + 0.454 * i, 3.57 + i * 0.35, -1.74),
                (-3.22 + 0.454 * i, 3.59 + i * 0.342, 1.679 + 0.093 * i),
                0.139,
                0.137,
                HONEY,
                X,
            )
    if key not in ("apartments", "engine-shed"):
        wild = Random(spec.seed + 141)
        for k in BOTH:
            u = V(-hand * (b.w / 2 - 0.575), 0.317, k * (b.d / 2 - 0.877))
            scramble(m, wild, u[0], u[1], u[2], 0.442, 0.516)
            tuft(m, wild, u + 0.17 * Z, 0.874, 9)
            tuft(m, wild, u - X * hand * 0.23, 0.685, 7, True)
    for i in range(4):
        a = Wall(b, key, i, rng)
        cuts(key, b, spec, i, a)
        a.walls()
        fracture(a, rng)
        if not i:
            front(key, spec, b, a, rng)
        for k in BOTH:
            height = a.left if k < 0 else a.right
            # One oak post across the mitre.
            if k < 0:
                a.m.box((-a.half + 0.06, (height + 0.239) / 2, -0.061), (0.263, height - 0.153, 0.263), OAK)
                a.m.box((-a.half + 0.06, 0.377, -0.061), (0.304, 0.362, 0.297), CUT)
            x = k * (a.half - 0.519)
            if a.level(x) > 2.247:
                crack(a.m, rng, x, 2.052, 0.816, k * 13)
            if k < 0 and a.level(x) > 1.03:
                missing_render(a.m, rng, x, 0.36, 0.584, 3)
        roof = {
            "post-office": (3, 1, 0.621),
            "grocery": (2, 1, 0.492),
            "engine-shed": (3, 1, 0.61),
            "bookshop": (1, 1, 0.483),
            "florist": (1, 1, 0.631),
            "villa": (3, 1, 0.493),
        }
        if key in roof and i == roof[key][0]:
            _, end, f = roof[key]
            remnant(a, end, a.at, b.peak - b.h, a.w * f, b.tiles, rng)
        # Surviving rails stop just short of the largest breach.
        for j, y in enumerate((*b.bands, b.h - 0.16)):
            for k in BOTH:
                if (a.left if k < 0 else a.right) < y - 0.319:
                    continue
                length = 0.263
                while length < a.half * 0.962 and a.level(k * (a.half - length)) >= y - 0.289:
                    length += 0.193
                length = min(length, a.half - 0.107)
                panel(
                    a.m,
                    k * (a.half - length / 2),
                    y + 0.017 * (i % 2),
                    0.148,
                    length + 0.108,
                    0.185,
                    0.287,
                    OAK,
                )
        x = (-1 if i % 2 == 0 else 1) * (a.half - 0.855)
        if key == "signal-box" and i == 0:
            x = 1.174
        if key == "garden-bungalow" and i == 0:
            x = 3.152
        f = {"garden-bungalow": 2.171, "villa": 0.826}.get(key, 0.229) if not i else 0.229
        tuft(a.m, rng, V(x, 0, f), 0.947, 8)
        tuft(a.m, rng, V(x + 0.292, 0, f + 0.204), 0.596, 7, True)
        clinker(a.m, rng, x + 0.46, 0, f + 0.584, 3)
        if a.level(0) < 1.984:
            tuft(a.m, rng, V(0.523, 0, 0.26), 0.751, 7)
        R = rot(i * 90)
        m.put(a.m, R @ Z * a.at, R)
    return wash(finish.finish(m), 0.296)

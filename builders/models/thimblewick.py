"""Thimblewick exteriors. Run from the repository root with the builders dependencies.

python builders/models/thimblewick.py -o _work/houses [tw-forest-cottage ...]
Copy the chosen GLBs into their existing folders. Keep the Thimblewick credits.
All elevation modules face local +Z. Y is height above the original ground pivot.
"""

import argparse
import sys
from math import cos, pi, sin, tau
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import itertools

import numpy as np
from mesh import Mesh, Paint, V, X, Y, Z, rot, tint, uvbox

# Joinery, iron, paint and fired clay, sampled from the stall, toll house and forge.
DARK, OAK, CUT, HONEY = "492a26", "66382e", "84472e", "ad653d"
IRON, SLATE, GOLD, LIGHT = "383235", "5f5360", "f7b945", "ffda7c"
TEAL, INK, JADE, GREEN = "165d5a", "164247", "327c71", "306746"
LINEN, LIME, STONE, RED = "ffe8b7", "e5c597", "ad957f", "b52639"
CLAY = ["943b22", "a84126", "b6492a", "9b452a", "ae4526", "973b22"]
BRICKS = ["9a4938", "935a42", "a26349", "894738", "864d38", "98452e"]
BOTH = (-1, 1)


def panel(m, x, y, z, w, h, d, c, **kw):
    """Relief fixed to a wall. z denotes the outside surface."""
    m.box((x, y, z - d / 2), (w, h, d), c, skip="z", **kw)


def disc(m, x, y, z, r, c, n=10, d=0.04):
    m.cylinder((x, y, z - d), (x, y, z), r, c, n, caps=(False, True))


def stud(m, x, y, z, r=0.038):
    disc(m, x, y, z, r, GOLD, 6, r * 0.78)


def boards(m, x, y, z, w, h, c, count):
    panel(m, x, y, z - 0.021, w, h, 0.068, DARK)
    pitch = w / count
    for i in range(count):
        panel(
            m,
            x - w / 2 + pitch * (i + 0.5),
            y,
            z,
            pitch - 0.022,
            h - 0.024,
            0.034,
            tint(c, [1, 0.95, 1.04, 0.99][i % 4]),
        )


def light(m, x, y, z, w, h, color="ffcd79", cols=2, rows=2):
    """Recess the honey-coloured glazing inside the projecting stops."""
    panel(m, x, y, z, w, h, 0.132, DARK)
    m.plane(V(x, y, z + 0.018), w - 0.137, h - 0.137, [tint(color, 0.88)] * 2 + [color] * 2)
    for i in range(1, cols):
        panel(m, x + w * (i / cols - 0.5), y, z + 0.05, 0.053, h - 0.085, 0.042, OAK)
    for i in range(1, rows):
        panel(m, x, y + h * (i / rows - 0.5), z + 0.061, w - 0.075, 0.052, 0.045, OAK)


def window(m, x, y, w, h, paint=None, far=False, glass="ffcd79", rows=2):
    light(m, x, y, 0.096, w, h, glass, 2, rows)
    panel(m, x, y - h / 2 - 0.035, 0.221, w + 0.24, 0.109, 0.252, CUT)
    panel(m, x, y + h / 2 + 0.034, 0.162, w + 0.2, 0.116, 0.191, OAK)
    if paint:
        a = min(w * 0.247, 0.31)
        for s in BOTH:
            u = x + s * (w / 2 + a / 2 + 0.035)
            if far:
                panel(m, u, y, 0.082, a, h, 0.1, paint)
            else:
                panel(m, u, y, 0.086, a, h, 0.115, paint)
                for t in BOTH:
                    m.plane(V(u, y + t * h * 0.31, 0.107), a - 0.013, 0.081, INK)
                    m.plane(V(u + s * a * 0.26, y + t * h * 0.31, 0.127), 0.048, 0.048, GOLD)


def porthole(m, x, y, z, r, far=False, diagonal=True):
    n = 12 if far else 16
    disc(m, x, y, z, r, DARK, n, 0.117)
    disc(m, x, y, z + 0.027, 0.8 * r, "ffd27f", n, 0.05)
    for i in (0, 1):
        m.box(
            (x, y, z + 0.044 + i * 0.022),
            (1.72 * r, 0.138 * r, 0.055 + i * 0.032),
            OAK,
            R=rot(90 * i + 45 * diagonal, Z),
            skip="z",
        )


def straps(m, x, y, w, near=True):
    for b in (-0.594, 0.362):
        panel(m, x - w * 0.332, y + b, 0.176, w * 0.34, 0.095, 0.065, IRON)
        if near:
            for k in (0.215, 0.443):
                stud(m, x - w * k, y + b, 0.199, 0.031)
    disc(m, x + w * 0.308, y - 0.085, 0.16, 0.09, IRON, 8, 0.066)
    disc(m, x + w * 0.308, y - 0.085, 0.24, 0.064, GOLD, 8, 0.092)


def door(m, x, y, w, h, c, far=False):
    mid = y + h / 2
    panel(m, x, mid, 0.074, w + 0.24, h + 0.046, 0.092, OAK)
    if far:
        panel(m, x, mid, 0.11, w, h - 0.06, 0.076, c)
    else:
        boards(m, x, mid, 0.11, w, h - 0.06, c, 6)
    panel(m, x, y + h + 0.08, 0.163, w + 0.39, 0.143, 0.197, CUT)
    porthole(m, x, y + h - 0.466, 0.158, 0.274, far)
    straps(m, x, mid, w, not far)


def course(m, x, y, z, w, h, n, colors=BRICKS):
    """A running bond with narrow recessed joints."""
    pitch = w / n
    for i in range(n):
        panel(
            m,
            x - w / 2 + pitch * (i + 0.5),
            y,
            z,
            pitch - 0.014,
            h - 0.013,
            0.058,
            colors[(i * 7 + int(y * 9)) % len(colors)],
        )


def timber(m, w, h, d, z=0, far=False):
    for s in BOTH:
        for t in BOTH:
            x = s * (w / 2 - 0.035)
            v = z + t * (d / 2 - 0.035)
            m.box((x, h / 2 + 0.065, v), (0.215, h - 0.13, 0.215), OAK)
            m.box((x, 0.29, v), (0.273, 0.25, 0.273), CUT)
            if not far:
                m.box((x, 0.452, v), (0.28, 0.06, 0.28), IRON)
                m.box((x, h - 0.19, v), (0.255, 0.202, 0.255), CUT)
    m.box((0, 0.145, z), (w + 0.122, 0.29, d + 0.122), STONE)
    m.box((0, 0.368, z), (w + 0.096, 0.149, d + 0.096), OAK)
    m.box((0, h - 0.062, z), (w + 0.169, 0.174, d + 0.169), CUT)


def gable(m, span, foot, top, depth, across=False, cream=LIME):
    """Prismatic attic. The ridge normally runs from front to back."""
    sub = Mesh()
    a, b, c = V(-span / 2, foot, 0), V(span / 2, foot, 0), V(0, top, 0)
    k = Z * depth / 2
    for s in BOTH:
        sub.face([a + s * k, b + s * k, c + s * k], cream, s * Z)
    for u in [a, b]:
        sub.face([u - k, u + k, c + k, c - k], cream, Y)
    m.put(sub, R=rot(90 if across else 0))


def truss(m, w, y, peak, king=True):
    for s in BOTH:
        # Mitred at the centre so the two rake boards share an edge.
        u = s * (w / 2 - 0.05)
        edge = [V(u, y - 0.095, 0.109), V(0, peak - 0.095, 0.109), V(0, peak + 0.062, 0.109), V(u, y + 0.062, 0.109)]
        m.face(edge, OAK, Z)
        for i in [0, 2]:
            a, b = edge[i : i + 2]
            m.face([a, b, b - 0.138 * Z, a - 0.138 * Z], OAK, Y if i else -Y)
        m.beam(
            (s * w * 0.361, y - 0.022, 0.018),
            (s * w * 0.192, y + (peak - y) * 0.623, 0.018),
            0.112,
            0.126,
            CUT,
            Z,
            skip="zZ",
        )
    if king:
        panel(m, 0, (y + peak) / 2, 0.093, 0.152, peak - y, 0.134, OAK)


def chimney(m, x, z, bottom, height, w, far=False, twin=False):
    m.box(
        (x, (bottom + height) / 2 - 0.029, z),
        (w + 0.014, height - bottom - 0.058, w + 0.014),
        "884432" if far else "633933",
    )
    if not far:
        n = round((height - bottom) / 0.183)
        pitch = (height - bottom) / n
        for i in range(4):
            wall = Mesh()
            for j in range(n):
                y = bottom + (j + 0.5) * pitch
                f = (0.38 if (j + i) % 2 else 0.62) * w
                for k, (u, b) in enumerate([(f / 2 - w / 2, f), (f / 2, w - f)]):
                    wall.plane(V(u, y, 0.022), b - 0.012, pitch - 0.012, BRICKS[(j * 5 + i + k * 3) % 6])
            r = rot(90 * i)
            m.put(wall, V(x, 0, z) + r @ Z * w / 2, r)
    m.box((x, height - 0.259, z), (w + 0.107, 0.065, w + 0.107), IRON)
    m.box((x, height - 0.142, z), (w + 0.185, 0.151, w + 0.185), STONE)
    m.box((x, height - 0.044, z), (w + 0.086, 0.088, w + 0.086), SLATE)
    m.plane(V(x, height + 0.018, z), w * 0.74, w * 0.74, IRON, Y)
    if twin:
        for s in BOTH:
            m.lathe(
                V(x + s * 0.192, height, z),
                [(0.158, 0), (0.123, 0.345), (0.167, 0.357), (0.167, 0.45), (0.108, 0.45), (0.108, 0.24, IRON)],
                9,
                "aa5838",
                caps=(False, True),
            )


def flowerbox(m, x, y, w, far=False, pots=False, blooms=None):
    panel(m, x, y, 0.354, w + 0.09, 0.098 if pots else 0.232, 0.395, CUT)
    if not pots:
        panel(m, x, y + 0.128, 0.38, w + 0.14, 0.064, 0.408, HONEY)
    for s in BOTH:
        panel(m, x + s * w * 0.325, y - 0.149, 0.245, 0.105, 0.204, 0.263, OAK)
    n = 3 if w < 1.45 else 4
    for i in range(n):
        u = x + w * ((i + 0.5) / n - 0.5)
        if pots:
            m.lathe(
                V(u, y + 0.048, 0.212),
                [(0.112, 0), (0.151, 0.222), (0.164, 0.222), (0.164, 0.278)],
                6,
                "b55833",
                caps=(False, True),
            )
        v = y + (0.311 if pots else 0.151)
        for j in range(2 if far else 4):
            a = tau * (j / 4 + i * 0.19)
            center = V(u, v, 0.202)
            end = center + V(0.215 * cos(a), 0.117 + 0.054 * cos(3 * a), 0.146 * sin(a))
            e = V(-0.087 * sin(a), 0, 0.079 * cos(a))
            mid = (end + center) / 2 + Y * 0.028
            for k in BOTH:
                m.face([center, mid + k * e, end], ["67872f", "87aa3c", "456b31", "719736"][(i + j) % 4], Y)
        r = 0.102 if far else 0.094
        a = V(u + 0.033 * sin(2 * i), v + 0.181 + 0.027 * cos(i * 4), 0.203)
        palette = blooms or [RED, "ffb828", "e65244", "fff0ba"]
        c = palette[(i + 2 * pots) % len(palette)]
        m.cylinder(center - Y * 0.047, a, 0.023, GREEN, 4, caps=False)
        m.lathe(a, [(0, -r), (0.99 * r, 0), (0.76 * r, r)], 5, c)
        if not far:
            disc(m, a[0], a[1] + 0.041, 0.312, 0.042, LIGHT, 5, 0.051)


def roof(m, depth, profile, colors, far=False, barrel=False, rear_inset=0, tile_uv=None):
    """Courses from eave to ridge. Each projects over the next, like the toll booth.
    The cross-section can sweep through different pitches on the same roof.
    """
    for s in BOTH:
        slope = list(profile)
        if s == 1 and rear_inset:
            # The shop's distant state leaves more clearance over the rear counter.
            for index, amount in enumerate((rear_inset, rear_inset * 0.5)):
                x, y = slope[index]
                slope[index] = (x - amount, y)
        for j, ((x, y), (xx, yy)) in enumerate(itertools.pairwise(slope)):
            a, b = V(s * x, y, 0), V(s * xx, yy, 0)
            v = b - a
            n = V(s * v[1], abs(v[0]), 0) / np.linalg.norm(v)
            # Cut verge boards and soffit on the same verticals, including
            # the curved shop roof. No overlapping ends at the ridge.
            q = Z * (depth / 2 - 0.149)
            for t in BOTH:
                l = t * q
                r = Z * t * depth / 2
                aa = a + Y * 0.051
                bb = b + Y * 0.051
                u = aa - Y * 0.276
                w = bb - Y * 0.276
                for side in [l, r]:
                    m.face([aa + side, bb + side, w + side, u + side], OAK, side if side is r else -side)
                m.face([aa + l, aa + r, bb + r, bb + l], CUT, Y)
                m.face([u + l, u + r, w + r, w + l], OAK, -Y)
                if not j:
                    m.face([aa + l, aa + r, u + r, u + l], OAK, s * X)
            low = a + Y * (0.009 if barrel else 0.028)
            high = b - Y * (0.029 if barrel else 0.048)
            if not j:
                m.face([low - q, low + q, a - 0.201 * Y + q, a - 0.201 * Y - q], DARK, s * X)
            else:
                m.face(
                    [
                        low - q,
                        low + q,
                        a + q - Y * (0.029 if barrel else 0.048),
                        a - q - Y * (0.029 if barrel else 0.048),
                    ],
                    tint(colors[0], 0.777),
                    s * X,
                )
            m.face([a - 0.201 * Y - q, a - 0.201 * Y + q, b - 0.201 * Y + q, b - 0.201 * Y - q], CUT, -Y)
            count = 1 if far else round(depth / 0.595)
            for i in range(count):
                l = q * (2 * i / count - 1)
                r = q * (2 * (i + 1) / count - 1)
                color = colors[(i * 5 + j * 3 + i // 3 + j // 3) % len(colors)]
                m.face([low + l, low + r, high + r, high + l], [tint(color, 1.085)] * 2 + [tint(color, 0.932)] * 2, n, uv=tile_uv)
        if barrel:
            x, y = profile[0]
            xx, yy = profile[-1]
            n = V(s * (yy - y), x - xx, 0)
            n /= np.linalg.norm(n)
            count = round(depth / (0.485 if far else 0.302))
            halves = 2 if far else 4
            offsets = []
            for index in range(halves + 1):
                angle = pi * index / halves
                offsets.append(0.107 * cos(angle) * Z + n * (0.103 * sin(angle) - 0.033))
            for i in range(count):
                a = V(s * x, y, (depth - 0.32) * ((i + 0.5) / count - 0.5))
                b = V(0, yy, a[2])
                for u, v in itertools.pairwise(offsets):
                    m.face([a + u, a + v, b + v, b + u], tint(colors[i % len(colors)], 1.15), n)
                    m.face([a + u, a + v, a - 0.069 * n], colors[1], s * X)
        # Carry the first two courses back to the wall at the eave angle.
        x, y = slope[0]
        ex, ey = slope[2]
        for z in np.linspace(-depth * 0.39, depth * 0.39, 5):
            m.beam((s * (x - 0.067), y - 0.17, z), (s * ex, ey - 0.201, z), 0.134, 0.133, OAK, Z)
    peak = profile[-1][1]
    m.cylinder((0, peak, -depth / 2 + 0.027), (0, peak, depth / 2 - 0.027), 0.124, colors[0], 8)


def elevation(m, wall, angle, reach, z=0):
    r = rot(angle)
    m.put(wall, V(0, 0, z) + r @ Z * reach, r)


def vine(m, points, far=False, berry=RED):
    """A woody runner with folded leaves and small clusters along the stem."""
    m.pipe(points, 0.024, OAK, 4)
    for i, p in enumerate(points):
        for j in BOTH:
            v = V(j * 0.152, 0.129 * sin(i * 7 + j * 2) - 0.079, 0.036 + 0.083 * (i % 2))
            k = V(-v[1], v[0], 0.013) * 0.562
            mid = p + v * 0.515
            c = ["64852f", "7f9e36", "547532", "93ae41", "526732"][(3 * i + j) % 5]
            for sign in BOTH:
                edge = [p, mid + sign * k, p + v, mid + Z * 0.061]
                for a, b in itertools.pairwise(edge[:3]):
                    m.face([a, b, edge[3]], tint(c, 1 + 0.082 * sign), Z)
                    m.face([a, b, edge[3]], tint(c, 0.729), -Z)
        if i % 3 == 1:
            m.lathe(p + Z * 0.084, [(0, -0.084), (0.083, 0.002), (0.061, 0.082)], 5, berry)
            if not far:
                disc(m, p[0], p[1] + 0.021, p[2] + 0.172, 0.029, LIGHT, 5, 0.068)


def lantern(m, x, y, far):
    panel(m, x, y + 0.231, 0.319, 0.072, 0.078, 0.369, IRON)
    p = V(x, y, 0.252)
    m.lathe(p, [(0.087, -0.213), (0.154, -0.153), (0.133, 0.119), (0.173, 0.121), (0.055, 0.209)], 6, IRON)
    for i in range(6):
        a, b = tau * i / 6 + 0.032, tau * (i + 1) / 6 - 0.032
        m.face(
            [
                p + V(sin(t) * r, h, cos(t) * r)
                for t, r, h in [(a, 0.166, -0.117), (b, 0.166, -0.117), (b, 0.146, 0.09), (a, 0.146, 0.09)]
            ],
            ["ed9a38"] * 2 + [LIGHT] * 2,
            rot(60 * i + 30) @ Z,
        )
    if not far:
        m.cylinder(p - Y * 0.266, p - Y * 0.187, 0.038, GOLD, 6)


def cottage(far):
    m = Mesh(ao=0.15)
    z = 0.002
    m.box((0, 1.345, z), (5, 2.55, 3.8), LINEN)
    attic = Mesh()
    gable(attic, 5, 2.62, 4.396, 3.8, cream=LINEN)
    m.put(attic, V(0, 0, z))
    timber(m, 5, 2.61, 3.8, z, far)
    for side in BOTH:
        wall = Mesh()
        truss(wall, 5, 2.62, 4.385, False)
        porthole(wall, 0, 3.265, 0.151, 0.398, far, False)
        for s in BOTH:
            window(wall, s * 1.62, 1.485, 1.008, 1.105, None, far)
            if side == 1:
                flowerbox(wall, s * 1.62, 0.731, 1.003, far)
            else:
                wall.beam((s * 2.33, 0.4, 0.038), (s * 1.16, 0.852, 0.038), 0.095, 0.108, CUT, Z, skip="zZ")
        if side == 1:
            # Plank door under a round head. The two half circles share the spring line.
            for r, b, c in [(0.802, 0.097, OAK), (0.641, 0.141, GREEN)]:
                wall.box((0, 0.902, b - 0.0865), (2 * r, 1.49, 0.173), c, skip="zyY")
                arc = [V(r * cos(a), 1.647 + r * sin(a), b) for a in np.linspace(0, pi, 15)]
                wall.face(arc, c, Z)
                for a, q in itertools.pairwise(arc):
                    wall.face([a, q, q - 0.175 * Z, a - 0.175 * Z], c, Y)
            if not far:
                for j in range(-3, 4):
                    h = 1.477 + (0.64**2 - (abs(j) * 0.16) ** 2) ** 0.5
                    wall.plane(V(j * 0.16, 0.165 + h / 2, 0.16), 0.012, h, "22462d")
            porthole(wall, 0, 1.736, 0.192, 0.325, far)
            fittings = Mesh()
            straps(fittings, 0, 1.003, 1.275, not far)
            wall.put(fittings, 0.069 * Z)
            vine(
                wall,
                [V(-2.384 + 0.048 * cos(i * 1.95), 1.493 + i * 0.172, 0.129) for i in range(7)]
                + [V(-2.28 + i * 0.185, 2.579 + 0.047 * sin(i * 1.6), 0.151) for i in range(6)],
                far,
            )
            lantern(wall, 0.931, 1.851, far)
            panel(wall, 0, 0.087, 0.41, 1.67, 0.174, 0.349, STONE)
        else:
            window(wall, 0, 1.475, 0.778, 1.001, GREEN, far)
            for s in BOTH:
                panel(wall, s * 0.89, 1.49, 0.056, 0.115, 2.19, 0.098, OAK)
        elevation(m, wall, 0 if side == 1 else 180, 1.9, z)
        wall = Mesh()
        window(wall, -0.22 if side == 1 else 0.14, 1.559, 1.36, 1.066, GREEN, far)
        panel(wall, 0, 0.833, 0.055, 3.75, 0.12, 0.111, CUT)
        for s in BOTH:
            wall.beam((s * 1.75, 1.713, 0.04), (s * 1.17, 2.525, 0.04), 0.104, 0.145, OAK, Z, skip="zZ")
        if side == -1:
            # Stack firewood against the chimney wall.
            panel(wall, 0.052, 0.371, 0.39, 1.802, 0.108, 0.44, DARK)
            for row in range(3):
                for i in range(8 - row):
                    p = V((i - (7 - row) / 2) * 0.192, 0.537 + row * 0.164, 0.42 + 0.022 * sin(i * 7 + row))
                    wall.cylinder(p - 0.39 * Z, p, 0.099, OAK, 6, caps=(False, True), phase=pi / 6)
                    if not far:
                        disc(wall, p[0], p[1], p[2] + 0.016, 0.081, "ca8753", 6)
        else:
            for s in BOTH:
                wall.beam((s * 1.75, 0.4, 0.025), (s * 0.69, 0.816, 0.025), 0.078, 0.109, CUT, Z, skip="zZ")
        elevation(m, wall, 90 * side, 2.5, z)
    tiles = Mesh()
    width = 2.9555 if far else 2.9647
    roof(
        tiles,
        4.809 if far else 4.815,
        [(width * (1 - i), 2.395 + 2.099 * i) for i in np.linspace(0, 1, 10)],
        CLAY,
        far,
        True,
    )
    m.put(tiles, -0.003 * Z if far else Z * 0)
    chimney(m, -1.538, -0.645, 3.164, 4.977, 0.519, far)
    return m


def awning(m, w, height, far):
    """Cut striped linen in gores. The scallops are part of each stripe."""
    n = 17
    path = [
        (0.04, height),
        (0.52, height - 0.308),
        (0.824, height - 0.449),
        (1.0872 if far else 1.08474, height - 0.492),
    ]
    if far:
        path.pop(1)
    for j in range(n):
        a, b = w * (j / n - 0.5), w * ((j + 1) / n - 0.5)
        c = TEAL if j % 2 == 0 else LINEN
        for k, ((z, y), (zz, yy)) in enumerate(itertools.pairwise(path)):
            q = [V(a, y, z), V(b, y, z), V(b, yy, zz), V(a, yy, zz)]
            m.face(q, [tint(c, 0.916 if not k else 1), tint(c, 0.916 if not k else 1), c, c], Y)
            m.face([p - Y * 0.025 for p in q], tint(c, 0.84), -Y)
            if j in [0, n - 1]:
                u, v = (q[0], q[3]) if not j else (q[1], q[2])
                m.face([u, v, v - Y * 0.025, u - Y * 0.025], c, X if j else -X)
        z, y = path[-1]
        flap = [V(a, y, z), V(b, y, z)] + [
            V((a + b) / 2 + cos(t) * (b - a) / 2, y - 0.105 - sin(t) * 0.151, z + 0.017 + 0.023 * sin(t))
            for t in np.linspace(0, pi, 4 if far else 7)
        ]
        for face, color in [(flap, c), ([p - Z * 0.022 for p in flap], tint(c, 0.84))]:
            for i in range(1, len(face) - 1):
                m.face([face[0], face[i], face[i + 1]], color, Z if face is flap else -Z)
        for u, v in itertools.pairwise(flap[1:]):
            if abs(u[0] - v[0]) > 0.0001:
                m.face([u, v, v - Z * 0.022, u - Z * 0.022], tint(c, 0.78), -Y)
    m.cylinder((-w / 2 - 0.051, height - 0.539, 1.021), (w / 2 + 0.051, height - 0.539, 1.021), 0.048, CUT)
    for s in BOTH:
        x = s * (w / 2 - 0.11)
        m.beam((x, height - 1.246, 0.031), (x, height - 0.539, 1.02), 0.087, 0.091, CUT, X)


def market(far):
    m = Mesh(ao=0.16)
    z = -0.162
    mint = "9ec894"
    m.box((0, 1.629, z), (5.72, 3.174, 4), mint)
    attic = Mesh()

    # Match the bowed eaves with a short vertical knee wall under the gable.
    def rake(d):
        t = 1 - d / 2.8
        return 3.036 + 1.432 * t + 1.205 * t * t

    for s in BOTH:
        attic.face(
            [V(x, h, s * 2) for x, h in [(-2.86, 3.216), (2.86, 3.216), (2.86, rake(2)), (-2.86, rake(2))]],
            mint,
            s * Z,
        )
        for i in range(-4, 4):
            a, b = i * 0.5, (i + 1) * 0.5
            attic.face(
                [V(s * 2.86, h, k) for k, h in [(a, 3.216), (b, 3.216), (b, rake(abs(b))), (a, rake(abs(a)))]],
                mint,
                s * X,
            )
    m.put(attic, V(0, 0, z))
    timber(m, 5.72, 3.246, 4, z, far)
    for s in BOTH:
        wall = Mesh()
        panel(wall, 0, 4.398, 0.076, 0.152, 2.498, 0.103, OAK)
        for t in BOTH:
            wall.beam((t * 1.493, 3.18, 0.051), (t * 0.663, 4.743, 0.051), 0.103, 0.119, CUT, Z, skip="zZ")
        porthole(wall, 0, 4.074, 0.188, 0.454, far)
        if s == 1:
            box = Mesh()
            flowerbox(box, -0.25, 0.784, 1.437, far)
            wall.put(box, scale=(1, 1, 0.799))
        else:
            lamp = Mesh()
            lantern(lamp, 1.376, 1.906, far)
            wall.put(lamp, scale=(1, 1, 0.689))
        window(wall, -0.25, 1.683, 1.467, 1.333, TEAL, far)
        panel(wall, 0, 0.812, 0.06, 3.8, 0.135, 0.121, OAK)
        for t in BOTH:
            wall.beam((t * 1.852, 2.25, 0.044), (t * 1.044, 3.123, 0.044), 0.124, 0.135, CUT, Z, skip="zZ")
        elevation(m, wall, s * 90, 2.86, z)
    front = Mesh()
    door(front, 0, 0.159, 1.191, 2.152, CUT, far)
    panel(front, 0, 0.08, 0.544, 1.599, 0.16, 0.483, STONE)
    back = Mesh()
    door(back, -1.767, 0.168, 1.103, 2.03, TEAL, far)
    panel(back, -1.767, 0.084, 0.489, 1.44, 0.168, 0.428, STONE)
    window(back, 0.898, 1.73, 2.236, 1.15, TEAL, far)
    panel(back, 0.898, 1.003, 0.44, 2.642, 0.116, 0.48, CUT)
    for x in [-0.794, 2.556]:
        panel(back, x, 1.733, 0.066, 0.136, 2.702, 0.16, OAK)
    for s in BOTH:
        u = s * 1.74
        light(front, u, 1.65, 0.091, 1.71, 1.509, "ffcf82", 3)
        panel(front, s * 0.788, 1.769, 0.145, 0.154, 2.719, 0.23, CUT)
        boards(front, u, 0.582, 0.081, 1.779, 0.531, TEAL, 6 if not far else 1)
        flowerbox(front, u, 0.867, 1.769, far, True)
        back.beam((0.9 + s * 1.141, 0.387, 0.078), (0.9 + s * 0.62, 0.967, 0.274), 0.096, 0.109, OAK, X)
    awning(front, 5.768, 3.124, far)
    for s in BOTH:
        # Tuck the stems behind the front fascia. A few blossoms trail over the blind.
        garland = [
            V(s * (2.718 - 0.169 * i), 3.142 + 0.055 * sin(i * 1.61 + s), 0.796 + 0.037 * cos(i * 1.71))
            for i in range(9 if s == 1 else 6)
        ]
        front.beam(garland[0], V(s * 2.61, 3.028, 0.898), 0.048, 0.045, OAK, X)
        vine(front, garland, far, "e45032" if s == 1 else "e79523")
        vine(front, [V(s * (2.61 - 0.088 * sin(i)), 3.028 - i * 0.105, 0.898 + 0.034 * i) for i in range(4)], far)
    # The lane counter is used for deliveries.
    for i in range(3):
        x = 0.381 + i * 0.463
        panel(back, x, 1.232, 0.386, 0.391, 0.369, 0.32, CUT)
        panel(back, x, 1.256, 0.41, 0.336, 0.054, 0.058, DARK)
        panel(back, x, 1.43, 0.425, 0.426, 0.063, 0.362, HONEY)
    elevation(m, front, 0, 2, z)
    elevation(m, back, 180, 2, z)
    cap = Mesh()
    profile = [(2.800745 * (1 - i), 3.164 + 1.432 * i + 1.205 * i * i) for i in np.linspace(0, 1, 11)]
    roof(
        cap,
        6.34,
        profile,
        ["994021", "bb5526", "be5b27", "c16430", "b64d21", "ba5025", "b25a2b"],
        far,
        rear_inset=0.1551 if far else 0,
    )
    # The shop roof projects farther over the service counter at the back.
    m.put(cap, V(0, 0, z - 0.023), rot(90), scale=(0.99179, 1, 1))
    chimney(m, -1.97, -0.652, 4.537, 6.313, 0.6, far)
    return m


def playbills():
    """Two woodcut posters, no lettering. Alternate the sun and moon along the walls."""
    p = Paint(512, 384)
    for s in (0, 1):
        x = 12 + 252 * s
        sky = INK if s else "9f2b33"
        p.fill((x, 12, x + 222, 368), LINEN)
        p.fill((x + 8, 20, x + 214, 360), sky)
        p.oval((x + 45, 64, x + 177, 196), LIGHT)
        if s:
            p.oval((x + 84, 51, x + 193, 160), sky)
        for u, v, r in [(33, 58, 10), (178, 194, 13), (180, 90, 9), (120, 40, 6), (56, 217, 9)]:
            p.poly(
                [
                    (
                        x + u + r * (1 if i % 2 == 0 else 0.32) * cos(i * pi / 4),
                        v + 1.4 * r * (1 if i % 2 == 0 else 0.32) * sin(i * pi / 4),
                    )
                    for i in range(8)
                ],
                LINEN,
            )
        for u, v, c in [
            (131, 172, JADE if s else "d87733"),
            (77, 206, TEAL if s else "b04827"),
            (160, 248, "123c40" if s else "74282a"),
        ]:
            p.poly([(x + 12, 333), (x + u, v), (x + 211, 333)], c)
            p.poly([(x + u, v), (x + u + 14, v + 35), (x + u - 1, v + 26), (x + u - 22, v + 32)], LINEN)
        p.fill((x + 32, 331, x + 190, 337), GOLD)
    return p


def poster(m, x, y, w, h, s):
    panel(m, x, y, 0.175, w + 0.175, h + 0.175, 0.22, OAK)
    m.plane(V(x, y, 0.202), w, h, "ffffff", uv=uvbox(12 + s * 252, 12, 222, 356))
    panel(m, x, y + h / 2 + 0.118, 0.249, w + 0.289, 0.098, 0.261, CUT)
    panel(m, x, y - h / 2 - 0.09, 0.226, w + 0.259, 0.072, 0.249, GOLD)


def reel(m, x, y, z, r, far):
    disc(m, x, y, z, r, IRON, 16, 0.148)
    disc(m, x, y, z + 0.066, r * 0.877, GOLD, 16, 0.086)
    for i in range(5):
        a = pi / 2 + i * tau / 5
        disc(
            m, x + 0.535 * r * cos(a), y + 0.535 * r * sin(a), z + 0.089, 0.207 * r, IRON, 8 if not far else 6, 0.033
        )
    if not far:
        disc(m, x, y, z + 0.139, r * 0.136, LIGHT, 8, 0.083)


def cinema(far):
    m = Mesh(ao=0.235, paint=playbills())
    w, d, z = 6.84, 7.4, -0.777
    m.box((0, 1.817, z), (w, 3.45, d), "832e33")
    m.box((0, 5.271, z), (w, 3.458, d), "c3794e")
    attic = Mesh()
    gable(attic, d, 7, 9.531, w, True, "cd8953")
    m.put(attic, V(0, 0, z))
    timber(m, w, 6.734, d, z, far)
    m.box((0, 3.532, z), (w + 0.179, 0.242, d + 0.179), OAK)
    m.box((0, 3.781, z), (w + 0.204, 0.123, d + 0.197), CUT)
    m.box((0, 0.646, z), (w + 0.111, 0.082, d + 0.111), CUT)
    for s in BOTH:
        side = Mesh()
        truss(side, d, 6.835, 9.394)
        porthole(side, 0, 7.63, 0.166, 0.627, far)
        for t in BOTH:
            window(side, t * 1.766, 5.168, 1.38, 1.722, TEAL, far, "ffca78", 3)
            poster(side, t * 1.293 + 0.967, 1.981, 1.21, 1.881, int(t == s))
        door(side, -2.316, 0.155, 1.186, 2.34, TEAL, far)
        panel(side, -2.316, 0.078, 0.312, 1.547, 0.156, 0.251, STONE)
        for x in [-1.337, 1.013]:
            panel(side, x, 1.997, 0.086, 0.179, 2.671, 0.124, OAK)
        for x in [-2.974, 0, 2.974]:
            panel(side, x, 5.152, 0.059, 0.131, 2.901, 0.088, OAK)
        elevation(m, side, 90 * s, w / 2, z)

    front, back = Mesh(), Mesh()
    for wall in (front, back):
        for i in [-1, 0, 1]:
            window(wall, 2.16 * i, 5.159, 1.34, 1.66, None, far, "ffcb7a" if i else "ffda8b", 3)
        for s in BOTH:
            panel(wall, s * 1.084, 5.1, 0.061, 0.175, 2.978, 0.107, OAK)
    door(back, 0, 0.161, 1.384, 2.237, TEAL, far)
    panel(back, 0, 0.083, 0.626, 1.778, 0.166, 0.565, STONE)
    for s in BOTH:
        window(back, s * 2.134, 1.947, 1.138, 1.443, TEAL, far)
        panel(back, s * 1.034, 1.933, 0.077, 0.142, 2.973, 0.118, OAK)
        back.beam((s * 3.271, 2.584, 0.04), (s * 2.562, 3.456, 0.04), 0.145, 0.179, CUT, Z, skip="zZ")
    elevation(m, back, 180, d / 2, z)
    # The original steps are offset to accommodate a round ticket kiosk at left.
    for i, (lo, hi) in enumerate([(0, 0.141), (0.137, 0.274), (0.27, 0.437)]):
        panel(
            front,
            -0.925,
            (lo + hi) / 2,
            1.425 - i * 0.218,
            4.943 - i * 0.103,
            hi - lo,
            1.364 - i * 0.218,
            ["967d6c", STONE, "cab095"][i],
        )
    poster(front, 2.299, 1.804, 1.223, 1.843, 1)
    panel(front, 0.132, 1.573, 0.098, 2.402, 2.402, 0.151, DARK)
    for s in BOTH:
        u = 0.132 + s * 0.551
        panel(front, u, 1.569, 0.158, 1.07, 2.278, 0.113, CUT)
        light(front, u, 1.998, 0.215, 0.86, 1.18, "ffd481")
        panel(front, u, 0.889, 0.193, 0.841, 0.702, 0.053, OAK)
        panel(front, u, 0.889, 0.224, 0.695, 0.559, 0.051, "9e4232")
        if not far:
            panel(front, 0.132 + s * 0.18, 1.439, 0.313, 0.056, 0.445, 0.184, GOLD)
    panel(front, -2.394, 0.268, 1.38, 1.675, 0.318, 1.38, STONE)
    booth = V(-2.416, 0.413, 0.639)
    for lo, hi, r, c in [
        (0, 0.11, 0.745, OAK),
        (0.11, 0.637, 0.709, TEAL),
        (0.637, 0.718, 0.759, GOLD),
        (0.718, 0.8, 0.782, CUT),
        (0.8, 2.116, 0.65, "e09445"),
        (2.116, 2.199, 0.75, GOLD),
        (2.199, 2.49, 0.774, TEAL),
    ]:
        front.cylinder(booth + Y * lo, booth + Y * hi, r, c, 12, caps=(False, True), phase=pi / 12)
    for a in range(-105, 106, 30):
        p = booth + rot(a) @ Z * 0.649
        front.box(p + Y * 1.455, (0.068, 1.369, 0.08), OAK, R=rot(a))
        if not far:
            front.box(booth + rot(a) @ Z * 0.707 + Y * 0.371, (0.045, 0.566, 0.05), JADE, R=rot(a))
    disc(front, -2.416, 1.546, 1.334, 0.177, OAK, 10, 0.111)
    disc(front, -2.416, 1.546, 1.361, 0.124, IRON, 10, 0.048)

    # A single canopy roof. Both gilt rails run around the lip, never under the top.
    canopy = Mesh()
    panel(canopy, 0, 3.36, 2.103, 7.257, 0.512, 2.39, TEAL)
    panel(canopy, 0, 3.351, 2.134, 7.281, 0.362, 0.071, "962635")
    for s in BOTH:
        canopy.box((s * 3.657, 3.352, 1.02), (0.093, 0.397, 2.151), "922334")
        for y in [3.062, 3.63]:
            canopy.box((s * 3.655, y, 0.971), (0.163, 0.122, 2.282), GOLD)
        if not far:
            canopy.beam((s * 3.142, 5.33, 0.183), (s * 3.142, 3.598, 1.956), 0.046, 0.046, IRON, X)
            stud(canopy, s * 3.142, 5.317, 0.289, 0.072)
        for i in range(5 if not far else 3):
            x = s * (0.945 + i * (0.553 if not far else 1.105))
            for y in [3.24, 3.473]:
                disc(canopy, x, y, 2.18075, 0.058, "fff0af", 6, 0.064)
    for y in [3.076, 3.66]:
        canopy.box((0, y, 2.118), (7.434, 0.121, 0.095), LIGHT)
    disc(canopy, 0, 3.521, 2.153, 0.681, TEAL, 16, 0.214)
    reel(canopy, 0, 3.521, 2.201 if far else 2.196, 0.578, far)
    front.put(canopy, -0.15425 * Z)
    elevation(m, front, 0, d / 2, z)
    cap = Mesh()
    profile = [(4.21075 * (1 - i), 6.779 + 2.873 * i) for i in np.linspace(0, 1, 11)]
    roof(cap, 7.473, profile, ["38455b", "4a566b", "464d5e", "3f4c5e", "455168"], far)
    m.put(cap, V(0, 0, z), rot(90))
    chimney(m, -0.585, -1.127, 8.513, 10.67, 0.818, far, True)
    return m


def kiln(far=False):
    """Stagger joints around a faceted cone. Each half-brick follows one facet."""
    m = Mesh(ao=0.095)
    origin = V(0, 0, -0.131879)
    sides = 32
    shape = [
        (1.157, 0),
        (1.157, 0.185),
        (1.12, 0.203),
        (1.081, 1.344),
        (0.619, 2.361),
        (0.458, 3.885),
        (0.501, 4.169),
    ]
    m.lathe(origin, shape, sides, "582f2a", caps=(True, False))

    def ring(y, r, h, c, over=0.053):
        m.lathe(
            origin,
            [(r - 0.055, y - h / 2), (r + over, y - h / 2), (r + over, y + h / 2), (r - 0.055, y + h / 2)],
            sides,
            c,
            caps=False,
        )

    ring(0.109, 1.147, 0.134, SLATE, 0.043)

    def point(part, u, k):
        ra, a = shape[part]
        rb, b = shape[part + 1]
        i = int(np.floor(k))
        f = k - i
        edge = rot(i * 360 / sides) @ Z * (1 - f) + rot((i + 1) * 360 / sides) @ Z * f
        return origin + Y * (a + (b - a) * u) + edge * (ra + (rb - ra) * u + 0.022)

    for part, count in zip(range(2, 6), [6, 6, 8, 2]):
        for j in range(count):
            low, high = (j + 0.034) / count, (j + 0.964) / count
            # Fewer joints around the narrow flue.
            step = 2 if part < 4 else 4
            for k in range(0, sides, step):
                color = BRICKS[(k // step * 7 + 5 * j + part + k // 6) % 6]
                for t in range(step):
                    i = k + t + (j % 2) * step / 2
                    l = i + 0.036 * (t == 0)
                    r = i + 1 - 0.036 * (t == step - 1)
                    m.face(
                        [point(part, low, l), point(part, low, r), point(part, high, r), point(part, high, l)],
                        [tint(color, 0.956)] * 2 + [tint(color, 1.063)] * 2,
                        rot((i + 0.5) * 360 / sides) @ Z,
                    )
    for y, r in [(0.258, 1.122), (1.282, 1.09), (2.359, 0.625), (3.744, 0.48)]:
        ring(y, r, 0.099, IRON, 0.061)
        for a in range(22, 360, 45):
            p = V(0, y, r + 0.061)
            q = Mesh()
            if a in [112, 292]:
                panel(q, 0, 0, 0.026, 0.23, 0.151, 0.071, SLATE)
                for s in BOTH:
                    stud(q, s * 0.071, 0, 0.058, 0.03)
            else:
                stud(q, 0, 0, 0.022, 0.031)
            R = rot(a)
            m.put(q, origin + R @ p, R)
    ring(4.026, 0.507, 0.088, IRON)
    ring(4.101, 0.531, 0.067, "be7648")
    m.lathe(
        origin,
        [
            (0.477, 4.092),
            (0.624, 4.174),
            (0.624, 4.302),
            (0.55, 4.36),
            (0.367, 4.36),
            (0.367, 4.31, IRON),
            (0.359, 3.729, "231c21"),
        ],
        16,
        STONE,
        caps=(False, True),
    )

    # An iron throat and a ring of individually fitted arch stones.
    mouth = Mesh()
    disc(mouth, 0, 0.664, 1.279, 0.514, "32252a", 20, 0.39)
    disc(mouth, 0, 0.664, 1.311, 0.401, "8f3320", 20, 0.068)
    for i in range(11):
        depth = 1.401 + (i == 5) * 0.02275

        a = (i + 0.035) * pi / 11
        b = (i + 0.965) * pi / 11
        radius = 0.661 if i == 5 else 0.589
        arc = [V(cos(t) * r, 0.664 + sin(t) * r, depth) for t, r in [(a, 0.42), (a, radius), (b, radius), (b, 0.42)]]
        c = [STONE, "b58966", "c2a384"][i % 3]
        mouth.face(arc, c, Z)
        for k in range(4):
            u, v = arc[k], arc[(k + 1) % 4]
            mouth.face([u, u - Z * 0.519, v - Z * 0.519, v], tint(c, 0.855))
    for s in BOTH:
        panel(mouth, s * 0.515, 0.477, 1.393, 0.182, 0.367, 0.519, STONE)
        panel(mouth, s * 0.508, 0.68, 1.419, 0.219, 0.098, 0.551, "c2a384")
    for i in range(-3, 4):
        x = i * 0.097
        tip = [0.741, 0.896, 0.806, 1.017, 0.86, 0.903, 0.727][i + 3]
        for k, c in enumerate(["ff8b1b", "ffdf59"]):
            y = tip - k * 0.199
            z = 1.328 + k * 0.024 + 0.008 * (i % 2)
            mouth.face(
                [
                    V(x - 0.101, 0.476, z),
                    V(x + 0.087, 0.476, z),
                    V(x + 0.023, 0.655, z + 0.034),
                    V(x - 0.057, 0.633, z + 0.028),
                ],
                c,
                Z,
            )
            mouth.face([V(x - 0.057, 0.633, z + 0.028), V(x + 0.023, 0.655, z + 0.034), V(x + 0.033, y, z)], c, Z)
    panel(mouth, 0, 0.395, 1.418, 0.949, 0.117, 0.212, IRON)
    for i in range(-3, 4):
        mouth.box((i * 0.103, 0.513, 1.383), (0.044, 0.207, 0.049), IRON)
    panel(mouth, 0, 0.234, 1.412, 1.305, 0.179, 0.43, SLATE)
    m.put(mouth, origin)
    # Rear cleanout with heavy hinge dogs. Two capped inspection ports on the shoulder.
    hatch = Mesh()
    panel(hatch, 0, 0.755, 1.183, 1.097, 0.893, 0.375, SLATE)
    panel(hatch, 0, 0.749, 1.222, 0.906, 0.728, 0.117, IRON)
    for j in range(3):
        panel(hatch, 0.022, 0.69 + j * 0.112, 1.253, 0.426, 0.053, 0.072, "99522f")
    for s in BOTH:
        panel(hatch, -0.369, 0.762 + s * 0.257, 1.272, 0.379, 0.084, 0.103, "645969")
        for x in [-0.487, -0.252]:
            stud(hatch, x, 0.762 + s * 0.257, 1.295)
    panel(hatch, 0.332, 0.765, 1.316, 0.078, 0.388, 0.166, "9a7254")
    elevation(m, hatch, 180, 0, origin[2])
    for s in BOTH:
        p = Mesh()
        disc(p, 0, 0, 0.081, 0.209, STONE, 12, 0.242)
        disc(p, 0, 0, 0.119, 0.156, IRON, 12, 0.062)
        disc(p, 0, 0, 0.132, 0.101, "e07023", 10, 0.024)
        panel(p, 0, 0.042, 0.177, 0.337, 0.128, 0.063, SLATE)
        for t in BOTH:
            stud(p, t * 0.115, 0.042, 0.202, 0.035)
        m.put(p, origin + V(s * 0.886, 1.842, 0), rot(90 * s) @ rot(-24, X))
    # Preserve the old firebox clearance and asymmetric ground envelope.
    result = Mesh(ao=0.095)
    for points, colors, _, _, normal, _ in m.faces:
        behind = points[:, 2] < origin[2]
        points[behind, 2] = origin[2] + (points[behind, 2] - origin[2]) * (1.16 / 1.316)
        result.face(points, colors, normal)
    return result


def nursery_glass():
    """Opaque painted glass as on the shopfronts. No blend sorting when orbiting."""
    p = Paint(768, 448)
    for j in range(4):
        x = 12 + j * 188
        p.grad((x, 16, x + 169, 430), "99d7bc" if j % 2 else "84ccb7", "246168")
        p.poly([(x, 76), (x + 46, 16), (x + 82, 16), (x, 152)], "b9e6c8")
        p.poly([(x, 171), (x + 99, 16), (x + 108, 16), (x, 194)], "a6dcc4")
        # Foliage behind the glass. Leave enough sky over the taller plants.
        for u, v, k in [(44, 314 - j * 21, 0), (124, 235 + (j * 47) % 87, 1), (82, 354, 2)]:
            color = ["29675b", "3f8370", "235558"][k]
            p.line([(x + u, 430), (x + u, v)], color, 6)
            for i in range(5):
                y = v + 24 * i
                w = (-1 if i % 2 else 1) * (24 + 4 * i)
                p.poly(
                    [(x + u, y + 46), (x + u + w * 0.75, y + 36), (x + u + w, y + 6), (x + u + w * 0.23, y + 13)],
                    color,
                )
    return p


def greenhouse(far=False):
    m = Mesh(ao=0.147, paint=nursery_glass())
    # The original facade stands forward of the ridge. The rear wall bears
    # on a projecting sill, preserving the offset plinth's ground contact.
    m.box((0.01, 0.502, 0.26), (6.52, 1.004, 2.62), "784231")
    for angle, w, reach in [(0, 6.5, 1.31), (180, 6.5, 1.31), (90, 2.51, 3.26), (-90, 2.51, 3.26)]:
        wall = Mesh()
        for i in range(4):
            course(wall, 0, 0.116 + i * 0.216, 0.023, w, 0.216, round(w / 0.54) + i % 2)
        elevation(m, wall, angle, reach, 0.26)
    m.box((-0.095, 0.927, 0.042), (6.493, 0.205, 3.149), OAK)
    m.box((-0.104, 1.053, 0.044), (6.592, 0.159, 3.19), TEAL)
    m.box((-0.095, 1.143, 0.039), (6.506, 0.061, 3.098), JADE)
    m.box((0, 2.294, 0.024), (6.535, 2.3, 2.883), INK)
    m.box((0, 3.301, 0), (6.784, 0.162, 3.14), TEAL)
    gable(m, 2.883, 3.444, 4.559, 6.535, True, "509587")
    for s in BOTH:
        wall = Mesh()
        for i in range(10):
            x = (i - 4.5) * 0.644
            wall.plane(V(x, 2.176, 0.027), 0.644, 2.078, "ffffff", uv=uvbox(12 + ((i * s) % 4) * 188, 16, 169, 414))
        for i in range(11):
            x = (i - 5) * 0.644
            main = i % 5 == 0
            panel(
                wall,
                x,
                2.208,
                0.112 if main else 0.072,
                0.151 if main else 0.074,
                2.153,
                0.146,
                TEAL if main else "f0d699",
            )
            if main:
                for h in [1.304, 3.094]:
                    panel(wall, x, h, 0.149, 0.189, 0.216, 0.188, OAK)
                    stud(wall, x, h, 0.177, 0.043)
        panel(wall, 0, 2.538, 0.098, 6.497, 0.08, 0.136, LINEN)
        panel(wall, 0, 1.247, 0.087, 6.482, 0.144, 0.142, JADE)
        if s < 0:
            for x in [-1.58, 1.58]:
                # Top-hung ventilators held by two stays.
                vent = Mesh()
                panel(vent, 0, -0.319, 0.047, 1.971, 0.646, 0.121, TEAL)
                for j in [-1, 0, 1]:
                    vent.plane(V(j * 0.623, -0.319, 0.069), 0.553, 0.516, ["4a9389"] * 2 + ["a6deca"] * 2)
                wall.put(vent, V(x, 3.202, 0.094), rot(-19, X))
                for u in [-0.85, 0.85]:
                    wall.beam((x + u, 2.391, 0.046), (x + u, 2.64, 0.314), 0.043, 0.044, OAK, X)
            for x in [-2.95, -1.65, -0.45, 0.45, 1.65, 2.95]:
                wall.beam((x, 0.483, -0.376), (x, 0.884, 0.018), 0.147, 0.145, OAK, X)
        else:
            for x in [-2.057, 2.057]:
                planter = Mesh()
                flowerbox(planter, 0, 1.284, 1.596)
                wall.put(planter, X * x, scale=(1, 1, 0.853))
            panel(wall, 0, 2.125, 0.197, 1.163, 1.163, 0.135, OAK, R=rot(45, Z))
            panel(wall, 0, 2.125, 0.219, 1.053, 1.053, 0.062, GOLD, R=rot(45, Z))
            panel(wall, 0, 2.125, 0.24, 0.977, 0.977, 0.074, TEAL, R=rot(45, Z))
            # Two leaves and a tight bud on the nursery's trade mark.
            for t in BOTH:
                wall.face(
                    [
                        V(0, 1.955, 0.263),
                        V(t * 0.26, 2.032, 0.263),
                        V(t * 0.335, 2.266, 0.263),
                        V(t * 0.117, 2.179, 0.263),
                    ],
                    GOLD,
                    Z,
                )
            wall.face(
                [V(0, 2.081, 0.264), V(0.11, 2.307, 0.264), V(0, 2.516, 0.264), V(-0.11, 2.307, 0.264)], LIGHT, Z
            )
            panel(wall, 0, 1.925, 0.271, 0.057, 0.305, 0.033, GOLD)
        elevation(m, wall, 0 if s == 1 else 180, 1.4415, 0.024)
        # Match the gable end framing to the long elevations.
        end = Mesh()
        for t in BOTH:
            panel(end, t * 1.404, 2.193, 0.141, 0.141, 2.144, 0.116, OAK)
            end.beam((t * 1.406, 3.291, 0.032), (t * 0.061, 4.501, 0.032), 0.122, 0.148, TEAL, Z)
            end.beam((t * 0.711, 3.328, 0.006), (t * 0.056, 4.246, 0.006), 0.083, 0.109, LINEN, Z)
        porthole(end, 0, 3.743, 0.073, 0.343)
        if s == 1:
            for t in BOTH:
                x = t * 0.589
                panel(end, x, 1.338, 0.112, 1.158, 2.594, 0.207, TEAL)
                light(end, x, 1.872, 0.138, 0.927, 1.241, "9ad8b1")
                panel(end, x, 0.578, 0.129, 0.921, 0.756, 0.045, JADE)
                panel(end, x, 0.578, 0.142, 0.795, 0.629, 0.043, TEAL)
                stud(end, t * 0.159, 1.153, 0.163, 0.064)
            for t in BOTH:
                for y in [0.359, 0.833]:
                    panel(end, t * 0.966, y, 0.174, 0.327, 0.084, 0.087, IRON)
                    stud(end, t * 0.855, y, 0.198, 0.031)
            panel(end, 0, 0.053, 0.184, 2.512, 0.106, 0.133, STONE)
            panel(end, 0, 2.711, 0.147, 2.633, 0.172, 0.159, OAK)
            for j in [-1, 0, 1]:
                end.plane(V(j * 0.794, 3.004, 0.041), 0.726, 0.352, "8ec8ab")
        else:
            for j in range(4):
                end.plane(
                    V((j - 1.5) * 0.664, 2.198, 0.026), 0.662, 2.058, "ffffff", uv=uvbox(12 + j * 188, 16, 169, 414)
                )
                panel(end, (j - 2) * 0.664, 2.211, 0.065, 0.075, 2.067, 0.084, LINEN)
            panel(end, 0, 2.467, 0.089, 2.832, 0.089, 0.119, LINEN)
            for t in BOTH:
                end.beam((t * 1.34, 1.152, 0.058), (t * 0.319, 2.428, 0.058), 0.083, 0.102, CUT, Z, skip="zZ")
        fitted = Mesh()
        fitted.put(end, scale=(1, 1, 0.675))
        elevation(m, fitted, s * 90, 3.265, 0.024)
        # Sloping glass panes with a pale stripe and painted iron glazing bars.
        a, b = V(0, 3.262, 1.7648 * s), V(0, 4.574, 0)
        n = V(0, 1.766, s * 1.312) / 2.2
        for j in range(10):
            l, r = X * (j - 5) * 0.66, X * (j - 4) * 0.66
            c = "4a9f9a" if j % 3 else "428f8b"
            m.face([a + l, a + r, b + r, b + l], [c, c, "a7ddc2", "a7ddc2"], Y)
            m.face([a + l - 0.066 * n, a + r - 0.066 * n, b + r - 0.066 * n, b + l - 0.066 * n], INK, -Y)
        for j in range(-5, 6):
            v = X * j * 0.66
            main = j % 5 == 0
            m.beam(
                a + v,
                b + v + s * Z * 0.061,
                0.139 if main else 0.078,
                0.146 if main else 0.103,
                TEAL if main else LINEN,
                X,
            )
        for i in [-4, -2, 2, 4]:
            m.box((i * 0.66, 3.338, 1.696 * s), (0.112, 0.151, 0.153), TEAL, R=rot(-s * 35, X))
            m.cylinder((i * 0.66, 3.364, 1.739 * s), (i * 0.66, 3.397, 1.779 * s), 0.042, GOLD, 6)
        m.box((0, 3.223, s * 1.702), (6.798, 0.148, 0.166), TEAL)
        m.box((0, 3.265, s * 1.752), (6.778, 0.036, 0.114), JADE)
    m.cylinder((-3.398, 4.566, 0), (3.398, 4.566, 0), 0.105052, TEAL, 8)
    return m


MODELS = {
    "tw-neighbourhood-cinema": (cinema, True),
    "tw-greenhouse-facade": (greenhouse, False),
    "tw-forest-cottage": (cottage, True),
    "tw-mint-market-shop": (market, True),
    "tw-brick-bottle-kiln": (kiln, False),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True, help="new directory outside kit/")
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    root = args.output.resolve()
    kit = Path(__file__).resolve().parents[2] / "kit"
    if root.exists() or kit in root.parents:
        parser.error("Choose a new folder outside kit/")
    if any(key not in MODELS for key in args.ids):
        parser.error("Choose from " + ", ".join(MODELS))
    for key in args.ids or MODELS:
        build, lods = MODELS[key]
        for far in [False, True] if lods else [False]:
            mesh = build(far)
            triangles = sum(len(face[0]) - 2 for face in mesh.faces)
            data = mesh.glb(key)
            if triangles >= 6000 or len(data) >= 2_000_000:
                raise ValueError(f"{key} exceeds the building budget")
            dest = root / key / ("states/distant.glb" if far else "model.glb")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            print(dest, triangles, len(data))


if __name__ == "__main__":
    main()

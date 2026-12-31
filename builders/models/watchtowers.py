"""World Kit towers, rebuilt in metres from the public elevations and stack heights.

python builders/models/watchtowers.py -o _work/towers [wk-church-tower ...]
Stage pivots are at the joint. Local detail faces +Z, World Kit fronts face -Z.
"""

import argparse
import sys
from math import cos, pi, sin, tan
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import itertools

from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import clock_face, palette, pitched
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    INK,
    IRON,
    LIGHT,
    OAK,
    RED,
    TEAL,
    disc,
    elevation,
    lantern,
    panel,
    stud,
)
from turned import Soft

LIME, TRIM, SHADE, FOOT = "d2b798", "f0d6ad", "a38876", "876e65"
SLATES = palette("38586a")
SIDES = (0, 90, 180, -90)


def course(m, y, h, r, c, n=4, top=None, at=(0, 0, 0), caps=True):
    """Radii measured to flats. Keep window axes on facets, even on round towers."""
    f = 1 / cos(pi / n)
    m.lathe(at, [(r * f, y), ((top if top is not None else r) * f, y + h)], n, c, phase=pi / n, caps=caps)


def stonework(m, w, y, h, base=LIME, quoin=True, pitch=0.43):
    """Running bond with cut returns and a fine recessed lime joint."""
    rng = Random(round(w * 157 + y * 79 + h * 33))
    rows = max(1, round(h / pitch))
    m.plane(V(0, y + h / 2, 0), w, h, tint(base, 0.78))
    for j in range(rows):
        hh = h / rows
        ext = 0.56 if j % 2 else 0.35
        span = w - 2 * ext if quoin else w
        count = max(1, round(span / 0.88) + (j % 2 if not quoin else 0))
        edges = (
            [-span / 2]
            + [span * (i / count - 0.5) + rng.uniform(-0.135, 0.135) for i in range(1, count)]
            + [span / 2]
        )
        for a, b in itertools.pairwise(edges):
            c = tint(base, rng.uniform(0.942, 1.055))
            m.plane(
                V((a + b) / 2, y + (j + 0.5) * hh, 0.012),
                b - a - 0.014,
                hh - 0.016,
                [tint(c, 0.963)] * 2 + [c] * 2,
            )
        if quoin:
            for s in BOTH:
                # Turned corner blocks meet at the corner, without intersecting face pairs.
                x = s * (w / 2 - ext / 2 + 0.025)
                m.plane(
                    V(x, y + (j + 0.5) * hh, 0.05),
                    ext + 0.05,
                    hh - 0.014,
                    tint(SHADE, rng.uniform(0.96, 1.11)),
                )
                m.plane(V(s * (w / 2 - ext), y + (j + 0.5) * hh, 0.027), 0.046, hh - 0.014, SHADE, -s * X)


def shaft(m, r, lo, hi, n=4, base=LIME):
    for i in range(n):
        f = Mesh()
        stonework(f, 2 * r * tan(pi / n), lo, hi - lo, base, n == 4)
        elevation(m, f, i * 360 / n, r)
    course(m, lo, hi - lo, r - 0.004, base, n)


def arch(m, x, y, r, h, depth, c=TRIM, count=9, thick=0.18, back=-0.06, fill=None):
    """True intrados, individual voussoirs and a proud keystone. h to spring."""
    p = V(x, y + h, 0)
    for s in BOTH:
        panel(m, x + s * (r + thick / 2), y + h / 2, depth, thick, h, depth - back, c)
        panel(
            m,
            x + s * (r + thick / 2),
            y + h - 0.07,
            depth + 0.035,
            thick + 0.095,
            0.132,
            depth + 0.035 - back,
            SHADE,
        )
    pts = [V(cos(pi * i / count), sin(pi * i / count), 0) for i in range(count + 1)]
    if fill:
        m.plane(V(x, y + h / 2, 0.033), 2 * r, h, fill)
        m.face([p + u * r + 0.033 * Z for u in pts], fill, Z)
    for i, (u, v) in enumerate(itertools.pairwise(pts)):
        key = i == count // 2
        a, b = p + u * r, p + v * r
        d, e = p + u * (r + thick + 0.057 * key), p + v * (r + thick + 0.057 * key)
        k = Z * (depth + 0.04 * key)
        col = tint(c, [1, 0.93, 0.97, 1.02][i % 4])
        m.face([a + k, d + k, e + k, b + k], col, Z)
        m.face([a + k, b + k, b + back * Z, a + back * Z], col, -u)
        m.face([d + k, e + k, e + back * Z, d + back * Z], col, u)
        if key:
            for l, t, side in [(a, d, X), (b, e, -X)]:
                m.face([l + k, t + k, t + depth * Z, l + depth * Z], col, side)


def portal(m, r=0.68, y=0.2, color=TEAL):
    h = r * 2.46
    arch(m, 0, y, r, h, 0.216, TRIM, 11, r * 0.35, fill=DARK)
    for i in range(8):
        a = r * (i / 4 - 1) + 0.009
        b = a + r / 4 - 0.018

        def peak(x):
            return y + h + (r * r - x * x) ** 0.5 - 0.036

        m.face(
            [V(a, y, 0.056), V(b, y, 0.056), V(b, peak(b), 0.056), V(a, peak(a), 0.056)],
            tint(color, [1, 0.92, 1.045, 0.98][i % 4]),
            Z,
        )
    for v in (0.21, 0.8):
        panel(m, -0.18 * r, y + h * v, 0.102, 1.49 * r, 0.103, 0.058, IRON)
        for x in (-0.78, -0.18, 0.44):
            stud(m, x * r, y + h * v, 0.125, 0.041)
    disc(m, r * 0.54, y + 0.51 * h, 0.113, 0.109, IRON, 8, 0.06)
    m.cylinder((r * 0.54, y + 0.51 * h, 0.105), (r * 0.54, y + 0.51 * h, 0.213), 0.068, GOLD, 8)
    panel(m, 0, y / 2, 0.48, r * 3.2, y, 0.56, SHADE)


def lancet(m, x, y, r=0.27, h=1.05, shutters=False):
    arch(m, x, y, r, h, 0.153, SHADE, 7, 0.143, fill="392f37")
    hue = "ffcb73" if not shutters else "30404a"
    m.plane(V(x, y + h / 2, 0.048), r * 1.65, h - 0.074, [tint(hue, 0.82)] * 2 + [hue] * 2)
    if not shutters:
        panel(m, x, y + h / 2, 0.095, 0.05, h, 0.053, IRON)
    for i in range(1, 6 if shutters else 3):
        panel(
            m,
            x,
            y + h * i / (6 if shutters else 3),
            0.111,
            r * 1.91,
            0.094 if shutters else 0.055,
            0.072,
            CUT if shutters else IRON,
        )
    panel(m, x, y - 0.06, 0.226, r * 2 + 0.435, 0.15, 0.251, TRIM)


def slit(m, x, y, h=0.72):
    panel(m, x, y, 0.052, 0.21, h, 0.09, FOOT)
    m.plane(V(x, y, 0.066), 0.129, h - 0.067, "342b30")
    for s in BOTH:
        panel(m, x, y + s * h * 0.5, 0.115, 0.41, 0.094, 0.137, TRIM)


def pennant(m, p, length=1, c=RED):
    for side in BOTH:
        for i in range(2):
            a, b = [p + V(j * 0.45 * length, [0, 0.073, -0.035][j], 0.094 * (j % 2)) for j in (i, i + 1)]
            m.face(
                [a, b, b - Y * (0.34 - i * 0.17) * length, a - Y * (0.51 - i * 0.17) * length],
                tint(c, 1 - 0.11 * i),
                side * Z,
            )


def finial(m, y, h, flag=False):
    m.cylinder(Y * y, Y * (y + h), 0.039, IRON, 8)
    m.lathe(
        Y * (y + h * 0.46),
        [(0.064, -0.235), (0.176, -0.068), (0.18, 0.044), (0.117, 0.152), (0.044, 0.195)],
        10,
        GOLD,
    )
    if flag:
        cloth = Mesh()
        pennant(cloth, Y * (y + h - 0.03), min(1, h * 0.7), GOLD if flag == "vane" else RED)
        m.put(cloth, R=rot(-25))


def cone(m, r, y, h, n=8, rows=12, colors=SLATES, hips=False):
    """Overlapping skirts, with separate shaded tile faces on broad facets."""
    rng = Random(3)
    for j in range(rows):
        a = r * (1 - j / rows)
        b = r * (1 - (j + 1) / rows)
        yy = y + h * j / rows
        for i in range(n):
            R = rot(360 * i / n)
            u = R @ X * tan(pi / n)
            z = R @ Z
            d = 0.038 if j else 0.005
            l = (a + d) * (z - u) + Y * yy
            t = (b + 0.006) * (z - u) + Y * (yy + h / rows)
            w = 2 * (a + d) * u
            q = 2 * (b + 0.006) * u
            # The projecting butt returns to the head of the previous course.
            m.face(
                [l, l + w, l + w - (z + u) * 0.04 - Y * 0.059, l - (z - u) * 0.04 - Y * 0.059],
                tint(colors[0], 0.66),
                z - Y,
            )
            k = max(1, round(2 * a * tan(pi / n) / 0.51))
            for v in range(k):
                c = rng.choice(colors)
                m.face(
                    [l + w * v / k, l + w * (v + 1) / k, t + q * (v + 1) / k, t + q * v / k],
                    [tint(c, 1.08)] * 2 + [tint(c, 0.83)] * 2,
                    z + Y,
                )
            if hips and not j:
                m.cylinder(
                    (z + u) * (r + 0.042) + Y * y, (z + u) * 0.017 + Y * (y + h), 0.062, "628784", 6
                )
    course(m, y - 0.15, 0.16, r + 0.016, INK, n)


def bell_stage(clock=False):
    m = Mesh()
    shaft(m, 1.6, 0.25, 6)
    course(m, 0, 0.13, 1.75, FOOT)
    course(m, 0.13, 0.15, 1.76, TRIM, 4, 1.63)
    for angle in SIDES:
        f = Mesh()
        if angle == 180:
            lancet(f, 0, 2.11, 0.355, 1.52)
        if angle == 90:
            for i in range(3):
                slit(f, (i - 1) * 0.74, 1.16 + i * 1.6)
        if angle == 0:
            for s in BOTH:
                lancet(f, s * 0.403, 2.07, 0.247, 1.37)
        if angle == -90 and clock:
            clock_face(f, V(0, 3.38, 0.131), 0.958, 10, 8, TEAL)
        elevation(m, f, angle, 1.6)
    return m


def foot(m, r, h, n=4):
    course(m, 0, 0.36, r + 0.45, FOOT, n)
    course(m, 0.36, 0.15, r + 0.46, SHADE, n, r + 0.37)
    course(m, 0.51, 0.53, r + 0.37, LIME, n, r + 0.19)
    course(m, 1.04, 0.19, r + 0.24, TRIM, n, r + 0.023)
    shaft(m, r, 1.23, h, n)
    f = Mesh()
    portal(f)
    panel(f, 0, 0.936, 0.02, 1.81, 1.872, 0.51, SHADE)
    # Return the projecting stone porch to the wall on a sloping hood.
    for i in range(10):
        a, b = [V(0.907 * cos(j * pi / 10), 1.873 + 0.907 * sin(j * pi / 10), 0) for j in (i, i + 1)]
        f.face([a + 0.03 * Z, b + 0.03 * Z, b - Z * 0.49, a - Z * 0.49], SHADE, a + b - 3.746 * Y)
    elevation(m, f, 180, r + 0.474)
    l = Mesh()
    lantern(l, 1.185, 2.33, False)
    elevation(m, l, 180, r)
    return m


def bell_base():
    m = Mesh()
    foot(m, 1.6, 7)
    for angle in (0, 90):
        f = Mesh()
        if angle:
            for i in range(3):
                slit(f, (i - 1) * 0.74, 2 + i * 1.67)
        else:
            lancet(f, 0, 3.65)
        elevation(m, f, angle, 1.6)
    return m


def belfry():
    m = Mesh()
    course(m, 0, 0.18, 1.81, FOOT)
    course(m, 0.18, 0.18, 1.84, TRIM)
    for x in BOTH:
        for z in BOTH:
            for j, (y, h, w, c) in enumerate(
                [(0.36, 0.25, 0.74, SHADE), (0.61, 2.13, 0.59, LIME), (2.74, 0.2, 0.689, TRIM)]
            ):
                m.box((1.319 * x, y + h / 2, z * 1.319), (w, h, w), c)
    for angle in SIDES:
        f = Mesh()
        # Arc spandrels connect the piers to the ring beam.
        for i in range(12):
            a, b = [V(cos(pi * j / 12), 2.94 + sin(pi * j / 12), 0) for j in (i, i + 1)]
            pts = [a, b, V(b[0], 4.18, 0), V(a[0], 4.18, 0)]
            f.face(pts, LIME, Z)
            f.face([v - 0.53 * Z for v in pts], SHADE, -Z)
        for s in BOTH:
            f.box((s * 1.305, 3.56, -0.305), (0.61, 1.24, 0.61), LIME, skip="Xx")
        arch(f, 0, 0.56, 1, 2.38, 0.115, TRIM, 11, 0.21, -0.55)
        elevation(m, f, angle, 1.61)
    course(m, 4.16, 0.185, 1.738, FOOT)
    course(m, 4.345, 0.176, 1.805, TRIM)
    m.box((0, 3.29, 0), (2.57, 0.246, 0.26), OAK)
    for s in BOTH:
        m.box((s * 1.12, 3.071, 0), (0.244, 0.232, 2.637), CUT)
        for t in BOTH:
            m.beam((s * 1.125, 2.267, t * 1.114), (s * 1.125, 3.034, t * 0.514), 0.136, 0.16, OAK, X)
        m.box((s * 1.12, 3.295, 0), (0.115, 0.26, 0.288), IRON)

    for x in BOTH:
        m.box((x * 0.425, 3.29, 0), (0.114, 0.29, 0.301), IRON)
    m.lathe(
        Y * 1.14,
        [
            (0.902, 0.11),
            (0.918, 0.21),
            (0.718, 0.377),
            (0.596, 0.74),
            (0.535, 1.324),
            (0.41, 1.47),
            (0.126, 1.561),
            (0.126, 2.1),
        ],
        16,
        "c88738",
    )
    for r, y in [(0.893, 1.335), (0.61, 1.87), (0.56, 2.4)]:
        m.cylinder(Y * y, Y * (y + 0.072), r, GOLD, 16)
    m.cylinder(Y * 0.946, Y * 1.31, 0.154, IRON)
    pitched(
        m,
        3.29,
        3.25,
        3.78,
        [(2.13 * (1 - i / 8), 4.55 + 2.445 * i / 8) for i in range(9)],
        SLATES,
        LIME,
        across=True,
        bottom=4.505,
    )
    for s in BOTH:
        f = Mesh()
        disc(f, 0, 5.606, 0.08, 0.366, FOOT, 12, 0.112)
        disc(f, 0, 5.606, 0.105, 0.253, TEAL, 12)
        stud(f, 0, 5.606, 0.133, 0.103)
        for j in BOTH:
            f.beam((0, 6.91, 0.21), (j * 2.081, 4.517, 0.21), 0.175, 0.21, TRIM, Z)
        elevation(m, f, s * 90, 1.645)
    v = Mesh()
    finial(v, 6.92, 0.9, "vane")
    m.put(v, -X * 1.46)
    return m


def merlons(m, r, y, count=4, n=4, depth=0.44, h=0.61):
    for i in range(n):
        f = Mesh()
        span = 2 * r * tan(pi / n)
        pitch = span / count
        for j in range(count):
            x = pitch * (j + 0.5) - span / 2
            w = pitch * 0.59
            f.box((x, y + h / 2, -depth / 2), (w, h, depth), LIME, skip="yY")
            f.box((x, y + h + 0.067, -depth / 2), (w + 0.078, 0.134, depth + 0.06), TRIM)
        elevation(m, f, i * 360 / n, r)


def church():
    m = Mesh()
    foot(m, 2.1, 12)
    for y in (4.47, 8.1, 11.84):
        course(m, y, 0.14, 2.223, FOOT)
        course(m, y + 0.14, 0.144, 2.25, TRIM, 4, 2.14)
    for a in SIDES:
        f = Mesh()
        for s in BOTH:
            lancet(f, s * 0.641, 9.17, 0.369, 1.52, True)
        if a == 180:
            clock_face(f, V(0, 6.46, 0.15), 1.131, 10, 8, TEAL)
        else:
            lancet(f, 0, 5.49, 0.361, 1.18)
            for s in BOTH:
                slit(f, s * 0.69, 2.86)
        elevation(m, f, a, 2.1)
    course(m, 12.124, 0.176, 2.154, SHADE)
    merlons(m, 2.14, 12.3, h=0.424)
    return m


def church_roof(high):
    m = Mesh()
    r = 1.639
    course(m, 0, 0.245, r, FOOT, 8 if high else 4)
    cone(m, r, 0.272, 6.83 if high else 2.33, 8 if high else 4, 17 if high else 8, hips=True)
    if high:
        finial(m, 7, 1.037)
        # Folded gilt rooster with swept tail and beak.
        for s in BOTH:
            for x, y, w, h, a in [
                (0.01, 7.907, 0.465, 0.218, 16),
                (-0.17, 8.009, 0.168, 0.253, 0),
                (0.245, 8.014, 0.255, 0.108, 38),
                (0.267, 7.903, 0.223, 0.089, 7),
            ]:
                m.plane(V(x, y, s * 0.022), w, h, GOLD, s * Z, rot(a, Z) @ X)
            m.face(
                [V(-0.245, 8.086, s * 0.022), V(-0.377, 8.033, s * 0.022), V(-0.245, 8, s * 0.022)],
                GOLD,
                s * Z,
            )
    else:
        finial(m, 2.477, 0.61)
    return m


def lighthouse(band):
    m = Mesh()
    rng = Random(6)
    n = 16
    course(m, 0, 0.942, 2.17, FOOT, n, 2.001)
    for i in range(n):
        R = rot(22.5 * i)
        if i not in (6, 7, 8, 9):
            m.lathe(
                R @ Z * 2.014,
                [(0.414, 0), (0.396, 0.195), (0.279, rng.uniform(0.313, 0.567)), (0.143, 0.633)],
                6,
                tint(SHADE, rng.uniform(0.83, 1.13)),
                phase=i,
            )
    course(m, 0.942, 0.134, 2.046, SHADE, n)
    white = "f4e1be"

    def radius(y):
        return 1.79 - (y - 1.07) * 0.065

    for a, b, c in [(1.076, 5.37, white), (5.37, 6.94, band), (6.94, 9.42, white)]:
        course(m, a, b - a, radius(a), c, n, radius(b))
    for y in (1.065, 5.37, 6.94, 9.23):
        course(m, y, 0.084, radius(y) + 0.037, TRIM if y != 9.23 else INK, n)
    f = Mesh()
    portal(f, 0.562, 0.12, RED)
    panel(f, 0, 0.749, 0.019, 1.511, 1.498, 0.39, SHADE)
    f.cylinder((0, 1.49, -0.35), (0, 1.49, 0.022), 0.751, SHADE, 18)
    l = Mesh()
    l.put(f, Y * 1.032)
    l.box((0, 0.576, 0.44), (1.541, 1.152, 0.846), SHADE)
    for i in range(6):
        h = 0.192 * (6 - i)
        l.box((-0.92 - 0.294 * i, h / 2, 0.44), (0.294, h, 0.834), FOOT, skip="Y")
        l.box((-0.92 - 0.294 * i, h - 0.044, 0.44), (0.291, 0.108, 0.857), TRIM)
    for x, h in [(0.69, 1.152), (-0.771, 1.152), (-1.54, 0.702), (-2.45, 0.192)]:
        l.cylinder((x, h - 0.09, 0.811), (x, h + 0.727, 0.811), 0.035, IRON, 6)
    for a, b in [
        ((0.69, 1.861, 0.811), (-0.771, 1.861, 0.811)),
        ((-0.771, 1.861, 0.811), (-2.45, 0.897, 0.811)),
    ]:
        l.cylinder(a, b, 0.051, INK, 8)
    for x, h in [(0.69, 1.152), (-0.771, 1.152), (-2.45, 0.192)]:
        l.cylinder((x, h + 0.7, 0.811), (x, h + 0.799, 0.811), 0.061, GOLD, 8)
    elevation(m, l, 180, 1.8)
    for i in range(7):
        y = (2.95, 3.72, 4.486, 5.829, 7.23, 7.82, 8.445)[i]
        f = Mesh()
        lancet(f, 0, 0, 0.18, 0.424)
        R = rot(90 - i * 67.5)
        m.put(f, Y * y + R @ Z * radius(y), R @ rot(-3.72, X))
    for i in range(12):
        R = rot(i * 30)
        m.beam(Y * 9.031 + R @ Z * 1.182, Y * 9.798 + R @ Z * 1.822, 0.149, 0.177, INK, R @ X)
    for y, h, r, t, c in [
        (9.39, 0.388, 1.3, 1.684, FOOT),
        (9.778, 0.183, 1.997, 1.997, INK),
        (9.961, 0.088, 1.962, 1.962, TEAL),
        (10.049, 0.292, 1.307, 1.307, INK),
        (10.341, 0.092, 1.356, 1.356, GOLD),
    ]:
        course(m, y, h, r, c, n, t)
    for i in range(16):
        a, b = [rot(22.5 * j) @ Z * 1.837 for j in (i, i + 1)]
        m.cylinder(a + 10 * Y, a + 10.983 * Y, 0.044, IRON, 6)
        for y, r, c in [(10.495, 0.023, IRON), (10.94, 0.054, INK)]:
            m.cylinder(a + y * Y, b + y * Y, r, c, 6, caps=False)
    m.lathe(
        Y * 10.42, [(1.178, 0, "ffb449"), (1.178, 0.743, "ffef9f"), (1.178, 1.687, "ffd060")], 12, LIGHT
    )
    for i in range(12):
        R = rot(i * 30)
        m.box(R @ Z * 1.181 + Y * 11.27, (0.101, 1.699, 0.12), INK, R=R)
    for y in (10.51, 11.46, 12.071):
        course(m, y, 0.052, 1.158, TEAL, 12)
    course(m, 12.105, 0.163, 1.351, INK, 12)
    course(m, 12.182, 0.049, 1.365, GOLD, 12)
    m.lathe(
        Y * 12.268, [(1.331, 0), (1.162, 0.317), (0.79, 0.632), (0.304, 0.809), (0.131, 0.861)], 16, TEAL
    )
    finial(m, 13, 0.998, "vane")
    return m


def models():
    base = bell_base()
    crown = belfry()
    plain = bell_stage()
    clock = bell_stage(True)
    yield (
        "slender-bell-tower",
        {
            "clock": Mesh().put(base).put(clock, Y * 7).put(crown, Y * 13),
            "plain": Mesh().put(base).put(plain, Y * 7).put(crown, Y * 13),
        },
    )
    yield "bell-tower-stage", {"base": base, "shaft": plain, "clock": clock, "belfry": crown}
    body = church()
    spire, cap = church_roof(True), church_roof(False)
    yield (
        "church-tower",
        {
            "spire": Mesh().put(body).put(spire, Y * 12.3),
            "pyramid": Mesh().put(body).put(cap, Y * 12.3),
            "battlements": body,
        },
    )
    yield "church-tower-roof", {"spire": spire, "pyramid": cap}
    yield (
        "lighthouse",
        {
            k: lighthouse(c)
            for k, c in zip(
                ("red", "blue", "ochre", "black", "plain"),
                ("ba2937", "22628a", "d38a31", "39353a", "f4e1be"),
            )
        },
    )


def export(build, limit=6000):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    root = args.output.resolve()
    if (Path(__file__).resolve().parents[2] / "kit") in (root, *root.parents):
        parser.error("Choose a directory outside kit/")
    for name, states in build():
        key = "wk-" + name
        if args.ids and key not in args.ids:
            continue
        for j, (state, m) in enumerate(states.items()):
            count = sum(len(p) - 2 for p, *_ in m.faces)
            print(key, state, count, flush=True)
            if count >= limit:
                raise ValueError(key)
            # Soft meshes set their own contact shading.
            if not isinstance(m, Soft):
                m.ao = 0.39
            data = m.glb(key + "-" + state)
            assert len(data) < 2000000
            path = root / key / (f"states/{state}.glb" if j else "model.glb")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


if __name__ == "__main__":
    export(models)

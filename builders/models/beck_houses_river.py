"""Beckford river trades. Build through beck_houses.py.

The maltings and sail loft use the same plank stock cut to the wall and gable
profiles. Whole buildings face +Z. Each elevation is modelled at local Z=0.
"""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
import town_finish as town
from beck_houses_detail import (
    BRASS,
    BRICK,
    COAL,
    GILT,
    IVORY,
    PITCH,
    SAGE,
    SANDSTONE,
    SCARLET,
    field,
    finish,
    lantern,
    pitched,
    rainpipe,
)
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, uvbox
from streets import threshold
from thimblewick import BOTH, CUT, DARK, OAK, disc, stud

TAR = "574340"
HEMP = "cca269"
MALT = "a45834"
RED = "9b4433"
CEDAR = "9a673f"
REEF = "255950"
CELADON = "86a990"


def siding(m, wall, bottom, far):
    """Run real planks up to each cut in the gable, spanning whole courses."""
    faces = m.faces
    m.faces = []
    elevations = {}
    for f in faces:
        p, c, _, _, n, _ = f
        if abs(n[1]) > 0.01 or not np.allclose(c[0], rgb(wall)):
            m.faces.append(f)
            continue
        elevations.setdefault(tuple(np.round(n)), []).extend(p)
    for direction, points in elevations.items():
        n = np.array(direction)
        run = X if abs(n[0]) < 0.5 else Z
        seat = n * float(n @ points[0])
        # The end boards are clipped to the exact height samples from the roof.
        outline = {}
        for p in points:
            h = p[1]
            outline[h] = max(abs(p @ run), outline.get(h, 0))
        heights = sorted(outline)
        widths = [outline[h] for h in heights]
        pitch = 0.334 if far else 0.237
        for j, low in enumerate(np.arange(bottom, heights[-1], pitch)):
            high = min(low + pitch, heights[-1])
            levels = [low] + [h for h in heights if low + 1e-7 < h < high - 1e-7] + [high]
            for a, b in pairwise(levels):
                w, u = np.interp([a, b], heights, widths)
                pts = [seat - w * run + Y * a, seat + w * run + Y * a, seat + u * run + Y * b]
                if u > 0.0001:
                    pts.append(seat - u * run + Y * b)
                q = np.array(pts)
                t = (q[:, 1] - low) / pitch
                uv = np.column_stack((123 + (q @ run) * 36, 163 + 34 * t))
                col = tint(wall, (1.08, 1.03, 0.993, 1.12, 1, 0.985)[j % 6])
                m.face(q, (1 - 0.206 * t)[:, None] * col, n, uv=uv)


class QuayHouse:
    def __init__(self, w, d, h, rise, base, color, tiles, far):
        self.w, self.d, self.h = w, d, h
        self.body = Mesh(ao=0.213)
        self.front, self.right, self.back, self.left = self.walls = [Mesh() for _ in range(4)]
        self.peak = pitched(self.body, w, d, h, rise, color, tiles, far, bottom=base, sweep=0.69)
        siding(self.body, color, base, far)
        self.body.box((0, (base + 0.09) / 2, 0), (w, base - 0.09, d), BRICK, skip="yY")
        for p, c, uv, _, n, _ in self.body.faces:
            if np.array_equal(c[0], rgb(BRICK)):
                q = p[:, 0 if abs(n[2]) > 0.5 else 2]
                uv[:, 0] = 127.5 + 37 * q
                uv[:, 1] = 509 - 28 * p[:, 1]
        town.ashlar(self.body, w + 0.109, d + 0.109, 0.26, 0.13, "988172")
        for y, dy, col, t in [(base, 0.178, OAK, 0.18), (h - 0.108, 0.164, DARK, 0.157)]:
            self.band(y, dy, col, t)
        for i in BOTH:
            for j in BOTH:
                self.body.box(
                    (i * (w / 2 - 0.038), (0.5 * (base + h)), j * (d / 2 - 0.038)),
                    (0.185, h - base - 0.039, 0.185),
                    DARK,
                )
        self.far = far

    def band(self, y, dy, col, out):
        self.body.box((0, y, 0), (self.w + out, dy, self.d + out), col, skip="y" if y < 0.35 else "")

    def done(self):
        for i, a in enumerate(self.walls):
            r = rot(90 * i)
            self.body.put(a, r @ Z * ((self.w if i % 2 else self.d) / 2), r)
        return finish(self.body, self.far)


def mill_light(m, x, y, w, h, paint, far, *, lintel=IVORY, split=False):
    """Small glazed lights with a stone sill and a header in contrasting brick."""
    field(m, x, y, 0.085, w + 0.06, h + 0.076, DARK)
    field(m, x, y, 0.134, w, h, paint)
    for i in BOTH if split else (0,):
        u = x + i * w * 0.235
        m.plane(
            V(u, y, 0.145), (0.432 if split else 0.852) * w, h - 0.169, "ffffff", uv=uvbox(346, 4, 71, 111)
        )
    if not far:
        field(m, x, y, 0.198, 0.075 if split else 0.045, h - 0.049, paint)
        field(m, x, y, 0.184, w - 0.033, 0.07, paint)
    field(m, x, y - h / 2 - 0.044, 0.237, w + 0.218, 0.119, lintel)
    field(m, x, y + h / 2 + 0.084, 0.142, w + 0.183, 0.145, lintel)


def plank_pair(m, x, base, w, h, paint, frame, far, *, cross=False):
    """Twin loading leaves with a stop, rebated sideposts and forged pintles."""
    y = base + h * 0.5
    field(m, x, y, 0.098, w + 0.114, h + 0.081, DARK)
    for side in BOTH:
        u = x + side * w * 0.25
        count = 3 if far else 6
        pw = (w / 2 - 0.025) / count
        for i in range(count):
            dx = pw * (i - (count - 1) / 2)
            v = (1.051, 0.998, 1.077, 1.093, 0.94, 1)[(i * side) % 6]
            m.plane(
                V(u + dx, y, 0.119),
                pw - 0.008,
                h - 0.012,
                tint(paint, v),
                uv=np.roll(uvbox(2 + i * 18, 163, 105, 39), 1, axis=0),
            )
        field(m, x + side * (w / 2 + 0.092), y, 0.187, 0.211, h + 0.045, frame)
        for j in BOTH:
            v = y + h * 0.377 * j
            field(m, u, v, 0.177, w * 0.48, 0.114, frame)
            field(m, x + side * w * 0.389, v, 0.213, w * 0.252, 0.069, COAL)
            if not far:
                stud(m, x + side * w * 0.294, v, 0.227, 0.027)
        if cross:
            for k in (-1, 1) if not far else (1,):
                a = V(u - side * w * 0.198, y - h * 0.377 * k, 0.149 + 0.008 * k)
                b = V(u + side * w * 0.198, y + h * 0.377 * k, 0.149 + 0.008 * k)
                m.beam(a, b, 0.084, 0.107, frame, Z)
        if not far:
            disc(m, x + side * 0.119, y - 0.09, 0.202, 0.063, COAL, 8, 0.114)
            stud(m, x + side * 0.119, y - 0.09, 0.226, 0.046)
    field(m, x, y, 0.167, 0.057, h - 0.017, frame)
    field(m, x, base + h + 0.089, 0.217, w + 0.477, 0.191, frame)


def loading_arch(a, far):
    """A shallow segmental brick arch over the main receiving doors."""
    w = 2.614
    plank_pair(a, 0, 0.12, w, 2.256, RED, PITCH, far, cross=True)
    threshold(a, 0, w + 0.197, 0.387, 0.12)
    n = 9 if far else 15

    def arc(i, k):
        t = -1 + i * 2 / n
        return V((1.503 + 0.19 * k) * t, 2.553 + 0.367 * (1 - t * t) + 0.193 * k, 0.153)

    for j in range(n):
        p, q, r, s = arc(j, 0), arc(j + 1, 0), arc(j + 1, 1), arc(j, 1)
        top_color = (IVORY, SANDSTONE, "c9966d")[j % 3]
        for poly, col, norm in [
            ([p, q, r, s], top_color, Z),
            ([p - Z * 0.176, p, q, q - Z * 0.176], MALT, -Y),
            ([r - Z * 0.176, r, s, s - Z * 0.176], RED, Y),
        ]:
            a.face(poly, col, norm)
        if j in (0, n - 1):
            u, v = (p, s) if j == 0 else (q, r)
            a.face([u, v, v - Z * 0.176, u - Z * 0.176], CUT, X * (-1 if j == 0 else 1))
        a.face([p - Z * 0.082, q - Z * 0.082, V(q[0], 2.534, 0.071), V(p[0], 2.534, 0.071)], PITCH, Z)
    for k in range(-3, 4):
        a.plane(V(k * 0.247, 2.657, 0.092), 0.178, 0.111, GILT)


def crane(a, far):
    """A malt hoist at rest. The fall wraps a sheave between the cheeks."""
    # The jetty floor is borne by two raking braces from the middle beam.
    field(a, 0, 6.398, 0.941, 2.232, 0.204, OAK)
    for s in BOTH:
        a.beam((s * 0.869, 5.424, 0.028), (s * 0.869, 6.341, 0.856), 0.149, 0.16, DARK, X)
        field(a, s * 0.878, 6.265, 0.974, 0.186, 0.14, CUT)
        field(a, s * 0.903, 7.663, 0.895, 0.165, 2.485, PITCH)
        field(a, s * 0.612, 7.685, 0.869, 0.381, 2.344, TAR)
    # Gable roof and cheeks meet inside the larger face. Glazing above the hatch
    # stays clear of the moving sack and rope.
    stub = Mesh()
    pitched(stub, 1.948, 1.009, 8.848, 1.142, TAR, "a34f39", True, bottom=6.409, sweep=0.41)
    siding(stub, TAR, 6.409, far)
    a.put(stub, V(0, 0, 0.312))
    cap = Mesh()
    plank_pair(cap, 0, 6.51, 1.236, 1.644, MALT, PITCH, far, cross=True)
    field(cap, 0, 8.564, 0.191, 1.798, 0.169, OAK)
    for s in BOTH:
        field(cap, 0.529 * s, 8.871, 0.106, 0.12, 0.552, OAK)
    cap.plane(V(0, 8.883, 0.066), 0.901, 0.393, "ffffff", uv=uvbox(265, 7, 64, 73))
    field(cap, 0, 9.091, 0.128, 1.239, 0.083, OAK)
    for k in BOTH:
        field(cap, k * 0.157, 8.878, 0.113, 0.04, 0.433, PITCH)
    a.put(cap, Z * 0.818)
    field(a, 0, 8.512, 1.426, 0.208, 0.186, CUT)
    for s in BOTH:
        a.box((s * 0.116, 8.316, 1.251), (0.046, 0.458, 0.13), COAL)
    p = V(0, 8.172, 1.251)
    a.cylinder(p - X * 0.179, p + X * 0.179, 0.058, BRASS, 6)
    a.cylinder(p - X * 0.091, p + X * 0.091, 0.143, PITCH, 10)
    # Outer fall hangs in front of all landing cills, inside the 4.5 m limit.
    line = [V(0, 6.454, 1.078), V(0, 8.172, 1.078)]
    for t in np.linspace(0, pi, 8)[1:]:
        line.append(p + V(0, 0.171 * sin(t), -0.171 * cos(t)))
    line.append(V(0, 5.602, 1.422))
    a.pipe(line, 0.023, HEMP, 4, smooth=False)
    a.cylinder((0, 5.504, 1.422), (0, 5.662, 1.422), 0.05, BRASS, 6)
    a.pipe(
        [
            V(x, y, 1.412)
            for x, y in [
                (0, 5.583),
                (0, 5.477),
                (0.084, 5.408),
                (0.079, 5.326),
                (-0.011, 5.278),
                (-0.108, 5.351),
                (-0.109, 5.413),
            ]
        ],
        0.031,
        COAL,
        5,
        smooth=False,
    )
    a.box((0, 6.472, 0.98), (0.135, 0.125, 0.214), COAL)


def maltings(far):
    """Weathered bonded brick and a tarred loft over the waterside loading bays."""
    shell = QuayHouse(5.90, 6.02, 8.343, 3.288, 5.863, TAR, "bd5330", far)
    f, r, b, l = shell.walls
    shell.band(3.244, 0.155, "9c6347", 0.139)
    if not far:
        shell.band(3.35, 0.062, SANDSTONE, 0.083)
    town.stack(shell.body, -0.94, -1.766, 8.36, shell.peak + 0.502, not far)
    if far:
        for s in BOTH:
            p = V(-0.94 + 0.192 * s, shell.peak + 0.502, -1.766)
            shell.body.cylinder(p - Y * 0.03, p + Y * 0.45, 0.129, RED, 5)
    loading_arch(f, far)
    plank_pair(f, 0, 3.418, 1.766, 1.918, RED, PITCH, far, cross=True)
    field(f, 0, 3.418, 0.361, 2.324, 0.134, IVORY)
    crane(f, far)
    for s in BOTH:
        mill_light(f, s * 2.162, 1.748, 0.728, 1.204, PITCH, far)
        mill_light(f, s * 2.126, 4.369, 0.761, 1.394, PITCH, far)
        mill_light(f, s * 2.044, 7.11, 0.794, 1.122, OAK, far, lintel=CUT)
        if not far:
            disc(f, s * 2.662, 3.772, 0.103, 0.136, COAL, 8, 0.116)
            stud(f, s * 2.662, 3.772, 0.125)
    for side in (r, l):
        for x in (-1.873, 0, 1.873):
            mill_light(side, x, 1.651, 0.818, 1.195, PITCH, far)
            mill_light(side, x, 4.537, 0.871, 1.299, PITCH, far)
            if x:
                mill_light(side, x, 7.062, 0.812, 1.056, DARK, far, lintel=CUT)
        # Loft louvres admit air to the grain floor.
        field(side, 0, 7.023, 0.092, 1.172, 0.842, CUT)
        field(side, 0, 7.023, 0.107, 1.016, 0.703, DARK)
        for y in np.linspace(6.727, 7.298, 4 if far else 6):
            field(side, 0, y, 0.164, 0.998, 0.054, OAK)
        rainpipe(side, 2.666, 8.018, 0.246, far)
    plank_pair(b, -0.86, 0.125, 2.107, 2.38, PITCH, OAK, far)
    threshold(b, -0.86, 2.304, 0.402, 0.125)
    mill_light(b, 1.579, 1.625, 1.104, 1.23, COAL, far, split=True)
    for s in BOTH:
        mill_light(b, s * 1.369, 4.456, 1.408, 1.392, COAL, far, split=True)
        mill_light(b, s * 1.437, 7.151, 1.276, 1.267, CUT, far, split=True, lintel=DARK)
    lantern(b, 0.529, 2.431, far, 0.406)
    mill_light(b, 0, 9.128, 1.376, 1.142, OAK, far, split=True, lintel=CUT)
    return shell.done()


def vane(m, x, y, z, far):
    """A copper weather vane in the shape of a clinker-built sailing boat."""
    p = V(x, y, z)
    m.cylinder(p - Y * 0.527, p + Y * 0.883, 0.03, COAL, 6)
    m.lathe(p, [(0.122, -0.225), (0.128, -0.103), (0.066, -0.011), (0.044, 0.038)], 6, BRASS)
    hull = [V(-0.53, 0.184, 0), V(0.534, 0.198, 0), V(0.352, 0.044, 0), V(-0.348, 0.044, 0)]
    sails = [
        [V(-0.429, 0.249, 0), V(-0.018, 0.819, 0), V(-0.018, 0.249, 0)],
        [V(0.018, 0.238, 0), V(0.018, 0.69, 0), V(0.36, 0.235, 0)],
    ]
    for i, panel in enumerate([hull, *sails]):
        for k in BOTH:
            m.face([p + pt + k * Z * 0.015 for pt in panel], BRASS if i == 0 else GILT, Z * k)
        for a, b in pairwise(panel + panel[:1]):
            n = V(-(b - a)[1], (b - a)[0], 0)
            m.face([p + a + Z * 0.015, p + b + Z * 0.015, p + b - Z * 0.015, p + a - Z * 0.015], BRASS, n)
    m.cylinder(p - X * 0.386 + Y * 0.214, p + X * 0.381 + Y * 0.214, 0.044, BRASS, 5)
    if not far:
        m.cylinder(p + Y * 0.847, p + Y * 0.921, 0.053, GILT, 7)


def companion(a, x, y, far):
    """A small ring buoy hung beside the boathouse door."""
    p = V(x, y, 0.143)
    a.box((x, y + 0.285, 0.077), (0.092, 0.278, 0.162), PITCH)
    n = 12 if far else 24
    for i in range(n):
        mat = IVORY if (i % (n // 4)) < n // 12 else SCARLET
        u, v = [V(cos(t * 2 * pi / n), sin(t * 2 * pi / n), 0) for t in (i, i + 1)]
        for a0, b0, z0, z1, normal in [
            (0.371, 0.39, 0, 0.061, u),
            (0.39, 0.341, 0.061, 0.097, u + Z),
            (0.341, 0.26, 0.097, 0.097, Z),
            (0.26, 0.207, 0.097, 0.047, Z - u),
            (0.207, 0.21, 0.047, 0, -u),
            (0.21, 0.371, 0, 0, -Z),
        ]:
            if far and z0 == 0 and z1 == 0:
                continue
            a.face(
                [p + u * a0 + Z * z0, p + v * a0 + Z * z0, p + v * b0 + Z * z1, p + u * b0 + Z * z1],
                mat,
                normal,
            )
    if not far:
        knots = [
            p + V(0.456 * cos(t), 0.456 * sin(t), 0.05) for t in np.linspace(0, 2 * pi, 12, endpoint=False)
        ]
        a.pipe(knots, 0.016, HEMP, 4, closed=True, smooth=False)
        for j in range(4):
            a.cylinder(
                p + V(0.29 * cos(j * pi / 2), 0.29 * sin(j * pi / 2), 0.048), knots[j * 3], 0.03, HEMP, 5
            )


def oars(a, far):
    """A rack for hanging and drying a matched set of red-tipped ash sweeps."""
    for x in (-1.044, 1.044):
        field(a, x, 1.687, 0.18, 0.146, 0.732, OAK)
        field(a, x, 1.456, 0.419, 0.131, 0.111, OAK)
        field(a, x, 1.908, 0.419, 0.114, 0.108, OAK)
        field(a, x, 1.773, 0.446, 0.094, 0.833, CUT)
    for i in BOTH:
        y = 1.783 + i * 0.226
        axis = X * i
        p = V(0, y, 0.293)
        a.cylinder(p - 2.095 * axis, p + 1.427 * axis, 0.061, CEDAR, 6)
        a.cylinder(p - 2.164 * axis, p - 1.893 * axis, 0.079, GILT, 6)
        blade = [
            (1.255, 0.066),
            (1.524, 0.142),
            (1.902, 0.164),
            (1.989, 0.16),
            (2.104, 0.138),
            (2.148, 0.114),
        ]
        for j, ((x, r), (u, s)) in enumerate(pairwise(blade)):
            for k in BOTH:
                c = (CEDAR, CEDAR, IVORY, SCARLET, SCARLET)[j]
                a.face(
                    [p + axis * x + Y * t * r + 0.051 * k * Z for t in BOTH]
                    + [p + axis * u + Y * t * s + 0.051 * k * Z for t in BOTH[::-1]],
                    c,
                    Z * k,
                )
                a.face(
                    [p + axis * x + Y * k * r + Z * t * 0.051 for t in BOTH]
                    + [p + axis * u + Y * k * s + Z * t * 0.051 for t in BOTH[::-1]],
                    c,
                    Y * k,
                )
        a.plane(p + axis * 2.148, 0.102, 0.228, SCARLET, axis)
        a.plane(p + axis * 1.255, 0.102, 0.132, CEDAR, -axis)
        if not far:
            a.cylinder(p - axis * 0.453, p - axis * 0.267, 0.072, HEMP, 7)


def folding_doors(a, far):
    """Boarded doors with six glazed lights and a long-bolted meeting stile."""
    w = 3.954
    for s in BOTH:
        x = s * w * 0.25
        field(a, x, 1.714, 0.152, w * 0.5 - 0.017, 2.973, REEF)
        count = 9 if not far else 6
        width = (w * 0.5 - 0.077) / count
        for j in range(count):
            u = x + width * (j + 0.5 - count * 0.5)
            a.plane(
                V(u, 1.321, 0.166),
                width - 0.017,
                1.998,
                tint("468377", (1.03, 0.967, 1.061, 0.932)[j % 4]),
                uv=np.roll(uvbox(13 + j * 16, 164, 91, 35), 1, axis=0),
            )
        for j in (0.347, 2.213, 3.063):
            field(a, x, j, 0.215, w * 0.5 - 0.023, 0.165, REEF)
        a.beam((x + s * 0.803, 0.385, 0.191), (x - s * 0.803, 2.162, 0.191), 0.079, 0.154, SAGE, Z)
        for j in (-1, 0, 1):
            u = x + j * 0.559
            field(a, u, 2.646, 0.228, 0.519, 0.697, DARK)
            a.plane(V(u, 2.646, 0.237), 0.456, 0.61, "ffffff", uv=uvbox(265, 17, 67, 94))
        field(a, s * (w / 2 + 0.055), 1.766, 0.285, 0.214, 3.155, OAK)
        field(a, s * 0.074, 1.738, 0.261, 0.139, 2.966, REEF)
        for j in (0.368, 2.208):
            field(a, s * 1.624, j, 0.294, 0.864, 0.094, COAL)
            disc(a, s * 1.252, j, 0.312, 0.086, COAL, 8)
            if not far:
                for k in range(3):
                    stud(a, s * (1.32 + k * 0.244), j, 0.32, 0.026)
    field(a, 0, 3.267, 0.324, 4.49, 0.216, OAK)
    field(a, 0, 1.256, 0.286, 0.458, 0.094, BRASS)
    disc(a, 0.05, 1.187, 0.329, 0.097, COAL, 8, 0.078)
    threshold(a, 0, 4.019, 0.358, 0.221)


def sail_loft(far):
    """Tide marks on the brick plinth, a long sailmaker's loft and dry doors."""
    shell = QuayHouse(6.35, 5.61, 4.203, 3.267, 0.882, CELADON, "536777", far)
    a, right, b, left = shell.walls
    # Keep the hinges outside the long tie beams of the main doors.
    folding_doors(a, far)
    companion(a, -2.624, 1.583, far)
    lantern(a, 2.572, 2.546, far, 0.59)
    for k in BOTH:
        field(a, k * 2.276, 2.41, 0.163, 0.139, 2.928, REEF)
        town.cut_beam(a, k * 2.226, 3.297, 0.241, 0.646, 0.831, -k, REEF, 0.266)
        field(a, k * 1.478, 4.718, 0.182, 0.141, 1.511, REEF)
        field(a, k * 1.478, 4.125, 0.219, 0.223, 0.143, DARK)
    field(a, 0, 3.956, 0.193, 6.212, 0.196, REEF)
    mill_light(a, 0, 4.753, 2.591, 1.126, IVORY, far, split=True, lintel=REEF)
    field(a, 0, 5.457, 0.256, 2.941, 0.154, REEF)
    # A round attic vent and the lintel beneath it.
    disc(a, 0, 6.438, 0.127, 0.426, REEF, 14, 0.171)
    disc(a, 0, 6.438, 0.16, 0.327, DARK, 14)
    for j in (-1, 0, 1):
        field(a, 0, 6.438 + j * 0.162, 0.189, 0.596 - 0.086 * abs(j), 0.062, CUT)
    for s in BOTH:
        a.beam((s * 2.811, 4.235, 0.097), (s * 1.594, 5.361, 0.097), 0.213, 0.136, REEF, Z)
        field(a, s * 1.428, 3.651, 0.177, 0.192, 0.437, CUT)
    vane(shell.body, 0, shell.peak + 0.301, 0.542, far)

    # Sweeps dry on the sunny side. Two long windows light the sail bench.
    oars(right, far)
    for side in (right, left):
        for i in BOTH:
            mill_light(side, i * 1.193, 2.977, 1.675, 1.082, IVORY, far, split=True, lintel=REEF)
        rainpipe(side, -2.368, 3.924, 0.217, far)
        for k in (-2.527, 0, 2.527):
            field(side, k, 2.433, 0.121, 0.145, 2.885, REEF)
    # A low shelter for coils of working rope on the opposite wall.
    field(left, 0, 1.204, 0.29, 3.958, 0.138, DARK)
    for i in (-1, 0, 1):
        x = i * 1.213
        p = V(x, 1.433, 0.272)
        left.cylinder(p - 0.262 * Z, p + 0.16 * Z, 0.051, CUT, 6)
        for k in range(1 if far else 3):
            knots = [
                p + V(0.277 * cos(t), 0.422 * sin(t) - 0.372, 0.038 * k)
                for t in np.linspace(0, 2 * pi, 10, endpoint=False)
            ]
            left.pipe(knots, 0.03, HEMP, 4, closed=True, smooth=False)
        field(left, x, 1.514, 0.418, 0.093, 0.214, CUT)

    plank_pair(b, 0, 0.146, 1.864, 2.661, MALT, OAK, far, cross=True)
    threshold(b, 0, 1.923, 0.437, 0.146)
    for s in BOTH:
        mill_light(b, s * 2.044, 2.03, 1.08, 1.413, IVORY, far, lintel=OAK)
        field(b, s * 1.33, 4.823, 0.133, 0.147, 1.578, REEF)
    mill_light(b, 0, 4.886, 1.892, 1.235, REEF, far, split=True, lintel=CUT)
    field(b, 0, 6.223, 0.12, 0.161, 1.357, REEF)
    # Two slatted vents flank the attic post above the service landing.
    for s in BOTH:
        field(b, s * 0.446, 6.109, 0.088, 0.41, 0.439, REEF)
        for j in (-1, 0, 1):
            field(b, s * 0.446, 6.109 + j * 0.118, 0.113, 0.299, 0.041, PITCH)
    lantern(b, 1.264, 2.311, far, 0.449)
    return shell.done()

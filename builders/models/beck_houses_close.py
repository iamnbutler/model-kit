"""Narrow shopfronts, bowed clocks and plasterwork above Sparrow Hill.

The shopfronts in this module use the four local walls from beck_houses_detail.
Run beck_houses.py to export them on their own or with the rest of the street.
"""

from itertools import pairwise
from math import cos, pi, sin, tau

import numpy as np
from beck_houses_detail import (
    BLUE,
    BRASS,
    BRICK,
    COAL,
    EVERGREEN,
    GILT,
    IVORY,
    MILK,
    PITCH,
    PLUM,
    SAGE,
    SANDSTONE,
    SLATE,
    TERRA,
    House,
    entry,
    field,
    lantern,
    rainpipe,
    sash,
    windowcase,
)
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, uvbox
from streets import round_door, threshold
from thimblewick import BOTH, CUT, DARK, OAK, disc, flowerbox, panel, vine
from town_finish import cut_beam


def dial(m, far):
    """An enamel clock with its own pair of hands and markers, read from the street."""
    # The clock hangs across the bow. Both faces read ten past ten.
    n = 14 if far else 24
    m.lathe(
        (0, 0, 0),
        [(0.375, -0.115), (0.405, -0.080, BRASS), (0.405, 0.08), (0.375, 0.115, BRASS)],
        n,
        COAL,
        axis=Z,
    )
    face = Mesh()
    disc(face, 0, 0, 0.136, 0.354, GILT, n, 0.04)
    disc(face, 0, 0, 0.145, 0.307, MILK, n, 0.023)
    for i in range(0, 12, 3 if far else 1):
        a = tau * i / 12
        r = V(sin(a), cos(a), 0)
        length = 0.065 if i % 3 == 0 else 0.038
        face.box(
            r * (0.283 - length / 2) + Z * 0.145,
            (0.024 if i % 3 == 0 else 0.018, length, 0.02),
            COAL,
            R=rot(-30 * i, Z),
            skip="z",
        )
    for length, deg, w, z in ((0.173, -55, 0.046, 0.161), (0.228, 60, 0.034, 0.17)):
        r = rot(-deg, Z)
        face.face(
            [r @ V(x, y, z) for x, y in ((0, -0.04), (w * 0.5, 0.04), (0, length), (-w * 0.5, 0.04))],
            PITCH,
            Z,
        )
    disc(face, 0, 0, 0.186, 0.032, BRASS, 7, 0.05)
    for s in BOTH:
        m.put(face, R=rot(90 - 90 * s))
    m.lathe((0, 0, 0), [(0.071, -0.491), (0.106, -0.444), (0.083, -0.362)], 6, BRASS)


def timepiece(a, x, far):
    """A scrolled iron cantilever carries the double-sided public clock."""
    y = 3.54
    field(a, x, y + 0.488, 0.125, 0.16, 1.071, COAL)
    arm = 1.38
    panel(a, x, y + 0.588, arm, 0.073, 0.078, arm + 0.012, COAL)
    a.cylinder((x, y + 0.37, 0.915), (x, y + 0.595, 0.915), 0.041, COAL, 6)
    a.cylinder((x, y + 0.585, arm - 0.061), (x, y + 0.585, arm + 0.035), 0.061, BRASS, 6)
    if not far:
        pts = [
            V(x, y + 0.102, 0.089),
            V(x, y + 0.226, 0.464),
            V(x, y + 0.390, 0.671),
            V(x, y + 0.581, 0.784),
        ]
        a.pipe(pts, 0.023, COAL, 5)
        for k in BOTH:
            c = V(x, y + 0.789, 0.54 + k * 0.25)
            a.pipe(
                [
                    c + V(0, 0.212 * cos(t), k * 0.213 * sin(t)) * (1 - i * 0.063)
                    for i, t in enumerate(np.linspace(pi, pi * 2.68, 10))
                ],
                0.019,
                COAL,
                4,
            )
    clock = Mesh()
    dial(clock, far)
    a.put(clock, V(x, y, 0.915), rot(90))


def bow_window(m, far):
    """A bowed show window built from five narrow curved-case lights."""
    centre = 0.693
    # Wall meets the two half posts at the outside lights.
    angles = np.linspace(-1.06, 1.06, 6)
    radius = 1.514

    def pos(t, dr):
        return V(centre + (radius + dr) * sin(t), 0, -0.802 + (radius + dr) * cos(t))

    def course(base, top, dr, color):
        row = [pos(t, dr) for t in angles]
        for a, b in pairwise(row):
            m.face([a + Y * base, b + Y * base, b + Y * top, a + Y * top], color, np.cross(b - a, Y))
        for y, n in ((base, -Y), (top, Y)):
            m.face([p + Y * y for p in row], color, n)

    course(0.243, 0.794, 0.062, BLUE)
    course(0.748, 0.846, 0.129, "236978")
    course(2.272, 2.544, 0.081, BLUE)
    course(2.521, 2.617, 0.131, "236978")
    if not far:
        course(2.430, 2.462, 0.099, GILT)
    for j, (t, v) in enumerate(pairwise(angles)):
        p, q = pos(t, 0), pos(v, 0)
        # Each pane has its own local front for a square-cut shelf and clock.
        pane = Mesh()
        width = np.linalg.norm(q - p)
        pane.plane(Y * 1.575, width, 1.545, "ffffff", uv=uvbox(428, 4, 75, 113))
        panel(pane, 0, 1.948, 0.059, width - 0.025, 0.052, 0.067, BLUE)
        if not far:
            panel(pane, 0, 0.50, 0.077, width - 0.128, 0.281, 0.036, "183e46")
            panel(pane, 0, 0.50, 0.094, width - 0.174, 0.233, 0.023, BLUE)
            if j == 2:
                panel(pane, 0, 1.282, 0.052, 0.268, 0.842, 0.066, DARK)
                panel(pane, 0, 1.215, 0.066, 0.19, 0.574, 0.032, CUT)
                panel(pane, 0, 1.28, 0.076, 0.022, 0.46, 0.021, GILT)
                disc(pane, 0, 1.083, 0.092, 0.069, BRASS, 8)
                panel(pane, 0, 1.683, 0.07, 0.373, 0.348, 0.055, DARK)
                disc(pane, 0, 1.737, 0.086, 0.190, DARK, 12)
                dial_y = 1.737
            else:
                dial_y = 1.016 if j % 2 else 1.148
                panel(pane, 0, (0.828 + dial_y) / 2, 0.057, 0.328, dial_y - 0.828, 0.089, CUT)
                panel(pane, 0, 0.874, 0.086, 0.402, 0.086, 0.107, DARK)
            disc(pane, 0, dial_y, 0.097, 0.169, OAK, 12, 0.08)
            disc(pane, 0, dial_y, 0.107, 0.135, IVORY, 12, 0.033)
            for k in BOTH:
                panel(
                    pane,
                    0.033 * k,
                    dial_y + 0.026,
                    0.118 + 0.003 * k,
                    0.017,
                    0.092,
                    0.025,
                    COAL,
                    R=rot(-k * 50, Z),
                )
        else:
            y = 1.737 if j == 2 else (1.016 if j % 2 else 1.148)
            panel(pane, 0, (y + 0.823) / 2, 0.053, 0.305, y - 0.823, 0.083, CUT if j != 2 else DARK)
            disc(pane, 0, y, 0.077, 0.178, OAK, 8, 0.119)
            disc(pane, 0, y, 0.096, 0.127, IVORY, 8, 0.031)
            if j == 2:
                disc(pane, 0, 1.083, 0.084, 0.075, BRASS, 6, 0.061)
        m.put(pane, (p + q) * 0.5, rot((t + v) * 90 / pi))
    for t in angles:
        m.box(pos(t, 0.02) + 1.57 * Y, (0.077, 1.545, 0.121), BLUE, R=rot(t * 180 / pi))
        if not far:
            m.box(pos(t, 0.043) + 2.228 * Y, (0.152, 0.141, 0.132), BRASS, R=rot(t * 180 / pi))


def eaves(a, x, span, h, far, jetty=0, *, return_side=0):
    """Seat the pipe in a cast iron trough along the bottom course of tiles."""
    rainpipe(a, x, h - 0.32, 0.39 + jetty, far, jetty)
    # Folded channel overlaps the underside of the swept fascia.
    shape = [
        (0.325, -0.171),
        (0.325, -0.266),
        (0.364, -0.314),
        (0.423, -0.314),
        (0.468, -0.27),
        (0.468, -0.171),
    ]
    ends = [-span / 2 - 0.14, span / 2 + 0.14]
    if return_side:
        ends[int(return_side > 0)] = return_side * (span / 2 - 0.18)
    pts = [V(0, h + y, z + jetty) for z, y in shape]
    for p, q in pairwise(pts + [pts[0]]):
        a.face(
            [p + X * ends[0], p + X * ends[1], q + X * ends[1], q + X * ends[0]],
            COAL if p[1] < h - 0.18 else PITCH,
            np.cross(q - p, X),
        )
    for s, end in zip(BOTH, ends):
        a.face([p + X * end for p in pts], COAL, s * X)
    if not far:
        a.cylinder((x, h - 0.386, 0.39 + jetty), (x, h - 0.27, 0.39 + jetty), 0.079, COAL, 8)
        for u in (-0.35 * span, 0, 0.35 * span):
            panel(a, u, h - 0.269, 0.481 + jetty, 0.07, 0.067, 0.176, "514649")


def clockmaker(far):
    house = House(4.95, 5.226, 8.309, 1.971, BRICK, SLATE, far, across=True, timber=SANDSTONE)
    # Compress the courses slightly so even the top of the three-storey
    # gable fits the brick area of the shared paint sheet.
    for p, c, uv, _, n, _ in house.body.faces:
        if np.array_equal(c[0], rgb(BRICK)) and abs(n[1]) < 0.2:
            uv[:, 0] = 127.5 + 40 * p[:, 0 if abs(n[2]) > 0.5 else 2]
            uv[:, 1] = 509 - 23 * p[:, 1]
    house.chimney(-1.687, -0.618, 0.48)
    house.band(5.9, 0.105, IVORY)
    f, r, b, l = house.walls
    entry(f, -1.472, BLUE, far, w=1.047, trim=BLUE)
    bow_window(f, far)
    lantern(f, -2.282, 2.077, far, 0.53)
    timepiece(f, 0, far)
    eaves(f, 2.266, house.w, house.h, far)
    entry(b, 1.187, CUT, far, glass=False)
    sash(b, -1.03, 1.61, 1.28, 1.584, IVORY, far)
    eaves(b, -2.193, house.w, house.h, far)
    for face in (f, b):
        for s in BOTH:
            x = s * 1.164
            sash(face, x, 4.461, 1.181, 1.821, IVORY, far, trim=face is f)
            sash(face, x, 7.059, 1.132, 1.311, IVORY, far)
            if not far:
                field(face, x, 5.611, 0.133, 0.268, 0.221, SANDSTONE)
    for s, side in ((1, r), (-1, l)):
        sash(side, -0.964 * s, 1.636, 1.08, 1.508, IVORY, far, lead=True)
        sash(side, 0.816 * s, 4.524, 1.19, 1.604, IVORY, far)
        sash(side, 0.136 * s, 7.052, 0.969, 1.284, IVORY, far)
        disc(side, 0, 8.992, 0.096, 0.351, IVORY, 14, 0.122)
        disc(side, 0, 8.992, 0.112, 0.267, COAL, 14)
        panel(side, 0, 8.992, 0.145, 0.538, 0.052, 0.061, SANDSTONE)
        panel(side, 0, 8.992, 0.157, 0.052, 0.532, 0.059, SANDSTONE)
    return house.done()


def crow_steps(a, far):
    """Bring the brickwork past the pantiles under a staircase of limestone caps."""
    widths = (2.881, 2.367, 1.855, 1.342, 0.831, 0.318)
    bottom = 5.471
    for i, r in enumerate(widths):
        top = 6.007 + i * 0.504
        a.box((0, (bottom + top) * 0.5, 0.172), (r * 2, top - bottom, 0.496), BRICK, skip="Yy")
        inside = widths[i + 1] if i + 1 < len(widths) else 0
        if inside:
            for s in BOTH:
                a.box(
                    (s * (r + inside + 0.058) * 0.5, top + 0.043, 0.175),
                    (r - inside + 0.058, 0.095, 0.588),
                    IVORY,
                )
        else:
            a.box((0, top + 0.043, 0.175), (r * 2 + 0.19, 0.095, 0.619), IVORY)
            if not far:
                a.box((0, top - 0.072, 0.179), (r * 2 + 0.096, 0.067, 0.541), SANDSTONE)
        bottom = top
    # The wall is supported across the full width of the cornice.
    a.box((0, 5.444, 0.143), (5.862, 0.173, 0.683), SANDSTONE)
    if not far:
        for x in (-2.343, 2.343):
            panel(a, x, 5.296, 0.389, 0.339, 0.231, 0.428, IVORY)
            panel(a, x, 5.164, 0.262, 0.219, 0.132, 0.298, SANDSTONE)
    trim = Mesh()
    for i in BOTH:
        sash(trim, i * 0.564, 6.379, 0.785, 1.159, PITCH, far, lead=True)
        if not far:
            field(trim, i * 1.662, 6.108, 0.097, 0.135, 0.657, SANDSTONE)
            disc(trim, i * 1.662, 6.108, 0.127, 0.126, COAL, 8, 0.15)
    disc(trim, 0, 7.552, 0.107, 0.296, IVORY, 14, 0.14)
    disc(trim, 0, 7.552, 0.126, 0.205, EVERGREEN, 12)
    # Three gilt leaves above the attic lights.
    panel(trim, 0, 7.541, 0.147, 0.023, 0.269, 0.046, GILT)
    for i in (-1, 0, 1):
        v = V(0, 7.484 if i else 7.580, 0.157)
        r = rot(-i * 57, Z)
        pts = [v + r @ V(dx, dy, 0) for dx, dy in ((0, 0), (-0.045, 0.093), (0, 0.157), (0.045, 0.093))]
        crest = v + r @ V(0, 0.084, 0.029)
        for u, w in pairwise(pts + pts[:1]):
            trim.face([u, w, crest], GILT, Z)
            mid = (u + w) / 2 - v - 0.079 * r @ Y
            trim.face([u, w, w - 0.043 * Z, u - 0.043 * Z], BRASS, mid)
    a.put(trim, 0.420 * Z)
    a.lathe(
        (0, 8.551, 0.188),
        [(0.112, 0), (0.083, 0.131), (0.166, 0.222), (0.086, 0.382), (0, 0.426)],
        6,
        GILT,
    )


def pestle(a, x, far):
    """A cast mortar on a wrought cantilever with a leaning pestle."""
    field(a, x, 2.965, 0.114, 0.156, 0.711, COAL)
    panel(a, x, 2.86, 1.133, 0.075, 0.077, 1.151, COAL)
    if not far:
        a.pipe(
            [V(x, y, z) for z, y in ((0.06, 2.638), (0.392, 2.638), (0.585, 2.695), (0.702, 2.85))],
            0.026,
            COAL,
            5,
        )
    p = V(x, 2.89, 0.797)
    a.lathe(
        p,
        [
            (0.195, 0),
            (0.193, 0.067),
            (0.091, 0.131, BRASS),
            (0.216, 0.177),
            (0.299, 0.445),
            (0.317, 0.493),
            (0.239, 0.493),
            (0.198, 0.249, BRASS),
        ],
        8 if far else 12,
        GILT,
        caps=(True, True),
    )
    axis = V(0.538, 0.763, -0.152)
    a.lathe(
        p + Y * 0.263,
        [(0.072, 0), (0.055, 0.381), (0.092, 0.563), (0.064, 0.631), (0, 0.643)],
        7,
        IVORY,
        axis=axis,
    )
    if not far:
        for s in BOTH:
            u = p + V(0, 0.276, 0.231 * s)
            a.cylinder(u - Z * 0.048 * s, u + Z * 0.049 * s, 0.073, BRASS, 8)
            a.cylinder(u + Z * 0.047 * s, u + Z * 0.070 * s, 0.032, GILT, 6)


def phials(a, far):
    x, w = -0.87, 2.445
    windowcase(a, x, w, EVERGREEN, far, stock="glass")
    # The coloured bottles are set on two thin shelves within the three lights.
    for i in range(2):
        base = 0.771 + 0.644 * i
        panel(a, x, base, 0.422, w - 0.069, 0.072, 0.221, SAGE)
        for j in range(3):
            for k in BOTH:
                u = x + (j - 1) * w / 3 + k * 0.159
                shade = (BLUE, PLUM, "486c52", "a24e29", "267374", "7c4c61")[
                    (i * 2 + j * 2 + (k + 1) // 2) % 6
                ]
                h = 0.246 + 0.102 * ((j + i + k + 2) % 3)
                o = V(u, base + 0.032, 0.309)
                if far:
                    a.cylinder(o, o + h * Y, (0.119, 0.085), shade, 5, caps=(False, True))
                    continue
                a.lathe(
                    o,
                    [
                        (0.113, 0),
                        (0.108, h * 0.692),
                        (0.056, h * 0.812),
                        (0.056, h),
                        (0.064, h + 0.031, CUT),
                    ],
                    6,
                    shade,
                    caps=(False, True),
                )
                panel(a, u, o[1] + h * 0.364, 0.424, 0.134, h * 0.346, 0.052, IVORY)


def physic(far):
    house = House(4.982, 5.155, 5.695, 2.437, BRICK, TERRA, far, timber=PITCH)
    house.chimney(-1.214, -1.847, 0.536)
    f, r, b, l = house.walls
    crow_steps(f, far)
    phials(f, far)
    x = 1.32
    round_door(f, x, 0.144, 1.074, 2.457, SAGE, far, frame=EVERGREEN, stones=True)
    # Oak fixing blocks carry both pintles and the iron handle.
    for j in (-0.594, 0.362):
        panel(f, x - 0.447, 0.144 + (2.457 - 0.144) * 0.442 + j, 0.188, 0.132, 0.181, 0.094, PITCH)
    disc(f, x + 0.331, 1.081, 0.171, 0.113, PITCH, 10, 0.063)
    threshold(f, x, 1.306)
    pestle(f, 2.173, far)
    for u in (-1.521, 0, 1.521):
        sash(f, u, 4.302, 1.02, 1.549, IVORY, far, trim=True)
    flowerbox(f, 0, 3.272, 1.082, far, blooms=[PLUM, "eef3d2", "cea8b7"])
    for k, side in ((-1, l), (1, r)):
        eaves(side, k * 2.101, house.d, house.h, far, return_side=-k)
        for z in (-1.046, 1.046):
            sash(side, z, 4.231, 1.055, 1.382, IVORY, far)
        sash(side, -k * 0.989, 1.467, 1.423, 1.252, EVERGREEN, far, lead=True, shutters=SAGE)
    entry(b, -1.199, EVERGREEN, far, glass=False)
    sash(b, 1.112, 1.507, 1.219, 1.288, IVORY, far)
    for k in BOTH:
        sash(b, k * 1.106, 4.244, 1.103, 1.559, IVORY, far)
    sash(b, 0, 6.39, 0.844, 1.046, PITCH, far, lead=True)
    return house.done()


def sparrow(a, x, y, far):
    """A relief in lime plaster. Model the folded wing above the breast."""
    disc(a, x, y, 0.092, 0.386, SANDSTONE, 16, 0.113)
    disc(a, x, y, 0.126, 0.331, IVORY, 16, 0.051)
    m = Mesh()

    def mould(path, d, shade):
        pts = [V(u, v, d) for u, v in path]
        apex = np.mean(pts, axis=0) + 0.033 * Z
        for p, q in pairwise(pts + pts[:1]):
            m.face([p, q, apex], shade, Z)
            m.face(
                [p, q, q - 0.04 * Z, p - 0.04 * Z], tint(shade, 0.816), (p + q) * 0.5 - apex + 0.033 * Z
            )

    mould([(-0.125, -0.03), (0.128, -0.12), (0.107, -0.049), (-0.192, 0.104)], 0.126, "ae7046")
    mould(
        [
            (-0.019, 0.132),
            (0.101, 0.124),
            (0.209, 0.086),
            (0.192, -0.025),
            (0.105, -0.123),
            (0.02, -0.133),
            (-0.097, -0.079),
            (-0.151, 0.014),
        ],
        0.153,
        "d79c5b",
    )
    mould(
        [
            (-0.018, 0.106),
            (0.014, 0.198),
            (0.114, 0.243),
            (0.181, 0.194),
            (0.199, 0.108),
            (0.126, 0.047),
        ],
        0.164,
        "9b603c",
    )
    mould([(0.157, 0.187), (0.263, 0.136), (0.159, 0.099)], 0.174, "e2ae63")
    mould(
        [
            (-0.239, 0.067),
            (-0.055, 0.079),
            (0.073, 0.045),
            (0.099, -0.007),
            (0.032, -0.079),
            (-0.115, -0.048),
        ],
        0.203,
        "995539",
    )
    if not far:
        disc(m, 0.112, 0.165, 0.214, 0.02, PITCH, 6, 0.065)
        for k in BOTH:
            m.beam((0.044 * k, -0.113, 0.138), (0.044 * k - 0.02, -0.18, 0.138), 0.022, 0.026, PITCH, Z)
        m.beam((-0.184, -0.194, 0.157), (0.16, -0.168, 0.157), 0.053, 0.024, "9e714a", Z)
    a.put(m, V(x, y, 0))


def rib(a, x, y, h, lean=0):
    """A slightly tapered oak upright."""
    lower = V(x, y, 0.121)
    upper = lower + V(lean, h, 0)
    for s in BOTH:
        p = lower + X * 0.071 * s
        q = upper + X * 0.089 * s
        a.face([p, q, q - 0.17 * Z, p - 0.17 * Z], PITCH, s * X)
    a.face([lower - 0.071 * X, lower + 0.071 * X, upper + 0.089 * X, upper - 0.089 * X], PITCH, Z)


def end_frame(a, far):
    """Limewashed side wall, a window on either side of the king post."""
    for s in BOTH:
        sash(a, 1.194 * s, 4.588, 1.12, 1.284, PITCH, far, lead=True)
        rib(a, s * 2.095, 3.033, 2.627, -0.046 * s)
        a.beam((s * 0.079, 5.756, 0.023), (s * 1.416, 6.740, 0.023), 0.117, 0.148, PITCH, Z)
        if not far:
            cut_beam(a, 2.124 * s, 5.015, 0.094, 0.604, 0.684, s, PITCH, 0.13)
    field(a, 0, 5.335, 0.137, 0.185, 4.616, PITCH)
    field(a, 0, 3.736, 0.157, 5.759, 0.123, PITCH)
    for s in BOTH:
        disc(a, s * 0.691, 6.205, 0.112, 0.047, COAL, 6, 0.125)


def parget(far):
    house = House(4.382, 5.12, 5.825, 2.025, MILK, TERRA, far, across=True, jetty=0.394, timber=PITCH)
    house.chimney(1.476, -0.847, 0.689)
    house.corners(PITCH, lower=False)
    front, right, rear, left = house.walls
    f, r, b, l = house.top
    # Redistribute the front corbels around the door head and cast downpipe.
    front.faces.clear()
    for x in (-1.953, -1.079, -0.193, 0.282, 0.992, 1.776):
        panel(front, x, 2.844, 0.509, 0.198, 0.134, 0.548, PITCH)
        if x in (-1.953, -0.193, 1.776) or (not far and x == 0.282):
            brace = Mesh()
            cut_beam(brace, 0, 2.319, 0.076, 0.478, 0.441, col=PITCH, d=0.154)
            front.put(brace, V(x, 0, 0), rot(-90))
    entry(front, -1.079, PLUM, far, w=1.058, trim=PITCH, glass=False)
    lantern(front, 0.021, 1.971, far, 0.568)
    sash(front, 1.03, 1.636, 1.393, 1.113, PITCH, far, lead=True)
    flowerbox(front, 1.03, 0.834, 1.409, far)
    eaves(front, -2.134, house.w + 2 * house.j, house.h, far, house.j)
    for s in BOTH:
        x = 1.299 * s
        sash(f, x, 4.544, 1.119, 1.266, PITCH, far, lead=True)
        for u in (0.592, 2.034):
            rib(f, s * u, 3.022, 2.665, 0.029 * s)
        if not far:
            cut_beam(f, 0.566 * s, 5.192, 0.109, 0.466, 0.404, -s, PITCH, 0.156)
            cut_beam(f, 2.407 * s, 5.06, 0.103, 0.59, 0.412, -s, PITCH, 0.135)
        a = right if s == 1 else left
        sash(a, 1.267, 1.585, 1.076, 1.313, PITCH, far, lead=True)
        sash(a, -1.191, 1.591, 1.223, 1.297, PITCH, far, lead=True)
        sash(b, 1.181 * s, 4.52, 1.27, 1.35, PITCH, far, lead=True)
        rib(b, 1.973 * s, 3.037, 2.66, 0.046 * s)
    for a in (f, b):
        field(a, 0, 3.731, 0.153, 5.138, 0.132, PITCH)
    sparrow(f, 0, 4.505, far)
    # A short runner clings to the return and turns under the end of the flower box.
    trail = [
        V(x, y, z)
        for x, y, z in (
            (2.053, 0.247, 0.067),
            (2.091, 0.434, 0.114),
            (2.021, 0.655, 0.09),
            (2.083, 0.912, 0.054),
            (1.963, 1.083, 0.072),
            (2.057, 1.288, 0.015),
            (1.928, 1.541, 0.028),
            (2.101, 1.674, 0.041),
            (2.025, 1.836, 0.032),
            (2.095, 2.046, 0.077),
        )
    ]
    vine(front, trail[::2] if far else trail, far, PLUM)
    if not far:
        disc(front, -1.079, 1.546, 0.193, 0.094, BRASS, 9, 0.114)
        front.pipe(
            [
                V(-1.079 + 0.083 * cos(a), 1.462 + 0.098 * sin(a), 0.219 - 0.022 * sin(a))
                for a in np.linspace(0, tau, 12, endpoint=False)
            ],
            0.018,
            GILT,
            5,
            closed=True,
        )
    rib(b, 0, 3.02, 2.686, -0.026)
    for a in (r, l):
        end_frame(a, far)
    entry(rear, 0.125, SAGE, far, trim=PITCH)
    sash(rear, -1.305, 1.626, 0.857, 1.113, PITCH, far, lead=True)
    eaves(rear, 1.93, house.w + 2 * house.j, house.h, far, house.j)
    return house.done()

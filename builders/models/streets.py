"""Shared exterior parts. Dimensions in metres, origin on the wall, outside along +Z."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
from mesh import Mesh, V, X, Y, Z, rot, tint
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    LIGHT,
    LINEN,
    OAK,
    STONE,
    panel,
    porthole,
    roof,
    straps,
    stud,
)


def palette(c):
    return [tint(c, k) for k in (0.89, 0.95, 1.064, 0.932, 1.02, 0.978)]


def pitched(
    m,
    w,
    d,
    length,
    profile,
    tiles,
    render,
    across=False,
    far=False,
    rolled=False,
    bottom=0.07,
    tile_uv=None,
    offset=0,
):
    """Close the two gables to the actual underside of a straight or swept roof.

    The section is drawn from the right eave to the crown. The roof boards are
    201 mm deep. Carry the plaster 78 mm into their thickness at every bend.
    """
    span, run = (d, w) if across else (w, d)
    half = span / 2
    wall = Mesh()
    a, b = np.array(profile).T
    foot = np.interp(half, a[::-1], b[::-1]) - 0.123
    side = [(half, foot)] + [(x, y - 0.123) for x, y in profile if x < half]
    outline = [V(-x, y, 0) for x, y in side[:-1]] + [V(x, y, 0) for x, y in reversed(side)]
    for s in BOTH:
        k = Z * s * run / 2
        for a, b in pairwise(outline):
            wall.face([a + k, b + k, V(b[0], bottom, k[2]), V(a[0], bottom, k[2])], render, k)
        wall.plane(V(s * half, (foot + bottom) / 2, 0), run, foot - bottom, render, s * X)
    wall.plane(V(0, bottom, 0), span, run, DARK, -Y)
    cover = Mesh() if offset else wall
    roof(cover, length, profile, tiles, far, rolled, tile_uv=tile_uv)
    if offset:
        wall.put(cover, Z * offset)
    m.put(wall, R=rot(90) if across else None)
    return foot


def curve(half, eave, peak, rows=8, sweep=0):
    return [(half * (1 - t), eave + (peak - eave) * t - sweep * t * (1 - t)) for t in np.linspace(0, 1, rows + 1)]


def arch(m, x, base, r, spring, z, depth, c, n=12):
    """Solid round head, with the face and reveal meeting at the same curve."""
    pts = (
        [V(x + r, base, z)]
        + [V(x + r * cos(a), spring + r * sin(a), z) for a in np.linspace(0, pi, n + 1)]
        + [V(x - r, base, z)]
    )
    m.face(pts, c, Z)
    for u, v in pairwise(pts):
        m.face([u, v, v - Z * depth, u - Z * depth], c, V(v[1] - u[1], u[0] - v[0], 0))


def round_door(m, x, base, width, top, paint, far=False, frame=OAK, stones=False, lattice=True):
    r = width / 2
    spring = top - r
    arch(m, x, base - 0.01, r + 0.133, spring, 0.104, 0.139, frame)
    arch(m, x, base, r, spring, 0.133, 0.061, paint)
    if stones:
        for i in range(9):
            t = pi * i / 9 + 0.011
            u = t + pi / 9 - 0.022
            radius = r + (0.216 if i == 4 else 0.167)
            pts = [
                V(x + q * cos(a), spring + q * sin(a), 0.162)
                for a, q in ((t, r + 0.019), (t, radius), (u, radius), (u, r + 0.019))
            ]
            col = tint(STONE, (1.1, 0.97, 1.17)[i % 3])
            m.face(pts, col, Z)
            for a, b in pairwise(pts + pts[:1]):
                m.face([a, b, b - 0.093 * Z, a - 0.093 * Z], col, V(b[1] - a[1], a[0] - b[0], 0))
    if not far:
        for j in range(-3, 4):
            dx = j * width / 8
            head = spring + (r * r - dx * dx) ** 0.5 - 0.016
            m.plane(V(x + dx, (base + head) / 2, 0.15), 0.014, head - base, tint(paint, 0.59))
    porthole(m, x, spring + 0.033, 0.184, min(0.3, width * 0.25), far, lattice)
    hardware = Mesh()
    straps(hardware, x, base + (top - base) * 0.442, width, not far)
    m.put(hardware, 0.049 * Z)


def threshold(m, x, width, reach=0.441, height=0.148):
    panel(m, x, height * 0.45, reach, width + 0.18, height * 0.9, reach - 0.061, STONE)
    panel(m, x, height * 0.8, reach - 0.039, width + 0.128, height * 0.4, reach + 0.019, "d6b996")


def blind(m, x, w, h, reach, c, n=11, drop=0.27, far=False, second=LINEN, ends=BOTH, *, jamb=-0.032, inset=0.114, brace_drop=0.403):
    """Canvas over a front roller, complete scallops and darker lining below."""
    # Tuck the upper fold into the head and seat each strut in the wall or window post.
    path = [(-0.017, h), (reach * 0.48, h - 0.61 * drop), (reach - 0.028, h - drop)]
    if far:
        path.pop(1)
    for j in range(n):
        a = x + w * (j / n - 0.5)
        b = a + w / n
        color = c if not j % 2 else second
        for k, ((z, y), (zz, yy)) in enumerate(pairwise(path)):
            pts = [V(a, y, z), V(b, y, z), V(b, yy, zz), V(a, yy, zz)]
            m.face(pts, [tint(color, 0.89 if not k else 1)] * 2 + [color] * 2, Y)
            m.face([p - 0.025 * Y for p in pts], tint(color, 0.79), -Y)
            if j in (0, n - 1):
                p, q = (pts[1], pts[2]) if j else (pts[0], pts[3])
                m.face([p, q, q - Y * 0.025, p - Y * 0.025], color, X if j else -X)
        z, y = path[-1]
        flap = [V(a, y, z), V(b, y, z)] + [
            V((a + b) / 2 + cos(t) * (b - a) / 2, y - 0.064 - sin(t) * min(0.163, (b - a) * 0.445), reach)
            for t in np.linspace(0, pi, 5 if far else 7)
        ]
        # The flexible top fold and hem are not in the same plane.
        for i in range(1, len(flap) - 1):
            tri = [flap[0], flap[i], flap[i + 1]]
            m.face(tri, color, Z)
            m.face([p - Z * 0.023 for p in tri], tint(color, 0.81), -Z)
        for a, b in pairwise(flap[2:]):
            m.face([a, b, b - Z * 0.023, a - Z * 0.023], tint(color, 0.79), -Y)
        if j in (0, n - 1):
            a, b = (flap[0], flap[-1]) if not j else (flap[1], flap[2])
            m.face([a, b, b - Z * 0.023, a - Y * 0.025], color, X if j else -X)
    at = V(x, h - drop - 0.045, reach - 0.104)
    bar = [at + s * X * (w / 2 + (0.047 if s in ends else -0.057)) for s in BOTH]
    m.cylinder(*bar, 0.046, CUT, 7)
    for s in BOTH:
        p = at + s * X * (w / 2 - inset)
        m.beam(V(p[0], h - drop - brace_drop, jamb), p, 0.078, 0.08, OAK, X)
        if not far and s in ends:
            q = at + s * X * (w / 2 + 0.043)
            m.cylinder(q, q + s * 0.041 * X, 0.051, GOLD, 7, caps=(False, True))


def rack(m, x, base, w, rows=3, far=False, reach=0.338):
    """Split logs under a projecting cap with two end cheeks."""
    panel(m, x, base, reach, w + 0.125, 0.092, reach + 0.024, DARK)
    n = round(w / 0.192)
    pitch = w / n
    top = base + 0.066 + pitch * (0.93 * rows + 0.1)
    for s in BOTH:
        panel(m, x + s * (w / 2 + 0.024), (base + top) / 2, reach - 0.03, 0.05, top - base, reach, OAK)
    panel(m, x, top, reach + 0.015, w + 0.193, 0.083, reach + 0.04, CUT)
    for j in range(rows):
        for i in range(n - j % 2):
            p = V(
                x + (i - (n - j % 2 - 1) / 2) * pitch,
                base + 0.05 + pitch * (0.51 + j * 0.905),
                reach - 0.049 + 0.016 * sin(2 * i + 7 * j),
            )
            m.cylinder(p - Z * (reach - 0.077), p, pitch * 0.502, OAK, 6, caps=(False, True), phase=pi / 6)
            if not far:
                m.face(
                    [p + Z * 0.017 + V(cos(a), sin(a), 0) * pitch * 0.413 for a in np.arange(6) * pi / 3 + pi / 6],
                    tint("d58a50", 0.91 + 0.122 * cos(7 * i + 2 * j)),
                    Z,
                )


def pot(m, at, h, r, c, far=False, band=LIGHT):
    """Wheel-thrown belly, contrasting glazed shoulder and a dark lip."""
    rings = [
        (0.58, 0),
        (0.99, 0.297),
        (0.928, 0.596),
        (0.804, 0.666, band),
        (0.51, 0.811),
        (0.526, 0.927),
        (0.651, 0.931),
        (0.651, 1),
        (0.45, 1),
        (0.45, 0.88, DARK),
    ]
    if far:
        rings = [rings[i] for i in (0, 1, 2, 4, 7, 8, 9)]
    m.lathe(at, [(u * r, v * h, *color) for u, v, *color in rings], 6 if far else 8, c, caps=(False, True))


def brace(m, a, b, c=CUT, z=0.038, width=0.115):
    m.beam((*a, z), (*b, z), 0.124, width, c, Z, skip="zZ")


def badge(m, x, y, z, r, paint):
    """Brass-edged lozenge pinned to a truss or the centre of a shop rail."""
    for h, w, c in [(z, r * 1.415, GOLD), (z + 0.026, r * 1.13, paint)]:
        m.box((x, y, h - 0.027), (w, w, 0.054), c, R=rot(45, Z), skip="z")
    stud(m, x, y, z + 0.026 + r * 0.142, r * 0.222)


def rake(m, profile, half, z=0.115):
    """Mitred bargeboards, following the soffit through every change in pitch."""
    a, b = np.array(profile).T
    line = [(half, np.interp(half, a[::-1], b[::-1]))] + [(x, y) for x, y in profile if x < half]
    for s in BOTH:
        for (x, y), (u, v) in pairwise(line):
            p = V(s * x, y - 0.315, z)
            q = V(s * u, v - 0.315, z)
            m.face([p, q, q + Y * 0.184, p + Y * 0.184], OAK, Z)
            m.face([p, q, q - Z * (z + 0.017), p - Z * (z + 0.017)], OAK, -Y)


def flashing(m, profile, x, z, w, across=False):
    """Inset a skirt of folded metal through the tile lips around a stack."""
    a, b = np.array(profile).T
    reach = w / 2 + 0.124
    center = -z if across else x

    def level(offset):
        return np.interp(abs(offset + center), a[::-1], b[::-1])

    skirt = Mesh()
    pts = [V(s * reach, level(s * reach) + 0.098, t * reach) for s, t in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    skirt.face(pts, "575058", Y)
    for u, v in pairwise(pts + pts[:1]):
        skirt.face([u, v, v - 0.204 * Y, u - 0.204 * Y], "393338", u + v - Y * (u[1] + v[1]))
    m.put(skirt, V(x, 0, z), rot(90 if across else 0))
    return min(level(-reach), level(reach)) - 0.084


def clock_face(m, at, r, hour, minute, paint, far=False):
    """A porcelain dial with a brass bezel. Hands run clockwise from twelve."""
    face = Mesh()
    n = 20 if far else 32
    from thimblewick import disc

    disc(face, 0, 0, 0, 1, paint, n, 0.16)
    disc(face, 0, 0, 0.045, 0.916, GOLD, n, 0.082)
    disc(face, 0, 0, 0.079, 0.855, "ffeac4", n, 0.063)
    for i in range(12):
        strike = i % 3 == 0
        a = i * pi / 6
        center = V(sin(a) * 0.707, cos(a) * 0.707, 0.101)
        face.box(
            center,
            (0.066 if strike else 0.051, 0.191 if strike else 0.102, 0.036),
            DARK,
            R=rot(-30 * i, Z),
            skip="z",
        )
    for i, angle in enumerate(((hour + minute / 60) * 30, minute * 6)):
        length = (0.444, 0.648)[i]
        z = 0.147 + i * 0.043
        face.box(
            rot(-angle, Z) @ V(0, length / 2 - 0.047, z),
            (0.086 - 0.024 * i, length + 0.11, 0.053),
            "33222c",
            R=rot(-angle, Z),
        )
    disc(face, 0, 0, 0.246, 0.096, GOLD, 10, 0.139)
    m.put(face, at, scale=r)


class MovingBuilding(Mesh):
    """Use the kit joint builder, retaining the original animation title."""

    def __init__(self, clip, **kw):
        super().__init__(**kw)
        self.clip = clip

    def glb(self, name):
        from revolving import join, split

        doc, body = split(super().glb(name))
        doc["animations"][0]["name"] = self.clip
        return join(doc, body)

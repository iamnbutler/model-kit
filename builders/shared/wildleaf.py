"""Folded leaves and small flower parts. Widths are half spans in metres."""

import itertools
from functools import lru_cache
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import Paint, X, Y, Z, basis, blend, tint, unit


def radial(angle):
    return X * cos(angle) + Z * sin(angle)


@lru_cache(None)
def veins():
    """A shared greyscale wash for the midrib, rays, and spotted throats."""
    p = Paint(256, 128, ss=3)
    rng = Random(74)
    p.grad((20, 0, 96, 128), 'ffffff', 'd5dfce')
    for side in (-1, 1):
        for i in range(17):
            t = 14 + i * 6.6
            a = 58 + side * rng.uniform(19, 45)
            p.line([(58, t), (0.62 * 58 + 0.38 * a, t - 3), (a, t - rng.uniform(13, 24))], 'bccaba', 0.69)
            p.line([(58, t - 1), (0.62 * 58 + 0.38 * a, t - 4), (a, t - 16)], 'fcffef', 0.61)
    p.poly([(55, 128), (58, 0), (60, 128)], 'fffde5')
    for i in range(64):
        x = rng.uniform(102, 176)
        p.line(
            [(138 + 0.33 * (x - 138), 126), (x, rng.uniform(9, 98))],
            rng.choice(['deccdb', 'f2dee1', 'edcbd6']),
            rng.uniform(0.29, 1.3),
        )
    for i in range(83):
        x, y = rng.uniform(184, 251), rng.uniform(5, 118)
        r = rng.uniform(0.8, 3.4)
        p.oval((x - r, y - r, x + r, y + r), '90335a')
        p.oval((x - r * 0.8, y - r * 0.7, x + r * 0.4, y + r * 0.38), '602044')
    return p


def stitch(m, rows, smooth=True):
    """Join two neighbouring sections, including pointed ends (singletons)."""
    g = object() if smooth else None
    for a, b in itertools.pairwise(rows):
        for j in range(max(len(a), len(b)) - 1):
            loop = [*a[j : j + 2], *b[j : j + 2][::-1]]
            if len(a) == 1:
                loop = [a[0], b[j + 1], b[j]]
            elif len(b) == 1:
                loop = [a[j], a[j + 1], b[0]]
            pts, cols, uv = zip(*loop)
            m.face(pts, cols, uv=uv, smooth=g)


def leaf(
    m,
    at,
    direction,
    length,
    width,
    rise,
    arch,
    color,
    *,
    normal=Y,
    shape=(0.63, 1, 0.72),
    tip=None,
    rib=0.24,
    twist=0.2,
):
    """One cupped leaf, folded about the midrib with a slight twist at its tip."""
    side = unit(np.cross(normal, direction))
    d = unit(direction)
    rows = []
    for i, w in enumerate((0, *shape, 0)):
        t = i / (len(shape) + 1)
        centre = at + d * length * t + normal * (rise * t + arch * sin(t * pi))
        c = blend(tint(color, 0.71), tip if tip is not None else tint(color, 1.28), t**0.7)
        row = []
        for f in (-1, 0, 1) if w else (0,):
            p = centre + width * w * (side * f + normal * (rib * abs(f) + f * twist * t))
            row.append((p, tint(c, 1.06 if f == 0 else 0.98 - 0.075 * f), (58 + 35 * f * w, 125 - 122 * t)))
        rows.append(row)
    stitch(m, rows)


def pip(m, centre, radius, color, axis=Y, *, depth=1.0, sides=5, pointed=False):
    """A small faceted seed or berry with a warm upper pole."""
    a = unit(axis) * radius * depth
    ring = basis(a)[:, :2] * radius
    belt = [centre + ring @ [cos(tau * i / sides), sin(tau * i / sides)] for i in range(sides)]
    for j, p in enumerate(belt):
        q = belt[j - 1]
        m.face([q, p, centre + a * (1.42 if pointed else 1)], [color, color, tint(color, 1.17)])
        m.face([p, q, centre - a], [color, color, tint(color, 0.69)])


def petal(
    m,
    at,
    axis,
    angle,
    length,
    width,
    curve,
    colours,
    *,
    fold=0.18,
    phase=0,
    shape=(0.57, 1, 0.85),
    flutes=2,
    ruffle=0,
    inset=0,
    spotted=False,
):
    """Sweep bracts or petals along (reach, height) control points.
    A non-zero terminal width gives a scalloped edge rather than a point.
    """
    matrix = basis(axis)
    d = matrix @ [cos(angle), sin(angle), 0]
    w = np.cross(axis, d)
    rows = []
    for i, (r, h) in enumerate(curve):
        t = i / (len(curve) - 1)
        reach = inset + r * length
        breadth = width * shape[i]
        row = []
        for f in np.linspace(-1, 1, flutes + 1) if breadth else (0,):
            wave = ruffle * cos(2 * pi * f + phase) * t * t
            p = (
                at
                + (reach - width * f * f * t**3 * 0.18) * d
                + w * f * breadth
                + axis * (length * h + width * (f * f * fold + wave) * shape[i])
            )
            c = colours[i] if len(colours) == len(curve) else blend(*colours, t)
            uv = (217 + 30 * f, 123 - 116 * t) if spotted else (138 + 35 * f, 125 - 121 * t)
            row.append((p, tint(c, 1 - 0.09 * f * f + wave * 0.19), uv))
        rows.append(row)
    stitch(m, rows)


def trumpet(m, at, axis, radius, profile, colours, n=10, *, points=0, flare=0.0, spotted=False, phase=0):
    """Open bell. Vary the length of the final ring to carve the lobes."""
    B = basis(axis)
    rows = []
    for i, (height, width) in enumerate(profile):
        row = []
        for j in range(n + 1):
            f = j / n
            angle = tau * f
            rip = flare * cos(points * angle + phase) if i == len(profile) - 1 else 0
            p = (
                at
                + axis * radius * (height + rip)
                + B[:, :2] @ [cos(angle), sin(angle)] * radius * (width + rip * 0.4)
            )
            uv = (
                (185 + 64 * f, 122 - 116 * i / (len(profile) - 1))
                if spotted
                else (138 + 32 * sin(5 * angle), 118 - 108 * i / (len(profile) - 1))
            )
            row.append((p, colours[i], uv))
        rows.append(row)
    stitch(m, rows)

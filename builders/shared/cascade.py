"""Water curtain and wet ledges for the two-metre step in the brook grid."""

import itertools
from math import cos, sin
from random import Random

import numpy as np
from mesh import V, X, Y, Z, blend, tint, unit
from scipy.spatial import ConvexHull

from fieldstone import block, facets
from forestbrush import pillow
from wildground import WATER, cobble
from wildleaf import pip, radial


def ledges(m, winter, rng):
    snow = Random(376)
    # Rising joints on either side of the lip and a string of low stones
    # below them. Sizes stay within the 4 m square.
    for sign in (-1, 1):
        for j, (x, z, w, h, d) in enumerate(
            [
                (0.82, -0.39, 0.56, 2.35, 0.83),
                (1.251, -0.23, 0.654, 2.26, 0.81),
                (1.72, -0.47, 0.381, 2.131, 0.593),
                (1.62, -0.019, 0.426, 1.49, 0.581),
                (1.09, 0.034, 0.48, 1.23, 0.61),
                (0.81, 0.313, 0.373, 0.629, 0.61),
                (0.69, 0.746, 0.415, 0.391, 0.389),
                (0.62, 1.11, 0.288, 0.27, 0.293),
            ]
        ):
            c = rng.choice(['444658', '4f5362', '62636c', '453e46', '48485a'])
            h *= rng.uniform(0.86, 1.04)
            at = V(x * sign, -0.145, z + rng.uniform(-0.08, 0.08))
            points, polys = block((w, h, d), rng.randrange(12, 772), 'column', j)
            for face, kind in facets(points, polys, 0.024, rng):
                colour = tint(c, 1 if kind == 'plane' else 1.21)
                m.face(face + at, [tint(colour, 0.68 + min(1, p[1] / h) * 0.43) for p in face])
            if winter:
                p = at + Y * np.max(points[:, 1])
                pillow(m, p - Y * h * 0.056, V(0.51 * w, min(0.163, h * 0.23), 0.5 * d), snow, 23)
    # A crag divides the flow at its source.
    cobble(m, V(0.141, 1.791, -0.731), 0.132, 0.224, 0.253, rng, ['585960'], 7)
    if winter:
        pillow(m, V(0.14, 2.053, -0.73), V(0.13, 0.055, 0.19), snow)


def edge(t):
    return -0.682 + 1.113 * t**0.8


def curtain(m, winter):
    """Forward momentum carries the lip away from the cliff face."""
    palette = (
        ['c5e8f3', 'ecffff', 'e2f1fd', '9fc5de', 'b7daeb', 'dfedf1', 'bddff3']
        if winter
        else ['54c9cd', 'defffb', '9cebe6', '288a99', '13586e', '3094a1', 'b8f5ff']
    )
    rng = Random(71)
    for start, stop, count in [(-0.63, 0.074, 19), (0.189, 0.608, 12)]:
        rows = []
        for i in range(count + 1):
            u = i / count
            shade = rng.uniform(0.72, 1.08)
            x = start + (stop - start) * u
            line = []
            for k, t in enumerate((0, 0.036, 0.092, 0.185, 0.43, 0.78, 1.03)):
                y = WATER + 2 * (1 - t * t) + (0.012 if t else -0.027)
                z = edge(t) + (0.026 * sin(i * 2.41) + 0.012 * cos(i * 4.8)) * min(t * 9, 1)
                p = V(x * (1 - 0.092 * sin(t * 3.14)) + t * 0.033, y, z)
                if winter and k == 5:
                    p[1] += 0.172 * sin(9 * i)
                c = tint(palette[k], shade + 0.056 * sin(i * t * 1.8))
                line.append((p, c))
            rows.append(line)
            if not i:
                continue
            for k in range(6):
                pairs = [rows[-2][k], rows[-1][k], rows[-1][k + 1], rows[-2][k + 1]]
                points, colors = zip(*pairs)
                m.face(points, colors, Z + Y * 0.47, smooth='cascade')
        for row, normal in [(rows[0], -X), (rows[-1], X)]:
            for (a, c), (b, d) in itertools.pairwise(row):
                m.face(
                    [a, b, V(b[0], b[1], -0.77), V(a[0], a[1], -0.77)],
                    [c, d, tint(d, 0.4), tint(c, 0.52)],
                    normal,
                )
        for i in range(19):
            x = rng.uniform(start, stop)
            t = rng.uniform(0.28, 0.89)
            a = V(x * (1 - 0.09 * sin(3.14 * t)) + 0.024, 2 * (1 - t * t) + WATER, edge(t) + 0.032)
            d = unit(V(0.03, -3.86 * t, 0.91))
            w = rng.uniform(0.002, 0.014)
            l = rng.uniform(0.056, 0.217)
            c = rng.choice(['e6ffff', '7fe4ef', '63c8cf', 'ceffff'])
            if winter:
                m.cylinder(a, a - Y * rng.uniform(0.093, 0.381), (0.024, 0), 'dcf3ff', n=5)
            else:
                m.face([a - l * d, a - X * w, a + l * d, a + X * w], [tint(c, 0.86), c, tint(c, 0.73), c], Z)


def foam(m, rng):
    for i in range(28):
        x = rng.uniform(-0.59, 0.59)
        z = rng.uniform(0.36, 0.694)
        r = rng.uniform(0.059, 0.17)
        centre = V(x, WATER + 0.009, z)
        points = []
        for j in range(14):
            h = 1 - 2 * (j + 0.5) / 14
            v = radial(j * 2.399) * np.sqrt(1 - h * h) + h * Y
            points.append(v * r * V(1.36, 0.81, 0.94))
        points = np.array(points)
        hull = ConvexHull(points)
        for f, plane in zip(hull.simplices, hull.equations):
            cols = [blend('4093aa', 'effffc', min(1, 0.65 + p[1] / r)) for p in points[f]]
            m.face(centre + points[f], cols, plane[:3], smooth='froth')
        if i % 2:
            p = centre + V(r * 0.3, rng.uniform(0.117, 0.286), r)
            pip(m, p, rng.uniform(0.009, 0.021), 'c1faff', unit(Y - Z * 0.41), depth=1.6)


def waterfall(m, winter):
    ledges(m, winter, Random(39))
    curtain(m, winter)
    if not winter:
        foam(m, Random(21))


def falling_drops(m):
    """Four staggered groups accelerate down the fall. The return stroke
    runs behind the curtain and comes out through its lip."""
    rng = Random(731)
    for j in range(4):
        path = []
        # Two passes on the same four-second clock as the channel highlights.
        for k in range(97):
            t = ((k + 12 * j) % 48) / 48
            if t < 0.87:
                u = t / 0.86
                y, z = WATER + 2 * (1 - u * u), edge(u) + 0.069
            elif t < 0.91:
                y, z = WATER - 0.191, -0.61
            else:
                y, z = WATER + 1.88, -0.666
            path.append((k / 24, 0, y, z))
        origin = V(*path[0][1:])
        keys = [(t, *(V(x, y, z) - origin)) for t, x, y, z in path]
        m.slide(len(m.faces), 'Falling water ' + str(j + 1), origin, keys)
        for i in range(7):
            x = rng.uniform(-0.53, 0.56)
            d = rng.uniform(-0.042, 0.051)
            a = V(x, 0.012, d) + origin
            b = a + V(0, -rng.uniform(0.053, 0.231), 0.042)
            w = rng.uniform(0.004, 0.017) * X
            m.face([a, (a + b) * 0.5 + w, b, (a + b) * 0.5 - w], rng.choice(['faffff', '81deeb', 'c2eaf0']), Z)

"""Paint and geometry shared by tree crowns, wood, and hedgerow shrubs."""

import itertools
from functools import lru_cache
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from botany import Cutout
from mesh import O, Paint, V, Y, basis, blend, mix, tint, unit, uvbox
from scipy.spatial import ConvexHull

from wildleaf import radial


def mark(p, stem, angle, size, c, style):
    """Fold a leaf along its central vein. In paint space +Y points down."""
    d = np.array([sin(angle), cos(angle)]) * size
    side = np.array([d[1], -d[0]])
    shapes = {
        'maple': [(0, 0), (0.27, 0.09), (0.39, 0.48), (0.55, 0.33), (0.86, 0.52), (0.76, 0.18), (1.1, 0)],
        'oak': [
            (0, 0),
            (0.2, 0.15),
            (0.27, 0.32),
            (0.39, 0.2),
            (0.52, 0.34),
            (0.68, 0.23),
            (0.85, 0.29),
            (1.0, 0),
        ],
        'aspen': [(0, 0), (0.18, 0.31), (0.32, 0.42), (0.58, 0.38), (0.98, 0)],
        'ginkgo': [(0, 0), (0.51, 0.29), (0.82, 0.56), (0.92, 0.28), (0.97, 0.09), (0.76, 0)],
        'needle': [(0, 0), (0.38, 0.11), (1, 0)],
    }
    shape = shapes.get(style, [(0, 0), (0.34, 0.28), (0.59, 0.29), (0.8, 0.17), (1, 0)])
    for s in (-1, 1):
        p.poly([stem + d * t + s * side * w for t, w in shape], tint(c, 0.94 + 0.075 * s))
    if size > 11:
        p.line([stem, stem + d * 0.74], tint(c, 1.21), size * 0.031)


def bloom(p, centre, r, c, heart):
    for i in range(5):
        a = i * tau / 5
        x, y = centre + np.array([sin(a), cos(a)]) * r * 0.6
        w = r * 0.54
        p.oval((x - w, y - w, x + w, y + w), tint(c, 0.91 + i * 0.04))
    x, y = centre
    p.oval((x - r * 0.26, y - r * 0.26, x + r * 0.26, y + r * 0.26), heart)


def bark_sheet(p, style, offset):
    """Long fibrous bark strokes. Preserve a white corner for unpainted faces."""
    rng = Random(739)
    p.fill((20, offset, 216, offset + 158), 'e9ded5')
    white = style == 'aspen'
    for i in range(147 if white else 246):
        x, y = rng.uniform(22, 216), offset + rng.uniform(0, 154)
        w = rng.uniform(0.34, 1.65) if white else rng.uniform(0.52, 4.6)
        l = rng.uniform(1, 14) if white else rng.uniform(6, 45)
        d = V(l, 0.08 * l) if white else V(rng.uniform(-0.21, 0.21) * l, l)
        a = V(x, y)
        b = a + d
        a, b = np.clip([a, b], [20, offset], [216, offset + 158])
        c = rng.choice(
            ('655450', '4a4841', 'b1b5a4', 'edece7')
            if white
            else ('b49481', 'cfbdb5', 'f6eee8', 'fff7f3', 'd7c8c4', '8d7374')
        )
        v = V(0, w) if white else V(w, 0)
        p.poly([a, (a + b) * 0.5 + v, b, a + d * 0.37 - v * 0.44], c)


@lru_cache(48)
def paint(style, palette, blossoms=None):
    """Core patch, two fringe sprays and a strip of bark in one masked atlas."""
    if palette is None:
        p = Paint(256, 160)
        bark_sheet(p, style, 1)
        return p
    p = Cutout(448, 384, ss=2)
    p.fill((0, 0, 19, 19), 'ffffff')
    rng = Random(515)
    shade, mid, sun, tip = palette
    p.fill((20, 1, 224, 213), shade)
    for i in range(490):
        x, y = rng.uniform(24, 220), rng.uniform(0, 207)
        length = rng.uniform(9, 27)
        c = blend(rng.choice([shade, mid, sun, sun, tip]), shade, 0.36 * y / 213)
        angle = rng.uniform(-1.48, 1.48)
        # Limit overdraw onto the white swatch and the neighbouring chart.
        if x < 47 and angle < 0 or x > 197 and angle > 0:
            angle *= -1
        mark(p, V(x, y), angle, min(length, 217 - y), c, style)
        if blossoms and i % 11 == 0:
            bloom(p, V(x, y), rng.uniform(3.5, 8.5), rng.choice(blossoms), 'edaa32')
    for x0, y0 in ((337, 2), (337, 196)):
        centre = V(x0, y0 + 6)
        for i in range(-4, 5):
            side = i * 0.188
            ext = rng.uniform(0.74, 1.0) * (1 - 0.19 * abs(side))
            end = centre + V(111 * side, 164 * ext)
            ctrl = centre + V(32 * side, 89 * ext)
            p.line([centre, ctrl, end], tint(mid, 0.82), 2.4)
            for j in range(14):
                t = (j + rng.random()) / 14
                at = mix(centre, end, t) + V(rng.uniform(-12, 12), rng.uniform(-4, 4))
                a = rng.uniform(-1.02, 1.02) + side * 0.45
                l = rng.uniform(13, 35) * (1 - 0.22 * t)
                c = rng.choice([mid, sun, sun, tip, mid])
                mark(p, at, a, l, tint(c, 0.78 + 0.32 * t), style)
                if blossoms and (i + j) % 6 == 0:
                    bloom(p, at, rng.uniform(5, 11), rng.choice(blossoms), 'f6b744')
    # Leave a gutter between bark and fringe so reduced mip levels stay clear.
    p.im.paste((0, 0, 0, 0), (0, 220 * p.scale, 230 * p.scale, 384 * p.scale))
    bark_sheet(p, style, 223)
    p.fill((0, 0, 17, 17), 'ffffff')
    return p


def timber(m, path, radii, colour, sides=7, *, grain=True, end=None):
    """Taper a fluted trunk without swivelling the bark at a bend."""
    path = np.array(path)
    dirs = np.diff(path, axis=0)
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    ref = None
    rings = []
    for i, (pt, r) in enumerate(zip(path, radii)):
        axis = dirs[0] if not i else dirs[-1] if i == len(path) - 1 else unit(dirs[i - 1] + dirs[i])
        if i == 0 and np.array_equal(pt, O):
            axis = Y
        B = basis(axis, ref)
        ref = B[:, 0]
        rings.append(
            np.array(
                [
                    pt
                    + B
                    @ [
                        cos(j * tau / sides) * r * (1 + 0.091 * sin(2.4 * j + i * 0.62)),
                        sin(j * tau / sides) * r,
                        0,
                    ]
                    for j in range(sides)
                ]
            )
        )
    start = 223 if m.cut else 1
    for i, (lo, hi) in enumerate(itertools.pairwise(rings)):
        for j in range(sides):
            k = (j + 1) % sides
            c = tint(colour, 0.95 + 0.12 * cos(j * 4.7 + 0.18 * i))
            u0 = 24 + 185 * j / sides
            t = 146 / (len(path) - 1)
            uv = uvbox(u0, start + 151 - t * (i + 1), 185 / sides, t) if grain else None
            m.face([lo[j], lo[k], hi[k], hi[j]], [tint(c, 0.91)] * 2 + [c] * 2, uv=uv)
    m.face(rings[0], tint(colour, 0.8), -dirs[0])
    m.face(rings[-1], end or colour, dirs[-1])


def roots(m, r, colour, rng, far=False):
    for i in range(7):
        a = tau * i / 7 + rng.uniform(-0.16, 0.16)
        reach = r * rng.uniform(1.75, 3.09)
        pts = [
            Y * r * 1.32 + radial(a) * r * 0.46,
            radial(a) * 1.3 * r + Y * 0.39 * r,
            radial(a + 0.21) * reach + Y * 0.081 * r,
        ]
        timber(m, pts, [r * 0.61, r * 0.39, r * 0.076], colour, 4 if far else 6, grain=not far)


def pillow(m, center, radii, rng, n=19):
    """A soft, uneven mound with a cool shadow under its edge."""
    pts = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        q = radial(i * 2.4) * np.sqrt(1 - y * y)
        pts.append((q + y * Y) * radii * rng.uniform(0.91, 1.12))
    pts = np.array(pts)
    hull = ConvexHull(pts)
    for f, face in zip(hull.simplices, hull.equations):
        c = [blend('90b0d1', 'fffef6', np.clip(0.65 + pts[j, 1] / radii[1] * 0.66, 0, 1)) for j in f]
        m.face(pts[f] + center, c, face[:3], smooth='drift')


def bough_snow(m, path, radii, rng):
    for i, (a, b) in enumerate(itertools.pairwise(path)):
        d = unit(b - a)
        if d[1] > 0.91:
            continue
        up = unit(Y - d[1] * d)
        t = 1.44 * max(radii[i], 0.041)
        v = np.cross(up, d) * t
        start = a + up * radii[i] * 0.69
        stop = b + up * radii[i + 1] * 0.74
        rows = []
        for u, scale in [(0, 0.46), (0.41, 0.96), (1, 0.37)]:
            centre = mix(start, stop, u)
            r = scale * rng.uniform(0.87, 1.15)
            rows.append(
                [centre + r * (v * cos(j * tau / 5) + up * t * 0.84 * sin(j * tau / 5)) for j in range(5)]
            )
        for lo, hi in itertools.pairwise(rows):
            for j in range(5):
                m.face([lo[j - 1], lo[j], hi[j], hi[j - 1]], 'f1f4f9', smooth='snow')
        m.face(rows[0], 'c6d5e2', -d)
        m.face(rows[-1], 'c6d5e2', d)


def cloud(m, center, radii, rng, *, strength=1, far=False, sprays=11):
    """A shaded core and a loose skirt of folded, leaf-shaped fringes."""
    count = 11 if far else 21
    points = []
    for j in range(count):
        t = 1 - 2 * (j + 0.5) / count
        points.append((radial(j * 2.4) * np.sqrt(1 - t * t) + t * Y) * rng.uniform(0.83, 1.19))
    points = np.array(points)
    positions = points * radii
    hull = ConvexHull(positions)
    for f, plane in zip(hull.simplices, hull.equations):
        n = plane[:3]
        x, y = [(1, 2), (0, 2), (0, 1)][abs(n).argmax()]
        uv = [(122 + p[x] * 77, 110 - p[y] * 79) for p in points[f]]
        colours = [tint('ffffff', strength * (0.89 + 0.19 * p[1])) for p in points[f]]
        m.face(center + positions[f], colours, n, uv=uv, smooth='leaves')
    for j in range(6 if far else sprays):
        a = j * 2.4 + rng.uniform(-0.3, 0.3)
        side = radial(a + pi / 2)
        out = radial(a)
        tall = j % 3 == 1
        tip = out * radii * rng.uniform(0.98, 1.37) - Y * radii[1] * rng.uniform(0.48, 1.1)
        shoulder = center + out * radii * 0.16 + Y * radii[1] * (0.91 if tall else rng.uniform(0.08, 0.61))
        drop = tip + (0.31 if tall else -0.12) * radii[1] * Y
        end = center + drop
        reach = side * radii * rng.uniform(0.42, 0.92)
        if far:
            reach *= 1.09
        c = tint('ffffff', strength * (1.03 if tall else 0.8))
        top = tint(c, 1.13)
        y = 2 if j % 2 else 196
        normal = unit(Y * 0.66 + out * 0.72)
        for sign in (-1, 1):
            m.face(
                [
                    shoulder,
                    shoulder + reach * sign - Y * 0.19 * radii[1],
                    end + reach * sign - Y * 0.19 * radii[1],
                    end + Y * 0.12 * radii[1],
                ],
                [top, top, c, c],
                normal,
                uv=[(337, y), (337 + 103 * sign, y), (337 + 103 * sign, y + 181), (337, y + 181)],
                norm=normal,
            )

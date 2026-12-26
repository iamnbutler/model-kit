"""A town elm with a compact root flare for the circular grille in beck_plots.py.

The heart of each bough is solid. Small folded sprays along its fringe share
a painted leaf sheet. Both levels carry the same silhouette and branch paths.
"""

from functools import lru_cache
from math import cos, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, V, Y, Z, basis, blend, circle, tint, unit
from PIL import Image, ImageDraw


class ElmSheet:
    """Four broken silhouettes, a leaf carpet and a short piece of fissured bark."""

    compact = True

    @staticmethod
    @lru_cache(maxsize=1)
    def image():
        rng = Random(1577)
        size = 512, 752
        image = Image.new("RGBA", size, (184, 196, 156, 0))
        draw = ImageDraw.Draw(image)

        def tone(t):
            return tuple(int(x) for x in tint("fffeef", t))

        def leaf(x, y, d, w, h, c):
            u, v = cos(d), sin(d)

            def pt(a, b):
                return (x + u * a * w - v * b * h, y + v * a * w + u * b * h)

            for sign in [-1, 1]:
                edge = [
                    pt(0.04, 0.56),
                    pt(0.66 * sign, 0.26),
                    pt(0.92 * sign, -0.07),
                    pt(0.6 * sign, -0.32),
                    pt(0, -0.64),
                    pt(0, -0.08),
                ]
                draw.polygon(edge, fill=tone(c * (0.89 if sign == 1 else 1)))
            if rng.random() < 0.45:
                draw.line([pt(0.04, 0.54), pt(0, -0.41)], tone(c * 1.11))

        def twig(x0, y0, a, length, thickness, shade):
            # Alternating pairs are painted in place on each crooked twig.
            last = (x0, y0)
            for j in range(10):
                t = (j + 1) / 10
                x = x0 + length * t * sin(a + 0.094 * cos(4 * t))
                y = y0 - length * t * cos(a + 0.094 * cos(4 * t))
                draw.line([last, (x, y)], tone(0.45), int(1 + (1 - t) * thickness))
                for k in [-1, 1]:
                    d = a + k * rng.uniform(0.37, 1.48)
                    c = rng.uniform(0.71, 1.1) * shade * (0.66 + 0.34 * t)
                    leaf(
                        x + 11 * sin(d), y - 11 * cos(d), d, rng.uniform(7.5, 12), rng.uniform(18, 32), c
                    )
                last = (x, y)
            leaf(x + 8 * sin(a), y - 8 * cos(a), a, 6.2, 22, 1)

        # Every spray grows from the bottom centre of its square.
        for cell in range(4):
            patch = Image.new("RGBA", (256, 256), (184, 196, 156, 0))
            draw = ImageDraw.Draw(patch)
            x0, y0 = 128, 248
            for n in range(2):
                for side in (-1, 1):
                    a = side * rng.uniform(0.49 + 0.27 * n, 0.7 + 0.28 * n)
                    twig(x0, y0 - 22 - 29 * (1 - n), a, min(149, (81 - 9 * n) / abs(sin(a))), 2, 0.88)
            for side in (-1, 1):
                twig(x0, y0 - 47, side * rng.uniform(0.14, 0.39), rng.uniform(121, 139), 2, 0.93)
            twig(x0, y0, rng.uniform(-0.19, 0.19), 206, 4, 1)
            image.paste(patch, (cell % 2 * 256, cell // 2 * 256))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 512, 511, 751), tone(0.75))
        for i in range(1570):
            x = rng.uniform(-9, 521)
            y = rng.uniform(532, 639)
            leaf(
                x,
                y,
                rng.uniform(-2.6, 2.6),
                rng.uniform(4, 12),
                rng.uniform(15, 28),
                rng.uniform(0.62, 1.08),
            )
        draw.rectangle((0, 641, 511, 751), tone(0.84))
        for i in range(720):
            x = rng.uniform(-5, 517)
            y = rng.uniform(643, 786)
            drift = rng.uniform(-4, 4)
            h = rng.uniform(3, 37)
            pts = [
                (x + drift * t + 1.5 * sin(3 * t + x * 0.16 + y * 0.1), max(643, y - h * t))
                for t in np.linspace(0, 1, 5)
            ]
            draw.line(pts, fill=tone(rng.uniform(0.57, 1.08)), width=rng.randint(1, 4))
        for i in range(65):
            x0 = rng.randint(0, 511)
            y0 = rng.randint(648, 742)
            for j in range(4):
                x = x0 + rng.randint(-4, 5)
                y = y0 + rng.randint(-4, 4)
                draw.ellipse((x, y, x + 3, y + 2), fill=(188, 216, 141))
        # Reserve a neutral sample for the ends of the timber.
        draw.rectangle((0, 0, 11, 11), "white")
        return image.quantize(colors=128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)


def timber(m, path, n, seed):
    """Bark follows the grain up each fork, including its change of direction."""
    rng = Random(seed)
    pts = np.array([p[:3] for p in path])
    direction = np.diff(pts, axis=0)
    direction /= np.linalg.norm(direction, axis=1)[:, None]
    guide = Z
    angles = circle(n, rng.uniform(0, 0.4))
    ridges = [rng.uniform(0.85, 1.17) for _ in angles]
    colors = [tint("8f6950", rng.uniform(0.82, 1.12)) for _ in angles]
    rings = []
    smooth = object()
    for j, (x, y, z, width) in enumerate(path):
        axis = (
            direction[0]
            if not j
            else direction[-1]
            if j == len(path) - 1
            else unit(direction[j - 1] + direction[j])
        )
        B = basis(axis, guide)
        guide = B[:, 0]
        points = pts[j] + (angles @ B[:, :2].T) * np.array(ridges)[:, None] * width
        rings.append(points)
        if not j:
            m.face(points, "523f34", -axis)
            continue
        for i in range(n):
            k = (i + 1) % n
            left = 12 + i * 480 / n
            right = 12 + (i + 1) * 480 / n
            vs = [rings[j - 1][i], rings[j - 1][k], points[k], points[i]]
            m.face(
                vs,
                [colors[i], colors[k], colors[k], colors[i]],
                uv=[(left, 748), (right, 748), (right, 646), (left, 646)],
                smooth=smooth,
            )
    m.face(rings[-1], "615138", axis)


# The longest low branch sweeps over the street on -Z. The opposite side is
# slightly clipped to leave room for the windows of an adjoining house.
BOUGHS = (
    ((-0.22, 2.53, -0.09), (-1.05, 3.49, -0.37), (-2.86, 4.19, -1.07), (-3.38, 5.18, -1.45)),
    ((-0.18, 2.59, -0.02), (-0.77, 3.69, 0.67), (-2.19, 4.6, 1.9), (-2.76, 5.64, 2.28)),
    ((-0.28, 2.68, -0.13), (-0.51, 3.43, -1.16), (-1.41, 4.22, -2.46), (-1.21, 5.08, -3.81)),
    ((-0.25, 2.45, -0.12), (0.58, 3.38, -0.28), (1.57, 4.12, -1.79), (1.96, 5.25, -2.45)),
    ((0.67, 3.48, -0.36), (1.07, 4.24, 0.21), (2.04, 4.48, 0.75), (2.32, 5.67, 1.34)),
    ((-0.12, 2.62, -0.06), (0.021, 4.25, 0.38), (0.2, 4.85, 1.79), (0.59, 6.03, 2.59)),
    ((-0.38, 3.09, -0.13), (-0.96, 4.78, -0.52), (-2.2, 5.88, -0.57), (-2.68, 6.97, -0.28)),
    ((-0.07, 3.05, 0.04), (0.49, 4.93, -0.1), (1.71, 6.06, -0.6), (1.68, 7.27, -1.17)),
    ((-0.17, 3.96, -0.04), (-0.16, 5.62, -0.25), (-0.87, 6.51, -1.49), (-1.02, 7.59, -1.93)),
    ((-0.04, 4.06, 0.12), (0.35, 5.96, 0.48), (1.31, 6.73, 1.27), (1.67, 7.51, 1.58)),
    ((-0.19, 4.12, 0.17), (-0.85, 5.76, 0.65), (-1.42, 6.36, 1.64), (-1.37, 7.62, 1.75)),
    ((-0.21, 4.26, 0.04), (-0.47, 6, -0.16), (-0.28, 7.85, 0.42), (-0.43, 8.89, 0.22)),
)


def spray(m, anchor, axis, width, stretch, hue, patch, roll, far):
    """Curl a terminal spray away from its parent shoot, with a raised centre."""
    n = unit(axis)
    left = unit(np.cross(Y, n))
    left = left * cos(roll) + np.cross(n, left) * sin(roll)
    up = unit(np.cross(n, left))
    foot = anchor
    tip = anchor + n * stretch

    def point(s, t):
        return (
            foot
            + t * (tip - foot)
            + width * s * left
            + up * (0.12 * abs(s) - 0.08 * t + 0.32 * t * (1 - t))
        )

    def tex(s, t):
        return (patch % 2 * 256 + 128 + 118 * s, patch // 2 * 256 + 249 - 234 * t)

    def paint(t):
        return tint(hue, 0.77 + 0.34 * t)

    for x0, x1 in [(-1, 1)] if far else [(-1, 0), (0, 1)]:
        for a, b in [(0, 1)] if far else [(0, 0.54), (0.54, 1)]:
            uv = [(x0, a), (x1, a), (x1, b), (x0, b)]
            m.face(
                [point(*q) for q in uv],
                [paint(v) for _, v in uv],
                up,
                uv=[tex(*q) for q in uv],
                norm=[unit(up - 0.24 * s * left + 0.32 * (t - 0.5) * n) for s, t in uv],
            )


def tuft(m, p, r, i, far):
    """Uneven tiers of leaves with ochre tips and a blue-green underside."""
    rng = Random(99131 + i)
    phase = rng.random() * tau
    hue = blend("6a8d43", "34734b", rng.random())
    hue = tint(hue, 0.93 + 0.046 * (p[1] - 5))
    n = 5 if far else 7
    accent = blend(hue, "bcc763", 0.24)
    rings = []
    for j in range(2):
        pts = []
        for k in range(n):
            ang = phase + (k + 0.36 * j) * tau / n
            size = r * rng.uniform(0.59, 0.97)
            pts.append(
                p + V(cos(ang) * size, r * (0.48 * j + rng.uniform(-0.4, -0.10)), sin(ang) * size)
            )
        rings.append(pts)
    high = p + V(-0.12, 0.601, 0.15) * r
    low = p + V(0.06, -0.55, -0.12) * r
    g = object()
    for k in range(n):
        h = (k + 1) % n
        a, b = rings[0][k], rings[0][h]
        d, c = rings[1][k], rings[1][h]
        u = rng.uniform(4, 326)
        width = rng.uniform(112, 171)
        shade = blend(hue, "264e31", 0.43)
        lower = tint(hue, 0.92)
        light = tint(accent, 1.04)
        m.face(
            [low, a, b],
            [shade, lower, lower],
            -Y,
            [(u + 0.5 * width, 637), (u, 539), (u + width, 539)],
            smooth=g,
        )
        m.face(
            [a, b, c, d],
            [lower, lower, light, light],
            (a + b) / 2 - p,
            [(u, 630), (u + width, 630), (u + width, 519), (u, 519)],
            smooth=g,
        )
        m.face(
            [d, c, high],
            [light, light, tint(accent, 1.12)],
            Y,
            [(u, 631), (u + width, 631), (u + 0.5 * width, 522)],
            smooth=g,
        )
    # Keep the tip directions in sync when replacing the rounded core at distance.
    rng = Random(2654 + i)
    for k in range(12):
        theta = phase + 2.4 * k
        axis = unit(
            V(cos(theta), rng.uniform(-0.62, 0.07) if k % 2 else rng.uniform(0.26, 1.78), sin(theta))
        )
        anchor = p + axis * r * 0.33
        spray(
            m,
            anchor,
            axis,
            r * rng.uniform(0.68, 0.90),
            r * rng.uniform(0.86, 1.35),
            tint(accent if k % 2 == 0 else hue, rng.uniform(1.02, 1.34)),
            rng.randrange(4),
            rng.uniform(-1.23, 1.23),
            far,
        )


def elm(far=False):
    """A forked elm for the shop court. Its visible roots lie inside a 0.8 m radius."""
    m = Mesh(paint=ElmSheet(), both=True, cut=True, rough=0.91)
    trunk = [
        (0, 0, 0, 0.598),
        (0, 0.252, 0, 0.48),
        (0.045, 0.53, -0.033, 0.38),
        (0.072, 1.16, -0.06, 0.349),
        (-0.024, 1.76, -0.053, 0.324),
        (-0.221, 2.64, -0.113, 0.37),
        (-0.278, 3.11, -0.07, 0.281),
        (-0.145, 4.27, 0.064, 0.211),
        (-0.233, 4.66, 0.22, 0.129),
    ]
    timber(m, trunk, 8 if far else 13, 818)
    rng = Random(744)
    if not far:
        for i in range(8):
            theta = i * tau / 8
            u = V(cos(theta), 0, sin(theta))
            scale = rng.uniform(0.65, 0.76)
            timber(
                m,
                [
                    (*(u * scale + Y * 0.056), 0.045),
                    (*(u * 0.47 + 0.18 * Y), 0.138),
                    (*(u * 0.281 + 0.481 * Y), 0.134),
                    (*(u * 0.184 + 0.815 * Y), 0.078),
                ],
                5,
                112 + i,
            )
    for i, points in enumerate(BOUGHS):
        a, b, c, d = (V(*q) for q in points)
        timber(
            m,
            [(*a, 0.21 if i in (1, 2, 3, 11) else 0.159), (*b, 0.148), (*c, 0.092), (*d, 0.036)],
            4 if far else 7,
            152 + i,
        )
        # The smaller forks curve back towards the centre and hang below the main tip.
        side = unit(np.cross(Y, d - b))
        for k in (-1, 1):
            origin = b + (c - b) * (0.35 + 0.2 * k)
            end = (
                c
                + side * k * (1.15 if k == 1 else 0.88)
                + unit(c - b) * 0.36
                + Y * (0.48 if k == 1 else 0.19)
            )
            elbow = (origin + end) * 0.5 - 0.21 * Y
            if i in (3, 4, 7, 9):
                end[0] = min(2.29, end[0])
            if not far:
                timber(m, [(*origin, 0.081), (*elbow, 0.061), (*end, 0.022)], 4, 903 + i * 2 + k)
            else:
                m.cylinder(origin, end, (0.073, 0.028), "79563a", 4, caps=False)
            tuft(m, end, 0.72 if k == 1 else 0.68, 4 * i + 1 + k, far)
        tuft(m, d, 0.93 if i not in (4, 7) else 0.836, 4 * i + 3, far)
        tuft(m, (c + d) * 0.5 + Y * 0.34, 0.89, 4 * i + 1, far)
    return m

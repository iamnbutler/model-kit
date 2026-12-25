"""Fit the clay of the removable mill-gable to the longer millhouse roof."""

from functools import lru_cache
from itertools import pairwise
from math import hypot
from types import SimpleNamespace

import millstock
import numpy as np
from mesh import V, X, Y, Z, unit
from PIL import Image
from scipy.interpolate import RegularGridInterpolator
from watermill import project

SIDES = (-1, 1)
RIDGE = -2.04
REAR, FRONT = -3.502, 0.541
WIDTH, HEIGHT = 1040, 752
SCALE = hypot(1, 1.1)
STEP = 1.41 / 7
UV_START, UV_END = -0.086, 1.41 * SCALE + 0.024
LEVEL = 7.632
APEX = 7.859729


@lru_cache(maxsize=1)
def sheet():
    """Unbend the roof before casting. The two original slopes get independent
    colour and tangent-space relief in the same order as their tile courses.
    """
    doc, b = millstock.original("mill-gable")
    part = doc["meshes"][0]["primitives"][0]
    faces = millstock.faces(doc, b, {"primitives": [part]})
    g = SimpleNamespace(
        p=faces["POSITION"].astype(float),
        n=faces["NORMAL"],
        color=faces["COLOR_0"],
        uv=faces["TEXCOORD_0"],
        grain=millstock.picture(doc, b, 0).convert("RGB"),
    )
    soffit = [j + 22 * i + k for j in (128, 1994) for i in range(9) for k in range(10)]
    points = np.unique(g.p[soffit].reshape(-1, 3).round(5), axis=0)
    x, z = np.unique(points[:, 0]), np.unique(points[:, 2])
    surface = RegularGridInterpolator(
        (x, z),
        points[np.lexsort((points[:, 2], points[:, 0])), 1].reshape(len(x), -1),
        bounds_error=False,
        fill_value=None,
    )
    centre = x[len(x) // 2]
    g.p[:, :, 1] -= surface(g.p[:, :, [0, 2]]) + 1.1 * abs(g.p[:, :, 0] - centre)
    g.p[:, :, 0] -= centre
    base = Image.new("RGB", (WIDTH, HEIGHT * 2))
    normal = Image.new("RGB", base.size)
    # Ten triangles per tuft, twenty per shingle. Leave the moss in 3D.
    for sign, start, end in [(-1, 398, 1958), (1, 2264, 3754)]:
        groups = np.arange(start, end).reshape(-1, 10)
        red, green, _ = g.color[groups].mean((1, 2)).T
        tiles = groups[red > green].ravel()
        basis = np.column_stack((Z, unit(sign * X - 1.1 * Y), unit(1.1 * sign * X + Y)))
        box = (z.min(), UV_START, z.max(), UV_END)
        paint, relief = project(g, tiles, box, basis, WIDTH, HEIGHT, (84, 41, 29), 0.18)
        top = 0 if sign < 0 else HEIGHT
        base.paste(paint, (0, top))
        normal.paste(relief, (0, top))
    return base, normal.quantize(127, dither=Image.Dither.NONE)


def eave(sign):
    return -3.674 if sign < 0 else 2.738


def height(x, z):
    """Main gable to the left, extended pitch to the right of the runner."""
    run = x - RIDGE
    dip = 1 - abs(2 * (z - REAR) / (FRONT - REAR) - 1)
    return LEVEL - abs(run) * (1.11 if run < 0 else 0.84) - 0.078 * dip


def point(x, z, offset):
    return V(x, height(x, z) + offset, z)


def cover(m):
    poles = np.linspace(REAR, FRONT, 5)

    def put(p, uv, side, n):
        m.face(p, "ffffff", side, uv=np.array(uv) * 256, norm=n)

    for sign in SIDES:
        rows = 7 if sign < 0 else 18
        edge = eave(sign)
        side = X * sign
        n = unit(Y + (1.11 if sign < 0 else 0.84) * side)
        lines = np.linspace(RIDGE, edge, rows + 1)
        for k, (l, r) in enumerate(pairwise(lines)):
            band = k if sign < 0 else k % 6 + (k // 6) % 2

            def sample_at(z, j, level, band=band, k=k, sign=sign):
                u = 0.009 + 0.982 * (z - REAR) / (FRONT - REAR)
                # Mirror only a repeated strip of the long pitch. The short
                # pitch shares its centre vertex across all seven courses.
                if sign > 0 and k // 6 == 1:
                    u = 1 - u
                at = (band + j) * STEP * SCALE - 1.1 * level / SCALE
                v = (at - UV_START) / (UV_END - UV_START)
                return (u, (v + (sign > 0)) / 2)

            for a, b in pairwise(poles):
                q, r0 = point(l, a, 0.056), point(l, b, 0.056)
                v, w = point(r, a, 0.112), point(r, b, 0.112)
                put(
                    [q, r0, w, v],
                    [
                        sample_at(z, j, level)
                        for z, j, level in [(a, 0, 0.056), (b, 0, 0.056), (b, 1, 0.112), (a, 1, 0.112)]
                    ],
                    Y,
                    n,
                )
                if k < rows - 1:
                    put(
                        [v, w, point(r, b, 0.056), point(r, a, 0.056)],
                        [sample_at(z, 1, h) for z, h in [(a, 0.112), (b, 0.112), (b, 0.056), (a, 0.056)]],
                        side,
                        n,
                    )


def finish(doc, b):
    prim = doc["meshes"][2]["primitives"][0]
    base, normal = sheet()
    colour = millstock.texture(doc, b, base, quality=88)
    relief = millstock.texture(doc, b, normal)
    prim["material"] = len(doc["materials"])
    doc["materials"].append(
        {
            "name": "Hewn clay",
            "normalTexture": {"index": relief},
            "pbrMetallicRoughness": {
                "roughnessFactor": 0.65,
                "metallicFactor": 0,
                "baseColorTexture": {"index": colour},
            },
        }
    )
    millstock.tangents(doc, b, prim)


def edging(m):
    """Fold the ridge and return the eaves over a boarded soffit."""
    poles = np.linspace(REAR, FRONT, 5)
    for sign in SIDES:
        edge = eave(sign)

        for a, b in pairwise(poles):
            q, r = point(edge, a, -0.122), point(edge, b, -0.122)
            t, w = point(RIDGE, a, -0.122), point(RIDGE, b, -0.122)
            m.face([q, r, w, t], "593527", -Y, uv=[(0, 3), (270, 3), (270, 119), (0, 119)])
            m.face(
                [q, r, r + 0.234 * Y, q + 0.234 * Y],
                "653626",
                sign * X,
                uv=[(0, 55), (305, 55), (305, 112), (0, 112)],
            )
        for n, z in [(-1, REAR), (1, FRONT)]:
            v = 0.011 * n * Z
            for j, (a, b) in enumerate(pairwise(np.linspace(RIDGE, edge, 4 if sign < 0 else 7))):
                upper = [point(x, z, 0.123) for x in (a, b)]
                if b == edge:
                    upper[1] += sign * 0.011 * X
                q, r = upper
                h = Y * 0.267
                d = n * 0.097 * Z
                paint = ["763f28", "663622", "723e27"][j % 3]
                m.face(
                    [q + v, r + v, r + v - h, q + v - h], paint, n * Z, uv=[(0, 31), (187, 31), (187, 98), (0, 98)]
                )
                m.face([q + v, r + v, r - d, q - d], "874629", Y)
                m.face([q + v - h, r + v - h, r - d - h, q - d - h], "572f24", -Y)
                if b == edge:
                    tip = r + v
                    m.face([tip, tip - v - d, tip - v - d - h, tip - h], paint, sign * X)
    # Cap tiles share ends along the wave of the ridge.
    cap = [
        (-0.131, 0.021),
        (-0.134, 0.141),
        (-0.075, 0.209),
        (0, APEX - LEVEL),
        (0.075, 0.209),
        (0.134, 0.141),
        (0.131, 0.021),
        (0, -0.032),
    ]
    zs = np.linspace(REAR - 0.016, FRONT + 0.024, 13)

    def top(z):
        return V(RIDGE, height(RIDGE, np.clip(z, REAR, FRONT)), z)

    for j, (a, b) in enumerate(pairwise(zs)):
        c = ("8b5038", "9a6144", "8b513a", "a46d4e")[j % 4]
        for (x, y), (r, t) in pairwise(cap + [cap[0]]):
            u, v = V(x, y, 0), V(r, t, 0)
            m.face(
                [top(a) + u, top(b) + u, top(b) + v, top(a) + v],
                c,
                u + v - 0.21 * Y,
                uv=[(4, 26), (99, 26), (99, 63), (4, 63)],
            )
    for z, n in [(zs[0], -Z), (zs[-1], Z)]:
        m.face([top(z) + V(x, y, 0) for x, y in cap], "955239", n)


def sprouts(m):
    """Leaf clusters at the tile lips, rooted down into each course."""
    spots = [
        (-1, 3, 0.23),
        (-1, 4, 0.21),
        (-1, 6, 0.69),
        (-1, 1, 0.91),
        (1, 2, 0.15),
        (1, 7, 0.74),
        (1, 8, 0.78),
        (1, 13, 0.49),
        (1, 15, 0.86),
    ]
    for k, (sign, row, fraction) in enumerate(spots):
        count = 7 if sign < 0 else 18
        x = RIDGE + (eave(sign) - RIDGE) * (row - 0.19) / count
        for j in range(2):
            z = REAR + (FRONT - REAR) * fraction + j * 0.058
            centre = V(x, height(x, z) + 0.076, z)
            side = unit(X * sign - (1.11 if sign < 0 else 0.84) * Y)
            n = unit(Y + X * sign * (1.11 if sign < 0 else 0.84))
            r = (0.049, 0.036)[j]
            tip = centre + n * r * 1.52
            c = ("445925", "69832d", "839136", "36592b")[(k + j) % 4]
            points = [centre + r * t for t in (Z, side, -Z, -side)]
            for a, b in pairwise(points + [points[0]]):
                m.face([a, b, tip], c, n)

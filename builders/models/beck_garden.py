"""Gravel and flower borders shared by Beckford gardens and riverbanks.

Called from beck_plots.py. The grass side of each plot faces the river on +Z.
"""

from math import cos, pi, sin, tau
from random import Random

import numpy as np
from beck_river import bloom, grass_clump
from finish import Pixels, Surface, normals
from mesh import Mesh, V, X, Y, Z, blend, rgb, tint, unit
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter


def paths(x, z):
    """Signed offset from the edge of a winding path with a spur to the river."""
    centre = 1.76 + 0.49 * np.cos(tau * x / 7.5)
    walk = np.abs(z - centre) - 0.70
    turn = np.hypot(x - 0.22 * np.sin((z - 2.2) * 2), np.minimum(z - 1.8, 0)) - 0.675
    return np.minimum(walk, turn)


def garden_maps(atlas):
    """A stippled surface on the same scale and stonework as the house plots."""
    rng = np.random.default_rng(469)
    z, x = np.mgrid[-3.75:3.75:480j, -3.75:3.75:480j]

    def cloud(sigma):
        a = gaussian_filter(rng.standard_normal(x.shape), sigma)
        return a / np.std(a)

    noise = cloud(3)
    land = paths(x, z) + 0.046 * noise + 0.032 * cloud(1)
    green = np.clip(land * 6 + 0.5, 0, 1)
    earth = rgb("bc976b") + cloud(11)[:, :, None] * V(6, 5, 4)
    grass = rgb("7f983c") + cloud(28)[:, :, None] * V(7, 8, 4) + noise[:, :, None] * V(8, 7, 5)
    wear = np.exp(-np.square(land * 7))
    paint = earth + (grass - earth) * green[:, :, None]
    paint += (cloud(0.6) * 5 - wear * 11)[:, :, None]
    im = Image.fromarray(np.clip(paint, 0, 255).astype("uint8"))
    draw = ImageDraw.Draw(im)
    marks = Random(877)
    for _ in range(2850):
        u = marks.randrange(480)
        v = marks.randrange(480)
        c = tuple(int(a) for a in tint(im.getpixel((u, v)), marks.uniform(0.68, 1.26)))
        if green[v, u] > 0.5:
            draw.polygon(
                [(u, v), (u + 2, v - 1), (u + marks.randint(-2, 4), v - marks.randint(3, 6))], fill=c
            )
        else:
            draw.ellipse((u, v, u + marks.randint(1, 4), v + 1), fill=c)
    color, bump = atlas
    sheet = color.image().convert("RGB")
    sheet.paste(im, (16, 16))
    normal = bump.convert("RGB")
    height = green * 0.024 + 0.0025 * noise + 0.0013 * cloud(0.7) - 0.035 * wear
    normal.paste(normals(height, 0.015625, wrap=False).convert("RGB"), (16, 16))
    palette = {"colors": 128, "dither": Image.Dither.NONE}
    return Pixels(sheet.quantize(**palette)), normal.quantize(**palette)


def garden(atlas, base, height):
    paint, bump = garden_maps(atlas)
    m = Surface(paint=paint, normal=bump, repeat=False, rough=0.9)
    base(m, 7.5, 7.5, height)
    rng = Random(752)
    for x in np.linspace(-3.5, 3.5, 23):
        for d in (-1, 1):
            z = 1.76 + 0.49 * cos(tau * x / 7.5) + d * rng.uniform(0.716, 0.794)
            if paths(x, z) < -0.044:
                continue
            p = V(x + rng.uniform(-0.055, 0.055), -0.018, z)
            r = rng.uniform(0.06, 0.147)
            m.lathe(
                p,
                [(r * 0.84, 0), (r, 0.026), (r * 0.77, rng.uniform(0.05, 0.076))],
                5,
                rng.choice(("947b5b", "ad9671", "917f6d", "b59b79")),
                phase=x,
            )
    # Leave the central trunk and rear verge clear for loose scene pieces.
    for _ in range(96):
        x, z = rng.uniform(-3.36, 3.36), rng.uniform(-3.35, 3.35)
        if paths(x, z) < 0.216 or abs(x) < 1.54 and abs(z) < 1.48:
            continue
        p = V(x, -0.012, z)
        grass_clump(m, p, rng, 7, rng.uniform(0.14, 0.31))
        if rng.random() < 0.46:
            hue = rng.choice(("fff29d", "fab55d", "fff5d4", "fce9ab", "f67b5b"))
            for j in range(rng.randrange(1, 4)):
                bloom(m, p + X * 0.09 * (j - 1), rng, hue)
    return m


def leaf(m, foot, tip, width, hue, far=False):
    """A creased leaf, with unequal notches and a vein along the fold."""
    d = unit(tip - foot)
    v = unit(np.cross(d, Y if abs(d[1]) < 0.91 else Z))
    n = unit(np.cross(v, d))
    mid = foot * 0.52 + tip * 0.48 + n * width * 0.44
    for k in (-1, 1):
        a = foot * 0.77 + tip * 0.23 + k * width * 0.63 * v
        b = mid + k * v * width - n * width * 0.51
        c = foot * 0.24 + tip * 0.76 + k * width * 0.68 * v - n * width * 0.28
        shade = tint(hue, 1 + 0.086 * k)
        if far:
            m.face([foot, b + 0.46 * n * width, tip], [tint(hue, 0.87), shade, tint(shade, 1.085)], n)
            continue
        for p, q in ((foot, a), (a, b), (b, c), (c, tip)):
            m.face([p, q, mid], [shade, tint(shade, 1.085), tint(hue, 0.87)], n)


def blossom(m, p, n, phase, fruit, far=False):
    n = unit(n)
    u = unit(np.cross(n, X if abs(n[0]) < 0.9 else Z))
    v = np.cross(n, u)
    if far:
        if fruit:
            profile = [(0, -0.01), (0.04, 0.033), (0.012, 0.083, "eb533a")]
            m.lathe(p, profile, 4, "ad3821", axis=n)
        else:
            m.lathe(
                p, [(0.108, 0.035), (0.03, 0.003), (0, 0.022, "ffc03a")], 6, "ffbea9", axis=n, caps=False
            )
        return
    if fruit:
        m.lathe(
            p,
            [
                (0.019, -0.006),
                (0.032, 0.012, "ad3821"),
                (0.025, 0.064, "eb533a"),
                (0.013, 0.072, "db3924"),
                (0.014, 0.083, "49392d"),
            ],
            6,
            "8c4024",
            axis=n,
        )
        return
    for j in range(5):
        t = phase + tau * j / 5
        d = u * cos(t) + v * sin(t)
        a = -u * sin(t) + v * cos(t)
        color = ("f29796", "fff0d4", "ffac9e", "ffe3c4")[(int(phase) % 4)]
        tip = blend(color, "fff6e8", 0.68)
        left = p + d * 0.065 - a * 0.051 + n * 0.025
        right = p + d * 0.067 + a * 0.054 + n * 0.022
        centre = p + d * 0.091 + n * 0.035
        for k, l in ((1, right), (-1, left)):
            q = p + d * 0.098 + a * 0.024 * k + n * 0.042
            m.face((p, l, q, centre), ["d96c66", color, tip, color], n)
    m.lathe(p, [(0.017, -0.012), (0.029, 0.018), (0.018, 0.032, "ffde57")], 7, "e18d15", axis=n)


def briar(fruit=False, far=False):
    """Arching green stems with folded leaflets, field roses or hips."""
    m = Mesh(ao=0.151, both=True)
    rng = Random(394)
    tint_rng = Random(233)
    for j in range(13):
        az = 2.399963 * j
        d = V(cos(az), 0, sin(az))
        c = V(-d[2], 0, d[0])
        # Long side canes frame the natural break at the centre.
        w = rng.uniform(0.56, 1.15) if j % 3 else rng.uniform(0.24, 0.59)
        h = rng.uniform(0.76, 1.37) if j % 3 else rng.uniform(1.2, 1.6)
        # Leave a distinct root footprint for each cane and space the new shoots inside.
        foot = V(rng.uniform(0.291, 0.33) * d[0], 0.055, rng.uniform(0.162, 0.182) * d[2])
        path = [foot - 0.055 * Y]
        for i in range(9):
            t = i / 8
            pt = foot + V(w * d[0] * t, h * (1.64 * t - 0.875 * t * t), w * d[2] * t * 0.68)
            pt += c * 0.046 * sin(7 * t) + Y * rng.uniform(0, 0.052) * t
            path.append(pt)
            if i < 2:
                continue
            color = rng.choice(("386d38", "598334", "719539", "487032", "648e39"))
            if fruit:
                color = blend(color, "b7842d", tint_rng.uniform(0.05, 0.61))
            angle = rng.uniform(0, tau)
            for k in range(4):
                a = angle + k * pi / 2
                tip = pt + V(0.192 * cos(a), rng.uniform(-0.07, 0.18), 0.185 * sin(a))
                leaf(m, pt, tip, rng.uniform(0.068, 0.102), color, far)
            if i == 8 or i == 5 and j % 2:
                n = unit(d + Y * rng.uniform(0.26, 1.5) + c * float(i == 5))
                head = pt + 0.163 * n
                m.cylinder(pt, head + 0.019 * n if far else head, 0.008, "508335", 4, caps=False)
                blossom(m, head, n, j + i, fruit, far)
        m.pipe(
            path,
            np.linspace(0.023, 0.009, len(path)),
            [blend("66492c", "788739", t) for t in np.linspace(0, 1, len(path))],
            3 if far else 5,
            ref=X,
        )
    # Secondary suckers break up the bare silhouette below the arching canes.
    for j in range(12):
        a = j * tau / 12
        d = V(cos(a), 0, sin(a))
        height = rng.uniform(0.32, 0.68)
        p = V(0.185 * d[0], 0, 0.089 * d[2])
        q = V(0.64 * d[0], height * 0.74, 0.46 * d[2])
        last = q + 0.2 * d - Y * 0.075
        m.pipe(
            [p, p + 0.076 * Y, (p + q) / 2 + Y * 0.094, q, last],
            [0.017, 0.018, 0.013, 0.012, 0.007],
            "67572a",
            3 if far else 4,
            ref=X,
        )
        for branch in ((p + q) / 2 + Y * 0.094, q, last):
            for k in (-1, 0, 1):
                t = a + 1.11 * k
                tip = branch + V(0.17 * cos(t), rng.uniform(-0.063, 0.137), 0.176 * sin(t))
                hue = rng.choice(("35632b", "486f32", "739338", "626e2c"))
                if fruit:
                    hue = blend(hue, "aa752e", tint_rng.uniform(0.1, 0.44))
                leaf(m, branch, tip, rng.uniform(0.062, 0.10), hue, far)
    return m

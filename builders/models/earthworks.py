"""Clods of parched clay and faulted lava. The base carries the colour
of the cracks. Each plate on top has a separate, slightly lifted rim.
"""

import itertools
from math import cos, sin, tau
from random import Random

import numpy as np
from mesh import V, Y, Z, blend, tint
from PIL import Image, ImageDraw
from scipy.spatial import Voronoi
from wildground import cobble, ramp
from wildleaf import radial

from bedrock import GRAVEL, STRAW, rock_group
from landform import BORDER, STONE, Land, bulb, fan, register, wash
from tarn import cycle

POOL = -0.022


class Heat:
    """An emissive map that shares the UVs of the soil, black on the rock."""

    def __init__(self, ground):
        self.ground = ground

    def image(self):
        rgb = np.asarray(self.ground.top)
        footprint = (rgb[:, :, 0].astype(float) - rgb[:, :, 2]) > 119
        size = self.ground.width + 2 * BORDER
        im = Image.new('RGB', (size + STONE, size))
        im.paste(
            Image.fromarray(np.where(footprint[:, :, None], rgb, 0).astype('uint8')), (BORDER, BORDER)
        )
        return im.quantize(64, dither=Image.Dither.NONE)


def fissure(x, z):
    return abs(x - 0.381 * np.sin(3.13 * z) - 0.27 * z - 0.094 * np.cos(6 * z))


class Earth(Land):
    def height(self, x, z):
        wave = 0.032 * np.sin(5 * x - 3 * z) * np.cos(2.2 * z + 0.73)
        b = lambda *a: bulb(x, z, *a)
        if self.kind == 'lava-field':
            level = (
                0.062
                + 0.14 * ramp(fissure(x, z), 0.1, 0.57)
                + 0.28 * b(1.04, -0.69, 0.61, 0.63)
                + 0.39 * b(-1.23, -0.53, 0.72, 0.91)
            )
        else:
            level = (
                0.026
                - 0.165 * b(-0.61, -0.26, 0.91, 0.71, 0.86)
                - 0.137 * b(0.73, 0.76, 0.73, 0.61, -0.72)
                + 0.081 * b(0.93, -0.86, 0.71, 0.72)
            )
        return self.border(x, z, 0.54) * (level + wave)

    def colours(self, x, z, h, big, brush, grain):
        field = self.grass(x, z, h, big, brush, grain)
        surface = self.border(x, z, 0.57)
        if self.winter:
            return wash(field, 'b3cbdc', surface * ramp(h, 0.09, -0.094) * 0.71)
        t = 0.49 + 0.18 * big + 0.24 * brush + 0.079 * grain
        if self.kind == 'lava-field':
            ash = wash('2e252d', '685150', t)
            heat = ramp(fissure(x, z) + 0.058 * big + 0.046 * brush, 1.13, 0.08)
            melt = wash('b11b06', 'ff7212', t)
            melt = wash(melt, 'ffde50', ramp(t, 0.57, 1.21))
            soil = wash(ash, melt, heat if self.stage == 'hot' else heat * 0.023)
        else:
            earth = wash('785439', 'bf8953', t)
            clay = wash('6e4533', 'a86a42', t)
            soil = wash(earth, clay, ramp(surface, 0.54, 0.92))
            if self.stage == 'rain':
                soil = wash(soil, '593c32', 0.47)
        return wash(field, soil, surface)

    def paint(self):
        image = super().paint()
        if not self.winter or self.kind != 'clay-pan':
            return image
        # A bounding hare plants its two long hind feet ahead of the
        # offset forepaws. All four marks sit in the snow.
        d = ImageDraw.Draw(image)
        n = self.res / 4
        for i in range(6):
            z = -1.57 + 0.589 * i
            x = 0.46 * sin(z * 1.3) + 0.38 * z
            for a, b, w, l in [
                (-0.116, 0.12, 0.047, 0.091),
                (0.111, 0.104, 0.051, 0.098),
                (-0.031, -0.079, 0.038, 0.048),
                (0.043, -0.136, 0.034, 0.051),
            ]:
                u, v = (2 + x + a + 0.31 * b) * n, (2 + z + b) * n
                for dy, scale, c in [(1, 1.33, '#ffffff'), (0, 1, '#b4cfdf'), (-1, 0.72, '#7596ac')]:
                    r, t = scale * w * n, scale * l * n
                    d.ellipse((u - r, v - t + dy, u + r, v + t + dy), c)
        return image


def plates(m, land):
    rng = Random(land.seed + 1353)
    hot = land.stage == 'hot'
    lava = land.kind == 'lava-field'
    count = 178 if lava else 278
    cloud = np.random.default_rng(land.seed).uniform(-2.33, 2.33, (count, 2))
    vor = Voronoi(cloud)
    for index in vor.point_region:
        region = vor.regions[index]
        if -1 in region or len(region) < 3:
            continue
        poly = vor.vertices[region]
        if abs(poly).max() > 1.86:
            continue
        a, b = poly.mean(axis=0)
        r = fissure(a, b)
        if lava and r < 0.11:
            continue
        if land.winter and ((not lava and (a * a + b * b) < 1.77) or lava and r > 0.75):
            continue
        if lava:
            gap = rng.uniform(0.69, 0.92) if r < 0.62 else 0.92
            height = rng.uniform(0.034, 0.113)
            c = rng.choice(['423d49', '413745', '49414c', '604f57', '514857'])
            rim = blend('feb732', c, ramp(r, 0.096, 0.71)) if hot else tint(c, 0.73)
            sky = tint(c, rng.uniform(0.9, 1.19))
            low = tint(c, 0.76)
        else:
            gap = rng.uniform(0.927, 0.985)
            height = rng.uniform(0.014, 0.028)
            c = rng.choice(['bf8146', 'c88850', 'e2a962', 'c78649', 'da9c5d'])
            sky = tint(c, 0.71 if land.stage == 'rain' else 1.12)
            rim = tint(sky, 1.08)
            low = tint(c, 0.42)
        if not lava and not land.winter:
            outer = ramp(np.hypot(a, b) + 0.17 * sin(4.9 * a - 2 * b), 1.26, 2.13)
            height *= 1 - 0.81 * outer
            sky = tint(sky, 1 - 0.36 * outer)
            rim = tint(sky, 1.036)
        if land.winter:
            sky, rim = 'edf5f7', 'bacedd'
        mid = land.point(a, b, height)
        edges = []
        for x, z in poly:
            u, v = a + gap * (x - a), b + gap * (z - b)
            p = land.point(u, v)
            d = V(u - a, 0, v - b)
            lift = height * rng.uniform(0.97, 1.37)
            if not lava:
                lift -= 0.029 * ramp(max(abs(x), abs(z)) + 0.16 * sin(5 * x - 3 * z), 1.37, 1.81)
            top = p + Y * lift
            edges.append([p - Y * 0.067, top - Y * 0.007, top - d * 0.113])
        for j, (p, q, t) in enumerate(edges):
            last, wall, cap = edges[j - 1]
            outward = p + last - 2 * mid
            outward[1] = 0
            m.face([last, p, q, wall], [low, low, rim, rim], outward)
            m.face([wall, q, t, cap], [rim, rim, sky, sky], Y)
            m.face([cap, t, mid], [sky, sky, tint(sky, 0.94)], Y)


def puddles(m, land):
    # A shared water table. High points of the cracked ground stay visible.
    strip = np.linspace(-1.69, 1.69, 15)
    for x, x1 in itertools.pairwise(strip):
        for z, z1 in itertools.pairwise(strip):
            ps = [V(u, POOL, v) for u, v in [(x, z), (x1, z), (x1, z1), (x, z1)]]
            cs = [
                blend('427379', 'adc5be', 0.57 + 0.19 * sin(p[0] * 9 + p[2] * 17) + 0.21 * cos(p[2] * 4))
                for p in ps
            ]
            m.face(ps, cs, Y)
    rng = Random(442)
    for k in range(3):
        offset = cycle(m, k, 'Rain ripple ' + str(k + 1), Z * 0.024, -Y * 0.022)
        for a, b in [(-0.61, -0.26), (0.73, 0.76)]:
            p = (
                V(a + rng.uniform(-0.21, 0.21), POOL + 0.004 + k * 0.001, b + rng.uniform(-0.18, 0.18))
                + offset
            )
            r = rng.uniform(0.09, 0.27)
            for i in range(21):
                d, e = radial(tau * i / 20), radial(tau * (i + 1) / 20)
                if i in (4, 6, 7, 13, 17, 20):
                    continue
                m.face(
                    [p + r * d, p + r * e, p + (r + 0.014) * e, p + (r + 0.014) * d],
                    ['aac3bb', 'bcd3cf', 'effffc', 'e3fcff'],
                    Y,
                )


def cracked(kind, state):
    land = Earth(kind, 922 if kind == 'clay-pan' else 931, state)
    m = land.mesh()
    plates(m, land)
    if kind == 'lava-field':
        shapes = [
            (-1.11, -0.93, 0.81, 0.78, 0.91),
            (-1.49, -0.46, 0.48, 0.56, 0.56),
            (0.89, -1.31, 0.61, 0.43, 0.72),
            (1.22, -0.88, 0.66, 0.32, 0.79),
            (1.17, 0.83, 0.71, 0.61, 0.81),
            (-1.08, 0.81, 0.72, 0.51, 0.56),
        ]
        rock_group(m, land, shapes, 55, 'basalt', 'column')
        if state == 'hot':
            m.glow = (0.82, 0.61, 0.46)
            m.paint.light = Heat(m.paint)
    else:
        rng = Random(219)
        for a, b in [(-1.31, -0.81), (1.24, -0.56), (-0.91, 1.26), (1.27, 0.94)]:
            for j in range(13):
                x, z = a + rng.uniform(-0.38, 0.38), b + rng.uniform(-0.38, 0.38)
                r = rng.uniform(0.039, 0.15)
                p = land.point(x, z, -0.011)
                if j % 4 == 0:
                    fan(m, p, r * 2.03, rng, STRAW)
                else:
                    cobble(m, p, r, r * 0.84, r * 0.57, rng, GRAVEL, n=5)
        if state == 'rain':
            puddles(m, land)
    return m


def make(add):
    directions = '4 m square. All four sides meet level ground.'
    register(
        add,
        'Ground surfaces',
        'clay-pan',
        'Cracked clay',
        'drought mud parched rain earth cracked bare soil puddles footprints hare ground tile',
        'Broken clay plates in two shallow hollows. ' + directions,
        lambda s: cracked('clay-pan', s),
        (26, 41),
        [
            ('dry', 'Dry', 'The plates curl upwards as the clay dries.'),
            ('rain', 'After rain', 'Two shallow pools fill with moving ripples.'),
            ('snowy', 'Hare tracks', 'Hare prints cross fresh snow between the sedges.'),
        ],
    )
    register(
        add,
        'Ground surfaces',
        'lava-field',
        'Lava field',
        'basalt volcanic fissure lava hot magma eruption ground igneous rock tile',
        'A crooked seam between plates of dark basalt. ' + directions,
        lambda s: cracked('lava-field', s),
        (28, 36),
        [
            ('hot', 'Hot fissure', 'Orange melt glows through a broken crust.'),
            ('cold', 'Cooled', 'Dark ash lies in the cracks.'),
            ('snowy', 'Snowy', 'The rock edges poke through the snow.'),
        ],
    )

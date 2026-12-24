"""Loose material moved by wind or gravity. Two tiles and a free snowbank."""

from math import cos, sin
from random import Random

import numpy as np
from mesh import Mesh, V, X, Y, Z, blend
from wildground import cobble, ramp

from bedrock import DARK, GRANITE, STRAW, outcrop, rock_group, tussocks
from landform import Land, bulb, fan, register, wash


class Scree(Land):
    def apron(self, x, z):
        taper = ramp(z, -1.63, 1.51)
        return abs(x + 0.31 + 0.39 * np.sin(1.94 * z)) - 0.36 - 1.12 * taper

    def height(self, x, z):
        mask = self.border(x, z)
        face = ramp(self.apron(x, z), 0.34, -0.38)
        return ramp(z, 1.61, -1.61) + mask * (
            0.26 * face
            + 0.47 * bulb(x, z, -0.14, -1.08, 0.91, 0.71)
            + 0.052 * np.sin(5.42 * x + z) * np.sin(3 * z)
        )

    def colours(self, x, z, h, big, brush, grain):
        base = self.grass(x, z, h, big, brush, grain)
        width = ramp(self.apron(x, z) + 0.056 * big + 0.069 * brush, 0.39, -0.04)
        loose = wash('494451', 'aca49b', 0.56 + 0.11 * big + 0.16 * brush + 0.14 * grain)
        return wash(base, loose, self.border(x, z) * width * (0.36 if self.winter else 1))


def slope(stage):
    land = Scree('scree-fan', 606, stage)
    m = land.mesh()
    rng = Random(371)
    rock_group(
        m,
        land,
        [
            (-0.53, -1.21, 0.87, 0.61, 0.71),
            (0.14, -1.32, 1.08, 0.94, 0.83),
            (0.72, -1.07, 0.61, 0.43, 0.82),
            (-0.19, -0.73, 0.74, 0.38, 0.56),
            (-1.28, 0.76, 0.87, 0.41, 0.61),
            (0.49, 1.22, 0.58, 0.34, 0.61),
            (-0.78, 1.49, 0.43, 0.26, 0.47),
        ],
        609,
        'slate',
    )
    for i in range(748):
        x, z = rng.uniform(-1.8, 1.8), rng.uniform(-1.76, 1.79)
        if land.apron(x, z) > rng.uniform(-0.061, 0.19):
            continue
        r = rng.uniform(0.048, 0.19)
        depth = rng.uniform(0.61, 0.94) * r
        h = rng.uniform(0.32, 0.84) * r
        seed = rng.randrange(82513)
        if land.winter and r < 0.121:
            continue
        z0 = land.surface(x, z)
        p = V(x, z0 - 0.21 * r, z)
        if r > 0.158:
            outcrop(
                m,
                p - Y * r * 0.43,
                (r * 1.89, r * 0.63 + h, depth * 2),
                seed,
                'slate',
                'slab',
                slope=0.193 * cos(i),
                shade=1.036 if land.winter else 0.93,
            )
        else:
            cobble(m, p, r, depth, h, Random(seed), DARK if i % 4 == 0 else GRANITE, n=5)
    tussocks(m, land, [(-1.13, -0.72, 0.41), (1.03, 0.61, 0.56), (1.36, -1.12, 0.39)], 128, count=11)
    return m


def crest(x, z):
    return z - 0.58 * np.sin(x * 1.26) - 0.19 * x + 0.061 * np.cos(2.9 * x + z)


class Dunes(Land):
    def height(self, x, z):
        u = crest(x, z)

        # A shallow windward slope curls abruptly down on the lee side.
        def ridge(z, dx):
            return np.exp(-(((u - z) / np.where(u > z, 0.73, 1.71)) ** 2) - ((x - dx) / 2.06) ** 2)

        v = 1.47 * ridge(-0.97, -1.26) + 1.04 * ridge(0.52, 1.51) + 0.46 * ridge(1.76, -0.76)
        return self.border(x, z, 1.08) * (0.046 + v)

    def colours(self, x, z, h, big, brush, grain):
        u = crest(x, z)
        phase = 29 * u + 6 * np.sin(2.63 * x + z * 0.78) + 0.53 * big
        mark = 0.064 * np.sin(phase) * ramp(brush + 0.35 * big, -0.33, 1.26)
        light = 0.62 + mark + 0.083 * big + 0.048 * brush + 0.034 * grain + 0.12 * h
        margin = self.border(x, z, 0.72)
        beach = wash('bc7b3e', 'ffe2a0', light)
        if self.winter:
            steep = np.hypot(*np.gradient(h, self.span / self.res))
            beach = wash('92b2cd', 'fffefa', light + 0.13 - 0.36 * ramp(steep, 0.13, 1.1))
        return wash(self.grass(x, z, h, big, brush, grain), beach, margin)


def dunes(stage):
    land = Dunes('dune-field', 938, stage, 8, stage == 'distant')
    m = land.mesh()
    rock_group(
        m,
        land,
        [
            (1.7, -1.41, 1.42, 0.34, 0.89),
            (2.45, -1.64, 0.7, 0.41, 0.77),
            (-1.75, 1.68, 0.72, 0.28, 0.84),
            (-2.21, 1.93, 0.41, 0.18, 0.47),
        ],
        250,
        'sandstone',
    )
    if land.far:
        return m
    rng = Random(626)
    for x, z, r in [
        (-2.49, 1.26, 0.53),
        (-1.78, 1.86, 0.52),
        (2.09, -1.97, 0.73),
        (2.72, 0.34, 0.41),
        (-1.67, -2.1, 0.59),
        (0.13, 1.18, 0.34),
        (0.76, 2.6, 0.43),
    ]:
        for j in range(16 if not land.winter else 7):
            a, b = x + rng.uniform(-r, r), z + rng.uniform(-0.6 * r, 0.6 * r)
            fan(m, land.point(a, b, -0.013), rng.uniform(0.14, 0.34), rng, STRAW, wind=0.83, blades=6)
    return m


# From the windward toe to the cornice, turning under to the steep face.
DRIFT = [
    (-1.41, 0),
    (-1.28, 0.11),
    (-1.09, 0.26),
    (-0.83, 0.45),
    (-0.48, 0.73),
    (-0.17, 0.94),
    (0.048, 1),
    (0.237, 0.952),
    (0.321, 0.826),
    (0.247, 0.732),
    (0.193, 0.62),
    (0.251, 0.39),
    (0.469, 0.214),
    (0.772, 0.073),
    (0.88, 0),
]


def snowbank(m, x0, z0, width, depth, height, offset, thin):
    # Connected cross-sections give the entire leeward rim a hollow return.
    n = 36
    rows = []
    for i in range(n + 1):
        t = 2 * i / n - 1
        taper = max(0.024, 1 - t * t) ** 0.72
        scale = width * (0.83 if thin else 1)
        height_here = (
            height
            * taper
            * (0.86 + 0.16 * sin(t * 5 + offset) + 0.091 * cos(t * 8.14))
            * (0.43 if thin else 1)
        )
        bend = 0.36 * t * t + 0.21 * sin(3.6 * t + offset)
        section = []
        for j, (reach, h) in enumerate(DRIFT):
            x = x0 + t * scale
            y = h * height_here - 0.023
            z = z0 + depth * (reach * taper**0.65 + bend)
            v = 0.61 + 0.38 * h
            if j in (8, 9, 10, 11):
                v -= 0.51
            c = blend('a2bfd6', 'fffef6', v)
            if thin:
                c = blend('92adc2', c, 0.49 + 0.28 * h)
            section.append((V(x, y, z), c))
        rows.append(section)
        if i:
            last = rows[i - 1]
            for j in range(len(DRIFT) - 1):
                ps, cs = zip(last[j], section[j], section[j + 1], last[j + 1])
                d = section[j + 1][0] - section[j][0]
                m.face(ps, cs, Y * d[2] - Z * d[1], smooth='wind')
            m.face([last[0][0], section[0][0], section[-1][0], last[-1][0]], 'adc9d9', -Y)
        if i in (0, n):
            pivot = V(x0 + t * scale, 0.42 * height_here - 0.023, z0 + depth * bend)
            for j, (p, c) in enumerate(section):
                m.face([p, section[j - 1][0], pivot], c, X * t)


def drift(stage):
    m = Mesh(rough=0.93, ao=0.36)
    thin = stage == 'thaw'
    snowbank(m, -0.11, -0.16, 2.31, 0.76, 0.89, 0.94, thin)
    snowbank(m, 0.64, 0.49, 1.54, 0.54, 0.37, 3.31, thin)
    snowbank(m, -1.01, 0.36, 1.04, 0.42, 0.25, 1.41, thin)
    rng = Random(390)
    for x, z in [(-1.79, -0.07), (-1.5, 0.58), (1.67, 0.87), (1.34, 0.78), (0.86, -0.71)]:
        for _ in range(4):
            p = V(x + rng.uniform(-0.14, 0.14), -0.021, z + rng.uniform(-0.13, 0.13))
            fan(m, p, rng.uniform(0.2, 0.4), rng, STRAW, wind=0.58)
    return m


def make(add):
    register(
        add,
        'Ground surfaces',
        'scree-fan',
        'Scree fan',
        'rock slate shale rubble debris hillside talus erosion stony ground tile',
        'A tongue of loose slate below a broken ledge. 4 m square, raised by 1 m on −Z to meet the moor slope.',
        slope,
        (22, 32),
        [
            ('dry', 'Exposed', 'Fragments spread out towards the foot of the slope.'),
            ('snowy', 'Snowy', 'Snow hides the smaller chips.'),
        ],
    )
    register(
        add,
        'Ground surfaces',
        'dune-field',
        'Crescent dunes',
        'windswept dune sand desert beach ripple drift ground arid tile',
        'Three overlapping ridges and sparse grass bent downwind. The 8 m square returns to grass level on all sides.',
        dunes,
        (-29, 23),
        [
            ('dry', 'Sand', 'Fine ripples cross a windward slope.'),
            ('snowy', 'Snow', 'Wind-packed snow covers the sand.'),
            ('distant', 'Sand, distant', 'A lighter silhouette for a distant ridge.'),
        ],
        lods={'dry': 'distant'},
    )
    register(
        add,
        'Ground surfaces',
        'snowdrift',
        'Wind-carved snowbank',
        'winter snowbank drift cornice wind snow ground cover loose',
        'A freestanding snowdrift with a sheltered hollow on +Z. Plant the pivot at ground level against a wall or tree line.',
        drift,
        (26, 19),
        [
            ('snowy', 'Deep snow', 'A curled rim overhangs the hollow.'),
            ('thaw', 'Thaw', 'Shrinking banks reveal dry grass.'),
        ],
    )

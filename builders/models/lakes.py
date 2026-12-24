"""Open water and two small wetland landmarks. The spring has built up
travertine rims around a series of pools at different heights."""

import itertools
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import V, Y, Z, mix, tint, unit
from wildground import WATER, ramp
from wildleaf import radial

from bedrock import STRAW, SUMMER, rock_group, tussocks
from landform import Land, bulb, fan, register, wash
from tarn import Basin, cycle, glints


class Lake(Basin):
    lake_edges = True

    def cloud(self):
        # The surface is planar. Preserve the 10 cm shoreline samples but
        # carry the middle with just a few extra vertices.
        xy = super().cloud()
        return np.vstack(
            [xy[np.max(abs(xy), axis=1) == 2], [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]]
        )

    def colours(self, x, z, h, large, brush, grain):
        water = super().colours(x, z, h, large, brush, grain)
        if self.kind == 'beaver-lodge':
            coast = ramp(np.hypot(x - 0.18, z * 1.23) - 0.09 * brush, 1.67, 0.87)
            return wash(water, 'e7f5f4' if self.winter else '519c83', coast)
        return water


def lodge(m, land):
    """Mud core, crossing bark-covered poles and fresh tooth-cut ends."""
    rng = Random(land.seed)
    centre = V(0.13, WATER, -0.07)
    oak = ('6d4c34', '72523a', '8a5e3a', '88654a', '8d623a', '5c432f')
    m.lathe(
        centre,
        [
            (1.09, -0.088, '3d3428'),
            (0.87, 0.24, '563e2f'),
            (0.68, 0.52, '67462d'),
            (0.26, 0.78, '704e31'),
        ],
        16,
        '674533',
    )
    if land.winter:
        m.lathe(
            centre,
            [
                (0.84, 0.317, '8c9bad'),
                (0.76, 0.55, 'c8dae4'),
                (0.54, 0.78, 'eaf2f5'),
                (0.27, 0.868, 'ffffff'),
            ],
            12,
            'f3f8fb',
            smooth=True,
        )
    for j in range(105):
        u = j * 2.399
        d = radial(u)
        across = radial(u + pi / 2)
        size = rng.uniform(0.6, 1)
        p = centre + d * rng.uniform(0.98, 1.39) + Y * rng.uniform(-0.076, 0.076)
        top = (
            centre
            + d * rng.uniform(0.05, 0.58)
            + across * rng.uniform(-0.71, 0.71)
            + Y * rng.uniform(0.62, 0.93)
        )
        if j % 4 == 0:
            p = centre + 0.77 * d + Y * 0.37 + across * 0.59
            top = p - across * rng.uniform(1.22, 1.63) + d * 0.073 + Y * rng.uniform(-0.18, 0.31)
        mid = mix(p, top, 0.57) + d * 0.093 + Y * 0.044
        r = 0.061 * size
        c = rng.choice(oak)
        m.pipe([p, mid, top], [r, r * 0.87, r * 0.57], ['493426', c, tint(c, 1.39)], n=6, smooth=False)
        if j % 3 == 1:
            q = top + unit(top - mid) * 0.034
            m.cylinder(top, q, (r * 0.56, r * 0.17), 'ebc290', n=6)
        if j % 3 == 2:
            q = mid + Y * 0.16 + d * 0.25 + across * 0.082
            m.cylinder(mid, q, (r * 0.71, r * 0.21), c, n=5)
        if land.winter and j % 7 == 5:
            m.pipe(
                [p + Y * r, mid + Y * r, top + Y * 0.025], [r * 0.49, r * 0.83, r * 0.36], 'f7fafc', n=5
            )
    for x, z in [(-1.47, -0.24), (-1.36, 0.49), (1.22, -0.76), (1.34, -0.36), (-0.84, -0.96)]:
        for q in range(6):
            p = land.point(x + rng.uniform(-0.15, 0.16), z + rng.uniform(-0.18, 0.18), -0.014)
            fan(
                m, p, rng.uniform(0.28, 0.47), rng, STRAW if land.winter else SUMMER, wind=-0.18, blades=7
            )
    # Two loose willow branches partly submerged at the edge of the heap.
    for p, q in [
        (V(0.13, WATER, 1.12), V(1.34, WATER, 0.94)),
        (V(0.41, WATER, 1.04), V(-0.94, WATER, 1.29)),
    ]:
        m.pipe([p, mix(p, q, 0.47) + Y * 0.051, q], [0.056, 0.051, 0.031], '927353', n=7)
        a = mix(p, q, 0.67)
        m.cylinder(a, a + 0.18 * Z + 0.14 * Y, (0.039, 0.017), '79563a', n=6)


def lake(key, state):
    land = Lake(key, 923 if key == 'open-water' else 924, state, far=state == 'distant')
    m = land.mesh()
    avoid = None
    if key == 'beaver-lodge':
        lodge(m, land)

        def occupied(x, z):
            return x * x + z * z < 1.49

        avoid = occupied
    glints(m, land, avoid=avoid)
    return m


class Tufa(Land):
    def height(self, x, z):
        return self.border(x, z, 0.54) * (
            0.021
            + 0.18 * bulb(x, z, -0.39, -0.96, 0.83, 0.71)
            + 0.012 * np.sin(3 * x - z) * np.cos(3 * z + 0.21)
        )

    def colours(self, x, z, h, big, brush, grain):
        ground = self.grass(x, z, h, big, brush, grain)
        stain = ramp(np.hypot(0.91 * x, z) - 0.061 * brush, 1.86, 1.31)
        colour = wash('c89663', 'fcf2c9', 0.67 + 0.24 * big + 0.13 * brush)
        return wash(ground, colour, stain * (0.26 if self.winter else 1))


# x, z, width radius, depth radius, water level
POOLS = [
    (-0.41, -0.79, 0.86, 0.72, 0.88),
    (0.82, -0.58, 0.69, 0.54, 0.61),
    (0.22, 0.21, 1.13, 0.67, 0.448),
    (-1.02, 0.01, 0.49, 0.56, 0.291),
    (-0.22, 0.99, 0.94, 0.58, 0.183),
    (0.94, 0.83, 0.56, 0.48, 0.227),
]


def rim(m, spec, seed, stage):
    rng = Random(seed)
    x, z, rx, rz, level = spec
    n = 39
    middle = V(x, level, z)
    dry = stage == 'dry'
    winter = stage == 'snowy'
    water = -0.13 if dry else 0
    # The lip is a raised limestone band, often scalloped or stained.
    rows = []
    for i in range(n):
        u = i * tau / n
        p = radial(u) * V(rx, 0, rz)
        r = (
            1
            + 0.066 * sin(3 * u + seed)
            + 0.033 * cos(5 * u + seed)
            + 0.027 * sin(9 * u + 0.7)
            + rng.uniform(-0.029, 0.029)
        )
        crest = rng.uniform(0.023, 0.062)
        tone = rng.uniform(0.91, 1.04)
        wall = [
            (1.104, -level - 0.092, '8b6354'),
            (1.039, -level * 0.32, 'c78c57'),
            (1.056, -0.079, 'cba375'),
            (1.024, 0.008, 'eed2a0'),
            (0.96, crest, 'fff3cc'),
            (0.89, crest - 0.009, 'faefce'),
            (0.83, water - 0.015, 'bd864d' if dry else 'c69766'),
        ]
        rim = []
        for j, (size, y, c) in enumerate(wall):
            if winter and j > 1:
                c = ['afbbbe', 'def0f8', 'ffffff', 'f4feff', 'd7e2e7'][j - 2]
            rim.append((middle + size * r * p + y * Y, tint(c, tone)))
        for size, c in [
            (0.861, 'fce3af'),
            (0.76, 'a7ead1'),
            (0.62, '52d2cb'),
            (0.42, '1da4b1'),
            (0.23, '127990'),
        ]:
            rim.append((middle + size * r * p + water * Y, tint(c, tone)))
        rows.append(rim)
    for i, row in enumerate(rows):
        before = rows[i - 1]
        for j in range(len(row) - 1):
            pts, cs = zip(before[j], row[j], row[j + 1], before[j + 1])
            normal = (
                radial(tau * (i - 0.5) / n)
                if j < 4
                else Y
                if j == 4 or j >= 7
                else -radial(tau * (i - 0.5) / n)
            )
            m.face(pts, cs, normal, smooth='mineral' if 1 < j < 5 else None)
        m.face([before[-1][0], row[-1][0], middle + water * Y], ['127d95', '127990', '0a617f'], Y)


def spring(state):
    land = Tufa('mineral-spring', 691, state)
    m = land.mesh()
    for i, spec in enumerate(POOLS):
        rim(m, spec, land.seed + 36 * i, state)
    rock_group(
        m,
        land,
        [
            (-1.34, -1.03, 0.79, 0.51, 0.71),
            (-1.49, -0.66, 0.49, 0.36, 0.42),
            (1.32, -1.12, 0.81, 0.61, 0.77),
            (1.52, -0.63, 0.42, 0.38, 0.52),
            (-1.21, 0.97, 0.64, 0.21, 0.51),
        ],
        413,
        'chalk',
    )
    tussocks(
        m,
        land,
        [(-1.47, -1.29, 0.331), (-1.26, 1.21, 0.34), (1.42, -0.32, 0.29), (1.29, 1.42, 0.33)],
        412,
    )
    rng = Random(791)
    for group in range(3):
        offset = cycle(m, group, f'Upwelling {group + 1}', Z * 0.037, -Y * 0.035)
        for j, (x, z, w, d, h) in enumerate(POOLS):
            cx = V(x, h + (0.009 if state != 'dry' else -0.121), z) + offset
            for k in range(3):
                a = rng.random() * tau
                r = rng.uniform(0.16, 0.59)
                ps = []
                for i in range(6):
                    axis = radial(a + i * 0.19) * V(w, 0, d)
                    p = cx + axis * r + Y * (k * 0.001)
                    arrow = axis * (0.005 + sin(pi * i / 5) * 0.026)
                    ps.append((p - arrow, p + arrow))
                for b, e in itertools.pairwise(ps):
                    m.face([*b, *e[::-1]], ['7fd0c4', 'cffffb', 'dbffff', '76ccc9'], Y)
    return m


def make(add):
    for key, name, tags, note in [
        (
            'open-water',
            'Open lake',
            'water surface centre ocean sea deep water',
            'Use between shores or repeat to extend a lake.',
        ),
        (
            'beaver-lodge',
            'Beaver lodge',
            'beaver lodge den sticks wetland habitat river marsh',
            'A heap of fresh-cut poles, mud and reeds in open water.',
        ),
    ]:
        states = [
            ('flow', 'Open water', 'Moving reflections on a four-second loop.'),
            ('ice', 'Frozen', 'A still sheet of cracked ice.'),
        ]
        far = key == 'open-water'
        if far:
            states.append(('distant', 'Distant', 'Sparse wind ripples for the far shore.'))
        register(
            add,
            'Water features',
            key,
            name,
            'shore lake pond lakebed tile ' + tags,
            note + ' 4 m square. Water on all four sides, 14 cm below bank level.',
            lambda s, k=key: lake(k, s),
            (31, 31),
            states,
            lods={'flow': 'distant'} if far else None,
        )
    register(
        add,
        'Water features',
        'mineral-spring',
        'Travertine spring',
        'turquoise pool hot spring thermal limestone terrace tile',
        'Six terraced pools with scalloped limestone rims. The four sides of this 4 m square meet level grass.',
        spring,
        (22, 34),
        [
            ('flow', 'Full pools', 'Moving rings trace the rising water.'),
            ('dry', 'Low water', 'A rust-coloured band appears as the pools empty.'),
            ('snowy', 'Winter spring', 'Warm water still moves inside the snow-covered rims.'),
        ],
    )

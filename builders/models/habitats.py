"""Low relief, clustered plants and close-up details on four metres of ground."""

import itertools
from math import pi, sin, tau
from random import Random

import numpy as np
from mesh import V, X, Y, tint, unit
from wildground import ramp
from wildleaf import radial

from bedrock import DRY, STRAW, SUMMER, rock_group, tussocks
from landform import Land, bulb, fan, register, wash
from tarn import Basin, glints


class Clearing(Land):
    def height(self, x, z):
        wave = 0.042 * np.sin(4.6 * x - 2.34 * z) * np.cos(3.17 * z - 0.67)
        b = lambda *args: bulb(x, z, *args)
        if self.kind == 'forest-floor':
            relief = (
                0.32 * b(-0.77, -0.52, 0.94, 0.83)
                + 0.15 * b(0.89, 0.52, 1.16, 0.72, 0.64)
                + 0.14 * b(0.96, -1.36, 0.71, 0.46)
            )
        else:
            relief = (
                0.41 * b(-0.97, -0.71, 0.79, 0.85)
                + 0.25 * b(0.89, -0.23, 0.67, 1.39, -0.47)
                + 0.16 * b(-0.51, 0.96, 0.59, 0.97, 0.94)
            )
        return self.border(x, z, 0.55) * (relief + 0.033 + wave)

    def colours(self, x, z, h, large, brush, grain):
        field = self.grass(x, z, h, large, brush, grain)
        interior = self.border(x, z, 0.64)
        if self.kind == 'alpine-pasture':
            if self.winter:
                return field
            f = 0.46 + 0.12 * large + 0.18 * brush + 0.12 * grain
            patch = wash('75532a', 'dfb34c', f) if self.stage == 'autumn' else wash('466840', '95b444', f)
            return wash(field, patch, interior * 0.83)
        damp = 0.53 + 0.17 * large + 0.19 * brush + 0.08 * grain
        soil = wash('43312b', '9b6b43', damp)
        floor = wash(
            soil,
            'd29542' if self.stage == 'autumn' else '8c9937',
            ramp(brush + large, -0.11, 2.74) * 0.68,
        )
        if self.winter:
            return wash(field, floor, ramp(0.87 * brush + large, -1.51, -2.73) * interior * 0.78)
        moss = wash('45623a', '8a9c40', damp)
        return wash(field, wash(floor, moss, ramp(large + 0.17 * grain, 0.19, 1.54)), interior)


def roots(m, land):
    """Leave a seat on the crown for an optional tree. Secondary roots
    branch at knees, pass through the leaf mould and emerge again."""
    rng = Random(738)
    base = land.point(-0.77, -0.52, -0.027)
    for j in range(9):
        a = j * tau / 9
        d = radial(a)
        side = radial(a + pi / 2)
        r = rng.uniform(0.83, 1.73)
        path = []
        for u in (0, 0.13, 0.29, 0.47, 0.61, 0.83, 1):
            x, _, z = base + d * (0.071 + u * r) + side * (0.093 * sin(u * 8 + j) * u)
            if max(abs(x), abs(z)) > 1.86:
                break
            y = 0.066 * sin(u * 9.17 + j * 2.89) - 0.032 - u * 0.024
            path.append(land.point(x, z, y if u else -0.031))
        if len(path) < 3:
            continue
        path[-1] -= Y * 0.07
        n = len(path)
        rs = [0.157 * (1 - i / n) ** 1.37 + 0.008 for i in range(n)]
        c = rng.choice(['664633', '684735', '75523c', '634731'])
        m.pipe(path, rs, c, n=7, smooth=False)
        start = path[2]
        branch = [start]
        for k in range(3):
            x, _, z = start + (k + 1) * (0.116 * d + 0.136 * side)
            if max(abs(x), abs(z)) > 1.88:
                break
            branch.append(land.point(x, z, (0.033, 0.012, -0.052)[k]))
        if len(branch) > 1:
            m.pipe(branch, [0.086, 0.061, 0.031, 0.008][: len(branch)], c, n=5)
        if land.winter and j % 2 == 0:
            m.pipe([p + Y * 0.92 * s for p, s in zip(path, rs)], [0.66 * s for s in rs], 'ebf4fa', n=6)


def litter(m, land):
    rng = Random(land.seed + 104)
    tones = (
        ['c35223', 'ef8b25', 'cb6225', '813b25', 'f0b839', 'a04b21', 'c63021']
        if land.stage == 'autumn'
        else ['93613a', 'bf803e', '9f672d', '804e29', 'a99a33', '714831']
    )
    for x, z, w in [
        (0.32, -1.11, 0.64),
        (-0.93, 0.33, 0.66),
        (0.41, 0.88, 0.91),
        (1.32, -0.16, 0.57),
        (-0.87, -0.87, 0.66),
    ]:
        for _ in range(51):
            a, b = x + rng.gauss(0, w * 0.67), z + rng.gauss(0, w * 0.49)
            r = rng.uniform(0.073, 0.156)
            angle = rng.random() * tau
            if max(abs(a), abs(b)) > 1.72:
                continue
            if land.winter and abs(a - 0.85) + abs(b - 0.83) > 0.59:
                continue
            if land.stage == 'summer' and _ % 3 == 0:
                continue
            d = radial(angle)
            side = radial(angle + pi / 2)
            point = land.point(a, b, 0.009)
            c = rng.choice(tones)
            stem = point - r * d
            tip = point + d * r + Y * r * 0.21
            ridge = point + Y * r * 0.23
            for sign in (1, -1):
                ps = [stem]
                for u, v in [(-0.42, 0.54), (-0.23, 0.34), (0.29, 0.63), (0.32, 0.27)]:
                    edge = point + r * (d * u + side * sign * v)
                    edge[1] = land.surface(edge[0], edge[2]) + rng.uniform(0.005, 0.019)
                    ps.append(edge)
                ps.append(tip)
                for p, q in itertools.pairwise(ps):
                    m.face([p, q, ridge], [tint(c, 0.96), c, tint(c, 1.18)], Y)
            m.face([stem - 0.39 * r * d, ridge + Y * 0.004, stem + 0.041 * r * side], tint(c, 0.77), Y)
    if land.winter:
        return
    for x, z in [(1.13, -0.63), (1.28, -0.54), (1.14, -0.43), (-1.11, 0.59), (-1.26, 0.51)]:
        p = land.point(x, z, -0.016)
        r = rng.uniform(0.067, 0.138)
        m.lathe(p, [(0.29 * r, 0), (0.19 * r, 1.16 * r), (0.31 * r, 1.42 * r)], 6, 'f9e8bc')
        m.lathe(
            p,
            [
                (0.63 * r, 1.14 * r, 'ead099'),
                (r, 1.25 * r, 'c06223'),
                (0.81 * r, 1.64 * r, 'b44b1a'),
                (0.31 * r, 1.87 * r, 'ee8734'),
            ],
            9,
            'e28938',
            smooth=True,
        )


def rosette(m, p, r, rng, c, n):
    # Petal bases share a yellow disk. Vary the depth of the flower cup.
    axis = unit(V(rng.uniform(-0.53, 0.53), 1, rng.uniform(-0.42, 0.42)))
    h = r * 1.16 if n == 5 else r * 0.39
    for i in range(n):
        d = radial(tau * i / n)
        v = V(-d[2], 0, d[0])
        root = p - d * r * 0.06
        centre = p + d * r * 0.65 + axis * h * 0.37
        tip = p + d * r + axis * h
        edge = r * (0.39 if n == 5 else 0.24) * v
        a, b = centre + edge, centre - edge
        m.face([root, a, tip, b], [tint(c, 0.59), c, tint(c, 1.14), c], Y)
        m.face([root, b, tip, a], tint(c, 0.77), -Y)
    m.lathe(p, [(r * 0.41, -r * 0.06), (r * 0.28, r * 0.31)], 5, 'ecad25', axis=axis, caps=(False, True))


PATCHES = [
    (-1.18, -1.06, 0.48),
    (-1.29, -0.39, 0.51),
    (-0.57, -0.91, 0.44),
    (-0.93, 0.29, 0.56),
    (-1.32, 1.03, 0.31),
    (-0.48, 0.88, 0.48),
    (0.44, 0.33, 0.36),
    (1.24, 0.64, 0.46),
    (0.92, -0.53, 0.61),
    (0.56, -1.28, 0.42),
    (0.29, 1.39, 0.52),
]


def pasture(m, land):
    colours = ['f8f7d3', 'facd24', '507adb', '9d64c5', 'fff3d2']
    summer = land.stage == 'summer'
    for i, (x, z, w) in enumerate(PATCHES):
        rng = Random(land.seed * 13 + i)
        for j in range(13):
            a, b = x + rng.uniform(-w, w), z + rng.uniform(-w, w)
            if max(abs(a), abs(b)) > 1.69:
                continue
            p = land.point(a, b, -0.011)
            size = rng.uniform(0.128, 0.281)
            if land.winter:
                if j % 3 == 0:
                    fan(m, p, size * 0.69, rng, STRAW, blades=5)
                continue
            fan(m, p, size, rng, SUMMER if summer else DRY, blades=7)
            if j > 7:
                continue
            q = p + size * V(0.063, 0.65, 0.094)
            tip = q + size * V(0.14, rng.uniform(0.49, 0.79), -0.032)
            m.pipe([p, q, tip], [0.009, 0.008, 0.005], '718e36' if summer else 'b58c42', n=4, caps=False)
            if summer:
                c = colours[(i // 2 + j // 6) % len(colours)]
                rosette(m, tip, size * 0.39, rng, c, 5 if c in ('507adb', '9d64c5') else 9)
            else:
                m.lathe(
                    tip,
                    [(0.012, -0.017), (0.027, 0.044), (0.009, 0.147)],
                    5,
                    'eac079',
                    axis=unit(tip - q),
                )


def ground(kind, state):
    forest = kind == 'forest-floor'
    land = Clearing(kind, 213 if forest else 214, state)
    m = land.mesh()
    if forest:
        roots(m, land)
        litter(m, land)
        rock_group(
            m,
            land,
            [
                (0.92, -0.89, 0.68, 0.42, 0.58),
                (0.66, -0.72, 0.46, 0.22, 0.51),
                (-1.02, 1.04, 0.49, 0.31, 0.44),
            ],
            767,
        )
        tussocks(
            m,
            land,
            [(-0.98, -1.16, 0.47), (0.21, 0.43, 0.48), (1.23, -1.06, 0.49), (-0.71, 1.21, 0.61)],
            land.seed,
            count=9,
        )
    else:
        rock_group(
            m,
            land,
            [
                (-0.72, -0.46, 0.81, 0.41, 0.71),
                (-0.26, -0.39, 0.54, 0.29, 0.58),
                (1.07, 0.72, 0.61, 0.24, 0.61),
            ],
            685,
        )
        pasture(m, land)
    return m


class Mire(Basin):
    def water(self, x, z):
        pool = np.minimum(
            np.hypot(x - 0.33, (z + 0.69) * 1.41) - 0.79, np.hypot((x + 0.57) * 1.35, z - 0.29) - 0.81
        )
        near = np.hypot(x - 0.56, (z - 1.06) * 1.37) - 0.47
        return np.minimum(pool, near) + 0.069 * np.sin(12 * x - 6 * z) + 0.043 * np.cos(11 * z + 2 * x)

    def bank(self, x, z):
        return self.border(x, z) * (0.115 + 0.073 * np.cos(6.15 * x + z * 3.3) * np.sin(8.4 * z - x))

    def colours(self, x, z, h, large, brush, grain):
        field = self.grass(x, z, h, large, brush, grain)
        wet = self.water(x, z)
        if self.winter:
            ice = wash('5e7d91', 'bed8de', 0.63 + 0.21 * large + 0.08 * brush)
            return wash(ice, field, ramp(wet, -0.07, 0.14))
        pool = wash('234342', '66958b', 0.46 + 0.17 * large + 0.22 * brush)
        damp = wash('543728', '947038', 0.56 + 0.17 * large + 0.12 * brush)
        moss = wash('546231', '9caa39', 0.54 + 0.24 * large + 0.21 * brush)
        field = wash(field, moss, self.border(x, z))
        soil = wash(damp, field, ramp(wet + brush * 0.038, 0.018, 0.29))
        return wash(pool, soil, ramp(wet + grain * 0.016, -0.026, 0.029))


def mires(state):
    land = Mire('peat-bog', 241, state)
    m = land.mesh()
    rng = Random(615)
    for x, z, w in [
        (-1.19, -0.73, 0.59),
        (-0.44, -0.81, 0.39),
        (0.32, 0.41, 0.51),
        (0.88, 0.24, 0.43),
        (1.38, -0.61, 0.34),
        (-1.38, 0.56, 0.31),
        (-0.56, 1.32, 0.46),
        (1.24, 1.14, 0.36),
        (0.13, -1.43, 0.32),
    ]:
        for j in range(18):
            a, b = x + rng.uniform(-w, w), z + rng.uniform(-w, w)
            if max(abs(a), abs(b)) > 1.65 or land.water(a, b) < 0.011:
                continue
            p = land.point(a, b, -0.021)
            size = rng.uniform(0.18, 0.39)
            fan(m, p, size, rng, STRAW if land.winter else SUMMER, blades=8)
            if j % 2 == 1 or land.winter:
                continue
            q = p + V(0.042, size * 0.88, 0.024)
            tip = q + Y * size * 0.61 + X * 0.052
            m.pipe([p, q, tip], [0.007, 0.006, 0.004], '737c3a', n=3, caps=False)
            m.lathe(
                tip,
                [
                    (0.016, -0.039, 'aa8849'),
                    (0.061, 0.008, 'f0ede3'),
                    (0.041, 0.061, 'ffffef'),
                    (0.006, 0.081, 'ffffff'),
                ],
                6,
                'fffdf4',
                smooth=True,
            )
    glints(m, land)
    return m


def make(add):
    for key, name, tags, desc, summer, autumn in [
        (
            'alpine-pasture',
            'Alpine pasture',
            'grass meadow hillside pasture wildflower daisies',
            'Low hummocks dotted with stones and clumps of alpine flowers.',
            'White daisies, buttercups and blue cups.',
            'Ochre seed heads catch the light.',
        ),
        (
            'forest-floor',
            'Forest floor',
            'woodland leaves mulch leaf litter tree roots mushrooms fallen',
            'A tangle of roots emerges through a layer of leaf mould.',
            'Last year’s leaves and small chestnut caps.',
            'A fresh layer of russet leaves.',
        ),
    ]:
        register(
            add,
            'Ground surfaces',
            key,
            name,
            'ground floor surface grass tile ' + tags,
            desc + ' 4 m square, all edges level.',
            lambda s, k=key: ground(k, s),
            (27, 31),
            [
                ('summer', 'Summer', summer),
                ('autumn', 'Autumn', autumn),
                ('snowy', 'Winter', 'Dry stalks in the snow.'),
            ],
        )
    register(
        add,
        'Ground surfaces',
        'peat-bog',
        'Peat bog',
        'grass ground surface wetland peat bog moor mire marsh moss cotton grass tile',
        'Three dark pools among hummocks of cotton grass. Level banks on every side of a 4 m square.',
        mires,
        (31, 36),
        [
            ('flow', 'Wet summer', 'White tufts above moving reflections.'),
            ('ice', 'Winter', 'Brown sedges and frozen peat pools.'),
        ],
    )

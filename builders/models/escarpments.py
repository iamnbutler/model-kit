"""Cliff edges for a two-metre change of level. The edges use the same
cross-section as the little twin waterfall in Nature.
"""

from math import sin
from random import Random

import numpy as np
from mesh import V
from wildground import cobble, ramp

from bedrock import GRAVEL, FaceDepth, outcrop, trailers, tussocks
from landform import Land, bulb, register, wash


class Bank(Land):
    def height(self, x, z):
        border = self.border(x, z, 0.34)
        warp = (0.095 * np.sin(3.13 * x + 0.45 * z) + 0.052 * np.sin(4.8 * z - 0.48 * x)) * border
        u = ramp(z + warp, -0.23, -0.63)
        v = ramp(x - warp, -0.23, -0.63)
        if self.kind == 'bluff-turn':
            height = 2 * u * v
        elif self.kind == 'bluff-recess':
            height = 2 * (1 - (1 - u) * (1 - v))
        elif self.kind == 'basalt-steps':
            height = 2 * ramp(z + warp + border * 0.42, -0.23, -0.63)
        elif self.kind == 'bluff-ledge':
            height = 2 * u + border * (
                0.75 * ramp(z + warp, 0.43, 0.21) + 1.25 * ramp(z + warp, -0.61, -0.83) - 2 * u
            )
        else:
            height = 2 * u
        return height + border * (
            0.046 * np.sin(x * 3 + z * 0.8) * np.cos(z * 6 - 0.9)
            + 0.154 * bulb(x, z, -1, -1.43, 0.82, 0.93)
            + 0.12 * bulb(x, z, 0.61, 0.49, 1.4, 0.53)
        )

    def colours(self, x, z, h, large, brush, grain):
        mat = self.grass(x, z, h, large, brush, grain)
        wall = ramp(np.hypot(*np.gradient(h, self.span / self.res)), 0.68, 2.1)
        rock = wash('393744', '77778a', 0.52 + 0.19 * large + 0.11 * brush)
        return wash(mat, rock, wall)


# x, z, w, top height, d. A second course has a sixth field specifying the sole.
SCARPS = {
    'bluff-wall': [
        (-1.32, -0.21, 1.25, 1.2, 0.86),
        (-0.22, -0.17, 1.44, 1.06, 0.87),
        (1.05, -0.28, 1.75, 1.31, 0.78),
        (-1.36, -0.18, 1.11, 1.72, 1.01, 0.97),
        (0.12, -0.18, 2.18, 1.57, 0.94, 0.83),
        (1.32, -0.31, 1.19, 1.78, 0.69, 1.06),
        (-1.05, -0.24, 1.78, 2.07, 1.15, 1.48),
        (0.46, -0.29, 1.62, 2.12, 0.86, 1.38),
        (1.55, -0.32, 0.78, 2.09, 0.89, 1.54),
        (-1.05, 0.21, 1.69, 0.69, 0.85),
        (-0.84, 0.17, 1.34, 1.06, 0.64, 0.54),
        (0.4, 0.278, 1.27, 0.63, 0.78),
        (1.18, 0.02, 1.46, 1.2, 0.92),
        (-0.11, 0.62, 0.93, 0.25, 0.68),
        (-1.26, 0.64, 0.78, 0.28, 0.69),
        (1.34, 0.58, 1.05, 0.39, 0.64),
        (0.96, 0.88, 0.55, 0.19, 0.53),
    ],
    'bluff-ledge': [
        (-1.49, -0.57, 0.95, 2.07, 0.95),
        (-0.64, -0.63, 1.02, 2.18, 0.97),
        (0.27, -0.73, 1.09, 1.99, 0.85),
        (0.96, -0.68, 0.74, 2.13, 0.66),
        (1.53, -0.56, 0.84, 2.02, 0.73),
        (-1.36, -0.21, 1.23, 1.94, 0.96, 1.28),
        (-0.64, -0.23, 1.15, 1.71, 0.84, 1.28),
        (0.68, -0.28, 1.12, 1.67, 0.77, 1.06),
        (1.35, -0.33, 1.14, 2.08, 0.95, 1.57),
        (-1.59, 0.32, 0.71, 0.78, 0.64),
        (-1.03, 0.37, 0.79, 0.83, 0.73),
        (-0.26, 0.22, 0.87, 0.65, 0.59),
        (0.52, 0.29, 0.87, 0.78, 0.66),
        (1.27, 0.38, 1.04, 0.86, 0.84),
        (1.61, 0.82, 0.54, 0.43, 0.62),
        (-0.41, 0.83, 0.63, 0.37, 0.5),
    ],
    'bluff-turn': [
        (-1.53, -0.33, 0.87, 2.09, 0.76),
        (-0.83, -0.29, 0.91, 2.3, 1.17),
        (-0.32, -0.84, 0.92, 2.11, 0.83),
        (-0.32, -1.52, 0.78, 2.16, 0.89),
        (-0.27, -0.22, 0.77, 2.23, 0.82),
        (-0.79, 0.19, 0.82, 1.51, 0.68),
        (0.14, -0.73, 0.83, 1.68, 0.66),
        (-1.39, 0.084, 0.89, 0.82, 0.74),
        (0.12, -1.36, 0.67, 0.94, 0.69),
        (0.28, -0.06, 0.66, 1.07, 0.72),
        (-0.19, 0.33, 0.52, 0.7, 0.64),
        (-0.79, 0.55, 0.74, 0.39, 0.63),
        (0.59, -0.31, 0.49, 0.41, 0.66),
        (0.53, 0.23, 0.51, 0.43, 0.69),
    ],
    'bluff-recess': [
        (-0.37, -1.25, 0.69, 2.31, 0.89),
        (-0.31, -0.23, 0.73, 2.03, 1.32),
        (0.18, -0.27, 0.82, 2.11, 0.72),
        (0.85, -0.27, 0.82, 2.21, 0.76),
        (1.5, -0.36, 0.86, 2.05, 0.68),
        (-0.32, 0.76, 0.76, 2.2, 0.88),
        (-0.31, 1.53, 0.88, 2.07, 0.82),
        (0.45, 0.18, 0.94, 1.41, 0.91),
        (1.42, -0.04, 0.99, 1.12, 0.66),
        (0.09, 0.86, 0.76, 1.27, 0.99),
        (0.14, 1.54, 0.63, 0.54, 0.71),
        (0.62, 0.77, 0.72, 0.65, 0.64),
        (0.21, 0.35, 1.08, 1.94, 0.86, 1.32),
        (0.98, 0.31, 0.65, 0.51, 0.78),
    ],
}


def basalt():
    rng = Random(94)
    return [
        (i * 0.507 + 0.246 * (j % 2), -0.57 + 0.448 * j, 0.62, rng.uniform(-0.19, 0.21) + h, 0.67)
        for j, h in enumerate((2.28, 1.94, 1.33, 0.72, 0.26))
        for i in range(-3, 4 - j % 2)
        if not (j > 1 and (abs(i - j % 2) > 2 or (i == 0 and j > 2)))
    ]


def cliff(kind, seed, stage):
    land = Bank(kind, seed, stage)
    m = land.mesh()
    rng = Random(seed)
    basaltic = kind == 'basalt-steps'
    shapes = basalt() if basaltic else SCARPS[kind]
    stone = 'basalt' if basaltic else 'slate' if kind in ('bluff-ledge', 'bluff-recess') else 'gneiss'
    first = len(m.faces)
    for i, (x, z, w, top, d, *base) in enumerate(shapes):
        y = base[0] if base else -0.162
        style = (
            'column'
            if basaltic
            else 'slab'
            if base or top < 1 or kind == 'bluff-wall'
            else 'block'
            if i % 2
            else 'fin'
        )
        outcrop(
            m,
            V(x, y, z),
            (w, top - y, d),
            seed * 9 + i,
            stone,
            style,
            snow=land.winter,
            slope=(
                -0.144 if kind == 'bluff-wall' else (0.06 if basaltic else 0.158) * sin(3.7 * i + seed)
            ),
            shade=rng.uniform(0.90, 1.13),
        )
    drapes = {
        'bluff-recess': [(0.35, 1.81, 1.16), (0.83, 1.91, 0.56), (1.57, 1.94, 0.72)],
        'bluff-turn': [(-0.29, 1.98, 0.87), (-1.26, 1.91, 0.61)],
        'bluff-ledge': [(-1.39, 1.83, 1.2), (-0.87, 1.6, 0.72), (0.34, 1.49, 0.67), (1.26, 1.78, 0.93)],
        'bluff-wall': [(-0.65, 1.87, 0.8), (0.94, 1.99, 1.15)],
    }
    if not basaltic:
        trailers(m, FaceDepth(m, start=first), seed + 2, drapes[kind], land.winter)
    if kind == 'bluff-turn':
        grass = [
            (-1.3, -1.46, 0.39),
            (-1.29, 0.82, 0.49),
            (0.59, 0.72, 0.49),
            (1.02, -0.99, 0.41),
            (0.72, -0.41, 0.29),
        ]
    elif kind == 'bluff-recess':
        grass = [
            (-1.27, -1.35, 0.61),
            (0.82, -1.14, 0.68),
            (-1.26, 1.03, 0.46),
            (1.15, 0.87, 0.51),
            (0.83, 1.37, 0.28),
        ]
    else:
        grass = [
            (-1.23, -1.31, 0.52),
            (0.64, -1.34, 0.58),
            (-1.21, 0.83, 0.51),
            (0.18, 0.86, 0.34),
            (1.16, 1.11, 0.49),
        ]
    tussocks(m, land, grass, seed + 25, blossoms=['efa7bf', 'fce5e3', 'fef5d4'])
    for i in range(49):
        x, z, r = rng.uniform(-1.72, 1.72), rng.uniform(-1.64, 1.62), rng.uniform(0.031, 0.171)
        if not 0.68 < z < 1.24 and kind not in ('bluff-turn', 'bluff-recess'):
            continue
        if land.surface(x, z) > 0.163:
            continue
        if kind == 'bluff-turn' and abs(x + z) > 0.83:
            continue
        cobble(m, land.point(x, z, -0.23 * r), r, 0.8 * r, 0.67 * r, rng, GRAVEL, 5)
    return m


def make(add):
    specs = [
        (
            'bluff-wall',
            'Split rock bluff',
            91,
            'The −Z edge is 2 m higher than +Z. Both sides fit Twin falls.',
            (19, 18),
        ),
        (
            'bluff-turn',
            'Cliff headland',
            53,
            'Outside corner. The −X, −Z corner is 2 m high. Join bluffs at the two adjacent edges.',
            (38, 21),
        ),
        (
            'bluff-recess',
            'Recess in the cliff',
            65,
            'Inside corner. Both negative edges stand 2 m high. The sheltered floor opens towards +X, +Z.',
            (45, 21),
        ),
        (
            'bluff-ledge',
            'Overhanging ledge',
            143,
            'An upper shelf projects over the foot of the bluff. The −Z bank is 2 m above +Z.',
            (-32, 16),
        ),
        (
            'basalt-steps',
            'Basalt staircase',
            218,
            'Column heads descend 2 m from −Z to +Z. The sides fit the ends of a bluff.',
            (24, 22),
        ),
    ]
    for kind, name, seed, description, view in specs:
        register(
            add,
            'Cliffs & caves',
            kind,
            name,
            'cliff crag ledge rock bluff wall steep shelf geology stone tile',
            'A 4 m square. ' + description,
            lambda s, k=kind, n=seed: cliff(k, n, s),
            view,
            [
                ('summer', 'Grass', 'Exposed stone and small flowers.'),
                ('snowy', 'Snowy', 'Snow holds to the upper faces and smaller ledges.'),
            ],
        )

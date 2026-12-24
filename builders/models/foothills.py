"""Upland modules. The flat ends and the two corner shapes close a slope in any direction."""

from random import Random

import numpy as np
from wildground import cobble, ramp

from bedrock import GRAVEL, rock_group, tussocks
from landform import Land, bulb, register, wash


class Hill(Land):
    def height(self, x, z):
        # Same terrace profile as the one-metre trail rise and brook rapids.
        up = ramp(z, 1.61, -1.61)
        left = ramp(x, 1.61, -1.61)
        mask = self.border(x, z, 0.64)
        b = lambda *args: bulb(x, z, *args)
        sweep = mask * (0.029 * np.sin(3 * x + z * 1.27) + 0.017 * np.sin(6 * z - x * 0.34))
        if self.kind == 'moor-rise':
            return (
                up + mask * (0.38 * b(-0.99, -0.37, 0.74, 1.07) - 0.123 * b(1, 0.21, 0.86, 0.73)) + sweep
            )
        if self.kind == 'hill-spur':
            return (
                left * up
                + mask * (0.29 * b(-0.27, -0.47, 0.89, 0.54, 0.74) + 0.16 * b(0.64, 0.26, 0.57, 0.48))
                + sweep
            )
        if self.kind == 'hill-hollow':
            return (
                1
                - (1 - left) * (1 - up)
                + mask * (0.27 * b(-1, -1, 0.83, 0.84) - 0.29 * b(0.33, 0.67, 0.64, 1.1, -0.52))
                + sweep
            )
        if self.kind == 'hill-knoll':
            return (
                mask * (1.04 * b(-0.21, -0.31, 1.24, 0.97, -0.32) + 0.26 * b(0.94, 0.33, 0.83, 0.7))
                + sweep
            )
        if self.kind == 'rolling-downs':
            return (
                mask
                * (
                    1.62 * b(-1.54, -0.53, 1.52, 2.24, 0.57)
                    + 1.38 * b(1.67, -1.29, 1.37, 1.62, -0.62)
                    + 0.57 * b(1.16, 1.62, 1.89, 1.33, 0.34)
                )
                + sweep
            )
        if self.kind == 'terraced-hill':
            u = z + 0.41 * np.sin(0.97 * x + 0.28) + 0.08 * np.sin(3 * x)
            stairs = sum(0.59 * ramp(u, t + 0.32, t - 0.32) for t in [-1.4, -0.05, 1.35])
            return stairs * ramp(abs(x), 3.96, 2.28) * ramp(z, -3.93, -2.74) + 0.47 * sweep
        if self.kind in ('wind-ridge', 'shepherd-pass', 'ridge-end'):
            hump = 1.97 * ramp(abs(z), 3.61, 0.73)
            center = ramp(abs(x), 3.64, 2.25)
            axis = z + 0.68 * center * np.sin(0.93 * x - 0.33)
            high = 2.06 * b(-1.1, 0, 2.5, 1.68) + 1.09 * b(1.91, 0.13, 1.52, 1.93)
            track = x + 0.41 * np.sin(z * 1.19) * ramp(abs(z), 3.87, 2.41)
            if self.kind == 'shepherd-pass':
                high = 2.18 * ramp(abs(track), 0.39, 2.44) * ramp(abs(z), 3.68, 0.35)
                sweep *= ramp(abs(track), 0.32, 0.84)
                sweep -= 0.023 * ramp(abs(track) - 0.55, 0.084, -0.27)
            elif self.kind == 'ridge-end':
                center = ramp(x, -3.64, -2.38)
                high = 2.15 * b(-1.64, 0.21, 2.93, 1.61, 0.02) + 0.58 * b(0.41, -0.69, 1.81, 1.26, 0.28)
            else:
                high = 1.37 * np.exp(-((axis / 1.81) ** 2)) + 0.60 * high
            return (1 - center) * hump + center * mask * high + sweep
        raise ValueError(self.kind)

    def colours(self, x, z, h, large, brush, grain):
        img = self.grass(x, z, h, large, brush, grain)
        dz, dx = np.gradient(h, self.span / self.res)
        s = np.hypot(dx, dz)
        edge = self.border(x, z)
        if self.winter:
            # Drifts hold cool shadow in the folds and lee of each rise,
            # leaving the crests and the shared perimeter clear.
            face = np.tanh(0.81 * dx + 0.42 * dz)
            fold = ramp(s + 0.045 * brush + 0.041 * large, 0.043, 1.01)
            frost = wash('7b9ebf', 'bcd3e2', 0.52 + 0.17 * large + 0.18 * brush)
            img = wash(img, frost, edge * (0.084 + fold * (0.47 - 0.19 * face)))
        if self.kind == 'terraced-hill':
            soil = ramp(s + brush * 0.082, 0.64, 0.95) * edge
        else:
            soil = ramp(s + 0.077 * brush, 0.97, 1.61) * edge
        img = wash(
            img,
            wash('695653', 'b69973', 0.51 + 0.15 * large + 0.26 * brush),
            soil * (0.48 if self.winter else 0.77),
        )
        if self.kind == 'shepherd-pass':
            r = abs(x + 0.41 * np.sin(z * 1.19) * ramp(abs(z), 3.87, 2.41))
            wear = ramp(r - 0.55 + edge * (0.058 * brush + 0.029 * grain + 0.12), 0.092, -0.084)
            if self.winter:
                dirt = wash('93a6bb', 'e6f1f6', 0.38 + 0.16 * brush * edge)
            else:
                dirt = wash('915b39', 'e2b374', 0.72 + 0.13 * brush * edge)
            img = wash(img, dirt, wear)
        return img


# Stone lists follow the steeper shoulders, leaving the saddles open.
SHAPES = [
    (
        'moor-rise',
        'Moorland slope',
        33,
        4,
        'The −Z edge stands 1 m above +Z. Its sides match the trail rise and brook rapids.',
        [
            (-1.14, -0.27, 0.77, 0.33, 0.61),
            (-1.38, 0.06, 0.41, 0.21, 0.47),
            (-0.78, -0.19, 0.52, 0.15, 0.34),
            (0.79, 0.93, 0.31, 0.12, 0.24),
        ],
        [
            (-1.27, 0.26, 0.49),
            (-0.62, -0.27, 0.27),
            (-0.29, 0.57, 0.53),
            (0.88, -0.45, 0.42),
            (1.16, 0.88, 0.39),
        ],
    ),
    (
        'hill-spur',
        'Grassy spur',
        61,
        4,
        'An outside corner. The corner at −X, −Z rises 1 m. Both adjacent edges match the moorland slope.',
        [
            (-0.54, -0.21, 0.62, 0.28, 0.46),
            (-0.91, 0.06, 0.41, 0.12, 0.34),
            (0.17, 0.16, 0.53, 0.18, 0.37),
        ],
        [
            (-0.65, 0.13, 0.58),
            (1.06, -0.69, 0.51),
            (0.77, 0.44, 0.39),
            (-0.77, 1.1, 0.46),
            (-1.24, -0.86, 0.31),
        ],
    ),
    (
        'hill-hollow',
        'Hollow in the hill',
        91,
        4,
        'An inside corner. The −X and −Z edges are 1 m high. The hollow opens towards +X, +Z.',
        [
            (-0.61, 0.64, 0.54, 0.4, 0.83),
            (-0.83, 0.12, 0.51, 0.29, 0.62),
            (0.7, -0.86, 0.62, 0.28, 0.56),
            (1.11, -0.59, 0.44, 0.12, 0.36),
        ],
        [
            (-0.85, 0.91, 0.41),
            (-0.83, -0.76, 0.51),
            (0.79, -0.61, 0.58),
            (0.46, 0.19, 0.31),
            (0.25, 1.18, 0.53),
        ],
    ),
    (
        'hill-knoll',
        'Buttercup knoll',
        11,
        4,
        'A small rounded hill on one 4 m square. All four edges meet flat ground.',
        [
            (0.64, 0.13, 0.68, 0.28, 0.62),
            (0.81, 0.37, 0.52, 0.23, 0.31),
            (0.96, 0.51, 0.48, 0.11, 0.35),
            (-1.22, -0.77, 0.55, 0.21, 0.44),
        ],
        [
            (-0.94, -0.14, 0.6),
            (-0.83, 0.41, 0.52),
            (-0.19, 0.83, 0.61),
            (0.87, -0.34, 0.48),
            (0.81, 0.69, 0.61),
            (-0.02, -0.47, 0.39),
        ],
    ),
    (
        'rolling-downs',
        'Rolling downs',
        144,
        8,
        'Two rounded hills flank a shallow swale on an 8 m square. All four edges meet flat ground.',
        [
            (-2.47, 0.31, 0.89, 0.38, 0.66),
            (-2.8, 0.47, 0.38, 0.2, 0.35),
            (1.37, -1.27, 0.94, 0.37, 0.62),
            (1.95, -1.16, 0.71, 0.24, 0.38),
            (0.87, 1.98, 0.39, 0.19, 0.43),
        ],
        [
            (-2.69, -0.73, 0.56),
            (-1.24, 0.31, 0.94),
            (-0.86, -1.27, 0.93),
            (-0.11, 0.16, 0.79),
            (1.22, -0.74, 0.62),
            (2.38, -1.69, 0.62),
            (2.03, 1.23, 1.2),
            (-1.92, 2.16, 0.93),
            (-0.21, 1.91, 1.26),
        ],
    ),
    (
        'terraced-hill',
        'Old grazing terraces',
        184,
        8,
        'Three curving pasture shelves on an 8 m square. All four sides return to grass level.',
        [
            (-2.33, -1.28, 0.67, 0.19, 0.6),
            (1.92, 1.31, 0.57, 0.19, 0.43),
            (-1.32, 1.61, 0.47, 0.21, 0.33),
        ],
        [
            (-2.98, 0.09, 0.67),
            (-1.71, 1.99, 0.64),
            (0.27, 1.23, 0.61),
            (1.92, 0.16, 0.67),
            (-1.14, -0.68, 0.56),
            (-0.32, -1.77, 0.69),
            (1.76, -1.45, 0.68),
            (2.41, 1.01, 0.82),
            (-2.23, -1.43, 0.71),
        ],
    ),
    (
        'wind-ridge',
        'Windswept ridge',
        103,
        8,
        'The long spine crosses an 8 m square from −X to +X. Both ends join the shepherd’s pass or another ridge.',
        [
            (-2.56, 0.05, 1.48, 0.48, 1.19),
            (-1.74, 0.73, 1.44, 0.93, 1.02),
            (-0.61, 0.59, 1.41, 0.51, 0.72),
            (0.32, 0.27, 1.05, 0.32, 0.58),
            (1.26, -0.38, 0.83, 0.27, 0.52),
            (-1.84, 1.34, 1.11, 0.31, 0.72),
            (1.61, 0.44, 0.76, 0.33, 0.6),
            (0.58, 1.16, 0.63, 0.27, 0.55),
        ],
        [
            (-1.37, 1.82, 1.13),
            (1.11, 1.11, 1.2),
            (-1.82, -1.11, 0.82),
            (-0.66, -0.23, 0.82),
            (1.37, -0.99, 1.16),
            (-2.82, 0.74, 0.8),
            (0.16, 1.77, 0.81),
            (2.72, 0.42, 0.64),
        ],
    ),
    (
        'ridge-end',
        'Ridge end',
        72,
        8,
        'The ridge enters this 8 m square from −X and tapers towards +X. The other three edges meet grass.',
        [
            (-0.82, -0.13, 1.04, 0.37, 0.92),
            (0.16, 0.24, 1.12, 0.31, 0.94),
            (0.58, 0.59, 0.91, 0.24, 0.56),
            (0.96, -0.53, 0.63, 0.24, 0.48),
        ],
        [
            (-1.29, -0.66, 0.84),
            (-1.8, 1.81, 1.02),
            (1.51, -0.54, 1.12),
            (1.36, 1.43, 1.11),
            (-0.33, 0.11, 0.86),
        ],
    ),
    (
        'shepherd-pass',
        'Shepherd’s pass',
        293,
        8,
        'A worn crossing in an 8 m ridge. Join ridges at ±X. Connect the earth trail at the middle of either Z edge.',
        [
            (-2.39, -0.29, 1.13, 0.73, 1.07),
            (-1.82, 0.23, 0.77, 0.47, 0.88),
            (-1.71, 0.64, 0.71, 0.27, 0.63),
            (2.47, 0.39, 1.23, 0.43, 0.91),
            (1.99, 0.55, 0.98, 0.31, 0.92),
            (1.26, -0.13, 0.68, 0.27, 0.73),
            (-1.12, 0.97, 0.37, 0.24, 0.39),
        ],
        [
            (-2.31, 0.99, 1.15),
            (-1.61, -1.28, 1.06),
            (-2.24, 1.93, 1.21),
            (0.94, 0.21, 0.47),
            (1.29, 1.13, 0.84),
            (1.85, -1.08, 0.59),
            (2.78, 0.47, 0.64),
            (2.53, 1.79, 0.98),
        ],
    ),
]


def build(spec, state):
    kind, _, seed, span, _, rocks, centres = spec
    land = Hill(kind, seed, state, span, state == 'distant')
    m = land.mesh()
    rock_group(m, land, rocks, seed + 25)
    if not land.far:
        rng = Random(seed + 54)
        for x, z, w, h, d in rocks:
            for _ in range(8):
                a = x + rng.uniform(-0.81, 0.81) * w
                b = z + rng.uniform(0.26, 0.99) * d
                if max(abs(a), abs(b)) > land.half - 0.16:
                    continue
                s = rng.uniform(0.038, 0.12)
                cobble(m, land.point(a, b, -s * 0.18), s * 0.83, s, s * 0.61, rng, GRAVEL, 5)
        flowers = (
            ['fff89e', 'ffd33c', 'f8be29'] if kind == 'hill-knoll' else ['f7edcc', 'fef9df', 'e4a0c7']
        )
        tussocks(m, land, centres, seed, blossoms=flowers, count=9 if span == 4 else 11)
    return m


def make(add):
    for spec in SHAPES:
        kind, name, _seed, span, text, _rocks, _centres = spec
        choices = [
            ('summer', 'Summer', 'Tufts of green grass and small flowers between the rocks.'),
            ('autumn', 'Autumn', 'Copper grass on the dry slopes.'),
            ('snowy', 'Snowy', 'The drifts collect against exposed stones.'),
        ]
        if span > 4:
            choices.append(
                (
                    'distant',
                    'Summer, distant',
                    'A lighter summer silhouette without the foreground stems.',
                )
            )
        register(
            add,
            'Hills & slopes',
            kind,
            name,
            'hill height grassland slope grassy meadow ridge highland slope tile',
            text,
            lambda s, spec=spec: build(spec, s),
            (-27, 23) if kind == 'hill-spur' else (26, 22),
            choices,
            lods={'summer': 'distant'} if span > 4 else {},
        )

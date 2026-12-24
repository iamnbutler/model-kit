"""Scalloped beds in an eroded sandstone gorge, a mesa and a rock shelter."""

from math import cos, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, V, Y, blend, mix, tint, unit
from wildground import cobble, ramp

from bedrock import DRY, STRAW, chart, outcrop
from karst import StoneBrush
from landform import Land, fan, register, wash

RUSSET = ['b4583d', 'b15438', 'c96a46', 'b85c38', 'ca7444']
LIMESTONE = ['d6ac7a', 'c69167', 'c39c72', 'e4b680']
CHIPS = ['ab6746', '9b5b41', 'c87f50', 'a35336', 'dea675']


def pillar(m, at, w, h, d, seed, snow, far, *, stone=False, lean=0):
    """Rings follow the erosion of the softer beds. Each hard lip overhangs
    the foot of the next layer. A single slanted bedding plane crosses them."""
    rng = Random(seed)
    count = 10 if far else 15
    angles = np.arange(count) * tau / count + rng.uniform(0, tau)
    # A flat-sided shape with rounded end cuts and one broad flute.
    dx, dz = np.cos(angles), np.sin(angles)
    pinch = 1 - 0.17 * np.exp(-((dx + 0.27) ** 2 + (0.31 - dz) ** 2) * 3)
    radial_scale = pinch * (1 + 0.084 * np.sin(3 * angles) + 0.042 * np.cos(7 * angles))
    foot = np.column_stack(
        [
            np.sign(dx) * abs(dx) ** 0.71 * radial_scale,
            np.zeros(count),
            np.sign(dz) * abs(dz) ** 0.73 * radial_scale,
        ]
    )
    foot = foot / np.max(abs(foot), axis=0, where=np.abs(foot) > 1e-9, initial=1)
    slope = rng.uniform(-0.122, 0.14) * min(1.2, w)
    cuts = [
        (0, 1.09),
        (0.15, 0.96),
        (0.23, 0.945),
        (0.29, 1.012),
        (0.44, 0.979),
        (0.49, 0.905),
        (0.53, 0.88),
        (0.57, 0.935),
        (0.68, 0.88),
        (0.74, 0.82),
        (0.82, 0.835),
        (0.87, 0.91),
        (0.954, 0.9),
        (0.993, 0.84),
    ]
    if stone:
        cuts = [
            (0, 1.14),
            (0.22, 0.83),
            (0.38, 0.62),
            (0.54, 0.58),
            (0.66, 0.63),
            (0.73, 0.83),
            (0.81, 1.1),
            (0.914, 1.12),
            (0.99, 0.88),
        ]
    if far:
        cuts = cuts[::2] + [cuts[-1]] if len(cuts) % 2 == 0 else cuts[::2]
    tone = rng.choice(LIMESTONE if stone else RUSSET)
    ridge = V(lean, 0, rng.uniform(-0.08, 0.14))
    rows = []
    for layer, (y, r) in enumerate(cuts):
        # Keep the two end rings level enough for the cap and bottom fans.
        wave = 0.021 * h * np.sin(2 * angles + seed) + 0.024 * np.cos(angles * 5 + y * 3)
        lift = foot[:, 0] * slope + 0.038 * foot[:, 2] + wave
        shift = (r + 0.036 * np.sin(angles * 3 + 3.4 * y))[:, None]
        pos = at + foot * shift * [w, 0, d] + ridge * y
        pos[:, 1] += h * y + lift * ramp(y, 0, 0.21)
        rows.append(pos)
        if layer == 0:
            continue
        shade = [0.64, 0.81, 0.91, 0.78, 1.08, 0.93, 0.77, 0.86, 1.07, 0.95, 1.02, 0.82, 1.11, 1.21][
            layer % 14
        ]
        if stone:
            shade = [0.87, 0.77, 0.8, 0.69, 0.73, 0.84, 0.75, 0.95, 1.13][layer % 9]
        if far:
            shade = 0.73 + 0.4 * y
        colour = blend(tone, 'eda45d' if not stone else 'f2dba4', y * 0.23)
        for j in range(count):
            ps = np.array([rows[-2][j - 1], rows[-2][j], pos[j], pos[j - 1]])
            n = unit(np.cross(ps[1] - ps[0], ps[3] - ps[0]))
            edge = foot[j] + foot[j - 1]
            t = shade * (1 + 0.053 * cos(7 * angles[j]) + 0.039 * sin(angles[j] * 2))
            ink = tint(colour, t)
            uv = chart(m, ps, n, rng) if not far else None
            m.face(ps, [tint(ink, 0.94), tint(ink, 0.86), ink, tint(ink, 1.04)], edge, uv=uv)
    for side, base in ((-Y, rows[0]), (Y, rows[-1])):
        c = tint(tone, 0.64) if side[1] < 0 else blend(tone, 'ffe0a5', 0.53)
        q = base.mean(axis=0)
        for i in range(count):
            m.face([q, base[i - 1], base[i]], c, side)
    if snow:
        low = rows[-1]
        high = low + 0.11 * Y + 0.052 * foot
        top = mix(high, high.mean(0), 0.18) + Y * 0.08
        for i in range(count):
            for a, b, c in ((low - 0.045 * Y, high, 'a5bfd5'), (high, top, 'e1ebed')):
                m.face([a[i - 1], a[i], b[i], b[i - 1]], c, foot[i], smooth='snow lip')
            m.face([top[i - 1], top[i], top.mean(0) + 0.07 * Y], 'fffdf1', Y, smooth='snow lip')


def track(x, z):
    return abs(x - 0.39 * np.sin(1.18 * z) * ramp(abs(z), 3.77, 1.67)) - 0.55


class Defile(Land):
    def height(self, x, z):
        edge = self.border(x, z, 0.88)
        soil = ramp(track(x, z), 0.084, -0.27)
        v = 0.54 * np.exp(-(((abs(x) - 2.36) / 1.31) ** 2)) * edge
        return v * (1 - soil) - 0.023 * soil

    def colours(self, x, z, h, large, brush, grain):
        base = self.grass(x, z, h, large, brush, grain)
        edge = self.border(x, z, 1.32)
        dry = wash('a15335', 'f2bc6e', 0.61 + 0.16 * large + 0.12 * brush + 0.047 * grain)
        bank = base if self.winter else wash(base, dry, edge)
        path = track(x, z)
        wear = ramp(path + edge * (0.058 * brush + 0.03 * grain), 0.092, -0.084)
        road = (
            wash('93a6bb', 'e6f1f6', 0.38 + 0.14 * brush * edge)
            if self.winter
            else wash('915b39', 'e2b374', 0.72 + 0.14 * brush * edge)
        )
        return wash(bank, road, wear)


# Half widths and depths. Different scales of jointing on the two sides.
GAP = [
    (-2.36, -2.24, 1.03, 2.81, 1.24),
    (-2.49, -0.86, 1.28, 4.32, 1.32),
    (-2.38, 0.54, 1.17, 3.82, 1.16),
    (-2.09, 1.71, 1.21, 3.09, 1.15),
    (-2.41, 2.67, 0.85, 1.13, 0.91),
    (-1.43, 1.34, 0.57, 1.41, 0.73),
    (2.59, -2.41, 1.01, 2.28, 1.08),
    (2.15, -1.38, 1.26, 3.45, 1.18),
    (2.67, 0.06, 1.06, 4.27, 1.44),
    (2.43, 1.25, 1.03, 2.77, 1.07),
    (2.56, 2.28, 0.89, 2.11, 1.08),
    (1.76, -0.43, 0.66, 1.53, 0.92),
]


def ravine(state):
    land = Defile('sandstone-defile', 391, state, 8, state == 'distant')
    m = land.mesh()
    rng = Random(83)
    for i, (x, z, w, h, d) in enumerate(GAP):
        pillar(m, V(x, -0.061, z), w, h, d, 182 + i, land.winter, land.far, lean=0.076 * sin(i))
    if land.far:
        return m
    for j in range(80):
        x = rng.choice((-1, 1)) * rng.uniform(0.72, 2.41)
        z = rng.uniform(-3.61, 3.61)
        if track(x, z) < 0.096:
            continue
        r = rng.uniform(0.053, 0.26)
        p = land.point(x, z, -0.18 * r)
        if j % 4:
            cobble(m, p, r, 0.71 * r, r * rng.uniform(0.51, 1.42), rng, CHIPS, 6)
        else:
            fan(m, p, 0.26, rng, STRAW if land.winter else DRY)
    return m


def monolith(state, stone):
    m = Mesh(rough=0.89, paint=StoneBrush(), ao=0.63)
    rng = Random(89)
    snow = state == 'snowy'
    far = state == 'distant'
    if stone:
        towers = [
            (-1.63, -0.42, 1.96, 3.82, 2.19),
            (0.66, -0.87, 1.79, 3.62, 2.1),
            (2.38, -0.26, 1.19, 3.03, 1.7),
            (-2.46, 0.54, 1.04, 2.77, 1.74),
        ]
    else:
        towers = [
            (-1.73, -0.41, 1.73, 5.41, 1.66),
            (0.12, -0.57, 2.11, 5.81, 1.97),
            (1.98, -0.37, 1.38, 4.87, 1.74),
            (-2.44, 0.09, 0.83, 3.71, 1.4),
            (1.81, 1.07, 0.95, 3.89, 0.93),
            (-1.48, 1.13, 1.39, 2.71, 1.01),
            (0.37, 1.42, 1.04, 2.33, 1.16),
            (3.04, -0.42, 1.02, 1.71, 1.48),
        ]
    for j, (x, z, w, h, d) in enumerate(towers):
        pillar(m, V(x, 0, z), w, h, d, 272 + j, snow, far, stone=stone, lean=rng.uniform(-0.31, 0.26))
    for i in range(14 if not far else 5):
        a = rng.randrange(len(towers))
        x, z, w, h, d = towers[a]
        s = rng.uniform(0.31, 1.13)
        outcrop(
            m,
            V(x + w * rng.uniform(-0.97, 0.97), 0, z + d * rng.uniform(0.61, 1.21)),
            (s, s * 0.73, s * 0.88),
            84 + i,
            'chalk' if stone else 'sandstone',
            'round',
            snow=snow,
            far=far,
        )
    return m


def make(add):
    for key, name, spec, desc, view in [
        (
            'sandstone-defile',
            'Red sandstone gorge',
            ravine,
            'An 8 m square. Join an earth trail to the middle of either Z edge. The path bends between the walls.',
            (14, 26),
        ),
        (
            'mesa-butte',
            'Painted butte',
            lambda s: monolith(s, False),
            'A free-standing group of weathered towers with a broken talus apron. Set the foot at ground level.',
            (31, 16),
        ),
        (
            'wind-shelter',
            'Wind-carved shelter',
            lambda s: monolith(s, True),
            'A free-standing row of limestone outcrops. The cap projects above a hollow on the +Z side.',
            (-32, 14),
        ),
    ]:
        register(
            add,
            'Cliffs & caves',
            key,
            name,
            'canyon stone sandstone cliff desert arid rock escarpment erosion mesa',
            desc,
            spec,
            view,
            [
                ('dry', 'Dry', 'Wind has worn away the soft layers under the ledges.'),
                ('snowy', 'Snowy', 'A thin ledge of snow sits on each exposed crown.'),
                ('distant', 'Dry, distant', 'The dry profile simplified for distant bluffs.'),
            ],
            lods={'dry': 'distant'},
        )

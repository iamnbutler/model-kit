"""From a high shelf to the lake. Eight-metre river tiles accept the
four-metre brook centred at either end. The outer banks repeat existing
one- and two-metre slope profiles, two to a side.
"""

import itertools
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import V, Y, tint, unit
from wildground import WATER, cobble, ramp
from wildleaf import radial

from bedrock import (
    DARK,
    GRAVEL,
    FaceDepth,
    outcrop,
    rock_group,
    trailers,
    tussocks,
)
from landform import bulb, register, wash
from spillway import Drop
from tarn import Basin, cycle, glints

FALLS = {
    'high-falls': [Drop(-0.69, -1.27, 4, 0, 2.07, 1.66, 709), Drop(1.09, -1.21, 4, 0, 0.88, 1.24, 803)],
    'stair-cascade': [
        Drop(-0.49, -2.31, 3, 2, 1.66, 0.83, 587),
        Drop(0.49, -0.44, 2, 1, 1.97, 0.89, 797),
        Drop(-0.15, 1.38, 1, 0, 2.36, 0.97, 832),
    ],
}


class Reach(Basin):
    def stage_height(self, x, z):
        rear = ramp(z + 2, -0.23, -0.63)
        front = ramp(z - 2, -0.23, -0.63)
        slope = ramp(z - 2, 1.61, -1.61)
        inside = ramp(abs(x), 3.86, 2.25)
        if self.kind == 'high-falls':
            top = ramp(z, -0.94, -1.24)
            return 4 * inside * top + (1 - inside) * 2 * (rear + front)
        if self.kind == 'stair-cascade':
            top = sum(ramp(z, d.z + 0.29, d.z + 0.025) for d in FALLS[self.kind])
            return inside * top + (1 - inside) * (2 * rear + slope)
        if self.kind == 'boulder-run':
            shoulders = slope + ramp(z + 2, 1.61, -1.61)
            return inside * 2 * ramp(z, 3.76, -3.76) + (1 - inside) * shoulders
        return super().stage_height(x, z)

    def water(self, x, z):
        edge = self.border(x, z, 0.89)
        drift = (
            0.063 * np.sin(3.8 * x - 2.7 * z)
            + 0.061 * np.cos(5.3 * z + 1.1 * x)
            + 0.036 * np.sin(9.1 * x + 7.7 * z)
        ) * edge
        if self.kind == 'high-falls':
            side = 1.92 + 0.42 * np.cos(1.02 * z)
            side -= 0.16 * ramp(z, -0.82, -1.42)
            grow = ramp(z, -3.81, -1.56) * ramp(z, 3.78, 1.11)
            return abs(x + 0.21 * np.sin(z * 1.17) * edge) - 0.72 - (side - 0.72) * grow + drift
        if self.kind == 'stair-cascade':
            middle = 0.44 * np.sin(z * 1.71 + 1.91)
            wide = 1.06 * ramp(abs(z), 3.83, 2.31)
            return abs(x - middle * edge) - 0.72 - wide + drift
        if self.kind == 'boulder-run':
            return (
                abs(x - 0.84 * edge * np.sin(1.29 * z + 0.43))
                - 0.72
                - edge * (0.42 + 0.31 * np.sin(2.26 * z))
                + drift
            )
        if self.kind == 'plunge-basin':
            lake = np.hypot((x + 0.44 + 0.36 * np.sin(1.86 * z)) * 0.93, z - 0.024) - 2.46
            stream = abs(x - edge * 0.28 * np.sin(z * 1.14)) - 0.72
            return np.minimum(stream, lake) + drift
        if self.kind == 'oxbow-bend':
            u = x - 1.74 * np.sin(z * 1.22 - 0.44) * ramp(abs(z), 3.71, 2.28)
            return abs(u) - 0.72 - edge * (0.25 - 0.17 * np.cos(2.41 * z)) + drift
        return super().water(x, z)

    def bank(self, x, z):
        edge = self.border(x, z, 0.91)
        b = lambda *args: bulb(x, z, *args)
        soil = 0.096 + 0.064 * np.sin(3.71 * x - 1.4 * z) * np.sin(2.3 * z + 0.39)
        if self.kind == 'high-falls':
            soil += 0.42 * b(-3, -2.12, 1.1, 1.48) + 0.68 * b(2.89, -0.47, 0.79, 2.32)
        if self.kind == 'stair-cascade':
            soil += 0.83 * b(-2.72, -0.73, 0.95, 1.55) + 0.31 * b(2.74, 1.1, 0.85, 1.62)
        if self.kind == 'plunge-basin':
            soil += 0.88 * b(-2.3, -2.23, 1.55, 1.25) + 0.36 * b(2.79, 1.16, 0.91, 2.23)
        if self.kind == 'oxbow-bend':
            soil += 0.48 * b(2.07, -1.63, 1.53, 0.96) + 0.71 * b(-1.72, 1.37, 1.28, 1.43)
        if self.kind == 'boulder-run':
            soil += 0.62 * b(2.33, -1.63, 1.1, 1.6) + 0.52 * b(-2.04, 0.63, 1.28, 1.66)
        return edge * soil

    def shore(self, x, z, h, s, big, brush, grain):
        grass = super().shore(x, z, h, s, big, brush, grain)
        slope = np.hypot(*np.gradient(h, self.span / self.res))
        ground = wash('423c48', '787681', 0.54 + 0.23 * big + 0.12 * brush)
        wear = ramp(slope + 0.1 * brush, 0.67, 1.42)
        return wash(grass, ground, wear)

    def colours(self, x, z, h, large, brush, grain):
        base = super().colours(x, z, h, large, brush, grain)
        if self.winter:
            return base
        wet = ramp(self.water(x, z), -0.048, -0.54) * self.border(x, z)
        channel = wash('09425c', '106879', 0.5 + 0.15 * brush + 0.23 * large)
        if self.kind == 'plunge-basin':
            r = np.hypot(x + 0.31, z - 0.07)
            angle = np.arctan2(z - 0.07, x + 0.31)
            whorl = np.cos(15 * r + 3 * angle + 0.58 * large + 0.36 * brush)
            foam = ramp(whorl + 0.39 * brush, 0.78, 1.67) * ramp(r, 0.35, 1.56)
            pool = wash(base, channel, 0.79 * ramp(r, 2.47, 0.58))
            return wash(base, wash(pool, '93e1d8', foam), wet)
        if self.kind == 'boulder-run':
            v = 24 * x + 7 * np.cos(1.29 * z + 0.43) + 2.1 * large
            foam = ramp(np.sin(v) + 0.67 * brush + 0.25 * grain, 0.83, 1.68)
            return wash(base, 'b0f2e7', wet * foam)
        if self.kind in FALLS:
            shelf = 0
            for d in FALLS[self.kind]:
                s = bulb(x, z, d.x, d.z + d.throw + 0.19, d.width, 0.64)
                shelf = np.maximum(shelf, s)
            return wash(base, 'abf6f0', shelf * wet * ramp(0.6 * brush + 0.5 * large, -1.2, 1.1))
        return base


# The crest stones separate the curtains and carry the eye down ledges to
# the pool. Coordinates specify x, z, width, top, depth, bottom.
CRAGS = {
    'high-falls': [
        (-2.31, -1.19, 1.39, 4.16, 1.04, 1.8),
        (-2.86, -1.33, 1.44, 4.46, 1.32, 2.65),
        (-1.97, -1.04, 0.67, 3.72, 1.16, -0.2),
        (-2.62, -0.57, 1.16, 3.19, 1.27, 0.82),
        (-2.71, -0.41, 1.49, 2.22, 1.72, -0.21),
        (-3.34, -0.63, 1.07, 2.65, 1.61, 1.78),
        (-2.12, -0.09, 0.74, 1.94, 1.08, -0.21),
        (-2.49, 0.54, 1.26, 1.43, 1.33, -0.21),
        (-1.87, 0.73, 1.16, 0.67, 1.27, -0.24),
        (-2.64, 1.58, 1.36, 0.41, 1.15, -0.23),
        (-1.34, 0.93, 0.67, 0.32, 0.81, -0.24),
        (-1.67, 1.43, 0.77, 0.28, 0.72, -0.24),
        (0.47, -1.16, 0.61, 4.24, 0.82, -0.14),
        (0.51, -0.76, 0.45, 3.26, 0.71, -0.18),
        (0.43, -0.33, 0.54, 1.34, 0.87, -0.22),
        (0.76, 0.16, 0.41, 0.58, 0.76, -0.21),
        (1.92, -1.12, 1.17, 4.12, 1.11, 0.91),
        (2.67, -0.99, 1.35, 4.31, 1.41, 2.58),
        (3.31, -1.24, 1.02, 3.6, 1.27, 1.72),
        (1.79, -0.63, 0.71, 3.14, 1.07, -0.21),
        (2.39, -0.39, 1.33, 3.83, 1.23, 1.67),
        (2.91, 0.12, 1.63, 2.82, 1.52, 0.82),
        (2.03, 0.01, 1.12, 2.47, 1.26, -0.21),
        (2.22, 0.58, 1.51, 1.81, 1.19, -0.18),
        (1.69, 0.39, 0.91, 1.17, 0.91, -0.2),
        (1.79, 1.17, 1.03, 0.47, 1.21, -0.22),
        (2.31, 1.49, 1.22, 0.86, 1.08, -0.16),
        (1.48, 1.69, 0.66, 0.25, 0.74, -0.2),
    ],
    'stair-cascade': [
        (-1.69, -2.26, 1.27, 3.37, 1.22, 1.76),
        (-1.31, -1.81, 0.81, 2.83, 0.72, 1.73),
        (0.89, -2.15, 1.48, 3.14, 1.31, 1.74),
        (0.68, -1.58, 0.91, 2.59, 1.04, 1.72),
        (1.84, -1.87, 1.14, 3.32, 1.28, 1.63),
        (1.41, -1.29, 0.68, 2.54, 0.9, 1.75),
        (-1.21, -0.53, 1.72, 2.15, 0.94, 0.79),
        (-1.97, -0.78, 1.33, 2.57, 1.22, 0.72),
        (-0.72, -0.27, 0.78, 2.24, 0.91, 0.81),
        (-1.47, 0.12, 1.28, 1.88, 1.21, 0.47),
        (-0.76, 0.24, 0.78, 1.56, 0.81, 0.74),
        (1.81, -0.49, 0.94, 2.17, 0.98, 0.73),
        (1.82, -0.01, 1.23, 1.74, 1.03, 0.8),
        (1.51, 0.38, 0.83, 1.37, 0.73, 0.77),
        (2.28, -0.41, 0.91, 2.46, 1.17, 0.85),
        (-1.63, 1.31, 0.81, 1.17, 1.13, -0.22),
        (-2.14, 1.02, 1.23, 1.84, 1.31, -0.21),
        (-1.74, 1.92, 0.82, 0.73, 0.86, -0.16),
        (-1.58, 2.39, 0.85, 0.35, 0.88, -0.18),
        (1.45, 1.43, 1.21, 1.33, 1.04, -0.2),
        (1.79, 1.83, 1.02, 0.86, 0.96, -0.23),
        (1.32, 2.11, 0.91, 0.43, 0.92, -0.24),
        (0.98, 2.4, 0.66, 0.21, 0.47, -0.21),
        (0.29, 1.51, 0.24, 1.21, 0.61, 0.46),
    ],
}


def cliffs(m, land):
    start = len(m.faces)
    for i, (x, z, w, h, d, y) in enumerate(CRAGS[land.kind]):
        form = 'column' if h - y > 1.43 * w else 'block' if h - y > 0.8 else 'slab'
        outcrop(
            m,
            V(x, y, z),
            (w, h - y, d),
            land.seed * 3 + 13 * i,
            'slate' if i % 3 else 'gneiss',
            form,
            wet=abs(x) < 2.39,
            snow=land.winter,
            slope=0.12 * sin(i * 3.7),
            far=land.far,
            shade=0.94 + i % 4 * 0.047,
        )
    if not land.far:
        spots = (
            [(-2.46, 3.95, 1.32), (1.98, 3.88, 1.04), (2.57, 2.63, 0.73)]
            if land.kind == 'high-falls'
            else [(-1.76, 2.91, 0.66), (1.84, 3.04, 0.84), (-2.13, 1.57, 0.58)]
        )
        trailers(m, FaceDepth(m, start=start), land.seed + 19, spots, land.winter)
    for drop in FALLS[land.kind]:
        drop.veil(m, land.winter, land.far)
        drop.froth(m, land.winter, land.far)


def bars(m, land, seed):
    """Gravel on low banks and small rock shelves without overhanging a join."""
    if land.far:
        return
    rng = Random(seed)
    falls = land.kind in FALLS
    for _ in range(218 if falls else 490):
        x, z = rng.uniform(-3.68, 3.68), rng.uniform(-3.68, 3.68)
        if falls and abs(z) < 2.61:
            continue
        s = land.water(x, z)
        if s < -0.131 or s > 0.22:
            continue
        if land.kind == 'oxbow-bend' and x * sin(z * 1.22 - 0.44) > 0:
            continue
        r = rng.uniform(0.063, 0.214)
        p = land.point(x, z, -0.22 * r)
        cobble(m, p, r, r * 0.81, r * rng.uniform(0.48, 0.88), rng, DARK if s < 0 else GRAVEL, n=5)


RIVER_ROCKS = {
    'plunge-basin': [
        (-1.68, -1.99, 1.37, 1.82, 1.18),
        (-0.85, -2.11, 0.75, 0.77, 0.84),
        (-2.64, -1.38, 1.51, 1.41, 1.37),
        (-2.38, -1.21, 0.9, 1.13, 0.79),
        (-3.13, -0.56, 1.17, 0.71, 1.33),
        (-2.61, 0.016, 0.93, 0.46, 0.9),
        (1.31, -2.12, 1.04, 1.27, 1.14),
        (1.98, -1.66, 1.31, 1.37, 0.99),
        (1.86, -0.95, 0.88, 0.79, 0.95),
        (2.44, -0.71, 1.21, 0.87, 0.97),
        (1.87, 1.36, 1.01, 1.32, 1.09),
        (1.42, 1.78, 0.92, 0.63, 0.73),
        (1.08, 2.53, 0.61, 0.38, 0.71),
        (-2.92, 1.48, 1.08, 0.67, 0.83),
        (-2.06, 1.96, 0.81, 0.51, 0.87),
        (-1.29, 2.17, 0.56, 0.35, 0.6),
    ],
    'oxbow-bend': [
        (-1.51, -2.62, 1.03, 0.67, 0.81),
        (-2.38, -1.97, 1.02, 1.13, 0.97),
        (-2.91, -1.31, 1.07, 0.81, 0.89),
        (-2.42, -0.72, 0.96, 0.69, 0.82),
        (-2.06, -0.46, 0.67, 0.39, 0.72),
        (0.72, -0.79, 0.82, 0.39, 0.86),
        (2.31, 0.46, 1.07, 1.16, 0.91),
        (2.82, 1.12, 1.18, 1.32, 1.08),
        (3.04, 1.77, 0.87, 0.81, 1.03),
        (2.57, 2.37, 1.07, 0.43, 0.83),
        (-0.38, 1.07, 0.85, 0.72, 0.83),
        (-0.02, 1.39, 0.56, 0.38, 0.68),
        (-1.17, 2.73, 0.67, 0.39, 0.53),
    ],
    'boulder-run': [
        (-0.98, -2.87, 0.96, 1.14, 0.97),
        (0.93, -2.37, 1.11, 0.69, 0.85),
        (-1.92, -1.92, 1.38, 1.12, 1.16),
        (-2.03, -1.23, 1.21, 1.39, 1.27),
        (-1.53, -0.62, 0.74, 0.49, 0.72),
        (0.39, -1.61, 0.92, 0.69, 0.76),
        (0.83, -0.34, 0.82, 0.57, 0.61),
        (1.44, -0.61, 1.06, 1.19, 0.91),
        (1.68, 0.16, 1.07, 0.89, 0.93),
        (1.88, 1.02, 1.18, 0.63, 1.16),
        (-0.82, 0.35, 0.74, 0.69, 0.91),
        (-0.46, 1.33, 0.94, 0.61, 0.74),
        (-1.32, 1.89, 1.31, 1.07, 1.12),
        (-1.97, 2.48, 1.16, 0.86, 1.07),
        (1.03, 2.67, 1.04, 0.61, 1.01),
        (0.08, -2.72, 0.55, 0.59, 0.64),
        (-0.98, -1.19, 0.71, 0.71, 0.67),
        (0.22, -0.33, 0.44, 0.38, 0.51),
        (0.79, 0.93, 0.82, 0.59, 0.86),
        (0.41, 1.57, 0.52, 0.39, 0.46),
        (-0.29, 2.63, 0.68, 0.52, 0.72),
        (-0.98, 3.03, 0.51, 0.47, 0.54),
    ],
}


def eddy(m, land):
    # Broken concentric arcs. Keep the entire turn inside the plunge pool.
    if land.winter:
        return
    rng = Random(land.seed + 102)
    pivot = V(-0.31, WATER + 0.011, 0.07)
    m.joint(len(m.faces), 'Whirlpool', pivot, [(i / 4, (-i * 22.5) % 360, 0, 0) for i in range(17)])
    for _ in range(10 if land.far else 51):
        a = rng.random() * tau
        r = rng.uniform(0.34, 1.72)
        length = rng.uniform(0.11, 0.48)
        c = rng.choice(['a4f6ef', '439697', '6acdbf', 'd4fff6', '3eabae'])
        w = rng.uniform(0.008, 0.029)
        q = pivot + Y * rng.uniform(0, 0.004)
        strip = []
        for i in range(6):
            u = i / 5
            d = radial(a + u * length)
            p = q + d * (r - u * 0.094)
            s = w * (0.09 + sin(pi * u))
            strip.append([p - d * s, p + d * s])
        for b, e in itertools.pairwise(strip):
            m.face([*b, *e[::-1]], [tint(c, 0.72), c, c, tint(c, 0.77)], Y)


def rush(m, land):
    # Follow the tangent down a sloping reach. Each return is submerged.
    if land.winter:
        return
    rng = Random(land.seed + 3)
    for i, z0 in enumerate((-2.73, -1.57, -0.39, 0.86, 1.97, 2.94)):
        dx = 1.08 * cos(1.29 * z0 + 0.43)
        slope = land.stage_height(0, z0 + 0.5) - land.stage_height(0, z0 - 0.5)
        velocity = V(dx, slope, 1)
        start = cycle(m, i, f'Rapids {i + 1}', 0.167 * velocity, -0.104 * Y, period=1)
        for _ in range(4 if land.far else 17):
            z = z0 + rng.uniform(-0.47, 0.47)
            x = 0.84 * sin(z * 1.29 + 0.43) + rng.uniform(-0.78, 0.78)
            p = V(x, WATER + land.stage_height(x, z) + 0.019, z) + start
            d = unit(velocity) * rng.uniform(0.076, 0.31)
            v = unit(V(1, 0, -dx)) * rng.uniform(0.014, 0.047)
            c = rng.choice(['83dedc', 'd1fefa', 'a1e8e4', 'efeff6'])
            m.face([p - d, p - v, p + d, p + v], [tint(c, 0.84), c, tint(c, 0.87), c], Y)


def river(kind, seed, state):
    land = Reach(kind, seed, state, span=8, far=state == 'distant')
    m = land.mesh()
    bars(m, land, seed + 14)
    if kind in FALLS:
        cliffs(m, land)
        groups = [(-2.65, -2.58, 0.89), (2.52, -2.83, 0.72), (-2.16, 2.53, 0.91), (2.87, 2.56, 0.78)]
        tussocks(m, land, groups, seed + 51, count=8)
        if not land.winter:
            for i, drop in enumerate(FALLS[kind]):
                drop.spray(m, i, land.far)
    else:
        rock_group(
            m, land, RIVER_ROCKS[kind], seed + 53, 'gneiss', split=1.02 if kind == 'boulder-run' else 0.78
        )
        groups = [(-2.36, -2.84, 0.83), (2.65, -2.91, 0.81), (-2.53, 2.71, 0.72), (2.79, 2.92, 0.73)]
        if kind == 'oxbow-bend':
            groups += [(-1.47, 0.98, 0.94), (1.68, -1.04, 0.72), (-0.34, 1.74, 0.78)]
        tussocks(m, land, groups, seed + 74, blossoms=['e8d0e6', 'f3d5f6'], count=13)
        if kind == 'plunge-basin':
            eddy(m, land)
        if kind == 'boulder-run':
            rush(m, land)
            return m
    glints(
        m, land, flow=True, avoid=(lambda x, z: x * x + z * z < 3.8) if kind == 'plunge-basin' else None
    )
    return m


def make(add):
    for i, (key, name, metres, text, tags, view) in enumerate(
        [
            (
                'high-falls',
                'High falls',
                4,
                'A high chute splits around a pinnacle and drops into a rocky bowl.',
                'waterfall large split curtain plunge gorge slate',
                (18, 21),
            ),
            (
                'stair-cascade',
                'Three-step cascade',
                3,
                'Three single-metre cascades spill over offset ledges.',
                'waterfall steps staircase cascade',
                (21, 26),
            ),
            (
                'boulder-run',
                'Boulder rapids',
                2,
                'Fast, broken water zigzags around a line of boulders.',
                'drop whitewater rapids rocks',
                (25, 31),
            ),
            (
                'plunge-basin',
                'Plunge pool',
                0,
                'A deep round pool with an eddy at its centre.',
                'eddy swimming hole pool basin whirlpool',
                (22, 36),
            ),
            (
                'oxbow-bend',
                'Long meander',
                0,
                'A winding river has cut away the outer bank of each bend.',
                'oxbow bend river switchback meander',
                (-21, 34),
            ),
        ]
    ):
        note = f'{text} 8 m square. Brook enters at −Z, {metres} m up. Exit at +Z, bank level.'
        if not metres:
            note = f'{text} 8 m square. Both ends of the brook meet level banks at ±Z.'
        moving = (
            'Falling spray and ripples on a four-second loop.'
            if key in FALLS
            else 'The surface current moves downstream.'
        )
        frozen = (
            'Ice hangs from the lip. The lower pool is frozen.'
            if key in FALLS
            else 'Cracked ice winds between snow-covered rocks.'
        )
        register(
            add,
            'Water features',
            key,
            name,
            'stream river brook water rapids alpine tile ' + tags,
            note,
            lambda s, k=key, n=i: river(k, 930 + n, s),
            view,
            [
                ('flow', 'Running water', moving),
                ('ice', 'Frozen', frozen),
                ('distant', 'Distant', 'A lighter moving current for the far bank.'),
            ],
            lods={'flow': 'distant'},
        )

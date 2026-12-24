"""The water surface, foam and ice shared by the shores and high streams.

Distance is positive inland. On a flat bank the waterline falls 14 cm
below the grass. The narrow brook profile is shared with Nature.
"""

from collections import defaultdict
from functools import lru_cache
from math import cos, sin, tau
from random import Random

import numpy as np
from mesh import V, X, Y, Z, tint, unit
from PIL import ImageDraw
from wildground import WATER, ramp

from landform import Land, fleck, wash


@lru_cache(maxsize=1)
def wave_strip():
    """Common brush marks for the edge of a lake, sampled in metres."""
    rng = np.random.default_rng(354)
    # Sample half of a 4 m edge at 128 samples per metre. Both detail
    # levels use the same strip even though their texture sizes differ.
    shape = (64, 257)
    bands = 0.8 * fleck(rng, shape, 17) + 0.6 * fleck(rng, shape, 4.3)
    return (bands - bands.mean(axis=1, keepdims=True)) / bands.std(axis=1, keepdims=True)


def lake_margin(x, z, tone, contrast):
    # Identical marks on both sides of a join, including rotated corners.
    # Blend into each tile's own brushwork without losing contrast.
    along = np.minimum(abs(x), abs(z))
    inset = 2 - np.maximum(abs(x), abs(z))
    strip = wave_strip()
    scale = (strip.shape[1] - 1) / 2
    row = np.minimum((inset * scale).astype(int), len(strip) - 1)
    marks = strip[row, (along * scale).astype(int)]
    t = ramp(inset, 0, 0.116 + 0.043 * np.cos(17 * along + 11 * inset))
    return (tone * t + contrast * marks * (1 - t)) / np.hypot(t, 1 - t)


class Basin(Land):
    lake_edges = False

    def water(self, x, z):
        return np.zeros_like(x + z) - 2

    def stage_height(self, x, z):
        return np.zeros_like(x + z)

    def bank(self, x, z):
        return np.zeros_like(x + z)

    def height(self, x, z):
        w = self.water(x, z)
        dry = ramp(w, -0.074, 0.174)
        return self.stage_height(x, z) + WATER * (1 - dry) + dry * self.bank(x, z)

    def shore(self, x, z, h, s, big, brush, grain):
        grass = self.grass(x, z, h, big, brush, grain)
        tone = 0.58 + 0.19 * big + 0.14 * brush + 0.051 * grain
        earth = wash('77918e', 'bed5d4', tone) if self.winter else wash('614e41', 'ac875e', tone)
        return wash(earth, grass, ramp(s, 0.03, 0.224))

    def colours(self, x, z, h, large, brush, grain):
        edge = self.border(x, z, 0.31)
        dist = self.water(x, z)
        coast = dist + edge * (0.014 * grain + 0.018 * brush)
        depth = dist + edge * (0.029 * brush + 0.063 * large)
        shoal = ramp(depth, -0.74, -0.017)
        eddy = (
            0.5
            + 0.23 * np.sin(4.3 * x + 1.17 * z + 1.33 * large)
            + 0.15 * large
            + 0.17 * brush
            + 0.061 * grain
        )
        # A river stays quiet at the narrow opening into a Nature brook.
        # On a lake keep the full texture right across the deep edges.
        ripple = edge
        if self.lake_edges:
            ripple = np.maximum(edge, ramp(dist, -0.29, -0.71))
            if self.kind == 'brook-mouth':
                ripple *= ramp(z, -2, -1.69)
        if self.winter:
            water = wash('6598b1', 'ceebeb', shoal)
            tone = 0.17 * brush + 0.27 * large
            if self.lake_edges:
                tone = lake_margin(x, z, tone, 0.345)
            pale = wash('5588a2', 'e1f6fa', 0.47 + tone)
            water = wash(water, pale, ripple * 0.49)
            ice = ramp(coast, -0.32, -0.01) * ramp(brush + 0.49 * large, -0.43, 1.32)
            water = wash(water, 'f6fffe', edge * ice)
        else:
            # Streaks pick up the colour of the shallows. The first narrow
            # contour agrees with the brook, with broken crests behind it.
            water = wash('237992', '57c6b6', shoal)
            if self.lake_edges:
                eddy = 0.5 + lake_margin(x, z, eddy - 0.5, 0.287)
            deep = wash('11516b', '31a89e', eddy)
            water = wash(water, deep, ripple * 0.83 * ramp(depth, -0.12, -1 if self.lake_edges else -1.3))
            water = wash(water, '82dec2', ramp(eddy, 0.59, 1.24) * ripple * 0.34)
            fringe = 0.081 + edge * (0.021 * np.sin(16 * x + 22 * z) + 0.012 * brush)
            foam = ramp(abs(coast + fringe), 0.042, 0.006)
            back = ramp(abs(coast + 0.23 + 0.038 * large + 0.027 * brush), 0.047, 0.018) * ramp(
                large + 0.41 * brush, -0.5, 0.42
            )
            water = wash(water, 'ddfff0', np.maximum(0.68 * foam, edge * back * 0.58))
        ground = self.shore(x, z, h, coast, large, brush, grain)
        return wash(water, ground, ramp(coast, -0.022, 0.048))

    def paint(self):
        image = super().paint()
        if not self.winter:
            return image
        # Fractures branch into shorter splinters and terminate before land.
        draw = ImageDraw.Draw(image)
        rng = Random(self.seed + 116)
        n = self.res

        def clear(a, b):
            if min(a, b) < 5 or max(a, b) > n - 6:
                return False
            return self.water((a / n - 0.5) * self.span, (b / n - 0.5) * self.span) < -0.16

        for _ in range(int(self.span * 8)):
            x, z = rng.randrange(n), rng.randrange(n)
            if not clear(x, z):
                continue
            angle = rng.random() * tau
            for i in range(rng.randrange(3, 9)):
                length = rng.uniform(0.015, 0.077) * n
                angle += rng.uniform(-0.91, 0.91)
                a, b = x + cos(angle) * length, z + sin(angle) * length
                if not clear(a, b):
                    break
                draw.line((x + 1, z, a + 1, b), '#85aebf', 1)
                draw.line((x, z, a, b), '#d4f5ff', 1 if i else 2)
                if i % 3 == 2:
                    d, e = a + length * 0.72 * cos(angle + 1.5), b + length * 0.72 * sin(angle + 1.5)
                    if clear(d, e):
                        draw.line((a, b, d, e), '#bce1ef', 1)
                x, z = a, b
        return image


def cycle(m, number, label, delta, hide, *, offset=0, period=4):
    """Start a glint partway through a stroke, tuck it into the water and
    wind back under the surface. The four staggered groups loop together."""
    phase = (number * 0.279 + offset) % 1
    t0 = (0.08 + phase * 0.78) * period
    short = period * 0.022
    start = delta * (1 - 2 * t0 / (period - 3 * short))
    keys = [
        (0, start),
        (t0, delta),
        (t0 + short, delta + hide),
        (t0 + 2 * short, hide - delta),
        (t0 + 3 * short, -delta),
        (period, start),
    ]
    track = [(i * period + t, *(p - start)) for i in range(round(4 / period)) for t, p in keys[:-1]]
    m.slide(len(m.faces), label, start, [*track, (4, 0, 0, 0)])
    return start


def glints(m, land, *, flow=False, avoid=None):
    if land.winter:
        return
    rng = Random(land.seed + 171)
    groups = defaultdict(list)
    density = 1.1 if land.far else 6 if land.span <= 4 else 2.7
    # Carry glints up to a lake joint. Leave room for the sideways stroke
    # and the full translation of the moving group.
    inset = 0.16 if land.lake_edges else 0.46
    for k in range(round(land.span**2 * density)):
        x, z = (rng.uniform(-land.half + inset, land.half - inset) for _ in range(2))
        if avoid and avoid(x, z):
            continue
        if land.water(x, z) > -0.269:
            continue
        y = land.stage_height(x, z)
        if any(abs(land.stage_height(x, z + t) - y) > 0.009 for t in (-0.21, 0.21)):
            continue
        if land.surface(x, z) > y + WATER + 0.01:
            continue
        groups[k % (2 if land.far else 4)].append(V(x, y + WATER + rng.uniform(0.005, 0.012), z))
    for g, points in sorted(groups.items()):
        direction = Z if flow else -Z
        dist = 0.137 if flow else 0.074
        start = cycle(
            m,
            g,
            'Current ' + str(g + 1) if flow else 'Catspaw ' + str(g + 1),
            dist * direction,
            -0.032 * Y,
        )
        for p in points:
            c = rng.choice(['a3f0e1', '5fcfc5', '8cdcd9', 'cefdf4', '4ba9b2', '69cbce'])
            d = unit((Z if flow else X) + rng.uniform(-0.18, 0.21) * (X if flow else Z))
            side = np.cross(Y, d)
            q = p + start
            length = rng.uniform(0.073, 0.276)
            if land.lake_edges:
                length = min(length, land.half - abs(p[0]) - 0.02)
            w = rng.uniform(0.008, 0.026)
            for i in range(2 if rng.random() < 0.42 else 1):
                b = q + side * (i * 0.048) - 0.042 * d * i
                r = length * (1 - 0.41 * i)
                mid = b + 0.8 * w * side
                m.face(
                    [b - d * r, mid + side * w, b + d * r * 0.88, mid - side * w],
                    [tint(c, 0.83), c, c, tint(c, 0.92)],
                    Y,
                )

"""Four-metre terrain modules, with Y=0 at the grass. Distance fields drive
both the cross sections and their paint. The outside collar of every port
uses the same profile so a quarter-turn is enough to connect any two tiles.
"""

import itertools
from dataclasses import dataclass
from functools import cached_property
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, V, X, Y, Z, blend, mix, rgb, tint
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter

from wildleaf import radial

SPAN = 4.0
HALF = SPAN / 2
WATER = -0.14
BED = -0.35
STEP = 0.1
RES = round(SPAN / STEP)
PIXEL = 96
BORDER = 18


def ramp(x, a=0, b=1):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@dataclass(frozen=True)
class Tile:
    kind: str
    seed: int
    trail: str = ''
    brook: str = ''
    rise: float = 0

    def level(self, z):
        if self.kind == 'brook-falls':
            return self.rise * (1 - ramp(z, -0.63, -0.23))
        return self.rise * (1 - ramp(z, -1.61, 1.61))

    def field(self, x, z, route, radius):
        """Signed distance to the bank or shoulder. Negative is inside."""
        if not route:
            return np.zeros_like(x) + 5.0
        rim = np.maximum(abs(x), abs(z))
        soft = ramp(rim, 1.92, 1.38)
        if route == 'turn':
            d = abs(np.hypot(x - HALF, z + HALF) - HALF)
        elif route == 'bend':
            d = abs(x - 0.679 * np.sin(pi * z * 0.76) * np.cos(z * pi * 0.25) ** 2)
        elif route == 'fork':
            d = abs(np.hypot(abs(x) - HALF, z + HALF) - HALF)
        elif route == 'merge':
            d = np.minimum(abs(x), abs(np.hypot(x + HALF, z - HALF) - HALF))
        elif route == 'cross':
            d = np.minimum(abs(x), abs(z))
        elif route == 'side':
            d = abs(z)
        elif route == 'head':
            d = np.minimum(np.hypot(x, np.minimum(0, z + 0.26)), np.hypot(0.83 * x, z + 0.36) - 0.32)
        elif route == 'pond':
            d = np.hypot(0.85 * x, z) - 0.47
        elif route == 'island':
            d = np.maximum(abs(x) - 0.81 * np.cos(pi / 4 * z) ** 2, 1.086 - np.hypot(x, 0.68 * z))
        elif route == 'pool':
            d = abs(x - 0.12 * np.cos(pi * z * 0.25) ** 2) - 0.54 * np.cos(pi * z * 0.25) ** 2
        elif route == 'straight':
            d = abs(x)
        else:
            raise ValueError(route)
        # Curves and splits finish on a straight, centred tangent.
        if route in ('turn', 'fork', 'merge', 'bend', 'pool', 'island'):
            # Only straighten the ends that actually carry this route.
            # A wide midstream island can run close to a third edge.
            edge = abs(x)
            if route in ('fork', 'turn', 'merge'):
                edge = np.minimum(edge, abs(z))
            d = d + ramp(rim, 1.58, 1.9) * ramp(d, 1.44, 1.04) * (edge - d)
        wobble = (
            0.062 * np.sin(5 * x + 2 * z + self.seed)
            + 0.04 * np.cos(9 * z - 6 * x)
            + 0.029 * np.sin(19 * x + 15 * z)
        )
        return d - radius + soft * wobble

    def water(self, x, z):
        return self.field(x, z, self.brook, 0.72)

    def path(self, x, z):
        return self.field(x, z, self.trail, 0.55)

    def height(self, x, z):
        # A shallow, worn crown on the trail. The wet portion of a crossing
        # takes precedence over the road. No random displacement at a joint.
        water, road = self.water(x, z), self.path(x, z)
        verge = ramp(water, -0.074, 0.174)
        soil = -0.023 * ramp(road, 0.084, -0.27)
        h = self.level(z) + WATER * (1 - verge) + soil * verge
        return h

    @cached_property
    def grid(self):
        x, z = np.meshgrid(*([np.linspace(-HALF, HALF, RES + 1)] * 2))
        return self.height(x, z)

    def surface(self, x, z):
        """Linear interpolation on the actual alternating terrain triangles."""
        u, v = (x + HALF) / STEP, (z + HALF) / STEP
        j, i = min(int(u), RES - 1), min(int(v), RES - 1)
        u, v = u - j, v - i
        h = self.grid[i : i + 2, j : j + 2]
        if (i + j) % 2:
            h = h[:, ::-1]
            u = 1 - u
        if v > u:
            return h[0, 0] * (1 - v) + h[1, 1] * u + h[1, 0] * (v - u)
        return h[0, 0] * (1 - u) + h[1, 1] * v + h[0, 1] * (u - v)


def ground_paint(tile, cover):
    """A few scales of mottled colour. Match the outermost texels when
    rotating a tile or continuing from its end in the other direction.
    """
    w = int(SPAN * PIXEL)
    axis = (np.arange(w) + 0.5) / PIXEL - HALF
    x, z = np.meshgrid(axis, axis)
    rng = np.random.default_rng(tile.seed)

    def noise(s):
        a = gaussian_filter(rng.normal(size=x.shape), s, mode='wrap')
        return np.clip(a / np.std(a), -2.0, 2.0)

    large = noise(23)
    brush = noise(4)
    grit = noise(0.53)
    edge = ramp(np.maximum(abs(x), abs(z)), 1.995, 1.64)
    fleck = (0.57 * large + 0.35 * brush + 0.14 * grit) * edge
    earth = tile.path(x, z)
    bank = tile.water(x, z)
    winter = cover in ('snowy', 'ice')
    if winter:
        grass = blend('d2dfee', 'fffef7', np.clip(0.74 + 0.21 * fleck, 0, 1)[..., None])
        road = blend('93a6bb', 'e6f1f6', np.clip(0.38 + 0.31 * fleck, 0, 1)[..., None])
    else:
        tintmap = np.clip(0.58 + 0.27 * fleck, 0, 1)[..., None]
        low, high = ('7b863c', 'b5b456') if cover != 'autumn' else ('8e6335', 'deb14e')
        grass = blend(low, high, tintmap)
        # Break the green into sage and yellow, with scattered tufts.
        grass = blend(grass, '577a46', (edge * 0.26 * ramp(large + 0.33 * brush, 0.17, 1.31))[..., None])
        if cover == 'burnt':
            ash = np.clip(0.36 + 0.31 * fleck + 0.24 * brush, 0, 1)[..., None]
            grass = blend('312c2a', '7e6a59', ash)
            grass = blend(grass, 'b2a198', ramp(large + brush * 0.42, 0.91, 2.3)[..., None] * 0.43)
        road = blend('915b39', 'e2b374', np.clip(0.72 + 0.28 * fleck, 0, 1)[..., None])
        if cover == 'stone':
            road = blend(road, '574d46', 0.65)
    if tile.trail:
        trace = abs(earth + 0.29)
        worn = ramp(trace, 0.17, 0.015)
        if cover != 'stone':
            road += worn[..., None] * [8, 7, 7]
        lip = 1 - ramp(earth + edge * 0.047 * grit, -0.084, 0.092)
        base = mix(grass, road, lip[..., None])
    else:
        base = grass
    if tile.brook:
        # Deep blue in the channel, then shallows, silt and a thin rush line.
        coast = bank + edge * (0.019 * grit + 0.024 * brush)
        shoal = ramp(bank + 0.053 * fleck, -0.74, -0.017)
        if winter:
            water = blend('6598b1', 'ceebeb', shoal[..., None])
            wet = blend('77918e', 'bed5d4', np.clip(0.7 + 0.24 * fleck, 0, 1)[..., None])
        else:
            water = blend('237992', '57c6b6', shoal[..., None])
            wet = blend('614e41', 'ac875e', np.clip(0.58 + 0.23 * fleck, 0, 1)[..., None])
        foam = ramp(abs(coast + 0.081), 0.042, 0.006)
        water = blend(water, 'c2f2e1', (foam * 0.68)[..., None])
        water += ((0.56 * large + 0.44 * brush) * edge)[..., None] * [4, 8, 8]
        edge_tone = blend(wet, base, ramp(coast, 0.03, 0.224)[..., None])
        base = mix(water, edge_tone, ramp(coast, -0.022, 0.048)[..., None])
    return Image.fromarray(np.clip(np.rint(base), 0, 255).astype('uint8'))


class Soil:
    def __init__(self, tile, cover):
        top = ground_paint(tile, cover)
        rng = Random(tile.seed)
        winter = cover in ('snowy', 'ice')
        d = ImageDraw.Draw(top)
        w = top.width
        for i in range(2600):
            x, z = rng.randrange(3, w - 3), rng.randrange(3, w - 3)
            c = np.array(top.getpixel((x, z)))
            b = c * rng.uniform(0.81, 1.2)
            if c[2] > c[0] * 1.35 and not winter:
                continue
            length = rng.uniform(0.46, 2.9)
            d.line((x, z, x + length * 0.55, z - length), tuple(np.clip(b, 0, 255).astype(int)))
        if cover == 'ice':
            for _ in range(14):
                x, z = rng.randrange(12, w - 12), rng.randrange(12, w - 12)
                if tile.water(x / PIXEL - HALF, z / PIXEL - HALF) > -0.25:
                    continue
                a = rng.random() * tau
                for j in range(4):
                    a += rng.uniform(-0.65, 0.65)
                    q = x + rng.uniform(7, 19) * cos(a)
                    v = z + rng.uniform(7, 22) * sin(a)
                    if tile.water(q / PIXEL - HALF, v / PIXEL - HALF) > -0.03:
                        break
                    d.line((x, z, q, v), '#d7f3fa', 1)
                    if j == 2:
                        d.line((x, z, x + sin(a) * 7, z - cos(a) * 7), '#bee1ef', 1)
                    x, z = q, v
        self.top = top

    def image(self):
        a = np.pad(np.array(self.top), ((BORDER, BORDER), (BORDER, BORDER), (0, 0)), mode='edge')
        # Reserve an exact white swatch for the untextured geometry. Palette
        # reduction alone often merges this small region with yellow grasses.
        pixels = Image.fromarray(a).quantize(192, dither=Image.Dither.NONE)
        pixels.putpalette(pixels.getpalette()[:576] + [255, 255, 255])
        pixels.paste(192, (0, 0, 12, 12))
        return pixels


def terrain(tile, cover):
    m = Mesh(rough=0.74 if tile.brook else 0.92, paint=Soil(tile, cover))
    side = np.linspace(-HALF, HALF, RES + 1)
    x, z = np.meshgrid(side, side)
    h = tile.grid
    nodes = np.stack([x, h, z], axis=2)
    uv = np.stack([x, z], axis=2) * PIXEL + SPAN * PIXEL / 2 + BORDER
    # Remove the dense grid inside level patches. Keep one full sample
    # around a change of grade for lighting and every edge sample for mating
    # with other tiles. The fan retains the original UV projection.
    flat = maximum_filter(h, size=3) == minimum_filter(h, size=3)
    usable = flat[:-1, :-1] & flat[1:, :-1] & flat[:-1, 1:] & flat[1:, 1:]
    done = np.zeros_like(usable)
    for i in range(RES):
        for j in range(RES):
            if done[i, j]:
                continue
            if usable[i, j]:
                x1, z1 = j, i + 1
                while x1 < RES and usable[i, x1] and not done[i, x1]:
                    x1 += 1
                while z1 < RES and usable[z1, j:x1].all() and not done[z1, j:x1].any():
                    z1 += 1
                if (x1 - j) * (z1 - i) > (x1 - j) + (z1 - i):
                    done[i:z1, j:x1] = True
                    rim = (
                        [(k, j) for k in range(i, z1)]
                        + [(z1, k) for k in range(j, x1)]
                        + [(k, x1) for k in range(z1, i, -1)]
                        + [(i, k) for k in range(x1, j, -1)]
                    )
                    centre = (nodes[i, j] + nodes[z1, x1]) * 0.5
                    middle = (uv[i, j] + uv[z1, x1]) * 0.5
                    for k, a in enumerate(rim):
                        b = rim[k - 1]
                        m.face(
                            [nodes[b], nodes[a], centre],
                            'ffffff',
                            Y,
                            uv=[uv[b], uv[a], middle],
                            smooth='ground',
                        )
                    continue
            indices = ([i, i + 1, i + 1, i], [j, j, j + 1, j + 1])
            if (i + j) % 2:
                indices = tuple(np.roll(a, 1) for a in indices)
            ps, us = nodes[indices], uv[indices]
            m.face(ps, 'ffffff', Y, uv=us, smooth='ground')
    # The cut edge is below all neighbouring tops. Match the soil profile
    # on each side of a rise. No skirt protrudes through an adjacent tile.
    for row, normal in [(nodes[0], -Z), (nodes[-1], Z), (nodes[:, 0], -X), (nodes[:, -1], X)]:
        for a, b in itertools.pairwise(row):
            bottom = [V(x, BED, z) for x, y, z in (a, b)]
            rims = [a - 0.057 * Y, b - 0.057 * Y]
            c = 'bec8d3' if cover in ('snowy', 'ice') else '7c743e'
            if cover == 'burnt':
                c = '473a32'
            if a[1] < tile.level(a[2]) - 0.074 or b[1] < tile.level(b[2]) - 0.074:
                c = '438094' if cover != 'ice' else '99c1d5'
            elif tile.path(a[0], a[2]) < 0:
                c = 'b39166' if cover != 'snowy' else 'a3b7c3'
            m.face([a, b, rims[1], rims[0]], [c, c, tint(c, 0.78), tint(c, 0.78)], normal)
            upper = rims
            if tile.rise:
                # A rise stands on the same foot as its lower neighbour.
                # Let the exposed bank read as strata below the turf.
                ledge = [p - Y * 0.104 for p in rims]
                m.face([*rims, ledge[1], ledge[0]], ['976841', '976841', '7b5135', '7b5135'], normal)
                upper = ledge
            m.face([*upper, bottom[1], bottom[0]], ['976841', '976841', '604434', '604434'], normal)
    for z0, z1 in itertools.pairwise(side):
        m.face([V(x, BED, z) for x, z in [(-2, z0), (2, z0), (2, z1), (-2, z1)]], '6c4a37', -Y)
    return m


def cobble(m, at, width, depth, height, rng, palette, n=7):
    """A small irregular stone with a sloping bevel and flat foot."""
    c = rgb(rng.choice(palette))
    footprint = [
        radial(tau * (i + rng.uniform(-0.16, 0.16)) / n) * V(width, 0, depth) * rng.uniform(0.83, 1.06)
        for i in range(n)
    ]
    shift = V(width * 0.041, 0, -depth * 0.074)
    low = [at + q - Y * height * 0.31 for q in footprint]
    mid = [at + q + Y * height * 0.41 for q in footprint]
    cap = rng.uniform(0.55, 0.77)
    top = [at + q * cap + shift + height * Y for q in footprint]
    for j in range(n):
        m.face([low[j], low[j - 1], mid[j - 1], mid[j]], tint(c, 0.73))
        m.face([mid[j], mid[j - 1], top[j - 1], top[j]], tint(c, 0.95 + rng.uniform(-0.09, 0.12)))
        m.face([low[j], low[j - 1], at - Y * height * 0.31], tint(c, 0.57), -Y)
        m.face([top[j], top[j - 1], at + shift + height * Y], tint(c, 1.16), Y)


def sprig(m, at, size, rng, winter=False, dry=False):
    palette = ['8f7549', 'b18e51', 'bd9f52'] if winter or dry else ['537634', '6d8530', '9aa63b', '849539']
    for i in range(rng.randint(4, 8)):
        d = radial(i * 2.4)
        side = V(-d[2], 0, d[0])
        p = at + d * size * 0.14
        q = p + (d * rng.uniform(0.39, 0.74) + Y * rng.uniform(0.31, 1.16)) * size
        mid = mix(p, q, 0.58) + Y * 0.111 * size
        w = side * size * 0.11
        leaf = rng.choice(palette)
        m.face(
            [p - w * 0.34, mid - w, q, mid + w, p + w * 0.34],
            [tint(leaf, 0.65), leaf, tint(leaf, 1.3), leaf, tint(leaf, 0.78)],
            Y,
        )
        m.face(
            [p + w * 0.34, mid + w, q, mid - w, p - w * 0.34],
            [tint(leaf, 0.65), leaf, tint(leaf, 1.2), leaf, tint(leaf, 0.78)],
            -Y,
        )


def fringe(m, tile, cover, rng):
    winter = cover in ('snowy', 'ice')
    for i in range(185):
        x, z = rng.uniform(-1.87, 1.87), rng.uniform(-1.87, 1.87)
        path, water = tile.path(x, z), tile.water(x, z)
        if tile.kind == 'brook-falls' and -0.93 < z < 0.28:
            continue
        if path < 0.093 or water < 0.084:
            continue
        if not winter and (min(path, water) < 0.47 or i % 4 == 0):
            sprig(m, V(x, tile.surface(x, z) - 0.012, z), rng.uniform(0.046, 0.148), rng, dry=cover == 'autumn')
        elif winter and i % 8 == 0:
            sprig(m, V(x, tile.surface(x, z) - 0.024, z), rng.uniform(0.059, 0.107), rng, True)

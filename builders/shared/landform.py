"""Paint and triangulate a patch of land in local X,Z.

4 m and 8 m squares share the Nature grid. All outward edges are sampled
at 10 cm intervals, including the lighter versions. Inside the boundary
a scattered grid keeps the silhouettes from following the tessellation.
"""

import itertools
from functools import cached_property, lru_cache
from math import cos, sin
from random import Random

import numpy as np
from mesh import Mesh, V, X, Y, Z, mix, rgb, tint
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.spatial import Delaunay
from wildground import BED, ramp
from wildleaf import radial

# Top texture surrounded by a band of repeated border texels. A second
# swatch carries the mineral veins on vertical cliffs. (6,6) stays white.
BORDER = 20
STONE = 256
SHADES = {
    'summer': ('7b863c', 'b5b456', '507648', 'e1bd62'),
    'autumn': ('8e6335', 'deb14e', '8c4830', 'f6d079'),
    'snowy': ('d2dfee', 'fffef7', '9dbbd6', 'fffffa'),
}


def bulb(x, z, a, b, rx, rz, yaw=0):
    u, v = x - a, z - b
    return np.exp(
        -(((u * cos(yaw) + v * sin(yaw)) / rx) ** 2 + ((v * cos(yaw) - u * sin(yaw)) / rz) ** 2)
    )


def wash(a, b, t):
    if isinstance(a, str):
        a = rgb(a)
    if isinstance(b, str):
        b = rgb(b)
    return mix(a, b, np.clip(t, 0, 1)[..., None])


def fleck(rng, size, blur):
    f = gaussian_filter(rng.normal(size=size), blur, mode='wrap')
    return f / max(0.00001, f.std())


@lru_cache(maxsize=1)
def strata():
    """Mid-grey brush strokes over dark lines of sediment, drawn at a slant."""
    rng = Random(801)
    im = Image.new('L', (STONE, STONE), 226)
    d = ImageDraw.Draw(im)
    for i in range(590):
        x, y = rng.randint(-51, STONE), rng.randint(-9, STONE)
        w = rng.uniform(5, 83)
        h = rng.uniform(0.6, 6.8) if i < 320 else rng.uniform(0.5, 1.9)
        dye = rng.choice([204, 215, 219, 229, 239, 242, 249])
        d.polygon(
            [(x, y), (x + w * 0.24, y - h), (x + w, y - 0.12 * w), (x + w * 0.54, y - 0.065 * w + h)], dye
        )
    for i in range(9):
        x, y = rng.randrange(-33, 194), rng.randrange(19, 251)
        line = [(x, y)]
        for q in range(rng.randint(3, 6)):
            x += rng.randrange(6, 21)
            y += rng.randrange(-6, 4)
            line.append((x, y))
        d.line([(a, b + 1) for a, b in line], 246, 2)
        d.line(line, 162, 1)
    return im.convert('RGB')


class Paint:
    def __init__(self, land):
        self.width = land.res
        self.top = land.paint()

    def image(self):
        w = self.width + BORDER * 2
        im = Image.new('RGB', (w + STONE, w), '#ffffff')
        edge = np.pad(np.array(self.top), ((BORDER, BORDER), (BORDER, BORDER), (0, 0)), mode='edge')
        im.paste(Image.fromarray(edge))
        im.paste(strata(), (w, 0))
        # Reserve an exact white texel and a margin for mipmaps.
        quant = im.quantize(235, dither=Image.Dither.NONE)
        quant.putpalette(quant.getpalette()[: 235 * 3] + [255, 255, 255])
        quant.paste(235, (0, 0, 14, 14))
        return quant


class Land:
    def __init__(self, kind, seed, stage='summer', span=4, far=False):
        self.kind, self.seed, self.stage, self.span, self.far = kind, seed, stage, span, far
        self.half = span / 2
        self.winter = stage in ('snowy', 'ice')
        self.season = 'snowy' if self.winter else 'autumn' if stage == 'autumn' else 'summer'
        self.res = (224 if far else 416) if span == 4 else (320 if far else 608)

    def border(self, x, z, reach=0.48):
        return ramp(self.half - np.maximum(abs(x), abs(z)), 0, reach)

    def height(self, x, z):
        return np.zeros_like(x + z)

    def cloud(self):
        """Return plan coordinates. Vary only the interior when simplifying."""
        h = self.half
        t = np.arange(-round(10 * h), round(10 * h) + 1) / 10
        ring = [(u, v) for a in t for u, v in ((a, -h), (a, h))]
        ring += [(u, v) for a in t[1:-1] for u, v in ((-h, a), (h, a))]
        n = round(self.span / (0.31 if self.far else 0.159))
        middle = np.linspace(-h, h, n + 1)[1:-1]
        xy = np.array(np.meshgrid(middle, middle)).reshape(2, -1).T
        rng = np.random.default_rng(self.seed)
        xy += rng.uniform(-0.23, 0.23, xy.shape) * self.span / n
        return np.vstack([ring, xy])

    @cached_property
    def plan(self):
        return Delaunay(self.cloud())

    @cached_property
    def vertices(self):
        x, z = self.plan.points.T
        return np.column_stack([x, self.height(x, z), z])

    def surface(self, x, z):
        """Exact elevation on the exported triangle under a foot or a root."""
        i = int(self.plan.find_simplex([x, z], tol=1e-7))
        if i < 0:
            raise ValueError((self.kind, x, z))
        b = self.plan.transform[i]
        u, v = b[:2] @ ([x, z] - b[2])
        return float(self.vertices[self.plan.simplices[i], 1] @ V(u, v, 1 - u - v))

    def point(self, x, z, d=0):
        return V(x, self.surface(x, z) + d, z)

    def colours(self, x, z, h, large, brush, grain):
        return self.grass(x, z, h, large, brush, grain)

    def grass(self, x, z, h, large, brush, grain):
        a, b, shade, light = SHADES[self.season]
        mask = self.border(x, z)
        # Paint broad patches of growth and break the edge with dry strokes.
        slope = np.hypot(*np.gradient(h, self.span / self.res))
        p = 0.57 * large + 0.29 * brush + 0.14 * grain
        t = (0.74 if self.winter else 0.58) + mask * (0.24 * p + 0.087 * np.tanh(h) - 0.18 * slope)
        grass = wash(a, b, t)
        cool = ramp(0.81 * large - 0.49 * brush - 0.9 * slope, -0.12, -1.64)
        sun = ramp(large + 0.49 * brush + 0.35 * grain, 0.94, 2.48)
        grass = wash(grass, shade, mask * cool * (0.35 if self.winter else 0.45))
        return wash(grass, light, mask * sun * 0.29)

    def paint(self):
        axis = ((np.arange(self.res) + 0.5) / self.res - 0.5) * self.span
        x, z = np.meshgrid(axis, axis)
        rng = np.random.default_rng(self.seed + 220)
        big = fleck(rng, x.shape, self.res * 0.058)
        small = fleck(rng, x.shape, (3.6, 5.3))
        grain = fleck(rng, x.shape, 0.58)
        h = self.height(x, z)
        colour = self.colours(x, z, h, big, small, grain)
        im = Image.fromarray(np.clip(colour + 0.5, 0, 255).astype('uint8'))
        d = ImageDraw.Draw(im)
        rng = Random(self.seed)
        for _ in range(self.res**2 // 53):
            i, j = rng.randrange(6, self.res - 7), rng.randrange(7, self.res - 6)
            length = rng.uniform(1.1, 5.3)
            hue = tuple(
                np.clip(np.array(im.getpixel((i, j))) * rng.uniform(0.84, 1.14), 0, 255).astype(int)
            )
            if h[j, i] < -0.112:
                d.line((i, j, i + length, j - 0.4), hue)
            else:
                d.line((i, j, i + length * 0.56, j - length * 0.8), hue)
        return im

    def mesh(self):
        m = Mesh(rough=0.86, paint=Paint(self), ao=0.32 if not self.far else 0)
        xy = self.plan.points
        pts = self.vertices
        uv = (xy + self.half) * self.res / self.span + BORDER
        for tri in self.plan.simplices:
            m.face(pts[tri], 'ffffff', Y, uv=uv[tri], smooth='ground')
        # A cutaway with a thin living layer above stone and dark topsoil.
        # The bottom follows the complete perimeter, including the corners.
        for axis, sign, n in ((0, -1, -X), (1, 1, Z), (0, 1, X), (1, -1, -Z)):
            side = pts[xy[:, axis] == self.half * sign]
            side = side[np.argsort(side[:, 2 * (1 - axis)])]
            for a, b in itertools.pairwise(side):
                wet = min(a[1], b[1]) < -0.08
                rim = (
                    ('8ab2b6' if self.winter else '438094')
                    if wet
                    else ('c7d6e4' if self.winter else 'a37739' if self.season == 'autumn' else '81823c')
                )
                top = np.array([a, b])
                foot = top.copy()
                foot[:, 1] = BED
                middle = top - 0.056 * Y
                m.face([a, b, middle[1], middle[0]], [rim, rim, tint(rim, 0.76), tint(rim, 0.76)], n)
                depth = ramp(middle[:, 1], 0.37, 1.98)
                top_ink = wash('976841', '78554b', depth)
                sole = wash('604434', '534049', depth)
                m.face([*middle, foot[1], foot[0]], [*top_ink, *sole[::-1]], n)
                m.face([*foot, V(0, BED, 0)], '634432', -Y)
        return m


def fan(m, point, size, rng, tones, wind=0.2, blades=6):
    """Fold short grass blades around a common root, with a broken outline."""
    for j in range(blades):
        d = radial(j * 2.4 + rng.uniform(-0.4, 0.4))
        side = V(-d[2], 0, d[0])
        base = point + size * (d * 0.083 - Y * 0.056)
        tall = size * rng.uniform(0.62, 1.08)
        middle = base + (d * 0.27 + Y * 0.57 + X * wind * 0.31) * tall
        tip = base + (d * 0.7 + Y * rng.uniform(0.54, 1.06) + X * wind) * tall
        w = size * rng.uniform(0.065, 0.123) * side
        c = rng.choice(tones)
        for sign in (-1, 1):
            m.face(
                [base, middle - w, tip, middle + w],
                [tint(c, 0.47), tint(c, 0.94), tint(c, 1.32), c],
                d * sign + Y * (0.23 * sign),
            )


def register(add, section, slug, name, tags, description, build, view, choices, *, lods=None):
    """One entry per shape. Share the same placement directions across states."""
    variants = []
    for sid, label, note in choices:
        text = note + ' ' + description
        if not variants:
            variants.append((sid, label, text))
        else:
            variants.append((sid, label, text, lambda s=sid: build(s)))
    state, label, detail = variants[0]
    add(
        slug,
        name,
        'Terrain',
        'nature environment landscape terrain ' + tags,
        detail,
        lambda: build(state),
        view,
        base=(state, label),
        states=variants[1:],
        summary=description,
        section=section,
        lods=lods or {},
    )

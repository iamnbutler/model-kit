"""Paint a whole sky onto a dome 288 m across the eye, finest ahead and above the horizon where it is seen most."""

from io import BytesIO

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

from vistamath import aim, neutral, step
from vistarelief import glb

LOW = -14.  # The picture ends here. Below it the dome carries the last row down.
RADIUS = 288.


def spacing(density, low, high, n):
    """Edges of n texels spread to match a wanted density, and the map from angle to texture coordinate."""
    a = np.linspace(low, high, 20_001)
    d = density(a)
    total = np.concatenate([[0], np.cumsum(0.5 * (d[1:] + d[:-1]) * (a[1] - a[0]))])
    return np.interp(np.linspace(0, total[-1], n + 1), total, a), lambda x: np.interp(x, a, total / total[-1])


class Dome:
    def __init__(self, width=6144, height=1792):
        self.w, self.h = width, height
        across, self.u = spacing(lambda a: 0.40 + 0.60 * step(118, 34, np.abs(a)), -180., 180., width)
        upward, self.v = spacing(lambda e: 0.30 + 0.70 * np.where(e < 0, step(-9, 0, e), step(66, 38, e)), LOW, 90., height)
        self.edges = across, upward
        self.az, self.wide = 0.5 * (across[1:] + across[:-1]), np.diff(across)
        self.el, self.tall = (0.5 * (upward[1:] + upward[:-1]))[::-1], np.diff(upward)[::-1]

    def paint(self, colour, samples=2, rows=128):
        """`colour` takes view directions and the angle each pixel covers. Returns linear light."""
        offsets = [(-0.25, -0.25), (0.25, 0.25), (-0.25, 0.25), (0.25, -0.25)][:samples] if samples > 1 else [(0, 0)]
        out = []
        for start in range(0, self.h, rows):
            part, total = slice(start, start + rows), 0
            pixels = np.radians(np.maximum(self.wide[None], self.tall[part][:, None])).astype('f')
            for dx, dy in offsets:
                a, e = np.radians(self.az + dx * self.wide)[None], np.radians(self.el + dy * self.tall)[part][:, None]
                d = np.stack(np.broadcast_arrays(np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)), -1).astype('f')
                total = total + colour(d, pixels)
            out.append(total / len(offsets))
        return np.concatenate(out)

    def add_stars(self, light, points, power, tint, size=0.034):
        """Round points of light. `size` is in degrees and `power` is the peak. Where the picture is too coarse for
        a star, spread the same light over a wider, softer dot.
        """
        az, el = np.degrees(np.arctan2(points[:, 0], points[:, 1])), np.degrees(np.arcsin(points[:, 2]))
        size = np.broadcast_to(size, len(points))
        col = np.clip(np.searchsorted(self.edges[0], az) - 1, 0, self.w - 1)
        row = self.h - 1 - np.clip(np.searchsorted(self.edges[1], el) - 1, 0, self.h - 1)
        for i, j, a, e, p, t, s in zip(col, row, az, el, power, tint, size):
            narrow, wide = max(np.cos(np.radians(e)), 0.02), max(s, 0.62 * self.tall[j])
            p, s = p * (s / wide)**2, wide
            across, down = int(np.ceil(3 * s / narrow / self.wide[i])), int(np.ceil(3 * s / self.tall[j]))
            rows, cols = np.arange(max(0, j - down), min(self.h, j + down + 1)), (i + np.arange(-across, across + 1)) % self.w
            da = ((self.az[cols] - a + 180) % 360 - 180) * narrow
            light[np.ix_(rows, cols)] += (p * np.exp(-(da[None]**2 + (self.el[rows][:, None] - e)**2) / (2 * s * s)))[..., None] * t

    def ground(self, light, colour):
        """Settle to a plain colour below the horizon, so the sky also works above water or bare ground."""
        return light + (np.asarray(colour) - light) * step(-1.2, -10.2, self.el)[:, None, None]

    def view(self, light, dirs):
        """Look at the picture through a camera, for previews."""
        x = self.u(np.degrees(np.arctan2(dirs[..., 0], dirs[..., 1]))) * self.w - 0.5
        y = (1 - self.v(np.degrees(np.arcsin(np.clip(dirs[..., 2], -1, 1))))) * self.h - 0.5
        i, j = np.floor(x).astype(int), np.clip(np.floor(y).astype(int), 0, self.h - 2)
        u, v = (x - i)[..., None], np.clip(y - j, 0, 1)[..., None]
        at = lambda dj, di: light[j + dj, (i + di) % self.w]
        return (at(0, 0) * (1 - u) + at(0, 1) * u) * (1 - v) + (at(1, 0) * (1 - u) + at(1, 1) * u) * v

    def glb(self, light, key, quality=92):
        rng = np.random.default_rng(3)
        shown = neutral(light)
        shown = shown + (rng.random(shown.shape, dtype='f') + rng.random(shown.shape, dtype='f') - 1) / 255  # Hide banding.
        image = Image.fromarray(np.uint8(np.clip(shown * 255 + 0.5, 0, 255)))

        if key in ('lb-starry-sky', 'lb-aurora-sky'):
            # Use the same compressed colours on both sides of the join.
            stream = BytesIO()
            image.save(stream, 'JPEG', quality=quality, subsampling=0, optimize=True)
            image = stream.getvalue()
        return self.wrap(image, key, quality)

    def zenith(self, jpeg, width=1152):
        """Give the stars over the viewer the same texel scale in every direction.

        A polar fan sharing the horizon map stretches stars into long radial streaks under
        mip filtering. Map the upper 47 degrees onto a disc with three degrees of bleed.
        """
        xy = ((np.arange(width) + 0.5) / width - 0.5) * 100
        x, z = np.meshgrid(xy, xy)
        u = self.u(np.degrees(np.arctan2(x, -z)))
        v = 1 - self.v(90 - np.hypot(x, z))
        sample = np.stack([np.maximum(0, v * self.h - 0.5), u * self.w - 0.5])
        colour = np.asarray(Image.open(BytesIO(jpeg)))
        return Image.fromarray(np.stack([map_coordinates(c, sample, order=1, mode='grid-wrap')
                                         for c in colour.transpose(2, 0, 1)], -1))

    def wrap(self, image, key, quality=92):
        across = np.interp(np.linspace(0, 1, 121), np.linspace(0, 1, self.w + 1), self.edges[0])
        az = np.unique(np.round(np.concatenate([across, np.linspace(-180, 180, 73)]), 6))
        el = np.concatenate([[90], np.linspace(84, 48, 7), np.linspace(43, 0, 14), [-3, -6, -10, LOW, -40, -90]])
        a, e = np.meshgrid(np.radians(az), np.radians(el))
        points = RADIUS * np.stack([np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)], -1)
        uv = np.stack(np.broadcast_arrays(self.u(az)[None], 1 - self.v(np.maximum(el, LOW + 0.12))[:, None]), -1).copy()
        uv[0, :-1, 0] = 0.5 * (uv[0, 1:, 0] + uv[0, :-1, 0])
        n = len(az)
        k = (np.arange(len(el) - 1)[:, None] * n + np.arange(n - 1)).ravel()
        # Each pole is a fan, so leave out the triangles that would collapse there.
        faces = np.concatenate([np.stack([k, k + n, k + n + 1], -1)[:-(n - 1)], np.stack([k, k + n + 1, k + 1], -1)[n - 1:]])
        p = points.reshape(-1, 3)
        texels = uv.reshape(-1, 2)
        if isinstance(image, bytes):
            cap = (el[faces // n] >= 43).all(axis=1)
            radius = (90 - el[:, None]) / 100
            disk = np.stack([0.5 + radius * np.sin(a), 0.5 - radius * np.cos(a)], -1)
            return glb([('Sky', p, texels, faces[~cap], image, quality),
                        ('Zenith', p, disk.reshape(-1, 2), faces[cap], self.zenith(image), quality)], key)
        return glb([('Sky', p, texels, faces, image, quality)], key)


def ramp(up, stops):
    """Colour by the sine of the elevation, eased between (height, colour) stops."""
    heights, colours = zip(*stops)
    up = np.clip(up, 0, 1)
    out = np.zeros(up.shape + (3,)) + np.asarray(colours[0], dtype=float)
    for low, high, colour in zip(heights, heights[1:], colours[1:]):
        out = out + (np.asarray(colour) - out) * step(low, high, up)[..., None]
    return out


def apart(d, at):
    """Degrees between each direction and a point in the sky."""
    return np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(d - aim(*at), axis=-1) / 2, 0, 1)))


def star_field(n, seed=4, lowest=0.02, band=None):
    """Directions, brightness and tint of stars, a few bright and most of them faint. `band` is the pole of a denser belt."""
    rng = np.random.default_rng(seed)
    z = rng.uniform(lowest, 1, n * 3)
    a = rng.uniform(0, 2 * np.pi, n * 3)
    p = np.stack([np.sqrt(1 - z * z) * np.sin(a), np.sqrt(1 - z * z) * np.cos(a), z], -1)
    keep = np.full(len(p), 1 / 3.) if band is None else 0.16 + 0.84 * np.exp(-((p @ aim(*band)) / 0.22)**2)
    p = p[rng.random(len(p)) < keep][:n]
    tints = np.array([[1, 0.86, 0.70], [0.80, 0.89, 1.], [1, 0.97, 0.92], [0.72, 0.84, 1.]])
    return p, 0.10 + 1.3 * rng.random(len(p))**7, tints[rng.integers(0, 4, len(p))]

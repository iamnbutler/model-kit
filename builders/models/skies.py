"""Skies for any backdrop landscape. Centre one on the camera, facing −Z.

Export with python3 builders/export.py lb-fair-sky -o _work/fair. The clouds are volumes lit by random walks.
See vistaclouds.py to grow a new field.
"""

from functools import lru_cache, partial
from math import radians, tan

import numpy as np
from scipy.ndimage import gaussian_filter

from vistaclouds import WRAP, Cloud, cumulus, curtains, tinted
from vistamath import aim, bearing, noise, step, swing
from vistasky import Dome, apart, ramp, star_field


@lru_cache(1)
def weather():
    return gaussian_filter(cumulus(), 0.6, mode=WRAP)


class Drift:
    """The saved cumulus seen from one spot in its field. Directions turn by `yaw`, the light turns with them."""

    def __init__(self, sun, yaw, x, y, scale=1., **shape):
        self.cloud = Cloud(weather(), 16. * scale, (sun[0] + yaw, sun[1]), ext=0.055 / scale)
        self.yaw, self.eye, self.shape = yaw, (x * scale, y * scale, 6.), shape
        if scale != 1:
            self.shape = {**{k: scale * v for k, v in dict(detail=130., warp=40., warplen=260., bend=350., bendlen=5200., coverlen=6500., near=7000., far=19_000.).items()}, **shape}

    def __call__(self, d, pixels, stop=1e9):
        return self.cloud.look(swing(d, self.yaw), self.eye, pixels, stop=stop, **self.shape)


def over(behind, seen, light, sky, ground, haze):
    """Set clouds into the sky. Distance fades them towards the colour behind."""
    alpha, clear = seen[..., :1], np.exp(-seen[..., 1:2] * np.asarray(haze))
    return tinted(seen, light, sky, ground) * clear + behind * (1 - clear * alpha)


def fair_sky(d, pixels, clouds=lru_cache(1)(lambda: Drift((-70, 36), 187., 2689.0537, 2270.3792, cover=0.75, bias=0.02))):
    """Trade-wind blue: turquoise low down, cream at the horizon."""
    t = np.clip(d[..., 2:] / 0.62, 0, 1)
    low, high = (1 - t)**3.2, 1 - (1 - t)**0.9
    blue = np.array((0.74, 0.90, 0.97)) * low + (1 - low) * (np.array((0.20, 0.52, 0.88)) * (1 - high) + np.array((0.045, 0.235, 0.66)) * high)
    blue = blue + np.array((1., 0.86, 0.62)) * 0.12 * np.exp(-5 * (1 - (d @ aim(-70, 36))[..., None]))
    return over(blue, clouds()(d, pixels), np.array((1.70, 1.50, 1.19)) * np.pi, (0.235, 0.40, 0.755), (0.13, 0.16, 0.17), (3.0e-5, 3.7e-5, 4.7e-5))


def afterglow(d, sun):
    """Amber where the sun went down, mauve opposite, deep blue overhead."""
    t = np.clip(d[..., 2:] / 0.60, 0, 1)**0.68
    flat = np.maximum(np.hypot(d[..., :1], d[..., 1:2]), 1e-4)
    warm = np.clip(0.5 + 0.5 * (d[..., :1] * np.sin(radians(sun[0])) + d[..., 1:2] * np.cos(radians(sun[0]))) / flat, 0, 1)**1.3
    low = np.array((0.78, 0.50, 0.52)) * (1 - warm) + np.array((1.08, 0.66, 0.40)) * warm
    middle = np.array((0.40, 0.36, 0.60)) * (1 - warm) + np.array((0.72, 0.46, 0.52)) * warm
    c = np.where(t < 0.42, low + (middle - low) * t / 0.42, middle + (np.array((0.075, 0.150, 0.42)) - middle) * (t - 0.42) / 0.58)
    glow = np.exp(-14 * (1 - (d @ aim(*sun))[..., None])) * np.exp(-5 * np.clip(d[..., 2:], 0, 1))
    return c + np.array((1.1, 0.55, 0.25)) * 0.30 * glow


def evening_sky(d, pixels, clouds=lru_cache(1)(lambda: Drift((-62, 5), 142., 6179.6617, 3140.9184, cover=1., bias=-0.08))):
    seen = clouds()(d, pixels)
    c = over(afterglow(d, (-62, 5)), seen, np.array((1.75, 0.86, 0.46)) * np.pi, (0.34, 0.34, 0.62), (0.20, 0.14, 0.20), (2.2e-5, 2.8e-5, 3.6e-5))
    return np.concatenate([c, seen[..., :1]], -1)


# Turn, distance, sway, length, phase, width, lower edge, height of the rays, brightness and seed, in kilometres and radians.
SHEETS = [(0.50, 215, 62, 300, 0.6, 5.0, 103, 34, 1.15, 11), (0.05, 330, 96, 380, 2.6, 6.0, 105, 40, 1.15, 23), (-0.45, 520, 110, 520, 4.2, 7.0, 107, 38, 1.0, 37),
          (0.85, 700, 130, 700, 0.9, 8.5, 108, 36, 0.8, 83), (0.55, -170, 80, 420, 1.1, 7.0, 107, 32, 0.45, 51), (1.70, 420, 90, 520, 5.1, 8.0, 107, 34, 0.45, 67)]


def aurora_sky(d, pixels):
    up = d[..., 2]
    c = ramp(up, [(0, (0.052, 0.098, 0.165)), (0.14, (0.026, 0.056, 0.122)), (0.42, (0.012, 0.028, 0.086)), (0.95, (0.006, 0.014, 0.052))])
    green, violet, haze = np.moveaxis(curtains(d, SHEETS), -1, 0)[..., None] * 0.0165
    fade = step(0.015, 0.11, up)[..., None]
    light = green * np.array((0.10, 1.00, 0.50)) + green**2 * np.array((0.22, 0.24, 0.12)) + violet * np.array((0.60, 0.26, 1.10)) + haze * np.array((0.02, 0.26, 0.17))
    c = c + light * fade + np.array((0.004, 0.030, 0.022)) * np.exp(-np.clip(up, 0, 1) * 5)[..., None]
    return np.concatenate([c, np.clip(1.4 * (green + 0.6 * violet) * fade, 0, 0.8)], -1)


def through(a, b):
    """The pole of the great circle through two points of the sky."""
    x, y, z = np.cross(aim(*a), aim(*b)) / np.linalg.norm(np.cross(aim(*a), aim(*b)))
    return bearing(x, y), np.degrees(np.arcsin(z))


GALAXY = through((21, 3), (-17, 48))  # The Milky Way rises on the right and leans left across the view.


def starry_sky(d, pixels):
    """The Milky Way over a last trace of light, in blue, plum and warm dust."""
    x, y, z = np.moveaxis(d, -1, 0)
    c = ramp(z, [(0, (0.125, 0.125, 0.190)), (0.10, (0.052, 0.072, 0.150)), (0.34, (0.014, 0.027, 0.084)), (0.95, (0.006, 0.011, 0.044))])
    off = d @ aim(*GALAXY) + 0.05 * noise(x * 2.2, y * 2.2, z * 2.2, octaves=3, seed=3)
    cloud, fine = noise(x * 5, y * 5, z * 5, octaves=5, seed=5), noise(x * 17, y * 17, z * 17, octaves=4, seed=6)
    band = np.exp(-(off / 0.20)**2) * np.clip(0.62 + 0.85 * cloud + 0.25 * fine, 0, 2) + 0.35 * np.exp(-(off / 0.42)**2)
    lane = np.exp(-((off + 0.020 + 0.055 * noise(x * 4.2, y * 4.2, z * 4.2, octaves=5, seed=18)) / 0.050)**2) * np.clip(0.75 + 0.7 * noise(x * 6, y * 6, z * 6, octaves=5, seed=19), 0, 1)
    core = np.exp(-(off / 0.09)**2) * np.clip(0.5 + cloud, 0, 1.5)
    glow = band[..., None] * np.array((0.056, 0.080, 0.170)) + core[..., None] * np.array((0.170, 0.122, 0.128))
    glow = glow + (band * step(0.15, 0.75, noise(x * 4, y * 4, z * 4, octaves=3, seed=12)))[..., None] * np.array((0.050, 0.018, 0.070))
    c = c + glow * (1 - 0.72 * lane)[..., None] * step(0.0, 0.16, z)[..., None]
    return np.concatenate([c, (0.65 * lane * step(0.02, 0.2, z))[..., None]], -1)


@lru_cache(1)
def ripples():
    """Altocumulus: a thin layer broken into rows of small rounded clouds."""
    n, levels, dx = 512, 24, 24.
    k = np.stack(np.meshgrid(np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing='ij'), -1)
    rng = np.random.default_rng(8)

    def field(centre, wide, stretch=1., turn=0.):
        a = np.radians(turn)
        along, across = k[..., 1] * np.cos(a) + k[..., 0] * np.sin(a), (k[..., 0] * np.cos(a) - k[..., 1] * np.sin(a)) * stretch
        f = np.fft.irfft2(np.fft.rfft2(rng.normal(size=(n, n))) * np.exp(-((np.hypot(along, across) - centre) / wide)**2), s=(n, n))
        return f / f.std()

    puffs = 0.80 * field(19, 4, 1.7, 24) + 0.34 * field(33, 9) + 0.55 * field(3.2, 2.0)
    thick = 150 * np.clip(puffs + 0.10, 0, 1.6)**0.62
    z = (np.arange(levels) + 0.5) * dx - levels * dx * 0.36 - 26 * field(5, 3)[..., None]
    above, below = np.maximum(thick * 1.25, 1)[..., None], np.maximum(thick * 0.55, 1)[..., None]
    water = np.moveaxis(step(1.0, 0.45, np.where(z > 0, z / above, -z / below)) * step(0.0, 0.25, puffs)[..., None], -1, 0)
    return Cloud(0.42 * gaussian_filter(water, 0.7, mode=WRAP), dx, (-16, 4), ext=0.030)


SPOT = 9026.48, 1396.80, -3300.  # Where to stand under the ripples.


def dawn_sky(d, pixels):
    up, sun = d[..., 2], (-16, 4)
    near = np.exp(-(apart(d, (sun[0], 0)) / 46)**2)[..., None]
    c = ramp(up, [(0, (0.98, 0.72, 0.52)), (0.13, (0.90, 0.62, 0.56)), (0.33, (0.55, 0.52, 0.66)), (0.75, (0.17, 0.29, 0.56))])
    c = c + near * np.array((0.26, 0.10, -0.05)) * np.exp(-np.clip(up, 0, 1) * 4)[..., None] + np.array((0.9, 0.55, 0.25)) * 0.35 * np.exp(-(apart(d, sun) / 9)**2)[..., None]
    seen = ripples().look(d, SPOT, pixels, detail=95., carve=0.45, soft=0.25, warp=34., warplen=300., bend=420., bendlen=7000., cover=0.85, coverlen=11_000., bias=0.16, near=20_000., far=46_000., fine=14.)
    return over(c, seen, np.array((2.5, 1.32, 0.80)) * np.pi, (0.50, 0.46, 0.62), (0.44, 0.30, 0.30), (1.6e-5, 2.0e-5, 2.5e-5))


SKIES = [
    ('fair-sky', 'Fair-weather sky', fair_sky, (0.50, 0.66, 0.74), None, 34, 17, 'sky cloud',
     'Rounded trade-wind clouds climb through clear blue, with more of them drifting along the horizon.'),
    ('evening-sky', 'Evening sky', evening_sky, (0.46, 0.36, 0.42), dict(n=1500, power=0.9, fade=(17, 47)), 34, 17, 'sky cloud sunset',
     'The last sun warms one side of the clouds, from an apricot horizon up to the first stars.'),
    ('dawn-sky', 'Rippled dawn', dawn_sky, (0.62, 0.46, 0.44), None, 40, 20, 'sky cloud sunrise',
     'Rows of small high clouds catch the sun from below, rose and gold over pale blue.'),
    ('starry-sky', 'Milky Way', starry_sky, (0.050, 0.060, 0.105), dict(n=9000, power=1.05, fade=(2, 16), band=GALAXY), 46, 25, 'sky star',
     'The Milky Way leans over the last light on the horizon, in blue and plum with lanes of dust.'),
    ('aurora-sky', 'Northern lights', aurora_sky, (0.030, 0.060, 0.080), dict(n=2600, power=1.0, fade=(4, 22)), 46, 23, 'sky aurora',
     'Green curtains fold across the stars, violet at their tips. Their rays draw together overhead.'),
]


class Sky:
    def __init__(self, paint, ground, stars=None, width=6144, height=1792, samples=2):
        self.paint, self.ground, self.stars, self.samples = paint, ground, stars, samples
        self.dome = Dome(width, height)

    def light(self):
        c = self.dome.paint(self.paint, self.samples)
        if self.stars:
            points, power, tint = star_field(self.stars['n'], band=self.stars.get('band'))
            dots = np.zeros(c.shape[:2] + (3,))
            self.dome.add_stars(dots, points, power * self.stars['power'], tint, size=0.026 + 0.022 * power)
            c = c[..., :3] + dots * (1 - c[..., 3:]) * step(*self.stars['fade'], self.dome.el)[:, None, None]
        return self.dome.ground(c, self.ground)

    def glb(self, key):
        return self.dome.glb(self.light(), key)


def make(add):
    for key, name, paint, ground, stars, fov, tilt, tags, text in SKIES:
        add(key, name, 'Backdrops', tags,
            text + ' Centre the 288 m radius dome on the camera, facing −Z. Turn off shadow casting and set the far clip beyond 288 m.',
            partial(Sky, paint, ground, stars), dict(position=[0, 0, 0], target=[0, round(100 * tan(radians(tilt)), 4), -100], fov=fov), section='Skies')

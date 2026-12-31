"""Landforms and painted ground for the backdrops: river valleys, mountain walls, crags and turf."""

from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from vistamath import bearing, enlarge, erode, lerp, noise, rgb, sample, step

TURF, DEEP, DRY, SOIL = rgb(132, 152, 62), rgb(68, 110, 58), rgb(170, 162, 88), rgb(132, 108, 72)
SLATE, PALE, SNOW, PINE, MOSS = rgb(92, 99, 118), rgb(160, 163, 176), rgb(236, 243, 252), rgb(28, 70, 62), rgb(92, 120, 62)


@lru_cache(1)
def valley():
    """A meandering river valley, 16 km square with a cell of 7.8 m, before it is scaled to the kit."""
    wide = 16000.

    def grow(n, h, iters, dt):
        dx = wide / n
        y, x = np.mgrid[:n, :n].astype('f') * dx
        x -= wide / 2
        river = 700 * np.sin(y / 2600 + 0.4) + 300 * np.sin(y / 1250 + 2.)
        rise = np.clip((np.abs(x - river) - 120) / 3400, 0, 1)**0.8 * (0.42 + 0.6 * np.clip(y / 9000, 0, 1.2)) + 0.05
        rise *= 1 + 0.7 * noise(x / 3000, y / 3000, octaves=3, seed=5)
        for px, py, sx, sy, tall in ((1500, 10200, 1300, 1500, 1.5), (-2900, 9000, 1400, 1400, 1.1)):
            rise += tall * np.exp(-(((x - px) / sx)**2 + ((y - py) / sy)**2))
        mouth = np.zeros((n, n), dtype='u1')
        mouth[0] = 1
        h = 90 * (noise(x / 1300, y / 1300, octaves=4, seed=2) + 1) + y * 0.015 if h is None else enlarge(h, (n, n))
        return erode(h, dx, np.maximum(rise, 0.02) * 1.15e-3, soft=3.4e-5 * (1 + 0.45 * noise(x / 900, y / 900, octaves=4, seed=21)),
                     talus=0.80 + 0.30 * noise(x / 800, y / 800, octaves=3, seed=31), base=mouth, iters=iters, dt=dt, diffuse=0.03, seed=n)

    return grow(2048, grow(1024, grow(512, None, 110, 4e4), 46, 1.5e4), 20, 8e3)


@lru_cache(4)
def peaks(summits, seed=7, wide=12000., deep=7000., tall=2600.):
    """A mountain wall across the view. Summits are (x, y, radius, strength). Returns the heights and the cell size."""
    def grow(nx, h, iters, dt):
        dx = wide / nx
        ny = round(deep / dx)
        y, x = np.mgrid[:ny, :nx].astype('f') * dx
        x -= wide / 2
        spine = deep * 0.52 + 500 * np.sin(x / 1500 + seed) + 260 * noise(x / 900, x * 0 + 3, octaves=3, seed=seed)
        rise = np.clip(1 - np.abs(y - spine) / (deep * 0.40), 0, 1)**0.8 * (0.62 + 0.34 * noise(x / 1700, x * 0 + 9, octaves=3, seed=seed + 1))
        for px, py, size, strength in summits:
            rise = rise + strength * np.exp(-(((x - px) / size)**2 + ((y - spine - py) / size)**2))
        rise *= 1 + 0.5 * noise(x / 900, y / 900, octaves=3, seed=seed + 2)
        foot = np.zeros((ny, nx), dtype='u1')
        foot[[0, -1]] = 1
        h = 60 * (noise(x / 700, y / 700, octaves=4, seed=seed + 3) + 1) if h is None else enlarge(h, (ny, nx))
        return erode(h, dx, np.maximum(rise, 0.015) * 2.6e-3, soft=2.6e-5 * (1 + 0.4 * noise(x / 600, y / 600, octaves=3, seed=seed + 4)),
                     talus=1.12 + 0.42 * noise(x / 500, y / 500, octaves=3, seed=seed + 5), base=foot, iters=iters, dt=dt, diffuse=0.006, seed=nx + seed)

    h = grow(2048, grow(1024, grow(512, None, 120, 3.5e4), 46, 1.4e4), 16, 7e3)
    return h * tall / h.max(), wide / 2048


def chisel(h, dx, cell, bevel=0.10, seed=1, stretch=1.):
    """Cut a surface into flat facets with narrow bevels, as the kit's rocks are. The second result marks the
    edges: positive along ridges and negative in creases.
    """
    ny, nx = h.shape
    rng, s = np.random.default_rng(seed), cell / dx
    t = s * stretch
    row, col = np.mgrid[0:ny + t:t, 0:nx + s:s]
    sites = np.stack([row + rng.uniform(-0.45, 0.45, row.shape) * t, col + rng.uniform(-0.45, 0.45, col.shape) * s], -1).reshape(-1, 2)
    smooth = gaussian_filter(h, s * 0.20)
    down, right = np.gradient(smooth)
    at = np.clip(sites, 0, [ny - 1.001, nx - 1.001])
    height, down, right = [sample(a, at[:, 1], at[:, 0]) for a in (smooth, down, right)]
    points = np.stack(np.mgrid[:ny, :nx], -1).reshape(-1, 2).astype('f')
    scale = np.array([1 / stretch, 1.])
    apart, near = cKDTree(sites * scale).query(points * scale, k=3, workers=-1)
    first, second = near[:, 0], near[:, 1]

    def plane(i):
        return height[i] + down[i] * (points[:, 0] - sites[i, 0]) + right[i] * (points[:, 1] - sites[i, 1])

    a, b = plane(first), plane(second)
    gap = np.linalg.norm((sites[first] - sites[second]) * scale, axis=1) + 1e-6
    edge = (apart[:, 1]**2 - apart[:, 0]**2) / (2 * gap) / s
    blend = 0.5 * np.clip(1 - edge / bevel, 0, 1)
    fold = np.clip(2.2 * (0.5 * (a + b) - 0.5 * (height[first] + height[second])) / (cell * 0.30), -1, 1)
    return (a * (1 - blend) + b * blend).reshape(ny, nx).astype('f'), (np.clip(1 - edge / (bevel * 0.8), 0, 1) * fold).reshape(ny, nx).astype('f')


class Wall:
    """A mountain range bent around the viewer from `near` to `far`, so it closes the view on both sides."""

    def __init__(self, heights, near, far, tall, turn=0., cell=78., facets=0.38, arc=116., flip=False):
        h, dx = heights
        h = enlarge(h[:, ::-1] if flip else h, (h.shape[0] * 2, h.shape[1] * 2))
        cut, self.edges = chisel(h, dx / 2, cell, 0.13, stretch=1.5)
        self.h = ((1 - facets) * gaussian_filter(h, 1.5) + facets * cut).astype('f') * tall / h.max()
        self.near, self.far, self.turn, self.arc = near, far, turn, arc

    def read(self, grid, x, y):
        across, away = (bearing(x, y) - self.turn) / self.arc + 0.5, (np.hypot(x, y) - self.near) / (self.far - self.near)
        return sample(grid, across * (grid.shape[1] - 1), np.clip(away, 0, 1) * (grid.shape[0] - 1))

    def __call__(self, x, y):
        return self.read(self.h, x, y)

    def edge(self, x, y):
        return self.read(self.edges, x, y)


def polar_slope(x, y, z):
    """Steepness of a surface sampled on rows of distance and columns of bearing."""
    r, a = np.hypot(x, y), np.unwrap(np.arctan2(x, y), axis=1)
    return np.hypot(np.gradient(z, axis=0) / np.gradient(r, axis=0), np.gradient(z, axis=1) / (r * np.gradient(a, axis=1)))


def turf(x, y, r, seed=50, base=DEEP, sun=TURF, dry=DRY, dryness=0.2):
    """Painted grass: broad warm crowns, soft patches, and short strokes near the eye."""
    broad, fine = noise(x / 46, y / 46, octaves=2, seed=seed), noise(x / 9, y / 9, octaves=4, seed=seed + 1)
    patch, stroke = noise(x / 17, y / 17, octaves=3, seed=seed + 2), noise(x / 1.5, y / 4.2, octaves=3, seed=seed + 3)
    clump, close = noise(x / 1.7, y / 1.7, octaves=1, seed=seed + 4, kind='cell'), np.clip(170 / np.maximum(r, 1), 0, 1)
    c = lerp(base, sun, np.clip(0.55 + 0.75 * broad + 0.22 * fine, 0, 1))
    c = lerp(c, dry, np.clip((noise(x / 60, y / 60, octaves=3, seed=seed + 5) - dryness) * 1.7, 0, 0.7))
    c = c * (1 - 0.16 * step(0.05, 0.22, patch) + 0.10 * step(0., -0.25, patch))[..., None]
    return c * (1 + close * (0.15 * np.clip(stroke, -1, 1) - 0.16 * step(0.45, 0.8, clump)))[..., None]


class Crag:
    """A free-standing rock with real walls: a mesa, stack, sea cliff or limestone tower.

    `profile` lists (height, reach) from 0 at the foot to 1 at the rim. Beds are (height, depth, softness) notches
    that run around the rock. The surface is broken into flat facets about `facet` metres across. `joints` are
    upright cracks, given as (spacing, depth) in metres.
    """

    def __init__(self, at, size, tall, profile, *, seed=1, turn=0., base=-3., rough=0.18, flutes=0.05, beds=(), facet=5., cut=0.55, dome=0.04, joints=None, tilt=(0., 0.)):
        self.at, self.size, self.tall, self.base, self.seed, self.turn, self.joints = np.array(at, dtype=float), size, tall, base, seed, np.radians(turn), joints
        self.profile, self.beds, self.rough, self.flutes, self.facet, self.cut, self.dome, self.tilt = np.array(profile).T, beds, rough, flutes, facet, cut, dome, tilt

    def outline(self, a):
        """Distance to the rim in units of the size, for angles around the rock."""
        c, s = np.cos(a), np.sin(a)
        wave = noise(c * 1.1 + 7, s * 1.1, octaves=2, seed=self.seed) + 0.5 * noise(c * 2.7, s * 2.7 + 3, octaves=3, seed=self.seed + 1)
        return 1 + self.rough * 1.6 * wave + self.flutes * noise(c * 9, s * 9, octaves=3, seed=self.seed + 2)

    def local(self, x, y):
        x, y = np.asarray(x) - self.at[0], np.asarray(y) - self.at[1]
        c, s = np.cos(self.turn), np.sin(self.turn)
        return (x * c + y * s) / self.size[0], (-x * s + y * c) / self.size[1]

    def inside(self, x, y):
        """1 in the middle of the top and 0 at the rim."""
        u, v = self.local(x, y)
        reach = np.interp(1., *self.profile) * self.outline(np.arctan2(v, u))
        return 1 - np.hypot(u, v) / reach

    def top(self, x, y):
        """Height of the cap, for planting on it."""
        u, v = self.local(x, y)
        rolls = noise(np.asarray(x) / 11, np.asarray(y) / 11, octaves=3, seed=self.seed + 9)
        crown = 1 - np.clip(np.hypot(u, v) / np.interp(1., *self.profile), 0, 1)**2.2
        return self.base + (self.tall - self.base) * (1 + self.dome * crown + self.tilt[0] * u + self.tilt[1] * v) + 0.35 * rolls * np.minimum(1, self.tall / 20)

    def mesh(self, fine=1.):
        """Points, faces, the facet edges (positive on ridges) and how far each point faces up."""
        around = int(np.clip(2 * np.pi * max(self.size) / (self.facet * 0.10), 160, 900) * fine)
        rise = int(np.clip((self.tall - self.base) / (self.facet * 0.10), 60, 420) * fine)
        a = np.arange(around) / around * 2 * np.pi
        t = np.linspace(0, 1, rise)[:, None]
        rim = self.outline(a)[None]
        wander = 0.02 * noise(np.cos(a)[None] * 2.2, np.sin(a)[None] * 2.2, t * 3, octaves=3, seed=self.seed + 4)
        reach = np.interp((t + wander).ravel(), *self.profile).reshape(rise, around)
        for height, depth, soft in self.beds:
            reach = reach - depth * np.exp(-((t + wander - height) / soft)**2)
        # Rounded shoulders in from the rim, then rings that close the cap.
        rings = np.linspace(1, 0, max(16, int(46 * fine)))[1:, None]
        reach = np.concatenate([reach * rim, reach[-1:] * rim * rings])
        u, v = reach * np.cos(a), reach * np.sin(a)
        c, s = np.cos(self.turn), np.sin(self.turn)
        x = self.at[0] + u * self.size[0] * c - v * self.size[1] * s
        y = self.at[1] + u * self.size[0] * s + v * self.size[1] * c
        lift = 1 + self.tilt[0] * u[:rise] + self.tilt[1] * v[:rise]
        z = np.concatenate([self.base + (self.tall - self.base) * t * lift, self.top(x[rise:], y[rise:])])
        points = np.stack([x, y, z], -1)
        points, edge = self.break_up(points, rise)
        n = len(points)
        i = np.arange((n - 1) * around).reshape(n - 1, around)
        j = np.roll(i, -1, 1)
        faces = np.stack([i, j, j + around, i + around], -1).reshape(-1, 4)
        du = np.roll(points, -1, 1) - np.roll(points, 1, 1)
        normal = np.cross(du, np.gradient(points, axis=0))
        up = normal[..., 2] / np.maximum(np.linalg.norm(normal, axis=-1), 1e-9)
        return points.reshape(-1, 3), faces, edge.ravel(), up.ravel()

    def break_up(self, points, rise):
        """Snap the walls to the planes of scattered sites, with a bevel where two planes meet."""
        rng, wall = np.random.default_rng(self.seed + 20), points[:rise].reshape(-1, 3)
        out = np.stack([wall[:, 0] - self.at[0], wall[:, 1] - self.at[1], np.zeros(len(wall))], -1)
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
        area = 2 * np.pi * np.mean(self.size) * (self.tall - self.base)
        sites = rng.choice(len(wall), min(len(wall) // 4, max(24, int(1.1 * area / self.facet**2))), replace=False)
        lean = out[sites] + rng.normal(0, 0.16, (len(sites), 3)) * (1, 1, 1.2)
        lean /= np.linalg.norm(lean, axis=1, keepdims=True)
        offset = rng.normal(0, 0.10, len(sites)) * self.facet
        squash = np.array([1, 1, 0.72])
        apart, near = cKDTree(wall[sites] * squash).query(wall * squash, k=2, workers=-1)

        def shift(k):  # How far to slide out to reach this site's plane.
            i = near[:, k]
            toward = np.maximum(np.einsum('ij,ij->i', out, lean[i]), 0.35)
            return np.clip((np.einsum('ij,ij->i', wall[sites[i]] - wall, lean[i]) + offset[i]) / toward, -0.45 * self.facet, 0.45 * self.facet)

        a, b = shift(0), shift(1)
        gap = np.linalg.norm((wall[sites[near[:, 0]]] - wall[sites[near[:, 1]]]) * squash, axis=1) + 1e-6
        edge = (apart[:, 1]**2 - apart[:, 0]**2) / (2 * gap) / self.facet
        blend = 0.5 * np.clip(1 - edge / 0.08, 0, 1)
        fade = np.repeat(step(1., 0.94, np.linspace(0, 1, rise)), points.shape[1])
        slide = (a * (1 - blend) + b * blend) * self.cut * fade
        marks = np.clip(1 - edge / 0.075, 0, 1) * np.clip(0.4 + 2.5 * (0.5 * (a + b)) / self.facet, -1, 1)
        if self.joints:
            gap, depth = self.joints
            x, y, z = wall.T
            x, y = x + 0.35 * gap * noise(x / gap, y / gap, z / gap, octaves=3, seed=self.seed + 30), y + 0.10 * z
            crack = np.zeros(len(wall))
            for scale, share in ((1., 1.), (0.42, 0.4)):
                split = noise(x / (gap * scale), y / (gap * scale), z / (gap * scale * 4.5), octaves=1, seed=self.seed + 31, kind='crack')
                crack = np.maximum(crack, share * step(0.16, 0., split))
            slide = slide - depth * crack * fade
            marks = np.where(crack > 0.25, -crack, marks)
        moved = points.copy()
        moved[:rise] += (out * slide[:, None]).reshape(rise, -1, 3)
        mark = np.zeros(points.shape[:2])
        mark[:rise] = (marks * fade).reshape(rise, -1)
        return moved, mark

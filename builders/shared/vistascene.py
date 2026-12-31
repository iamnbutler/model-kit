"""Compose a distant landscape from eroded ground and kit models, then store it as a backdrop.

Work in metres from the viewer: x right, y ahead, z up. The eye is at (0, 0, 5.68), so the finished
layers line up with Alpine pass. Each scene is split by distance into layers that move past each other.
"""

from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.ndimage import minimum_filter

import kitparts
from vistamath import aim, air, bearing, neutral, noise, polar, rays, sample, strip, sunlid
from vistarelief import Relief, crest, glb, squeeze, stretch

EYE = 5.68
AZ = -52., 52.
STAGE = Path(__file__).with_name('vistastage.py')


@dataclass
class View:
    """Leave size empty for the full strip. Give a size for a quick framed picture in one layer."""
    size: tuple | None = None
    spp: int = 128
    fov: float = 26.
    tilt: float = 10.
    yaw: float = 0.


def skylight(sun, zenith, horizon, glow, below, width=512):
    """Light from the whole sky, brightest around the sun."""
    a, e = np.meshgrid(((np.arange(width) + 0.5) / width - 0.5) * 2 * np.pi, (0.5 - (np.arange(width // 2) + 0.5) / (width // 2)) * np.pi)
    d = np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], -1)
    up = np.clip(d[..., 2:], 0, 1)
    apart = 1 - (d @ aim(*sun))[..., None]
    c = np.asarray(horizon) * (1 - up**0.5) + np.asarray(zenith) * up**0.5
    c = c + np.asarray(glow) * (0.8 * np.exp(-apart * 5) + 1.4 * np.exp(-apart * 28)) * np.exp(-up * 2.2)
    return np.where(e[..., None] < 0, np.asarray(below), c).astype('f')


def quads(rows, cols, wrap=False):
    i = np.arange((rows - 1) * cols).reshape(rows - 1, cols)
    j = np.roll(i, -1, 1) if wrap else i[:, 1:]
    i = i if wrap else i[:, :-1]
    return np.stack([i, j, j + cols, i + cols], -1).reshape(-1, 4)


def slope(z, x, y, reach=3.):
    return np.hypot(z(x + reach, y) - z(x - reach, y), z(x, y + reach) - z(x, y - reach)) / (2 * reach)


class Scene:
    """`edges` are the distances between layers. `light` is the sun's colour and `sky` comes from skylight()."""

    def __init__(self, view, names, edges, sun, light, sky, *, el=(-7., 24.), shore=None, seed=1):
        self.view, self.names, self.edges, self.sun, self.light = view, names, list(edges), sun, np.array(light, dtype=float)
        self.count = len(self.edges) - 1
        self.el, self.shore, self.rng = el, shore, np.random.default_rng(seed)
        self.ppd = view.size[1] / view.fov if view.size else 4096 / (AZ[1] - AZ[0])
        self.scratch = tempfile.TemporaryDirectory(prefix='model-kit-vista-')
        self.home, self.saved = Path(self.scratch.name), 0
        self.grounds, self.heights, self.inputs, self.haze, self.between = [], {}, [], {}, None
        camera = dict(type='view', size=view.size, fov=view.fov, tilt=view.tilt, yaw=view.yaw) if view.size else dict(type='strip', az=AZ, el=el, ppd=self.ppd)
        power = self.light.max()
        self.spec = dict(spp=view.spp, camera=dict(camera, eye=(0, 0, EYE)), sky=self.save(sky), materials={}, meshes=[], scatter=[], lamps=[],
                         suns=[dict(az=sun[0], el=sun[1], strength=np.pi * power, colour=(self.light / power).tolist(), size=1.2)])

    def save(self, a, kind='f'):
        self.saved += 1
        name = f'a{self.saved:04}'
        np.save(self.home / name, np.ascontiguousarray(a).astype(kind))
        return name

    # Shape the land

    def layer(self, r):
        """Layers count from the farthest, 0, to the nearest."""
        return self.count - 1 - np.clip(np.searchsorted(self.edges, r, side='right') - 1, 0, self.count - 1)

    def mesh(self, name, v, f, colour, material, layer):
        """A layer of -1 only casts shadows and reflections."""
        self.spec['meshes'].append(dict(name=name, v=self.save(v), f=self.save(f, 'i4'), colour=self.save(colour), material=[material], layer=int(layer)))

    def material(self, name, **settings):
        self.spec['materials'][name] = settings
        return name

    def land(self, name, z, colour, near, far, rows, *, bump=(), around=True, dense=0.8, overlap=0.35, material=None):
        """Drape one surface over the view, finest nearby, and cut it into the layers it crosses. Each layer also runs
        on under the one in front by `overlap` of its distance, which shows when the camera rises.
        """
        cols = max(4, self.ppd * dense)
        az = np.linspace(-56, 56, int(112 * cols) + 1)
        if around:  # A coarse ring behind the viewer still casts light and shade.
            az = np.concatenate([az, np.linspace(56, 304, 167)[1:-1]])
        r = np.geomspace(near, far, int(rows * (0.7 if self.view.size else 1)))
        x, y = polar(az[None], r[:, None])
        h = z(x, y)
        paint = np.broadcast_to(colour(x, y, h, np.hypot(x, y)), h.shape + (3,))
        self.grounds.append((near, far, z))
        material = material or self.material(name, kind='ground', bump=bump)
        points = np.stack([x, y, h], -1)
        for k, (low, high) in enumerate(zip(self.edges, self.edges[1:])):
            inside = np.flatnonzero((r >= low * (1 - overlap)) & (r <= high))
            if len(inside) > 1 and low < far * 0.9:
                rows_ = slice(inside[0], min(inside[-1] + 2, len(r)))
                part = points[rows_]
                self.mesh(f'{name}{k}', part.reshape(-1, 3), quads(len(part), len(az), around), paint[rows_].reshape(-1, 3), material, self.count - 1 - k)

    def z(self, x, y):
        """Height of whichever surface is on top."""
        r, out = np.hypot(x, y), np.full(np.broadcast(x, y).shape, -60., dtype='f')
        for near, far, surface in self.grounds:
            on = (r >= near * 0.98) & (r <= far * 1.02)
            if on.any():
                out[on] = np.maximum(out[on], surface(x[on].astype('f'), y[on].astype('f')))
        return out

    def crag(self, crag, colour, material='crag', layer=None, bump=((1.4, 0.12), (0.35, 0.03))):
        """Stand a Crag from vistaland in the layer its middle falls in."""
        if material not in self.spec['materials']:
            self.material(material, kind='ground', bump=bump)
        v, f, edge, up = crag.mesh(fine=0.6 if self.view.size else 1.)
        self.mesh(f'crag{len(self.spec["meshes"])}', v, f, colour(v, edge, up), material, self.layer(np.hypot(*crag.at)) if layer is None else layer)

    # Plant kit models

    def kit(self, key, state=None, **look):
        """Make a kit model available and return its name for put() and mix(). `lit` makes the windows glow."""
        name = f'{key}-{state}' if state else key
        if name in self.heights:
            return name
        parts, start, stacks = kitparts.read(key, state), 0, []
        material = []
        for i, p in enumerate(parts):
            settings = dict(kind='kit', cut=p['cut'], thin=0 if p['cut'] is None else 0.22, **look)
            if p['texture'] is not None:
                settings['texture'] = self.save(np.asarray(p['texture'], dtype='f') / 255)
            material.append(self.material(f'{name} {i}', **settings))
            glow = kitparts.panes(p) if look.get('lit') else np.zeros(len(p['f']))
            stacks.append((p['v'], p['f'] + start, p['colour'], p['uv'], np.full(len(p['f']), i), glow))
            start += len(p['v'])
        v, f, colour, uv, slot, glow = map(np.concatenate, zip(*stacks))
        self.spec['meshes'].append(dict(name=name, v=self.save(v), f=self.save(f, 'i4'), colour=self.save(colour), uv=self.save(uv),
                                        slot=self.save(slot, 'i4'), glow=self.save(glow), material=material, layer=None))
        self.heights[name] = kitparts.height(parts)
        self.inputs.append(name if not state else f'{key}/{state}')
        return name

    def put(self, name, x, y, z, tall=None, *, yaw=None, tint=None, lean=0., wide=(1., 1.), layer=None):
        """Place copies `tall` metres high, or at their own size. Yaw is in degrees, random when left out."""
        x, y, z, tall = [np.atleast_1d(np.asarray(a, dtype='f')) for a in np.broadcast_arrays(x, y, z, self.heights[name] if tall is None else tall)]
        n, rng = len(x), self.rng
        if not n:
            return
        up = tall / self.heights[name]
        across = up * rng.uniform(*wide, n)
        spin = rng.uniform(0, 2 * np.pi, n) if yaw is None else np.broadcast_to(np.radians(yaw), n)
        turn = np.stack([rng.normal(0, lean, n), rng.normal(0, lean, n), spin], -1)
        tint = np.broadcast_to(np.ones(3) if tint is None else tint, (n, 3))
        layers = self.layer(np.hypot(x, y)) if layer is None else np.full(n, layer)
        for k in np.unique(layers):
            on = layers == k
            self.spec['scatter'].append(dict(of=name, p=self.save(np.stack([x, y, z], -1)[on]), r=self.save(turn[on]),
                                             s=self.save(np.stack([across, across, up], -1)[on]), t=self.save(tint[on]), layer=int(k)))

    def spots(self, z, near, far, gap, chance, tall, seed, az=(-55, 55)):
        """Uneven planting spots on a surface, without those hidden behind nearer ground."""
        rng, half = np.random.default_rng(seed), far * np.sin(np.radians(max(map(abs, az))))
        x, y = np.meshgrid((np.arange(int(2 * half / gap)) + 0.5) * gap - half, (np.arange(int(far / gap)) + 0.5) * gap)
        x, y = [(a + rng.uniform(-0.48, 0.48, a.shape) * gap).ravel().astype('f') for a in (x, y)]
        r, b = np.hypot(x, y), bearing(x, y)
        on = (r > near) & (r < far) & (b > az[0]) & (b < az[1])
        x, y, r, b = x[on], y[on], r[on], b[on]
        on = chance(x, y, r) > rng.random(len(x))
        x, y, r, b = x[on], y[on], r[on], b[on]
        h, ground = np.asarray(tall(x, y, r, rng), dtype='f'), z(x, y)
        across, away = np.linspace(az[0] - 1, az[1] + 1, 800), np.geomspace(max(40, near * 0.5), far * 1.05, 700)
        skyline = np.maximum.accumulate((self.z(*polar(across[None], away[:, None])) - EYE) / away[:, None], 0)
        i, j = (b - across[0]) / (across[1] - across[0]), np.maximum(0, np.log(r * 0.985 / away[0]) / np.log(away[1] / away[0]))
        on = (ground + h - EYE) / r > sample(skyline, i, j, linear=True) - 0.0004
        return x[on], y[on], ground[on], h[on]

    def mix(self, kinds, x, y, z, tall, seed, *, patch=28., vary=0.12, lean=0.015, sink=0.12, warm=1., wide=(0.9, 1.12)):
        """Share the spots between kinds, {name: (weight, relative height)}, in patches of warmer and cooler colour."""
        if not len(x):
            return
        rng, weight = np.random.default_rng(seed + 5), np.array([w for w, _ in kinds.values()], dtype=float)
        pick = rng.choice(len(kinds), len(x), p=weight / weight.sum())
        q = warm * noise(x / patch, y / patch, octaves=2, seed=71 + seed)
        tint = np.stack([1 + 0.20 * q, 1 + 0.09 * q, 1 - 0.12 * q], -1) * rng.uniform(1 - vary, 1 + vary, (len(x), 1))
        for i, (name, (_, size)) in enumerate(kinds.items()):
            on = pick == i
            self.put(name, x[on], y[on], z[on] - sink, tall[on] * size, tint=tint[on], lean=lean, wide=wide)

    def lamps(self, points, power, colour=(1., 0.56, 0.22), size=0.2):
        self.spec['lamps'].append(dict(p=self.save(points), power=power, colour=colour, size=size))

    # Render and store

    def mist(self, sky=(0.34, 0.58, 0.86), up=(0.20, 0.42, 0.82), beam=0.20, **settings):
        """Haze and mist for the whole scene. See MIST in vistamath for the settings."""
        self.haze = dict(sky=sky, zenith=up, beam=self.light * beam, **settings)
        return self

    def dirs(self):
        v = self.view
        return rays(v.size, v.fov, v.tilt, v.yaw) if v.size else strip(AZ, self.el, self.ppd)

    def render(self):
        """Return [(colour times alpha, alpha, distance)] from the farthest layer to the nearest, with the air in front."""
        merge = bool(self.view.size)
        layers = [0] if merge else list(range(self.count))
        (self.home / 'scene.json').write_text(json.dumps(dict(self.spec, only=layers, merge=merge), default=float))
        run = subprocess.run(['blender', '-b', '--factory-startup', '--python-exit-code', '1', '-P', STAGE, '--', self.home], capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError(f'Blender could not render the scene.\n{run.stdout[-2000:]}\n{run.stderr[-2000:]}')
        far = self.edges[-1] * 1.1
        cell = 2 * far / 1500
        y, x = np.mgrid[:1500, :1500].astype('f') * cell
        x, y = x - far, y - 0.05 * far
        ground = self.z(x, y)
        lid = sunlid(ground, cell, *self.sun, min(2600., far))
        d, out = self.dirs(), []
        for k in layers:
            picture = np.load(self.home / f'layer{k}.npy')
            alpha = picture[..., 3:4]
            r = np.where((alpha[..., 0] > 0.3) & (picture[..., 4] < 2 * far), picture[..., 4], 1e9)
            r = np.minimum(np.where(r > 1e8, minimum_filter(r, 5), r), far * 1.5)
            through, added = air(d, r, (0, 0, EYE), ground, cell, (-far, -0.05 * far), lid, self.sun, **self.haze)
            colour = picture[..., :3] * through + added * alpha
            if self.between:  # Cloud in front of this layer but behind the next one.
                near, stop = (0., r) if merge else (self.edges[self.count - 1 - k], np.minimum(r, self.edges[self.count - k]))
                cloud, cover, at = self.between(d, near, np.where(alpha[..., 0] > 0.5, stop, far if merge else self.edges[self.count - k]))
                r = np.where(alpha[..., 0] > 0.5, r, at)
                colour, alpha = cloud + colour * (1 - cover), cover + alpha * (1 - cover)
            out.append((colour, alpha, r))
        self.scratch.cleanup()
        return out

    def picture(self, behind):
        """A framed picture over a sky, in display colour. `behind` takes view directions."""
        (colour, alpha, _), = self.render()
        return neutral(colour + behind(self.dirs()) * (1 - alpha))

    def afloat(self, r, d, high, alpha):
        """Stand open water up at the shore like a stage ground-row, so reflections stay under what they mirror.
        Every strip then shares one depth. End each cleanly where the next takes over.
        """
        b, e = bearing(d[..., 0], d[..., 1]), np.degrees(np.arcsin(d[..., 2]))
        shore = self.shore(b)
        wet = np.abs(EYE + r * d[..., 2]) < 0.3
        dip = np.maximum(-np.degrees(np.arctan(EYE / shore)) - e, 0)
        stand = stretch(squeeze(shore) * (1 - 0.020 * dip))
        over = wet & (high < shore * 0.97) & (r > high * 0.985)
        return np.where(wet & (r < shore * 1.06), stand, r), np.where(over[..., None], 0, alpha)

    def glb(self, key, quality=90, cols=156, rows=6):
        layers, d, pictures = self.render(), self.dirs(), []
        for k, (colour, alpha, r) in enumerate(layers):
            shown = neutral(colour / np.maximum(alpha, 1e-4))
            tops = crest(alpha[..., 0], self.el, self.ppd)
            if self.shore:
                r, alpha = self.afloat(r, d, self.edges[self.count - k], alpha)
            pictures.append((np.concatenate([shown, alpha], -1), np.where(alpha[..., 0] > 0.004, r, np.inf), tops))
        meshes = []
        for k, (picture, r, _) in enumerate(pictures):
            nearer = [tops for *_, tops in pictures[k + 1:]]
            # Each layer sits a little nearer than the one behind, so where they overlap the front one shows.
            relief = Relief(self.names[k], picture, r, AZ, self.el, np.max(nearer, 0) if nearer else None,
                            cols=cols, rows=rows, quality=quality, bias=1 - 0.006 * k)
            meshes += relief.meshes
        return glb(meshes, key)

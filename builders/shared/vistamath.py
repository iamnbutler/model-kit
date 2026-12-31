"""Noise, eroded ground, mist and colour shared by the backdrops. Heights are Z up until the GLB is written."""

import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy.ndimage import zoom

F = ct.c_float
_scratch = tempfile.TemporaryDirectory(prefix='model-kit-vista-')


@lru_cache(None)
def native(name):
    """Compile a C++ helper once per run. Erosion magnifies rounding, so the terrain uses strict arithmetic
    and the same source always grows the same hills. Clouds only need to be quick.
    """
    target = Path(_scratch.name) / (name + '.lib')
    flag = '-dynamiclib' if sys.platform == 'darwin' else '-shared'
    source = Path(__file__).with_name(name + '.cpp')
    subprocess.run(['c++', '-std=c++17', '-O3', '-ffast-math', '-fPIC', '-pthread', flag, source, '-o', target], check=True)
    return ct.CDLL(str(target))


def packed(a, kind='f'):
    return np.ascontiguousarray(a, dtype=kind)


def ptr(a):
    return a.ctypes.data_as(ct.c_void_p)


def lerp(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def linear(c):
    c = np.asarray(c, dtype='f')
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def encoded(c):
    return np.where(c < 0.0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-8) ** (1 / 2.4) - 0.055)


def rgb(r, g, b):
    return linear(np.array((r, g, b)) / 255)


def neutral(c):
    """The gallery's tone curve, Khronos PBR Neutral, then sRGB. Baked here because the textures are unlit."""
    c = np.maximum(np.asarray(c, dtype='f'), 0)
    low = c.min(-1, keepdims=True)
    c = c - np.where(low < 0.08, low - 6.25 * low * low, 0.04)
    peak, start = c.max(-1, keepdims=True), 0.76
    top = 1 - (1 - start) ** 2 / np.maximum(peak + 1 - 2 * start, 1e-6)
    rolled = c * np.where(peak < start, 1, top / np.maximum(peak, 1e-6))
    wash = 1 - 1 / (0.15 * (peak - top) + 1)
    return encoded(np.clip(np.where(peak < start, rolled, rolled * (1 - wash) + top * wash), 0, 1))


def aim(azimuth, elevation):
    a, e = np.radians(azimuth), np.radians(elevation)
    return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], dtype='f')


def bearing(x, y):
    return np.degrees(np.arctan2(x, y))


def polar(az, r):
    a = np.radians(az)
    return (np.asarray(r) * np.sin(a)).astype('f'), (np.asarray(r) * np.cos(a)).astype('f')


def turn(x, y, yaw):
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    return x * c + y * s, -x * s + y * c


KINDS = 'fbm', 'ridge', 'billow', 'cell', 'id', 'crack', 'puff'


def noise(x, y, z=None, octaves=5, lac=2.03, gain=0.5, seed=0, kind='fbm'):
    parts = [packed(a) for a in np.broadcast_arrays(*((x, y) if z is None else (x, y, z)))]
    out = np.empty(parts[0].shape, dtype='f')
    native('vistamath').field(ct.c_long(out.size), ptr(parts[0]), ptr(parts[1]), ptr(parts[2]) if len(parts) > 2 else None,
                              octaves, F(lac), F(gain), seed, KINDS.index(kind), ptr(out))
    return out


def erode(h, dx, uplift, soft=2e-5, talus=0.9, base=None, iters=60, dt=2.5e4, diffuse=0.01, seed=0):
    """Raise the rock and let rivers cut it. `base` marks the cells that stay put, where the water leaves."""
    ny, nx = h.shape
    h = packed(h).copy()
    fill = lambda v: packed(np.broadcast_to(np.asarray(v, dtype='f'), h.shape)).copy()
    uplift, soft, talus, area = fill(uplift), fill(soft), fill(talus), np.empty_like(h)
    native('vistamath').erode(nx, ny, F(dx), ptr(h), ptr(uplift), ptr(soft), ptr(talus), ptr(packed(base, 'u1')),
                              iters, F(dt), F(0.45), F(diffuse), seed, ptr(area))
    return h


def enlarge(a, shape):
    return zoom(a, (shape[0] / a.shape[0], shape[1] / a.shape[1]), order=3, mode='nearest', grid_mode=True).astype('f')


def sample(h, x, y, linear=False):
    """Read a grid at fractional column x and row y."""
    x, y = [packed(a) for a in np.broadcast_arrays(np.asarray(x, dtype='f'), np.asarray(y, dtype='f'))]
    out, h = np.empty(x.shape, dtype='f'), packed(h)
    native('vistamath').sample(h.shape[1], h.shape[0], ptr(h), ct.c_long(x.size), ptr(x), ptr(y), ptr(out), int(linear))
    return out


def sunlid(h, dx, azimuth, elevation, reach):
    h = packed(h)
    out = np.empty_like(h)
    a, e = np.radians(azimuth), np.radians(elevation)
    native('vistamath').sunlid(h.shape[1], h.shape[0], F(dx), ptr(h), F(np.sin(a)), F(np.cos(a)), F(np.tan(e)), F(reach), ptr(out))
    return out


MIST = dict(haze=2.3e-4, scale=520., level=0., thick=14., dens=0., cell=110., warp=0.7, lift=0., hx=0., hy=0., hz=1., g=0.55, ambient=1.,
            near=12., seed=3, sharp=0.6, patch=0.9, drift=0., level2=0., thick2=30., dens2=0., from2=1e6, cell2=300.)


def air(dirs, dist, eye, h, dx, origin, lid, sun, beam, sky, zenith, steps=120, **mist):
    """What the haze and mist let through, and the light they add."""
    if not mist.keys() <= MIST.keys():
        raise ValueError(f'unknown mist setting {set(mist) - set(MIST)}')
    towards = dict(zip(('hx', 'hy', 'hz'), aim(*sun)))
    spec = np.array(list({**MIST, **mist, **towards}.values()), dtype='f')
    dirs, dist, h, lid = packed(dirs), packed(dist), packed(h), packed(lid)
    through = np.empty(dist.shape + (3,), dtype='f')
    added = np.empty_like(through)
    eye, beam, sky, zenith = [packed(a).copy() for a in (eye, beam, sky, zenith)]
    native('vistamath').air(ct.c_long(dist.size), ptr(dirs), ptr(dist), ptr(eye), h.shape[1], h.shape[0], F(dx), F(origin[0]), F(origin[1]),
                            ptr(h), ptr(lid), ptr(spec), steps, ptr(beam), ptr(sky), ptr(zenith), ptr(through), ptr(added))
    return through, added


def rays(size, fov, tilt, yaw=0.):
    """A pinhole view: x right, y ahead, z up. The field of view is vertical, as in the gallery."""
    w, h = size
    t = np.tan(np.radians(fov / 2))
    x, y = np.meshgrid((2 * (np.arange(w) + 0.5) / w - 1) * t * w / h, (1 - 2 * (np.arange(h) + 0.5) / h) * t)
    a = np.radians(tilt)
    d = np.stack([x, np.cos(a) - np.sin(a) * y, np.sin(a) + np.cos(a) * y], -1)
    return swing(d / np.linalg.norm(d, axis=-1, keepdims=True), yaw)


def swing(d, yaw):
    x, y = turn(d[..., 0], d[..., 1], yaw)
    return np.stack([x, y, d[..., 2]], -1).astype('f')


def strip(az, el, ppd):
    """Equal steps in bearing and elevation, the way the layers are stored."""
    w, h = round((az[1] - az[0]) * ppd), round((el[1] - el[0]) * ppd)
    a, e = np.meshgrid(np.radians(az[0] + (np.arange(w) + 0.5) / ppd), np.radians(el[1] - (np.arange(h) + 0.5) / ppd))
    return np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], -1).astype('f')

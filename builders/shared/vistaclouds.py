"""Grow, light and view clouds. The grids repeat in x and y, so one patch of weather reaches the horizon."""

import ctypes as ct
from pathlib import Path

import numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter, maximum_filter, zoom

from vistamath import F, aim, native, packed, ptr

WRAP = 'nearest', 'wrap', 'wrap'
SAVED = Path(__file__).with_name('cumulus.npz')


def saturation(theta, z):
    """Water the air can hold, in kg per kg, from its potential temperature."""
    fine = np.arange(0, z.max() + 10, 10.)
    t = np.interp(fine, z, theta)
    exner = np.interp(z, fine, 1 - np.concatenate([[0], np.cumsum(9.81 / (1004 * 0.5 * (t[1:] + t[:-1])) * 10)]))
    kelvin = theta * exner
    vapour = 611.2 * np.exp(17.67 * (kelvin - 273.15) / (kelvin - 29.65))
    return 0.622 * vapour / (1e5 * exner**(1004 / 287) - 0.378 * vapour)


def grow(size=(168, 448, 448), dx=16., steps=300, heat=0.0021, cells=3.4, spots=1.35, shear=0.8, seed=12):
    """A trade-wind morning. Warm, moist air rises off uneven ground, condenses at one height and mixes with the
    dry air around it. This takes about 15 minutes, so the skies use the smaller copy that keep() saved.
    """
    nz, ny, nx = size
    lib, z = native('vistaclouds'), (np.arange(nz) + 0.5) * dx
    theta = np.interp(z, [0, 650, 2600, 3100, 7000], [298.8, 298.8, 306.6, 312.0, 328.])
    vapour = np.minimum(15.4e-3, saturation(theta, z) * np.interp(z, [0, 650, 900, 2600, 3100, 7000], [1, 0.97, 0.86, 0.74, 0.42, 0.25]))
    exner = 1 - np.cumsum(9.81 / (1004 * theta) * dx) + 0.5 * 9.81 / (1004 * theta) * dx
    pressure = 1e5 * exner**(1004 / 287)
    rho = pressure / (287 * theta * exner)
    rho, exner, pressure = [packed(a) for a in (rho / rho[0], exner, pressure)]
    face = packed(np.concatenate([[0], 0.5 * (rho[1:] + rho[:-1]), [0]]))
    rng = np.random.default_rng(seed + 1)
    u = np.broadcast_to((shear * np.clip(z / 2500, 0, 1.4) - 0.5 * shear)[:, None, None], size).astype('f')
    v, w, liquid, lift = [np.zeros(size, dtype='f') for _ in range(4)]
    warmth, water = [np.broadcast_to(a[:, None, None], size).astype('f') for a in (theta, vapour)]
    low = z < 300
    warmth[low] += rng.normal(0, 0.1, (low.sum(), ny, nx)).astype('f')
    # Uneven ground
    ky, kx = np.fft.fftfreq(ny) * ny, np.fft.rfftfreq(nx) * nx
    spot = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).normal(size=(ny, nx))) * np.exp(-(np.hypot(ky[:, None], kx) / cells)**2), s=(ny, nx))
    warm = (heat * np.clip(1 + spots * (spot - spot.mean()) / spot.std(), 0, 3.2) * 20 / dx).astype('f')
    wave = (2 * np.cos(2 * np.pi * np.fft.rfftfreq(nx)) - 2 + (2 * np.cos(2 * np.pi * np.fft.fftfreq(ny)) - 2)[:, None]).astype('f')
    calm = (np.clip((z - z[-1] * 0.86) / (z[-1] * 0.14), 0, 1)**2).astype('f')

    for _ in range(steps):
        dt = min(6., 2.2 * dx / max(2., float(np.abs(w).max())))
        fields = [u, v, w, warmth, water]
        moved = [np.empty_like(a) for a in fields]
        pointers = lambda arrays: (ct.c_void_p * 5)(*(a.ctypes.data for a in arrays))
        lib.advect(nx, ny, nz, F(dt / dx), ptr(u), ptr(v), ptr(w), 5, pointers(fields), pointers(moved), (ct.c_int * 5)(1, 2, 3, 0, 0))
        u, v, w, warmth, water = moved
        for k, share in ((0, 1.), (1, 0.6)):
            warmth[k] += dt * warm * share
            water[k] += dt * warm * 0.55e-3 * share
        u[0] *= 1 - 0.01 * dt
        v[0] *= 1 - 0.01 * dt
        mean = [packed(a.mean((1, 2))) for a in (warmth, water)]
        lib.condense(nx, ny, nz, ptr(warmth), ptr(water), ptr(exner), ptr(pressure), ptr(mean[0]), ptr(mean[1]), ptr(liquid), ptr(lift))
        rise = lift - lift.mean((1, 2), keepdims=True)
        w[1:] += dt * 0.5 * (rise[1:] + rise[:-1])
        still = (1 - np.minimum(1, calm * dt * 0.05))[:, None, None]
        w *= still
        warmth = (theta[:, None, None] + (warmth - theta[:, None, None]) * still).astype('f')
        # Take out the divergence: transforms across, a tridiagonal solve upwards.
        lid = np.concatenate([w, np.zeros((1, ny, nx), dtype='f')])
        div = rho[:, None, None] * (np.roll(u, -1, 2) - u + np.roll(v, -1, 1) - v) + face[1:, None, None] * lid[1:] - face[:-1, None, None] * lid[:-1]
        d, share, p = fft.rfft2(div, workers=-1), np.empty((nz,) + wave.shape, dtype='f'), None
        p = np.empty_like(d)
        for k in range(nz):
            pivot = rho[k] * wave - face[k] - face[k + 1] - 1e-7
            if k:
                pivot = pivot - face[k] * share[k - 1]
            share[k] = face[k + 1] / pivot
            p[k] = (d[k] - face[k] * p[k - 1] if k else d[k]) / pivot
        for k in range(nz - 2, -1, -1):
            p[k] -= share[k] * p[k + 1]
        p = fft.irfft2(p, s=(ny, nx), workers=-1).astype('f')
        u -= p - np.roll(p, 1, 2)
        v -= p - np.roll(p, 1, 1)
        w[1:] -= p[1:] - p[:-1]
        w[0] = 0
    return liquid * 1e3


def keep(water, path=SAVED):
    """Save liquid water in g/kg at half the resolution, one byte a cell, without the clear air above and below."""
    half = water.reshape(water.shape[0] // 2, 2, water.shape[1] // 2, 2, -1, 2).mean((1, 3, 5))
    levels = np.flatnonzero((half > 0.02).any((1, 2)))
    first, last = levels[0], levels[-1] + 1
    peak = half.max()
    np.savez_compressed(path, water=np.uint8(np.round(255 * np.sqrt(half[first:last] / peak))), first=first, levels=half.shape[0], peak=peak)


def cumulus():
    """The saved clouds, back on their 16 m grid."""
    with np.load(SAVED) as saved:
        half = np.zeros((int(saved['levels']),) + saved['water'].shape[1:], dtype='f')
        first = int(saved['first'])
        half[first:first + len(saved['water'])] = (saved['water'].astype('f') / 255)**2 * float(saved['peak'])
    return zoom(np.pad(half, ((0, 0), (4, 4), (4, 4)), mode='wrap'), 2, order=3, mode='nearest', grid_mode=True)[:, 8:-8, 8:-8].clip(0)


SHAPE = dict(detail=130., carve=0.95, soft=0.18, warp=40., warplen=260., bend=350., bendlen=5200., cover=0., coverlen=6500., bias=0.,
             forward=0.78, back=-0.18, share=0.72, reach=70_000., curve=1., seed=3, fine=9., billow=1., near=7000., far=19_000.)


class Cloud:
    """Liquid water on a repeating grid, lit once for one sun and viewed as often as needed."""

    def __init__(self, water, dx, sun, *, ext=0.055, thin=0.12, coarse=4, paths=48, reach=16_000., seed=5):
        self.water, self.dx, self.ext, self.sun = packed(water), dx, ext, aim(*sun)
        nz, ny, nx = self.water.shape
        self.size = nx, ny, nz
        lib, ext_ = native('vistaclouds'), packed(self.water * ext)
        self.depth = np.empty_like(ext_)
        lib.sunward(nx, ny, nz, F(dx), ptr(ext_), ptr(self.sun), F(reach), ptr(self.depth))
        self.light = self.bounce(ext_, thin, coarse, paths, seed)
        self.smooth = packed(np.maximum(0, gaussian_filter(self.water, (2.2, 3.6, 3.6), mode=WRAP) - 0.10) * 1.75)

    def bounce(self, ext, thin, coarse, paths, seed):
        """Light from the sun, sky and ground after many bounces, on a coarser grid."""
        nx, ny, nz = self.size
        cells = nz // coarse, ny // coarse, nx // coarse
        dense = ext[:cells[0] * coarse].reshape(cells[0], coarse, cells[1], coarse, cells[2], coarse).max((1, 3, 5))
        active = packed(maximum_filter(dense, 3, mode=WRAP))
        light = np.empty(cells + (3,), dtype='f')
        native('vistaclouds').glow(nx, ny, nz, F(self.dx), ptr(ext), ptr(self.depth), cells[2], cells[1], cells[0], paths, F(thin), ptr(active), seed, ptr(light))
        on = (active > 0).astype('f')
        weight = gaussian_filter(on, 0.7, mode=WRAP) + 1e-6
        return packed(np.stack([gaussian_filter(light[..., i] * on, 0.7, mode=WRAP) / weight * on for i in range(3)], -1))

    def look(self, dirs, eye, pixels, start=0., stop=1e9, **shape):
        """Alpha, distance and four kinds of light for each ray. `pixels` is the angle one pixel covers."""
        if not shape.keys() <= SHAPE.keys():
            raise ValueError(f'unknown cloud setting {set(shape) - set(SHAPE)}')
        dirs = packed(dirs)
        pixels, start, stop = [packed(np.broadcast_to(np.asarray(a, dtype='f'), dirs.shape[:-1])) for a in (pixels, start, stop)]
        spec, eye = np.array([*self.sun, *{**SHAPE, **shape}.values()], dtype='f'), packed(eye).copy()
        out = np.empty(dirs.shape[:-1] + (6,), dtype='f')
        nx, ny, nz = self.size
        cz, cy, cx = self.light.shape[:3]
        native('vistaclouds').look(ct.c_long(start.size), ptr(dirs), ptr(eye), ptr(pixels), ptr(start), ptr(stop), nx, ny, nz, F(self.dx), ptr(self.water), ptr(self.smooth),
                                   ptr(self.depth), cx, cy, cz, ptr(self.light), ptr(spec), F(self.ext), ptr(out))
        return out


def tinted(seen, sun, sky, ground):
    """Colour times alpha, from what look() saw."""
    return (seen[..., 2:3] + seen[..., 3:4]) * np.asarray(sun) + seen[..., 4:5] * np.asarray(sky) + seen[..., 5:6] * np.asarray(ground)


def curtains(dirs, sheets, steps=170):
    """Green, violet and hazy light of an aurora. Sheets are Curtain records from vistaclouds.cpp, in kilometres."""
    dirs, sheets = packed(dirs), packed(sheets)
    out = np.empty_like(dirs)
    native('vistaclouds').aurora(ct.c_long(dirs.size // 3), ptr(dirs), len(sheets), ptr(sheets), steps, ptr(out))
    return out

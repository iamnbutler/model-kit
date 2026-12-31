"""Fir valley: a horned grey wall above timbered hills, seen from a grassy brow."""

import numpy as np
from scipy.ndimage import gaussian_filter

from vistaland import MOSS, PALE, PINE, SLATE, SNOW, SOIL, Wall, chisel, peaks, polar_slope, turf, valley
from vistamath import bearing, lerp, noise, polar, rgb, sample, step, turn
from vistascene import EYE, Scene, skylight, slope

LAYERS = 'Horned wall', 'High timber', 'Middle hills', 'Valley crags', 'Far side of the brow', 'Near firs'
SUN = -128, 36
# The valley is 16 km across. Bring it down to the size of the kit's trees and stand on one of its spurs.
ACROSS, UP = 1 / 7.5, 1 / 6
CELL = 16000 / 2048 * ACROSS
LOOKOUT = dict(x=-460.2, y=547.9, z=86.9, yaw=-17.2)
SUMMITS = (-900, 200, 900, 0.75), (1900, -100, 700, 0.45), (-3300, 0, 800, 0.4), (3900, 300, 900, 0.5)
FIRS = {('lb-silver-fir', 'distant'): (0.40, 1.1), ('lb-blue-spruce', 'distant'): (0.20, 0.92), ('mb-fellside-pine', None): (0.30, 1.12),
        ('lb-golden-larch', 'distant'): (0.07, 0.95), ('tw-silver-birch', None): (0.03, 0.8)}
# Kind, bearing, distance and height of the trees that frame the view.
STAND = [
    ('mb-fellside-pine', -14.4, 86, 13.4), ('mb-fellside-pine', -11.6, 101, 10.8), ('lb-golden-larch', -17.6, 96, 11.0), ('lb-silver-fir', -20.4, 84, 12.4),
    ('lb-silver-fir', -23, 97, 14.0), ('lb-blue-spruce', -9.7, 112, 8.4), ('lb-silver-fir', -27, 88, 12.4), ('lb-silver-fir', -33, 102, 14.2),
    ('lb-blue-spruce', -38, 90, 12.0), ('lb-golden-larch', -43, 101, 12.4), ('lb-silver-fir', -49, 95, 13.0), ('mb-fellside-pine', 16.2, 92, 12.2),
    ('lb-silver-fir', 19.6, 99, 11.6), ('lb-silver-fir', 21.9, 99, 13.0), ('lb-golden-larch', 13.6, 113, 8.2), ('lb-silver-fir', 27, 90, 13.4),
    ('lb-blue-spruce', 32, 103, 12.0), ('lb-silver-fir', 37, 93, 12.8), ('lb-golden-larch', 42, 100, 11.8), ('lb-silver-fir', 48, 91, 13.4)]
CRAGS = 'mb-greywacke-outcrop', 'lb-gneiss-cleft', 'lb-tor-of-stones', 'tw-standing-crag'


def hills():
    """The scaled valley, how rocky each place is, and the facet edges on the rock."""
    h = gaussian_filter(valley(), 1.8) * UP
    steep = step(0.82, 1.2, np.hypot(*np.gradient(gaussian_filter(h, 5), CELL)))
    cut, edges = chisel(h, CELL, 13., 0.13)
    return (h * (1 - steep) + cut * steep).astype('f'), steep, edges * steep


def fir_valley(view):
    scene = Scene(view, LAYERS, [60, 104, 150, 330, 760, 1520, 3800], SUN, (2.25, 1.84, 1.24),
                  skylight(SUN, (0.09, 0.22, 0.55), (0.42, 0.55, 0.72), (0.45, 0.30, 0.16), (0.06, 0.07, 0.04)), seed=29)
    heights, steep, edges = hills()

    def look(grid, x, y):
        x, y = turn(x, y, LOOKOUT['yaw'])
        return sample(grid, (x + LOOKOUT['x'] + 8000 * ACROSS) / CELL, (y + LOOKOUT['y']) / CELL)

    def ground(x, y):
        r, b = np.hypot(x, y), bearing(x, y)
        far = look(heights, x, y) - LOOKOUT['z'] + EYE + 0.7 * noise(x / 24, y / 24, octaves=3, seed=41)
        side = step(7, 26, np.abs(b)) * (1 + 0.35 * (b < 0))
        brow = -0.6 - 5.5 * np.clip((r - 66) / 70, 0, 1.6)**1.6 * (1 - 0.8 * side) + 0.45 * noise(x / 13, y / 13, octaves=3, seed=44)
        brow += side * (6.5 + 2.5 * noise(b / 14, b * 0, octaves=2, seed=43)) * step(64, 125, r)
        return brow + (far - brow) * step(122, 205, r)

    def grass(x, y, z, r):
        fine, lean = noise(x / 9, y / 9, octaves=4, seed=51), slope(ground, x, y)
        c = lerp(turf(x, y, r), SOIL, np.clip((lean - 0.92 - 0.3 * fine) * 2.6, 0, 1) * 0.42)
        edge = look(edges, x, y)
        rock = lerp(SLATE * (1 + 0.22 * fine)[..., None], PALE, np.clip(edge, 0, 1) * 0.8) * (1 - 0.45 * np.clip(-edge, 0, 1))[..., None]
        rock = lerp(rock, MOSS, step(0.75, 0.35, lean) * 0.8)
        return lerp(c, rock, step(0.35, 0.65, np.where(r > 150, look(steep, x, y), 0) + 0.2 * fine))

    scene.land('ground', ground, grass, 58, 1530, 1900, bump=[(1.1, 0.09), (7, 0.35)])

    wall = Wall(peaks(SUMMITS), 1650, 3700, 820, turn=8)

    def timberline(x, y):
        return 205 + 120 * noise(x / 160, y / 160, octaves=4, seed=81)

    def rock(x, y, z, r):
        broad, fine, lean, edge = noise(x / 160, y / 160, octaves=4, seed=81), noise(x / 40, y / 40, octaves=3, seed=82), polar_slope(x, y, z), wall.edge(x, y)
        along = r * np.radians(bearing(x, y))
        c = lerp(SLATE * (1.02 + 0.26 * broad + 0.10 * fine)[..., None], PALE, 0.50 * np.clip(edge, 0, 1)) * (1 - 0.34 * np.clip(-edge, 0, 1))[..., None]
        # Beds dip across the range. Strokes run down the faces.
        bed = noise(along / 260, (z + 0.34 * along + 26 * noise(along / 190, z / 120, octaves=3, seed=84)) / 17, octaves=3, seed=85)
        run = noise(along / 7.5, z / 46, octaves=4, seed=86) * np.clip(lean, 0.3, 1.4)
        c = c * (1 + 0.17 * bed + 0.15 * run + 0.10 * noise(along / 24, z / 20, octaves=3, seed=87))[..., None]
        c = lerp(c, rgb(132, 118, 112), 0.42 * step(0.12, 0.55, noise(along / 420, (z + 0.34 * along) / 70, octaves=3, seed=88)))
        c = lerp(c, MOSS * 0.9, np.clip((225 + 90 * broad - z) / 80, 0, 1) * np.clip((1.35 - lean) * 2.4, 0, 1))
        c = lerp(c, PINE * 1.25, np.clip((timberline(x, y) + 46 * fine - z) / 40, 0, 1) * np.clip((1.6 - lean) * 3, 0, 1))
        ledges = np.clip((1.85 + 0.95 * np.clip((z - 380) / 260, 0, 1) - lean + 0.40 * fine) * 2.4, 0, 1)
        return lerp(c, SNOW, np.clip((z - 290 - 120 * broad) / 70, 0, 1) * ledges)

    scene.land('wall', wall, rock, 1650, 3700, 1500, bump=[(16, 1.1), (5.5, 0.42)], around=False, dense=1.15)

    # Timber keeps off the clearings, the crags and the high tops.
    def wooded(x, y, r):
        lean, z = slope(ground, x, y), ground(x, y)
        thick = np.clip((0.13 - noise(x / 85, y / 85, octaves=3, seed=61)) * 5, 0, 1) * np.clip((1.2 - lean) * 4, 0, 1)
        thick *= np.clip((62 + 10 * noise(x / 40, y / 40, seed=63) - z) / 18, 0, 1)
        return (0.03 * (lean < 0.9) * (z < 52) + 0.9 * thick) * step(150, 215, r)

    def tall(x, y, r, rng):
        return (0.76 + 0.5 * rng.random(len(x)) + 0.15 * noise(x / 30, y / 30, octaves=2, seed=64)) * 8.6

    paint = dict(sat=1.08, value=1.12)
    firs = {scene.kit(*key, **paint): share for key, share in FIRS.items()}
    for near, far, gap, seed in ((150, 800, 4.4, 1), (800, 1520, 5.8, 2)):
        scene.mix(firs, *scene.spots(ground, near, far, gap, wooded, tall, seed), seed)
    x, y, z, h = scene.spots(wall, 1655, 2700, 13., lambda x, y, r: 0.8 * np.clip((timberline(x, y) - wall(x, y)) / 60, 0, 1), lambda x, y, r, rng: rng.uniform(9, 15, len(x)), 7)
    scene.put(scene.kit('tw-mountain-spruce'), x, y, z - 0.3, h, tint=PINE / PINE.mean() * 0.9, wide=(0.9, 1.12))

    def rocky(x, y, r):
        return np.clip((noise(x / 70, y / 70, octaves=2, seed=77) - 0.2) * 6, 0, 1) * (0.14 * np.clip((slope(ground, x, y) - 0.7) * 4, 0, 1) + 0.3 * np.clip((ground(x, y) - 50) / 14, 0, 1))

    x, y, z, h = scene.spots(ground, 150, 1520, 8., rocky, lambda x, y, r, rng: rng.uniform(3.5, 12, len(x)) * np.clip(r / 350, 0.5, 1.5), 9)
    scene.mix({scene.kit(key, sat=0.9): (1, 1) for key in CRAGS}, x, y, z - 0.4 * h, h, 9, lean=0.14, vary=0.1)

    for key, b, r, h in STAND:
        x, y = polar([b], [r])
        scene.put(scene.kit(key, **paint), x, y, ground(x, y) - 0.25, h, tint=np.ones(3) * scene.rng.uniform(0.9, 1.1), wide=(0.95, 1.1))
    tufts = {scene.kit('lb-moor-heather', 'distant', sat=1.05): (0.20, 0.55), scene.kit('tw-grass-tussock', sat=0.95): (0.30, 0.62),
             scene.kit('lb-fine-fescue', 'distant', sat=0.95): (0.34, 0.5), scene.kit('lb-lupine'): (0.05, 0.95),
             scene.kit('mb-oxeye-daisies'): (0.05, 0.6), scene.kit('lb-creeping-juniper', 'distant'): (0.06, 0.55)}
    spots = scene.spots(ground, 60, 150, 1.25, lambda x, y, r: np.clip(0.34 + 0.9 * noise(x / 12, y / 12, octaves=3, seed=91), 0, 0.9), lambda x, y, r, rng: rng.uniform(0.7, 1.25, len(x)), 11)
    scene.mix(tufts, *spots, 11, patch=9., vary=0.2, sink=0.05)
    spots = scene.spots(ground, 150, 420, 4.2, lambda x, y, r: 0.35 * np.clip(0.3 + noise(x / 22, y / 22, octaves=3, seed=92), 0, 1), lambda x, y, r, rng: rng.uniform(0.8, 1.7, len(x)), 12)
    scene.mix({scene.kit('mb-fellside-shrub'): (0.4, 1.4), 'lb-creeping-juniper-distant': (0.6, 0.9)}, *spots, 12, vary=0.2)
    return scene.mist(haze=2.0e-4, scale=560., dens=0.010, level=-15., thick=12., cell=105., level2=120., thick2=70., dens2=0.0036, from2=1300., cell2=420.)

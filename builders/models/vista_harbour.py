"""Harbour town: kit houses climb a hill above moored ships as the lamps come on."""

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from vistaland import chisel, peaks
from vista_firs import SUMMITS
from vistamath import bearing, lerp, noise, polar, rgb, sample, step
from vistascene import Scene, skylight

LAYERS = 'Headlands', 'Hilltop', 'Upper terraces', 'Lower terraces', 'Ships and quay', 'Near water'
SUN = -116, 8
STONE, EARTH, GRASS, SHADE = rgb(168, 146, 118), rgb(120, 92, 70), rgb(104, 118, 62), rgb(58, 84, 58)
LIT = dict(lit=5.6, out=0.36, sat=1.08, value=1.12)
TERRACES = ['tw-ochre-tile-terrace', 'tw-cream-terrace-house', 'tw-apricot-terrace-house', 'tw-honey-terrace-house', 'tw-teal-door-terrace',
            'tw-teal-shutter-terrace', 'tw-ochre-slate-terrace', 'tw-corner-terrace-house']
LODGINGS = [('coast-pensione', 'distant'), ('coast-pensione', 'rose'), ('coast-pensione', 'ochre'), ('town-villa', None), ('town-apartments', None), ('beck-river-inn', 'distant')]
COTTAGES = ['tw-red-gable-cottage', 'tw-blue-gable-cottage', 'tw-plum-gable-cottage', 'tw-terracotta-gable-cottage', 'tw-forest-cottage']
# Kind, state, bearing, distance up from the quay, height, turn.
LANDMARKS = [('coast-belfry', 'distant', -4.6, 112, 27., 0), ('wk-parish-chapel', 'distant', -1.0, 118, 12.5, 20), ('tw-copper-dome-observatory', 'distant', 17.5, 108, 13., 0),
             ('wk-slender-bell-tower', None, -26, 98, 25., 0), ('tw-clock-tower-town-hall', 'distant', 4.6, 17, 10.5, 0),
             ('wk-round-corner-tower', None, 40, 60, 19., 0), ('wk-slender-bell-tower', None, 46, 80, 22., 0)]
SHIPS = [('wk-merchantman', -8.2, 158, 18), ('wk-kestrel', 10.4, 164, 192), ('wk-castle-cog', 21.5, 127, 150), ('wk-merchantman', 33, 120, 30), ('wk-castle-cog', -42, 112, 10)]
BOATS = [(-1.2, 146), (1.9, 178), (3.6, 139), (5.4, 184), (-3.6, 186), (-12.2, 150), (15.2, 142), (17.4, 172), (-20, 126), (24, 160), (28, 112), (-29, 130),
         (-36, 110), (38, 136), (46, 116), (-48, 122), (0.2, 190), (7.0, 150)]
HILLS = (-3.5, 10.5, 45), (18, 9, 31), (-27, 11, 36), (41, 13, 30), (-50, 10, 26)


def shore(b):
    return 198 - 62 * step(14, 52, np.abs(b - 2)) + 7 * noise(b / 11, b * 0, octaves=2, seed=3)


def rise(b):
    return 7 + sum(tall * np.exp(-((b - middle) / wide)**2) for middle, wide, tall in HILLS)


def harbour(view):
    scene = Scene(view, LAYERS, [36, 118, 176, 232, 300, 900, 3800], SUN, (2.35, 1.42, 0.74),
                  skylight(SUN, (0.085, 0.150, 0.40), (0.42, 0.40, 0.60), (0.95, 0.52, 0.28), (0.04, 0.06, 0.10)), el=(-8.6, 21.), shore=lambda b: shore(b) - 0.5, seed=50)
    rng = np.random.default_rng(4)

    def ground(x, y):
        b, up = bearing(x, y), np.hypot(x, y) - shore(bearing(x, y))
        t, hill = np.clip((up - 10) / 135, 0, 1.6), rise(b)
        h = 1.55 + hill * np.sin(np.clip(t, 0, 1) * np.pi / 2)**1.25 - hill * 0.35 * np.clip(t - 1, 0, 1)**1.5
        return np.where(up < 0, -60., h + np.where(up > 12, 0.7 * noise(x / 16, y / 16, octaves=3, seed=6), 0)).astype('f')

    def earth(x, y, z, r):
        up = r - shore(bearing(x, y))
        c = lerp(SHADE, GRASS, np.clip(0.5 + 0.8 * noise(x / 12, y / 12, octaves=4, seed=7), 0, 1))
        c = lerp(c, EARTH, np.clip(noise(x / 20, y / 20, octaves=3, seed=8) * 1.6, 0, 0.6))
        return lerp(c, STONE * 0.8, step(16, 9, up) * step(-3, 0, up))

    def on_quay(b, up):
        """A point `up` metres inland from the quay at bearing b."""
        b = np.atleast_1d(np.asarray(b, dtype=float))
        return *polar(b, shore(b) + up), b

    scene.land('ground', ground, earth, 62, 900, 1500, bump=[(1.5, 0.08)])
    scene.land('water', lambda x, y: np.where(np.hypot(x, y) < shore(bearing(x, y)) + 2.5, 0, -6).astype('f'), lambda x, y, z, r: rgb(16, 82, 104),
               36, 240, 240, around=False, dense=0.35, overlap=1., material=scene.material('water', kind='water', rough=0.035))
    range_ = peaks(SUMMITS)[0]
    range_ = (0.45 * chisel(range_, 12000 / 2048, 90., 0.12)[0] + 0.55 * gaussian_filter(range_, 2))[:, ::-1] * 0.115 - 6

    def headland(x, y):
        across, away = np.clip((bearing(x, y) + 64) / 128, 0, 1), np.clip((np.hypot(x, y) - 950) / 2700, 0, 1)
        return sample(range_, across * (range_.shape[1] - 1), away * (range_.shape[0] - 1))

    scene.land('headland', headland, lambda x, y, z, r: lerp(rgb(60, 84, 76), rgb(96, 92, 104), step(120, 260, z + 50 * noise(x / 120, y / 120, seed=9))),
               950, 3650, 700, around=False, bump=[(30, 3.)])

    # A ridge behind the viewer keeps the last sun off the lower town.
    a = np.radians(SUN[0])
    along = np.linspace(-1500, 1500, 121)
    line = 620 * np.array([np.sin(a), np.cos(a)]) + along[:, None] * np.array([np.cos(a), -np.sin(a)])
    crest = 17 + 620 * np.tan(np.radians(SUN[1])) + 9 * noise(along / 160, along * 0, octaves=3, seed=2)
    i = np.arange(120)
    scene.mesh('ridge', np.concatenate([np.c_[line, crest], np.c_[line, crest * 0 - 20]]), np.stack([i, i + 1, i + 122, i + 121], -1), np.full((242, 3), 0.05), 'ground', -1)

    # Rows of houses follow the contours. Gaps open into steps and gardens higher up.
    terraces = [scene.kit(k, 'distant', **LIT) for k in TERRACES]
    lodgings, cottages = [scene.kit(*k, **LIT) for k in LODGINGS], [scene.kit(k, **LIT) for k in COTTAGES]
    width = {**dict.fromkeys(terraces, 6.3), **dict.fromkeys(lodgings, 9.6), **dict.fromkeys(cottages, 6.)}
    lots = []
    for row, up in enumerate((17, 31, 45, 59, 74, 89, 105, 122, 140)):
        b = -55.
        while b < 55:
            r = float(shore(np.array([b]))[0]) + up
            kind = terraces if rng.random() < (0.72 if row < 3 else 0.5) else lodgings if rng.random() < 0.42 else cottages
            name = rng.choice(kind)
            half = np.degrees(width[name] * 0.5 / r)
            b += half
            hill = float(rise(b))
            full = (0.93 - 0.055 * row) * (0.55 + 0.45 * min(hill / 40, 1)) * (1 if row < 2 else step(9, 24, hill))
            x, y = polar([b], [r + rng.uniform(-1.2, 1.2)])
            if rng.random() < full:
                front = 1 - 3.4 / r
                scene.put(name, x, y, ground(x * front, y * front) - 0.35, scene.heights[name] * rng.uniform(0.97, 1.06), yaw=-b + rng.normal(0, 3.5))
                lots.append((x[0], y[0]))
            b += half + np.degrees((0.15 if rng.random() < 0.62 else rng.uniform(1.5, 6)) / r)
    for key, state, b, up, tall, turned in LANDMARKS:
        x, y, _ = on_quay(b, up)
        scene.put(scene.kit(key, state, **LIT), x, y, ground(x, y) - 0.5, tall, yaw=turned - b)

    # Quay wall, street lamps and lamps on the steps.
    wall = scene.kit('wk-granite-quay', sat=0.95)
    x, y, b = on_quay(np.arange(-55, 55, 0.72), -0.4)
    scene.put(wall, x, y, 0.15, 2.35, yaw=-b, wide=(1.12, 1.12))
    post = scene.kit('beck-gas-standard', lit=26., out=-1.)
    x, y, b = on_quay(np.arange(-54, 54, 3.1), 4.)
    scene.put(post, x, y, 1.5, 3.9)
    front = 1 - 0.6 / np.hypot(x, y)
    glow = [np.stack([x * front, y * front, np.full(len(b), 4.9)], -1)]
    for up in (24.5, 38.5, 52.5, 67, 82, 97):
        b = np.arange(-52, 52, 4.4) + rng.uniform(-1.6, 1.6, 24)
        b = b[rise(b) > 13]
        x, y, _ = on_quay(b, up)
        z = ground(x, y)
        scene.put(post, x, y, z - 0.1, 3.7)
        glow.append(np.stack([x, y, z + 3.4], -1))
    scene.lamps(np.concatenate(glow), 520.)

    apart = cKDTree(np.array(lots))
    trees = {scene.kit('coast-column-cypress', 'distant', sat=1.05): (0.34, 1.05), scene.kit('tw-deep-green-broadleaf'): (0.26, 0.85), scene.kit('coast-lemon-tree', 'distant'): (0.14, 0.5),
             scene.kit('beck-square-elm', 'distant'): (0.14, 1.05), scene.kit('lb-silver-fir', 'distant'): (0.12, 1.1)}

    def garden(x, y, r):
        clear = (r - shore(bearing(x, y)) > 21) & (apart.query(np.stack([x, y], -1))[0] > 5.2)
        return 0.62 * clear * np.clip(0.55 + noise(x / 22, y / 22, octaves=2, seed=12), 0.12, 1)

    scene.mix(trees, *scene.spots(ground, 130, 520, 4.4, garden, lambda x, y, r, rng: rng.uniform(6, 10.5, len(x)), 5), 5)

    # The mole and its light
    b = np.linspace(-34, -15.2, 64)
    r = np.interp(b, [-34, -26, -15.2], [172, 146, 124])
    for out, turned in ((0, 14), (3.4, 194)):
        scene.put(wall, *polar(b, r + out), 0.35, 2.6, yaw=turned - b, wide=(1.2, 1.2))
    x, y = polar([-15.6], [126])
    scene.put(scene.kit('wk-lighthouse', 'red', **LIT), x, y, 1.2, 15.5, yaw=20)
    scene.lamps(np.array([[x[0], y[0], 14.6]]), 5200., (1., 0.72, 0.38), 0.4)
    rocks = [scene.kit(k, sat=0.85, value=0.8) for k in ('lb-gneiss-cleft', 'lb-glacial-erratic', 'mb-greywacke-outcrop')]
    for i in range(120):
        j = rng.integers(0, 64)
        scene.put(rocks[i % 3], *polar([b[j]], [r[j] + 1.7 + rng.normal(0, 2.4)]), -0.9 + rng.uniform(-0.3, 0.5), rng.uniform(1.2, 2.6), lean=0.3)
    for key, b, r, turned in SHIPS:
        scene.put(scene.kit(key, sat=1.05, value=1.1), *polar([b], [r]), -0.1, yaw=turned)
    boats = [scene.kit(k, sat=1.05, value=1.1) for k in ('wk-fishing-boat', 'coast-far-sail', 'wk-canopy-trader', 'wk-fishing-boat')]
    for i, (b, r) in enumerate(BOATS):
        name = boats[i % 4]
        scene.put(name, *polar([b], [r]), -0.02, scene.heights[name] * (1.35 if 'sail' in name else 1.15), yaw=rng.uniform(0, 360))
    return scene.mist(sky=(0.55, 0.45, 0.60), up=(0.18, 0.25, 0.52), beam=0.20, haze=4.4e-4, scale=170., dens=0.0004, level=2., thick=7., cell=60., sharp=0.5, g=0.62,
                      level2=26., thick2=26., dens2=0.0030, from2=620., cell2=220.)

"""Red canyon: banded buttes and an arch above a dry river, with the sun low on the left."""

import numpy as np

from vistaland import Crag
from vistamath import bearing, lerp, noise, polar, rgb, step
from vistascene import Scene, skylight, slope

LAYERS = 'Far mesas', 'Blue buttes', 'Great buttes', 'Canyon floor', 'Sage flats', 'Near rocks'
SUN = -78, 24
SAND, DUST, RUST, CLAY = rgb(214, 142, 88), rgb(232, 182, 128), rgb(172, 84, 54), rgb(140, 66, 52)
# Beds from the foot of a butte upwards, as (thickness in metres, colour). Thin shales weather to slopes, the thick
# sandstone stands as a cliff, and a pale hard bed caps it.
BEDS = [(5, rgb(150, 74, 56)), (3, rgb(206, 128, 84)), (6, rgb(166, 78, 54)), (2, rgb(228, 172, 124)), (5, rgb(178, 88, 58)), (3, rgb(198, 116, 74)), (30, rgb(204, 100, 60)),
        (2, rgb(150, 72, 52)), (4, rgb(222, 146, 98)), (2.5, rgb(164, 80, 56)), (9, rgb(214, 124, 76)), (2, rgb(156, 76, 54)), (40, rgb(236, 184, 134))]
# Profiles run from the scree at the foot to a cliff with a hard cap.
MESA = [(0, 1.75), (0.10, 1.48), (0.24, 1.20), (0.33, 1.06), (0.36, 1.0), (0.62, 0.97), (0.64, 0.93), (0.90, 0.91), (0.93, 0.95), (1, 0.94)]
SPIRE = [(0, 2.3), (0.12, 1.75), (0.30, 1.22), (0.40, 1.0), (0.66, 0.88), (0.70, 0.80), (0.94, 0.70), (1, 0.66)]
NOTCHES = (0.44, 0.05, 0.012), (0.55, 0.04, 0.010), (0.70, 0.07, 0.012), (0.80, 0.045, 0.010), (0.915, 0.06, 0.010)
# Bearing, distance, half-widths, height, profile, turn.
BUTTES = [
    (-15.5, 455, (40, 28), 64, MESA, 10), (-8.6, 520, (9, 8), 58, SPIRE, 0), (13.8, 505, (47, 30), 80, MESA, -14), (21.5, 430, (10, 9), 55, SPIRE, 0),
    (-31, 470, (62, 40), 70, MESA, 25), (-45, 410, (28, 24), 60, MESA, 0), (34, 540, (66, 42), 84, MESA, 8), (48, 450, (24, 18), 58, SPIRE, 0),
    (1.6, 1020, (58, 40), 92, MESA, 0), (-21.5, 1150, (120, 70), 98, MESA, 12), (7.2, 1240, (20, 17), 96, SPIRE, 0), (25.5, 1180, (130, 80), 104, MESA, -8),
    (-38, 1250, (130, 80), 108, MESA, 0), (43, 1300, (150, 90), 110, MESA, 0), (-52, 1200, (90, 60), 100, MESA, 0), (-6.8, 1450, (74, 50), 106, MESA, 0), (14.5, 1500, (60, 44), 104, MESA, 0)]


def banded(v, edge, up, seed=0):
    """Colour by bed, with bleached ledges, dark varnish running down the faces and dust on anything flat."""
    x, y, z = v.T
    dip = z + 8 + 4 * noise(x / 160, y / 160, octaves=2, seed=5 + seed) + 0.9 * noise(x / 14, y / 14, z / 5, octaves=3, seed=6)
    tops = np.cumsum([t for t, _ in BEDS])
    i = np.minimum(np.searchsorted(tops, dip), len(BEDS) - 1)
    colours = np.array([c for _, c in BEDS])
    c = lerp(colours[i], colours[np.minimum(i + 1, len(BEDS) - 1)], step(0.7, 0., tops[i] - dip))
    c = c * (1 + 0.13 * noise(x / 9, y / 9, z / 2.4, octaves=4, seed=7) + 0.10 * noise(x / 40, y / 40, z / 40, octaves=3, seed=8))[..., None]
    streak = step(0.18, 0.62, noise(x / 5, y / 5, z / 46, octaves=3, seed=9)) * step(0.5, 0.2, up)
    c = lerp(c, CLAY * 0.62, 0.42 * streak)
    c = lerp(c, DUST, 0.55 * np.clip(edge, 0, 1)) * (1 - 0.30 * np.clip(-edge, 0, 1))[..., None]
    return lerp(c, SAND * 1.02, step(0.52, 0.86, up) * 0.85).astype('f')


def canyon(view):
    scene = Scene(view, LAYERS, [56, 108, 190, 330, 780, 1600, 4200], SUN, (4.0, 2.75, 1.62),
                  skylight(SUN, (0.13, 0.28, 0.60), (0.50, 0.48, 0.50), (0.8, 0.50, 0.26), (0.20, 0.12, 0.08)), seed=11)

    def river(y):
        return 26 * np.sin(y / 95 + 0.4) + 13 * np.sin(y / 41 + 2) + 0.05 * y

    def floor(x, y):
        r, b = np.hypot(x, y), bearing(x, y)
        side = step(9, 30, np.abs(b))
        h = -1.0 - 9.5 * step(66, 190, r) * (1 - 0.55 * side) + side * 4.5 * step(60, 110, r) * step(330, 170, r)
        h += 2.4 * noise(x / 70, y / 70, octaves=4, seed=2) * step(60, 160, r) + 0.35 * noise(x / 9, y / 9, octaves=3, seed=3)
        bed = np.abs(x - river(y)) / (9 + 0.012 * r)
        return h - 3.4 * np.exp(-bed**4) * step(105, 175, r) + 26 * step(1300, 2600, r) * (0.5 + noise(x / 420, y / 420, octaves=3, seed=4))

    def sand(x, y, z, r):
        broad, fine = noise(x / 60, y / 60, octaves=3, seed=12), noise(x / 6, y / 6, octaves=4, seed=13)
        c = lerp(SAND, DUST, np.clip(0.42 + 0.8 * broad, 0, 1)) * (1 + 0.11 * fine)[..., None]
        c = lerp(c, RUST, np.clip((slope(floor, x, y) - 0.30) * 2.6 + 0.35 * noise(x / 24, y / 24, octaves=3, seed=14), 0, 0.65))
        bed = np.abs(x - river(y)) / (9 + 0.012 * r)
        c = lerp(c, rgb(238, 206, 160), 0.8 * np.exp(-bed**4) * step(105, 175, r))
        ripple = noise(x / 1.1, y / 3.6, octaves=2, seed=15) * np.clip(120 / r, 0, 1)
        return c * (1 + 0.10 * ripple)[..., None]

    scene.land('floor', floor, sand, 54, 4100, 1700, bump=[(0.9, 0.07), (6, 0.25)])
    for i, (b, r, size, tall, profile, turned) in enumerate(BUTTES):
        x, y = polar([b], [r])
        crag = Crag((x[0], y[0]), size, tall, profile, seed=31 + i, turn=turned, base=-12, rough=0.20, flutes=0.075, beds=NOTCHES, facet=9. if r < 800 else 17., dome=0.02)
        scene.crag(crag, lambda v, edge, up, i=i: banded(v, edge, up, i), material='sandstone', bump=((2.6, 0.22), (0.7, 0.05)))

    # The kit's own buttes, hoodoos and arch stand closest.
    paint = dict(sat=1.02, value=1.02)
    near = [('lb-mesa-butte', None, -20.5, 215, 25, 20), ('lb-red-rock-arch', None, 5.6, 262, 21, -16), ('lb-desert-hoodoo', None, -11.2, 178, 13, 0), ('lb-desert-hoodoo', None, -13.4, 190, 17, 70),
            ('lb-desert-hoodoo', None, 19.6, 162, 15, 30), ('lb-desert-hoodoo', None, 22, 176, 20, 140), ('lb-mesa-butte', None, 31, 215, 34, 200), ('lb-desert-hoodoo', None, -34, 160, 16, 10),
            ('lb-mesa-butte', None, -44, 190, 28, 90), ('lb-red-rock-arch', None, 45, 190, 20, 30), ('lb-desert-hoodoo', None, 38, 150, 14, 80)]
    for key, state, b, r, tall, turned in near:
        x, y = polar([b], [r])
        scene.put(scene.kit(key, state, **paint), x, y, floor(x, y) - 0.04 * tall, tall, yaw=turned)
    stones = {scene.kit('lb-desert-hoodoo', **paint): (0.25, 1.2), scene.kit('lb-wind-shelter', **paint): (0.35, 1.), scene.kit('lb-mesa-butte', **paint): (0.4, 0.9)}

    def scattered(x, y, r):
        return 0.5 * step(0.12, 0.5, noise(x / 34, y / 34, octaves=2, seed=21)) * (np.abs(x - river(y)) > 14)

    scene.mix(stones, *scene.spots(floor, 96, 700, 15., scattered, lambda x, y, r, rng: rng.uniform(1.2, 4.2, len(x)) * np.clip(r / 260, 0.55, 1.8), 3), 3, lean=0.05, vary=0.08, warm=0.3, sink=0.25)

    # Sage and dry grass gather on the flats and beside the river.
    sage = {scene.kit('coast-headland-scrub', 'distant', sat=0.72, value=1.5): (0.45, 1.), scene.kit('lb-creeping-juniper', 'distant', sat=0.75, value=1.05): (0.25, 0.7),
            scene.kit('lb-blue-oat-grass', 'dry', sat=0.9, value=1.1): (0.3, 1.)}

    def brush(x, y, r):
        beside = np.exp(-((np.abs(x - river(y)) - 17) / 9)**2) * step(110, 170, r)
        return np.clip(0.10 + 0.55 * noise(x / 22, y / 22, octaves=3, seed=23) + 0.5 * beside, 0, 0.75) * (slope(floor, x, y) < 0.5)

    scene.mix(sage, *scene.spots(floor, 60, 210, 2.6, brush, lambda x, y, r, rng: rng.uniform(0.6, 1.35, len(x)), 4), 4, patch=16., vary=0.2, warm=0.6, sink=0.05)
    scene.mix(sage, *scene.spots(floor, 210, 700, 6., brush, lambda x, y, r, rng: rng.uniform(1.1, 2.3, len(x)), 5), 5, patch=30., vary=0.2, warm=0.6, sink=0.05)
    return scene.mist(sky=(0.70, 0.58, 0.54), up=(0.34, 0.44, 0.66), beam=0.13, haze=1.8e-4, scale=420., dens=0.0006, level=2., thick=16., cell=170., g=0.68)

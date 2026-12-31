"""Castle ridge: World Kit towers and walls on a crag above a village and its fields."""

import numpy as np

from vistaland import DEEP, MOSS, TURF, Crag, turf
from vistamath import bearing, lerp, noise, polar, rgb, step
from vistascene import Scene, skylight, slope

LAYERS = 'Blue hills', 'Far fields', 'Castle rock', 'Village', 'Meadow', 'Near bank'
SUN = 84, 27
STONE, SCAR, LANE = rgb(152, 142, 138), rgb(188, 176, 160), rgb(196, 168, 124)
WHEAT, GREEN, PLOUGH, HAY = rgb(214, 184, 96), rgb(118, 146, 66), rgb(150, 112, 78), rgb(188, 178, 98)
ROCK = dict(at=polar([-5.2], [392]), size=(45, 31), tall=41)
COTTAGES = [('wk-cob-cottage', 'distant'), ('wk-rubble-cottage', 'distant'), ('wk-longhouse', 'distant'), ('wk-crosswing-cottage', 'distant'), ('wk-timber-house', 'distant')]
TREES = {('tw-summer-broadleaf', None): (0.30, 1.), ('tw-deep-green-broadleaf', None): (0.24, 1.), ('lb-pasture-oak', 'distant'): (0.22, 1.1), ('beck-square-elm', 'distant'): (0.16, 1.2), ('lb-crabapple', 'summer-distant'): (0.08, 0.7)}


def castle(view):
    scene = Scene(view, LAYERS, [58, 112, 196, 322, 480, 1150, 3900], SUN, (2.75, 2.12, 1.30),
                  skylight(SUN, (0.10, 0.24, 0.58), (0.52, 0.62, 0.72), (0.6, 0.42, 0.22), (0.07, 0.08, 0.05)), seed=17)
    cx, cy = [float(a[0]) for a in ROCK['at']]
    rng = np.random.default_rng(12)

    def lane(x, y):
        """Distance to the lane that winds from the meadow to the village."""
        return np.abs(x - (0.06 * y + 17 * np.sin(y / 47 + 1.2) + 2))

    def ground(x, y):
        r, b = np.hypot(x, y), bearing(x, y)
        side = step(8, 28, np.abs(b))
        h = -1.0 - 6.4 * step(64, 158, r) * (1 - 0.45 * side) + 4 * side * step(60, 105, r) * step(260, 130, r) + 12.5 * step(165, 350, r)
        h += 7 * np.exp(-(((x - cx) / 80)**2 + ((y - cy) / 60)**2)) + 22 * np.exp(-(((b - 17) / 8)**2 + ((r - 520) / 130)**2)) + 14 * np.exp(-(((b + 28) / 9)**2 + ((r - 480) / 130)**2))
        h += (34 + 26 * noise(b / 14, r / 700, octaves=3, seed=4)) * step(430, 1100, r) + 95 * step(1100, 2700, r) * (0.75 + 0.7 * noise(b / 11, r / 900, octaves=4, seed=5))
        return h + 1.6 * noise(x / 52, y / 52, octaves=3, seed=6) * step(70, 160, r) + 0.35 * noise(x / 10, y / 10, octaves=3, seed=7)

    def fields(x, y, z, r):
        c = turf(x, y, r, seed=70)
        # Strips of crops lie across the hills between hedges.
        u, v = x + 14 * noise(x / 120, y / 120, octaves=2, seed=8), y + 0.35 * x + 20 * noise(x / 150, y / 150, octaves=2, seed=9)
        plot, gap = noise(u / 72, v / 104, octaves=1, seed=10, kind='id'), noise(u / 72, v / 104, octaves=1, seed=10, kind='crack')
        crop = np.array([WHEAT, GREEN, HAY, TURF, WHEAT, PLOUGH, GREEN])[np.minimum((plot * 7).astype(int), 6)]
        rows = np.sin((u * np.cos(plot * 9) + v * np.sin(plot * 9)) * 1.9) * np.clip(420 / np.maximum(r, 1) - 0.5, 0, 1)
        crop = crop * (1 + 0.07 * rows + 0.12 * noise(x / 26, y / 26, octaves=3, seed=11))[..., None]
        farmed = step(210, 270, r) * step(0.42, 0.30, slope(ground, x, y, 6.)) * step(2300, 1500, r) * step(0.9, 1.25, np.hypot((x - cx) / 74, (y - cy) / 54))
        c = lerp(c, crop, farmed)
        c = lerp(c, DEEP * 0.72, farmed * step(0.055, 0.03, gap))
        c = lerp(c, DEEP * 0.8, 0.8 * step(1500, 2100, r) * step(-0.1, 0.3, noise(x / 160, y / 160, octaves=3, seed=13)))
        return lerp(c, LANE * (1 + 0.15 * noise(x / 3, y / 3, octaves=3, seed=14))[..., None], step(2.6, 1.5, lane(x, y)) * step(340, 300, r))

    scene.land('ground', ground, fields, 56, 3800, 1900, bump=[(1.1, 0.08), (7, 0.25)])

    rock = Crag((cx, cy), ROCK['size'], ROCK['tall'], [(0, 2.15), (0.18, 1.72), (0.36, 1.34), (0.5, 1.10), (0.72, 0.98), (0.9, 0.92), (1, 0.88)], seed=5, turn=6, base=-3, rough=0.19, flutes=0.10, facet=7., cut=0.85, dome=0.03, joints=(9., 1.1),
                beds=((0.36, 0.05, 0.02), (0.58, 0.05, 0.02), (0.8, 0.05, 0.018)))

    def crag_colour(v, edge, up):
        x, y, z = v.T
        c = STONE * (1 + 0.16 * noise(x / 12, y / 12, z / 4, octaves=4, seed=15) + 0.14 * noise(x / 40, y / 40, z / 3.2, octaves=3, seed=16))[..., None]
        c = lerp(c, SCAR, 0.55 * np.clip(edge, 0, 1)) * (1 - 0.34 * np.clip(-edge, 0, 1))[..., None]
        c = lerp(c, rgb(112, 104, 108), 0.5 * step(0.1, 0.6, noise(x / 6, y / 6, z / 34, octaves=3, seed=17)))
        green = turf(x, y, np.full(len(x), 330.), seed=70)
        return lerp(c, lerp(green, MOSS, 0.3), step(0.46, 0.74, up + 0.16 * noise(x / 9, y / 9, z / 9, octaves=3, seed=18)))

    scene.crag(rock, crag_colour, bump=((1.8, 0.14), (0.5, 0.035)))

    # The castle: a ring of towers and walls around the keep.
    stone = dict(sat=1.0, value=1.14, lit=1.2, out=0.3)
    size = 1.45
    ring = np.radians(np.array([-160, -118, -74, -28, 22, 76, 128, 172]))
    wide = np.array([[35 * np.cos(a), 19.5 * np.sin(a)] for a in ring])
    curtain, drum, square = scene.kit('wk-curtain-wall', **stone), scene.kit('wk-round-corner-tower', **stone), scene.kit('wk-square-wall-tower', 'hipped', **stone)
    top = lambda x, y: rock.top(np.atleast_1d(x), np.atleast_1d(y))
    for i, (x, y) in enumerate(wide):
        nx, ny = wide[(i + 1) % len(wide)]
        length = np.hypot(nx - x, ny - y)
        n = max(2, int(round(length / (2.4 * size))))
        t = (np.arange(n) + 0.5) / n
        px, py = cx + x + (nx - x) * t, cy + y + (ny - y) * t
        facing = np.degrees(np.arctan2(ny - y, nx - x))
        scene.put(curtain, px, py, top(px, py) - 1.6, scene.heights[curtain] * size * 1.05, yaw=facing, wide=(length / n / 2.4 / size / 1.05,) * 2)
        name, tall = (drum, 21. + 3 * (i % 3)) if i % 2 == 0 else (square, 14.5)
        scene.put(name, cx + x, cy + y, top(cx + x, cy + y) - 1.6, tall, yaw=np.degrees(np.arctan2(y, x)) + 90)
    for key, state, dx, dy, tall, turned in (('wk-high-wall-tower', None, -7, 1, 31, 0), ('wk-mage-tower', None, 9, 5, 39, 12), ('wk-church-tower', 'spire', -19, 4, 27, 0), ('wk-castle-barracks', None, 1.5, -2, 14, 8),
                                             ('wk-castle-barracks', None, 19, -1, 12, -20), ('wk-town-gatehouse', None, 24.5, -11, 13.5, 24), ('wk-corner-turret', 'tall-drum', -3, 3, 38, 0)):
        scene.put(scene.kit(key, state, **stone), cx + dx, cy + dy, top(cx + dx, cy + dy) - 0.9, tall, yaw=turned)
    flag = scene.kit('wk-castle-standard')
    for dx, dy, up in ((9, 5, 36), (-7, 1, 29)):
        scene.put(flag, cx + dx, cy + dy, top(cx + dx, cy + dy)[0] + up, 6.5, yaw=30)

    # The village gathers along the lane below, with a chapel, a barn and a mill on the hill.
    lots, homes = [], [scene.kit(*key, lit=2.6, out=0.42, sat=1.05, value=1.12) for key in COTTAGES]
    for _ in range(900):
        x, y = rng.normal(4, 50), rng.uniform(200, 318)
        off, r = float(lane(np.array([x]), np.array([y]))[0]), np.hypot(x, y)
        if not 6.5 < off < 34 or any(np.hypot(x - a, y - b) < 12.5 for a, b in lots) or np.hypot((x - cx) / 72, (y - cy) / 52) < 1 or len(lots) >= 44:
            continue
        lots.append((x, y))
        z = float(ground(np.array([x], dtype='f'), np.array([y], dtype='f'))[0])
        name = homes[rng.integers(len(homes))]
        scene.put(name, x, y, z - 0.5, scene.heights[name] * rng.uniform(1.0, 1.15), yaw=rng.choice([0, 90, 180]) + rng.normal(0, 14) - bearing(x, y))
    for key, state, b, r, tall, turned in (('wk-parish-chapel', 'distant', 6.8, 262, 12.5, 30), ('wk-tithe-barn', 'distant', 11.8, 300, 9.5, -20), ('wk-tower-windmill', None, 13.6, 505, 22., 12), ('wk-tower-windmill', None, -31, 402, 19., -20)):
        x, y = polar([b], [r])
        lots.append((x[0], y[0]))
        scene.put(scene.kit(key, state, lit=2.6, sat=1.05, value=1.12), x, y, ground(x, y) - 0.4, tall, yaw=turned - b)
    lots = np.array(lots)
    paint = dict(sat=1.05, value=1.08)
    trees = {scene.kit(*key, **paint): share for key, share in TREES.items()}

    def copse(x, y, r):
        clear = np.ones(len(x), dtype=bool)
        for a, b in lots:
            clear &= np.hypot(x - a, y - b) > 9
        u, v = x + 14 * noise(x / 120, y / 120, octaves=2, seed=8), y + 0.35 * x + 20 * noise(x / 150, y / 150, octaves=2, seed=9)
        hedge = 0.55 * step(0.075, 0.03, noise(u / 72, v / 104, octaves=1, seed=10, kind='crack')) * step(210, 280, r)
        wood = 0.75 * step(0.22, 0.42, noise(x / 80, y / 80, octaves=3, seed=19)) + 0.5 * step(0.8, 1.0, np.hypot((x - cx) / 84, (y - cy) / 58)) * step(1.55, 1.2, np.hypot((x - cx) / 84, (y - cy) / 58))
        return np.maximum(hedge, wood) * clear * (lane(x, y) > 6) * step(118, 150, r) * (np.hypot((x - cx) / 74, (y - cy) / 50) > 1)

    scene.mix(trees, *scene.spots(ground, 118, 700, 6.6, copse, lambda x, y, r, rng: rng.uniform(5.2, 9.6, len(x)), 1), 1)
    scene.mix(trees, *scene.spots(ground, 700, 2400, 15., copse, lambda x, y, r, rng: rng.uniform(9, 15, len(x)), 2), 2, patch=90.)
    for key, state, b, r, tall in (('lb-pasture-oak', None, -17.6, 92, 12.), ('beck-square-elm', None, -21.5, 101, 14.), ('tw-summer-broadleaf', None, -28, 90, 11.), ('beck-square-elm', None, -36, 98, 14.),
                                   ('lb-pasture-oak', None, -46, 90, 12.), ('tw-summer-broadleaf', None, 19.8, 98, 9.), ('lb-pasture-oak', None, 27, 92, 12.), ('beck-square-elm', None, 36, 99, 14.), ('lb-pasture-oak', None, 47, 92, 12.)):
        x, y = polar([b], [r])
        scene.put(scene.kit(key, state, **paint), x, y, ground(x, y) - 0.2, tall)
    tufts = {scene.kit('tw-grass-tussock', sat=0.95): (0.3, 0.6), scene.kit('lb-fine-fescue', 'distant', sat=0.95): (0.36, 0.5), scene.kit('lb-field-poppy'): (0.12, 0.8), scene.kit('mb-oxeye-daisies'): (0.14, 0.7), scene.kit('lb-meadow-spray'): (0.08, 0.8)}
    spots = scene.spots(ground, 72, 150, 1.3, lambda x, y, r: np.clip(0.4 + 0.9 * noise(x / 12, y / 12, octaves=3, seed=91), 0, 0.9), lambda x, y, r, rng: rng.uniform(0.7, 1.25, len(x)), 11)
    scene.mix(tufts, *spots, 11, patch=9., vary=0.2, sink=0.05)
    return scene.mist(sky=(0.44, 0.58, 0.76), up=(0.22, 0.42, 0.80), haze=3.1e-4, scale=420., dens=0.0016, level=-8., thick=9., cell=90., g=0.6)

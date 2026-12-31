"""Sea cliffs: pale headlands with grassy tops, sea stacks and a lighthouse above white surf."""

import numpy as np

from vistaland import Crag, turf
from vistamath import bearing, lerp, noise, polar, rgb, step
from vistascene import Scene, skylight, slope

LAYERS = 'Open sea', 'Far headlands', 'Second headland', 'Lighthouse point', 'Stacks', 'Near clifftop'
SUN = 96, 42
CHALK, OCHRE, SHADOW, WEED = rgb(216, 204, 182), rgb(200, 160, 106), rgb(118, 112, 122), rgb(96, 104, 74)
SEA, SHALLOW, FOAM = rgb(14, 84, 116), rgb(48, 150, 156), rgb(240, 246, 244)
CLIFF = [(0, 1.10), (0.05, 1.04), (0.12, 0.99), (0.5, 0.97), (0.85, 0.95), (1, 0.94)]
STACK = [(0, 1.45), (0.07, 1.22), (0.16, 1.02), (0.45, 0.94), (0.8, 0.86), (1, 0.78)]
# Bearing, distance, half-widths, height, profile, turn.
ROCKS = [
    (-23, 330, (104, 62), 47, CLIFF, -10), (-46, 270, (90, 70), 52, CLIFF, 20), (-9.5, 640, (120, 62), 62, CLIFF, 14), (1.8, 1080, (150, 80), 74, CLIFF, 8), (10, 1650, (260, 110), 92, CLIFF, 0), (34, 560, (120, 70), 60, CLIFF, -24), (50, 420, (90, 70), 56, CLIFF, 0),
    (9.8, 296, (8.5, 7), 33, STACK, 0), (12.8, 322, (6.5, 6), 23, STACK, 40), (16.2, 352, (13, 9), 38, STACK, 20), (4.6, 420, (8, 7), 25, STACK, 0), (-4.4, 380, (6, 5), 17, STACK, 0), (21.5, 440, (12, 9), 31, STACK, 60)]
BEDS = tuple((h, 0.013, 0.005) for h in (0.21, 0.30, 0.42, 0.50, 0.63, 0.74, 0.86))


def cliffs(view):
    scene = Scene(view, LAYERS, [36, 130, 262, 470, 800, 2200, 9000], SUN, (2.75, 2.45, 1.90),
                  skylight(SUN, (0.12, 0.32, 0.70), (0.62, 0.78, 0.88), (0.35, 0.28, 0.18), (0.05, 0.12, 0.15)), el=(-8.6, 21.), shore=lambda b: np.full(np.shape(b), 760.), seed=33)
    rocks = [Crag([float(a[0]) for a in polar([b], [r])], size, tall, profile, seed=60 + i, turn=turned, base=-5, rough=0.24 if profile is CLIFF else 0.16, flutes=0.075, beds=BEDS, facet=6.5 if r < 700 else 13., cut=0.9, joints=(9., 1.5) if r < 700 else (18., 2.4),
                  dome=0.05 if profile is CLIFF else 0.10) for i, (b, r, size, tall, profile, turned) in enumerate(ROCKS)]

    def rock_colour(v, edge, up):
        x, y, z = v.T
        beds = noise(x / 70, y / 70, (z + 3 * noise(x / 90, y / 90, octaves=2, seed=3)) / 1.6, octaves=2, seed=4)
        c = CHALK * (1 + 0.10 * noise(x / 10, y / 10, z / 5, octaves=4, seed=5) + 0.10 * noise(x / 3, y / 3, z / 0.8, octaves=3, seed=17))[..., None]
        c = lerp(c, OCHRE, 0.62 * step(0.05, 0.55, noise(x / 24, y / 24, z / 18, octaves=3, seed=6)))
        c = lerp(c, SHADOW, 0.42 * step(0.25, 0.55, beds)) * (1 - 0.52 * np.clip(-edge, 0, 1))[..., None]
        c = lerp(c, FOAM, 0.35 * np.clip(edge, 0, 1))
        c = lerp(c, WEED * 0.8, step(3.4, 1.2, z + 0.8 * noise(x / 4, y / 4, octaves=2, seed=7)))
        green = turf(x, y, np.full(len(x), 300.), seed=80, sun=rgb(142, 164, 72), base=rgb(76, 122, 62))
        return lerp(c, green, step(0.42, 0.70, up + 0.14 * noise(x / 7, y / 7, z / 7, octaves=3, seed=8)) * step(6, 12, z))

    for rock in rocks:
        scene.crag(rock, rock_colour, bump=((1.7, 0.22), (0.45, 0.07)))

    # The near clifftop, at the lower left.
    def clifftop(x, y):
        r, b = np.hypot(x, y), bearing(x, y)
        rim = 112 - 1.7 * np.clip(b + 22, 0, 40) + 7 * noise(b / 7, b * 0, octaves=3, seed=9)
        h = 0.4 + 3.6 * step(-4, -30, b) + 0.5 * noise(x / 11, y / 11, octaves=3, seed=10) - 0.02 * (r - 60)
        edge = np.maximum((r - rim) / 5, (b + 7.5 + 1.6 * noise(r / 13, r * 0, octaves=2, seed=11)) / 1.8)
        return np.where(edge > 1, -60, h - 6 * np.clip(edge, 0, 1)**3 - 1.6 * np.maximum(63 - r, 0)**1.25)

    def top_colour(x, y, z, r):
        c = turf(x, y, r, seed=80, sun=rgb(142, 164, 72), base=rgb(76, 122, 62))
        return lerp(c, CHALK * 0.9, step(0.7, 1.3, slope(clifftop, x, y, 1.)) * step(62, 66, r))

    scene.land('clifftop', clifftop, top_colour, 52, 126, 520, bump=[(1.0, 0.08)])

    def sea(x, y, z, r):
        near = np.full(x.shape, 1e3)
        for rock in rocks:
            near = np.minimum(near, -rock.inside(x, y) * np.mean(rock.size) - (0.10 if rock.profile[1][0] < 1.2 else 0.34) * np.mean(rock.size))
        swell = noise(x / 26, y / 9, octaves=3, seed=12)
        c = lerp(SEA, SHALLOW, np.clip(0.75 * step(46, 4, near) + 0.12 * swell, 0, 0.9))
        lace = noise(x / 3.2, y / 2.2, octaves=4, seed=13)
        foam = step(15, 3, near + 6 * lace) + 0.8 * step(0.10, 0.02, np.abs(np.sin(near / 5.2 + 1.4 * swell)) + 0.30 * np.clip(lace, -0.2, 1)) * step(30, 8, near)
        caps = step(0.70, 0.95, noise(x / 5.5, y / 3.4, octaves=4, seed=14)) * 0.55 * step(60, 150, r)
        return lerp(c, FOAM, np.clip(foam + caps, 0, 0.95))

    scene.land('sea', lambda x, y: np.zeros_like(x), sea, 36, 8800, 1500, around=False, dense=0.7, overlap=1., material=scene.material('sea', kind='water', rough=0.10, waves=((7.5, 0.11, 2.6), (2.3, 0.034, 2.), (0.7, 0.007, 1.6))))

    x, y = rocks[0].at + (58, 14)
    top = float(rocks[0].top(np.array([x]), np.array([y]))[0])
    scene.put(scene.kit('wk-lighthouse', 'red', sat=1.05, value=1.12), x, y, top - 0.6, 19., yaw=30)
    x, y = rocks[0].at + (40, 18)
    scene.put(scene.kit('wk-rubble-cottage', 'distant', sat=1.05, value=1.12), x, y, float(rocks[0].top(np.array([x]), np.array([y]))[0]) - 0.6, 7.4, yaw=-20)
    pines, scrub = [scene.kit('lb-clifftop-pine', 'distant', sat=1.05, value=1.1)], [scene.kit('coast-headland-scrub', 'distant'), scene.kit('mb-fellside-shrub')]
    for rock in rocks[:7]:
        n = int(0.05 * rock.size[0] * rock.size[1])
        a, d = scene.rng.uniform(0, 2 * np.pi, n), np.sqrt(scene.rng.uniform(0, 0.62, n))
        x, y = rock.at[0] + d * np.cos(a) * rock.size[0], rock.at[1] + d * np.sin(a) * rock.size[1]
        on = (rock.inside(x, y) > 0.12) & (noise(x / 30, y / 30, octaves=2, seed=15) > -0.05)
        x, y = x[on], y[on]
        for i, name in enumerate(pines + scrub):
            pick = slice(i, None, 3)
            scene.put(name, x[pick], y[pick], rock.top(x[pick], y[pick]) - 0.3, scene.rng.uniform(1.2, 2.4, len(x[pick])) * (2.6 if i == 0 else 1), lean=0.05)
    tufts = {scene.kit('lb-moor-heather', 'distant', sat=1.1): (0.28, 0.6), scene.kit('tw-grass-tussock'): (0.26, 0.6), scene.kit('lb-fine-fescue', 'distant'): (0.3, 0.5), scene.kit('mb-oxeye-daisies'): (0.16, 0.7)}

    def grown(x, y, r):
        return np.clip(0.45 + 0.8 * noise(x / 9, y / 9, octaves=3, seed=16), 0, 0.9) * (clifftop(x, y) > -1) * (slope(clifftop, x, y, 1.) < 0.5)

    scene.mix(tufts, *scene.spots(clifftop, 61, 122, 1.2, grown, lambda x, y, r, rng: rng.uniform(0.7, 1.3, len(x)), 1), 1, patch=8., vary=0.2, sink=0.05)
    for b, r, h in ((-17.5, 92, 6.4), (-26, 100, 7.5), (-40, 95, 8.)):
        x, y = polar([b], [r])
        scene.put(scene.kit('lb-clifftop-pine', sat=1.05, value=1.08), x, y, clifftop(x, y) - 0.2, h, yaw=-30)
    sail = scene.kit('coast-far-sail', value=1.15)
    for b, r, h in ((6.2, 860, 13), (-1.5, 1350, 14), (18.6, 980, 13), (13.4, 1900, 15)):
        scene.put(sail, *polar([b], [r]), 0., h, yaw=scene.rng.uniform(0, 360))
    return scene.mist(sky=(0.46, 0.68, 0.84), up=(0.22, 0.48, 0.86), haze=2.4e-4, scale=520., g=0.55)

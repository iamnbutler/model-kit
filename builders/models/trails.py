"""Grass, paths and paving. Each module takes one 4 m cell, centred in XZ."""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import V, Y, mix, tint, unit
from PIL import ImageDraw
from shapely import MultiPoint, box, voronoi_polygons

from wildground import HALF, PIXEL, Tile, cobble, fringe, terrain
from wildleaf import radial

ROUTES = [
    ('trail-straight', 'Straight footpath', 'straight', 'A path from −Z to +Z.'),
    ('trail-bend', 'Winding footpath', 'bend', 'A double bend between −Z and +Z.'),
    ('trail-turn', 'Footpath corner', 'turn', 'A quarter turn from −Z to +X.'),
    ('trail-fork', 'Fork in the trail', 'fork', 'A Y junction from −Z to both X edges.'),
    ('trail-crossroads', 'Trail crossroads', 'cross', 'Four ways across a grassy clearing.'),
    ('trail-end', 'End of the trail', 'head', 'A little turning circle with one exit at +Z.'),
    ('trail-rise', 'Hillside footpath', 'straight', 'Climb one metre from +Z to −Z.'),
]


def paving(m, tile, rng):
    """Fit dry-laid, bevelled flagstones to the grade, with a gap between stones."""
    stone = ['87746a', '8e8480', '9d8b78', '8b837a', 'a4947b', '726e69', '9f8778']
    step = 0.36
    points = [
        ((j + rng.uniform(-0.38, 0.38)) * step, (i + rng.uniform(-0.38, 0.38)) * step)
        for i in range(-7, 8)
        for j in range(-7, 8)
    ]
    cells = voronoi_polygons(MultiPoint(points), ordered=True)
    cell = box(-1.996, -1.996, 1.996, 1.996)

    # Follow the slope along the trail but leave flat facets across its width.
    def point(centre, x, z, f, y):
        a, b = mix(centre, [x, z], f)
        return V(a, tile.level(b) - 0.019 + y, b)

    for (x, z), polygon in zip(points, cells.geoms):
        if tile.path(x, z) > -0.02 or (tile.brook and abs(x) < 1.01):
            continue
        p = polygon.intersection(cell)
        if tile.brook:
            lower, upper = (-2, -0.987) if x < 0 else (0.987, 2)
            p = p.intersection(box(lower, -2, upper, 2))
        p = p.buffer(-0.009, join_style='mitre')
        if p.is_empty or p.area < 0.016:
            continue
        cx, cz = p.centroid.x, p.centroid.y
        rise = rng.uniform(0.033, 0.052)
        colour = rng.choice(stone)
        bevel = rng.uniform(0.76, 0.88)

        points = list(p.exterior.coords)[:-1]
        bottom = [point((cx, cz), a, b, 1, -0.031) for a, b in points]
        mid = [point((cx, cz), a, b, 1, rise - 0.019) for a, b in points]
        cap = [point((cx, cz), a, b, bevel, rise) for a, b in points]
        centre = point((cx, cz), cx, cz, 0, rise + 0.004)
        for j in range(len(cap)):
            out = (mid[j] + mid[j - 1] - 2 * centre) * V(1, 0, 1)
            m.face([bottom[j], bottom[j - 1], mid[j - 1], mid[j]], tint(colour, 0.68), out)
            m.face([mid[j], mid[j - 1], cap[j - 1], cap[j]], tint(colour, rng.uniform(0.83, 1.02)), Y)
            m.face([cap[j], cap[j - 1], centre], tint(colour, 1.1), Y)
        m.face(bottom, tint(colour, 0.63), -Y)


def litter(m, tile, rng):
    """Tiny folded leaves follow the grass, with short visible petioles."""
    for i in range(77):
        x, z = rng.uniform(-1.83, 1.83), rng.uniform(-1.83, 1.83)
        p = V(x, tile.surface(x, z) + 0.001, z)
        length = rng.uniform(0.046, 0.13)
        d = radial(rng.uniform(0, tau)) * length
        w = np.cross(d, Y) * rng.uniform(0.23, 0.41)
        colour = rng.choice(['d88721', 'b45324', 'deae36', '8d4421', 'b26c22', 'edbf4d'])
        c = p + d * 0.47 + 0.011 * Y
        l = c - w - 0.007 * Y
        r = c + w - 0.009 * Y
        q = p + d + 0.018 * Y
        m.face([p, l, c], colour, Y)
        m.face([c, l, q], tint(colour, 1.19), Y)
        m.face([p, r, c], tint(colour, 0.86), Y)
        m.face([c, r, q], colour, Y)
        m.face([p + w * 0.1, p - w * 0.1, p - d * 0.3], '794829', Y)


def trail_tracks(m, tile):
    """A single walk across the snow. A fork gives the walker a choice."""
    d = ImageDraw.Draw(m.paint.top)

    def path(t):
        z = t * 4 - 2
        if tile.trail in ('turn', 'fork'):
            a = t * pi / 2
            return np.array([2 - 2 * cos(a), 2 * sin(a) - 2])
        if tile.trail == 'bend':
            return np.array([0.679 * sin(pi * z * 0.76) * cos(z * pi * 0.25) ** 2, z])
        if tile.trail == 'head':
            z = 2.5 * t - 0.5
        return np.array([0, z])

    for i, t in enumerate(np.linspace(0.077, 0.922, 6 if tile.trail in ('turn', 'fork', 'head') else 8)):
        forward = unit(path(t + 0.016) - path(t - 0.016))
        side = np.array([-forward[1], forward[0]]) * (-1) ** i
        base = (path(t) + side * 0.081 + HALF) * PIXEL

        for a, b, ink in [(-0.105, -0.032, '#a3b3c3'), (-0.006, 0.12, '#9eafc1')]:
            patch = [
                tuple(base + PIXEL * (forward * u + side * v))
                for u, v in [(a, -0.029), (b - 0.023, -0.045), (b, 0.0), (b - 0.024, 0.047), (a, 0.032)]
            ]
            d.polygon(patch, fill=ink)
            d.line(patch[:3], fill='#869bb0', width=1)
            d.line(patch[3:], fill='#e1e9ed', width=1)


def build_path(tile, cover):
    m = terrain(tile, cover)
    if cover == 'burnt':
        rng = Random(tile.seed + 18)
        for j in range(45):
            p = V(rng.uniform(-1.69, 1.69), 0.011, rng.uniform(-1.69, 1.69))
            d = radial(rng.uniform(-pi, pi))
            q = p + d * rng.uniform(0.064, 0.26)
            mid = mix(p, q, 0.53) + 0.009 * Y
            m.pipe([p, mid, q], [0.014, 0.012, 0.006], ['43332e', '272021', '988779'], 5)
            if j % 3:
                m.cylinder(mid, mid + d * 0.057 + Y * 0.034, (0.009, 0.006), '352524', 4)
        return m
    fringe(m, tile, cover, Random(tile.seed + 27))
    if cover == 'snowy' and tile.trail:
        trail_tracks(m, tile)
    if cover == 'stone':
        paving(m, tile, Random(tile.seed + 12))
    if cover == 'autumn':
        litter(m, tile, Random(tile.seed + 9))
    rng = Random(tile.seed + 44)
    for i in range(167):
        x, z = rng.uniform(-1.86, 1.86), rng.uniform(-1.86, 1.86)
        road = tile.path(x, z)
        if tile.trail and (abs(road) > 0.19 and (i % 4 or road > 0)):
            continue
        if not tile.trail and i % 9:
            continue
        if (cover == 'stone' and road < 0.19) or (cover == 'snowy' and i % 5):
            continue
        r = rng.uniform(0.016, 0.069) if road > -0.19 else rng.uniform(0.012, 0.035)
        p = V(x, tile.surface(x, z) - r * 0.092, z)
        palette = (
            ['bc906a', 'a38360', '967050', 'dec193', 'b99773']
            if road < 0.07
            else ['878274', '967250', '84706a', 'a39882']
        )
        cobble(m, p, r, r * rng.uniform(0.69, 1.28), r * 0.52, rng, palette, 5)
    return m


def make(add):
    for i, (slug, name, route, description) in enumerate(ROUTES):
        tile = Tile(slug, 303 + i, trail=route, rise=1 if slug == 'trail-rise' else 0)
        add(
            slug,
            name,
            'Nature',
            'path trail footpath terrain tile road paving flagstone modular grass environment',
            description + ' Four-metre square centred at grass level. Rotate in quarter turns.',
            partial(build_path, tile, 'earth'),
            (27, 40),
            base=('earth', 'Worn earth'),
            section='Paths & trails',
            states=[
                (
                    'stone',
                    'Flagstone',
                    'Hand-set slabs follow the grade of the path.',
                    partial(build_path, tile, 'stone'),
                ),
                (
                    'snowy',
                    'Snowy',
                    'Boot prints cross packed snow between tufts of dry grass.',
                    partial(build_path, tile, 'snowy'),
                ),
            ],
        )
    tile = Tile('meadow-ground', 327)
    add(
        'meadow-ground',
        'Meadow ground',
        'Nature',
        'grass meadow field base terrain tile modular earth environment',
        'A four-metre square of grass. Place at the centre of an empty cell beside a path or stream.',
        partial(build_path, tile, 'green'),
        (27, 38),
        base=('green', 'Green'),
        section='Grasses',
        states=[
            (
                'autumn',
                'Autumn',
                'Small, folded leaves scattered through dry grass.',
                partial(build_path, tile, 'autumn'),
            ),
            (
                'burnt',
                'After fire',
                'Small charred branches lie on a bed of ash.',
                partial(build_path, tile, 'burnt'),
            ),
            (
                'snowy',
                'Snowy',
                'A thin cover of snow with traces of grass.',
                partial(build_path, tile, 'snowy'),
            ),
        ],
    )

"""Small rivers, tributaries and crossings for the four-metre ground grid."""

import itertools
from collections import defaultdict
from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import V, X, Y, Z, mix, rot, tint, unit

from cascade import falling_drops, waterfall
from fieldstone import block, facets
from trails import paving
from wildground import WATER, Tile, cobble, fringe, sprig, terrain
from wildleaf import pip, radial

WATERWAYS = [
    ('brook-straight', 'Clear brook', 'straight', 'A straight run from −Z to +Z.'),
    ('brook-turn', 'Brook corner', 'turn', 'A quarter turn from −Z to +X.'),
    ('brook-bend', 'Meandering brook', 'bend', 'Two bends between −Z and +Z.'),
    ('brook-merge', 'Confluence', 'merge', 'A tributary joins from −X as the main stream runs from −Z to +Z.'),
    ('brook-spring', 'Woodland spring', 'head', 'Water rises below a pile of stones and drains at +Z.'),
    ('brook-pool', 'Trout pool', 'pool', 'Deep water between two narrows, from −Z to +Z.'),
    (
        'brook-island',
        'Island in the brook',
        'island',
        'The stream divides around a grassy island and rejoins on its way to +Z.',
    ),
    (
        'brook-rapids',
        'Boulder rapids',
        'straight',
        'A one-metre fall. The upstream edge at −Z sits one metre above the +Z end.',
    ),
    (
        'brook-crossing',
        'Footbridge and ford',
        'straight',
        'A path runs across the X axis, with water flowing from −Z to +Z.',
    ),
    ('meadow-pond', 'Lily pond', 'pond', 'A still pool enclosed by grass on all sides.'),
    (
        'brook-falls',
        'Twin falls',
        'straight',
        'Two curtains of water fall two metres between wet ledges. The −Z bank is two metres higher than +Z.',
    ),
]
GRAVEL = ['938371', '6f6b5e', '897e79', '545358', '746455', '897a6c']
SLATE = ['626569', '414b50', '686466', '676166', '867763']


def on_water(tile, x, z, height=0.004):
    return V(x, WATER + tile.level(z) + height, z)


def current(tile, x, z):
    if tile.brook == 'turn':
        return unit(V(z + 2, 0, 2 - x))
    if tile.brook == 'merge' and x < -0.19 and z > -0.72:
        return unit(V(2 - z, 0, x + 2))
    if tile.brook == 'bend':
        a = 0.76 * pi
        return unit(
            V(
                0.679 * (a * cos(a * z) * cos(z * pi * 0.25) ** 2 - 0.25 * pi * sin(a * z) * sin(z * pi * 0.5)),
                0,
                1,
            )
        )
    if tile.brook == 'island':
        return unit(V(-0.59 * np.sign(x) * sin(pi * z * 0.5), 0, 1))
    return Z


def glint(m, p, d, w, length, colour):
    wing = unit(np.cross(Y, d)) * w
    m.face([p - d * length, p + wing, p + d * length * 0.75, p - wing * 0.73], colour, Y)


def bank(m, tile, winter):
    # Anchor every stone on its actual terrain triangle. Separate random
    # streams preserve the same boulders when the river freezes.
    rng = Random(tile.seed + 12)
    rush = Random(tile.seed + 4)
    for i in range(528):
        x, z = rng.uniform(-1.73, 1.73), rng.uniform(-1.73, 1.73)
        shore = tile.water(x, z)
        if tile.kind == 'brook-falls' and -1.02 < z < 1.18:
            continue
        if not -0.167 < shore < 0.153 or tile.path(x, z) < 0.21:
            continue
        r = rng.uniform(0.035, 0.24) if i % 4 == 0 else rng.uniform(0.019, 0.107)
        p = V(x, tile.surface(x, z) - r * 0.168, z)
        height = r * rng.uniform(0.56, 1.14)
        cobble(m, p, r * 0.83, r, height, rng, SLATE if shore < 0.03 else GRAVEL, 6)
        if winter and r > 0.102:
            cobble(m, p + Y * height * 0.94, r * 0.63, r * 0.79, r * 0.31, rush, ['d8e5f0', 'd9e6eb'], 7)
        if shore > 0.035 and rush.random() < 0.47:
            sprig(m, p - Y * 0.008, rush.uniform(0.19, 0.29), rush, winter)
    # Larger bank at the spring and the outcrops breaking the rapids.
    rocks = []
    if tile.brook == 'head':
        rocks = [
            (-0.42, -1.13, 0.39, 0.59),
            (0.06, -1.28, 0.37, 0.72),
            (0.43, -1.11, 0.32, 0.4),
            (-0.61, -0.83, 0.26, 0.35),
            (0.31, -0.87, 0.18, 0.22),
            (-0.27, -0.85, 0.17, 0.23),
        ]
    if tile.kind == 'brook-rapids':
        rocks = [
            (-0.32, -0.84, 0.27, 0.196),
            (0.31, -1.16, 0.31, 0.21),
            (0.24, 0.05, 0.24, 0.142),
            (-0.41, 0.45, 0.31, 0.23),
            (0.43, 0.62, 0.26, 0.19),
            (-0.04, 1.11, 0.16, 0.14),
        ]
    for i, (x, z, r, h) in enumerate(rocks):
        p = V(x, tile.surface(x, z) - 0.043, z)
        points, polys = block((r * 1.93, h * 1.22, r * 1.48), 98 + i, 'round', i * 1.48)
        c = rng.choice(SLATE)
        for face, kind in facets(points, polys, r * 0.083, rng):
            t = 0.89 if kind == 'plane' else 1.13
            cols = [tint(c, t * (0.75 + 0.48 * v[1] / h)) for v in face]
            m.face(p + face - Y * h * 0.19, cols)
        if winter:
            cobble(m, p + Y * h * 0.93, r * 0.68, r * 0.61, r * 0.31, rush, ['d6e3ed'])
        elif tile.rise:
            for _ in range(14):
                x1 = x + rng.uniform(-0.9, 0.9) * r
                z1 = z + r * rng.uniform(0.23, 1.03)
                glint(
                    m,
                    on_water(tile, x1, z1, 0.016),
                    unit(V(0.28 * (x1 - x) / r, -0.41, 1)),
                    rng.uniform(0.009, 0.028),
                    rng.uniform(0.071, 0.21),
                    rng.choice(['d7fff7', '88e9e2', 'fcffec']),
                )


def spring(m, winter):
    """Spill from the seam in the outcrop and break the surface below."""
    path = [
        V(-0.105, 0.213, -1.23),
        V(-0.122, 0.204, -0.922),
        V(-0.096, 0.155, -0.796),
        V(-0.064, 0.057, -0.72),
        V(-0.061, WATER, -0.654),
    ]
    rng = Random(29)
    for i in range(5):
        line = [p + X * (0.039 * (i - 2) + rng.uniform(-0.011, 0.011)) for p in path]
        c = 'a6d5e9' if winter else rng.choice(['6acbd0', '51c2cd', 'b8edf0'])
        m.pipe(line, [0.034, 0.039, 0.035, 0.031, 0.04], [c, c, c, 'b8ebf4', 'f1ffff'], n=6)
    if winter:
        return
    for j in range(28):
        d = radial(rng.uniform(0.19, pi - 0.14))
        p = path[-1] + d * rng.uniform(0.07, 0.3)
        glint(
            m,
            p + Y * 0.006,
            np.cross(d, Y),
            0.024,
            rng.uniform(0.033, 0.082),
            rng.choice(['9beced', 'cff7ec', 'ffffff']),
        )
        if j % 3:
            pip(m, p + Y * rng.uniform(0.03, 0.104), rng.uniform(0.009, 0.022), 'befff6', depth=1.47)


def bridge(m, tile, winter, stones):
    rng = Random(tile.seed + 282)
    if stones:
        for j in range(-2, 3):
            x, z = j * 0.393, 0.066 * sin(j * 2.6)
            p = V(x, min(-0.105, tile.surface(x, z)), z)
            cobble(m, p, 0.206, 0.26, 0.022 - p[1], rng, GRAVEL, 8)
        return

    # Two arched bearers, individually shaped boards, through-pins and rails.
    def y(x):
        return 0.065 + 0.152 * cos(x * 1.24)

    for sign in (-1, 1):
        z = sign * 0.409
        for i in range(-2, 2):
            a, b = 0.595 * i, 0.595 * (i + 1)
            m.beam(V(a, y(a) - 0.091, z), V(b, y(b) - 0.091, z), 0.104, 0.127, '6e4326', ref=Z)
        posts = []
        for x in (-1.071, 0, 1.071):
            q = V(x, y(x), z + sign * 0.081)
            m.cylinder(q - Y * 0.21, q + Y * 0.51, (0.067, 0.06), '754625', n=7)
            m.cylinder(q + Y * 0.48, q + Y * 0.532, (0.071, 0.056), 'b78854', n=7)
            if winter:
                m.cylinder(q + Y * 0.53, q + Y * 0.565, (0.068, 0.049), 'eeeeec', n=7)
            posts.append(q + Y * 0.397)
        for a, b in itertools.pairwise(posts):
            m.cylinder(a, b, 0.044, '956032', n=7)
            if winter:
                m.beam(a + Y * 0.04, b + Y * 0.04, 0.068, 0.034, 'eaeff2', ref=Z)
    for j in range(-6, 7):
        x = 0.195 * j
        p = V(x, y(x), rng.uniform(-0.019, 0.019))
        local = rot(-10 * sin(1.24 * x), Z)
        c = rng.choice(['ab7241', '985b31', 'bf8a55', 'b7804a'])
        span = rng.uniform(1.04, 1.146)
        m.box(p, (0.181, 0.074, span), c, b=0.017, R=local)
        if winter:
            m.box(p + local @ V(0, 0.046, 0), (0.172, 0.025, span * 0.986), 'd4e1ea', b=0.019, R=local)
        else:
            for side in (-1, 1):
                a = p + local @ V(0, 0.034, side * 0.388)
                m.cylinder(a, a + local @ Y * 0.013, 0.018, '61422b', n=6)
            for _ in range(3):
                v = rng.uniform(-0.057, 0.057)
                z = rng.uniform(-0.37, 0.04)
                stroke = [
                    p + local @ V(v + a, 0.0378, z + b)
                    for a, b in [(-0.004, 0), (0.006, 0.094), (0.003, 0.349)]
                ]
                m.face(stroke, tint(c, 0.7), Y)


def lily(m, p, r, rng, flower):
    a = rng.uniform(0, tau)
    colour = rng.choice(['63943a', '76a745', '86a642', '47813b'])
    for j in range(12):
        q, s = [p + radial(a + i * 0.484) * r for i in (j, j + 1)]
        m.face([p, q, s], [tint(colour, 0.71), colour, tint(colour, 1.18)], Y)
    if flower:
        at = p + Y * 0.011
        for k in range(11):
            d = radial(k * 2.4) * r
            w = np.cross(Y, d) * (0.143 if k < 7 else 0.122)
            centre = at + d * 0.31 + Y * 0.14 * r
            tip = at + d * (0.58 if k < 7 else 0.34) + Y * (0.29 if k < 7 else 0.5) * r
            for sign in (-1, 1):
                right = centre + w * sign + Y * 0.083 * r
                m.face([at, right, tip, centre], ['e7a9af', 'fff4ea', 'fffaf0', 'f1c9cf'], Y)
        pip(m, at + Y * r * 0.21, r * 0.148, 'ffb833', depth=1.24, sides=7)


def pads(m):
    rng = Random(44)
    for j, (x, z, r) in enumerate(
        [
            (0.34, -0.36, 0.245),
            (0.62, -0.02, 0.18),
            (0.14, 0.03, 0.163),
            (0.8, -0.43, 0.12),
            (-0.64, 0.29, 0.17),
            (-0.46, 0.56, 0.137),
            (-0.82, 0.49, 0.081),
        ]
    ):
        lily(m, V(x, WATER + 0.009, z), r, rng, j in (0, 4))


def ripples(m, tile):
    """Short groups of highlights follow the local tangent. Sink the reset
    just below the water so nothing moves backwards at the loop boundary.
    """
    rng = Random(tile.seed + 12)
    groups = defaultdict(list)
    for j in range(210):
        x, z = rng.uniform(-1.68, 1.68), rng.uniform(-1.68, 1.68)
        if tile.kind == 'brook-falls' and -1.14 < z < 0.86:
            continue
        if tile.water(x, z) > -0.283 or tile.path(x, z) < 0.084:
            continue
        if tile.brook == 'pond' and np.sign(x) != np.sign(z) and abs(x) > 0.2:
            continue
        d = current(tile, x, z)
        along = 0.061 if tile.brook == 'pond' else 0.133
        if tile.rise:
            along = 0.105
        before, after = [on_water(tile, x + d[0] * delta, z + d[2] * delta) for delta in (-along, along)]
        vec = unit(after - before)
        # Snap the movement to neighbouring headings, keeping a handful
        # of animated nodes even at a confluence.
        angle = round(np.arctan2(vec[0], vec[2]) * 4 / pi) * pi / 4
        # Stagger the returning groups. On a slope, group by grade as well.
        key = (angle, j % (2 if tile.rise else 4), round(vec[1] * 3) / 3)
        centre = mix(before, after, 0.5) + Y * rng.uniform(0, 0.0022)
        groups[key].append((centre, vec, along))
    for k, ((angle, phase, h), group) in enumerate(sorted(groups.items())):
        delta = V(sin(angle), h, cos(angle)) * group[0][2]
        hidden = -0.034 * Y if tile.rise else -0.012 * Y
        reset = 0.31 + phase * (1.87 if tile.rise else 1) + 0.13 * sin(k * 4.7)
        at_start = delta * (1 - 2 * reset / 3.64)
        steps = [
            (0, at_start),
            (reset, delta),
            (reset + 0.13, delta + hidden),
            (reset + 0.24, hidden - delta),
            (reset + 0.36, -delta),
            (4, at_start),
        ]
        m.slide(len(m.faces), 'Current ' + str(k + 1), at_start, [(t, *(v - at_start)) for t, v in steps])
        for p, d, r in group:
            p = p + at_start
            c = rng.choice(['7adcd8', '6dccd5', 'bcebe3', 'd4fff6', '5fc4ca'])
            if tile.brook == 'pond':
                d = X
            glint(m, p, d, rng.uniform(0.006, 0.02), r * rng.uniform(0.49, 1.17), c)
            if rng.random() < 0.4:
                glint(m, p + np.cross(d, Y) * 0.0435, d, 0.008, r * 0.44, 'cbf7f4')


def brook(tile, cover):
    winter = cover == 'ice'
    m = terrain(tile, 'stone' if cover == 'ford' else cover)
    if cover == 'ford':
        paving(m, tile, Random(tile.seed + 42))
    fringe(m, tile, cover, Random(tile.seed + 27))
    bank(m, tile, winter)
    if tile.kind == 'brook-falls':
        waterfall(m, winter)
    if tile.brook == 'head':
        spring(m, winter)
    if tile.trail:
        bridge(m, tile, winter, cover == 'ford')
    if not winter:
        if tile.brook == 'pond':
            pads(m)
        ripples(m, tile)
        if tile.kind == 'brook-falls':
            falling_drops(m)
    return m


def make(add):
    for i, (slug, name, route, description) in enumerate(WATERWAYS):
        tile = Tile(
            slug,
            475 + i,
            brook=route,
            trail='side' if slug == 'brook-crossing' else '',
            rise={'brook-rapids': 1, 'brook-falls': 2}.get(slug, 0),
        )
        states = [
            ('ice', 'Frozen', 'Frost on the banks and thin cracks in the ice.', partial(brook, tile, 'ice'))
        ]
        tags = 'waterway water river stream brook terrain tile modular bank environment '
        base = ('flow', 'Flowing')
        if tile.trail:
            base = ('bridge', 'Footbridge')
            tags += 'wooden bridge crossing footpath ford trail'
            states.insert(
                0,
                ('ford', 'Stepping stones', 'Five flat rocks cross the channel.', partial(brook, tile, 'ford')),
            )
        if slug == 'brook-falls':
            tags += 'waterfall falls cascade cliff rapids'
        if route == 'pond':
            base = ('lilies', 'Water lilies')
            tags += 'pond lily lake'
        add(
            slug,
            name,
            'Nature',
            tags,
            description + ' Four-metre square centred at bank level. Water is 14 cm below the bank.',
            partial(brook, tile, 'water'),
            (21, 22) if slug == 'brook-falls' else (28, 38),
            base=base,
            states=states,
            section='Waterways',
        )

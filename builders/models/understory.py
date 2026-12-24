"""Flowering shrubs formed around lasting stems. All coordinates in metres."""

from dataclasses import dataclass
from functools import partial
from math import cos, pi, sin, sqrt, tau
from random import Random

import numpy as np
from mesh import Mesh, V, Y, basis, mix, tint, unit

from forestbrush import cloud, paint, pillow, timber
from wildleaf import pip, radial


@dataclass(frozen=True)
class Shrub:
    slug: str
    name: str
    kind: str
    stems: int
    rise: float
    reach: float
    spread: float
    bark: str
    colour: tuple
    seed: int
    text: str


HEDGEROW = [
    Shrub(
        'wild-blueberry',
        'Wild blueberry',
        'berry',
        8,
        0.77,
        0.47,
        0.198,
        '805240',
        ('1a4836', '2b6441', '639149', 'b3c260'),
        76,
        'A loose stand of upright canes with dusty blue berries. Autumn turns the oval leaves crimson.',
    ),
    Shrub(
        'dog-rose',
        'Dog rose',
        'rose',
        7,
        1.04,
        0.882,
        0.233,
        '677331',
        ('203a26', '42612b', '728b2a', 'bfc44c'),
        112,
        'Pink five-petalled roses open on trailing, thorny canes. The long stems carry red hips later in the year.',
    ),
    Shrub(
        'red-osier',
        'Red-osier dogwood',
        'osier',
        10,
        1.44,
        0.694,
        0.274,
        'a23323',
        ('183732', '266847', '579642', '96c345'),
        84,
        'A wetland shrub with branching red stems. The clusters of small cream flowers open above the leaves.',
    ),
    Shrub(
        'creeping-juniper',
        'Creeping juniper',
        'juniper',
        9,
        0.315,
        0.92,
        0.256,
        '6b4236',
        ('152c2b', '24534c', '407e63', '8baf76'),
        397,
        'A low evergreen with uneven tiers of blue-green sprays. Place on a sunny ledge or at the edge of a stand.',
    ),
    Shrub(
        'moor-heather',
        'Bell heather',
        'heather',
        12,
        0.317,
        0.333,
        0.107,
        '684529',
        ('223a22', '485424', '6a751d', 'b1ac4e'),
        238,
        'A low hummock of tiny leaves under spires of purple bells. Combine at different angles on open ground.',
    ),
]
AUTUMN = {
    'osier': ('66282f', 'ae3733', 'cf5931', 'ed9b31'),
    'berry': ('5d1924', 'aa2434', 'de3326', 'ef8025'),
    'rose': ('51421a', '787920', 'b88d1c', 'edac2d'),
}


def rose(m, at, axis, size, rng, fruit):
    if fruit:
        m.lathe(
            at,
            [
                (0, 0, '465027'),
                (0.014, 0.012, 'c73913'),
                (0.021, 0.034, 'fa4b13'),
                (0.016, 0.051, 'db3717'),
                (0.006, 0.057, '8e2c14'),
                (0.009, 0.063, '522623'),
            ],
            7,
            'd63517',
            axis=axis,
        )
        return
    B = basis(axis)[:, :2]
    hue = rng.choice(['ff99ad', 'ff989d', 'f984a2', 'f2788d'])
    for j in range(5):
        a = j * tau / 5
        d = B @ [cos(a), sin(a)]
        w = np.cross(d, axis)
        u = at + size * (0.59 * d + 0.1 * axis)
        for sign in (-1, 1):
            e = u + size * (w * 0.46 * sign + axis * 0.21)
            tip = at + size * (d * 0.97 + w * 0.23 * sign + axis * 0.36)
            m.face([at, e, u], ['d1406a', hue, 'ffd4db'], axis)
            m.face([u, e, tip], [hue, 'ffb1c3', 'ffcfce'], axis)
            m.face([u, tip, at + size * (d * 0.85 + axis * 0.31)], [hue, 'fff2df', 'ffcec6'], axis)
    pip(m, at + size * 0.16 * axis, size * 0.23, 'ffb225', axis, sides=7, depth=0.67)


def bell(m, at, d, r, colour):
    """An urn with a pinched mouth."""
    m.lathe(
        at,
        [(0, 0, '6b7534'), (r, 0.81 * r, colour), (0.63 * r, 1.88 * r, tint(colour, 1.23))],
        5,
        colour,
        axis=d,
    )


def truss(m, at, axis, kind, stage, rng):
    fruit = stage in ('fruiting', 'autumn')
    if kind == 'rose':
        rose(m, at, axis, rng.uniform(0.053, 0.083), rng, fruit)
    elif kind == 'berry':
        for j in range(3):
            d = radial(2.4 * j)
            v = unit(d * 0.75 + axis * 0.64 - Y * 0.96)
            q = at + v * (0.031 + j * 0.006)
            m.cylinder(at, q, 0.0021, '7a603d', 3, caps=False)
            if fruit:
                r = rng.uniform(0.017, 0.021)
                c = rng.choice(['2c4577', '3b4b78', '485b96', '181c3c'])
                m.lathe(
                    q,
                    [
                        (0, -0.61 * r, '222443'),
                        (0.78 * r, -0.63 * r, c),
                        (r, 0.12 * r, c),
                        (0.76 * r, 0.71 * r, tint(c, 1.31)),
                        (0.32 * r, 0.83 * r, '273353'),
                        (0.28 * r, 0.96 * r, '18142a'),
                    ],
                    6,
                    c,
                    axis=v,
                    smooth=True,
                )
            else:
                bell(m, q, v, 0.014, rng.choice(['fce7dc', 'ffcfcc']))
    elif kind == 'osier':
        for j in range(13):
            side = radial(j * 2.4) * sqrt(j / 13)
            q = at + 0.084 * side + Y * (0.043 - 0.003 * j)
            m.cylinder(at - Y * 0.039, q, 0.002, 'a3aa51', 3, caps=False)
            pip(
                m, q, 0.025 if j % 2 else 0.019, rng.choice(['fffadb', 'ffffed', 'e1e8ae']), depth=0.63, sides=5
            )
    elif kind == 'juniper':
        for j in range(3):
            pip(m, at + 0.021 * radial(j * tau / 3), 0.018, '384276', sides=6)


def heather(m, base, d, rng, stage):
    if stage == 'snowy':
        return
    length = rng.uniform(0.094, 0.22)
    v = unit(Y + d * 0.3)
    at = base - Y * 0.053
    q = base + v * length
    m.cylinder(at, q, (0.005, 0.0016), '796030', 4)
    if stage == 'green':
        return
    colours = {
        'flowering': ['b43383', 'd753b0', 'ec7bc0', '8e3296'],
        'white': ['ecd5ce', 'fffbe7', 'fff8e2', 'dfb9da'],
        'spent': ['ae6035', 'c7834f', '9c582f', 'b17d51'],
    }
    for j in range(8):
        direction = radial(j * 2.404)
        p = mix(base, q, 0.23 + j * 0.109)
        c = rng.choice(colours[stage])
        angle = unit(direction + 0.65 * Y)
        r = rng.uniform(0.0096, 0.0166)
        if stage == 'spent':
            pip(m, p + angle * 0.007, r * 0.56, c, angle, sides=4, depth=1.43)
        else:
            bell(m, p, angle, r, c)


def shrub(spec, stage, far=False):
    kind = spec.kind
    evergreen = kind in ('juniper', 'heather')
    winter = stage == 'snowy'
    leaves = evergreen or stage not in ('bare', 'snowy')
    style = 'needle' if evergreen else 'aspen' if kind == 'berry' else 'rowan'
    colour = AUTUMN[kind] if stage == 'autumn' else spec.colour
    sheet = paint(style, colour if leaves else None)
    m = Mesh(both=leaves, paint=sheet, cut=leaves, rough=0.91)
    rng, foliage, detail, snow = [Random(spec.seed + s) for s in (0, 58, 17, 61)]
    bark = spec.bark
    if winter and kind == 'osier':
        bark = 'd33826'
    if winter and kind == 'rose':
        bark = '77402a'
    for j in range(spec.stems):
        # Oblique, slightly twisted canes rise from different points of the stool.
        t = ((j + 0.5) / spec.stems) ** 0.63
        a = j * 2.397 + rng.uniform(-0.21, 0.21)
        d = radial(a)
        side = radial(a + pi / 2)
        h = spec.rise * (1.11 - t * 0.42) * rng.uniform(0.86, 1.17)
        length = t * spec.reach * rng.uniform(0.87, 1.16)
        curl = 0.61 if kind == 'rose' else 0.31 if kind == 'juniper' else 0.14
        start = d * 0.148 * length
        path = [
            start + Y * h * (u + curl * sin(pi * u) * t) + length * (d * u**1.24 + side * sin(pi * u) * 0.123)
            for u in (0, 0.33, 0.66, 1)
        ]
        r = spec.rise * 0.016 if not evergreen else spec.reach * 0.021
        # The first ring of the cane always sits flat on the ground.
        path[0] += Y * r
        timber(m, path, [r, r * 0.84, r * 0.53, r * 0.23], bark, 4 if far else 6, grain=not far)
        m.cylinder(start, start + Y * r * 1.8, (r * 1.15, r * 0.9), bark, 5)
        if winter and not evergreen:
            for k in (1, 2):
                a1, b1 = path[k : k + 2]
                direction = unit(b1 - a1)
                if abs(direction[1]) > 0.89:
                    continue
                up = unit(Y - direction * direction[1])
                line = [mix(a1, b1, u) + up * r * (1.02 - 0.37 * u) for u in (0.07, 0.37, 0.71, 0.94)]
                m.pipe(
                    line,
                    [0.49 * r, 1.57 * r, 1.32 * r, 0.27 * r],
                    ['b6cde5', 'f6fbff', 'f2f9ff', 'e0eaf4'],
                    n=6,
                    smooth=True,
                )
            if not j % 3:
                pillow(m, start + Y * 0.029, V(0.129, 0.029, 0.098), snow, 19)
        if kind == 'rose' and not far:
            for i in range(6):
                base = mix(path[i // 2], path[i // 2 + 1], 0.26 + 0.39 * (i % 2))
                out = (-1) ** i * side
                m.cylinder(base, base + 0.043 * out - 0.026 * Y, (0.01, 0), 'ac5a29', 4)
        for i in range(3):
            # A fork on each side, and one terminal cluster. Preserve all
            # sockets even when a season drops the leaves or spent flowers.
            b = path[i + 1]
            sign = (-1 if i == 1 else 1) * (-1) ** j
            lateral = side * sign * (1 if i < 2 else 0.18)
            v = unit(lateral + 0.56 * d + Y * (0.27 if evergreen else 0.75))
            size = spec.spread * rng.uniform(0.74, 1.08)
            centre = b + v * size * (0.71 if i != 2 else 0.24)
            if i == 0 and kind in ('rose', 'berry', 'osier'):
                centre -= Y * size * (1.01 if kind == 'rose' else 0.62)
            centre[1] = max(centre[1], size * 0.74)
            factor = {
                'juniper': V(1, 0.39, 0.98),
                'heather': V(1, 0.7, 1),
                'rose': V(1, 0.61, 0.78),
                'osier': V(1, 0.67, 0.91),
            }.get(kind, V(1, 0.74, 0.8))
            radius = factor * size
            angle = a + rng.uniform(-0.92, 0.92)
            out = unit(radial(angle) + 0.83 * Y)
            tip = centre + 0.99 * radius * out
            if not far:
                timber(m, [b, centre, tip], [r * 0.56, r * 0.37, r * 0.125], bark, 4, grain=False)
            if leaves:
                if i == 0 and far:
                    continue
                cloud(
                    m,
                    centre,
                    radius * (1.13 if far else 1),
                    foliage,
                    strength=0.77 + 0.27 * centre[1] / spec.rise,
                    far=far,
                    sprays=7,
                )
            if far:
                continue
            if winter and evergreen:
                if i == 1 or j % 4:
                    width = snow.uniform(0.48, 0.96)
                    pillow(m, centre + Y * radius[1] * 0.81, radius * V(width, 0.48, width), snow, 19)
            elif kind == 'heather' and i > 0:
                heather(m, tip, d, detail, stage)
            elif not evergreen and winter:
                if i > 0 and j % 2 == 0:
                    pillow(m, centre + Y * 0.004, V(0.041, 0.018, 0.038), snow, 13)
            elif kind != 'heather' and (
                stage in ('flowering', 'fruiting') or stage == 'autumn' and kind == 'rose'
            ):
                if kind == 'osier' and i != 2:
                    continue
                at = tip + out * 0.032
                m.cylinder(tip, at, r * 0.21, bark, 4)
                truss(m, at, out, kind, stage, detail)
    return m


def make(add):
    for spec in HEDGEROW:
        kind = spec.kind
        if kind == 'heather':
            ids = ['flowering', 'white', 'green', 'spent', 'snowy']
        elif kind == 'juniper':
            ids = ['green', 'fruiting', 'snowy']
        elif kind == 'berry':
            ids = ['fruiting', 'flowering', 'green', 'autumn', 'bare', 'snowy']
        else:
            ids = ['flowering', 'green']
            if kind == 'rose':
                ids.append('fruiting')
            ids += ['autumn', 'bare', 'snowy']
        detail = {
            'flowering': ('Flowering', 'Fresh flowers open at the growing tips.'),
            'green': ('Green', 'A full cover of leaves before flowering.'),
            'white': ('White bells', 'White and pale pink flowers.'),
            'fruiting': (
                'Rose hips' if kind == 'rose' else 'Berries',
                'Fruit replaces the flowers on the same branches.',
            ),
            'autumn': ('Autumn', 'Warm leaves on the same branching frame.'),
            'bare': ('Bare', 'The woody stems after leaf fall.'),
            'spent': ('Spent', 'Little russet seed capsules remain at the tips.'),
            'snowy': ('Snowy', 'Fresh snow settles along the branches.'),
        }
        states = [(sid, *detail[sid], partial(shrub, spec, sid)) for sid in ids[1:]]
        states.append(
            (
                'distant',
                'Distant',
                'A lighter green silhouette for a distant hedgerow.',
                partial(shrub, spec, 'green', True),
            )
        )
        base = ids[0]
        add(
            spec.slug,
            spec.name,
            'Nature',
            'shrub shrubs bush undergrowth understory hedge foliage environment ' + kind,
            spec.text,
            partial(shrub, spec, base),
            (28, 21),
            base=(base, detail[base][0]),
            section='Shrubs & ferns',
            states=states,
            lods={'green': 'distant'},
        )

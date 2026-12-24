"""Bent blades and seed heads for meadows, wet ground and dune edges.
The same crown positions support new shoots, dry leaves and a wind cycle.
"""

from dataclasses import dataclass
from functools import partial
from math import cos, pi, sin, sqrt, tau
from random import Random

import numpy as np
from mesh import Mesh, V, Y, basis, blend, mix, tint, unit

from wildleaf import pip, radial


@dataclass(frozen=True)
class Grass:
    slug: str
    name: str
    height: float
    spread: float
    width: float
    bend: float
    shades: tuple
    flower: str
    text: str
    seed: int
    tufts: int = 3


MEADOW = [
    Grass(
        'fine-fescue',
        'Fine fescue',
        0.19,
        0.17,
        0.008,
        0.37,
        ('405029', '7e9b31', 'c8d368'),
        '',
        'A small crown of fine, pointed blades with two shorter tufts.',
        238,
    ),
    Grass(
        'blue-oat-grass',
        'Blue oat grass',
        0.42,
        0.285,
        0.011,
        0.38,
        ('294d45', '539285', 'acd3aa'),
        'oat',
        'Steel-blue ribbons and open, straw-coloured sprays of oats.',
        492,
        5,
    ),
    Grass(
        'river-sedge',
        'River sedge',
        0.56,
        0.47,
        0.023,
        0.82,
        ('31421d', '658028', 'a5c347'),
        'sedge',
        'Broad arching blades shelter a group of brown spikes. Plant at the waterline.',
        869,
        4,
    ),
    Grass(
        'cotton-grass',
        'Cotton grass',
        0.32,
        0.23,
        0.008,
        0.47,
        ('58442c', '767c2f', 'a6ad51'),
        'cotton',
        'White tufts on tall, wiry stems for the edge of a bog or mountain pool.',
        128,
        5,
    ),
    Grass(
        'hare-tail-grass',
        'Hare’s-tail grass',
        0.224,
        0.185,
        0.009,
        0.24,
        ('634f27', '9a973c', 'cbbe67'),
        'tail',
        'Small cream seed heads on a close clump of dune grass.',
        442,
        4,
    ),
    Grass(
        'purple-fountain',
        'Purple fountain grass',
        0.79,
        0.646,
        0.017,
        0.88,
        ('402631', '833750', 'c66068'),
        'plume',
        'Long, wine-coloured leaves bend under soft pink bottlebrush plumes.',
        246,
        5,
    ),
    Grass(
        'wild-barley',
        'Wild barley',
        0.429,
        0.231,
        0.012,
        0.41,
        ('5b5128', '9e9e36', 'ceca5c'),
        'barley',
        'Barbed ears on golden, gently leaning stalks at the margin of a field.',
        151,
        5,
    ),
    Grass(
        'wood-rush',
        'Wood rush',
        0.261,
        0.32,
        0.021,
        0.67,
        ('163c27', '356f38', '7bb946'),
        'rush',
        'Glossy woodland leaves splay out from a low crown beneath forked brown flowers.',
        62,
    ),
    Grass(
        'verge-grass',
        'Grassy verge',
        0.246,
        0.175,
        0.012,
        0.65,
        ('465422', '72842b', 'b7be41'),
        '',
        'An uneven ribbon of grass along X, about two metres long. Set beside a path.',
        333,
        21,
    ),
    Grass(
        'meadow-grass',
        'Meadow grass patch',
        0.296,
        0.227,
        0.012,
        0.62,
        ('414823', '789030', 'c5c848'),
        '',
        'Clumps spaced to leave openings for field flowers. Centred on a patch of level ground.',
        35,
        29,
    ),
]
STRAW = ('6a4326', 'b58436', 'f1cd74')


def blade(m, root, d, reach, height, w, arch, spin, colours, shade, mown, far):
    """A twisting ribbon. Fold the wider leaves and keep the tips sharp."""
    side = np.cross(Y, d)
    bottom, mid, top = colours
    levels = (0, 0.59, 1) if far else (0, 0.33, 0.63, 0.857, 1)
    if mown:
        levels = (0, 0.21, 0.336)
    old = last = None
    g = object()
    folded = w > 0.015 and not far
    for t in levels:
        q = root + d * reach * (0.32 * t + 0.68 * t * t) + Y * height * t * (1 + arch * (1 - t))
        width = w * (0.76 + 0.59 * sin(t * pi)) * sqrt(max(0, 1 - t)) * (0.83 if mown else 1)
        if t == 1:
            width = 0
        col = blend(bottom, mid, t / 0.5) if t < 0.5 else blend(mid, top, (t - 0.5) * 2)
        if mown and t == levels[-1]:
            col = blend(col, 'dacf7d', 0.4)
        col = tint(col, shade)
        cross = width * (side * cos(t * spin) + d * sin(t * spin))
        row = [q - cross, q + cross]
        if folded:
            row.insert(1, q + width * 0.32 * (Y * t - d * (1 - t)))
        if last is not None:
            for j in range(len(row) - 1):
                c = tint(col, 1 - 0.19 * j)
                prev = tint(old, 1 - 0.19 * j)
                if width:
                    m.face([last[j], last[j + 1], row[j + 1], row[j]], [prev, prev, c, c], smooth=g)
                else:
                    m.face([last[j], last[j + 1], q], [prev, prev, c], smooth=g)
        old, last = col, row


def seedhead(m, at, d, kind, s, rng, dry):
    B = basis(d)[:, :2]

    def spoke(a):
        return B @ [cos(a), sin(a)]

    if kind in ('cotton', 'tail'):
        cotton = kind == 'cotton'
        r = (0.036 if cotton else 0.021) * s
        p = at + d * r * (0.69 if cotton else 1.16)
        shade = 'd4ccba' if cotton else 'd7ae70'
        tip = 'fffefa' if cotton else 'fff2c7'
        m.lathe(
            p,
            [
                (0, -0.93 * r, '926639'),
                (0.87 * r, -0.39 * r, shade),
                (r, 0.22 * r, tip),
                (0.74 * r, r * (0.84 if cotton else 1.49), tip),
                (0, r * (1.13 if cotton else 2.1), tip),
            ],
            8,
            tip,
            axis=d,
            phase=0.41,
            smooth=True,
        )
        for j in range(13 if cotton else 9):
            out = spoke(j * 2.4)
            side = spoke(j * 2.4 + pi / 2) * r * 0.38
            a = p + r * (0.78 * out - 0.27 * d)
            b = p + r * (out * 1.13 + d * rng.uniform(0.48, 1.17 if cotton else 2.01))
            if cotton:
                m.face(
                    [a - side, b - side * 0.47, b + d * 0.06 * r, b + side * 0.47, a + side],
                    [shade, tip, tip, tip, shade],
                )
            else:
                m.face([a - side, b, a + side], [shade, tip, tip])
    elif kind in ('sedge', 'plume', 'barley'):
        plume = kind == 'plume'
        r = {'sedge': 0.011, 'barley': 0.014, 'plume': 0.026}[kind] * s
        length = r * (10 if plume else 8)
        body, tip = ('8d314d', 'faac9c') if plume else ('7a4424', 'cd9449')
        if dry or kind == 'barley':
            body, tip = 'ac6823', 'ffe491'
        points = [
            (0, 0, body),
            (0.65 * r, 0.12 * length, body),
            (r, 0.51 * length, body),
            (0.72 * r, 0.86 * length, tip),
            (0, length, tip),
        ]
        m.lathe(at, points, 6, body, axis=d, smooth=True)
        for j in range(32 if plume else 18):
            t = j / (32 if plume else 18)
            v = spoke(j * 2.4)
            right = spoke(j * 2.4 + pi * 0.5)
            a = at + d * length * t * 0.88 + v * r * 0.49
            width = right * r * (0.58 if plume else 0.52)
            awn = (0.25 if plume else 0.14) * rng.uniform(0.71, 1.49)
            b = a + v * r * (1 - t * 0.88) * (2.23 if plume else 0.84) + d * length * awn
            c = blend(body, tip, 0.34 + 0.46 * t)
            m.face([a - width, b, a + width], [body, tip, c])
            if kind == 'barley':
                q = b + v * r + d * length * (0.61 - t * 0.29)
                m.face([b - width * 0.39, q, b + width * 0.34], [c, 'fff2a9', tip])
                pip(m, b - 0.47 * r * d, r * 0.49, c, d, depth=1.68, sides=3)
    elif kind == 'oat':
        end = at + 0.161 * s * d
        m.cylinder(at, end, (0.002, 0.0009), 'ba8537', 3)
        for j in range(6):
            a = mix(at, end, (j + 0.35) / 6)
            stem = unit(d + spoke(j * 2.392) * 1.46)
            b = a + stem * s * (0.066 - j * 0.006)
            m.cylinder(a, b, 0.00136, 'bda056', 3, caps=False)
            for i in (0, 1):
                v = unit(-Y + spoke(j * 2.392 + 0.49 * i) * 0.44)
                pip(
                    m,
                    b + 0.014 * s * v + s * 0.011 * i * stem,
                    0.009 * s,
                    'd6ae54' if i else 'f7d584',
                    v,
                    depth=2.46,
                    sides=4,
                    pointed=True,
                )
    else:
        for j in range(6):
            v = unit(d * 0.76 + spoke(j * tau / 6))
            q = at + v * rng.uniform(0.028, 0.061) * s
            m.cylinder(at, q, 0.00171, '907239', 3, caps=False)
            for i in range(3):
                out = unit(v + 0.86 * spoke(i * 2.11))
                pip(
                    m,
                    q + out * 0.009,
                    s * 0.0088,
                    rng.choice(['703f24', '8d5428', 'bc8539']),
                    out,
                    sides=4,
                    depth=1.51,
                    pointed=True,
                )


def crowns(spec):
    rng = Random(spec.seed)
    for j in range(spec.tufts):
        if spec.slug == 'verge-grass':
            p = V((j - 10) * 0.093 + rng.uniform(-0.049, 0.049), 0, rng.uniform(-0.142, 0.142))
        elif spec.slug == 'meadow-grass':
            p = radial(j * 2.399) * sqrt(j) * 0.151 + rng.uniform(-0.117, 0.117) * V(1, 0, -0.72)
        else:
            p = radial(j * 2.398) * sqrt(j) * spec.spread * 0.44
        yield p, (1 if j == 0 else rng.uniform(0.48 if spec.tufts > 7 else 0.56, 1.05))


def tussock(spec, state):
    far = state == 'distant'
    dry = state == 'dry'
    mown = state == 'mown'
    moving = state == 'breeze'
    flower = spec.flower if state not in ('green', 'mown') else ''
    m = Mesh(rough=0.87, both=True)
    colours = STRAW if dry else spec.shades
    for j, (at, size) in enumerate(crowns(spec)):
        rng = Random(spec.seed * 43 + j)
        h = spec.height * size * (0.77 if dry else 1)
        span = spec.spread * size
        width = spec.width * size
        if moving and j:
            # All keys start and finish at rest. Each crown pivots independently.
            keys = [
                (
                    i * 0.5,
                    0,
                    1.66 * sin(i * pi / 4),
                    -(3.47 + 1.39 * cos(j * 3.19)) * sin(i * pi / 4) - 1.54 * sin(i * pi / 2),
                )
                for i in range(9)
            ]
            m.joint(len(m.faces), 'Crown ' + str(j), at, keys)
        count = 24 if spec.tufts > 7 else 37
        for i in range(count):
            angle = i * 2.398 + rng.uniform(-0.41, 0.41)
            d = radial(angle)
            f = sqrt((i + 0.5) / count)
            p = at + d * f * span * (0.56 if spec.tufts > 7 else 0.234)
            reach = f * span * rng.uniform(0.68, 1.17)
            rise = h * (1 - f**2 * spec.bend) * rng.uniform(0.73, 1.26)
            w = width * rng.uniform(0.69, 1.19)
            arch = spec.bend * f * h / rise * 1.93
            spin = rng.uniform(-1.14, 1.14)
            tinting = rng.uniform(0.78, 1.24)
            if far and i % 3:
                continue
            blade(m, p, d, reach, rise, w * (1.58 if far else 1), arch, spin, colours, tinting, mown, far)
        if not flower:
            continue
        for i in range(3 if j == 0 else 2):
            d = radial(2.413 * i + j * 1.84 + 0.28)
            s = rng.uniform(0.71, 1.06) * (0.61 + 0.39 * size)
            height = spec.height * rng.uniform(1.39, 2.1) * s * (0.8 if dry else 1)
            if flower == 'plume':
                height *= 0.74
            lean = span * rng.uniform(0.41, 1.27)
            base = at + d * 0.041 * size
            path = [
                base + Y * height * t * (1 + 0.281 * (1 - t)) + d * lean * (0.42 * t + 0.58 * t * t)
                for t in (0, 0.38, 0.72, 1)
            ]
            line = (
                ('7b5c33', '907632', 'b49246', 'bca357')
                if not dry
                else ('70542c', 'ab813c', 'c6a153', 'd1ac6a')
            )
            if flower == 'plume' and not dry:
                line = ('5e2934', '823140', 'a4535a', 'bc525f')
            w = min(0.006, max(0.0028, width * 0.29))
            m.pipe(path, [w, w * 0.93, w * 0.85, w * 0.76], list(line), n=4)
            seedhead(m, path[-1], unit(path[-1] - path[-2]), flower, s, rng, dry)
    return m


def make(add):
    for spec in MEADOW:
        base = ('seed', 'Seed heads') if spec.flower else ('green', 'Green')
        states = []
        lods = {}
        if spec.flower:
            states.append(
                (
                    'green',
                    'New leaves',
                    'The leafy crown before the stalks rise.',
                    partial(tussock, spec, 'green'),
                )
            )
        else:
            states.append(
                (
                    'distant',
                    'Distant',
                    'Broader blades cover the same ground with fewer faces.',
                    partial(tussock, spec, 'distant'),
                )
            )
            lods['green'] = 'distant'
            states.append(
                (
                    'mown',
                    'Mown',
                    'Short grass with pale, blunt tips where the blades were cut.',
                    partial(tussock, spec, 'mown'),
                )
            )
        states.append(
            ('dry', 'Dry', 'Lower, straw-coloured grass after a dry spell.', partial(tussock, spec, 'dry'))
        )
        if spec.tufts <= 5:
            states.append(
                (
                    'breeze',
                    'Breeze',
                    'A four-second loop with the outer tufts bending in the wind.',
                    partial(tussock, spec, 'breeze'),
                )
            )
        add(
            spec.slug,
            spec.name,
            'Nature',
            'grass grasses meadow tuft groundcover environment ' + spec.flower,
            spec.text,
            partial(tussock, spec, base[0]),
            (24, 17 if spec.flower else 27),
            base=base,
            states=states,
            section='Grasses',
            lods=lods,
        )

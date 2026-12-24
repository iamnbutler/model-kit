"""Field flowers from the rhizome up. A socket is always the centre of a calyx.
The spray uses the same three sockets for every head, including bare stems.
"""

from functools import partial
from math import cos, pi, sin, sqrt, tau

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, basis, blend, mix, tint, unit

from wildleaf import leaf, petal, pip, radial, trumpet, veins

GREEN = '567536'
LIME = '8ba345'


def plant(size=0.03):
    return Mesh(both=True, paint=veins(), rough=0.78, ao=size)


def stalk(m, path, r, c=GREEN, n=5):
    m.pipe(
        path,
        np.linspace(r, r * 0.68, len(path)),
        [tint(c, 0.78 + 0.39 * t) for t in np.linspace(0, 1, len(path))],
        n=n,
    )


def eye(m, at, axis, size, shade, pollen, n=13):
    m.lathe(
        at,
        [
            (size * 0.84, -0.18 * size, shade),
            (size, 0.11 * size, shade),
            (0.73 * size, 0.42 * size, pollen),
            (0, 0.61 * size, pollen),
        ],
        9,
        shade,
        axis=axis,
        smooth=True,
        caps=(True, False),
    )
    B = basis(axis)[:, :2]
    for i in range(n):
        t = sqrt((i + 0.5) / n)
        d = B @ [cos(2.4 * i), sin(2.4 * i)]
        base = at + size * (d * t * 0.91 + axis * (0.58 - 0.32 * t * t))
        pip(m, base, size * 0.48 / sqrt(n), tint(pollen, 1 - 0.18 * sin(4 * i)), axis, sides=3, depth=1.6)


def calyx(m, at, axis, r, green=GREEN, n=5):
    m.lathe(
        at,
        [(0.09 * r, -0.18 * r), (0.21 * r, -0.078 * r), (0.214 * r, 0.014 * r)],
        7,
        green,
        axis=axis,
        smooth=True,
    )
    for i in range(n):
        petal(
            m,
            at - axis * r * 0.11,
            axis,
            tau * i / n,
            r * 0.46,
            r * 0.078,
            [(0, 0), (0.64, 0.121), (1, 0.153)],
            (green, LIME),
            shape=(0, 1, 0),
        )


HEADS = {
    'daisy': ('Oxeye daisy', 18, 0.133, ['c49146', 'efdcb4', 'fffeec', 'fffef4'], 'd47719', 'ffca2a'),
    'cosmos': ('Rose cosmos', 8, 0.35, ['802245', 'b9255b', 'ee5686', 'ff9db4'], 'a23928', 'ffd43d'),
    'chicory': ('Blue chicory', 12, 0.213, ['32246d', '5558ca', '7394fc', 'a8c1ff'], '54347d', 'c2ccff'),
    'susan': ('Black-eyed Susan', 13, 0.22, ['71302a', 'dc6216', 'ffb316', 'ffda26'], '4b2029', '753521'),
    'spent': ('Seed heads', 0, 0, [], '795037', 'ba8d49'),
}


def head(m, at, axis, r, kind, detail=False):
    _name, count, width, dye, base, pollen = HEADS[kind]
    calyx(m, at, axis, r)
    if kind == 'spent':
        for i in range(9):
            petal(
                m,
                at,
                axis,
                i * tau / 9,
                r * 0.47,
                r * 0.074,
                [(0, 0), (0.63, 0), (1, -0.39)],
                ('a5683d', 'dca862'),
                shape=(0, 1, 0),
            )
    for i in range(count):
        t = i * tau / count
        up = 0.13 + 0.08 * sin(9 * i)
        if kind == 'susan':
            up -= 0.42
        elif kind == 'cosmos':
            up += 0.14
        length = r * (1 + 0.058 * sin(i * 4.7))
        curve = [(0, 0.015), (0.36, 0.075), (0.78, 0.127 + up * 0.62), (1.0, up)]
        cuts = 4 if kind in ('cosmos', 'chicory') else 2
        petal(
            m,
            at,
            axis,
            t,
            length,
            width * length,
            curve,
            dye,
            shape=(0.58, 0.78, 1, 0.64),
            flutes=cuts,
            ruffle=0.13 if cuts == 4 else 0.06,
            fold=0.27,
            phase=i * 0.34,
            inset=r * 0.12,
        )
    if kind == 'susan':
        m.lathe(
            at,
            [
                (r * 0.25, 0.01 * r, base),
                (r * 0.27, 0.15 * r, '3f2331'),
                (r * 0.18, 0.31 * r, '432130'),
                (0, 0.4 * r, '5a3030'),
            ],
            11,
            base,
            axis=axis,
            smooth=True,
        )
    else:
        eye(m, at + axis * r * 0.081, axis, r * (0.21 if count else 0.27), base, pollen, 38 if detail else 13)
    if kind in ('chicory', 'susan'):
        B = basis(axis)[:, :2]
        for i in range(11):
            q = B @ [cos(i * tau / 11), sin(i * tau / 11)]
            p = at + q * r * 0.216 + axis * r * 0.22
            if kind == 'chicory':
                tip = p + (axis + q * 0.58) * r * 0.18
                m.cylinder(p - axis * 0.18 * r, tip, 0.013 * r, 'eee0ff', n=3, caps=False)
                p = tip
            pip(m, p, 0.03 * r, 'f1ae27' if kind == 'susan' else 'f7edff', axis, sides=3)


def detached(kind):
    m = plant(0.008)
    head(m, O, Y, 0.055, kind, True)
    return m


# The curved stems, leaves and joints are independent of the chosen flower.
SOCKETS = [
    (V(-0.108, 0.324, 0.023), unit(V(-0.47, 0.7, 0.62)), 0.046),
    (V(0.036, 0.438, -0.042), unit(V(0.28, 0.73, 0.57)), 0.056),
    (V(0.122, 0.245, 0.076), unit(V(0.58, 0.74, 0.38)), 0.04),
]


def meadow(kind):
    m = plant(0.021)
    for i in range(9):
        leaf(
            m,
            O,
            radial(2.4 * i),
            0.123 + 0.027 * sin(i * 7),
            0.024,
            0.03 + 0.021 * cos(i * 3),
            0.039,
            '638937',
            shape=(0.26, 0.74, 0.56, 0.92, 1, 0.65),
        )
    bases = [V(-0.024, 0.095, 0.014), V(0.011, 0.15, -0.007), V(0.042, 0.081, 0.027)]
    for i, (p, axis, r) in enumerate(SOCKETS):
        base = bases[i]
        start = base * V(0.3, 0, 0.4)
        midway = mix(base, p, 0.61) - 0.48 * r * Z
        stalk(m, [start, base, midway, p - axis * r * 0.42, p], 0.0046)
        for j, q in enumerate([mix(start, base, 0.35), base, mix(base, midway, 0.38), midway]):
            a = 2.1 * i + j * 2.4
            leaf(
                m,
                q,
                radial(a),
                0.107 - j * 0.015,
                0.018 - j * 0.002,
                0.034,
                0.022 - j * 0.003,
                '618133',
                shape=(0.52, 0.94, 1, 0.81),
                rib=0.21,
            )
    for i, (point, axis, r) in enumerate(SOCKETS):
        if kind != 'bare':
            head(m, point, axis, r, kind)
    return m


def register(add, slug, name, tags, callback, variants, view=(14, 24), summary=None):
    first, label, note = variants[0]
    add(
        slug,
        name,
        'Nature',
        'flowers flower flora wildflower plant environment ' + tags,
        note,
        partial(callback, first),
        view,
        base=(first, label),
        section='Flowers',
        states=[(s, n, t, partial(callback, s)) for s, n, t in variants[1:]],
        **({'summary': summary} if summary else {}),
    )


def make(add):
    head_tags = 'daisy cosmos chicory susan pink white blue yellow ray petals seed'
    heads = [
        (s, title, note)
        for (s, (title, *_)), note in zip(
            HEADS.items(),
            [
                'Ivory rays around a yellow pollen button.',
                'Eight fluted pink petals with a crimson eye.',
                'Split blue rays around a ring of pale forked stamens.',
                'Recurved amber rays under a dark, raised cone.',
                'The dry centre after the petals fall.',
            ],
        )
    ]
    register(
        add,
        'wildflower-head',
        'Wildflower head',
        head_tags + ' calyx bloom',
        detached,
        [(s, n, t + ' Mount at the calyx with +Y along the stem.') for s, n, t in heads],
        (21, 52),
    )
    heads = heads[1:2] + heads[:1] + heads[2:]
    register(
        add,
        'meadow-spray',
        'Meadow wildflowers',
        head_tags + ' spray stem meadow',
        meadow,
        [(s, n, t + ' Three stems share a single planting point.') for s, n, t in heads]
        + [
            (
                'bare',
                'Bare stems',
                'Three curved stems ready for new heads. The tallest tip is at (0.036, 0.438, −0.042) m.',
            )
        ],
        (14, 23),
        'The three leafed stems keep their shape as the heads change. The separate Wildflower head fits each tip.',
    )
    spring(add)
    summer(add)
    spires(add)


def rosette(m, reach, num, colour, rise=0.055, height=0.047, width=0.21, shape=(0.68, 1, 0.67)):
    for i in range(num):
        scale = 0.79 + 0.18 * sin(i * 4.1)
        leaf(
            m,
            O,
            radial(i * 2.4),
            reach * scale,
            width * reach * scale,
            rise * (1 + 0.61 * cos(i * 2.2)),
            height,
            tint(colour, 0.96 + 0.13 * cos(i * 3.8)),
            shape=shape,
        )


def stamens(m, p, axis, r, n, length, colour='f4ba41', stems='fff6a1'):
    B = basis(axis)[:, :2]
    for i in range(n):
        d = B @ [cos(i * tau / n), sin(i * tau / n)]
        top = p + d * r * 0.32 + axis * (length * (1 + 0.16 * sin(i * 2.4)))
        m.cylinder(p + d * r * 0.1, top, r * 0.022, stems, n=4, caps=False)
        pip(m, top, r * 0.065, colour, axis, sides=4, depth=1.71)


def tulip(kind):
    m = plant(0.027)
    axis = unit(Y + 0.17 * X + 0.26 * Z)
    p = V(0.029, 0.315, 0.009)
    stalk(m, [O, V(-0.012, 0.124, -0.009), p - 0.096 * axis, p], 0.0064, '6c8d3a', 7)
    for i in range(5):
        leaf(
            m,
            V(-0.012, 0.124, -0.009) * ((0.005 + 0.02 * i) / 0.124),
            radial(2.4 * i),
            0.113 + 0.046 * cos(i * 4.5),
            0.035,
            0.074 + 0.032 * i,
            0.073,
            '598453',
            shape=(0.66, 1.0, 0.91, 0.73, 0.52, 0.25),
            rib=0.43,
            twist=0.52,
        )
    tones = {
        'coral': ('ae142f', 'd82244', 'fc4450', 'ff9272'),
        'parrot': ('b5361c', 'ed3c22', 'ff8224', 'ffe46d'),
        'bud': ('708339', 'b64631', 'd83744', 'f48171'),
        'ivory': ('efb44c', 'ffe6a9', 'fffee4', 'fff9ed'),
    }[kind]
    for i in range(6):
        spread = (0.37 if kind == 'bud' else 0.79 if kind == 'parrot' else 0.6) * (0.91 if i % 2 else 1)
        r = 0.085 * (1 + 0.053 * sin(2.1 * i))
        curve = [
            (0.0, 0.0),
            (0.73 * spread, 0.13),
            (spread, 0.48),
            (0.94 * spread, 0.79),
            (spread * (0.25 if kind == 'bud' else 1.22 if kind == 'parrot' else 0.76), 1.0),
        ]
        c = (tones[0], tones[1], blend(tones[1], tones[2], 0.68), tones[2], tones[3])
        petal(
            m,
            p,
            axis,
            tau * i / 6,
            r,
            0.035,
            curve,
            c,
            shape=(0.12, 0.78, 1, 0.86, 0.39),
            flutes=6,
            fold=0.18,
            ruffle=0.19 if kind == 'parrot' else 0.05,
            phase=0.4 * i,
        )
    stamens(m, p, axis, 0.04, 6, 0.048, '553229', 'f49c39')
    pip(m, p + axis * 0.032, 0.009, 'c0bf47', axis, depth=3, sides=6)
    return m


def daffodil(kind):
    m = plant()
    for i in range(9):
        leaf(
            m,
            O,
            radial(2.4 * i),
            0.065 + 0.052 * sin(i * 2.6),
            0.012,
            0.177 + 0.081 * cos(i * 4),
            0.05,
            '738f47',
            rib=0.39,
        )
    for i in range(2):
        a = V(0.028 if i == 0 else -0.047, 0.354 if i == 0 else 0.247, -0.024 if i == 0 else 0.02)
        axis = unit(V(0.53 if i == 0 else -0.29, 0.17, 1))
        p = a + axis * 0.043
        stalk(m, [V(0.011 * i, 0, 0.004 * i), a * 0.41 + 0.013 * Z, a - 0.03 * Y, a, p], 0.0052, '7f963d')
        leaf(m, a - 0.036 * Y, -unit(V(axis[0], 0, axis[2])), 0.038, 0.009, 0.047, 0.014, 'd8b36c')
        gold = kind == 'gold'
        for j in range(6):
            petal(
                m,
                p,
                axis,
                j * tau / 6 + 0.22,
                0.063,
                0.024,
                [(0, 0), (0.48, 0.07), (0.81, -0.01 if j % 2 else 0.14), (1, -0.06)],
                ('e88d0a', 'ffd622', 'ffdf48', 'fff362') if gold else ('eab439', 'fff2c9', 'fffdec', 'fffdf6'),
                shape=(0.3, 0.96, 0.74, 0),
                flutes=4,
            )
        trumpet(
            m,
            p,
            axis,
            0.025,
            [(0, 0.43), (0.74, 0.7), (1.24, 0.71), (1.55, 0.85), (1.65, 1.05)],
            ['b04e18', 'e78b15', 'ffab0a', 'ffcd27', 'ffeb4a']
            if gold
            else ['c23e11', 'f36512', 'ff8320', 'ff6927', 'f64816'],
            18,
            points=9,
            flare=0.11,
        )
        stamens(m, p, axis, 0.023, 6, 0.033, 'f6b20a')
    return m


def snowdrop(kind):
    m = plant(0.01)
    for i in range(10):
        leaf(
            m,
            O,
            radial(2.4 * i),
            0.069 + 0.032 * sin(i * 2.6),
            0.007,
            0.075 + 0.034 * cos(i * 4),
            0.025,
            '598963',
            rib=0.38,
        )
    for i in range(5):
        d = radial(i * 2.4)
        top = 0.045 * d + (0.137 + 0.025 * sin(3.8 * i)) * Y
        p = top + 0.019 * d - 0.016 * Y
        axis = unit(d * 0.19 - Y)
        stalk(
            m,
            [i * 0.002 * d, top * 0.59 - d * 0.012, top - 0.009 * d - 0.013 * Y, top, top + 0.012 * d, p],
            0.0019,
        )
        pip(m, p, 0.0059, '82a638', axis, depth=1.48, sides=7)
        leaf(m, top - 0.009 * d - 0.013 * Y, d, 0.051, 0.004, 0.023, 0.006, '719556')
        trumpet(
            m,
            p,
            axis,
            0.012,
            [(0.2, 0.24), (0.8, 0.6), (1.37, 0.63), (1.49, 0.5)],
            ['efeed6', 'fffdf2', '89a23a', 'f8fff0'],
            9,
            points=3,
            flare=0.11,
        )
        open_ = kind == 'open'
        for j in range(3):
            petal(
                m,
                p,
                axis,
                j * tau / 3 + 0.35 * i,
                0.034,
                0.01,
                [(0.04, 0.1), (0.32, 0.43), (0.51 if open_ else 0.36, 0.83), (0.78 if open_ else 0.15, 1)],
                ['b7c5ac', 'fffee9', 'fffef5', 'edf5fa'],
                shape=(0.15, 0.68, 1, 0.46),
                flutes=4,
            )
    return m


def poppy(kind):
    m = plant()
    rosette(m, 0.177, 10, '5b7a4b', 0.047, 0.046, 0.14, (0.31, 0.74, 0.46, 1, 0.49, 0.88, 0.41, 0.67))
    for i, (x, h) in enumerate([(0.047, 0.455), (-0.096, 0.306), (0.118, 0.228)]):
        axis = unit(V(x * 5, 0.84, 0.52 + 0.2 * i))
        p = V(x, h, (i - 1) * 0.036)
        mid = mix(O, p, 0.59) + V(-0.017, 0.011, 0.012)
        stalk(m, [O, mid, mix(mid, p, 0.61) - axis * 0.019, p - axis * 0.034, p], 0.0041, '66823f')
        leaf(
            m,
            mid,
            radial(2.2 * i),
            0.065,
            0.014,
            0.052,
            0.022,
            '647e42',
            shape=(0.49, 1, 0.58, 0.92, 0.46, 0.71),
        )
        if kind == 'pod' or i == 2:
            r = 0.022 if i != 2 else 0.014
            m.lathe(
                p,
                [
                    (r * 0.24, 0, '638544'),
                    (r, 0.67 * r, '94a458'),
                    (0.84 * r, 1.58 * r, 'a0b569'),
                    (0.48 * r, 1.93 * r, '717d3c'),
                    (0.84 * r, 2 * r, '9f914e'),
                ],
                10,
                GREEN,
                axis=axis,
                smooth=True,
            )
            for j in range(7):
                q = p + axis * r * 2.04
                v = basis(axis)[:, :2] @ [sin(j * tau / 7), cos(j * tau / 7)]
                m.cylinder(q, q + v * 0.74 * r, 0.046 * r, '614d2d', n=3, caps=False)
            continue
        r = 0.072 if i == 0 else 0.058
        tones = (
            ['441829', '941021', 'ed2920', 'fa3924', 'ff5542']
            if kind == 'scarlet'
            else ['851e20', 'dc5620', 'ff9116', 'ffbd21', 'ffdf5b']
        )
        for j in range(4):
            petal(
                m,
                p,
                axis,
                j * pi / 2 + 0.14 * i,
                r,
                r * 0.83,
                [(0, 0), (0.25, 0.14), (0.64, 0.23), (0.95, 0.38 + 0.18 * (j % 2)), (1, 0.58 + 0.23 * (j % 2))],
                tones,
                shape=(0.12, 0.39, 0.84, 1, 0.87),
                fold=0.25,
                flutes=8,
                ruffle=0.115,
                phase=j * 0.7,
            )
        stamens(m, p + axis * 0.009, axis, r, 21, 0.011, '29152a', '481a31')
        pip(m, p + axis * 0.017, r * 0.186, 'b0ab51', axis, depth=1.15, sides=9)
    return m


def spring(add):
    register(
        add,
        'tulip',
        'Cupped tulip',
        'tulips bulb spring garden coral yellow red ivory bud',
        tulip,
        [
            ('coral', 'Coral', 'An upright scarlet cup, with six overlapping petals on a bowed stem.'),
            ('bud', 'In bud', 'A tight bud with the outer petals still closed around the stamens.'),
            ('parrot', 'Parrot tulip', 'Broad golden tips turn out at the edge of the orange cup.'),
            ('ivory', 'Ivory', 'Cream petals with a deep yellow throat and dark stamens.'),
        ],
        (18, 27),
    )
    register(
        add,
        'hoop-daffodil',
        'Trumpet daffodils',
        'daffodil narcissus spring bulb yellow orange white',
        daffodil,
        [
            ('gold', 'Golden', 'Two fluted trumpets nod above a tuft of narrow leaves.'),
            ('pheasant', 'Orange rim', 'Ivory stars around tangerine trumpets with frilled rims.'),
        ],
        (9, 21),
    )
    register(
        add,
        'snowdrop',
        'Snowdrop clump',
        'snowdrops white spring bulbs',
        snowdrop,
        [
            ('open', 'Open', 'Pendulous white bells have a ring of green on the three shorter inner petals.'),
            ('closed', 'Closed', 'Five heads with the long outer petals drawn together.'),
        ],
        (17, 12),
    )
    register(
        add,
        'field-poppy',
        'Field poppies',
        'poppy poppies red orange scarlet seed capsule meadow',
        poppy,
        [
            ('scarlet', 'Scarlet', 'Two bowls of crinkled scarlet petals and a green seed pod.'),
            ('apricot', 'Apricot', 'Warm orange cups with a ring of inky stamens.'),
            ('pod', 'Seed pods', 'Three bare seed capsules with ribbed crowns.'),
        ],
        (15, 29),
    )


def sunflower(kind):
    ripe = kind == 'ripe'
    m = plant(0.07)
    bend = V(0.031, 1.045, -0.02)
    axis = unit(V(0.26, -0.41 if ripe else 0.38, 1))
    p = bend + V(0.018, 0.078 if ripe else 0.16, 0.122)
    path = [O, V(0.045, 0.32, -0.018), V(-0.029, 0.67, -0.01), bend, p - axis * 0.07, p]
    stalk(m, path, 0.018, '698238', 8)
    for j in range(8):
        i, turn = divmod(j, 3)
        at = mix(path[i], path[i + 1], (turn + 1) / 3)
        d = radial(j * 2.418)
        size = 0.27 * (1 - 0.072 * i) * (0.96 + sin(j * 3.6) * 0.16)
        end = at + d * size * 0.35 + 0.045 * Y
        stalk(m, [at, end], 0.007)
        leaf(
            m,
            end,
            d,
            size,
            size * 0.41,
            -0.102 if ripe else -0.047,
            0.063,
            'a98637' if ripe else '59802f',
            shape=(0.86, 0.97, 1, 0.81, 0.57, 0.37, 0.21),
            rib=0.25,
        )
    r = 0.183
    calyx(m, p, axis, r * 1.44, '56702f', 16)
    for j in range(25):
        t = tau * j / 25
        petal(
            m,
            p - axis * 0.008,
            axis,
            t,
            0.183,
            0.031,
            [(0, 0), (0.38, -0.08), (0.57, -0.13)],
            ('42582d', '708334', '829a49'),
            shape=(0, 1, 0),
        )
        if not ripe or j % 4 == 0:
            curve = [(0.3, 0), (0.59, 0.06), (0.79, 0.072 + 0.079 * sin(j * 4)), (1, 0.18 * sin(j * 2.4))]
            if ripe:
                curve = [(0.31, 0), (0.59, -0.048), (0.67, -0.24), (0.62, -0.39)]
            petal(
                m,
                p,
                axis,
                t,
                r * (0.96 + sin(j * 3.68) * 0.093),
                0.027,
                curve,
                ['bf5612', 'e7950e', 'ffbf04', 'ffea53']
                if not ripe
                else ['784b30', 'c89a3a', 'b67930', 'c69754'],
                flutes=4,
                shape=(0.19, 1, 0.77, 0),
                fold=0.24,
            )
    # Spiral arrangement of individual seeds. The disc droops on the ripe head.
    m.lathe(
        p,
        [
            (r * 0.43, -0.02, '698037'),
            (r * 0.51, 0.011, '815227'),
            (r * 0.46, 0.023, '5f3521'),
            (r * 0.27, 0.029, '493028'),
            (0, 0.035, '39262d'),
        ],
        24,
        '5c392c',
        axis=axis,
        smooth=True,
    )
    B = basis(axis)
    for j in range(218):
        t = sqrt((j + 0.5) / 218)
        d = B @ [cos(j * 2.4), sin(j * 2.4), 0]
        c = blend('392733', '93714b', t**2) if ripe else blend('522834', 'ffac10', t**3)
        q = p + r * 0.48 * t * d + (0.036 - 0.018 * t * t) * axis
        pip(m, q, 0.0059, tint(c, 1 + 0.14 * sin(j * 17)), axis, sides=4, depth=1.12)
    return m


def dandelion(kind):
    m = plant(0.011)
    rosette(m, 0.136, 12, '689a38', 0.023, 0.028, 0.132, (0.42, 0.78, 0.44, 1, 0.53, 0.91, 0.3, 0.69))
    for j, (x, h) in enumerate([(0.036, 0.242), (-0.069, 0.169)]):
        p = V(x, h, 0.037 * (2 * j - 1))
        stalk(m, [O, p * 0.56 + X * 0.02, p], 0.0037, '88a533')
        axis = unit(Y + Z * 0.37 + X * (0.67 - j))
        calyx(m, p, axis, 0.033)
        if kind == 'gold':
            for i in range(57):
                r = 0.041 * (1 - 0.01 * i)
                c = 'ffc922' if i < 38 else 'ffac12'
                petal(
                    m,
                    p,
                    axis,
                    i * 2.4,
                    r,
                    0.006,
                    [(0, 0.02), (0.58, 0.17 + i * 0.012), (1, 0.15 + i * 0.027)],
                    ('d88615', c, 'ffe936'),
                    shape=(0.12, 0.76, 1),
                    flutes=2,
                )
        else:
            centre = p + axis * 0.032
            pip(m, centre, 0.013, 'b49663', sides=8)
            m.cylinder(p, centre, 0.003, '9b9962', n=5)
            for i in range(112):
                y = 0.99 - 1.89 * i / 112
                d = unit(radial(i * 2.4) * sqrt(1 - y * y) + Y * y)
                if d @ axis < -0.86 or (kind == 'drifting' and d[0] + 0.33 * d[1] > 0.32):
                    continue
                q = centre + d * (0.041 + 0.002 * sin(i * 7))
                t = basis(d)[:, 0] * 0.00066
                m.face([centre, q + t, q - t], ['bca87d', 'e7d9b7', 'f7f1d9'])
                for a in range(3):
                    side = basis(d) @ [cos(a * 2.094), sin(a * 2.094), 0] * 0.009
                    w = np.cross(side, d) * 0.42
                    end = q + side + d * 0.005
                    m.face([q, end + w, end - w], ['c8bda3', 'fffde9', 'fffdf1'])
    return m


def clover(kind):
    m = plant(0.013)
    for i in range(10):
        q = radial(2.4 * i) * (0.064 + 0.023 * sin(3.55 * i)) + Y * (0.054 + 0.036 * cos(4 * i))
        stalk(m, [O, q], 0.0019, n=4)
        count = 4 if kind == 'lucky' and i == 2 else 3
        for j in range(count):
            d = radial(j * tau / count + i)
            for sign in (-1, 1):
                axis = d + np.cross(Y, d) * sign * 0.22
                leaf(
                    m,
                    q,
                    axis,
                    0.035,
                    0.009,
                    0.007,
                    0.009,
                    '4e933e',
                    shape=(0.47, 0.89, 1, 0.76),
                    rib=0.3,
                    tip='97b953',
                )
    if kind == 'lucky':
        return m
    for i in range(3):
        p = radial(i * 2.12 + 1.58) * 0.067 + Y * (0.153 + 0.031 * cos(5 * i))
        stalk(m, [O, p * 0.64 - X * 0.013, p], 0.0027, '719445')
        for j in range(43):
            h = 0.98 - 1.75 * j / 43
            axis = radial(2.4 * j) * sqrt(1 - h * h) + Y * h
            base = p + axis * 0.012
            side = basis(axis)[:, 0] * 0.0067
            tip = base + (axis + Y * 0.49) * 0.012
            c = 'f487b3' if kind == 'red' else 'fff8dc'
            low = '942752' if kind == 'red' else 'bdab82'
            m.face([p, base + side, tip, base - side], [low, c, tint(c, 1.36), low], axis)
            m.face([p, base + side, base + Y * 0.012], [low, tint(c, 0.8), c])
    return m


def anemone(kind):
    m = plant(0.013)
    shade, petaltip = ('6643af', 'c1b2fe') if kind == 'purple' else ('ba1641', 'ff4f63')
    for i in range(3):
        d = radial(2.4 * i)
        p = d * 0.104 + Y * (0.24 + 0.055 * sin(i * 2.4))
        axis = unit(Y * 0.73 + Z * 0.6 + d * 0.48)
        joint = p * 0.62 + 0.014 * d
        stalk(m, [O, joint, p - 0.046 * axis, p], 0.0035, '618038')
        for j in range(3):
            a = j * tau / 3 + i
            end = joint + 0.05 * radial(a) + 0.006 * Y
            stalk(m, [joint, end], 0.0022, n=4)
            for k in (-1, 0, 1):
                leaf(
                    m,
                    end,
                    radial(a + k * 0.72),
                    0.054,
                    0.013,
                    0.002,
                    0.017,
                    '719138',
                    shape=(0.32, 0.82, 0.43, 1, 0.6),
                )
        for j in range(7):
            petal(
                m,
                p,
                axis,
                j * tau / 7,
                0.064,
                0.026,
                [(0.04, 0), (0.5, 0.08), (0.86, 0.24), (1, 0.26 + 0.14 * sin(i + j))],
                ['eee4ef', shade, blend(shade, petaltip, 0.57), petaltip],
                shape=(0.15, 0.87, 1, 0.38),
                flutes=4,
                fold=0.21,
                ruffle=0.12,
            )
        eye(m, p + axis * 0.007, axis, 0.016, '211627', '432854')
        stamens(m, p, axis, 0.066, 17, 0.021, '392535', '9476b8')
    return m


def lily(kind):
    m = plant(0.018)
    p = V(0.028, 0.62, -0.032)
    stalk(m, [O, p * 0.33 - X * 0.021, p * 0.69, p], 0.0072, '6d8d38')
    for i in range(18):
        q = i / 20
        base = (
            mix(O, p * 0.33 - X * 0.021, q / 0.33)
            if q < 0.33
            else mix(p * 0.33 - X * 0.021, p * 0.69, (q - 0.33) / 0.36)
            if q < 0.69
            else p * q
        )
        leaf(m, base, radial(i * 2.4), 0.171 - 0.095 * q, 0.014, 0.036, 0.034, '4d7338')
    for i in range(3):
        d = radial(i * tau / 3 + 0.49)
        end = p + d * 0.114 + Y * (0.031 - i * 0.04)
        axis = unit(d * 0.86 + Z * 0.4 + Y * (0.62 - i * 0.28))
        stalk(m, [p - Y * 0.048 * (i + 1), p - Y * 0.026 * i + d * 0.059, end], 0.0043)
        if i == 2:
            pip(m, end, 0.024, '9ba846', axis, sides=7, depth=2.4, pointed=True)
            continue
        for j in range(6):
            petal(
                m,
                end,
                axis,
                j * tau / 6,
                0.094,
                0.03,
                [(0, 0), (0.29, 0.45), (0.72, 0.76), (1, 0.68), (1.06, 0.41)],
                ['9b381e', 'df5016', 'ff871b', 'ff941a', 'eb4d0d']
                if kind == 'tiger'
                else ['bec648', 'fff0be', 'fff8db', 'fff9ec', 'fde3ce'],
                shape=(0.16, 0.67, 1, 0.65, 0),
                flutes=4,
                fold=0.39,
                spotted=kind == 'tiger',
            )
        stamens(m, end, axis, 0.094, 6, 0.089, '923c17', 'f9c85c')
        m.cylinder(end, end + axis * 0.107, 0.0017, 'c8b64b', n=5)
        pip(m, end + axis * 0.107, 0.005, 'ad782a')
    return m


def summer(add):
    register(
        add,
        'sunflower',
        'Tall sunflower',
        'sun yellow seeds helianthus field summer',
        sunflower,
        [
            ('bloom', 'In flower', 'Spirals of seeds fill a broad golden face above heart-shaped leaves.'),
            ('ripe', 'Ripe', 'The heavy head tips forward and the last few rays curl under the seeds.'),
        ],
        (7, 16),
    )
    register(
        add,
        'dandelion',
        'Dandelions',
        'meadow dandelion yellow seed clock puffball weeds',
        dandelion,
        [
            ('gold', 'Flowers', 'Golden heads above a rosette of notched leaves.'),
            ('clock', 'Seed clocks', 'Two round seed heads on the same bowed stalks.'),
            (
                'drifting',
                'After a gust',
                'Wind has stripped the eastern side of both clocks, exposing the seed cores.',
            ),
        ],
    )
    register(
        add,
        'red-clover',
        'Clover patch',
        'groundcover clover pink white four leaf lawn',
        clover,
        [
            ('red', 'Pink', 'A carpet of trefoils with three rose-pink heads.'),
            ('white', 'Cream', 'Pale heads and fresh green leaflets.'),
            ('lucky', 'Four-leaf', 'No blooms. One stem among the others carries a fourth leaf.'),
        ],
        (19, 36),
    )
    register(
        add,
        'anemone',
        'Windflowers',
        'anemone violet purple pink red spring',
        anemone,
        [
            ('purple', 'Violet', 'A trio of open violet flowers with dark centres and divided leaves.'),
            ('ruby', 'Ruby', 'Rose-red flowers with pale throats around the stamens.'),
        ],
        (23, 35),
    )
    register(
        add,
        'tiger-lily',
        'Recurved lily',
        'lily orange cream white tiger summer',
        lily,
        [
            ('tiger', 'Tiger', 'Spotted orange petals turn back from six long rust-coloured anthers.'),
            ('cream', 'Cream', 'Pale trumpet-shaped flowers and a single unopened bud.'),
        ],
        (23, 19),
    )


def foxglove(kind):
    m = plant(0.035)
    colour = 'cd4b84' if kind == 'raspberry' else 'f3d6b4'
    rosette(m, 0.21, 11, '497739', 0.085, 0.078, 0.23)
    # A bent spine carries smaller, less mature bells towards the tip.
    path = [O, V(-0.045, 0.24, 0.028), V(-0.018, 0.43, -0.013)]
    for i in range(21):
        t = i / 20
        path.append(V(0.025 + 0.173 * t * t, 0.48 + 0.51 * t, 0.015 * sin(4 * t)))
    stalk(m, path, 0.009, '658443', 6)
    for i, p in enumerate(path[3:]):
        t = i / 20
        d = radial(i * 2.4 + 0.25)
        end = p + (0.057 - 0.034 * t) * d + Y * 0.017
        stalk(m, [p, end], 0.0038, '728d3e', 4)
        if i > 15:
            pip(m, end, 0.021 - 0.006 * t, blend(colour, '749146', (i - 15) / 5), d + Y, depth=1.8)
        else:
            axis = unit(d - (0.88 - 0.45 * t) * Y)
            r = 0.035 * (1 - 0.43 * t)
            trumpet(
                m,
                end,
                axis,
                r,
                [(0, 0.16), (0.44, 0.57), (1.18, 0.74), (1.98, 0.7), (2.26, 0.83)],
                ['8c493c', tint(colour, 0.7), colour, tint(colour, 1.22), blend(colour, 'fffad1', 0.55)],
                12,
                points=4,
                flare=0.17,
                spotted=True,
            )
            pip(m, end, r * 0.31, '679235', axis, sides=5)
            for j in range(2):
                a = end + axis * r * 1.69 + (j - 0.5) * r * 0.56 * basis(axis)[:, 0]
                m.cylinder(end, a, r * 0.04, 'fce7a8', n=3, caps=False)
                pip(m, a, r * 0.1, 'f7cf5c', axis, sides=3)
        if i % 3 == 0:
            leaf(m, p, -d, 0.125 - 0.11 * t, 0.023 - 0.017 * t, 0.031, 0.025, '689441')
    return m


def lupine(kind):
    m = plant(0.021)
    for i in range(7):
        q = radial(i * 2.4) * 0.118 + (0.136 + 0.044 * cos(i * 4.7)) * Y
        stalk(m, [O, q], 0.0039, '52783e')
        for j in range(8):
            leaf(m, q, radial(j * pi / 4 + i), 0.087, 0.012, 0.006, 0.021, '678e44', shape=(0.63, 1.0, 0.74))
    for j in range(2):
        d = V(0.075, 0.69, -0.041) if not j else V(-0.067, 0.481, 0.07)
        stalk(m, [O, d * 0.43 - X * 0.016, d], 0.006, '749143')
        for i in range(13):
            t = i / 12
            p = mix(d * 0.43 - X * 0.016, d, 0.27 + t * 0.73)
            r = 0.04 * (1 - 0.53 * t)
            shade = '6342b5' if kind == 'violet' else 'dd5279'
            c = blend(shade, 'f3ede0', 0.19 + 0.81 * t**3)
            for k in range(5 if i < 11 else 3):
                a = k * tau / 5 + i * 0.73
                u = radial(a)
                v = np.cross(Y, u)
                q = p + u * r
                wing = r * 0.43 * v
                # Upper standard, two side wings and a pale keel.
                m.face(
                    [p, q - wing * 0.84 + Y * r * 0.53, q + Y * r * 0.99, q + wing * 0.84 + Y * r * 0.53],
                    [tint(c, 0.67), c, blend(c, 'fff6da', 0.8), c],
                    u,
                )
                for s in (-1, 1):
                    m.face(
                        [p, q + wing * s, q + u * 0.47 * r + Y * 0.25 * r, q + Y * 0.38 * r],
                        [tint(shade, 0.79), c, tint(c, 1.34), 'fff9ca'],
                        u,
                    )
        pip(m, d + Y * 0.021, 0.014, 'f6edcb', Y, depth=1.61)
    return m


def bluebell(kind):
    m = plant(0.015)
    for i in range(12):
        leaf(
            m,
            O,
            radial(2.4 * i),
            0.084 + 0.052 * sin(i * 2.36),
            0.014,
            0.085 + 0.041 * cos(i * 4),
            0.086,
            '43733c',
            rib=0.36,
        )
    for j in range(3):
        d = radial(j * 2.4)
        start = 0.023 * d
        size = 1 - 0.18 * j
        path = [start, start + Y * 0.195 * size]
        for k in range(7):
            t = (k + 1) / 7
            p = start + (Y * (0.195 + 0.138 * sin(1.71 * t)) + d * (0.14 * t * t)) * size
            path.append(p)
            turn = radial(j * 2.4 + (-1) ** k * (0.72 + 0.3 * sin(k)))
            tip = p + turn * 0.031 * size - Y * 0.007
            stalk(m, [p, tip], 0.0018, '749234', 4)
            axis = unit(-Y + turn * (0.32 + 0.62 * t))
            if k == 6:
                pip(m, tip, 0.008, 'b2a6e8', axis, sides=6, depth=2.1)
                continue
            c = '5142bf' if kind == 'indigo' else 'ad4e89'
            trumpet(
                m,
                tip,
                axis,
                0.017 * size,
                [(0, 0.18), (0.69, 0.77), (1.6, 0.79), (2.04, 1), (1.94, 1.33)],
                [tint(c, 0.66), c, tint(c, 1.3), blend(c, 'ddd6ff', 0.55), blend(c, 'f2e4ff', 0.81)],
                10,
                points=5,
                flare=0.28,
            )
        stalk(m, path, 0.0037, '467744')
    return m


def forgetmenot(kind):
    m = plant(0.014)
    rosette(m, 0.107, 8, '537f44', 0.056, 0.041, 0.19)
    for i in range(6):
        d = radial(2.4 * i)
        p = d * (0.086 + 0.032 * sin(i * 3.7)) + Y * (0.156 + 0.054 * cos(i * 4.7))
        stalk(m, [O, p * 0.51 + Z * 0.014, p], 0.0024)
        for j in range(4):
            end = p + 0.034 * radial(j * 2.4 + i) + Y * 0.02 * j
            axis = unit(Y + Z * 0.59 + radial(i + j) * 0.52)
            stalk(m, [p, end], 0.0015, n=3)
            if j == 3:
                pip(m, end, 0.009, 'be6bad', axis)
                continue
            r = 0.023
            tone = '4f8cec' if kind == 'blue' else 'ee91b3'
            for k in range(5):
                petal(
                    m,
                    end,
                    axis,
                    k * tau / 5,
                    r,
                    r * 0.51,
                    [(0.08, 0), (0.64, 0.14), (0.91, 0.25), (1, 0.34)],
                    ['fffdec', tone, tint(tone, 1.1), blend(tone, 'ffffff', 0.5)],
                    shape=(0.31, 1, 0.73, 0.25),
                )
            pip(m, end + Y * 0.002, 0.006, 'ffd238', axis, sides=6, depth=0.67)
    return m


def spires(add):
    register(
        add,
        'foxglove',
        'Foxglove spire',
        'foxgloves pink cream woodland bell spotted',
        foxglove,
        [
            ('raspberry', 'Raspberry', 'Spotted bells open at the foot of the spike below tight buds.'),
            ('peach', 'Peach', 'Pale apricot bells with darker speckles and yellow stamens.'),
        ],
        (24, 14),
    )
    register(
        add,
        'lupine',
        'Wild lupines',
        'lupin lupine pea violet pink blue meadow',
        lupine,
        [
            ('violet', 'Violet', 'Two tapered spikes of violet pea flowers above fans of eight leaflets.'),
            ('blush', 'Blush', 'Pink flowers fade to cream at the tips of the spikes.'),
        ],
        (8, 18),
    )
    register(
        add,
        'wood-bluebell',
        'Woodland bluebells',
        'bluebells blue bell purple pink woodland spring',
        bluebell,
        [
            ('indigo', 'Indigo', 'Three bowed stems, each tipped with a bud above six nodding bells.'),
            ('lilac', 'Lilac pink', 'Soft pink bells with reflexed pale tips.'),
        ],
        (13, 23),
    )
    register(
        add,
        'forget-me-not',
        'Forget-me-nots',
        'forget-me-not blue pink yellow spring edging',
        forgetmenot,
        [
            ('blue', 'Sky blue', 'Golden eyes look out from sprays of small blue flowers with lilac buds.'),
            ('pink', 'Shell pink', 'Pink faces on the same loose sprays, ready to edge a path.'),
        ],
        (28, 32),
    )

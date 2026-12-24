"""Bark, end grain and broken limbs. Fallen pieces lie along X."""

import itertools
from functools import lru_cache, partial
from math import cos, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, O, Paint, V, X, Y, Z, basis, mix, tint, uvbox

from forestbrush import bark_sheet, pillow, roots, timber
from fungi import shelf
from wildleaf import radial


@lru_cache(None)
def grain(species):
    p = Paint(480, 244, ss=3)
    rng = Random(227)
    bark_sheet(p, species, 1)
    # Deep bark furrows interleaved with short splits.
    if species != 'aspen':
        for i in range(48):
            a = V(rng.uniform(27, 203), rng.uniform(4, 128))
            b = a + V(rng.uniform(-3, 6), rng.uniform(4, 33))
            c = mix(a, b, 0.64) + V(rng.uniform(-4.6, 3.4), 0)
            width = rng.uniform(0.8, 2.76)
            p.line([a, c, b], rng.choice(['563f37', '8d6d66', '7c6358', 'c19f77']), width)
            p.line([a + V(width, 0), c + V(width, 0), b + V(width, 0)], 'ffefd7', width * 0.48)
    else:
        for i in range(48):
            x, y = rng.uniform(28, 188), rng.uniform(4, 151)
            l = rng.uniform(5, 26)
            w = rng.uniform(0.44, 2.47)
            p.poly([(x, y), (x + l * 0.7, y - w), (x + l, y), (x + 0.31 * l, y + 0.45 * w)], '453c37')
    # Offset the pith. Each ring picks up a little of the one inside it.
    p.fill((226, 1, 479, 242), 'c6975d')
    centre = V(349, 125)

    def point(i, t):
        a = t * tau / 92
        r = (i * 5.21) * (1 + 0.051 * sin(3 * a) + 0.03 * sin(7 * a + 0.21 * i) + 0.014 * cos(a * 14))
        return centre + r * V(cos(a), sin(a) * 0.93)

    for i in range(22, 0, -1):
        row = [point(i, j) for j in range(93)]
        c = 'eec58a' if i > 17 else 'dfac69' if i > 8 else 'd49c60'
        p.poly(row, tint(c, rng.uniform(0.91, 1.07)))
        p.line(row, 'a56c40', rng.uniform(0.44, 1.43))
        p.line([mix(q, centre, 0.024) for q in row], 'f3c689', 0.63)
    for i in range(6):
        a = rng.random() * tau
        d = V(sin(a), cos(a))
        side = V(cos(a), -sin(a))
        u = rng.uniform(38, 82)
        p.poly(
            [
                centre + d * 110,
                centre + d * 76,
                centre + d * u - side * 5,
                centre + d * 78 + side * 1.66,
                centre + d * 110 + side * 4,
            ],
            '75442c',
        )
    return p


def end_grain(m, outer, normal, uv, centre, charred):
    """An inset bevel of bark surrounds the cut face."""
    edge = [mix(v, centre, 0.095) + normal * 0.004 for v in outer]
    light, wood = ('6d5b59', '6d594f') if charred else ('926546', 'ffffff')
    for j in range(len(edge)):
        m.face([outer[j - 1], outer[j], edge[j], edge[j - 1]], light, normal)
        if charred:
            m.face([edge[j - 1], edge[j], centre], ['493f41', '423638', '271f24'], normal)
        else:
            m.face([edge[j - 1], edge[j], centre], wood, normal, uv=[uv[j - 1], uv[j], (349, 125)])


def trunk(m, at, axis, length, r, bark, rng, *, stump=False, hollow=False, broken=False, charred=False):
    n = 23
    B = basis(axis)[:, :2]
    side = []
    uv = []
    offsets = []
    for i in range(n):
        a = (i + rng.uniform(-0.22, 0.22)) * tau / n
        d = V(cos(a), sin(a))
        radial_axis = B @ d
        side.append(radial_axis * r * rng.uniform(0.93, 1.064))
        uv.append(V(349, 125) + d * 101)
        offsets.append(r * rng.uniform(-0.43, 0.56) if broken else 0.003 * rng.random())
    rows = []
    for t in (0, 0.24, 0.65, 1):
        expand = 1 + 0.35 * (1 - t) ** 4 if stump else 1.06 - 0.17 * t
        row = []
        for i, v in enumerate(side):
            q = at + axis * (length * t + offsets[i] * t**4) + v * expand
            q[1] = max(0, q[1])
            row.append(q)
        rows.append(row)
    for k, (a, b) in enumerate(itertools.pairwise(rows)):
        for i in range(n):
            j = (i + 1) % n
            c = tint(bark, 0.83 + 0.13 * sin(i * 4.97) + 0.061 * k)
            us = uvbox(23 + 186 * i / n, 4 + (2 - k) * 49, 186 / n, 49)
            m.face([a[i], a[j], b[j], b[i]], [tint(c, 0.9)] * 2 + [c] * 2, side[i], uv=us)
    if hollow:
        for row, sign in ((rows[0], -1), (rows[-1], 1)):
            loop = [q - 0.33 * side[i] for i, q in enumerate(row)]
            for j in range(n):
                m.face(
                    [row[j - 1], row[j], loop[j], loop[j - 1]],
                    ['825939', 'b18046', 'e4b162', 'c79864'],
                    axis * sign,
                )
        for k, (a, b) in enumerate(itertools.pairwise(rows)):
            for i in range(n):
                j = (i + 1) % n
                c = ['714623', '3a2318', '34221a', '70492f']
                m.face(
                    [
                        a[i] - 0.33 * side[i],
                        a[j] - 0.33 * side[j],
                        b[j] - 0.33 * side[j],
                        b[i] - 0.33 * side[i],
                    ],
                    [c[k], c[k], c[k + 1], c[k + 1]],
                    -side[i],
                )
    else:
        end_grain(m, rows[-1], axis, uv, at + axis * length, charred)
        if stump:
            m.face(rows[0], tint(bark, 0.7), -axis)
        else:
            end_grain(m, rows[0], -axis, uv, at, charred)


def shoots(m, root, rng):
    for j in range(4):
        d = radial(j * 1.85 + 0.42)
        q = root + d * rng.uniform(0.136, 0.27) + Y * rng.uniform(0.23, 0.46)
        m.cylinder(root, q, (0.009, 0.002), '76913b', 5)
        for i in range(6):
            p = mix(root, q, 0.39 + 0.119 * i)
            v = radial(i * 2.394 + j)
            tip = p + v * 0.115 + Y * 0.077
            mid = mix(p, tip, 0.47) + Y * 0.026
            w = np.cross(Y, v) * rng.uniform(0.026, 0.052)
            c = rng.choice(['679536', '71a636', '8bb528', 'a0c445'])
            for sign in (-1, 1):
                edge = mid + w * sign + Y * 0.011
                m.face([p, edge, mid], ['416022', c, tint(c, 1.15)], Y)
                m.face([mid, edge, tip], [c, tint(c, 0.86), 'bed95c'], Y)


def stump(stage):
    burnt = stage == 'burnt'
    bark = '413837' if burnt else '815032'
    m = Mesh(paint=grain('oak'), rough=0.91, both=stage == 'shoots', ao=0.09)
    r = 0.309
    rng = Random(478)
    trunk(m, O, Y, 0.46, r, bark, rng, stump=True, broken=burnt, charred=burnt)
    roots(m, r * 0.81, bark, rng)
    for j, a in enumerate((0.87, 2.69, 4.96)):
        d = radial(a)
        at = Y * (0.14 + j * 0.068) + d * 0.26
        timber(
            m,
            [at, at + d * 0.093 + 0.04 * Y, at + d * 0.171 + 0.119 * Y],
            [0.087, 0.059, 0.039],
            bark,
            7,
            end='3a3434' if burnt else 'c68e52',
        )
    if stage == 'shoots':
        shoots(m, V(0.259, 0.353, 0.083), rng)
    if stage == 'snowy':
        pillow(m, V(0, 0.476, 0), V(0.351, 0.09, 0.337), rng, 45)
        for i in range(7):
            pillow(m, radial(i * 2.4) * rng.uniform(0.34, 0.445) + Y * 0.03, V(0.245, 0.046, 0.206), rng, 22)
    return m


def fallen(stage, birch):
    r = 0.191 if birch else 0.326
    length = 2.247 if birch else 1.805
    bark = 'fff5e2' if birch else '986642'
    m = Mesh(paint=grain('aspen' if birch else 'oak'), rough=0.89, ao=0.086)
    rng = Random(468 if birch else 578)
    trunk(m, V(-length * 0.5, r * 0.84, 0), X, length, r, bark, rng, broken=True, hollow=not birch)
    for j, (t, a) in enumerate([(-0.312, 0.43), (0.019, 2.18), (0.262, 1.06)]):
        d = Z * cos(a) + Y * sin(a)
        start = V(t * length, r * 0.84, 0) + d * r * 0.81
        tip = start + d * r * (1.37 if birch else 0.86) - X * r * 0.67
        q = mix(start, tip, 0.6) + V(0.006, 0.047, 0.026)
        timber(m, [start, q, tip], [0.076, 0.059, 0.038], bark, 8, end='d29861')
        if j == 1 and birch:
            timber(
                m,
                [q, q - X * 0.139 + Y * 0.034, q - X * 0.208 + Y * 0.169],
                [0.049, 0.037, 0.022],
                bark,
                6,
                end='c7935e',
            )
        if stage == 'snowy':
            pillow(m, tip + Y * 0.029, V(0.06, 0.04, 0.048), rng, 11)
    if stage == 'brackets':
        for i, (t, h, size) in enumerate(
            [(-0.28, 0.88, 0.183), (-0.36, 1.31, 0.141), (-0.134, 0.81, 0.108), (0.24, 1.32, 0.167)]
        ):
            shelf(m, V(t, r * h, r * 0.76), size, Z, 0.42 + i * 1.82)
    elif stage == 'snowy':
        for j in range(10):
            p = V((j - 4.5) * length * 0.094, r * 1.76, rng.uniform(-0.032, 0.024))
            pillow(m, p, V(length * 0.161, r * 0.42, r * 0.91), rng, 25)
        for j in range(5):
            p = V((j - 2) * length * 0.161, 0.049, -r * 0.83)
            pillow(m, p, V(0.195, 0.071, r * 0.67), rng, 17)
    return m


def drift(stage):
    bark = '716155' if stage == 'wet' else 'e9cdaa'
    m = Mesh(rough=0.34 if stage == 'wet' else 0.9, paint=grain('oak'), ao=0.059)
    trunk_line = [
        V(*q)
        for q in [
            (-0.84, 0.086, -0.112),
            (-0.412, 0.115, 0.029),
            (-0.12, 0.076, 0.014),
            (0.26, 0.092, 0.107),
            (0.485, 0.129, -0.013),
            (0.782, 0.061, -0.014),
        ]
    ]
    timber(m, trunk_line, [0.08, 0.094, 0.078, 0.061, 0.05, 0.026], bark, 8)
    for i, (j, v) in enumerate(
        [
            (1, V(-0.182, 0.054, 0.289)),
            (2, V(0.13, 0.084, -0.346)),
            (3, V(0.312, 0.021, 0.226)),
            (4, V(0.072, 0.125, 0.026)),
        ]
    ):
        a = trunk_line[j]
        b = a + v * 0.64 + V(-0.071, 0.025, 0.017)
        c = a + v
        timber(m, [a, b, c], [0.061, 0.041, 0.017], bark, 6)
        if i < 2:
            timber(m, [b, b + V(0.091, 0.082, 0), b + V(0.179, 0.22, 0.029)], [0.029, 0.019, 0.009], bark, 5)
    for i in range(4):
        a = trunk_line[0]
        tip = a - X * (0.051 + 0.073 * cos(i * 4.5)) + Y * 0.076 + Z * (i - 2) * 0.036
        timber(m, [a, tip], [0.03, 0.009], bark, 5)
    if stage == 'wet':
        rng = Random(91)
        for j in range(22):
            t = 0.12 + (j % 11) * 0.064 + rng.uniform(-0.041, 0.043)
            u = rng.uniform(-0.012, 0.022) + 0.027 * (j // 11 - 0.5)
            p = mix(trunk_line[1], trunk_line[2], t) + Z * (0.078 - 0.012 * t - 3 * u * u) + Y * u
            m.lathe(
                p,
                [
                    (0.016, -0.005, '857869'),
                    (0.013, 0.012, 'd6cbac'),
                    (0.009, 0.015, '836d50'),
                    (0.005, 0.009, '3c3632'),
                ],
                6,
                'c1b99d',
                axis=Z,
            )
    return m


def make(add):
    tags = 'woodland forest floor bark deadwood trunk environment '
    add(
        'oak-stump',
        'Oak stump',
        'Nature',
        tags + 'oak stump tree roots',
        'A sawn oak with a wide root flare and off-centre annual rings. Place at ground level under the middle of the cut.',
        partial(stump, 'cut'),
        (38, 26),
        base=('cut', 'Fresh cut'),
        section='Forest floor',
        states=[
            ('shoots', 'New shoots', 'Four leafy stems spring from a living edge.', partial(stump, 'shoots')),
            ('snowy', 'Snowy', 'Snow crowns the cut and gathers among the roots.', partial(stump, 'snowy')),
            ('burnt', 'Burnt', 'A dark, splintered break after a fire.', partial(stump, 'burnt')),
        ],
    )
    for slug, name, birch, description in [
        ('fallen-birch', 'Fallen birch', True, 'White bark with dark horizontal markings and a cracked end.'),
        ('hollow-log', 'Hollow log', False, 'A broken shell of bark with an open passage all the way through.'),
    ]:
        add(
            slug,
            name,
            'Nature',
            tags + 'log fallen snag ' + ('birch' if birch else 'hollow'),
            description + ' The middle rests over the origin, length along X.',
            partial(fallen, 'dry', birch),
            (-59, 20),
            base=('dry', 'Dry'),
            section='Forest floor',
            states=[
                (
                    'brackets',
                    'Shelf fungi',
                    'Banded fungi growing along the outer bark.',
                    partial(fallen, 'brackets', birch),
                ),
                (
                    'snowy',
                    'Snowy',
                    'Snow gathers along the upper side of the trunk.',
                    partial(fallen, 'snowy', birch),
                ),
            ],
        )
    add(
        'drift-branch',
        'Forked driftwood',
        'Nature',
        tags + 'driftwood branch tide beach river',
        'A bleached branch with a broken foot. The long axis follows X.',
        partial(drift, 'dry'),
        (32, 24),
        base=('dry', 'Bleached'),
        section='Forest floor',
        states=[
            ('wet', 'Tide line', 'Darker wood and a colony of barnacles on one side.', partial(drift, 'wet'))
        ],
    )

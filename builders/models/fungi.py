"""Woodland fungi at their own scale. The rings turn from gills to cap."""

from functools import lru_cache, partial
from math import cos, pi, sin, sqrt, tau
from random import Random

import numpy as np
from mesh import Mesh, Paint, V, Y, Z, basis, mix, unit
from scipy.spatial import SphericalVoronoi

from wildleaf import pip, radial


@lru_cache(None)
def speckles():
    """Paint rings of flecks around a cap with gills in a second chart."""
    p = Paint(384, 256, ss=2)
    rng = Random(86)
    for i in range(286):
        a = rng.uniform(0, tau)
        d = V(cos(a), sin(a))
        r = rng.uniform(0, 122)
        p.line(
            [128 + d * r, 128 + d * min(124, r + rng.uniform(3, 32))],
            rng.choice(['e7d1c2', 'eacdbb', 'fff9df', 'e2bfa8']),
            rng.uniform(0.36, 1.7),
        )
    for i in range(97):
        a = tau * i / 97
        d = V(cos(a), sin(a))
        p.line([V(320, 128) + d * 12, V(320, 128) + d * 61], 'bf9788' if i % 2 else 'd2bab3', 0.97)
    return p


def skirt(m, at, axis, r):
    m.lathe(
        at,
        [
            (0.31 * r, -0.13 * r, 'a07658'),
            (0.43 * r, -0.16 * r, 'd4b692'),
            (0.53 * r, -0.21 * r, 'fff4cd'),
            (0.42 * r, -0.08 * r, 'faedd9'),
            (0.19 * r, 0.06 * r, 'dfca9f'),
        ],
        12,
        'e3d4be',
        axis=axis,
        smooth=True,
    )


def cap(m, at, axis, r, kind, young, rng):
    colours = {
        'scarlet': ('deceb0', 'f7ecce', 'ffe8c1', 'fc571e', 'df2115', 'a90518'),
        'bolete': ('977246', 'ccaa6e', 'eac78c', 'b56738', '8c4626', '6a301f'),
        'trumpet': ('c35913', 'ef9217', 'fff791', 'ffd33e', 'ff9c13', 'b9470b'),
        'cup': ('af7151', 'd28e69', 'ffc28e', 'ff5717', 'df1817', '951519'),
        'ink': ('7f7163', 'a3948a', 'f0e7df', 'ede1ca', 'ecd8bb', 'b8753b'),
    }
    shade = colours[kind]
    n = 24 if kind in ('cup', 'ink', 'trumpet') else 19
    if kind == 'trumpet' and young:
        form = [
            (0, -0.48),
            (0.43, -0.18),
            (0.74, 0.03),
            (0.81, 0.36),
            (0.69, 0.41),
            (0.42, 0.26),
            (0.22, 0.08),
            (0, -0.22),
        ]
    elif kind == 'trumpet':
        form = [
            (0, -0.48),
            (0.41, -0.27),
            (0.91, 0.14),
            (1, 0.28),
            (0.88, 0.32),
            (0.5, 0.18),
            (0.21, -0.013),
            (0, -0.24),
        ]
    elif kind == 'cup' and young:
        form = [
            (0, -0.46),
            (0.56, -0.25),
            (0.84, 0.09),
            (0.69, 0.81),
            (0.58, 0.84),
            (0.54, 0.29),
            (0.31, -0.06),
            (0, -0.16),
        ]
    elif kind == 'cup':
        form = [
            (0, -0.46),
            (0.54, -0.25),
            (0.87, 0.016),
            (1, 0.69),
            (0.879, 0.56),
            (0.73, 0.21),
            (0.32, -0.11),
            (0, -0.17),
        ]
    elif kind == 'ink':
        if young:
            form = [
                (0, 0),
                (0.48, -0.41),
                (0.81, -0.54),
                (0.96, 0.4),
                (0.83, 1.34),
                (0.58, 1.88),
                (0.21, 2.06),
                (0, 2.13),
            ]
        else:
            shade = ('372831', '211921', '16121c', '45454b', 'bab7ae', 'ffd6a3')
            form = [
                (0, 0.11),
                (0.51, -0.22),
                (0.94, -0.45),
                (1, -0.42),
                (0.76, 0.14),
                (0.54, 0.63),
                (0.33, 0.84),
                (0, 0.97),
            ]
    elif young:
        form = [
            (0, -0.016),
            (0.71, -0.17),
            (0.94, -0.15),
            (1, 0.12),
            (0.91, 0.5),
            (0.61, 0.854),
            (0.27, 0.98),
            (0, 1),
        ]
    else:
        rounded = 1.33 if kind == 'bolete' else 1
        form = [
            (0, -0.08),
            (0.57, -0.01),
            (0.94, -0.09),
            (1, 0.02),
            (0.86, 0.23 * rounded),
            (0.61, 0.416 * rounded),
            (0.26, 0.49 * rounded),
            (0, 0.53 * rounded),
        ]
    B = basis(axis)[:, :2]
    coords, uv = [], []
    wave = 0.136 if kind in ('cup', 'trumpet') else 0.029
    phases = rng.uniform(0, tau), rng.uniform(0, tau)
    for i, (width, height) in enumerate(form):
        row, texture = [], []
        for j in range(n):
            a = tau * j / n
            d = V(cos(a), sin(a))
            fluting = 0.48 * cos(5 * a + phases[0]) + 0.42 * sin(3 * a + phases[1]) + 0.33 * sin(8 * a)
            lift = height + fluting * width * wave
            if kind == 'ink' and not young and i in (2, 3) and j % 3 == 1:
                lift -= 0.21
            row.append(at + r * (B @ d * width * (1 + fluting * wave * 0.57) + axis * lift))
            texture.append(d * width)
        coords.append(row)
        uv.append(np.array(texture))
    for i in range(len(form) - 1):
        gill = i <= 2 and kind != 'cup'
        col = shade[max(0, i - 1)]
        nxt = shade[min(5, i)]
        for j in range(n):
            loop = [(i, j - 1), (i, j), (i + 1, j), (i + 1, j - 1)]
            if i == 0:
                loop.pop(1)
            if i == len(form) - 2:
                loop.pop()
            points = [coords[l][k] for l, k in loop]
            tex = [(V(320, 128) + uv[l][k] * 58 if gill else V(128, 128) + uv[l][k] * 115) for l, k in loop]
            m.face(points, [col if l == i else nxt for l, k in loop], uv=tex, smooth='gill' if gill else 'cap')
    if kind == 'scarlet':
        # Sample actual upper facets to anchor the raised white scales.
        for i in (4, 5, 6):
            for j in range(0, n, 2 if i != 6 else 4):
                u = mix(coords[i][j], coords[i][j - 1], rng.uniform(0.08, 0.82))
                v = mix(coords[i + 1][j], coords[i + 1][j - 1], 0.5)
                pt = mix(u, v, rng.uniform(0.21, 0.83))
                size = r * rng.uniform(0.044, 0.096)
                pip(m, pt, size, 'fff3d1', unit(axis + (pt - at) / r * 0.85), sides=5, depth=0.49)
    if kind == 'ink' and not young:
        for j in range(1, n, 6):
            q = coords[2][j]
            pip(m, q - Y * r * 0.075, r * 0.063, '26212e', -Y, sides=4, depth=2.46)
    if kind == 'trumpet':
        for j in range(n):
            a, b = coords[1][j], coords[2][j]
            edge = unit(np.cross(axis, a - at)) * 0.022 * r
            c = mix(a, b, 0.42) - axis * r * 0.066
            for s in (1, -1):
                m.face([a + edge * s, c, b + edge * s], 'f4a31c', -axis)


def morel(m, at, axis, r, rng, young):
    """Faceted honeycomb ridges on a tapered oval, each with a recessed pit."""
    count = 46 if young else 68
    points = []
    for i in range(count):
        t = 1 - 2 * (i + 0.5) / count
        v = radial(i * 2.399 + rng.uniform(-0.109, 0.109)) * sqrt(1 - t * t) + Y * t
        points.append(v)
    sv = SphericalVoronoi(np.array(points))
    sv.sort_vertices_of_regions()
    stretch = 1.17 if young else 1.59
    base = at + axis * (stretch - 0.31) * r
    B = basis(axis)

    def mapped(p):
        scale = 1 - 0.27 * p[1]
        return base + B @ V(p[0] * scale, p[2] * scale, p[1] * stretch) * r

    for ring, p in zip(sv.regions, points):
        edge = [mapped(sv.vertices[j]) for j in ring]
        lip = [mapped(unit(mix(sv.vertices[j], p, 0.21)) * 0.99) for j in ring]
        hollow = mapped(p * 0.68)
        mid = mapped(p)
        side = mid - base
        wall = rng.choice(['db9754', 'e3a765'] if young else ['934824', '8c4a1f', 'bd702e', 'bd8047'])
        for j in range(len(edge)):
            m.face([edge[j], edge[j - 1], lip[j - 1], lip[j]], ['e3b369', 'dfae64', wall, wall], side)
            m.face([lip[j], lip[j - 1], hollow], [wall, wall, '3d1e14'], side)


# x, z, stem height, cap radius and lean in metres or radians.
CLUSTERS = {
    'scarlet': [
        (-0.042, -0.031, 0.167, 0.108, -0.21),
        (0.078, 0.061, 0.097, 0.062, 0.28),
        (-0.083, 0.087, 0.052, 0.034, -0.25),
    ],
    'trumpet': [
        (-0.073, 0.028, 0.114, 0.069, -0.45),
        (0.006, -0.042, 0.157, 0.094, -0.16),
        (0.071, 0.057, 0.092, 0.067, 0.39),
        (-0.026, 0.093, 0.071, 0.039, -0.32),
    ],
    'cup': [
        (-0.061, -0.012, 0.039, 0.052, -0.42),
        (0.028, 0.045, 0.033, 0.046, 0.17),
        (0.045, -0.046, 0.029, 0.031, 0.45),
    ],
    'bolete': [(-0.045, -0.033, 0.104, 0.118, -0.14), (0.068, 0.042, 0.063, 0.062, 0.29)],
    'ink': [
        (-0.066, -0.024, 0.116, 0.053, -0.17),
        (0.013, -0.037, 0.154, 0.052, 0.098),
        (0.071, 0.041, 0.076, 0.04, 0.42),
        (-0.051, 0.039, 0.084, 0.034, 0.12),
    ],
    'morel': [(-0.028, -0.009, 0.057, 0.039, -0.24), (0.024, 0.026, 0.064, 0.032, 0.17)],
}


def colony(kind, stage):
    rng = Random(91)
    m = Mesh(paint=None if kind == 'morel' else speckles(), rough=0.78, ao=0.026)
    for j, (x, z, h, r, lean) in enumerate(CLUSTERS[kind]):
        early = stage == 'young' or j > 1 and kind != 'trumpet'
        if early:
            h *= 0.61
            r *= 0.67
        d = unit(Y + V(lean, 0, sin(j * 3 + 0.27) * 0.13))
        foot = V(x, 0, z)
        end = foot + h * d
        width = {'trumpet': 0.26, 'cup': 0.34, 'bolete': 0.429, 'ink': 0.24, 'morel': 0.487, 'scarlet': 0.217}[
            kind
        ] * r
        colour = 'd8bc91' if kind != 'trumpet' else 'ef961f'
        # Keep the stem within the flesh below a hollow cap.
        join = end + d * r * {'cup': -0.335, 'trumpet': -0.352, 'morel': 0.09}.get(kind, 0)
        path = [
            foot,
            foot + Y * join[1] * 0.18,
            mix(foot, join, 0.64) + width * V(0.42 * sin(j), 0, 0.19),
            join,
        ]
        m.pipe(
            path,
            [width * 0.76, width, width * 0.74, width * 0.67],
            ['906038', colour, 'ffebc4' if kind != 'trumpet' else 'ffd658', colour],
            9,
            smooth=True,
        )
        if kind == 'scarlet':
            skirt(m, mix(foot, end, 0.71), d, r)
        if kind == 'morel':
            morel(m, end, d, r, rng, early)
        else:
            cap(m, end, d, r, kind, early, rng)
    return m


def shelf(m, at, r, normal, phase):
    """A woody bracket attached at its rear edge, projecting along normal."""
    side = np.cross(Y, normal)
    forms = [
        (0, -0.108, '996038'),
        (0.78, -0.09, 'cfb987'),
        (1, 0.01, 'f4dfa7'),
        (0.97, 0.08, 'ffe1a1'),
        (0.87, 0.13, 'cb6932'),
        (0.78, 0.14, 'a03e23'),
        (0.69, 0.15, 'e99344'),
        (0.62, 0.18, 'cd6335'),
        (0.51, 0.215, '794128'),
        (0.34, 0.218, 'a34a2a'),
        (0.21, 0.243, '713422'),
        (0, 0.276, '4a2d1a'),
    ]
    lines = []
    for i in range(18):
        a = (i / 17 - 0.5) * pi
        d = normal * cos(a) + side * sin(a)
        ridge = 0.047 * sin(8 * a + phase) + 0.037 * cos(5 * a)
        lines.append([at + r * (d * w * (1 + ridge) + Y * (h + ridge * w * 0.67)) for w, h, c in forms])
    for i in range(17):
        for j in range(len(forms) - 1):
            ids = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if not j:
                ids.pop(1)
            if j == len(forms) - 2:
                ids.pop()
            m.face(
                [lines[k][t] for k, t in ids],
                [forms[t][2] for k, t in ids],
                -Y if j < 2 else Y,
                smooth='bracket',
            )
    for edge in (lines[0], lines[-1]):
        for i in range(1, len(edge) - 1):
            m.face([edge[0], edge[i], edge[i + 1]], '795039', -normal)


def brackets(stage):
    m = Mesh(rough=0.79, ao=0.024)
    for j, (x, y, r) in enumerate([(0, 0, 0.171), (-0.103, 0.082, 0.128), (0.094, 0.124, 0.087)]):
        if stage == 'young' and j == 2:
            continue
        shelf(m, V(x, y, 0), r * (0.56 if stage == 'young' else 1), Z, j)
    return m


def make(add):
    for slug, name, kind, text in [
        (
            'fly-agarics',
            'Fly agarics',
            'scarlet',
            'Three scarlet caps with raised white scales, cream gills and little skirts.',
        ),
        (
            'penny-buns',
            'Penny buns',
            'bolete',
            'A broad chestnut cap and a young companion, with thick, swollen stems.',
        ),
        (
            'golden-chanterelles',
            'Golden chanterelles',
            'trumpet',
            'Fluted apricot funnels with broad ridges running down the underside.',
        ),
        (
            'scarlet-cups',
            'Scarlet cups',
            'cup',
            'Small, open cups with pale downy outsides and bright scarlet centres.',
        ),
        ('ink-caps', 'Ink caps', 'ink', 'Bell-shaped caps turn black and drip from the edges as they open.'),
        (
            'honeycomb-morels',
            'Morels',
            'morel',
            'Pairs of tapering, honey-coloured caps with deep pits between raised ridges.',
        ),
        (
            'shelf-fungus',
            'Shelf fungus',
            'shelf',
            'Three overlapping fans with red and ochre bands. Attach the flat back at the bark. Growth points along +Z.',
        ),
    ]:
        build = brackets if kind == 'shelf' else partial(colony, kind)
        add(
            slug,
            name,
            'Nature',
            'mushroom mushrooms fungi fungus forest floor woodland environment ' + kind,
            text,
            partial(build, 'grown'),
            (31, 24 if kind in ('cup', 'shelf', 'trumpet') else 14),
            base=('grown', 'Mature'),
            section='Forest floor',
            states=[('young', 'Young', 'Early growth from the same points.', partial(build, 'young'))],
        )

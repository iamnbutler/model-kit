"""Conifers built as whorls of pitched boughs. The leader and branch sockets
stay put when snow settles on the fans or fire leaves only their stubs.
"""

import itertools
from dataclasses import dataclass
from functools import lru_cache, partial
from math import cos, sin, tau
from random import Random

from botany import Cutout
from mesh import Mesh, V, X, Y, basis, mix, tint, unit

from forestbrush import bark_sheet, paint, pillow, roots, timber
from wildleaf import radial


@dataclass(frozen=True)
class Conifer:
    slug: str
    name: str
    tag: str
    h: float
    width: float
    bare: float
    levels: int
    sweep: float
    lean: float
    seed: int
    colour: tuple
    text: str


STANDS = [
    Conifer(
        'silver-fir',
        'Silver fir',
        'fir alpine',
        8.6,
        2.04,
        0.2,
        10,
        0.19,
        0.033,
        62,
        ('173c39', '26594a', '427952', '7ca358'),
        'A tall dark fir with upswept tips and a narrow, silver-green leader. Plant at the root flare.',
    ),
    Conifer(
        'blue-spruce',
        'Blue spruce',
        'spruce blue',
        5.6,
        1.69,
        0.218,
        9,
        -0.18,
        -0.045,
        39,
        ('1c4147', '31645e', '518877', '9bb29a'),
        'Blue-green boughs sweep down towards the ground in a full skirt. The base of the trunk is the pivot.',
    ),
    Conifer(
        'golden-larch',
        'Alpine larch',
        'larch tamarack deciduous',
        7.3,
        1.48,
        0.25,
        11,
        -0.074,
        0.049,
        71,
        ('3f632f', '617e35', '8ba840', 'bdcb48'),
        'A light, open tree with trailing tufts of soft needles. The autumn needles turn gold.',
    ),
    Conifer(
        'clifftop-pine',
        'Clifftop pine',
        'pine windswept rock coastal',
        5.8,
        2.05,
        0.5,
        6,
        0.18,
        0.41,
        108,
        ('173530', '214b3b', '3f6e46', '82a051'),
        'A bent trunk under a high crown. Face +X away from the prevailing wind.',
    ),
    Conifer(
        'fir-sapling',
        'Fir sapling',
        'fir sapling young seedling',
        1.36,
        0.52,
        0.193,
        5,
        0.29,
        -0.013,
        19,
        ('1c403c', '2c6743', '508a43', 'b0cc55'),
        'A young fir with widely spaced whorls and a soft, bright tip. Set between the roots of taller trees.',
    ),
]


@lru_cache(None)
def fronds(colour, thin):
    p = Cutout(448, 384, ss=2)
    bark_sheet(p, 'pine', 223)
    rng = Random(953)
    dark, mid, bright, high = colour
    for x0, y0 in [(115, 17), (336, 15), (336, 197)]:
        a = V(x0, y0 + 5)
        p.line([a, a + V(0, 159)], dark, 3)
        # An overlapping core keeps the whorl legible at a distance.
        for sign in (-1, 1):
            for j in range(28):
                f = j / 28
                q = a + V(0, 142 * f)
                r = (1 - f) ** 0.62 * rng.uniform(65, 92) * (0.61 if thin else 1)
                p.poly(
                    [q, q + V(sign * r, 24), q + V(sign * r * 0.42, 34), q + V(0, 31)],
                    rng.choice([dark, mid, mid, bright]),
                )

        for j in range(16 if thin else 24):
            t = (j + 0.5) / (16 if thin else 24)
            for sign in (-1, 1):
                origin = a + V(0, t * 149)
                tip = origin + V(
                    sign * rng.uniform(62, 93) * (1 - t**1.22), rng.uniform(26, 56) * (1 - t * 0.66)
                )
                c = rng.choice([dark, mid, mid, bright])
                p.line([origin, tip], c, 2)
                for i in range(9):
                    k = i / 8
                    q = mix(origin, tip, k)
                    tone = tint(rng.choice([mid, bright, high, bright]), 0.63 + 0.23 * t + 0.22 * k)
                    last = q + V(sign * 8, 12) * rng.uniform(0.59, 1.21)
                    w = (2.7 if thin else 4.1) * (1 - 0.4 * t)
                    p.poly([q - V(w, 0), q + V(w, -1), last], tone)
                    if i % 2 == 0:
                        p.line([q, q + V(rng.uniform(-6, 7), 12)], tone, 0.86)
    p.fill((0, 0, 19, 19), 'ffffff')
    return p


def fan(m, path, width, side, tinting, tile):
    a, b, c = path
    x, y = [(115, 17), (336, 15), (336, 197)][tile]
    normal = unit(Y * 0.84 + unit(c - a) * 0.61)
    for sign in (-1, 1):
        offset = (side * sign - Y * 0.61) * width
        centre = b + 0.28 * width * Y
        sections = [(a, a + offset * 0.55, 0), (centre, b + offset, 86), (c, c + offset * 0.71, 175)]
        for (start, out, y1), (end, reach, y2) in itertools.pairwise(sections):
            lo = tint('ffffff', tinting * (0.82 if y1 == 0 else 0.97))
            hi = tint('ffffff', tinting * (0.98 if y2 == 86 else 1.15))
            uv = [(x, y + y1), (x + sign * 103, y + y1), (x + sign * 103, y + y2), (x, y + y2)]
            m.face([start, out, reach, end], [lo, lo, hi, hi], normal, uv=uv, norm=normal)


def snow_spray(m, a, b, width, rng, n=6):
    """Lay a long narrowing drift on a branch, turning down at the sides."""
    axis = unit(b - a)
    B = basis(axis, Y)
    length = b - a
    rows = []
    for t, girth in ((0, 0.38), (0.29, 1.0), (0.63, 0.89), (0.9, 0.51), (1, 0.16)):
        centre = a + t * length + Y * width * (0.41 * sin(t * 3.14) - 0.063)
        radius = width * girth * rng.uniform(0.76, 1.14)
        ring = []
        for j in range(n):
            angle = tau * j / 7
            ring.append(centre + B @ [cos(angle) * radius * 0.46, sin(angle) * radius, 0])
        rows.append(ring)
    for lo, hi in itertools.pairwise(rows):
        for j in range(n):
            c = tint('fcfdff', 0.92 + 0.1 * cos((j - 0.5) * tau / n))
            m.face([lo[j - 1], lo[j], hi[j], hi[j - 1]], c, smooth='snow')
    m.face(rows[0], 'c6d5e2', -axis)
    m.face(rows[-1], 'e4ecf1', axis)


def conifer(spec, state, far=False):
    rng = Random(spec.seed)
    trim = Random(1362)
    powder = Random(8192)
    burnt = state == 'burnt'
    autumn = state == 'autumn'
    snow = state == 'snowy'
    pine = spec.slug == 'clifftop-pine'
    larch = spec.slug == 'golden-larch'
    bark = '382f31' if burnt else '915737' if pine else '78513e'
    colour = ('994a1d', 'b3721d', 'dc9123', 'ffca3e') if autumn else spec.colour
    sheet = paint('pine', None) if burnt else fronds(colour, larch)
    m = Mesh(rough=0.86, cut=not burnt, both=not burnt, paint=sheet)
    h = spec.h

    def leader(t):
        return V(spec.lean * t**1.55 + 0.022 * sin(t * 7), t, 0.012 * sin(t * 12)) * h

    r = h * (0.051 if pine else 0.029)
    roots(m, r, bark, rng, far)
    knots = [0.0, 0.05, spec.bare * 0.8] + [
        spec.bare + (1 - spec.bare) * i / spec.levels for i in range(spec.levels + 1)
    ]
    path = [leader(t) for t in knots]
    timber(m, path, [r * (1.31 if not t else 1.06 - t) for t in knots], bark, 5 if far else 8)
    if pine:
        for i in range(3):
            p = mix(path[1], path[2], 0.31 + i * 0.34)
            m.cylinder(p, p + radial(2.4 * i) * r * 1.8 + Y * 0.15, (r * 0.38, r * 0.24), bark, n=7)
    for layer, base in enumerate(path[3:-1]):
        f = layer / spec.levels
        breadth = spec.width * (1 - f ** (2.86 if pine else 1.23)) ** 0.78
        if larch:
            breadth *= 1.15
        count = 5 if larch else 7
        for j in range(count):
            a = (j + rng.uniform(-0.12, 0.12)) * tau / count + layer * 2.4
            out = radial(a)
            side = radial(a + 0.5 * tau)
            extent = breadth * rng.uniform(0.8, 1.12)
            lift = rng.uniform(-0.12, 0.09) + spec.sweep + f * 0.08
            end = base + (out + Y * lift) * extent
            if pine:
                end += X * 0.51 * extent
            elbow = mix(base, end, 0.57) + extent * (side * rng.uniform(-0.13, 0.13) - Y * 0.123)
            arm = [base, elbow, end]
            w = extent * (0.33 if larch else 0.45)
            if burnt:
                if trim.random() < 0.27:
                    continue
                end = mix(elbow, end, trim.uniform(0.1, 0.77))
                arm = [base, elbow, end]
            if not far:
                timber(m, arm, [extent * 0.035, extent * 0.022, extent * 0.008], bark, 4, grain=False)
            if burnt:
                for k in (-1, 1):
                    q = elbow + (out + side * k * 0.71 + Y * 0.47) * extent * trim.uniform(0.13, 0.26)
                    m.cylinder(elbow, q, [0.016 * extent, 0.003 * extent], bark, n=4)
                continue
            hue = trim.uniform(0.8, 1.07) + 0.12 * f
            fan(m, arm, w * (1.34 if far else 1), side, hue, j % 3)
            # Drooping sprays from the next whorl nest over this one.
            upper = path[layer + 4]
            spread = 0.77 if not larch else 0.61
            cusp = mix(end, base, 0.23) - out * 0.03 * extent
            ridge = mix(upper, cusp, 0.54) + Y * extent * 0.035
            wing = [upper, ridge, cusp - Y * extent * (0.095 if pine else 0.21)]
            fan(m, wing, extent * spread, side, hue * 0.98, (j + 1) % 3)
            if not far:
                for sign in (-1, 1):
                    offset = side * sign * w
                    tip = mix(elbow, end, 0.72) + offset * 1.36 + Y * w * trim.uniform(-0.37, 0.29)
                    fork = [
                        mix(base, elbow, 0.47) + Y * 0.19 * extent,
                        elbow + 0.81 * offset,
                        tip - Y * (0.36 if larch else 0.22) * extent,
                    ]
                    fan(m, fork, w, unit(side - out * sign * 0.75), hue * 0.97, (j + 1) % 3)
                    twig = [ridge, mix(ridge, end, 0.56) + offset * 0.5, end + offset * 0.5 - Y * 0.14 * extent]
                    fan(m, twig, w * 0.82, unit(side - out * sign * 0.46), hue * 1.07, j % 3)
                if state == 'cones' and layer < spec.levels * 0.7 and (j + layer) % 2:
                    q = mix(elbow, end, 0.74)
                    a = w * 0.123
                    m.lathe(
                        q,
                        [
                            (a * 0.38, 0, '704129'),
                            (a, a, '9f633d'),
                            (a * 0.87, a * 2, '7f4329'),
                            (a * 0.47, a * 3, 'a35f31'),
                            (0, a * 3.34, '522c21'),
                        ],
                        6,
                        '89513c',
                        axis=unit(-Y + out * 0.23),
                    )
            if snow:
                top = mix(upper, ridge, powder.uniform(0.04, 0.39))
                within = mix(ridge, end, powder.uniform(0.73, 1.02))
                snow_spray(m, top, within + Y * 0.09 * w, w * 0.91, powder)
                for sign in (-1, 1):
                    if powder.random() < 0.76:
                        broken = mix(ridge, end, 0.62) + side * sign * w * powder.uniform(0.81, 1.41)
                        snow_spray(m, ridge, broken, w * 0.47, powder, 4)
    if not burnt:
        # A tuft of new needles caps the leader.
        for j in range(6):
            p = path[-2]
            q = path[-1] + radial(j * tau / 6) * 0.028 * h
            fan(m, [p, mix(p, q, 0.5), q], 0.026 * h, radial(j * tau / 6 + 1.57), 1.16, j % 3)
        if snow:
            pillow(m, path[-2] + Y * 0.027 * h, V(0.037, 0.052, 0.037) * h, trim, 17)
    return m


def make(add):
    for spec in STANDS:
        states = [
            (
                'distant',
                'Distant',
                'A single fan per branch at the same scale and origin.',
                partial(conifer, spec, 'green', True),
            )
        ]
        if spec.slug == 'golden-larch':
            states.append(
                (
                    'autumn',
                    'Autumn',
                    'The soft needles turn golden before they fall.',
                    partial(conifer, spec, 'autumn'),
                )
            )
        elif spec.slug != 'fir-sapling':
            states.append(
                (
                    'cones',
                    'With cones',
                    'Brown cones hang below the outer boughs.',
                    partial(conifer, spec, 'cones'),
                )
            )
        states.extend(
            [
                (
                    'snowy',
                    'Snowy',
                    'Pillows of fresh snow settle between the tips of the fans.',
                    partial(conifer, spec, 'snowy'),
                ),
                (
                    'burnt',
                    'Burnt',
                    'Only a blackened leader and short, snapped branches remain.',
                    partial(conifer, spec, 'burnt'),
                ),
            ]
        )
        add(
            spec.slug,
            spec.name,
            'Nature',
            'tree trees conifer needles forest woodland environment ' + spec.tag,
            spec.text,
            partial(conifer, spec, 'green'),
            (22, 12),
            base=('green', 'Green'),
            section='Trees',
            states=states,
            lods={'green': 'distant'},
        )

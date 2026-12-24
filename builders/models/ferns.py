"""Fronds with alternate leaflets, folding fans and fiddleheads."""

from functools import partial
from math import cos, pi, sin
from random import Random

import numpy as np
from mesh import Mesh, Y, blend, mix, tint, unit

from wildleaf import leaf, pip, radial, veins

FERNS = [
    (
        'lady-fern',
        'Lady fern',
        0.49,
        0.57,
        9,
        461,
        ('304323', '629328', 'b9d651'),
        'A vase of curved, finely divided fronds. The newest leaves rise from the centre of the crown.',
    ),
    (
        'maidenhair',
        'Maidenhair fern',
        0.295,
        0.26,
        7,
        684,
        ('49362e', '388449', '9aca5c'),
        'Dark, fine stalks carry tiers of bright, scalloped fans. Plant below a ledge or along a damp wall.',
    ),
    (
        'bracken',
        'Bracken',
        0.73,
        0.806,
        6,
        219,
        ('5b481f', '638228', 'd0cb4d'),
        'Tall, open, triangular fronds divide again into pairs of pointed leaflets.',
    ),
]
RUST = ('6b341e', 'b35b22', 'e8a344')


def fan(m, p, d, length, spread, colour, slope):
    """A fan divided along three shallow notches."""
    side = np.cross(Y, d)
    for j in range(-4, 4):
        ps, uv = [p], [(58, 125)]
        for k in (j, j + 1):
            f = k / 4
            a = f * 0.94
            r = length * (1.02 if k % 2 else 0.863)
            ps.append(p + r * (d * cos(a) + side * spread * sin(a) + Y * (slope + 0.27 * f * f)))
            uv.append((58 + f * 34, 7 + abs(f) * 21))
        m.face(ps, [tint(colour, 0.63), colour, tint(colour, 0.95)], Y, uv)


def feather(m, p, d, length, w, colour):
    side = np.cross(Y, d)
    middle = p + length * d * 0.48 + Y * 0.21 * w
    q = p + d * length
    for sign in (-1, 1):
        sidepoint = middle + sign * w * side + Y * w * 0.31
        c = tint(colour, 1 + 0.091 * sign)
        m.face([p, sidepoint, middle], [tint(c, 0.77), c, c], Y)
        m.face([middle, sidepoint, q], [c, c, tint(c, 1.14)], Y)


def pinna(m, root, v, length, colour, stem):
    path = [root, root + v * length * 0.55 + Y * length * 0.089, root + v * length]
    m.pipe(path, [0.003, 0.002, 0.0006], stem, n=3, caps=False)
    side = np.cross(Y, v)
    for i in range(9):
        t = 0.055 + 0.088 * i
        at = mix(path[0], path[1], t / 0.55) if t < 0.55 else mix(path[1], path[2], (t - 0.55) / 0.45)
        d = unit(side * (-1) ** i + v * 0.62)
        leafsize = length * (0.37 - 0.23 * t)
        feather(m, at, d, leafsize, 0.096 * length, colour)
    feather(m, mix(path[1], path[2], 0.72), v, length * 0.37, 0.075 * length, colour)


def fiddlehead(m, p, d, h, shade, rng):
    side = np.cross(d, Y)
    r = h * 0.15
    top = p + Y * h + d * h * 0.25
    path = [p, p + Y * h * 0.42 + d * h * 0.08, p + Y * h * 0.79 + d * h * 0.23]
    # The enclosed bud tightens as the axis curls.
    for j in range(18):
        t = j / 17
        a = t * pi * 2.59
        path.append(top + d * r + (Y * sin(a) - d * cos(a)) * r * (1 - 0.77 * t))
    w = 0.021 * h
    m.pipe(
        path,
        np.linspace(w, w * 0.67, len(path)),
        [blend(shade[0], shade[2], (i / (len(path) - 1)) ** 0.45) for i in range(len(path))],
        4,
        smooth=True,
    )
    for j in range(4, 17, 3):
        v = unit(path[j] - (top + d * r))
        for sign in (-1, 1):
            pip(
                m,
                path[j] + w * side * sign,
                w * 1.27,
                rng.choice(shade[1:]),
                unit(v * 0.52 + side * sign),
                depth=1.57,
                sides=4,
            )
    pip(m, path[-1], w * 1.6, shade[2], side, depth=1.47)


def fern(spec, state):
    slug, _name, h, reach, count, seed, colours, _text = spec
    rng = Random(seed)
    coiled = state == 'curled'
    maiden = slug == 'maidenhair'
    bracken = slug == 'bracken'
    dry = state == 'autumn'
    if dry:
        colours = RUST
    stem, low, tip = colours
    m = Mesh(both=True, paint=veins(), rough=0.79)
    for j in range(count):
        d = radial(j * 2.399 + rng.uniform(-0.15, 0.16))
        f = (j + 0.24) / count
        scale = rng.uniform(0.82, 1.18)
        height = h * scale * (1 - 0.67 * f)
        radius = reach * (0.42 + 0.62 * f) * scale
        start = d * reach * (0.094 + 0.05 * f)
        if coiled and j < count - 2:
            fiddlehead(m, start, d, height * 0.81, colours, Random(seed + j))
            continue
        if dry:
            height *= 0.69
        if coiled:
            radius *= 0.63
            height *= 0.67
        n = 6 if maiden else 11 if bracken else 14

        path = [
            start
            + d * radius * (0.13 * t + 0.87 * t * t)
            + Y * (height * t + h * (0.41 if bracken else 0.57) * f * sin(pi * t))
            for t in np.linspace(0, 1, n + 1)
        ]
        w = (0.0048 if maiden else 0.0084) * scale
        m.pipe(
            path,
            np.linspace(w, w * 0.23, n + 1),
            [stem if maiden else blend(stem, tip, i / n * 0.79) for i in range(n + 1)],
            4,
        )
        for k in range(1 if not bracken else 3, n):
            t = k / n
            p = path[k]
            slope = unit(path[k + 1] - p)
            lateral = np.cross(Y, d)
            colour = blend(low, tip, 0.21 * t + 0.47 * (1 - f))
            for sign in (-1, 1):
                q = p if sign > 0 else mix(p, path[k - 1], 0.22)
                v = unit(lateral * sign + slope * (0.35 + t * 0.56))
                size = reach * (0.106 + 0.21 * sin(t * pi) ** 0.61) * scale
                if maiden:
                    v = unit(lateral * sign + d * (0.34 + t * 0.46))
                    a = q + v * size * 0.43
                    m.cylinder(q, a, 0.00169, stem, 3, caps=False)
                    for i in (-1, 0, 1):
                        b = unit(v + d * 0.74 * i)
                        fan(
                            m,
                            a,
                            b,
                            size * (0.68 if i else 0.96),
                            0.63,
                            tint(colour, 1 + 0.06 * i),
                            -0.35 + 0.18 * t,
                        )
                elif bracken:
                    pinna(m, q, v, reach * (0.58 - 0.44 * t) * scale, colour, stem)
                else:
                    amount = 0.48 + 0.76 * sin(pi * t)
                    leaf(
                        m,
                        q,
                        v,
                        size * amount,
                        size * 0.116,
                        0,
                        size * 0.132,
                        colour,
                        shape=(0.97, 0.83, 0.53),
                        tip=tint(colour, 1.17),
                        twist=sign * 0.49,
                    )
        if maiden:
            for i in (-1, 0, 1):
                a = d if not i else unit(d * 0.64 + np.cross(Y, d) * i)
                fan(m, path[-1] if not i else mix(path[-2], path[-1], 0.54), a, 0.053 * scale, 0.74, tip, -0.28)
        elif bracken:
            pinna(m, path[-1], slope, 0.158 * scale, tip, stem)
        else:
            leaf(m, path[-1], slope, 0.094 * scale, 0.0164 * scale, 0, 0.006, tip)
    return m


def make(add):
    for spec in FERNS:
        add(
            spec[0],
            spec[1],
            'Nature',
            'fern frond fiddlehead forest woodland understory environment',
            spec[-1],
            partial(fern, spec, 'green'),
            (33, 25),
            base=('green', 'Green'),
            section='Shrubs & ferns',
            states=[
                (
                    'curled',
                    'Fiddleheads',
                    'Young fronds curled around their own tips.',
                    partial(fern, spec, 'curled'),
                ),
                (
                    'autumn',
                    'Autumn',
                    'Lower, copper-coloured fronds late in the season.',
                    partial(fern, spec, 'autumn'),
                ),
            ],
        )

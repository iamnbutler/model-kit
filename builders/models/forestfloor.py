"""Ground scatter, loose seeds, and soft cushions of moss."""

from functools import partial
from math import cos, pi, sin, sqrt, tau
from random import Random

import numpy as np
from mesh import Mesh, O, Paint, V, X, Y, Z, basis, blend, tint, unit

from fieldstone import felt
from forestbrush import pillow
from wildleaf import pip, radial, veins


def cushion(m, p, size, rng):
    """Round the lip back into a flat rooting surface. Shoots grow at nodes."""
    n = 13
    phase = rng.uniform(0, tau)
    dirs = [radial(j * tau / n + phase) * rng.uniform(0.89, 1.12) for j in range(n)]
    sockets = []
    previous = None
    hue = rng.uniform(0.86, 1.11)
    for i, (r, h, col) in enumerate(
        [
            (0.83, 0, '223323'),
            (1, 0.22, '2f5729'),
            (0.91, 0.59, '588438'),
            (0.69, 0.871, '7caa3e'),
            (0.31, 0.95, '9dc34e'),
            (0, 1, 'a8cc54'),
        ]
    ):
        ring = []
        for j, d in enumerate(dirs):
            q = p + size * (r * d + Y * h * (rng.uniform(0.92, 1.09) if r else 1))
            c = tint(col, hue * rng.uniform(0.91, 1.09))
            u = V(96, 96) + r * 82 * d[[0, 2]]
            ring.append((q, c, u))
            if 2 <= i <= 4:
                sockets.append((q, d))
        if previous is None:
            m.face([q for q, c, u in ring], col, -Y)
        else:
            for j in range(n):
                row = [previous[j], previous[j - 1], ring[j - 1]]
                if r:
                    row.append(ring[j])
                pts, cols, uv = zip(*row)
                m.face(pts, cols, uv=uv, smooth='green')
        previous = ring
    return sockets


def moss(stage):
    p = Paint(218, 192, ss=1)
    p.im.paste(felt(), (0, 0))
    p.fill((0, 0, 12, 12), 'ffffff')
    m = Mesh(paint=p, both=True, rough=0.96, ao=0.041)
    rng = Random(37)
    sockets = []
    for j in range(10):
        q = radial(j * 2.4) * sqrt(j) * 0.079
        size = rng.uniform(0.49, 1.03) if j else 1.26
        extent = V(0.142, 0.074, 0.117) * size
        sockets += cushion(m, q, extent, rng)
        if stage == 'snowy' and (j < 3 or j in (4, 7, 9)):
            pillow(m, q + Y * extent[1] * 0.92, extent * V(0.886, 0.46, 0.826), Random(322 + j), 29)
    for j, (q, d) in enumerate(rng.sample(sockets, 187)):
        for k in range(3):
            v = radial(rng.random() * tau)
            tip = q + (Y + v * 0.76 + d * 0.41) * rng.uniform(0.008, 0.019)
            w = np.cross(Y, v) * 0.004
            m.face(
                [q - w - Y * 0.002, q + w - Y * 0.002, tip],
                ['284925', '638128', rng.choice(['d4d63b', '96bd29', 'b8d443', '75973b'])],
            )
    if stage == 'spores':
        for q, d in rng.sample(sockets, 7):
            for j in range(3):
                angle = j * tau / 3 + rng.random()
                top = q + Y * rng.uniform(0.039, 0.088) + 0.015 * radial(angle)
                m.cylinder(q - 0.008 * Y, top, (0.0018, 0.00126), '955331', 4)
                v = unit(0.44 * Y + radial(angle + 0.47))
                pip(
                    m,
                    top + 0.004 * v,
                    0.0049,
                    rng.choice(['bf681e', 'e8861b', 'de9e36']),
                    v,
                    depth=1.83,
                    sides=5,
                    pointed=True,
                )
    return m


def cone(stage):
    """Helical scales around a woody core, with a separate folded lip."""
    opened = stage == 'open'
    m = Mesh(rough=0.81, ao=0.012)
    m.lathe(
        O,
        [
            (0.013, 0, '60422b'),
            (0.019, 0.015, '67411f'),
            (0.014, 0.069, '432516'),
            (0.006, 0.089, '74462d'),
            (0, 0.098, '8e6241'),
        ],
        9,
        '744328',
    )
    rng = Random(811)
    for j in range(86):
        f = (j + 0.25) / 86
        d = radial(j * 2.399)
        side = np.cross(d, Y)
        size = 1 - 0.414 * f - 0.29 * f**8
        base = d * (0.011 + 0.002 * cos(f * pi) - 0.004 * f**5) + Y * (0.003 + 0.089 * f)
        r = (0.026 if opened else 0.012) * size * (1 - 0.76 * f**5)
        v = (0.013 + 0.011 * f if opened else 0.027) * size + 0.007 * f**6
        middle = base + d * r * 0.67 + Y * v * 0.54
        tip = base + d * r + Y * v
        width = 0.012 * size
        colour = rng.choice(['be834d', '9f683a', 'c18953', 'a56934', '935931'])
        if not opened:
            colour = blend(colour, '89703c', 0.71)
        n = unit(d - Y * r / v)
        outline = [
            base,
            middle - side * width,
            tip - side * width * 0.52,
            tip + Y * 0.004,
            tip + side * width * 0.52,
            middle + side * width,
        ]
        for k in range(len(outline)):
            a, b = outline[k - 1], outline[k]
            c = '744424' if k in (0, 1) else colour
            m.face([a, b, middle + n * 0.003], [c, colour, tint(colour, 1.18)], n)
            m.face([a, b, middle - n * 0.0014], [colour, c, '623a21'], -n)
    return m


def oak_leaf(m, p, d, length, width, hue, fall):
    """Matched lobes on either side of a creased midrib."""
    side = np.cross(Y, d)
    profile = [0, 0.21, 0.68, 0.69, 0.42, 0.93, 1, 0.62, 0.91, 0.86, 0.47, 0.59, 0.39, 0]

    def point(i, s):
        t = i / (len(profile) - 1)
        return (
            p
            + length * (d * t + Y * (0.146 * t * t + 0.023 * sin(t * 5)))
            + width * profile[i] * (side * s + 0.16 * Y * abs(s))
        )

    for i in range(1, len(profile)):
        col = tint(hue, 0.78 + 0.43 * i / len(profile))
        for sign in (-1, 1):
            loop = [(i - 1, 0), (i, 0), (i, sign), (i - 1, sign)]
            if not profile[i - 1]:
                loop.pop()
            if not profile[i]:
                loop.pop(2)
            pts = [point(j, s) for j, s in loop]
            uv = [(58 + 34 * s * profile[j], 125 - 120 * j / (len(profile) - 1)) for j, s in loop]
            m.face(pts, [tint(col, 1 + 0.12 * s) for j, s in loop], Y, uv)
    a = point(0, 0)
    m.cylinder(a - d * 0.184 * length + Y * 0.002, a, 0.0013, '8e542b' if fall else '626829', 4)


def acorns(stage):
    m = Mesh(paint=veins(), rough=0.69, both=True, ao=0.014)
    brown = stage == 'ripe'
    rng = Random(241)
    oak_leaf(
        m, V(-0.061, 0.001, -0.034), unit(X + Z * 0.237), 0.158, 0.042, 'c28435' if brown else '729336', brown
    )
    for j in range(2):
        d = unit(V(0.51, 0.04, (-1) ** j * 0.85))
        r = 0.0147 if not j else 0.0124
        centre = V(-0.028, r * 1.073, 0.009) + 0.021 * d
        base = centre + d * 0.004
        m.lathe(
            base,
            [
                (0.79 * r, 0, '794216'),
                (0.92 * r, 0.72 * r, 'b26422' if brown else '89a03a'),
                (0.79 * r, 1.53 * r, 'a44b1d' if brown else 'b9bf54'),
                (0.25 * r, 1.91 * r, '82441e'),
                (0, 2.14 * r, '523116'),
            ],
            12,
            'aa6325',
            axis=d,
            smooth=True,
        )
        m.lathe(
            centre,
            [
                (0, -0.76 * r, '614326'),
                (0.84 * r, -0.42 * r, '956231'),
                (r, 0.084 * r, '875536'),
                (0.99 * r, 0.42 * r, 'ad7740'),
            ],
            10,
            '89633a',
            axis=d,
        )
        B = basis(d)[:, :2]
        for i in range(38):
            t = i / 38
            tip = centre + B @ [cos(i * 2.4), sin(i * 2.4)] * r * sqrt(1 - (1 - t) ** 2) + d * r * (t - 0.72)
            pip(m, tip, r * 0.182, rng.choice(['956133', '83522d', 'bf8847', 'ac7446']), d, sides=4, depth=1.49)
        m.pipe(
            [centre - 0.008 * d, V(-0.034, 0.012, 0.006), V(-0.059, 0.003, -0.012)],
            [0.0024, 0.002, 0.0017],
            '764527',
            5,
        )
    return m


def leaves(stage):
    m = Mesh(paint=veins(), both=True, rough=0.89)
    rng = Random(204)
    palette = (
        ['ac6523', 'dd6b18', '87341c', 'ecaf30', 'de9d26', 'b03219']
        if stage == 'autumn'
        else ['414c22', '7c9c2b', '7c9636', '98952f', '315726']
    )
    for j in range(29):
        f = sqrt(j / 29)
        a = j * 2.4012 + rng.uniform(-0.37, 0.37)
        p = radial(a) * f * 0.465 * V(1, 1, 0.71) + Y * 0.00131
        d = radial(rng.uniform(-pi, pi))
        s = rng.uniform(0.084, 0.201)
        oak_leaf(m, p, d, s, s * rng.uniform(0.18, 0.35), rng.choice(palette), stage == 'autumn')
    if stage == 'windfall':
        for j in range(9):
            d = radial(rng.uniform(-pi, pi))
            p = radial(j * 2.4) * 0.29 + Y * 0.004
            q = p + d * rng.uniform(0.13, 0.241) + Y * 0.001
            b = p + (q - p) * 0.36 + radial(j * 4.62) * 0.018 + Y * 0.009
            m.pipe([p, b, q], [0.005, 0.004, 0.002], '8b5831', 5)
            m.cylinder(b, b + d * 0.048 + np.cross(d, Y) * 0.049, (0.003, 0.002), 'a37038', 4)

    return m


def make(add):
    tags = 'forest floor woodland groundcover environment '
    add(
        'cushion-moss',
        'Cushion moss',
        'Nature',
        tags + 'moss mossy shoots capsules',
        'Small domes with raised tips at the edge of a deep green mat. Place level with the soil.',
        partial(moss, 'green'),
        (34, 22),
        base=('green', 'Green'),
        section='Forest floor',
        states=[
            (
                'spores',
                'Spore capsules',
                'Fine stalks hold amber capsules above the moss.',
                partial(moss, 'spores'),
            ),
            ('snowy', 'Snowy', 'A few cushions still visible between patches of snow.', partial(moss, 'snowy')),
        ],
    )
    add(
        'pine-cone',
        'Pine cone',
        'Nature',
        tags + 'pine cone scales seed conifer',
        'A single upright cone with layered spirals of open scales. The pivot is at the flat end.',
        partial(cone, 'open'),
        (24, 21),
        base=('open', 'Open'),
        section='Forest floor',
        states=[('closed', 'Closed', 'The scales fold up against the cone.', partial(cone, 'closed'))],
    )
    add(
        'acorns',
        'Acorns and oak leaf',
        'Nature',
        tags + 'seed oak leaf nuts acorn autumn',
        'A split twig holds two ripe acorns on a curled oak leaf.',
        partial(acorns, 'ripe'),
        (-31, 43),
        base=('ripe', 'Ripe'),
        section='Forest floor',
        states=[('green', 'Green', 'Green acorns beside a freshly fallen leaf.', partial(acorns, 'green'))],
    )
    add(
        'oak-leaf-drift',
        'Fallen oak leaves',
        'Nature',
        tags + 'oak leaf leaves litter autumn fall',
        'A low drift of lobed leaves in rust and gold, scattered in an oval around the origin.',
        partial(leaves, 'autumn'),
        (31, 39),
        base=('autumn', 'Autumn'),
        section='Forest floor',
        states=[
            ('windfall', 'Windfall', 'Green leaves and small twigs after a storm.', partial(leaves, 'windfall'))
        ],
    )

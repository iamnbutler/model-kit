"""A walk-through mountain and a blind chamber. Section rings run from
the left foot, over the roof, to the right foot. +Z is the entrance.
"""

from math import sin, tau
from random import Random

import numpy as np
from mesh import Mesh, V, Y, Z, blend, mix, rgb, tint, unit
from PIL import Image
from scipy.ndimage import gaussian_filter
from wildground import cobble
from wildleaf import radial

from bedrock import GRAVEL, SUMMER, FaceDepth, chart, outcrop, trailers
from landform import BORDER, STONE, fan, register, strata

# Each outline has twelve edges. Upper and lower silhouettes are cut
# separately to allow a level roof over an off-centre entrance.
PASS_IN = [
    (-1.64, 0),
    (-1.7, 0.72),
    (-1.51, 1.62),
    (-1.28, 2.31),
    (-0.89, 2.71),
    (-0.37, 2.85),
    (0.13, 3.12),
    (0.83, 3.08),
    (1.26, 2.65),
    (1.39, 2.2),
    (1.72, 1.51),
    (1.52, 0.59),
    (1.49, 0),
]
PASS_OUT = [
    (-3.79, -0.12),
    (-3.36, 1.47),
    (-3.44, 2.56),
    (-2.71, 3.67),
    (-2.18, 4.25),
    (-1.32, 4.49),
    (-0.58, 4.67),
    (0.58, 5.21),
    (1.57, 5.29),
    (2.46, 4.48),
    (2.96, 3.31),
    (3.61, 1.36),
    (3.87, -0.12),
]
CAVE_IN = [
    (-2.17, 0),
    (-2.36, 0.54),
    (-2.18, 1.07),
    (-1.96, 1.81),
    (-1.35, 2.24),
    (-0.91, 2.29),
    (-0.15, 2.39),
    (0.58, 2.29),
    (1.35, 2.09),
    (1.84, 1.94),
    (2.01, 1.32),
    (2.36, 0.43),
    (2.22, 0),
]
CAVE_OUT = [
    (-4.23, -0.12),
    (-4.06, 0.91),
    (-3.9, 1.61),
    (-3.51, 2.53),
    (-2.94, 3.14),
    (-1.93, 3.39),
    (-0.62, 3.58),
    (0.44, 3.52),
    (1.67, 3.17),
    (2.63, 3.19),
    (3.38, 2.23),
    (3.81, 1.13),
    (3.97, -0.12),
]


class StoneBrush:
    width = 0

    def image(self):
        image = Image.new('RGB', (STONE + 2 * BORDER, STONE), 'white')
        image.paste(strata(), (2 * BORDER, 0))
        return image


def ring(cross, depth, scale, shift, noise, seed):
    rng = Random(seed)
    pts = []
    for i, (x, y) in enumerate(cross):
        a = shift + scale * x + rng.uniform(-noise, noise)
        b = y if i in (0, len(cross) - 1) else scale * y + rng.uniform(-noise, noise)
        pts.append(V(a, b, depth + rng.uniform(-noise, noise) * 1.15))
    return np.array(pts)


def stone_face(m, ps, side, col, rng):
    normal = unit(np.cross(ps[1] - ps[0], ps[2] - ps[0]))
    if normal @ side < 0:
        normal = -normal
    c = tint(col, rng.uniform(0.92, 1.09) * (0.92 + 0.18 * normal[1]))
    m.face(ps, c, side, uv=chart(m, np.array(ps), normal, rng))


def span(m, one, two, colour, rng, *, face=None, inside=False):
    for a, b, c, d in zip(one, one[1:], two[1:], two):
        normal = face
        if face is None:
            # The X,Y profile has the same traversal direction throughout.
            tangent = b - a + c - d
            normal = V(-tangent[1], tangent[0], 0)
            if inside:
                normal = -normal
        value = rng.uniform(0.89, 1.08)
        tone = tint(colour, value)
        stone_face(m, [a, b, c], normal, tone, rng)
        stone_face(m, [a, c, d], normal, tone, rng)


def vault(m, through, ice):
    rng = Random(697 if through else 411)
    outer = PASS_OUT if through else CAVE_OUT
    inner = PASS_IN if through else CAVE_IN
    chalk = 'a79c92' if not through else '817c80'
    depth = 2.77 if through else 2.38
    back = -depth if through else -depth + 0.67
    tunnels = [
        (depth, 0.99, 0, 0.097, '8e8278'),
        (depth - 0.38, 1.024, 0.04, 0.112, '746668'),
        (1.09, 1.06, -0.13, 0.128, '494851'),
        (-0.25, 0.98, -0.14, 0.119, '3d3b4a'),
        (back + 0.43, 0.91 if through else 0.78, 0.063, 0.13, '706665' if through else '322d37'),
        (back, 1 if through else 0.57, 0.014, 0.065, '908581' if through else '312f3c'),
    ]
    interior = []
    ground = 'b3ccd8' if ice else 'aa8767'
    previous = tint(ground, 0.91)
    for i, (d, s, offset, w, c) in enumerate(tunnels):
        row = ring(inner, d, s, offset, w, 104 + i)
        if interior:
            colour = blend(c, '88bdd4', 0.45) if ice else c
            span(m, interior[-1], row, colour, rng, inside=True)
            foot = tint(
                ground,
                (0.91, 0.73, 0.51, 0.41, 0.57, 0.82)[i]
                if through
                else (0.91, 0.76, 0.46, 0.36, 0.29, 0.23)[i],
            )
            floor = np.array([interior[-1][0], interior[-1][-1], row[-1], row[0]])
            m.face(floor, [previous, previous, foot, foot], Y, uv=chart(m, floor, Y, rng))
            previous = foot
        interior.append(row)
    if not through:
        # A continuous shading normal keeps the rear of the cave in shadow.
        back_wall = interior[-1]
        centre = V(0.1, 0.71, back - 0.32)
        rim, dim = ('262633', '13141e') if not ice else ('3c566b', '202b3c')
        for a, b in zip(back_wall, np.roll(back_wall, -1, axis=0)):
            m.face([a, b, centre], [rim, rim, dim], Z, smooth='recess')
    ceiling = FaceDepth(m, axis=1)
    shell = []
    thresholds = {}
    for i, (d, s, shift) in enumerate(
        [
            (depth - 0.37, 0.93, -0.16),
            (depth - 1.06, 1.05, -0.29),
            (0.29, 1.06, 0.134),
            (-1.38, 0.98, 0.16),
            (-depth + 0.23, 0.83, -0.08),
        ]
    ):
        row = ring(outer, d, s, shift, 0.19, 27 + i)
        if shell:
            span(m, shell[-1], row, chalk, rng)
        shell.append(row)
    for sign, j in ((1, 0), (-1, -1)):
        if not through and sign < 0:
            centre = V(0.16, 1.17, -depth - 0.39)
            for a, b in zip(shell[-1], shell[-1][1:]):
                stone_face(m, [a, b, centre], -Z, chalk, rng)
            stone_face(m, [shell[-1][-1], shell[-1][0], centre], -Z, chalk, rng)
            continue
        front = interior[j]
        lip = mix(front, shell[j], 0.14) + Z * sign * 0.16
        ridge = mix(front, shell[j], 0.68) + Z * sign * 0.093
        ridge[:, 2] += [0.13 * sin(5.7 * i) for i in range(len(ridge))]
        thresholds[j] = (front, lip, ridge)
        span(m, front, lip, 'cdbaa0' if not through else 'aaa7a1', rng, face=sign * Z)
        span(m, lip, ridge, chalk, rng, face=sign * Z)
        span(m, ridge, shell[j], blend(chalk, '706365', 0.36), rng, face=sign * Z)
    # Follow the complete profile around the underside, including the
    # projecting lip at either end of the bore.
    boundary = [row[0] for row in shell]
    if -1 in thresholds:
        rear = thresholds[-1]
        boundary.extend([row[0] for row in rear[::-1]] + [row[-1] for row in rear])
    boundary.extend(row[-1] for row in shell[::-1])
    front = thresholds[0]
    boundary.extend([row[-1] for row in front[::-1]] + [row[0] for row in front])
    for a, b in zip(boundary, boundary[1:] + boundary[:1]):
        middle = V(0, -0.12, 0)
        # All the ring feet are on or within 12 cm of the floor.
        m.face([a, b, middle], '574949', -Y)
    return ceiling


def snowfield(m, through):
    # Sample the existing faces in plan view, maintaining the sharp breaks
    # where the upper roof turns into a vertical face. A soft negative
    # margin tucks the snow edge into the rock all the way around.
    top = FaceDepth(m, axis=1)
    extent = 2.88 if through else 3.11
    depth = 2.35 if through else 2.09
    x, z = np.meshgrid(np.linspace(-extent, extent, 34), np.linspace(-depth, depth, 25))
    stone = np.array([top(a, b) or 0.0 for a, b in zip(x.flat, z.flat)]).reshape(x.shape)
    drift = 0.052 * np.sin(2 * x + 4 * z) + 0.044 * np.sin(x * 5.1 - z) + 0.032 * np.cos(7 * z)
    margin = 1 - (x / extent) ** 4 - (z / depth) ** 6
    lip = np.clip((margin - 0.11 + drift) * 4.7, 0, 1)
    smoothed = gaussian_filter(stone, 0.82)
    h = mix(stone - 0.19, np.maximum(stone + 0.047, smoothed + 0.23 + drift), lip)
    skin = np.stack([x, h, z], axis=2)
    colour = mix(rgb('94b2d1'), rgb('fffef7'), (0.39 + 0.59 * lip)[..., None])
    for i in range(h.shape[0] - 1):
        for j in range(h.shape[1] - 1):
            idx = ([i, i + 1, i + 1, i], [j, j, j + 1, j + 1])
            if np.max(lip[idx]) == 0 or np.min(stone[idx]) < 1.7:
                continue
            m.face(skin[idx], colour[idx], Y, smooth='summit')


def spear(m, at, radius, length, rng, down=False, ice=False, tone=1):
    axis = -Y if down else Y
    shade, light = ('77a6c9', 'e6fcff') if ice else ('866449', 'edd7a4')
    ring = [(1, -0.14), (1.03, 0.06), (0.71, 0.31), (0.66, 0.43), (0.44, 0.54), (0.16, 0.91), (0.052, 1)]
    if ice:
        ring = [(0.94, -0.14), (1, 0.06), (0.71, 0.39), (0.66, 0.52), (0.105, 0.94), (0.027, 1)]
    profile = [
        (
            radius * r,
            length * h,
            tint(blend(shade, light, 0.33 + 0.51 * h), tone * rng.uniform(0.86, 1.06)),
        )
        for r, h in ring
    ]
    m.lathe(at, profile, 6, 'af9f84', axis=axis, phase=rng.random() * tau, smooth=True)


def formations(m, ice, ceiling):
    rng = Random(93)
    # Bundles of mineral deposits. Leave headroom along the central axis.
    for s in (-1, 1):
        for j in range(5):
            x = s * rng.uniform(1.32, 1.99)
            z = 2.17 - j * 0.76

            for k in range(7):
                a, b = x + rng.uniform(-0.29, 0.28), z + rng.uniform(-0.29, 0.29)
                h = rng.uniform(0.56, 1.64) if not k else rng.uniform(0.24, 0.89)
                roof = ceiling(a, b, first=True)
                if roof is None or roof < 0.63:
                    continue
                spear(
                    m,
                    V(a, roof + 0.074, b),
                    0.14 if not k else rng.uniform(0.047, 0.14),
                    min(h + 0.11, roof * 0.73),
                    rng,
                    True,
                    ice,
                    0.86 - j * 0.09,
                )
                if k % 2 == 0:
                    spear(
                        m,
                        V(a, 0, b),
                        rng.uniform(0.124, 0.266),
                        h * 0.59,
                        rng,
                        False,
                        ice,
                        0.86 - j * 0.09,
                    )
    for i in range(9):
        x = -1.15 + i * 0.265
        z = 2.04 + 0.13 * sin(i)
        y = ceiling(x, z, first=True)
        if y:
            spear(
                m,
                V(x, y + 0.06, z),
                rng.uniform(0.041, 0.135),
                rng.uniform(0.38, 0.67),
                rng,
                True,
                ice,
                0.91,
            )
    for j, x in enumerate((-1.12, -0.93, -0.61, 0.48, 0.67, 1.16)):
        spear(m, V(x, 0, -1.09), rng.uniform(0.13, 0.26), rng.uniform(0.25, 1.1), rng, False, ice, 0.56)
    # Ridges in the flowstone grow up the back wall, following the roof.
    for i in range(17):
        a = -1.14 + i * 0.14
        z = -1.44 + rng.uniform(-0.08, 0.17)
        roof = ceiling(a, z, first=True)
        if not roof:
            continue
        neck = rng.uniform(0.041, 0.116)
        h = rng.uniform(0.28, 0.91) * roof
        c = '4a7696' if ice else '625054'
        m.lathe(
            V(a, 0, z),
            [
                (neck * 1.7, 0, tint(c, 0.58)),
                (neck, h * 0.37, c),
                (neck * 0.84, h * 0.71, tint(c, 0.87)),
                (neck * 0.32, h, tint(c, 0.71)),
            ],
            6,
            c,
            smooth=True,
        )
    pool(m, ice, rng)


def pool(m, ice, rng):
    centre = V(-0.13, 0.012, 0.46)
    n = 42
    stops = (
        [(0.21, '5295bc'), (0.59, '78b7cd'), (0.88, 'b9dfeb'), (1, 'e3f4fa')]
        if ice
        else [(0.21, '12566a'), (0.59, '1c8391'), (0.88, '41b4b3'), (1, '74c3ad')]
    )
    rings = []
    for j in range(n):
        t = tau * j / n
        d = radial(t) * V(1.44, 0, 0.89)
        dist = 1 + 0.108 * sin(3 * t + 0.3) + 0.083 * sin(5 * t - 0.74) + 0.044 * sin(8 * t + 1)
        rim = []
        tone = rng.uniform(0.91, 1.07)
        for f, c in stops:
            rim.append((centre + d * f * (1 + (dist - 1) * f), tint(c, tone)))
        rings.append(rim)
        if j in (1, 2, 3, 4, 11, 14, 15, 16, 18, 19, 20, 24, 25, 36, 37, 38, 39):
            r = rng.uniform(0.052, 0.18)
            cobble(
                m,
                rim[-1][0] - Y * 0.015,
                r,
                r * rng.uniform(0.51, 1.1),
                0.61 * r,
                rng,
                ['645d53', '95795d', '896f54'] if not ice else ['688da7', 'a5c8d4'],
                6,
            )
    for j, row in enumerate(rings):
        last = rings[j - 1]
        m.face([centre, row[0][0], last[0][0]], stops[0][1], Y)
        for i in range(1, len(stops)):
            pts, cs = zip(last[i - 1], row[i - 1], row[i], last[i])
            m.face(pts, cs, Y)
    for i in range(18):
        q = centre + V(rng.uniform(-0.81, 0.88), 0.004 + 0.00041 * i, rng.uniform(-0.58, 0.54))
        length = V(rng.uniform(0.054, 0.21), 0, 0.019)
        m.face([q - length, q + 0.017 * Z, q + length, q - 0.011 * Z], 'cce6ee' if ice else '79cecd', Y)


def finish(m, through, ice):
    rng = Random(909)
    stone = 'granite' if through else 'chalk'
    # A leaning flank, a split lintel and sloping rock at the foot.
    for s in (-1, 1):
        for j, (u, z, w, h, d) in enumerate(
            [
                (2.91, 2.01, 1.45, 2.98, 1.52),
                (2.48, 2.61, 1.17, 1.64, 1.21),
                (2.16, 3.01, 0.94, 0.63, 1.09),
                (3.54, 1.09, 1.29, 1.96, 1.82),
                (3.28, -1.2, 1.31, 1.87, 1.72),
                (2.86, -2.14, 1.11, 1.22, 1.16),
                (3.91, -0.34, 0.93, 0.76, 1.26),
            ]
        ):
            offset = 0.27 if not through and j < 3 else 0
            outcrop(
                m,
                V((u + offset) * s, -0.083, z),
                (w, h * rng.uniform(0.78, 1.16), d),
                83 + s * 11 + j,
                stone,
                'fin' if j in (0, 3) else 'block',
                snow=ice,
                slope=-s * 0.16,
            )
        for i in range(28):
            x = s * rng.uniform(1.47 if through else 2.16, 3.64)
            z = rng.uniform(2.69, 3.38)
            r = rng.uniform(0.061, 0.33)
            cobble(m, V(x, -0.023, z), r, r * 0.82, r * rng.uniform(0.52, 1.18), rng, GRAVEL, 5)
        if not ice:
            for i in range(12):
                x = s * rng.uniform(2.18, 3.73)
                fan(m, V(x, 0, rng.uniform(2.72, 3.35)), rng.uniform(0.18, 0.43), rng, SUMMER)
    if through:
        for j, (x, y, z, w, h, d) in enumerate(
            [
                (-1.59, 3.31, 1.97, 2.14, 0.92, 1.72),
                (0.97, 4.13, 1.44, 2.73, 1.11, 1.88),
                (0.39, 3.46, 2.6, 2.43, 0.65, 1.01),
                (-1.96, 2.14, 2.35, 1.34, 1.68, 1.21),
                (2.11, 2.38, 1.97, 1.53, 1.68, 1.61),
            ]
        ):
            outcrop(m, V(x, y, z), (w, h, d), 57 + j, 'granite', 'block', snow=ice, slope=0.11)
    else:
        for j, (x, y, z, w, h, d) in enumerate(
            [
                (-1.36, 2.65, 1.93, 3.24, 0.68, 1.51),
                (0.82, 2.31, 1.92, 2.87, 0.77, 1.55),
                (2.67, 1.98, 2.09, 1.43, 0.93, 1.74),
                (-2.47, 2.02, 2.16, 2.07, 0.65, 1.71),
            ]
        ):
            outcrop(m, V(x, y, z), (w, h, d), 121 + j, 'chalk', 'slab', snow=ice, slope=0.112)
    if ice:
        snowfield(m, through)
    else:
        face = FaceDepth(m)
        spots = (
            [(-1.96, 3.83, 1.39), (-1.48, 3.64, 1.17), (1.18, 3.89, 0.92), (1.96, 3.7, 1.53)]
            if through
            else [(-1.75, 3.03, 1.09), (-2.22, 2.94, 1.35), (0.93, 2.96, 0.83), (2.06, 2.56, 1.16)]
        )
        trailers(m, face, 182, spots)


def model(through, state):
    ice = state == 'snowy'
    m = Mesh(rough=0.88, paint=StoneBrush(), ao=0.91)
    ceiling = vault(m, through, ice)
    if not through:
        formations(m, ice, ceiling)
    finish(m, through, ice)
    return m


def make(add):
    register(
        add,
        'Cliffs & caves',
        'karst-passage',
        'Pass through the crag',
        'tunnel arch karst cave walk through entrance natural bridge path',
        'The ground pivot is halfway through the passage. A lane 2 m wide and 2.3 m tall clears both openings along Z.',
        lambda state: model(True, state),
        (13, 10),
        [
            ('summer', 'Summer', 'Trailers spill over a fractured mountain arch.'),
            ('snowy', 'Snowy', 'Snow lies on the crown and the outside ledges.'),
        ],
    )
    register(
        add,
        'Cliffs & caves',
        'dripstone-cave',
        'Dripstone cave',
        'cavern grotto cave stalactite stalagmite limestone cave mouth hollow',
        'A blind chamber entered from +Z. The floor is at Y = 0 and the back wall is solid.',
        lambda state: model(False, state),
        (-17, 11),
        [
            ('summer', 'Limestone', 'Tapered mineral deposits flank a deep recess.'),
            ('snowy', 'Ice cave', 'A fringe of ice inside the shelter of the lip.'),
        ],
    )

"""Banks for a large body of water. On a straight stretch the rear edge
is grass, the front edge is open water and the two sides are half wet.
"""

from math import pi, sin, tau
from random import Random

import numpy as np
from mesh import V, Y, mix, tint, unit
from wildground import cobble, ramp
from wildleaf import radial

from bedrock import DARK, GRAVEL, outcrop, tussocks
from landform import bulb, register, wash
from tarn import Basin, glints

SAND = ('shell-beach', 'landing-beach', 'shore-cove', 'lake-sandbar')


class Shore(Basin):
    lake_edges = True

    def water(self, x, z):
        edge = self.border(x, z, 0.58)
        drift = edge * (0.042 * np.cos(x * 4.93 + z * 7.71) + 0.031 * np.sin(z * 3.2 - x * 9.2))
        if self.kind == 'shore-cove':
            return np.hypot(x - 2, z - 2) - 2 + drift
        if self.kind == 'shore-point':
            return 2 - np.hypot(x + 2, z + 2) + drift
        if self.kind == 'lake-sandbar':
            return (
                -(1 - edge)
                + edge * (0.51 - np.hypot((x + 0.31 * z) / 1.97, z - 0.21 * np.sin(x * 2.73))) * 1.41
                + drift
            )
        if self.kind == 'lake-skerry':
            return -(1 - edge) + edge * (0.37 - np.hypot((x - 0.47 * z) * 0.72, z + 0.16)) + drift
        if self.kind == 'brook-mouth':
            channel = abs(x) - 0.72 - 0.43 * ramp(z, -1.67, 0.27)
            return np.minimum(channel, -z) + drift
        if self.kind == 'shingle-bank':
            return -z + edge * (0.81 * bulb(x, z, -0.37, 0.27, 1.1, 1.76) - 0.2) + drift
        if self.kind == 'mudflats':
            return -z + edge * (0.24 * np.sin(4.37 * x + 0.71) + 0.29 * np.sin(2 * x)) + drift
        if self.kind == 'shell-beach':
            return (
                -z - edge * (0.52 * bulb(x, z, -0.42, 0.04, 0.86, 1.51) - 0.21 * np.sin(1.94 * x)) + drift
            )
        if self.kind == 'willow-roots':
            return -z + edge * 0.34 * np.cos(2.69 * x + 1.38) + drift
        if self.kind == 'rock-pools':
            shore = -z + 0.42 * edge
            basin = np.hypot(0.78 * (x - 0.51), z + 0.42) - 0.42
            return np.minimum(shore, basin) + drift
        return -z + edge * 0.19 * np.sin(x * 2.73) + drift

    def bank(self, x, z):
        margin = self.border(x, z)
        r = 0.058 * np.sin(3.17 * x + z) * np.sin(2.39 * z - 0.38 * x)
        if self.kind == 'landing-beach':
            track = abs(x + 0.16 * np.sin(2.3 * z) * margin) - 0.55
            return -0.023 * ramp(track, 0.084, -0.27) + margin * 0.16 * bulb(
                x, z, -1.37, -0.84, 0.81, 0.69
            )
        if self.kind == 'willow-roots':
            return margin * (0.39 * bulb(x, z, -0.88, -0.37, 1.06, 1.12) + 0.14 + r)
        if self.kind == 'shore-point':
            return margin * (0.35 * bulb(x, z, -0.92, -0.86, 0.88, 0.87) + 0.12 + r)
        if self.kind == 'rock-pools':
            return margin * (0.15 + r)
        if self.kind == 'shell-beach':
            return margin * (0.261 * bulb(x, z, 1.17, -1.09, 0.91, 0.78) + 0.071 + r)
        return margin * (0.071 + r)

    def shore(self, x, z, h, s, big, brush, grain):
        edge = self.border(x, z, 0.47)
        bank = super().shore(x, z, h, s, big, brush, grain)
        tone = 0.67 + 0.14 * big + 0.12 * brush + 0.086 * grain
        if self.kind in SAND and not self.winter:
            sand = wash('bc9054', 'f2dfab', tone)
            damp = wash('85613b', 'd1a370', tone)
            bank = wash(
                bank,
                wash(damp, sand, ramp(s, 0.073, 0.58)),
                edge * ramp(s + 0.088 * big + 0.064 * brush, 1.24, 0.64),
            )
        if self.kind == 'landing-beach':
            r = abs(x + 0.16 * np.sin(2.3 * z) * edge) - 0.55
            trail = (
                wash('93a6bb', 'e6f1f6', 0.38 + 0.13 * big * edge)
                if self.winter
                else wash('915b39', 'e2b374', 0.72 + 0.17 * big * edge)
            )
            bank = wash(bank, trail, ramp(r + 0.031 * brush * edge, 0.092, -0.084) * ramp(s, 0.43, 1.32))
        if self.winter:
            return bank
        if self.kind == 'shingle-bank':
            gravel = wash('5c4d47', 'b1a793', tone)
            bank = wash(bank, gravel, edge * ramp(s + 0.17 * brush, 0.89, 0.32))
        if self.kind in ('willow-roots', 'mudflats'):
            bank = wash(bank, wash('4b3a31', '957249', tone), edge * ramp(s + 0.091 * brush, 0.64, 0.16))
        if self.kind == 'rock-pools':
            bank = wash(bank, wash('3e464f', '928b79', tone), edge * ramp(s + 0.097 * brush, 0.85, 0.33))
        return bank


def scallop(m, p, r, yaw):
    """A ridged fan with a dark hinge and pink inner margin."""
    rays = []
    for i in range(13):
        u = i / 12
        d = radial(yaw + 1.87 * (u - 0.5))
        rays.append(
            [
                p + r * (d * 0.51 + Y * (0.29 * sin(pi * u) + 0.042 * (i % 2))),
                p + r * d * (1 - 0.23 * (u - 0.5) ** 2),
            ]
        )
    for i in range(12):
        c = 'f9e0bd' if i % 2 else 'efb693'
        a, b = rays[i]
        x, y = rays[i + 1]
        m.face([p, a, x], ['b6715f', c, c], Y)
        m.face([a, x, y, b], [c, c, 'fff4df', 'fff1d8'], Y)


def driftwood(m, p, q, r, seed, winter):
    rng = Random(seed)
    axis = q - p
    centre = mix(p, q, 0.56) + r * V(-0.36, 0.89, 0.47)
    axis = unit(axis)
    m.pipe(
        [p, mix(p, centre, 0.32) + r * Y * 0.36, centre, q],
        [r * 0.93, r * 1.18, r * 0.9, r * 0.53],
        '917555',
        n=7,
        smooth=False,
    )
    for j in range(3):
        side = V(-axis[2], 0, axis[0]) * (-1 if j == 1 else 1)
        at = mix(p, centre, 0.43 + j * 0.26)
        middle = at + r * (side * rng.uniform(0.76, 1.73) + Y * 1.64 + axis * 0.69)
        tip = middle + r * axis * rng.uniform(0.71, 2.7) + Y * r * 0.87
        m.pipe([at, middle, tip], [r * 0.52, r * 0.36, r * 0.19], 'a08460', n=5)
    if winter:
        m.pipe(
            [p + r * Y, centre + r * Y * 0.95, q + r * Y * 0.49],
            [r * 0.57, r * 0.69, r * 0.32],
            'e4edf3',
            n=6,
        )
    for end, direction, size in ((p, p - centre, r * 0.82), (q, q - centre, r * 0.39)):
        m.cylinder(end, end + unit(direction) * 0.011, size, 'd9b480', n=8)


def root_bank(m, land):
    rng = Random(107)
    base = land.point(-0.94, -0.53, -0.056)
    tip = base + V(-0.31, 0.83, -0.08)
    mid = base + V(-0.15, 0.37, 0.06)
    m.pipe([base - 0.17 * Y, mid, tip], [0.41, 0.32, 0.262], '594132', n=12, smooth=False)
    for i in range(11):
        r = radial(i * tau / 11)
        x, z = (base + r * rng.uniform(0.72, 1.17))[[0, 2]]
        end = land.point(max(-1.83, x), max(-1.84, z), -0.047)
        first = mid + 0.17 * r + Y * rng.uniform(-0.23, 0.39)
        elbow = mix(base, end, 0.51) + Y * 0.25
        crook = mix(base, end, 0.82) + Y * rng.uniform(0.02, 0.17)
        raw = [first, base + 0.31 * r + 0.22 * Y, elbow, crook, end]
        c = rng.choice(['51382c', '735338', '604432', '805a38'])
        m.pipe(raw, [0.068, 0.148, 0.123, 0.076, 0.037], c, n=6)
        spur = V(0.18, 0, 0.14) * (-1 if i % 2 else 1)
        point = end + spur
        if max(abs(point[0]), abs(point[2])) < 1.93:
            m.pipe(
                [elbow, crook + spur * 0.81, land.point(point[0], point[2], -0.024)],
                [0.065, 0.046, 0.012],
                '76503d',
                n=6,
            )
        if land.winter and i % 2:
            m.pipe(
                [raw[1] + Y * 0.121, elbow + Y * 0.116, crook + Y * 0.062],
                [0.064, 0.084, 0.035],
                'ecf2ef',
                n=6,
            )
    axis = unit(tip - mid)
    m.lathe(tip, [(0.271, -0.041), (0.247, 0.011), (0.207, 0.014)], 11, '624328', axis=axis)
    for i, r in enumerate((0.202, 0.18, 0.157, 0.125, 0.103, 0.084, 0.041)):
        col = 'f1f5f5' if land.winter else 'd3a773' if i % 2 == 0 else 'b38054'
        m.cylinder(tip + axis * (0.014 + i * 0.004), tip + axis * (0.018 + i * 0.004), r, col, n=13)
    # Last year's coppice grows from the rim.
    for j in range(4):
        d = radial(j * 1.5 + 0.41)
        a = tip + d * 0.18
        b = a + d * 0.19 + 0.18 * Y
        q = b + d * 0.09 + 0.26 * Y
        m.pipe([a - axis * 0.042, b, q], [0.035, 0.019, 0.006], '7f5837', n=5)
        if not land.winter:
            for k in range(11):
                u = radial(k * 2.4 + j)
                v = V(-u[2], 0, u[0])
                p = mix(b, q, k / 11)
                bl = p + u * 0.089 + 0.076 * Y
                m.face(
                    [p, bl + 0.045 * v, p + u * 0.191 + 0.061 * Y, bl - 0.045 * v],
                    ['46652a', '86a33d', 'c4ce4c', 'a3bf46'],
                    Y,
                )
                m.face([p, bl - 0.045 * v, p + u * 0.191 + 0.061 * Y, bl + 0.045 * v], '699137', -Y)


def reeds(m, land):
    rng = Random(711)
    for x, z in [(-1.34, 0.09), (-0.96, -0.29), (0.68, 0.16), (1.21, 0.06), (0.47, -0.62)]:
        for i in range(13):
            a = x + rng.uniform(-0.33, 0.34)
            b = z + rng.uniform(-0.29, 0.24)
            p = land.point(a, b, -0.031)
            h = rng.uniform(0.31, 0.83)
            d = radial(i * 2.41)
            tip = p + h * (d * 0.23 + Y)
            c = '9e7845' if land.winter else rng.choice(['5e802e', '779744', '91a739'])
            if i % 3 == 0:
                q = mix(p, tip, 0.73)
                m.cylinder(p, tip, 0.011, c, n=5, caps=False)
                m.lathe(
                    q,
                    [(0.008, 0), (0.033, 0.032), (0.031, h * 0.23), (0.008, h * 0.26)],
                    6,
                    '85512e',
                    axis=unit(tip - p),
                )
                if land.winter:
                    m.cylinder(tip - 0.069 * Y, tip, 0.024, 'f7faff', 5)
            if i % 3 == 1 and land.winter:
                continue
            for j in range(3):
                side = radial(i * 2.41 + 1.68 * j)
                a = p + side * 0.046 - h * 0.03 * Y
                head = a + h * (side * 0.57 + Y * (0.93 - 0.2 * j))
                mid = mix(a, head, 0.52) + h * 0.148 * Y
                v = 0.034 * V(-side[2], 0, side[0])
                m.face(
                    [a, mid + v, head, mid - v], [tint(c, 0.46), c, tint(c, 1.39), tint(c, 0.92)], side
                )
                m.face([a, mid - v, head, mid + v], tint(c, 0.79), -side)


def features(m, land):
    key = land.kind
    if key == 'willow-roots':
        root_bank(m, land)
    if key == 'mudflats':
        reeds(m, land)
    if key in ('shell-beach', 'shingle-bank', 'lake-sandbar'):
        x, z, x2, z2, r = {
            'shell-beach': (-1.46, -1.08, -0.44, -0.89, 0.076),
            'shingle-bank': (0.56, -0.39, 1.53, -0.65, 0.089),
            'lake-sandbar': (-0.58, 0.023, 0.35, 0.229, 0.057),
        }[key]
        p = land.point(x, z, 0.29 * r)
        q = land.point(x2, z2, 0.32 * r)
        driftwood(m, p, q, r, land.seed, land.winter)
    shapes = {
        'shore-point': [
            (-1.31, -0.77, 0.92, 0.87, 0.83),
            (-0.81, -0.81, 0.77, 1.31, 0.83),
            (-0.38, -0.94, 0.72, 0.73, 0.77),
            (-0.69, -0.19, 0.91, 0.64, 0.72),
            (-0.21, -0.5, 0.75, 0.43, 0.75),
            (0.16, -0.83, 0.54, 0.27, 0.45),
            (-0.78, 0.27, 0.45, 0.24, 0.51),
        ],
        'lake-skerry': [
            (-0.67, -0.18, 0.72, 0.81, 0.77),
            (-0.19, -0.28, 1.07, 1.43, 0.93),
            (0.54, -0.17, 0.77, 1.1, 0.75),
            (0.36, 0.19, 0.6, 0.53, 0.77),
            (-1.23, 0.26, 0.64, 0.37, 0.62),
            (-0.69, 0.19, 0.49, 0.43, 0.54),
            (0.99, -0.21, 0.69, 0.39, 0.62),
            (1.22, 0.31, 0.53, 0.23, 0.48),
        ],
        'brook-mouth': [
            (-1.08, -0.54, 0.46, 0.27, 0.57),
            (-1.13, -0.24, 0.41, 0.18, 0.43),
            (1.27, -0.72, 0.73, 0.51, 0.54),
            (1.49, -0.48, 0.44, 0.26, 0.43),
        ],
        'rock-pools': [
            (-1.14, -0.49, 1.11, 0.69, 1.04),
            (-0.74, -0.52, 0.79, 0.88, 0.86),
            (-0.59, 0.02, 0.83, 0.31, 0.62),
            (-0.12, 0.42, 0.97, 0.21, 0.41),
            (1.34, -0.27, 0.54, 0.39, 0.91),
            (1.11, 0.15, 0.94, 0.23, 0.62),
            (0.49, 0.42, 0.77, 0.13, 0.54),
            (-1.47, 0.16, 0.84, 0.43, 0.73),
        ],
    }
    for j, (x, z, w, h, d) in enumerate(shapes.get(key, [])):
        y = -0.229
        outcrop(
            m,
            V(x, y, z),
            (w, h - y, d),
            land.seed + j,
            'slate' if key == 'lake-skerry' else 'gneiss',
            'slab' if key == 'rock-pools' else 'fin' if h > 0.8 else 'block',
            wet=z > 0 and not land.winter,
            snow=land.winter,
            slope=0.14 * sin(j + 1.6),
        )
    clusters = {
        'landing-beach': [(-1.23, -1.16, 0.48), (1.31, -1.29, 0.41)],
        'shell-beach': [(1.12, -1.32, 0.47), (-1.33, -1.45, 0.36)],
        'brook-mouth': [(-1.26, -1.23, 0.48), (1.51, -1.21, 0.32)],
        'shore-point': [(-1.24, -1.33, 0.36)],
        'lake-sandbar': [(0.47, 0.12, 0.33)],
        'mudflats': [(-0.94, -0.67, 0.62), (1.26, -0.39, 0.44)],
        'shore-cove': [(-0.86, -1.19, 0.61), (0.24, -1.16, 0.31), (-1.28, 0.042, 0.46)],
        'willow-roots': [(0.71, -0.62, 0.71), (-0.73, -0.81, 0.55)],
        'rock-pools': [(-1.24, -1.36, 0.38), (0.63, -1.36, 0.71)],
        'shingle-bank': [(-0.83, -0.82, 0.71), (1.26, -0.89, 0.61), (-1.49, -0.59, 0.42)],
    }
    tussocks(m, land, clusters.get(key, []), land.seed + 17, count=9)
    rng = Random(land.seed * 11)
    for j in range(644 if key == 'shingle-bank' else 312):
        x, z = rng.uniform(-1.8, 1.8), rng.uniform(-1.8, 1.8)
        s = land.water(x, z)
        if not -0.19 < s < (0.62 if key == 'shingle-bank' else 0.18):
            continue
        if key in SAND and j % 2 == 0 and s > 0.031 and not land.winter:
            scallop(m, land.point(x, z, 0.004), rng.uniform(0.05, 0.113), rng.random() * tau)
            continue
        if key in SAND and j % 3:
            continue
        small = key in SAND or key == 'mudflats'
        r = rng.uniform(0.018, 0.069 if small else 0.153)
        y = land.surface(x, z) - 0.16 * r
        cobble(
            m, V(x, y, z), r, 0.83 * r, r * rng.uniform(0.32, 0.83), rng, GRAVEL if s > 0.027 else DARK, 5
        )


def beach(key, seed, state):
    land = Shore(key, seed, state)
    m = land.mesh()
    features(m, land)
    glints(m, land)
    return m


def make(add):
    for i, (key, name, text, tags) in enumerate(
        [
            (
                'shell-beach',
                'Shell beach',
                'A scalloped beach with a log above the tide line.',
                'sand coast tideline driftwood shells',
            ),
            (
                'shingle-bank',
                'Shingle spit',
                'A low gravel tongue projects into the water.',
                'gravel shingle rock spit',
            ),
            (
                'mudflats',
                'Rush marsh',
                'Brown rush heads above a soft, muddy inlet.',
                'wetland rush cattail reed mud marsh',
            ),
            (
                'willow-roots',
                'Undercut willow bank',
                'A cut willow sends new shoots above a tangle of exposed roots.',
                'root stump willow tree eroded riverbank',
            ),
            (
                'rock-pools',
                'Low tide pools',
                'A rocky shelf encloses a pool beside the lake.',
                'rockpool tide marine stone',
            ),
            (
                'landing-beach',
                'Beach landing',
                'An earth trail comes down from −Z to the sand.',
                'trail end landing path',
            ),
            (
                'brook-mouth',
                'Brook mouth',
                'The narrow brook enters from −Z and opens onto the lake.',
                'brook stream river estuary delta',
            ),
            (
                'shore-point',
                'Rocky point',
                'Outside corner. Land at −X, −Z. Open water on the two positive edges.',
                'headland point cliff corner',
            ),
            (
                'shore-cove',
                'Sandy cove',
                'Inside corner. Water at +X, +Z. Grass on the two negative edges.',
                'bay cove sand corner',
            ),
            (
                'lake-sandbar',
                'Driftwood sandbar',
                'A sandbar in open water. All four edges meet lake water.',
                'driftwood island shoal sand',
            ),
            (
                'lake-skerry',
                'Lake skerry',
                'A rock islet in open water. All four edges meet lake water.',
                'island islet reef rocks',
            ),
        ]
    ):
        note = text + ' 4 m square, origin at bank level.'
        if i < 7:
            note += ' Open water on +Z. Both X edges are half wet.'
        register(
            add,
            'Shorelines',
            key,
            name,
            'shore lake beach water edge riverbank coast bank tile ' + tags,
            note,
            lambda s, k=key, n=i: beach(k, 172 + n, s),
            (23, 35) if i < 7 else (37, 38),
            [
                ('flow', 'Open water', 'Small wavelets catch the light.'),
                ('ice', 'Frozen', 'Still ice with a network of fine fractures.'),
            ],
        )

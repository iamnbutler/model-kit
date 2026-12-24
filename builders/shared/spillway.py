"""Sheets of falling water. Each sheet has a continuous curved edge, a darker
back and sides, ripples at the foot and its own ballistic spray. One cycle of
the moving flecks is a second for a 4 m drop and half a second for 1 m.
"""

import itertools
from dataclasses import dataclass
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import V, X, Y, Z, blend, tint, unit
from wildground import WATER
from wildleaf import radial


@dataclass(frozen=True)
class Drop:
    x: float
    z: float
    upper: float
    lower: float
    width: float
    throw: float
    seed: int

    @property
    def h(self):
        return self.upper - self.lower

    def line(self, u, t):
        # u in −1..1. A little contraction as the water clears the lip.
        x = self.x + 0.5 * self.width * u * (1 - 0.087 * sin(t * pi)) + 0.024 * t
        lip = (
            0.04 * sin(u * 8.6 + self.seed)
            + 0.027 * cos(u * 14.9 + self.seed)
            + 0.019 * sin(u * 42 + 1.8)
        )
        z = self.z + self.throw * t + lip * min(t * 7, 1) - 0.067 * u * u
        y = self.upper + WATER - self.h * t * t + 0.024 * sin(4.3 * abs(u)) * (1 - t)
        return V(x, y, z)

    def veil(self, m, winter, far):
        rng = Random(self.seed + 123)
        ts = (-0.098, 0.044, 0.109, 0.185, 0.31, 0.54, 0.77, 0.94, 1.024)
        if winter:
            colours = [
                '7ea8c2',
                'deeffc',
                'eeffff',
                'd5edf2',
                '9bc6df',
                '80a8c8',
                'aacee2',
                'd6efef',
                'afcfdb',
            ]
        else:
            colours = [
                '348fa1',
                '97efec',
                'edfffe',
                '91e6e8',
                '359bad',
                '155873',
                '217c94',
                '89e0e4',
                'e6fffe',
            ]
        sections = max(8, round(self.width * (7 if far else 17)))
        prev = None
        for i in range(sections + 1):
            u = 2 * i / sections - 1
            face = rng.uniform(0.72, 1.13)
            r = rng.random()
            sheen = 0.89 + 0.14 * cos(u * 23.5 + 1.21)
            row = []
            for j, t in enumerate(ts):
                p = self.line(u, t)
                if t < 0:
                    p[1] -= 0.032
                elif j == 1:
                    p[1] += 0.035
                if winter and 2 <= j < 8:
                    p[2] += 0.087 * (0.35 + r) * sin(t * pi)
                    p[1] -= r * 0.13 * self.h * sin(t * pi)
                strength = 1 if j in (1, 2, 8) else face * sheen + 0.081 * sin(2.2 * i + j * 1.4)
                if r < 0.16 and 2 <= j < 7:
                    c = blend(colours[j], 'c0f4fb', 0.63 if j in (2, 3, 4) else 0.29)
                else:
                    c = colours[j]
                row.append((p, tint(c, strength)))
            if prev:
                for j in range(len(ts) - 1):
                    pairs = (prev[j], row[j], row[j + 1], prev[j + 1])
                    ps, cs = zip(*pairs)
                    m.face(ps, cs, Y * 0.54 + Z, smooth='waterfall')
            if i in (0, sections):
                for (a, c), (b, d) in itertools.pairwise(row):
                    tail = V(b[0], b[1], self.z - 0.27)
                    end = V(a[0], a[1], self.z - 0.27)
                    m.face([a, b, tail, end], [c, d, tint(d, 0.51), tint(c, 0.55)], X * u)
            prev = row
        if far:
            return
        # A tapered glittering line runs out of the crest. This follows the
        # arc of the water, with gaps where it has fallen into shadow.
        for k in range(round(16 * self.width)):
            u = rng.uniform(-0.981, 0.981)
            a, b = rng.uniform(0.119, 0.29), rng.uniform(0.35, 0.85)
            w = rng.uniform(0.003, 0.023)
            if winter:
                p = self.line(u, a) + 0.052 * Z
                r = rng.uniform(0.031, 0.113)
                h = self.h * rng.uniform(0.15, 0.81)
                middle = p - Y * h * 0.36 + Z * 0.072
                tip = p - Y * h + Z * rng.uniform(0.18, 0.44) * self.throw
                m.pipe(
                    [p, middle, tip],
                    [r, r * 0.79, 0.004],
                    ['eeffff', 'a0c4db', 'ecffff'],
                    n=5,
                    smooth=False,
                )
                continue
            if k % 4 == 0:
                a, b = 0.66, rng.uniform(0.83, 1.012)
            c = rng.choice(['f0ffff', 'bbf6f5', '70e2ec', '4eb8ce', '55b3c3'])
            strip = []
            for t, r in zip(np.linspace(a, b, 5), (0.18, 0.84, 1, 0.43, 0.07)):
                p = self.line(u, t) + Z * 0.032 + 0.014 * Y
                strip.append([p - X * r * w, p + X * r * w])
            for j, (start, end) in enumerate(itertools.pairwise(strip)):
                hue = tint(c, 1 - 0.098 * j + rng.random() * 0.17)
                m.face([*start, *end[::-1]], hue, Z + 0.19 * Y)

    def froth(self, m, winter, far):
        rng = Random(self.seed + 395)
        h = self.h**0.36
        for _ in range(round(self.width * (5 if far else 17))):
            u = rng.uniform(-1, 1)
            p = self.line(u, 1) + Z * rng.uniform(0.04, 0.19) * h
            r = rng.uniform(0.049, 0.181) * h
            # Irregular low fans of lather. The bases disappear in the water.
            n = 5 if far else 7
            ring = [
                radial((i + rng.uniform(-0.16, 0.16)) * tau / n) * r * rng.uniform(0.79, 1.31)
                for i in range(n)
            ]
            peak = p + Y * r * rng.uniform(0.47, 0.81) + Z * r * rng.uniform(-0.36, 0.44)
            mid = [p + v * 0.83 + Y * r * rng.uniform(0.21, 0.59) for v in ring]
            crest = 'fbffff' if not winter else 'e4f4ff'
            c = rng.choice(['ccedf3', 'e0ffff', 'e0f7fa', 'b9e6ef'])
            base = '5dabb9' if not winter else '86b1cf'
            for i, d in enumerate(ring):
                a, b = mid[i - 1], mid[i]
                m.face([a, b, peak], [c, c, crest], Y, smooth='lather')
                m.face(
                    [a, b, p + d - Y * 0.028, p + ring[i - 1] - Y * 0.028],
                    [c, c, base, base],
                    d + ring[i - 1],
                    smooth='lather',
                )
        if far or winter:
            return
        for _ in range(round(18 * self.width)):
            u = rng.uniform(-0.92, 0.92)
            p = self.line(u, 1) + Y * 0.014 + Z * rng.uniform(0.16, 0.46) * h
            r = rng.uniform(0.045, 0.24) * h
            w = rng.uniform(0.013, 0.062)
            c = rng.choice(['97e4e6', 'cdfdfa', 'ffffff', '77e0e4'])
            m.face([p - X * r, p + Z * w, p + X * r, p - Z * w], [tint(c, 0.79), c, tint(c, 0.82), c], Y)

    def spray(self, m, index, far):
        # Each tongue describes a parabola. Tuck the tail inside the
        # curtain beside the foam and return it behind the waterfall.
        rng = Random(self.seed + 751)
        laps = 4 if self.h > 2 else 8
        # Release spray from small sections of the lip at different times.
        # One wide group would leave a row of dots across the whole fall.
        groups = 3 if far else max(5, round(4.6 * self.width))
        for j in range(groups):
            phase = round(20 * (0.618 * j + 0.34 * index)) % 20

            def position(k):
                u = k % 20
                if u < 17:
                    t = 0.12 + 0.89 * u / 17
                    return V(0.024 * t, -self.h * t * t, self.throw * t)
                if u == 17:
                    return V(0.024, -self.h * 0.949, self.throw * 0.76)
                if u == 18:
                    return V(0, -self.h * 0.949, -0.27)
                return V(0, -0.083, -0.142)

            origin = position(phase)
            keys = [(4 * i / (20 * laps), *(position(i + phase) - origin)) for i in range(20 * laps + 1)]
            m.slide(len(m.faces), f'Spray {index + 1} · {j + 1}', origin, keys)
            # A long stroke and short drops break off in a narrow trail.
            # Keep the high end tucked into the curved lip at launch.
            scale = self.h**0.52
            core = self.width * ((j + rng.uniform(0.31, 0.69)) / groups - 0.5)
            lip = self.line(2 * core / self.width, 0.5)[2] - self.z - 0.5 * self.throw
            depth = lip + rng.uniform(0.039, 0.091)
            for i in range(2 if far else 6):
                x = core + (rng.uniform(-0.037, 0.037) if i else 0)
                fall = rng.uniform(0.008, 0.151) if i else 0.068
                length = rng.uniform(0.006, 0.026) if i else rng.uniform(0.038, 0.067)
                w = X * (rng.uniform(0.003, 0.009) if i else rng.uniform(0.009, 0.016))
                z = depth + 0.49 * fall + rng.uniform(-0.014, 0.014)
                p = V(self.x + x, self.upper + WATER - fall * scale, self.z + z) + origin
                c = rng.choice(['c9f9ff', 'edffff', 'a1edef', '59bfd5'])
                axis = unit(-Y + 0.44 / scale * Z) * length * scale
                m.face([p - axis, p + w, p + axis, p - w], [tint(c, 0.61), c, tint(c, 0.85), c], Z)

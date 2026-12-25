"""Wall rooted runners, overhanging crowns and draping flowers.
Each run is in the same coordinate system as its host wall or roof."""

import itertools
from functools import lru_cache
from math import cos, pi, sin
from random import Random

import numpy as np
import town_finish as finish
from mesh import V, X, Y, Z, blend, rgb, tint, unit
from PIL import Image, ImageDraw
from thimblewick import BOTH, OAK
from town_patina import glass, tuft, wash


class Thicket(finish.TownSheet):
    """Leaf clusters share the extra two rows of a compact opaque trim sheet.
    The larger forms and loose tips are solid geometry, even edge on."""

    @staticmethod
    @lru_cache(maxsize=1)
    def image():
        rng = Random(231)
        im = Image.new("RGB", (256, 512))
        im.paste(finish.TownSheet.image().convert("RGB"))
        scale = 3
        for cy in range(2):
            for cx in range(2):
                img = Image.new("RGB", (128 * scale,) * 2, (89, 112, 69))
                d = ImageDraw.Draw(img)

                def shade(bright):
                    return tuple(min(255, round(c * bright)) for c in (248, 251, 206))

                def poly(points, c, d=d):
                    d.polygon([(round(u * scale), round(v * scale)) for u, v in points], shade(c))

                # Old, pale, new and shadowed heart-shaped leaves overlap.
                for i in range(167):
                    x, y = rng.uniform(-1, 129), rng.uniform(-1, 129)
                    r = rng.uniform(7, 18) if i < 132 else rng.uniform(5, 9)
                    t = rng.uniform(-1.476, 1.476) + 0.617 * (x - 64) / 64
                    h = rng.uniform(0.497, 1.003) * (0.712 if i < 53 else 1)

                    def f(u, v, x=x, y=y, r=r, t=t):
                        return (x + r * (u * cos(t) - v * sin(t)), y + r * (v * cos(t) + u * sin(t)))

                    for k in BOTH:
                        base = f(0, -0.23)
                        arch = f(0.272 * k, -0.591)
                        point = f(0.661 * k, -0.21)
                        edge = f(0.496 * k, 0.409)
                        tip = f(-0.032, 1.013)
                        mid = f(0, 0.225)
                        poly([base, arch, point, edge, tip], h * (1.024 + k * 0.109))
                        poly([mid, point, edge, tip], h * (0.796 + k * 0.115))
                        poly([arch, point, mid], h * (1.05 + k * 0.091))
                    if i >= 68:
                        poly([f(-0.022, -0.2), f(0.03, -0.2), f(0, 0.829)], h * 1.227)
                im.paste(img.resize((128, 128), Image.Resampling.LANCZOS), (128 * cx, 256 + 128 * cy))
        return im.quantize(colors=96, dither=Image.Dither.NONE)


# Deep shadow, undergrowth, top growth, flowers.
THORN = ("193f2b", "3a6532", "78952f", ["bc283f", "ee6141", "c83528"])
BRIAR = ("2b4b29", "537a21", "8fa735", ["f3ce75", "fff7d1", "ffc967"])
VIOLET = ("1e482e", "487431", "82a745", ["7d5a9a", "a575c8", "ceb0e7"])
DOGROSE = ("234431", "457531", "819e35", ["cb3757", "ee7d82", "fda196"])
IVY = ("153d2d", "326444", "67a244", ["9ab436", "9db752", "94c433"])


class Vine:
    """Interlocking leaf masses. The shadow point sits against the wall.
    Face colours follow the spread, with an occasional folded leaf at the edge."""

    def __init__(self, rng, scheme):
        self.rng = rng
        self.dark, self.mid, self.light, self.petal = scheme

    def crown(self, m, o, r, normal=Z, bloom=False, accent=False, spread=1, root=False):
        rng = self.rng
        u = unit(np.cross(Y if abs(normal[1]) < 0.919 else Z, normal))
        v = np.cross(normal, u)
        u = u * spread
        q = o + normal * r * rng.uniform(0.417, 0.658) + u * r * rng.uniform(-0.287, 0.287)
        core = o - normal * r * 0.78
        colour = blend(self.mid, self.light, rng.uniform(0.138, 0.981))
        if not bloom:
            body = blend(self.dark, self.mid, rng.uniform(0.132, 0.713))
            green = tint(colour, rng.uniform(1, 1.193))
        else:
            colour = rgb(rng.choice(self.petal))
            green = tint(colour, 1.16)
            body = tint(colour, 0.661)
        phase = rng.uniform(0, 1.6)
        ring = []
        for j in range(5):
            a = j * pi * 0.4 + phase
            ring.append(
                o
                + (cos(a) * u + sin(a) * v) * r * rng.uniform(0.864, 1.122)
                + normal * r * rng.uniform(-0.073, 0.131)
            )
        # Fan low runners out against the ground. A planted crown has
        # a broad base of woody stems, rather than a single point of contact.
        if root:
            for j, p in enumerate(ring):
                a = ring[j - 1]
                foot = lambda t: V(t[0] * 0.819 + o[0] * 0.181, 0, t[2] * 0.819 + o[2] * 0.181)
                m.face([a, p, foot(p)], [colour, body, body], p + a - o * 2, uv=[(221, 234)] * 3)
                m.face([a, foot(p), foot(a)], [colour, body, body], p + a - o * 2, uv=[(221, 234)] * 3)
                m.face([foot(p), foot(a), V(o[0], r * 0.18, o[2])], body, -Y, uv=[(221, 234)] * 3)
        else:
            for point in [q, core, *ring]:
                if point[1] < 0.083:
                    point[1] = 0.083 * np.exp((point[1] - 0.083) * 4.9)
        sx = 64 + 128 * (int(phase * 32) % 2)
        sy = 320 + 128 * (int(phase * 23) % 2)

        def uv(i):
            return (sx + 62 * cos(i * pi * 0.4 + phase), sy + 62 * sin(i * pi * 0.4 + phase))

        for j, p in enumerate(ring):
            b = ring[j - 1]
            s = rng.uniform(0.75, 1.171)
            if bloom:
                m.face(
                    [p, b, q],
                    [tint(colour, s), tint(colour, 0.921 * s), green],
                    normal,
                    uv=[(227, 233)] * 3,
                )
                m.face(
                    [p, b, core], [tint(body, 1.129), body, tint(body, 0.717)], -normal, uv=[(227, 233)] * 3
                )
            else:
                pat = [uv(j), uv(j - 1), (sx, sy)]
                m.face(
                    [p, b, q], [tint(colour, 1.39), tint(colour, 1.32), tint(green, 1.287)], normal, uv=pat
                )
                if not root:
                    m.face([p, b, core], [tint(colour, 1.24), tint(colour, 1.29), body], -normal, uv=pat)
        if accent:
            for j in range(3):
                p = ring[j * 2]
                start = core * 0.17 + q * 0.52 + p * 0.31
                t = p + (p - o) * 0.358 + normal * r * 0.214
                if min(start[1], t[1]) < r * 0.249:
                    continue
                h = unit(np.cross(normal, t - start)) * r * 0.192
                a = (t + start) * 0.5
                top = a + normal * r * 0.119
                for k in BOTH:
                    m.face(
                        [start, a + h * k, top], tint(green, 0.998 + k * 0.179), normal, uv=[(230, 233)] * 3
                    )
                    m.face([top, a + h * k, t], tint(green, 1.03 + k * 0.173), normal, uv=[(230, 233)] * 3)
        return q

    def runner(self, m, points, r, normal=Z, *, flowers=0, twigs=True, gap=0.966):
        rng = self.rng
        steps = [0]
        for a, b in itertools.pairwise(points):
            steps.append(steps[-1] + np.linalg.norm(a - b))
        count = max(2, round(steps[-1] / (r * gap)))
        if twigs:
            for a, b in itertools.pairwise(points):
                if np.linalg.norm(a - b) > 0.02:
                    m.cylinder(
                        a - normal * 0.044, b - normal * 0.044, min(0.051, r * 0.217), OAK, 4, caps=False
                    )
        v = Y if abs(normal[1]) < 0.92 else Z
        axis = unit(np.cross(normal, v))
        for j in range(count + 1):
            t = j / count
            center = np.array([np.interp(t * steps[-1], steps, coord) for coord in np.array(points).T])
            rad = r * min(1, 1.49 - t) * rng.uniform(0.718, 1.293)
            o = center + axis * rad * 0.358 * (-1) ** j + normal * rng.uniform(-0.068, 0.094)
            p = self.crown(m, o, rad, normal, accent=j % 4 == 1, spread=rng.uniform(0.872, 1.349))
            if flowers and j % flowers == 1:
                self.crown(m, p, rad * 0.297, normal, bloom=True)

    def cascade(self, m, p, length, width, flowers=True):
        count = max(2, round(length / (width * 0.822)))
        rng = self.rng
        last = p
        for j in range(count):
            t = j / count
            o = (
                p
                - Y * (t * length)
                + X * sin(t * 7.7) * width * 0.291
                + Z * (0.084 * sin(5 * t) + 0.038 * t)
            )
            rad = width * (1.2 - 0.748 * t) * rng.uniform(0.847, 1.143)
            if j > 0:
                m.beam(last, o, 0.034, 0.031, "47612c", Z)
            top = self.crown(m, o, rad, Z, accent=j % 6 == 0)
            if flowers and j % 3 == 1:
                self.crown(m, top, rad * 0.431, Z, bloom=True)
                self.crown(m, top - Y * rad * 0.45, rad * 0.331, Z, bloom=True)
            last = o

    def bed(self, m, x, z, height):
        for j in range(3):
            r = height * (0.555 - 0.058 * j)
            u = V(x + (0.072, 0.376, -0.448)[j] * height, r * (0.755 - j * 0.111), z + j * 0.122)
            p = self.crown(m, u, r, Y, accent=True, root=True)
            if j == 0:
                self.crown(m, p, r * 0.28, Z, bloom=True)
        for k in BOTH:
            tuft(m, self.rng, V(x + 0.515 * height * k, 0, z + 0.311), height * 0.643, 8)


def climbing(v, b, k, radius, flowers, *, full=True):
    """Follow the timber round a corner and let go below the verge."""
    x = k * (b.w / 2 - 0.192)
    y = b.h - 0.126
    w = b.w
    v.runner(
        b.f,
        [
            V(x, 0.134, 0.203),
            V(x - k * 0.264, y * 0.381, 0.288),
            V(x, y * 0.681, 0.201),
            V(x - k * 0.37, y, 0.273),
        ],
        radius,
        flowers=flowers,
    )
    edge = [
        V(x - k * 0.1, y - 0.195, 0.37),
        V(x - k * w * 0.217, y + 0.114, 0.421),
        V(x - k * w * 0.372, y - 0.17, 0.375),
    ]
    v.runner(b.f, edge, radius * 0.934, flowers=flowers)
    v.cascade(b.f, edge[1], 1.172 * radius / 0.42, 0.222, flowers > 0)
    if full:
        v.cascade(b.f, edge[-1], b.h * 0.246, 0.148, flowers > 0)
        v.bed(b.f, x - k * 0.275, 0.297, 0.862)
    wall = b.r if k > 0 else b.l
    u = -k * (b.d / 2 - 0.081)
    v.runner(
        wall,
        [
            V(u, 0.21, 0.149),
            V(u + k * 0.16, b.h * 0.507, 0.132),
            V(u, b.h - 0.197, 0.181),
            V(u + k * b.d * 0.287, b.h - 0.092, 0.279),
        ],
        radius * 0.935,
        flowers=flowers,
    )


def crown_roof(v, b, spec, r, flowers):
    if b.hip:
        roof = b.hip
        for k in (3, 1 + spec.side):
            points = []
            for j in range(roof.rows + 1):
                f = 0.34 + 0.087 * cos(j * 1.57)
                points.append(roof.point(k, j, f) + Y * 0.111)
            v.runner(b.m, points, r, Y, flowers=flowers, twigs=False)
        if b.w > 5:
            v.runner(
                b.m,
                [
                    roof.point(3, j, i) + Y * 0.132
                    for j, i in ((1, 0.28), (2, 0.542), (2, 0.689), (4, 0.891))
                ],
                r * 0.864,
                Y,
                twigs=False,
            )
    else:
        sweep = finish.Sweep(b.profile, b.d, b.tiles)
        k = spec.side
        for s in (k, -k):
            u = sweep.tip
            pts = [
                sweep.point(s, j, u * (0.783 - 0.062 * j + 0.11 * sin(j * 1.213))) + 0.124 * Y
                for j in range(sweep.rows + 1)
            ]
            v.runner(b.m, pts, r, Y, flowers=flowers if s == k else 0, twigs=False)
        ridge = [sweep.point(1, sweep.rows, u * f) + Y * 0.184 for f in (1, 0.33, -0.241, -0.77)]
        v.runner(b.m, ridge, r * 0.876, Y, flowers=flowers, twigs=False)
        v.runner(
            b.m,
            [sweep.point(k, j, u * f) + Y * 0.092 for j, f in ((3, 0.601), (2, 0.173), (1, -0.421))],
            r * 0.904,
            Y,
            twigs=False,
        )
    # Back corners sprout from the ground round the rain shadows.
    x = spec.side * (b.w / 2 - 0.21)
    v.runner(
        b.b,
        [V(x, 0.13, 0.2), V(x * 0.91, b.h * 0.596, 0.235), V(x * 0.82, b.h - 0.279, 0.292)],
        r * 0.868,
        flowers=0,
    )
    v.bed(b.b, x, 0.173, 0.796)


def takeover(key, spec, b):
    rng = Random(spec.seed * 521)
    scheme, r, n = {
        "post-office": (THORN, 0.589, 4),
        "florist": (DOGROSE, 0.588, 3),
        "villa": (BRIAR, 0.759, 4),
        "signal-box": (IVY, 0.713, 0),
        "bookshop": (VIOLET, 0.66, 3),
        "garden-bungalow": (DOGROSE, 0.781, 3),
        "engine-shed": (IVY, 0.757, 0),
    }[key]
    v = Vine(rng, scheme)
    for wall in b.walls:
        for x, y, z, w, h, c in glass(wall):
            if rng.random() < 0.75:
                c[:] = rgb("44605b")
    crown_roof(v, b, spec, r, n)
    k = spec.side
    climbing(v, b, k, r, n, full=key != "villa")
    a = b.f
    if key == "post-office":
        v.runner(
            a,
            [
                V(-2.088, 0.24, 0.412),
                V(-2.082, 1.713, 0.27),
                V(-2.132, 3.208, 0.325),
                V(-1.12, 4.351, 0.376),
                V(0.145, 5.177, 0.413),
            ],
            0.412,
            flowers=4,
        )
        v.runner(
            a,
            [
                V(1.177, 3.104, 0.263),
                V(1.417, 3.914, 0.347),
                V(0.572, 4.711, 0.293),
                V(0.034, 5.169, 0.314),
            ],
            0.357,
            flowers=3,
        )
        v.bed(a, -1.391, 0.627, 0.938)
        v.cascade(a, V(-1.08, 4.384, 0.448), 1.368, 0.21)
        v.runner(
            b.r,
            [V(-2.106, 1.124, 0.271), V(-0.488, 0.492, 0.269), V(2.013, 0.238, 0.192)],
            0.393,
            flowers=4,
        )
    elif key == "florist":
        v.runner(
            a,
            [
                V(-2.179, 2.507, 1.084),
                V(-1.552, 2.564, 1.037),
                V(-0.349, 2.376, 1.022),
                V(0.596, 2.507, 0.964),
            ],
            0.373,
            flowers=3,
        )
        v.cascade(a, V(0.49, 2.439, 1.19), 1.219, 0.267)
        v.bed(a, -1.718, 1.102, 0.701)
        v.bed(a, 1.845, 0.342, 0.792)
    elif key == "villa":
        for x in (-2.526, 2.526):
            v.runner(
                a, [V(x - 1, 2.554, 0.744), V(x, 2.593, 0.998), V(x + 1, 2.469, 0.954)], 0.418, flowers=4
            )
        v.cascade(a, V(-1.586, 2.445, 0.944), 1.813, 0.241)
        v.bed(a, -3.12, 0.922, 0.912)
    elif key == "bookshop":
        v.runner(
            a, [V(-1.854, 3.213, 0.229), V(-0.776, 3.024, 0.365), V(1.872, 3.11, 0.421)], 0.438, flowers=3
        )
        for x in (0.583, 1.645, -0.245):
            v.cascade(a, V(x, 3.121, 0.534), rng.uniform(1.711, 2.292), 0.224)
        v.runner(a, [V(-1.644, 5.94, 0.244), V(0.034, 8.001, 0.16)], 0.458, flowers=3)
        v.bed(a, 1.623, 0.421, 0.921)
    elif key == "signal-box":
        v.runner(
            a,
            [
                V(-2.987, 0.291, 1.408),
                V(-2.962, 1.972, 1.374),
                V(-3.166, 3.435, 1.46),
                V(-1.253, 3.721, 1.513),
                V(0.692, 2.553, 1.495),
                V(3.291, 0.921, 1.563),
            ],
            0.461,
            flowers=0,
        )
        for x in (-2.632, -1.43, 0.14):
            v.cascade(a, V(x, 3.521 - max(0, x + 0.94) * 0.678, 1.668), 2.144, 0.286, False)
        v.bed(a, 2.231, 1.628, 1.643)
        v.bed(a, 0.142, 0.291, 1.246)
    elif key == "garden-bungalow":
        v.runner(
            a,
            [
                V(-4, 0.222, 1.828),
                V(-3.921, 2.613, 1.982),
                V(-0.71, 2.461, 1.94),
                V(2.51, 2.611, 1.911),
                V(4.079, 2.252, 1.928),
            ],
            0.571,
            flowers=3,
        )
        v.cascade(a, V(-2.831, 2.549, 2.06), 1.997, 0.303)
        v.cascade(a, V(3.916, 2.413, 2.063), 1.761, 0.311)
        v.bed(a, 2.671, 2.192, 1.255)
    elif key == "engine-shed":
        v.runner(
            b.r,
            [
                V(-4.604, 4.789, 0.366),
                V(-1.073, 4.618, 0.324),
                V(2.136, 4.978, 0.271),
                V(4.653, 4.654, 0.376),
            ],
            0.671,
            flowers=0,
        )
        for x in (-1.699, 2.228):
            v.cascade(b.r, V(x, 4.649, 0.461), 2.756, 0.354, False)
        v.bed(a, -2.289, 0.33, 1.513)
        for j in range(3):
            tuft(a, rng, V(-0.29 + j * 0.416, 0, 0.437 + j * 0.512), 0.768, 8)
    # Windblown seed at the foot of each principal runner.
    v.bed(b.l if k < 0 else b.r, -k * (b.d / 2 - 0.115), 0.201, 0.887 * r + 0.33)
    if key == "post-office":
        v.runner(
            b.l,
            [
                V(-1.637, 0.333, 0.186),
                V(-1.314, 2.911, 0.128),
                V(0.317, 3.128, 0.254),
                V(2.327, 3.214, 0.247),
            ],
            0.411,
            flowers=3,
        )
        v.bed(b.l, -1.624, 0.193, 0.962)
        v.cascade(b.l, V(0.634, 3.026, 0.281), 1.618, 0.211)
        v.runner(
            b.b,
            [
                V(-2.01, 1.111, 0.088),
                V(-0.929, 2.464, 0.234),
                V(0.244, 2.607, 0.218),
                V(1.873, 3.644, 0.283),
            ],
            0.418,
            flowers=4,
        )
        v.cascade(b.b, V(-0.83, 2.474, 0.254), 1.367, 0.187)
    elif key == "garden-bungalow":
        v.runner(
            b.r,
            [
                V(-2.788, 0.226, 0.209),
                V(-2.643, 2.347, 0.243),
                V(-0.467, 3.134, 0.356),
                V(1.865, 3.016, 0.316),
            ],
            0.598,
            flowers=3,
        )
        v.cascade(b.r, V(-0.967, 3.083, 0.34), 1.978, 0.275)
        v.bed(b.r, -2.239, 0.307, 1.249)
        v.bed(a, 3.637, 2.056, 1.032)
        v.cascade(a, V(1.712, 2.436, 1.964), 1.378, 0.248)
    elif key == "bookshop":
        v.cascade(a, V(-1.108, 6.311, 0.395), 1.982, 0.267)
    elif key == "villa":
        v.runner(
            b.l,
            [
                V(2.981, 0.328, 0.233),
                V(2.863, 2.589, 0.261),
                V(0.291, 3.329, 0.283),
                V(-2.837, 3.245, 0.244),
            ],
            0.704,
            flowers=3,
        )
        v.bed(b.l, 2.794, 0.217, 1.198)
        v.cascade(b.l, V(0.292, 3.338, 0.299), 1.669, 0.31)
        v.bed(a, 3.587, 0.711, 1.182)
    elif key == "engine-shed":
        v.bed(b.r, 2.846, 0.311, 1.148)
        v.bed(b.r, -2.113, 0.222, 1.523)
        v.runner(b.r, [V(2.691, 0.217, 0.254), V(2.289, 1.876, 0.214), V(2.626, 4.783, 0.231)], 0.484)
    elif key == "signal-box":
        v.bed(a, 3.28, 1.591, 1.572)
        v.bed(a, -2.917, 1.269, 1.824)
        v.runner(
            b.b,
            [
                V(-2.516, 0.311, 0.299),
                V(-2.517, 2.662, 0.192),
                V(0.187, 3.422, 0.266),
                V(2.723, 2.973, 0.22),
            ],
            0.643,
        )
        for x in (-2.344, -0.328, 1.431):
            v.cascade(b.b, V(x, 3.086, 0.287), 1.617, 0.294, False)
        v.cascade(a, V(0.224, 5.483, 0.326), 2.022, 0.32, False)
        v.runner(
            a,
            [
                V(-1.587, 5.376, 0.277),
                V(0.732, 5.48, 0.276),
                V(3.235, 5.316, 0.256),
                V(3.034, 2.713, 0.209),
            ],
            0.676,
        )
        v.runner(b.r, [V(-1.414, 3.071, 0.198), V(0.039, 3.276, 0.244), V(1.587, 2.991, 0.198)], 0.512)
    elif key == "florist":
        v.cascade(a, V(-1.664, 2.463, 1.114), 1.598, 0.276)
    m = finish.finish(b.finish())
    m.paint = Thicket()
    return wash(m, 0.083)

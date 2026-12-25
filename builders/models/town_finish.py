"""Finishes for the town buildings. Distances are in metres, UVs in sheet pixels."""

from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin
from random import Random

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from mesh import Mesh, V, X, Y, Z, mix, rgb, rot, tint, unit, uvbox
from PIL import Image, ImageDraw
from thimblewick import BOTH, CUT, DARK, IRON, LIME, OAK


def exterior(m):
    """Cull buried faces after assembly. Look for an exit from the centre,
    the corners and edge midpoints, including the view along the wall.
    The buildings have opaque walls and no moving parts.
    """
    faces = m.faces
    tri = np.array([[p[0], p[i], p[i + 1]] for p, *_ in faces for i in range(1, len(p) - 1)])
    scene = EmbreeScene()
    _owner = TriangleMesh(scene, np.ascontiguousarray(tri, dtype="f"))
    n = np.array([f[4] for f in faces])
    u = np.cross(n, np.where(np.abs(n[:, 0:1]) < 0.9, X, Z))
    u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(n, u)
    b = np.array([p.mean(axis=0) for p, *_ in faces])
    # Walls can have every corner covered by posts and the centre behind
    # a porch. Keep large spans and use the full area of the small fittings.
    keep = np.array(
        [
            np.max(np.ptp(p, axis=0)) > 1.75 or np.prod(np.sort(np.ptp(p, axis=0))[-2:]) > 0.42
            for p, *_ in faces
        ]
    )

    def cast(idx, pos, dir):
        hits = scene.run(
            np.ascontiguousarray(pos + dir * 0.000125, dtype="f"), np.ascontiguousarray(dir, dtype="f")
        )
        keep[idx[hits < 0]] = True

    for i in range(5):
        idx = np.flatnonzero(~keep)
        d = n if not i else n + (u, -u, v, -v)[i - 1] * 2
        cast(idx, b[idx], d[idx])
    centers = []
    ids = []
    for i in np.flatnonzero(~keep):
        p = faces[i][0]
        mid = (p + np.roll(p, 1, axis=0)) * 0.5
        x = np.vstack((p, mid, mix(p, b[i], 0.41), mix(mid, b[i], 0.46)))
        centers.extend(mix(x, b[i], 0.002))
        ids.extend([i] * len(x))
    centers = np.array(centers)
    ids = np.array(ids, int)
    for s in (0, 1.2, 6, 41):
        for j in range(8 if s else 1):
            if not len(ids):
                break
            a = j * pi / 4
            d = (n + s * (u * cos(a) + v * sin(a))) / np.hypot(1, s)
            cast(ids, centers, d[ids])
            mask = ~keep[ids]
            ids = ids[mask]
            centers = centers[mask]
    m.faces = [f for i, f in enumerate(faces) if keep[i]]
    return m


class TownSheet:
    """The same small opaque sheet covers a complete building at any age.
    Shingles, foundation blocks, spun grain, plaster, then a plain swatch.
    """

    compact = True

    @staticmethod
    @lru_cache(maxsize=1)
    def image():
        rng = Random(873)
        # Greyscale lacquer. Each block and each timber receives a local stain.
        im = Image.new("L", (256, 256), 255)
        brush = ImageDraw.Draw(im)
        for j in range(3):
            y = 42 * j
            brush.rectangle((0, y, 255, y + 41), fill=162)
            for i in range(6):
                x = 5 + 41 * i
                c = rng.choice((183, 201, 249, 223, 211, 251, 199))
                k, h, d = rng.randint(6, 10), rng.randint(5, 10), rng.randint(35, 38)
                outline = [
                    (x, y),
                    (x + 40, y),
                    (x + 40, y + d - 6),
                    (x + 40 - k, y + d),
                    (x + h, y + d - 1),
                    (x, y + d - 6),
                ]
                brush.polygon([(u, v + 3) for u, v in outline], fill=round(c * 0.836))
                brush.polygon(outline, fill=c)
                brush.line(outline[2:5], fill=min(c + 23, 255), width=1)
                brush.line(outline[:2], fill=round(c * 0.898), width=2)
                brush.line(outline[1:3], fill=c - 15, width=2)
                brush.line((x + 2, y + 2, x + 1, y + d - 8), fill=min(255, c + 12), width=1)
                for q in range(24):
                    a = x + rng.randrange(5, 35)
                    b = y + rng.randrange(4, 24)
                    brush.line(
                        (a, b, a + 1, b + rng.randrange(3, 9)),
                        fill=c + rng.choice((-15, 9, 7, -7)),
                        width=1,
                    )
        # Bed joints line up around the corner and headers alternate.
        brush.rectangle((0, 126, 255, 159), fill=124)
        for j in range(2):
            for i in range(-1, 9):
                a = i * 32 + 16 * j
                b = 128 + 16 * j
                c = rng.randrange(151, 236)
                brush.polygon(
                    [(a + 2, b), (a + 31, b), (a + 31, b + 12), (a + 29, b + 14), (a, b + 14), (a, b + 2)],
                    c,
                )
                brush.line((a + 2, b + 1, a + 30, b + 1), fill=min(255, c + 17))
        # Fine fibers interrupted at a handful of pin knots, always running
        # lengthwise down the beam. Low contrast keeps the silhouette legible.
        y, x = np.mgrid[0:48, 0:256]
        noise = np.random.default_rng(221)
        knots = np.zeros_like(x, float)
        for x0, y0 in ((37, 27), (171, 12), (219, 39)):
            rr = ((x - x0) / 16) ** 2 + ((y - y0) / 6) ** 2
            knots += (y - y0) * np.exp(-rr) * 1.2
        wave = y + 1.4 * np.sin(0.041 * x + 0.137 * y) + 0.56 * np.cos(0.081 * x + 0.08 * y) - knots
        grain = (
            220 + 11 * np.sin(wave * 1.3) + 8 * np.cos(wave * 3.21) + 6.5 * noise.standard_normal(x.shape)
        )
        grain -= np.where((wave * 1.84) % 7 < 0.61, 22, 0)
        im.paste(Image.fromarray(np.clip(grain, 0, 255).astype("uint8")), (0, 160))
        brush.rectangle((0, 208, 207, 255), fill=232)
        for i in range(370):
            a, b = rng.randrange(201), rng.randrange(210, 253)
            brush.line((a, b, a + rng.randint(1, 6), b - 1), fill=rng.randrange(210, 249), width=1)
        # Fewer steps avoid noisy detail in the small WebPs.
        return (
            im.point(lambda n: min(255, round(n / 6) * 6))
            .convert("RGB")
            .quantize(colors=48, dither=Image.Dither.NONE)
        )


def grain(p, n, streak=True):
    edges = np.roll(p, 1, axis=0) - p
    axis = unit(edges[np.linalg.norm(edges, axis=1).argmax()])
    a = p @ axis
    b = p @ np.cross(n, axis)
    w = min(247, np.ptp(a) * 78)
    h = min(41, np.ptp(b) * 94)
    s = (p.min() * 21) % 1
    if not streak:
        w, h = min(198, np.ptp(a) * 39), min(39, np.ptp(b) * 30)
    return np.column_stack(
        (
            4 + (a - a.min()) * (w / max(0.0001, np.ptp(a))) + s * ((247 if streak else 198) - w),
            (163 if streak else 212) + (b - b.min()) * (h / max(0.0001, np.ptp(b))) + (1 - s) * (41 - h),
        )
    )


def ashlar(m, w, d, h, y, base="94867a"):
    """Stone plinth. Keep the joints continuous around each return."""
    for i in range(4):
        span, reach = (w, d) if i % 2 == 0 else (d, w)
        count = max(1, round(span / 4.56))
        R = rot(i * 90)
        for k in range(count):
            x = span * ((k + 0.5) / count - 0.5)
            m.plane(
                R @ V(x, y, reach / 2),
                span / count,
                h,
                tint(base, 1.087),
                R @ Z,
                right=R @ X,
                uv=uvbox(0.6, 127.1, 254.8, 31.9),
            )
    m.box((0, y, 0), (w, h, d), base, skip="XxZz")


def fold(m, p, c, n, uv=None):
    """Split a swept or twisted surface on its true diagonal."""
    a, b, d, e = p
    if abs(unit(np.cross(b - a, e - a)) @ (d - a)) < 0.001:
        m.face(p, c, n, uv=uv)
    else:
        for i in ((0, 1, 2), (0, 2, 3)):
            m.face([p[k] for k in i], c, n, uv=[uv[k] for k in i] if uv is not None else None)


def shingle(m, p, tiles, i, j, count=4, offset=None):
    """One piece of a course. Cut corners, joints, undershadow and wear
    are painted on the face. A real projecting clay edge catches the light.
    """
    x = 5 + (offset if offset is not None else ((3 * i + 2 * j + i * j) % (6 - count)) + 0.5 * (j % 2)) * 41
    y = 42 * ((j + i * 2 + j // 2 + i // 2) % 3)
    uv = uvbox(x, y + 1, 41 * count - 1, 38)
    c = tint(tiles, (1.01, 1.071, 1.023, 1.036, 0.959)[(i + 4 * j) % 5])
    fold(m, p, c, Y, uv)
    return x, y, 41 * count - 1


def glaze(tiles):
    return (
        {
            "b54727": "c45c35",
            "435676": "5a687b",
            "744451": "844f52",
            "267673": "387a72",
            "55786c": "5b8274",
        }.get(tiles, tiles)
        if isinstance(tiles, str)
        else tiles
    )


def tuftstone(m, o, h, seed):
    """Three or four little clumps of stonecrop, leaning towards the sun."""
    rng = Random(seed)
    for i in range(3 + seed % 2):
        y = h * rng.uniform(0.53, 1.18)
        u = V(i * h * 0.41 - h * 0.64, 0, h * rng.uniform(-0.4, 0.4))
        colour = rng.choice(("6b8925", "486323", "7a9325", "567219"))
        p = o + u
        v = p + V(y * (0.02 + i * 0.182), y, -0.144 * y * i)
        pts = [p + s * y * 0.795 for s in [X, Z, -X, -Z]]
        for a, b in pairwise(pts + [pts[0]]):
            m.face([a, b, v], [colour, colour, tint(colour, 1.29)], Y)
        m.face(pts, tint(colour, 0.67), -Y)


def cut_beam(m, x, y, z, height, width, side=1, col=OAK, d=0.19):
    """A knee with a shallow curved inner edge and a pegged heel."""
    outline = [(0, 0), (0.24, 0), (0.29, 0.28), (0.52, 0.62), (0.76, 0.84), (1, 0.93), (1, 1), (0, 1)]
    p = [V(x + side * width * a, y + b * height, z) for a, b in outline]
    for i in range(1, len(p) - 1):
        m.face([p[-1], p[i - 1], p[i]], col, Z)
    for a, b in pairwise(p + [p[0]]):
        m.face(
            [a, b, b - d * Z, a - d * Z], tint(col, 0.87), V(side * (b[1] - a[1]), -side * (b[0] - a[0]), 0)
        )
    for a, v in ((0.124, 0.201), (0.69, 0.916)):
        m.plane(
            V(x + side * width * a, y + v * height, z + 0.006), 0.052, 0.052, IRON, right=unit(X + Y * 0.48)
        )


class Sweep:
    """Gable in local coordinates. The ridge runs along Z. Each pitch
    starts at the fascia and ends at the same curved ridge.
    """

    def __init__(self, profile, run, tiles):
        self.run = run
        self.half = (run + 0.64) / 2
        self.tip = self.half - 0.149
        self.tiles = glaze(tiles)
        self.profile = profile
        self.rows = len(profile) - 1
        self.bays = max(3, round(self.tip * 2 / 1.867))
        self.z = np.linspace(-self.tip, self.tip, self.bays + 1)
        self.across = profile[0][0]

    def bow(self, t, z):
        q = z / self.half
        a = min(0.21, 0.0247 * self.run)
        return 0.066 * (1 - t) ** 1.4 - (1 - q * q) * (
            a * (0.295 + 0.705 * t) + 0.031 * sin(q * pi * 1.813)
        )

    def point(self, s, j, z):
        x, y = self.profile[j]
        return V(s * x, y + self.bow(j / self.rows, z), z)

    def verge(self, m, s, t):
        # Edge boards are cut in the same plane as the tile edges.
        for j in range(self.rows):
            inner = []
            for q in [self.tip, self.half]:
                a, b = [self.point(s, j + k, q * t) + 0.052 * Y for k in (0, 1)]
                m.face([a, b, b - 0.277 * Y, a - 0.277 * Y], OAK, t * Z * (1 if q == self.half else -1))
                inner.extend((a, b))
            a, b, c, d = inner
            fold(m, [a, b, d, c], CUT, Y)
            fold(m, [u - 0.277 * Y for u in (a, b, d, c)], OAK, -Y)
            if not j:
                m.face([a, c, c - 0.277 * Y, a - 0.277 * Y], CUT, s * X)

    def slope(self, m, s):
        for t in BOTH:
            self.verge(m, s, t)
        tiles = self.tiles
        ntiles = max(2, min(5, round((2 * self.tip / self.bays) / 0.474)))
        for i, (z, w) in enumerate(pairwise(self.z)):
            for j in range(self.rows):
                a, b, c, d = [self.point(s, j + k, u) for k, u in ((0, z), (0, w), (1, w), (1, z))]
                # The board below meets the foot of the next shingle.
                top = [a + 0.01 * Y, b + 0.01 * Y, c - 0.042 * Y, d - 0.042 * Y]
                u, v, wid = shingle(m, top, tiles, i, j, ntiles)
                drop = 0.199 if not j else 0.042
                lip = [top[0], top[1], b - drop * Y, a - drop * Y]
                m.face(
                    lip,
                    tint(tiles, 1.019) if j else CUT,
                    s * X,
                    uv=[(u, v + 27), (u + wid, v + 27), (u + wid, v + 32), (u, v + 32)]
                    if j
                    else grain(np.array(lip), s * X),
                )
                if abs(a[0]) > self.across - 0.405 or i in (0, self.bays - 1):
                    fold(m, [u - 0.199 * Y for u in (a, b, c, d)], CUT, -Y)
        for z in np.linspace(-self.tip * 0.86, self.tip * 0.86, max(4, round(self.run / 1.52))):
            a = self.point(s, 0, z) - Y * 0.174 - X * s * 0.074
            b = self.point(s, 2, z) - Y * 0.203
            m.beam(a, b, 0.151, 0.159, OAK, Z)

    def crown(self, m):
        line = []
        for z in [-self.half + 0.027, *self.z, self.half - 0.027]:
            center = self.point(1, self.rows, z)
            if abs(z) > self.tip:
                center[1] = self.profile[-1][1]
            line.append(
                [
                    center + V(x, y, 0)
                    for x, y in (
                        (-0.144, -0.019),
                        (-0.119, 0.071),
                        (-0.063, 0.124),
                        (0.061, 0.124),
                        (0.115, 0.079),
                        (0.144, -0.019),
                        (0, -0.121),
                    )
                ]
            )
        for i, (p, q) in enumerate(pairwise(line)):
            for j, (a, b) in enumerate(pairwise(p + [p[0]])):
                k = (j + 1) % len(p)
                m.face([a, b, q[k], q[j]], tint(self.tiles, 0.854 + 0.106 * (i % 2)), np.cross(Z, b - a))
        m.face(line[0], tint(self.tiles, 0.86), -Z)
        m.face(line[-1], tint(self.tiles, 0.94), Z)
        for i, z in enumerate(self.z[1:-1]):
            if self.run > 4.5:
                for j in range(1 + i % 3):
                    q = z + 0.137 * j
                    p = self.point(1, self.rows, q) + Y * 0.085
                    tuftstone(
                        m,
                        p,
                        min(0.147 + 0.031 * sin(i * 4 + j), (self.profile[-1][1] + 0.121 - p[1]) / 1.18),
                        3 * i + j + 13,
                    )
                if i < 2 and type(self) is Sweep:
                    a = self.rows - 2 - i
                    o = self.point(-1, a, z * 0.746)
                    tuftstone(m, o + Y * 0.004, 0.127, i + 41)


def pitched(m, w, d, profile, tiles, wall, across, bottom, roof=None):
    """Seat the plaster in the timber all the way along the swept gable."""
    span, run = (d, w) if across else (w, d)
    roof = roof or Sweep(profile, run, tiles)
    half = span / 2
    x, y = np.array(profile).T
    foot = np.interp(half, x[::-1], y[::-1]) - 0.123
    part = Mesh()
    for s in BOTH:
        k = Z * s * run / 2
        side = [V(half, foot, k[2])] + [
            roof.point(1, j, k[2]) - Y * 0.123 for j, (x, y) in enumerate(profile) if x < half
        ]
        for a, b in pairwise([p * V(-1, 1, 1) for p in side[:-1]] + side[::-1]):
            part.face([a, b, V(b[0], bottom, k[2]), V(a[0], bottom, k[2])], wall, k)
        part.plane(V(s * half, (foot + bottom) / 2, 0), run, foot - bottom, wall, s * X)
        roof.slope(part, s)
    part.plane(V(0, bottom, 0), span, run, DARK, -Y)
    roof.crown(part)
    m.put(part, R=rot(90) if across else None)


class Hip:
    """Hip and mansard courses narrow towards the ridge. The pattern is
    clipped in plane at the hips so a square shingle stays square."""

    def __init__(self, w, d, y, rise, tiles, ridge=None, rows=7, break_at=0):
        self.w, self.d, self.y, self.rise = w, d, y, rise
        self.tiles = glaze(tiles)
        self.end = max(0.03, (w - d) / 2) if ridge is None else ridge / 2
        self.rows, self.knee = rows, break_at

    def rim(self, i):
        f = i / self.rows
        k = self.knee
        h = f if not k else min(0.67 * f / k, 0.67 + 0.33 * (f - k) / (1 - k))
        a = self.w / 2 + (self.end - self.w / 2) * f
        b = self.d / 2 * (1 - f)
        return [V(u * a, self.y + h * self.rise, v * b) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def point(self, k, j, t):
        ring = self.rim(j)
        sag = 0.019 * min(self.rise, 3) * sin(pi * j / self.rows)
        return mix(ring[k - 1], ring[k], t) - Y * (4 * t * (1 - t) * sag)

    def draw(self, m, broken=None):
        m.box((0, self.y - 0.105, 0), (self.w, 0.21, self.d), OAK)
        for k in range(4):
            width = self.w if k % 2 else self.d
            n = max(1, round(width / 1.952))
            if broken:
                n = max(4, n)
            for j in range(self.rows):
                for i in range(n):
                    p, q, l, r = [
                        self.point(k, v, t / n) for v, t in ((j, i), (j, i + 1), (j + 1, i), (j + 1, i + 1))
                    ]
                    if broken and broken(k, i, j, n, (p, q, r, l)):
                        continue
                    pitch = np.linalg.norm(q - p)
                    count = max(1, min(5, round(pitch / 0.49)))
                    a = 5.25 + 41 * ((i + 3 * j + k) % (6 - count) + 0.5 * (j % 2))
                    b = 42 * ((j + i * 2 + k) % 3) + 1
                    w = 41 * count - 0.8
                    ins = w / 2 * (1 - np.linalg.norm(l - r) / pitch)
                    uv = [(a, b + 37), (a + w, b + 37), (a + w - ins, b), (a + ins, b)]
                    v = Y * 0.046
                    shade = tint(self.tiles, (1.02, 0.986, 1.047)[(i + 2 * j + k) % 3])
                    if np.linalg.norm(l - r) < 0.001:
                        m.face([p + v, q + v, r], shade, Y, uv=uv[:3])
                    else:
                        fold(m, [p + v, q + v, r, l], shade, Y, uv)
                    m.face(
                        [p + v, q + v, q, p],
                        tint(shade, 0.922),
                        (p + q) * V(1, 0, 1),
                        uv=uvbox(a, b + 31, w, -4),
                    )
        for i, p in enumerate(self.rim(0)):
            t = self.rim(round(self.rows * self.knee))[i]
            for a, b in ((p, t), (t, self.rim(self.rows)[i])):
                if np.linalg.norm(a - b) > 0.001:
                    m.cylinder(a, b, 0.088, tint(self.tiles, 0.897), 6)
        if self.end > 0.12:
            m.cylinder(*self.rim(self.rows)[:2], 0.108, tint(self.tiles, 0.914), 7)
            if self.end > 0.857:
                for j in range(4):
                    tuftstone(
                        m,
                        V((0.29 - 0.105 * j) * self.end, self.y + self.rise + 0.037, 0.024 * sin(6 * j)),
                        0.054,
                        43 + j,
                    )
        else:
            m.lathe(V(0, self.y + self.rise, 0), [(0.18, -0.05), (0.13, 0.13), (0.06, 0.23)], 8, IRON)


def cap(m, *args, **kwargs):
    Hip(*args, **kwargs).draw(m)


def stack(m, x, z, bottom, height, pots):
    """Run the courses around the stack, using the brick hues from the mill."""
    stop = height - 0.259
    pairs = max(1, round((stop - bottom) / 0.342))
    for i in range(4):
        r = rot(i * 90)
        for j in range(pairs):
            step = (stop - bottom) / pairs
            p = V(x, bottom + (j + 0.5) * step, z) + r @ Z * 0.307
            m.plane(
                p,
                0.614,
                step,
                ("ad5439", "a24b33", "aa553d")[(2 * i + j) % 3],
                r @ Z,
                right=r @ X,
                uv=uvbox((i * 3 + j) % 6 * 32 + 0.3, 127.13, 63.6, 31.712),
            )
    m.plane(V(x, bottom, z), 0.614, 0.614, DARK, -Y)
    for dy, w, h, col in (
        (0.259, 0.677, 0.065, IRON),
        (0.142, 0.755, 0.173, "90796a"),
        (0.044, 0.656, 0.088, "51464a"),
    ):
        m.box((x, height - dy, z), (w, h, w), col)
    if pots:
        for k in BOTH:
            m.lathe(
                V(x + k * 0.192, height, z),
                [
                    (0.158, -0.005),
                    (0.123, 0.345),
                    (0.167, 0.357),
                    (0.167, 0.45),
                    (0.108, 0.45),
                    (0.108, 0.24, IRON),
                ],
                7,
                "aa5838",
                caps=(False, True),
            )
    else:
        m.plane(V(x, height + 0.018, z), 0.425, 0.425, IRON, Y)


def finish(m):
    """Keep the warm plaster and amber glass of the timber mill."""
    # Use faceted ironwork, rope and stems. Split bent elbows on the diagonal.
    source = m.faces
    m.faces = []
    for f in source:
        p, c, uv, norm, n, group = f
        if len(p) == 4 and np.ptp(p @ n) > 0.002:
            for a in ([0, 1, 2], [0, 2, 3]):
                m.face(p[a], c[a], n, uv[a], norm[a] if norm is not None else None)
        else:
            m.faces.append((p, c, uv, norm, n, None) if group else f)
    exterior(m)
    m.paint = TownSheet()
    for p, c, uv, _, n, _ in m.faces:
        if (uv != 6).any():
            continue
        uv[:] = [233, 232]
        r, g, b = c[0]
        if (
            np.ptp(p[:, 1]) > 0.24
            and abs(n[1]) < 0.01
            and (
                np.linalg.norm(c.max(0) - rgb("ffd181")) < 6
                or np.linalg.norm(c.max(0) - rgb("7ba3af")) < 6
                or np.linalg.norm(c.max(0) - rgb("ffcd79")) < 6
                or np.linalg.norm(c.max(0) - rgb("ffda8a")) < 5
            )
        ):
            a = (p[:, 1] - p[:, 1].min()) / np.ptp(p[:, 1])
            c[:] = rgb("ffdf77") * (1 - a[:, None]) + a[:, None] * rgb("f3a741")
        elif (
            r > 138
            and r < 249
            and g >= 117
            and b > 94
            and r >= g * 1.12
            and abs(n[1]) < 0.94
            and np.ptp(p[:, 1]) > 0.44
        ) or np.all(c[0] == rgb(LIME)):
            c[:] = (c * 0.526 + V(198, 182, 151) * 0.474) * 1.026
            uv[:] = grain(p, n, False)
        elif 45 < r < 185 and g < r * 0.789 and b <= g and b > g * 0.39 and g > 36:
            uv[:] = grain(p, n)
            c[:] = c * V(1.052, 1.067, 0.934)
        elif b > g and r < g < 126:
            c[:] = c * 0.831 + V(89, 96, 104) * 0.169
        elif g > r * 1.29 and g > b and g < 153 and b > 44 and np.ptp(p[:, 1]) > 0.22:
            c[:] = c * 0.31 + rgb("1c6963") * 0.784
            uv[:] = grain(p, n)
    return m

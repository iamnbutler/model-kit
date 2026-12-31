"""Bread, pie and shortbread from the village oven.

Loaves lie along X on a flat heel at Y = 0.
"""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from crockery import Ware, glaze
from mesh import Mesh, V, Y, blend, rgb, rot, tint
from PIL import Image
from scipy.spatial import cKDTree
from turned import Soft, curve, even, lay, mottle, ramp, skin, smooth

# Bread

CRUMB, TOAST, FLOUR = ("f2c582", "ffe9bd"), "7c3a15", "fff2d4"
GOLDEN, RUSSET, WHEAT = ("dc8232", "ffc774", "8b3f16"), ("c26e2a", "f0ad5c", "783714"), ("e09a40", "ffd68e", "97501c")
DOME = [(0.0, 0.0), (0.5, 0.0), (0.74, 0.006), (0.88, 0.05), (0.965, 0.15), (1.0, 0.29), (0.985, 0.44), (0.935, 0.585), (0.845, 0.725), (0.705, 0.85), (0.51, 0.942), (0.27, 0.987), (0.0, 1.0)]


def drift(p, scale, seed):
    """Soft blotches with no grid showing."""
    q = p @ rot(37, V(1, 0.6, 0.3))
    return mottle(q + 0.32 / scale * mottle(q, 1.7 * scale, seed + 50)[..., None], scale, seed)


class Loaf(Ware):
    """A domed loaf, stretched along X. plump squares off its ends. cuts are slashes across the crown."""

    def __init__(self, size, cuts, wide, *, plump=1.0, rings=16):
        long, self.tall, self.deep = size
        self.stretch, self.plump, self.wide = long / self.deep, plump, wide
        super().__init__([(r * self.deep / 2, y * self.tall) for r, y in even(curve(DOME, 8), rings)])
        self.cuts = []
        for x, z, length, turn in cuts:
            d = np.array([sin(np.radians(turn)), cos(np.radians(turn))]) * length / 2
            self.cuts.append((np.array([x, z]) - d, np.array([x, z]) + d))

    def point(self, a, s, lift=0.0):
        a, s = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float))
        r, y = np.interp(s, self.s, self.p[:, 0]), np.interp(s, self.s, self.p[:, 1])
        x, z = (np.sign(k) * np.abs(k) ** self.plump for k in (np.sin(a), np.cos(a)))
        p = np.stack([r * x * self.stretch, y, r * z], axis=-1)
        return p + self.normal(a, s) * np.asarray(lift)[..., None] if np.any(lift) else p

    def over(self, x, z):
        """The (angle, s) of the crust above a point on the board."""
        x, z = (np.sign(k) * np.abs(k) ** (1 / self.plump) for k in (np.asarray(x, float) / self.stretch, np.asarray(z, float)))
        crown = self.p[:, 0].argmax()
        return np.arctan2(x, z), np.interp(np.hypot(x, z) ** self.plump, self.p[crown:, 0][::-1], self.s[crown:][::-1])

    def gap(self, p):
        """Distance to the nearest slash, in slash widths, seen from above."""
        out = np.full(p.shape[:-1], 9.0)
        for a, b in self.cuts:
            d, q = b - a, p[..., (0, 2)] - a
            t = np.clip(q @ d / (d @ d), 0, 1)
            out = np.minimum(out, np.linalg.norm(q - t[..., None] * d, axis=-1) / (self.wide / 2 * (0.25 + 0.75 * np.sin(pi * t) ** 0.6)))
        # A cut only opens the crown.
        return out + 9 * smooth(0.6, 0.3, p[..., 1] / self.tall)


class Crust:
    """The painted skin of a loaf, with a strip of crumb above it. Each pixel is worked out on the loaf itself."""

    size, margin = (512, 256), 40

    def __init__(self, loaf, tones, *, seed=0, dust=0.6, coils=0):
        self.loaf, self.tones, self.seed, self.dust, self.coils = loaf, tones, seed, dust, coils

    def uv(self, a, s):
        w, h = self.size
        return np.column_stack([np.asarray(a) / tau * w, self.margin + 0.5 + np.asarray(s) * (h - 1)])

    def crumb(self, t, v):
        """Pixels of the crumb strip. It leaves a white corner for plain faces."""
        return np.column_stack([20 + np.asarray(t) * (self.size[0] - 26), 3 + np.asarray(v) * (self.margin - 10)])

    def image(self):
        loaf, seed, (w, h) = self.loaf, self.seed, self.size
        a, S = np.meshgrid((np.arange(w) + 0.5) / w * tau, np.linspace(0, 1, h))
        P = loaf.point(a, S)
        # Ease the slope between rings, so paint never stops at one.
        slope = -np.diff(loaf.p[:, 0]) / np.linalg.norm(np.diff(loaf.p, axis=0), axis=1)
        up = np.interp(S, loaf.s, (np.r_[slope[0], slope] + np.r_[slope, slope[-1]]) / 2)
        q, y = P / loaf.tall, P[..., 1] / loaf.tall
        broad, patchy, fine = drift(q, 2.1, seed), drift(q, 6.5, seed + 1), drift(q, 19, seed + 2)
        near = loaf.gap(P)
        base, lit, dark = self.tones
        # Toasted over the crown and along each slash, pale where it sprang up from the heel.
        heat = 0.74 * smooth(0.16, 0.86, y) + 0.32 * broad + 0.27 * patchy + 0.12 * fine + 0.36 * smooth(2.3, 0.95, near)
        c = ramp(heat, [(-0.1, lit), (0.18, blend(lit, base, 0.6)), (0.42, base), (0.7, blend(base, dark, 0.6)), (1.0, dark)])
        c = lay(c, dark, 0.75 * smooth(0.09, 0.0, y))
        rng = np.random.default_rng(seed)

        def specks(count, small, large):
            """Distance to the nearest of many scattered points, as a share of its own size."""
            pick = rng.integers(0, a.size, count * 3)
            around = np.hypot(P[..., 0] / loaf.stretch, P[..., 2]).ravel()[pick]
            pick = pick[rng.random(len(pick)) * around.max() < around][:count]
            r = (small + (large - small) * rng.random(len(pick)) ** 2.4) * loaf.tall / 0.2
            d, i = cKDTree(P.reshape(-1, 3)[pick]).query(P.reshape(-1, 3))
            return (d / r[i]).reshape(h, w)

        side = smooth(0.1, 0.3, y)
        c = lay(c, TOAST, 0.38 * smooth(1.15, 0.5, specks(420, 0.0007, 0.0026)) * side)
        c = lay(c, lit, 0.5 * smooth(1.15, 0.4, specks(300, 0.0008, 0.0028)) * side)
        flour = smooth(-0.3, 0.45, drift(q, 2.6, seed + 7) + 0.5 * drift(q, 9, seed + 8) + 0.3 * fine) * smooth(0.15, 0.8, up)
        if self.coils:
            # Rings of flour left by a coiled proving basket.
            coil = 0.5 + 0.5 * np.cos((1 - S) * loaf.length / loaf.tall * self.coils * tau)
            coil = smooth(0.42, 0.8, coil + 0.34 * patchy + 0.24 * fine) * smooth(0.2, 0.36, y) * smooth(-0.75, 0.05, broad + 0.7 * patchy)
            flour = np.maximum(0.3 * flour, coil)
        c = lay(c, FLOUR, self.dust * flour * smooth(0.75, 1.25, near))
        c = lay(c, FLOUR, 0.85 * smooth(1.0, 0.6, specks(3600, 0.0005, 0.0017)) * smooth(0.02, 0.6, flour + 0.1) * smooth(0.8, 1.2, near))
        im = np.full((self.margin + h, w, 3), 255.0)
        im[self.margin :] = c
        im[self.margin - 3 : self.margin] = c[0]
        # Crumb: soft strands, toasted here and there, with small open holes.
        u, v = np.meshgrid(np.arange(w - 14.0), np.arange(self.margin - 5.0))
        cell = np.stack([u, v, np.zeros_like(u)], axis=-1)
        tile = lay(np.full((*u.shape, 3), 246.0) * (1, 0.98, 0.93), "ffffff", smooth(-0.2, 0.6, drift(cell * (1, 0.35, 1), 0.13, seed + 11)))
        tile = lay(tile, "d8923f", 0.62 * smooth(-0.05, 0.65, drift(cell, 0.055, seed + 12)))
        im[1 : self.margin - 4, 14:] = lay(tile, "b27c40", 0.7 * smooth(0.36, 0.6, drift(cell * (1, 0.7, 1), 0.24, seed + 13)))
        return Image.fromarray(np.clip(np.rint(im), 0, 255).astype("u1")).quantize(224, dither=Image.Dither.NONE)


def patch(m, grid, tones, uv):
    """Skin an open grid with texture, facing up."""
    rows, cols = grid.shape[:2]
    a, b = grid[rows // 2, cols // 2], grid[rows // 2, cols // 2 + 1]
    flip = np.cross(b - a, grid[rows // 2 + 1, cols // 2] - a)[1] < 0
    for i in range(rows - 1):
        for j in range(cols - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            q = q[::-1] if flip else q
            for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                p = [grid[x] for x in f]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 2.4e-11:
                    m.face(p, [tones[x] for x in f], uv=[uv[x] for x in f])


def slash(m, loaf, a, b, sheet, *, seed=0, rise=0.0075, steps=12, bow=0.0):
    """An opened cut from a to b, seen from above: a torn, lifted lip on one side and pale crumb swelling from the other."""
    rng = Random(seed)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.array([d[1], -d[0]])
    #        across, height, tone, raggedness
    lanes = ((-1.0, -0.2, "9a4f1e", 0.1), (-0.94, 0.75, "a85a24", 0.13), (-0.84, 1.0, "d28d43", 0.14), (-0.7, 0.16, "8a4a20", 0.08), (-0.34, 0.2, CRUMB[0], 0.05), (0.18, 0.42, CRUMB[1], 0.05), (0.68, 0.22, CRUMB[0], 0.06), (0.86, 0.55, "c67f38", 0.13), (1.0, -0.2, "9a4f1e", 0.1))
    rows, tones, uv = [], [], []
    for i, t in enumerate(np.linspace(0, 1, steps)):
        mid = a + (b - a) * t + side * bow * sin(pi * t)
        w = loaf.wide / 2 * (max(sin(pi * t), 0) ** 0.62 + 0.02)
        lift = rise * min(1, 3.4 * max(sin(pi * t), 0))
        row, tone = [], []
        for v, h, c, torn in lanes:
            q = mid + side * w * v * (1 + torn * rng.uniform(-1, 1)) + d * rng.uniform(-1, 1) * loaf.wide * torn * 0.6
            # Strands of dough stretch across the opening.
            strand = (0.07 if i % 2 else -0.07) * (abs(v) < 0.75)
            row.append(loaf.point(*loaf.over(*q), lift * (h + strand + 0.1 * rng.uniform(-1, 1) * (abs(v) < 0.95)) + 3e-4))
            tone.append(tint(c, 1 + 0.5 * strand + rng.uniform(-0.05, 0.05)))
        rows.append(row)
        tones.append(tone)
        uv.append(sheet.crumb(np.full(len(lanes), t), [(v + 1) / 2 for v, *_ in lanes]))
    patch(m, np.array(rows), np.array(tones), np.array(uv))


def bread(size, tones, cuts, *, wide, n=40, plump=1.0, bow=0.007, **oven):
    """A hand-shaped loaf. cuts lists slashes as (x, z, length, degrees from the short side)."""
    loaf = Loaf(size, cuts, wide, plump=plump)
    sheet = Crust(loaf, tones, **oven)
    m = Soft(soft=66, ao=0.025, rough=0.78, paint=sheet)
    A, S = np.meshgrid(np.arange(n + 1) * tau / n, loaf.s)
    P, N = loaf.point(A, S), loaf.normal(A, S)
    # The crust sinks a little beneath each slash, so the crumb can sit in it.
    P = P - N * (0.04 * loaf.tall * smooth(1.15, 0.6, loaf.gap(P)))[..., None]
    P[:, -1] = P[:, 0]
    grid = np.array([sheet.uv(a, s) for a, s in zip(A, S)])
    for i in range(len(S) - 1):
        for j in range(n):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                p = [P[x] for x in f]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 2.4e-11:
                    m.face(p, "ffffff", uv=[grid[x] for x in f])
    for i, (a, b) in enumerate(loaf.cuts):
        slash(m, loaf, a, b, sheet, seed=sheet.seed + i, bow=bow, rise=0.031 * loaf.tall)
    return m


# Pie

PASTRY = ("f0ad55", "ffd793", "b9691f")


def pie():
    """A cherry pie with a woven lattice and a crimped edge, in a brown fluted dish."""
    m = Soft(soft=64, ao=0.035, rough=0.5)
    dish = Ware([(0.0, 0.0), (0.176, 0.0), (0.1835, 0.0045), (0.187, 0.02), (0.2, 0.07), (0.207, 0.0945), (0.19, 0.098)], lambda a, r, y: (r * (1 - 0.014 * (0.5 - 0.5 * np.cos(22 * a)) * smooth(0.0, 0.02, y) * smooth(0.096, 0.08, y)), y))
    earth = glaze(dish, ("ad5f2b", "dd955a", "6e3518"), clay="e7a56a", seed=4)
    dish.coat(m, 44, lambda a, s, p, q: lay(earth(a, s, p, q), "6e3518", 0.4 * (np.cos(22 * a) < 0) * (p[..., 1] < 0.09) * (p[..., 1] > 0.01)))
    # Cherries in a glossy filling that climbs the crust.
    fruit = Ware([(0.188, 0.122), (0.175, 0.1145), (0.12, 0.1125), (0.05, 0.1135), (0.0, 0.114)])
    fruit.coat(m, 22, lambda a, s, p, q: lay(ramp(np.hypot(p[..., 0], p[..., 2]), [(0, "a82a3b"), (0.13, "a82a3b"), (0.186, "7c1b2c")]), "c94453", 0.3 * smooth(0, 1, np.sin(5 * a + 40 * s))))
    rng, pitch = Random(6), 0.073
    centres = [((i - 1.5) * pitch, (j - 1.5) * pitch) for i in range(4) for j in range(4)]
    centres += [p for s in (-0.172, 0.172) for j in (-0.5, 0.5) for p in ((s, j * pitch), (j * pitch, s))]
    for x, z in centres:
        cherry(m, V(x + rng.uniform(-0.006, 0.006), 0.111, z + rng.uniform(-0.006, 0.006)), rng.uniform(0.0145, 0.0175), rng)
    for axis in (0, 1):
        for i in range(5):
            strip(m, axis, i, pitch, 0.0168)
    crimp = 22

    def pinch(a, r):
        return np.cos(crimp * a - 60 * (r - 0.2))

    edge = Ware(
        [(0.206, 0.0885), (0.2175, 0.093), (0.2225, 0.106), (0.2175, 0.125), (0.203, 0.137), (0.188, 0.1335), (0.18, 0.118)],
        lambda a, r, y: (r + 0.0042 * pinch(a, r) * smooth(0.09, 0.105, y), y + 0.0052 * pinch(a, r) * smooth(0.098, 0.13, y)),
    )

    def crisp(a, s, p, q):
        k = 0.5 + 0.5 * pinch(a, np.interp(s, edge.s, edge.p[:, 0]))
        c = ramp(p[..., 1], [(0.088, PASTRY[2]), (0.105, blend(PASTRY[0], PASTRY[2], 0.3)), (0.125, PASTRY[0]), (0.142, PASTRY[1])])
        c = lay(lay(c, PASTRY[2], 0.55 * (1 - k) ** 1.5), PASTRY[1], 0.5 * k**2)
        return lay(c, "a35518", 0.4 * smooth(0.1, 0.8, mottle(p, 14, 3)))

    edge.coat(m, crimp * 4, crisp)
    return m


def cherry(m, at, r, rng):
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r, -0.1 * r, "8c1c2e"), (0.76 * r, 0.62 * r, "c93c4b"), (0.0, 0.95 * r, "f08482")], 7, "b8303f", phase=rng.random(), caps=False)
    m.put(part, at)


def strip(m, axis, i, pitch, half):
    """One ribbon of pastry, passing over and under the ones it crosses."""
    across = (i - 2) * pitch
    reach = (0.19**2 - across**2) ** 0.5
    knots = [-reach, *(k * pitch / 2 for k in range(-5, 6) if abs(k * pitch / 2) < reach - 0.02), reach]
    rows, tones = [], []
    for q in knots:
        # The two sets of ribbons rise and fall in turn.
        over = cos(pi * (q / pitch + i + axis)) if abs(q) < reach else -0.7
        body = ramp(np.array(0.5 + 0.5 * over), [(0, blend(PASTRY[0], PASTRY[2], 0.5)), (0.6, PASTRY[0]), (1, blend(PASTRY[0], PASTRY[1], 0.6))])
        row, tone = [], []
        for v, h in ((-1.0, -0.0055), (-0.74, 0.0022), (0.0, 0.0036), (0.74, 0.0022), (1.0, -0.0055)):
            u, y = across + v * half * (1 + 0.04 * sin(120 * q + i)), 0.1262 + 0.0062 * over + h
            row.append(V(q, y, u) if axis else V(u, y, q))
            tone.append(lay(body, PASTRY[2] if abs(v) == 1 else PASTRY[1], 0.5 if abs(v) == 1 else 0.12))
        rows.append(row)
        tones.append(tone)
    grid = np.array(rows)
    patch(m, grid, np.array(tones), np.full((*grid.shape[:2], 2), 6.0))


# Shortbread


def shortbread():
    """Two square biscuits with jam between them and a round window on top. Trays hold many, so it stays light."""
    m = Soft(soft=78, ao=0.012, rough=0.7)
    n, half, window = 20, 0.0563, 0.0235
    q = (np.arange(n) + 0.5) * tau / n
    disc = np.stack([np.sin(q), np.cos(q)], axis=1)
    square = np.sign(disc) * np.abs(disc) ** 0.42
    bake, pale, brown, jam = "eab363", "ffe0a0", "b87430", ("ab2b37", "d9515a", "7c1a28")
    sections = (
        # outline, scale, height, tone
        (disc * 0, 1, 0, brown), (square, 0.94, 0, brown), (square, 1, 0.0045, blend(bake, brown, 0.45)), (square, 0.995, 0.0232, bake), (square, 0.95, 0.0282, pale), None,
        (square, 0.95, 0.0282, jam[2]), (square, 0.972, 0.0316, jam[0]), (square, 0.95, 0.035, jam[2]), None,
        (square, 0.95, 0.035, brown), (square, 1, 0.0398, blend(bake, brown, 0.3)), (square, 0.995, 0.0582, bake), (square, 0.935, 0.0653, pale),
        (0.45 * square + 0.55 * disc, 0.72, 0.0662, blend(bake, pale, 0.5)), (disc, window / half, 0.0655, pale), (disc, 0.94 * window / half, 0.0603, brown), None,
        (disc, 0.96 * window / half, 0.061, jam[2]), (disc, 0.62 * window / half, 0.0646, jam[0]), (disc * 0, 1, 0.0662, jam[1]),
    )
    rows, tones = [], []
    for section in (*sections, None):
        if section:
            o, k, y, c = section
            rows.append(np.column_stack([o[:, 0] * half * k, np.full(n, y), o[:, 1] * half * k]))
            tones.append(rgb(c) * (1 + 0.035 * np.sin(3 * q + 90 * y))[:, None])
        else:
            skin(m, rows, np.clip(tones, 0, 255))
            rows, tones = [], []
    rng = Random(4)
    for i in range(12):
        # Crumbly pits in the sides.
        x, y = rng.uniform(-0.024, 0.024), rng.uniform(0.008, 0.02) + 0.036 * (i % 2)
        d, w = V(*((0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0))[i % 4]), V(*((1, 0, 0), (0, 0, -1), (-1, 0, 0), (0, 0, 1))[i % 4])
        m.face([d * (half * 0.9955 + 0.0002) + w * (x + rng.uniform(0.0008, 0.0021) * sin(b)) + Y * (y + 0.0009 * cos(b)) for b in np.arange(5) * tau / 5], "d2943f", d, norm=d)
    for i in range(12):
        # Fork pricks around the window.
        a = (i + 0.5) * tau / 12
        k = 0.0385 / max(abs(sin(a)), abs(cos(a))) ** 0.55
        m.face([V(k * sin(a) + 0.0017 * sin(b), 0.0664, k * cos(a) + 0.0017 * cos(b)) for b in np.arange(5) * tau / 5], "b07434", Y, norm=Y)
    m.face([V(-0.0095 + 0.0026 * sin(b) - 0.0016 * cos(b), 0.0657, -0.0045 + 0.0046 * cos(b)) for b in np.arange(8) * tau / 8], "f0918c", Y, norm=Y)
    return m


MODELS = {
    "tw-scored-loaf": {None: partial(bread, (0.27, 0.18, 0.207), GOLDEN, [(-0.064, -0.004, 0.122, 26), (0.0, 0.0, 0.142, 26), (0.064, 0.004, 0.122, 26)], wide=0.05, seed=3, dust=0.7)},
    "tw-round-loaf": {None: partial(bread, (0.37, 0.198, 0.254), RUSSET, [(-0.086, -0.004, 0.142, 28), (0.0, 0.0, 0.17, 28), (0.086, 0.004, 0.142, 28)], wide=0.058, seed=11, dust=0.68, coils=9)},
    "tw-long-loaf": {None: partial(bread, (0.6, 0.184, 0.186), WHEAT, [((i - 2) * 0.106, 0.0, 0.15 if i % 4 else 0.128, 48) for i in range(5)], wide=0.05, n=44, plump=0.84, seed=21)},
    "tw-lattice-pie": {None: pie},
    "tw-jam-shortbread": {None: shortbread},
}

"""Pot plants, garden beds, lily pads and wild tufts.

Plants stand on Y = 0. Lily pads float with the waterline at Y = 0.
Headings run from +Z towards +X. Leaves and petals are single sheets,
so every mesh here has a double-sided material.
"""

from functools import lru_cache, partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from boards import Beside, TownSheet, nail, plain, plank
from fieldstone import felt, streak
from larder import squash
from mesh import Mesh, Paint, V, X, Y, Z, ao_factor, basis, mix, rgb, rot, tint, unit
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from softform import catmull
from town_finish import exterior
from turned import Soft, Turned, curve, even, fillet, lay, mottle, ramp, smooth
from wildflowers import eye
from wildleaf import trumpet, veins


class Bench(Soft):
    """Rounds each grouped part on its own, so a crease stays where two groups meet.

    Faces without a group round off wherever they meet under `soft` degrees.
    """

    def __init__(self, **kw):
        kw.setdefault("both", True)
        super().__init__(**kw)

    def shade(self):
        solid = [f[3] is None for f in self.faces]
        limit, table = cos(self.soft * pi / 180), {}
        keys = [[(*np.round(q, 5), f[5]) for q in f[0]] for f in self.faces]
        for f, row in zip(self.faces, keys):
            area = np.linalg.norm(sum(np.cross(a - f[0][0], b - f[0][0]) for a, b in pairwise(f[0][1:])))
            for k in row:
                table.setdefault(k, []).append((f[4], area))
        for i, ((p, c, uv, norm, n, group), row) in enumerate(zip(self.faces, keys)):
            if norm is None:
                sums = [sum(w * a for w, a in table[k] if group is not None or w @ n > limit) for k in row]
                norm = np.array([unit(s) if np.linalg.norm(s) > 1e-12 else n for s in sums])
            self.faces[i] = p, c, uv, norm, n, None
        if self.ao:
            at = np.r_[0, np.cumsum([len(f[0]) for f in self.faces])]
            p, n = np.vstack([f[0] for f in self.faces]), np.vstack([f[3] for f in self.faces])
            tri = [(i, i + k, i + k + 1) for i, f, s in zip(at, self.faces, solid) if s for k in range(1, len(f[0]) - 1)]
            dim = ao_factor(p, n / np.linalg.norm(n, axis=1, keepdims=True), np.array(tri), self.ao)
            for i, f in zip(at, self.faces):
                f[1][:] = f[1] * dim[i : i + len(f[0])]
            self.ao = 0
        return self


def heading(a):
    return V(sin(a), 0, cos(a))


def bend(path, n):
    """Resample a curve to n points, closer together where it turns."""
    p = np.asarray(path, float)
    d = np.diff(p, axis=0)
    length = np.linalg.norm(d, axis=1)
    d = d / np.maximum(length, 1e-12)[:, None]
    turn = np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))
    share = (np.r_[0, turn] + np.r_[turn, 0]) / 2
    w = np.r_[0, np.cumsum(length / length.sum() + 1.1 * share / max(share.sum(), 1e-9))]
    return np.column_stack([np.interp(np.linspace(0, w[-1], n), w, p[:, k]) for k in range(3)])


def over(a, high, b, n=5):
    """A curve from a to b that passes through a high point halfway."""
    a, high, b = V(*a), V(*high), V(*b)
    hub, t = 2 * high - (a + b) / 2, np.linspace(0, 1, 40)[:, None]
    return bend(a * (1 - t) ** 2 + hub * 2 * t * (1 - t) + b * t * t, n)


def web(m, rows, tones, uv=None, *, flip=False, group=None):
    """Skin a grid of points. The front faces along x across, or away from it when flipped."""
    rows, tones = np.asarray(rows, float), np.asarray(tones, float)
    tones = np.broadcast_to(tones, rows.shape)
    for i in range(len(rows) - 1):
        for j in range(rows.shape[1] - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if flip:
                q.reverse()
            if np.linalg.norm(rows[q[0]] - rows[q[2]]) > np.linalg.norm(rows[q[1]] - rows[q[3]]) * 1.02:
                q = q[1:] + q[:1]
            for t in (q[:3], [q[0], q[2], q[3]]):
                p = [rows[k] for k in t]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 4e-11:
                    m.face(p, [tones[k] for k in t], uv=None if uv is None else [uv[k] for k in t], smooth=group)
    return m


def stem(m, points, r0, r1, tones, *, n=5, steps=3):
    """A tapering stalk through the points, open at both ends."""
    path = catmull(points, steps) if len(points) > 2 else np.array([V(*p) for p in points])
    t = np.linspace(0, 1, len(path))
    m.pipe(path, r0 + (r1 - r0) * t, list(ramp(t, [(k / (len(tones) - 1), q) for k, q in enumerate(tones)])), n, caps=False)
    return path


# Painted sheet


def leaf_art():
    """A full-width leaf. Panels between the veins swell towards the light, and the margin is pale."""
    p, rng = Paint(96, 160, bg="d6dbc8"), Random(41)
    t = np.linspace(0, 1, 7)
    side_vein = lambda s, y: np.column_stack((48 + s * 49 * t, y - 7 * t - 27 * t**1.6))
    ends = np.linspace(172, 18, 9)
    for s in (-1, 1):
        for lo, hi in pairwise(ends):
            a, b = side_vein(s, lo + 4 * s), side_vein(s, hi + 4 * s)
            p.poly([*a, *(0.5 * a + 0.5 * b)[::-1]], "e6ebd6")
            p.poly([*(0.5 * a + 0.5 * b), *b[::-1]], "c6ceb6")
    for _ in range(26):
        x, y, r = rng.uniform(4, 92), rng.uniform(6, 154), rng.uniform(3, 9)
        p.oval((x - r, y - r * 1.5, x + r, y + r * 1.5), rng.choice(("dfe5cd", "ccd4bd", "d9e0ca")))
    soft(p, 2.2)
    shade(p, "b9c4ac", "ffffff", 0.5)
    for s in (-1, 1):
        for y in ends:
            v = side_vein(s, y + 4 * s)
            p.line(v + (0, 1.5), "b4c0a2", 1.1)
            p.line(v, "f3f7dc", 1.25)
        x = 48 + s * 47
        p.poly([(x, 0), (x - s * 3.4, 0), (x - s * 2.4, 80), (x - s * 4, 160), (x + s, 160), (x + s, 0)], "f6fae2")
    p.poly([(50, 160), (52.4, 160), (49, 4), (48, 4)], "a9b697")
    p.poly([(45, 160), (50.4, 160), (48.5, 2), (47.5, 2)], "fbfde4")
    return p.im


def petal_art():
    """Fine streaks fanning from a petal's claw, for the yellow and orange flowers."""
    p, rng = Paint(64, 96, bg="efede4"), Random(23)
    for _ in range(70):
        x, l = rng.uniform(-30, 30), rng.uniform(0.35, 1.0)
        p.line([(32 + x * 0.35, 96), (32 + x * (0.35 + 0.65 * l), 96 - 92 * l)], rng.choice(("dcd6c2", "e2dccb", "ffffff", "d6cfb8", "f8f6ee")), rng.uniform(0.7, 2.0))
    soft(p, 0.7)
    shade(p, "e6dcc0", "ffffff", 0.6)
    p.poly([(0, 0), (64, 0), (64, 5), (32, 3), (0, 5)], "ffffff")
    for x, k in ((0, 1), (64, -1)):
        p.poly([(x, 0), (x + 3.5 * k, 0), (x + 2.5 * k, 70), (x, 90)], "fdfcf6")
    return p.im


def palm_art():
    """A lobed vine leaf seen flat. The veins fan out from its stalk at (64, 96)."""
    p, rng = Paint(128, 128, bg="cfd6bf"), Random(31)
    o = V(64, 96)
    ray = lambda a: V(sin(a), -cos(a))
    lobes = [(a * pi / 180, r) for a, r in ((0, 92), (66, 80), (-66, 80), (126, 60), (-126, 60))]
    for a, r in lobes:
        # Each lobe is pale along its ridge and falls into shade towards the next.
        p.poly([o, o + ray(a - 0.3) * r * 0.9, o + ray(a) * r * 1.2, o + ray(a + 0.3) * r * 0.9], "e2e8d2")
        p.poly([o, o + ray(a + 0.36) * r * 1.1, o + ray(a + 0.62) * r * 1.1], "b9c3a8")
    for _ in range(60):
        x, y, r = rng.uniform(0, 128), rng.uniform(0, 128), rng.uniform(2, 6)
        p.oval((x - r, y - r, x + r, y + r), rng.choice(("dbe2ca", "c4ccb3", "d3dac3")))
    soft(p, 2.4)
    for a, r in lobes:
        for k in range(1, 6):
            q = o + ray(a) * r * (0.13 + 0.16 * k)
            for side in (-1, 1):
                e = q + ray(a + side * 0.78) * r * (0.34 - 0.035 * k)
                hub = (q + e) / 2 + ray(a) * 1.4
                p.line([q + (0.8, 0.9), hub + (0.8, 0.9), e + (0.8, 0.9)], "aab59a", 0.9)
                p.line([q, hub, e], "eff4dc", 0.95)
    for a, r in lobes:
        s, e = ray(a + pi / 2), o + ray(a) * r
        p.poly([o - s * 2.6 + (1, 1.2), o + s * 2.6 + (1, 1.2), e + (1, 1.2)], "a4b094")
        p.poly([o - s * 2.3, o + s * 2.3, e], "f8fbe6")
    p.oval((60, 92, 68, 100), "f8fbe6")
    return p.im


def cabbage_art():
    """Thick pale ribs that fork, over a puckered blade."""
    p, rng = Paint(128, 160, bg="cadbb2"), Random(7)
    for _ in range(150):
        x, y, r = rng.uniform(0, 128), rng.uniform(0, 160), rng.uniform(3, 8)
        p.oval((x - r, y - r, x + r, y + r), rng.choice(("d8e6c0", "bccfa4", "c6d8ae", "d2e2ba")))
    soft(p, 1.6)
    shade(p, "e2ecc4", "ffffff", 0.75)

    def rib(a, b, w, depth, bend):
        a, b = V(*a), V(*b)
        q = [a + (b - a) * k + V(-(b - a)[1], (b - a)[0]) * bend * sin(pi * k) for k in np.linspace(0, 1, 6)]
        for u, v, k in zip(q, q[1:], np.linspace(1, 0.45, 5)):
            p.line([u + (0.8, 1.2), v + (0.8, 1.2)], "9db384", w * k)
        for u, v, k in zip(q, q[1:], np.linspace(1, 0.45, 5)):
            p.line([u, v], "f1f7d6", w * k)
        if depth:
            for k, turn in ((2, -0.5), (3, 0.45), (4, -0.3)):
                d = (b - a) * (0.34 if depth == 2 else 0.4)
                rib(q[k], q[k] + V(d[0] * cos(turn) - d[1] * sin(turn), d[0] * sin(turn) + d[1] * cos(turn)), w * 0.5, depth - 1, 0.06)

    for i, y in enumerate((150, 126, 101, 76, 52)):
        for s in (-1, 1):
            rib((64, y + 5 * s), (64 + s * (62 - 5 * i), y - 40 + 4 * i), 3.2 - 0.35 * i, 2 if i < 4 else 1, 0.1 * s)
    p.poly([(57, 160), (73.5, 160), (69.5, 110), (67.4, 60), (66, 8), (64, 8)], "a3b88a")
    p.poly([(55.5, 160), (71, 160), (67.6, 110), (66, 60), (65, 4), (63.4, 4), (62.4, 60), (60.4, 110)], "f6fae0")
    for x, s in ((0, 1), (128, -1)):
        p.poly([(x, 0), (x + s * 5, 0), (x + s * 3.5, 60), (x + s * 5, 160), (x, 160)], "eef6cf")
    p.poly([(0, 0), (128, 0), (128, 4), (0, 5)], "eef6cf")
    return p.im


def pad_art():
    """A floating leaf from above: forked veins, a paler edge and a wet shine."""
    p, rng = Paint(176, 176, bg="c9d3bd"), Random(19)
    o = V(88, 88)
    ray = lambda a: V(sin(a), cos(a))
    for r, tone in ((88, "e4ecd2"), (82, "d7e0c6"), (66, "cbd5bd"), (44, "bfcab1"), (24, "b0bca3")):
        p.oval((88 - r, 88 - r, 88 + r, 88 + r), tone)
    for i in range(46):
        a, r = rng.uniform(0, tau), rng.uniform(16, 80)
        q = o + ray(a) * r
        p.poly([q - ray(a) * 15, q + ray(a + pi / 2) * 3.4, q + ray(a) * 15, q - ray(a + pi / 2) * 3.4], rng.choice(("d2dcc2", "c2cdb4", "cdd8bb")))
    soft(p, 2.6)
    # Broad soft shine, broken by the veins.
    shine = Image.new("L", p.im.size, 0)
    d = ImageDraw.Draw(shine)
    for a0, a1, r0, r1, k in ((3.5, 4.5, 44, 66, 225), (4.68, 5.1, 49, 67, 190), (0.5, 1.15, 54, 70, 170), (2.2, 2.6, 36, 51, 150), (5.5, 5.75, 30, 43, 150)):
        a = np.linspace(a0, a1, 12)
        ring = [o + ray(q) * (r0 + 4 * sin(5 * q)) for q in a] + [o + ray(q) * (r1 + 3 * sin(4 * q)) for q in a[::-1]]
        d.polygon([tuple(v * 3) for v in ring], k)
    p.im.paste("#fbfffb", mask=shine.filter(ImageFilter.GaussianBlur(6)))
    for i in range(17):
        a = (i + 0.5) * tau / 17 + rng.uniform(-0.05, 0.05)
        fork, wide = rng.uniform(34, 46), rng.uniform(0.07, 0.1)
        rays = [(1.0, 0.0, 5, fork), (0.72, wide, fork - 2, 86), (0.72, -wide, fork - 2, 85)]
        for k, turn, r0, r1 in rays:
            q = [o + ray(a + turn * smooth(0, 1, t)) * (r0 + (r1 - r0) * t) for t in np.linspace(0, 1, 6)]
            for dark in (1, 0):
                for t, (u, v) in enumerate(pairwise(q)):
                    w = (2.0 if turn == 0 else 1.5) * (1 - 0.13 * t) * k
                    side = ray(a + pi / 2) * (0.9 if dark else 0)
                    p.line([u + side, v + side], "adbb9e" if dark else "ecf4d4", w)
    p.oval((83, 83, 93, 93), "f2f7dc")
    for x, y, r in ((118, 60, 4.2), (125, 69, 2.2), (57, 108, 3.4), (104, 132, 2.8), (52, 62, 2.4)):
        p.oval((x - r, y - r * 0.9, x + r, y + r), "9fb191")
        p.oval((x - r * 0.86, y - r * 0.8, x + r * 0.86, y + r * 0.72), "dfeee0")
        p.oval((x - r * 0.6, y - r * 0.66, x - r * 0.02, y - r * 0.1), "ffffff")
    return p.im


def clay_art():
    """Terracotta with throwing lines, damp at the foot and a chalky bloom. It repeats across."""
    w, h = 384, 96
    p, rng = Paint(w, h, bg="cf7447"), Random(3)
    for _ in range(110):
        x, y, l = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(30, 120)
        for k in (-w, 0, w):
            p.line([(x + k, y), (x + l / 2 + k, y + rng.uniform(-0.5, 0.5)), (x + l + k, y)], rng.choice(("c86b40", "d67d50", "c4683f", "da8457")), rng.uniform(0.7, 2.6))
    soft(p, 1.0)
    shade(p, "d9b9a8", "ffffff", 0.45)
    bloom = Image.new("L", p.im.size, 0)
    d = ImageDraw.Draw(bloom)

    def dab(x, y, rx, ry, k):
        for q in (-w, 0, w):
            d.ellipse([3 * v for v in (x - rx + q, y - ry, x + rx + q, y + ry)], k)

    # Lime gathers in a ragged tide line above the foot and under the rim, brushed on thinly.
    for i in range(170):
        x = i * w / 170 + rng.uniform(-3, 3)
        tide = h * (0.82 + 0.05 * sin(3 * tau * x / w + 1) + 0.04 * sin(7 * tau * x / w))
        dab(x, tide + rng.uniform(-3, 9), rng.uniform(3, 11), rng.uniform(1, 3.6), rng.randint(90, 200))
        if rng.random() < 0.5:
            dab(x, h * 0.3 + rng.uniform(-4, 7) + 5 * sin(4 * tau * x / w), rng.uniform(4, 14), rng.uniform(0.8, 2.6), rng.randint(50, 150))
    bloom = bloom.filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(bloom)
    for _ in range(70):
        # Dry-brush streaks follow the wheel.
        x, y, l = rng.uniform(0, w), h * rng.choice((rng.uniform(0.62, 0.98), rng.uniform(0.2, 0.42))), rng.uniform(5, 26)
        for q in (-w, 0, w):
            d.line([3 * (x + q), 3 * y, 3 * (x + l + q), 3 * (y + rng.uniform(-0.6, 0.6))], rng.randint(70, 150), rng.randint(1, 3))
    p.im.paste("#f6dfc8", mask=bloom.filter(ImageFilter.GaussianBlur(1.6)))
    p.d = ImageDraw.Draw(p.im)
    for _ in range(26):
        x, y = rng.uniform(4, w - 4), rng.uniform(4, h - 4)
        p.poly([(x, y), (x + rng.uniform(1, 3), y + rng.uniform(-1, 1)), (x + rng.uniform(0, 2), y + rng.uniform(1, 2.4))], rng.choice(("b45a35", "e59a6e", "a9512f")))
    return p.im


def soil_art():
    """Crumbled earth with a few pale stones and stalks."""
    p, rng = Paint(128, 128, bg="4a3127"), Random(12)
    for i in range(620):
        x, y = rng.uniform(-2, 130), rng.uniform(-2, 130)
        r = rng.uniform(1.2, 5.2) if i < 260 else rng.uniform(0.7, 2.2)
        ring = [(x + r * rng.uniform(0.7, 1.1) * cos(a), y + r * rng.uniform(0.6, 0.95) * sin(a)) for a in np.arange(6) * tau / 6]
        tone = rng.choice(("5b3d2f", "4f342a", "6a4837", "402a22", "553a2d", "745140"))
        p.poly([(a + 0.6, b + 0.9) for a, b in ring], "33211b")
        p.poly(ring, tone)
        p.line(ring[3:6], tint(tone, 1.24), 0.6)
    for _ in range(15):
        x, y, r = rng.uniform(4, 124), rng.uniform(4, 124), rng.uniform(1.2, 2.4)
        p.oval((x - r, y - r * 0.7, x + r, y + r * 0.8), "8d7663")
        p.oval((x - r * 0.8, y - r * 0.65, x + r * 0.5, y + r * 0.2), "c4ae93")
    for _ in range(9):
        x, y, a = rng.uniform(4, 124), rng.uniform(4, 124), rng.uniform(0, tau)
        p.line([(x, y), (x + 5 * cos(a), y + 5 * sin(a))], "b08a52", 0.9)
    return p.im


def moss_art():
    return felt().convert("RGB").resize((384, 384), Image.Resampling.BICUBIC)


def stone_art():
    """Broad gouache strokes, a bedding seam or two and small chips."""
    p, rng = Paint(256, 128, bg="d2d2d3"), Random(29)
    for scale, count in ((0.5, 26), (0.22, 60), (0.09, 90)):
        for _ in range(count):
            a = V(rng.uniform(-30, 250), rng.uniform(0, 128))
            b = a + V(rng.uniform(50, 150) * scale, rng.uniform(-22, 14) * scale)
            streak(p.d, a * 3, b * 3, 3 * 128 * scale * rng.uniform(0.04, 0.2), "#" + rng.choice(("dcdcdc", "c5c5c9", "e6e4df", "b9b9c1", "d9d4cc", "cbcdd3")))
    for _ in range(30):
        x, y, r = rng.uniform(4, 250), rng.uniform(4, 124), rng.uniform(1.5, 4)
        p.poly([(x, y), (x + r * 1.5, y - r * 0.4), (x + r * 1.1, y + r * 0.7)], "a9a9b2")
        p.poly([(x + 0.5, y + 1.1), (x + r * 1.6, y + 0.5), (x + r * 1.1, y + r)], "eeece6")
    for x, y in ((40, 24), (150, 70), (212, 20)):
        q = V(x, y)
        for _ in range(4):
            r = q + V(rng.uniform(3, 9), rng.uniform(4, 12))
            p.line([q + (1, 0.6), r + (1, 0.6)], "f0eee9", 1.3)
            p.line([q, r], "8f8f9b", 0.9)
            q = r
    return p.im


def metal_art():
    """Old enamel paint: soft runs, scuffs at the edges and a few pale chips. It repeats across."""
    w, h = 256, 80
    p, rng = Paint(w, h, bg="d3d8d8"), Random(17)
    for _ in range(90):
        x, y, l = rng.uniform(0, w), rng.uniform(-10, h), rng.uniform(10, 46)
        for k in (-w, 0, w):
            p.line([(x + k, y), (x + k + rng.uniform(-1, 1), y + l)], rng.choice(("dfe5e4", "c6cccd", "cdd4d4", "e4e8e4")), rng.uniform(1.5, 6))
    soft(p, 2.2)
    shade(p, "c3c8ca", "ffffff", 0.5)
    for _ in range(46):
        x, y = rng.uniform(0, w), rng.choice((rng.uniform(0, 9), rng.uniform(h - 14, h), rng.uniform(0, h)))
        a, l = rng.uniform(-0.5, 0.5), rng.uniform(1.5, 6)
        p.line([(x, y), (x + l * cos(a), y + l * sin(a))], rng.choice(("f3f4ee", "eceee8", "b1b9ba")), rng.uniform(0.6, 1.5))
    for _ in range(12):
        x, y, r = rng.uniform(4, w - 4), rng.uniform(h * 0.55, h - 2), rng.uniform(0.6, 1.5)
        p.oval((x - r, y - r, x + r, y + r * 1.4), "adb5b6")
        p.oval((x - r * 0.8, y - r * 0.8, x + r * 0.6, y + r * 0.9), "f3f4ee")
    return p.im


def soft(p, r):
    """Blur what is painted so far, by r pixels of the finished sheet."""
    p.im = p.im.filter(ImageFilter.GaussianBlur(r * p.scale))
    p.d = ImageDraw.Draw(p.im)


def shade(p, low, high, reach):
    """Glaze the lower part of a cell, fading out at `reach` of its height."""
    w, h = p.im.size
    k = np.clip((1 - np.linspace(0, 1, h)) / reach, 0, 1)[:, None]
    band = (rgb(low) * (1 - k) + rgb(high) * k).astype("uint8")
    p.im = ImageChops.multiply(p.im, Image.fromarray(band.reshape(h, 1, 3)).resize((w, h)))
    p.d = ImageDraw.Draw(p.im)


CELLS = {"leaf": leaf_art, "petal": petal_art, "palm": palm_art, "cabbage": cabbage_art, "pad": pad_art, "clay": clay_art, "soil": soil_art, "moss": moss_art, "stone": stone_art, "metal": metal_art}


@lru_cache(None)
def cell(name):
    return CELLS[name]()


class Art:
    """The swatches one model needs, packed on a small sheet.

    "wild" is the shared petal and leaf wash that wildleaf.py paints with. The
    north-west corner stays white for plain colours.
    """

    def __init__(self, *names):
        self.at = {}
        ims = {n: veins().im if n == "wild" else cell(n) for n in names}
        wide = max(256, max(i.width // 3 for i in ims.values()) + 8)
        x, y, high = (0, 0, 0) if "wild" in names else (20, 4, 20)
        for n in sorted(names, key=lambda n: (n != "wild", -ims[n].height)):
            w, h = ims[n].width // 3, ims[n].height // 3
            pad = 0 if n == "wild" else 4
            if x + w + 2 * pad > wide:
                x, y, high = 0, y + high, 0
            self.at[n] = (x + pad, y + pad, w, h)
            x, high = x + w + 2 * pad, max(high, h + 2 * pad)
        self.size, self.ims = (wide, y + high), ims

    def image(self):
        sheet = Image.new("RGB", self.size, "white")
        for n, (x, y, w, h) in self.at.items():
            im = self.ims[n].resize((w, h), Image.Resampling.LANCZOS)
            if n != "wild":
                # Bleed the edges so distant views don't pick up white.
                sheet.paste(im.resize((w + 8, h + 8)), (x - 4, y - 4))
            sheet.paste(im, (x, y))
        return sheet.quantize(224, dither=Image.Dither.NONE)

    def uv(self, name, s, t):
        """Texture point s across and t up a swatch, both from 0 to 1."""
        x, y, w, h = self.at[name]
        s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
        return np.stack((x + 0.7 + s * (w - 1.4), y + 0.7 + (1 - t) * (h - 1.4)), axis=-1)


# Leaves, stems and petals

OVAL = ((0, 0.1), (0.1, 0.5), (0.28, 0.9), (0.48, 1.0), (0.7, 0.82), (0.88, 0.42), (1, 0))
LANCE = ((0, 0.18), (0.2, 0.62), (0.45, 1.0), (0.7, 0.8), (0.9, 0.32), (1, 0))


def leafy(m, path, width, tone, *, outline=OVAL, across=2, fold=0.3, curl=0.0, roll=0.0, twist=0.0, ruffle=0.0, waves=3.0, phase=0.0, belly=0.0, base=0.7, tip=1.18, swatch="leaf", crease=True):
    """A leaf laid along a path. The midrib is a valley, crisp by default, with the halves raised by fold radians."""
    path = np.asarray(path, float)
    along = np.gradient(path, axis=0)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    t = t / t[-1]
    flat = (path[-1] - path[0]) * V(1, 0, 1)
    level = unit(np.cross(Y, flat if np.linalg.norm(flat) > 1e-6 else Z))
    w = width / 2 * np.interp(t, *zip(*outline))
    f = np.linspace(-1, 1, across + 1)
    rows, tones = [], []
    for p, d, k, q in zip(path, along, w, t):
        d = unit(d)
        s = unit(level - d * (level @ d))
        n, r = np.cross(d, s), roll + twist * q
        s, n = s * cos(r) + n * sin(r), n * cos(r) - s * sin(r)
        lift = np.abs(f) * sin(fold) - curl * f**2 + ruffle * min(1, 2.2 * q) * np.abs(f) ** 1.5 * np.sin(tau * waves * q + phase + 2.1 * (f > 0))
        rows.append(p + (s * (f * cos(fold))[:, None] + n * lift[:, None]) * k - d * (belly * width * q**3 * f**2)[:, None])
        c = rgb(tone) * (base + (tip - base) * q**0.7)
        tones.append(c * (1 - 0.055 * f + 0.05 * np.abs(f))[:, None])
    uv = m.paint.uv(swatch, *np.meshgrid(0.5 + 0.5 * f, t))
    rows, tones, hub = np.array(rows), np.array(tones), across // 2
    for a, b in ((0, hub + 1), (hub, across + 1)) if crease else ((0, across + 1),):
        web(m, rows[:, a:b], tones[:, a:b], uv[:, a:b], group=object())
    return path


def petals(m, at, axis, r, width, count, outline, colours, *, turn=0.0, fold=0.15, notch=0.0, vary=0.05, droop=0.0, wash=None):
    """A whorl of cupped petals. outline lists (reach, height, breadth) from the heart out."""
    B = basis(axis)
    f = np.array([-1.0, 0.0, 1.0])
    for i in range(count):
        a = turn + i * tau / count + 0.05 * sin(i * 3.1)
        d, s = B @ [cos(a), sin(a), 0], B @ [-sin(a), cos(a), 0]
        size, sag = 1 + vary * sin(i * 4.7 + turn), droop * sin(i * 2.3 + turn)
        rows, tones, uv = [], [], []
        for k, (reach, high, broad) in enumerate(outline):
            last = k == len(outline) - 1
            pull = np.array([0, notch, 0]) * last
            rows.append(at + (d * (reach - pull)[:, None] + axis * (high + sag * reach**2) + (s * f[:, None] * broad + axis * (np.abs(f) * fold * broad)[:, None]) * width / r) * r * size)
            tones.append(rgb(colours[k]) * np.array([1.0, 0.97 if k else 1.0, 0.95])[:, None])
            q = k / (len(outline) - 1)
            uv.append(np.column_stack((138 + 35 * f, np.full(3, 125 - 121 * q))) if wash == "wild" else m.paint.uv(wash, 0.5 + 0.5 * f, q) if wash else None)
        web(m, rows, tones, np.array(uv) if wash else None, group=object())


def calyx(m, at, axis, r, h, tone):
    """The green cup behind a flower, narrowing to its stalk."""
    m.lathe(at - axis * h, [(r * 0.22, 0.0, tint(tone, 0.8)), (r * 0.8, h * 0.5, tone), (r, h * 1.05, tint(tone, 1.2))], 6, tone, axis=axis, smooth=True, caps=False)


# Wild tufts. Scenes repeat these dozens of times, so they are light and have no texture.


def grass(m, path, width, tones, *, roll=0.0, bulge=0.55):
    """A tapered blade two vertices wide, shaded as if it were gently folded."""
    path = np.asarray(path, float)
    path[:, 1] = np.maximum(path[:, 1], 0.0)
    along = np.gradient(path, axis=0)
    level = unit(np.cross(Y, (path[-1] - path[0]) * V(1, 0, 1)))
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    t = t / t[-1]
    w = width / 2 * np.interp(t, [0, 0.3, 0.6, 0.85, 1], [0.42, 0.96, 1, 0.56, 0])
    rows, norms, c = [], [], ramp(t, tones)
    for i, (p, d, k) in enumerate(zip(path, along, w)):
        d = unit(d)
        s = unit(level - d * (level @ d)) if i else level
        n = unit(np.cross(d, s))
        r = roll * min(1, 3 * t[i])
        s, n = s * cos(r) + n * sin(r), n * cos(r) - s * sin(r)
        rows.append((p - s * k, p + s * k))
        norms.append((unit(n - s * bulge), unit(n + s * bulge)))
    for i in range(len(rows) - 1):
        (a, b), (e, f), (u, v), (x, y) = rows[i], rows[i + 1], norms[i], norms[i + 1]
        if w[i + 1]:
            m.face([a, e, f, b], [c[i], c[i + 1], c[i + 1] * 0.94, c[i] * 0.94], norm=[u, x, y, v])
        else:
            m.face([a, e, b], [c[i], c[i + 1], c[i] * 0.94], norm=[u, unit(x + y), v])


def tuft(m, crown, blades, n):
    """Blades from one crown. Each lists its tip, width, climb above the straight line, and tones."""
    for i, (tip, width, climb, tones) in enumerate(blades):
        d = heading(np.arctan2(tip[0] - crown[0], tip[2] - crown[2]))
        root = crown + d * 0.016
        high = root * 0.62 + V(*tip) * 0.38 + Y * climb
        grass(m, over(root, high, tip, n), width, tones, roll=0.45 * sin(i * 2.4))


def tussock():
    """Broad arching blades from one crown."""
    m = Bench(ao=0, rough=0.86)
    mint = [(0, "31513a"), (0.3, "557734"), (0.62, "80a04a"), (0.86, "7cc48c"), (1, "93e4b8")]
    lime = [(0, "3a5024"), (0.35, "648430"), (0.7, "93b448"), (1, "c3df76")]
    tuft(m, V(0.0146, 0, -0.1207), [
        ((-0.2437, 0.336, -0.0682), 0.054, 0.13, mint),
        ((0.2437, 0.315, -0.2195), 0.05, 0.13, mint),
        ((0.215, 0.35, -0.06), 0.048, 0.11, mint),
        ((-0.0304, 0.214, 0.2731), 0.056, 0.13, lime),
        ((-0.1814, 0.072, -0.2731), 0.05, 0.1, lime),
        ((-0.152, 0.35, 0.02), 0.052, 0.09, lime),
        ((0.112, 0.25, 0.105), 0.05, 0.12, mint),
        ((-0.118, 0.25, 0.14), 0.046, 0.13, mint),
        ((-0.12, 0.31, -0.2), 0.046, 0.1, mint),
        ((0.07, 0.34, -0.25), 0.048, 0.1, lime),
        ((0.036, 0.391, -0.05), 0.05, 0.04, lime),
        ((-0.056, 0.378, -0.11), 0.048, 0.05, mint),
        ((0.18, 0.12, 0.01), 0.04, 0.09, lime),
    ], 6)
    return m


def wildflower():
    """Three orange blooms over folded blue-green leaves with mint and gold tips."""
    m = Bench(ao=0.03, soft=40, rough=0.8)
    crown = V(0.0184, 0, 0.0399)
    mint = [(0, "1f4744"), (0.35, "337463"), (0.75, "5aa788"), (1, "93dfb4")]
    gold = [(0, "1f4744"), (0.35, "3a7355"), (0.7, "86a158"), (1, "e6c76c")]
    tuft(m, crown, [
        ((-0.2203, 0.108, 0.3471), 0.074, 0.1, mint),
        ((0.1618, 0.225, -0.3471), 0.06, 0.1, mint),
        ((-0.2972, 0.385, 0.0239), 0.06, 0.12, gold),
        ((0.2946, 0.24, -0.1862), 0.06, 0.11, gold),
        ((-0.1, 0.36, 0.2), 0.066, 0.08, mint),
        ((0.05, 0.4, 0.27), 0.054, 0.1, gold),
        ((0.16, 0.3, 0.17), 0.058, 0.1, mint),
        ((-0.13, 0.31, -0.15), 0.058, 0.1, mint),
    ], 5)
    tones = ["a8430f", "f08a24", "ffa742", "ffcb7c"]
    outline = [(0.12, 0.0, 0.34), (0.5, 0.13, 0.84), (0.84, 0.19, 1.0), (1.0, 0.13, 0.6)]
    for i, (p, face, r) in enumerate((((-0.018, 0.34, 0.082), V(-0.3, 0.62, 0.75), 0.082), ((0.156, 0.548, -0.006), V(-0.12, 0.72, 0.68), 0.09), ((0.216, 0.49, -0.108), V(0.52, 0.66, 0.42), 0.083))):
        p, axis = V(*p), unit(face)
        stem(m, [crown + V(0.005 * i - 0.005, 0.005, 0.003), crown * 0.5 + p * V(0.5, 0.56, 0.5) - axis * V(0.045, 0, 0.045), p - axis * 0.012], 0.0068, 0.005, ["2a5a3c", "4c8a50", "6fae60"], n=3, steps=2)
        petals(m, p, axis, r, r * 0.42, 7, outline, tones, turn=i * 0.4, fold=-0.16, notch=0.07)
        m.lathe(p - axis * r * 0.02, [(r * 0.22, 0.0, "b5561a"), (r * 0.25, r * 0.12, "f0a92c"), (r * 0.13, r * 0.24, "ffe08a"), (0.0, r * 0.25, "ffd766")], 6, "ffd766", axis=axis, smooth=True, caps=False)
        calyx(m, p, axis, r * 0.26, r * 0.2, "6fa650")
    return m


def toadstool():
    """A scarlet cap with a soft lip, cream gills, raised flecks and a skirt."""
    m = Bench(ao=0.03, soft=70, rough=0.6)

    def wave(a, r, y):
        k = np.clip(r / 0.13, 0, 1) ** 3
        return r * (1 + 0.016 * np.sin(3 * a + 0.6) * k), y + 0.006 * k * np.sin(2 * a + 2.2)

    cap = Turned(even(curve([(0.1275, 0.2085), (0.1305, 0.2175), (0.124, 0.2405), (0.105, 0.2705), (0.07, 0.301), (0.034, 0.3165), (0.0, 0.3205)], 6), 9, 1.2), wave)

    def scarlet(a, s, p, q):
        r = np.hypot(p[..., 0], p[..., 2]) / 0.13
        c = ramp(r, [(0, "e8442a"), (0.55, "dc3322"), (0.84, "c92724"), (0.94, "dd5a44"), (1, "f2ac8e")])
        c = lay(c, "ff9660", 0.45 * smooth(0.1, 0.9, np.cos(a + 0.6)) * smooth(0.95, 0.3, r))
        return c * (1 + 0.05 * mottle(p, 26, 4))[..., None]

    cap.draw(m, 24, scarlet)

    def gills(a, s, p, q):
        r = np.hypot(p[..., 0], p[..., 2]) / 0.13
        c = ramp(r, [(0.2, "a98a62"), (0.55, "d9c096"), (0.9, "f8e8c6"), (1, "f2ac8e")])
        fold = np.arange(a.shape[1]) % 2 == 1
        return c * np.where((r < 0.93) & fold[None, :], 0.7, 1.0)[..., None]

    Turned(np.array([(0.026, 0.236), (0.114, 0.211), (0.1275, 0.2085)]), wave).draw(m, 48, gills)
    leg = Turned(np.array([(0.0, 0.0), (0.037, 0.0), (0.043, 0.016), (0.0395, 0.052), (0.031, 0.125), (0.027, 0.236)]), lambda a, r, y: (r * (1 + 0.04 * np.sin(2 * a + 25 * y)), y))
    leg.draw(m, 11, lambda a, s, p, q: lay(ramp(p[..., 1], [(0, "a8814f"), (0.02, "dcbd88"), (0.09, "f3dfb3"), (0.2, "fcefce"), (0.236, "cdb083")]), "c9a56c", 0.35 * smooth(0.2, 0.7, mottle(p, 40, 3))))
    skirt = Turned(np.array([(0.028, 0.173), (0.042, 0.163), (0.0545, 0.1395), (0.05, 0.1395), (0.03, 0.158)]), lambda a, r, y: (r * (1 + 0.05 * np.sin(4 * a) * (r > 0.045)), y + 0.0045 * np.sin(4 * a + 1) * (r > 0.045)))
    skirt.draw(m, 16, lambda a, s, p, q: ramp(s, [(0, "e5cc9a"), (0.35, "fff3d6"), (0.6, "fffaea"), (0.68, "e8cf9f"), (1, "a98a5c")]))
    rng = Random(11)
    for i, (a, r) in enumerate(((0.35, 0.0), (0.2, 0.052), (1.5, 0.06), (2.9, 0.054), (4.15, 0.062), (5.35, 0.056), (0.8, 0.096), (2.05, 0.102), (3.4, 0.098), (4.75, 0.102), (5.8, 0.1))):
        s = np.interp(-r, -cap.p[2:, 0], cap.s[2:])
        p, w = cap.point(a, s, -0.0005), cap.normal(a, s)
        size = (0.018 if i == 0 else 0.0145 if r < 0.08 else 0.0112) * rng.uniform(0.9, 1.15)
        fleck(m, p, w, size, rng)
    return m


def fleck(m, at, axis, size, rng):
    """A crumb of veil stuck to the cap. It brings its own normals, so it leaves no smudge."""
    B, n = basis(axis), 7
    a = np.arange(n) * tau / n + rng.uniform(0, 1)
    k = np.array([rng.uniform(0.82, 1.14) for _ in a])
    ring = [at + B @ V(cos(q) * size * j, sin(q) * size * j * 0.86, 0) for q, j in zip(a, k)]
    top = [at + B @ V(cos(q) * size * j * 0.68, sin(q) * size * j * 0.58, size * 0.32) for q, j in zip(a, k)]
    out = [unit(B @ V(cos(q), sin(q), 0.9)) for q in a]
    for i in range(n):
        j = (i + 1) % n
        m.face([ring[i], ring[j], top[j], top[i]], ["dfbd8c", "dfbd8c", "fff2d4", "fff2d4"], norm=[out[i], out[j], unit(out[j] + axis * 1.5), unit(out[i] + axis * 1.5)])
    m.face(top, "fffaea", norm=[unit(q + axis * 3) for q in out])


# Pots, tubs and earth


def wrap(m, form, n, swatch, colour, lo=0.0, hi=1.0, *, v=(0.0, 1.0)):
    """Skin a turned form with a swatch wound once around it. The join is at the back."""
    s = np.unique(np.r_[lo, form.s[(form.s > lo + 1e-6) & (form.s < hi - 1e-6)], hi])
    A, S = np.meshgrid(pi + np.arange(n + 1) * tau / n, s)
    P = form.point(A, S)
    tones = np.clip(colour(A, S, P, form.normal(A, S)), 0, 255) if callable(colour) else rgb(colour)
    uv = m.paint.uv(swatch, (A - pi) / tau, v[0] + (S - lo) / (hi - lo) * (v[1] - v[0]))
    web(m, P, tones, uv, flip=True)


def earth(m, x, z, r, y, mound, seed):
    """Soil heaped a little towards the middle, with a few loose crumbs."""
    rng, n = Random(seed), 20
    a = np.arange(n + 1) * tau / n
    rows, tones, uv = [], [], []
    for k, q in enumerate((1.0, 0.74, 0.42, 0.0)):
        bump = np.array([rng.uniform(-1, 1) for _ in range(n)])
        bump = np.r_[bump, bump[0]] * (0.0 if q in (0.0, 1.0) else 0.09) * mound
        rows.append(np.column_stack((x + r * q * np.sin(a), y + mound * (1 - q**2) + bump, z + r * q * np.cos(a))))
        tones.append(np.broadcast_to(rgb("ffffff") * (0.62, 0.92, 1.0, 1.0)[k], (n + 1, 3)))
        uv.append(m.paint.uv("soil", 0.5 + 0.48 * q * np.sin(a), 0.5 + 0.48 * q * np.cos(a)))
    web(m, rows, tones, np.array(uv), flip=True, group="soil")
    for _ in range(9):
        b, q = rng.uniform(0, tau), r * rng.uniform(0.35, 0.88)
        k = r * rng.uniform(0.035, 0.07)
        m.lathe(V(x + q * sin(b), y + mound * (1 - (q / r) ** 2) - k * 0.35, z + q * cos(b)), [(k, 0.0, "4a3126"), (k * 0.8, k * 0.75, "7b5946"), (0.0, k * 1.1, "8d6a54")], 5, "6a4837", phase=b, smooth=True, caps=False)


POT = fillet([(0.0, 0.0), (0.176, 0.0), (0.1825, 0.012), (0.2475, 0.268), (0.271, 0.271), (0.2845, 0.286), (0.284, 0.334), (0.273, 0.357), (0.254, 0.355), (0.243, 0.33), (0.2385, 0.3)], [0, 0.006, 0.004, 0, 0.012, 0.012, 0.014, 0.012, 0.012, 0.01, 0], 2)


def clay_pot(m, x, z, profile=POT, *, n=30, rim=0.268, soil=(0.241, 0.318, 0.022), wide=0.2845, seed=2):
    """Terracotta with a rolled rim, throwing rings and a chalky tide line."""
    part = Mesh(paint=m.paint)
    form = Turned(profile, lambda a, r, y: (r * (1 + 0.004 * np.sin(2 * a + 1) + 0.0022 * np.sin(y * 260)), y + 0.0018 * np.sin(3 * a) * (y > rim)))
    neck = form.height(rim + 0.002, 0, 0.75)

    def body(a, s, p, w):
        c = ramp(p[..., 1] / rim, [(0, "b79a92"), (0.1, "e6d6d0"), (0.6, "ffffff"), (0.94, "ffffff"), (1, "b99d95")])
        return lay(c, "ffd9b8", 0.3 * smooth(0.3, 1, np.cos(a + 0.6)))

    def lip(a, s, p, w):
        c = ramp(p[..., 1], [(rim, "d8c2ba"), (rim + 0.02, "fff6ee"), (p[..., 1].max(), "ffffff")])
        c = lay(c, "7d5a4c", 0.75 * smooth(wide * 0.885, wide * 0.845, np.hypot(p[..., 0], p[..., 2])))
        return lay(c, "ffe6cc", 0.55 * smooth(0.35, 0.9, w[..., 1]))

    foot = form.height(0.008, 0.05, neck)
    wrap(part, form, n, "clay", "a5735c", 0.0, foot, v=(0.0, 0.02))
    wrap(part, form, n, "clay", body, foot, neck, v=(0.02, 0.62))
    wrap(part, form, n, "clay", lip, neck, 1.0, v=(0.62, 1.0))
    m.put(part, V(x, 0, z), rot(40 * seed))
    earth(m, x, z, *soil, seed)
    return form


def houseplant():
    """Seventeen broad leaves on arching stalks, with a new one still rolled."""
    m = Bench(ao=0.075, soft=52, rough=0.7, paint=Art("leaf", "clay", "soil"))
    crown = V(0.0163, 0.335, -0.0186)
    clay_pot(m, crown[0], crown[2])
    leaves = [
        ("6b9440", (0.012, 0.69, 0.045), (0.0163, 0.8917, 0.15)), ("4f8c46", (0.062, 0.63, -0.055), (0.1207, 0.7892, -0.1417)),
        ("6b9440", (-0.1855, 0.735, -0.0009), (-0.3675, 0.6597, 0.0142)), ("8fae38", (0.066, 0.64, 0.01), (0.1325, 0.8267, 0.0651)),
        ("35806a", (-0.0129, 0.7012, -0.1834), (-0.0377, 0.6073, -0.3338)), ("2f7a68", (-0.0719, 0.4854, 0.1201), (-0.1571, 0.3914, 0.2583)),
        ("4c8a42", (0.2394, 0.5383, -0.0787), (0.4295, 0.4344, -0.1298)), ("4a8842", (-0.1522, 0.6197, -0.1061), (-0.3057, 0.5258, -0.1906)),
        ("6b9440", (0.1077, 0.5227, 0.2313), (0.1855, 0.4188, 0.4442)), ("93b03a", (0.0735, 0.5775, -0.1574), (0.1223, 0.4835, -0.2956)),
        ("6b9440", (-0.2244, 0.5055, 0.0941), (-0.4295, 0.3916, 0.1902)), ("4f8c46", (0.1745, 0.575, 0.0309), (0.3293, 0.481, 0.0832)),
        ("4c8a42", (-0.117, 0.7271, -0.2484), (-0.2306, 0.6331, -0.4442)), ("6b9440", (-0.0323, 0.6648, 0.203), (-0.0737, 0.5708, 0.3917)),
        ("2f7a68", (0.1865, 0.534, -0.1384), (0.3315, 0.4301, -0.2504)), ("4c8a42", (-0.2047, 0.5889, -0.0471), (-0.403, 0.495, -0.0814)),
        ("6b9440", (0.156, 0.6814, 0.1469), (0.285, 0.5875, 0.298)),
    ]
    for i, (tone, high, tip) in enumerate(leaves):
        root = crown + unit((V(*tip) - crown) * V(1, 0, 1)) * (0.022 + 0.012 * (i % 3)) - Y * 0.012
        q = over(root, high, tip, 33)
        reach = np.linalg.norm(V(*tip) - root)
        cut = 11 if tip[1] < 0.77 else 9
        stem(m, q[: cut + 2][::4], 0.0085, 0.0055, [tint(tone, 0.62), tint(tone, 0.95)], n=5, steps=1)
        leafy(m, bend(q[cut:], 8), 0.115 + 0.13 * reach, tone, across=4, fold=0.34, curl=0.2, roll=0.16 * sin(i * 2.2), twist=0.22 * sin(i * 1.7), ruffle=0.05, waves=1.6, phase=i, base=0.74)
    # A new leaf, still rolled.
    q = catmull([crown + V(-0.012, 0.0, 0.006), crown + V(-0.02, 0.2, 0.01), crown + V(-0.034, 0.34, 0.012), crown + V(-0.05, 0.44, 0.01)], 2)
    m.pipe(q, [0.008, 0.007, 0.0095, 0.016, 0.0145, 0.008, 0.0015], [tint("a9c64e", k) for k in (0.7, 0.85, 0.95, 1.05, 1.12, 1.2, 1.25)], 7)
    return m


def daisy(m, at, axis, r, tones, *, turn=0.0):
    """Two rows of narrow rays around a raised yellow button."""
    outline = [(0.17, 0.02, 0.5), (0.5, 0.085, 0.86), (0.84, 0.07, 1.0), (1.0, 0.01, 0.55)]
    petals(m, at - axis * r * 0.05, axis, r, r * 0.17, 9, outline, [tint(c, 0.93) for c in tones], turn=turn + pi / 9, fold=0.2, notch=0.04, droop=0.09, wash="wild")
    petals(m, at, axis, r * 0.95, r * 0.175, 9, outline, tones, turn=turn, fold=0.22, notch=0.04, droop=0.08, wash="wild")
    eye(m, at + axis * r * 0.05, axis, r * 0.235, "c9741c", "ffc93a", 13)
    calyx(m, at - axis * r * 0.02, axis, r * 0.26, r * 0.22, "6fa24a")


def daisy_pot():
    """Pale, coral and pink daisies over folded leaves, blue-green outside and lime at the heart."""
    m = Bench(ao=0.07, soft=52, rough=0.7, paint=Art("wild", "leaf", "clay", "soil"))
    crown = V(-0.023, 0.335, -0.0221)
    clay_pot(m, crown[0], crown[2], seed=5)
    blue, green, lime = "35806a", "4c8a42", "93b23c"
    leaves = [
        ("6b9440", (-0.035, 0.67, 0.02), (-0.045, 0.8917, 0.1466), 0.12), (blue, (0.1132, 0.5311, -0.1709), (0.2293, 0.4372, -0.2976), 0.12),
        (green, (-0.1948, 0.5001, -0.0071), (-0.3512, 0.3962, 0.0058), 0.12), (lime, (0.036, 0.57, 0.02), (0.0886, 0.7144, 0.0681), 0.1),
        (lime, (-0.0617, 0.9164, -0.2406), (-0.0946, 0.8325, -0.4266), 0.13), (blue, (-0.1603, 0.7139, 0.1937), (-0.2772, 0.6399, 0.3776), 0.12),
        (blue, (0.1971, 0.5393, -0.0814), (0.3847, 0.4354, -0.1318), 0.12), (lime, (-0.09, 0.6, -0.055), (-0.1663, 0.7574, -0.1061), 0.1),
        (blue, (0.0671, 0.5662, 0.2245), (0.1439, 0.4723, 0.4346), 0.12), (lime, (0.0688, 0.8001, -0.2448), (0.1471, 0.7162, -0.4346), 0.13),
        (green, (-0.1982, 0.6802, 0.0599), (-0.3475, 0.5863, 0.1298), 0.12), (blue, (0.05, 0.61, 0.0), (0.1228, 0.7899, 0.0141), 0.1),
        (blue, (-0.1469, 0.7831, -0.2357), (-0.2525, 0.7092, -0.4177), 0.12), (green, (-0.0689, 0.6282, 0.1868), (-0.1179, 0.5542, 0.3648), 0.12),
        (blue, (-0.2183, 0.5033, -0.0473), (-0.3847, 0.3894, -0.0688), 0.12), (blue, (0.1429, 0.5866, 0.1745), (0.2943, 0.4727, 0.3421), 0.12),
        (green, (-0.13, 0.47, 0.09), (-0.24, 0.385, 0.2), 0.1),
    ]
    for i, (tone, high, tip, width) in enumerate(leaves):
        root = crown + unit((V(*tip) - crown) * V(1, 0, 1)) * (0.02 + 0.014 * (i % 3)) - Y * 0.012
        leafy(m, over(root, high, tip, 8), width, tone, outline=LANCE, fold=0.42, roll=0.14 * sin(i * 2.2), twist=0.2 * sin(i * 1.3), ruffle=0.05, waves=1.4, phase=i, base=0.66)
    cream = ["d8b46a", "f7e9b8", "fdf6d6", "fffbe8"]
    coral = ["b32f3a", "ec5458", "fb7472", "ffa79b"]
    pink = ["a62a52", "e4557f", "f47f9f", "ffb3c4"]
    heads = [
        (cream, (0.04, 1.225, -0.09), (0.12, 0.6, 0.8), 0.128), (cream, (0.085, 1.0, -0.215), (0.5, 0.86, -0.12), 0.122),
        (coral, (-0.115, 1.11, 0.06), (-0.3, 0.5, 0.82), 0.122), (pink, (0.035, 0.842, 0.2), (-0.22, 0.45, 0.88), 0.116), (pink, (0.166, 0.85, 0.115), (0.72, 0.52, 0.52), 0.114),
    ]
    for i, (tones, p, face, r) in enumerate(heads):
        p, axis = V(*p), unit(V(*face))
        a, b = crown + V(0.012 * cos(2.4 * i), 0, 0.012 * sin(2.4 * i)), p - axis * r * 0.22
        path = stem(m, [a, a + (b - a) * V(0.3, 0.42, 0.3), a + (b - a) * V(0.78, 0.82, 0.78) - axis * 0.012, b], 0.0085, 0.0062, ["2c6a4c", "3f8a5a", "6fa650"], n=6, steps=3)
        daisy(m, p, axis, r, tones, turn=0.4 * i)
        for j, k in enumerate((4, 6)):
            leafy(m, over(path[k], path[k] + heading(2.2 * i + 2.6 * j) * 0.05 + Y * 0.035, path[k] + heading(2.2 * i + 2.6 * j) * 0.105 + Y * 0.02, 5), 0.034, "5b9a50", outline=LANCE, fold=0.4)
    # Two buds still to open.
    for p, face, tones, foot in (((-0.19, 0.93, -0.03), (-0.5, 0.85, 0.1), pink, 0.55), ((-0.045, 1.0, -0.17), (-0.2, 0.95, -0.2), cream, 0.5)):
        p, axis = V(*p), unit(V(*face))
        stem(m, [crown, crown + (p - crown) * V(foot - 0.2, 0.5, foot - 0.2), p - axis * 0.02], 0.007, 0.005, ["2c6a4c", "5b9a50"], n=5, steps=3)
        m.lathe(p - axis * 0.024, [(0.006, 0.0, "4c8a42"), (0.021, 0.012, "6fa650"), (0.024, 0.026, "8ab85a"), (0.0215, 0.034, tones[1]), (0.014, 0.05, tones[2]), (0.0, 0.056, tones[3])], 8, "6fa650", axis=axis, smooth=True, caps=False)
    return m


# Water lilies


def pad(m, x, z, rx, rz, notch, half, tones, *, lift, seed=0):
    """A floating leaf. The hub and rim touch the water, and the edge turns up."""
    (deep, main, edge, under), n = tones, 30
    a = np.linspace(notch + half, notch - half + tau, n + 1)
    out = np.column_stack((np.sin(a) * rx, np.zeros(n + 1), np.cos(a) * rz))
    near = np.exp(-(((a - a[0]) / 0.16) ** 2)) + np.exp(-(((a[-1] - a) / 0.16) ** 2))
    wave = 0.76 + 0.24 * np.sin(3 * a + seed) * np.cos(2 * a + 1)
    rows, c, uv = [], [], []
    for q, h, tone, k in ((0.0, 0.004, main, 1.04), (0.3, 0.0045, deep, 1.0), (0.62, 0.0035, main, 1.0), (0.86, 0.003, main, 1.08), (0.955, 0.006, edge, 1.0), (1.0, None, edge, 1.12)):
        y = lift * wave if h is None else h + near * lift * 0.45 * smooth(0.1, 0.7, q)
        rows.append(V(x, 0, z) + out * (q + 0.012 * np.sin(5 * a + seed) * q**4)[:, None] + Y * np.broadcast_to(y, n + 1)[:, None])
        c.append(np.broadcast_to(tint(tone, k), (n + 1, 3)))
        uv.append(m.paint.uv("pad", 0.5 + 0.49 * q * np.sin(a), 0.5 - 0.49 * q * np.cos(a)))
    web(m, rows, c, np.array(uv), group="pad")
    # The rosy underside shows on the outside of the rim.
    skirt = [rows[-1], rows[-1] * V(1, 0.45, 1) + out * 0.012, (rows[-1] + out * -0.012) * V(1, 0, 1)]
    web(m, skirt, [np.broadcast_to(rgb(q), (n + 1, 3)) for q in (tint(under, 1.25), under, tint(under, 0.7))], group="rim")


BOAT = ((0.1, 0.02, 0.34), (0.45, 0.09, 0.84), (0.78, 0.25, 1.0), (0.96, 0.45, 0.68), (1.07, 0.68, 0.0))
CUP = ((0.09, 0.05, 0.34), (0.4, 0.22, 0.84), (0.63, 0.5, 1.0), (0.74, 0.76, 0.66), (0.79, 1.0, 0.0))
CORE = ((0.07, 0.1, 0.34), (0.24, 0.34, 0.84), (0.36, 0.68, 1.0), (0.4, 0.93, 0.62), (0.41, 1.18, 0.0))
STAR = ((0.14, 0.1, 0.42), (0.5, 0.11, 0.9), (0.8, 0.18, 1.0), (0.95, 0.28, 0.62), (1.05, 0.4, 0.0))
OPEN = ((0.12, 0.14, 0.42), (0.45, 0.21, 0.9), (0.72, 0.36, 1.0), (0.84, 0.5, 0.6), (0.9, 0.66, 0.0))
HEARTS = ((0.12, 0.2, 0.42), (0.34, 0.32, 0.9), (0.52, 0.5, 1.0), (0.58, 0.64, 0.58), (0.6, 0.8, 0.0))


def stamens(m, at, r, h, count=16):
    """A golden boss with curling filaments around it."""
    m.lathe(at, [(r * 0.62, 0.0, "c9791e"), (r * 0.66, h * 0.34, "f3a92e"), (r * 0.4, h * 0.52, "ffd257"), (0.0, h * 0.56, "ffe07a")], 9, "ffc93a", smooth=True, caps=False)
    for i in range(count):
        a, k = i * tau / count, 1 + 0.12 * sin(i * 4.1)
        d, s = heading(a), heading(a + pi / 2) * r * 0.11
        p, q, e = at + d * r * 0.6, at + d * r * 1.02 * k + Y * h * 0.62, at + d * r * 0.86 * k + Y * h * k
        web(m, [[p - s, p + s], [q - s, q + s], [e - s * 0.9, e + s * 0.9]], [[rgb("d98a22")] * 2, [rgb("f7b638")] * 2, [rgb("ffe48c")] * 2], flip=True, group=object())


def water_lily(bloom=True):
    """A goblet of rose petals with peach tips, on a blue-green pad."""
    m = Bench(ao=0.05, soft=60, rough=0.5, paint=Art("wild", "pad"))
    pad(m, 0.0035, -0.0005, 0.3, 0.3, (94.5 if bloom else -96) * tau / 360, 0.34, ("3a7074", "518e8d", "8cc6b0", "8f4f5c"), lift=0.021)
    if bloom:
        o = V(0.0041, 0.004, 0.003)
        tones = ["8a2148", "cc4a70", "f07d95", "ffaaa0", "ffd6b8"]
        for k, (outline, r, w, count, turn) in enumerate(((BOAT, 0.172, 0.058, 8, 0.1), (CUP, 0.2, 0.052, 7, 0.5), (CORE, 0.215, 0.042, 5, 0.2))):
            petals(m, o, Y, r, w, count, outline, [tint(c, 0.94 + 0.05 * k) for c in tones], turn=turn, fold=0.36, vary=0.045, wash="wild")
        stamens(m, o + Y * 0.03, 0.044, 0.11, 16)
    return m


GREENPAD = ("5a9638", "7fb748", "bfde78", "b06a4c")


def lily_pad(bloom=False):
    """A notched green leaf, with or without its flower."""
    m = Bench(ao=0.03, soft=60, rough=0.5, paint=Art("wild", "pad") if bloom else Art("pad"))
    pad(m, 0, 0, 0.199, 0.175, pi / 2, 0.14, GREENPAD, lift=0.0135, seed=2)
    if bloom:
        o = V(0.004, 0.006, 0.0)
        blush, rose = ["e8839c", "f8b3c0", "ffd9da", "fff0e4", "fffaf0"], ["d9587e", "f3809e", "ff9fb2", "ffb9c4", "ffd6d6"]
        petals(m, o, Y, 0.117, 0.034, 9, STAR, blush, turn=0.05, fold=0.3, wash="wild")
        petals(m, o, Y, 0.115, 0.031, 8, OPEN, [tint(a, 0.5) + tint(b, 0.5) for a, b in zip(blush, rose)], turn=0.4, fold=0.3, wash="wild")
        petals(m, o, Y, 0.112, 0.026, 6, HEARTS, rose, turn=0.1, fold=0.32, wash="wild")
        stamens(m, o + Y * 0.02, 0.034, 0.05, 16)
    return m


# Cut and bedded flowers

BUCKET = [(0.0, 0.007), (0.139, 0.007), (0.146, 0.0), (0.155, 0.0), (0.1585, 0.012), (0.1705, 0.094), (0.1765, 0.101), (0.1735, 0.112), (0.1955, 0.262), (0.2015, 0.27), (0.199, 0.281), (0.2125, 0.386), (0.2215, 0.391), (0.2245, 0.4), (0.2195, 0.4085), (0.2095, 0.4075), (0.2045, 0.397), (0.19, 0.3)]


def bucket(m, x, z):
    """An enamelled pail: pressed hoops, a rolled wire rim, and a bail resting against its side."""
    part = Mesh(paint=m.paint)
    form = Turned(BUCKET)

    def enamel(a, s, p, w):
        y, r = p[..., 1], np.hypot(p[..., 0], p[..., 2])
        c = ramp(y, [(0, "4b6e70"), (0.03, "5f8786"), (0.25, "719c98"), (0.38, "648d8b"), (0.391, "5a807f"), (0.404, "c6dad0"), (0.409, "d5e4da")])
        c = lay(c, "e9efe6", 0.4 * smooth(0.25, 0.95, w[..., 1]) * (y < 0.38))
        c = lay(c, "a9ccc3", 0.4 * smooth(0.35, 1, np.cos(a + 0.75)))
        return lay(c, "2d4446", 0.8 * (r < 0.206) * (s > 0.9))

    foot = form.height(0.006, 0.3, 0.9)
    wrap(part, form, 28, "metal", enamel, 0.0, foot, v=(0.0, 0.02))
    wrap(part, form, 28, "metal", enamel, foot, 1.0, v=(0.02, 1.0))
    m.put(part, V(x, 0, z))
    m.lathe(V(x, 0.302, z), [(0.193, 0.0), (0.0, 0.002)], 14, "35513f", caps=False)
    # The bail pivots on two ears and hangs round to the front.
    drop, hang = 0.268, 42 * pi / 180
    t = np.linspace(0, pi, 17)
    hoop = np.column_stack((x + 0.2235 * np.cos(t), 0.35 - drop * np.sin(t) * sin(hang), z + drop * np.sin(t) * cos(hang)))
    m.pipe(hoop, 0.0042, "7d908e", 5)
    i = 8
    along = unit(hoop[i + 1] - hoop[i - 1])
    m.lathe(hoop[i] - along * 0.048, [(0.0, 0.0, "8a5730"), (0.0105, 0.002, "b9793f"), (0.0135, 0.02, "d29552"), (0.014, 0.048, "dca262"), (0.0135, 0.076, "d29552"), (0.0105, 0.094, "b9793f"), (0.0, 0.096, "8a5730")], 9, "c98a49", axis=along, smooth=True, caps=False)
    for k in (-1, 1):
        o = V(x + k * 0.2075, 0.352, z)
        ear = [(0.027 * cos(q), 0.031 * sin(q) - 0.004) for q in np.arange(10) * tau / 10]
        front, back = ([o + V(k * d, v, u) for u, v in ear] for d in (0.0085, 0.0))
        m.face(front, "9fbdb6", X * k)
        for a, b, c, d in zip(back, back[1:] + back[:1], front[1:] + front[:1], front):
            m.face([a, b, c, d], "6d9290", (a + c) / 2 - o)
        m.lathe(o + X * k * 0.008, [(0.0085, 0.0, "6b7c7c"), (0.007, 0.006, "b6c8c2"), (0.0, 0.0085, "d3dfd8")], 8, "9fb0ac", axis=X * k, smooth=True, caps=False)


def daffodil(m, at, axis, r, tones, horn, *, turn=0.0):
    """Six pointed petals around a frilled trumpet."""
    star = ((0.12, 0.0, 0.4), (0.48, 0.07, 0.96), (0.8, 0.03, 0.84), (1.04, -0.05, 0.0))
    petals(m, at, axis, r, r * 0.31, 6, star, tones, turn=turn, fold=0.2, vary=0.07, droop=0.1, wash="petal")
    part = Mesh()
    trumpet(part, V(0, 0, 0), axis, r, [(-0.02, 0.17), (0.2, 0.225), (0.42, 0.25), (0.54, 0.36)], horn, 10, points=5, flare=0.035)
    for f in part.faces:
        f[2][:] = 6
    m.put(part, at)
    m.lathe(at, [(r * 0.09, 0.0, "d98a1e"), (r * 0.055, r * 0.3, "ffd45a"), (0.0, r * 0.34, "ffe48a")], 5, "ffd45a", axis=axis, smooth=True, caps=False)


def flower_bucket():
    """Seventeen trumpet daffodils and a collar of leaves in an enamel pail."""
    m = Bench(ao=0.06, soft=50, rough=0.62, paint=Art("petal", "leaf", "metal"))
    x, z = 0.060, 0.005
    bucket(m, x, z)
    crown = V(x, 0.31, z)
    lemon = ["e3b01e", "ffe23a", "ffea52", "fff48e"]
    gold = ["db9a12", "ffcb20", "ffd42e", "ffe564"]
    apricot = ["dd9a24", "ffcd52", "ffdb70", "ffedaa"]
    horn = ["c4590e", "f07f18", "ff9a22", "ffba44"]
    heads = [
        (-0.114, 0.77, -0.046), (-0.054, 0.73, -0.148), (-0.102, 0.674, 0.089), (-0.076, 0.65, -0.052), (-0.008, 0.822, 0.024), (0.004, 0.771, 0.154),
        (0.002, 0.832, -0.103), (0.001, 0.643, 0.154), (0.069, 0.77, -0.188), (0.099, 0.692, 0.209), (0.12, 0.872, -0.074), (0.187, 0.726, 0.128),
        (0.116, 0.838, 0.144), (0.194, 0.821, 0.047), (0.209, 0.664, -0.087), (0.22, 0.791, -0.074), (0.261, 0.716, 0.021),
    ]
    for i, p in enumerate(heads):
        p = V(*p)
        axis = unit((p - V(x, 0.6, z)) * V(1.15, 0.75, 1.15) + V(-0.015, 0.045, 0.05))
        foot = crown + (p - crown) * V(0.28, 0, 0.28)
        neck = p - axis * 0.03
        stem(m, [foot, foot + (neck - foot) * V(0.35, 0.55, 0.35), neck - Y * 0.012, p + axis * 0.002], 0.0062, 0.0058, ["4d6b2c", "6f9438", "93b44a"], n=4, steps=2)
        daffodil(m, p, axis, 0.086 if i % 3 else 0.092, (gold, lemon, apricot)[i % 3], horn, turn=i * 0.7)
    olive, green, dark = "7f9438", "5d8a42", "4c7434"
    # Heading, reach, tip height, how high it arches, width.
    blades = [
        (0.0, 0.434, 0.452, 0.5, 0.11, green), (0.52, 0.42, 0.36, 0.46, 0.118, olive), (1.02, 0.4, 0.44, 0.5, 0.11, dark), (1.5, 0.353, 0.37, 0.47, 0.112, green),
        (2.02, 0.385, 0.35, 0.46, 0.112, olive), (2.6, 0.42, 0.42, 0.49, 0.108, green), (3.1, 0.444, 0.35, 0.45, 0.114, dark), (3.6, 0.42, 0.45, 0.5, 0.108, olive),
        (4.1, 0.43, 0.36, 0.46, 0.112, green), (4.66, 0.473, 0.345, 0.45, 0.114, dark), (5.2, 0.44, 0.44, 0.5, 0.11, olive), (5.75, 0.42, 0.35, 0.45, 0.118, green),
        (0.27, 0.33, 0.6, 0.55, 0.085, dark), (0.98, 0.35, 0.62, 0.56, 0.085, green), (1.85, 0.33, 0.6, 0.56, 0.085, dark), (2.75, 0.36, 0.63, 0.57, 0.085, olive),
        (3.55, 0.34, 0.6, 0.56, 0.085, green), (4.4, 0.36, 0.6, 0.55, 0.085, olive), (5.05, 0.34, 0.65, 0.57, 0.085, dark), (5.6, 0.35, 0.58, 0.55, 0.085, green),
        (0.7, 0.24, 0.72, 0.6, 0.07, olive), (1.7, 0.25, 0.77, 0.62, 0.07, green), (2.9, 0.24, 0.72, 0.6, 0.07, dark), (4.0, 0.25, 0.74, 0.6, 0.07, green), (5.3, 0.25, 0.77, 0.62, 0.07, olive),
    ]
    for i, (a, reach, tip, high, width, tone) in enumerate(blades):
        d = heading(a)
        leafy(m, over(crown + d * 0.05, crown + d * (reach * 0.52) + Y * (high - 0.31), V(x, tip, z) + d * reach, 7), width, tone, outline=LANCE, fold=0.36, roll=0.15 * sin(i * 2.2), twist=0.25 * sin(i * 1.3), base=0.55, tip=1.2)
    return m


BIGPOT = fillet([(0.0, 0.0), (0.208, 0.0), (0.2175, 0.014), (0.2965, 0.466), (0.3165, 0.471), (0.3265, 0.492), (0.324, 0.552), (0.314, 0.585), (0.288, 0.59), (0.272, 0.57), (0.266, 0.5)], [0, 0.008, 0.006, 0, 0.014, 0.018, 0.02, 0.016, 0.014, 0.014, 0], 2)


def blossom(m, at, axis, r, tones, *, turn=0.0):
    """A small open flower with five broad petals and streaked claws."""
    outline = [(0.1, 0.0, 0.26), (0.42, 0.12, 0.74), (0.8, 0.13, 1.0), (1.0, 0.03, 0.64)]
    petals(m, at, axis, r, r * 0.5, 5, outline, tones, turn=turn, fold=0.14, notch=0.05, vary=0.06, droop=0.07, wash="petal")
    m.lathe(at, [(r * 0.2, 0.0, "c96a14"), (r * 0.2, r * 0.12, "ffc13a"), (r * 0.1, r * 0.22, "ffe68c"), (0.0, r * 0.22, "ffd95c")], 7, "ffd45a", axis=axis, smooth=True, caps=False)
    calyx(m, at, axis, r * 0.24, r * 0.24, "7f9c3e")


def flowerpot():
    """A bushy olive-leaved plant with orange blossoms, spilling over the front of its pot."""
    m = Bench(ao=0.08, soft=52, rough=0.7, paint=Art("petal", "leaf", "clay", "soil"))
    x, z = -0.023, -0.021
    clay_pot(m, x, z, BIGPOT, n=32, rim=0.468, soil=(0.269, 0.516, 0.03), wide=0.3265, seed=4)
    olive, moss, fern, dark, sage = "93a63c", "7f9440", "5f8a3c", "4d7434", "8a9a4e"
    tips = [
        ((-0.519, 0.55, 0.089), sage, 0.15), ((-0.353, 0.77, 0.177), sage, 0.14), ((-0.115, 0.88, -0.44), fern, 0.15), ((-0.262, 0.835, -0.2), moss, 0.13),
        ((-0.209, 0.89, -0.04), dark, 0.13), ((-0.29, 0.68, -0.36), moss, 0.14), ((0.03, 0.85, -0.342), dark, 0.13), ((0.073, 0.89, 0.09), moss, 0.12),
        ((-0.14, 0.61, -0.5), moss, 0.14), ((0.319, 0.671, -0.236), fern, 0.14), ((0.142, 0.6, -0.5), olive, 0.14), ((0.177, 0.904, -0.132), dark, 0.13),
        ((-0.08, 0.85, 0.12), sage, 0.11), ((0.049, 0.986, -0.078), olive, 0.14), ((0.42, 0.737, -0.04), sage, 0.15), ((0.25, 0.8, -0.04), olive, 0.12),
        ((0.376, 0.842, 0.147), moss, 0.14), ((0.519, 0.69, 0.254), dark, 0.16), ((0.463, 0.565, 0.075), fern, 0.13), ((0.231, 0.89, 0.12), olive, 0.12),
        ((0.29, 0.66, 0.31), moss, 0.12), ((0.348, 0.51, 0.27), olive, 0.1), ((-0.41, 0.66, -0.12), fern, 0.13), ((-0.3, 0.57, 0.24), moss, 0.1), ((0.17, 0.585, 0.37), sage, 0.1), ((-0.02, 0.6, 0.36), fern, 0.09),
    ]
    for i, (tip, tone, width) in enumerate(tips):
        tip, d = V(*tip), unit((V(*tip) - V(x, 0, z)) * V(1, 0, 1))
        root = V(x, 0.53, z) + d * (0.03 + 0.03 * (i % 4))
        rise = tip[1] - root[1]
        high = root + (tip - root) * V(0.46, 0, 0.46) + Y * (rise * 0.62 + (0.13 if rise < 0.2 else 0.07 if rise < 0.33 else 0.03))
        q = over(root, high, tip, 25)
        stem(m, q[:9][::4], 0.0075, 0.005, [tint(tone, 0.6), tint(tone, 0.9)], n=4, steps=1)
        leafy(m, bend(q[6:], 7), width, tone, across=4 if width > 0.115 else 2, fold=0.34, curl=0.16, roll=0.2 * sin(i * 2.2), twist=0.25 * sin(i * 1.7), base=0.72, tip=1.2)
    for path, tone in (
        ([(-0.1, 0.52, 0.1), (-0.15, 0.665, 0.21), (-0.215, 0.645, 0.315), (-0.262, 0.5, 0.367), (-0.268, 0.33, 0.366), (-0.292, 0.165, 0.385)], dark),
        ([(-0.03, 0.52, 0.12), (-0.06, 0.65, 0.24), (-0.1, 0.62, 0.345), (-0.125, 0.47, 0.392), (-0.142, 0.31, 0.39), (-0.13, 0.13, 0.41)], moss),
    ):
        q = stem(m, path, 0.0115, 0.0055, [tint(tone, 0.8), tone, tint("a9b94e", 1.0)], n=6, steps=4)
        for j, k in enumerate((8, 10, 12, 14, 16, 18, 20)):
            out = unit(V(path[-1][0] + 0.023, 0, path[-1][2] + 0.021))
            d = unit(out + np.cross(Y, out) * (1.5 if j % 2 else -1.5) + V(0, 0.15, 0))
            size = 0.112 - 0.0055 * j
            leafy(m, over(q[k], q[k] + d * size * 0.5 + Y * 0.012, q[k] + d * size - Y * 0.035, 5), size * 0.6, (olive, fern, sage)[j % 3], fold=0.34, base=0.8)
    orange, gold, red = ["a83a0c", "f58114", "ff9c26", "ffc05c"], ["bd620c", "ffae1c", "ffc22e", "ffde74"], ["8c1f10", "e6421a", "f65f28", "ff965a"]
    for i, (p, face, tones, r) in enumerate((
        ((-0.285, 0.785, 0.262), (-0.42, 0.42, 0.8), orange, 0.072), ((-0.193, 0.672, 0.327), (-0.3, 0.32, 0.9), gold, 0.07), ((-0.04, 0.702, 0.312), (0.05, 0.36, 0.93), red, 0.07),
        ((0.052, 0.795, 0.205), (0.22, 0.5, 0.84), gold, 0.066), ((-0.125, 0.812, 0.215), (-0.1, 0.55, 0.83), orange, 0.068), ((0.105, 0.665, 0.3), (0.35, 0.35, 0.87), orange, 0.064),
        ((-0.292, 0.17, 0.405), (-0.3, 0.1, 0.95), orange, 0.044),
    )):
        p, axis = V(*p), unit(V(*face))
        if i < 6:
            root = V(x, 0.53, z) + (p - V(x, 0.53, z)) * V(0.3, 0, 0.3)
            stem(m, [root, root + (p - root) * V(0.45, 0.62, 0.45), p - axis * 0.03, p - axis * 0.01], 0.006, 0.0045, [tint(fern, 0.8), "9bb24a"], n=5, steps=3)
        blossom(m, p, axis, r, tones, turn=i * 0.9)
    return m


def pompon(m, at, axis, r, tones, seed):
    """A marigold: frilled tiers stacked into a ball, each dark at its root and bright at its edge."""
    dark, body, edge = tones
    tiers = [(10, 0.97, -0.02, 0.34), (10, 0.95, 0.19, 0.33), (8, 0.8, 0.4, 0.32), (6, 0.57, 0.58, 0.29), (4, 0.33, 0.73, 0.24)]
    for k, (count, reach, h, width) in enumerate(tiers[1:] if r < 0.05 else tiers):
        lit = 0.9 + 0.035 * k
        if k < 2:
            outline, colours = [(0.4 * reach, h - 0.03, 0.42), (0.78 * reach, h + 0.05, 0.9), (reach, h - 0.05, 1.0)], [dark, body, edge]
        else:
            outline, colours = [(0.38 * reach, h - 0.02, 0.5), (reach, h + 0.03, 1.0)], [tint(body, 0.74), edge]
        petals(m, at, axis, r, r * width, count, outline, [tint(c, lit) for c in colours], turn=0.4 * k + seed, fold=0.1, notch=-0.1, vary=0.05, droop=0.07, wash="petal")
    # A solid core, so the tiers never show daylight between them.
    m.lathe(at, [(r * 0.4, -r * 0.16, dark), (r * 0.82, 0.0, tint(body, 0.66)), (r * 0.7, r * 0.36, tint(body, 0.72)), (r * 0.26, r * 0.72, tint(body, 0.9)), (0.0, r * 0.84, edge)], 7, body, axis=axis, smooth=True, caps=False)
    m.lathe(at - axis * r * 0.62, [(r * 0.1, 0.0, "456b24"), (r * 0.3, r * 0.16, "6b9434"), (r * 0.42, r * 0.4, "86ad45"), (r * 0.56, r * 0.58, "a4c45c")], 7, "6b9434", axis=axis, smooth=True, caps=False)


def feathered(m, path, tone, size):
    """A marigold leaf: narrow leaflets in pairs along a rib."""
    path = np.asarray(path, float)
    m.pipe(path, np.linspace(0.0028, 0.0012, len(path)), tint(tone, 0.8), 3, caps=False)
    along = np.gradient(path, axis=0)
    level = unit(np.cross(Y, (path[-1] - path[0]) * V(1, 0, 1)))
    for k in range(4):
        q = 0.34 + 0.2 * k
        i = q * (len(path) - 1)
        p = np.array([np.interp(i, range(len(path)), path[:, c]) for c in range(3)])
        d = unit(along[round(i)])
        for s in (-1, 1) if k < 3 else (0,):
            v = unit(d * (0.75 if s else 1) + level * s)
            n = np.cross(v, unit(np.cross(Y, v)))
            size_k = size * (1.05 - 0.1 * k)
            tip, side = p + v * size_k - Y * size_k * 0.12, unit(np.cross(n, v)) * size_k * 0.19
            hub = p + v * size_k * 0.45 + n * size_k * 0.05
            for w, lit in ((side, 1.16), (-side, 0.98)):
                m.face([p, tip, hub + w + n * size_k * 0.06], [tint(tone, 0.8), tint(tone, 1.25), tint(tone, lit)], n)


def marigolds():
    """Fifteen marigolds in a loose drift, from flame red to pale lemon."""
    m = Bench(ao=0.028, soft=50, rough=0.8, paint=Art("petal"))
    flame, tangerine, amber = ("8e1d10", "e5421f", "ff9a52"), ("a8480c", "f37d1c", "ffb552"), ("b4590c", "fb9a1e", "ffcf62")
    lemon, butter = ("bd7a0a", "ffbe16", "ffe867"), ("c79232", "ffd964", "fff2b0")
    heads = [
        (-0.341, 0.523, -0.223, 0.0735, flame), (-0.330, 0.188, 0.039, 0.062, flame), (-0.327, 0.293, -0.016, 0.0615, lemon), (-0.324, 0.204, -0.177, 0.0525, butter), (-0.131, 0.198, 0.001, 0.0545, butter),
        (-0.094, 0.237, -0.081, 0.05, butter), (0.004, 0.386, 0.176, 0.059, amber), (0.062, 0.507, 0.186, 0.0805, amber), (0.085, 0.588, -0.039, 0.0715, amber), (0.142, 0.375, -0.096, 0.0405, tangerine),
        (0.204, 0.538, -0.240, 0.0435, flame), (0.231, 0.214, 0.236, 0.0605, flame), (0.294, 0.316, 0.034, 0.0535, lemon), (0.299, 0.572, -0.228, 0.0555, lemon), (0.375, 0.189, -0.127, 0.039, flame),
    ]
    greens = ("5f8a2e", "6f9a34", "527c2c")
    for i, (x, y, z, r, tones) in enumerate(heads):
        lean = V(0.16 * sin(i * 2.4) - 0.05, 1, 0.16 * cos(i * 1.9) + 0.16)
        axis = unit(lean)
        p = V(x, y + 0.24 * r, z)
        foot = V(x * 0.965 + 0.012 * sin(i * 1.7), 0.0025, z * 0.95 + 0.01 * cos(i * 2.9))
        neck = p - axis * r * 0.6
        wide = 0.0075 + 0.05 * r
        path = stem(m, [foot, foot + (neck - foot) * V(0.2, 0.45, 0.2) + V(0.012 * sin(i * 3.1), 0, 0.01 * cos(i * 2.2)), neck - axis * 0.02, neck], wide, wide * 0.68, [tint(greens[i % 3], 0.66), greens[i % 3], "86ad45"], n=5, steps=2)
        pompon(m, p - axis * r * 0.2, axis, r, tones, i)
        for j in range(2 + (y > 0.35)):
            q = path[1 + j]
            a = i * 1.3 + j * 2.4
            size = min(0.05, 0.028 + 0.05 * y) * (1 - 0.1 * j)
            limit = V(np.clip(q[0] + sin(a) * size * 2.7, -0.395, 0.395), 0, np.clip(q[2] + cos(a) * size * 2.7, -0.28, 0.28))
            tip = V(limit[0], q[1] + size * 0.9, limit[2])
            feathered(m, over(q, (q + tip) / 2 + Y * size * 0.45, tip, 4), greens[(i + j) % 3], size)
    return m


def husk(m, at, axis, r, h, tones, seed):
    """A papery seed head: overlapping bracts around a spindle, with a frayed crown."""
    dark, body, pale = tones
    B = basis(axis)
    outline = ((0.0, 0.3), (0.3, 0.96), (0.68, 0.84), (1.0, 0.16))
    ring = lambda t, a, k=1.0: at + B @ V(cos(a) * r * k * np.interp(t, *zip(*outline)), sin(a) * r * k * np.interp(t, *zip(*outline)), h * t)
    a = np.arange(7) * tau / 6 + seed
    web(m, [[ring(t, q, 0.86) for q in a] for t, _ in outline], ramp(np.array([t for t, _ in outline]), [(0, dark), (0.4, body), (1, dark)])[:, None] * np.ones((1, 7, 1)) * 0.8, flip=True, group=object())
    for k, (t, count) in enumerate(((0.02, 5), (0.2, 5), (0.4, 6), (0.62, 4))):
        for i in range(count):
            q, w = seed + (i + 0.5 * (k % 2)) * tau / count, 0.62 * tau / count
            lit = 1 + 0.1 * sin(i * 2.7 + k + seed)
            low, tip = ring(t, q, 1.0), ring(min(t + 0.42, 1.02), q, 1.16)
            mid = ring(t + 0.2, q, 1.16)
            for s in (-1, 1):
                edge = ring(t + 0.17, q + s * w, 1.02)
                m.face([low, edge, tip, mid], [tint(dark, lit), tint(body, lit * (1.06 if s > 0 else 0.94)), tint(pale, lit), tint(body, lit * 1.1)], ring(t, q, 2) - at)
    top = at + axis * h
    for i in range(4):
        q = seed + i * tau / 4
        d = B @ V(cos(q), sin(q), 0)
        m.face([top + d * r * 0.16 - axis * h * 0.03, top + unit(d * 0.5 + axis) * h * 0.14, top - np.cross(axis, d) * r * 0.16 - axis * h * 0.03], [dark, pale, body])


def seed_heads():
    """A dried bunch hung head down, bound with red ribbon and looped with twine."""
    m = Bench(ao=0.03, soft=46, rough=0.85)
    tan, straw, wine = ("7a4a24", "c08a50", "e8c084"), ("8f6a3a", "cda56a", "f3dba4"), ("5c1c1c", "a03a35", "d4685a")
    heads = [
        (-0.161, 0.286, tan), (-0.139, 0.262, wine), (-0.128, 0.234, wine), (-0.096, 0.245, wine), (-0.048, 0.233, tan), (-0.021, 0.183, tan), (0.017, 0.184, tan), (0.051, 0.212, wine),
        (0.074, 0.172, tan), (0.1, 0.225, straw), (0.108, 0.229, wine), (0.139, 0.154, tan), (0.15, 0.229, tan), (0.161, 0.272, straw), (-0.075, 0.2, straw), (0.036, 0.228, straw),
    ]
    knot = V(0.018, 0.496, -0.026)
    for i, (x, y, tones) in enumerate(heads):
        z = 0.018 + 0.016 * sin(i * 2.6)
        top = V(x, y, z)
        start = knot + V((x - 0.018) * 0.2, 0.0, 0.0085 * sin(i * 1.9))
        axis = unit((top - start) * V(0.24, 1, 0.3))
        sway = (start + top) / 2 + V((x - 0.018) * -0.035, 0, 0.004 * sin(i * 3.3))
        m.pipe([start + V((x - 0.018) * -0.05, 0.03 + 0.026 * abs(sin(i * 2.1)), 0.002), start, sway, top + axis * 0.004], [0.0032, 0.0034, 0.003, 0.0036], [tint("a5814e", 0.8 + 0.3 * abs(sin(i * 1.7) * k)) for k in (0.9, 0.5, 0.7, 1.0)], 4, caps=False)
        husk(m, top, axis, 0.0295, 0.136, tones, i * 1.1)
    # Three turns of ribbon gather the stalks.
    ring = lambda a, y, k: knot + V(0.047 * k * sin(a), y, 0.0215 * k * cos(a))
    a = np.arange(19) * tau / 18
    rows, tones = [], []
    for y, k, c in ((-0.0245, 0.97, "8a2520"), (-0.017, 1.08, "c93f33"), (-0.0085, 0.99, "8f2620"), (-0.001, 1.09, "d9503f"), (0.0085, 0.99, "8f2620"), (0.017, 1.07, "dd5543"), (0.0245, 0.96, "a5332a")):
        rows.append([ring(q, y + 0.0016 * sin(3 * q), k) for q in a])
        tones.append(np.broadcast_to(rgb(c), (19, 3)))
    web(m, rows, tones, flip=True, group=object())
    front = knot + V(0.004, 0.0, 0.0245)
    for s in (-1, 1):
        loop = catmull([front, front + V(s * 0.014, 0.01, 0.008), front + V(s * 0.036, 0.012, 0.009), front + V(s * 0.042, 0.001, 0.006), front + V(s * 0.028, -0.007, 0.004), front], 2)
        tail = catmull([front, front + V(s * 0.012, -0.018, 0.007), front + V(s * 0.016, -0.04, 0.008), front + V(s * 0.025, -0.06, 0.0125)], 2)
        for path, wide in ((loop, 0.0125), (tail, 0.0115)):
            t = np.linspace(0, 1, len(path))
            w = wide / 2 * np.interp(t, [0, 0.3, 0.7, 1], [0.55, 1, 1, 0.6 if path is loop else 1.0])
            across = np.array([unit(np.cross(unit(d), Z) + Y * 0.001) for d in np.gradient(path, axis=0)])
            web(m, np.stack((path - across * w[:, None], path + across * w[:, None]), axis=1), ramp(t, [(0, "a12e26"), (0.4, "e25f4b"), (0.7, "c93f33"), (1, "dd5543")])[:, None] * np.ones((1, 2, 1)), group=object())
    m.lathe(front + V(0, -0.0065, 0.004), [(0.0, 0.0, "a12e26"), (0.0062, 0.002, "c93f33"), (0.0068, 0.0065, "e06550"), (0.0062, 0.011, "c93f33"), (0.0, 0.013, "a12e26")], 7, "c93f33", smooth=True, caps=False)
    # Twine to go over a peg.
    path = catmull([knot + V(-0.03, 0.008, -0.004), V(-0.036, 0.525, -0.034), V(-0.018, 0.5475, -0.0475), V(0.012, 0.5505, -0.0485), V(0.04, 0.542, -0.044), V(0.05, 0.522, -0.032), knot + V(0.026, 0.008, -0.004)], 2)
    m.pipe(path, 0.003, [tint("c9a466", 0.85 + 0.25 * (k % 2)) for k in range(len(path))], 4, caps=False)
    return m


# Kitchen garden


def together(timber, plants):
    """Boards and painted plants in one mesh, on one sheet."""
    pair = Beside(TownSheet(), plants.paint)
    m = Bench(ao=plants.ao, soft=plants.soft, rough=plants.rough, paint=pair)
    m.put(plain(timber))
    m.put(pair.shift(plants))
    return m


BLADE = ((0, 0.3), (0.22, 0.78), (0.5, 1.0), (0.78, 0.92), (0.93, 0.7), (1, 0.52))


def cabbage(m, at, size, tones, seed):
    """A round pale heart in overlapping wraps, with broad ruffled leaves thrown open around it."""
    outer, inner, heart = tones
    turn = seed * 1.7
    r, h = 0.192 * size, 0.184 * size
    core = V(*at) + Y * 0.282 * size
    f, t = np.linspace(-1, 1, 7), np.linspace(0, 1, 7)
    for k in range(3):
        # Each wrap climbs one side of the heart and closes over the crown.
        a = turn + k * tau / 3
        d, side = heading(a), heading(a + pi / 2)
        rows, tone = [], []
        for q in t:
            arc = -0.8 + (2.75 + 0.16 * k) * q * (1 - 0.13 * f**2 * q**2)
            w = 1.5 * np.interp(q, (0, 0.35, 0.75, 0.92, 1), (0.95, 1, 0.78, 0.5, 0.28))
            v = d * np.cos(arc)[:, None] + Y * np.sin(arc)[:, None] + side * (f * w)[:, None]
            v /= np.linalg.norm(v, axis=1)[:, None]
            lift = 1.0 + 0.042 * k + 0.03 * np.abs(f) ** 2 * (f > 0) + 0.045 * q**6
            rows.append(core + v * V(r, h, r) * lift[:, None])
            tone.append(np.array([tint(heart, 0.6 + 0.44 * smooth(-0.8, 0.8, y)) for y in v[:, 1]]))
        web(m, rows, tone, m.paint.uv("cabbage", *np.meshgrid(0.5 + 0.5 * f, t)), flip=True, group=object())
    at = V(*at)
    for k in range(4):
        d = heading(turn + 0.5 + k * tau / 4 + 0.12 * sin(k + seed))
        high = 0.33 + 0.035 * sin(k * 3 + seed)
        path = over(at + d * 0.05 * size + Y * 0.02 * size, at + d * 0.213 * size + Y * 0.13 * size, at + d * 0.262 * size + Y * high * size, 5)
        leafy(m, path, 0.36 * size, inner, outline=BLADE, across=4, fold=0.1, curl=-0.34, ruffle=0.12, waves=2.1, phase=k + seed, belly=0.14, base=0.6, tip=1.24, swatch="cabbage", crease=False)
    for k in range(6):
        d = heading(turn + k * tau / 6 + 0.12 * sin(k * 2.3 + seed))
        reach, high = 0.312 + 0.014 * sin(k * 2.7 + seed), 0.225 + 0.05 * sin(k * 1.9 + 2 * seed)
        path = over(at + d * 0.04 * size, at + d * 0.2 * size + Y * 0.075 * size, at + d * reach * size + Y * high * size, 5)
        path[-1] -= Y * 0.016 * size
        leafy(m, path, 0.4 * size, outer, outline=BLADE, across=4, fold=0.05, curl=-0.2, roll=0.14 * sin(k * 2.1 + seed), ruffle=0.16, waves=2.3, phase=2 * k + seed, belly=0.16, base=0.58, tip=1.3, swatch="cabbage", crease=False)


def cabbage_patch():
    """Two rows of six cabbages in tilled soil, inside a low boarded bed."""
    m = Bench(ao=0.14, soft=58, rough=0.8, paint=Art("cabbage", "soil"))
    x0, x1, half = -1.687, 1.663, 0.655
    # Soil drawn up into a ridge under each row.
    xs, zs = np.linspace(x0 + 0.04, x1 - 0.04, 13), np.array([-0.615, -0.49, -0.31, -0.14, 0.0, 0.14, 0.31, 0.49, 0.615])
    rng = Random(5)
    rows, tones, uv = [], [], []
    for i, x in enumerate(xs):
        y = np.array([0.128, 0.145, 0.186, 0.148, 0.124, 0.146, 0.186, 0.147, 0.128]) + np.array([rng.uniform(-0.009, 0.009) for _ in zs])
        rows.append(np.column_stack((np.full(9, x), y, zs)))
        tones.append([tint("ffffff", 0.7 + 4.6 * (v - 0.12)) for v in y])
        k = i / 4 % 2
        uv.append(m.paint.uv("soil", 0.02 + 0.96 * (k if k <= 1 else 2 - k), 0.02 + 0.96 * (zs + 0.615) / 1.23))
    web(m, rows, tones, np.array(uv), flip=True, group="soil")
    for i in range(16):
        x, z, k = rng.uniform(x0 + 0.1, x1 - 0.1), rng.choice((-0.56, 0.0, 0.0, 0.56)) + rng.uniform(-0.04, 0.04), rng.uniform(0.014, 0.03)
        m.lathe(V(x, 0.128, z), [(k, 0.0, "4a3126"), (k * 0.85, k * 0.7, "77543f"), (0.0, k * 1.05, "8d6a54")], 6, "6a4837", phase=i, smooth=True, caps=False)
    hearts = ("dcfa96", "ecff94", "c4f09c", "f4ff9e")
    for i in range(12):
        x, z = -1.375 + 0.55 * (i % 6), -0.31 if i < 6 else 0.31
        size = 1.0 + 0.035 * sin(i * 2.7)
        pick = (0, 1, 1, 0, 0, 2, 1, 2, 3, 2, 1, 3)[i]
        cabbage(m, (x + 0.012, 0.168, z + 0.01), size, (("5ea05a", "6aae5e", "579a58")[i % 3], ("a2d878", "aee07e", "98d076")[i % 3], hearts[pick]), i + 0.4)
    timber = Mesh()
    grain = Random(8)
    for s in (-1, 1):
        for y, tall in ((0.053, 0.1), (0.1535, 0.097)):
            plank(timber, (-0.012, y, s * (half - 0.022)), (x1 - x0, tall, 0.044), tint("9c5a3c", grain.uniform(0.92, 1.05)), bevel=0.008)
            plank(timber, ((x0 + 0.022) if s < 0 else (x1 - 0.022), y, 0), (0.044, tall - 0.002, 2 * half - 0.09), tint("94543a", grain.uniform(0.92, 1.05)), bevel=0.008)
        for e in (x0 + 0.083, x1 - 0.083, -0.012):
            plank(timber, (e, 0.108, s * (half - 0.075)), (0.07, 0.216, 0.062), "7d4632", bevel=0.009)
            for y in (0.053, 0.154):
                nail(timber, (e, y, s * half), Z * s, 0.0105, "57505a")
    return together(timber, m)


# Heading from the stalk, reach and droop of each point around half a vine leaf.
LOBES = ((0, 0.8, -0.14), (20, 0.64, 0.0), (35, 0.52, 0.09), (50, 0.62, 0.0), (67, 0.71, -0.13), (84, 0.58, 0.0), (99, 0.49, 0.08), (113, 0.55, -0.02), (129, 0.57, -0.1), (152, 0.42, 0.0), (180, 0.1, 0.05))


def vine_leaf(m, root, d, size, tone, *, fold=0.24):
    """A pleated five-lobed leaf at the end of its stalk. d is its direction, with any climb."""
    d = unit(d)
    side = unit(np.cross(Y, d))
    up, root = np.cross(d, side), V(*root)
    hub = root + d * size * 0.2
    for s in (-1, 1):
        ring, uv, tones = [], [], []
        for a, reach, sag in LOBES:
            u, v = s * reach * sin(a * pi / 180), reach * cos(a * pi / 180)
            ring.append(hub + (d * v + side * u * cos(fold) + up * (abs(u) * sin(fold) + sag + 0.04)) * size)
            uv.append(m.paint.uv("palm", 0.5 + u * 0.7, 0.25 + v * 0.88))
            tones.append(tint(tone, (1.18 if sag < 0 else 1.02) * (1.05 if s < 0 else 0.93)))
        g = object()
        for i in range(len(ring) - 1):
            m.face([hub, ring[i], ring[i + 1]], [tint(tone, 0.82), tones[i], tones[i + 1]], up, uv=[m.paint.uv("palm", 0.5, 0.25), uv[i], uv[i + 1]], smooth=g)


def gourd_stalk(m, at, h, r, lean, tone):
    """A ridged stalk with a flared foot and a cut end."""
    path = [V(*at) + V(*q) for q in ((0, 0, 0), (0.1 * lean[0], 0.4 * h, 0.1 * lean[1]), (0.45 * lean[0], 0.8 * h, 0.45 * lean[1]), (lean[0], h, lean[1]))]
    a = np.arange(11) * tau / 10
    ridge = np.where(np.arange(11) % 2, 0.72, 1.0)
    rows, tones = [], []
    for k, (p, w) in enumerate(zip(path, (1.75, 0.95, 0.72, 0.85))):
        q = a + 0.35 * k
        tilt = V(0, 0, 0) if k < 2 else V(lean[0], 0, lean[1]) * 0.12
        rows.append(np.column_stack((p[0] + r * w * ridge * np.sin(q), np.full(11, p[1]) - (np.sin(q) * tilt[0] + np.cos(q) * tilt[2]) * w, p[2] + r * w * ridge * np.cos(q))))
        tones.append(lay(np.broadcast_to(tint(tone, 0.75 + 0.18 * k), (11, 3)), tint(tone, 0.5), 0.6 * (ridge < 1)))
    web(m, rows, tones, flip=True, group=object())
    m.face(rows[-1][:-1], "d8cf9a", Y)


def coil(m, at, d, size, tone):
    """A tendril: out along the ground, then round into a spring."""
    d, side = unit(d), unit(np.cross(Y, d))
    t = np.linspace(0, 1, 12)
    r = size * 0.2 * (1 - 0.65 * t)
    q = np.maximum(t - 0.35, 0) * 13
    path = [V(*at) + d * (size * min(k, 0.45) * 1.6) + d * w * sin(a) + side * w * (1 - cos(a)) * 0.9 + Y * size * (0.25 * sin(pi * k) + 0.16 * k) for k, w, a in zip(t, r, q)]
    m.pipe(path[:10], np.linspace(0.0065, 0.003, 10), [tint(tone, 0.9 + 0.35 * k) for k in t[:10]], 3, caps=False)


def squash_blossom(m, at, axis, r):
    """A yellow trumpet with five pointed lobes."""
    part = Mesh()
    trumpet(part, V(0, 0, 0), unit(axis), r, [(0, 0.14), (0.55, 0.32), (1.0, 0.66), (1.12, 1.12)], ["8fae3c", "f0a51e", "ffc62e", "ffe25e"], 10, points=5, flare=0.2)
    for f in part.faces:
        f[2][:] = 6
    m.put(part, V(*at))
    m.lathe(V(*at) + unit(axis) * r * 0.2, [(r * 0.12, 0.0, "d98a1e"), (r * 0.13, r * 0.5, "ffb52e"), (0.0, r * 0.66, "ffd45a")], 5, "ffb52e", axis=unit(axis), smooth=True, caps=False)


def pumpkin_plot(stage):
    """Six vines at fixed planting points. The stages run from seed leaves to ripe fruit."""
    m = Bench(ao=0.1, soft=62, rough=0.72, paint=Art("leaf", "palm") if stage == 0 else Art("palm"))
    moss = "6f9a48"
    for i, x in enumerate((-0.82, 0, 0.82)):
        for j, z in enumerate((-0.55, 0.55)):
            s, p, seed = 1 if (i + j) % 2 else -1, V(x, 0.079, z), i * 2 + j
            if stage == 0:
                # Two plump seed leaves and the first true leaf between them.
                a = 2.1 * seed + 0.4
                stem(m, [p - Y * 0.012, p + Y * 0.022, p + Y * 0.034], 0.0125, 0.009, ["7f9a4a", "a9c46a"], n=6, steps=1)
                for k in (0, 1):
                    d = heading(a + k * pi)
                    q = p + Y * 0.032
                    leafy(m, over(q, q + d * 0.062 + Y * 0.026, q + d * 0.128 + Y * 0.012, 6), 0.082, ("86b04a", "7aa844")[k], outline=((0, 0.24), (0.2, 0.8), (0.5, 1.0), (0.82, 0.78), (1, 0.0)), across=4, fold=0.14, curl=-0.18, base=0.84, tip=1.14)
                d = heading(a + 1.3)
                vine_leaf(m, p + Y * 0.036 + d * 0.012, d + Y * 0.5, 0.105, "7fb04a", fold=0.4)
                continue
            shrink = 1 - 0.061 * ((i + j) % 3)
            r = (0.113 if stage == 1 else 0.236) * shrink
            fruit = p + V(0.159 * s, 0.017, 0.29)
            body = Mesh()
            squash(body, r * 0.985, r * 1.36, 9, turn=1.3 * seed, seed=seed, step=4, rows=1)
            if stage == 1:
                for f in body.faces:
                    f[1][:] = ramp(f[1] @ (0.3, 0.59, 0.11) / 255, [(0.3, "1f5a30"), (0.45, "3f8f3f"), (0.62, "7cbc52"), (0.75, "b4dc7c")])
            m.put(body, fruit)
            top = fruit + Y * r * 1.14
            lean = (-0.32 * r * s, -0.42 * r)
            gourd_stalk(m, top, r * 0.5, r * 0.115, lean, "7f9a48" if stage == 2 else "8fb452")
            end = top + V(lean[0], r * 0.46, lean[1])
            if stage == 2:
                run = [p + Y * 0.012, p + V(0.05 * s, 0.05, 0.05), p + V(-0.03 * s, 0.22, 0.06), end + V(0.02 * s, 0.035, -0.05), end]
            else:
                run = [p + Y * 0.012, p + V(0.03 * s, 0.05, 0.09), p + V(0.1 * s, 0.09, 0.17), end + V(0, 0.022, -0.03), end]
            stem(m, run, 0.02 if stage == 2 else 0.017, 0.013, [tint(moss, 0.7), moss, "9ab85c"], n=5, steps=2)
            creep = [p + Y * 0.014, p + V(-0.12 * s, 0.045, -0.05), p + V(-0.24 * s, 0.012, -0.13), p + V(-0.31 * s, 0.022, -0.24)]
            creep = stem(m, creep if stage == 2 else [q * 0.75 + p * 0.25 for q in creep], 0.017, 0.008, [tint(moss, 0.7), moss, "a6c468"], n=5, steps=2)
            coil(m, creep[-1], V(-0.6 * s, 0, -0.8), 0.1 if stage == 2 else 0.08, "a6c468")
            for n in range(5 + 2 * stage):
                rad = (0.228, 0.286)[stage - 1]
                a = n * 2.4 + i + j
                d = heading(a)
                out, rise = 0.058 + 0.028 * (n % 3), (0.07, 0.165, 0.115)[n % 3]
                root = p + (d * out + Y * rise) * (0.32 + 0.4 * stage)
                tilt = (0.12, 0.42, 0.26)[n % 3]
                stem(m, [p + Y * 0.01, (p + root) / 2 + Y * 0.02 - d * 0.012, root + d * rad * 0.14], 0.0105, 0.0075, [tint(moss, 0.75), "9ab85c"], n=4, steps=1)
                vine_leaf(m, root, d + Y * tilt, rad * (1.02 - 0.08 * (n % 3 == 1)), ("9cc044", "7fb04c", "5a9e58", "68a552")[(n + j) % 4])
            if (stage == 2 and seed in (1, 4)) or (stage == 1 and seed in (0, 3, 5)):
                b = p + V(0.15 * s, 0.1 + 0.075 * stage, -0.12)
                stem(m, [p + Y * 0.02, p + V(0.08 * s, 0.09 + 0.06 * stage, -0.05), b], 0.0075, 0.0065, [moss, "a6c468"], n=4, steps=2)
                squash_blossom(m, b, V(0.45 * s, 0.75, -0.2 if seed % 2 else 0.35), 0.062)
    return m


# Climbing roses on timber


def rose(m, at, axis, r, tones, *, turn=0.0):
    """A small double rose: a cupped outer whorl, an inner whorl and a furled heart."""
    deep, body, edge = tones
    wide = ((0.12, -0.12, 0.44), (0.62, 0.02, 1.0), (1.0, 0.16, 0.74))
    snug = ((0.22, 0.12, 0.7), (0.58, 0.44, 0.9))
    petals(m, at, axis, r, r * 0.6, 5, wide, [deep, body, edge], turn=turn, fold=0.16, vary=0.08, droop=0.1)
    petals(m, at, axis, r, r * 0.4, 5, snug, [tint(body, 0.8), edge], turn=turn + 0.7, fold=0.24, vary=0.08)
    m.lathe(at, [(r * 0.2, r * 0.05, tint(deep, 0.9)), (r * 0.3, r * 0.3, body), (r * 0.17, r * 0.52, edge), (0.0, r * 0.42, deep)], 6, body, axis=axis, phase=turn, smooth=True, caps=False)


def spray(m, at, d, size, tone, *, seed=0):
    """Three folded rose leaflets on a short stalk. d is its direction, with any climb."""
    d = unit(d)
    side = np.cross(Y, d)
    side = unit(side) if np.linalg.norm(side) > 0.05 else X
    n = np.cross(d, side)
    hub = V(*at) + d * size * 0.42
    m.face([V(*at) - side * size * 0.018, hub, V(*at) + side * size * 0.018], tint(tone, 0.7), n)
    for k, turn, long in ((0, 0.12 * sin(seed), 0.6), (1, 1.02, 0.5), (2, -1.02, 0.5)):
        v = d * cos(turn) + side * sin(turn)
        w = np.cross(n, v) * long * size * 0.4
        root, tip = hub, hub + v * long * size - n * long * size * 0.13
        mid = hub + v * long * size * 0.46 + n * size * 0.012
        lit = 1 + 0.09 * sin(seed * 2.3 + k * 2)
        for s in (-1, 1):
            edge = mid + w * s + n * size * 0.055
            uv = m.paint.uv("leaf", np.array([0.5, 0.5 + 0.48 * s, 0.5, 0.5]), np.array([0.02, 0.5, 0.98, 0.45]))
            g, rim = object(), tint(tone, 1.2 * lit * (1.05 if s < 0 else 0.93))
            m.face([root, edge, mid], [tint(tone, 0.78 * lit), rim, tint(tone, 0.98 * lit)], n, uv=uv[[0, 1, 3]], smooth=g)
            m.face([mid, edge, tip], [tint(tone, 0.98 * lit), rim, tint(tone, 1.3 * lit)], n, uv=uv[[3, 1, 2]], smooth=g)


def rose_arch():
    """A timber gateway under a painted cap board, with a rose climbing each post."""
    timber = Mesh()
    grain = Random(6)
    z, oak = -0.163, "a2583a"
    tone = lambda c=oak: tint(c, grain.uniform(0.94, 1.05))
    for x in (-1.423, 1.417):
        plank(timber, (x, 1.31, z), (0.18, 2.62, 0.23), tone(), bevel=0.02)
        plank(timber, (x, 2.925, z), (0.2, 0.74, 0.262), tone("8f4a32"), bevel=0.02)
        plank(timber, (x, 0.055, z), (0.212, 0.11, 0.262), tone("8f4a32"), bevel=0.022)
        # Draw pegs through each joint.
        for y in (2.7, 3.15):
            for s in (-1, 1):
                nail(timber, (x + (0.045 if y > 3 else -0.045), y, z + s * 0.131), Z * s, 0.017, "c98d58")
    # The header is two rails with three boards let in between them.
    for y, tall, deep in ((3.225, 0.14, 0.24), (2.628, 0.146, 0.24)):
        plank(timber, (-0.003, y, z), (3.29, tall, deep), tone(), bevel=0.018)
    for k in range(3):
        plank(timber, (-0.003, 2.778 + 0.151 * k, z), (3.2, 0.147, 0.168), tone("995237"), bevel=0.01)
    for k in (-1, 0, 1):
        plank(timber, (0.7 * k - 0.003, 2.927, z), (0.1, 0.46, 0.2), tone("8f4a32"), bevel=0.014)
    for s, x in ((-1, -1.058), (1, 1.052)):
        plank(timber, (x, 2.505, z), (0.13, 1.1, 0.12), tone("a55c3c"), R=rot(s * 41.5, Z), bevel=0.014)
        for u, v in ((-0.36, -0.36), (0.3, 0.3)):
            nail(timber, (x - s * u, 2.505 + v * 1.13, z + 0.06), Z, 0.014, "c98d58")
            nail(timber, (x - s * u, 2.505 + v * 1.13, z - 0.06), -Z, 0.014, "c98d58")
    # Painted cap board with a drip lip, and a turned finial over each post.
    for y, tall, wide, deep, c in ((3.283, 0.046, 3.47, 0.44, "1c6a72"), (3.346, 0.086, 3.55, 0.52, "238089")):
        plank(timber, (-0.003, y, z), (wide, tall, deep), c, bevel=0.018, edge=1.32, end=1.05)
    for x in (-1.403, 1.437):
        timber.lathe(V(x, 0, z), [(0.118, 3.386, "1c6a72"), (0.122, 3.402, "2f95a0"), (0.105, 3.412, "238089"), (0.085, 3.43, "1c6a72"), (0.094, 3.452, "2b8d97"), (0.078, 3.49, "238089"), (0.04, 3.548, "3aa3ad"), (0.0, 3.585, "5fc0c4")], 10, "238089", smooth=True, caps=False)
        timber.lathe(V(x, 0, z), [(0.0865, 3.424, "b98238"), (0.0915, 3.4315, "f0bf62"), (0.0865, 3.439, "c08c3e")], 10, "e2a84a", smooth=True, caps=False)
    m = Bench(ao=0.12, soft=40, rough=0.76, paint=Art("leaf"))
    coral, cream, gold = ("8f1f30", "d8404f", "ff9490"), ("c99a4e", "fbe4ae", "fff8dc"), ("c4710f", "ffb83a", "ffe08a")
    greens = ("5f9a46", "7fb245", "a4c84c", "4a8454", "8fbc44")
    for s, x in ((-1, -1.423), (1, 1.417)):
        rng = Random(20 + s)
        for strand in range(2):
            # The two stems twine opposite ways, and both come round to the front below the header.
            spin, start, top = ((1.55 * s, 2.33 * s, 2.5), (-1.6 * s, 3.4 * s, 2.45))[strand]
            path = []
            for y in np.linspace(0.012, top, 9):
                a = start + spin * y
                # Hold to the post, a hand's width off its square section.
                u, v = sin(a), cos(a)
                k = 1 / (abs(u) ** 5 + abs(v) ** 5) ** 0.2
                path.append(V(x + (0.09 + 0.026) * u * k, y, z + (0.115 + 0.026) * v * k))
            if strand == 0:
                # The leader climbs over the header and lies along the cap board.
                path += [V(x + s * 0.02, 2.68, 0.01), V(x + s * 0.045, 2.92, 0.03), V(x + s * 0.02, 3.16, 0.075), V(x - s * 0.05, 3.345, 0.14), V(x - s * 0.18, 3.415, 0.04), V(x - s * 0.36, 3.412, -0.05)]
            else:
                path += [V(x - s * 0.17, 2.64, 0.0), V(x - s * 0.38, 2.83, -0.02), V(x - s * 0.62, 2.93, -0.02)]
            line = stem(m, path, 0.021 - 0.004 * strand, 0.0075, ["6b4a30", "7a5a36", "6f8a3c", "8fae4c"], n=4, steps=2)
            count = len(line)
            for j in range(2, count):
                p, along = line[j], unit(line[min(j + 1, count - 1)] - line[j - 1])
                out = (p - V(x, p[1], z)) * V(1, 0, 1) if p[1] < 2.6 else V(0.2 * s, 0, 1)
                out = unit(out)
                thick = 1 if p[1] < 0.5 else 2
                if p[1] < 0.2:
                    continue
                for q in range(thick):
                    side = np.cross(along, out) * (1 if (j + q) % 2 else -1)
                    d = out * rng.uniform(0.4, 1.0) + side * rng.uniform(0.6, 1.2) + V(0, rng.uniform(-0.6, 0.1), 0.25 * (p[1] > 0.6))
                    # Leaves turn their upper side to the light, so none point up.
                    d[1] = -0.6 * abs(d[1])
                    if p[1] > 3.3:
                        # On the cap board they lie flat.
                        d = V(rng.uniform(-1, 1), rng.uniform(-0.05, 0.12), rng.uniform(-0.5, 1))
                    size = rng.uniform(0.27, 0.36) * (1.0 if p[1] > 0.5 else 0.72) * (0.66 if p[2] < z - 0.05 else 1)
                    spray(m, p, d, size, greens[(j * 2 + q + strand) % 5], seed=j + q)
        # Roses gather where the light falls: low on the post, at the brace and under the cap.
        for i, (dx, y, dz, face, r, tones) in enumerate((
            (0.12, 0.72, 0.18, (0.45, 0.25, 0.85), 0.088, gold), (-0.08, 0.9, 0.23, (-0.35, 0.3, 0.88), 0.096, cream), (0.15, 1.24, 0.14, (0.7, 0.3, 0.62), 0.092, coral),
            (-0.05, 1.42, 0.24, (-0.2, 0.25, 0.95), 0.1, gold), (-0.16, 1.8, 0.14, (-0.7, 0.3, 0.65), 0.086, cream), (0.05, 1.94, 0.24, (0.15, 0.3, 0.93), 0.104, coral),
            (0.16, 2.24, 0.14, (0.7, 0.35, 0.6), 0.088, gold), (-0.06, 2.62, 0.24, (-0.15, 0.2, 0.95), 0.096, cream), (0.09, 2.84, 0.24, (0.3, 0.25, 0.92), 0.1, coral),
            (-0.3, 2.86, 0.2, (-0.3, 0.3, 0.9), 0.086, coral), (0.0, 3.2, 0.33, (0.05, 0.35, 0.93), 0.102, gold), (-0.2, 3.43, 0.24, (-0.15, 0.8, 0.55), 0.09, coral),
        )):
            face = V(face[0] * s, face[1], face[2])
            # Each bloom stands clear of the leaves on its own stalk.
            p = V(x + s * dx * (1 if abs(x + s * dx) < 1.69 else 0.6), y, z + dz) + unit(face) * 0.085
            back = p - unit(face) * r * 0.75
            stem(m, [back - unit(face) * 0.09 - Y * 0.06, back, p], 0.0065, 0.006, ["6f8a3c", "8fae4c"], n=4, steps=1)
            rose(m, p, unit(face), r * 1.15, tones, turn=i * 1.1)
            k = 1 if i % 2 else -1
            spray(m, back, face * 0.5 + V(k, -0.25, 0.0), 0.28, greens[i % 5], seed=i)
    return together(exterior(timber), m)


# Mossy columns

SLATE, ASH, TEALWARE, BRONZE = "8b91a6", "bbb4a2", "357d74", "83594a"


def octagon(r, y, cut):
    """Sixteen points: an eight-sided ring, vertex to +Z, with its corners planed off."""
    out = []
    for k in range(8):
        a = k * pi / 4
        p, before, after = (V(sin(b) * r, y, cos(b) * r) for b in (a, a - pi / 4, a + pi / 4))
        w = cut / (0.765 * r)
        out += [p + (before - p) * w, p + (after - p) * w]
    return out


def dressed(m, x, z, rings, tone, seed, *, lit=1.13, top=False):
    """Cut stone in eight planes. Its bevels are worn pale. rings lists (radius, height, tone or None)."""
    rng = Random(seed)
    cuts = [0.02 * rng.uniform(0.75, 1.5) * rings[0][0] / 0.58 for _ in range(8)]
    rows = []
    for r, y, *_ in rings:
        ring = octagon(r, y, 0.02)
        for k in range(8):
            a = octagon(r, y, cuts[k])
            ring[2 * k], ring[2 * k + 1] = a[2 * k], a[2 * k + 1]
        rows.append([p + V(x, 0, z) for p in ring])
    for (lo, hi), (ra, rb) in zip(pairwise(rows), pairwise(rings)):
        span = np.hypot(rb[1] - ra[1], rb[0] - ra[0])
        ca, cb = (ra[2] if len(ra) > 2 else tone), (rb[2] if len(rb) > 2 else tone)
        for i in range(16):
            j = (i + 1) % 16
            quad = [lo[i], lo[j], hi[j], hi[i]]
            if min(np.linalg.norm(quad[0] - quad[1]), np.linalg.norm(quad[2] - quad[3]), np.linalg.norm(quad[0] - quad[3])) < 1e-6:
                continue
            plane = span > 0.05 and i % 2
            k = (0.96 if plane else lit) * (1 + 0.04 * sin(i * 2.7 + seed))
            low, high = tint(ca, k), tint(cb, k * 1.05)
            if not plane:
                m.face(quad, [low, low, high, high])
                continue
            # Inner columns keep the shade of a neighbouring rib near the edges.
            uv = np.array(facet(m, quad, rng))
            for a, b in pairwise((0.0, 0.24, 0.76, 1.0) if span > 0.3 else (0.0, 1.0)):
                m.face([mix(quad[0], quad[1], a), mix(quad[0], quad[1], b), mix(quad[3], quad[2], b), mix(quad[3], quad[2], a)], [low, low, high, high], uv=[mix(uv[0], uv[1], a), mix(uv[0], uv[1], b), mix(uv[3], uv[2], b), mix(uv[3], uv[2], a)])
    if top:
        r, y, *_ = rings[-1]
        hub = V(x, y, z)
        inner = [hub + (p - hub) * 0.55 for p in rows[-1]]
        for i in range(16):
            j = (i + 1) % 16
            for quad in ([rows[-1][i], rows[-1][j], inner[j], inner[i]], [inner[i], inner[j], hub]):
                plan = [m.paint.uv("stone", 0.5 + 0.42 * (p[0] - x) / r, 0.5 + 0.46 * (p[2] - z) / r) for p in quad]
                m.face(quad, tint(tone, 1.08), Y, uv=plan)


def facet(m, quad, rng):
    """Lay one plane on its own piece of the stone swatch, long side along the strokes."""
    a, b = np.linalg.norm(quad[1] - quad[0]), np.linalg.norm(quad[3] - quad[0])
    long, short = max(a, b), min(a, b)
    w, h = min(0.96, long / 1.6), min(0.9, short / 0.8)
    s, t = rng.uniform(0, 1 - w), rng.uniform(0, 1 - h)
    box = [(s, t), (s + w, t), (s + w, t + h), (s, t + h)] if a >= b else [(s, t), (s, t + h), (s + w, t + h), (s + w, t)]
    return [m.paint.uv("stone", *q) for q in box]


def shaft(m, x, z, drums, seed):
    """Stone drums stacked with a fine chamfered joint between them. drums lists (radius, height)."""
    rings = [(*drums[0], "777d92")]
    for r, y in drums[1:-1]:
        rings += [(r + 0.0005, y - 0.011, SLATE), (r - 0.011, y, "565b6e"), (r - 0.0005, y + 0.011, "7f859a")]
    dressed(m, x, z, [*rings, (*drums[-1], "868ca1")], SLATE, seed)


def flute(m, x, z, a, r0, r1, y0, y1, w0, w1, seed):
    """A rounded rib standing on a corner of the shaft, chipped here and there."""
    rng = Random(seed)
    d, s = heading(a), heading(a + pi / 2)
    f = np.array([-1.0, -0.62, 0.0, 0.62, 1.0])
    bulge = np.array([-0.35, 0.42, 0.8, 0.42, -0.35])
    rows, tones, uv = [], [], []
    ys = np.linspace(y0, y1, 6)
    for k, y in enumerate(ys):
        q = (y - y0) / (y1 - y0)
        r, w = r0 + (r1 - r0) * q, (w0 + (w1 - w0) * q) / 2
        chip = 1 - 0.1 * rng.random() * (0 < k < 5)
        rows.append(V(x, y, z) + d * (r + bulge * w * chip)[:, None] + s * (f * w * chip)[:, None])
        tones.append([tint(ASH, lit * (0.9 + 0.12 * q)) for lit in (0.6, 1.0, 1.22, 1.02, 0.58)])
        uv.append(m.paint.uv("stone", 0.05 + 0.9 * q, np.array([0.1, 0.2, 0.3, 0.4, 0.5]) + 0.1 * (seed % 5)))
    web(m, rows, tones, np.array(uv), flip=True, group=object())


def hoop(m, x, z, r, y0, y1, tone, seed, *, studs=False, groove=False):
    """An eight-sided metal band, rolled at both edges."""
    b, mid = 0.016, (y0 + y1) / 2
    dark = tint(tone, 0.62)
    rings = [(r - 0.045, y0, dark), (r - b * 0.7, y0, dark), (r, y0 + b, tone)]
    if groove:
        rings += [(r, mid - 0.016, tint(tone, 1.12)), (r - 0.012, mid - 0.008, dark), (r - 0.012, mid + 0.008, dark), (r, mid + 0.016, tint(tone, 1.12))]
    rings += [(r, y1 - b, tint(tone, 1.06)), (r - b * 0.7, y1, tint(tone, 1.3)), (r * 0.62, y1 + 0.002, tint(tone, 0.8))]
    dressed(m, x, z, rings, tone, seed, lit=1.1)
    if studs:
        for k in range(8):
            a = (k + 0.5) * pi / 4
            d = heading(a)
            m.lathe(V(x, mid, z) + d * (r * cos(pi / 8) - 0.002), [(0.02, 0.0, dark), (0.0175, 0.009, tint(tone, 1.3)), (0.008, 0.016, tint(tone, 1.7)), (0.0, 0.0175, tint(tone, 1.8))], 8, tone, axis=d, smooth=True, caps=False)


def plinth(m, x, z, r, seed):
    """The shared foot of both columns: a stone base, a pale step, a glazed drum and a brass hoop."""
    k = r / 0.58
    dressed(m, x, z, [(r - 0.01, 0.0, "6a7084"), (r, 0.012, "777d92"), (r, 0.285, SLATE), (r - 0.034, 0.32, "8f95a8"), (0.5 * k - 0.02, 0.322, "7b8197")], SLATE, seed, lit=1.07)
    dressed(m, x, z, [(0.5 * k, 0.31, "99927f"), (0.5 * k, 0.4, ASH), (0.5 * k - 0.026, 0.43, "cfc8b5"), (0.44 * k - 0.02, 0.432, "8b8576")], ASH, seed + 1)
    drum = 0.44 * k
    dressed(m, x, z, [(drum, 0.425, "255c57"), (drum, 0.815, TEALWARE)], TEALWARE, seed + 2, lit=1.25)
    # A pale painted frame and a brass boss on each face.
    flat, half = drum * cos(pi / 8), drum * sin(pi / 8)
    for i in range(8):
        a = (i + 0.5) * pi / 4
        d, s = heading(a), heading(a + pi / 2)
        place = lambda u, v, lift: V(x, v, z) + d * (flat + lift) + s * u
        w, y0, y1, t = half - 0.036 * k, 0.485, 0.762, 0.0125
        for u0, u1, v0, v1 in ((-w, w, y0, y0 + t), (-w, w, y1 - t, y1), (-w, -w + t, y0 + t, y1 - t), (w - t, w, y0 + t, y1 - t)):
            m.face([place(u0, v0, 0.0022), place(u1, v0, 0.0022), place(u1, v1, 0.0022), place(u0, v1, 0.0022)], ["57a293", "57a293", "8ccbb6", "8ccbb6"], d, norm=d)
        m.lathe(place(0, (y0 + y1) / 2, -0.002), [(0.044 * k, 0.0, "8a5a24"), (0.04 * k, 0.011, "d79b45"), (0.018 * k, 0.021, "f3c56c"), (0.0, 0.0225, "ffdc8c")], 4, "e2a84a", axis=d, caps=False)
    hoop(m, x, z, 0.5 * k, 0.808, 0.913, "c58b42", seed + 3, groove=True)


def cushion(m, at, radii, seed):
    """A soft hummock of moss with a ragged foot."""
    rng = Random(seed)
    n = 13
    a = np.arange(n + 1) * tau / n
    lobes = [rng.uniform(0, tau) for _ in range(3)]
    ragged = 1 + 0.1 * np.sin(3 * a + lobes[0]) + 0.07 * np.sin(5 * a + lobes[1])
    rows, tones, uv = [], [], []
    for q, (w, h, lit) in enumerate(((1.0, -0.42, 0.46), (1.06, -0.05, 0.74), (0.9, 0.42, 0.98), (0.54, 0.84, 1.13), (0.0, 1.0, 1.18))):
        droop = 0.16 * np.sin(4 * a + lobes[2]) * (q == 0)
        rows.append(V(*at) + np.column_stack((radii[0] * w * ragged * np.sin(a), radii[1] * (h + droop), radii[2] * w * ragged * np.cos(a))))
        tones.append([tint("7ea35a", lit * (1 + 0.1 * sin(3 * b + lobes[1]))) for b in a])
        uv.append(m.paint.uv("moss", 0.5 + (0.1 + 0.36 * w) * np.sin(a + seed), 0.5 + (0.1 + 0.36 * w) * np.cos(a + seed)))
    uv[-1] = np.broadcast_to(m.paint.uv("moss", 0.5, 0.5), uv[-1].shape)
    web(m, rows, tones, np.array(uv), flip=True, group=object())


def mantle(m, x, z, r, y, seed, *, inner=0.5, hang=0.16, skirt=0.03):
    """Moss lying over the rim of a stone ring and hanging down its sides in tongues."""
    n = 40
    a = np.arange(n + 1) * tau / n
    # Distance from the axis to the octagon along each heading.
    edge = r * cos(pi / 8) / np.cos((a % (pi / 4)) - pi / 8)
    wave = lambda *w: sum(np.sin(k * a + seed * k) * q for k, q in w)
    bare = edge * (inner + wave((3, 0.09), (5, 0.06), (8, 0.03)))
    low = hang * np.clip(0.55 + wave((4, 0.3), (7, 0.26), (11, 0.16)), 0.06, 1.35)
    ring = lambda k, h: np.column_stack((x + k * np.sin(a), y + h * np.ones(n + 1), z + k * np.cos(a)))
    puff = 0.034 + 0.01 * wave((6, 0.7), (9, 0.6))
    rows = [ring(bare, 0.001), ring(bare * 0.55 + edge * 0.45, puff * 0.9), ring(edge * 0.93, puff), ring(edge + skirt * 0.75, puff * 0.35), ring(edge + skirt, -0.35 * low), ring(edge + skirt * 0.8, -0.8 * low), ring(edge + 0.002, -low - 0.012)]
    rows = [np.vstack((p[:-1], p[:1])) for p in rows]
    tones = [[tint("82a85c", k * (1 + 0.1 * sin(5 * b + seed))) for b in a] for k in (0.62, 1.04, 1.16, 1.1, 0.94, 0.76, 0.52)]
    s = np.abs((a / tau * 6) % 2 - 1)
    uv = [m.paint.uv("moss", 0.04 + 0.92 * s, t) for t in (0.05, 0.24, 0.42, 0.52, 0.66, 0.8, 0.95)]
    web(m, rows, tones, np.array(uv), group="mantle%d" % seed)


def trail(m, path, size, tones, seed):
    """An ivy stem with paired leaves that shrink towards the tip."""
    line = stem(m, path, 0.0115, 0.004, ["5a4a2e", "5f7a3a", "86a34a"], n=4, steps=3)
    out = unit((V(*path[-1]) - V(*path[0])) * V(1, 0, 1) + 1e-6)
    for j in range(2, len(line)):
        k = size * (1.08 - 0.45 * j / len(line))
        for s in (-1, 1) if j % 2 else (1 if j % 4 else -1,):
            side = np.cross(Y, out) * s
            d = unit(side * 0.85 + out * (0.5 + 0.2 * sin(j + seed)) - Y * 0.62)
            ivy(m, line[j], d, out, k * (1 + 0.12 * sin(j * 2.1 + seed)), tones[(j + (s > 0)) % len(tones)])


def ivy(m, at, d, face, size, tone):
    """A small three-pointed leaf hanging with its upper side turned outwards."""
    n = unit(face + Y * 0.35 - d * ((face + Y * 0.35) @ d))
    w = np.cross(n, d)
    root = at + n * size * 0.06
    place = lambda u, v, h: root + (w * u + d * v + n * h) * size
    for s in (-1, 1):
        ring = [(0.02, 0.02, 0.0), (0.44, 0.1, 0.07), (0.52, 0.4, 0.05), (0.3, 0.62, 0.05), (0.0, 1.06, -0.08)]
        pts = [place(s * u, v, h) for u, v, h in ring]
        uv = m.paint.uv("leaf", np.array([0.5 + s * u * 0.92 for u, *_ in ring]), np.array([0.03 + 0.9 * v for _, v, _ in ring]))
        hub, g = place(0, 0.36, 0.02), object()
        c = [tint(tone, k * (1.05 if s < 0 else 0.93)) for k in (0.8, 1.12, 1.24, 1.14, 1.3)]
        for i in range(4):
            m.face([hub, pts[i], pts[i + 1]], [tint(tone, 0.86), c[i], c[i + 1]], n, uv=[m.paint.uv("leaf", 0.5, 0.36), uv[i], uv[i + 1]], smooth=g)


def fernery(m, at, lean, height, count, seed):
    """A sheaf of blades with mint and straw tips, springing from the moss."""
    rng = Random(seed)
    mint = [(0, "2f5a3c"), (0.4, "4f8c50"), (0.75, "6fb888"), (1, "a2e2bc")]
    straw = [(0, "34603a"), (0.4, "6a9448"), (0.72, "a8b058"), (1, "e8cf74")]
    for i in range(count):
        a = seed + i * 2.4
        d = heading(a) * rng.uniform(0.14, 0.26) + lean * 0.12
        h = height * (1.0 if i == 0 else rng.uniform(0.5, 0.92))
        k = 0.35 if i == 0 else 1.0
        tip = V(*at) + d * k + Y * h
        grass(m, over(V(*at), V(*at) + d * k * 0.36 + Y * h * 0.66, tip, 5), rng.uniform(0.05, 0.068), (mint, straw)[i % 3 == 1], roll=0.4 * sin(i * 2.1), bulge=0.7)


IVY = ("4f9466", "6aa84c", "8fbc4a", "3f8268")


def crowned(m, x, z, r, y, places, drop, top, seed):
    """Moss, ivy and blades over a column head. places lists headings in turns."""
    for i, q in enumerate(places):
        a = q * tau
        d = heading(a)
        rim = r * cos(pi / 8) / cos((a % (pi / 4)) - pi / 8)
        k = 1 + 0.12 * sin(i * 2.3 + seed)
        cushion(m, V(x, y - 0.01, z) + d * (rim - 0.035), (0.19 * k, 0.105 * k, 0.17 * k), seed + i)
        cushion(m, V(x, y - 0.14, z) + d * (rim + 0.022) + heading(a + pi / 2) * 0.16, (0.105, 0.085, 0.09), seed + i + 40)
        o = V(x, y, z) + d * (rim + 0.06)
        fall = drop * (0.78 + 0.22 * sin(i * 1.9 + seed))
        sway = heading(a + pi / 2) * 0.05 * sin(i * 2.7)
        trail(m, [o - d * 0.12 + Y * 0.03, o + d * 0.055 + Y * 0.045, o + d * 0.085 - Y * fall * 0.28, o + d * 0.055 - Y * fall * 0.62 + sway, o + d * 0.08 - Y * fall + sway * 1.6], 0.15, IVY, i + seed)
        trail(m, [o - d * 0.13 + heading(a + 1.2) * 0.1 + Y * 0.0, o + heading(a + 1.2) * 0.13 + Y * 0.03, o + d * 0.045 + heading(a + 1.2) * 0.15 - Y * fall * 0.22, o + d * 0.035 + heading(a + 1.2) * 0.16 - Y * fall * 0.5], 0.125, IVY[::-1], i + seed + 7)
        fernery(m, V(x, y + 0.055, z) + d * (rim - 0.07), d, top * (1.0 if i % 3 == 0 else 0.82), 6, i + seed)


def stone_pier():
    """A short fluted pier with a flat capital, bronze bands and a mossy crown."""
    m = Bench(ao=0.16, soft=19, rough=0.82, paint=Art("stone", "moss", "leaf"))
    x, z = -0.026, 0.003
    plinth(m, x, z, 0.58, 4)
    shaft(m, x, z, [(0.366, 0.9), (0.352, 1.64), (0.334, 2.42)], 9)
    for k in range(8):
        flute(m, x, z, k * pi / 4, 0.352, 0.322, 0.905, 2.4, 0.13, 0.098, k)
    for i, y in enumerate((0.901, 1.081, 2.261, 2.401)):
        hoop(m, x, z, 0.407, y, y + 0.078, BRONZE, 20 + i, studs=i in (1, 2))
    dressed(m, x, z, [(0.4, 2.47, "5f657a"), (0.476, 2.482, "6d7388"), (0.5, 2.506, "7a8095"), (0.5, 2.684, SLATE), (0.468, 2.72, "9ca2b4")], SLATE, 31, top=True)
    mantle(m, x, z, 0.476, 2.722, 3, inner=0.62, hang=0.17, skirt=0.034)
    crowned(m, x, z, 0.48, 2.722, (0.05, 0.27, 0.42, 0.55, 0.74, 0.9), 0.86, 0.29, 5)
    return m


def broken_column():
    """A tall fluted column snapped off above its upper bands, with moss and ivy over the break."""
    m = Bench(ao=0.2, soft=19, rough=0.82, paint=Art("stone", "moss", "leaf"))
    x, z = 0.0, -0.03
    plinth(m, x, z, 0.855, 14)
    shaft(m, x, z, [(0.534, 0.9), (0.509, 1.86), (0.482, 2.84), (0.456, 3.8)], 9)
    for k in range(8):
        flute(m, x, z, k * pi / 4, 0.512, 0.44, 0.905, 3.78, 0.15, 0.11, k + 3)
    for i, y in enumerate((0.901, 1.081, 3.631, 3.771)):
        hoop(m, x, z, 0.599, y, y + 0.078, BRONZE, 40 + i, studs=i in (1, 2))
    # The break: a ragged stump above the last band.
    rng = Random(12)
    heights = [3.99, 3.94, 3.9, 3.93, 4.02, 4.07, 4.0, 3.92, 3.9, 3.95, 4.04, 4.1, 4.06, 3.97, 3.91, 3.95]
    low, high = octagon(0.44, 3.84, 0.05), octagon(0.425, 0.0, 0.05)
    low, high = ([p + V(x, 0, z) for p in ring] for ring in (low, high))
    high = [p + Y * h for p, h in zip(high, heights)]
    hub = [V(x, p[1], z) + (p - V(x, p[1], z)) * V(0.5, 1, 0.5) - Y * rng.uniform(0.02, 0.09) for p in high]
    core = V(x, 3.9, z)
    for i in range(16):
        j = (i + 1) % 16
        quad = [low[i], low[j], high[j], high[i]]
        m.face(quad, ["6d7388", "6d7388", "a3a9bb", "a3a9bb"], uv=facet(m, quad, rng))
        for tri, lit in (([high[i], high[j], hub[j]], 1.2), ([high[i], hub[j], hub[i]], 1.1), ([hub[i], hub[j], core], 0.98)):
            m.face(tri, tint("9ea4b4", lit * rng.uniform(0.92, 1.06)), Y, uv=[m.paint.uv("stone", 0.5 + 0.8 * (p[0] - x), 0.5 + 0.8 * (p[2] - z)) for p in tri])
    mantle(m, x, z, 0.57, 3.85, 6, inner=0.72, hang=0.15, skirt=0.034)
    crowned(m, x, z, 0.575, 3.86, (0.08, 0.21, 0.36, 0.52, 0.63, 0.86), 0.86, 0.5, 9)
    return m


MODELS = {
    "tw-grass-tussock": {None: tussock},
    "tw-wildflower-tuft": {None: wildflower},
    "tw-red-woodland-mushroom": {None: toadstool},
    "tw-broadleaf-houseplant": {None: houseplant},
    "tw-daisy-flowerpot": {None: daisy_pot},
    "tw-flower-bucket": {None: flower_bucket},
    "tw-flowerpot": {None: flowerpot},
    "marigold-patch": {None: marigolds},
    "tw-cabbage-patch": {None: cabbage_patch},
    "tw-flowered-timber-arch": {None: rose_arch},
    "tw-mossy-stone-pier": {None: stone_pier},
    "tw-overgrown-column": {None: broken_column},
    "tw-dried-seed-heads": {None: seed_heads},
    "tw-water-lily": {"bloom": water_lily, "pad": partial(water_lily, False)},
    "tw-pink-water-lily": {None: partial(lily_pad, True)},
    "tw-lily-pad": {None: lily_pad},
}

"""Small trees, bushes and a hedge with painted leaf sprays over a shaded crown.

Each foot stands on Y = 0 at the origin. Broadleaved plants share one pale leaf
sheet and conifers share one needle sheet. The mesh colours tint both.
"""

from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, mix, rot, tint, unit
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt
from scipy.spatial import ConvexHull
from softform import catmull
from turned import lay, mottle, ramp, smooth
from wildleaf import radial

GOLDEN = 2.39996
CORNERS = ((-1, 1), (1, 1), (1, -1), (-1, -1))

# Paint

# Half width along a leaf, from its stalk to its tip.
OVAL = ((0, 0), (0.1, 0.42), (0.3, 0.92), (0.5, 1), (0.72, 0.78), (0.9, 0.34), (1, 0))
ROUND = ((0, 0), (0.08, 0.5), (0.28, 0.96), (0.55, 1), (0.8, 0.78), (0.94, 0.42), (1, 0))
LANCE = ((0, 0), (0.12, 0.5), (0.35, 1), (0.6, 0.9), (0.85, 0.42), (1, 0))
NEEDLE = ((0, 0.7), (0.3, 1), (0.7, 0.8), (1, 0))
FLAT = dict(rib=0, fold=0, shade=0)
# Pale leaf tones. Cool in the shade and warm at the tips.
WASH = ((0.0, "8b98a4"), (0.35, "b3bdbb"), (0.7, "dfe3d6"), (1.0, "fffdf0"))


def wash(t):
    return ramp(np.clip(t, 0, 1), WASH) / 255


@lru_cache(None)
def outline(shape):
    """A rounded profile through the listed half widths."""
    t, w = np.array(shape, float).T
    u = np.linspace(0, 1, 97)
    return u, np.clip(PchipInterpolator(t, w)(u), 0, None)


class Canvas:
    """Leaves painted over each other with soft shadows. Angles run clockwise from up."""

    def __init__(self, w, h, ss=2):
        self.size, self.ss = (w, h), ss
        self.c, self.a = np.ones((h * ss, w * ss, 3)), np.zeros((h * ss, w * ss))

    def mark(self, at, angle, length, width, tone, *, shape=OVAL, bend=0.0, fold=0.09, rib=0.14, shade=0.34, base=0.8, tip=1.1):
        """One leaf from its stalk. The far half is darker and the shadow falls below it."""
        k = self.ss
        x, y = np.array(at, float) * k
        length, width = length * k, width * k
        d = np.array([sin(angle), -cos(angle)])
        reach = length + 9 * k
        x0, x1 = int(max(0, x - reach)), int(min(self.a.shape[1], x + reach + 1))
        y0, y1 = int(max(0, y - reach)), int(min(self.a.shape[0], y + reach + 1))
        if x0 >= x1 or y0 >= y1:
            return
        v, u = np.mgrid[y0:y1, x0:x1] + 0.5

        def inside(dx, dy):
            px, py = u - x - dx, v - y - dy
            t = (px * d[0] + py * d[1]) / length
            s = px * -d[1] + py * d[0] - bend * length * np.sin(pi * np.clip(t, 0, 1))
            w = np.interp(t, *outline(shape)) * width - np.abs(t - np.clip(t, 0, 1)) * length
            return t, s, w

        c, a = self.c[y0:y1, x0:x1], self.a[y0:y1, x0:x1]
        if shade:
            _, s, w = inside(0.9 * k, 2.4 * k)
            c *= 1 - shade * np.clip((w - np.abs(s)) / (3.2 * k) + 0.55, 0, 1)[..., None]
        t, s, w = inside(0, 0)
        cover = np.clip(w - np.abs(s) + 0.5, 0, 1)
        cover[w <= 0] = 0
        light = (base + (tip - base) * np.clip(t, 0, 1)) * (1 + fold * np.clip(s / (0.7 * k), -1, 1))
        if rib:
            light += rib * np.clip(1.15 - np.abs(s) / (0.65 * k), 0, 1) * np.clip(1.2 - t, 0, 1)
        c[:] = c * (1 - cover[..., None]) + np.clip(light[..., None] * np.asarray(tone), 0, 1) * cover[..., None]
        a[:] = np.maximum(a, cover)

    def fill(self, x, y, w, h, pixels=1.0):
        k = self.ss
        self.c[y * k : (y + h) * k, x * k : (x + w) * k] = pixels
        self.a[y * k : (y + h) * k, x * k : (x + w) * k] = 1

    def image(self, colours=64):
        """An indexed sheet with four steps of coverage. Colour bleeds past the edges."""
        k, (w, h) = self.ss, self.size
        a = self.a.reshape(h, k, w, k).mean((1, 3))
        c = (self.c * self.a[..., None]).reshape(h, k, w, k, 3).mean((1, 3)) / np.maximum(a, 1e-6)[..., None]
        near = distance_transform_edt(a < 0.35, return_distances=False, return_indices=True)
        c = np.rint(np.clip(c[near[0], near[1]], 0, 1) * 255).astype(np.uint8)
        flat = Image.fromarray(c).quantize(colours, dither=Image.Dither.NONE)
        table = np.array(flat.getpalette("RGB")[: colours * 3], np.uint8).reshape(-1, 3)
        step = np.digitize(a, (0.14, 0.42, 0.72))
        im = Image.fromarray((np.asarray(flat) + len(table) * step).astype(np.uint8), "P")
        rows = [np.column_stack((table, np.full(len(table), q))) for q in (0, 88, 184, 255)]
        im.putpalette(np.vstack(rows).astype(np.uint8).tobytes(), "RGBA")
        return im


def corner(a):
    """How far a rounded square of half size 1 reaches at an angle."""
    return (np.abs(np.cos(a)) ** 5 + np.abs(np.sin(a)) ** 5) ** -0.2


def rosettes(c, x, y, r, rng, *, shape=OVAL, length=(0.4, 0.56), slim=0.3, whorls=8, leaves=7, heart=0.0):
    """A ragged spray that fills its square tile. Dark leaves behind, then pale whorls that open outwards."""
    centre = V(x, y)

    def leaf(hub, a, size, tone, wide=1.0, **kw):
        tip = hub + V(sin(a), -cos(a)) * size - centre
        size *= min(1, r * 0.985 * corner(np.arctan2(*tip)) / max(np.linalg.norm(tip), 1e-6))
        c.mark(hub, a, size, size * slim * wide, tone, shape=shape, **kw)

    if heart:
        c.mark(centre + V(0, r * heart), 0, r * heart * 2, r * heart, wash(0), shape=ROUND, **FLAT)
    for i in range(40):
        a = i * GOLDEN
        q = r * 0.62 * ((i + 0.5) / 40) ** 0.5 * corner(a)
        leaf(centre + V(sin(a), -cos(a)) * q, a + rng.uniform(-0.6, 0.6), r * rng.uniform(*length) * 0.92, wash(rng.uniform(0.0, 0.3)), bend=rng.uniform(-0.08, 0.08), shade=0.25)
    spots = [pi / 4 + j * tau / (whorls - 1) + rng.uniform(-0.12, 0.12) for j in range(whorls - 1)]
    for a, q in [(a, rng.uniform(0.54, 0.6) * corner(a)) for a in spots] + [(rng.uniform(0, tau), 0.08)]:
        hub = centre + V(sin(a), -cos(a)) * r * q
        spin, light = rng.uniform(0, tau), rng.uniform(-0.1, 0.1)
        order = list(range(leaves))
        rng.shuffle(order)
        for n, k in enumerate(order):
            b = spin + k * tau / leaves + rng.uniform(-0.2, 0.2)
            leaf(hub, b, r * rng.uniform(*length) * 0.86, wash(0.52 + 0.32 * n / leaves + light - 0.12 * cos(b)), rng.uniform(0.9, 1.12), bend=rng.uniform(-0.1, 0.1))


def bark(c, x, y, w, h, rng):
    """Broad brushed fibres along the strip. Each groove has a pale lifted edge below it."""
    k = c.ss
    v, u = np.mgrid[0 : h * k, 0 : w * k] / k
    flow = mottle(np.stack([u * 0.012, v * 0.1, u * 0], -1), 1.0, 5, 2)
    c.fill(x, y, w, h, np.clip(wash(0.76) * (1 + 0.16 * flow[..., None]), 0, 1))
    for i in range(66):
        at, size = V(x + rng.uniform(-30, w), y + (i * 0.618 % 1) * h), rng.uniform(40, 120)
        kw = dict(FLAT, shape=LANCE, bend=rng.uniform(-0.03, 0.03), base=1, tip=1)
        if i % 3:
            c.mark(at, pi / 2, size, rng.uniform(1.6, 3.6), wash(rng.uniform(0.45, 1.0)), **kw)
        else:
            c.mark(at + V(3, 1.8), pi / 2, size, 1.5, wash(1), **kw)
            c.mark(at, pi / 2, size, rng.uniform(0.9, 1.7), wash(0) * V(0.95, 0.86, 0.82), **kw)


def bough(c, x, y, length, width, rng, *, shoots=7, splay=1.0, needle=15, taper=1.6):
    """A drooping conifer bough, hung from (x, y). Separate side shoots leave a notched edge."""
    twigs = [(V(x, y + length * 0.7), pi, length * 0.3, 0.7)]
    for i in range(shoots):
        for side in (-1, 1):
            t = 0.03 + 0.83 * (i + (0.22 if side > 0 else 0)) / shoots
            a = side * splay * (1 - 0.4 * t)
            reach = max(width * min(1, 0.7 + 2.2 * t) * (1 - t**taper), width * 0.24) * rng.uniform(0.94, 1.05)
            twigs.append((V(x, y + length * t), pi - a, reach / max(abs(sin(a)), 0.55), t))
    # A dark mat of needles holds the middle together.
    c.mark((x, y), pi, length * 0.86, width * 0.26, wash(0) * 0.8, **FLAT)
    for root, a, run, _ in twigs:
        c.mark(root, a, run * 0.94, needle * 0.52, wash(0) * 0.82, shape=LANCE, **FLAT)
    for root, a, run, t in sorted(twigs, key=lambda q: -q[3]):
        d = V(sin(a), -cos(a))
        for layer, (tone, size, wide) in enumerate(((0.14, 1.0, 0.13), (0.52, 0.84, 0.115), (0.84, 0.56, 0.11))):
            n = max(4, int(run / (4.6 + 1.2 * layer)))
            for j in range(n):
                k = (j + 0.6 * rng.random()) / n
                for s in (-1, 1):
                    l = needle * size * rng.uniform(0.85, 1.12) * (1 - 0.32 * k)
                    lit = wash(tone + 0.2 * (k - 0.4) + 0.1 * t + rng.uniform(-0.06, 0.06))
                    c.mark(root + d * run * k * 0.93, a + s * rng.uniform(0.42, 0.7) * (1 - 0.5 * k), l, l * wide, lit, shape=NEEDLE, rib=0, fold=0.05, shade=0.2 if layer == 1 else 0)
        c.mark(root, a, run * 0.96, 0.9, wash(0.1) * V(1, 0.88, 0.76), shape=NEEDLE, **FLAT)
    c.mark((x, y), pi, length * 0.74, 1.5, wash(0.05) * V(1, 0.84, 0.7), shape=NEEDLE, **FLAT)


def star(c, x, y, r, rng):
    """One pine tuft seen from its tip: long needles in layers."""
    c.mark((x, y + r * 0.42), 0, r * 0.84, r * 0.4, wash(0) * 0.8, shape=ROUND, **FLAT)
    for count, size, tone in ((26, 0.98, 0.12), (24, 0.92, 0.5), (18, 0.7, 0.8), (11, 0.44, 1.0)):
        spin = rng.uniform(0, tau)
        for i in range(count):
            a = spin + (i + rng.uniform(-0.3, 0.3)) * tau / count
            lit = wash(tone + rng.uniform(-0.12, 0.1) - 0.08 * cos(a))
            c.mark((x, y), a, r * size * rng.uniform(0.82, 1.0) * corner(a), r * 0.05, lit, shape=LANCE, bend=rng.uniform(-0.09, 0.09), rib=0.1, fold=0.1, shade=0.3, base=0.62, tip=1.12)


def lick(c, x, y, length, width, rng):
    """An upright cypress spray that rises from (x, y) in overlapping tongues."""
    c.mark((x, y), 0, length * 0.86, width * 0.5, wash(0) * 0.8, **FLAT)
    for i in range(9):
        t = i / 8
        for side in (-1, 1, 0) if i % 2 else (1, -1):
            root = V(x + side * width * 0.2 * (1 - t), y - length * 0.66 * t)
            a, run = side * (0.42 - 0.3 * t) + rng.uniform(-0.05, 0.05), length * rng.uniform(0.29, 0.34)
            c.mark(root, a, run, width * 0.2, wash(0.1 + 0.3 * t), shape=LANCE, bend=side * -0.1, base=0.66, tip=1.15, rib=0)
            for j in range(9):
                k = j / 9
                at = root + V(sin(a), -cos(a)) * run * (0.12 + 0.8 * k)
                for s in (-1, 1):
                    c.mark(at, a + s * 0.42, run * 0.22 * (1.1 - 0.5 * k), 2.6, wash(0.3 + 0.5 * k + 0.2 * t + rng.uniform(-0.1, 0.1)), shape=LANCE, rib=0, fold=0.05, shade=0.22)


def sprig(c, x, y, length, reach, rng, *, pairs=8, slim=0.13):
    """An upright olive shoot with narrow paired leaves. A few turn their silver side out."""
    c.mark((x, y), 0, length * 0.9, 2.2, wash(0.1) * V(0.95, 0.86, 0.72), shape=NEEDLE, **FLAT)
    for layer in range(2):
        for i in range(pairs):
            for side in (-1, 1):
                t = (i + 0.5 * layer + (0.25 if side > 0 else 0)) / pairs
                if t > 0.94:
                    continue
                size = reach * (1.12 - 0.5 * t) * rng.uniform(0.86, 1.08)
                a = side * (0.95 - 0.5 * t) * rng.uniform(0.86, 1.12) * (1 if layer else 1.12)
                tone = wash(rng.uniform(0.62, 0.95)) * V(0.94, 1, 1.02) if rng.random() < 0.2 else wash(0.2 + 0.36 * layer + 0.38 * t + rng.uniform(-0.1, 0.1))
                c.mark((x, y - length * (0.03 + 0.84 * t)), a, size, size * slim, tone, shape=LANCE, bend=side * rng.uniform(-0.02, 0.1), fold=0.12 * side, rib=0.2, shade=0.3)
    c.mark((x, y - length * 0.8), rng.uniform(-0.1, 0.1), length * 0.2, length * 0.026, wash(1), shape=LANCE, shade=0.3)


def broad():
    c, rng = Canvas(432, 256), Random(41)
    rosettes(c, 118, 104, 97, rng)
    rosettes(c, 324, 104, 97, rng, whorls=7, leaves=8)
    bark(c, 0, 212, 432, 44, rng)
    return c, {"spray": (118, 104, 97), "burst": (324, 104, 97)}


def olives():
    c, rng = Canvas(448, 256), Random(67)
    sprig(c, 76, 206, 200, 70, rng)
    sprig(c, 212, 206, 200, 62, rng, pairs=9, slim=0.12)
    rosettes(c, 360, 100, 80, rng, shape=LANCE, length=(0.6, 0.8), slim=0.13, whorls=9, leaves=9, heart=0.55)
    bark(c, 0, 212, 448, 44, rng)
    return c, {"sprig": (76, 206, 60, -200), "shoot": (212, 206, 56, -200), "mat": (360, 100, 80)}


def needles():
    c, rng = Canvas(672, 256), Random(23)
    bough(c, 92, 6, 192, 76, rng)
    bough(c, 222, 6, 194, 48, rng, shoots=8, splay=0.8, needle=13, taper=1.25)
    rosettes(c, 366, 100, 94, rng, shape=NEEDLE, length=(0.5, 0.68), slim=0.05, whorls=9, leaves=30, heart=0.5)
    star(c, 526, 62, 58, rng)
    lick(c, 630, 204, 196, 38, rng)
    bark(c, 0, 212, 672, 44, rng)
    return c, {"bough": (92, 6, 76, 196), "frond": (222, 6, 48, 198), "tuft": (366, 100, 94), "star": (526, 62, 58), "lick": (630, 204, 38, -196)}


class Sheet:
    """A painted sheet with bark along its foot and a white corner for plain colours.

    Square tiles list a centre and half size in pixels. Boughs and shoots
    list their root, half width and length.
    """

    compact = True

    def __init__(self, paint):
        canvas, self.tiles = paint()
        canvas.fill(0, 0, 12, 12)
        self.wood, self.pixels = (2, canvas.size[1] - 40, canvas.size[0] - 4, 36), canvas.image()

    def image(self):
        return self.pixels


@lru_cache(None)
def sheet(paint):
    return Sheet(paint)


def plant(paint, both=False):
    return Mesh(rough=0.92, cut=True, both=both, paint=sheet(paint))


def shade(tones, t):
    """A tone from a palette that runs from deep shade to a sunlit tip."""
    return ramp(np.clip(t, 0, 1), list(zip(np.linspace(0, 1, len(tones)), tones)))


# Sprays and crowns


def cupped(m, tile, at, n, size, tones, norms, *, spin=0.0, cup=0.14, seat=None):
    """A square card that opens like a flower, so its rim breaks the skyline.
    tones and norms list the four corners and the middle, or give them for a point."""
    x, y, q = m.paint.tiles[tile]
    side = unit(np.cross(Y if abs(n[1]) < 0.97 else X, n))
    side = side * cos(spin) + np.cross(n, side) * sin(spin)
    down = np.cross(side, n)
    p = [at + size * (side * a - down * b) + n * size * cup for a, b in CORNERS] + [at - n * size * cup]
    p = [seat(v) for v in p] if seat else p
    c, w = ([f(v) for v in p] if callable(f) else f for f in (tones, norms))
    uv = [(x + a * q, y - b * q) for a, b in CORNERS] + [(x, y)]
    for i in range(4):
        tri = (i, (i + 1) % 4, 4)
        if np.linalg.norm(np.cross(p[tri[1]] - p[tri[0]], p[tri[2]] - p[tri[0]])) > 1e-9:
            m.face([p[k] for k in tri], [c[k] for k in tri], n, uv=[uv[k] for k in tri], norm=[w[k] for k in tri])


def folded(m, tile, spine, side, width, tones, norms, *, face=Y, fold=0.32, twin=False):
    """A card folded along its spine like a small roof, with its ridge towards face.
    Each step has one tone and normal, or three across. twin draws the back just as bright."""
    x, y, w, h = m.paint.tiles[tile]
    spine = np.asarray(spine, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(spine, axis=0), axis=1))]
    rows = []
    for p, d, t, c, n in zip(spine, np.gradient(spine, axis=0), s / s[-1], tones, norms):
        up = unit(np.cross(side, d))
        up = up if up @ face > 0 else -up
        c, n = np.broadcast_to(c, (3, 3)), np.broadcast_to(n, (3, 3))
        rows.append([(p + side * k * width - up * fold * width * abs(k), c[k + 1], (x + k * w * 0.99, y + h * (0.01 + 0.98 * t)), n[k + 1]) for k in (-1, 0, 1)])
    for lo, hi in pairwise(rows):
        for j in (0, 1):
            p, c, uv, n = zip(lo[j], hi[j], hi[j + 1], lo[j + 1])
            for turn in (face, -face) if twin else (face,):
                m.face(p, c, turn, uv=uv, norm=n)


class Crown:
    """Clumps of foliage that shade one another, pale on top and deep inside.

    clumps lists (x, y, z, radii, palette). floor keeps a bush on the ground,
    foot widens it there, and lumps sets how uneven the clumps are.
    """

    def __init__(self, m, clumps, seed, *, floor=None, lumps=0.13, foot=0.0):
        self.m, self.rng, self.lumps, self.foot, self.floor = m, Random(seed), lumps, foot, floor
        self.clumps = [(V(x, y, z), np.broadcast_to(r, 3).astype(float), tones) for x, y, z, r, tones in clumps]
        c, r = np.array([k[0] for k in self.clumps]), np.array([k[1] for k in self.clumps])
        self.lo, self.hi = (c - r)[:, 1].min(), (c + r)[:, 1].max()
        self.middle = V(*np.average(c, axis=0, weights=r.prod(1)))

    def surface(self, i, d):
        """Where a direction leaves the clump."""
        c, r, _ = self.clumps[i]
        d = np.asarray(d, float)
        bump = 1 + self.lumps * mottle(d * 1.55 + i * 7.3, 1.0, 3, 1)[..., None]
        return c + r * d * bump * (1 + self.foot * np.clip(-d[..., 1:2], 0, 1) ** 1.2 * V(1, 0, 1))

    def crowd(self, i, p):
        """How far a point sits inside the other clumps, from 0 to 1."""
        return max((1 - np.linalg.norm((p - c) / r) for j, (c, r, _) in enumerate(self.clumps) if j != i), default=-1)

    def tone(self, i, p, n, shift=0.0):
        """The painted light at a point. Bumps catch it, and hollows between clumps hold some shade."""
        c, r, tones = self.clumps[i]
        t = 0.31 + 0.34 * (p[1] - self.lo) / (self.hi - self.lo) + 0.25 * n[1] + shift
        t += 0.5 * (np.linalg.norm((p - c) / r) - 0.92) - 0.46 * float(smooth(-0.24, 0.26, self.crowd(i, p)))
        return shade(tones, t)

    def normal(self, i, p):
        """A soft normal that belongs to the clump and the whole crown, not to the card."""
        c, r, _ = self.clumps[i]
        out, away = (p - c) / r, p - self.middle
        return unit(0.62 * out / max(np.linalg.norm(out), 1e-6) + 0.24 * away / max(np.linalg.norm(away), 1e-6) + 0.34 * Y)

    def outside(self, p, d):
        """Leave the crown from p along d. Returns the last point on a clump and its outward direction."""
        t, best = np.linspace(0, 2 * max(k[1].max() for k in self.clumps), 60), (0, 0)
        for i, (c, r, _) in enumerate(self.clumps):
            hit = np.flatnonzero(np.linalg.norm((p + t[:, None] * d - c) / r, axis=1) < 1)
            best = max(best, (t[hit[-1]], i)) if len(hit) else best
        at, (c, r, _) = p + best[0] * d, self.clumps[best[1]]
        return at, unit((at - c) / r**2)

    def seat(self, p):
        return p if self.floor is None else V(p[0], max(p[1], self.floor), p[2])

    def core(self, i, n=16, size=0.86, shift=-0.2, tile="spray"):
        """An opaque heart that closes the gaps between sprays. It stays clear of the underside of a tree."""
        c, _, _ = self.clumps[i]
        t, a = 1 - 2 * (np.arange(n) + 0.5) / n, np.arange(n) * GOLDEN
        d = np.column_stack((np.sqrt(1 - t * t) * np.cos(a), t, np.sqrt(1 - t * t) * np.sin(a)))
        x, y, q = self.m.paint.tiles[tile]
        lift = 1 + 0.22 * np.minimum(t, 0) * (self.floor is None)
        p = [self.seat(v) for v in c + (self.surface(i, d) - c) * size * lift[:, None]]
        tones, norms = [self.tone(i, v, w, shift) for v, w in zip(p, d)], [self.normal(i, v) for v in p]
        for f in ConvexHull(d).simplices:
            side = d[f].sum(0)
            u, v = [(2, 1), (0, 2), (0, 1)][np.abs(side).argmax()]
            if np.linalg.norm(np.cross(p[f[1]] - p[f[0]], p[f[2]] - p[f[0]])) > 1e-9:
                self.m.face([p[j] for j in f], [tones[j] for j in f], side, uv=[(x + 0.66 * q * d[j][u], y - 0.66 * q * d[j][v]) for j in f], norm=[norms[j] for j in f])

    def cover(self, i, count, size, *, low=-0.86, lean=0.35, tiles=("spray", "burst"), cup=0.14):
        """Shingle a clump with sprays from its crest down to low. Those hidden inside a neighbour are left out."""
        c, r, _ = self.clumps[i]
        rng = self.rng
        for k in range(count):
            t = 1 - (1 - low) * (k + 0.5) / count
            a = k * GOLDEN + rng.uniform(-0.2, 0.2)
            d = V(np.sqrt(1 - t * t) * cos(a), t, np.sqrt(1 - t * t) * sin(a))
            at = c + (self.surface(i, d) - c) * 0.9 * rng.uniform(0.95, 1.05)
            if self.crowd(i, at) > 0.16:
                continue
            out = unit(d / r)
            if self.foot:
                out[1] = max(out[1], 0.6 * out[1])
            n = unit(out + lean * Y + V(*(rng.uniform(-0.22, 0.22) for _ in range(3))))
            shift, crest = rng.uniform(-0.08, 0.08), max(t, 0) ** 4
            # Sprays on the crest curve over it, so the top stays round.
            cupped(self.m, tiles[k % len(tiles)], at, n, size * rng.uniform(0.86, 1.14) * (1 - 0.15 * crest), lambda p: self.tone(i, p, n, shift), lambda p: self.normal(i, p), spin=rng.uniform(-0.6, 0.6), cup=cup * (1 - 1.7 * crest), seat=self.seat)


def fit(m, lo, hi, hold=0.0, over=0.4, slack=0.03):
    """Stretch the crown slightly so its leaves fill the old space. Wood below hold stays put.
    The clear corners of the cards may overshoot by slack, a share of the longest side."""
    lo, hi = V(*lo), V(*hi)
    reach = np.vstack([(f[0] + np.roll(f[0], -1, 0)) / 2 for f in m.faces])
    a, b = reach.min(0) * V(1, 0, 1), reach.max(0)
    spare = slack * (hi - lo).max()
    keep = []
    for f in m.faces:
        p = f[0]
        p += smooth(hold, hold + over, p[:, 1])[:, None] * (lo + (p - a) * (hi - lo) / (b - a) - p)
        np.clip(p, [lo[0] - spare, 0, lo[2] - spare], hi + spare, out=p)
        # Clipping can fold a clear corner flat.
        if min(np.linalg.norm(np.cross(p[k] - p[0], p[k + 1] - p[0])) for k in range(1, len(p) - 1)) > 1e-9:
            keep.append(f)
    m.faces = keep
    return m


# Wood


def limb(m, path, radii, tones, n=8, *, roots=0, spread=0.8, rise=0.3, steps=1):
    """Smooth wood along a path. roots flare the foot into that many buttresses, rise metres tall."""
    p = catmull(path, steps) if steps > 1 else np.array([V(*q) for q in path])
    t, a = np.linspace(0, 1, len(p)), np.arange(n) * tau / n
    r = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    lobe, foot = np.zeros(n), np.zeros(len(p))
    if roots:
        # Closer rings round the curve of the flare.
        y = np.r_[np.array((0, 0.09, 0.22, 0.42, 0.7)) * rise, p[p[:, 1] > rise * 0.8, 1]]
        t, r, p = np.interp(y, p[:, 1], t), np.interp(y, p[:, 1], r), np.column_stack([np.interp(y, p[:, 1], p[:, k]) for k in range(3)])
        lobe = (0.5 + 0.5 * np.cos(roots * a + 0.35 * np.sin(2 * a))) ** 1.4 * (1 + 0.2 * np.sin(2 * a + 0.8))
        foot = np.clip(1 - y / rise, 0, 1) ** 2.4
    along = np.gradient(p, axis=0)
    along[0] = Y if roots else along[0]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    ref, rows = X, []
    for q, d, size, f in zip(p, along, r, foot):
        d = unit(d)
        ref = unit(ref - d * (ref @ d))
        k = size * (1 + 0.05 * np.sin(3 * a + 7 * q[1]) + spread * f * (0.22 + lobe))
        rows.append(q + np.outer(np.cos(a) * k, ref) - np.outer(np.sin(a) * k, np.cross(d, ref)))
    rows = np.array(rows)
    if roots:
        rows[0, :, 1] = 0
    norm = np.cross(np.gradient(rows, axis=0), np.roll(rows, -1, 1) - np.roll(rows, 1, 1))
    norm *= np.sign(((rows - p[:, None]) * norm).sum()) / np.maximum(np.linalg.norm(norm, axis=2, keepdims=True), 1e-12)
    c = shade(tones, t)[:, None] * (1.04 + 0.1 * np.sin(2 * a + 1.3) + 0.34 * foot[:, None] * (lobe - 0.4))[..., None]
    # The bark strip runs along the limb and mirrors halfway round, so it has no seam.
    x, y, w, h = m.paint.wood
    v = y + 1 + (h - 2) * np.abs(2 * np.arange(n + 1) / n - 1)
    u = x + np.minimum((p[0] @ V(37, 91, 53)) % (w * 0.3) + s * w / max(s[-1] * 1.5, 1.6), w - 1)
    for i in range(len(p) - 1):
        for j in range(n):
            k = (j + 1) % n
            q = ((i, j), (i, k), (i + 1, k), (i + 1, j))
            m.face([rows[b] for b in q], [c[b] for b in q], norm[i, j] + norm[i + 1, k], uv=[(u[i], v[j]), (u[i], v[j + 1]), (u[i + 1], v[j + 1]), (u[i + 1], v[j])], norm=[norm[b] for b in q])
    d = unit(along[-1])
    m.face(rows[-1], c[-1] * 0.9, d, uv=[(x + 4, y + h / 2)] * n, norm=d)


def stems(m, spots, tones=("4a3021", "6f4a30")):
    """Short stems that carry a bush. spots give an angle, a distance and a height."""
    for a, q, h in spots:
        root = radial(a) * q * 0.5
        limb(m, [root, root + Y * 0.05, root * 2.2 + Y * h], [0.021, 0.016, 0.01], tones, 5)


# Flowers and fruit


def blossom(m, at, axis, r, tones, rng, *, rich=False):
    """Five cupped petals round a small golden eye. tones run from the throat to the lip."""
    side = unit(np.cross(axis, X if abs(axis[0]) < 0.9 else Z))
    ahead, spin = np.cross(axis, side), rng.uniform(0, tau)
    # Reach, half width and height of each step along a petal.
    steps = ((0.06, 0.09, 0.0), (0.45, 0.35, 0.15), (0.8, 0.45, 0.28), (0.98, 0.33, 0.32), (1.07, 0.12, 0.3)) if rich else ((0.03, 0.0, 0.0), (0.7, 0.43, 0.24), (1.04, 0.2, 0.32))
    across = (-1, 0, 1) if rich else (-1, 1)
    for i in range(5):
        a = spin + i * tau / 5 + rng.uniform(-0.08, 0.08)
        d, w = side * cos(a) + ahead * sin(a), ahead * cos(a) - side * sin(a)
        size, rows = r * rng.uniform(0.93, 1.05), []
        for k, (reach, wide, high) in enumerate(steps):
            t, row = k / (len(steps) - 1), []
            for e in across if wide else (0,):
                p = at + size * (d * (reach - 0.05 * abs(e) * t) + w * e * wide + axis * (high + (0.1 * abs(e) + 0.05 * sin(2 * a + 3 * e)) * t))
                row.append((p, shade(tones, (0.05 + 0.95 * t**1.25) * (1 if e else 0.84)), unit(axis - 0.45 * d * (1 - 0.5 * t) - 0.35 * w * e + 0.2 * Y)))
            rows.append(row)
        for lo, hi in pairwise(rows):
            for j in range(len(hi) - 1):
                p, c, n = zip(*lo[j : j + 2], hi[j + 1], hi[j])
                m.face(p, c, axis, norm=n)
    ring = [at + r * (0.17 * (side * cos(b) + ahead * sin(b)) + 0.1 * axis) for b in np.arange(5) * tau / 5]
    for a, b in pairwise([*ring, ring[0]]):
        m.face([a, b, at + axis * r * 0.3], ["d98a1e", "d98a1e", "ffd95a"], axis, norm=[unit(a - at), unit(b - at), axis])


def bud(m, at, axis, r, tones, green):
    """A closed bud in its green cup, on a short stem."""
    side = unit(np.cross(axis, X if abs(axis[0]) < 0.9 else Z))
    out = [side * cos(b) + np.cross(axis, side) * sin(b) for b in np.arange(6) * tau / 6]
    rows = [[(at + r * (axis * h + d * q), c, unit(d + axis * (h - 0.6) + 0.2 * Y)) for d in out] for h, q, c in ((-1.6, 0.13, tint(green, 0.6)), (0.0, 0.16, tint(green, 0.8)), (0.5, 0.62, green), (0.9, 0.5, tones[1]), (1.7, 0.0, tones[2]))]
    for lo, hi in pairwise(rows):
        for j in range(6):
            k = (j + 1) % 6
            p, c, n = zip(lo[j], lo[k], *([hi[j]] if hi is rows[-1] else [hi[k], hi[j]]))
            m.face(p, c, out[j] + out[k], norm=n)


APPLE = ((0.0, -0.76), (0.58, -0.78), (0.96, -0.24), (0.95, 0.36), (0.54, 0.8), (0.0, 0.5))
PEAR = ((0.0, -0.98), (0.72, -0.86), (1.0, -0.12), (0.66, 0.68), (0.36, 1.28), (0.0, 1.42))


def fruit(m, top, r, form, tones, rng, n=8):
    """One light, round fruit hung by its stalk from top. tones are skin, shadow and blush."""
    coat, dark, blush = tones
    R = rot(rng.uniform(-10, 10), X) @ rot(rng.uniform(-10, 10), Z) @ rot(rng.uniform(0, 360))
    dimple = form[-1][1]
    at, a = V(*top) - R @ Y * r * (dimple + 0.55), np.arange(n) * tau / n
    p = np.array([[(q * cos(b), h, q * sin(b)) for b in a] for q, h in form])
    norm = np.cross(np.gradient(p, axis=0), np.roll(p, -1, 1) - np.roll(p, 1, 1))
    norm *= np.sign((norm * p).sum())
    norm[0], norm[-1] = -Y, Y
    norm /= np.linalg.norm(norm, axis=2, keepdims=True)
    t = (p[..., 1] - form[0][1]) / (max(h for _, h in form) - form[0][1])
    c = ramp(t, [(0, dark), (0.42, coat), (1, tint(coat, 1.08))])
    c = lay(c, blush, 0.72 * smooth(0.1, 1.0, np.cos(a - 0.6)) * smooth(0.12, 0.6, t))
    c = lay(c, "fff3d0", 0.26 * smooth(0.55, 0.8, t) * smooth(0.5, 1, np.cos(a - 2.6)))
    c[-1] = lay(c[-1], "5c4a22", np.full(n, 0.55))
    p, norm = at + r * p @ R.T, norm @ R.T
    for i in range(len(form) - 1):
        for j in range(n):
            k = (j + 1) % n
            q = [(i, j), (i, k), (i + 1, k), (i + 1, j)]
            if i == 0:
                q.pop(1)
            elif i == len(form) - 2:
                q.pop(2)
            m.face([p[e] for e in q], [c[e] for e in q], norm[i, j] + norm[i + 1, k], norm=[norm[e] for e in q])
    foot, tip = at + R @ Y * r * (dimple - 0.06), V(*top) + V(rng.uniform(-0.1, 0.1), 0.3, rng.uniform(-0.1, 0.1)) * r
    for j in range(3):
        b, e = (foot + radial(q * tau / 3) * r * 0.1 for q in (j, j + 1))
        m.face([b, e, tip], ["5a3a20", "5a3a20", "8a6238"], b + e - 2 * foot, norm=radial((j + 0.5) * tau / 3))


def hang(m, crown, spots, r, form, skins, rng):
    """Hang fruit in small bunches, partly sunk in the leaves. spots give a clump, a direction and a bunch size."""
    count, tall = 0, form[-1][1] - form[0][1]
    for i, d, bunch in spots:
        d = unit(V(*d))
        across = unit(np.cross(Y, d))
        for k in range(bunch):
            q = unit(d + across * (k - (bunch - 1) / 2) * r * 2.6 - Y * 0.22 * (k % 2))
            at = crown.surface(i, q) + unit(q * V(1, 0.3, 1)) * r * 0.68 + Y * r * tall * 0.5
            fruit(m, at, r * rng.uniform(0.92, 1.08), form, skins[count % len(skins)], rng)
            count += 1


# Conifers


class Tier:
    """One skirt of a conifer. q runs from its peak at 0 to its rim at 1."""

    def __init__(self, m, tile, tones, rng, rim, top, r, *, centre=O, bend=1.3, flick=0.03):
        self.m, self.tile, self.tones, self.rng = m, tile, tones, rng
        self.centre, self.rim, self.top, self.r, self.bend, self.flick = centre, rim, top, r, bend, flick

    def at(self, a, q, lift=0.0, reach=1.0):
        """A point on the skirt. It falls steeply, then flares and turns up at the tip."""
        y = self.top - (self.top - self.rim + self.flick) * (1 - (1 - min(q, 1)) ** self.bend) + self.flick * q**6
        return self.centre + radial(a) * (self.r * q * reach + 0.6 * lift) + Y * (y + 0.8 * lift)

    def heart(self, n=12, *, rim=0.8, sink=0.05):
        """The dark inside. Needles run outwards on its underside too."""
        x, y, w, h = self.m.paint.tiles["bough"]
        ring, qs = np.arange(n) * tau / n, (0.05, 0.3, 0.6, rim)
        rows = [[self.at(a, q, -sink * self.r) for a in ring] for q in qs]
        under = self.centre + Y * mix(self.rim, self.top, 0.16)
        deep = [shade(self.tones, t) for t in (0.06, 0.14, 0.16, 0.24, 0.26, 0.34)]
        for i in range(n):
            j = (i + 1) % n
            up = [unit(radial(ring[k]) + 0.5 * Y) for k in (i, j)]
            for k in range(3):
                uv = [(x + e * w * (0.1 + 0.3 * q), y + h * (0.08 + 0.62 * q)) for q, e in ((qs[k], -1), (qs[k], 1), (qs[k + 1], 1), (qs[k + 1], -1))]
                self.m.face([rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]], [deep[2 * k]] * 2 + [deep[2 * k + 1]] * 2, up[0] + up[1], uv=uv, norm=[*up, up[1], up[0]])
            dim = shade(self.tones, 0.12)
            self.m.face([under, rows[-1][i], rows[-1][j]], [shade(self.tones, 0) * 0.75, dim, dim], -Y, uv=[(x, y + 0.06 * h), (x - 0.3 * w, y + 0.62 * h), (x + 0.3 * w, y + 0.62 * h)], norm=[-Y, *(unit(-Y + 0.4 * radial(ring[k])) for k in (i, j))])

    def whorl(self, span, count, width, *, turn=0.0, ragged=0.1, cuts=3, dim=0.0):
        """A ring of boughs over part of the skirt. Their roots are shaded and their tips pale. dim lays the shadow of the tier above."""
        rng = self.rng
        for i in range(count):
            a = turn + (i + rng.uniform(-0.2, 0.2)) * tau / count
            reach, nod, shift = rng.uniform(1 - ragged, 1), rng.uniform(-0.5, 0.5) * ragged * self.r, rng.uniform(-0.07, 0.07) - dim
            t = np.linspace(0, 1, cuts + 1)
            spine = [self.at(a, mix(*span, k), 0.05 * self.r * (0.15 + 0.85 * k), mix(1, reach, k)) + Y * nod * k for k in t]
            needled(self.m, self.tile, spine, a, width * self.r * rng.uniform(0.9, 1.1), self.tones, np.interp(t, (0, 0.5, 1), (0.06, 0.46, 0.94)) + shift, up=1.0, fold=0.36)


def needled(m, tile, spine, a, width, tones, light, *, up=0.0, fold=0.4, spread=0.8):
    """A folded bough or spray that faces the angle a. light runs from its root to its tip."""
    side, face = radial(a + pi / 2), radial(a) + up * Y
    norms = []
    for d in np.gradient(np.asarray(spine, float), axis=0):
        n = unit(np.cross(side, d))
        n = n if n @ face > 0 else -n
        norms.append([unit(n + side * k * spread + 0.25 * Y) for k in (-1, 0, 1)])
    folded(m, tile, spine, side, width, [[shade(tones, v - 0.05 * abs(k)) for k in (-1, 0, 1)] for v in light], norms, face=face, fold=fold)


def leader(m, at, tall, width, tones, light=(0.45, 0.8, 1.0)):
    """New growth standing up at the very top."""
    for i in range(4):
        a = i * tau / 4 + 0.4
        needled(m, "frond", [at + radial(a) * width * 0.55, at + Y * tall * 0.5 + radial(a) * width * 0.4, at + Y * tall], a, width, tones, light, fold=0.6)


# Bushes

GREEN = ("1b4430", "2f6533", "528c40", "78b24c", "a6d166")
LIME = ("2a5a30", "47823a", "74aa48", "9bcb58", "c9e77d")


def low_bush():
    m = plant(broad)
    crown = Crown(m, [(-0.108, 0.262, -0.008, (0.285, 0.29, 0.285), GREEN), (0.19, 0.18, 0.092, (0.2, 0.212, 0.2), LIME)], 5, floor=0.004, foot=0.14)
    stems(m, ((0.4, 0.09, 0.2), (2.5, 0.12, 0.2), (4.4, 0.1, 0.2)))
    for i, (n, count, size) in enumerate(((24, 138, 0.105), (18, 84, 0.09))):
        crown.core(i, n)
        crown.cover(i, count, size)
    return fit(m, (-0.431, 0, -0.331), (0.431, 0.646, 0.331))


DUSKY = ("1f2f1c", "324726", "4c6830", "71893f", "a2b565")
GOLD = ("454c1a", "717826", "a3aa38", "ccce50", "ecea8a")
SAGE = ("2b3c1c", "4d6727", "728a33", "98ad47", "c6d378")


def olive_shrub():
    m, rng = plant(olives), Random(14)
    clumps = [
        (0.24, 0.31, -0.1, (0.26, 0.3, 0.26), DUSKY),
        (0.01, 0.33, -0.21, (0.23, 0.28, 0.23), GOLD),
        (0.32, 0.29, 0.05, (0.2, 0.26, 0.2), GOLD),
        (0.16, 0.25, 0.21, (0.23, 0.25, 0.22), SAGE),
        (-0.33, 0.28, -0.03, (0.2, 0.26, 0.2), DUSKY),
        (-0.26, 0.26, 0.17, (0.19, 0.24, 0.19), DUSKY),
        (-0.09, 0.24, 0.26, (0.2, 0.23, 0.19), SAGE),
        (-0.17, 0.32, -0.2, (0.19, 0.26, 0.19), GOLD),
        (-0.02, 0.36, 0.02, (0.22, 0.26, 0.22), SAGE),
    ]
    crown = Crown(m, clumps, 4, floor=0.0, foot=0.12, lumps=0.08)
    stems(m, [(i * tau / 6 + 0.4, 0.12, 0.26) for i in range(6)], ("4b3a28", "7a6446", "5b4a33"))
    for i, (c, r, _) in enumerate(crown.clumps):
        crown.core(i, 14, 0.8, tile="mat")
        crown.cover(i, 34, 0.1, tiles=("mat",), cup=0.16)
        for k in range(24):
            t = 1 - 1.5 * (k + 0.5) / 24
            a = k * GOLDEN + rng.uniform(-0.25, 0.25)
            d = V(np.sqrt(1 - t * t) * cos(a), t, np.sqrt(1 - t * t) * sin(a))
            tip = c + r * d * rng.uniform(1.1, 1.26)
            if crown.crowd(i, tip) > -0.02 or tip[1] < 0.06:
                continue
            # Shoots arch up and out of the leaves.
            root, tip = c + r * d * 0.62, tip + Y * 0.035
            spine = (root, mix(root, tip, 0.5) + d * 0.01 - Y * 0.008, tip)
            tones = [crown.tone(i, v, d, h) for v, h in zip(spine, (-0.16, 0.06, 0.24))]
            folded(m, ("sprig", "shoot")[k % 2], spine, unit(np.cross(d, Y + 0.4 * radial(a + 1.9))), 0.052 * rng.uniform(0.9, 1.15), tones, [crown.normal(i, v) for v in spine], face=unit(d + 0.9 * Y), fold=0.3, twin=True)
    return fit(m, (-0.566, 0, -0.495), (0.566, 0.691, 0.495), 0.1, 0.3)


CAMELLIA = ("173a30", "2c5a42", "467350", "6d9c68", "a2c98c")
MOSS = ("22421f", "41652f", "638443", "8fb057", "c0d983")
CORAL = ("9c3a30", "df7f65", "f6a184", "ffd0ac")


def flowering_shrub():
    m, rng = plant(broad), Random(3)
    crown = Crown(m, [(-0.05, 0.255, -0.014, (0.335, 0.235, 0.285), CAMELLIA), (0.205, 0.19, 0.12, (0.19, 0.2, 0.19), MOSS)], 8, floor=0.004, foot=0.12, lumps=0.09)
    stems(m, ((0.6, 0.1, 0.18), (2.4, 0.13, 0.18), (4.0, 0.11, 0.18)))
    for i, (n, count, size) in enumerate(((24, 120, 0.112), (18, 66, 0.095))):
        crown.core(i, n)
        crown.cover(i, count, size)

    def on(i, *p):
        c, r, _ = crown.clumps[i]
        d = unit((V(*p) - c) / r)
        return crown.surface(i, d), unit(d / r)

    # The crest of the larger clump is flatter than its sides, so flowers there sit deeper.
    for i, x, y, z, r in ((0, -0.29, 0.404, -0.03, 0.078), (0, 0.13, 0.42, -0.09, 0.08), (0, -0.07, 0.46, 0.17, 0.082), (0, -0.03, 0.46, -0.24, 0.078), (0, -0.33, 0.27, 0.15, 0.07), (0, -0.2, 0.3, -0.27, 0.07), (0, 0.23, 0.29, -0.2, 0.068), (1, 0.27, 0.33, 0.2, 0.07), (1, 0.09, 0.2, 0.3, 0.062), (1, 0.37, 0.18, 0.1, 0.06)):
        at, out = on(i, x, y, z)
        blossom(m, at + out * (0.028 if i else 0.02 - 0.03 * max(out[1], 0) ** 2), unit(out + 0.3 * Y), r, CORAL, rng, rich=True)
    for i, *p in ((0, -0.17, 0.44, 0.14), (0, -0.34, 0.33, -0.12), (0, -0.2, 0.32, 0.22), (0, 0.06, 0.45, -0.2), (0, 0.24, 0.35, -0.12), (0, 0.02, 0.27, -0.29), (1, 0.18, 0.37, 0.08), (1, 0.35, 0.28, 0.15), (1, 0.2, 0.24, 0.31)):
        at, out = on(i, *p)
        bud(m, at + out * (0.018 if i else 0.018 - 0.022 * max(out[1], 0) ** 2), unit(out + 0.5 * Y), rng.uniform(0.015, 0.02), CORAL, "7fae5a")
    return fit(m, (-0.435, 0, -0.35), (0.435, 0.564, 0.35), 0.05, 0.2)


HEDGE = ("1a4229", "2d6335", "468645", "6fae4e", "a2d26a")
BRIGHT = ("36541f", "5f812a", "8caa34", "b3cc4a", "dceb80")
FRESH = ("2a5226", "4c7a32", "72a03e", "9cc654", "cfe57c")
IVORY = ("c79a55", "f3dcaa", "fff0cc", "fffbe8")
AMBER = ("a85c12", "f0ae2c", "ffc94d", "ffe894")


def flowering_hedge():
    """A leafy skirt under bright new growth. Both ends are nearly square, so two hedges meet without a notch."""
    m, rng = plant(broad), Random(6)
    skirt = [(x, y, 0.0, (0.29, tall, 0.205), HEDGE) for x, y, tall in ((-1.35, 0.27, 0.31), (-0.92, 0.28, 0.32), (-0.46, 0.26, 0.3), (0.0, 0.25, 0.3), (0.46, 0.27, 0.31), (0.92, 0.28, 0.32), (1.35, 0.27, 0.31))]
    growth = [(x, y, z, (r, tall, 0.19), tones) for x, y, z, r, tall, tones in ((-1.24, 0.53, 0.02, 0.31, 0.27, BRIGHT), (-0.7, 0.45, -0.03, 0.27, 0.2, FRESH), (-0.2, 0.42, 0.03, 0.26, 0.19, BRIGHT), (0.27, 0.44, -0.03, 0.26, 0.2, FRESH), (0.75, 0.5, 0.03, 0.28, 0.22, BRIGHT), (1.27, 0.48, 0.0, 0.31, 0.21, FRESH))]
    crown = Crown(m, skirt + growth, 21, foot=0.2, lumps=0.1, floor=0.0)

    def seat(p):
        # Leaves past the end press up against it but keep some depth.
        x = min(abs(p[0]), 1.36 + 0.15 * np.tanh(max(abs(p[0]) - 1.36, 0) / 0.15))
        return V(np.copysign(x, p[0]), max(p[1], 0), np.clip(p[2], -0.283, 0.283))

    crown.seat = seat
    for i in range(len(crown.clumps)):
        low = i < len(skirt)
        crown.core(i, 14, 0.9)
        crown.cover(i, 42 if low else 36, 0.122, low=-0.88 if low else -0.5, lean=0.25)
    for x, y, z, tones in ((-1.27, 0.56, 1, IVORY), (-0.72, 0.5, 1, AMBER), (-0.12, 0.46, 1, AMBER), (0.5, 0.5, 1, IVORY), (1.12, 0.54, 1, IVORY), (-1.02, 0.56, -1, AMBER), (-0.42, 0.46, -1, IVORY), (0.2, 0.46, -1, AMBER), (0.8, 0.52, -1, IVORY), (1.3, 0.5, -1, AMBER)):
        for dx, dy in ((-0.1, 0.03), (0.075, 0.07), (0.015, -0.085)):
            k = rng.uniform(0.9, 1.25)
            at, out = crown.outside(V(x + dx * k, y + dy * k, 0), V(0, 0, z))
            blossom(m, at + out * 0.022, unit(out + 0.22 * Y), rng.uniform(0.064, 0.08), tones, rng)
    return fit(m, (-1.513, 0, -0.283), (1.513, 0.878, 0.283), 0.02, 0.3, 0)


# Broadleaved trees


def round_canopy():
    m = plant(broad)
    clumps = [
        (-0.04, 1.8, 0.0, (0.62, 0.58, 0.6), GREEN),
        (0.37, 1.5, 0.27, (0.42, 0.38, 0.41), LIME),
        (-0.4, 1.56, -0.27, (0.4, 0.36, 0.4), ("1b4430", "2a5f33", "457c3c", "68a148", "93c25c")),
        (-0.16, 2.2, 0.08, (0.43, 0.38, 0.43), LIME),
        (-0.4, 1.68, 0.25, (0.4, 0.36, 0.4), GREEN),
        (0.31, 1.95, -0.24, (0.42, 0.38, 0.42), GREEN),
    ]
    crown = Crown(m, clumps, 11)
    limb(m, [(-0.07, 0, 0), (-0.07, 0.4, 0), (-0.05, 0.8, 0.01), (-0.07, 1.2, 0), (-0.1, 1.7, 0.03)], [0.145, 0.112, 0.1, 0.084, 0.05], ("4a2f20", "7a5236", "7d5538", "6f4a30", "4a3222"), 15, roots=5, spread=0.85, rise=0.36)
    for x, y, z, r in ((0.36, 1.45, 0.24, 0.052), (-0.38, 1.5, -0.26, 0.048), (-0.4, 1.6, 0.22, 0.042)):
        limb(m, [(-0.06, 0.86, 0), mix(V(-0.06, 0.85, 0), V(x, y - 0.05, z), 0.5), (x, y, z)], [r, r * 0.8, r * 0.5], ("75503a", "6f4a30", "4a3222"), 6, steps=2)
    for i, count in enumerate((90, 74, 66, 74, 66, 70)):
        crown.core(i, 18, 0.88)
        crown.cover(i, count, 0.165 if i else 0.19)
    return fit(m, (-0.889, 0, -0.764), (0.889, 2.675, 0.764), 0.9)


PEARLEAF = ("3a5226", "5d7b33", "86a33c", "b1c950", "dbe67e")
PEARDEEP = ("2c4a26", "456631", "648439", "8ea848", "c0d36c")
PEARS = (("f6c23c", "b67a1e", "f08a3c"), ("eac545", "a5821f", "e79a40"), ("fbcf52", "c08a26", "f39a48"))


def pear_tree():
    m, rng = plant(broad), Random(28)
    clumps = [
        (-0.1, 3.3, 0.1, (0.85, 0.72, 0.85), PEARLEAF),
        (-0.95, 3.35, -0.3, (0.66, 0.6, 0.64), PEARDEEP),
        (0.85, 3.45, 0.25, (0.72, 0.62, 0.7), PEARLEAF),
        (-0.8, 2.75, 0.75, (0.7, 0.56, 0.68), PEARLEAF),
        (0.3, 2.72, 1.05, (0.7, 0.54, 0.64), PEARDEEP),
        (1.15, 2.7, 0.0, (0.62, 0.54, 0.64), PEARLEAF),
        (0.45, 2.85, -0.98, (0.7, 0.56, 0.66), PEARDEEP),
        (-0.6, 2.75, -0.95, (0.66, 0.54, 0.62), PEARLEAF),
        (-1.18, 2.55, -0.05, (0.56, 0.46, 0.6), PEARLEAF),
        (-0.45, 3.88, 0.05, (0.62, 0.5, 0.6), PEARLEAF),
        (0.5, 3.95, 0.2, (0.6, 0.48, 0.58), PEARLEAF),
    ]
    crown = Crown(m, clumps, 40, lumps=0.1)
    # The trunk leans to a fork at head height.
    limb(m, [(0.09, 0, 0.15), (0.02, 0.5, 0.145), (-0.08, 1.0, 0.135), (-0.18, 1.5, 0.13), (-0.2, 1.9, 0.12), (-0.15, 2.7, 0.1)], [0.25, 0.187, 0.17, 0.155, 0.11, 0.05], ("45251b", "7d4631", "844b35", "733d2a", "4e2a1e"), 15, roots=5, spread=0.85, rise=0.52)
    for x, y, z, r in ((-0.86, 2.95, -0.2, 0.085), (0.72, 2.95, 0.25, 0.095), (-0.72, 2.45, 0.62, 0.075), (0.2, 2.45, 0.9, 0.07), (0.85, 2.4, -0.1, 0.07), (0.3, 2.55, -0.8, 0.07), (-0.5, 2.45, -0.8, 0.065), (-1.05, 2.3, -0.1, 0.055)):
        limb(m, [(-0.18, 1.38, 0.13), mix(V(-0.18, 1.42, 0.13), V(x, y - 0.08, z), 0.45), (x, y, z)], [r, r * 0.8, r * 0.45], ("733d2a", "7d4631", "45251b"), 7, steps=2)
    for i, (_, r, _) in enumerate(crown.clumps):
        crown.core(i)
        crown.cover(i, round(122 * r[0]), 0.27)
    spots = [(3, (-0.5, -0.55, 0.9), 3), (4, (0.2, -0.5, 1), 3), (5, (0.9, -0.5, 0.5), 2), (3, (-1, -0.2, 0.2), 2), (4, (-0.75, -0.75, 0.5), 2), (6, (0.5, -0.5, -0.9), 3), (7, (-0.4, -0.5, -0.9), 2), (8, (-1, -0.4, 0.1), 2), (5, (0.9, -0.25, -0.6), 2), (2, (0.7, -0.1, 0.9), 2), (1, (-0.8, 0.1, -0.6), 1), (9, (-0.3, 0.1, 1), 2), (10, (0.5, 0.2, -0.9), 1), (4, (0.95, 0, 0.6), 1)]
    hang(m, crown, spots, 0.108, PEAR, PEARS, rng)
    return fit(m, (-1.932, 0, -1.88), (1.932, 4.523, 1.88), 1.4, 0.8)


MEADOW = ("204b2c", "3b6f36", "5c9944", "8bba4e", "bfdc6e")
WARM = ("37561f", "5b7d2d", "83a738", "aeca4a", "d8e778")
APPLES = (("d5322c", "7f1522", "f0713a"), ("f59a35", "b8551c", "e2452c"), ("dc3a2e", "8a1a24", "f3a23c"))


def apple_tree():
    m, rng = plant(broad), Random(52)
    clumps = [
        (0.05, 3.45, -0.05, (0.92, 0.72, 0.92), WARM),
        (-0.95, 3.2, 0.35, (0.66, 0.6, 0.68), MEADOW),
        (0.98, 3.15, 0.38, (0.66, 0.58, 0.68), WARM),
        (0.02, 2.9, 1.05, (0.74, 0.58, 0.64), MEADOW),
        (0.55, 3.1, -1.05, (0.7, 0.6, 0.64), MEADOW),
        (-0.68, 3.05, -0.9, (0.7, 0.58, 0.68), WARM),
        (1.12, 2.8, -0.42, (0.54, 0.5, 0.58), MEADOW),
        (-0.72, 2.55, 0.72, (0.6, 0.46, 0.6), WARM),
        (0.1, 3.95, 0.1, (0.66, 0.46, 0.66), WARM),
    ]
    crown = Crown(m, clumps, 33, lumps=0.1)
    limb(m, [(0.05, 0, -0.05), (0.045, 0.5, -0.05), (0.05, 0.95, -0.05), (0.05, 1.45, -0.05), (0.03, 2.9, 0)], [0.225, 0.17, 0.155, 0.13, 0.05], ("45271d", "7f4a36", "834d38", "754131", "4c2a20"), 12, roots=6, rise=0.5)
    for x, y, z, r in ((-0.85, 2.85, 0.3, 0.085), (0.85, 2.8, 0.32, 0.085), (0.02, 2.6, 0.9, 0.075), (0.48, 2.75, -0.9, 0.08), (-0.58, 2.7, -0.78, 0.075), (0.92, 2.5, -0.35, 0.06), (-0.6, 2.25, 0.6, 0.06)):
        limb(m, [(0.05, 1.2, -0.05), mix(V(0.05, 1.14, -0.05), V(x, y - 0.06, z), 0.45), (x, y, z)], [r, r * 0.8, r * 0.5], ("754131", "7f4a36", "45271d"), 6)
    for i, (_, r, _) in enumerate(crown.clumps):
        crown.core(i, 14)
        crown.cover(i, round(67 * r[0]), 0.315)
    spots = [(3, (-0.4, -0.35, 1), 2), (3, (0.7, -0.5, 0.8), 1), (2, (0.6, -0.1, 0.9), 2), (7, (-0.7, -0.4, 0.8), 2), (1, (-1, 0.1, 0.4), 1), (8, (0.3, 0.3, 1), 1), (6, (1, -0.3, 0.1), 2), (4, (0.4, -0.2, -1), 2), (5, (-0.6, -0.2, -0.9), 2), (8, (-0.7, 0.4, -0.5), 1)]
    hang(m, crown, spots, 0.128, APPLE, APPLES, rng)
    return fit(m, (-1.815, 0, -1.88), (1.815, 4.483, 1.88), 1.3, 0.9, 0.012)


# Evergreens

PARASOL = ("26431f", "456a30", "6d8e4e", "93b560", "c2db84")
SHADED = ("1b3d2c", "336244", "4f7d58", "74a470", "a9cf96")


def umbrella_pine():
    """A flat parasol of needle cushions on spreading ribs, with a smaller shaded pad on a low limb."""
    m, rng = plant(needles), Random(9)
    clumps = [(0.03, 2.62, 0.0, (0.52, 0.34, 0.52), PARASOL)]
    for ring, (n, q, y, r) in enumerate(((9, 0.98, 2.36, 0.36), (6, 0.52, 2.53, 0.42))):
        for i in range(n):
            a, k = (i + 0.5 * ring) * tau / n + rng.uniform(-0.1, 0.1), rng.uniform(0.94, 1.06)
            clumps.append((0.03 + cos(a) * q * k, y + rng.uniform(-0.03, 0.03), sin(a) * q * 0.94 * k, (r, r * 0.66, r), PARASOL))
    clumps += [(x, y, z, (r, r * 0.62, r), SHADED) for x, y, z, r in ((-0.98, 1.98, 0.4, 0.38), (-0.62, 1.95, 0.72, 0.36), (-0.55, 2.02, 0.28, 0.4))]
    crown = Crown(m, clumps, 3, lumps=0.08)
    limb(m, [(-0.05, 0, 0.01), (-0.04, 0.4, 0.01), (0, 1.0, 0), (0.03, 1.6, 0), (0.03, 2.5, 0)], [0.19, 0.14, 0.12, 0.1, 0.05], ("4c2f22", "86583c", "8c5d40", "7a5036", "5a3a29"), 15, roots=5, rise=0.34)
    for i in range(7):
        d, start = radial(i * tau / 7 + 0.3), V(0.02, 1.5 + 0.05 * (i % 3), 0)
        limb(m, [start, start + d * 0.26 + Y * 0.36, start + d * 0.86 + Y * 0.72], [0.05, 0.04, 0.0225], ("7a5036", "6b452f", "4b3123"), 6, steps=2)
    limb(m, [(0, 1.1, 0), (-0.3, 1.45, 0.2), (-0.66, 1.86, 0.44)], [0.062, 0.052, 0.034], ("7a5036", "744b33", "4b3123"), 7, steps=2)
    for i in range(len(clumps)):
        crown.core(i, 14, shift=-0.22, tile="tuft")
        crown.cover(i, 44 if i else 50, 0.2, low=-0.8, lean=0.42, tiles=("tuft",), cup=0.18)
    return fit(m, (-1.45, 0, -1.33), (1.45, 3.01, 1.33), 1.3, 0.6, 0.025)


FLAME = ("225040", "3e7358", "5c9673", "86bb91", "c2e5b6")


def cypress():
    """A narrow flame. Upright sprays climb in broad tongues that twist slowly."""
    m, rng = plant(needles), Random(17)
    limb(m, [(0, 0, -0.03), (0, 0.32, -0.02), (0, 0.95, 0)], [0.13, 0.095, 0.08], ("3a241a", "664532", "5e3e2c", "33231a"), 10, roots=5, spread=0.75, rise=0.28)
    # Height and radius. Two swellings keep the stages of its growth.
    profile = PchipInterpolator(*zip((0.6, 0.08), (0.7, 0.27), (0.88, 0.405), (1.12, 0.435), (1.45, 0.38), (1.78, 0.315), (2.0, 0.305), (2.35, 0.235), (2.68, 0.14), (2.95, 0.06), (3.14, 0.015)))

    def tongue(v, a):
        return cos(5 * a + 1.5 * v) + 0.45 * cos(3 * a - 2.1 * v + 1)

    def on(v, a, lift=0.0):
        return radial(a) * (float(profile(np.clip(v, 0.6, 3.14))) * (1 + 0.085 * tongue(v, a)) + lift) + Y * v

    x, y, w, h = m.paint.tiles["lick"]
    n, levels = 15, (0.6, 0.72, 0.95, 1.3, 1.7, 2.1, 2.5, 2.85, 3.12)
    rows = [[on(v, j * tau / n) for j in range(n)] for v in levels]
    uv = [(x + a * w, y + b * h) for a, b in ((-0.3, 0.2), (0.3, 0.2), (0.26, 0.6), (-0.26, 0.6))]
    for i, (lo, hi) in enumerate(pairwise(rows)):
        for j in range(n):
            k = (j + 1) % n
            up = [unit(radial(q * tau / n) + 0.3 * Y) for q in (j, k)]
            m.face([lo[j], lo[k], hi[k], hi[j]], shade(FLAME, 0.2 + 0.03 * i), up[0] + up[1], uv=uv, norm=[*up, up[1], up[0]])
    m.face(rows[0], shade(FLAME, 0), -Y, uv=[(x, y + 0.4 * h)] * n, norm=-Y)
    for i, v in enumerate(np.linspace(0.6, 2.78, 14)):
        n = max(5, round(42 * float(profile(v + 0.25))))
        for j in range(n):
            a = (j + 0.5 * (i % 2) + rng.uniform(-0.25, 0.25)) * tau / n
            t, tall = np.linspace(0, 1, 4), rng.uniform(0.36, 0.62) * (1 - 0.012 * i)
            hs = v + tall * t + rng.uniform(-0.08, 0.08)
            spine = [on(q, a + 0.14 * k, 0.012 + 0.05 * k**2.5) for k, q in zip(t, hs)]
            shift = rng.uniform(-0.07, 0.07) - 0.04 + 0.3 * (v - 0.6) / 2.2 + 0.1 * tongue(v + 0.2, a)
            needled(m, "lick", spine, a, rng.uniform(0.075, 0.1), FLAME, np.array([0.14, 0.34, 0.5, 0.72]) + shift, fold=0.35, spread=0.7)
    for j in range(4):
        a = j * tau / 4
        needled(m, "lick", [radial(a) * 0.07 + Y * 2.74, radial(a) * 0.045 + Y * 3.0, V(0.02, 3.289, 0)], a, 0.05, FLAME, (0.35, 0.7, 1.0))
    return fit(m, (-0.555, 0, -0.54), (0.555, 3.289, 0.54), 0.6)


FIR = ("1b4a37", "33754d", "4f9764", "79bf77", "b2e499")
FERN = ("255634", "438340", "62a84f", "90cc60", "c6ec80")


def three_tier():
    """Three full skirts of broad drooping boughs."""
    m, rng = plant(needles, True), Random(31)
    limb(m, [(0.01, 0, -0.03), (0.01, 0.3, -0.02), (0, 0.7, 0), (0, 1.9, 0)], [0.15, 0.11, 0.095, 0.05], ("4a2f20", "7a5236", "7a5236", "4a3222"), 12, roots=6, spread=0.75, rise=0.26)
    for n, rim, top, r, tones in ((15, 0.54, 1.8, 1.04, FIR), (13, 1.16, 2.42, 0.835, FERN), (11, 1.78, 2.99, 0.59, FIR)):
        tier, dim = Tier(m, "bough", tones, rng, rim, top, r), 0.12 if n > 11 else 0.02
        tier.heart(n)
        tier.whorl((0.52, 1.0), n, 0.29)
        tier.whorl((0.33, 0.8), n - 2, 0.27, turn=0.3, dim=dim * 0.6)
        tier.whorl((0.14, 0.6), n - 4, 0.23, turn=0.7, dim=dim * 1.6)
        tier.whorl((0.0, 0.4), n - 6, 0.18, turn=1.1, cuts=2, dim=dim * 2.4)
    leader(m, Y * 2.84, 0.175, 0.04, FIR)
    return m


LAYERS = (
    ("0d2234", "143147", "1f4a62", "37748a", "74b3b8"),
    ("0f3036", "17474c", "236468", "3d8c88", "7cc4b2"),
    ("133b3b", "1f5855", "307a72", "52a391", "90d4b0"),
    ("1c4636", "2f6a4c", "4a8f64", "74ba80", "aee09f"),
)


def layered_pine():
    """Four furry layers of long needles, from navy up to jade, on a red trunk."""
    m, rng = plant(needles, True), Random(12)
    limb(m, [(0, 0, 0), (0, 0.3, 0), (0, 0.7, 0), (0, 1.6, 0), (0, 2.6, 0)], [0.15, 0.108, 0.095, 0.07, 0.03], ("52241b", "8f4a39", "9a5140", "7b3c2f", "6b3329"), 12, roots=5, rise=0.26)
    for k, (r, tall, tones) in enumerate(zip((0.655, 0.535, 0.41, 0.3), (0.84, 0.82, 0.8, 0.94), LAYERS)):
        rim, peak = 0.57 + 0.51 * k, k == 3
        tier = Tier(m, "star", tones, rng, rim, rim + tall, r, bend=1.6, flick=0.02)
        tier.heart(rim=0.92, sink=0.06)
        size = 0.09 + 0.17 * r
        rings = round(np.hypot(r, tall) / (size * (0.62 if peak else 0.8)))
        for ring in range(rings):
            q = 1 - ring / rings
            n = max(5 if peak else 4, round(tau * r * q / (size * 1.02)))
            for i in range(n):
                a = (i + 0.5 * (ring % 2) + rng.uniform(-0.14, 0.14)) * tau / n
                face, shift = unit(radial(a) * 0.95 + Y * (0.36 + 0.3 * q)), rng.uniform(-0.09, 0.09) - 0.12 * (1 - q)
                light = [shade(tones, v + shift) for v in (0.6, 0.6, 0.95, 0.95, 0.34)]
                cupped(m, "star", tier.at(a, q, 0.03), face, size * rng.uniform(0.92, 1.12) * (0.44 + 0.56 * q if peak else 1), light, [unit(face + 0.35 * Y)] * 5, spin=rng.uniform(-0.7, 0.7), cup=0.22)
    leader(m, Y * 2.78, 0.329, 0.05, LAYERS[3])
    return m


MOUNTAIN = ("131c33", "243450", "38506f", "5f82a0", "a6c4d8")
TEALS = ("10302f", "1f4d4b", "327069", "5a9f8c", "a0d6b8")


def mountain_spruce():
    """Six ragged tiers of slim pointed boughs under a tall spire."""
    m, rng = plant(needles, True), Random(7)
    limb(m, [(0, 0, 0.066), (0, 0.45, 0.07), (0, 1.2, 0.07), (0, 4.6, 0.07)], [0.17, 0.125, 0.11, 0.03], ("2c211f", "56433f", "5b4a44", "2f2726"), 10, roots=5, rise=0.4)
    for k in range(6):
        rim, r, n, spire = 0.92 + 0.58 * k, 1.46 - 0.19 * k, 12 - k, k == 5
        tier = Tier(m, "frond", (MOUNTAIN, TEALS)[k % 2], rng, rim, 5.9 if spire else rim + 1.75, r, centre=V(0, 0, 0.07), bend=1.45 if spire else 1.35, flick=0.1)
        tier.heart(max(8, n - 2), rim=0.74)
        tier.whorl((0.4, 1.0), n, 0.21, ragged=0.16)
        tier.whorl((0.2, 0.76), n - 2, 0.21, turn=0.4, ragged=0.12, dim=0.03 if spire else 0.14)
        tier.whorl((0.0, 0.5), n - 4, 0.18, turn=0.9, cuts=3 if spire else 2, dim=0.05 if spire else 0.3)
        if spire:
            tier.whorl((0.08, 0.36), 5, 0.15, turn=0.2, cuts=2)
            tier.whorl((0.0, 0.2), 4, 0.11, turn=0.6, cuts=2)
    leader(m, V(0, 5.35, 0.07), 0.65, 0.045, TEALS, light=(0.2, 0.6, 1.0))
    return m


MODELS = {
    "low-bush": {None: low_bush},
    "olive-shrub": {None: olive_shrub},
    "flowering-shrub": {None: flowering_shrub},
    "round-canopy-tree": {None: round_canopy},
    "cypress-tree": {None: cypress},
    "three-tier-spruce": {None: three_tier},
    "layered-pine": {None: layered_pine},
    "umbrella-pine": {None: umbrella_pine},
    "tw-mountain-spruce": {None: mountain_spruce},
    "tw-flowering-hedge": {None: flowering_hedge},
    "tw-fruiting-pear-tree": {None: pear_tree},
    "tw-orchard-apple-tree": {None: apple_tree},
}

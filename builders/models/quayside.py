"""Harbour furniture, camp kit, a straw hive and river stones.

Posts stand on Y = 0. The pack, shield and hearth face -Z, the hive +Z.
Stone faces are painted one by one, then packed into a single sheet.
"""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from boards import Beside, TownSheet, fibres, nail, plain, plank
from fieldstone import block, facets, felt
from mesh import Mesh, V, X, Y, Z, ao_factor, blend, rgb, rot, tint, unit
from PIL import Image, ImageDraw
from revolving import join, split
from scipy.spatial import HalfspaceIntersection
from softform import catmull, soften
from turned import Soft, Turned, curve, fillet, lay, leaf, mottle, ramp, skin, smooth

# Shadow, matrix, worn edge and inclusion.
ROSE = ("452d39", "815c6a", "ead6c4", "a08178")
VIOLET = ("2d2f52", "62638b", "cfd0dc", "8a86a2")


def bearing(a):
    """The level direction at an angle from +Z towards +X."""
    return V(sin(a), 0, cos(a))


# Painted stone


def dab(a, along, side):
    """The outline of one loaded brush stroke, thin at both ends."""
    return np.array([a, a + along * 0.12 + side, a + along * 0.82 + side * 0.9, a + along, a + along * 0.74 - side * 0.7, a + along * 0.07 - side * 0.6])


BRUSHES = ((1.9, 6, 24), (1.1, 6, 27), (0.6, 3, 27), (0.3, 0.5, 30))  # Length, coverage and opacity.


def gouache(px, mineral, seed, *, grain=60.0, cracks=1, rim=1.0, tone=1.0, wrap=0, veins=(), marks=None, lips=()):
    """Paint one face. px is its outline in pixels, y down. grain is the length of a brush stroke.

    Broad strokes follow the bed, the edges are worn pale and cracks run in from them.
    A wrapped face joins up with itself after `wrap` pixels. veins are (start, end, width, colour) and
    lips the (height, width) of mouldings that have been knocked pale.
    marks replace the strokes with ones that run on from the next face, as (outline, colour, opacity).
    """
    shade, mid, light, vein = (rgb(c) * tone for c in mineral)
    rng = Random(seed)
    k = 3
    w, h = np.ceil(px.max(0) + 4).astype(int)
    if marks is None:
        fall = np.linspace(0, 1, h * k)[:, None, None]
        mid = mid + (vein - mid) * rng.uniform(0, 0.3)
        base = (mid * (1.1 - 0.1 * fall) + (shade - mid) * 0.3 * fall**1.4) * np.ones((1, w * k, 1))
        im = Image.fromarray(np.clip(base, 0, 255).astype("u1"))
    else:
        im = Image.new("RGB", (w * k, h * k), tuple(mid.astype(int)))
    d = ImageDraw.Draw(im, "RGBA")

    def fill(points, colour, alpha):
        ink = (*np.clip(colour, 0, 255).astype(int), int(np.clip(alpha, 0, 255)))
        for dx in (-wrap, 0, wrap) if wrap else (0,):
            d.polygon([((x + dx) * k, y * k) for x, y in points], ink)

    bed = rng.uniform(-0.55, -0.15)
    for size, count, alpha in BRUSHES if marks is None else ():
        for _ in range(max(3, round(count * w * h / (grain * size) ** 2))):
            a = np.array([rng.uniform(-0.25, 1.05) * w, rng.uniform(-0.05, 1.05) * h])
            turn = bed + rng.gauss(0, 0.13)
            along = np.array([cos(turn), -sin(turn)]) * grain * size * rng.uniform(0.6, 1.4)
            side = np.array([-along[1], along[0]]) * rng.uniform(0.05, 0.21)
            c = rng.choice((light, light, shade, shade, vein, mid))
            for q in (1, 0.55):
                fill(dab(a, along, side * q), c, alpha * rng.uniform(0.6, 1.2))
    for outline, c, alpha in marks or ():
        fill(outline, c, alpha)
    for a, b, wide, c in veins:
        streaky(fill, a, b, wide, rgb(c) * tone, rng, grain)
    if rim:
        scuff(fill, px, shade, light, rng, grain, rim)
    for y, wide in lips:
        knock(fill, y, wide, w, shade, light, rng, grain)
    n, centre = len(px), px.mean(0)
    for _ in range(cracks):
        i = rng.choices(range(n), [abs(px[(j + 1) % n] - px[j])[0] if wrap else np.linalg.norm(px[(j + 1) % n] - px[j]) for j in range(n)])[0]
        a = px[i] + (px[(i + 1) % n] - px[i]) * rng.uniform(0.15, 0.85)
        crack(fill, a, unit((centre - a) * ([0, 1] if wrap else 1)), grain * rng.uniform(0.6, 1.15), grain * 0.0145, shade * 0.5, light, rng)
    return im.resize((w, h), Image.Resampling.LANCZOS)


def scuff(fill, px, shade, light, rng, grain, rim):
    """Wear the edges of a face pale and ragged. Rain and boots wear the upper ones most."""
    n, centre = len(px), px.mean(0)
    for i in range(n):
        a, b = px[i], px[(i + 1) % n]
        span = np.linalg.norm(b - a)
        if span < 3:
            continue
        inward = np.array([a[1] - b[1], b[0] - a[0]]) / span
        inward *= np.sign(inward @ (centre - a))
        upper = 0.6 + 0.4 * inward[1]
        steps = max(3, round(span / (0.08 * grain)))
        t = np.arange(steps + 1) / steps
        f, g = rng.uniform(0, tau), rng.uniform(0, tau)
        wear = np.clip(0.6 + 0.45 * np.sin(t * span / grain * 6 + f) + 0.42 * np.sin(t * span / grain * 15 + g), 0.1, 1.6)
        for deep, alpha in ((0.11, 50), (0.055, 125), (0.024, 225)):
            edge = [a + (b - a) * q + inward * grain * deep * rim * u * rng.uniform(0.45, 1.35) for q, u in zip(t, wear)]
            fill([a - inward * 4, b - inward * 4, *edge[::-1]], light, alpha * upper)
        for _ in range(round(rng.uniform(0, 1.3) * span / grain)):
            # A flake lost from the edge.
            at, r = a + (b - a) * rng.uniform(0.08, 0.92), grain * rng.uniform(0.05, 0.12)
            along = (b - a) / span * r
            fill([at - along, at + along * 1.2, at + along * 0.5 + inward * r * 0.8, at - along * 0.3 + inward * r * 1.1], light, 175 * upper)
            fill([at - along * 0.3 + inward * r * 1.1, at + along * 0.5 + inward * r * 0.8, at + along * 0.2 + inward * r * 1.35], shade, 90)


def knock(fill, y, wide, w, shade, light, rng, grain):
    """Wear a moulding that runs right round a turned stone, and chip it here and there."""
    x = np.linspace(0, w, max(8, round(w / (0.07 * grain))))
    for deep, alpha in ((1.0, 80), (0.6, 150), (0.3, 190)):
        up, low = (np.array([rng.uniform(0.25, 1.1) for _ in x]) * wide * deep / 2 for _ in range(2))
        up[-1], low[-1] = up[0], low[0]
        fill([*zip(x, y - up), *zip(x[::-1], (y + low)[::-1])], light, alpha)
    for _ in range(round(w / grain * 1.5)):
        u, r = rng.uniform(0, w), wide * rng.uniform(0.5, 1.1)
        fill([(u - r, y - r * 0.5), (u + r * 0.8, y - r * 0.6), (u + r * 0.4, y + r * 0.5), (u - r * 0.5, y + r * 0.6)], light, 200)
        fill([(u - r * 0.5, y + r * 0.6), (u + r * 0.4, y + r * 0.5), (u + r * 0.1, y + r * 0.95)], shade, 130)


def streaky(fill, a, b, wide, c, rng, grain):
    """A mineral seam of uneven width, with a hairline beside it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, round(np.linalg.norm(b - a) / (0.16 * grain)))
    side = np.array([a[1] - b[1], b[0] - a[0]]) / max(np.linalg.norm(b - a), 1e-9)
    t = np.arange(n + 1) / n
    drift = np.array([rng.uniform(-1, 1) for _ in t]) * wide * 0.35 * np.sin(pi * t)
    up, low = (np.array([rng.uniform(0.3, 0.62) for _ in t]) * wide for _ in range(2))
    mid = a + (b - a) * t[:, None] + side * drift[:, None]
    fill([*(mid + side * up[:, None]), *(mid - side * low[:, None])[::-1]], c, 190)
    line = mid + side * (wide * rng.choice((-1.15, 1.15)))
    fill([*(line + side * wide * 0.09), *(line - side * wide * 0.09)[::-1]], c, 120)


def crack(fill, at, d, length, width, dark, light, rng, forks=2):
    """A crack that narrows as it wanders. Its lower lip catches the light."""
    pts, turn = [at], 0
    n = 7 if forks else 4
    for _ in range(n):
        turn = 0.45 * turn + rng.uniform(-0.7, 0.7)
        c, s = cos(turn), sin(turn)
        pts.append(pts[-1] + np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c]) * length / n * rng.uniform(0.6, 1.4))
    pts = np.array(pts)
    along = np.gradient(pts, axis=0)
    side = np.column_stack((-along[:, 1], along[:, 0])) / np.maximum(np.linalg.norm(along, axis=1), 1e-9)[:, None]
    w = width * np.linspace(1, 0.08, n + 1)[:, None] ** 0.8
    w[0] *= 1.5
    fill([*(pts + side * w + [width * 0.4, width * 1.1]), *(pts - side * w + [width * 0.4, width * 1.1])[::-1]], light, 175)
    fill([*(pts + side * w), *(pts - side * w)[::-1]], dark, 235)
    for j in rng.sample(range(2, n - 1), forks) if forks else ():
        turn = rng.choice((-1, 1)) * rng.uniform(0.5, 1.0)
        e = unit(along[j])
        crack(fill, pts[j], np.array([e[0] * cos(turn) - e[1] * sin(turn), e[0] * sin(turn) + e[1] * cos(turn)]), length * 0.42, width * 0.55, dark, light, rng, 0)


class Slabs:
    """Painted stone faces packed by height. add() returns a key, uv() finds its pixels."""

    def __init__(self, width=512):
        self.width, self.charts, self.at = width, [], None

    def add(self, outline, mineral, seed, **paint):
        """An outline in metres, x along the bed and y down."""
        outline = np.asarray(outline, float)
        self.charts.append((outline - outline.min(0), outline.min(0), mineral, seed, paint))
        return len(self.charts) - 1

    def pack(self):
        """Shrink the charts until they all fit. Runs once, when pixels are first needed."""
        if self.at:
            return self
        size = self.width
        order = sorted(range(len(self.charts)), key=lambda i: -self.charts[i][0][:, 1].max())
        self.scale = size / np.sqrt(sum(np.prod(c[0].max(0)) for c in self.charts))
        while True:
            # The corner stays white for faces without a chart.
            x, y, high, self.at = 16, 0, 16, {}
            for i in order:
                w, h = np.ceil(self.charts[i][0].max(0) * self.scale + 8).astype(int)
                if x + w > size:
                    x, y, high = 0, y + high, 0
                if x + w > size or y + h > size:
                    break
                self.at[i] = x, y
                x, high = x + w, max(high, h)
            else:
                return self
            self.scale *= 0.97

    def uv(self, key, q):
        self.pack()
        return (np.asarray(q) - self.charts[key][1]) * self.scale + 4 + self.at[key]

    def image(self):
        self.pack()
        im = Image.new("RGB", (self.width, self.width), "white")
        for i, (outline, corner, mineral, seed, paint) in enumerate(self.charts):
            p = dict(paint)
            grain = p.pop("grain", 0.36) * self.scale
            px = lambda q: (q - corner) * self.scale + 4
            p["veins"] = [(px(a), px(b), wide * self.scale, c) for a, b, wide, c in p.get("veins", ())]
            p["wrap"] = p.get("wrap", 0) * self.scale
            p["lips"] = [((y - corner[1]) * self.scale + 4, wide * self.scale) for y, wide in p.get("lips", ())]
            if p.get("marks"):
                p["marks"] = [(px(q), c, alpha) for q, c, alpha in p["marks"]]
            im.paste(gouache(outline * self.scale + 4, mineral, seed, grain=grain, **p), self.at[i])
        return im.quantize(240, dither=Image.Dither.NONE)


def divide(a, b, c, k):
    """Split a triangle into k * k, evenly."""
    at = lambda i, j: a + (b - a) * i / k + (c - a) * j / k
    for i in range(k):
        for j in range(k - i):
            yield at(i, j), at(i + 1, j), at(i, j + 1)
            if i + j < k - 1:
                yield at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)


def hull(planes, centre=(0, 0, 0)):
    """Corners and faces of the block inside some planes, each given as its normal over its distance."""
    planes = np.array(planes, float)
    raw = HalfspaceIntersection(np.column_stack((planes, -np.ones(len(planes)))), np.zeros(3)).intersections
    polys = []
    for n in planes:
        face = np.flatnonzero(np.abs(raw @ n - 1) < 1e-7)
        if len(face) > 2:
            out = raw[face] - raw[face].mean(0)
            u = unit(out[0])
            v = unit(np.cross(n, u))
            polys.append(face[np.argsort(np.arctan2(out @ v, out @ u))].tolist())
    return raw + centre, polys


def shave(planes, count, seed, deep=0.07):
    """Knock a few corners off, so the big faces aren't all alike."""
    corners, _ = hull(planes)
    rng = Random(seed)
    cuts = []
    for v in rng.sample([v for v in corners if v[1] > -0.2], count):
        lean = unit(v) + V(*(rng.gauss(0, 0.12) for _ in range(3)))
        cuts.append(lean / (lean @ v) / (1 - deep * rng.uniform(0.5, 1.4)))
    return [*planes, *cuts]


def rounded(points, polys, worn):
    """The planes of a stone around its middle, and the skin left once its corners have worn away."""
    c0 = points.mean(0)
    planes = []
    for poly in polys:
        n = np.cross(points[poly[1]] - points[poly[0]], points[poly[2]] - points[poly[0]])
        planes.append(n / (n @ (points[poly[0]] - c0)))
    planes = np.array(planes)

    def seat(q):
        d = np.asarray(q, float) - c0
        return c0 + d / (np.maximum(d @ planes.T, 0) ** worn).sum(-1, keepdims=True) ** (1 / worn) if worn else c0 + d

    return c0, planes, seat


def snug(points, polys, worn, lo, hi):
    """Stretch a stone so that it fills a box once it is worn."""
    d = np.random.default_rng(1).normal(size=(6000, 3))
    q = rounded(points, polys, worn)[2](points.mean(0) + d)
    a, b = q.min(0), q.max(0)
    return np.array(lo) + (points - a) * (np.array(hi) - lo) / (b - a), polys


def hew(m, sheet, points, polys, mineral, seed, *, bevel=0.0, worn=0, fine=1, cracks=0.5, tone=1.0, grain=0.36, rim=1.0, veins=(), bed=(0.25, 1, -0.2), wash=1.0, flecks=0):
    """Paint and bevel a cut stone. worn rounds it: 6 is a cobble from a stream, 20 a field stone.

    A worn stone without a bevel is painted all round, in strokes that cross from face to face.
    bed is the direction across its layers. veins are planes, as (normal, distance, width, colour).
    mineral may be a function of the way a face looks. Returns the faces that wait for their pixels.
    """
    rng = Random(seed)
    look = mineral if callable(mineral) else lambda n: mineral
    c0, planes, seat = rounded(points, polys, worn)
    low, tall = points[:, 1].min(), np.ptp(points[:, 1])
    big = np.ptp(points, axis=0).max()

    def grade(q, c):
        return [tint(c, tone * (0.76 + 0.26 * min(1, (p[1] - low) / tall))) for p in q]

    rolled = bool(worn) and not bevel
    dabs = strokes(planes, look(Y), rng, grain * big, unit(V(*bed)), wash, flecks) if rolled else ()
    faces = [(points[poly], "plane") for poly in polys] if rolled else facets(points, polys, bevel, rng)
    waiting, edge = [], 0.4
    for i, (ps, kind) in enumerate(faces):
        n = unit(np.cross(ps[1] - ps[0], ps[2] - ps[0]))
        shade, mid, light, vein = look(n)
        key = None
        if kind == "plane" and (rolled or n[1] > -0.9):
            u = unit(np.cross(n, Y)) if abs(n[1]) < 0.86 else unit(np.cross(n, Z))
            v = np.cross(u, n)
            v = -v if v[1] > 0 or abs(n[1]) >= 0.86 and v[2] < 0 else v
            axes = np.column_stack((u, v))
            q = ps @ axes
            if min(np.ptp(q, axis=0)) > big * (0.004 if rolled else 0.05):
                area = np.prod(np.ptp(q, axis=0)) / big**2
                paint = dict(grain=grain * big, veins=[cut for w in veins if (cut := trace(q, axes, n * (ps[0] @ n), *w)) is not None])
                if rolled:
                    paint.update(rim=0, cracks=0, marks=spread(dabs, planes[i], c0, axes, q))
                else:
                    paint.update(rim=rim, tone=rng.uniform(0.93, 1.06) + 0.1 * n[1], cracks=int(area > 0.05 and rng.random() < cracks) + int(area > 0.3 and rng.random() < cracks))
                key = sheet.add(q, look(n), seed * 91 + i, **paint)
        if key is not None:
            c = "ffffff"
        elif kind == "plane":
            c = blend(shade, mid, 0.5)
        else:
            # Two triangles make one worn edge.
            edge = rng.uniform(0.25, 0.95) if kind == "chip" or i % 2 else edge
            c = blend(blend(shade, mid, 0.62 + 0.38 * min(1, n[1] + 0.9)), light, edge * (0.62 + 0.38 * n[1]))
        if len(ps) == 3:
            parts = [ps]
        elif worn:
            parts = [(ps.mean(0), ps[i - 1], ps[i]) for i in range(len(ps))]
        else:
            m.face(ps, grade(ps, c))
            if key is not None:
                waiting.append((len(m.faces) - 1, key, m.faces[-1][0] @ axes))
            continue
        for part in parts:
            for tri in divide(*(np.array(p) for p in part), fine):
                tri = np.array(tri)
                m.face(seat(tri), grade(tri, c))
                if key is not None:
                    waiting.append((len(m.faces) - 1, key, tri @ axes))
    return waiting


def strokes(planes, mineral, rng, grain, bed, wash=1.0, flecks=0):
    """Brush strokes laid along the layers all round a stone, as offsets from its middle."""
    shade, mid, light, vein = map(rgb, mineral)
    reach = 1 / np.linalg.norm(planes, axis=1).mean()
    out = []
    # A handful of bright and dark flecks finish the stone, one stroke each.
    for size, count, alpha in (*BRUSHES, *([(0.075, 0, 150)] if flecks else [])):
        for _ in range(round(count * 16 * reach**2 / (grain * size) ** 2) or flecks):
            d = unit(V(*(rng.gauss(0, 1) for _ in range(3))))
            n = unit(planes[(planes @ d).argmax()])
            p = d / (planes @ d).max()
            along = np.cross(bed, n)
            if np.linalg.norm(along) < 0.3:
                along = np.cross(V(0.3, 0.2, 1), n)
            along = rot(rng.gauss(0, 9), n) @ unit(along) * grain * size * rng.uniform(0.6, 1.4)
            side = np.cross(n, along) * rng.uniform(0.05, 0.21)
            # Pale where the light falls, deep underneath.
            c = rng.choices((light, shade, vein, mid), (1.4 + n[1], 1.6 - n[1], 1, 0.6))[0]
            if not count:
                out.append((dab(p, along, np.cross(n, along) * 0.1), light if rng.random() < 0.6 else shade, alpha))
                continue
            for q in (1, 0.55):
                out.append((dab(p - along / 2, along, side * q), c, alpha * wash * rng.uniform(0.6, 1.2)))
    return out


def spread(dabs, plane, centre, axes, outline):
    """The strokes that show on one face, laid flat. Each is cut where it turns out of sight."""
    lo, hi = outline.min(0), outline.max(0)
    out = []
    for p, c, alpha in dabs:
        near = p @ plane
        if near.max() < 0.3:
            continue
        if near.min() < 0.25:
            cut = []
            for a, b, u, v in zip(p, np.roll(p, -1, axis=0), near, np.roll(near, -1)):
                if u >= 0.25:
                    cut.append(a)
                if (u - 0.25) * (v - 0.25) < 0:
                    cut.append(a + (b - a) * (0.25 - u) / (v - u))
            p = np.array(cut)
            near = p @ plane
        q = (centre + p / near[:, None]) @ axes
        if (q.max(0) > lo).all() and (q.min(0) < hi).all():
            out.append((q, c, alpha))
    return out


def trace(outline, axes, foot, normal, reach, wide, colour):
    """Where a seam's plane crosses a painted face, as a stroke across its outline."""
    a = np.asarray(normal, float)
    line, rest = axes.T @ a, reach - foot @ a
    size = np.linalg.norm(line)
    if size < 0.12:
        return None
    side = line / size
    along = np.array([-side[1], side[0]])
    far = (outline @ side - rest / size)
    if far.min() > 0 or far.max() < 0:
        return None
    t = outline @ along
    p = side * rest / size
    return p + along * (t.min() - 0.02), p + along * (t.max() + 0.02), min(wide / size, wide * 2.5), colour


def settle(m, sheet, waiting):
    """Give every painted face its pixels, once the sheet is complete."""
    for i, key, q in waiting:
        m.faces[i][2][:] = sheet.uv(key, q)
    m.paint = sheet
    return m


def fit(m, lo, hi):
    """Stretch a mesh to its place."""
    p = np.vstack([f[0] for f in m.faces])
    a, b = p.min(0), p.max(0)
    s = (np.array(hi) - lo) / (b - a)
    out = Mesh()
    out.put(m, lo - a * s, scale=s)
    m.faces = out.faces
    return m


def boulder():
    """Thirteen cuts through a tall boulder, with its peak off to one side."""
    m, sheet = Soft(soft=46, ao=0.12, rough=0.9), Slabs(768)
    cuts = [(0, -1.86, 0), (-2.2, -0.22, -1.31), (-2.05, 0.86, 1.05), (-1.4, -1.3, 0.6), (-0.76, 1.78, -0.65), (-0.3, -1.6, -2.4), (0.18, -0.71, -3), (-0.04, 0.66, 2.89), (0.3, 1.95, 2.2), (1.35, -0.7, 1.85), (1.19, 1.4, -0.84), (2.1, -1, -1.25), (2.24, 0.29, 0.91)]
    settle(m, sheet, hew(m, sheet, *hull(shave(cuts, 6, 3)), ROSE, 5, bevel=0.01, cracks=0.6))
    return fit(m, (-0.493, 0, -0.43), (0.493, 1.197, 0.43))


def cobble():
    """A cobble the river has rolled round. Quartz seams run right through it."""
    m, sheet = Soft(soft=60, ao=0.12, rough=0.84), Slabs(768)
    cuts = [(0, -2.34, 0), (-1.65, -1.1, -0.16), (-1.31, 1.38, 0.61), (-1.06, 0.47, -1.4), (-0.94, -1.15, 1.06), (-0.59, -2.43, -1.07), (-0.39, 2.42, 0.12), (0.17, -1.97, 0.98), (0.44, 1.02, 1.64), (0.79, 2.18, 0.86), (0.74, -0.73, -1.53), (1.21, -1.7, -0.57), (1.69, -0.2, 0.42), (0.83, 1.52, -1.02)]
    seam = unit(V(0.42, 0.86, -0.3))
    veins = [(seam, 0.12, 0.034, VIOLET[2]), (seam, 0.19, 0.011, VIOLET[2]), (seam, -0.17, 0.016, VIOLET[3])]
    settle(m, sheet, hew(m, sheet, *hull(cuts), VIOLET, 4, worn=7, fine=4, veins=veins, bed=seam, flecks=46))
    return fit(m, (-0.647, 0, -0.701), (0.647, 0.951, 0.701))


WEED = ("1e312c", "4a6055", "98a68c", "5e6b4c")
SILT = ("3d4429", "6f7048", "b3b584", "837f4b")


def ledge():
    """A slab over a wider apron, with a slanting seam between them. The water's dark bands lie above the seam and at the foot."""
    m, sheet = Soft(soft=52, ao=0.12, rough=0.86), Slabs(640)
    slab = [(0.11, 5.33, 0.11), (-0.6, -4.1, -0.3), (0.87, 0.7, -4.43), (0.1, 1.43, 4.38), (-2.25, 0.3, 0.8), (-2.24, 1.43, 1.24), (0.16, 3.27, 3.04), (1.2, 0.35, 3.15), (1.76, 1.65, 3.76), (-1.29, 2.14, -2.12), (2.3, 0.6, -2.67), (2.42, 0.8, 1.4), (-2.16, 0.33, -1.63)]
    apron = [(0, -5.9, 0), (1.26, 9.72, 0.58), (-2.02, 0.43, 0.82), (0.79, 0.07, -3.91), (1.3, -0.5, 2.75), (-1.8, -0.6, -1.53), (0.16, -2.11, 2.87), (-1.89, -1.05, 0.65), (0.42, 5.31, 2.79), (-1.79, 0.43, -1.67), (1.72, 0.3, -2.3), (-0.23, 0.2, -3.49), (1.6, 5.85, -2.7)]
    seam = unit(V(0.14, 1, 0.07))
    waiting = []
    # Only the crown is silted over.
    for cuts, middle, seed, look, veins in (
        (slab, (0.15, -0.26, 0.02), 12, lambda n: SILT if n[1] > 0.8 else WEED, [(seam, -0.14, 0.012, "8aa08c"), (seam, -0.215, 0.018, "263d34"), (seam, -0.228, 0.006, "93a78f")]),
        (apron, (0.16, -0.5, 0.01), 7, WEED, [(seam, -0.555, 0.016, "263d34"), (seam, -0.568, 0.006, "93a78f")]),
    ):
        waiting += hew(m, sheet, *hull(shave(cuts, 3, seed), middle), look, seed, bevel=0.009, worn=22, fine=2, cracks=0.6, grain=0.3, rim=0.75, tone=0.95, veins=veins)
    fit(m, (-0.345, -0.666, -0.287), (0.73, -0.064, 0.301))
    for f in m.faces:
        x, y, z = f[0].T
        above = y - (-0.37 - 0.14 * x - 0.07 * z)
        band = smooth(0.14, 0.05, above) * smooth(-0.05, 0.0, above) * 0.52 + smooth(-0.56, -0.62, y) * 0.5
        f[1][:] = f[1] * (1 - band)[:, None]
    return settle(m, sheet, waiting)


class Felt:
    """The kit's painted moss, as a sheet of its own."""

    def image(self):
        return felt()


RIVER = (("4a4540", "918879", "d8cfbd", "a58f77"), ("52443a", "a58d74", "e6d2b3", "8d7a64"), ("5f4231", "bb8b63", "efcb9f", "94694b"), ("38342a", "7a6f55", "c2b592", "8f7d5b"))
MOSS = ("70913f", "b4ca5c", "30492b")


def cushion(m, seat, middle, facing, reach, high, seed, *, around=44, rows=11):
    """Moss that has crept over a stone. It is thick and lumpy, and rolls under at its edge.

    facing is the way its middle looks and reach how far it creeps, in degrees.
    """
    rng = np.random.default_rng(seed)
    d0 = unit(V(*facing))
    side = unit(np.cross(d0, Z))
    front = np.cross(side, d0)
    a = np.arange(around) * tau / around
    wave = rng.uniform(0, tau, 5)
    edge = reach * (1 + 0.2 * np.sin(2 * a + wave[0]) + 0.14 * np.sin(3 * a + wave[1]) + 0.1 * np.sin(5 * a + wave[2]) + 0.045 * np.sin(9 * a + wave[3]))
    t = np.r_[np.linspace(0.06, 0.8, rows - 5), 0.9, 0.96, 0.995, 1.0, 0.97]
    deep = np.r_[np.sqrt(1 - (t[:-3] ** 3.2)), 0.34, -0.05, -0.32]
    ring = np.outer(np.cos(a), side) + np.outer(np.sin(a), front)
    hubs = unit_rows(rng.normal(size=(90, 3)) + d0 * 1.2)
    grid, ups, lift = [], [], []
    for u, h in zip(t, deep):
        turn = np.radians(edge * u)[:, None]
        d = d0 * np.cos(turn) + ring * np.sin(turn)
        # Each clump is a little pillow of its own.
        near = np.sort(np.linalg.norm(d[:, None] - hubs[None], axis=2), axis=1)
        clump = np.clip(1 - (near[:, 0] / 0.2) ** 2, -0.3, 1) * np.clip((near[:, 1] - near[:, 0]) / 0.09, 0.25, 1)
        base = seat(middle + d)
        up = unit_rows(d + Y * 0.35)
        grid.append(base + up * (high * h * (0.72 + 0.5 * clump) if h > 0 else high * h * np.ones(around))[:, None])
        ups.append(up)
        lift.append(clump * max(h, 0))
    grid, ups, lift = np.array(grid), np.array(ups), np.array(lift)
    tone = lay(ramp(np.clip(np.array(deep)[:, None] * 0.8 + 0.25 * lift, 0, 1), [(0, MOSS[2]), (0.4, blend(MOSS[2], MOSS[0], 0.7)), (0.75, MOSS[0]), (1, blend(MOSS[0], MOSS[1], 0.6))]), MOSS[1], 0.75 * smooth(0.35, 0.95, lift))
    first = len(m.faces)
    hub = seat(middle + d0) + unit(d0 + Y * 0.35) * high
    for j in range(around):
        m.face([hub, grid[0, j], grid[0, (j + 1) % around]], [tone[0].mean(0), tone[0, j], tone[0, (j + 1) % around]], d0)
    skin(m, grid[::-1], tone[::-1])
    # Short shoots along the ridges and the rim.
    for _ in range(around * 7):
        i, j = rng.integers(0, rows - 3), rng.integers(0, around)
        p, up = grid[i, j], unit(ups[i, j] + rng.normal(0, 0.3, 3))
        across = unit(np.cross(up, rng.normal(size=3))) * high * 0.12
        c = blend(MOSS[0], MOSS[1], rng.uniform(0.1, 1))
        m.face([p - across - up * high * 0.1, p + across - up * high * 0.1, p + up * high * rng.uniform(0.16, 0.38)], [tint(c, 0.7), tint(c, 0.7), tint(c, 1.2)], norm=unit(up + d0))
    return {i: 96 + m.faces[i][0][:, [0, 2]] * 250 for i in range(first, len(m.faces))}


def unit_rows(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def bankside():
    """Four stones the river has rounded. Moss has crept over the two largest."""
    m, sheet, waiting, seats = Made(soft=62, ao=0.09, rough=0.84, both=True), Slabs(640), [], []
    for i, (middle, half, seed, fine, veins) in enumerate((
        ((-0.096, -0.058, -0.09), (0.35, 0.24, 0.294), 14, 3, [(unit(V(-0.5, 0.8, 0.3)), -0.1, 0.013, "ddd4c2")]),
        ((0.211, -0.056, 0.023), (0.22, 0.185, 0.214), 23, 3, ()),
        ((-0.249, -0.102, 0.15), (0.141, 0.118, 0.129), 8, 2, [(unit(V(0.6, 0.7, 0.2)), -0.16, 0.009, "f3dcb8"), (unit(V(0.6, 0.7, 0.2)), -0.185, 0.005, "f3dcb8")]),
        ((0.006, -0.111, 0.215), (0.113, 0.097, 0.121), 31, 2, ()),
    )):
        middle, half = np.array(middle), np.array(half)
        stone = snug(*block(half * 2, seed, "round", seed), 5.5, middle - half, middle + half)
        waiting += hew(m, sheet, *stone, RIVER[i], seed, worn=5.5, fine=fine, veins=veins, wash=0.75, flecks=26)
        c0, _, seat = rounded(*stone, 5.5)
        seats.append((seat, c0))
    placed = cushion(m, *seats[0], (0.05, 1, 0.12), 58, 0.04, 3, around=66)
    placed.update(cushion(m, *seats[1], (0.12, 1, 0.12), 50, 0.031, 8, around=50, rows=9))
    m.paint = Beside(sheet, Felt())
    for i, uv in placed.items():
        m.faces[i][2][:] = uv + [m.paint.offset, 0]
    for i, key, q in waiting:
        m.faces[i][2][:] = sheet.uv(key, q)
    return m


# Rope, castings and timber


class Made(Soft):
    """Soft, but ready-shaded rope and coils cast contact shading as well as receive it."""

    def shade(self):
        solid = [f[3] is None or bool(f[5]) for f in self.faces]
        soften(self, self.soft)
        if self.ao:
            at = np.r_[0, np.cumsum([len(f[0]) for f in self.faces])]
            p, n = np.vstack([f[0] for f in self.faces]), np.vstack([f[3] for f in self.faces])
            tri = [(i, i + k, i + k + 1) for i, f, s in zip(at, self.faces, solid) if s for k in range(1, len(f[0]) - 1)]
            dim = ao_factor(p, n / np.linalg.norm(n, axis=1, keepdims=True), np.array(tri), self.ao)
            for i, f in zip(at, self.faces):
                f[1][:] = f[1] * dim[i : i + len(f[0])]
            self.ao = 0
        return self


ROPE = ("c98d4b", "f0c07c", "7d4f28")


def laid(m, path, r, tone=ROPE, *, pitch=8.5, step=0.9, seed=0):
    """Three-strand rope along a path. Each strand rounds down into a dark groove. pitch and step are in radii."""
    base, lit, dark = tone
    p = np.asarray(path, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = max(2, round(d[-1] / (r * step)))
    q = np.column_stack([np.interp(np.linspace(0, d[-1], n + 1), d, p[:, k]) for k in range(3)])
    along = np.gradient(q, axis=0)
    side = np.cross(along[0], Y if abs(unit(along[0])[1]) < 0.9 else X)
    frames = []
    for i in range(n + 1):
        f = unit(along[i])
        side = unit(side - f * (side @ f))
        frames.append((side, np.cross(f, side), d[-1] / (r * pitch) * tau * i / n))
    wear = np.random.default_rng(seed).uniform(0.92, 1.06, (n + 1, 3))

    def corner(i, k, lean):
        """Row i, strand k. lean is -1 or 1 in the grooves and 0 along the crest."""
        u, w, t = frames[i]
        a, b = t + k * tau / 3 + lean * pi / 3, t + k * tau / 3 + lean * 1.5
        c = rgb(dark) if lean else tint(blend(base, lit, 0.62), wear[i, k])
        return q[i] + (u * cos(a) + w * sin(a)) * r * (0.68 if lean else 1), u * cos(b) + w * sin(b), c

    for i in range(n):
        for k in range(3):
            for l0, l1 in ((-1, 0), (0, 1)):
                quad = [corner(i, k, l0), corner(i, k, l1), corner(i + 1, k, l1), corner(i + 1, k, l0)]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    ps, ns, cs = zip(*(quad[z] for z in tri))
                    m.face(ps, cs, sum(ns), norm=ns, smooth="rope")
    for i, sign in ((0, -1), (n, 1)):
        m.face([corner(i, k, l)[0] for k in range(3) for l in (0, 1)], tint(lit, 0.9), along[i] * sign)


def whip(m, at, d, r, tone, turns=4, wide=0.007):
    """Twine wound tight round a rope's end."""
    d = unit(d)
    rows = []
    for i in range(turns):
        rows += [(r * 0.98, i * wide), (r * 1.14, (i + 0.5) * wide)]
    rows.append((r * 0.98, turns * wide))
    part = Mesh()
    part.lathe(V(0, 0, 0), [(q, y - turns * wide / 2, tint(tone, 0.72 if i % 2 == 0 else 1.1)) for i, (q, y) in enumerate(rows)], 9, tone, axis=d)
    return m.put(part, V(*at))


IRON = ("51485c", "9189a0", "2c2535")
BRONZE = ("bd7a3c", "f2bf78", "6b3c1e")
RUST = "85503a"


def cast(tone, lo, hi, *, worn=(), rust=0.0, seed=0, lit=0.5):
    """Paint for a casting: deep at the foot, rubbed pale on its shoulders and wherever a rope has run."""
    base, pale, dark = tone

    def colour(a, s, p, n):
        y = p[..., 1]
        c = ramp((y - lo) / (hi - lo), [(0, dark), (0.4, base), (1, base)])
        c = lay(c, pale, lit * smooth(0.3, 1, n[..., 1]) + 0.16 * smooth(0.1, 1, np.cos(a - 0.5)))
        c = lay(c, dark, 0.7 * smooth(-0.1, -0.8, n[..., 1]))
        if rust:
            c = lay(c, RUST, rust * smooth(-0.1, 0.7, mottle(p, 17, seed)) * smooth(lo + 0.55 * (hi - lo), lo, y))
        for at, wide, bright in worn:
            c = lay(c, bright, 0.85 * smooth(1.0, 0.35, np.abs(y - at) / wide + 0.16 * mottle(p * V(1, 5, 1), 9, seed + 2)))
        return c * (1 + 0.06 * mottle(p, 26, seed))[..., None]

    return colour


def nut(m, at, r, tone, *, axis=Y, turn=0.0, bolt=IRON):
    """A hexagon nut on a washer, with the bolt standing through it."""
    base, lit, dark = tone
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r * 1.44, 0, bolt[2]), (r * 1.34, r * 0.2, bolt[1])], 10, bolt[0], caps=(False, True))
    part.lathe(V(0, 0, 0), [(r, r * 0.2, dark), (r, r * 0.86, base), (r * 0.84, r * 1.02, lit)], 6, base, phase=turn, caps=(False, True))
    part.lathe(V(0, 0, 0), [(r * 0.5, r, bolt[0]), (r * 0.34, r * 1.36, bolt[1])], 6, bolt[0], caps=(False, True))
    axis = unit(axis)
    side = unit(np.cross(axis, Z if abs(axis[2]) < 0.9 else X))
    return m.put(part, V(*at), np.column_stack((side, axis, np.cross(side, axis))))


def squared(power):
    """Turn the rings into rounded squares."""
    return lambda a, r, y: (r * (np.abs(np.sin(a)) ** power + np.abs(np.cos(a)) ** power) ** (-1 / power), y)


def quay_bollard(roped=False):
    """A cast post on a square foot, with a bronze head and a neck polished by hawsers."""
    m = Made(soft=50, ao=0.07, rough=0.62)
    plate = Turned([(0.0, 0.0), (0.186, 0.0), (0.1915, 0.007), (0.1915, 0.02), (0.185, 0.0275), (0.12, 0.0285)], squared(4.5))
    plate.draw(m, 28, cast(IRON, -0.02, 0.05, rust=0.75, seed=3, lit=0.34))
    # Rope hides the neck, so it needs fewer rings there.
    neck = [(0.0985, 0.35), (0.1, 0.42), (0.156, 0.482)] if roped else [(0.098, 0.355), (0.0965, 0.402), (0.105, 0.436), (0.126, 0.461), (0.156, 0.482)]
    body = Turned([(0.166, 0.026), (0.156, 0.041), (0.147, 0.066), (0.139, 0.096), (0.1435, 0.101), (0.1435, 0.111), (0.1345, 0.116), (0.122, 0.19), (0.1075, 0.285), *neck])
    body.draw(m, 24, cast(IRON, 0.02, 0.4, worn=[(0.385, 0.062, "c2bac6")], rust=0.6, seed=1))
    head = Turned([(0.15, 0.474), (0.171, 0.485), (0.1855, 0.502), (0.1925, 0.5215), (0.1925, 0.533), (0.187, 0.542), (0.176, 0.5685), (0.1575, 0.598), (0.1325, 0.622), (0.108, 0.6365), (0.1035, 0.6455), (0.0955, 0.648), (0.089, 0.6435), (0.05, 0.6525), (0.0, 0.656)])
    head.draw(m, 28, bronzed(cast(("a9682f", "efb76f", "58301a"), 0.47, 0.6, worn=[(0.531, 0.0095, "ffdf9f"), (0.6475, 0.0035, "ffdf9f")], seed=5, lit=0.3), 0.6415))
    for sx in (-1, 1):
        for sz in (-1, 1):
            nut(m, (sx * 0.143, 0.0275, sz * 0.143), 0.0245, BRONZE, turn=0.4 * sx + sz)
    # A brushed highlight round the shoulder of the head.
    for a, b, h, w, c in ((-1.0, 0.1, 0.579, 0.017, "cf8c4c"), (-0.8, -0.15, 0.583, 0.009, "f0c283"), (0.3, 0.62, 0.576, 0.008, "cf8c4c"), (2.2, 3.0, 0.576, 0.01, "bd7a3e"), (3.6, 4.3, 0.585, 0.009, "bd7a3e")):
        head.stroke(m, [(a, head.height(h - 0.006)), ((a + b) / 2, head.height(h + 0.004)), (b, head.height(h - 0.005))], w, c, 0.0011, steps=3)
    rng = Random(4)
    for i in range(0 if roped else 7):
        # Rope has scratched the neck.
        a, y = i * tau / 7 + rng.uniform(-0.3, 0.3), rng.uniform(0.35, 0.415)
        body.stroke(m, [(a, body.height(y)), (a + rng.uniform(0.3, 0.8), body.height(y + rng.uniform(-0.004, 0.004)))], 0.0036, "e4dee6", 0.0012, steps=3)
    if not roped:
        anchor(m, body, 0.226, 0.05)
        return m
    t = np.linspace(-0.12, 2.12, 50)
    r = 0.1265 + 0.0015 * np.sin(5 * t) - 0.02 * smooth(0.06, -0.12, t)
    loop = np.column_stack((r * np.sin(t * tau + pi), 0.337 + 0.0585 * np.clip(t - 0.3, 0, 1.5) - 0.02 * smooth(1.8, 2.12, t), r * np.cos(t * tau + pi)))
    tail = catmull([loop[-1], (0.135, 0.36, -0.115), (0.128, 0.24, -0.172), (0.105, 0.115, -0.208), (0.075, 0.046, -0.268), (0.056, 0.0355, -0.34), (0.062, 0.0355, -0.42), (0.083, 0.0355, -0.487)], 4)
    laid(m, [*loop[:-1], *tail], 0.0305, step=1.05, seed=2)
    whip(m, tail[-3], tail[-1] - tail[-3], 0.0305, "2f7a70", 3)
    return m


def bronzed(paint, y):
    """Green verdigris gathers in the groove under a bronze lip."""

    def colour(a, s, p, n):
        return lay(paint(a, s, p, n), "5f9482", 0.55 * smooth(0.013, 0.004, np.abs(p[..., 1] - y)) * smooth(-0.5, 0.4, mottle(p, 21, 8)))

    return colour


def stonework(m, sheet, form, n, mineral, seed, *, crown=0.0, grain=0.26, cracks=2, tone=1.0, edges=()):
    """Skin a turned stone in strokes that meet at the back. The top, inside a radius of `crown`, is painted flat.

    edges are the (height, width) of corners that have worn pale. Returns the faces that wait for
    their pixels.
    """
    length = np.linalg.norm(np.diff(form.p, axis=0), axis=1).sum()
    s = form.s
    cut = len(s) - 1 if not crown else int(np.flatnonzero((form.p[:, 0] <= crown + 1e-9) & (form.p[:, 1] > np.mean(form.p[:, 1])))[0])
    first = 1 if form.p[0, 0] == 0 else 0
    wide = tau * form.p[:, 0].max()
    down = lambda q: (s[cut] - q) * length
    tall = down(s[first])
    side = sheet.add([(0, 0), (wide, 0), (wide, tall), (0, tall)], mineral, seed, grain=grain, rim=0, wrap=wide, lips=[(down(form.height(y)), w) for y, w in edges], cracks=cracks)
    top = sheet.add([(crown * sin(a), crown * cos(a)) for a in np.arange(16) * tau / 16], mineral, seed + 1, grain=grain, cracks=0, rim=0.3) if crown else None
    A, S = np.meshgrid(np.arange(n + 1) * tau / n, s)
    P, N = form.point(A, S), form.normal(A, S)
    low, high = form.p[:, 1].min(), form.p[:, 1].max()
    waiting = []
    for i in range(len(s) - 1):
        for j in range(n):
            ids = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for tri in ((0, 1, 2), (0, 2, 3)):
                q = [ids[k] for k in tri]
                p = np.array([P[k] for k in q])
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 2.4e-11:
                    continue
                shade = [tint("ffffff", tone * (0.74 + 0.2 * smooth(low, high, P[k][1]) + 0.08 * N[k][1])) for k in q]
                m.face(p, shade)
                if i < first:
                    m.faces[-1][1][:] = rgb(mineral[0])
                    continue
                key = top if i >= cut else side
                waiting.append((len(m.faces) - 1, key, p[:, [0, 2]] if key == top else np.array([(k[1] * wide / n, down(s[k[0]])) for k in q])))
    return waiting


FREESTONE = ("6b5650", "b29c88", "f0dfc6", "c3a081")
OLDSTONE = ("5a4d4a", "9d8a7a", "dfcfb8", "8c8a70")
OAKEN = ("a45c35", "cf8a55", "6b3823")
TEALS = ("1f6a63", "4fa596", "0f3f41")


def dressed():
    """A turned post with a moulded foot, a necking ring and a domed cap."""
    m, sheet = Made(soft=46, ao=0.09, rough=0.86), Slabs(512)
    form = Turned([(0.0, 0.0), (0.178, 0.0), (0.185, 0.008), (0.185, 0.05), (0.178, 0.061), (0.161, 0.07), (0.149, 0.09), (0.1435, 0.125), (0.1405, 0.24), (0.1375, 0.4), (0.134, 0.56), (0.1325, 0.65), (0.135, 0.665), (0.1465, 0.671), (0.151, 0.683), (0.1465, 0.695), (0.1365, 0.701), (0.137, 0.711), (0.151, 0.718), (0.1585, 0.733), (0.1585, 0.755), (0.153, 0.785), (0.138, 0.818), (0.113, 0.846), (0.08, 0.866), (0.042, 0.877), (0.0, 0.88)])
    waiting = stonework(m, sheet, form, 34, FREESTONE, 6, crown=0.113, edges=[(0.054, 0.017), (0.683, 0.013), (0.742, 0.02)], cracks=5, grain=0.23)
    for k in (-1, 1):
        eye(m, form, k)
    return settle(m, sheet, waiting)


def eye(m, form, k, x=0.134):
    """A forged eye and ring for a chain. The ring is held out by its pull."""
    at = V(k * x, 0.601, 0)
    m.lathe(at - X * k * 0.012, [(0.043, 0, IRON[2]), (0.043, 0.014, IRON[0]), (0.037, 0.0195, IRON[1]), (0.02, 0.022, IRON[0])], 14, IRON[0], axis=X * k, caps=(False, True))
    for z in (-0.031, 0.031):
        m.lathe(at + V(k * 0.006, 0, z * 0.95), [(0.0075, 0, BRONZE[0]), (0.005, 0.0045, BRONZE[1])], 6, BRONZE[0], axis=X * k, caps=(False, True))
    m.pipe([at + V(k * (0.012 + 0.024 - 0.024 * cos(q)), 0, 0.022 * sin(q)) for q in np.linspace(0, tau, 10)[:-1]], 0.0088, IRON[0], 6, closed=True)
    q = np.arange(18) * tau / 18
    ring = [V(k * (0.2075 + 0.056 * cos(a)), 0.601 + 0.072 * sin(a), 0) for a in q]
    # Rubbed bright where the chain hangs.
    m.pipe(ring, 0.0115, [blend(IRON[0], "aaa2b2", 0.75 * float(smooth(0.6, 1, cos(a)))) for a in q], 7, closed=True)


def squarish(w, d, low, high, seed, *, batter=0.0, corner=1.3, peak=None):
    """Cuts for a square block with worn corners. batter leans the walls in. peak is where the slopes of a cap begin."""
    rng = Random(seed)
    tall = (high - low) / 2
    cuts = [V(0, -1, 0) / tall, V(0, 1, 0) / (tall * (0.94 if peak else 1))]
    for i in range(4):
        d0 = rot(90 * i) @ X * (d if i % 2 else w)
        wall, edge = unit(d0) + Y * batter, rot(90 * i + 45) @ X + Y * batter * 0.7
        cuts += [wall / (wall @ d0), edge / (corner * (w + d) / 2)]
        if peak:
            slope = unit(d0) * (high - peak) + Y * np.linalg.norm(d0)
            cuts.append(slope / (slope @ Y * tall))
    # Nothing old is quite true.
    cuts = [c * rng.uniform(0.985, 1.015) + V(*(rng.gauss(0, 0.012) for _ in range(3))) * np.linalg.norm(c) * (abs(c[1]) < 0.9 * np.linalg.norm(c)) for c in cuts]
    return cuts, V(0, (low + high) / 2, 0)


def weathered():
    """A square post worn round at its corners, under a low pointed cap."""
    m, sheet, waiting = Made(soft=46, ao=0.09, rough=0.9), Slabs(512), []
    for seed, size, shape, grain in (
        (3, (0.18, 0.18, 0, 0.064), dict(corner=1.33), 0.5),
        (8, (0.147, 0.147, 0.055, 0.712), dict(corner=1.27, batter=0.018), 0.42),
        (5, (0.156, 0.15, 0.702, 0.842), dict(corner=1.3, batter=0.03, peak=0.735), 0.5),
    ):
        cuts, mid = squarish(*size, seed, **shape)
        waiting += hew(m, sheet, *hull(cuts, mid), OLDSTONE, seed, bevel=0.009, worn=24, fine=2, grain=grain, cracks=0.8, rim=1.1)
    for k in (-1, 1):
        eye(m, None, k, 0.142)
    return settle(m, sheet, waiting)


def cannon():
    """An old gun set muzzle up in the paving, with a shot wedged in its mouth."""
    m = Made(soft=48, ao=0.08, rough=0.62)
    barrel = Turned([(0.0, 0.0), (0.15, 0.0), (0.149, 0.09), (0.1545, 0.095), (0.1545, 0.112), (0.147, 0.118), (0.139, 0.26), (0.1445, 0.265), (0.1465, 0.277), (0.1445, 0.289), (0.1355, 0.295), (0.126, 0.46), (0.131, 0.465), (0.1325, 0.4745), (0.131, 0.484), (0.121, 0.49), (0.109, 0.655), (0.106, 0.7)])
    barrel.draw(m, 30, cast(IRON, -0.05, 0.62, worn=[(0.655, 0.05, "a59caa")], rust=0.55, seed=2))
    muzzle = Turned([(0.104, 0.694), (0.116, 0.699), (0.119, 0.708), (0.116, 0.717), (0.107, 0.722), (0.109, 0.74), (0.121, 0.763), (0.135, 0.781), (0.1405, 0.796), (0.1385, 0.811), (0.128, 0.821), (0.094, 0.8245), (0.0805, 0.822), (0.0795, 0.819), (0.073, 0.80), (0.0, 0.79)])

    def mouth(a, s, p, n):
        c = bronzed(cast(BRONZE, 0.66, 0.78, worn=[(0.8, 0.014, "ffd899")], seed=5), 0.724)(a, s, p, n)
        return lay(c, "33252d", 0.95 * (np.hypot(p[..., 0], p[..., 2]) < 0.0803))

    muzzle.draw(m, 30, mouth)
    shot = Turned([(0.0688 * sin(q), 0.8512 - 0.0688 * cos(q)) for q in np.linspace(1.1, pi, 9)])
    shot.draw(m, 24, cast(IRON, 0.8, 0.88, rust=0.5, seed=9, lit=0.7))
    for k in (-1, 1):
        # Trunnions, which once rode in the carriage.
        m.lathe(V(k * 0.09, 0.62, 0), [(0.052, 0, BRONZE[2]), (0.052, 0.03, BRONZE[0]), (0.041, 0.034, BRONZE[2]), (0.041, 0.063, BRONZE[0]), (0.035, 0.07, BRONZE[1])], 16, BRONZE[0], axis=X * k, caps=(False, True))
    rng = Random(8)
    for i in range(16):
        a, y = rng.uniform(0, tau), rng.uniform(0.13, 0.6)
        barrel.stroke(m, [(a, barrel.height(y, 0.2)), (a + rng.uniform(-0.05, 0.05), barrel.height(y - rng.uniform(0.03, 0.07), 0.2))], rng.uniform(0.004, 0.008), blend(IRON[0], IRON[1] if i % 3 else RUST, 0.45), 0.001, steps=3)
    anchor(m, barrel, 0.385, 0.045)
    return m


def grained(m, form, n, tone, *, lo=0.0, hi=1.0, strips=7, around=False, seed=0):
    """Skin a turned form in the building sheet's grain, running up it in staves or round it in felloes."""
    s = np.unique(np.r_[lo, form.s[(form.s > lo + 1e-6) & (form.s < hi - 1e-6)], hi])
    A, S = np.meshgrid(np.arange(n + 1) * tau / n, s)
    P, N = form.point(A, S), form.normal(A, S)
    tones = tone(A, S, P, N)
    rng = Random(seed)
    slide = [rng.uniform(4, 60) for _ in range(strips)]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]
    arc = tau * form.p[:, 0].max() / strips

    def pixel(i, j, k):
        over = (j - k * n / strips) * strips / n
        if around:
            return slide[k] + over * min(185, arc * 240), 164 + run[i] / run[-1] * min(39, run[-1] * 240)
        return slide[k] + run[i] * min(240, 185 / run[-1]), 164 + 39 * over

    for i in range(len(s) - 1):
        for j in range(n):
            k = j * strips // n
            shade = 1 + 0.07 * sin(5 * k + seed) * around
            for tri in (((i, j), (i, j + 1), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i + 1, j))):
                p = [P[q] for q in tri]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 2.4e-11:
                    m.face(p, [tones[q] * shade for q in tri], uv=[pixel(*q, k) for q in tri])


def timber_bollard():
    """A round oak post with a riveted band, shrunk into a stone socket."""
    m, sheet = Made(soft=46, ao=0.08, rough=0.78), Slabs(256)
    socket = Turned([(0.0, 0.0), (0.178, 0.0), (0.185, 0.008), (0.185, 0.044), (0.177, 0.056), (0.15, 0.06), (0.13, 0.055)])
    waiting = stonework(m, sheet, socket, 30, FREESTONE, 4, edges=[(0.048, 0.012)], cracks=1, grain=0.2)
    form = Turned([(0.1475, 0.045), (0.1465, 0.2), (0.1445, 0.34), (0.1385, 0.375), (0.137, 0.4), (0.1385, 0.425), (0.144, 0.455), (0.1435, 0.625), (0.1375, 0.642), (0.122, 0.66), (0.121, 0.661), (0.093, 0.6745), (0.056, 0.685), (0.0, 0.69)])

    def bark(a, s, p, n):
        y = p[..., 1]
        c = ramp(y, [(0.05, OAKEN[2]), (0.16, OAKEN[0]), (0.5, OAKEN[0]), (0.64, blend(OAKEN[0], OAKEN[1], 0.6))])
        c = lay(c, OAKEN[1], 0.8 * smooth(0.045, 0.012, np.abs(y - 0.4)) + 0.35 * smooth(0.4, 0.9, n[..., 1]))
        return c * (1 + 0.06 * mottle(p * V(1, 0.3, 1), 24, 2))[..., None]

    shoulder = form.height(0.66)
    grained(m, form, 28, bark, hi=shoulder)
    # End grain: growth rings round an off-centre heart.
    def rings(a, s, p, n):
        k = np.hypot(p[..., 0] - 0.012, p[..., 2] + 0.008)
        return ramp(0.5 + 0.5 * np.sin(k * 330), [(0, "c98a56"), (1, "e3ab74")]) * (1 - 0.18 * smooth(0.09, 0.125, k))[..., None]

    form.draw(m, 28, rings, lo=shoulder)
    for r in (0.028, 0.055, 0.08, 0.102):
        a, wob = np.arange(29) * tau / 28, r * 0.05
        ring = lambda k: form.point(a, np.interp(-(r + wob * np.sin(3 * a + r * 60) + k), -form.p[:, 0], form.s), 0.0006)
        skin(m, [ring(0.0022), ring(-0.0022)], "c08350", wrap=False)
    rng = Random(3)
    for i in range(6):
        # Drying checks run out across the top, and the longest carry on down the side.
        a = i * tau / 6 + rng.uniform(-0.3, 0.3)
        form.stroke(m, [(a, form.height(0.6855)), (a + 0.05, form.height(0.676)), (a - 0.03, form.height(0.663))], 0.0052, "6e4128", 0.0008, steps=2)
        if i % 2 == 0:
            form.stroke(m, [(a - 0.03, form.height(0.655)), (a, form.height(0.64)), (a + 0.02, form.height(0.627))], 0.006, "5d3320", 0.0008, steps=2)
        form.stroke(m, [(a + 0.4, form.height(0.33)), (a + 0.41, form.height(0.24)), (a + 0.38, form.height(rng.uniform(0.09, 0.15)))], 0.0066, "6b3a24", 0.0009, steps=3)
    hoop(m, form, 0.565, 0.624, TEALS, rivets=8)
    hoop(m, form, 0.474, 0.506, IRON)
    hoop(m, form, 0.062, 0.1, IRON, rivets=6)
    return stone_and_timber(m, sheet, waiting)


def stone_and_timber(m, sheet, waiting):
    """Lay the painted stones beside the building sheet, so both share one material."""
    return with_timber(m, sheet, {i: sheet.uv(key, q) for i, key, q in waiting})


def with_timber(m, sheet, placed):
    """Join a sheet to the building sheet. placed holds pixels for the faces that use the first one."""
    rest = Mesh()
    rest.faces = [f for i, f in enumerate(m.faces) if i not in placed]
    m.paint = Beside(sheet, TownSheet())
    m.paint.shift(plain(rest))
    for i, uv in placed.items():
        m.faces[i][2][:] = uv
    return m


def hoop(m, form, y0, y1, tone, *, rivets=0, n=28, thick=0.005, size=0.0088):
    """An iron band around a post, a little rounded at its edges."""
    r0, r1 = (np.interp(form.height(y), form.s, form.p[:, 0]) for y in (y0, y1))
    e = min(0.004, (y1 - y0) * 0.2)
    band = Turned([(r0 - 0.002, y0), (r0 + thick * 0.8, y0 + e * 0.3), (r0 + thick, y0 + e), (r1 + thick, y1 - e), (r1 + thick * 0.8, y1 - e * 0.3), (r1 - 0.002, y1)])
    base, lit, dark = tone

    def colour(a, s, p, q):
        c = ramp(p[..., 1], [(y0, dark), (y0 + e, base), (y1 - e * 2, base), (y1 - e * 0.5, lit)])
        c = lay(c, lit, 0.2 * smooth(0.2, 1, np.cos(a - 0.5)))
        return c * (1 + 0.07 * mottle(p, 30, 3))[..., None]

    band.draw(m, n, colour)
    for i in range(rivets):
        a = (i + 0.5) * tau / rivets
        p = V((r0 + r1) / 2 * sin(a), (y0 + y1) / 2, (r0 + r1) / 2 * cos(a)) + bearing(a) * thick * 0.9
        m.lathe(p, [(size, 0, BRONZE[0]), (size * 0.75, size * 0.45, BRONZE[1]), (0, size * 0.62, BRONZE[1])], 8, BRONZE[0], axis=bearing(a), caps=False)


def anchor(m, form, y, size, tone=IRON):
    """A founder's mark, cast proud of the body."""
    at = lambda x, h: (x / np.interp(form.height(y), form.s, form.p[:, 0]) * size, form.height(y + h * size))
    ring = [at(0.2 * sin(q), 0.98 + 0.2 * cos(q)) for q in np.linspace(0, tau, 9)]
    arms = [at(0.86 * sin(q), -0.34 - 0.72 * cos(q) + 0.18) for q in np.linspace(-1.25, 1.25, 7)]
    lines = [(ring, 0.11), ([at(0, 0.78), at(0, 0.1), at(0, -0.86)], 0.2), ([at(-0.52, 0.5), at(0, 0.5), at(0.52, 0.5)], 0.17), (arms, 0.18)]
    flukes = [[at(k * 0.86, 0.06), at(k * 0.98, -0.42), at(k * 0.5, -0.24)] for k in (-1, 1)]
    for drop, lift, c in ((0.07, 0.0012, tone[2]), (0, 0.0022, blend(tone[0], tone[1], 0.8))):
        low = lambda q: [(a, s - drop * size / 0.5) for a, s in q]
        for path, wide in lines:
            form.stroke(m, low(path), wide * size, c, lift, steps=1, taper=1)
        for f in flukes:
            q = np.array(low(f))
            p, n = form.point(q[:, 0], q[:, 1], lift + 0.0002), form.normal(q[:, 0], q[:, 1])
            m.face(p, c, n[0], norm=n)


def veneer(m, grid, tones, *, seed=0, density=240, wrap=False):
    """Skin rows of points in timber. The grain runs from row to row."""
    grid = np.asarray(grid, float)
    if wrap:
        grid = np.concatenate((grid, grid[:, :1]), axis=1)
    a, b = grid.shape[:2]
    tones = np.broadcast_to(rgb(tones) if isinstance(tones, str) else tones, (a, b - wrap, 3))
    tones = np.concatenate((tones, tones[:, :1]), axis=1) if wrap else tones
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(grid, axis=0), axis=2).mean(1))]
    over = np.r_[0, np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2).mean(0))]
    rng = Random(seed)
    long, high = min(244, run[-1] * density), min(39, over[-1] * density)
    u = rng.uniform(4, 249 - long) + run / run[-1] * long
    v = rng.uniform(163.5, 203 - high) + over / over[-1] * high
    for i in range(a - 1):
        for j in range(b - 1):
            for tri in (((i, j), (i, j + 1), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i + 1, j))):
                p = [grid[q] for q in tri]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 2.4e-11:
                    m.face(p, [tones[q] for q in tri], uv=[(u[q[0]], v[q[1]]) for q in tri])
    return m


SLATE = ("4b5763", "95a3ae", "2a323b")
PALE = ("6d6660", "b5ac9b", "f1e9d6", "bda78b")
HONEY = ("b8763e", "e6b074", "7a4724")
WALNUT = ("96542f", "cf8f5d", "5e321e")


def capstan():
    """A whelped oak drum turning on a ring of cut stone. The pawls drop into an iron ratchet."""
    m, sheet, waiting = Made(soft=46, ao=0.13, rough=0.78), Slabs(512), []
    rng = Random(12)
    n = 9
    for i in range(n):
        # Each stone has two outer faces, so the ring runs round smoothly.
        half = pi / n - 0.006
        high = 0.22 + rng.uniform(-0.007, 0.004)
        c = V(0, high / 2, 0.6)
        cuts = [V(0, -1, 0) / (high / 2), V(rng.uniform(-0.02, 0.02), 1, 0.03) / (high / 2), V(0, 0.12, 1.0) / 0.147, V(0, 0, -1) / 0.17]
        for k in (-1, 1):
            side = V(k * cos(half), 0, -sin(half))
            cuts += [side / (side @ (V(0, 0, 0) - c)), V(k * sin(half * 0.62), 0.1, cos(half * 0.62)) / (0.746 - 0.6 * cos(half * 0.62) + 0.004)]
        stone = Mesh()
        part = hew(stone, sheet, *hull(shave(cuts, 1, i, 0.05), c), PALE, 20 + i, bevel=0.012, grain=0.5, cracks=0.5, tone=rng.uniform(0.93, 1.04))
        first = len(m.faces)
        m.put(stone, R=rot(i * 360 / n + 9))
        waiting += [(first + j, key, q) for j, key, q in part]
    m.lathe(V(0, 0, 0), [(0.75, 0.0), (0.5, 0.004)], 24, PALE[0], caps=(True, False))
    m.lathe(V(0, 0, 0), [(0.47, 0.212), (0, 0.212)], 16, "4a4244", caps=False)
    ratchet(m, 0.45, 0.592, 0.216, 18)

    form = Turned([(0.3, 0.262), (0.446, 0.262), (0.456, 0.27), (0.456, 0.325), (0.446, 0.335), (0.3, 0.338)])
    wood = lambda tone, seed: lambda a, s, p, q: lay(ramp(q[..., 1], [(-1, tone[2]), (0, tone[0]), (1, tone[1])]), tone[2], 0.3 * smooth(0.1, -0.6, mottle(p, 9, seed)))
    grained(m, form, 30, wood(HONEY, 1), strips=5, around=True)
    Turned([(0.262, 0.3), (0.262, 0.95)]).draw(m, 20, HONEY[2])
    for i in range(8):
        whelp(m, i * tau / 8 + 0.2, i)
        for y, r in ((0.45, 0.35), (0.79, 0.332)):
            # Chocks hold the whelps apart.
            a = (i + 0.5) * tau / 8 + 0.2
            at = bearing(a) * r + Y * y
            rows = [[(-0.085, -0.06), (-0.085, 0.0), (0.085, 0.0), (0.085, -0.06)][k] for k in range(4)]
            R = np.column_stack((bearing(a + pi / 2), Y, bearing(a)))
            face = lambda h, d: [at + R @ V(x * (1 + 0.1 * (h == 0)), h, z - d) for x, z in rows]
            grid = [face(-0.036, 0.022), face(-0.026, 0), face(0.026, 0), face(0.036, 0.022)]
            veneer(m, np.swapaxes(grid, 0, 1)[::-1], tint(HONEY[0], 0.9 + 0.1 * (i % 2)), seed=i)
    for y0, y1, r0, r1 in ((0.352, 0.402, 0.433, 0.412), (0.842, 0.894, 0.385, 0.412)):
        hoop(m, Turned([(r0, y0), (r1, y1)]), y0, y1, SLATE, rivets=8, n=32, thick=0.014, size=0.014)

    head = Turned([(0.36, 0.9), (0.452, 0.904), (0.462, 0.914), (0.462, 0.95), (0.47, 0.958), (0.491, 0.962), (0.5, 0.974), (0.5, 1.136), (0.489, 1.15), (0.455, 1.153)])
    split = head.height(0.952)
    grained(m, head, 36, wood(HONEY, 2), hi=split, strips=6, around=True)
    grained(m, head, 40, wood(HONEY, 3), lo=split, strips=8, around=True, seed=4)
    lid(m, 0.458, 1.1535, HONEY)
    hoop(m, head, 0.984, 1.01, SLATE, n=40, thick=0.007)
    boss = Turned(fillet([(0.15, 1.15), (0.15, 1.162), (0.128, 1.17), (0.074, 1.171), (0.066, 1.196), (0.046, 1.208), (0.0, 1.211)], [0, 0.005, 0.006, 0.01, 0.01, 0.01, 0], 2))
    boss.draw(m, 22, cast(SLATE, 1.1, 1.2, seed=3, lit=0.7))
    for i in range(6):
        a = i * tau / 6
        m.lathe(V(0.112 * sin(a), 1.169, 0.112 * cos(a)), [(0.013, 0, BRONZE[0]), (0.01, 0.006, BRONZE[1]), (0, 0.008, BRONZE[1])], 8, BRONZE[0], caps=False)
    for i in range(8):
        a = i * tau / 8 + BAR
        socket(m, a, 0.5, 1.07)
        if i % 2 == 0:
            handspike(m, a, 1.07, i)
    for i in range(4):
        pawl(m, i * tau / 4 + 0.62)
    return stone_and_timber(m, sheet, waiting)


BAR = 1.271  # Bearing of the first handspike.


def whelp(m, a, seed):
    """A rib of the barrel, waisted so a hawser rides to the middle."""
    y = np.array([0.336, 0.39, 0.47, 0.56, 0.65, 0.74, 0.82, 0.904])
    r = np.array([0.43, 0.408, 0.369, 0.341, 0.332, 0.342, 0.366, 0.403])
    w = np.array([0.098, 0.094, 0.087, 0.081, 0.079, 0.081, 0.085, 0.09])
    out, side = bearing(a), bearing(a + pi / 2)
    grid, tones = [], []
    for h, q, k in zip(y, r, w):
        row = [(-k, 0.25), (-k, q - 0.022), (-k * 0.86, q - 0.004), (0, q + 0.004), (k * 0.86, q - 0.004), (k, q - 0.022), (k, 0.25)]
        grid.append([side * x + out * z + Y * h for x, z in row])
        worn = float(smooth(0.2, 0.05, abs(h - 0.65)))
        c = blend(HONEY[0], HONEY[1], 0.55 * worn)
        tones.append([HONEY[2], blend(c, HONEY[2], 0.35), blend(c, HONEY[1], 0.55), c, blend(c, HONEY[1], 0.55), blend(c, HONEY[2], 0.35), HONEY[2]])
    shade = 0.94 + 0.12 * ((seed * 5) % 8) / 8
    veneer(m, grid, np.array([[tint(c, shade) for c in row] for row in tones]), seed=seed)


def ratchet(m, r0, r1, y, teeth):
    """An iron ring of sloping teeth."""
    base, lit, dark = SLATE
    lo, hi = y + 0.016, y + 0.05
    for i in range(teeth):
        a, b = i * tau / teeth, (i + 1) * tau / teeth
        p = lambda r, q, h: V(r * sin(q), h, r * cos(q))
        mid = (a + b) / 2
        for q0, q1, h0, h1 in ((a, mid, lo, (lo + hi) / 2), (mid, b, (lo + hi) / 2, hi)):
            m.face([p(r0, q0, h0), p(r1, q0, h0), p(r1, q1, h1), p(r0, q1, h1)], [base, base, lit if h1 == hi else base, lit if h1 == hi else base], Y)
            for r, s in ((r1, 1), (r0, -1)):
                m.face([p(r, q0, y), p(r, q1, y), p(r, q1, h1), p(r, q0, h0)], [dark, dark, base, base], bearing(q0) * s)
        m.face([p(r0, b, lo), p(r1, b, lo), p(r1, b, hi), p(r0, b, hi)], [dark, dark, base, base], bearing(b + pi / 2))


def pawl(m, a):
    """An iron finger hinged on the drum. Its nose rests in the ratchet."""
    base, lit, dark = SLATE
    out, side = bearing(a), bearing(a + pi / 2)
    hub = out * 0.482 + Y * 0.302
    m.lathe(hub - out * 0.034, [(0.034, 0, dark), (0.034, 0.05, base), (0.027, 0.058, lit)], 12, base, axis=out, caps=(False, True))
    m.lathe(hub + out * 0.022, [(0.013, 0, BRONZE[0]), (0.009, 0.008, BRONZE[1])], 8, BRONZE[0], axis=out, caps=(False, True))
    rows = []
    for t, wide, tall, drop in ((0.0, 0.017, 0.022, 0.0), (0.07, 0.016, 0.02, -0.012), (0.135, 0.018, 0.014, -0.034), (0.158, 0.018, 0.005, -0.042)):
        c = hub + out * (0.006 + 0.1 * t) + side * t + Y * drop
        e = 0.35
        rows.append([c + out * wide * x + Y * tall * h for x, h in ((-1, -1 + e), (-1 + e, -1), (1 - e, -1), (1, -1 + e), (1, 1 - e), (1 - e, 1), (-1 + e, 1), (-1, 1 - e))])
    tones = np.array([[tint(base, 0.8 + 0.4 * (j in (5, 6)) + 0.1 * (i == 3)) for j in range(8)] for i in range(4)])
    skin(m, rows, tones)
    m.face(rows[-1], lit, side)


def socket(m, a, r, y, half=0.05):
    """A square hole in the drumhead, lined with iron."""
    base, lit, dark = SLATE
    out, side = bearing(a), bearing(a + pi / 2)
    ring = lambda k, d: [out * (r * cos(k / r) + d) + side * x + Y * (y + h) for x, h in ((-k, -k), (k, -k), (k, k), (-k, k))]
    rows = [ring(half * 1.4, -0.004), ring(half * 1.32, 0.01), ring(half * 1.06, 0.01), ring(half, 0.0025)]
    skin(m, rows, np.array([[c] * 4 for c in (rgb(dark), rgb(base), rgb(lit), rgb("231817"))]))
    m.face(rows[-1], ["34221d", "34221d", "231817", "231817"], out)


def handspike(m, a, y, seed):
    """An ash bar, square where it enters the drum, then round and tapered. Hands have polished its end."""
    out, side = bearing(a), bearing(a + pi / 2)
    q = np.arange(12) * tau / 12 + pi / 12
    rows, tones = [], []
    for r, wide, square in ((0.46, 0.046, 1), (0.545, 0.046, 1), (0.585, 0.047, 0.5), (0.66, 0.047, 0), (0.9, 0.0445, 0), (1.14, 0.0405, 0), (1.32, 0.0375, 0), (1.42, 0.0375, 0), (1.462, 0.04, 0), (1.49, 0.034, 0), (1.5, 0.02, 0)):
        k = wide * (1 - square + square / np.maximum(np.abs(np.cos(q)), np.abs(np.sin(q))))
        rows.append(out * r + Y * y + np.outer(np.cos(q) * k, side) + np.outer(np.sin(q) * k, Y))
        c = blend(WALNUT[0], WALNUT[1], 0.15 + 0.75 * float(smooth(1.0, 1.4, r)) + 0.15 * square)
        tones.append([tint(c, 1 + 0.1 * sin(b)) for b in q])
    veneer(m, rows, np.array(tones), seed=seed, wrap=True)
    m.face(rows[-1], tint(WALNUT[1], 1.05), out)
    for r0, r1, wide in ((1.13, 1.165, 0.0425), (0.655, 0.69, 0.049)):
        m.lathe(out * r0 + Y * y, [(wide - 0.002, 0, TEALS[2]), (wide + 0.002, 0.004, TEALS[0]), (wide + 0.0015, r1 - r0 - 0.004, TEALS[1]), (wide - 0.003, r1 - r0, TEALS[0])] if r0 > 1 else [(wide - 0.002, 0, SLATE[2]), (wide + 0.003, 0.004, SLATE[0]), (wide + 0.003, r1 - r0 - 0.004, SLATE[1]), (wide - 0.002, r1 - r0, SLATE[0])], 12, SLATE[0], axis=out, caps=False)


def lid(m, r, y, tone, boards=6):
    """The boarded top of a round drum."""
    m.lathe(V(0, y - 0.003, 0), [(r, 0), (0, 0)], 30, tone[2], caps=False)
    wide = 2 * r / boards
    for i in range(boards):
        x0, x1 = -r + i * wide + 0.003, -r + (i + 1) * wide - 0.003
        z = lambda x: np.sqrt(max(r * r - x * x, 1e-9))
        k = np.linspace(x0, x1, 4)
        p = np.array([V(x, y, z(x)) for x in k] + [V(x, y, -z(x)) for x in k[::-1]])
        p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-3]]
        m.face(p, tint(blend(tone[0], tone[1], 0.5), 0.93 + 0.13 * ((i * 5) % 7) / 7), Y)
        f = m.faces[-1]
        f[2][:] = fibres(f[0], Y, Z, 240, i)


# Camp


class Kindled(Made):
    """Flames and hot coals sit on their own node, and only they give off light."""

    def glb(self, name):
        doc, body = split(super().glb(name))
        doc.pop("animations")
        doc["materials"].append({"name": "Cinders", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1}, "emissiveFactor": [0.52, 0.055, 0.008]})
        doc["meshes"][-1]["primitives"][0]["material"] = 1
        return join(doc, body)


FIELDSTONES = [("4b3c39", "8f7566", "e0c8ae", "a57f66"), ("523d36", "a37a62", "eccdaa", "8e6a58"), ("594844", "af8f79", "f0d8ba", "a2806c"), ("463b3a", "85756a", "d6c5af", "9d8570")]
POT = ("493f50", "938a9c", "29222f")


def flame(m, base, h, r, lean, turn=0.0):
    """One tongue of fire, yellow at its heart and red along its sides. It sways and curls at the tip."""
    rows, tones = [], []
    side, front = rot(np.degrees(turn)) @ X, rot(np.degrees(turn)) @ Z
    a = np.arange(8) * tau / 8
    for t, w, x, rim, heart in (
        (0, 0.6, 0.05, "8f150b", "d8420f"), (0.1, 0.94, -0.02, "b8260d", "ff8a1e"), (0.24, 1, -0.07, "de4110", "ffb531"), (0.4, 0.83, -0.02, "f25a14", "ffd44c"),
        (0.56, 0.58, 0.12, "fb7a1c", "ffe871"), (0.71, 0.36, 0.27, "ff9a2b", "fff3a0"), (0.86, 0.17, 0.36, "ffbf45", "fff8c4"), (1, 0.0, 0.33, "ffe07a", "ffe07a"),
    ):
        # Flattened a little, so each tongue has a broad face and a sharp side.
        rows.append(V(*base) + Y * h * t + side * lean * h * x + np.outer(np.cos(a), side) * r * w + np.outer(np.sin(a), front) * r * w * 0.72)
        tones.append([blend(heart, rim, abs(cos(q)) ** 1.5) for q in a])
    skin(m, rows, np.array(tones))


def log(m, a, b, r, seed, burnt):
    """A split log, charred towards the fire, with its rings showing at the cut end."""
    a, b = V(*a), V(*b)
    d = unit(b - a)
    side = unit(np.cross(d, Y))
    up = np.cross(side, d)
    rng = Random(seed)
    q = np.arange(8) * tau / 8
    bump = np.array([rng.uniform(0.88, 1.08) for _ in q])
    rows, tones = [], []
    for t, k in ((0, 1.0), (0.04, 1.04), (0.5, 1), (1, 0.8)):
        ring = a + (b - a) * t + (np.outer(np.cos(q), side) + np.outer(np.sin(q), up)) * (r * k * bump)[:, None]
        rows.append(ring)
        char = float(smooth(0.15, 0.85, t + burnt))
        tones.append([tint(blend("84523a", "3a2a2c", char), 0.86 + 0.24 * sin(p)) for p in q])
    veneer(m, np.array(rows)[:, ::-1], np.array(tones)[:, ::-1], seed=seed, wrap=True)
    hub = a - d * r * 0.05
    for k0, k1, c0, c1 in ((1.0, 0.8, "a5714a", "d9a56c"), (0.8, 0.46, "c98f58", "e2b27a"), (0.46, 0.0, "c98f58", "b57a48")):
        for i in range(8):
            j = (i + 1) % 8
            at = lambda k, n: hub * (1 - k) + rows[0][n] * k
            tri = [at(k0, i), at(k0, j), at(k1, j), at(k1, i)] if k1 else [at(k0, i), at(k0, j), hub]
            m.face(tri, [tint(c, 1 - 0.35 * burnt) for c in ((c0, c0, c1, c1) if k1 else (c0, c0, c1))], -d)
    m.face(rows[-1], "2c2022", d)


def hearth(lit=True):
    """A full pot hangs from an iron tripod, over logs in a ring of field stones."""
    m, sheet, waiting = Made(soft=50, ao=0.14, rough=0.84), Slabs(768), []
    rng = Random(27)
    for i in range(12):
        a = i * tau / 12 + pi / 2
        size = np.array([rng.uniform(0.235, 0.27), rng.uniform(0.168, 0.212), rng.uniform(0.25, 0.285)])
        stone = Mesh()
        part = hew(stone, sheet, *block(size, 31 + i, "block", rng.uniform(0, tau)), FIELDSTONES[(i * 5 + i // 4) % 4], 31 + i, bevel=0.008, worn=17, cracks=0.4, grain=0.42)
        first = len(m.faces)
        m.put(stone, bearing(a) * 0.53, rot(np.degrees(a)))
        waiting += [(first + j, key, q) for j, key, q in part]
    for f in m.faces:
        # Smoke has blackened the sides that face the fire.
        k = np.hypot(f[0][:, 0], f[0][:, 2])[:, None]
        f[1][:] = f[1] * (0.5 + 0.5 * smooth(0.38, 0.52, k))
    ash = Turned([(0.46, 0.004), (0.4, 0.03), (0.28, 0.058), (0.12, 0.08), (0.0, 0.086)], lambda a, r, y: (r, y * (1 + 0.6 * r * np.sin(5 * a + r * 9))))
    ash.draw(m, 24, lambda a, s, p, n: lay(ramp(np.hypot(p[..., 0], p[..., 2]), [(0, "7a6a68"), (0.2, "594a4b"), (0.42, "3d2f31")]), "9d8f8a", 0.5 * smooth(0.1, 0.7, mottle(p, 13, 4))))
    for i in range(9):
        a = i * tau / 9 + pi / 2 + rng.uniform(-0.08, 0.08)
        d = bearing(a)
        log(m, d * rng.uniform(0.36, 0.395) + Y * (0.084 + 0.012 * (i % 2)), d * 0.09 + Y * (0.128 + 0.022 * (i % 3)), rng.uniform(0.058, 0.071), i, 0.0 if lit else 0.25)

    for i in range(3):
        a = i * tau / 3
        foot, top = bearing(a) * 0.747, -bearing(a) * 0.072 + Y * 1.63
        d = unit(top - foot)
        pole(m, foot + Y * 0.018, top, d)
    lashing = [(0.05, 1.402)]
    for i in range(5):
        lashing += [(0.0705 - 0.0035 * i, 1.415 + 0.027 * i), (0.057 - 0.0035 * i, 1.4285 + 0.027 * i)]

    def cord(a, s, p, n):
        c = np.empty((*a.shape, 3))
        for i in range(len(c)):
            # Pale flecks step round, as the lay of the rope does.
            c[i] = [blend(ROPE[2], ROPE[1] if (j + i) % 2 else ROPE[0], 0.9 if i % 2 else 0.25) for j in range(a.shape[1])]
        return c

    Turned(lashing).draw(m, 14, cord)
    for i in range(5):
        link = [V(0.026 * sin(j * tau / 8), 1.374 - 0.058 * i + 0.043 * cos(j * tau / 8), 0) for j in range(8)]
        part = Mesh()
        part.pipe(link, 0.0088, tint(POT[0], 1.15), 5, closed=True)
        m.put(part, R=rot(i * 90 + 20))
    pot(m)

    if not lit:
        return stone_and_timber(m, sheet, waiting)
    fire = Mesh()
    for i in range(9):
        # Coals glow between the logs.
        a = i * tau / 9 + 0.7
        fire.lathe(bearing(a) * 0.27 + Y * 0.062, [(0.045, 0, "a8200e"), (0.04, 0.022, "ff5a1a"), (0.016, 0.038, "ffc04a"), (0, 0.041, "ffd66a")], 6, "ff6a1f", phase=i, caps=False)
    for i in range(7):
        a = i * tau / 7 + 0.35
        flame(fire, bearing(a) * 0.172 + Y * 0.128, (0.31, 0.2, 0.27, 0.17, 0.33, 0.22, 0.25)[i], 0.082, (-1) ** i * 0.85, a + 0.5)
    flame(fire, (-0.035, 0.14, -0.03), 0.425, 0.132, 0.8, 2.5)
    flame(fire, (0.06, 0.14, 0.045), 0.33, 0.112, -0.8, 2.9)
    soften(fire, 75)
    stone_and_timber(m, sheet, waiting).shade()
    out = Kindled(ao=0, rough=0.84, paint=m.paint)
    out.faces = m.faces
    out.joint(len(out.faces), "Hot coals", V(0, 0, 0), [])
    out.put(fire)
    return out


def pole(m, foot, top, d):
    """A forged leg with a pointed foot and a rounded tip."""
    r = np.array([0.012, 0.028, 0.0345, 0.0335, 0.0255, 0.0245, 0.012])
    t = np.array([-0.006, 0.02, 0.05, 0.12, 0.93, 0.988, 0.9995])
    size = np.linalg.norm(top - foot)
    tones = [blend(POT[2], POT[0], 0.4), POT[0], POT[0], tint(POT[0], 1.12), tint(POT[0], 1.3), POT[1], POT[1]]
    m.lathe(foot, [(a, b * size, tint(c, 1.05)) for a, b, c in zip(r, t, tones)], 10, POT[0], axis=d)


def pot(m):
    """A round-bellied iron pot, brim full. Its bail hooks through two cast lugs."""
    form = Turned([(0.0, 0.566), (0.075, 0.569), (0.139, 0.585), (0.192, 0.622), (0.226, 0.676), (0.2385, 0.735), (0.234, 0.789), (0.2375, 0.793), (0.2375, 0.803), (0.23, 0.807), (0.215, 0.833), (0.2125, 0.847), (0.222, 0.854), (0.2335, 0.864), (0.236, 0.876), (0.2285, 0.889), (0.215, 0.8925), (0.204, 0.886), (0.199, 0.868), (0.196, 0.82)])
    paint = cast(POT, 0.56, 0.74, seed=6, lit=0.75)
    form.draw(m, 26, lambda a, s, p, n: lay(paint(a, s, p, n), "8a5138", 0.4 * smooth(0.7, 0.6, p[..., 1]) * smooth(-0.2, 0.6, mottle(p, 14, 3))))
    for i in range(3):
        # Stub feet, left from the casting.
        a = i * tau / 3 + 0.5
        d = bearing(a)
        m.lathe(d * 0.135 + Y * 0.598, [(0.026, 0, POT[0]), (0.02, 0.026, POT[2]), (0.016, 0.044, POT[0])], 7, POT[0], axis=d * 0.42 - Y, caps=(False, True))
    broth = Turned([(0.2, 0.842), (0.17, 0.8455), (0.1, 0.843), (0.0, 0.846)], lambda a, r, y: (r, y + 0.0025 * np.sin(3 * a + r * 40)))
    broth.draw(m, 22, lambda a, s, p, n: lay(ramp(np.hypot(p[..., 0], p[..., 2]), [(0, "d0702f"), (0.12, "b9582a"), (0.2, "7f3920")]), "f0a04a", 0.5 * smooth(0.1, 0.7, mottle(p, 26, 2))))
    rng = Random(5)
    for i in range(13):
        a, r = i * 2.4, 0.03 + 0.0118 * i
        at = V(sin(a) * r, 0.846, cos(a) * r)
        R = rot(rng.uniform(0, 360)) @ rot(rng.uniform(-14, 14), X)
        part = Mesh()
        if i % 3 == 0:
            part.lathe(V(0, 0, 0), [(0.026, -0.006, "c9581c"), (0.026, 0.006, "f0842c"), (0.021, 0.009, "ffa64a"), (0.0, 0.009, "ffbe6a")], 9, "f0842c", caps=False)
        elif i % 3 == 1:
            part.lathe(V(0, 0, 0), [(0.026, -0.008, "b98c4e"), (0.029, 0.004, "ecca84"), (0.02, 0.014, "fbe6b0"), (0.0, 0.017, "fff0c4")], 7, "ecca84", caps=False)
        else:
            leaf(part, V(-0.022, 0.003, 0), V(0.024, 0.008, 0.004), 0.027, "6f9a3a", rows=3, across=2, arch=0.1)
        m.put(part, at, R)
    for k in (-1, 1):
        lug = [V(k * (0.226 + 0.03 * sin(q)), 0.838 - 0.03 * cos(q), 0) for q in np.linspace(0, pi, 7)]
        m.pipe(lug, 0.0115, tint(POT[0], 1.2), 6)
    arc = np.linspace(0, pi, 15)
    bail = [V(0.244 * cos(q), 0.84 + 0.276 * sin(q), 0) for q in arc]
    hook = lambda k: [V(k * 0.232, 0.826, 0.012), V(k * 0.243, 0.818, 0.004)]
    m.pipe([*hook(1), *bail, *hook(-1)[::-1]], 0.0118, [blend(POT[0], POT[1], 0.25 + 0.5 * float(np.exp(-(((i - 9) / 2.5) ** 2)))) for i in range(19)], 5)


LEATHER = ("9c5b38", "d1935f", "5b3121")
HIDE = ("63382c", "9a6450", "371e1b")
BRASS = ("d99c3c", "ffdc86", "8a5722")
STEEL = ("585b6a", "9a9fae", "2d2f3a")

# Two tones for the quarters, then the lining.
FIELDS = {"red": ("cb3548", "a0273c", "f7e0b0"), "blue": ("3a70a4", "2c5784", "f2dfb0"), "linen": ("fff3d3", "f3e0b6", "b9503f")}


def dome(r):
    """Height of the shield's painted face. It swells towards the middle."""
    return 0.026 + 0.028 * (1 - (np.asarray(r) / 0.265) ** 2)


def planks(m, radius, height, paint, *, count=8, back=False, seed=0):
    """A round field of level boards, split down the middle so each quarter has its own paint."""
    rng = Random(seed)
    edges = np.linspace(-radius, radius, count + 1)
    for i in range(count):
        z0, z1 = edges[i], edges[i + 1]
        cols = np.array([z0, z0 + 0.005, z1 - 0.005, z1])
        sink = np.array([0.0045, 0, 0, 0.0045])
        shade = rng.uniform(1.0, 1.12)
        for k in (1,) if back else (-1, 1):
            grid = []
            for t in (-1, -0.6, 0, 0.6, 1) if back else (0.0, 0.4, 0.75, 1.0):
                x = k * t * np.sqrt(np.maximum(radius**2 - cols**2, 0))
                grid.append(np.column_stack((x, height(np.hypot(x, cols)) + sink * (1 if back else -1), cols)))
            grid = np.array(grid)
            tones = np.array([[tint(paint(k, p), shade * (0.72 if j in (0, 3) else 1)) for j, p in enumerate(row)] for row in grid])
            flip = (k < 0) != back
            veneer(m, grid[:, ::-1] if flip else grid, tones[:, ::-1] if flip else tones, seed=i * 3 + k + seed, density=300)


def round_shield(field="red"):
    """Boards in quarters behind a hammered boss. A riveted band runs round the edge."""
    m, part = Made(soft=50, ao=0.05, rough=0.72, paint=TownSheet()), Mesh()
    one, two, line = FIELDS[field]
    rng = Random(3)

    def paint(k, p):
        r = np.hypot(p[0], p[2])
        c = blend(one if (k > 0) == (p[2] > 0) else two, "2a1a1c", 0.24 * float(smooth(0.2, 0.265, r)))
        return lay(c, "fff1d0", 0.12 * float(smooth(0.2, 0.1, r)) + 0.06 * float(smooth(-0.2, 0.25, p[2])))

    planks(part, 0.274, dome, paint)
    planks(part, 0.279, lambda r: dome(r) - 0.052, lambda k, p: blend(WALNUT[0], WALNUT[2], 0.5 - 1.2 * p[2]), back=True, seed=5)
    # Painted lining between the quarters and inside the band.
    face = Turned([(r, dome(r)) for r in np.linspace(0.262, 0.0, 9)])
    around = np.arange(40) * tau / 40
    skin(part, [face.point(around, np.interp(r, face.p[::-1, 0], face.s[::-1]), 0.0012) for r in (0.234, 0.2255)], line)
    for i in range(4):
        r = np.linspace(0.1, 0.228, 5)
        a = i * tau / 4
        c, s = bearing(a), bearing(a + pi / 2)
        rows = [[c * q + s * w + Y * (dome(q) + 0.0012) for w in (0.0042, -0.0042)] for q in r]
        skin(part, rows, line, wrap=False)
    for _ in range(22):
        # Paint has chipped to bare wood along the joints and by the band.
        z = rng.choice(np.linspace(-0.265, 0.265, 9)[1:-1]) + rng.choice((-0.006, 0.006))
        x = rng.uniform(-1, 1) * np.sqrt(0.24**2 - z * z)
        w, h = rng.uniform(0.006, 0.014), rng.uniform(0.0016, 0.0032)
        if np.hypot(x, z) > 0.115:
            pts = [V(x + u * w, 0, z + v * h) for u, v in ((-1, 0), (-0.3, -1), (0.5, -0.7), (1, 0.1), (0.2, 1))]
            part.face([q + Y * (dome(np.hypot(q[0], q[2])) + 0.0009) for q in pts], "c08a58", Y, norm=Y)

    band = Turned([(0.258, -0.032), (0.262, -0.0405), (0.298, -0.036), (0.307, -0.024), (0.307, 0.022), (0.298, 0.036), (0.264, 0.041), (0.257, 0.031)])

    def iron(a, s, p, n):
        c = np.array([rgb(q) for q in (STEEL[2], STEEL[1], STEEL[0], STEEL[1], STEEL[1], STEEL[0], STEEL[1], STEEL[2])])[:, None] * np.ones((1, a.shape[1], 1))
        c = lay(c, STEEL[2], 0.55 * smooth(-0.1, 0.7, mottle(p, 19, 2)))
        return lay(c, STEEL[1], 0.3 * smooth(0.2, 1, np.cos(a - 0.6)))

    band.draw(part, 42, iron)
    # A brass bead covers the joint between the boards and the iron.
    Turned([(0.2595, 0.03), (0.2565, 0.037), (0.2505, 0.037), (0.2475, 0.028)]).draw(part, 42, np.array([rgb(c) for c in (BRASS[2], BRASS[1], BRASS[0], BRASS[2])])[:, None])
    for i in range(12):
        a = (i + 0.5) * tau / 12
        part.lathe(V(0.281 * sin(a), 0.0365, 0.281 * cos(a)), [(0.0125, 0, BRASS[2]), (0.01, 0.006, BRASS[0]), (0, 0.0085, BRASS[1])], 8, BRASS[0], caps=False)

    # Every blow of the hammer has left a shallow hollow in the dome.
    dent = lambda a, r, y: mottle(np.stack([r * np.sin(a), y, r * np.cos(a)], axis=-1), 38, 5, 1) * smooth(0.066, 0.074, y)
    boss = Turned([(0.108, 0.04), (0.108, 0.0555), (0.103, 0.0605), (0.087, 0.0615), (0.0835, 0.067), (0.0815, 0.082), (0.0755, 0.099), (0.0645, 0.1165), (0.0485, 0.1305), (0.027, 0.1395), (0.0, 0.143)])
    boss.shape = lambda a, r, y: (r + 0.0026 * dent(a, r, y) * (r > 0.01), y)

    def beaten(a, s, p, n):
        c = ramp(p[..., 1], [(0.04, BRASS[2]), (0.056, BRASS[0]), (0.062, BRASS[1]), (0.0665, BRASS[2]), (0.078, BRASS[0]), (0.14, blend(BRASS[0], BRASS[1], 0.45))])
        k = dent(a, np.hypot(p[..., 0], p[..., 2]), p[..., 1])
        return lay(lay(c, BRASS[1], 0.9 * np.maximum(k, 0)), BRASS[2], 0.5 * np.maximum(-k, 0))

    boss.draw(part, 26, beaten)
    for i in range(9):
        a, y = i * 2.4 + 0.4, 0.084 + 0.005 * i
        boss.stroke(part, [(a, boss.height(y, 0.5)), (a + 0.16 + 0.02 * i, boss.height(y + 0.002, 0.5))], 0.0058, lay(rgb(BRASS[0]), BRASS[1], 0.75), 0.0008, steps=2)
    for i in range(6):
        a = (i + 0.5) * tau / 6
        part.lathe(V(0.0965 * sin(a), 0.0605, 0.0965 * cos(a)), [(0.0068, 0, STEEL[0]), (0, 0.0055, STEEL[1])], 6, STEEL[0], caps=False)
    # Stand it on edge, with the boss towards -Z.
    m.put(part, V(0, 0.307, 0), np.column_stack((X, -Z, Y)))

    for k in (-1, 1):
        plank(m, (k * 0.124, 0.307, 0.03), (0.052, 0.352, 0.026), OAKEN[2], bevel=0.007)
        for y in (0.19, 0.307, 0.424):
            nail(m, (k * 0.124, y, 0.0428), Z, 0.0085, "8b8b96")
        m.pipe([(0, 0.307 + k * 0.122, 0.02), (0, 0.307 + k * 0.122, 0.075), (0, 0.307 + k * 0.114, 0.104), (0, 0.307 + k * 0.098, 0.111)], [0.014, 0.012, 0.012, 0.012], [STEEL[2], STEEL[0], STEEL[1], STEEL[1]], 7)
    # A grip bound in hide.
    grip = [(0.0, -0.13), (0.017, -0.128), (0.0225, -0.12), (0.0205, -0.104)]
    for i in range(7):
        grip += [(0.0245, -0.0885 + 0.0295 * i), (0.0215, -0.0738 + 0.0295 * i)]
    grip = [*grip[:-1], (0.0205, 0.104), (0.0225, 0.12), (0.017, 0.128), (0.0, 0.13)]
    m.lathe(V(0, 0.307, 0.111), [(r, y, WALNUT[1] if abs(y) > 0.1 else HIDE[1] if r > 0.023 else HIDE[2]) for r, y in grip], 10, HIDE[0], caps=False)
    return plain(m)


# Marching pack


def strap(m, path, out, width, tone, *, thick=0.008, taper=0.0, holes=(), loose=False):
    """A leather strap lying along a path. out points away from what it lies on. taper points the end.

    A loose strap shows its underside too.
    """
    base, lit, dark = tone
    path, out = np.asarray(path, float), np.broadcast_to(np.asarray(out, float), (len(path), 3))
    along = np.gradient(path, axis=0)
    rows = []
    for i, (p, d, o) in enumerate(zip(path, along, out)):
        d = unit(d)
        o = unit(o - d * (o @ d))
        side = np.cross(o, d) * width / 2 * (1 - taper * (i == len(path) - 1))
        rows.append([p - side, p - side + o * thick * 0.65, p - side * 0.84 + o * thick, p + side * 0.84 + o * thick, p + side + o * thick * 0.65, p + side])
    top = blend(base, lit, 0.5)
    c = np.array([rgb(q) for q in (dark, base, top, top, base, dark)])
    skin(m, np.array(rows)[:, ::-1], np.tile(c, (len(rows), 1, 1)), wrap=loose)
    for r, s in ((rows[0], -1), (rows[-1], 1)):
        m.face(r, tint(base, 1.1), along[0 if s < 0 else -1] * s)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    for t in holes:
        i = min(int(np.searchsorted(d, t * d[-1], "right")) - 1, len(path) - 2)
        k = (t * d[-1] - d[i]) / (d[i + 1] - d[i])
        q, f = path[i] * (1 - k) + path[i + 1] * k, unit(path[i + 1] - path[i])
        o = unit(out[i] - f * (out[i] @ f))
        u = np.cross(o, f)
        m.face([q + o * (thick + 0.0006) + (u * cos(b) + f * sin(b)) * 0.0052 for b in np.arange(7) * tau / 7], "2b1715", o, norm=o)


def stitches(m, points, normals, tone="efd3a0", size=(0.0125, 0.0032), gap=0.021, lift=0.0014):
    """Waxed thread along a seam."""
    points, normals = np.asarray(points, float), np.asarray(normals, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    for t in np.arange(gap / 2, d[-1], gap):
        p, q = (np.array([np.interp(t + k * size[0] / 2, d, points[:, j]) for j in range(3)]) for k in (-1, 1))
        n = unit(np.array([np.interp(t, d, normals[:, j]) for j in range(3)]))
        side = unit(np.cross(n, q - p)) * size[1] / 2
        m.face([p - side + n * lift, q - side + n * lift, q + side + n * lift, p + side + n * lift], tone, n, norm=n)


def pouch(m, rows, tone, *, n=20, power=3.6, seed=0, caps=(True, True)):
    """A soft-cornered bag. rows are (height, half width, half depth, middle of the depth)."""
    base, lit, dark = tone
    a = np.arange(n) * tau / n
    x, z = (np.sign(f(a)) * np.abs(f(a)) ** (2 / power) for f in (np.sin, np.cos))
    P = np.array([np.column_stack((x * w, np.full(n, y), z * d + c)) for y, w, d, c in rows])
    y0, y1 = rows[0][0], rows[-1][0]
    c = ramp((P[..., 1] - y0) / (y1 - y0), [(0, dark), (0.22, base), (0.7, base), (1, blend(base, lit, 0.5))])
    c = lay(c, lit, 0.42 * smooth(0.55, 0.95, np.abs(x * z)) + 0.14 * smooth(0, 0.8, mottle(P, 9, seed)))
    c = lay(c, dark, 0.16 * smooth(0.1, 0.8, mottle(P, 11, seed + 4)))
    skin(m, P, c)
    for i, s in ((0, -1), (-1, 1)):
        if caps[i]:
            m.face(P[i], c[i].mean(0), Y * s)
    return P


def buckle(m, at, w=0.034, h=0.029):
    """A brass frame with its prong through the strap. It faces +Z."""
    at = V(*at)
    pts = [(-w, -h * 0.7), (-w * 0.75, -h), (w * 0.75, -h), (w, -h * 0.7), (w, h * 0.7), (w * 0.75, h), (-w * 0.75, h), (-w, h * 0.7)]
    m.pipe([at + V(x, y, 0) for x, y in pts], 0.0058, [BRASS[0], BRASS[0], BRASS[0], BRASS[0], BRASS[1], BRASS[1], BRASS[1], BRASS[1]], 6, closed=True)
    m.pipe([at + V(0, h, 0.002), at + V(0, 0, 0.0085), at + V(0, -h * 1.12, 0.003)], [0.0045, 0.004, 0.0028], BRASS[1], 5)


def blanket(m, y, r, half):
    """A blanket rolled up along X. The last turn's edge lies along the front, and each end is a spiral."""
    base, lit, dark = "c63a4f", "f08482", "80192f"
    n, pitch, turns = 16, 0.031, 3.1
    a = np.arange(n + 1) * tau / n
    seam = 0.9  # Bearing of the loose edge, from the top towards the front.
    # Straps pull the roll in. Towards its ends the layers slip apart.
    x = np.array([-half, -half * 0.965, -0.308, -0.278, -0.205, -0.172, -0.12, 0.0])
    pull = np.array([0.94, 1.0, 1.02, 1.02, 0.985, 0.95, 0.99, 1.01])
    slip = np.array([pitch, 0.02, 0.011, 0.01, 0.0085, 0.008, 0.008, 0.008])
    x, pull, slip = np.r_[x, -x[-2::-1]], np.r_[pull, pull[-2::-1]], np.r_[slip, slip[-2::-1]]
    P = np.array([np.column_stack((np.full(n + 1, u), y + (r * k - d * a / tau) * np.cos(a + seam), (r * k - d * a / tau) * np.sin(a + seam))) for u, k, d in zip(x, pull, slip)])
    up = np.cos(a + seam)
    for i in range(len(x) - 1):
        tones = ("ecd9ae", "fff3d2", "b49a6c") if i in (2, 11) else (base, lit, dark)
        c = lay(ramp(up, [(-1, tones[2]), (0, tones[0]), (1, blend(tones[0], tones[1], 0.55))]), tones[2], 0.4 * smooth(0.2, 0.0, a))
        skin(m, P[i : i + 2], np.array([c, c]) * (1 + 0.05 * np.sin(9 * a + i))[:, None], wrap=False)
        # The step where the loose edge lies.
        m.face([P[i][0], P[i + 1][0], P[i + 1][-1], P[i][-1]], tones[2], V(0, sin(seam), -cos(seam)))
    q = np.r_[a, np.linspace(tau, turns * tau, 17)[1:]]
    outer = r * pull[0] - pitch * q / tau
    for k in (-1, 1):
        m.face([V(k * (half - 0.004), y + 0.86 * outer[i] * cos(q[i] + seam), 0.86 * outer[i] * sin(q[i] + seam)) for i in range(n)], dark, X * k)
        inner = np.maximum(outer - pitch * 1.12, 0)
        ring = lambda w, d: np.column_stack((np.full(len(q), k * (half + d)), y + w * np.cos(q + seam), w * np.sin(q + seam)))
        rows = np.array([ring(outer, 0), ring(outer * 0.6 + inner * 0.4, 0.009), ring(inner, -0.003)])
        c = np.array([np.tile(rgb(t), (len(q), 1)) for t in (blend(base, dark, 0.7), blend(base, lit, 0.35), dark)])
        skin(m, rows[::k], c[::k], wrap=False)
        m.face(rows[:, 0], base, V(0, sin(seam), -cos(seam)))


def rest(rows, x, y, lift=0.0, power=3.6):
    """The front of a pouch at x and y, and which way it faces."""
    h, w, d, c = np.array(rows).T
    w, d, c = (np.interp(y, h, q) for q in (w, d, c))
    k = np.clip(abs(x / w), 0, 0.98)
    z = d * (1 - k**power) ** (1 / power)
    n = unit(V(np.sign(x) * k ** (power - 1) / w, 0, (z / d) ** (power - 1) / d))
    return V(x, y, c + z) + n * lift, n


def pack():
    """A leather pack with a buckled flap, a canvas pocket and a rolled blanket. Built facing +Z, then turned."""
    m, part = Made(soft=58, ao=0.05, rough=0.8), Mesh()
    bag = [(0.0, 0.176, 0.108, 0), (0.006, 0.198, 0.128, 0), (0.035, 0.217, 0.144, 0), (0.12, 0.226, 0.152, 0), (0.24, 0.222, 0.149, 0), (0.335, 0.211, 0.139, 0), (0.385, 0.196, 0.124, 0), (0.408, 0.16, 0.092, 0)]
    pouch(part, bag, LEATHER, n=22, seed=2)

    # The flap folds over the top and lies close to the front. Its lower corners are cut round.
    u = np.array([-1, -0.93, -0.72, -0.36, 0, 0.36, 0.72, 0.93, 1])
    grid, ups = [], []
    for y, z, wide in ((0.396, -0.11, 0.176), (0.414, -0.07, 0.186), (0.421, -0.01, 0.19), (0.419, 0.05, 0.192), (0.407, 0.094, 0.196)):
        grid.append([V(k * wide, y - 0.026 * abs(k) ** 5, z * (1 - 0.3 * abs(k) ** 5)) for k in u])
        ups.append([unit(V(0.6 * k**5, 1, 5 * z)) for k in u])
    for y, bow in ((0.383, 0), (0.36, 0.002), (0.334, 0.01), (0.305, 0.03)):
        wide = np.interp(y, *np.array(bag)[:, :2].T) + 0.008
        row = [rest(bag, k * wide, y + bow * abs(k) ** 5, 0.007) for k in u]
        grid.append([q for q, _ in row])
        ups.append([n for _, n in row])
    grid, ups = np.array(grid), np.array(ups)
    t = np.linspace(0, 1, len(grid))[:, None] * np.ones(9)
    tones = lay(ramp(t, [(0, LEATHER[0]), (0.5, blend(LEATHER[0], LEATHER[1], 0.5)), (0.75, LEATHER[0]), (1, blend(LEATHER[0], LEATHER[2], 0.2))]), LEATHER[1], 0.3 * np.abs(u) ** 4 + 0.2 * smooth(0, 0.8, mottle(grid, 12, 3)))
    skin(part, grid[:, ::-1], tones[:, ::-1] * 0.94, wrap=False)
    # Turn the cut edge under, so the hide has thickness.
    border = lambda q: np.vstack([q[:, 0], q[-1, 1:-1], q[::-1, -1]])
    rim = border(grid)
    skin(part, [rim - border(ups) * 0.012, rim], np.array([[rgb(c)] * len(rim) for c in (LEATHER[2], LEATHER[1])]), wrap=False)
    hem = lambda q: np.vstack([q[4:-1, 1], q[-1, 2:-2] * 0.55 + q[-2, 2:-2] * 0.45, q[-2:3:-1, -2]])
    stitches(part, hem(grid), unit_rows(hem(ups)), gap=0.0205)

    canvas = ("c5a273", "ecd6a6", "7d6244")
    pouch(part, [(0.042, 0.108, 0.045, 0.166), (0.05, 0.127, 0.07, 0.166), (0.09, 0.137, 0.09, 0.166), (0.17, 0.136, 0.092, 0.166), (0.24, 0.129, 0.08, 0.164), (0.277, 0.12, 0.05, 0.162)], canvas, n=16, seed=7)
    path = np.array([(0, 0.287, 0.148), (0, 0.287, 0.214), (0, 0.27, 0.246), (0, 0.233, 0.2615), (0, 0.191, 0.2665)])
    u = np.array([-1, -0.8, 0, 0.8, 1])
    lap = np.array([[p + X * k * 0.137 + V(0, 0.02 * (i == 4) * abs(k) ** 3 - 0.012 * (i == 4) * (1 - abs(k)), -0.018 * abs(k) ** 4) for k in u] for i, p in enumerate(path)])
    shade = np.array([[tint(blend(LEATHER[0], LEATHER[1], w), 1 - 0.1 * (abs(k) < 0.1)) for k in u] for w in (0.3, 0.6, 0.45, 0.2, 0.3)])
    skin(part, lap[:, ::-1], shade[:, ::-1], wrap=False, both=True, back=0.6)
    rim = np.vstack([lap[:, 0], lap[-1, 1:-1], lap[::-1, -1]])
    skin(part, [rim - Z * 0.012, rim], np.array([np.tile(rgb(LEATHER[2]), (len(rim), 1)), np.tile(rgb(LEATHER[1]), (len(rim), 1))]), wrap=False)
    low = [lap[-1, j] + Y * 0.0135 + X * (0.012 * (j == 0) - 0.012 * (j == 4)) for j in range(5)]
    stitches(part, low, [Z] * 5, gap=0.022)
    part.lathe(V(0, 0.2125, 0.2635), [(0.021, 0, BRASS[2]), (0.021, 0.0055, BRASS[0]), (0.0155, 0.0095, BRASS[1]), (0.011, 0.0085, BRASS[2]), (0, 0.0125, BRASS[1])], 12, BRASS[0], axis=Z, caps=False)

    blanket(part, 0.522, 0.112, 0.36)
    for k in (-1, 1):
        x = 0.173 * k
        # One strap cinches the roll, then runs down over the flap to its buckle.
        ring = [V(x, 0.522 + 0.1075 * cos(q), 0.1075 * sin(q)) for q in np.linspace(-2.6, 2.6, 13)]
        strap(part, ring, [p - V(x, 0.522, 0) for p in ring], 0.046, HIDE, thick=0.0085)
        lie = [rest(bag, x, h, lift) for h, lift in ((0.383, 0.0085), (0.345, 0.0085), (0.31, 0.0085), (0.285, 0.003), (0.2, 0.001), (0.11, 0.001), (0.045, 0.001), (0.01, 0.001))]
        strap(part, [(x, 0.455, 0.1), (x, 0.42, 0.107), *(q for q, _ in lie)], [(0, 0.5, 1), (0, 0.6, 1), *(n for _, n in lie)], 0.042, HIDE, loose=True)
        tongue = [rest(bag, x, h, 0.0105) for h in (0.3, 0.262, 0.225, 0.185)]
        strap(part, [q for q, _ in tongue], [n for _, n in tongue], 0.035, HIDE, thick=0.007, taper=0.62, holes=(0.52, 0.66, 0.8))
        # The buckle and its keeper turn with the corner of the bag.
        for h, wide in ((0.232, 0.014), (0.272, 0)):
            q, n = rest(bag, x, h, 0.0)
            piece = Mesh()
            if wide:
                strap(piece, [(-0.026, 0, 0), (-0.021, 0, 0.0195), (0.021, 0, 0.0195), (0.026, 0, 0)], [(-1, 0, 0.6), (-0.4, 0, 1), (0.4, 0, 1), (1, 0, 0.6)], wide, LEATHER, thick=0.004)
            else:
                buckle(piece, (0, 0, 0.021))
            part.put(piece, q, np.column_stack((np.cross(Y, n), Y, n)))
        back = catmull([(k * 0.12, 0.396, -0.118), (k * 0.146, 0.385, -0.19), (k * 0.166, 0.318, -0.258), (k * 0.174, 0.215, -0.277), (k * 0.176, 0.12, -0.244), (k * 0.178, 0.07, -0.138)], 2)
        strap(part, back, np.array([p - V(k * 0.16, 0.24, -0.1) for p in back]), 0.05, HIDE, thick=0.011, loose=True)
    m.put(part, R=rot(180))
    return m


# Straw hive


class Straw:
    """A coil of straw with its cane stitches, above a bundle combed straight. Both run along x."""

    COIL, BUNDLE, PERIOD = (18, 90), (100, 164), 252

    def image(self):
        k, w = 3, 256
        im = Image.new("RGB", (w * k, 176 * k), "white")
        rng = Random(4)
        d = ImageDraw.Draw(im, "RGBA")

        def wash(y0, y1, stops):
            t = np.linspace(0, 1, round((y1 - y0) * k))
            strip = np.repeat(ramp(t, stops)[:, None], w * k, axis=1)
            im.paste(Image.fromarray(strip.astype("u1")), (0, round(y0 * k)))

        def straws(y0, y1, count, length, slope, tones):
            for _ in range(count):
                x, y, long = rng.uniform(0, self.PERIOD), rng.uniform(y0 + 1, y1 - 1), rng.uniform(*length)
                rise, thick = rng.gauss(0, slope) * long, rng.uniform(0.7, 1.7)
                end = min(max(y + rise, y0 + 1), y1 - 1)
                ink = (*rgb(rng.choice(tones)).astype(int), rng.randint(90, 215))
                for dx in (-self.PERIOD, 0, self.PERIOD):
                    d.polygon([((2 + x + dx) * k, y * k), ((2 + x + dx + long) * k, end * k), ((2 + x + dx + long) * k, (end + thick * 0.5) * k), ((2 + x + dx) * k, (y + thick) * k)], ink)

        y0, y1 = self.COIL
        wash(y0 - 2, y1 + 2, [(0, "834a1a"), (0.12, "d28f38"), (0.34, "ffd278"), (0.62, "efb552"), (0.88, "c37c2c"), (1, "74421a")])
        straws(y0 + 5, y1 - 5, 330, (18, 90), 0.02, ("ffe6a0", "fbd27a", "e8a946", "c47e2c", "fff2c0", "d3923c"))
        for i in range(7):
            # Split cane binds each turn to the one below.
            x = 2 + (i + 0.5) * self.PERIOD / 7 + rng.uniform(-1.5, 1.5)
            band = lambda a, b: [((x + a - 5) * k, y0 * k), ((x + b - 5) * k, y0 * k), ((x + b + 5) * k, y1 * k), ((x + a + 5) * k, y1 * k)]
            for a, b, ink in ((-4.5, 5.6, (74, 40, 14, 120)), (-3.6, 3.6, (168, 98, 42, 255)), (-2.6, 0.6, (214, 146, 78, 235)), (-2.0, -0.8, (246, 200, 136, 200))):
                d.polygon(band(a, b), ink)
        y0, y1 = self.BUNDLE
        wash(y0 - 2, y1 + 2, [(0, "a86c28"), (0.2, "dca04a"), (0.5, "f3c76c"), (0.8, "dca04a"), (1, "a86c28")])
        straws(y0, y1, 420, (40, 190), 0.012, ("ffe7a6", "f9d583", "e3aa50", "c4822f", "fff4cc", "9a5f24", "f0bf63"))
        return im.resize((w, 176), Image.Resampling.LANCZOS)


def coil(m, placed, at, turn=0.0, tone=1.0):
    """A domed hive wound from one long rope of straw. The rope climbs a turn at a time."""
    n, pitch = 28, 0.0585
    form = Turned(curve([(0.216, -0.06), (0.219, 0.02), (0.217, 0.14), (0.205, 0.265), (0.178, 0.39), (0.135, 0.488), (0.077, 0.548), (0.0, 0.572)], 5))
    length = np.linalg.norm(np.diff(form.p, axis=0), axis=1).sum()
    count = int(length / pitch)
    steps = np.arange(count * 4 + 1) / 4
    u = np.arange(n + 1) / n
    U, S = np.meshgrid(u, steps)
    along = np.minimum((S + U) * pitch / length, 1.0)
    swell = np.array([-0.012, 0.0045, 0.0085, 0.0045])[np.arange(len(steps)) % 4][:, None] * smooth(1.0, 0.94, along)
    A = U * tau + turn
    P, N = form.point(A, along) + V(*at), form.normal(A, along)
    P = P + N * swell[..., None]
    y0, y1 = Straw.COIL
    for i in range(len(steps) - 1):
        k = i % 4
        shade = 1 + 0.05 * sin(2.3 * (i // 4) + turn)
        for j in range(n):
            quarter = n // 4
            x0 = 2 + (j % quarter) * Straw.PERIOD / quarter
            for tri in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0))):
                p = [P[i + a, j + b] for a, b in tri]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 1e-9:
                    continue
                m.face(p, [tint("ffffff", tone * shade * (0.87 + 0.19 * smooth(0, 0.5, q[1] - at[1]))) for q in p])
                placed[len(m.faces) - 1] = np.array([(x0 + b * Straw.PERIOD / quarter, y1 - (k + a) * (y1 - y0) / 4) for a, b in tri])
    # The last end is tucked in under a button of straw.
    first = len(m.faces)
    m.lathe(V(*at) + Y * form.p[-1, 1], [(0.034, -0.004, "b98238"), (0.031, 0.006, "eebd62"), (0.017, 0.013, "ffdc92"), (0, 0.015, "ffe6a8")], 12, "eebd62", caps=False)
    placed.update((i, np.full((len(m.faces[i][0]), 2), 6.0)) for i in range(first, len(m.faces)))


def bundle(m, placed, path, widths, seed, *, tone=1.0, both=False, bow=0.3):
    """One lock of combed straw, raised along its middle and ragged at the tip."""
    rng = Random(seed)
    path = np.asarray(path, float)
    along = np.gradient(path, axis=0)
    y0, y1 = Straw.BUNDLE
    slot = rng.uniform(y0, y1 - 34)
    grid = []
    for i, (p, d, w) in enumerate(zip(path, along, widths)):
        flat = unit(V(p[0], 0, p[2]) + 1e-6)
        side = unit(np.cross(Y, flat))
        up = unit(np.cross(d, side))
        up = up if up[1] > -0.2 else -up
        tip = i == len(path) - 1
        grid.append([p - side * w + d * rng.uniform(-0.32, 0.2) * tip, p + up * w * bow + d * rng.uniform(0.0, 0.3) * tip, p + side * w + d * rng.uniform(-0.32, 0.2) * tip])
    shade = tone * rng.uniform(0.9, 1.06)
    u = np.linspace(4, 250, len(path))
    for i in range(len(grid) - 1):
        for j in range(2):
            for tri in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0))):
                p = [grid[i + a][j + b] for a, b in tri]
                uv = np.array([(u[i + a], slot + (j + b) * 17) for a, b in tri])
                c = [tint("ffffff", shade * (0.74 + 0.3 * (i + a) / (len(grid) - 1)) * (1 if b == 1 - j else 0.86)) for a, b in tri]
                m.face(p[::-1], c[::-1])
                placed[len(m.faces) - 1] = uv[::-1]
                if both:
                    m.face(p, [q * 0.7 for q in c])
                    placed[len(m.faces) - 1] = uv


def hackle(m, placed, at):
    """A hood of long straw in three tiers, tied at the neck with a tuft above."""
    x, y, z = at
    put = lambda a, r, h: V(x + r * sin(a), y + h, z + r * cos(a))

    def plain_straw(form, n, tone):
        part, first = Mesh(), len(m.faces)
        form.draw(part, n, tone)
        m.put(part, V(*at))
        placed.update((i, np.full((len(m.faces[i][0]), 2), 6.0)) for i in range(first, len(m.faces)))

    plain_straw(Turned([(0.215, 0.41), (0.225, 0.42), (0.15, 0.53), (0.08, 0.61), (0.045, 0.66)]), 20, "946026")
    seed = 0
    for count, line, wide, tone in (
        (30, ((0.17, 0.54), (0.228, 0.482), (0.273, 0.43), (0.3, 0.386)), (0.022, 0.027, 0.028, 0.021), 0.98),
        (23, ((0.1, 0.616), (0.155, 0.568), (0.207, 0.517), (0.243, 0.468)), (0.018, 0.025, 0.027, 0.021), 1.03),
        (16, ((0.042, 0.672), (0.087, 0.638), (0.135, 0.592), (0.172, 0.545)), (0.012, 0.022, 0.027, 0.021), 1.07),
    ):
        for i in range(count):
            seed += 1
            rng = Random(seed)
            a, drift = (i + rng.uniform(-0.2, 0.2)) * tau / count, rng.uniform(-0.05, 0.05)
            slip, lift = rng.uniform(-0.007, 0.007), 0.0035 * (i % 2)
            path = [put(a + drift * k / 3, r + slip * k / 2, h + lift - slip * 0.4 * k) for k, (r, h) in enumerate(line)]
            bundle(m, placed, path, wide, seed, tone=tone, both=count == 30)
    for i in range(9):
        a = i * tau / 9 + 0.2
        bundle(m, placed, [put(a, 0.03, 0.655), put(a, 0.036, 0.688), put(a, 0.05 + 0.007 * (i % 2), 0.714 - 0.007 * (i % 3))], (0.016, 0.017, 0.018), 90 + i, tone=1.05, both=True, bow=0.2)
    plain_straw(Turned([(0.036, 0.69), (0.02, 0.698), (0.0, 0.7)]), 9, "c08a3c")
    rows = [(0.036, 0.652)]
    for i in range(3):
        rows += [(0.055 - 0.004 * i, 0.661 + 0.0135 * i), (0.045 - 0.004 * i, 0.668 + 0.0135 * i)]
    part = Mesh()
    Turned(rows).draw(part, 14, lambda a, s, p, n: lay(ramp(np.hypot(p[..., 0], p[..., 2]), [(0.034, "4d2a1c"), (0.05, "8a4f30")]), "b97a4c", 0.6 * (np.sin(7 * a + 40 * p[..., 1]) > 0.3)))
    m.put(part, V(*at))


def bee(m, at, up, ahead, size=0.021):
    """A round little bee with folded wings."""
    up = unit(up)
    ahead = unit(V(*ahead) - up * (V(*ahead) @ up))
    side = np.cross(up, ahead)
    R = np.column_stack((side, up, ahead))
    part = Mesh()
    body = [(0.0, -1.25), (0.3, -1.12), (0.62, -0.72), (0.76, -0.36), (0.78, 0.0), (0.66, 0.34), (0.5, 0.56)]
    tones = ["4a2a1e", "4a2a1e", "f7bf3c", "4a2a1e", "f7bf3c", "e9b04a", "c98f38"]
    part.lathe(V(0, 0.72, 0), [(r, z, c) for (r, z), c in zip(body, tones)], 8, "f7bf3c", axis=Z, caps=False)
    part.lathe(V(0, 0.76, 0.5), [(0.42, 0, "4a2a1e"), (0.44, 0.26, "4a2a1e"), (0.24, 0.52, "5d382a"), (0, 0.58, "5d382a")], 7, "4a2a1e", axis=Z, caps=False)
    for k in (-1, 1):
        wing = [V(k * 0.12, 1.42, 0.2), V(k * 0.56, 1.56, -0.3), V(k * 0.72, 1.6, -0.95), V(k * 0.4, 1.56, -1.18), V(k * 0.12, 1.48, -0.6)]
        part.face(wing, "f4efe0", Y)
        part.face(wing, "d9d2c4", -Y)
    soften(part, 70)
    m.put(part, V(*at), R, size)


def hive(m, placed, x, y, *, hood=False, turn=0.0):
    """One hive with an arched door and a landing board."""
    at = V(x, y, 0)
    coil(m, placed, at, turn)
    arch = [(0.05 * cos(a), 0.047 + 0.045 * sin(a)) for a in np.linspace(0, pi, 9)]
    arch = [(0.05, 0.004), *arch, (-0.05, 0.004)]
    ring = lambda k, z: [at + V(u * k, h if h < 0.01 else 0.02 + (h - 0.02) * k, z) for u, h in arch]
    rows = np.array([ring(1.36, 0.19), ring(1.36, 0.232), ring(1.28, 0.2385), ring(1.04, 0.2385), ring(0.98, 0.232), ring(0.98, 0.205)])
    skin(m, np.swapaxes(rows, 0, 1)[::-1], np.tile(np.array([rgb(c) for c in (OAKEN[2], OAKEN[0], OAKEN[1], OAKEN[1], OAKEN[0], OAKEN[2])]), (11, 1, 1)), wrap=False)
    m.face(ring(1.0, 0.2285), "2e1b17", Z)
    plank(m, (x, y + 0.0195, 0.258), (0.186, 0.031, 0.117), OAKEN[0], bevel=0.007)
    for k in (-1, 1):
        nail(m, (x + k * 0.07, y + 0.035, 0.29), Y, 0.0055, "5d3a2a")
    if hood:
        hackle(m, placed, at)


def apiary(pair=False):
    """Straw hives on an oak stand. A lone hive wears a straw hood."""
    m, placed = Made(soft=52, ao=0.11, rough=0.88), {}
    w = 1.67 if pair else 0.563
    rng = Random(9)
    for i in (-1, 1):
        for k in (-1, 1):
            a, b = V(i * (w / 2 - 0.05), -0.004, k * 0.19), V(i * (w / 2 - 0.092), 0.29, k * 0.14)
            d = unit(b - a)
            side = unit(np.cross(d, Z * k))
            size = np.linalg.norm(b - a)
            plank(m, (a + b) / 2, (0.078, size, 0.08), tint(OAKEN[0], rng.uniform(0.86, 0.98)), R=np.column_stack((side, d, np.cross(side, d))), bevel=0.011)
        plank(m, (0, 0.243, 0.14 * i), (w - 0.09, 0.064, 0.05), OAKEN[2], bevel=0.007)
        plank(m, (i * (w / 2 - 0.083), 0.15, 0), (0.04, 0.042, 0.3), OAKEN[2], bevel=0.007)
    for i in range(4):
        z = (i - 1.5) * 0.1225
        plank(m, (0, 0.3085, z), (w - 0.006 * (i % 2), 0.0615, 0.1185), tint("bd7443" if i % 2 else "cd8b55", rng.uniform(0.95, 1.05)), bevel=0.009)
        for k in (-1, 1):
            for j in (-1, 1):
                nail(m, (k * (w / 2 - 0.085) + j * 0.0, 0.339, z + j * 0.03), Y, 0.0072, "6b4532")
    for x, turn in ((-0.469, 0.4), (0.469, 2.1)) if pair else ((0, 0.4),):
        hive(m, placed, x, 0.34, hood=not pair, turn=turn)
    low = min(f[0][:, 1].min() for f in m.faces)
    spots = [((0.05, 0.376, 0.287), Y, (-0.6, 0, -1)), ((-0.115, 0.505, 0.193), V(-0.52, 0.12, 0.85), (0.4, 1, 0.1))]
    if pair:
        spots = [((x + u, h, z), n, d) for x, some in ((-0.469, spots), (0.469, spots[:1] + [((0.1, 0.62, 0.18), V(0.46, 0.3, 0.83), (-0.3, 1, 0))])) for (u, h, z), n, d in some]
    else:
        spots.append(((0.1335, 0.8385, 0.191), V(0.46, 0.59, 0.66), (-1, 0.4, 0.2)))
    for spot in spots:
        bee(m, *spot)
    out = with_timber(m, Straw(), placed)
    for f in out.faces:
        f[0][:, 1] -= low
    return out


# Fishing net


class Cordage:
    """Three-strand rope, painted flat for the coil under the net. x runs along it, y goes once around."""

    LAY, SCALE, TOP, HIGH = 0.118, 520, 18, 78

    def image(self):
        w = 256
        y, x = np.mgrid[0 : self.HIGH + 6, 0:w].astype(float)
        across = (x / self.SCALE / self.LAY - 3 * (y - 3) / self.HIGH) % 1
        yarn = (across * 5 + 0.3 * np.sin(x / 9)) % 1
        c = ramp(across, [(0, "553823"), (0.1, "8a5f39"), (0.34, "c89860"), (0.5, "d9ad76"), (0.74, "a97a4b"), (0.93, "7a5231"), (1, "553823")])
        c = lay(c, "6d482b", 0.38 * smooth(0.3, 0.0, np.minimum(yarn, 1 - yarn)))
        im = Image.new("RGB", (w, 112), "white")
        im.paste(Image.fromarray(np.clip(c * (1 + 0.05 * np.sin(x / 5 + y / 3))[..., None], 0, 255).astype("u1")), (0, self.TOP - 3))
        return im.quantize(64, dither=Image.Dither.NONE)

    def wrap(self, m, path, r, tone=1.0, sides=5):
        """A painted rope along a path."""
        path = np.asarray(path, float)
        first = len(m.faces)
        m.pipe(path, r, "ffffff", sides, caps=False)
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        for i, f in enumerate(m.faces[first:]):
            row, j = divmod(i, sides)
            start = run[row] % self.LAY
            u = np.array([start, start, start + run[row + 1] - run[row]] + [start + run[row + 1] - run[row]] * (len(f[0]) == 4))
            v = np.array([j, j + 1, j + 1, j][: len(f[0])])
            f[2][:] = np.column_stack((u * self.SCALE, self.TOP + v / sides * self.HIGH))
            f[1][:] = [tint("ffffff", tone * (0.72 + 0.36 * float(smooth(0, 0.3, q[1])))) for q in f[0]]


def drape(p, edges, reach, clear, field, *, steps=240, rest=0.0, grip=0.5):
    """Let knotted twine fall and settle. Twine pulls but never pushes, so it hangs in swags.

    p holds the knots, edges the pairs that are tied, reach their lengths and rest how close they may
    bunch up. field(p) gives the distance to whatever lies underneath and the way out of it. grip
    is how much of a knot's slide is lost where it touches.
    """
    p, last = p.copy(), p.copy()
    a, b = edges.T
    count = np.bincount(edges.ravel(), minlength=len(p))[:, None]
    for _ in range(steps):
        p, last = p + (p - last) * 0.94 - Y * 0.0011, p
        for k in range(9):
            d = p[b] - p[a]
            size = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
            pull = (np.maximum(size - reach, 0) - 0.5 * np.maximum(rest - size, 0)) / size
            move = np.zeros_like(p)
            np.add.at(move, a, d * pull[:, None] * 0.5)
            np.add.at(move, b, -d * pull[:, None] * 0.5)
            p = p + move / count * 1.7
            if k % 3 == 2:
                gap, out = field(p)
                deep = np.maximum(clear - gap, 0)[:, None]
                p = p + out * deep
                # What touches, grips.
                last = np.where(deep > 0, last + (p - last) * grip, last)
    return p


TWINE = ("f0cf92", "fff3d0", "b48650")


def cork(m, at, d, tones, r=0.063, half=0.073):
    """A painted float with bare cork at its ends, threaded on the line."""
    base, pale, deep = tones
    bare, dark = "dcb27a", "7d5636"
    rows = [(0, -0.97, dark), (0.24, -0.97, dark), (0.52, -0.95, bare), (0.86, -0.66, deep), (1, -0.22, base), (1, 0.22, base), (0.86, 0.66, deep), (0.52, 0.95, bare), (0.24, 0.97, dark), (0, 0.97, dark)]
    first = len(m.faces)
    m.lathe(at, [(k * r, y * half, c) for k, y, c in rows], 12, base, axis=d, caps=False)
    for f in m.faces[first:]:
        q = f[0] - at
        out = q - np.outer(q @ d, d)
        up = out[:, 1] / np.maximum(np.linalg.norm(out, axis=1), 1e-6)
        f[1][:] = lay(f[1], pale, 0.55 * smooth(0.25, 1, up) * (np.abs(q @ d) < half * 0.9))


def fishing_net():
    """A net thrown over a coil of rope, with its corks strung across the top."""
    m, cord = Made(soft=62, ao=0.09, rough=0.86), Cordage()
    rng = np.random.default_rng(12)
    thick, rounds = 0.045, []
    for r, y, wob, phase in ((0.44, 0.045, 0.016, 0.3), (0.412, 0.132, 0.02, 1.9), (0.352, 0.214, 0.018, 3.4), (0.292, 0.284, 0.018, 5.2), (0.222, 0.218, 0.012, 2.2), (0.14, 0.195, 0.01, 4.0), (0.062, 0.186, 0.004, 1.0)):
        q = np.linspace(0, tau, max(7, round(tau * r / 0.155)) + 1)
        k = r + wob * np.sin(2 * q + phase) + 0.4 * wob * np.sin(3 * q - phase)
        rounds.append(np.column_stack((k * np.cos(q) + 0.018 * cos(phase), np.maximum(y + 0.008 * np.sin(q * 2 + phase * 2), thick), k * np.sin(q) + 0.018 * sin(phase))))
        cord.wrap(m, rounds[-1], thick, 0.74 + 0.05 * sin(phase))
    coils = np.vstack([catmull(loop, 3) for loop in rounds])
    # Darkness between the turns.
    Turned([(0.4, 0.004), (0.31, 0.22), (0.24, 0.2), (0.0, 0.15)]).draw(m, 16, "3a271f")
    # Teal cord keeps the coil from springing open.
    a = 0.72
    for slip in (-0.05, 0.0, 0.05):
        out = V(cos(a + slip), 0, sin(a + slip))
        ring = [(0.498, 0.04), (0.489, 0.1), (0.462, 0.17), (0.41, 0.246), (0.34, 0.335), (0.277, 0.33), (0.258, 0.26), (0.32, 0.16), (0.385, 0.05), (0.45, 0.013)]
        m.pipe([out * r + Y * y for r, y in ring], 0.0125, [TEALS[1] if y > 0.2 else TEALS[0] for _, y in ring], 4, closed=True)

    def under(p):
        """How far the coil or the ground is, and the way up out of it."""
        d = p[:, None] - coils[None]
        size = np.linalg.norm(d, axis=2)
        i = np.arange(len(p)), size.argmin(1)
        gap, out = size[i] - thick, d[i] / np.maximum(size[i], 1e-9)[:, None]
        low = p[:, 1] < gap
        return np.where(low, p[:, 1], gap), np.where(low[:, None], Y, out)

    # A round piece of netting, gathered so that it falls in folds.
    side = 0.112
    at = {(i + j, i - j): V((i + j) * side / 2**0.5, 0, (i - j) * side / 2**0.5) for i in range(-13, 14) for j in range(-13, 14)}
    keys = [k for k, q in at.items() if np.linalg.norm(q) < 0.93]
    index = {k: n for n, k in enumerate(keys)}
    edges = np.array([(index[u, v], index[q]) for u, v in keys for q in ((u + 1, v + 1), (u + 1, v - 1)) if q in index])
    flat = np.array([at[k] for k in keys])
    p = flat * 0.62 + Y * (0.5 + 0.09 * np.sin(flat[:, :1] * 12 + 1) * np.sin(flat[:, 2:] * 9)) + rng.normal(0, 0.014, flat.shape)
    p = drape(p, edges, side, 0.016, under, rest=side * 0.36)
    far = np.hypot(p[:, 0], p[:, 2])
    p[:, [0, 2]] *= np.minimum(1, 0.556 / np.maximum(far, 1e-9))[:, None]
    p[:, 1] = np.maximum(p[:, 1], 0.012)

    def lit(q):
        return blend(blend(TWINE[2], TWINE[0], float(smooth(-0.03, 0.12, q[1]))), TWINE[1], 0.8 * float(smooth(0.12, 0.36, q[1])))

    for a, b in edges:
        mid = (p[a] + p[b]) / 2
        gap, out = under(mid[None])
        # Bend the twine over a rope that would cut through it.
        pts = [p[a], mid + out[0] * (0.013 - gap[0]), p[b]] if gap[0] < 0.004 else [p[a], p[b]]
        m.pipe(pts, 0.0075, [lit(q) for q in pts], 3, caps=False)
    for q in p:
        a = rng.uniform(0, tau)
        m.lathe(q, [(0, -0.014), (0.0138, 0), (0, 0.014)], 3, tint(lit(q), 1.02), axis=unit(V(cos(a), 1.2, sin(a))), caps=False)
    ties = np.bincount(edges.ravel())
    hem = sorted((p[i] for i in np.flatnonzero(ties < 4)), key=lambda q: np.arctan2(q[0], q[2]))
    hem = np.array([q for i, q in enumerate(hem) if np.linalg.norm(q - hem[i - 1]) > 0.04])
    hem = catmull([*hem, hem[0]], 2)[:-1]
    m.pipe(hem, 0.0095, [blend(ROPE[0], ROPE[1], 0.3)] * len(hem), 3, closed=True)

    # The float line falls across the heap and settles on the net.
    plan = catmull([(0.52, 0, -0.12), (0.41, 0, 0.06), (0.3, 0, 0.2), (0.12, 0, 0.31), (-0.12, 0, 0.3), (-0.29, 0, 0.13), (-0.3, 0, -0.1), (-0.14, 0, -0.29), (0.08, 0, -0.33), (0.28, 0, -0.38), (0.44, 0, -0.34)], 8)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(plan, axis=0), axis=1))]
    gap = 0.05
    count = int(run[-1] / gap) + 1
    line = np.column_stack([np.interp(np.arange(count) * gap, run, plan[:, k]) for k in range(3)]) + Y * 0.52
    corks = np.arange(4, count - 3, 6)
    clear = np.full(count, 0.028)
    clear[corks] = 0.074
    line = drape(line, np.array([(i, i + 1) for i in range(count - 1)]), gap * 1.03, clear, under, rest=gap * 0.97, grip=1.0)
    for n, i in enumerate(corks):
        d = unit(line[i + 1] - line[i - 1])
        for k in (-1, 1):
            line[i + k] = line[i] + d * k * 0.075
        cork(m, line[i], d, ("d03a50", "f58d95", "9a2039") if n % 2 == 0 else ("f3b740", "ffe69c", "bd7f24"))
    m.pipe(line, 0.0105, [blend(ROPE[0], ROPE[1], 0.55 + 0.4 * float(smooth(0.1, 0.35, v[1]))) for v in line], 3)
    m.paint = cord
    return m


MODELS = {
    "wk-quay-bollard": {"bare": quay_bollard, "roped": partial(quay_bollard, True), "timber": timber_bollard},
    "wk-stone-bollard": {"dressed": dressed, "weathered": weathered, "cannon": cannon},
    "quay-capstan": {None: capstan},
    "wk-camp-hearth": {"lit": hearth, "cold": partial(hearth, False)},
    "wk-round-shield": {k: partial(round_shield, k) for k in FIELDS},
    "wk-marching-pack": {None: pack},
    "wk-bee-skep": {"hood": apiary, "pair": partial(apiary, True)},
    "wk-fishing-net": {None: fishing_net},
    "faceted-boulder": {None: boulder},
    "tw-river-cobble": {None: cobble},
    "pond-rock-ledge": {None: ledge},
    "bankside-stones": {None: bankside},
}

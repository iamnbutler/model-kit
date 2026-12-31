"""Turned brass, lamps and instruments for the garden, the quay and the observatory.

Metal is painted, not polished: a warm coat with a brown shadow in every groove
and a pale worn line along every edge. Lamps carry a light map for their glass.
"""

from functools import lru_cache, partial
from itertools import pairwise
from math import cos, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np
from boards import TownSheet, fibres, plain, plank
from mesh import Mesh, V, X, Y, Z, ao_factor, blend, rgb, rot, tint, unit
from PIL import Image
from shapely import Polygon, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from softform import catmull
from turned import Soft, Turned, curve, fillet, lay, mottle, ramp, skin, smooth, soften

# Coat, worn edge and shadow.
BRASS = ("e2a044", "ffe0a0", "7d431c")
PALE = ("f0c25e", "ffefbe", "9c5c24")
COPPER = ("b86a30", "eda562", "5a2a19")
IRON = ("464a5c", "848a9f", "1e202e")
BAND = ("35343f", "6d6c7c", "1a1821")
PLUM = ("57303f", "935c66", "2a1621")
TEAL = ("186c6e", "62b8a8", "0a3b44")
NAVY = ("23435e", "6c97b0", "101f33")
WOOD = ("8f4c2e", "d1935c", "45201a")
SAGE = ("5a8c7b", "a9cdb0", "27504f")


class Ware(Soft):
    """Soft shading where each part can bring its own smoothing angle."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.solid = {}

    def fit(self, part, at=(0, 0, 0), R=None, *, soft=60):
        """Add a finished part. Its paint marks already carry their own normals."""
        start = len(self.faces)
        body = [f[3] is None for f in part.faces]
        soften(part, soft)
        self.put(part, V(*at), R)
        self.solid.update({start + i: b for i, b in enumerate(body)})
        return self

    def shade(self):
        body = [self.solid.get(i, f[3] is None) for i, f in enumerate(self.faces)]
        soften(self, self.soft)
        if not self.ao:
            return self
        at = np.r_[0, np.cumsum([len(f[0]) for f in self.faces])]
        p, n = np.vstack([f[0] for f in self.faces]), np.vstack([f[3] for f in self.faces])
        tri = [(i, i + k, i + k + 1) for i, f, s in zip(at, self.faces, body) if s for k in range(1, len(f[0]) - 1)]
        dim = ao_factor(p, n / np.linalg.norm(n, axis=1, keepdims=True), np.array(tri), self.ao)
        for i, f in zip(at, self.faces):
            f[1][:] = f[1] * dim[i : i + len(f[0])]
        self.ao = 0
        return self


# Metal


def near(a, at, width):
    """A soft band around one bearing."""
    return np.exp(-((((a - at + pi) % tau - pi) / width) ** 2))


def rich(c, light=1.07, depth=1.14):
    """A lighter tone that keeps its colour. Mixing in white would turn brass pink."""
    c = rgb(c)
    grey = c @ (0.3, 0.59, 0.11)
    return np.clip((grey + (c - grey) * depth) * light, 0, 255)


def coat(tone, p, n, worn=0.0, *, shine=0.34, seed=0, size=1.0, rough=0.06):
    """Paint metal by the way it faces, in world directions, with a light down one side."""
    base, lit, deep = tone
    flat = np.hypot(n[..., 0], n[..., 2]) ** 2
    a = np.arctan2(n[..., 0], n[..., 2])
    c = ramp(n[..., 1], [(-1, blend(base, deep, 0.72)), (-0.35, blend(base, deep, 0.32)), (0.2, base), (1, rich(base))])
    c = lay(c, blend(rich(base), lit, 0.6), shine * flat * (near(a, -0.62, 0.52) + 0.55 * near(a, 1.5, 0.3)))
    c = lay(c, deep, shine * flat * (0.4 * near(a, 0.7, 0.5) + 0.7 * near(a, -2.5, 0.95)))
    c = lay(c, lit, 0.82 * np.clip(worn, 0, 1))
    c = lay(c, deep, 0.84 * np.clip(-np.asarray(worn), 0, 1))
    return c * (1 + rough * mottle(np.asarray(p) / size, 5, seed))[..., None]


def wear(p):
    """How far each ring of a profile stands proud, or sits in a groove, from 1 to -1.

    A ring beside a long run is toned down, because its paint spreads to the next ring.
    """
    d = np.diff(p, axis=0)
    run = np.linalg.norm(d, axis=1)
    turn = (np.diff(np.arctan2(d[:, 1], d[:, 0])) + pi) % tau - pi
    reach = np.clip(0.13 * run.sum() / np.maximum(run[1:], run[:-1]), 0.28, 1)
    return np.r_[0, np.clip(turn / 0.5, -1, 1) * reach, 0]


def edged(points, r=0.004, steps=1, hold=2.6):
    """Round a profile's corners and keep the worn paint close to them on the longer runs."""
    q = fillet(points, r, steps)
    hold = hold * np.max(r)
    out = [q[0]]
    for a, b in pairwise(q):
        d = np.linalg.norm(b - a)
        if hold and d > 6 * hold:
            out += [a + (b - a) * hold / d, b - (b - a) * hold / d]
        out.append(b)
    return np.array(out)


def bead(r, y, h, out):
    """A half-round moulding on a wall of radius r, centred at height y."""
    return [(r - out * 0.4, y - h / 2), (r + out * 0.72, y - h * 0.36), (r + out, y), (r + out * 0.72, y + h * 0.36), (r - out * 0.4, y + h / 2)]


def stand(axis):
    """Axes for a part turned about any line. Its zero bearing faces up."""
    d = unit(axis)
    if d[1] > 0.9999:
        return np.eye(3)
    z = Y - d * d[1] if abs(d[1]) < 0.98 else Z - d * d[2]
    z = unit(z)
    return np.column_stack((np.cross(d, z), d, z))


def spun(m, profile, tone, n=32, *, at=(0, 0, 0), axis=Y, seed=0, lo=0.0, hi=1.0, shape=None, marks=None, soft=60, shine=0.34, size=1.0, edge=1.0, paint=None):
    """Turn a part about an axis and paint it. marks(part, form) adds brush marks and ornament."""
    form, R = Turned(profile, shape), stand(axis)
    worn, part = wear(form.p) * edge, Mesh()

    def colour(a, s, p, q):
        c = coat(tone, p + V(*at), q @ R.T, np.interp(s, form.s, worn), shine=shine, seed=seed, size=size)
        return paint(c, a, s, p, q) if paint else c

    form.draw(part, n, colour, lo, hi)
    if marks:
        marks(part, form)
    m.fit(part, at, R, soft=soft)
    return form


def rod(m, path, r, tone, n=8, *, steps=0, closed=False, squash=1.0, side=None, ends=True, seed=0, shine=0.34, size=1.0, paint=None):
    """A bent bar with domed ends. r may run through several radii along the path."""
    path = np.array(path, float)
    if steps:
        path = catmull(np.vstack((path, path[:1])) if closed else path, steps)
        path = path[:-1] if closed else path
    k = len(path)
    r = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(k, float(r))
    if closed:
        along = np.roll(path, -1, axis=0) - np.roll(path, 1, axis=0)
    else:
        along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    u = np.array(side, float) if side is not None else np.cross(along[0], X if abs(along[0][0]) < 0.8 else Z)
    a = np.arange(n) * tau / n
    rows, norms, t = [], [], []
    for i, (p, d) in enumerate(zip(path, along)):
        u = unit(u - d * (u @ d))
        w = np.cross(d, u)
        ring = u * np.cos(a)[:, None] + w * np.sin(a)[:, None] * squash
        rows.append(p + ring * r[i])
        norms.append(u * np.cos(a)[:, None] + w * np.sin(a)[:, None] / squash)
        t.append(i / max(k - 1, 1))
    rows, norms = np.array(rows), np.array(norms)
    norms /= np.linalg.norm(norms, axis=2)[..., None]
    if closed:
        rows, norms = np.concatenate((rows, rows[:1])), np.concatenate((norms, norms[:1]))
        t.append(1.0)
    elif ends:
        for end in (0, -1):
            d = along[end] * (1 if end else -1)
            c, ring = path[end], rows[end] - path[end]
            caps = [(c + d * r[end] * 0.42 + ring * 0.8, norms[end] + d * 0.8), (c + d * r[end] * 0.66 + ring * 0.0, norms[end] * 0 + d)]
            for q, v in caps:
                rows = np.concatenate((rows, q[None])) if end else np.concatenate((q[None], rows))
                v = v / np.linalg.norm(v, axis=1)[:, None]
                norms = np.concatenate((norms, v[None])) if end else np.concatenate((v[None], norms))
                t = [*t, t[-1]] if end else [t[0], *t]
    c = coat(tone, rows, norms, shine=shine, seed=seed, size=size)
    if paint:
        c = paint(c, np.array(t)[:, None] * np.ones(n), rows, norms)
    part = Mesh()
    skin(part, rows, np.clip(c, 0, 255))
    m.fit(part, soft=85)
    return path


def bar(m, path, tall, thick, tone, *, up=Y, bevel=0.22, seed=0, shine=0.3, size=1.0, ends=True):
    """A forged flat bar with worn chamfers. tall and thick may run through several sizes along it."""
    path = np.array(path, float)
    k = len(path)
    t = np.linspace(0, 1, k)
    tall, thick = (np.interp(t, np.linspace(0, 1, len(v)), v) if np.ndim(v) else np.full(k, float(v)) for v in (tall, thick))
    along = np.gradient(path, axis=0)
    rows = []
    for p, d, h, w in zip(path, along, tall, thick):
        d = unit(d)
        v = unit(np.array(up, float) - d * (d @ up))
        u, c = np.cross(v, d), bevel * min(h, w)
        rows.append([p + u * x + v * y for x, y in ((w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c), (-w / 2 + c, -h / 2), (w / 2 - c, -h / 2))])
    part = Mesh()
    for i in range(k - 1):
        for j in range(8):
            q = [rows[i][j], rows[i][(j + 1) % 8], rows[i + 1][(j + 1) % 8], rows[i + 1][j]]
            n = unit(np.cross(q[1] - q[0], q[3] - q[0]))
            out = np.mean(q, axis=0) - (path[i] + path[i + 1]) / 2
            n = n if n @ out > 0 else -n
            c = coat(tone, np.array(q), np.broadcast_to(n, (4, 3)), 0.75 * (j % 2), shine=shine, seed=seed, size=size)
            part.face(q, np.clip(c, 0, 255), n)
    if ends:
        for i, d in ((0, path[0] - path[1]), (-1, path[-1] - path[-2])):
            part.face(rows[i], tint(tone[0], 0.94), d)
    m.fit(part, soft=28)


def plate(m, outline, thick, tone, *, at=(0, 0, 0), R=None, bevel=0.004, seed=0, holes=(), size=1.0):
    """A sheet cut to any outline in local XY, with a worn bevel round both faces."""
    whole = orient(Polygon(outline, holes).buffer(0), 1.0)
    face = whole.buffer(-bevel, join_style="mitre")
    part, R = Mesh(), np.eye(3) if R is None else R

    def paint(points, n, worn=0.0):
        return np.clip(coat(tone, np.array(points), np.broadcast_to(R @ n, (len(points), 3)), worn, shine=0.25, seed=seed, size=size), 0, 255)

    for side in (1, -1):
        z = side * thick / 2
        for piece in getattr(face, "geoms", [face]):
            for tri in constrained_delaunay_triangles(piece).geoms:
                p = [V(x, y, z) for x, y in list(tri.exterior.coords)[:3]]
                part.face(p, paint(p, Z * side), Z * side)
    for loop in (whole.exterior, *whole.interiors):
        ring = np.array(loop.coords)[:-1]
        k = len(ring)
        d = np.roll(ring, -1, axis=0) - ring
        d /= np.linalg.norm(d, axis=1)[:, None]
        out = np.column_stack((d[:, 1], -d[:, 0]))
        back = np.roll(out, 1, axis=0)
        inner = ring - (out + back) / (1 + (out * back).sum(1))[:, None].clip(0.35) * bevel
        for i in range(k):
            j, n = (i + 1) % k, V(*out[i], 0)
            wall = [V(*ring[i], -thick / 2 + bevel), V(*ring[j], -thick / 2 + bevel), V(*ring[j], thick / 2 - bevel), V(*ring[i], thick / 2 - bevel)]
            part.face(wall, paint(wall, n), n)
            for side in (1, -1):
                z = side * thick / 2
                lip = [V(*ring[i], z - side * bevel), V(*ring[j], z - side * bevel), V(*inner[j], z), V(*inner[i], z)]
                w = unit(n + Z * side)
                part.face(lip, paint(lip, w, 0.8), w)
    m.fit(part, at, R, soft=26)


def stud(m, at, out, r, tone=PALE, n=8, *, slot=False, tall=0.62):
    """A domed rivet, or a set screw with its slot."""
    part = Mesh()
    base, lit, deep = tone
    part.lathe(V(0, 0, 0), [(r, 0, deep), (r * 0.93, r * tall * 0.45, base), (r * 0.6, r * tall * 0.86, lit), (0.0, r * tall, lit)], n, base, axis=Z, caps=False)
    if slot:
        h = r * tall * 1.02
        part.face([V(-r * 0.62, -r * 0.11, h * 0.94), V(r * 0.62, -r * 0.11, h * 0.94), V(r * 0.62, r * 0.11, h * 0.94), V(-r * 0.62, r * 0.11, h * 0.94)], deep, Z, norm=Z)
    out = unit(out)
    side = unit(np.cross(Y if abs(out[1]) < 0.9 else X, out))
    m.fit(part, at, np.column_stack((side, np.cross(out, side), out)), soft=80)


def lathe_marks(part, form, s0, s1, count, tones, width, lift, seed=0):
    """Fine brush marks left around a turned wall."""
    rng = Random(seed)
    for _ in range(count):
        a, s, d = rng.uniform(0, tau), rng.uniform(s0, s1), rng.uniform(0.5, 1.6)
        form.stroke(part, [(a, s), (a + d / 2, s + rng.uniform(-0.002, 0.002)), (a + d, s)], width * rng.uniform(0.6, 1.3), rng.choice(tones), lift, steps=4)


# Glass

PANE = (112, 184)  # Pixels across and up one bay of glass.


class Picture:
    def __init__(self, im):
        self.im = im

    def image(self):
        return self.im


class Glazing:
    """The painted sheet for a lamp and the light map that goes with it.

    Plain paint sits at the white corner, or on the timber sheet's swatch when
    the lamp has woodwork. One bay of glass lies to the right.
    """

    def __init__(self, timber=False, **kw):
        self.left = 272 if timber else 24
        w, h = self.left + PANE[0] + 8, 256 if timber else PANE[1] + 16
        colour, glow = bay(**kw)
        sheet, dark = Image.new("RGB", (w, h), "white"), Image.new("RGB", (w, h), "black")
        if timber:
            sheet.paste(TownSheet.image().convert("RGB"), (0, 0))
        for im, art in ((sheet, colour), (dark, glow)):
            # Bleed the edges so that small sizes don't pick up the border.
            im.paste(art.resize((PANE[0] + 16, PANE[1] + 16)), (self.left - 8, 0))
            im.paste(art, (self.left, 8))
        self.sheet, self.light = sheet.quantize(240, dither=Image.Dither.NONE), Picture(dark.quantize(128, dither=Image.Dither.NONE))

    def image(self):
        return self.sheet

    def uv(self, u, v):
        """Pixel position on the bay. v runs up the glass."""
        return self.left + 0.5 + u * (PANE[0] - 1), 8.5 + (1 - v) * (PANE[1] - 1)


@lru_cache(None)
def bay(*, candle=True, heart=0.44, spread=1.0, wide=1.0, high=1.0, seed=3):
    """Warm glass with a flame behind it. Returns the colour and the light it gives.

    wide keeps the flame round on a narrow pane, and high makes it taller.
    """
    k = 3
    w, h = PANE[0] * k, PANE[1] * k
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x + 0.5) / w * 2 - 1, 1 - (y + 0.5) / h
    haze = mottle(np.stack([u * 1.3, v * 2.6, 0 * u], axis=-1), 1.0, seed)
    drag = mottle(np.stack([u * 5.0, v * 1.1, 0 * u + 4], axis=-1), 1.0, seed + 1)
    d = np.hypot(u / (1.02 * spread), (v - heart) / 0.62) + 0.1 * haze + 0.035 * drag
    c = ramp(d, [(0.05, "ffe28e"), (0.32, "ffc555"), (0.62, "f8a335"), (0.92, "df7820"), (1.2, "ad4e19"), (1.5, "7a3216")])
    g = ramp(d, [(0.05, "ffd67c"), (0.32, "e79c3c"), (0.62, "b2611c"), (0.92, "71330d"), (1.2, "371506"), (1.5, "190903")])

    def over(mask, tone, light):
        nonlocal c, g
        c, g = lay(c, tone, mask), lay(g, light, mask)

    def tongue(foot, tip, wide, lean, soft):
        t = np.clip((v - foot) / (tip - foot), 0, 1)
        half = wide * np.sin(pi * t**0.62) * (1 - t) ** 0.18
        off = np.abs(u - lean * np.sin(pi * t * 0.9) * t) - half
        return smooth(soft, -soft, off) * (v > foot) * (v < tip)

    if candle:
        lip = 0.215 + 0.018 * np.cos(u / wide * 9) - 0.05 * u / wide
        wax = smooth(0.235, 0.205, np.abs(u) / wide) * smooth(lip + 0.008, lip - 0.008, v)
        over(wax, "f0b768", "a65f22")
        over(wax * smooth(0.02, 0.2, u), "d18740", "7a4015")
        over(wax * smooth(lip - 0.05, lip, v), "ffe3a4", "e6a850")
        over(smooth(0.03, 0.015, np.abs(u) / wide) * (v > 0.2) * (v < 0.285), "5a2b17", "2a1006")
    foot = 0.26 if candle else heart - 0.2 * high
    over(0.85 * tongue(foot - 0.02, foot + 0.4 * high, 0.27 * wide, 0.1, 0.07), "ffcf5e", "f7b246")
    over(tongue(foot, foot + 0.34 * high, 0.185 * wide, 0.1, 0.035), "ffe98f", "ffd873")
    over(tongue(foot + 0.02, foot + 0.24 * high, 0.115 * wide, 0.06, 0.035), "fffbe0", "fff2c4")
    # A pair of brushed glints, and the shade of the frame.
    for at, wide, lo, hi in ((-0.62, 0.075, 0.56, 0.9), (-0.42, 0.03, 0.66, 0.93)):
        q = np.abs(u - at - (v - 0.7) * 0.55) - wide * smooth(lo, lo + 0.08, v) * smooth(hi, hi - 0.08, v)
        over(0.5 * smooth(0.02, -0.02, q) * (v > lo) * (v < hi), "fff0bd", "e9b765")
    rim = np.maximum(smooth(0.86, 1.0, np.abs(u)), np.maximum(smooth(0.06, 0.0, v), smooth(0.93, 1.0, v)))
    over(0.55 * rim, "8a3c17", "2c1005")
    out = [Image.fromarray(np.clip(q, 0, 255).astype("uint8")).resize(PANE, Image.Resampling.LANCZOS) for q in (c, g)]
    return tuple(out)


GLOW = (1.0, 0.86, 0.62)


def corners(n, r, y, turn=0.0):
    """The corners of an even-sided ring, by bearing from +Z towards +X."""
    a = np.arange(n) * tau / n + turn
    return np.stack([r * np.sin(a), np.full(n, float(y)), r * np.cos(a)], axis=-1)


def facet(part, tone, p, n, worn=0.0, *, seed=0, size=1.0, shade=1.0, shine=0.26):
    """One flat face in the metal's colours."""
    n = unit(n)
    part.face(p, np.clip(coat(tone, np.array(p), np.broadcast_to(n, (len(p), 3)), worn, shine=shine, seed=seed, size=size) * shade, 0, 255), n)


def glazed(m, n, foot, head, tone, *, at=(0, 0, 0), turn=0.0, frame=0.016, rail=None, sink=0.01, cut=0.0035, bars=(0.6,), bar_tone=BRASS, bar=0.0045, seed=0, grain=False):
    """A lamp body with a mitred frame to every side. foot and head are (corner radius, height).

    bars gives the heights of the glazing bars, as shares of the glass.
    """
    part, glass, at = Mesh(), Mesh(), V(*at)
    lo, hi = corners(n, *foot, turn), corners(n, *head, turn)
    rail = rail or frame * 1.15
    for i in range(n):
        j = (i + 1) % n
        A, B, C, D = lo[i], lo[j], hi[j], hi[i]
        across = unit(B - A)
        N = unit(np.cross(across, (C + D) / 2 - (A + B) / 2))
        A, B, C, D = A + across * cut, B - across * cut, C - across * cut, D + across * cut
        tall = np.linalg.norm((C + D - A - B) / 2)

        def on(u, v, back=0.0):
            return A * (1 - u) * (1 - v) + B * u * (1 - v) + C * u * v + D * (1 - u) * v - N * back

        def side(v):
            return frame / np.linalg.norm(on(1, v) - on(0, v))

        v0, v1 = rail / tall, 1 - rail / tall
        inner = [(side(v0), v0), (1 - side(v0), v0), (1 - side(v1), v1), (side(v1), v1)]
        outer = [(0, 0), (1, 0), (1, 1), (0, 1)]
        for k in range(4):
            l = (k + 1) % 4
            q = [on(*outer[k]), on(*outer[l]), on(*inner[l]), on(*inner[k])]
            facet(part, tone, q, N, np.array([0.5, 0.5, 0.0, 0.0]), seed=seed + k, shade=(0.97, 1.03, 1.0, 1.06)[k])
            if grain:
                part.faces[-1][2][:] = fibres(np.array(q), N, across if k % 2 == 0 else np.cross(N, across), 420, i * 3.1 + k)
            # Lamplight catches the inside of the frame.
            q = [on(*inner[k]), on(*inner[l]), on(*inner[l], sink), on(*inner[k], sink)]
            mid = on(0.5, 0.5) - (q[0] + q[1]) / 2
            part.face(q, [tint(tone[0], 0.8)] * 2 + [blend(tone[0], "e08a34", 0.62)] * 2, mid)
        # The arris between two frames, rubbed pale.
        E, F = lo[j] + unit(lo[(j + 1) % n] - lo[j]) * cut, hi[j] + unit(hi[(j + 1) % n] - hi[j]) * cut
        facet(part, tone, [B, E, F, C], unit(V(lo[j][0], 0, lo[j][2])), 0.85, seed=seed)
        us, vs = (0, 0.5, 1), (0, 0.33, 0.66, 1)

        def pane(u, v):
            u0 = inner[0][0] + (inner[3][0] - inner[0][0]) * v
            return u0 + u * (1 - 2 * u0), v0 + v * (v1 - v0)

        for (a, b), (c, d) in ((x, y) for x in pairwise(us) for y in pairwise(vs)):
            spot = [(a, c), (b, c), (b, d), (a, d)]
            glass.face([on(*pane(u, v), sink * 0.92) for u, v in spot], "ffffff", N, uv=[m.paint.uv(u, v) for u, v in spot], norm=N)
        for v in bars:
            v, high = v0 + v * (v1 - v0), bar / tall
            strip(part, bar_tone, [on(side(v), v - high), on(1 - side(v), v - high), on(1 - side(v), v + high), on(side(v), v + high)], N, sink * 0.6, sink)
    m.fit(part, at, soft=20)
    m.fit(glass, at)


def globe(m, profile, bays, per, *, at=(0, 0, 0), turn=0.0, rings=None):
    """Round glass. The painted bay repeats between the bars of its cage. rings shades each ring."""
    form, part = Turned(profile), Mesh()
    s, n = form.s, bays * per
    for i in range(len(s) - 1):
        for j in range(n):
            q = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
            a = [turn + x * tau / n for x, _ in q]
            p = [form.point(b, s[y]) for b, (_, y) in zip(a, q)]
            norm = [form.normal(b, s[y]) for b, (_, y) in zip(a, q)]
            uv = [m.paint.uv((j % per + (x - j)) / per, s[y]) for x, y in q]
            part.face(p, [tint("ffffff", rings[y] if rings else 1) for _, y in q], norm[0], uv=uv, norm=norm)
    m.fit(part, at)
    return form


def spiral(centre, r0, r1, start, sweep, n=12):
    """Points of a scroll in the plane of Z and Y, wound about a centre."""
    t = np.linspace(0, 1, n)
    r, a = r0 + (r1 - r0) * t, start + sweep * t
    return [V(centre[0], centre[1] + q * sin(b), centre[2] + q * cos(b)) for q, b in zip(r, a)]


def strip(part, tone, q, N, top, foot):
    """A glazing bar: a pale face, with a shaded return to the glass above and below."""
    q = [p - N * top * 0.35 for p in q]
    facet(part, tone, q, N, 0.3)
    for a, b, c in ((q[0], q[1], q[3]), (q[2], q[3], q[1])):
        part.face([a, b, b - N * foot, a - N * foot], [tint(tone[0], 0.72)] * 2 + [blend(tone[0], "c9742a", 0.45)] * 2, a - c)


def prism(m, n, profile, tone, *, at=(0, 0, 0), turn=0.0, cut=0.004, seed=0, edge=1.0, size=1.0, grain=None, soft=24, shine=0.26):
    """An even-sided form with rubbed corners. grain runs up or around the sides when it's timber."""
    p = np.asarray(profile, float)
    worn, part = wear(p) * edge, Mesh()
    rings = []
    for r, y in p:
        q = corners(n, r, y, turn)
        k = min(cut, r * 0.3)
        along = [unit(q[(i + 1) % n] - q[i]) if r > 1e-6 else V(0, 0, 0) for i in range(n)]
        rings.append([(q[i] + along[i] * k, q[(i + 1) % n] - along[i] * k) for i in range(n)])
    for a, b, wa, wb in zip(rings, rings[1:], worn, worn[1:]):
        for i in range(n):
            j = (i + 1) % n
            for k, q in enumerate(([a[i][0], a[i][1], b[i][1], b[i][0]], [a[i][1], a[j][0], b[j][0], b[i][1]])):
                w = [wa, wa, wb, wb]
                keep = [x for x in range(4) if x == 0 or np.linalg.norm(q[x] - q[x - 1]) > 1e-6]
                if len(keep) > 3 and np.linalg.norm(q[3] - q[0]) < 1e-6:
                    keep = keep[:3]
                if len(keep) < 3:
                    continue
                q, w = [q[x] for x in keep], np.array([w[x] for x in keep])
                f = np.cross(q[1] - q[0], q[-1] - q[0])
                if np.linalg.norm(f) < 1e-10:
                    continue
                facet(part, tone, q, f, np.clip(w + 0.7 * k * edge, -1, 1), seed=seed + i, size=size, shine=shine)
                if grain and k == 0:
                    line = unit(b[i][0] + b[i][1] - a[i][0] - a[i][1]) if grain == "up" else unit(a[i][1] - a[i][0]) if np.linalg.norm(a[i][1] - a[i][0]) > 1e-6 else unit(b[i][1] - b[i][0])
                    part.faces[-1][2][:] = fibres(np.array(q), unit(f), line, 420, i * 2.3 + seed)
    m.fit(part, at, soft=soft)


def slots(m, form, count, y0, y1, wide, *, at=(0, 0, 0), tone="1d1620", glow="b4561c", lift=0.0008, turn=0.0):
    """Vent slots around a turned drum, with a little lamplight at the bottom."""
    part = Mesh()
    s0, s1 = form.height(y0), form.height(y1)
    r = np.interp(s0, form.s, form.p[:, 0])
    for i in range(count):
        a, w = i * tau / count + turn, wide / 2 / r
        q = [(a - w, s0), (a + w, s0), (a + w, s1), (a - w, s1)]
        part.face([form.point(*k, lift) for k in q], [glow, glow, tone, tone], form.normal(a, s0), norm=[form.normal(*k) for k in q])
    m.fit(part, at)


# Bell


def band_on(form, y, width, out, lo=0.0, hi=1.0, *, fine=False):
    """Profile of a half-round band that follows a turned wall. A fine one is a single ridge."""
    s, span = form.height(y, lo, hi), np.linalg.norm(np.diff(form.p, axis=0), axis=1).sum()

    def at(t):
        return np.array([np.interp(t, form.s, form.p[:, k]) for k in (0, 1)])

    shape = ((-1, -0.1), (0, 1), (1, -0.1)) if fine else ((-1, -0.22), (-0.64, 0.76), (0, 1), (0.64, 0.76), (1, -0.22))
    rows = []
    for u, v in shape:
        t = np.clip(s + u * width / 2 / span, 0, 1)
        d = at(min(t + 0.002, 1)) - at(max(t - 0.002, 0))
        d /= np.linalg.norm(d)
        rows.append(at(t) + np.array([d[1], -d[0]]) * out * v)
    return rows


def diamond(m, form, a, y, wide, tall, out, tone, lo=0.0):
    """A cast lozenge standing proud of a turned wall, scribed around a low pyramid."""
    r = np.interp(form.height(y, lo), form.s, form.p[:, 0])
    base, lit, deep = tone

    def ring(k, lift):
        return [form.point(a + u * k * wide / 2 / r, form.height(y + v * k * tall / 2, lo), lift) for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))]

    rings = [ring(1.0, -0.2 * out), ring(0.88, 0.62 * out), ring(0.74, 0.68 * out), ring(0.66, 0.5 * out), ring(0.58, 0.62 * out)]
    # Light falls from the upper left, as it does on the rest of the kit.
    facing = (0.86, 0.78, 1.0, 1.1), (1.06, 1.0, 1.04, 1.1), (0.72, 0.72, 0.72, 0.72), (0.8, 0.8, 0.8, 0.8), (0.93, 0.82, 1.0, 1.12)
    heart, w = form.point(a, form.height(y, lo), 1.05 * out), form.normal(a, form.height(y, lo))
    part = Mesh()
    for k, low in enumerate(rings):
        high = rings[k + 1] if k < 4 else [heart] * 4
        for i in range(4):
            j = (i + 1) % 4
            c = [tint(blend(base, lit, 0.55) if k == 1 else base, facing[k][i])] * 4
            if k == 0:
                c[:2] = [blend(base, deep, 0.5)] * 2
            p = [low[i], low[j], high[j], high[i]]
            part.face(p[:3] if k == 4 else p, c[:3] if k == 4 else c, w)
    m.fit(part, soft=12)


def bell():
    """A tower bell with its canons bolted to a forged yoke, which seats in the beam above it."""
    m = Ware(ao=0.12, rough=0.54)
    tone = ("e49c36", "ffdc8c", "7a3f18")
    inside = [(0.0, 1.17), (0.3, 1.12), (0.47, 0.95), (0.54, 0.68), (0.66, 0.31), (0.835, 0.018)]
    lip = [(0.85, 0.0), (0.876, 0.003)]
    wall = curve([(0.895, 0.018), (0.903, 0.046), (0.89, 0.09), (0.83, 0.18), (0.752, 0.29), (0.68, 0.425), (0.63, 0.575), (0.606, 0.74), (0.59, 0.9), (0.548, 1.03), (0.46, 1.14), (0.33, 1.213), (0.17, 1.247)], 2)
    form = Turned(np.vstack((inside, lip, wall)))
    outer = form.s[len(inside)]
    worn = wear(form.p) * 0.25

    def bronze(a, s, p, q):
        c = coat(tone, p, q, np.interp(s, form.s, worn), shine=0.42, seed=3, size=1.3, rough=0.08)
        y = p[..., 1]
        # Deeper where the waist turns in and under the shoulder, dark within.
        c = lay(c, tone[2], 0.3 * smooth(0.66, 0.4, y) * smooth(0.14, 0.34, y))
        c = lay(c, tone[2], 0.26 * smooth(0.88, 0.99, y) * smooth(1.1, 1.0, y))
        c = lay(c, "6b351b", 0.78 * (s < outer))
        return lay(c, "3a1c1b", 0.7 * (s < outer) * smooth(0.25, 0.95, y))

    part, n = Mesh(), 48
    form.draw(part, n, bronze)
    lathe_marks(part, form, form.height(0.12, outer), form.height(1.15, outer), 18, ("f0b050", "eba545", "d48f36"), 0.0095, 0.0045, 4)
    m.fit(part, soft=60)
    for y, w, out in ((0.048, 0.074, 0.013), (0.196, 0.062, 0.031), (0.362, 0.062, 0.029), (1.012, 0.066, 0.031)):
        spun(m, band_on(form, y, w, out, outer), PALE, n, size=1.6, edge=0.4)
    for y in (0.578, 0.61, 0.866, 0.898):
        # Scribed lines above and below the frieze.
        spun(m, band_on(form, y, 0.013, 0.0045, outer, fine=True), ("f3bd58", "ffe09a", "a9641f"), n, shine=0.2, edge=0.7)
    for i in range(12):
        a, b = i * tau / 12, (i + 0.5) * tau / 12
        diamond(m, form, a, 0.737, 0.224, 0.222, 0.04, PALE, outer)
        s = form.height(0.737, outer)
        stud(m, form.point(b, s, -0.002), form.normal(b, s), 0.02, PALE, 7)
    spun(m, [(0.2, 1.236), (0.18, 1.264), (0.125, 1.278), (0.104, 1.31), (0.0, 1.32)], tone, 20, seed=2)
    for i in range(4):
        d = V(sin((i + 0.5) * tau / 4), 0, cos((i + 0.5) * tau / 4))
        rod(m, [d * r + Y * y for r, y in ((0.262, 1.2), (0.276, 1.27), (0.24, 1.345), (0.16, 1.372), (0.06, 1.352))], [0.037, 0.034, 0.031, 0.031, 0.034], tone, 7, steps=2, ends=False)
    spun(m, [(0.092, 1.288), (0.104, 1.298), (0.104, 1.322), (0.086, 1.338), (0.066, 1.36), (0.062, 1.44), (0.078, 1.472), (0.11, 1.486), (0.118, 1.496), (0.118, 1.547), (0.0, 1.547)], IRON, 20, edge=0.6)
    rod(m, [(-0.104, 1.418, 0), (0.104, 1.418, 0)], 0.021, IRON, 7, ends=False)
    for s in (-1, 1):
        spun(m, [(0.015, 0), (0.036, 0), (0.036, 0.018), (0.024, 0.03), (0.0, 0.032)], PALE, 10, at=(s * 0.096, 1.418, 0), axis=X * s, edge=0.5)
    # The clapper hangs from a staple in the crown.
    rod(m, [(0, 1.165, 0), (0, 0.22, 0)], [0.021, 0.032], IRON, 7, ends=False)
    spun(m, curve([(0.0, 0.032), (0.03, 0.045), (0.074, 0.11), (0.1, 0.18), (0.08, 0.245), (0.034, 0.285)], 2), IRON, 14)
    return m


# Finial


def crescent():
    """A gilt moon and star on a turned spindle. The star rides on a pin between the horns."""
    m = Ware(ao=0.07, rough=0.54)
    spun(m, edged([(0.0, 0.0), (0.346, 0.0), (0.353, 0.016), (0.353, 0.05), (0.325, 0.076), (0.298, 0.08), (0.286, 0.1), (0.2, 0.1)], [0, 0.007, 0.012, 0.014, 0.007, 0.006, 0.006, 0], 2), COPPER, 48, seed=1)

    def lobes(a, r, y):
        k = smooth(0.11, 0.14, y) * smooth(0.36, 0.2, y)
        return r * (1 - 0.055 * k * (1 - np.abs(np.cos(5 * a)) ** 0.7)), y

    body = curve([(0.232, 0.096), (0.238, 0.118), (0.216, 0.15), (0.172, 0.206), (0.128, 0.29), (0.1, 0.372), (0.088, 0.43)], 2)
    spun(m, body, BRASS, 60, shape=lobes, seed=2, shine=0.42)
    spun(m, edged([(0.08, 0.418), (0.104, 0.424), (0.11, 0.438), (0.104, 0.452), (0.045, 0.458)], 0.005), PALE, 28, edge=0.5)
    spun(m, curve([(0.05, 0.45), (0.07, 0.478), (0.078, 0.51), (0.066, 0.545), (0.042, 0.566)], 2), COPPER, 28, seed=4)
    spun(m, [(0.032, 0.559), (0.052, 0.564), (0.052, 0.576), (0.032, 0.581)], PALE, 24, edge=0.6)
    spun(m, [(0.035, 0.56), (0.037, 0.7), (0.031, 0.885)], COPPER, 24, seed=5)
    for y in (0.7, 0.722):
        spun(m, bead(0.034, y, 0.02, 0.009), PALE, 24, edge=0.5)
    spun(m, edged([(0.03, 0.83), (0.042, 0.842), (0.044, 0.862), (0.036, 0.876), (0.054, 0.905), (0.06, 0.935), (0.05, 0.94), (0.0, 0.93)]), BRASS, 24, edge=0.8)
    # The moon swells to a raised spine between two rolled edges.
    c, big, small, shift = V(0, 1.248, 0), 0.353, 0.287, 0.136
    horn = np.arctan2(0.272, 0.225)
    rows, tones = [], []
    section = [(-1, 0), (-0.9, 0.62), (-0.7, 0.86), (-0.52, 0.68), (0.05, 1.0), (0.55, 0.68), (0.72, 0.86), (0.9, 0.62), (1, 0)]
    section += [(u, -z) for u, z in section[-2:0:-1]]
    worn = [0.9, 0.7, 0.35, -0.85, 0.05, -0.85, 0.35, 0.7]
    worn = [*worn, 0.9, *worn[:0:-1]]
    for t in np.linspace(-1, 1, 33):
        a = pi + t * (pi - horn) * 0.998
        d = V(cos(a), sin(a), 0)
        # Where the ray from the outer centre meets the inner bite.
        b = d[0] * shift
        r = b + sqrt(max(b * b - shift**2 + small**2, 0))
        r = min(r, big - 0.006)
        half, mid = (big - r) / 2 * (abs(t) < 1), (big + r) / 2
        deep = 0.036 * min(1, half / 0.1) ** 0.6
        ring = np.array([c + d * (mid + half * u) + Z * deep * z for u, z in section])
        out = np.array([d * u * 0.9 + Z * (z if abs(z) > 0.01 else 0) * 0.8 for u, z in section])
        out /= np.linalg.norm(out, axis=1)[:, None]
        rows.append(ring)
        tones.append(coat(BRASS, ring, out, np.array(worn), seed=6, shine=0.2))
    part = Mesh()
    skin(part, np.array(rows), np.clip(tones, 0, 255))
    m.fit(part, soft=50)
    rod(m, [(-0.17, 1.264, 0), (0.09, 1.264, 0)], 0.0095, BRASS, 8, ends=False)
    spun(m, [(0.011, 0), (0.022, 0.006), (0.022, 0.016), (0.011, 0.024)], PALE, 12, at=(-0.158, 1.264, 0), axis=X, edge=0.5)
    star = V(0.167, 1.264, 0)
    tips = [V(cos(a) * r, sin(a) * r, 0) for a, r in zip(np.arange(8) * pi / 4, (0.112, 0.05, 0.146, 0.05, 0.112, 0.05, 0.146, 0.05))]
    part = Mesh()
    for side in (1, -1):
        hub = Z * 0.036 * side
        for i in range(8):
            a, b = tips[i], tips[(i + 1) % 8]
            n = unit(np.cross(a - hub, b - hub))
            n = n if n[2] * side > 0 else -n
            bright = 1.0 + 0.24 * (n @ unit(V(-0.5, 0.75, 0.45 * side)))
            part.face([hub, a, b], [tint(PALE[1], min(1.0, bright)), tint(PALE[0], bright), tint(BRASS[0], bright * 0.92)], n)
    m.fit(part, star, soft=5)
    return m


# Balance


def dial(m, centre, z, r0, r1, spread, ticks):
    """An ivory quadrant in a brass surround, with a longer mark at rest."""

    def at(r, t):
        return (centre[0] + r * sin(t), centre[1] - r * cos(t))

    a = np.linspace(-spread, spread, 9)
    plate(m, [at(r1, t) for t in a] + [at(r0, t) for t in a[::-1]], 0.009, BRASS, at=(0, 0, z), bevel=0.003)
    b = np.linspace(-spread * 0.9, spread * 0.9, 9)
    g = (r1 - r0) * 0.14
    face = Mesh()
    for s, t in pairwise(b):
        face.face([V(*at(r, u), z + 0.0051) for r, u in ((r1 - g, s), (r1 - g, t), (r0 + g, t), (r0 + g, s))], ["e4c98e", "e4c98e", "fff1cc", "fff1cc"], Z, norm=Z)
    for i in range(ticks):
        rest = i == ticks // 2
        t, w = spread * 0.72 * (2 * i / (ticks - 1) - 1), 0.0021 if rest else 0.0014
        lo = r0 + g * (1.6 if rest else 3.0)
        face.face([V(*at(r, t + d / r), z + 0.0058) for r, d in ((r1 - g * 1.5, -w), (r1 - g * 1.5, w), (lo, w), (lo, -w))], "a5342c" if rest else "6b3d2a", Z, norm=Z)
    m.fit(face)


def balance():
    """A counter balance at rest. Both pans are empty."""
    m = Ware(ao=0.06, rough=0.54)
    spun(m, edged([(0.0, 0.0), (0.13, 0.0), (0.134, 0.006), (0.134, 0.018), (0.122, 0.03), (0.1, 0.034)], [0, 0.003, 0.003, 0.005, 0.004, 0]), BRASS, 40, seed=1)
    stem = curve([(0.116, 0.03), (0.112, 0.048), (0.09, 0.078), (0.073, 0.13), (0.062, 0.21), (0.054, 0.31), (0.048, 0.41), (0.046, 0.5)], 2)
    form = spun(m, stem, TEAL, 36, seed=2, shine=0.4)
    for y in (0.062, 0.45, 0.466):
        spun(m, band_on(form, y, 0.006, 0.0022, fine=True), ("f0bd58", "ffe09a", "a9641f"), 36, edge=0.6)
    spun(m, edged([(0.044, 0.484), (0.058, 0.488), (0.062, 0.498), (0.058, 0.512), (0.04, 0.518), (0.0, 0.518)], 0.003), BRASS, 32)
    # A forked head carries the beam on a steel pin.
    cheek = [(-0.032, 0.51), (0.032, 0.51), (0.029, 0.545), *[(0.027 * cos(a), 0.565 + 0.027 * sin(a)) for a in np.linspace(0, pi, 9)], (-0.029, 0.545)]
    for s in (-1, 1):
        plate(m, cheek, 0.01, BRASS, at=(0, 0, s * 0.024), bevel=0.0028)
        spun(m, [(0.014, 0), (0.014, 0.006), (0.009, 0.011), (0.0, 0.012)], PALE, 14, at=(0, 0.562, s * 0.029), axis=Z * s, edge=0.6)
    x = np.linspace(-0.452, 0.452, 17)
    k = np.abs(x) / 0.452
    bar(m, [(q, 0.562 - 0.006 * (1 - t) ** 2, 0) for q, t in zip(x, k)], [0.03 + 0.036 * (1 - t) ** 1.3 for t in k], [0.026 + 0.006 * (1 - t) for t in k], BRASS, bevel=0.2, seed=3)
    for s in (-1, 1):
        at = V(s * 0.42, 0, 0)
        spun(m, edged([(0.0, 0.53), (0.012, 0.531), (0.018, 0.54), (0.02, 0.556), (0.034, 0.566), (0.058, 0.571), (0.062, 0.576)], [0, 0.003, 0.003, 0.004, 0.004, 0.003, 0]), PALE, 24, at=at, edge=0.6)
        dish = [(0.05, 0.572), (0.112, 0.578), (0.166, 0.597), (0.206, 0.622), (0.2215, 0.637), (0.2275, 0.6435), (0.2225, 0.65), (0.2145, 0.6465), (0.2, 0.629), (0.156, 0.603), (0.13, 0.5945), (0.126, 0.5925), (0.122, 0.5925), (0.05, 0.583), (0.0, 0.582)]

        def bowl(c, a, q, p, n):
            r = np.hypot(p[..., 0], p[..., 2])
            up = n[..., 1] > 0.2
            # The hollow gathers shade towards its scribed ring.
            c = lay(c, BRASS[2], 0.4 * up * smooth(0.215, 0.13, r))
            c = lay(c, BRASS[2], 0.45 * up * (np.abs(r - 0.124) < 0.003))
            c = lay(c, BRASS[1], 0.42 * up * near(a, 2.4, 0.8) * smooth(0.14, 0.2, r))
            return lay(c, BRASS[2], 0.4 * (n[..., 1] < 0) * smooth(0.2, 0.08, r))

        spun(m, dish, BRASS, 40, at=at, seed=5 + s, paint=bowl)
        spun(m, [(0.034, 0.5835), (0.03, 0.586), (0.0, 0.587)], PALE, 20, at=at, edge=0.5)
    # The needle swings in front of an ivory quadrant.
    pivot = V(0, 0.562, 0)
    dial(m, pivot, 0.0685, 0.206, 0.288, 0.29, 7)
    rod(m, [(0, 0.31, 0.04), (0, 0.31, 0.066)], 0.01, BRASS, 8, ends=False)
    plate(m, [(-0.0065, 0.555), (0.0065, 0.555), (0.0042, 0.40), (0.0012, 0.292), (-0.0012, 0.292), (-0.0042, 0.40)], 0.004, IRON, at=(0, 0, 0.0775), bevel=0.001)
    rod(m, [(0, 0.562, 0.03), (0, 0.562, 0.079)], 0.0065, BRASS, 8)
    spun(m, [(0.004, 0), (0.0135, 0), (0.0135, 0.004), (0.008, 0.008), (0.0, 0.0085)], PALE, 14, at=(0, 0.556, 0.0785), axis=Z, edge=0.6)
    return m


# Garden water


def grained(c, t, p, n):
    """Long streaks down a turned handle. t runs along it."""
    a = np.arange(c.shape[1]) * tau / c.shape[1]
    streak = np.sin(5 * a + 1.3 * np.sin(6 * t)) + 0.6 * np.sin(11 * a + 2 + 2 * np.sin(4 * t))
    return c * (1 + 0.085 * streak)[..., None]


def pump():
    """A cast village pump. The lever hangs to one side of the barrel on a bolted bracket."""
    m = Ware(ao=0.1, rough=0.54)
    x0 = V(0.215, 0, 0)
    spun(m, edged([(0.0, 0.0), (0.222, 0.0), (0.228, 0.01), (0.228, 0.03), (0.21, 0.044), (0.186, 0.05), (0.172, 0.075)], [0, 0.004, 0.006, 0.006, 0.008, 0.01, 0]), TEAL, 36, at=x0, seed=1)

    def flutes(a, r, y):
        k = smooth(0.2, 0.26, y) * smooth(0.95, 0.89, y)
        return r * (1 - 0.075 * k * np.abs(np.cos(8 * a)) ** 1.6), y

    def shade(c, a, s, p, q):
        k = smooth(0.2, 0.26, p[..., 1]) * smooth(0.95, 0.89, p[..., 1])
        ridge = np.abs(np.cos(8 * a)) ** 1.6
        c = lay(c, TEAL[1], 0.42 * k * (1 - ridge) ** 3)
        return lay(c, TEAL[2], 0.55 * k * ridge)

    spun(m, [(0.176, 0.06), (0.174, 0.18), (0.173, 0.21), (0.172, 0.26), (0.166, 0.55), (0.161, 0.89), (0.16, 0.94), (0.16, 1.0)], TEAL, 64, at=x0, seed=2, shape=flutes, paint=shade, soft=42, shine=0.42)
    spun(m, [(0.158, 1.0), (0.155, 1.25), (0.154, 1.5)], TEAL, 36, at=x0, seed=3, shine=0.46)
    hoop = [(0.148, -0.052), (0.213, -0.052), (0.231, -0.038), (0.231, -0.012), (0.2215, 0.0), (0.231, 0.012), (0.231, 0.038), (0.213, 0.052), (0.15, 0.052)]
    for y in (0.12, 1.02, 1.48):
        spun(m, [(r, y + h) for r, h in hoop], BRASS, 36, at=x0, edge=0.75, seed=int(y * 9))
    cap = curve([(0.204, 1.528), (0.203, 1.552), (0.186, 1.585), (0.142, 1.622), (0.092, 1.652), (0.056, 1.686), (0.04, 1.71)], 2)[[0, 1, 2, 3, 4, 5, 6, 8, 10, 11, 12]]
    spun(m, cap, TEAL, 36, at=x0, seed=5, shine=0.42)
    spun(m, [(0.036, 1.7), (0.05, 1.704), (0.05, 1.714), (0.032, 1.72), *curve([(0.024, 1.724), (0.036, 1.74), (0.034, 1.76), (0.018, 1.773), (0.0, 1.776)], 1)], PALE, 20, at=x0, edge=0.5)
    # Spout.
    spun(m, edged([(0.0, 0.14), (0.105, 0.14), (0.108, 0.146), (0.108, 0.162), (0.098, 0.17), (0.074, 0.178), (0.068, 0.2)], [0, 0.003, 0.003, 0.004, 0.006, 0.01, 0]), BRASS, 24, at=x0 + Y * 1.15, axis=X, edge=0.8)
    for i in range(4):
        a = (i + 0.5) * tau / 4
        stud(m, x0 + V(0.168, 1.15 + 0.086 * sin(a), 0.086 * cos(a)), X, 0.0125, PALE, 7)
    rod(m, [(0.37, 1.15, 0), (0.52, 1.156, 0), (0.66, 1.157, 0), (0.752, 1.142, 0), (0.798, 1.1, 0), (0.808, 1.04, 0)], [0.067, 0.064, 0.063, 0.064, 0.063, 0.062], BRASS, 14, steps=2, ends=False, side=Z, seed=6, shine=0.4)
    spun(m, [(0.06, 0.0), (0.072, 0.008), (0.074, 0.018), (0.066, 0.026), (0.068, 0.044), (0.079, 0.056), (0.081, 0.064), (0.074, 0.066), (0.064, 0.058), (0.058, 0.03), (0.0, 0.028)], BRASS, 20, at=(0.808, 1.076, 0), axis=-Y, edge=0.8, paint=lambda c, a, s, p, q: lay(c, "3b2118", 0.92 * smooth(0.8, 0.88, s)))
    spun(m, bead(0.062, 0, 0.026, 0.012), PALE, 22, at=(0.6, 1.1575, 0), axis=X, edge=0.6)
    # A peg on the spout keeps the bucket from sliding.
    spun(m, [(0.018, 0), (0.013, 0.014), (0.013, 0.026), (0.021, 0.034), (0.019, 0.044), (0.0, 0.048)], PALE, 12, at=(0.692, 1.208, 0), edge=0.6)
    # Lever, pivoted between two cheeks on a strap.
    d = unit(V(-0.984, 0.247, 0.118))
    side = unit(np.cross(d, Y))
    up = np.cross(side, d)
    pin = V(-0.012, 1.17, 0.03)
    spun(m, [(0.15, 1.12), (0.167, 1.12), (0.171, 1.125), (0.171, 1.221), (0.167, 1.226), (0.15, 1.226)], BRASS, 36, at=x0, seed=7, edge=0.7)
    R = np.column_stack((d, up, np.cross(d, up)))
    for s in (-1, 1):
        shape = [(-0.12, -0.046), (-0.03, -0.043), *[(0.04 * cos(a), 0.04 * sin(a)) for a in np.linspace(-pi / 2.6, pi / 2.6, 8)], (-0.03, 0.043), (-0.12, 0.046)]
        plate(m, shape, 0.017, BRASS, at=pin + R[:, 2] * s * 0.035, R=R, bevel=0.0042, seed=8)
        spun(m, [(0.021, 0), (0.021, 0.012), (0.014, 0.019), (0.0, 0.02)], PALE, 6, at=pin + R[:, 2] * s * 0.0425, axis=R[:, 2] * s, soft=30, edge=0.6)
    t = np.linspace(-0.11, 0.67, 14)
    bend = 0.014 * np.sin(np.clip((t - 0.02) / 0.62, 0, 1) * tau)
    bar(m, [pin + d * q + up * b for q, b in zip(t, bend)], [0.07, 0.084, 0.08, 0.068, 0.06, 0.055, 0.053, 0.053], [0.046, 0.046, 0.043, 0.04, 0.038], TEAL, bevel=0.24, seed=9, shine=0.34)
    wood = curve([(0.036, 0.0), (0.043, 0.02), (0.049, 0.09), (0.05, 0.16), (0.045, 0.225), (0.042, 0.246)], 1)
    a = pin + d * 0.63
    spun(m, [(0.012, -0.03), (0.036, -0.028), (0.04, -0.016), (0.036, -0.004), (0.041, 0.004), (0.042, 0.014), (0.036, 0.018)], PALE, 22, at=a, axis=d, edge=0.6)
    spun(m, wood, WOOD, 22, at=a, axis=d, edge=0.4, paint=lambda c, b, s, p, q: grained(c, p[..., 1] * 5, p, q))
    spun(m, [(0.038, 0.24), (0.043, 0.246), (0.043, 0.258), (0.034, 0.266), (0.02, 0.274), (0.0, 0.276)], PALE, 22, at=a, axis=d, edge=0.6)
    return m


def can():
    """A watering can that has been dropped more than once."""
    m = Ware(ao=0.055, rough=0.54)
    x0 = V(-0.197, 0, 0)
    dents = ((0.12, 0.2, 0.46, 0.05, 0.046), (-0.82, 0.12, 0.3, 0.04, 0.02), (2.75, 0.235, 0.42, 0.052, 0.036), (-1.9, 0.27, 0.26, 0.036, 0.016))

    def dip(a, y):
        """Depth of the hollows, and how near each point is to a creased lip."""
        depth, lip = 0, 0
        for b, h, wa, wy, k in dents:
            u, v = ((a - b + pi) % tau - pi) / wa, (y - h) / wy
            q = np.sqrt(u * u + v * v * (1 + 0.5 * (v > 0)))
            depth = depth + k * np.exp(-(q**2.2))
            lip = lip + k / 0.046 * np.exp(-(((q - 1.32) / 0.36) ** 2))
        return depth, lip

    def dented(a, r, y):
        k = smooth(0.05, 0.09, y) * smooth(0.37, 0.33, y)
        return r - dip(a, y)[0] * k, y

    def enamel(c, a, s, p, q):
        y = p[..., 1]
        c = lay(c, SAGE[2], 0.3 * smooth(0.14, 0.03, y))
        depth, lip = dip(a, y)
        c = lay(c, SAGE[1], 0.5 * np.clip(lip, 0, 1) * smooth(0.05, 0.09, y))
        return lay(c, SAGE[2], 0.42 * np.clip(depth / 0.046, 0, 1))

    foot = [(0.0, 0.0), (0.285, 0.0), (0.2955, 0.009), (0.2955, 0.023), (0.285, 0.036)]
    wall = [(0.279 - 0.036 * (y - 0.05) / 0.34, y) for y in np.linspace(0.05, 0.352, 12)]
    rim = [(0.249, 0.359), (0.252, 0.367), (0.243, 0.378), (0.243, 0.4)]
    spun(m, [*foot, *wall, *rim], SAGE, 52, at=x0, seed=3, shape=dented, paint=enamel, shine=0.38, edge=0.8)
    spun(m, [(0.234, 0.386), (0.248, 0.388), (0.2525, 0.396), (0.2525, 0.41), (0.2535, 0.418), (0.249, 0.427), (0.24, 0.428), (0.2345, 0.42), (0.232, 0.36)], BRASS, 48, at=x0, seed=4, edge=0.8)
    # Water, with two rings spreading from a drip.
    drip = V(-0.03, 0, 0.05)

    def ripple(c, a, s, p, q):
        r = np.hypot(p[..., 0] - drip[0], p[..., 2] - drip[2])
        c = lay(np.broadcast_to(rgb("1d5a66"), c.shape), "3f98a0", 0.7 * smooth(0.24, 0.05, np.hypot(p[..., 0] + 0.06, p[..., 2] - 0.05)))
        return lay(c, "8fd0cb", 0.5 * np.exp(-(((r - 0.07) / 0.016) ** 2)) + 0.32 * np.exp(-(((r - 0.125) / 0.016) ** 2)))

    spun(m, [(0.236, 0.366), (0.2, 0.366), (0.17, 0.366), (0.14, 0.366), (0.11, 0.366), (0.08, 0.366), (0.05, 0.366), (0.0, 0.366)], SAGE, 40, at=x0, paint=ripple)
    # Half lid over the spout side.
    q, k = np.linspace(-1.12, 1.12, 13), 0.243
    chord = k * cos(1.12)
    lid = np.array([[x0 + V(chord + (k * cos(a) - chord) * v, 0.427 + 0.02 * (1 - v**2) * cos(a * 0.9), k * sin(a)) for a in q] for v in np.linspace(0, 1, 5)])
    n = np.cross(np.gradient(lid, axis=1), np.gradient(lid, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    n[:, [0, -1]] = n[:, [1, -2]]
    n *= np.sign(n[..., 1:2])
    part = Mesh()
    c = lay(coat(SAGE, lid, n, seed=6), SAGE[1], 0.5 * smooth(0.5, 1, np.linspace(0, 1, 5))[:, None] * np.ones(13))
    skin(part, lid, np.clip(c, 0, 255), wrap=False)
    skin(part, lid[:, ::-1] - Y * 0.008, SAGE[2], wrap=False)
    m.fit(part, soft=50)
    rod(m, lid[0] - Y * 0.002, 0.0075, BRASS, 7)
    # Spout, soldered to the body and stayed to the rim.
    path = [(0.0, 0.088, 0), (0.09, 0.158, 0), (0.17, 0.262, 0), (0.245, 0.378, 0), (0.33, 0.5, 0)]
    spine = rod(m, path, [0.098, 0.083, 0.068, 0.057, 0.05], SAGE, 20, steps=3, ends=False, side=Z, seed=7, shine=0.4)
    e = unit(spine[4] - spine[2])
    spun(m, [(0.082, -0.012), (0.097, -0.008), (0.1, 0.002), (0.094, 0.011), (0.078, 0.016)], SAGE, 26, at=spine[3], axis=e, edge=0.35)
    rod(m, [(0.044, 0.404, 0), (0.13, 0.41, 0), (0.228, 0.404, 0)], 0.0095, BRASS, 8, steps=2, ends=False)
    spun(m, bead(0.058, 0, 0.024, 0.0085), BRASS, 24, at=(0.2445, 0.377, 0), axis=unit(V(0.56, 0.83, 0)), edge=0.6)
    d = unit(V(0.6, 0.8, 0))
    rose = [(0.045, -0.03), (0.058, -0.026), (0.061, -0.012), (0.058, 0.0), (0.05, 0.006), (0.055, 0.024), (0.078, 0.052), (0.112, 0.078), (0.121, 0.084), (0.1235, 0.093), (0.119, 0.102), (0.112, 0.104), (0.108, 0.1015), (0.086, 0.1095), (0.05, 0.1165), (0.0, 0.119)]

    def holes(part, form):
        # The last five rings of the profile run in across the face.
        for count, r in ((1, 0.0), (6, 0.026), (12, 0.053), (17, 0.08), (22, 0.1005)):
            for i in range(count):
                a = (i + 0.5 * (count % 4 == 0)) * tau / count
                form.spot(part, a, np.interp(-r, -form.p[-5:, 0], form.s[-5:]), 0.0047, "4a281a", 0.0007, 6)

    spun(m, rose, BRASS, 36, at=(0.33, 0.5, 0), axis=d, seed=8, edge=0.7, marks=holes, shine=0.4)
    # A bentwood hoop in brass ferrules, with a turned grip.
    arch = [(-0.272, 0.352), (-0.281, 0.41), (-0.27, 0.49), (-0.226, 0.578), (-0.145, 0.642), (0, 0.667), (0.145, 0.642), (0.226, 0.578), (0.27, 0.49), (0.281, 0.41), (0.272, 0.352)]
    hoop = catmull([x0 + V(0, y, z) for z, y in arch], 2)
    rod(m, hoop, 0.0165, WOOD, 9, ends=False, side=X, seed=9, paint=grained)
    grip = hoop[7:14]
    rod(m, catmull(grip, 2), [0.0205, 0.026, 0.0265, 0.0265, 0.026, 0.0205], ("a55d36", "e3aa70", "58291c"), 12, side=X, seed=10, paint=grained)
    for i in (7, 13):
        spun(m, bead(0.0185, 0, 0.018, 0.007), PALE, 14, at=hoop[i], axis=hoop[i + 1] - hoop[i - 1], edge=0.6)
    for s in (0, -1):
        z = -1 if s == 0 else 1
        spun(m, [(0.0, -0.031), (0.02, -0.03), (0.0225, -0.026), (0.0225, 0.03), (0.0145, 0.034)], BRASS, 14, at=hoop[s] + Y * 0.012, axis=hoop[1] - hoop[0] if s == 0 else hoop[-2] - hoop[-1], edge=0.8)
        # Riveted ear.
        ear = [(-0.036, 0.0), (0.036, 0.0), (0.03, 0.05), (0.018, 0.082), (-0.018, 0.082), (-0.03, 0.05)]
        lean = np.column_stack((X * z, unit(V(0, 1, -z * 0.108)), np.cross(X * z, unit(V(0, 1, -z * 0.108)))))
        plate(m, ear, 0.009, BRASS, at=x0 + V(0, 0.292, z * 0.2575), R=lean, bevel=0.0026)
        for u, y in ((-0.022, 0.012), (0.022, 0.012), (0, 0.032)):
            stud(m, x0 + V(u, 0.292 + y, z * (0.2618 - 0.108 * y)), Z * z, 0.0068, PALE, 7)
    return m


# Lamps


def carry_lantern():
    """An eight-sided timber lantern with brass bands and a ring to carry it by."""
    m = Ware(ao=0.05, rough=0.6, paint=Glazing(True, wide=1.55), glow=GLOW)
    oak, dark, shell = ("8c472d", "cf8a56", "3f1d1a"), ("633833", "a56a50", "2e1719"), ("a2553a", "dd9462", "4c231d")
    prism(m, 8, edged([(0.0, 0.0), (0.207, 0.0), (0.221, 0.012), (0.221, 0.062), (0.205, 0.076), (0.203, 0.1), (0.19, 0.112), (0.15, 0.112)], [0, 0.005, 0.005, 0.006, 0.004, 0.005, 0.004, 0]), oak, seed=1, grain="around")
    prism(m, 8, edged([(0.2, 0.066), (0.2145, 0.07), (0.2145, 0.084), (0.2, 0.088)], [0, 0.004, 0.004, 0]), BRASS, seed=2)
    glazed(m, 8, (0.182, 0.108), (0.182, 0.446), dark, frame=0.0165, rail=0.025, sink=0.014, bars=(0.3, 0.74), bar=0.0038, seed=3, grain=True)
    prism(m, 8, edged([(0.15, 0.434), (0.196, 0.434), (0.204, 0.446), (0.214, 0.456), (0.218, 0.476), (0.206, 0.488), (0.15, 0.488)], [0, 0.004, 0.003, 0.003, 0.004, 0.004, 0]), BRASS, seed=4)
    # Boarded roof with a slight kick at the eaves and a brass strip over each hip.
    roof = [(0.19, 0.478), (0.226, 0.476), (0.235, 0.482), (0.235, 0.494), (0.226, 0.502), (0.17, 0.548), (0.12, 0.6), (0.08, 0.654), (0.07, 0.668)]
    prism(m, 8, roof, shell, seed=5, grain="up", edge=0.8)
    for i in range(8):
        a = i * tau / 8
        d = V(sin(a), 0, cos(a))
        rod(m, [d * (r + 0.0015) + Y * (y + 0.002) for r, y in ((0.228, 0.498), (0.17, 0.548), (0.12, 0.6), (0.076, 0.658))], [0.0068, 0.006, 0.006, 0.0056], BRASS, 6, seed=i)
        for r, y in ((0.2, 0.523), (0.143, 0.576)):
            k = a + tau / 16
            w = r * cos(tau / 16)
            stud(m, (w * sin(k), y + 0.001, w * cos(k)), V(sin(k) * 0.66, 0.75, cos(k) * 0.66), 0.0052, PALE, 6)
    crown = edged([(0.066, 0.65), (0.079, 0.652), (0.082, 0.66), (0.079, 0.668), (0.06, 0.674), (0.056, 0.682), (0.056, 0.7), (0.066, 0.704), (0.066, 0.71), (0.05, 0.722), (0.022, 0.732), (0.0, 0.734)], 0.0025)
    form = spun(m, crown, BRASS, 28, seed=6, edge=0.8)
    slots(m, form, 10, 0.6845, 0.6985, 0.0125)
    ring = [V(0.106 * sin(a), 0.7 + 0.109 * cos(a), 0) for a in np.linspace(-1.72, 1.72, 23)]
    rod(m, ring, 0.0165, BRASS, 10, side=Z, seed=7, ends=False)
    for s in (-1, 1):
        spun(m, [(0.0, -0.026), (0.014, -0.025), (0.0225, -0.018), (0.0235, 0.0), (0.0225, 0.018), (0.012, 0.023)], PALE, 14, at=(s * 0.1045, 0.69, 0), axis=Y, edge=0.45)
        spun(m, [(0.013, 0.0), (0.013, 0.04)], BRASS, 12, at=(s * 0.055, 0.69, 0), axis=X * s, edge=0.5)
    return plain(m)


def wall_lantern():
    """A six-sided lantern hooked to a scrolled bracket. The wall is at Z = -0.33."""
    m = Ware(ao=0.045, rough=0.56, paint=Glazing(wide=1.15), glow=GLOW)
    c, turn = V(0, 0, 0.18), pi / 2
    copper = ("8f4b33", "d98f64", "44201c")
    spun(m, [(0.0, 0.0), (0.011, 0.001), (0.0175, 0.009), (0.0145, 0.018), (0.022, 0.023), (0.034, 0.03)], PALE, 14, at=c, edge=0.5)
    prism(m, 6, [(0.0, 0.026), (0.05, 0.026), (0.092, 0.036), (0.126, 0.056), (0.138, 0.061), (0.141, 0.067), (0.138, 0.074), (0.11, 0.076)], PLUM, at=c, turn=turn, seed=1)
    prism(m, 6, [(0.11, 0.074), (0.124, 0.076), (0.126, 0.082), (0.124, 0.088), (0.1, 0.09)], BRASS, at=c, turn=turn, seed=2, cut=0.003, edge=0.8)
    glazed(m, 6, (0.112, 0.086), (0.15, 0.376), PLUM, at=c, turn=turn, frame=0.0125, rail=0.017, sink=0.011, bars=(0.7,), bar=0.0032, seed=3)
    prism(m, 6, [(0.12, 0.37), (0.154, 0.37), (0.158, 0.376), (0.156, 0.384), (0.12, 0.386)], BRASS, at=c, turn=turn, seed=4, cut=0.003, edge=0.8)
    prism(m, 6, [(0.13, 0.382), (0.17, 0.38), (0.1755, 0.385), (0.1755, 0.393), (0.168, 0.399), (0.116, 0.436), (0.078, 0.478), (0.056, 0.508), (0.044, 0.512), (0.0, 0.513)], copper, at=c, turn=turn, seed=5, edge=0.9)
    for i in range(6):
        d = V(sin(turn + i * tau / 6), 0, cos(turn + i * tau / 6))
        rod(m, [c + d * (r + 0.001) + Y * (y + 0.0015) for r, y in ((0.168, 0.398), (0.116, 0.436), (0.078, 0.478), (0.053, 0.508))], 0.0044, BRASS, 5, seed=i)
    form = spun(m, [(0.044, 0.503), (0.051, 0.507), (0.047, 0.514), (0.039, 0.517), (0.039, 0.536), (0.05, 0.539), (0.052, 0.545), (0.036, 0.556), (0.013, 0.562), (0.0, 0.569)], PLUM, 18, at=c, seed=6, edge=0.8)
    slots(m, form, 8, 0.5195, 0.534, 0.011, at=c)
    # Two links between the lantern and the bracket.
    for y, side in ((0.579, X), (0.6, Z)):
        rod(m, [c + Y * y + side * 0.0135 * sin(a) + Y * 0.0155 * cos(a) for a in np.arange(12) * tau / 12], 0.0038, BRASS, 5, closed=True, side=np.cross(side, Y), seed=2)
    bar(m, [(0, 0.633, z) for z in np.linspace(-0.316, 0.2, 7)], [0.05, 0.042, 0.036, 0.032], [0.034, 0.03, 0.026], PLUM, seed=7, bevel=0.24)
    spun(m, [(0.013, -0.006), (0.019, -0.001), (0.019, 0.007), (0.012, 0.012), (0.014, 0.02), (0.008, 0.028), (0.0, 0.03)], PALE, 14, at=(0, 0.633, 0.198), axis=Z, edge=0.5)
    board = [(-0.026, 0.398), (0.026, 0.398), (0.032, 0.42), (0.046, 0.436), (0.046, 0.634), (0.03, 0.664), (-0.03, 0.664), (-0.046, 0.634), (-0.046, 0.436), (-0.032, 0.42)]
    plate(m, board, 0.015, PLUM, at=(0, 0, -0.3225), bevel=0.0045, seed=8)
    for x, y in ((0, 0.418), (-0.028, 0.6), (0.028, 0.6)):
        stud(m, (x, y, -0.3155), Z, 0.0085, PALE, 8)
    brace = [(0, 0.462, -0.318), (0, 0.466, -0.262), (0, 0.488, -0.188), (0, 0.534, -0.112), (0, 0.584, -0.058), (0, 0.624, -0.026)]
    rod(m, brace, [0.0115, 0.0105, 0.0095], PLUM, 7, steps=2, ends=False, side=X, seed=9)
    rod(m, spiral((0, 0.5625, -0.244), 0.056, 0.015, 1.3, 8.2, 20), [0.0085, 0.008, 0.007, 0.0065], PLUM, 6, side=X, seed=10)
    stud(m, (0.0, 0.5625, -0.244), X, 0.012, PALE, 8)
    stud(m, (0.0, 0.5625, -0.244), -X, 0.012, PALE, 8)
    return m


def path_lantern():
    """A square lantern hung from an iron crook."""
    m = Ware(ao=0.06, rough=0.56, paint=Glazing(wide=1.0), glow=GLOW)
    p = V(-0.135, 0, 0)
    spun(m, edged([(0.0, 0.0), (0.084, 0.0), (0.089, 0.007), (0.089, 0.024), (0.078, 0.035), (0.066, 0.044), (0.054, 0.07), (0.047, 0.108)], [0, 0.003, 0.004, 0.005, 0.005, 0.008, 0.01, 0]), IRON, 32, at=p, seed=1)
    for i in range(4):
        a = (i + 0.5) * tau / 4
        stud(m, p + V(0.0745 * sin(a), 0.035, 0.0745 * cos(a)), V(sin(a) * 0.4, 1, cos(a) * 0.4), 0.009, PALE, 7)
    spun(m, [(0.044, 0.104), (0.055, 0.108), (0.058, 0.117), (0.055, 0.126), (0.04, 0.13)], BRASS, 26, at=p, edge=0.6)
    spun(m, [(0.0405, 0.12), (0.037, 0.42), (0.034, 0.72), (0.031, 1.12)], IRON, 24, at=p, seed=2, shine=0.72)
    for y, r in ((0.56, 0.0355), (0.594, 0.035)):
        spun(m, bead(r, y, 0.02, 0.008), IRON, 22, at=p, edge=0.9, seed=3)
    spun(m, [(0.034, 0.566), (0.04, 0.577), (0.034, 0.588)], BRASS, 22, at=p, edge=0.6)
    spun(m, [(0.028, 1.098), (0.04, 1.102), (0.045, 1.112), (0.041, 1.122), (0.035, 1.128), (0.038, 1.138), (0.033, 1.148), (0.02, 1.15)], BRASS, 24, at=p, edge=0.6)
    crook = [(-0.135, 1.14, 0), (-0.136, 1.215, 0), (-0.124, 1.288, 0), (-0.082, 1.35, 0), (-0.012, 1.381, 0), (0.062, 1.386, 0), (0.13, 1.37, 0), (0.168, 1.338, 0), (0.163, 1.302, 0), (0.132, 1.293, 0), (0.114, 1.314, 0), (0.126, 1.332, 0)]
    rod(m, crook, [0.0245, 0.023, 0.021, 0.018, 0.015, 0.0105, 0.008], IRON, 10, steps=3, side=Z, seed=4, shine=0.4)
    curl = [(-0.111, 1.166, 0), (-0.078, 1.176, 0), (-0.05, 1.212, 0), (-0.044, 1.262, 0), (-0.062, 1.3, 0), (-0.092, 1.3, 0), (-0.103, 1.272, 0), (-0.086, 1.253, 0), (-0.071, 1.266, 0)]
    rod(m, curl, [0.0115, 0.01, 0.0085, 0.007], IRON, 7, steps=2, side=Z, seed=5)
    # The lantern hangs in the eye of the crook.
    c, turn = V(0.133, 0, 0), pi / 4
    rod(m, [c + V(0, 1.276 + 0.0195 * cos(a), 0.0175 * sin(a)) for a in np.arange(14) * tau / 14], 0.0042, BRASS, 6, closed=True, side=X, seed=6)
    spun(m, [(0.0, 0.947), (0.009, 0.948), (0.0135, 0.955), (0.011, 0.963), (0.017, 0.968), (0.026, 0.974)], PALE, 14, at=c, edge=0.5)
    prism(m, 4, [(0.0, 0.97), (0.05, 0.971), (0.084, 0.98), (0.106, 0.985), (0.1085, 0.99), (0.106, 0.996), (0.08, 0.999)], IRON, at=c, turn=turn, seed=7)
    glazed(m, 4, (0.093, 0.996), (0.117, 1.182), IRON, at=c, turn=turn, frame=0.0115, rail=0.0135, sink=0.01, bars=(0.72,), bar=0.0026, seed=8, cut=0.0028)
    prism(m, 4, [(0.08, 1.177), (0.12, 1.177), (0.1235, 1.182), (0.12, 1.188), (0.08, 1.19)], BRASS, at=c, turn=turn, seed=9, edge=0.8, cut=0.003)
    prism(m, 4, [(0.09, 1.187), (0.131, 1.186), (0.1355, 1.19), (0.1355, 1.197), (0.128, 1.202), (0.084, 1.222), (0.052, 1.243), (0.036, 1.246), (0.0, 1.247)], IRON, at=c, turn=turn, seed=10)
    for i in range(4):
        d = V(sin(turn + i * tau / 4), 0, cos(turn + i * tau / 4))
        rod(m, [c + d * r + Y * y for r, y in ((0.1295, 1.2035), (0.1055, 1.2145), (0.083, 1.2255), (0.0665, 1.2365), (0.05, 1.2475))], 0.0038, BRASS, 6, side=np.cross(Y, d), seed=i)
    form = spun(m, [(0.03, 1.239), (0.0345, 1.242), (0.0315, 1.246), (0.0255, 1.248), (0.0255, 1.262), (0.034, 1.264), (0.035, 1.268), (0.024, 1.275), (0.007, 1.279), (0.0, 1.279)], IRON, 18, at=c, seed=11, edge=0.8)
    slots(m, form, 8, 1.2495, 1.2605, 0.0075, at=c, lift=0.0006)
    return m


STONE = ("b5a082", "e8d8b4", "6d5a4c")


def chips(m, at, half, y0, y1, count, seed):
    """Tooling marks and small losses painted on a dressed block."""
    rng, part = Random(seed), Mesh()
    for i in range(count):
        a = (i % 4) * tau / 4
        out, side = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        u, y, w = rng.uniform(-0.8, 0.8) * half, rng.uniform(y0, y1), rng.uniform(0.008, 0.024)
        h = w * rng.uniform(0.16, 0.34)
        p = out * (half + 0.0009)
        q = [p + side * (u + w * x) + Y * (y + h * v) for x, v in ((-1, -0.2), (-0.2, -1), (1, 0.1), (0.3, 0.9))]
        part.face(q, rng.choice(("a08b6e", "c9b492", "947e66", "cdb995")), out, norm=out)
    m.fit(part, at)


def bridge_post(lamp):
    """A timber post in a stone foot, strapped with iron and capped with brass. The lamp stands on the cap."""
    m = Ware(ao=0.09, rough=0.62, paint=Glazing(True, candle=False, wide=1.2, high=1.25), glow=GLOW) if lamp else Ware(ao=0.09, rough=0.62, paint=TownSheet())
    c, turn, half = V(0, 0, -0.0125), pi / 4, sqrt(2)
    prism(m, 4, edged([(0.0, 0.0), (0.158 * half, 0.0), (0.158 * half, 0.085), (0.142 * half, 0.112), (0.122 * half, 0.118), (0.1 * half, 0.118)], [0, 0.006, 0.012, 0.01, 0.006, 0]), STONE, at=c, turn=turn, cut=0.012, seed=1, size=1.4)
    chips(m, c, 0.158, 0.02, 0.078, 22, 5)
    plank(m, c + Y * 0.685, (0.216, 1.15, 0.216), "7a4a42", bevel=0.026, edge=1.22)
    for y in (0.2, 1.165):
        prism(m, 4, edged([(0.1 * half, y - 0.034), (0.1145 * half, y - 0.034), (0.1145 * half, y + 0.034), (0.1 * half, y + 0.034)], [0, 0.004, 0.004, 0]), BAND, at=c, turn=turn, cut=0.026, seed=int(y * 10))
        for i in range(4):
            a = i * tau / 4
            out, side = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
            for s in (-1, 1):
                stud(m, c + out * 0.1135 + side * s * 0.054 + Y * y, out, 0.0125, PALE, 8)
    cap = edged([(0.1 * half, 1.247), (0.13 * half, 1.247), (0.136 * half, 1.262), (0.152 * half, 1.274), (0.16 * half, 1.286), (0.16 * half, 1.33), (0.15 * half, 1.342), (0.112 * half, 1.354), (0.06 * half, 1.372), (0.0, 1.383)], [0, 0.004, 0.004, 0.004, 0.005, 0.005, 0.005, 0.006, 0.006, 0])
    prism(m, 4, cap, ("d08f3a", "f6cf88", "70391a"), at=c, turn=turn, cut=0.006, seed=2, edge=0.7)
    if not lamp:
        return plain(m)
    spun(m, [(0.1, 1.352), (0.124, 1.356), (0.131, 1.367), (0.126, 1.38), (0.108, 1.389), (0.102, 1.402), (0.11, 1.418), (0.12, 1.426), (0.117, 1.436), (0.1, 1.44)], BRASS, 36, at=c, seed=3, edge=0.8)
    glass = curve([(0.104, 1.425), (0.139, 1.463), (0.163, 1.535), (0.1715, 1.615), (0.165, 1.695), (0.145, 1.765), (0.112, 1.822)], 2)
    form = globe(m, glass, 6, 6, at=c)
    for i in range(6):
        a = i * tau / 6
        rod(m, [c + form.point(a, s, 0.004) for s in np.linspace(0.02, 0.98, 11)], 0.0068, BRASS, 6, side=V(cos(a), 0, -sin(a)), ends=False, seed=i)
        stud(m, c + form.point(a, form.height(1.615), 0.008), V(sin(a), 0, cos(a)), 0.0125, PALE, 7)
    rod(m, [c + form.point(a, form.height(1.615), 0.004) for a in np.arange(36) * tau / 36], 0.0062, BRASS, 6, closed=True, side=Y, seed=8)
    shade = [(0.1, 1.812), (0.122, 1.808), (0.18, 1.812), (0.224, 1.81), (0.2355, 1.814), (0.2385, 1.822), (0.232, 1.83), (0.188, 1.846), (0.128, 1.874), (0.078, 1.9), (0.05, 1.914), (0.03, 1.918)]

    def lit(c, a, s, p, n):
        return lay(c, "f0a040", 0.62 * smooth(-0.2, -0.8, n[..., 1]) * smooth(0.23, 0.12, np.hypot(p[..., 0], p[..., 2])))

    spun(m, shade, ("a4602f", "eba765", "54281a"), 40, at=c, seed=9, edge=0.9, paint=lit)
    spun(m, [(0.044, 1.908), (0.05, 1.913), (0.044, 1.919), (0.022, 1.923), (0.018, 1.927), (0.023, 1.935), (0.016, 1.943), (0.0, 1.947)], PALE, 18, at=c, edge=0.5)
    return plain(m)


def path_lamp():
    """A turned garden lamp with round glass, a brass cage and a seamed enamel hood."""
    m = Ware(ao=0.06, rough=0.54, paint=Glazing(wide=1.2), glow=GLOW)
    plum = ("5a3344", "a3717c", "2b1723")
    spun(m, edged([(0.0, 0.0), (0.124, 0.0), (0.131, 0.008), (0.131, 0.022), (0.118, 0.032), (0.1, 0.036), (0.078, 0.052), (0.06, 0.09), (0.054, 0.118)], [0, 0.003, 0.005, 0.005, 0.005, 0.008, 0.012, 0.012, 0]), plum, 38, seed=1)
    for i in range(4):
        a = (i + 0.5) * tau / 4
        stud(m, V(0.111 * sin(a), 0.032, 0.111 * cos(a)), V(sin(a) * 0.3, 1, cos(a) * 0.3), 0.0115, PALE, 8)
    spun(m, [(0.05, 0.11), (0.061, 0.114), (0.065, 0.124), (0.061, 0.134), (0.046, 0.138)], BRASS, 28, edge=0.6)

    def flutes(a, r, y):
        k = smooth(0.15, 0.19, y) * smooth(0.53, 0.49, y)
        return r * (1 - 0.09 * k * np.abs(np.cos(5 * a)) ** 1.6), y

    def shade(c, a, s, p, q):
        k = smooth(0.15, 0.19, p[..., 1]) * smooth(0.53, 0.49, p[..., 1])
        ridge = np.abs(np.cos(5 * a)) ** 1.6
        return lay(lay(c, plum[1], 0.4 * k * (1 - ridge) ** 3), plum[2], 0.5 * k * ridge)

    spun(m, [(0.05, 0.13), (0.0495, 0.155), (0.048, 0.195), (0.0445, 0.34), (0.041, 0.485), (0.04, 0.525), (0.04, 0.56)], plum, 40, seed=2, shape=flutes, paint=shade, soft=42, shine=0.42)
    # A tulip cup carries the glass.
    spun(m, [(0.036, 0.536), (0.052, 0.54), (0.056, 0.549), (0.052, 0.558), (0.046, 0.564), (0.054, 0.578), (0.082, 0.598), (0.118, 0.62), (0.142, 0.643), (0.15, 0.656), (0.157, 0.66), (0.159, 0.668), (0.153, 0.675), (0.14, 0.674), (0.13, 0.67), (0.1, 0.67)], ("c67c38", "f7c06f", "66331d"), 40, seed=3, edge=0.7, shine=0.42)
    globe(m, [(0.105, 0.668), (0.1105, 0.71), (0.1125, 0.77), (0.1125, 0.86), (0.1105, 0.92), (0.106, 0.966)], 6, 6)
    for i in range(6):
        a = i * tau / 6
        d = V(sin(a), 0, cos(a))
        rod(m, [d * 0.119 + Y * y for y in (0.664, 0.815, 0.966)], 0.0058, BRASS, 7, side=np.cross(Y, d), ends=False, seed=i)
        spun(m, [(0.005, 0), (0.0105, 0.004), (0.0105, 0.011), (0.005, 0.015)], PALE, 9, at=d * 0.119 + Y * 0.672, edge=0.5)
    rod(m, [V(0.119 * sin(a), 0.862, 0.119 * cos(a)) for a in np.arange(36) * tau / 36], 0.005, BRASS, 6, closed=True, side=Y, seed=8)

    def seams(a, r, y):
        k = smooth(0.965, 0.98, y) * smooth(1.085, 1.06, y)
        return r + 0.0042 * k * np.maximum(0, np.cos(6 * a)) ** 10, y

    def hood(c, a, s, p, n):
        k = smooth(0.965, 0.98, p[..., 1]) * smooth(1.085, 1.06, p[..., 1])
        c = lay(c, NAVY[1], 0.6 * k * np.maximum(0, np.cos(6 * a)) ** 10)
        return lay(c, "f0a040", 0.5 * smooth(-0.3, -0.8, n[..., 1]) * smooth(0.17, 0.12, np.hypot(p[..., 0], p[..., 2])))

    spun(m, [(0.1, 0.962), (0.13, 0.96), (0.166, 0.957), (0.172, 0.966), (0.16, 0.978), (0.124, 1.0), (0.088, 1.032), (0.058, 1.066), (0.044, 1.09)], ("2b4766", "7aa3bd", "13253b"), 60, seed=9, shape=seams, paint=hood, edge=0.6, soft=50, shine=0.4)
    rod(m, [V(0.171 * sin(a), 0.9605, 0.171 * cos(a)) for a in np.arange(40) * tau / 40], 0.0075, BRASS, 7, closed=True, side=Y, seed=10)
    spun(m, [(0.04, 1.08), (0.051, 1.083), (0.053, 1.09), (0.048, 1.096), (0.034, 1.098), (0.026, 1.104), (0.0, 1.106)], BRASS, 24, edge=0.6, seed=11)
    spun(m, curve([(0.022, 1.1), (0.034, 1.112), (0.0405, 1.132), (0.034, 1.154), (0.018, 1.166), (0.009, 1.169), (0.0, 1.172)], 2), PALE, 22, seed=12, edge=0.3, shine=0.4)
    return m


def beacon():
    """A marker light on a slim brass pole. The pole's foot sits below the red socket."""
    m = Ware(ao=0.011, rough=0.58, paint=Glazing(candle=False, wide=1.35, high=1.15, spread=1.35), glow=GLOW)
    red, steel = ("d2361e", "ff8354", "74191a"), ("1f333d", "6d919c", "0f1b23")
    spun(m, [(0.0, 0.0), (0.0112, 0.0), (0.0135, 0.0025), (0.0135, 0.019)], BRASS, 16, seed=1)
    socket = [(0.012, 0.0175), (0.0345, 0.0175), (0.0355, 0.0187), (0.0355, 0.0258), (0.0345, 0.027), (0.0312, 0.0275), (0.0305, 0.031), (0.0298, 0.076), (0.0305, 0.0795), (0.0333, 0.0805), (0.0338, 0.0817), (0.0338, 0.0875), (0.0325, 0.089), (0.014, 0.0955)]
    spun(m, socket, red, 24, seed=2, edge=0.62, shine=0.4, soft=48)
    for i in range(5):
        a = i * tau / 5 + 0.3
        stud(m, (0.0297 * sin(a), 0.053, 0.0297 * cos(a)), V(sin(a), 0, cos(a)), 0.0034, PALE, 6)
    spun(m, [(0.0165, 0.0925), (0.0175, 0.0965), (0.0155, 0.1), (0.011, 0.101)], PALE, 16, edge=0.5)
    spun(m, [(0.0128, 0.096), (0.012, 0.2), (0.0112, 0.296)], BRASS, 16, seed=3, shine=0.5)
    for y in (0.196, 0.2045):
        spun(m, [(0.0118, y - 0.0038), (0.0148, y), (0.0118, y + 0.0038)], PALE, 16, edge=0.6)
    spun(m, [(0.0112, 0.284), (0.0155, 0.287), (0.0165, 0.291), (0.0145, 0.295), (0.0175, 0.3), (0.026, 0.306)], BRASS, 18, edge=0.6, seed=4)
    # Gunmetal gallery, ribbed glass and four guard wires.
    spun(m, [(0.016, 0.304), (0.034, 0.3045), (0.0385, 0.3065), (0.0394, 0.308), (0.0394, 0.3275), (0.0384, 0.3288), (0.0355, 0.3292), (0.0335, 0.3315), (0.026, 0.332)], steel, 24, edge=0.7, seed=5, soft=48)
    spun(m, [(0.0394, 0.3145), (0.0404, 0.3178), (0.0394, 0.321)], PALE, 24, edge=0.4)
    rows = [(0.0305, 0.331)]
    for i in range(4):
        rows += [(0.0325, 0.3355 + 0.0185 * i), (0.0325, 0.3425 + 0.0185 * i), (0.0308, 0.3483 + 0.0185 * i)]
    globe(m, rows, 4, 5, rings=[0.62, *[1.0, 1.0, 0.62] * 4])
    for i in range(4):
        d = V(sin(i * tau / 4), 0, cos(i * tau / 4))
        rod(m, [d * 0.0357 + Y * 0.33, d * 0.0357 + Y * 0.405], 0.0016, BRASS, 5, ends=False, seed=i)
    spun(m, [(0.026, 0.404), (0.044, 0.4022), (0.0472, 0.4032), (0.0478, 0.4055), (0.0465, 0.4085), (0.034, 0.4165), (0.022, 0.427), (0.0145, 0.435), (0.01, 0.4365)], red, 26, seed=6, edge=0.62, shine=0.4)
    spun(m, [(0.0125, 0.433), (0.0135, 0.436), (0.0115, 0.439), (0.0052, 0.4405), (0.0072, 0.4465), (0.0062, 0.4525), (0.0028, 0.457), (0.0022, 0.463), (0.0, 0.467)], PALE, 12, edge=0.5)
    return m


# Instruments

TUBE = ("cf7c2c", "f7bd70", "70361a")
LEATHER = ("6d3b2c", "a86c4b", "341a17")
INDIGO = ("27426b", "6684b4", "121f3a")
MOUNT = ("1a3a49", "5a8896", "0d1f2a")


def lens(m, at, axis, r, *, bulge=0.12, n=36, rows=5, glint=True, tones=("8fd6cf", "2f93a0", "1c5f7c", "12324e")):
    """A domed glass with a painted glint. It faces along the axis."""
    form, part = Turned([(r * (1 - q), r * bulge * (1 - (1 - q) ** 2)) for q in np.linspace(0, 1, rows + 1)]), Mesh()

    def glass(a, s, p, q):
        # The bright side of the glass is the one turned up to the sky.
        c = ramp(np.hypot(p[..., 0] + 0.09 * r, p[..., 2] - 0.16 * r) / r, [(0, tones[1]), (0.55, tones[2]), (1.05, tones[3])])
        return lay(c, tones[1], 0.55 * near(a, pi - 0.5, 0.8) * smooth(0.02, 0.2, s) * smooth(0.9, 0.3, s))

    form.draw(part, n, glass)
    if glint:
        lift = 0.012 * r
        for a0, a1, s, w, c in ((-1.15, 0.12, 0.27, 0.105, tones[0]), (0.24, 0.5, 0.27, 0.075, tones[0]), (2.35, 3.1, 0.2, 0.04, blend(tones[0], tones[1], 0.55))):
            form.stroke(part, [(a, s) for a in np.linspace(a0, a1, 5)], w * r, c, lift, steps=2, taper=0.25)
        form.spot(part, -0.85, 0.52, 0.055 * r, "e4fbf4", lift, 8)
    m.fit(part, at, stand(axis), soft=60)


def knurl(count, depth, y0, y1):
    """A gripped rim: shallow cuts between two heights."""

    def shape(a, r, y):
        return r - depth * (np.cos(count * a) < 0) * (y > y0) * (y < y1), y

    return shape


def knob(m, at, axis, r, w, tone=BRASS, n=18, seed=0):
    """A milled hand wheel, w deep, facing out along its spindle."""
    rows = [(r * 0.3, 0.0), (r * 0.84, 0.0), (r, w * 0.16), (r, w * 0.84), (r * 0.84, w), (r * 0.5, w), (r * 0.4, w * 0.86), (r * 0.2, w * 1.06), (0.0, w * 1.08)]
    spun(m, rows, tone, n, at=at, axis=axis, shape=knurl(n // 2, r * 0.08, w * 0.1, w * 0.9), edge=0.7, seed=seed, soft=40)


def collar(m, E, d, t, width, r, within, tone=PALE, n=36, *, groove=True, seed=0):
    """A brass ring on a tube, at a distance along its axis. within gives the tube's radius at each end."""
    h, b = width / 2, min(width * 0.16, 0.03)
    middle = [(r, -h * 0.5), (r - b * 0.6, 0), (r, h * 0.5)] if groove else [(r, -h + b), (r, h - b)]
    spun(m, [(within[0], -h), (r - b * 0.8, -h), *middle, (r - b * 0.8, h), (within[1], h)], tone, n, at=E + d * t, axis=d, edge=0.55, seed=seed)


def hoops(m, E, d, rows, tone, n, proud=0.0):
    """Flat painted lines round a tube. Each is (distance, half width, radius)."""
    for t, w, r in rows:
        spun(m, [(r + 0.0008, t - w), (r + 0.0008 + proud, t + w)] if not proud else [(r, t - w), (r + proud, t), (r, t + w)], tone, n, at=E, axis=d, edge=0.4)


def sky_telescope():
    """A tapering glass with two draw tubes and a deep dew cap. It leans on its eyecup."""
    m = Ware(ao=0.1, rough=0.54)
    d = unit(V(0.55, 0.62, 0.55))
    E = V(-0.6465, 0.211, -0.6465)
    up = stand(d)
    side = up[:, 0]

    def well(c, a, s, p, q):
        return lay(c, "141b2b", 0.8 * smooth(0.17, 0.1, np.hypot(p[..., 0], p[..., 2])) * (s < 0.3))

    # Eyecup, with a small lens at the bottom of the well.
    cup = [(0.09, 0.05), (0.115, 0.03), (0.15, 0.006), (0.2, -0.002), (0.26, 0.0), (0.284, 0.018), (0.286, 0.05), (0.266, 0.085), (0.234, 0.112), (0.224, 0.145), (0.227, 0.172), (0.19, 0.186)]
    spun(m, cup, INDIGO, 36, at=E, axis=d, seed=1, paint=well, edge=0.55)
    lens(m, E + d * 0.046, -d, 0.1, n=18, rows=3, glint=False, bulge=0.2)
    spun(m, [(0.19, 0.17), (0.19, 0.42)], PALE, 32, at=E, axis=d, seed=2, shine=0.5)
    hoops(m, E, d, [(t, 0.006, 0.19) for t in (0.235, 0.3, 0.365)], ("d99c3c", "f3cc7c", "8a4f22"), 32, 0.0035)
    collar(m, E, d, 0.435, 0.085, 0.256, (0.188, 0.232), BRASS, seed=3)
    spun(m, [(0.234, 0.45), (0.243, 0.72), (0.25, 1.0)], INDIGO, 36, at=E, axis=d, seed=4, shine=0.5)
    # A copper ring to grip, then the wheels that rack it out.
    grip = [(0.24, 0.573), (0.262, 0.577), (0.273, 0.59), (0.273, 0.69), (0.262, 0.703), (0.24, 0.707)]
    spun(m, grip, COPPER, 60, at=E, axis=d, seed=5, edge=0.7, shape=knurl(30, 0.009, 0.58, 0.7), soft=40)
    mount = E + d * 0.862 - up[:, 2] * 0.262
    bar(m, [mount + up[:, 2] * 0.012 + d * q for q in (-0.085, 0.085)], 0.075, 0.13, BRASS, up=up[:, 2], bevel=0.2, seed=8)
    rod(m, [mount - side * 0.1, mount + side * 0.1], 0.022, PALE, 10, ends=False, seed=6)
    for s in (-1, 1):
        knob(m, mount + side * s * 0.092, side * s, 0.066, 0.056, seed=7)
    collar(m, E, d, 1.02, 0.12, 0.327, (0.248, 0.29), PALE, 40, seed=9)
    # The barrel is lapped in ochre leather, stitched down one side and strapped near the front.
    main, lap = [(0.294, 1.05), (0.318, 1.25), (0.35, 1.5), (0.378, 1.74)], 2.02

    def hide(c, a, s, p, q):
        return lay(c, TUBE[2], 0.55 * near(a, lap - 0.05, 0.09) * (np.sin(a - lap + 0.05) < 0.02))

    spun(m, main, TUBE, 44, at=E, axis=d, seed=10, shine=0.5, paint=hide)
    part = Mesh()
    out = up @ V(sin(lap), 0, cos(lap))
    across = np.cross(out, d)
    for i in range(16):
        q = E + d * (1.105 + 0.0305 * i)
        q = q + out * (np.interp(1.105 + 0.0305 * i, [p[1] for p in main], [p[0] for p in main]) + 0.0025)
        part.face([q - across * 0.02 - d * 0.0045, q - across * 0.02 + d * 0.0035, q + across * 0.02 + d * 0.0115, q + across * 0.02 + d * 0.0035], "f6cf92", out, norm=out)
    m.fit(part)
    spun(m, [(0.352, 1.585), (0.374, 1.588), (0.379, 1.596), (0.3845, 1.65), (0.381, 1.657), (0.36, 1.66)], LEATHER, 44, at=E, axis=d, edge=0.6, seed=11)
    # Strap end and buckle.
    R = np.column_stack((-up[:, 2], d, side))
    tail = [E + d * 1.622 + up @ V(sin(a), 0, cos(a)) * 0.3885 for a in np.linspace(pi / 2 + 0.05, pi / 2 + 0.42, 6)]
    bar(m, tail, [0.058, 0.058, 0.056, 0.05, 0.026], 0.012, LEATHER, up=d, bevel=0.25, seed=12)
    buckle = E + d * 1.622 + side * 0.3895
    plate(m, [(-0.044, -0.05), (0.044, -0.05), (0.044, 0.05), (-0.044, 0.05)], 0.016, PALE, at=buckle, R=R, bevel=0.0045, holes=[[(-0.03, -0.034), (0.03, -0.034), (0.03, 0.034), (-0.03, 0.034)]])
    rod(m, [buckle - R[:, 0] * 0.034 + side * 0.006, buckle + R[:, 0] * 0.046 + side * 0.008], 0.0062, PALE, 6)
    # Dew cap with set screws, and the glass well back inside it.
    cap = [(0.37, 1.7), (0.42, 1.702), (0.438, 1.714), (0.442, 1.732), (0.434, 1.75), (0.442, 1.775), (0.456, 1.94), (0.472, 1.954), (0.4815, 1.976), (0.4815, 2.006), (0.472, 2.026), (0.448, 2.032), (0.426, 2.024), (0.398, 1.99), (0.388, 1.95)]
    spun(m, cap, BRASS, 48, at=E, axis=d, seed=12, edge=0.7, shine=0.42)
    for i in range(6):
        a = (i + 0.5) * tau / 6
        out = up @ V(sin(a), 0, cos(a))
        stud(m, E + d * 1.85 + out * 0.4475, out, 0.018, PALE, 9, slot=True)
    spun(m, [(0.394, 1.978), (0.386, 1.95), (0.366, 1.949), (0.348, 1.915)], INDIGO, 48, at=E, axis=d, seed=13, edge=0.8)
    lens(m, E + d * 1.926, d, 0.356, n=48, bulge=0.13)
    return m


def refractor():
    """A long observatory refractor in a fork mount on a low tripod."""
    m = Ware(ao=0.2, rough=0.54)
    E, F = V(1.546, 0.193, 1.546), V(-1.252, 3.062, -1.252)
    d = unit(F - E)
    up = stand(d)
    side = up[:, 0]
    plum = ("5b2f33", "8f5753", "2d1619")
    # Eyepiece and draw tubes.
    spun(m, [(0.08, 0.05), (0.13, 0.012), (0.17, 0.0), (0.216, 0.004), (0.235, 0.032), (0.23, 0.075), (0.196, 0.115), (0.15, 0.13)], ("2b2840", "66617f", "141320"), 24, at=E, axis=d, seed=1, edge=0.7)
    lens(m, E + d * 0.04, -d, 0.09, n=14, rows=3, glint=False, bulge=0.2)
    collar(m, E, d, 0.17, 0.09, 0.218, (0.15, 0.155), PALE, 22, seed=2, groove=False)
    spun(m, [(0.158, 0.2), (0.158, 0.52)], plum, 22, at=E, axis=d, seed=3, shine=0.5)
    collar(m, E, d, 0.545, 0.1, 0.24, (0.156, 0.205), PALE, 22, seed=4, groove=False)
    spun(m, [(0.207, 0.58), (0.207, 1.06)], PALE, 28, at=E, axis=d, seed=5, shine=0.5)
    hoops(m, E, d, [(0.68, 0.01, 0.207), (0.8, 0.01, 0.207)], ("cf9136", "f3cc7c", "8a4f22"), 28)
    # Rack housing and a pair of milled focus wheels.
    q = E + d * 0.93 - up[:, 2] * 0.22
    bar(m, [q + d * v for v in (-0.15, 0.15)], 0.13, 0.2, BRASS, up=up[:, 2], bevel=0.2, seed=6)
    rod(m, [q - up[:, 2] * 0.01 - side * 0.17, q - up[:, 2] * 0.01 + side * 0.17], 0.034, PALE, 8, ends=False)
    for s in (-1, 1):
        knob(m, q - up[:, 2] * 0.01 + side * s * 0.155, side * s, 0.12, 0.09, seed=7, n=14)
    tail = [(0.2, 1.02), (0.27, 1.035), (0.272, 1.08), (0.37, 1.14), (0.44, 1.25), (0.46, 1.33), (0.42, 1.365)]
    spun(m, tail, BRASS, 32, at=E, axis=d, seed=8, edge=0.8, shine=0.42)
    # Main tube with its bands.
    spun(m, [(0.424, 1.34), (0.432, 2.4), (0.44, 4.1)], TUBE, 32, at=E, axis=d, seed=9, shine=0.55, size=2.4)
    for t in (1.8, 3.44):
        collar(m, E, d, t, 0.15, 0.482, (0.42, 0.42), PALE, 32, seed=int(t * 9), groove=t > 3)
    mid = E[0] / -d[0]
    spun(m, [(0.479, mid - 0.24), (0.484, mid), (0.479, mid + 0.24)], MOUNT, 32, at=E, axis=d, seed=10, edge=0.5, shine=0.5)
    for t in (mid - 0.255, mid + 0.255):
        collar(m, E, d, t, 0.085, 0.498, (0.42, 0.42), PALE, 32, seed=11, groove=False)
    # Dew cap and object glass.
    cap = [(0.43, 4.03), (0.494, 4.036), (0.508, 4.06), (0.504, 4.115), (0.49, 4.14), (0.534, 4.64), (0.58, 4.665), (0.603, 4.725), (0.603, 4.79), (0.58, 4.842), (0.54, 4.84), (0.5, 4.74)]
    spun(m, cap, BRASS, 36, at=E, axis=d, seed=12, edge=0.75, shine=0.42, size=2)
    hoops(m, E, d, [(t, 0.017, 0.493 + (t - 4.14) / 0.5 * 0.044) for t in (4.25, 4.32)], INDIGO, 36)
    for i in range(6):
        a = (i + 0.5) * tau / 6
        out = up @ V(sin(a), 0, cos(a))
        stud(m, E + d * 4.49 + out * 0.5195, out, 0.027, PALE, 6, slot=True)
    spun(m, [(0.504, 4.77), (0.496, 4.728), (0.458, 4.68)], INDIGO, 36, at=E, axis=d, seed=13, edge=0.8)
    lens(m, E + d * 4.704, d, 0.47, n=36, rows=4, bulge=0.13, tones=("a6e2cf", "3c9c92", "246d79", "163c50"))
    # Finder scope, carried on two posts.
    fo = E + up[:, 2] * 0.625
    for t in (2.04, 2.86):
        o = E + d * t
        bar(m, [o + up[:, 2] * 0.42, o + up[:, 2] * 0.6], 0.07, 0.05, BRASS, up=d, bevel=0.2, seed=14)
        spun(m, [(0.058, t - 0.036), (0.088, t - 0.024), (0.088, t + 0.024), (0.058, t + 0.036)], PALE, 14, at=fo, axis=d, edge=0.5)
    spun(m, [(0.0, 1.63), (0.04, 1.626), (0.058, 1.622), (0.06, 1.66), (0.043, 1.69), (0.043, 1.78), (0.064, 1.79), (0.064, 1.84), (0.05, 1.85)], BRASS, 14, at=fo, axis=d, seed=15, edge=0.6)
    spun(m, [(0.056, 1.83), (0.063, 3.02)], INDIGO, 14, at=fo, axis=d, seed=16, shine=0.5)
    spun(m, [(0.06, 2.98), (0.08, 2.985), (0.084, 3.12), (0.093, 3.135), (0.093, 3.165), (0.078, 3.17), (0.068, 3.13)], BRASS, 16, at=fo, axis=d, seed=17, edge=0.6)
    lens(m, fo + d * 3.13, d, 0.07, n=12, rows=2, glint=False, bulge=0.2)
    # Fork, turntable and tripod.
    O = V(0, E[1] + d[1] * mid, 0)
    h = unit(V(1, 0, -1))
    R = np.column_stack((np.cross(Y, h), Y, h))
    cheek = [(-0.24, 0.84), (0.24, 0.84), (0.2, 1.08), (0.135, 1.5), *[(0.15 * cos(a), O[1] + 0.15 * sin(a)) for a in np.linspace(-0.45, pi + 0.45, 10)], (-0.135, 1.5), (-0.2, 1.08)]
    for s in (-1, 1):
        plate(m, cheek, 0.085, MOUNT, at=h * s * 0.575, R=R, bevel=0.017, seed=18, size=2)
        spun(m, [(0.075, -0.1), (0.075, 0.045), (0.112, 0.05), (0.12, 0.085), (0.096, 0.104), (0.045, 0.108), (0.03, 0.132), (0.0, 0.134)], BRASS, 16, at=O + h * s * 0.575, axis=h * s, edge=0.7, seed=19)
    spun(m, [(0.0, 0.7), (0.44, 0.712), (0.6, 0.738), (0.64, 0.765), (0.64, 0.835), (0.62, 0.86), (0.0, 0.868)], MOUNT, 36, seed=20, edge=0.7, size=2)
    spun(m, [(0.636, 0.776), (0.656, 0.8), (0.636, 0.824)], PALE, 40, edge=0.4)
    # An azimuth circle let into the table.
    spun(m, [(0.585, 0.8655), (0.51, 0.8675)], ("d99c3c", "f3cc7c", "8a4f22"), 40, edge=0)
    part = Mesh()
    for i in range(36):
        a, r = i * tau / 36, 0.53 if i % 3 == 0 else 0.553
        o, w = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a)) * 0.0045
        part.face([o * r - w + Y * 0.8685, o * 0.577 - w + Y * 0.867, o * 0.577 + w + Y * 0.867, o * r + w + Y * 0.8685], "4a2a1c", Y, norm=Y)
    m.fit(part)
    for i in range(3):
        a = np.arctan2(-1, -1) + i * tau / 3
        out = V(sin(a), 0, cos(a))
        top, foot = out * 0.42 + Y * 0.71, out * 1.2 + Y * 0.035
        w = unit(foot - top)
        bar(m, [top, top + w * 0.12, foot], [0.12, 0.125, 0.092], [0.1, 0.105, 0.078], MOUNT, up=out, bevel=0.2, seed=21 + i, ends=False)
        bar(m, [top - w * 0.02, top + w * 0.15], 0.15, 0.128, BRASS, up=out, bevel=0.18, seed=22 + i)
        bar(m, [foot - w * 0.26, foot - w * 0.03], [0.128, 0.112], [0.112, 0.098], BRASS, up=out, bevel=0.2, seed=23 + i)
        spun(m, [(0.0, 0.0), (0.07, 0.0), (0.072, 0.026), (0.03, 0.07)], LEATHER, 10, at=V(foot[0], 0, foot[2]), seed=24)
        rod(m, [out * 0.86 + Y * 0.352, out * 0.1 + Y * 0.3], 0.021, BRASS, 6, seed=25, ends=False)
    spun(m, [(0.0, 0.262), (0.115, 0.264), (0.128, 0.29), (0.115, 0.334), (0.036, 0.342), (0.026, 0.362), (0.0, 0.365)], PALE, 18, edge=0.6)
    return m


# Planets

SEA = ("1f8088", "7fd0c4", "0d4753")


def orb(r, rows=12):
    """The profile of a ball about its own centre."""
    return [(max(0.0, r * sin(t)), -r * cos(t)) for t in np.linspace(0, pi, rows + 1)]


def isle(part, r, lon, lat, size, seed, *, stretch=1.0, lift=0.02, n=16):
    """A raised patch of land that follows the curve of a globe, with a thin sandy shore."""
    rng = Random(seed)
    c = V(sin(lon) * cos(lat), sin(lat), cos(lon) * cos(lat))
    e = V(cos(lon), 0, -sin(lon))
    up = np.cross(c, e)
    a = np.arange(n) * tau / n
    ph = [rng.uniform(0, tau) for _ in range(3)]
    reach = size * (1 + 0.22 * np.sin(2 * a + ph[0]) + 0.17 * np.sin(3 * a + ph[1]) + 0.05 * np.sin(5 * a + ph[2]))
    rows = []
    for k, h in ((0.42, 1.0), (0.78, 1.0), (0.93, 0.8), (1.0, -0.9)):
        q = reach * k
        rows.append((c * np.cos(q)[:, None] + (e * np.cos(a)[:, None] * stretch + up * np.sin(a)[:, None]) * np.sin(q)[:, None]) * r * (1 + lift * h))
    # Woods on one side, dry grass on the other.
    grass = np.array([blend("6f9a48", "b3c767", 0.5 + 0.5 * sin(b + ph[0])) for b in a])
    heart = lay(grass, "8fb256", np.full(n, 0.6))
    for i in range(n):
        j = (i + 1) % n
        part.face([c * r * (1 + lift), rows[0][i], rows[0][j]], ["8fb256", heart[i], heart[j]], c)
    shore = np.broadcast_to(rgb("ecd89a"), (n, 3))
    skin(part, np.array(rows)[::-1], np.array([np.broadcast_to(rgb("b9a064"), (n, 3)), shore, grass, heart]))


def sun(m, at, r, *, n=32, rows=13, rays=12, seed=1, marks=22, tone=("f3af2f", "ffe08a", "b8641c")):
    """A gilt sun with painted curls of flame and a crown of cut rays."""

    def curls(part, form):
        rng = Random(seed)
        for i in range(marks):
            # Curls wind the same way round, light over dark.
            a, s, w = i * 2.39996 + rng.uniform(-0.2, 0.2), 0.17 + 0.66 * (i + 0.5) / marks, rng.uniform(0.7, 1.1)
            up = 0.06 * (1 if i % 2 else -1)
            path = [(a, s), (a + w * 0.3, s + up), (a + w * 0.65, s + up * 0.7), (a + w, s - up * 0.5)]
            form.stroke(part, path, r * rng.uniform(0.1, 0.17), ("fdc84c", "f09a29", "f9bd3f")[i % 3], (0.006 + 0.002 * (i % 3)) * r, steps=2)

    def warm(c, a, s, p, q):
        return lay(c, "ea861f", 0.5 * smooth(0.0, 0.7, mottle(p / r, 1.9, seed)))

    spun(m, orb(r, rows), tone, n, at=at, seed=seed, marks=curls, paint=warm, edge=0.12, shine=0.2, size=r * 6)
    if rays:
        out = [((r * (1.42 if i % 4 == 0 else 1.27) if i % 2 == 0 else r * 1.05) * V(sin(b), cos(b), 0))[:2] for i, b in enumerate(np.arange(rays * 2) * pi / rays)]
        hole = [(r * 0.955 * sin(b), r * 0.955 * cos(b)) for b in np.arange(18) * tau / 18]
        plate(m, out, r * 0.1, PALE, at=at, R=rot(-90, X), bevel=r * 0.03, holes=[hole], seed=seed)


LANDS = ((0.5, 0.35, 0.42, 1.25), (1.9, -0.25, 0.4, 0.8), (3.2, 0.3, 0.46, 1.3), (4.5, -0.1, 0.34, 0.9), (5.5, 0.5, 0.3, 1.1))


def world(m, at, r, *, n=28, rows=11, R=None, sea=SEA, seed=1, coast=16):
    """A little blue world with raised land, white poles and brushed cloud."""
    part, form = Mesh(), Turned(orb(r, rows))
    T = np.eye(3) if R is None else R

    def water(a, s, p, q):
        c = coat(sea, p, q @ T.T, shine=0.3, seed=seed, size=r * 5)
        c = lay(c, sea[1], 0.24 * smooth(0.1, 0.8, mottle(p / r, 2.4, seed + 1)))
        return lay(c, "eef6ea", 0.92 * smooth(0.925, 0.955, np.abs(p[..., 1]) / r))

    form.draw(part, n, water)
    for i, (lon, lat, size, stretch) in enumerate(LANDS):
        isle(part, r, lon, lat, size, seed + i, stretch=stretch, n=coast)
    rng = Random(seed + 9)
    for _ in range(7):
        a, s, w = rng.uniform(0, tau), rng.uniform(0.28, 0.75), rng.uniform(0.5, 0.95)
        form.stroke(part, [(a, s), (a + w * 0.4, s + 0.02), (a + w, s - 0.012)], 0.085 * r, "e6f2ea", 0.03 * r, steps=3)
    m.fit(part, at, R, soft=60)


def banded(m, at, r, bands, *, n=26, R=None, seed=1, spot=None):
    """A gas giant. bands lists (upper edge from -1 to 1, tone) from the south up."""
    part, form = Mesh(), Turned(orb(r, 9))
    T, last = np.eye(3) if R is None else R, 0.0
    for edge, tone in bands:
        s = np.arccos(-np.clip(edge, -1, 1)) / pi

        def cloud(a, q, p, w, tone=tone):
            # Each belt is brushed along its length.
            streak = 0.05 * np.sin(3 * a + 40 * q + seed) + 0.035 * np.sin(8 * a - 60 * q)
            return coat((tone, tint(tone, 1.2), tint(tone, 0.6)), p, unit_rows(p) @ T.T, shine=0.3, seed=seed, size=r * 5) * (1 + streak)[..., None]

        # Ride just outside the ball so that every belt keeps a round edge.
        Turned([(r * sin(t), -r * cos(t)) for t in np.unique(np.r_[last, form.s[(form.s > last + 0.02) & (form.s < s - 0.02)], s]) * pi]).draw(part, n, cloud)
        last = s
    if spot:
        a, y, size, tones = spot
        s = np.arccos(-y) / pi
        form.spot(part, a, s, size * r, tones[0], 0.014 * r, 14, 0.6)
        form.spot(part, a, s, size * r * 0.62, tones[1], 0.02 * r, 12, 0.55)
    m.fit(part, at, R, soft=60)


def unit_rows(p):
    return p / np.linalg.norm(p, axis=-1, keepdims=True)


def halo(m, at, r0, r1, tones, R, n=36):
    """A flat planetary ring with a thickness to it."""
    part, w, h = Mesh(), (r1 - r0) / len(tones), (r1 - r0) * 0.07
    for i, tone in enumerate(tones):
        Turned([(r0 + w * (i + 1), h), (r0 + w * i, h)]).draw(part, n, tone)
    Turned([(r0, h), (r0, -h), (r1, -h), (r1, h)]).draw(part, n, tint(tones[-1], 0.8))
    m.fit(part, at, R, soft=40)


ROSE = [(-0.8, "6e1c34"), (-0.56, "a3304a"), (-0.36, "e0917a"), (-0.1, "b03a50"), (0.14, "f0b892"), (0.38, "9c2844"), (0.6, "d9776a"), (0.84, "a8324c"), (1.0, "c65c5c")]
SCARLET = [(-0.8, "6b1a22"), (-0.56, "b3302c"), (-0.36, "e98a5c"), (-0.1, "c43a30"), (0.14, "f2b27c"), (0.38, "b02a2c"), (0.6, "dd6a4a"), (0.84, "b9332f"), (1.0, "8f2428")]


class Orbiting(Ware):
    def glb(self, name, **kw):
        return super().glb(name, clip_name="Orbit", **kw)


def orrery():
    """Two worlds on turned arms, circling a sun. Everything above the foot turns once in 16.1 s."""
    m = Orbiting(ao=0.06, rough=0.54)
    c = V(-0.0315, 0, 0)
    spun(m, [(0.0, 0.0), (0.13, 0.0), (0.135, 0.006), (0.133, 0.017), (0.118, 0.026), (0.1, 0.03), (0.072, 0.036), (0.052, 0.05), (0.048, 0.058), (0.0, 0.058)], BRASS, 36, at=c, seed=1, edge=0.8)
    spun(m, [(0.1165, 0.0268), (0.103, 0.0302)], NAVY, 36, at=c + Y * 0.0014, edge=0)
    m.joint(len(m.faces), "Orbit", c + Y * 0.192, [(16.110731 * i / 8, 45 * i, 0, 0) for i in range(9)])
    # A toothed wheel under the hub, which the arms are pinned to.
    teeth = [(r * sin(b), r * cos(b)) for i in range(14) for b, r in (((i + q) * tau / 14, r) for q, r in ((-0.3, 0.07), (-0.16, 0.083), (0.16, 0.083), (0.3, 0.07)))]
    plate(m, teeth, 0.011, PALE, at=c + Y * 0.0655, R=rot(-90, X), bevel=0.0022, seed=2)
    spun(m, [(0.05, 0.07), (0.054, 0.074), (0.054, 0.09), (0.044, 0.097), (0.024, 0.106)], BRASS, 26, at=c, seed=3, edge=0.6)
    sun(m, c + Y * 0.2365, 0.1475, seed=4)
    big, small = V(0.64, 0.192, 0), V(-0.69, 0.192, 0)
    for path in ([(0.02, 0.083, 0), (0.16, 0.072, 0), (0.33, 0.062, 0), (0.46, 0.076, 0), (0.533, 0.113, 0)], [(-0.08, 0.083, 0), (-0.2, 0.075, 0), (-0.4, 0.074, 0), (-0.54, 0.098, 0), (-0.622, 0.143, 0)]):
        rod(m, path, [0.0165, 0.013, 0.0115, 0.0105, 0.0105], BRASS, 9, steps=3, side=Z, ends=False, seed=5)
        a, b = V(*path[-2]), V(*path[-1])
        spun(m, [(0.011, -0.03), (0.019, -0.02), (0.015, -0.005), (0.027, 0.006), (0.029, 0.018), (0.02, 0.028)], PALE, 14, at=b, axis=b - a, edge=0.5)
        spun(m, bead(0.0115, 0, 0.014, 0.0055)[::2], PALE, 12, at=V(*path[2]), axis=X, edge=0.5)
    # The path of the planets: a brass hoop, tilted and beaded.

    def orbit(t):
        return np.stack([c[0] + 0.6515 * np.cos(t), 0.192 + 0.1385 * np.sin(t), 0.5765 * np.sin(t)], axis=-1)

    hoop = orbit(np.arange(60) * tau / 60)
    rod(m, hoop, 0.0118, BRASS, 7, closed=True, side=Y, seed=6, shine=0.42)
    for i in (5, 10, 15, 20, 25, 35, 40, 45, 50, 55):
        spun(m, [(0.01, -0.012), (0.0205, -0.005), (0.0205, 0.005), (0.01, 0.012)], PALE, 10, at=hoop[i], axis=hoop[i + 1] - hoop[i - 1], edge=0.45)
    tilt = rot(-20, Z) @ rot(24)
    world(m, big, 0.1475, R=tilt, seed=3)
    for s in (-1, 1):
        spun(m, [(0.012, 0.0), (0.016, 0.004), (0.01, 0.012), (0.0, 0.014)], PALE, 10, at=big + tilt @ (Y * s * 0.1455), axis=tilt[:, 1] * s, edge=0.5)
    lean = rot(16, Z) @ rot(14, X)
    banded(m, small, 0.088, ROSE, R=lean, seed=2, spot=(0.5, -0.24, 0.27, ("f6cfa4", "c9524a")))
    halo(m, small, 0.107, 0.131, ("e8b98c", "a8374c", "f4d7a6"), lean)
    # Ferrules where the hoop enters and leaves each planet.
    t = np.linspace(0, tau, 1441)
    for q, r in ((big, 0.1475), (small, 0.088)):
        inside = np.linalg.norm(orbit(t) - q, axis=1) < r
        for k in np.flatnonzero(inside[1:] != inside[:-1]):
            spun(m, [(0.01, -0.012), (0.021, -0.006), (0.021, 0.006), (0.01, 0.012)], PALE, 10, at=orbit(t[k]), axis=orbit(t[k + 1]) - orbit(t[k]), edge=0.5)
    return m


def table():
    """A clockwork heavens on a lacquered table: a sun, two planets and a moon on their arms."""
    m = Ware(ao=0.16, rough=0.52)
    c = V(0.109, 0, 0)
    night = ("1c3a4a", "5f93a6", "0d2130")
    spun(m, [(0.0, 0.0), (0.72, 0.0), (0.737, 0.02), (0.737, 0.18)], night, 40, at=c, seed=1, size=2)
    stem = [(0.738, 0.215), (0.6, 0.275), (0.42, 0.355), (0.33, 0.49), (0.318, 0.63), (0.37, 0.78), (0.54, 0.895), (0.85, 0.955), (1.14, 0.985)]
    spun(m, stem, night, 32, at=c, seed=2, size=2, shine=0.46)
    spun(m, [(1.143, 1.05), (1.143, 1.15)], night, 46, at=c, seed=3, size=2, edge=0)
    for y, r, n in ((0.193, 0.752, 38), (1.02, 1.186, 46)):
        spun(m, [(r - 0.075, y - 0.046), (r - 0.004, y - 0.032), (r - 0.012, y), (r - 0.004, y + 0.032), (r - 0.05, y + 0.046)], BRASS, n, at=c, seed=int(r * 9), edge=0.5, size=2)
    spun(m, [(1.14, 1.137), (1.194, 1.148), (1.186, 1.182), (1.197, 1.214), (1.166, 1.229), (1.146, 1.21), (1.144, 1.186)], BRASS, 46, at=c, seed=5, edge=0.55, size=2)
    spun(m, [(0.328, 0.525), (0.35, 0.56), (0.328, 0.595)], PALE, 32, at=c, edge=0.4)
    for i in range(10):
        a = i * tau / 10
        stud(m, c + V(1.1425 * sin(a), 1.1015, 1.1425 * cos(a)), V(sin(a), 0, cos(a)), 0.02, PALE, 5)

    def sky(k, a, s, p, q):
        return lay(k, "2d6478", 0.5 * smooth(0.95, 0.15, np.hypot(p[..., 0], p[..., 2])))

    spun(m, [(1.146, 1.186), (0.6, 1.186), (0.0, 1.186)], night, 40, at=c, seed=6, size=2, paint=sky, edge=0)
    # Inlaid orbits, a dial of hours and a scatter of stars.
    part, gold = Mesh(), "e9b558"
    for r, w in ((0.976, 0.0125), (0.905, 0.006), (0.731, 0.0125), (0.483, 0.0125)):
        Turned([(r, 1.1885), (r - 2 * w, 1.1885)]).draw(part, 40, gold)
    for i in range(24):
        a = i * tau / 24
        o, w = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        mark = [o * 0.93 - o * 0.021, o * 0.93 + w * 0.012, o * 0.93 + o * 0.021, o * 0.93 - w * 0.012] if i % 2 else [o * 0.899 - w * 0.0045, o * 0.899 + w * 0.0045, o * 0.955 + w * 0.0045, o * 0.955 - w * 0.0045]
        part.face(np.array(mark) + Y * 1.1887, "f3cc7c" if i % 2 else gold, Y, norm=Y)
    rng = Random(8)
    for i in range(24):
        a, r = i * 2.39996, rng.choice((0.36, 0.57, 0.64, 0.8, 0.84, 1.02, 1.08)) + rng.uniform(-0.02, 0.02)
        at, size = V(r * sin(a), 1.1886, r * cos(a)), rng.uniform(0.014, 0.028)
        for b in (0, pi / 2):
            u, v = V(cos(b), 0, sin(b)) * size, V(-sin(b), 0, cos(b)) * size * 0.24
            part.face([at - u, at + v, at + u, at - v], ("ffe9b0", "f4cf80", "d9ecec")[i % 3], Y, norm=Y)
    for i in range(16):
        # Compass rose around the post.
        a, long = i * tau / 16, 0.27 if i % 4 == 0 else 0.21 if i % 2 == 0 else 0.155
        for s in (-1, 1):
            tip, side = V(sin(a) * long, 1.1888, cos(a) * long), V(sin(a + s * tau / 32) * 0.11, 1.1888, cos(a + s * tau / 32) * 0.11)
            part.face([V(0, 1.1888, 0), tip, side], "f6d58c" if s > 0 else "c98a35", Y, norm=Y)
    m.fit(part, c)
    # The post, with a wheel for each arm.
    spun(m, [(0.108, 1.186), (0.116, 1.205), (0.088, 1.228), (0.06, 1.265), (0.05, 1.37), (0.05, 1.7), (0.046, 1.775)], BRASS, 18, at=c, seed=7, shine=0.5, edge=0.8)
    for y in (1.427, 1.633):
        spun(m, [(0.049, y - 0.05), (0.067, y - 0.034), (0.067, y - 0.02), (0.083, y - 0.015), (0.083, y + 0.015), (0.067, y + 0.02), (0.067, y + 0.034), (0.049, y + 0.05)], PALE, 16, at=c, edge=0.5, soft=40)
    spun(m, [(0.046, 1.732), (0.074, 1.742), (0.074, 1.764), (0.044, 1.782)], PALE, 16, at=c, edge=0.5)
    sun(m, V(0.109, 2.087, 0), 0.3275, n=32, rows=14, rays=0, seed=5, marks=14)
    spun(m, [(0.324, -0.014), (0.339, 0.0), (0.324, 0.014)], PALE, 36, at=(0.109, 2.087, 0), axis=unit(V(0.32, 1, 0.12)), edge=0.6)
    red, blue, r = V(0.804, 2.093, 0), V(-0.89, 1.887, 0), 0.181
    for path, ball in (([(0.17, 1.633, 0), (0.42, 1.633, 0), (0.68, 1.64, 0), (0.782, 1.7, 0), (0.804, 1.81, 0), (0.804, 1.925, 0)], red), ([(0.05, 1.427, 0), (-0.32, 1.427, 0), (-0.74, 1.434, 0), (-0.865, 1.495, 0), (-0.89, 1.6, 0), (-0.89, 1.72, 0)], blue)):
        s = np.sign(ball[0])
        rod(m, path, [0.031, 0.028, 0.026, 0.024, 0.022], BRASS, 9, steps=2, side=Z, ends=False, seed=8, shine=0.42)
        spun(m, [(0.022, -0.05), (0.037, -0.037), (0.029, -0.022), (0.052, 0.0), (0.058, 0.018), (0.04, 0.034)], PALE, 12, at=ball - Y * r, edge=0.5)
        for x in (0.3, 0.55):
            spun(m, [(0.026, -0.016), (0.041, 0.0), (0.026, 0.016)], PALE, 12, at=(ball[0] * x + c[0] * (1 - x), path[1][1], 0), axis=X, edge=0.45)
        # A counterweight balances each arm on the far side of the post.
        q = V(c[0] - s * 0.06, path[0][1], 0)
        rod(m, [q, q - X * s * 0.13], 0.018, BRASS, 8, ends=False)
        spun(m, [(0.018, 0.0), (0.045, 0.018), (0.046, 0.05), (0.034, 0.072), (0.0, 0.08)], BRASS, 14, at=q - X * s * 0.12, axis=-X * s, edge=0.6)
    banded(m, red, r, SCARLET, n=24, R=rot(-14, Z) @ rot(8, X), seed=4, spot=(0.75, -0.24, 0.26, ("f7cf9c", "b8322c")))
    world(m, blue, r, n=24, rows=10, coast=13, R=rot(18, Z) @ rot(200), seed=6, sea=("2f78c2", "9ccdf0", "163a78"))
    # The moon rides a wire from the blue planet.
    rod(m, [(-1.062, 1.887, 0), (-1.15, 1.887, 0)], 0.009, BRASS, 8, ends=False)
    spun(m, [(0.011, -0.004), (0.022, 0.0), (0.022, 0.012), (0.011, 0.018)], PALE, 10, at=(-1.071, 1.887, 0), axis=-X, edge=0.5)

    def craters(part, form):
        for a, y, k in ((0.35, 0.2, 0.3), (0.95, -0.35, 0.22), (-0.35, -0.2, 0.2), (0.15, 0.62, 0.17), (1.7, 0.15, 0.27), (3.0, 0.1, 0.3), (4.3, 0.1, 0.26)):
            q = np.arccos(-y) / pi
            form.spot(part, a, q, 0.084 * k, "fff3cf", 0.0016, 8)
            form.spot(part, a + 0.035, q - 0.008, 0.084 * k * 0.82, "cfae74", 0.0026, 8)

    spun(m, orb(0.084, 8), ("f3dba6", "fff6d8", "a8814c"), 16, at=(-1.223, 1.887, 0), seed=9, marks=craters, edge=0.1, size=0.5)
    return m


# Brazier


def petal(m, bearing, spine, wide, tone, *, cup=0.55, thick=0.014, rows=6, inside=None):
    """A cupped petal with a creased midrib. spine runs (radius, height) from root to tip."""
    path = catmull([(r, y, 0) for r, y in spine], 4)[:, :2]
    t = np.linspace(0, 1, rows + 1)
    pick = np.interp(t, np.linspace(0, 1, len(path)), np.arange(len(path)))
    mid = np.array([[np.interp(q, np.arange(len(path)), path[:, k]) for k in (0, 1)] for q in pick])
    along = np.gradient(mid, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    out, side = V(sin(bearing), 0, cos(bearing)), V(cos(bearing), 0, -sin(bearing))
    u = np.linspace(-1, 1, 7)
    w = wide / 2 * np.where(t < 1, np.sin(pi * np.clip(0.13 + 0.87 * t, 0, 1) ** 1.15) ** 0.72, 0.0) + 0.0006
    P, N = np.zeros((rows + 1, 7, 3)), np.zeros((rows + 1, 7, 3))
    for i, ((r, y), (dr, dy)) in enumerate(zip(mid, along)):
        face = out * dy - Y * dr
        P[i] = out * r + Y * y + side * (u * w[i])[:, None] - face * (cup * w[i] * np.abs(u) ** 1.8)[:, None] + face * (0.007 * (1 - np.minimum(np.abs(u) * 3, 1)))[:, None]
        N[i] = face + side * (u * cup * 1.5)[:, None]
    N /= np.linalg.norm(N, axis=2)[..., None]
    back = P - N * (thick * (1 - np.abs(u) ** 3))[None, :, None] * np.sin(pi * np.clip(t, 0, 1))[:, None, None].clip(0) ** 0.5
    _, lit, deep = tone
    rim = smooth(0.62, 1.0, np.abs(u))[None] * np.ones((rows + 1, 1))

    def grade(c, k):
        # Dark at the root, pale at the tip.
        c = lay(c, deep, k * smooth(0.55, 0.0, t)[:, None] * np.ones(7))
        return lay(c, lit, 0.45 * smooth(0.55, 1.0, t)[:, None] * np.ones(7))

    outer = lay(grade(coat(tone, P, N, shine=0.3, seed=3), 0.75), lit, 0.62 * rim)
    outer = lay(outer, deep, 0.34 * (np.abs(np.abs(u) - 1 / 3) < 0.05)[None] * smooth(1.0, 0.5, t)[:, None])
    heart = lay(grade(coat(tone, back, -N, shine=0.2, seed=4) * 0.8, 0.85), lit, 0.5 * rim)
    if inside:
        heart = lay(heart, inside, 0.55 * smooth(0.0, 0.35, t)[:, None] * smooth(1.0, 0.45, t)[:, None] * np.ones(7))
    part = Mesh()
    skin(part, P, np.clip(outer, 0, 255), wrap=False)
    skin(part, back[:, ::-1], np.clip(heart[:, ::-1], 0, 255), wrap=False)
    m.fit(part, soft=50)


def flame(m, foot, height, wide, *, lean=(0, 0), sway=0.0, turn=0.0, tones=("ffe79a", "ffc436", "ee7c16", "bf3806"), n=8, rows=7):
    """A licking tongue of fire. It is painted to look lit from inside, so it catches no shade."""
    part = Mesh()
    a, foot = np.arange(n) * tau / n, V(*foot)
    grid, norm, c = [], [], []
    for t in np.linspace(0, 1, rows + 1):
        r = wide / 2 * (sin(pi * (0.17 + 0.83 * t) ** 0.78) ** 0.85 * (1 - 0.45 * t) if t < 1 else 0.0)
        mid = foot + Y * height * t + V(lean[0], 0, lean[1]) * t**1.5 + V(cos(turn), 0, sin(turn)) * sway * sin(pi * 1.6 * t) * t
        fold = 1 + 0.13 * np.cos(3 * a + turn + 2.4 * t)
        ring = np.stack([np.sin(a + 1.1 * t), 0 * a, np.cos(a + 1.1 * t)], axis=1)
        grid.append(mid + ring * (r * fold)[:, None])
        norm.append(ring * 0.35 + V(-0.3, 0.75, 0.42))
        q = t + 0.12 * np.cos(3 * a + turn + 2.4 * t)
        c.append(ramp(q, [(0.0, tones[0]), (0.3, tones[1]), (0.62, tones[2]), (1.0, tones[3])]))
    grid, norm, c = np.array(grid), np.array(norm), np.array(c)
    norm /= np.linalg.norm(norm, axis=2)[..., None]
    for i in range(rows):
        for j in range(n):
            k = (j + 1) % n
            for tri in (((i, j), (i, k), (i + 1, k)), ((i, j), (i + 1, k), (i + 1, j))):
                p = [grid[x] for x in tri]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-8:
                    part.face(p, [c[x] for x in tri], norm=[norm[x] for x in tri])
    m.fit(part)


def coal(m, at, r, seed, hot=True):
    """A broken coal: dark on top, glowing where it touches its neighbours."""
    rng, part = Random(seed), Mesh()
    rows = []
    for k, y, n in ((0.55, -0.75, 6), (1.0, -0.1, 6), (0.86, 0.5, 6), (0.3, 0.86, 6)):
        b = rng.uniform(0, 1)
        rows.append([V(r * k * rng.uniform(0.82, 1.15) * sin(a), r * y * rng.uniform(0.85, 1.15), r * k * rng.uniform(0.82, 1.15) * cos(a)) for a in np.arange(n) * tau / n + b * 0.4])
    ember = [("ffb63c", "ff7a1c"), ("f0591a", "7a2a1e"), ("4a2b2c", "3a2529"), ("6d5452", "55403f")] if hot else [("33272d", "2b2127")] * 2 + [("4a3b3f", "3c2f35"), ("75666a", "5e5055")]
    for i in range(3):
        for j in range(6):
            q = [rows[i][j], rows[i][(j + 1) % 6], rows[i + 1][(j + 1) % 6], rows[i + 1][j]]
            part.face(q, [ember[i][j % 2]] * 2 + [ember[i + 1][j % 2]] * 2, np.mean(q, axis=0))
    part.face(rows[-1], ember[-1][0], Y)
    m.fit(part, at, rot(rng.uniform(0, 360)) @ rot(rng.uniform(-25, 25), X), soft=20)


def brazier(lit):
    """A bronze fire bowl held in two rows of copper petals, on an eight-sided stone."""
    m = Ware(ao=0.1, rough=0.6)
    turn = pi / 8
    slate, navy, gilt = ("576178", "8791aa", "2f3549"), ("232d4a", "5d6f9c", "10152a"), ("cf8f3e", "f8d08a", "6e3b1b")
    bronze, copper = ("7d5a46", "c39b7a", "3e2822"), ("a95d38", "eba977", "4f261a")
    prism(m, 8, edged([(0.0, 0.0), (0.53, 0.0), (0.53, 0.118), (0.514, 0.132), (0.478, 0.132), (0.478, 0.205), (0.462, 0.22), (0.36, 0.22)], [0, 0.008, 0.01, 0.008, 0.006, 0.01, 0.008, 0], hold=1.1), slate, turn=turn, cut=0.013, seed=1, size=2, shine=0.16, edge=0.8)
    rng, part = Random(4), Mesh()
    for i in range(30):
        # Chisel marks and small losses on the stone.
        a, low = (i % 8) * tau / 8, i % 3 != 0
        out, side = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        half = (0.53 if low else 0.478) * cos(tau / 16) + 0.0012
        u, y, w = rng.uniform(-0.15, 0.15), rng.uniform(0.025, 0.1) if low else rng.uniform(0.15, 0.195), rng.uniform(0.014, 0.036)
        h = w * rng.uniform(0.16, 0.3)
        part.face([out * half + side * (u + w * x) + Y * (y + h * v) for x, v in ((-1, -0.3), (-0.2, -1), (1, 0.1), (0.2, 1))], rng.choice(("6a7590", "4a546c", "76819c")), out, norm=out)
    m.fit(part)
    form = spun(m, curve([(0.388, 0.212), (0.392, 0.238), (0.372, 0.275), (0.335, 0.335), (0.312, 0.395), (0.306, 0.43)], 1), navy, 40, seed=2, size=1.5, shine=0.42)
    for y in (0.262, 0.4):
        spun(m, band_on(form, y, 0.012, 0.004, fine=True), ("e2a548", "ffe09a", "a9641f"), 40, edge=0.5)
    spun(m, [(0.298, 0.42), (0.322, 0.428), (0.336, 0.45), (0.33, 0.47), (0.336, 0.49), (0.322, 0.511), (0.255, 0.519)], gilt, 40, seed=3, edge=0.6, size=1.5)
    spun(m, [(0.276, 0.51), (0.262, 0.545), (0.228, 0.625), (0.207, 0.71), (0.2, 0.8)], bronze, 32, seed=4, size=1.5, shine=0.46)
    spun(m, [(0.215, 0.64), (0.242, 0.652), (0.242, 0.672), (0.205, 0.684)], gilt, 32, seed=5, edge=0.6)
    # Bowl, with a soot-dark hollow.
    under = [(0.19, 0.772), (0.262, 0.785), (0.36, 0.83), (0.436, 0.9), (0.47, 0.96), (0.476, 0.985)]
    spun(m, under, gilt, 40, seed=6, edge=0.6, size=1.5)
    spun(m, [(0.468, 0.98), (0.462, 1.04), (0.452, 1.1)], navy, 40, seed=7, size=1.5, shine=0.4)
    for y, r in ((0.992, 0.478), (1.075, 0.466)):
        spun(m, [(r - 0.016, y - 0.012), (r, y), (r - 0.016, y + 0.012)], gilt, 40, edge=0.5)

    def soot(c, a, s, p, q):
        k = smooth(1.1, 1.02, p[..., 1]) * (s > 0.2)
        c = lay(c, "3b2a2c", 0.9 * k)
        return lay(c, "e8641c", 0.62 * smooth(0.99, 0.94, p[..., 1])) if lit else lay(c, "221a20", 0.6 * smooth(1.0, 0.93, p[..., 1]))

    hollow = [(0.446, 1.092), (0.468, 1.1), (0.474, 1.118), (0.462, 1.134), (0.44, 1.134), (0.42, 1.115), (0.395, 1.045), (0.33, 0.975), (0.2, 0.935), (0.0, 0.925)]
    spun(m, hollow, gilt, 36, seed=8, edge=0.6, size=1.5, paint=soot)
    for i in range(8):
        petal(m, i * tau / 8, [(0.405, 0.845), (0.478, 0.93), (0.52, 1.03), (0.538, 1.13), (0.574, 1.232)], 0.3, copper, inside="ff8a30" if lit else None)
        petal(m, (i + 0.5) * tau / 8, [(0.452, 0.945), (0.482, 1.03), (0.487, 1.13), (0.478, 1.245), (0.494, 1.359)], 0.27, ("ba6a40", "f4b684", "5a2c1c"), inside="ff9a3c" if lit else None)
        stud(m, V(0.418 * sin(i * tau / 8), 0.852, 0.418 * cos(i * tau / 8)), V(sin(i * tau / 8), -0.55, cos(i * tau / 8)), 0.017, PALE, 6)
    if not lit:
        # An iron grate to lay the fire on.
        rod(m, [V(0.3 * sin(a), 1.0, 0.3 * cos(a)) for a in np.arange(28) * tau / 28], 0.014, BAND, 6, closed=True, side=Y)
        for x in (-0.2, -0.1, 0.0, 0.1, 0.2):
            z = sqrt(0.3**2 - x * x)
            rod(m, [(x, 1.0, -z), (x, 1.0, z)], 0.0115, BAND, 6, ends=False)
        return m
    for i in range(13):
        a, r = i * 2.39996 + 0.4, 0.09 * sqrt(i)
        coal(m, V(r * sin(a), 1.075 - 0.14 * r + 0.02 * (i % 2), r * cos(a)), 0.078 - 0.05 * r, i)
    flame(m, (0.0, 1.05, 0.0), 0.82, 0.33, sway=0.045, turn=0.6, n=11, rows=9)
    for i in range(8):
        a = i * tau / 8 + 0.35
        r, h = 0.19 + 0.03 * (i % 2), (0.5, 0.36, 0.58, 0.4, 0.46, 0.34, 0.55, 0.38)[i]
        flame(m, (r * sin(a), 1.06, r * cos(a)), h, 0.2 - 0.03 * (i % 2), lean=(0.05 * sin(a), 0.05 * cos(a)), sway=0.03, turn=a, tones=("ffdd7c", "f8aa28", "e46a10", "b23205") if i % 2 else ("ffe48e", "ffbd34", "ea7614", "bb3706"))
    return m


# Window


def porthole():
    """A round attic light: eight pegged timber segments, a keystone, a sill and four warm panes."""
    m = Ware(ao=0.045, rough=0.62, paint=TownSheet())
    c = V(0, 0.44, 0)
    rng = Random(6)
    section = [(0.4385, -0.1), (0.44, -0.09), (0.44, 0.006), (0.433, 0.016), (0.408, 0.021), (0.392, 0.03), (0.36, 0.031), (0.347, 0.024), (0.34, 0.01), (0.336, -0.012), (0.336, -0.1), (0.4385, -0.1)]
    worn = [0.2, 0.3, 0.3, 0.95, -0.3, 0.8, 0.5, 0.9, -0.2, -0.5, -0.2, 0.2]
    for i in range(8):
        # Each piece is sawn from one board, so the grain and the stain change at the joints.
        a0, a1 = (i - 0.5) * tau / 8, (i + 0.5) * tau / 8
        a = np.r_[a0, np.linspace(a0 + 0.013, a1 - 0.013, 6), a1]
        tone = tint("8a4c36", rng.uniform(0.9, 1.1))
        part, base = Mesh(), (tone, tint("c98660", 1.0), rgb("3f1f1b"))
        # The ends drop into a shallow V, so the joints read without letting light through.
        grid = []
        for r, z in section:
            rows = []
            for k, b in enumerate(a):
                q = 0.007 if k in (0, 7) and z > -0.05 else 0
                rows.append(V((r - q * (r > 0.43)) * sin(b), (r - q * (r > 0.43)) * cos(b), z - q))
            grid.append(rows)
        across = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(section), axis=0), axis=1))]
        shift, drop = rng.uniform(0, 120), rng.uniform(0, 12)
        for u in range(len(section) - 1):
            for v in range(7):
                ids = [(u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)]
                p = [grid[x][y] for x, y in ids]
                n = unit(np.cross(p[1] - p[0], p[3] - p[0]))
                b = (a[v] + a[v + 1]) / 2
                k = 1 if u < 3 else -1 if 7 < u < 10 else 0
                want = V(0, 0, -1) if u == 10 else V(sin(b) * k, cos(b) * k, 1 if 2 < u < 9 else 0)
                n = n if n @ want > 0 else -n
                joint = np.array([-0.95 if y in (0, 7) else 0 for _, y in ids])
                col = coat(base, np.array(p), np.broadcast_to(n, (4, 3)), np.array([worn[x] for x, _ in ids]) * 0.62 + joint, shine=0.2, seed=i)
                uv = [(6 + shift + (a[y] - a0) * 120, 164 + drop + across[x] * 90) for x, y in ids]
                part.face(p, np.clip(col, 0, 255), n, uv=uv)
        m.fit(part, c, soft=34)
        for s in (-1, 1):
            b = a0 + s * 0.055
            stud(m, c + V(0.376 * sin(b), 0.376 * cos(b), 0.0305), Z, 0.0085, PALE, 7)
    # A brass bead holds the glass.
    ring = [(0.3375, -0.004), (0.3375, 0.012), (0.33, 0.019), (0.321, 0.017), (0.316, 0.006), (0.316, -0.012)]
    spun(m, ring, BRASS, 44, at=c, axis=Z, seed=2, edge=0.7)

    # Each pane has its own cast, warm in the middle of the window and deep by the frame.
    amber = [(0.0, "ffd98a"), (0.4, "ffc866"), (0.74, "f6a63c"), (0.95, "cf7424"), (1.06, "8f4a1e")]
    for q, shade in enumerate((1.0, 0.94, 0.97, 1.04)):
        b = np.linspace(0, pi / 2, 9) + q * pi / 2
        for face, z in ((1, -0.004), (-1, -0.016)):
            part, rad = Mesh(), np.array([0.0, 0.1, 0.19, 0.27, 0.306, 0.324 if face > 0 else 0.3365])
            grid = np.array([[V(r * cos(t), r * sin(t), z) for t in b] for r in rad])
            local = np.stack([grid[..., 0], 0 * grid[..., 0], -grid[..., 1]], axis=-1)
            corner = np.minimum(np.abs(grid[..., 0]), np.abs(grid[..., 1]))
            tone = ramp(np.hypot(grid[..., 0], grid[..., 1]) / 0.33 + 0.12 * mottle(local, 5, 3), amber)
            tone = lay(tone, "b9622a", 0.45 * smooth(0.05, 0.02, corner))
            tone = tone * shade * (1.0 if face > 0 else 0.86)
            skin(part, grid[:, ::-face], np.clip(tone[:, ::-face], 0, 255), wrap=False)
            m.fit(part, c)
    part = Mesh()
    for x, y, long, w in ((-0.2, 0.13, 0.13, 0.016), (-0.158, 0.12, 0.095, 0.007), (0.09, 0.15, 0.13, 0.014), (0.128, 0.135, 0.085, 0.006), (0.1, -0.12, 0.09, 0.01)):
        d, o = unit(V(0.62, 1, 0)), unit(V(1, -0.62, 0))
        p = V(x, y, -0.0028)
        part.face([p - d * long / 2, p + o * w * 0.6 - d * long * 0.2, p + o * w + d * long * 0.25, p + d * long / 2, p - o * w * 0.5 + d * long * 0.2], "ffdc92", Z, norm=Z)
    m.fit(part, c)
    # Glazing bars, moulded and halved together behind a turned boss.
    oak = ("7d4632", "c4835c", "3a1e1a")
    for z, k in ((0.01, 1), (-0.024, -1)):
        for d, side in ((X, Y), (Y, X)):
            rise = 0.001 if d[0] else 0.0
            q = [(-0.0235, -0.013), (-0.02, 0.004), (-0.0095, 0.0125), (0.0095, 0.0125), (0.02, 0.004), (0.0235, -0.013)]
            part = Mesh()
            for (u0, h0), (u1, h1) in pairwise(q):
                p = [c + d * s * 0.328 + side * u + Z * (z + (h + rise) * k) for s, u, h in ((-1, u0, h0), (1, u0, h0), (1, u1, h1), (-1, u1, h1))]
                n = unit(side * (h0 - h1) * np.sign(u1 - u0) + Z * k * abs(u1 - u0))
                col = coat(oak, np.array(p), np.broadcast_to(n, (4, 3)), 0.5 if h0 == h1 else 0.0, shine=0.2)
                part.face(p, np.clip(col, 0, 255), n, uv=fibres(np.array(p), n, d, 300, 3))
            m.fit(part, soft=20)
    spun(m, edged([(0.036, -0.004), (0.039, 0.016), (0.034, 0.026), (0.022, 0.028), (0.018, 0.036), (0.0, 0.039)], [0, 0.003, 0.003, 0.002, 0.003, 0]), BRASS, 22, at=c, axis=Z, seed=3, edge=0.8)
    # Keystone, sill and a pair of corbels.
    key = [(-0.05, 0.756), (0.05, 0.756), (0.07, 0.884), (-0.07, 0.884)]
    plate(m, key, 0.118, ("935439", "d79a6e", "47241c"), at=(0, 0, 0.003), bevel=0.009, seed=4)
    stud(m, (0, 0.823, 0.062), Z, 0.017, PALE, 10)
    plank(m, (0, 0.075, 0.03), (0.53, 0.036, 0.142), "a5603f", bevel=0.009, edge=1.22)
    for s in (-1, 1):
        part = Mesh()
        shape = [(0.0, 0.056), (0.088, 0.056), (0.088, 0.044), (0.06, 0.03), (0.032, 0.008), (0.026, -0.004), (0.0, -0.004)]
        plate(m, shape, 0.036, ("8a4c36", "cf8f68", "42211b"), at=(s * 0.145, 0.004, 0.004), R=np.column_stack((Z, Y, -X)), bevel=0.005, seed=5)
    return plain(m)


# Quill


def quill():
    """A goose quill standing in a cut inkpot. Its nib rests on the ink."""
    m = Ware(ao=0.035, rough=0.5)
    c, turn = V(-0.082, 0, 0), pi / 8
    ink = ("2f2d52", "8086b8", "161429")
    # Cut glass: broad flats, and a pale line wherever two of them meet.
    pot = edged([(0.0, 0.0), (0.135, 0.0), (0.1505, 0.013), (0.1505, 0.128), (0.1375, 0.146), (0.098, 0.182), (0.074, 0.19)], [0, 0.003, 0.004, 0.006, 0.004, 0.003, 0], hold=3)
    prism(m, 8, pot, ink, at=c, turn=turn, cut=0.0065, seed=1, shine=0.42, size=0.5)
    for y in (0.021, 0.122):
        prism(m, 8, [(0.1502, y - 0.0028), (0.152, y), (0.1502, y + 0.0028)], BRASS, at=c, turn=turn, cut=0.0065, edge=0.4)
    for i in range(8):
        # A lozenge cut into each flat, and light caught inside the glass.
        a = i * tau / 8
        out, side = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        p = c + out * (0.1505 * cos(tau / 16) + 0.0006) + Y * 0.0715
        part = Mesh()
        ring = [p + side * 0.031 * u + Y * 0.035 * v for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))]
        for k in range(4):
            tone = ("45487a", "38386a", "2f2e58", "535892")[k]
            part.face([ring[k], ring[(k + 1) % 4], p - out * 0.0003 + out * 0.004], [tone, tone, tint(tone, 1.35)], out)
        m.fit(part, soft=5)
    collar = [(0.07, 0.186), (0.0895, 0.188), (0.094, 0.195), (0.092, 0.203), (0.085, 0.208), (0.083, 0.226), (0.087, 0.232), (0.0955, 0.237), (0.0985, 0.245), (0.0955, 0.253), (0.088, 0.255), (0.082, 0.25), (0.0785, 0.238), (0.077, 0.2)]
    spun(m, collar, BRASS, 36, at=c, seed=2, edge=0.7)
    for i in range(3):
        a = 0.35 + i * tau / 3
        stud(m, c + V(0.0836 * sin(a), 0.217, 0.0836 * cos(a)), V(sin(a), 0, cos(a)), 0.0062, PALE, 8, slot=True)
    # The pool, drawn up a little where the nib breaks it.
    nib = V(-0.071, 0.2165, 0.012)

    def pool(k, a, s, p, q):
        r = np.hypot(p[..., 0] + c[0] - nib[0], p[..., 2] - nib[2])
        k = lay(np.broadcast_to(rgb("221f3d"), k.shape), "4a4c82", 0.75 * near(a, -0.9, 0.7) * smooth(0.02, 0.07, np.hypot(p[..., 0], p[..., 2])))
        return lay(k, "6f76b4", 0.6 * np.exp(-(((r - 0.022) / 0.006) ** 2)))

    spun(m, [(0.0785, 0.216), (0.06, 0.216), (0.045, 0.216), (0.03, 0.216), (0.015, 0.216), (0.0, 0.216)], ink, 30, at=c, paint=pool)
    # Barrel and spine, bending over towards the tip.
    path = catmull([nib, (-0.055, 0.262, 0.004), (-0.018, 0.345, -0.013), (0.034, 0.47, -0.041), (0.082, 0.6, -0.07), (0.124, 0.73, -0.094), (0.158, 0.845, -0.107), (0.172, 0.874, -0.11)], 4)
    k = len(path)
    t = np.linspace(0, 1, k)
    along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    face = unit(V(0.2, 0.16, 1.0))

    def stain(c, u, p, n):
        # Ink creeps up the nib in uneven fingers.
        a = np.arange(c.shape[1]) * tau / c.shape[1]
        high = 0.137 + 0.018 * np.sin(2 * a + 1) + 0.013 * np.sin(3 * a)
        wet = smooth(0.012, -0.012, u - high[None])
        return lay(lay(c, "8f6a4a", 0.35 * smooth(0.3, 0.12, u)), "26223f", 0.96 * wet)

    rod(m, path, np.interp(t, [0, 0.03, 0.1, 0.17, 0.35, 0.8, 1], [0.0012, 0.0045, 0.0092, 0.0112, 0.0098, 0.0044, 0.0016]), ("f3dca6", "fff6dc", "b58a52"), 10, side=np.cross(along[0], face), seed=3, ends=False, paint=stain)
    slit = Mesh()
    a, b = path[0] + along[0] * 0.006, path[2]
    out = unit(np.cross(np.cross(along[1], face), along[1]))
    w = np.cross(along[1], out) * 0.0009
    slit.face([a + out * 0.004 - w, a + out * 0.004 + w, b + out * 0.0098 + w, b + out * 0.0098 - w], "8d8ac0", out, norm=out)
    m.fit(slit)
    vane(m, path, t, along, face, 0.34, 0.158)
    return m


def vane(m, path, t, along, face, start, wide):
    """The web of a feather: barbs swept towards the tip, parted by a few narrow slits."""
    rng = Random(7)

    def spine(v, line=path):
        return np.array([np.interp(start + (1 - start) * v, t, line[:, k]) for k in range(3)])

    def outline(y):
        return sin(pi * min(y, 1) ** 0.62) ** 0.7 if 0 < y < 1 else 0.0

    us = np.array([0.0, 0.28, 0.6, 0.86, 1.0])
    # The leading side is narrower, as it is on a real flight feather.
    for s, share, slits in ((-1, 0.43, ((0.2, 0.5), (0.47, 0.36), (0.71, 0.55))), (1, 0.57, ((0.13, 0.34), (0.38, 0.56), (0.6, 0.42), (0.8, 0.5)))):
        rows = [(v, 0.0) for v in np.linspace(0, 1, 25) if all(abs(v - q) > 0.021 for q, _ in slits)]
        rows += [(q + e, d if e == 0 else 0.0) for q, d in slits for e in (-0.011, 0, 0.011)]
        rows.sort()
        grid, tones = np.zeros((len(rows), 5, 3)), np.zeros((len(rows), 5, 3))
        for i, (v, cut) in enumerate(rows):
            # Each barb leaves the quill low and reaches the edge further up.
            end = v + 0.15 * (1 - v) ** 0.8
            half = wide * share * outline(end)
            for j, u in enumerate(us):
                k = u * (1 - cut * smooth(0.28, 0.86, u))
                at = v + (end - v) * k**1.2
                d = unit(spine(at, along))
                a = unit(np.cross(face, d)) * -s
                o = np.cross(d, a)
                o = o if o @ face > 0 else -o
                grid[i, j] = spine(at) + a * half * k + o * (0.0032 - 0.22 * half * k * k + 0.0016 * sin(i * 2.4) * u)
                c = ramp(np.array(v), [(0, "dcac6a"), (0.18, "f1d59c"), (0.6, "fcedc6"), (1, "fff8e2")])
                c = lay(c, "b9854a", 0.4 * (1 - u) ** 3)
                c = lay(c, "e2bb80" if i % 2 else "fffbea", 0.16 + 0.2 * u)
                tones[i, j] = lay(c, "a87a48", 0.5 * (cut > 0) * u)
        part = Mesh()
        flip = np.cross(grid[1, 1] - grid[1, 0], grid[2, 0] - grid[1, 0]) @ face < 0
        if flip:
            grid, tones = grid[:, ::-1], tones[:, ::-1]
        skin(part, grid, tones, wrap=False)
        # The two faces meet at the edge, with a hair's thickness between them.
        gap = np.ones(grid.shape[:2])
        gap[[0, -1]] = 0
        gap[:, 0 if flip else -1] = 0
        skin(part, (grid - face * 0.0016 * gap[..., None])[:, ::-1], tones[:, ::-1] * 0.92, wrap=False)
        m.fit(part, soft=50)
    # Loose down at the foot of the web.
    part = Mesh()
    for i in range(10):
        s, k = -1 if i % 2 else 1, start + 0.012 - 0.013 * (i // 2)
        o = np.array([np.interp(k, t, path[:, j]) for j in range(3)])
        e = unit(np.array([np.interp(k, t, along[:, j]) for j in range(3)]))
        a = unit(np.cross(face, e)) * -s
        long = rng.uniform(0.75, 1.1) * (0.04 - 0.0042 * (i // 2))
        tip, mid, w = o + a * long * 0.86 + e * long * 0.62, o + a * long * 0.5 + e * long * 0.16, e * long * 0.11
        for z, order in ((0.0006, 1), (-0.0006, -1)):
            for tri in ((o + w * 0.6, o - w * 0.6, mid - w), (o + w * 0.6, mid - w, mid + w), (mid + w, mid - w, tip)):
                part.face([x + face * z for x in tri], ["f3dcab", "f3dcab", "fff6dc"], face * order, norm=face * order)
    m.fit(part)


# Balloon


def balloon():
    """A striped balloon with a roped envelope, a blue skirt and a wicker basket."""
    m = Ware(ao=0.12, rough=0.74)
    gores = 16
    red, cream, blue = ("db4b39", "ff9a7c", "8e2426"), ("f3e2bc", "fff8e2", "bf9562"), ("2f4d80", "7f9fd0", "152648")
    rope = ("d9a65c", "f8dca0", "7d5228")
    side = curve([(0.3, 1.31), (0.485, 1.42), (0.765, 1.577), (1.05, 1.772), (1.28, 1.985), (1.398, 2.2), (1.402, 2.43), (1.302, 2.67), (1.1, 2.89), (0.82, 3.08), (0.5, 3.225), (0.2, 3.31), (0.09, 3.326)], 1)
    wall = Turned(side)

    def puffed(a, r, y):
        # Every gore swells between its two load tapes.
        k = (a * gores / tau) % 1 * 2 - 1
        deep = 0.034 * np.clip((r - 0.12) / 0.5, 0, 1)
        return r * (1.004 - deep * k * k), y

    hull = Turned(side, puffed)
    for i in range(gores):
        tone = red if i % 2 else cream
        a = (i + np.linspace(0, 1, 6)) * tau / gores
        A, S = np.meshgrid(np.clip(a, a[0] + 1e-5, a[-1] - 1e-5), hull.s)
        P, N = hull.point(A, S), wall.normal(A, S)
        k = (A * gores / tau) % 1 * 2 - 1
        c = coat(tone, P, N, shine=0.24, seed=i, size=3, rough=0.05)
        c = lay(c, tone[2], 0.44 * np.abs(k) ** 5 + 0.34 * smooth(1.66, 1.36, P[..., 1]))
        c = lay(c, tone[1], 0.3 * (1 - k * k) * smooth(0.15, 0.9, N[..., 1]))
        # The cloth gathers in fine folds towards the neck and the crown.
        gather = np.maximum(smooth(1.8, 1.4, P[..., 1]), smooth(3.12, 3.3, P[..., 1]))
        c = c * (1 + 0.07 * gather * np.sin(3 * pi * k))[..., None]
        part = Mesh()
        skin(part, P, np.clip(c, 0, 255), wrap=False)
        m.fit(part, soft=45)
    # Crown ring and vent cap.
    spun(m, [(0.2, 3.305), (0.215, 3.318), (0.2, 3.332), (0.14, 3.338), (0.0, 3.35)], blue, 28, seed=2, edge=0.6)
    # A belt round the shoulder of the envelope, with swags and load lines below it.
    belt = 2.06
    rod(m, [wall.point(a, wall.height(belt), 0.009) for a in np.arange(48) * tau / 48], 0.0165, rope, 4, closed=True, side=Y, seed=3)
    for i in range(gores):
        a, b = i * tau / gores, (i + 1) * tau / gores
        swag = [wall.point(a + (b - a) * u, wall.height(belt - 0.155 * (1 - (2 * u - 1) ** 2)), 0.008) for u in np.linspace(0, 1, 6)]
        rod(m, swag, 0.0105, rope, 3, ends=False, seed=i)
        stud(m, wall.point(a, wall.height(belt), 0.014), wall.normal(a, wall.height(belt)), 0.027, PALE, 5)
    corner = [V(x * 0.243, 0.372, z * 0.243) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    for i in range(8):
        # Eight lines run down the seams and gather in pairs over the corners of the basket.
        a = 2 * i * tau / gores
        near_corner = min(corner, key=lambda q: -(q @ V(sin(a + 0.01), 0, cos(a + 0.01))))
        down = [wall.point(a, wall.height(y), 0.004) for y in (belt, 1.86, 1.66, 1.5)]
        ends = near_corner + V(sin(a), 0, cos(a)) * 0.006
        rod(m, [*down, down[-1] * 0.42 + ends * 0.58, ends], 0.0085, rope, 5, ends=False, seed=i)
    # Skirt, gathered at the throat and trimmed with cord.
    folds = 16

    def pleat(a, r, y):
        k = smooth(1.2, 1.04, y)
        return r * (1 + 0.075 * k * np.cos(folds * a)), y - 0.012 * k * np.cos(folds * a)

    skirt = [(0.365, 1.357), (0.265, 1.282), (0.202, 1.195), (0.21, 1.1), (0.24, 1.035)]

    def dyed(c, a, s, p, q):
        k = np.maximum(smooth(1.2, 1.04, p[..., 1]), 0.5 * smooth(1.24, 1.33, p[..., 1])) * np.cos(folds * a)
        return lay(lay(c, blue[1], 0.4 * np.clip(k, 0, 1)), blue[2], 0.5 * np.clip(-k, 0, 1))

    spun(m, skirt[::-1], blue, folds * 4, seed=4, shape=pleat, paint=dyed, edge=0.3, soft=70)
    spun(m, [(r - 0.004, y) for r, y in skirt[2:]], blue, folds * 2, seed=4, shape=pleat, paint=lambda c, a, s, p, q: lay(c * 0.7, "e8892c", 0.4 * smooth(1.2, 1.05, p[..., 1])), edge=0, soft=70)
    rod(m, [V(0.372 * sin(a), 1.36, 0.372 * cos(a)) for a in np.arange(28) * tau / 28], 0.0125, rope, 4, closed=True, side=Y, seed=6)
    hem = Turned([(0.24, 1.035), (0.24, 1.0351)], pleat)
    rod(m, [hem.point(a, 0.0) for a in np.arange(folds * 4) * tau / (folds * 4)], 0.0078, rope, 3, closed=True, side=Y, seed=5)
    rod(m, [V(0.204 * sin(a), 1.2, 0.204 * cos(a)) for a in np.arange(20) * tau / 20], 0.0135, rope, 4, closed=True, side=Y, seed=6)
    # Burner on a hoop, propped from the corners of the basket.
    rod(m, [V(0.112 * sin(a), 0.845, 0.112 * cos(a)) for a in np.arange(16) * tau / 16], 0.0085, BRASS, 4, closed=True, side=Y, seed=7)
    for q in corner:
        d = V(q[0], 0, q[2]) / hypot(q[0], q[2])
        rod(m, [V(q[0] * 0.93, 0.366, q[2] * 0.93), d * 0.112 + Y * 0.845], 0.0075, BRASS, 5, ends=False)
        rod(m, [d * 0.112 + Y * 0.845, d * 0.04 + Y * 0.828], 0.0065, BRASS, 5, ends=False)
    spun(m, [(0.0, 0.79), (0.036, 0.792), (0.046, 0.806), (0.046, 0.85), (0.034, 0.864), (0.034, 0.876), (0.05, 0.89), (0.046, 0.896), (0.0, 0.892)], BRASS, 16, seed=8, edge=0.7)
    flame(m, (0, 0.888, 0), 0.2, 0.085, sway=0.01, n=7, rows=6)
    basket(m, corner, rope)
    return m


def rounded_square(half, n, power=5.0):
    """Points of a square with soft corners, by even steps round it."""
    a = np.arange(n) * tau / n
    k = (np.abs(np.sin(a)) ** power + np.abs(np.cos(a)) ** power) ** (-1 / power)
    return np.column_stack((half * k * np.sin(a), half * k * np.cos(a)))


def basket(m, corner, rope):
    """Woven willow with a padded rim, a plank floor and four sandbags."""
    n, rows = 36, 7
    y = np.linspace(0.03, 0.335, rows + 1)
    part, inner = Mesh(), Mesh()
    willow, dark = ("c98f4e", "f2c886", "7a4a26"), "5b341f"

    def ring(h, lift=0.0):
        return rounded_square(0.222 + 0.026 * (h / 0.35) + lift, n)

    for i in range(rows):
        lo, hi = ring(y[i]), ring(y[i + 1])
        mid = ring((y[i] + y[i + 1]) / 2, 0.011)
        for j in range(n):
            k = (j + 1) % n
            over = (i + j) % 2
            p = [V(lo[j][0], y[i], lo[j][1]), V(lo[k][0], y[i], lo[k][1]), V(hi[k][0], y[i + 1], hi[k][1]), V(hi[j][0], y[i + 1], hi[j][1])]
            out = V(*((lo[j] + lo[k]) / 2), 0)[[0, 2, 1]]
            tone = coat(willow, np.array(p), np.broadcast_to(unit(out), (4, 3)), shine=0.2, seed=i)
            # Each strand passes over one stake and under the next.
            shade = np.array([0.72, 1.06, 1.12, 0.78]) if over else np.array([0.62, 0.62, 0.68, 0.68])
            q = (mid[j] + mid[k]) / 2 if over else (lo[j] + hi[k]) / 2
            hub = V(q[0], (y[i] + y[i + 1]) / 2, q[1])
            if over:
                for u in range(4):
                    v = (u + 1) % 4
                    part.face([p[u], p[v], hub], [tone[u] * shade[u] * 0.86, tone[v] * shade[v] * 0.86, np.clip(tone[u] * 1.16, 0, 255)], out)
            else:
                part.face(p, tone * shade[:, None], out)
    a, b = ring(0.33, -0.018), ring(0.03, -0.018)
    for j in range(n):
        k = (j + 1) % n
        inner.face([V(a[j][0], 0.34, a[j][1]), V(a[k][0], 0.34, a[k][1]), V(b[k][0], 0.045, b[k][1]), V(b[j][0], 0.045, b[j][1])], ["a06f3e", "a06f3e", dark, dark] if j % 2 else ["8a5b32", "8a5b32", dark, dark], -V(a[j][0], 0, a[j][1]))
    inner.face([V(q[0], 0.046, q[1]) for q in b[::2]], "7d4d2c", Y)
    inner.face([V(q[0], 0.012, q[1]) for q in ring(0.012)[::2]], "5b341f", -Y)
    m.fit(part, soft=24)
    m.fit(inner, soft=40)
    rim = ring(0.35, -0.004)

    def bound(c, t, p, q):
        # Leather, whipped with paler thong.
        k = np.arange(c.shape[0]) % 4 == 0
        return lay(c, "e2b072", 0.5 * k[:, None] * np.ones(c.shape[1]))

    rod(m, [V(q[0], 0.36, q[1]) for q in rim], 0.0265, ("8b4f30", "c98a5c", "46231a"), 6, closed=True, side=Y, seed=9, paint=bound)
    rod(m, [V(q[0], 0.02, q[1]) for q in ring(0.0, 0.004)[::2]], 0.02, ("7a4a2c", "b98052", "3f2216"), 6, closed=True, side=Y, seed=10)
    for i, q in enumerate(corner):
        # Leather sleeves where the lines meet the rim.
        d = unit(V(0, 0.42, 0) - V(q[0] * -0.35, 0, q[2] * -0.35))
        rod(m, [q - d * 0.03, q + d * 0.085], [0.0225, 0.0185], ("8b4f30", "c98a5c", "46231a"), 6, seed=i)
    for i in range(4):
        a = i * tau / 4
        out, side = V(sin(a), 0, cos(a)), V(cos(a), 0, -sin(a))
        for s in ((-0.105,) if i % 2 else (0.105,)):
            q = out * 0.292 + side * s
            spun(m, [(0.0, 0.11), (0.034, 0.118), (0.048, 0.146), (0.044, 0.195), (0.013, 0.236), (0.025, 0.262), (0.0, 0.256)], ("d3b27c", "f3dfb4", "8a663e"), 9, at=q, seed=11 + i, edge=0.5)
            spun(m, [(0.0175, 0.229), (0.0175, 0.243)], ("8b4f30", "c98a5c", "46231a"), 8, at=q, edge=0.4)
            rod(m, [q + Y * 0.24, q + Y * 0.3 - out * 0.012, out * 0.262 + side * s + Y * 0.352], 0.0048, rope, 4, ends=False)


MODELS = {
    "striped-hot-air-balloon": {None: balloon},
    "tw-quill-and-inkwell": {None: quill},
    "tw-lotus-brazier": {"unlit": partial(brazier, False), "lit": partial(brazier, True)},
    "tw-attic-porthole-window": {None: porthole},
    "tw-two-planet-orrery": {None: orrery},
    "tw-planetary-table": {None: table},
    "tw-brass-sky-telescope": {None: sky_telescope},
    "tw-brass-refractor": {None: refractor},
    "hanging-path-lantern": {None: path_lantern},
    "tw-hexagonal-wall-lantern": {None: wall_lantern},
    "tw-bridge-lantern-post": {"lamp": partial(bridge_post, True), "plain": partial(bridge_post, False)},
    "brass-path-lamp": {None: path_lamp},
    "pier-beacon": {None: beacon},
    "tw-octagonal-carry-lantern": {None: carry_lantern},
    "tw-dented-watering-can": {None: can},
    "tw-brass-hand-pump": {None: pump},
    "tw-brass-balance-scale": {None: balance},
    "tw-crescent-finial": {None: crescent},
    "tw-hanging-bronze-bell": {None: bell},
}

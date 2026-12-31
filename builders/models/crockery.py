"""Jugs, cups, plates, kettles, bottles and flour sacks.

Everything stands on Y = 0. Angles run from +Z towards +X, so a handle at
-pi / 2 points along -X.
"""

from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, V, X, Y, Z, blend, rgb, rot, tint, unit
from softform import catmull, tube
from turned import Soft, Turned, curve, even, lay, mottle, ramp, skin, smooth

LEFT, RIGHT = -pi / 2, pi / 2


class Ware(Turned):
    """A turned form painted in coats that meet along hand-drawn lines.

    lean(height) moves each ring sideways, for soft things that slump.
    """

    def __init__(self, profile, shape=None, lean=None):
        super().__init__(profile, shape)
        self.lean = lean
        d = np.diff(self.p, axis=0)
        size = np.linalg.norm(d, axis=1)
        u = d / size[:, None]
        turn = np.arctan2(u[:-1, 0] * u[1:, 1] - u[:-1, 1] * u[1:, 0], (u[:-1] * u[1:]).sum(1))
        self.length, self.size = size.sum(), max(np.ptp(self.p[:, 1]), self.p[:, 0].max())
        # How tightly the profile turns for its size. Lips are positive and grooves negative.
        self.bend = np.r_[0, turn * 2 / (size[1:] + size[:-1]), 0] * self.size

    def point(self, a, s, lift=0.0):
        p = super().point(a, s, lift)
        if self.lean:
            x, z = self.lean(p[..., 1])
            p = p + np.stack([x, np.zeros_like(x), z], axis=-1)
        return p

    def at(self, y=None, r=None, turn=0):
        """Where the profile passes a height or a radius. It counts crossings from the base, or back from the end."""
        t = np.linspace(0, 1, 4001)
        d = np.interp(t, self.s, self.p[:, 0 if y is None else 1]) - (r if y is None else y)
        return t[np.flatnonzero((d[:-1] < 0) != (d[1:] < 0))[turn]]

    def line(self, y=None, r=None, turn=0, sway=0.0, seed=0):
        """A brush line around the form, wavering by up to sway metres."""
        s, rng = self.at(y, r, turn), Random(seed)
        k = [(j, rng.uniform(0, tau), rng.uniform(0.5, 1)) for j in (2, 3, 5, 7)]
        return lambda a: s + sway / self.length * sum(w * np.sin(j * a + q) for j, q, w in k) / 2

    def coat(self, m, n, *layers):
        """Skin the form from the base up. layers alternate paints with the lines between them."""
        a = np.asarray(n, float) if np.ndim(n) else np.arange(n) * tau / n
        edges = [np.zeros(len(a)), *(line(a) for line in layers[1::2]), np.ones(len(a))]
        gap = 0.004 * self.size / self.length
        for paint, lo, hi in zip(layers[::2], edges, edges[1:]):
            S = np.array([lo, *(np.full(len(a), s) for s in self.s if lo.max() + gap < s < hi.min() - gap), hi])
            A = np.broadcast_to(a, S.shape)
            P = self.point(A, S)
            skin(m, P, np.clip(paint(A, S, P, self.normal(A, S)), 0, 255) if callable(paint) else paint)
        return self


def near(n, at, k=0.3):
    """n angles around a form, closer together near one side."""
    q = np.arange(n) * tau / n
    return at + q - k * np.sin(q)


def shift(m, x=0.0, z=0.0):
    """Move a finished piece off its axis, to where the kit expects it."""
    for f in m.faces:
        f[0][:] += (x, 0, z)
    return m


# Coats


def glaze(form, tones, *, clay="d9a878", seed=0, thin=0.7, runs=0.45):
    """Glossy glaze. It pools darker in grooves and at the foot, and thins to pale clay over edges."""
    base, lit, dark = tones
    foot, top = form.p[:, 1].min(), form.p[:, 1].max()

    def paint(a, s, p, n):
        h = (p[..., 1] - foot) / (top - foot)
        c = ramp(h, [(0, dark), (0.2, blend(dark, base, 0.62)), (0.55, base), (1, blend(base, lit, 0.45))])
        c = lay(c, lit, runs * smooth(-0.1, 0.8, mottle(p * (1, 0.2, 1) / form.size, 6, seed)))
        c = lay(c, lit, 0.32 * smooth(0.1, 1, np.cos(a + 0.55)))
        b = np.interp(s, form.s, form.bend)
        c = lay(c, dark, 0.8 * smooth(3, 26, -b))
        return lay(c, clay, thin * smooth(14, 60, b))

    return paint


def slip(form, tone, *, seed=0, worn="b98a55"):
    """Brushed slip or bare clay, a little uneven where the brush ran dry."""

    def paint(a, s, p, n):
        b = np.interp(s, form.s, form.bend)
        c = np.broadcast_to(rgb(tone), p.shape) * (1 + 0.05 * mottle(p * (1, 0.3, 1) / form.size, 9, seed))[..., None]
        c = lay(c, worn, 0.45 * smooth(3, 26, -b) + 0.16 * smooth(0.2, -1, np.cos(a + 0.55)))
        return lay(c, "fffaf0", 0.35 * smooth(10, 50, b))

    return paint


def enamel(form, tones, *, seed=0):
    """Glass fired onto steel: one even colour, deeper low down and thin over tight edges."""
    base, lit, dark = tones
    foot, top = form.p[:, 1].min(), form.p[:, 1].max()

    def paint(a, s, p, n):
        b = np.interp(s, form.s, form.bend)
        c = ramp((p[..., 1] - foot) / (top - foot), [(0, dark), (0.3, blend(dark, base, 0.72)), (0.7, base), (1, blend(base, lit, 0.4))])
        c = lay(c, lit, 0.3 * smooth(0, 1, np.cos(a + 0.55)))
        c = lay(c, dark, 0.6 * smooth(3, 26, -b))
        return lay(c, lit, 0.5 * smooth(8, 50, b)) * (1 + 0.025 * mottle(p / form.size, 5, seed))[..., None]

    return paint


def china(form, tones, well, *, seed=0):
    """Glazed tableware seen from above: shaded into the well, pale along the rim."""
    base, lit, dark = tones
    under, edge = glaze(form, tones, clay=lit, seed=seed, runs=0.3), form.p[:, 0].max()

    def paint(a, s, p, n):
        k = np.hypot(p[..., 0], p[..., 2])
        c = ramp(k, [(0, blend(base, lit, 0.55)), (0.72 * well, base), (well, blend(base, dark, 0.62)), (1.1 * well, blend(base, dark, 0.3)), (0.75 * edge + 0.25 * well, base), (edge, lit)])
        # The throwing marks run round, and the light falls across.
        c = lay(c, dark, 0.13 * smooth(0.1, 0.9, np.sin(k / edge * 46 + 1.2 * np.sin(2 * a + seed))))
        c = lay(c, lit, 0.4 * smooth(0.2, 1, np.cos(a + 0.9)) * smooth(0, 0.5 * edge, k))
        c = lay(c, dark, 0.22 * smooth(0.3, 1, np.cos(a - 2.2)) * smooth(0, 0.5 * edge, k))
        return np.where(n[..., 1:2] > 0.1, c, under(a, s, p, n))

    return paint


def turned(form, tones):
    """Turned wood with fine rings left by the gouge."""
    base, lit, dark = tones

    def paint(a, s, p, n):
        c = ramp(n[..., 1], [(-1, dark), (0, base), (1, blend(base, lit, 0.7))])
        c = lay(c, dark, 0.3 * (np.sin(s * 70) > 0.35))
        return lay(c, lit, 0.35 * smooth(0.3, 1, np.cos(a + 0.55)))

    return paint


def dim(tones, floor, deep=None):
    """The inside of a narrow vessel, falling into shadow."""
    base, _, dark = tones

    def paint(a, s, p, n):
        top = p[..., 1].max()
        return ramp((p[..., 1] - floor) / max(top - floor, 1e-9), [(0, deep or tint(dark, 0.55)), (0.6, dark), (1, base)])

    return paint


# Brushwork


def lay_on(m, form, A, S, tone, lift, wrap=False):
    """Paint a grid of (angle, s) points onto the form as one mark."""
    A, S = np.broadcast_arrays(np.asarray(A, float), np.asarray(S, float))
    p, n = form.point(A, S, lift), form.normal(A, S)
    rows, cols = A.shape
    for i in range(rows - 1):
        for j in range(cols if wrap else cols - 1):
            k = (j + 1) % cols
            for q in (((i, j), (i, k), (i + 1, k)), ((i, j), (i + 1, k), (i + 1, j))):
                f = [p[x] for x in q]
                if np.linalg.norm(np.cross(f[1] - f[0], f[2] - f[0])) > 2.4e-11:
                    m.face(f, tone, n[i, j], norm=[n[x] for x in q])


def fan(m, form, a, s, ring, tone, lift, rings=1):
    """Paint a closed shape around (a, s). ring lists offsets across and up the wall in metres."""
    r, ring = max(float(np.interp(s, form.s, form.p[:, 0])), 1e-6), np.array(ring, float)
    grid = np.array([ring * k for k in np.arange(1, rings + 1) / rings])
    A, S = a + grid[..., 0] / r, s + grid[..., 1] / form.length
    p, n = form.point(A, S, lift), form.normal(A, S)
    hub, h = form.point(a, s, lift), form.normal(a, s)
    for i, j in pairwise([*range(len(ring)), 0]):
        m.face([hub, p[0, i], p[0, j]], tone, h, norm=[h, n[0, i], n[0, j]])
        for k in range(rings - 1):
            for q in (((k, i), (k + 1, i), (k + 1, j)), ((k, i), (k + 1, j), (k, j))):
                m.face([p[x] for x in q], tone, n[k, i], norm=[n[x] for x in q])


def hoop(m, form, s, width, tone, *, lift, n=36, sway=0.0, seed=0):
    """A thin line painted around the form at s."""
    a, rng = np.arange(n) * tau / n, Random(seed)
    k = [(j, rng.uniform(0, tau)) for j in (2, 3, 5)]
    mid = s + sway / form.length * sum(np.sin(j * a + q) for j, q in k) / 2
    w = width / 2 / form.length * (1 + 0.22 * np.sin(3 * a + seed))
    lay_on(m, form, a, [mid - w, mid + w], tone, lift, wrap=True)


def trail(m, form, s, height, count, width, tone, *, lift, per=6):
    """One brushed line waving around the form. Two points per wave make a zigzag."""
    a = np.arange(count * per) * tau / (count * per)
    mid = s + height / 2 / form.length * np.cos(count * a)
    # The brush presses harder on the way down.
    w = width / 2 / form.length * (1 + 0.3 * np.sin(count * a))
    lay_on(m, form, a, [mid - w, mid + w], tone, lift, wrap=True)


def leaves(m, form, s, count, size, tone, *, lift, spread=0.55, steps=2):
    """Brushed leaves in pairs, each pair starting where the last one ends."""
    r = np.interp(s, form.s, form.p[:, 0])
    long, wide = size
    for i in range(count):
        for k in (-1, 1):
            a = i * tau / count
            path = [(a, s), (a + 0.45 * long / r, s + k * spread * 0.62 * long / form.length), (a + long / r, s + k * spread * long / form.length)]
            form.stroke(m, path, wide, tint(tone, 1.04 if k > 0 else 0.95), lift, steps=steps, taper=0.12)


def petal(m, y, turn, r0, r1, wide, tone):
    """A brushed petal lying flat around the middle of a plate."""
    d, w, o = V(sin(turn), 0, cos(turn)), V(cos(turn), 0, -sin(turn)), V(0, y, 0)
    path = [(r0, 0.12), (0.62 * r0 + 0.38 * r1, 0.42), (0.28 * r0 + 0.72 * r1, 0.5), (0.05 * r0 + 0.95 * r1, 0.26)]
    ring = [o + d * r + w * wide * k for r, k in path] + [o + d * r1] + [o + d * r - w * wide * k for r, k in path[::-1]]
    m.face(ring, [tint(tone, 0.82 + 0.3 * (q - o) @ d / r1) for q in ring], Y, norm=Y)


def chip(m, form, a, s, r, seed=0, lift=6e-4):
    """A knock in the enamel, down to dark steel with a thin edge of undercoat."""
    rng = Random(seed)
    ragged = [(rng.uniform(0.7, 1.2) * r * 1.25 * cos(q), rng.uniform(0.7, 1.2) * r * 0.8 * sin(q)) for q in np.arange(9) * tau / 9]
    fan(m, form, a, s, [(1.22 * x + 0.06 * r, 1.22 * y - 0.05 * r) for x, y in ragged], "b9a48c", lift, 2)
    fan(m, form, a, s, ragged, "4d4a55", lift * 1.7, 2)


# Fittings


def beak(at, reach, rise, width, y0, y1):
    """Pull the lip out into a pouring spout, pinched in on both sides."""

    def shape(a, r, y):
        k = smooth(y0, y1, y)
        d = (a - at + pi) % tau - pi
        out = np.exp(-((d / width) ** 2))
        pinch = np.exp(-(((np.abs(d) - 1.9 * width) / width) ** 2))
        return r + k * (reach * out - 0.16 * reach * pinch), y + rise * k * out

    return shape


def handle(m, form, spine, wide, thick, tones, *, at=LEFT, rest=0.0, n=8, rings=9, flare=0.5, stripe=None):
    """A pulled strap between two joints on the wall. spine lists (reach, height) from the top joint.

    It swells where it meets the wall, and runs a little way into it. rest raises a thumb rest near the top.
    """
    base, lit, dark = tones
    u, side = V(sin(at), 0, cos(at)), V(cos(at), 0, -sin(at))
    wall = [np.interp(form.at(y=y), form.s, form.p[:, 0]) for _, y in (spine[0], spine[-1])]
    path = catmull([(d, y, 0) for d, y in [(wall[0], spine[0][1]), *spine[1:-1], (wall[1], spine[-1][1])]], 12)[:, :2]
    path = np.vstack([path[0] - unit(path[1] - path[0]) * wide, path, path[-1] + unit(path[-1] - path[-2]) * wide])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))] - wide
    total = run[-1] - wide
    ends = np.array([-0.4, 0.06, 0.24, 0.55]) * wide
    d = np.r_[ends, np.linspace(1.05 * wide, total - 1.05 * wide, rings), total - ends[::-1]]
    q = np.stack([np.interp(d, run, path[:, k]) for k in (0, 1)], axis=1)
    along = np.gradient(q, d, axis=0)
    a = np.arange(n) * tau / n + pi / n
    rows, paint = [], []
    for i, (p, t) in enumerate(zip(q, along)):
        t, close = unit(t), max(0, min(d[i], total - d[i]))
        swell = np.exp(-close / (0.26 * wide))
        x, z = (np.sign(k) * np.abs(k) ** (0.8 + 0.2 * swell) for k in (np.cos(a), np.sin(a)))
        outer = z * thick / 2 * (1 + 1.5 * flare * swell) + rest * np.exp(-(((d[i] - 0.2 * total) / (0.07 * total)) ** 2)) * np.clip(z, 0, 1)
        rows.append(u * p[0] + Y * p[1] + side * (x * wide / 2 * (1 + flare * swell))[:, None] + (u * -t[1] + Y * t[0]) * outer[:, None])
        c = lay(ramp(np.full(n, 1 - d[i] / total), [(0, blend(dark, base, 0.6)), (0.5, base), (1, blend(base, lit, 0.4))]), lit, 0.4 * (z > 0) + 0.25 * np.abs(x) ** 3)
        paint.append(lay(c, dark, 0.6 * swell + 0.3 * (z < 0)))
    rows = np.array(rows)
    skin(m, rows, np.clip(np.array(paint), 0, 255))
    if stripe:
        crest = rows[2:-2][:, [n // 4 - 1, n // 4]]
        out = np.stack([u * -t[1] + Y * t[0] for t in (unit(k) for k in along[2:-2])])[:, None]
        skin(m, crest + out * 6e-4, stripe, wrap=False)


def spout(m, path, radii, tones, *, at=LEFT, n=12, rim=None, inside="33222a"):
    """An open pipe growing out of the wall. path lists (reach, height) and starts inside the pot."""
    base, lit, dark = tones
    u, side = V(sin(at), 0, cos(at)), V(cos(at), 0, -sin(at))
    q = catmull([(d, y, 0) for d, y in path], 3)[:, :2]
    t = np.linspace(0, 1, len(q))
    r = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    along = np.gradient(q, axis=0)
    a = np.arange(n) * tau / n
    rows, paint = [], []

    def ring(p, d, w):
        d = unit(d)
        return u * p[0] + Y * p[1] + (side * np.cos(a)[:, None] + (u * -d[1] + Y * d[0]) * np.sin(a)[:, None]) * w

    for i, (p, d) in enumerate(zip(q, along)):
        rows.append(ring(p, d, r[i]))
        c = ramp(np.sin(a) * unit(d)[0], [(-1, dark), (-0.1, base), (0.6, base), (1, blend(base, lit, 0.7))])
        paint.append(lay(c, dark, 0.5 * smooth(0.45, 0.12, t[i])))
    skin(m, np.array(rows), np.clip(np.array(paint), 0, 255))
    tip, d, w = q[-1], unit(along[-1]), r[-1]

    def rolled(sections, tone):
        grid = np.array([ring(tip + d * w * h, d, w * k) for h, k, _ in sections])
        skin(m, grid, np.array([np.broadcast_to(tint(tone, s), (n, 3)) for *_, s in sections]))
        return grid[-1]

    rolled([(0, 1.0, 0.8), (0.12, 1.16, 1.0), (0.34, 1.17, 1.15), (0.42, 1.0, 1.1), (0.3, 0.84, 0.85)], rim or blend(base, lit, 0.5))
    # Look down the throat.
    end = rolled([(0.3, 0.84, 1.5), (-0.7, 0.8, 1.0), (-1.6, 0.78, 0.8)], inside)
    m.face(end, tint(inside, 0.7), u * d[0] + Y * d[1])


def lug(m, form, a, y, r, tones, lean=0.0, n=12):
    """A forged socket on the shoulder, holding one end of a rod that leans outwards."""
    base, lit, dark = tones
    s, q = form.at(y=y), np.arange(n) * tau / n
    p, w, u = form.point(a, s), form.normal(a, s), V(sin(a), 0, cos(a))
    side, axis = unit(np.cross(Y, w)), unit(Y + u * lean)

    def ring(at, up, k):
        return at + (side * np.cos(q)[:, None] + np.cross(up, side) * np.sin(q)[:, None]) * k * r

    # It spreads like a bell where it meets the wall.
    rows = [ring(p - w * 0.25 * r, w, 1.45), ring(p + w * 0.12 * r, w, 1.4), ring(p + w * 0.2 * r + axis * 0.2 * r, unit(w + axis), 1.08), *(ring(p + axis * h * r, axis, k) for h, k in ((0.75, 0.86), (1.55, 0.78), (1.72, 0.6)))]
    skin(m, np.array(rows), np.array([np.broadcast_to(rgb(c), (n, 3)) for c in (dark, blend(dark, base, 0.5), base, base, blend(base, lit, 0.45), blend(base, lit, 0.3))]))


def hammered(m, form, n, paint, lo, hi, depth):
    """Planished metal. Every other point is struck in, and the ridges between them catch the light."""
    a = np.arange(n) * tau / n
    S = np.array([np.full(n, s) for s in form.s if lo - 1e-6 < s < hi + 1e-6])
    A = np.broadcast_to(a, S.shape)
    N = form.normal(A, S)
    rows, cols = np.indices(S.shape)
    struck = ((rows + cols) % 2 * (rows > 0) * (rows < len(S) - 1))[..., None]
    P = form.point(A, S) - N * depth * struck
    deep = struck * np.random.default_rng(3).uniform(0.5, 1.15, struck.shape)
    C = np.clip(paint(A, S, P, N) * (1.05 - 0.15 * deep), 0, 255)
    for i in range(len(S) - 1):
        for j in range(n):
            q = [(i, j), (i, (j + 1) % n), (i + 1, (j + 1) % n), (i + 1, j)]
            q = q[1:] + q[:1] if (i + j) % 2 else q
            for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                m.face([P[x] for x in f], [C[x] for x in f])


def rivet(m, at, axis, r, tone, n=6):
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r, -0.3 * r), (r, 0.12 * r), (0.72 * r, 0.42 * r), (0.0, 0.58 * r)], n, tone, axis=unit(axis), caps=False)
    for f in part.faces:
        f[1][:] = np.clip(f[1] * (0.86 + 0.3 * max(f[4][1], 0)), 0, 255)
    m.put(part, at)


def drink(m, r, y, tones, n, glint=None):
    """A still drink, brighter where it thins against the wall."""
    deep, main, edge = tones

    def paint(a, s, p, q):
        k = np.hypot(p[..., 0], p[..., 2]) / r
        c = ramp(k, [(0, deep), (0.55, blend(deep, main, 0.35)), (0.88, main), (0.98, edge), (1, tint(edge, 0.92))])
        return c * (1 + 0.1 * np.cos(a + 0.9) * k)[..., None]

    form = Ware([(r, y + 0.012 * r), (0.975 * r, y + 0.003 * r), (0.88 * r, y), (0.55 * r, y), (0.0, y)]).coat(m, n, paint)
    if glint:
        # The window, caught in the surface.
        for k, w, a0, a1 in ((0.8, 0.045, -1.35, -0.35), (0.7, 0.02, -1.15, -0.7)):
            form.stroke(m, [(a, form.at(r=k * r)) for a in np.linspace(a0, a1, 4)], w * r, glint, 0.004 * r, steps=3)
    return form


# Jugs

COBALT, DENIM = ("2f5c8c", "6f9cc4", "1c3a63"), ("34587c", "7398b8", "1d3553")
BLUE, TERRACOTTA, JADE = ("3570ac", "6fa5d6", "1b4477"), ("ba5638", "e2845f", "7a2f20"), ("237170", "57a59b", "10464b")
GOLD = ("efb044", "ffdb8c", "b0722a")
CREAM, CLAY = "f7e6c0", "c98f5e"


def pottery_jug():
    """A round cobalt jug with a cream lip and a gold cord at the neck."""
    m = Soft(soft=62, ao=0.045, rough=0.34)
    belly = curve([(0.0865, 0.016), (0.099, 0.032), (0.122, 0.075), (0.1345, 0.125), (0.1335, 0.17), (0.116, 0.215), (0.091, 0.25), (0.0745, 0.272)], 8)
    form = Ware(
        np.vstack([
            [(0.0, 0.004), (0.07, 0.004), (0.074, 0.0), (0.0845, 0.0), (0.0862, 0.0125)],
            even(belly, 11),
            [(0.0775, 0.2755), (0.0795, 0.2805), (0.0768, 0.2865), (0.0735, 0.2885), (0.0755, 0.304), (0.082, 0.319)],
            [(0.0895, 0.3225), (0.0915, 0.329), (0.0875, 0.3355), (0.0805, 0.3345)],
            [(0.0725, 0.317), (0.068, 0.297), (0.07, 0.272), (0.092, 0.24), (0.0, 0.236)],
        ]),
        beak(-1.26, 0.026, 0.003, 0.36, 0.285, 0.333),
    )
    glossy = glaze(form, COBALT, seed=3)
    form.coat(
        m, near(36, -1.26),
        slip(form, CLAY), form.line(y=0.0165, sway=0.0016, seed=2),
        glossy, form.line(y=0.2735),
        glaze(form, GOLD, clay="ffe9a8", seed=1), form.line(y=0.2875),
        glossy, form.line(y=0.3195, sway=0.0012, seed=5),
        slip(form, CREAM), form.line(y=0.31, turn=-1),
        dim(COBALT, 0.236),
    )
    trail(m, form, form.at(y=0.19), 0.023, 8, 0.0056, "78a5cc", lift=8e-4, per=9)
    for i in range(16):
        form.spot(m, i * pi / 8, form.at(y=0.1865 if i % 2 else 0.1935), 0.0042, "a9c8e2", 9e-4, 7)
    handle(m, form, [(0, 0.303), (0.113, 0.311), (0.156, 0.3), (0.187, 0.264), (0.191, 0.215), (0.168, 0.168), (0, 0.126)], 0.034, 0.02, COBALT, at=1.886, rest=0.0075, rings=13)
    return shift(m, -0.034)


def water_jug():
    """A tall ewer with a cream lip, for the washstand."""
    m = Soft(soft=62, ao=0.05, rough=0.36)
    belly = curve([(0.1035, 0.018), (0.12, 0.042), (0.15, 0.1), (0.172, 0.155), (0.1772, 0.197), (0.166, 0.242), (0.138, 0.283), (0.109, 0.313), (0.0905, 0.342), (0.0875, 0.37), (0.089, 0.4), (0.0965, 0.4285)], 8)
    form = Ware(
        np.vstack([
            [(0.0, 0.004), (0.088, 0.004), (0.092, 0.0), (0.1015, 0.0), (0.1032, 0.014)],
            even(belly, 16),
            [(0.1065, 0.4315), (0.1118, 0.4395), (0.1085, 0.449), (0.1, 0.4515)],
            [(0.0905, 0.436), (0.0825, 0.4), (0.0835, 0.34), (0.11, 0.3), (0.0, 0.296)],
        ]),
        beak(RIGHT, 0.034, 0.002, 0.36, 0.365, 0.447),
    )
    # A column exactly on the spout's axis picks up a stray dark spot in the contact shading.
    form.coat(
        m, near(36, RIGHT + 0.03),
        slip(form, CLAY), form.line(y=0.0185, sway=0.002, seed=4),
        glaze(form, DENIM, seed=8), form.line(y=0.4295, sway=0.0014, seed=7),
        slip(form, CREAM), form.line(y=0.425, turn=-1),
        dim(DENIM, 0.296),
    )
    hoop(m, form, form.at(y=0.318), 0.0062, "e9dcc0", lift=9e-4, sway=0.0012, seed=3)
    hoop(m, form, form.at(y=0.179), 0.005, "e9dcc0", lift=9e-4, sway=0.0012, seed=6)
    leaves(m, form, form.at(y=0.243), 13, (0.062, 0.0125), "86a9c4", lift=9e-4)
    trail(m, form, form.at(y=0.243), 0.004, 13, 0.003, "86a9c4", lift=8e-4, per=3)
    handle(m, form, [(0, 0.394), (0.137, 0.404), (0.192, 0.388), (0.231, 0.343), (0.2395, 0.288), (0.219, 0.238), (0, 0.196)], 0.04, 0.0235, DENIM, rest=0.009, rings=13)
    return shift(m, 0.037)


def banded_jug(tones, motif, seed):
    """A wide-mouthed vessel with a raised cream band. Shelves hold many, so rings sit only where the outline turns."""
    m = Soft(soft=66, ao=0.06, rough=0.38)
    form = Ware([
        (0.0, 0.0), (0.1385, 0.0), (0.1425, 0.018), (0.2095, 0.158), (0.2372, 0.2395),
        (0.2458, 0.2485), (0.2458, 0.2815), (0.2372, 0.2905), (0.228, 0.334), (0.2045, 0.387), (0.171, 0.436), (0.139, 0.474),
        (0.157, 0.4805), (0.1685, 0.497), (0.1705, 0.517), (0.1645, 0.5345), (0.1505, 0.5415), (0.117, 0.478), (0.0, 0.472),
    ])
    glossy = glaze(form, tones, seed=seed)
    form.coat(
        m, 28,
        slip(form, CLAY), form.line(y=0.0205, sway=0.004, seed=seed),
        glossy, form.line(y=0.2415),
        slip(form, "f8e4b6", seed=seed), form.line(y=0.2885),
        glossy, form.line(y=0.5405, turn=-1),
        dim((blend(tones[0], tones[1], 0.3), tones[1], tones[2]), 0.472, "33202a"),
    )
    motif(m, form, form.at(y=0.265), blend(tones[0], tones[2], 0.3))
    return m


def dots(m, form, s, tone):
    for i in range(28):
        form.spot(m, (i + 0.5) * tau / 28, s, 0.0036 if i % 2 else 0.0078, tone, 1.3e-3, 5 if i % 2 else 7)


def zigzag(m, form, s, tone):
    trail(m, form, s, 0.017, 18, 0.007, tone, lift=1.5e-3, per=2)


def ivy(m, form, s, tone):
    leaves(m, form, s, 14, (0.074, 0.0135), tone, lift=1.6e-3, spread=0.17, steps=1)


# Enamel

WHITE, NAVY = ("f6ecd2", "fffaf0", "cdbd9c"), ("2d4d73", "6488b0", "1a304f")
TIN, IRON = ("8ca6a9", "bfd2d0", "5b7680"), ("3f4d58", "74838c", "27323c")
SCARLET, BLACK = ("ab392c", "dc6650", "6a1f1e"), ("383a50", "747a94", "22222f")


def basin():
    """A wide enamel basin with a rolled blue rim."""
    m = Soft(soft=62, ao=0.07, rough=0.36)
    wall = curve([(0.183, 0.006), (0.204, 0.028), (0.232, 0.066), (0.256, 0.106), (0.274, 0.137), (0.284, 0.148)], 6)
    inside = curve([(0.274, 0.154), (0.262, 0.139), (0.243, 0.106), (0.218, 0.066), (0.188, 0.031), (0.158, 0.0165), (0.112, 0.0125), (0.0, 0.0115)], 6)
    form = Ware(np.vstack([
        [(0.0, 0.004), (0.165, 0.004), (0.17, 0.0), (0.179, 0.0)],
        even(wall, 6),
        [(0.297, 0.1495), (0.305, 0.157), (0.3045, 0.168), (0.296, 0.1752), (0.2835, 0.1735), (0.2765, 0.1635)],
        even(inside, 10),
    ]))
    white = enamel(form, WHITE, seed=1)
    form.coat(m, 48, white, form.line(y=0.1487), enamel(form, NAVY, seed=2), form.line(y=0.157, turn=-1), white)
    for y, w in ((0.128, 0.0055), (0.0195, 0.0045)):
        hoop(m, form, form.at(y=y, turn=-1), w, "5f82a8", lift=8e-4, sway=0.0014, seed=4, n=48)
    chip(m, form, 0.42, form.at(y=0.17), 0.0085, 1)
    chip(m, form, -2.5, form.at(y=0.172, turn=-1), 0.0065, 4)
    return m


def wash_cup():
    """An enamel tooth mug. The washstand shows it upside down, so its base is finished too."""
    m = Soft(soft=60, ao=0.03, rough=0.36)
    form = Ware([
        (0.0, 0.0052), (0.0425, 0.0052), (0.0465, 0.0), (0.0525, 0.0), (0.0555, 0.0035), (0.0575, 0.012), (0.0655, 0.062), (0.0725, 0.1175), (0.074, 0.126),
        (0.0788, 0.1272), (0.0815, 0.1318), (0.0798, 0.1375), (0.075, 0.14), (0.0708, 0.1365),
        (0.0685, 0.118), (0.061, 0.06), (0.0525, 0.013), (0.046, 0.0085), (0.0, 0.0078),
    ])
    white = enamel(form, WHITE, seed=3)
    form.coat(m, 40, white, form.line(y=0.1262), enamel(form, NAVY, seed=2), form.line(y=0.134, turn=-1), white)
    hoop(m, form, form.at(y=0.111), 0.0058, "4d719b", lift=7e-4, sway=0.0008, seed=5, n=40)
    hoop(m, form, form.at(y=0.009), 0.003, "4d719b", lift=7e-4, seed=1, n=40)
    handle(m, form, [(0, 0.1), (0.086, 0.1055), (0.1025, 0.0945), (0.108, 0.07), (0.1005, 0.0465), (0.0845, 0.0345), (0, 0.0305)], 0.022, 0.0105, WHITE, rest=0.003, stripe="4d719b", rings=13)
    chip(m, form, 0.62, form.at(y=0.1318), 0.0046, 3)
    chip(m, form, -2.3, form.at(y=0.0032, turn=1), 0.0034, 8)
    return shift(m, 0.0145)


def camping_mug():
    """A flecked enamel mug, full of coffee."""
    m = Soft(soft=58, ao=0.035, rough=0.42)
    level = 0.1655
    form = Ware([
        (0.0, 0.0), (0.066, 0.0), (0.0705, 0.003), (0.0715, 0.0085), (0.0745, 0.09), (0.0795, 0.1715),
        (0.0848, 0.1722), (0.0885, 0.1765), (0.0885, 0.183), (0.0845, 0.1878), (0.079, 0.187), (0.0762, 0.182), (0.0752, level - 0.004),
    ])
    form.coat(m, 40, enamel(form, TIN, seed=1), form.line(y=0.1718), enamel(form, WHITE, seed=2))
    drink(m, 0.0757, level, ("4c2a21", "683929", "a5663e"), 40, "8d5a43")
    rng = Random(6)
    for i in range(74):
        # Flecks fired into the glaze.
        form.spot(m, i * 2.39996 + rng.uniform(-0.1, 0.1), form.at(y=0.014 + 0.148 * (i * 0.7549 % 1)), rng.uniform(0.0013, 0.0031), rng.choice(("d3e0da", "bfd1cd", "738d94")), 5e-4, 6)
    handle(m, form, [(0, 0.148), (0.114, 0.1515), (0.14, 0.147), (0.1445, 0.124), (0.1415, 0.079), (0.127, 0.053), (0, 0.047)], 0.022, 0.0105, IRON, flare=0.4, rings=13)
    chip(m, form, 0.5, form.at(y=0.18), 0.0056, 5)
    chip(m, form, 1.7, form.at(y=0.0055), 0.0046, 2)
    return shift(m, 0.03)


# China

IVORY, CHINA = ("f5dfb0", "fff5d8", "cda36c"), ("f4e9d0", "fffcf2", "c3b191")
TEAL, LAGOON = ("1d7a75", "5fb3a6", "0e4a4e"), ("2f929b", "7fccc8", "1a5d6b")
HONEY = "c08345"


def teacup():
    """A round cream cup of tea on a turned foot. It stands on the china saucer."""
    m = Soft(soft=60, ao=0.05, rough=0.5)
    level = 0.187
    bowl = curve([(0.1, 0.0175), (0.122, 0.0285), (0.1425, 0.056), (0.1545, 0.096), (0.1615, 0.14), (0.1665, 0.182), (0.17, 0.2065)], 6)
    form = Ware(np.vstack([
        [(0.0, 0.006), (0.084, 0.006), (0.089, 0.0), (0.0985, 0.0), (0.1025, 0.004), (0.0985, 0.0135)],
        even(bowl, 9),
        [(0.1715, 0.2125), (0.169, 0.2175), (0.1635, 0.2165), (0.159, 0.207), (0.1555, level - 0.006)],
    ]))
    cream = glaze(form, IVORY, clay="fff8e4", seed=2, runs=0.3)
    form.coat(m, 44, cream, form.line(y=0.2085, sway=0.001, seed=4), slip(form, HONEY, worn="8a5528"), form.line(y=0.2135, turn=-1, sway=0.001, seed=8), cream)
    hoop(m, form, form.at(y=0.192), 0.0036, HONEY, lift=7e-4, sway=0.001, seed=2, n=44)
    hoop(m, form, form.at(y=0.0095), 0.0036, HONEY, lift=7e-4, seed=5, n=44)
    leaves(m, form, form.at(y=0.171), 16, (0.05, 0.0085), "d3a062", lift=7e-4, spread=0.24)
    drink(m, 0.1565, level, ("85401f", "a35a2e", "d6934d"), 44, "c98652")
    handle(m, form, [(0, 0.172), (0.2, 0.191), (0.231, 0.174), (0.2385, 0.137), (0.222, 0.095), (0.189, 0.067), (0, 0.0565)], 0.036, 0.0225, IVORY, rest=0.01, rings=13)
    return shift(m, 0.041)


def saucer():
    """A plain china saucer. The cup's foot rests on its well at 5 cm."""
    m = Soft(soft=62, ao=0.05, rough=0.32)
    form = Ware([
        (0.0, 0.014), (0.15, 0.012), (0.1545, 0.0), (0.1685, 0.0), (0.173, 0.014), (0.206, 0.0265), (0.252, 0.0475), (0.287, 0.062),
        (0.2985, 0.0655), (0.3015, 0.0692), (0.2985, 0.0726), (0.29, 0.0716), (0.254, 0.0606), (0.212, 0.0529), (0.183, 0.0508),
        (0.1715, 0.0528), (0.1605, 0.0532), (0.15, 0.0504), (0.142, 0.05), (0.07, 0.05), (0.0, 0.05),
    ])
    form.coat(m, 48, china(form, CHINA, 0.148, seed=6))
    for r, w, tone in ((0.284, 0.0042, "cdb283"), (0.1505, 0.0036, "bfa981"), (0.165, 0.0048, "fffaee"), (0.1795, 0.003, "cdb98f")):
        # A fine line at the rim, and the raised ring that holds the cup.
        hoop(m, form, form.at(r=r, turn=-1), w, tone, lift=7e-4, sway=0.0006, seed=1, n=48)
    return m


def dinner_plate():
    """A blue-rimmed plate. Its foot nests in the well of the plate below, one every 31 mm."""
    m = Soft(soft=62, ao=0.03, rough=0.34)
    form = Ware([
        (0.0, 0.009), (0.096, 0.009), (0.0995, 0.0), (0.107, 0.0), (0.1105, 0.0125), (0.172, 0.0375), (0.1754, 0.0403), (0.1735, 0.0425),
        (0.128, 0.0335), (0.1165, 0.0302), (0.105, 0.0295), (0.0, 0.0295),
    ])
    white = china(form, CHINA, 0.114, seed=3)

    def cobalt(a, s, p, n):
        return np.broadcast_to(rgb(NAVY[0]), p.shape) * (1.02 + 0.13 * np.sin(5 * a + 1) * np.sin(2 * a))[..., None]

    form.coat(m, 44, white, form.line(r=0.1665, turn=-1, sway=0.0006, seed=2), cobalt, form.line(r=0.15, turn=-1, sway=0.0008, seed=5), white)
    hoop(m, form, form.at(r=0.122, turn=-1), 0.0026, "4d719b", lift=6e-4, sway=0.0008, seed=3, n=44)
    # A cornflower in the well.
    for i in range(6):
        petal(m, 0.0301, i * tau / 6 + 0.3, 0.006, 0.027, 0.0135, "6e92bd" if i % 2 else "4d74a5")
    m.face([V(0.0062 * sin(q), 0.0307, 0.0062 * cos(q)) for q in np.arange(7) * tau / 7], "e9b44c", Y, norm=Y)
    return m


def platter():
    """A teal serving plate with a cream rim. The pie dish rests in its well at 45 mm."""
    m = Soft(soft=62, ao=0.05, rough=0.36)
    form = Ware([
        (0.0, 0.012), (0.158, 0.012), (0.163, 0.0), (0.1755, 0.0), (0.18, 0.013), (0.216, 0.0275), (0.252, 0.0425),
        (0.271, 0.0465), (0.282, 0.053), (0.2835, 0.0605), (0.2765, 0.0668), (0.2665, 0.066), (0.2585, 0.0605),
        (0.242, 0.0535), (0.22, 0.0475), (0.202, 0.0453), (0.19, 0.045), (0.12, 0.045), (0.0, 0.045),
    ])
    teal, cream = glaze(form, LAGOON, clay="bfe3da", seed=5), slip(form, CREAM, worn="caa36a")

    def brushed(a, s, p, q):
        k = np.hypot(p[..., 0], p[..., 2])
        c = lay(teal(a, s, p, q), LAGOON[1], 0.3 * smooth(0.15, 0.0, k))
        return lay(c, LAGOON[2], 0.4 * smooth(0.17, 0.2, k) * smooth(0.235, 0.205, k))

    form.coat(m, 48, teal, form.line(y=0.045), cream, form.line(y=0.0595, turn=-1, sway=0.0012, seed=3), brushed)
    for r, w, tone in ((0.1975, 0.005, "8fd0c8"), (0.092, 0.0042, "62b3b4"), (0.081, 0.0026, "62b3b4")):
        hoop(m, form, form.at(r=r, turn=-1), w, tone, lift=9e-4, sway=0.0022, seed=int(r * 1e3), n=48)
    leaves(m, form, form.at(r=0.232, turn=-1), 20, (0.05, 0.0098), "b9e2d6", lift=9e-4, spread=0.24)
    for i in range(8):
        petal(m, 0.046, i * tau / 8, 0.017, 0.062, 0.025, "a5d9cf" if i % 2 else "7cc4c2")
    m.face([V(0.0145 * sin(q), 0.0468, 0.0145 * cos(q)) for q in np.arange(12) * tau / 12], CREAM, Y, norm=Y)
    return m


def gilding(form, y0, y1):
    """Burnished gold around a rim, brown underneath and bright on the crest."""
    base, lit, dark = GOLD

    def paint(a, s, p, n):
        c = ramp((p[..., 1] - y0) / (y1 - y0), [(0, dark), (0.35, blend(dark, base, 0.55)), (0.75, base), (1, blend(base, lit, 0.35))])
        c = lay(c, dark, 0.45 * smooth(form.at(y=y1 - 0.001, turn=-1), 1, s))
        # Worn lights drift along the crest.
        return lay(c, lit, 0.7 * smooth(0.1, 0.9, mottle(np.stack([np.cos(a), np.sin(a)], axis=-1) @ np.eye(2, 3), 2.6, 4)) * (n[..., 1] > 0.2))

    return paint


def milk_dish():
    """A shallow teal bowl with a gilded rim, filled with milk."""
    m = Soft(soft=62, ao=0.06, rough=0.34)
    level, r = 0.1085, 0.3028
    form = Ware([
        (0.0, 0.01), (0.186, 0.01), (0.191, 0.0), (0.2055, 0.0), (0.21, 0.0135), (0.236, 0.03), (0.27, 0.0555), (0.299, 0.082), (0.3155, 0.0965),
        (0.3295, 0.0985), (0.3378, 0.107), (0.3365, 0.118), (0.3265, 0.1265), (0.3135, 0.1258), (0.3065, 0.1185), (0.3, level - 0.005),
    ])
    teal, gilt = glaze(form, TEAL, clay="a8d4c4", seed=7), gilding(form, 0.0965, 0.1265)
    form.coat(m, 52, slip(form, CLAY), form.line(y=0.0125, sway=0.0016, seed=3), teal, form.line(y=0.0968), gilt, form.line(y=0.1195, turn=-1), teal)
    hoop(m, form, form.at(y=0.0755), 0.0045, GOLD[0], lift=9e-4, sway=0.0014, seed=4, n=52)
    drink(m, r, level, ("fdf5e4", "fcf2de", "e6d3b3"), 52, "fffdf6")
    for a, k, size in ((0.95, 0.925, 0.0085), (1.035, 0.93, 0.006), (0.985, 0.885, 0.0048), (-2.0, 0.93, 0.0072), (-1.92, 0.915, 0.0045)):
        bubble = Mesh()
        bubble.lathe(V(0, 0, 0), [(size, 0, "e9dcc2"), (0.86 * size, 0.42 * size, "f7ecd6"), (0.5 * size, 0.72 * size, "fffaf0"), (0.0, 0.84 * size, "fffdf8")], 9, "f7ecd6", caps=False)
        m.put(bubble, V(k * r * sin(a), level, k * r * cos(a)))
    return m


# Kettles

COPPER, BRASS, DARK = ("cf6839", "f9b28a", "7e3823"), ("e3aa46", "ffe3a0", "9d682b"), ("3d3a48", "77758a", "26232e")


def bail(m, points, r, tones, n=7):
    """A bent rod from its socket up towards the middle of the pot, on both sides."""
    for k in (-1, 1):
        m.pipe(catmull([(k * x, y, 0) for x, y in points], 3), r, list(ramp(np.linspace(0, 1, 3 * len(points) - 2), tones)), n)


def red_kettle():
    """A round enamel kettle with a black lid and a wooden grip."""
    m = Soft(soft=60, ao=0.07, rough=0.36)
    belly = curve([(0.1795, 0.0175), (0.1975, 0.032), (0.2245, 0.072), (0.2385, 0.115), (0.2385, 0.152), (0.226, 0.195), (0.2, 0.231), (0.17, 0.2535), (0.149, 0.263)], 6)
    form = Ware(np.vstack([
        [(0.0, 0.0), (0.1765, 0.0), (0.1845, 0.0065), (0.183, 0.0135)],
        even(belly, 9),
        [(0.1475, 0.2655), (0.1475, 0.272)],
    ]))
    form.coat(m, 38, enamel(form, SCARLET, seed=1))
    lid = Ware([(0.141, 0.2685), (0.1465, 0.2705), (0.1465, 0.2775), (0.137, 0.2822), (0.1, 0.298), (0.058, 0.3095), (0.0, 0.314)])
    lid.coat(m, 38, enamel(lid, BLACK, seed=4))
    knob = Ware([(0.0225, 0.3105), (0.0225, 0.315), (0.0145, 0.32), (0.0155, 0.327), (0.0385, 0.3405), (0.0445, 0.3565), (0.038, 0.374), (0.021, 0.385), (0.0, 0.388)])
    knob.coat(m, 16, turned(knob, ("6d4032", "a36a4d", "42241d")))
    for a in (LEFT, RIGHT):
        lug(m, form, a, 0.226, 0.0205, IRON, 0.04)
    bail(m, [(0.2, 0.243), (0.202, 0.3), (0.183, 0.367), (0.137, 0.424), (0.09, 0.4485)], 0.0125, [(0, BLACK[2]), (0.3, BLACK[0]), (1, BLACK[0])])
    grip = catmull([(x, 0.466 - 2.2 * x * x, 0) for x in (0.108, 0.055, 0, -0.055, -0.108)], 2)
    m.pipe(grip, [0.0155, 0.0195, 0.019, 0.0208, 0.0212, 0.0208, 0.019, 0.0195, 0.0155], [blend("4a2a20", "8f5a40", k) for k in (0.2, 0.7, 0.4, 0.8, 1, 0.8, 0.4, 0.7, 0.2)], 10)
    spout(m, [(0.165, 0.092), (0.246, 0.146), (0.3, 0.219), (0.3345, 0.29)], (0.062, 0.046, 0.03, 0.0245), SCARLET, rim=BLACK[0])
    chip(m, form, 0.55, form.at(y=0.0085), 0.0075, 2)
    chip(m, form, -2.4, form.at(y=0.0085), 0.006, 6)
    return shift(m, 0.06)


def copper_kettle():
    """A hammered copper kettle with a brass lid and a swan-neck spout."""
    m = Soft(soft=60, ao=0.05, rough=0.38)
    belly = curve([(0.1415, 0.0105), (0.151, 0.025), (0.1545, 0.046), (0.1535, 0.075), (0.1495, 0.106), (0.1405, 0.135), (0.126, 0.157), (0.1055, 0.174), (0.0905, 0.1815)], 6)
    form = Ware(np.vstack([[(0.0, 0.0), (0.1325, 0.0), (0.139, 0.004)], even(belly, 11), [(0.0895, 0.187)]]))

    def copper(a, s, p, n):
        y = p[..., 1] / 0.186
        c = ramp(y, [(0, "6f3022"), (0.14, COPPER[2]), (0.4, COPPER[0]), (0.75, "e07c4c"), (1, "f0966a")])
        # Broad painted lights, as if a window stood to the left.
        c = lay(c, COPPER[1], 0.62 * smooth(0.74, 1, np.cos(a + 0.62)) * smooth(0.1, 0.5, y) + 0.3 * smooth(0.8, 1, np.cos(a - 1.75)))
        c = lay(c, COPPER[2], 0.42 * smooth(0.75, 1, np.cos(a - 0.45)) + 0.35 * smooth(0.8, 1, np.cos(a + 2.6)))
        return lay(c, "ffc9a0", 0.6 * smooth(8, 50, np.interp(s, form.s, form.bend)))

    skin(m, form.point(*np.meshgrid(np.arange(36) * tau / 36, form.s[:3])), COPPER[2])
    hammered(m, form, 36, copper, form.s[2], form.s[-1], 0.0011)
    # Brazed joints.
    hoop(m, form, form.at(y=0.0175), 0.0042, "eda671", lift=0.0014, sway=0.0006, seed=2, n=36)
    lid = Ware([(0.0865, 0.184), (0.0902, 0.1862), (0.089, 0.1912), (0.0825, 0.192), (0.06, 0.1988), (0.03, 0.204), (0.0, 0.205)])
    lid.coat(m, 32, enamel(lid, BRASS, seed=3))
    hoop(m, lid, lid.at(r=0.066, turn=-1), 0.003, "bb8437", lift=5e-4, seed=1, n=32)
    knob = Ware([(0.0135, 0.203), (0.0135, 0.2068), (0.0085, 0.2088), (0.0155, 0.2132), (0.0235, 0.2195), (0.0268, 0.2275), (0.0245, 0.2365), (0.0165, 0.2432), (0.0, 0.246)])
    knob.coat(m, 14, turned(knob, DARK))
    for a in (LEFT, RIGHT):
        lug(m, form, a, 0.146, 0.0145, BRASS, 0.2)
    side = [(0.134, 0.16), (0.1425, 0.2), (0.14, 0.253), (0.111, 0.304), (0.057, 0.335)]
    path = [(x, y, 0) for x, y in side] + [(0, 0.342, 0)] + [(-x, y, 0) for x, y in side[::-1]]
    tube(m, path, [0.0085, 0.0095, 0.0125, 0.014, 0.0125, 0.0095, 0.0085], [DARK[2], DARK[0], DARK[0], "5d5a70", DARK[0], DARK[0], DARK[2]], 7, 2)
    # The spout is let into a riveted plate.
    q = np.linspace(0, tau, 13)
    centre = form.at(y=0.0665)
    lay_on(m, form, RIGHT + np.array([[0.024], [0.0505]]) * np.cos(q) / 0.154, centre + np.array([[0.024], [0.0475]]) * np.sin(q) / form.length, "d9774a", 0.0016)
    for k in q[:-1:2] + 0.26:
        a, s = RIGHT + 0.0435 * cos(k) / 0.154, centre + 0.0405 * sin(k) / form.length
        rivet(m, form.point(a, s, 0.0014), form.normal(a, s), 0.0038, "f0ab7c")
    spout(m, [(0.112, 0.056), (0.171, 0.069), (0.203, 0.108), (0.2135, 0.15), (0.2345, 0.1875)], (0.042, 0.03, 0.021, 0.0165, 0.0155), COPPER, at=RIGHT, rim="f2a876")
    return shift(m, -0.049)


# Bottles

INK, SEA, NIGHT = ("36456f", "7f92c4", "1f2850"), ("3a877d", "8fd0bd", "1c5450"), ("2b5670", "78aac0", "16334c")
STOPPER = ("fbe8c8", "fffaf0", "cfae80")


def glass(form, tones, *, level, seed=0):
    """Coloured glass, darker where it is full and glowing where light leaves it."""
    base, lit, dark = tones

    def paint(a, s, p, n):
        y = p[..., 1]
        c = ramp(y / form.size, [(0, blend(dark, base, 0.35)), (0.12, blend(base, lit, 0.35)), (0.3, blend(dark, base, 0.6)), (0.7, base), (1, blend(base, lit, 0.4))])
        c = lay(c, lit, 0.55 * smooth(level - 0.002, level + 0.004, y))
        c = lay(c, lit, 0.4 * np.abs(np.sin(a - 0.5)) ** 5 + 0.4 * smooth(10, 60, np.interp(s, form.s, form.bend)))
        return c * (1 + 0.05 * mottle(p / form.size, 4, seed))[..., None]

    return paint


def ink_bottle():
    """A squat bottle of ink with a corked neck and a paper label."""
    m = Soft(soft=58, ao=0.012, rough=0.34)
    form = Ware([
        (0.0, 0.002), (0.027, 0.002), (0.0295, 0.0), (0.0335, 0.0004), (0.0362, 0.003), (0.0368, 0.0075), (0.0362, 0.03), (0.0352, 0.0435), (0.0332, 0.0508), (0.0288, 0.0568), (0.024, 0.0608), (0.0219, 0.065),
        (0.022, 0.0678), (0.0248, 0.0692), (0.0255, 0.0722), (0.0242, 0.0748), (0.0205, 0.0755), (0.0165, 0.0755),
    ])
    form.coat(m, 32, glass(form, INK, level=0.054))
    cork = Ware([(0.0175, 0.0745), (0.0192, 0.0768), (0.0232, 0.0785), (0.0246, 0.0828), (0.0238, 0.0878), (0.0205, 0.0928), (0.0135, 0.0961), (0.0, 0.097)])
    cork.coat(m, 22, turned(cork, ("bf7140", "eaa774", "7f4224")))
    # Paper label with a printed border and a drop of ink.
    for w, y0, y1, tone, lift in ((0.0165, 0.0115, 0.0395, "8a6a45", 3e-4), (0.0155, 0.0125, 0.0385, "f7e7c0", 4.5e-4), (0.0135, 0.0145, 0.0365, "3f4f7c", 6e-4), (0.0127, 0.0153, 0.0357, "fbf0d2", 7.5e-4)):
        lay_on(m, form, np.linspace(-1, 1, 7) * w / 0.0365, [[form.at(y=y0)], [form.at(y=y1)]], tone, lift)
    drop = [(0.0062 * sin(q) * abs(sin(q / 2)) ** 1.5, 0.0072 * cos(q)) for q in np.arange(16) * tau / 16]
    fan(m, form, 0, form.at(y=0.0247), drop, "35457a", 9e-4)
    form.stroke(m, [(-0.062, form.at(y=0.0205)), (-0.075, form.at(y=0.0232))], 0.0011, "a9b6dc", 1.1e-3, steps=2, taper=0.4)
    # Ink that ran from the lip.
    heights = [0.0746, 0.0722, 0.0692, 0.0668, 0.063, 0.0588, 0.0535, 0.0488, 0.0462, 0.0446]
    wide = np.array([[0.0034], [0.003], [0.0024], [0.002], [0.0017], [0.0016], [0.0018], [0.0024], [0.0021], [0.0008]])
    lay_on(m, form, 0.9 + np.array([-1, 0, 1]) * wide / [[np.interp(form.at(y=y), form.s, form.p[:, 0])] for y in heights], [[form.at(y=y)] for y in heights], "1b2450", 5e-4)
    for y in (0.0835, 0.0905):
        hoop(m, cork, cork.at(y=y), 0.0009, "8a4a28", lift=3e-4, n=22)
    for a, y0, y1, w in ((-0.95, 0.012, 0.045, 0.0048), (-0.76, 0.02, 0.037, 0.002)):
        form.stroke(m, [(a, form.at(y=y)) for y in (y0, (y0 + y1) / 2, y1)], w, "6679b0", 4e-4, steps=3)
    return m


def scent_bottle(profile, tones, y, level, glint, *, lobes=0, trim=None, seed=0):
    """A small flacon with a gilt collar and an ivory stopper. y is the height of its neck, and glint the span of its highlight."""
    m = Soft(soft=60, ao=0.012, rough=0.3)

    def groove(a, h):
        """Pressed flutes that fade towards the foot and the neck."""
        return (1 - np.abs(np.cos(lobes * a / 2)) ** 0.7) * smooth(0.0, 0.2 * y, h) * smooth(y, 0.7 * y, h) * (lobes > 0)

    form = Ware(profile, lambda a, r, h: (r * (1 - 0.055 * groove(a, h)), h))
    fill = glass(form, tones, level=level, seed=seed)
    form.coat(m, 40, lambda a, s, p, q: lay(fill(a, s, p, q), tones[2], 0.55 * groove(a, p[..., 1])))
    collar = Ware([(0.0205, y - 0.003), (0.0228, y - 0.0015), (0.0236, y + 0.002), (0.0228, y + 0.0055), (0.0208, y + 0.0072), (0.0214, y + 0.0085), (0.0218, y + 0.0225), (0.0236, y + 0.0245), (0.0238, y + 0.0285), (0.0212, y + 0.0315), (0.0105, y + 0.0325)])
    gilt = enamel(collar, GOLD, seed=1)
    # A milled grip around the middle.
    collar.coat(m, 28, lambda a, s, p, q: lay(gilt(a, s, p, q), GOLD[2], 0.5 * (np.arange(28) % 2) * (p[..., 1] > y + 0.008) * (p[..., 1] < y + 0.023)))
    h = y + 0.032
    stop = Ware([(0.0095, h - 0.001), (0.0088, h + 0.002), (0.0125, h + 0.0045), (0.0165, h + 0.011), (0.0178, h + 0.0195), (0.0165, h + 0.029), (0.0125, h + 0.0365), (0.0065, h + 0.041), (0.0, h + 0.042)])
    stop.coat(m, 20, glaze(stop, STOPPER, clay="fffdf4", seed=3, runs=0.3))
    if trim:
        trim(m, form)
    for a, w, k in ((-0.7, 0.0062, 0), (-0.48, 0.0026, 0.25)):
        lo, hi = glint[0] + k * (glint[1] - glint[0]), glint[1]
        form.stroke(m, [(a, form.at(y=h)) for h in (lo, (lo + hi) / 2, hi)], w, blend(tones[0], tones[1], 0.8), 4e-4, steps=3)
    return m


SMALL = [(0.0, 0.002), (0.0185, 0.002), (0.0205, 0.0), (0.0238, 0.0006), (0.0252, 0.0035), (0.0262, 0.0068), (0.0332, 0.0165), (0.0385, 0.0305), (0.0402, 0.047), (0.0385, 0.063), (0.0335, 0.0775), (0.0262, 0.0875), (0.0212, 0.0925), (0.0202, 0.096)]
ROUND = [(0.0, 0.002), (0.0215, 0.002), (0.0235, 0.0), (0.0272, 0.0006), (0.0288, 0.0035), (0.0302, 0.0065), (0.0435, 0.0185), (0.0545, 0.0385), (0.0598, 0.0625), (0.059, 0.083), (0.0525, 0.1045), (0.0415, 0.1205), (0.0305, 0.1298), (0.0225, 0.1345), (0.0202, 0.139)]


def starry(m, form):
    """Two gilt lines and a ring of small stars."""
    for y in (0.0935, 0.0545):
        hoop(m, form, form.at(y=y), 0.0022, GOLD[0], lift=5e-4, sway=0.0005, seed=2, n=40)
    for i in range(14):
        r = 0.0056 if i % 2 else 0.0032
        fan(m, form, i * tau / 14, form.at(y=0.074), [(r * k * sin(q), r * k * cos(q)) for q, k in zip(np.arange(8) * tau / 8, (1, 0.34) * 4)], "f7c766", 5.5e-4)


# Spoon


def teaspoon():
    """A brass teaspoon resting on its bowl and the end of its handle."""
    m = Soft(soft=58, ao=0.006, rough=0.34)
    base, lit, dark = "d9a040", "fff0b4", "8a5a20"
    part = Mesh()
    n = 26
    q = -np.arange(n) * tau / n
    # The bowl is egg-shaped, fuller towards the handle.
    outline = np.stack([0.1472 + np.where(np.cos(q) > 0, 0.0262, 0.0222) * np.cos(q), 0.0152 * np.sin(q) * (1 - 0.1 * np.cos(q))], axis=1)
    hub = np.array([0.1455, 0.0])
    rim = 0.0102 + 0.0016 * np.clip(-np.cos(q), 0, 1) ** 2
    under = ramp(0.5 - 0.5 * np.cos(q), [(0, dark), (1, blend(dark, base, 0.6))])
    # Light pools at the tip and shade gathers under the near lip.
    pool = ramp(0.5 + 0.5 * np.cos(q + 0.5), [(0, "a8722a"), (0.45, base), (0.8, "f0c266"), (1, lit)])
    rows, tones = [], []
    for k, drop, tone in (
        (0.0, 0.0102, under), (0.45, 0.0096, lay(under, base, 0.25)), (0.78, 0.0064, lay(under, base, 0.45)), (0.95, 0.0024, lay(under, base, 0.6)), (1.0, 0.0006, lay(under, lit, 0.6)),
        (0.985, -0.0004, np.broadcast_to(rgb(lit), (n, 3))),
        (0.93, 0.0004, pool * 1.1), (0.74, 0.0046, pool * 0.94), (0.42, 0.0082, pool), (0.0, 0.0092, np.broadcast_to(rgb("e4b255"), (n, 3))),
    ):
        p = hub + (outline - hub) * k
        rows.append(np.stack([p[:, 0], rim - drop if k else np.full(n, rim.mean() - drop), p[:, 1]], axis=1))
        tones.append(np.clip(tone, 0, 255))
    skin(part, rows, tones)
    # Handle: a slim neck, then a rounded fiddle end.
    u = np.array([0.0, 0.0012, 0.004, 0.0105, 0.021, 0.034, 0.05, 0.068, 0.088, 0.106, 0.119, 0.1275])
    w = np.array([0.0012, 0.0038, 0.0056, 0.0068, 0.0062, 0.0046, 0.0032, 0.0027, 0.0026, 0.0028, 0.0036, 0.0058])
    y = np.array([0.0026, 0.0026, 0.0027, 0.0031, 0.0044, 0.0068, 0.0098, 0.0124, 0.0138, 0.0136, 0.0124, 0.0112])
    t = np.interp(u, [0, 0.03, 0.09, 0.1275], [0.0012, 0.0014, 0.0016, 0.0012])
    a = np.arange(10) * tau / 10
    grid = np.stack([np.stack([np.full(10, u[i]), y[i] + t[i] * np.sin(a), -w[i] * np.cos(a)], axis=1) for i in range(len(u))])
    glow = 0.5 + 0.5 * np.sin(u * 95 + 0.8)
    paint = [lay(ramp(np.sin(a), [(-1, dark), (-0.2, blend(dark, base, 0.7)), (0.3, base), (1, blend(base, lit, 0.35 + 0.5 * g))]), lit, 0.45 * (np.abs(np.cos(a)) > 0.75) * (np.sin(a) > -0.1)) for g in glow]
    skin(part, grid, np.clip(paint, 0, 255))
    part.face(grid[0], base, -X)
    # A line chased around the end.
    W = V(0.0001, 0, 0.00028)
    for side in (-1, 1):
        for (x0, z0), (x1, z1) in pairwise([(0.036, 0.0), (0.03, 0.0019), (0.023, 0.0034), (0.016, 0.0043), (0.0095, 0.0042), (0.005, 0.0027), (0.0035, 0.0)]):
            ends = [V(x, np.interp(x, u, y) + np.interp(x, u, t) * (1 - (z / np.interp(x, u, w)) ** 2) ** 0.5 + 2.2e-4, side * z) for x, z in ((x0, z0), (x1, z1))]
            part.face([ends[0] - W, ends[1] - W, ends[1] + W, ends[0] + W], "a87430", Y, norm=Y)
    m.put(part, V(-0.0845, 0, -0.0142), rot(-9.2))
    low = min(f[0][:, 1].min() for f in m.faces)
    for f in m.faces:
        f[0][:, 1] -= low
    return m


# Flour sacks

LINEN, HEMP = ("e2c08a", "fbe6ba", "a97f4c"), ("8a5f42", "c9976a", "54342a")


def sack(outline, *, n, pleats, stripes, seam, lean=None, oval=0.0, tilt=0.0, seed=0):
    """A filled cloth sack. outline lists (radius, height) from the floor to the frill.

    pleats give the depth of the folds by height. Every other column folds in.
    stripes are (low, high, tone) bands woven into the cloth.
    """
    base, lit, dark = LINEN
    m = Soft(soft=64, ao=0.09, rough=0.92)
    top = max(y for _, y in outline)
    neck = pleats[0][np.argmax(pleats[1])]

    def shape(a, r, y):
        slump = mottle(np.stack([np.sin(a), y / top * 2, np.cos(a)], axis=-1), 1.7, seed) * smooth(0, 0.08 * top, y) * smooth(neck, 0.5 * neck, y)
        r = r * (1 + np.cos(n / 2 * a) * np.interp(y, *pleats) + 0.035 * slump + oval * np.cos(2 * (a - pi / 2)))
        return r, y + tilt * r * np.sin(a - 0.33) * smooth(0.4 * top, 0.9 * top, y)

    form = Ware(outline, shape, lean)
    brim = form.s[np.argmax([y for _, y in outline])]

    def weave(a, s, p, q):
        h, k = p[..., 1] / top, np.interp(p[..., 1], *pleats)
        c = ramp(h, [(0, dark), (0.13, blend(dark, base, 0.7)), (0.4, base), (0.75, blend(base, lit, 0.35)), (1, blend(base, lit, 0.7))])
        c = lay(c, dark, 3.5 * k * (np.cos(n / 2 * a) < 0))
        c = lay(c, lit, 2.5 * k * (np.cos(n / 2 * a) > 0) + 0.3 * smooth(0.2, 1, np.cos(a + 0.5)))
        c = lay(c, "6b4a2c", 0.85 * smooth(brim + 0.02 * (1 - brim), brim + 0.8 * (1 - brim), s))
        return c * (1 + 0.06 * mottle(p / top, 7, seed + 3))[..., None]

    layers = [weave]
    for lo, hi, tone in stripes:
        dyed = lambda a, s, p, q, tone=tone: lay(weave(a, s, p, q), tone, 0.86)
        layers += [form.line(y=lo, sway=0.006 * top, seed=seed), dyed, form.line(y=hi, sway=0.006 * top, seed=seed), weave]
    form.coat(m, n, *layers)
    # One side seam, sewn with thick thread. It bends only where the cloth does.
    y0, y1 = 0.07 * top, 0.8 * neck + 0.1 * top
    bends = sorted({y0, y1, *(y for _, y in outline if y0 < y < y1), *(y for lo, hi, _ in stripes for y in (lo, hi))})
    lay_on(m, form, [[seam - 0.006, seam + 0.006]], [[form.at(y=y)] for y in bends], blend(base, dark, 0.7), 0.0026 * top)
    for y in np.linspace(y0 + 0.02 * top, y1 - 0.02 * top, 11):
        form.stroke(m, [(seam - 0.045, form.at(y=y)), (seam + 0.045, form.at(y=y + 0.012 * top))], 0.0055 * top, lit, 0.0036 * top, steps=1, taper=0.75)
    return m, form


def bind(m, form, y, r, thick, turns, at, *, n=18, bow=0.0, reach=0.15):
    """Cord wound around a gathered neck and knotted in front."""
    base, lit, dark = HEMP
    a = np.arange(n) * tau / n
    ring = lambda h: form.point(a, form.at(y=h)).mean(axis=0)
    o, axis = ring(y), unit(ring(y + thick) - ring(y - thick))
    rows, tones = [], []
    for i in range(2 * turns + 1):
        edge = i in (0, 2 * turns)
        w = r + (thick * 0.95 if i % 2 else -0.6 * thick if edge else 0.1 * thick)
        rows.append(np.stack([w * np.sin(a), np.full(n, (i - turns) * thick * 0.92), w * np.cos(a)], axis=1))
        # Alternate plies show the twist of the cord.
        ply = (np.arange(n) + i // 2) % 2
        tones.append(np.where(ply[:, None], rgb(lit), rgb(base)) if i % 2 else np.broadcast_to(rgb(dark), (n, 3)))
    side = unit(np.cross(axis, Z))
    R = np.column_stack((side, axis, np.cross(side, axis)))
    m.faces += [(p @ R.T + o, c, uv, None, R @ k, s) for p, c, uv, _, k, s in skin(Mesh(), rows, tones).faces]
    w, u = R @ V(sin(at), 0, cos(at)), R @ V(cos(at), 0, -sin(at))
    knot = o + w * (r + 1.25 * thick)
    part = Mesh()
    part.lathe(V(0, 0, 0), [(0.0, -1.5 * thick, dark), (1.05 * thick, -0.95 * thick, base), (1.35 * thick, 0, lit), (1.05 * thick, 0.95 * thick, base), (0.0, 1.5 * thick, dark)], 7, base, axis=u, caps=False)
    m.put(part, knot)
    for k, length in ((-1, 1.0), (1, 0.78)):
        # The loose ends lie on the cloth and fray.
        path = [knot, *(form.point(at + k * b, form.at(y=y - reach * length * d), 1.1 * thick) for b, d in ((0.16, 0.38), (0.27, 0.72), (0.31, 1.0)))]
        tube(m, path, [0.5 * thick, 0.5 * thick, 0.5 * thick, 0.85 * thick], [base, lit, base, lit], 5, 2)
        if bow:
            loop = [(0, 0, 0), (0.45, 0.3, 0.3), (0.95, 0.38, 0.4), (1.2, 0.06, 0.36), (0.98, -0.28, 0.26), (0.48, -0.2, 0.18), (0, -0.02, 0.05)]
            tube(m, [knot + (u * k * x + axis * h + w * d) * bow for x, h, d in loop], [0.52 * thick], [base, lit, lit, base, dark], 6, 2)


def striped_sack():
    """A fat flour sack with two red stripes and a stencilled ear of wheat."""
    red = "c23a30"
    m, form = sack(
        [(0.0, 0.0), (0.3, 0.0), (0.378, 0.032), (0.438, 0.125), (0.4585, 0.25), (0.42, 0.575), (0.36, 0.69), (0.275, 0.795), (0.185, 0.88), (0.12, 0.94), (0.124, 0.985), (0.176, 1.07), (0.218, 1.17), (0.204, 1.166), (0.1, 1.03), (0.0, 1.0)],
        n=26, pleats=([0.0, 0.5, 0.75, 0.88, 0.95, 1.05, 1.18], [0, 0, 0.025, 0.075, 0.13, 0.11, 0.09]),
        stripes=((0.327, 0.373, red), (0.408, 0.454, red)), seam=4 * tau / 26, oval=0.022, seed=4,
    )
    bind(m, form, 0.958, 0.133, 0.0155, 3, 0.3)
    print_ear(m, form, 0.02, 0.535, 0.19, blend(red, LINEN[0], 0.42))
    return m


def print_ear(m, form, a, y, tall, tone):
    """A stencilled ear of wheat."""
    r = np.interp(form.at(y=y), form.s, form.p[:, 0])
    lift = 0.0032
    form.stroke(m, [(a, form.at(y=y - 0.02)), (a + 0.01, form.at(y=y + 0.7 * tall))], 0.007, tone, lift, steps=3, taper=0.6)
    for i in range(9):
        k = (-1, 1)[i % 2] if i < 8 else 0
        h = y + tall * (0.2 + 0.085 * i)
        form.stroke(m, [(a + k * 0.006 / r, form.at(y=h)), (a + k * 0.026 / r, form.at(y=h + 0.017)), (a + k * 0.03 / r, form.at(y=h + 0.043))], 0.019, tone, lift, steps=1, taper=0.15)


def tied_sack():
    """A tall sack slumped to one side, with two thin russet stripes and a bow of cord."""
    m, form = sack(
        [(0.0, 0.0), (0.18, 0.0), (0.236, 0.018), (0.274, 0.062), (0.2925, 0.125), (0.296, 0.17), (0.2935, 0.275), (0.281, 0.365), (0.258, 0.455), (0.222, 0.54), (0.173, 0.612), (0.12, 0.665), (0.08, 0.7), (0.065, 0.724), (0.068, 0.745), (0.09, 0.785), (0.118, 0.838), (0.11, 0.836), (0.05, 0.77), (0.0, 0.755)],
        n=36, pleats=([0.0, 0.36, 0.52, 0.64, 0.72, 0.78, 0.85], [0, 0, 0.02, 0.07, 0.16, 0.13, 0.1]),
        stripes=((0.196, 0.211, "a0453a"), (0.231, 0.246, "a0453a")), seam=6 * tau / 36,
        lean=lambda y: (np.interp(y, [0, 0.2, 0.45, 0.72, 0.86], [0.012, 0.0, -0.026, -0.074, -0.1]), np.interp(y, [0, 0.2, 0.45, 0.72, 0.86], [-0.004, 0.0, 0.01, 0.026, 0.034])),
        oval=0.045, tilt=0.17, seed=9,
    )
    bind(m, form, 0.724, 0.077, 0.0118, 3, 0.35, bow=0.088, reach=0.12)
    return m


# Eggshell


def shell_cap():
    """The cut top of a brown egg, resting on its round end with the broken edge up."""
    m = Soft(soft=58, ao=0.003, rough=0.55)
    n, rng = 42, Random(58)
    # A ragged break: small teeth on a slow wave, with one deeper bite.
    teeth = np.array([0.0005 * rng.uniform(-1, 1) * (1.3 if i % 2 else 0.6) + 0.0005 * sin(3 * i * tau / n + 1) - 0.0016 * np.exp(-(((i - 5) / 1.6) ** 2)) for i in range(n)])
    form = Ware(
        [(0.0, 0.0), (0.0042, 0.0004), (0.0081, 0.0018), (0.0114, 0.0042), (0.014, 0.0075), (0.0157, 0.0107), (0.0167, 0.0138), (0.016, 0.0141), (0.015, 0.0109), (0.0127, 0.0067), (0.0085, 0.0032), (0.0, 0.0013)],
        lambda a, r, y: (r, y + np.interp(a % tau, np.arange(n + 1) * tau / n, np.r_[teeth, teeth[0]]) * smooth(0.0066, 0.0135, y)),
    )

    def shell(a, s, p, q):
        c = ramp(p[..., 1] / 0.014, [(0, "c98a5a"), (0.35, "dfa672"), (0.8, "ecbd8e"), (1, "f4d2aa")])
        return c * (1 + 0.04 * mottle(p, 240, 2))[..., None]

    edge = form.at(y=0.0137)
    lining = lambda a, s, p, q: ramp(p[..., 1] / 0.014, [(0.08, "ead6b4"), (0.35, "f8ebd0"), (1, "fffaf0")])
    form.coat(m, n, shell, lambda a: 0 * a + edge, lining)
    for _ in range(44):
        form.spot(m, rng.uniform(0, tau), rng.uniform(0.1, 0.44), rng.uniform(0.00012, 0.0003), rng.choice(("b97f55", "c08a60")), 5e-5, 5)
    for a in (0.5, 2.9, 4.6):
        # Cracks running down from the break.
        form.stroke(m, [(a, edge), (a + 0.09, 0.93 * edge), (a + 0.02, 0.86 * edge), (a + 0.1, 0.78 * edge)], 0.00036, "b07a52", 6e-5, steps=2, taper=0.3)
    return m


MODELS = {
    "tw-pottery-jug": {None: pottery_jug},
    "tw-blue-water-jug": {None: water_jug},
    "tw-blue-banded-jug": {None: partial(banded_jug, BLUE, dots, 2)},
    "tw-clay-banded-jug": {None: partial(banded_jug, TERRACOTTA, zigzag, 5)},
    "tw-jade-banded-jug": {None: partial(banded_jug, JADE, ivy, 9)},
    "tw-wash-basin": {None: basin},
    "tw-enamel-wash-cup": {None: wash_cup},
    "tw-tin-camping-mug": {None: camping_mug},
    "tw-cream-teacup": {None: teacup},
    "tw-plain-china-saucer": {None: saucer},
    "tw-blue-rim-dinner-plate": {None: dinner_plate},
    "tw-blue-pie-platter": {None: platter},
    "tw-gold-rim-milk-dish": {None: milk_dish},
    "tw-red-kettle": {None: red_kettle},
    "tw-copper-kettle": {None: copper_kettle},
    "tw-ink-bottle": {None: ink_bottle},
    "tw-small-scent-bottle": {None: partial(scent_bottle, SMALL, SEA, 0.094, 0.066, (0.03, 0.058), lobes=8, seed=2)},
    "tw-round-scent-bottle": {None: partial(scent_bottle, ROUND, NIGHT, 0.136, 0.108, (0.022, 0.048), trim=starry, seed=5)},
    "tw-brass-teaspoon": {None: teaspoon},
    "tw-striped-flour-sack": {None: striped_sack},
    "tw-tied-sack": {None: tied_sack},
    "lb-shell-cap": {None: shell_cap},
}

"""Turned, swept and stitched forms with smooth shading and painted variation.

Lengths are in metres. Angles run from +Z towards +X. A profile lists
(radius, height) from the base up, and may turn back in for a hollow.
"""

from itertools import pairwise
from math import cos, pi, sin, tan, tau

import numpy as np
from mesh import Mesh, V, X, Y, Z, ao_factor, blend, rgb, rot, tint, unit
from softform import catmull, soften, tube


class Soft(Mesh):
    """Shades gentle bends smoothly. Edges sharper than `soft` degrees stay crisp.

    Faces that bring their own normals are paint lying on a surface. They
    receive contact shading but don't cast any.
    """

    def __init__(self, soft=48, **kw):
        kw.setdefault("ao", 0.05)
        kw.setdefault("rough", 0.8)
        super().__init__(**kw)
        self.soft = soft

    def shade(self):
        """Bake the contact shading into the colours, once."""
        solid = [f[3] is None for f in self.faces]
        soften(self, self.soft)
        if not self.ao:
            return self
        at = np.r_[0, np.cumsum([len(f[0]) for f in self.faces])]
        p, n = np.vstack([f[0] for f in self.faces]), np.vstack([f[3] for f in self.faces])
        tri = [(i, i + k, i + k + 1) for i, f, s in zip(at, self.faces, solid) if s for k in range(1, len(f[0]) - 1)]
        dim = ao_factor(p, n / np.linalg.norm(n, axis=1, keepdims=True), np.array(tri), self.ao)
        for i, f in zip(at, self.faces):
            f[1][:] = f[1] * dim[i : i + len(f[0])]
        self.ao = 0
        return self

    def glb(self, name, **kw):
        return self.shade() and super().glb(name, **kw)


def fillet(points, radius, steps=3):
    """Round the corners of a profile. radius is one value, or one per point."""
    p = [np.array(q, float) for q in points]
    out = [p[0]]
    for a, b, c, r in zip(p, p[1:], p[2:], np.broadcast_to(radius, len(p))[1:]):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        angle = np.arccos(np.clip(u @ v, -1, 1))
        if r <= 0 or angle > pi - 0.04:
            out.append(b)
            continue
        t = min(r / tan(angle / 2), lu * 0.48, lv * 0.48)
        for k in range(steps + 1):
            s = k / steps
            out.append((1 - s) ** 2 * (b + u * t) + 2 * s * (1 - s) * b + s * s * (b + v * t))
    return np.array([*out, p[-1]])


def curve(points, steps=3):
    """A smooth profile through every (radius, height)."""
    q = catmull([(r, y, 0) for r, y in points], steps)[:, :2]
    q[:, 0] = np.maximum(q[:, 0], 0)
    return q


def even(profile, n, bend=2.2):
    """Resample a dense profile to n points, closer together where it bends."""
    p = np.asarray(profile, float)
    d = np.diff(p, axis=0)
    length = np.linalg.norm(d, axis=1)
    d = d / np.maximum(length, 1e-12)[:, None]
    turn = np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))
    share = np.r_[0, turn / 2] + np.r_[turn / 2, 0]
    w = np.r_[0, np.cumsum(length / length.sum() + bend * share / max(share.sum(), 1e-9))]
    at = np.linspace(0, w[-1], n)
    return np.column_stack([np.interp(at, w, p[:, k]) for k in (0, 1)])


def mottle(p, scale, seed=0, octaves=2):
    """Smooth noise from about -1 to 1 at each point."""
    table = np.random.default_rng(seed).uniform(-1, 1, 4096)
    p = np.asarray(p, float)
    total, size = 0, 0
    for o in range(octaves):
        q = p * scale * 2**o + 211.7 + 17 * o
        i = np.floor(q).astype(np.int64)
        f = q - i
        f = f * f * (3 - 2 * f)
        part = 0
        for corner in np.ndindex(2, 2, 2):
            j = i + corner
            h = (j[..., 0] * 73856093) ^ (j[..., 1] * 19349663) ^ (j[..., 2] * 83492791)
            part = part + table[h & 4095] * np.prod(np.where(corner, f, 1 - f), axis=-1)
        total, size = total + part * 0.5**o, size + 0.5**o
    return total / size


def ramp(t, stops):
    """Colours along (position, tone) stops."""
    at = [s for s, _ in stops]
    c = np.array([rgb(q) for _, q in stops])
    return np.stack([np.interp(t, at, c[:, k]) for k in range(3)], axis=-1)


def lay(c, tone, amount):
    """Glaze one colour over others by an amount from 0 to 1."""
    a = np.clip(np.asarray(amount, float), 0, 1)[..., None]
    return c * (1 - a) + rgb(tone) * a


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def skin(m, rows, tones, *, wrap=True, both=False, back=0.8):
    """Join rows of points. tones holds a colour for every point, or one for all."""
    rows = np.asarray(rows, float)
    a, b = rows.shape[:2]
    tones = np.broadcast_to(rgb(tones) if isinstance(tones, str) else np.asarray(tones, float), rows.shape)
    for i in range(a - 1):
        for j in range(b if wrap else b - 1):
            k = (j + 1) % b
            q = [(i, j), (i, k), (i + 1, k), (i + 1, j)]
            if np.linalg.norm(rows[q[0]] - rows[q[2]]) > np.linalg.norm(rows[q[1]] - rows[q[3]]) * 1.02:
                q = q[1:] + q[:1]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                p = [rows[x] for x in t]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 2.4e-11:
                    continue
                m.face(p, [tones[x] for x in t])
                if both:
                    m.face(p[::-1], [tones[x] * back for x in t[::-1]])
    return m


class Turned:
    """A turned form. shape(angle, radius, height) may ripple or lean each ring."""

    def __init__(self, profile, shape=None):
        self.p = np.asarray(profile, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.s, self.shape = d / d[-1], shape

    def point(self, a, s, lift=0.0):
        a, s = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float))
        r, y = np.interp(s, self.s, self.p[:, 0]), np.interp(s, self.s, self.p[:, 1])
        if self.shape:
            r, y = self.shape(a, r, y)
        p = np.stack([r * np.sin(a), y, r * np.cos(a)], axis=-1)
        return p + self.normal(a, s) * np.asarray(lift)[..., None] if np.any(lift) else p

    def normal(self, a, s):
        a, s = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float))
        e = 2e-3
        du = self.point(a + e, s) - self.point(a - e, s)
        dv = self.point(a, np.clip(s + e, 0, 1)) - self.point(a, np.clip(s - e, 0, 1))
        n = np.cross(du, dv)
        size = np.linalg.norm(n, axis=-1, keepdims=True)
        pole = np.stack([np.zeros_like(s), np.where(s > 0.5, 1.0, -1.0), np.zeros_like(s)], axis=-1)
        return np.where(size > 1e-13, n / np.maximum(size, 1e-13), pole)

    def height(self, y, lo=0.0, hi=1.0):
        """Where the profile passes this height, between lo and hi."""
        t = np.linspace(lo, hi, 1200)
        return t[np.abs(np.interp(t, self.s, self.p[:, 1]) - y).argmin()]

    def draw(self, m, n, colour, lo=0.0, hi=1.0, turn=0.0):
        """Skin the form. colour(angle, s, points, normals) paints each vertex."""
        s = np.unique(np.r_[lo, self.s[(self.s > lo + 1e-6) & (self.s < hi - 1e-6)], hi])
        A, S = np.meshgrid(np.arange(n) * tau / n + turn, s)
        P = self.point(A, S)
        skin(m, P, np.clip(colour(A, S, P, self.normal(A, S)), 0, 255) if callable(colour) else colour)
        return self

    def stroke(self, m, path, width, tone, lift, *, steps=3, taper=0.0):
        """A brush mark through (angle, s) points, widest in the middle."""
        q = np.array([np.append(p, 0.0) for p in path], float)
        q = catmull(q, steps)[:, :2] if len(q) > 2 else np.linspace(q[0], q[1], steps + 1)[:, :2]
        p, n = self.point(q[:, 0], q[:, 1], lift), self.normal(q[:, 0], q[:, 1])
        along = np.gradient(p, axis=0)
        side = np.cross(n, along)
        side /= np.maximum(np.linalg.norm(side, axis=1), 1e-12)[:, None]
        t = np.linspace(0, 1, len(p))
        w = width / 2 * np.maximum(np.sin(pi * t) ** 0.7, taper)
        for i in range(len(p) - 1):
            ring = [p[i] - side[i] * w[i], p[i + 1] - side[i + 1] * w[i + 1], p[i + 1] + side[i + 1] * w[i + 1], p[i] + side[i] * w[i]]
            norm = [n[i], n[i + 1], n[i + 1], n[i]]
            for f in ((0, 1, 2), (0, 2, 3)):
                a, b, c = (ring[k] for k in f)
                if np.linalg.norm(np.cross(b - a, c - a)) > 2.4e-11:
                    m.face([a, b, c], tone, n[i], norm=[norm[k] for k in f])

    def spot(self, m, a, s, r, tone, lift, n=6, squash=1.0, turn=0.0):
        """A small painted dab, r metres across the surface."""
        p, w = self.point(a, s), self.normal(a, s)
        u = unit(np.cross(Y if abs(w[1]) < 0.95 else X, w))
        v = np.cross(w, u)
        ring = [p + w * lift + (u * cos(q) + v * sin(q) * squash) * r for q in np.arange(n) * tau / n + turn]
        m.face(ring, tone, w, norm=[w] * n)


def land(field, start, toward, lift=0.0):
    """Where a line from outside first meets a blended skin."""
    a, d = V(*start), unit(V(*toward) - V(*start))
    reach = np.linalg.norm(V(*toward) - a) * 1.4
    t = np.linspace(0, reach, 160)
    hit = np.flatnonzero(field(a + t[:, None] * d) < 0)
    if not len(hit):
        raise ValueError("The line misses the skin")
    lo, hi = t[max(hit[0] - 1, 0)], t[hit[0]]
    for _ in range(18):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if field((a + mid * d)[None])[0] < 0 else (mid, hi)
    return a + d * (hi - lift)


def leaf(m, root, tip, width, tone, *, up=Y, cup=0.22, arch=0.16, rows=5, lit=1.18, across=4):
    """A pointed leaf with a creased midrib and a pale vein. Drawn on both sides."""
    root, tip = V(*root), V(*tip)
    d = tip - root
    length = np.linalg.norm(d)
    d = d / length
    side = unit(np.cross(d, up if np.linalg.norm(np.cross(d, up)) > 0.15 else X))
    lift = np.cross(side, d)
    q = np.linspace(-1, 1, across + 1)
    grid, tones = [], []
    for t in np.linspace(0, 1, rows + 1):
        w = width / 2 * (sin(pi * t**0.72) ** 0.85 if 0 < t < 1 else 0) + width * 0.012
        mid = root + d * length * t + lift * length * arch * sin(pi * t)
        grid.append([mid + side * w * k + lift * w * cup * abs(k) * 1.6 for k in q])
        tones.append([tint(tone, (0.92 + 0.12 * t) * (1 + (lit - 1) * abs(k)) + 0.05 * (k > 0) + 0.16 * (k == 0)) for k in q])
    return skin(m, grid, tones, wrap=False, both=True, back=0.78)


def ribbon(m, path, across, widths, tone, *, cup=0.0, n=3, edge=1.12):
    """Cloth along a path. across points over its width at every point. Drawn on both sides."""
    path = np.asarray(path, float)
    across = np.broadcast_to(np.asarray(across, float), path.shape)
    widths = np.broadcast_to(widths, len(path))
    along = np.gradient(path, axis=0)
    grid, tones = [], []
    shades = tone if isinstance(tone, (list, tuple)) else [tone] * len(path)
    for p, a, d, w, c in zip(path, across, along, widths, shades):
        a = unit(a - unit(d) * (a @ unit(d)))
        out = np.cross(a, unit(d))
        q = np.linspace(-1, 1, n + 1)
        grid.append([p + a * w / 2 * k + out * cup * w * (1 - k * k) for k in q])
        tones.append([tint(c, edge if abs(k) > 0.9 else 1.0) for k in q])
    return skin(m, grid, tones, wrap=False, both=True, back=0.8)


def gem(m, at, axis, r, tone, metal="e0a53f", sides=8):
    """A cut stone in a rounded brass setting. The stone keeps its facets."""
    at, axis = V(*at), unit(axis)
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r * 1.28, -r * 0.2), (r * 1.34, r * 0.1), (r * 1.22, r * 0.3), (r * 1.02, r * 0.24)], 14, metal, axis=Z, caps=False)
    soften(part, 80)
    start = len(part.faces)
    rings = [[V(q * cos(a), q * sin(a), z) for a in np.arange(sides) * tau / sides + k] for q, z, k in ((r * 1.04, r * 0.2, 0), (r * 0.62, r * 0.62, pi / sides))]
    for i in range(sides):
        j = (i + 1) % sides
        for tri, s in (((rings[0][i], rings[0][j], rings[1][i]), 0.86 + 0.34 * (i % 3) / 2), ((rings[0][j], rings[1][j], rings[1][i]), 1.05 + 0.2 * (i % 2))):
            part.face(tri, tint(tone, s), Z, norm=unit(np.cross(tri[1] - tri[0], tri[2] - tri[0])))
    part.face(rings[1], tint(tone, 1.3), Z, norm=Z)
    assert len(part.faces) > start
    side = unit(np.cross(Y if abs(axis[1]) < 0.9 else X, axis))
    m.put(part, at, np.column_stack((side, np.cross(axis, side), axis)))
    return m


__all__ = ["Mesh", "Soft", "Turned", "V", "X", "Y", "Z", "blend", "catmull", "curve", "even", "fillet", "gem", "land", "lay", "leaf", "mottle", "pairwise", "ramp", "ribbon", "rgb", "rot", "skin", "smooth", "soften", "tint", "tube", "unit"]

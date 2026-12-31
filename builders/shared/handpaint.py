"""Paint a small texture onto simple rounded forms.

Lengths are in metres, +Y up, +Z to the front. Angles run from +Z towards +X.

A Piece collects surfaces, each with a paint: a hex colour, or a function that
receives a Dab (position, normal, distance to an edge) and returns colours.
glb() lays every surface out on one sheet, paints each texel where it sits on
the form, adds contact shading, then writes joints, clips and sockets. A socket
is an empty named node that marks where the next part goes.
"""

import json
import struct
from contextlib import contextmanager
from functools import lru_cache
from io import BytesIO
from math import cos, pi, sin, tau

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from mesh import V, X, Y, Z, rgb, rot, unit
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial.transform import Rotation
from softform import catmull

# metallic, roughness, then any other glTF material fields.
FINISHES = {
    "matt": (0.0, 0.86, {}),
    "satin": (0.0, 0.56, {}),
    "gloss": (0.0, 0.3, {}),
    "steel": (0.62, 0.36, {}),
    "brass": (0.55, 0.34, {}),
    "leaf": (0.0, 0.62, {"doubleSided": True}),
    "glass": (0.0, 0.08, {"alphaMode": "BLEND"}),
    "glow": (0.0, 0.9, {}),
    "haze": (0.0, 0.95, {"alphaMode": "BLEND"}),
}
ALPHA = {"glass": 0.3, "haze": 0.62}


# Colour


@lru_cache(None)
def _volume(seed):
    g = np.random.default_rng(1000 + seed).standard_normal((40, 40, 40)).astype("f")
    g = gaussian_filter(g, 1.15, mode="wrap")
    return g / g.std() * 0.42


def noise(p, freq, seed=0, octaves=2):
    """Smooth noise, mostly within -1 to 1. freq is lumps per metre, or one value per axis."""
    q = np.asarray(p, float) * freq * 4.4 + 3.7
    total = size = 0
    for o in range(octaves):
        total = total + map_coordinates(_volume(seed % 7), (q * 2**o + 9.1 * o + seed).T, order=1, mode="grid-wrap") * 0.5**o
        size += 0.5**o
    return total / size * 1.25


def lay(c, tone, amount):
    """Glaze a colour over others by an amount from 0 to 1."""
    a = np.clip(np.asarray(amount, float), 0, 1)
    return c + (rgb(tone) - c) * (a[..., None] if a.ndim else a)


def ramp(t, *stops):
    """Colours along (position, tone) stops."""
    at = [s for s, _ in stops]
    c = np.array([rgb(q) for _, q in stops])
    return np.stack([np.interp(t, at, c[:, k]) for k in range(3)], axis=-1)


def ease(a, b, x):
    """0 at a and 1 at b, with soft ends. a may be the larger."""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def shade(c, k):
    """Scale brightness by 1 + k."""
    k = np.asarray(k, float)
    return c * (1 + (k[..., None] if k.ndim else k))


class Dab:
    """The texels being painted. p and m are the point and normal in the part's own frame, w and n in the piece's."""

    def __init__(self, p, w, n, u, v, edge, M):
        self.p, self.w, self.n, self.u, self.v = p, w, n, u, v
        self.m = n @ M / np.cbrt(abs(np.linalg.det(M)))
        self.edge = np.full(len(p), 9.0) if edge is None else edge(p)

    @property
    def x(self):
        return self.p[:, 0]

    @property
    def y(self):
        return self.p[:, 1]

    @property
    def z(self):
        return self.p[:, 2]

    @property
    def r(self):
        return np.hypot(self.p[:, 0], self.p[:, 2])

    @property
    def a(self):
        return np.arctan2(self.p[:, 0], self.p[:, 2])

    def fill(self, c):
        return np.repeat(rgb(c)[None], len(self.p), 0).astype(float)


class Art:
    """A small painting, drawn in metres from its centre with +Y up, to lay over a surface.

    with an Art a: a.oval(0, 0, .1, .1, "ffffff"); then c = a.over(c, s.x, s.y).
    """

    def __init__(self, w, h, px=1400):
        from PIL import ImageDraw

        self.w, self.h, self.k = w, h, px
        self.im = Image.new("RGBA", (max(8, round(w * px)), max(8, round(h * px))), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def _at(self, points):
        return [((x + self.w / 2) * self.k, (self.h / 2 - y) * self.k) for x, y in points]

    @staticmethod
    def _ink(c):
        return (*[int(round(v)) for v in np.clip(rgb(c), 0, 255)], 255)

    def poly(self, points, c):
        self.d.polygon(self._at(points), fill=self._ink(c))
        return self

    def rect(self, x, y, w, h, c, r=0.0):
        (a, b), (e, f) = self._at([(x - w / 2, y + h / 2), (x + w / 2, y - h / 2)])
        self.d.rounded_rectangle((a, b, e, f), r * self.k, fill=self._ink(c))
        return self

    def oval(self, x, y, rx, ry, c):
        (a, b), (e, f) = self._at([(x - rx, y + ry), (x + rx, y - ry)])
        self.d.ellipse((a, b, e, f), fill=self._ink(c))
        return self

    def line(self, points, c, width):
        p, r = self._at(points), width * self.k / 2
        self.d.line(p, fill=self._ink(c), width=max(1, round(2 * r)), joint="curve")
        for x, y in p:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=self._ink(c))
        return self

    def text(self, words, x, y, height, c, *, bold=1.5, space=2.6, slant=0.0, align=0.5):
        """Hand-drawn capitals centred on x, y. align 0 starts at x and 1 ends there."""
        from smalltype import strokes

        k, pen, lines = height / 9, 0.0, []
        for ch in words.upper():
            if ch == " ":
                pen += 4.4
                continue
            segs = [[(u, 9 - v) for u, v in seg] for seg in strokes(ch)]
            lo, hi = min(u for q in segs for u, _ in q), max(u for q in segs for u, _ in q)
            lines += [[(pen + u - lo + slant * (v - 4.5), v) for u, v in q] for q in segs]
            pen += hi - lo + space
        width = pen - space
        for q in lines:
            self.line([(x + (u - width * align) * k, y + (v - 4.5) * k) for u, v in q], c, bold * k)
        return self

    def over(self, c, x, y, amount=1.0):
        a = np.asarray(self.im, float)
        # Weight by alpha so clear pixels never bleed their black into an edge.
        g = np.array([np.clip((self.h / 2 - y) * self.k - 0.5, 0, a.shape[0] - 1), np.clip((x + self.w / 2) * self.k - 0.5, 0, a.shape[1] - 1)])
        alpha = map_coordinates(a[..., 3], g, order=1) / 255
        ink = np.stack([map_coordinates(a[..., k] * a[..., 3] / 255, g, order=1) for k in range(3)], -1)
        inside = (np.abs(x) <= self.w / 2) & (np.abs(y) <= self.h / 2)
        ink = ink / np.maximum(alpha, 1e-3)[:, None]
        k = (alpha * inside * amount)[:, None]
        return c * (1 - k) + ink * k


def evaluate(paint, dab):
    if callable(paint):
        return np.clip(np.broadcast_to(paint(dab), (len(dab.p), 3)), 0, 255)
    return dab.fill(paint)


# Outlines, seen from above with +Z towards you, anticlockwise.


def rounded(w, d, r, seg=3):
    """A rectangle with round corners as (x, z) points."""
    r = min(r, w / 2 - 1e-5, d / 2 - 1e-5)
    out = []
    for sx, sz, a in ((1, 1, 0), (1, -1, pi / 2), (-1, -1, pi), (-1, 1, 1.5 * pi)):
        for k in range(seg + 1):
            t = a + pi / 2 * k / seg
            out.append((sx * (w / 2 - r) + r * sin(t), sz * (d / 2 - r) + r * cos(t)))
    return np.array(out)


def lobed(n, r, *waves, squash=1.0):
    """A wavy circle. Each wave is (count, depth, phase)."""
    a = np.arange(n) * tau / n
    k = 1 + sum(d * np.cos(c * a + f) for c, d, f in waves) if waves else np.ones(n)
    return np.column_stack((r * k * np.sin(a), r * k * np.cos(a) * squash))


def inset(outline, d):
    """Move an outline inwards along its mitres."""
    p = np.asarray(outline, float)
    e = np.roll(p, -1, 0) - p
    e /= np.maximum(np.linalg.norm(e, axis=1), 1e-12)[:, None]
    # Inward side of an edge that runs anticlockwise with +Z towards you.
    n = np.column_stack((e[:, 1], -e[:, 0]))
    m = n + np.roll(n, 1, 0)
    m /= np.maximum((m * m).sum(1), 0.5)[:, None] / 2
    return p + m * d


def _area(p):
    q = np.roll(p, -1, 0)
    return 0.5 * float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum())


def triangulate(p):
    """Clip ears from a simple outline. Convex outlines come back as a balanced strip."""
    n = len(p)
    turn = np.sign(_area(p))
    e0, e1 = np.roll(p, -1, 0) - p, np.roll(p, -2, 0) - np.roll(p, -1, 0)
    if ((e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0]) * turn > -1e-12).all():
        out, lo, hi = [], 0, n - 1
        while hi - lo > 1:
            out.append((lo, lo + 1, hi))
            lo += 1
            if hi - lo > 1:
                out.append((lo, hi - 1, hi))
                hi -= 1
        return out
    ids, out = list(range(n)), []

    def cross(a, b, c):
        return ((p[b] - p[a])[0] * (p[c] - p[a])[1] - (p[b] - p[a])[1] * (p[c] - p[a])[0]) * turn

    while len(ids) > 3:
        best = None
        for k in range(len(ids)):
            a, b, c = ids[k - 1], ids[k], ids[(k + 1) % len(ids)]
            if cross(a, b, c) <= 1e-14:
                continue
            if any(cross(a, b, q) > -1e-14 and cross(b, c, q) > -1e-14 and cross(c, a, q) > -1e-14 for q in ids if q not in (a, b, c)):
                continue
            size = np.linalg.norm(p[a] - p[c])
            if best is None or size < best[0]:
                best = size, k, (a, b, c)
        if best is None:
            raise ValueError("outline crosses itself")
        out.append(best[2])
        ids.pop(best[1])
    return [*out, tuple(ids)]


# Surfaces


class Patch:
    """A grid of points, or a flat outline when ring is set."""

    __slots__ = ("L", "W", "paint", "mat", "joint", "density", "crease", "edge", "boost", "ring", "frame", "chart", "tint", "flip", "tris", "planar", "M", "copy")

    def moved(self, M, T, joint, tint):
        q = Patch()
        for k in self.__slots__:
            setattr(q, k, getattr(self, k))
        q.W, q.M = self.W @ M.T + T, M @ self.M
        q.joint, q.tint = joint, self.tint if tint is None else rgb(tint) / 255 * self.tint
        q.flip = self.flip ^ (np.linalg.det(M) < 0)
        if self.frame:
            o, u, v = self.frame
            q.frame = M @ o + T, M @ u, M @ v
        return q


class Piece:
    """sheet is the texture size in pixels. ao is the reach of the contact shading."""

    def __init__(self, sheet=256, *, ao=0.06, mat="satin", crease=50, floor=False, strength=1.0, rough=None):
        self.sheet = (sheet, sheet) if np.isscalar(sheet) else sheet
        self.ao, self.mat, self.crease, self.floor, self.strength = ao, mat, crease, floor, strength
        self.rough = rough or {}
        self.patches, self.free = [], []
        self.joints = [("Fixed", V(0, 0, 0), None)]
        self.sockets, self.clips = [], []
        # size enlarges the finished piece, after painting. rest poses its joints.
        self.size, self.rest = 1.0, {}
        self.M, self.T, self.joint_now = np.eye(3), V(0, 0, 0), 0

    # Placement

    @contextmanager
    def at(self, pos=(0, 0, 0), R=None, scale=1.0):
        keep = self.M, self.T
        self.T = self.M @ V(*pos) + self.T
        self.M = self.M @ (np.eye(3) if R is None else R) * np.asarray(scale, float)
        yield self
        self.M, self.T = keep

    @contextmanager
    def resting(self, y=0.0):
        """Lower or raise everything added inside so that it just touches height y."""
        a, b = len(self.patches), len(self.free)
        yield self
        lo = min([q.W[..., 1].min() for q in self.patches[a:]] + [f[0][:, 1].min() for f in self.free[b:]])
        d = V(0, self.T[1] + y - lo, 0)
        for q in self.patches[a:]:
            q.W = q.W + d
            if q.frame:
                q.frame = q.frame[0] + d, *q.frame[1:]
        self.free[b:] = [(f[0] + d, *f[1:]) for f in self.free[b:]]

    @contextmanager
    def joint(self, name, pivot=(0, 0, 0), parent=None):
        """Everything added inside turns about the pivot."""
        keep = self.joint_now
        base = self.index(parent) if parent else keep or None
        self.joints.append((name, self.M @ V(*pivot) + self.T, base))
        self.joint_now = len(self.joints) - 1
        yield self
        self.joint_now = keep

    def index(self, name):
        return next(i for i, j in enumerate(self.joints) if j[0] == name)

    def socket(self, name, pos, turn=0):
        self.sockets.append((name, self.M @ V(*pos) + self.T, turn, self.joint_now))

    def clip(self, name, tracks):
        """tracks: {joint: {"rotation": [(t, yaw, pitch, roll)], "translation": [(t, dx, dy, dz)], "scale": [...]}}"""
        self.clips.append((name, tracks))

    def pose(self, name, t=0.0):
        """Stand the piece in one moment of a clip instead of its neutral pose."""
        tracks = next(c[1] for c in self.clips if c[0] == name)
        self.rest = {j: {path: [np.interp(t, [k[0] for k in keys], [k[i] for k in keys]) for i in (1, 2, 3)] for path, keys in paths.items()} for j, paths in tracks.items()}

    def part(self):
        """A set of surfaces to place several times. Every copy shares the same paint."""
        return Piece(self.sheet, mat=self.mat, crease=self.crease)

    def place(self, part, at=(0, 0, 0), R=None, scale=1.0, tint=None):
        copy = object()
        with self.at(at, R, scale):
            for q in part.patches:
                self.patches.append(q.moved(self.M, self.T, self.joint_now, tint))
                self.patches[-1].copy = copy
            for p, f, n, c, mat, _ in part.free:
                N = np.linalg.inv(self.M)
                self.free.append((p @ self.M.T + self.T, f if np.linalg.det(self.M) > 0 else f[:, ::-1], n @ N, c, mat, self.joint_now))
        return self

    def _add(self, L, paint, mat, density, crease, edge, boost, flip, ring=None, frame=None, planar=False):
        q = Patch()
        q.planar, q.copy = planar, None
        q.L, q.W, q.M = L, L @ self.M.T + self.T, self.M
        q.paint, q.mat, q.joint = paint, mat or self.mat, self.joint_now
        q.density, q.crease, q.edge = density, crease or self.crease, edge
        q.boost = np.ones((L.shape[0] - 1, L.shape[1] - 1)) if boost is None and ring is None else boost
        q.flip = flip ^ (np.linalg.det(self.M) < 0)
        q.ring, q.tint, q.tris = ring, np.ones(3), None
        q.chart = q
        if frame:
            o, u, v = frame
            q.frame = self.M @ o + self.T, self.M @ u, self.M @ v
        else:
            q.frame = None
        self.patches.append(q)
        return q

    # Surfaces

    def grid(self, points, paint, *, mat=None, density=1.0, crease=None, edge=None, boost=None, flip=False, planar=False):
        """Rows of points. Rows rise and columns run anticlockwise seen from outside.

        planar lays the paint out as seen from above, for domes, discs and bowls.
        """
        return self._add(np.asarray(points, float), paint, mat, density, crease, edge, boost, flip, planar=planar)

    def flat(self, outline, y, paint, *, down=False, mat=None, density=1.0, edge=None):
        """A level outline of (x, z) points at height y."""
        p = np.asarray(outline, float)
        p = p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > 1e-6]
        # Anticlockwise from above is clockwise in (x, z).
        if _area(p) > 0:
            p = p[::-1]
        L = np.column_stack((p[:, 0], np.full(len(p), y), p[:, 1]))[None]
        lo, hi = p.min(0), p.max(0)
        frame = V(lo[0], y, lo[1]), X * (hi[0] - lo[0]), Z * (hi[1] - lo[1])
        return self._add(L, paint, mat, density, None, edge, None, down, ring=(p - lo) / np.maximum(hi - lo, 1e-9), frame=frame)

    def prism(self, outline, profile, paint, *, top=True, bottom=True, cap=None, **kw):
        """Extrude an outline through (inset, y) rows, then close it with level faces.

        A row may give its own outline in place of the inset, with as many points.
        """
        o = np.asarray(outline, float)
        turned = _area(o) > 0
        o = o[::-1] if turned else o
        rows = [(np.asarray(d, float)[::-1] if turned else np.asarray(d, float)) if np.ndim(d) else inset(o, d) if d else o for d, _ in profile]
        P = np.array([np.column_stack((q[:, 0], np.full(len(q), y), q[:, 1])) for q, (_, y) in zip(rows, profile)])
        P = np.concatenate((P, P[:, :1]), 1)
        size = np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=1)
        rise = np.abs(np.diff([y for _, y in profile]))
        boost = np.where((size > size.max() * 0.3)[None] & (rise > rise.max() * 0.5)[:, None], 40.0, 1.0)
        kw.setdefault("edge", _rims(o, profile[0][1], profile[-1][1]))
        self.grid(P, paint, boost=boost, **kw)
        kw.pop("crease", None)
        if top:
            self.flat(rows[-1], profile[-1][1], cap or paint, **kw)
        if bottom:
            self.flat(rows[0], profile[0][1], paint, down=True, **{**kw, "density": kw.get("density", 1) * 0.4})
        return self

    def slab(self, at, size, paint, *, r=0.03, b=0.006, seg=3, soft=1, R=None, **kw):
        """A block standing on `at` with round corners and eased edges. size is (w, h, d)."""
        w, h, d = size
        # The edge can't be rounder than the corner it turns.
        r = min(r, w * 0.49, d * 0.49)
        b = min(b, h * 0.49, r * 0.95)
        q = np.linspace(0, pi / 2, soft + 1)
        up = [(b * (1 - sin(t)), b * (1 - cos(t))) for t in q]
        rows = [*up, *[(i, h - y) for i, y in up[::-1]]]
        if not kw.get("bottom", True):
            rows = [(0, 0), *rows[soft + 1 :]]
        rows = [(rounded(w - 2 * i, d - 2 * i, max(r - i, 2e-4), seg), y) for i, y in rows]
        with self.at(at, R):
            self.prism(rounded(w, d, r, seg), rows, paint, **kw)
        return self

    def box(self, at, size, paint, b=0.006, *, R=None, bottom=True, top=True, **kw):
        """A block standing on `at` with every edge eased by b."""
        w, h, d = size
        b = min(b, w * 0.45, h * 0.45, d * 0.45)
        half = V(w, h, d) / 2

        def edge(p):
            return np.sort(half - np.abs(p - V(0, h / 2, 0)), axis=1)[:, 1]

        # Each corner closes to one point, so a block costs 44 triangles.
        inner = np.repeat([(x, z) for x, z in ((w, d), (w, -d), (-w, -d), (-w, d))], 2, 0) / 2
        inner = inner - np.sign(inner) * b
        rows = [(inner, 0), (0, b), (0, h - b), (inner, h)] if bottom else [(0, 0), (0, h - b), (inner, h)]
        kw.setdefault("edge", edge)
        with self.at(at, R):
            self.prism(rounded(w, d, b, 1), rows, paint, top=top, bottom=bottom, **kw)
        return self

    def beam(self, a, b, w, d, paint, ease_by=0.005, *, ref=None, **kw):
        """A squared timber from a to b. d is its depth along ref."""
        a, b = V(*a), V(*b)
        up = unit(b - a)
        ref = (Z if abs(up[2]) < 0.9 else X) if ref is None else V(*ref)
        right = unit(np.cross(up, ref))
        R = np.column_stack((right, up, np.cross(right, up)))
        return self.box(a, (w, np.linalg.norm(b - a), d), paint, ease_by, R=R, **kw)

    def lathe(self, profile, n, paint, *, at=(0, 0, 0), R=None, shape=None, arc=None, **kw):
        """Turn (radius, y) pairs from the bottom up. shape(angle, r, y) returns r, y or x, y, z."""
        p = np.asarray(profile, float)
        a = np.linspace(0, tau, n + 1) if arc is None else np.linspace(*arc, n + 1)
        A, rr = np.meshgrid(a, p[:, 0])
        yy = np.repeat(p[:, 1:2], len(a), 1)
        got = shape(A, rr, yy) if shape else (rr, yy)
        P = np.stack(got if len(got) == 3 else (got[0] * np.sin(A), got[1], got[0] * np.cos(A)), -1)
        if arc is None:
            P[:, -1] = P[:, 0]
        # Near-level rows that reach the axis are painted as a disc.
        level = np.abs(np.diff(p[:, 1])) <= np.abs(np.diff(p[:, 0])) * 1.15
        lo = hi = 0
        if arc is None and p[0, 0] < 1e-9:
            lo = len(level) if level.all() else int(np.argmin(level))
        if arc is None and p[-1, 0] < 1e-9 and lo < len(level):
            hi = int(np.argmin(level[::-1]))
        with self.at(at, R):
            for a0, a1, disc in ((0, lo, True), (lo, len(level) - hi, False), (len(level) - hi, len(level), True)):
                if a1 > a0:
                    self.grid(P[a0 : a1 + 1], paint, planar=disc, **kw)
        return self

    def tube(self, path, r, paint, n=8, *, steps=3, ends=(True, True), squash=1.0, ref=None, closed=False, smooth=True, **kw):
        """A round bar through the points. r is one radius, or several spread along it."""
        p = np.array([V(*q) for q in path])
        if smooth and len(p) > 2 and not closed:
            p = catmull(p, steps)
        r = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)) if np.size(r) != len(p) else np.asarray(r, float)
        if closed:
            p, r = np.vstack((p, p[:1])), np.r_[r, r[0]]
        d = np.diff(p, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        t = np.array([unit(a + b) for a, b in zip(np.vstack((d[-1:] if closed else d[:1], d)), np.vstack((d, d[:1] if closed else d[-1:])))])
        for k, e in ((0, ends[0]), (-1, ends[1])):
            if e and not closed:
                s = -1 if k == 0 else 1
                add = [p[k] + t[k] * s * r[k] * f for f in (0.55, 0.9, 1.0)]
                rad = [r[k] * f for f in (0.835, 0.436, 0.0)]
                if k == 0:
                    p, r, t = np.vstack((add[::-1], p)), np.r_[rad[::-1], r], np.vstack((t[:1],) * 3 + (t,))
                else:
                    p, r, t = np.vstack((p, add)), np.r_[r, rad], np.vstack((t,) + (t[-1:],) * 3)
        side = unit(np.cross(Y if abs(t[0][1]) < 0.9 else Z, t[0])) if ref is None else unit(V(*ref) - t[0] * (V(*ref) @ t[0]))
        a = np.linspace(0, tau, n + 1)
        rows = []
        for q, rad, f in zip(p, r, t):
            side = unit(side - f * (side @ f))
            w = np.cross(f, side)
            rows.append(q + rad * (np.outer(np.cos(a), side) + np.outer(np.sin(a) * squash, w)))
        P = np.array(rows)
        P[:, -1] = P[:, 0]
        self.grid(P, paint, **kw)
        return p

    def pillow(self, at, size, paint, *, n=24, rows=10, square=0.5, puff=0.7, R=None, **kw):
        """A soft rounded block standing on `at`. square and puff run from 1, a ball, to 0, a box."""
        w, h, d = np.asarray(size, float) / 2
        t = np.linspace(-pi / 2, pi / 2, rows + 1)
        power = lambda v, e: np.sign(v) * np.abs(v) ** e  # noqa: E731

        def shape(a, r, y):
            return r * w * power(np.sin(a), square), y, r * d * power(np.cos(a), square)

        profile = np.column_stack((np.abs(np.cos(t)) ** puff, h + h * power(np.sin(t), puff)))
        profile[[0, -1], 0] = 0
        return self.lathe(profile, n, paint, at=at, R=R, shape=shape, **kw)

    def cavity(self, at, size, paint, **kw):
        """The five inner faces of a box standing on `at`, open towards +Z."""
        w, h, d = size
        x, z = w / 2, d / 2
        with self.at(at):
            back = [(-x, z), (-x, -z), (x, -z), (x, z)]
            self.grid(np.array([[(a, y, b) for a, b in back] for y in (0, h)]), paint, crease=20, **kw)
            self.flat([(-x, z), (x, z), (x, -z), (-x, -z)], 0, paint, **kw)
            self.flat([(-x, z), (x, z), (x, -z), (-x, -z)], h, paint, down=True, **kw)
        return self

    def loft(self, rings, paint, *, close=(True, True), **kw):
        """Skin closed rings of points. Each ring runs anticlockwise seen along the next."""
        P = [np.asarray(q, float) for q in rings]
        if close[0]:
            P.insert(0, np.repeat(P[0].mean(0)[None], len(P[0]), 0))
        if close[1]:
            P.append(np.repeat(P[-1].mean(0)[None], len(P[-1]), 0))
        P = np.array(P)
        self.grid(np.concatenate((P, P[:, :1]), 1), paint, **kw)
        return self

    def sheet_of(self, points, paint, thick=0.0, *, under=None, rim=None, **kw):
        """A curved sheet with +normal upwards. thick gives it an underside and a rim."""
        P = np.asarray(points, float)
        n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        n /= np.maximum(np.linalg.norm(n, axis=2), 1e-15)[..., None]
        if n[..., 1].sum() < 0:
            n, P = -n[:, ::-1], P[:, ::-1]
        if not thick:
            self.grid(P, paint, mat=kw.pop("mat", "leaf"), flip=True, **kw)
            return self
        a, b = P + n * thick / 2, P - n * thick / 2
        self.grid(a, paint, flip=True, **kw)
        self.grid(b, under or paint, **{**kw, "density": kw.get("density", 1) * 0.6})
        loop = lambda q: np.vstack((q[0], q[1:, -1], q[-1, -2::-1], q[-2::-1, 0]))  # noqa: E731
        self.grid(np.array([loop(b), loop(a)]), rim or paint, flip=True, **kw)
        return self

    def blend(self, parts, cell, colour, soft=0.012, mat=None):
        """Melt balls and limbs from softform into one skin, coloured at each vertex."""
        from softform import blob

        class Catch:
            tris = []

            def face(self, p, c, _side, norm=None):
                self.tris.append((p, c, norm))

        catch = Catch()
        catch.tris = []
        got = blob(catch, parts, cell, colour, soft)
        p, c, n = (np.array([t[k] for t in catch.tris]).reshape(-1, 3) for k in range(3))
        key, first, inv = np.unique(np.round(np.hstack((p, n)), 5), axis=0, return_index=True, return_inverse=True)
        f = inv.reshape(-1, 3)
        g = np.cross(p[first][f[:, 1]] - p[first][f[:, 0]], p[first][f[:, 2]] - p[first][f[:, 0]])
        wrong = (g * n[first][f[:, 0]]).sum(1) < 0
        f[wrong] = f[wrong][:, ::-1]
        N = np.linalg.inv(self.M)
        self.free.append((p[first] @ self.M.T + self.T, f, n[first] @ N, c[first], mat or self.mat, self.joint_now))
        return got

    # Export

    def _corners(self):
        """Smooth normals for the four corners of every cell, plus flat outlines."""
        pos, face, weight, joint, limit, where = [], [], [], [], [], []
        for _k, q in enumerate(self.patches):
            s = -1.0 if q.flip else 1.0
            if q.ring is None:
                a, b, c, d = q.W[:-1, :-1], q.W[:-1, 1:], q.W[1:, 1:], q.W[1:, :-1]
                area = np.cross(c - a, d - b) * 0.5 * s
                size = np.linalg.norm(area, axis=2, keepdims=True)
                n = area / np.maximum(size, 1e-18)
                m = np.stack((a, b, c, d), 2).reshape(-1, 3)
                w = np.repeat((area * q.boost[..., None])[:, :, None], 4, 2).reshape(-1, 3)
                n = np.repeat(n[:, :, None], 4, 2).reshape(-1, 3)
            else:
                m = q.W[0]
                o, u, v = q.frame
                n = np.repeat(unit(np.cross(v, u) * s)[None], len(m), 0)
                w = n * np.linalg.norm(np.cross(u, v)) * 60
            pos.append(m)
            face.append(n)
            weight.append(w)
            joint.append(np.full(len(m), q.joint))
            limit.append(np.full(len(m), np.cos(np.radians(q.crease))))
            where.append(len(m))
        pos, face, weight = map(np.vstack, (pos, face, weight))
        joint, limit = np.concatenate(joint), np.concatenate(limit)
        key = np.column_stack((np.round(pos * 2e5).astype(np.int64), joint))
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        order, counts = np.argsort(inv, kind="stable"), np.bincount(inv)
        start = np.r_[0, np.cumsum(counts)[:-1]]
        reps = counts[inv]
        i = np.repeat(np.arange(len(inv)), reps)
        j = order[start[inv[i]] + np.arange(len(i)) - np.repeat(np.cumsum(reps) - reps, reps)]
        ok = (face[i] * face[j]).sum(1) > limit[i]
        total = np.column_stack([np.bincount(i[ok], weight[j[ok], k], len(inv)) for k in range(3)])
        size = np.linalg.norm(total, axis=1, keepdims=True)
        n = np.where(size > 1e-16, total / np.maximum(size, 1e-16), face)
        return np.split(n, np.cumsum(where)[:-1])

    def _layout(self):
        """Give each distinct chart a rectangle, as large as the sheet allows."""
        charts = list({id(q.chart): q for q in self.patches}.values())
        size = {}
        for q in charts:
            if q.planar:
                w = np.ptp(q.L.reshape(-1, 3), axis=0) * np.cbrt(abs(np.linalg.det(q.M)))
                U, G = np.array([0, w[0] + 1e-6]), np.array([0, w[2] + 1e-6])
            elif q.ring is None:
                du = np.linalg.norm(np.diff(q.W, axis=1), axis=2)
                dv = np.linalg.norm(np.diff(q.W, axis=0), axis=2)
                U, G = np.r_[0, np.cumsum(du.max(0) + 1e-9)], np.r_[0, np.cumsum(dv.mean(1) + 1e-9)]
            else:
                U, G = np.array([0, np.linalg.norm(q.frame[1])]), np.array([0, np.linalg.norm(q.frame[2])])
            size[id(q.chart)] = U, G, q.density
        W, H = self.sheet
        pad = 2

        def pack(scale):
            boxes = []
            for key, (U, G, k) in size.items():
                w, h = max(2, round(U[-1] * k * scale)), max(2, round(G[-1] * k * scale))
                flip = w > h
                boxes.append((key, *((h, w) if flip else (w, h)), flip))
            boxes.sort(key=lambda b: (-b[2], -b[1]))
            # A skyline: for each column strip, the lowest free height.
            sky, out = [(0, 0, W)], {}
            for key, w, h, flip in boxes:
                best = None
                w2, h2 = w + 2 * pad, h + 2 * pad
                for i, (x, _, _) in enumerate(sky):
                    if x + w2 > W:
                        break
                    y, left, j = 0, w2, i
                    while left > 0:
                        y = max(y, sky[j][1])
                        left -= sky[j][2]
                        j += 1
                    if y + h2 <= H and (best is None or (y, x) < best[:2]):
                        best = y, x
                if best is None:
                    return None
                y, x = best
                out[key] = x + pad, y + pad, w, h, flip
                fresh = []
                for sx, sy, sw in sky:
                    a, b = max(sx, x), min(sx + sw, x + w2)
                    if a >= b:
                        fresh.append((sx, sy, sw))
                        continue
                    if sx < a:
                        fresh.append((sx, sy, a - sx))
                    if sx + sw > b:
                        fresh.append((b, sy, sx + sw - b))
                fresh.append((x, y + h2, w2))
                fresh.sort()
                sky = [fresh[0]]
                for q in fresh[1:]:
                    if q[1] == sky[-1][1]:
                        sky[-1] = (sky[-1][0], q[1], sky[-1][2] + q[2])
                    else:
                        sky.append(q)
            return out

        area = sum(U[-1] * G[-1] * k * k for U, G, k in size.values())
        hi = (W * H / max(area, 1e-12)) ** 0.5
        lo = hi * 0.05
        best = pack(lo)
        if best is None:
            raise ValueError("too many small surfaces for this sheet")
        for _ in range(9):
            mid = (lo + hi) / 2
            got = pack(mid)
            if got:
                lo, best = mid, got
            else:
                hi = mid
        self.texels = lo
        return charts, size, best

    @staticmethod
    def _split(q):
        """True where a cell is cut from its first corner to the opposite one."""
        W = q.W
        a, b, c, d = W[:-1, :-1], W[:-1, 1:], W[1:, 1:], W[1:, :-1]
        return np.linalg.norm(a - c, axis=2) <= np.linalg.norm(b - d, axis=2) * 1.001

    @staticmethod
    def _plan(q):
        """Each point of a planar grid on its chart, from 0 to 1."""
        g = q.L[..., [0, 2]]
        lo, hi = g.reshape(-1, 2).min(0), g.reshape(-1, 2).max(0)
        return (g - lo) / np.maximum(hi - lo, 1e-9)

    def _raster(self, q, n, w, h):
        """Fill a planar chart one triangle at a time. Returns the covered texels too."""
        cell = lambda g: np.stack((g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]), 2).reshape(-1, 4, g.shape[-1])  # noqa: E731
        uv, L, W, N = cell(self._plan(q) * (w, h)), cell(q.L), cell(q.W), n.reshape(-1, 4, 3)
        out = [np.zeros((h, w, 3)) for _ in range(3)]
        done = np.zeros((h, w), bool)
        cut = self._split(q).ravel()
        for i in range(len(uv)):
            for t in ((0, 1, 2), (0, 2, 3)) if cut[i] else ((0, 1, 3), (1, 2, 3)):
                a, b, c = uv[i][list(t)]
                k = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if abs(k) < 1e-9:
                    continue
                x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c) - 0.5).astype(int), 0)
                x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c) + 0.5).astype(int), (w, h))
                gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                e1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / k
                e2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / k
                e0 = 1 - e1 - e2
                hit = (e0 > -1e-6) & (e1 > -1e-6) & (e2 > -1e-6)
                if not hit.any():
                    continue
                e = np.stack((e0[hit], e1[hit], e2[hit]), 1)
                ys, xs = np.nonzero(hit)
                ys, xs = ys + y0, xs + x0
                for o, g in zip(out, (L, W, N)):
                    o[ys, xs] = e @ g[i][list(t)]
                done[ys, xs] = True
        k = done.ravel()
        L, W, N = (o.reshape(-1, 3)[k] for o in out)
        yy, xx = np.nonzero(done)
        return (L, W, N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None], (xx + 0.5) / w, (yy + 0.5) / h), done

    def _sample(self, q, n, U, G, w, h):
        """Local and world points and normals at the centre of every texel."""
        a = (np.arange(w) + 0.5) / w
        b = (np.arange(h) + 0.5) / h
        if q.ring is not None:
            A, B = (g.ravel() for g in np.meshgrid(a, b))
            o, u, v = q.frame
            lo, hi = q.L[0].min(0), q.L[0].max(0)
            L = np.column_stack((lo[0] + A * (hi - lo)[0], np.full(len(A), lo[1]), lo[2] + B * (hi - lo)[2]))
            return L, o + np.outer(A, u) + np.outer(B, v), np.repeat(n[:1], len(A), 0), A, B
        s, t = a * U[-1], b * G[-1]
        c = np.clip(np.searchsorted(U, s, "right") - 1, 0, len(U) - 2)
        r = np.clip(np.searchsorted(G, t, "right") - 1, 0, len(G) - 2)
        fs, ft = (s - U[c]) / (U[c + 1] - U[c]), (t - G[r]) / (G[r + 1] - G[r])
        C, R = np.meshgrid(c, r)
        FS, FT = np.meshgrid(fs, ft)
        C, R, FS, FT = C.ravel(), R.ravel(), FS.ravel(), FT.ravel()
        # Weights of the corners a, b, c, d inside whichever triangle covers the texel.
        k = np.where(
            self._split(q)[R, C],
            np.where(FS >= FT, (1 - FS, FS - FT, FT, 0 * FS), (1 - FT, 0 * FS, FS, FT - FS)),
            np.where(FS + FT <= 1, (1 - FS - FT, FS, 0 * FS, FT), (0 * FS, 1 - FT, FS + FT - 1, 1 - FS)),
        )[..., None]

        def mix(g):
            return g[R, C] * k[0] + g[R, C + 1] * k[1] + g[R + 1, C + 1] * k[2] + g[R + 1, C] * k[3]

        N = n.reshape(q.L.shape[0] - 1, q.L.shape[1] - 1, 4, 3)[R, C]
        N = sum(N[:, i] * k[i] for i in range(4))
        A, B = np.meshgrid(a, b)
        return mix(q.L), mix(q.W), N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None], A.ravel(), B.ravel()

    def _occluder(self, joint, copy=None):
        """Everything in the joint, or one copy of a repeated part on its own."""
        tris = []
        for q in self.patches:
            if q.joint != joint or q.mat in ("glass", "haze", "glow") or (copy and q.copy is not copy):
                continue
            if q.ring is None:
                a, b, c, d = (g.reshape(-1, 3) for g in (q.W[:-1, :-1], q.W[:-1, 1:], q.W[1:, 1:], q.W[1:, :-1]))
                # Cut each cell as the finished mesh does, or some texels end up below the surface.
                k = self._split(q).ravel()[:, None, None]
                tris += [np.where(k, np.stack((a, b, c), 1), np.stack((a, b, d), 1)), np.where(k, np.stack((a, c, d), 1), np.stack((b, c, d), 1))]
            else:
                tris.append(q.W[0][np.array(self._tris(q))])
        for p, f, _, _, _, j in self.free if copy is None else ():
            if j == joint:
                tris.append(p[f])
        if self.floor and tris and copy is None:
            s = 6.0
            tris.append(np.array([[(-s, -1e-3, -s), (-s, -1e-3, s), (s, -1e-3, s)], [(-s, -1e-3, -s), (s, -1e-3, s), (s, -1e-3, -s)]]))
        if not tris:
            return None
        scene = EmbreeScene()
        # The scene does not hold on to its mesh, so return both.
        return scene, TriangleMesh(scene, np.ascontiguousarray(np.vstack(tris), dtype="f"))

    @staticmethod
    def _tris(q):
        if q.chart.tris is None:
            q.chart.tris = triangulate(q.L[0][:, [0, 2]])
        return q.chart.tris

    def _shadow(self, scene, p, n, samples=28):
        """Contact shading as three channel factors. Short range, cosine weighted."""
        n = np.asarray(n, float)
        v = np.cross(n, np.where(np.abs(n[:, :1]) < 0.9, X, Z))
        v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
        u = np.cross(v, n)
        occ = np.zeros(len(n))
        start = np.ascontiguousarray(p + n * self.ao * 0.012, dtype="f")
        for i in range(samples):
            q, a = (i + 0.5) / samples, i * 2.39996323
            ray = (u * cos(a) + v * sin(a)) * q**0.5 + n * (1 - q) ** 0.5
            dist = scene.run(start, np.ascontiguousarray(ray, dtype="f"), query="DISTANCE")
            occ += np.maximum(0, 1 - np.minimum(dist, self.ao) / self.ao) ** 1.5
        return 1 - np.minimum(occ / samples, 0.9)[:, None] * np.array([0.5, 0.56, 0.54]) * self.strength

    def bake(self, corners):
        charts, size, place = self._layout()
        first, uses = {}, {}
        for k, q in enumerate(self.patches):
            first.setdefault(id(q.chart), k)
            uses[id(q.chart)] = uses.get(id(q.chart), 0) + 1
        W, H = self.sheet
        image, used = np.zeros((H, W, 3)), np.zeros((H, W), bool)
        scenes = {}
        ss = 2
        for q in charts:
            key = id(q.chart)
            q = self.patches[first[key]]
            n = corners[first[key]]
            U, G, _ = size[key]
            x, y, w, h, flip = place[key]
            cw, ch = (h, w) if flip else (w, h)
            inside = np.ones((ch, cw), bool)
            if q.planar:
                (L, P, N, A, B), done = self._raster(q, n, cw * ss, ch * ss)
                fine = np.zeros((ch * ss, cw * ss, 3))
                fine[done] = evaluate(q.chart.paint, Dab(L, P, N, A, B, q.chart.edge, q.M))
                hits = done.reshape(ch, ss, cw, ss).sum((1, 3))
                c = fine.reshape(ch, ss, cw, ss, 3).sum((1, 3)) / np.maximum(hits, 1)[..., None]
                inside = hits > 0
            else:
                L, P, N, A, B = self._sample(q, n, U, G, cw * ss, ch * ss)
                c = evaluate(q.chart.paint, Dab(L, P, N, A, B, q.chart.edge, q.M)).reshape(ch, ss, cw, ss, 3).mean((1, 3))
            if q.ring is not None:
                from PIL import ImageDraw

                im = Image.new("1", (cw, ch))
                ImageDraw.Draw(im).polygon([tuple(v * (cw, ch)) for v in q.ring], fill=1, outline=1)
                inside = np.asarray(im)
                if not inside.any():
                    inside = np.ones((ch, cw), bool)
            if self.ao and q.mat not in ("glow", "haze", "glass"):
                # A chart used in several places only keeps the shading of the part itself.
                alone = q.copy if uses[key] > 1 else None
                where = q.joint, alone
                if where not in scenes:
                    scenes[where] = self._occluder(*where)
                if scenes[where]:
                    # The longer its reach, the softer the shading and the fewer samples it needs.
                    step = int(np.clip(self.ao * self.texels / 7, 2, 5))
                    aw, ah = max(2, -(-cw // step)), max(2, -(-ch // step))
                    if q.planar:
                        (_, P, N, _, _), done = self._raster(q, n, aw, ah)
                        dim = np.ones((ah, aw, 3))
                        if done.any():
                            dim[done] = self._shadow(scenes[where][0], P, N)
                            fill = distance_transform_edt(~done, return_distances=False, return_indices=True)
                            dim = dim[fill[0], fill[1]]
                    else:
                        _, P, N, _, _ = self._sample(q, n, U, G, aw, ah)
                        dim = self._shadow(scenes[where][0], P, N).reshape(ah, aw, 3)
                    yy = np.clip((np.arange(ch) + 0.5) * ah / ch - 0.5, 0, ah - 1)
                    xx = np.clip((np.arange(cw) + 0.5) * aw / cw - 0.5, 0, aw - 1)
                    g = np.array(np.meshgrid(yy, xx, indexing="ij"))
                    c = c * np.stack([map_coordinates(dim[..., k], g, order=1, mode="nearest") for k in range(3)], -1)
            if flip:
                c, inside = c.transpose(1, 0, 2), inside.T
            at = np.s_[y : y + h, x : x + w]
            image[at], used[at] = c, inside
        spread = distance_transform_edt(~used, return_distances=False, return_indices=True)
        image = image[spread[0], spread[1]]
        self.pixels = Image.fromarray(np.rint(np.clip(image, 0, 255)).astype("uint8"))
        return size, place

    def _uv(self, q, size, place):
        U, G, _ = size[id(q.chart)]
        x, y, w, h, flip = place[id(q.chart)]
        if q.planar:
            u, v = np.moveaxis(self._plan(q), -1, 0)
        elif q.ring is None:
            u, v = np.meshgrid(U / U[-1], G / G[-1])
        else:
            u, v = q.ring[:, 0][None], q.ring[:, 1][None]
        uv = np.stack((v * w, u * h) if flip else (u * w, v * h), -1) + (x, y)
        return uv / self.sheet

    def arrays(self):
        """Per joint and finish: positions, normals, UVs, tints and triangles."""
        groups = {}
        if self.patches:
            corners = self._corners()
            size, place = self.bake(corners)
        for k, q in enumerate(self.patches):
            uv = self._uv(q, size, place)
            if q.ring is None:

                def corner(g):
                    return np.stack((g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]), 2).reshape(-1, g.shape[-1])

                p, t, n = corner(q.W), corner(uv), corners[k]
                i = np.arange(len(p)).reshape(-1, 4)
                short = self._split(q).ravel()
                f = np.vstack((np.where(short[:, None], i[:, [0, 1, 2]], i[:, [0, 1, 3]]), np.where(short[:, None], i[:, [0, 2, 3]], i[:, [1, 2, 3]])))
            else:
                p, t, n = q.W[0], uv[0], corners[k]
                f = np.array(self._tris(q))
                g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
                f = np.where(((g * n[f[:, 0]]).sum(1) < 0)[:, None], f[:, ::-1], f)
            if q.ring is None and q.flip:
                f = f[:, ::-1]
            area = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1)
            groups.setdefault((q.joint, q.mat, False), []).append((p, n, t, np.repeat(q.tint[None], len(p), 0), f[area > 2e-10]))
        for p, f, n, c, mat, joint in self.free:
            n = n / np.linalg.norm(n, axis=1)[:, None]
            c = c / 255
            if self.ao and mat not in ("glow", "haze"):
                scene = self._occluder(joint)
                c = c * self._shadow(scene[0], p, n, 48)
            groups.setdefault((joint, mat, True), []).append((p, n, np.zeros((len(p), 2)), c, f))
        out = {}
        for key, rows in groups.items():
            at = np.cumsum([0, *[len(r[0]) for r in rows]])
            p, n, t, c = (np.vstack([r[k] for r in rows]) for k in range(4))
            f = np.vstack([r[4] + a for r, a in zip(rows, at)])
            data = np.hstack((np.round(p, 6), np.round(n, 3), np.round(t, 5), np.round(c, 3)))[f.ravel()]
            rows, inv = np.unique(data, axis=0, return_inverse=True)
            # Keep first-use order so neighbouring triangles stay close in the buffer.
            inv = inv.ravel()
            _, first = np.unique(inv, return_index=True)
            order = np.argsort(first)
            rank = np.empty_like(order)
            rank[order] = np.arange(len(order))
            rows, f = rows[order], rank[inv].reshape(-1, 3)
            out[key] = rows[:, :3], rows[:, 3:6], rows[:, 6:8], rows[:, 8:], f
        return out

    def image_bytes(self):
        """A palette PNG for flat colour, or a JPEG when that is much smaller."""
        a, b = BytesIO(), BytesIO()
        self.pixels.quantize(255, dither=Image.Dither.NONE).save(a, "PNG", optimize=True)
        self.pixels.save(b, "JPEG", quality=91, subsampling=0, optimize=True)
        return ("image/png", a.getvalue()) if a.tell() < b.tell() * 1.15 else ("image/jpeg", b.getvalue())

    def glb(self, name):
        groups = self.arrays()
        raw, views, accessors = bytearray(), [], []

        def buffer(chunk, target=None):
            views.append(dict(buffer=0, byteOffset=len(raw), byteLength=len(chunk), **({"target": target} if target else {})))
            raw.extend(chunk)
            raw.extend(b"\0" * (-len(raw) % 4))
            return len(views) - 1

        def attr(v, size, target=34962, **kw):
            kind = {"f": 5126, "H": 5123, "I": 5125, "B": 5121}[v.dtype.char]
            accessors.append(dict(bufferView=buffer(v.tobytes(), target), componentType=kind, count=len(v), type=size, **kw))
            return len(accessors) - 1

        materials, slots = [], {}

        def material(mat, plain):
            if (mat, plain) not in slots:
                metal, rough, more = FINISHES[mat]
                base = dict(metallicFactor=metal, roughnessFactor=self.rough.get(mat, rough))
                if mat in ALPHA:
                    base["baseColorFactor"] = [1, 1, 1, self.rough.get(mat + "-alpha", ALPHA[mat])]
                m = dict(name=mat.capitalize(), pbrMetallicRoughness=base, **more)
                if mat == "glow":
                    m["emissiveFactor"] = [1, 1, 1]
                    base["baseColorFactor"] = [0.35, 0.35, 0.35, 1]
                if not plain:
                    base["baseColorTexture"] = dict(index=0)
                    if mat == "glow":
                        m["emissiveTexture"] = dict(index=0)
                slots[mat, plain] = len(materials)
                materials.append(m)
            return slots[mat, plain]

        meshes, nodes, count = [], [dict(name=name, children=[])], 0
        ids, offset = {}, {}
        for j, (label, pivot, parent) in enumerate(self.joints):
            keys = [k for k in groups if k[0] == j]
            linked = any(p == j for _, _, p in self.joints) or any(s[3] == j for s in self.sockets if j)
            if not keys and not linked:
                continue
            node = dict(name=label)
            base = self.joints[parent][1] if parent else V(0, 0, 0)
            pose = self.rest.get(label, {})
            offset[j] = (pivot - base) * self.size
            at = offset[j] + np.array(pose.get("translation", (0, 0, 0))) * self.size
            if np.abs(at).max() > 1e-9:
                node["translation"] = [round(float(v), 6) for v in at]
            if "rotation" in pose:
                node["rotation"] = [round(float(v), 7) for v in Rotation.from_euler("YXZ", pose["rotation"], degrees=True).as_quat()]
            if "scale" in pose:
                node["scale"] = [round(float(v), 5) for v in pose["scale"]]
            if keys:
                prims = []
                for key in keys:
                    p, n, t, c, f = groups[key]
                    p = ((p - pivot) * self.size).astype("<f4")
                    attrs = dict(POSITION=attr(p, "VEC3", min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=attr(n.astype("<f4"), "VEC3"))
                    if not key[2]:
                        attrs["TEXCOORD_0"] = attr(np.rint(np.clip(t, 0, 1) * 65535).astype("<u2"), "VEC2", normalized=True)
                    if key[2] or np.abs(c - 1).max() > 1e-3:
                        lin = np.where(c <= 0.04045, c / 12.92, ((np.clip(c, 0, 1) + 0.055) / 1.055) ** 2.4)
                        attrs["COLOR_0"] = attr(np.column_stack((np.rint(np.clip(lin, 0, 1) * 255), np.full(len(c), 255))).astype("u1"), "VEC4", normalized=True)
                    index = f.ravel().astype("<u2" if len(p) < 65535 else "<u4")
                    prims.append(dict(attributes=attrs, indices=attr(index, "SCALAR", 34963), material=material(key[1], key[2])))
                    count += len(f)
                node["mesh"] = len(meshes)
                meshes.append(dict(name=label if j else name, primitives=prims))
            ids[j] = len(nodes)
            nodes.append(node)
            nodes[ids[parent] if parent else 0].setdefault("children", []).append(ids[j])
        for label, pos, turn, j in self.sockets:
            node = dict(name=label, translation=[round(float(v), 5) for v in (pos - (self.joints[j][1] if j else 0)) * self.size])
            if turn:
                node["rotation"] = [0, sin(np.radians(turn) / 2), 0, cos(np.radians(turn) / 2)]
            nodes[ids[j] if j else 0].setdefault("children", []).append(len(nodes))
            nodes.append(node)
        animations = []
        for label, tracks in self.clips:
            clip = dict(name=label, samplers=[], channels=[])
            for joint, paths in tracks.items():
                j = self.index(joint)
                for path, series in paths.items():
                    t = np.array([k[0] for k in series], "<f4")
                    values = np.array([k[1:] for k in series], float)
                    if path == "rotation":
                        values = Rotation.from_euler("YXZ", values, degrees=True).as_quat()
                        # Neighbouring keys take the short way round.
                        for i in range(1, len(values)):
                            if values[i] @ values[i - 1] < 0:
                                values[i] *= -1
                    elif path == "translation":
                        values = values * self.size + offset[j]
                    clip["channels"].append(dict(sampler=len(clip["samplers"]), target=dict(node=ids[j], path=path)))
                    clip["samplers"].append(dict(input=attr(t, "SCALAR", None, min=[float(t[0])], max=[float(t[-1])]), output=attr(values.astype("<f4"), f"VEC{values.shape[1]}", None), interpolation="LINEAR"))
            animations.append(clip)
        doc = dict(asset=dict(version="2.0", copyright="CC0-1.0", generator="Model Kit / handpaint"), scene=0, scenes=[dict(nodes=[0])], nodes=nodes, meshes=meshes, materials=materials)
        if self.patches:
            kind, data = self.image_bytes()
            doc.update(images=[dict(bufferView=buffer(data), mimeType=kind)], textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])
        if animations:
            doc["animations"] = animations
        doc.update(accessors=accessors, bufferViews=views, buffers=[dict(byteLength=len(raw))])
        self.triangles = count
        head = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        return struct.pack("<4s4I", b"glTF", 2, 28 + len(head) + len(raw), len(head), 0x4E4F534A) + head + struct.pack("<2I", len(raw), 0x004E4942) + bytes(raw)


def _rims(outline, lo, hi):
    """Distance from a point on a prism to its nearest top or bottom rim."""
    from shapely import LinearRing, distance, points

    ring = LinearRing(outline)

    def edge(p):
        d = distance(points(p[:, 0], p[:, 2]), ring)
        return np.minimum(np.hypot(d, p[:, 1] - lo), np.hypot(d, p[:, 1] - hi))

    return edge


def spin(yaw=0, pitch=0, roll=0):
    """Rotation from yaw about Y, pitch about X, then roll about Z, in degrees."""
    return rot(yaw, Y) @ rot(pitch, X) @ rot(roll, Z)


def wave(period, n, *amounts, phase=0.0, cycles=1):
    """Keys for one smooth loop: each amount swings as a sine."""
    return [(period * i / n, *(a * sin(tau * (cycles * i / n + phase)) for a in amounts)) for i in range(n + 1)]


def curve(points, steps=3):
    """A smooth profile through every (radius, y)."""
    q = catmull([(r, y, 0) for r, y in points], steps)[:, :2]
    q[:, 0] = np.maximum(q[:, 0], 0)
    return q


__all__ = ["Art", "Dab", "Piece", "V", "X", "Y", "Z", "cos", "curve", "ease", "inset", "lay", "lobed", "noise", "np", "pi", "ramp", "rgb", "rot", "rounded", "shade", "sin", "spin", "tau", "unit", "wave"]

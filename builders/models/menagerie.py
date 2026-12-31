"""Animals and figures: farmyard birds, a saddled horse, toy ducks, a swallow and four dressed stands.

Animals look along +X with their feet on Y = 0. Each body is one blended skin,
netted finely and then thinned where it is flat, so the triangles go to the
silhouette and the face. Markings and feathers lie on that skin.
"""

import heapq
from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from boards import Beside, TownSheet, nail, plain, plank
from mesh import Mesh, Paint, V, X, Y, Z, ao_factor, rgb, rot, tint, unit
from PIL import Image, ImageDraw
from revolving import join, split
from softform import ball, blob, bone, catmull, gradient
from thimblewick import BOTH, CUT, HONEY, OAK
from turned import Soft, Turned, curve, gem, land, lay, mottle, ramp, smooth

# One blended skin


def slim(p, tri, goal, keep=None):
    """Collapse the flattest edges of a closed skin until goal triangles remain.

    keep(points) above 1 holds more detail there.
    """
    p = [tuple(map(float, q)) for q in p]
    hold = np.ones(len(p)) if keep is None else np.asarray(keep(np.array(p)), float)
    faces = {i: tuple(map(int, t)) for i, t in enumerate(tri)}
    around = [set() for _ in p]
    quad = [[0.0] * 10 for _ in p]

    def normal(a, b, c):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx

    for i, t in faces.items():
        a, b, c = (p[k] for k in t)
        x, y, z = normal(a, b, c)
        area = (x * x + y * y + z * z) ** 0.5
        x, y, z = x / area, y / area, z / area
        d = -(x * a[0] + y * a[1] + z * a[2])
        q = [k * area for k in (x * x, x * y, x * z, x * d, y * y, y * z, y * d, z * z, z * d, d * d)]
        for k in t:
            around[k].add(i)
            quad[k] = [m + n for m, n in zip(quad[k], q)]
    mark = [0] * len(p)

    def push(heap, u, v):
        a, b = p[u], p[v]
        x, y, z = ((a[k] + b[k]) / 2 for k in range(3))
        q = [m + n for m, n in zip(quad[u], quad[v])]
        bend = q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]
        size = sum((a[k] - b[k]) ** 2 for k in range(3))
        # The second term keeps long slivers off the flat parts.
        heapq.heappush(heap, ((max(bend, 0) + 0.004 * size * size) * max(hold[u], hold[v]), mark[u], mark[v], u, v, (x, y, z)))

    heap = []
    for u, v in {(min(e), max(e)) for t in faces.values() for e in pairwise((*t, t[0]))}:
        push(heap, u, v)
    while len(faces) > goal and heap:
        _, mu, mv, u, v, at = heapq.heappop(heap)
        if mark[u] != mu or mark[v] != mv:
            continue
        shared = around[u] & around[v]
        ring = [{k for i in around[w] for k in faces[i]} for w in (u, v)]
        if len(shared) != 2 or len(ring[0] & ring[1]) != 4:
            continue
        rest = (around[u] | around[v]) - shared
        fresh = {i: tuple(u if k == v else k for k in faces[i]) for i in rest}
        ok = True
        for i, t in fresh.items():
            a, b = normal(*(p[k] for k in faces[i])), normal(*(at if k == u else p[k] for k in t))
            if sum(m * n for m, n in zip(a, b)) < 0.35 * (sum(m * m for m in a) * sum(n * n for n in b)) ** 0.5:
                ok = False
                break
        if not ok:
            continue
        for i in shared:
            for k in faces.pop(i):
                around[k].discard(i)
        for i in rest:
            faces[i] = fresh[i]
        around[u], around[v] = rest, set()
        p[u], quad[u] = at, [m + n for m, n in zip(quad[u], quad[v])]
        hold[u] = max(hold[u], hold[v])
        mark[u] += 1
        mark[v] = -1
        for k in {k for i in rest for k in faces[i]} - {u}:
            push(heap, min(u, k), max(u, k))
    t = np.array(list(faces.values()))
    used, back = np.unique(t, return_inverse=True)
    return np.array(p)[used], back.reshape(-1, 3)


def hide(m, form, count, colour, *, soft=0.012, cell=None, keep=None, uv=None):
    """Blend a form into one skin of about count triangles. Returns its field, points and normals.

    colour(points, normals) paints each corner. uv(points, normals) places it on the sheet.
    """
    if cell is None:
        ends = np.array([e for kind, a, b, c in form for e in ((a - b.max(), a + b.max()) if kind == "ball" else (a, b))])
        cell = np.ptp(ends, axis=0).max() / 74
    raw = Mesh()
    field = blob(raw, form, cell, lambda p, n: np.zeros_like(p), soft)[0]
    corners = np.round(np.vstack([f[0] for f in raw.faces]), 9)
    p, tri = np.unique(corners, axis=0, return_inverse=True)
    p, tri = slim(p, tri.reshape(-1, 3), count, keep)
    for _ in range(3):
        p = p - field(p)[:, None] * gradient(field, p)
    n = gradient(field, p)
    c = np.clip(colour(p, n), 0, 255)
    q = None if uv is None else uv(p, n)
    for t in tri:
        if np.linalg.norm(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]])) > 1e-10:
            m.face(p[t], c[t], n[t].sum(0), uv=None if q is None else q[t], norm=n[t], smooth="skin")
    return field, p, n


def daylight(p, n):
    """Shade for skins whose colours are on the sheet: a little darker underneath."""
    return 255 * (0.92 + 0.08 * smooth(-0.3, 0.7, n[:, 1]) - 0.15 * smooth(-0.2, -0.95, n[:, 1]))[:, None] * np.ones(3)


def seat(field, p, lift=0.0):
    """Move points onto the skin, then lift them off it. Also returns the normals there."""
    p = np.atleast_2d(np.asarray(p, float))
    for _ in range(5):
        p = p - field(p)[:, None] * gradient(field, p)
    n = gradient(field, p)
    return p + n * np.asarray(lift).reshape(-1, 1), n


class Stock(Soft):
    """Soft shading in which a blended skin casts contact shade too. Marks painted on it still don't."""

    def shade(self):
        solid = [f[3] is None or bool(f[5]) for f in self.faces]
        radius, self.ao = self.ao, 0
        super().shade()
        if radius:
            at = np.r_[0, np.cumsum([len(f[0]) for f in self.faces])]
            p, n = np.vstack([f[0] for f in self.faces]), np.vstack([f[3] for f in self.faces])
            tri = [(i, i + k, i + k + 1) for i, f, s in zip(at, self.faces, solid) if s for k in range(1, len(f[0]) - 1)]
            dim = ao_factor(p, n / np.linalg.norm(n, axis=1, keepdims=True), np.array(tri), radius)
            for i, f in zip(at, self.faces):
                f[1][:] = f[1] * dim[i : i + len(f[0])]
        return self


# Marks, feathers and faces


def course(field, path, widths, steps):
    """Points, sideways steps and half widths along a path laid on the skin."""
    q = catmull(path, steps) if len(path) > 2 else np.linspace(V(*path[0]), V(*path[1]), steps + 1)
    p, n = seat(field, q)
    along = np.gradient(p, axis=0)
    side = np.cross(along, n)
    side /= np.maximum(np.linalg.norm(side, axis=1), 1e-12)[:, None]
    t = np.linspace(0, 1, len(p))
    w = np.interp(t, np.linspace(0, 1, len(widths)), widths) / 2 if np.ndim(widths) else np.full(len(p), widths / 2)
    return p, side, w[:, None]


def stripe(m, field, path, widths, tone, lift=0.0008, steps=3, across=1):
    """A painted band along the skin. The path need only pass near it."""
    p, side, w = course(field, path, widths, steps)
    rows, norms = zip(*(seat(field, p + side * w * k, lift) for k in np.linspace(-1, 1, across + 1)))
    for j in range(across):
        for i in range(len(p) - 1):
            at = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
            for f in ((0, 1, 2), (0, 2, 3)):
                x, y, z = (rows[at[k][1]][at[k][0]] for k in f)
                if np.linalg.norm(np.cross(y - x, z - x)) > 2.4e-11:
                    m.face([x, y, z], tone, norms[j][i], norm=[norms[at[k][1]][at[k][0]] for k in f])


def strap(m, field, path, width, tone, thick=0.007, steps=3, *, lift=0.0):
    """A leather strap on the skin, with worn edges."""
    p, side, w = course(field, path, width, steps)
    rows = np.stack([seat(field, p + side * w * k, lift + h * thick)[0] for k, h in ((-1, -0.4), (-0.86, 1), (0.86, 1), (1, -0.4))], axis=1)
    c = np.stack([np.broadcast_to(tint(tone, k), p.shape) for k in (0.7, 1.3, 1.3, 0.7)], axis=1)
    grid(m, rows, c)
    # The face of the strap is darker than its edges.
    face = np.stack([seat(field, p + side * w * k, lift + thick * 1.12)[0] for k in (-0.6, 0.6)], axis=1)
    grid(m, face, tone)


def dab(m, field, at, r, tone, lift=0.0008, n=7, squash=1.0, turn=0.0):
    """A round painted spot on the skin."""
    (p,), (w,) = seat(field, at)
    u = unit(np.cross(Y if abs(w[1]) < 0.95 else X, w))
    v = np.cross(w, u)
    ring, norm = seat(field, [p + (u * cos(a) + v * sin(a) * squash) * r for a in np.arange(n) * tau / n + turn], lift)
    m.face(ring, tone, w, norm=norm)


def clear(field, p, gap, out):
    """Push points out until they stand at least gap off the skin. Buried ones leave on the side out points to."""
    p = np.array(p, float)
    out = np.broadcast_to(np.asarray(out, float), p.shape) / np.linalg.norm(out, axis=-1, keepdims=True)
    for _ in range(9):
        d, g = field(p), gradient(field, p)
        turn = np.where(d > 0, 1, np.clip(2 * np.sum(g * out, axis=1), 0, 1))[:, None]
        way = out * (1 - turn) + g * turn
        p = p + way / np.maximum(np.linalg.norm(way, axis=1), 0.3)[:, None] * np.maximum(np.asarray(gap) - d, 0)[:, None]
    return p


class Sheet(Paint):
    """Small painted cells side by side: feathers, eyes, scales. The left margin stays white for plain colours."""

    pad = 4  # Each cell's edge carries on this far, so distant views don't pick up its neighbour.

    def __init__(self, **cells):
        """Cells are (width, height, paint). paint takes u across from -1 to 1 and v from top to bottom."""
        pad = self.pad
        super().__init__(12 + sum(w + 2 * pad for w, _, _ in cells.values()), max(h for _, h, _ in cells.values()) + 2 * pad, 3)
        self.boxes, x, k = {}, 12, self.scale
        for name, (w, h, paint) in cells.items():
            across, down = ((np.arange((q + 2 * pad) * k) + 0.5) / k - pad for q in (w, h))
            u, v = np.meshgrid(np.clip(across / w, 0, 1) * 2 - 1, np.clip(down / h, 0, 1))
            self.im.paste(Image.fromarray(np.clip(paint(u, v), 0, 255).astype("u1")), (x * k, 0))
            self.boxes[name], x = (x + pad, pad, w, h), x + w + 2 * pad

    def at(self, name, u, v):
        x, y, w, h = self.boxes[name]
        return np.stack(np.broadcast_arrays(x + (np.asarray(u, float) + 1) / 2 * w, y + np.asarray(v, float) * h), axis=-1)

    def side(self, name, lo, hi):
        """Places seen from the side. The cell covers lo to hi in X and Y, the same on both flanks."""
        return lambda p, n: self.at(name, (p[:, 0] - lo[0]) / (hi[0] - lo[0]) * 2 - 1, 1 - (p[:, 1] - lo[1]) / (hi[1] - lo[1]))


def flank(lo, hi, colour, *, count=500, length=0.05, width=1.3, flow=None, spread=0.07, seed=1):
    """Paint for the side of an animal. colour(x, y) lays the ground and short brush marks follow flow(x, y)."""

    def paint(u, v):
        x, y = lo[0] + (u + 1) / 2 * (hi[0] - lo[0]), hi[1] - v * (hi[1] - lo[1])
        im = Image.fromarray(np.clip(colour(x, y), 0, 255).astype("u1"))
        ground, brush, rng = np.asarray(im).astype(float), ImageDraw.Draw(im), Random(seed)
        h, w = u.shape
        px = (hi[0] - lo[0]) / w
        for _ in range(count):
            i, j = rng.randrange(h), rng.randrange(w)
            d = V(-1, -0.15) if flow is None else np.array(flow(x[i, j], y[i, j]), float)
            d = d / max(np.linalg.norm(d), 1e-9) * length * rng.uniform(0.6, 1.3) / px
            bend = rng.uniform(-0.14, 0.14)
            ends = [(j, i), (j + d[0] * 0.5 + d[1] * bend, i - d[1] * 0.5 + d[0] * bend), (j + d[0], i - d[1])]
            tone = np.clip(ground[i, j] * (1 + rng.choice((-1, 1)) * spread * rng.uniform(0.5, 1.3)), 0, 255)
            brush.line(ends, tuple(int(k) for k in tone), max(1, round(width * rng.uniform(1.4, 3.4))), joint="curve")
        return np.asarray(im)

    return paint


def plume(base, rim, *, root=None, shaft=None, edge=0.2, barbs=20, seed=0, bar=None, tip=0.3):
    """Paint for one feather: fine barbs, a worn pale edge and a quill. bar is a (tone, from, to) band across it."""

    def paint(u, v):
        rng = np.random.default_rng(seed)
        a = np.abs(u)
        c = ramp(v, [(0, tint(base, 0.6) if root is None else root), (0.42, base), (1, lay(rgb(base), rim, np.array(tip)))])
        s = (v * 1.2 + 0.34 * a) * barbs
        i = np.floor(s).astype(int)
        c = c * (1 + 0.055 * rng.uniform(-1, 1, 4 * barbs)[i + 40 * (u > 0) % (2 * barbs)] + 0.07 * (s - i - 0.5))[..., None]
        if bar:
            c = lay(c, bar[0], 0.85 * smooth(bar[1] - 0.03, bar[1] + 0.03, v + 0.12 * a) * smooth(bar[2] + 0.03, bar[2] - 0.03, v + 0.12 * a))
        wave = 0.03 * np.sin(v * 23 + 3 * np.sign(u)) + 0.02 * np.sin(v * 41)
        d = np.minimum(1 - a, (1 - v) * 1.9) + wave
        c = lay(c, rim, 0.94 * smooth(edge, edge * 0.42, d) * smooth(0.02, 0.3, v))
        return lay(c, lay(rgb(base), rim, np.array(0.55)) if shaft is None else shaft, 0.75 * smooth(0.085, 0.035, a) * smooth(1.0, 0.8, v))

    return paint


def tiles(u, v, rows, across):
    """Overlapping rounded tiles, tips towards v = 1. Gives how far inside its edge each place lies, how far down its tile, and the tile's number."""
    inside, down, which = np.full(u.shape, -1.0), np.zeros(u.shape), np.zeros(u.shape, int)
    # The first row lies on top and covers the roots of the next.
    for r in range(rows, -1, -1):
        x = (u + 1) / 2 * across + 0.5 * (r % 2)
        i = np.floor(x).astype(int)
        y = v * (rows + 0.6) - r + 1
        d = 1 - np.hypot(((x - i) * 2 - 1) * 0.98, np.maximum(y - 0.35, 0) / 0.68)
        hit = (d > 0) & (y < 1.05)
        inside, down, which = np.where(hit, d, inside), np.where(hit, y, down), np.where(hit, i + r * (across + 2), which)
    return inside, down, which


def scallops(base, rim, dark, *, rows=5, across=9, ground=None):
    """Paint for small overlapping feathers. ground shows below the last row."""

    def paint(u, v):
        d, y, i = tiles(u, v, rows, across)
        tone = 1 + 0.06 * np.random.default_rng(rows).uniform(-1, 1, i.max() + 1)[i]
        c = lay(ramp(y, [(0, dark), (0.45, base), (1, base)]), rim, 0.9 * smooth(0.3, 0.1, d)) * tone[..., None]
        return np.where((d > 0)[..., None], c, rgb(dark if ground is None else ground))

    return paint


def gaze(iris, lid, *, size=0.56, droop=0.6):
    """Paint for an eye: a shaded iris, a round pupil, two highlights and an upper lid that comes down to droop."""
    pupil = "1a1016"

    def paint(u, v):
        y = 1 - 2 * v
        r = np.hypot(u, y)
        c = lay(ramp(y, [(-1, tint(iris, 1.28)), (0, iris), (1, tint(iris, 0.6))]), pupil, 0.85 * smooth(0.8, 1.0, r))
        c = lay(c, pupil, smooth(size + 0.05, size - 0.03, r))
        for x0, y0, q, k in ((0.31, 0.36, 0.215, 1.0), (-0.28, -0.32, 0.105, 0.85)):
            c = lay(c, "fffaf0", k * smooth(q + 0.045, q - 0.02, np.hypot(u - x0, y - y0)))
        edge = y - droop + 0.42 * u * u
        c = lay(c, pupil, 0.75 * smooth(-0.13, 0.0, edge))
        return lay(c, lid, smooth(-0.02, 0.05, edge))

    return paint


def grid(m, rows, tones, uv=None, wrap=False):
    """turned.skin with places on the sheet."""
    rows = np.asarray(rows, float)
    a, b = rows.shape[:2]
    tones = np.broadcast_to(np.asarray(rgb(tones), float), rows.shape)
    uv = None if uv is None else np.asarray(uv, float)
    for i in range(a - 1):
        for j in range(b if wrap else b - 1):
            k = (j + 1) % b
            q = [(i, j), (i, k), (i + 1, k), (i + 1, j)]
            if np.linalg.norm(rows[q[0]] - rows[q[2]]) > np.linalg.norm(rows[q[1]] - rows[q[3]]) * 1.02:
                q = q[1:] + q[:1]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                x, y, z = (rows[k] for k in t)
                if np.linalg.norm(np.cross(y - x, z - x)) > 2.4e-11:
                    m.face([x, y, z], [tones[k] for k in t], uv=None if uv is None else [uv[k] for k in t])


ROUND = ((0, 0.45), (0.42, 0.98), (0.84, 0.84), (1, 0.2))
POINTED = ((0, 0.6), (0.45, 1.0), (1, 0.03))


def feather(m, path, width, cell, up, *, shape=ROUND, cup=0.16, tone=1.0, field=None, gap=(0, 0), hug=0.003, hair=False):
    """One feather along a path, raised at the quill. cell names its paint and up points out of its face.

    With a field it stays clear of the skin by gap, given for the root and the tip, and its
    edges fold down to within hug of that, or stay free if hug is None. A negative root
    gap hides the root.
    A lock of hair keeps its strands straight where a feather's edge follows its outline.
    """
    path = np.array([V(*q) for q in path])
    t = np.array([q for q, _ in shape])
    fine = catmull(path, 6) if len(path) > 2 else np.linspace(path[0], path[-1], 13)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    p = np.column_stack([np.interp(t, far / far[-1], fine[:, k]) for k in range(3)])
    along = np.gradient(p, axis=0)
    side = np.cross(along, np.broadcast_to(np.asarray(up, float), p.shape))
    side /= np.linalg.norm(side, axis=1)[:, None]
    lift = np.cross(side, along)
    lift /= np.linalg.norm(lift, axis=1)[:, None]
    w = np.array([k for _, k in shape])[:, None] * width / 2
    rows = [p - side * w - lift * w * cup, p, p + side * w - lift * w * cup]
    if field is not None:
        high = np.interp(t, [0, 0.4], gap)
        for i, e in enumerate((width * cup * 0.35, 0, width * cup * 0.35)):
            r = clear(field, rows[i], high - e, up)
            d = field(r)
            rows[i] = r - gradient(field, r) * (np.maximum(d - high - (hug or 1), 0) * (d < 0.032))[:, None]
    shade = np.broadcast_to((255 * tone * (0.8 + 0.2 * smooth(0, 0.5, t)))[:, None, None], (len(t), 3, 3))
    grid(m, np.stack(rows, axis=1), shade, m.paint.at(cell, np.array([-1, 0, 1]) * (w / w.max() if hair else 1), t[:, None]))


def loft(m, path, rings, tones, n=8, side=Z):
    """Skin oval rings along a path. rings hold (half width, height above, depth below)."""
    path = np.array([V(*q) for q in path])
    along = np.gradient(path, axis=0)
    a = np.arange(n) * tau / n
    rows, c = [], []
    for p, d, (w, hi, lo), tone in zip(path, along, rings, tones):
        s = unit(side - unit(d) * (side @ unit(d)))
        up = np.cross(s, unit(d))
        rows.append([p + up * cos(q) * (hi if cos(q) > 0 else lo) + s * sin(q) * w for q in a])
        c.append([tint(tone, 1 + 0.09 * cos(q)) for q in a] if isinstance(tone, str) or np.ndim(tone) == 1 else tone)
    grid(m, rows, np.array(c), wrap=True)


def eye(m, at, out, r, ring, *, n=12, front=X, wide=1.36):
    """A glossy eye in a soft rim. at is on the skin and out points away from it. The highlight sits towards front."""
    out = unit(out)
    side = unit(np.cross(Y, out))
    part = Mesh()
    a = np.arange(n) * tau / n
    disc = np.stack([np.cos(a), np.sin(a), 0 * a], axis=-1) * r
    rows = [disc * q + Z * r * z for q, z in ((wide, -0.42), (0.36 * 0.98 + 0.64 * wide, 0.03), (0.98, 0.15))]
    grid(part, rows, np.stack([np.broadcast_to(tint(ring, k), (n, 3)) for k in (0.95, 1.08, 0.7)]), wrap=True)
    hand = 1 if side @ front >= 0 else -1
    rows = [disc * q + Z * r * z for q, z in ((1.0, 0.07), (0.7, 0.34), (0, 0.46))]
    q = np.array([1.0, 0.7, 0])[:, None]
    grid(part, rows, V(255, 255, 255), m.paint.at("eye", hand * q * np.cos(a), 0.5 - q * np.sin(a) / 2), wrap=True)
    m.put(part, at, np.column_stack((side, np.cross(out, side), out)))


def shank(m, points, radii, tone, n=6):
    """A scaly leg with knobbly joints."""
    path = catmull(points, 2)
    t = np.linspace(0, 1, len(path))
    r = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    m.pipe(path, r, [tint(tone, 1.04 if i % 2 else 0.9) for i in range(len(path))], n, ref=X)


def toes(m, ankle, tone, length, r, *, yaw=0.0, spread=30, back=0.6):
    """Three toes forward and one behind, flat on the ground and ending in claws."""
    ankle, claw = V(*ankle), "5b4032"
    for turn, reach in ((-spread, 0.93), (0, 1.0), (spread, 0.93), (180, back)):
        d = rot(yaw + turn) @ X
        reach = reach * length
        path = [ankle + Y * r * 0.2, V(ankle[0], r * 1.25, ankle[2]) + d * reach * 0.3, V(ankle[0], r * 0.84, ankle[2]) + d * reach * 0.68, V(ankle[0], r * 0.72, ankle[2]) + d * reach * 0.82, V(ankle[0], 0.0006, ankle[2]) + d * reach]
        m.pipe(path, [r * 1.1, r * 0.98, r * 0.84, r * 0.6, r * 0.12], [tone, tint(tone, 1.05), tint(tone, 0.94), claw, claw], 5, ref=Y)


def folded(m, field, side, at, back, rise, dome, rows, step=0.0009):
    """A folded wing lying on the body. Rows run from the lowest layer up.

    back and rise are the half length and half height. Each row holds a count, the
    roots and the tips as ((along, up) at the lower end, the same at the upper end),
    the width, the painted cell, the gap at root and tip, and how far the feathers bow.
    Each feather lies step above the one below it.
    """
    at, back, rise = (V(*q) * V(1, 1, side) for q in (at, back, rise))
    out = unit(np.cross(back, rise))
    out = out * np.sign(out[2] * side)

    def shell(a, b):
        return at + back * a + rise * b + out * dome * (1 - 0.8 * a * a - 0.7 * b * b)

    for count, roots, tips, width, cell, gap, bow in rows:
        for i, f in enumerate(np.linspace(0, 1, count)):
            (a0, b0), (a1, b1) = ((lo[0] + (hi[0] - lo[0]) * f, lo[1] + (hi[1] - lo[1]) * f) for lo, hi in (roots, tips))
            # The front of the wing is rounded.
            a0 += 0.34 * (2 * f - 1) ** 2 * (a0 < -0.8)
            path = [shell(a0, b0), shell((a0 + a1) / 2, (b0 + b1) / 2 - bow), shell(a1, b1)]
            feather(m, path, width * (0.94 + 0.1 * f), cell, out, tone=1 + 0.05 * sin(5 * i + count), field=field, gap=(gap[0] + step / 2 * i, gap[1] + step * i), cup=0.045)


# Farmyard birds

HENS = {
    # body, lit, dark, bib, bib lit, wing, wing rim, tail, tail rim
    "russet": ("b9522b", "e58a4a", "6f2b1c", "e2853c", "ffc06c", "8d3620", "eb9a55", "57443b", "a98568"),
    "cream": ("f6e6c4", "fff6e0", "c7a67b", "ffe9bb", "fffaea", "e2b98a", "fff6de", "57443b", "bda086"),
    "rooster": ("2b5450", "4f8d82", "173532", "cf5524", "ffb35a", "1f5256", "6fb3a4", "1d5a5c", "74c4b2"),
}


def fowl(kind="russet"):
    """A plump hen, or a cockerel standing 4 cm taller with a copper cape and sickle feathers."""
    cock = kind == "rooster"
    body, lit, dark, bib, bright, wing, rim, tail, tip = HENS[kind]
    lid = "d4574a" if kind == "cream" else "c2392e"
    m = Stock(
        soft=70,
        ao=0.045,
        rough=0.84,
        both=True,
        paint=Sheet(
            flight=(34, 104, plume(tint(wing, 0.9), rim, seed=1)),
            covert=(40, 72, plume(wing, rim, seed=2, barbs=14)),
            small=(40, 56, plume(lay(rgb(wing), body, np.array(0.35)), rim, root=body, seed=3, barbs=11)),
            tail=(38, 104, plume(tail, tip, seed=4, edge=0.17)),
            hackle=(32, 80, plume(tint(bib, 0.93), bright, root=bib, seed=5, edge=0.3, barbs=16)),
            eye=(40, 40, gaze("d9882a", lid)),
        ),
    )
    h = 0.042 if cock else 0.0
    form = [
        ball((-0.026, 0.186 + h, 0), (0.126, 0.09, 0.094), rot(-12, Z)),
        ball((0.052, 0.198 + h, 0), (0.082, 0.088, 0.083), rot(-19, Z)),
        ball((-0.118, 0.224 + h, 0), (0.055, 0.045, 0.046), rot(-40, Z)),
        bone((0.064, 0.24 + h, 0), (0.1, 0.32 + h, 0), 0.066, 0.05),
        ball((0.106, 0.334 + h, 0), (0.061, 0.056, 0.053)),
    ]
    for s in BOTH:
        form += [
            ball((-0.03, 0.196 + h, s * 0.074), (0.092, 0.05, 0.028), rot(-10, Z)),
            bone((-0.004, 0.14 + h * 0.8, s * 0.046), (-0.019, 0.103 + h * 0.8, s * 0.045), 0.039, 0.019),
            ball((0.118, 0.322 + h, s * 0.028), (0.034, 0.03, 0.026)),
        ]

    def coat(p, n):
        up = n[:, 1] * 0.5 + 0.5
        c = lay(ramp(up, [(0, dark), (0.42, body), (1, body)]), lit, 0.55 * smooth(0.45, 1, n[:, 1]))
        # The bib runs over the head and breast and feathers out into the body.
        q = p - V(0.115, 0.3 + h, 0)
        front = q[:, 0] * 0.62 + q[:, 1] * 0.78 + 0.012 * mottle(p, 60, 2)
        cape = lay(ramp(up, [(0, tint(bib, 0.72)), (0.4, bib), (1, bib)]), bright, 0.45 * smooth(0.3, 1, n[:, 1]))
        k = smooth(-0.092, -0.05, front)[:, None]
        c = c * (1 - k) + cape * k
        # Bare red skin around the eye, and pale fluff over the legs.
        face = np.linalg.norm((p - V(0.132, 0.338 + h, 0)) / V(0.03, 0.024, 0.2), axis=1) + 0.12 * mottle(p, 90, 5)
        c = lay(c, "d8412f", 0.9 * smooth(1.12, 0.72, face) * smooth(0.55, 0.85, np.abs(n[:, 2])))
        c = lay(c, lit, 0.45 * smooth(0.155 + h, 0.125 + h, p[:, 1]) * smooth(0.02, 0.04, np.abs(p[:, 2])))
        return c * (1 + 0.05 * mottle(p, 42, 3))[:, None]

    pelt = hide(m, form, 700 if cock else 760, coat, soft=0.013, keep=lambda p: 1 + 2.5 * smooth(0.27 + h, 0.31 + h, p[:, 1]))
    field = pelt[0]
    for s in BOTH:
        rows = [
            (7, ((-0.15, -0.62), (-0.1, 0.52)), ((0.6, -0.7), (1.2, 0.36)), 0.037, "flight", (0.001, 0.0045), 0.08),
            (6, ((-0.62, -0.72), (-0.6, 0.58)), ((0.02, -0.84), (0.46, 0.5)), 0.041, "covert", (0.001, 0.007), 0.07),
            (5, ((-1.02, -0.56), (-0.98, 0.46)), ((-0.46, -0.78), (-0.14, 0.54)), 0.042, "small", (-0.003, 0.0095), 0.04),
        ]
        folded(m, field, s, (-0.028, 0.197 + h, 0.082), (-0.108, 0.013, -0.02), (0.008, 0.05, -0.014), 0.014, rows)
    # A cape of pointed neck feathers, in overlapping rings.
    axis = unit(V(0.034, 0.08, 0))
    front, wide = V(axis[1], -axis[0], 0), 1.12 if cock else 1.0
    for ring, (t, reach) in enumerate(((-0.012, 0.062), (0.012, 0.055), (0.04, 0.05))):
        hub = V(0.064, 0.242 + h, 0) + axis * t
        for i in range(14):
            a = (i + 0.5 * (ring % 2)) * tau / 14
            d = Z * sin(a) + front * cos(a)
            # The lowest ring laps over the shoulders of the wings.
            over = abs(sin(a)) ** 3 * (0.016, 0.01, 0)[ring]
            start = hub + d * 0.05
            # In front they hang down the breast, and behind they lie along the back.
            behind = float(smooth(0.3, -0.8, cos(a)))
            end = hub + d * (0.076 + over) - unit(axis * (1 - behind) + X * behind) * reach * wide * (1 + 0.13 * (i % 2))
            feather(m, [start, (start + end) / 2 + d * 0.008, end], 0.036, "hackle", d, shape=POINTED, field=field, gap=(-0.003, 0.0035 + 0.0015 * ring + over), cup=0.1)
    # Small feathers down the back.
    for i in range(0 if cock else 5):
        x, z = ((-0.036, 0.026), (-0.036, -0.026), (-0.062, 0.0), (-0.074, 0.03), (-0.074, -0.03))[4 - i]
        start = V(x, 0.262, z)
        feather(m, [start, start + V(-0.03, 0.002, 0), start + V(-0.056, 0, z * 0.1)], 0.042, "small", V(-0.1, 1, z * 8), field=field, gap=(-0.003, 0.003 + 0.0008 * i), cup=0.12)
    fan(m, field, cock)
    crest(m, h, cock)
    for s in BOTH:
        at = land(field, (0.15, 0.349 + h, s * 0.2), (0.128, 0.343 + h, 0), -0.0022)
        eye(m, at, V(0.34, 0.12, s), 0.0134, lid, n=11)
        shank(m, [(-0.008, 0.12 + h, s * 0.045), (-0.024, 0.088 + h * 0.75, s * 0.045), (-0.01, 0.045 + h * 0.3, s * 0.045), (0.0, 0.011, s * 0.045)], [0.0125, 0.0112, 0.0078, 0.0094], "dd8b2c", n=6)
        toes(m, (0.0, 0.0105, s * 0.045), "e59633", 0.066, 0.0082, yaw=-s * 6, spread=33, back=0.58)
        m.face([V(0.1735 + 0.004 * cos(a), 0.3415 + h + 0.0022 * sin(a), s * (0.0168 - 0.0032 * sin(a))) for a in np.arange(5) * tau / 5], "8d5a1e", V(0, 0.6, s), norm=unit(V(0, 0.6, s)))
    beak = [(0.146, 0.335 + h, 0), (0.17, 0.3335 + h, 0), (0.196, 0.326 + h, 0), (0.214, 0.3165 + h, 0), (0.2245, 0.306 + h, 0)]
    loft(m, beak, [(0.022, 0.019, 0.006), (0.0205, 0.0165, 0.005), (0.0145, 0.0125, 0.004), (0.008, 0.008, 0.003), (0, 0, 0)], ["c07f2c", "e8a83c", "f3bd52", "f0b047", "d38f2f"], 8)
    loft(m, [(0.146, 0.322 + h, 0), (0.172, 0.319 + h, 0), (0.194, 0.313 + h, 0), (0.205, 0.309 + h, 0)], [(0.018, 0.008, 0.01), (0.0155, 0.007, 0.0085), (0.0095, 0.005, 0.0055), (0, 0, 0)], ["a86a22", "cf8d30", "dc9b3a", "b87a28"], 7)
    return m


SICKLE = ((0, 0.5), (0.24, 0.86), (0.42, 1.0), (0.57, 1.0), (0.72, 0.88), (0.87, 0.58), (1, 0.05))


def fan(m, field, cock):
    """An upswept tail, folded like a tent. A cockerel adds sickles and a copper saddle."""
    if not cock:
        feather(m, [(-0.09, 0.244, 0), (-0.15, 0.284, 0), (-0.215, 0.335, 0)], 0.036, "tail", V(0.7, 0.75, 0), tone=0.95, cup=0.3)
    for s in BOTH:
        if not cock:
            for k, (x, y, z) in enumerate(((-0.2, 0.284, 0.064), (-0.212, 0.305, 0.05), (-0.219, 0.322, 0.032), (-0.217, 0.332, 0.013))):
                start = V(-0.1 - 0.003 * k, 0.226 + 0.006 * k, s * 0.017)
                feather(m, [start, (start + V(x, y, s * z)) / 2 + V(-0.004, 0.006, s * 0.006), (x, y, s * z)], 0.047, "tail", V(0.42, 0.38, s), tone=1 + 0.08 * (k % 2), cup=0.1)
            for k, (x, y, z) in enumerate(((-0.166, 0.236, 0.05), (-0.176, 0.262, 0.044), (-0.174, 0.286, 0.026))):
                start = V(-0.078, 0.224 + 0.014 * k, s * (0.036 - 0.012 * k))
                feather(m, [start, (start + V(x, y, s * z)) / 2 + V(0, 0.004, s * 0.004), (x, y, s * z)], 0.043, "small", V(0.4, 0.5, s), field=field, gap=(-0.003, 0.006), cup=0.12)
            continue
        for k, (x, y, z) in enumerate(((-0.206, 0.326, 0.062), (-0.222, 0.354, 0.054), (-0.23, 0.384, 0.038))):
            start = V(-0.112, 0.262 - 0.004 * k, s * 0.018)
            feather(m, [start, (start + V(x, y, s * z)) / 2 + V(-0.002, 0.01, s * 0.008), (x, y, s * z)], 0.045, "tail", V(0.3, 0.3, s), tone=0.72 + 0.07 * k, cup=0.1)
        for k, (top, end, low, z) in enumerate(((0.352, -0.245, 0.236, 0.074), (0.402, -0.29, 0.262, 0.058), (0.442, -0.313, 0.318, 0.034), (0.452, -0.262, 0.372, 0.01))):
            a, d = V(-0.106, 0.262, s * 0.012), V(end, low, s * (z + 0.012))
            b, c = V(-0.142, top + 0.05, s * z * 0.7), V(end + 0.012, top + 0.052, s * z)
            path = [a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t**3 for t in np.linspace(0, 1, 9)]
            feather(m, path, 0.044, "tail", V(0.45, 0.35, s), shape=SICKLE, cup=0.13, tone=0.9 + 0.06 * k)
        for k in range(6):
            start = V(-0.032 - 0.014 * (5 - k), 0.3, s * 0.006)
            feather(m, [start, start + V(-0.012, -0.012, s * 0.034), start + V(-0.028, -0.046, s * 0.06)], 0.034, "hackle", V(-0.2, 0.7, s), shape=POINTED, field=field, gap=(-0.003, 0.0155), cup=0.06)


def crest(m, h, cock):
    """Comb and wattles, each one smooth piece."""
    red, lit, dark = "cf2f38", "f06a5e", "8f1a2c"

    def flesh(p, n):
        return lay(ramp(n[:, 1] * 0.5 + 0.5, [(0, dark), (0.5, red), (1, red)]), lit, 0.6 * smooth(0.3, 1, n[:, 1])) * (1 + 0.06 * mottle(p, 120, 4))[:, None]

    top = 0.376 + h
    if cock:
        points = ((0.147, 0.022), (0.131, 0.035), (0.112, 0.043), (0.091, 0.041), (0.071, 0.03), (0.055, 0.015))
    else:
        points = ((0.145, 0.018), (0.129, 0.029), (0.11, 0.034), (0.09, 0.03), (0.073, 0.018))
    comb = [bone((0.142, top - 0.002, 0), (0.108, top + 0.007, 0), 0.0105, 0.012), bone((0.108, top + 0.007, 0), (points[-1][0] + 0.006, top - 0.004, 0), 0.012, 0.009)]
    comb += [bone((x, top, 0), (x - 0.004 - 0.1 * y, top + y, 0), 0.0096, 0.0052) for x, y in points]
    hide(m, comb, 236 if cock else 220, flesh, soft=0.0022, cell=0.0036)
    drop = 0.05 if cock else 0.034
    for s in BOTH:
        hide(m, [bone((0.148, 0.308 + h, s * 0.013), (0.151, 0.302 + h - drop * 0.6, s * 0.019), 0.008, 0.012), ball((0.15, 0.3 + h - drop * 0.72, s * 0.0195), (0.0125, 0.0135, 0.0095))], 72, flesh, soft=0.004, cell=0.0036)


# Geese


def webbed(m, ankle, tone, length, r, *, yaw=0.0, spread=31, far=False):
    """A flat paddle foot: three toes with skin between them, and a small spur behind."""
    ankle = V(*ankle)
    tips = [V(ankle[0], 0, ankle[2]) + rot(yaw + k * spread) @ X * length * (1 if k == 0 else 0.92) for k in (1, 0, -1)]
    heel = V(ankle[0], r * 0.5, ankle[2]) - rot(yaw) @ X * r * 0.4
    for a, b in pairwise(tips):
        # The web is slack between the toes.
        mid = heel + ((a + b) / 2 - heel) * 0.86
        rows = [[heel + (q - heel) * t + Y * (r * 0.55 * (1 - t) + 0.0012) for q in (a, mid, b)] for t in (0.05, 0.55, 0.96)]
        grid(m, rows, np.stack([np.broadcast_to(tint(tone, k), (3, 3)) for k in (0.78, 0.98, 1.12)]))
    if far:
        return
    claw = "7a4a26"
    for tip in tips:
        path = [ankle + Y * r * 0.2, heel + (tip - heel) * 0.4 + Y * r * 0.75, heel + (tip - heel) * 0.86 + Y * r * 0.66, tip + Y * r * 0.15]
        m.pipe(path, [r * 1.05, r * 0.86, r * 0.62, r * 0.14], [tone, tint(tone, 1.06), claw, claw], 4, ref=Y)
    back = rot(yaw) @ X * -length * 0.3
    m.pipe([ankle, ankle + back * 0.6 - Y * ankle[1] * 0.3, V(ankle[0], 0.001, ankle[2]) + back], [r * 0.8, r * 0.55, r * 0.12], [tone, tone, claw], 4, ref=Y)


def goose(m, bend, look, *, gape=0.0, far=False):
    """One white goose. bend lists the neck from the breast up, look turns the head and gape opens the bill."""
    white, warm, cool = "fff3df", "fffdf4", "bfae9f"
    skull = V(*bend[-1])
    R = rot(look[0]) @ rot(look[1], Z)
    form = [
        ball((-0.045, 0.226, 0), (0.19, 0.1, 0.1), rot(-5, Z)),
        ball((0.078, 0.208, 0), (0.1, 0.098, 0.093)),
        ball((-0.075, 0.162, 0), (0.12, 0.058, 0.074)),
        ball((-0.2, 0.252, 0), (0.082, 0.036, 0.058), rot(-20, Z)),
        ball(skull, (0.061, 0.048, 0.045), R),
        ball(skull + R @ V(0.012, 0.018, 0), (0.04, 0.036, 0.034), R),
        ball(skull + R @ V(0.042, -0.008, 0), (0.032, 0.027, 0.028), R),
    ]
    neck = catmull([*bend[:-1], skull + R @ V(-0.024, -0.012, 0)], 2)
    size = np.interp(np.linspace(0, 1, len(neck)), [0, 0.25, 0.6, 1], [0.048, 0.029, 0.021, 0.0205])
    form += [bone(a, b, r, q) for (a, r), (b, q) in pairwise(zip(neck, size))]
    for s in BOTH:
        form += [
            ball((-0.062, 0.238, s * 0.082), (0.135, 0.055, 0.03), rot(-6, Z)),
            bone((-0.02, 0.165, s * 0.052), (-0.026, 0.128, s * 0.056), 0.045, 0.02),
            ball(skull + R @ V(0.02, -0.014, s * 0.021), (0.032, 0.027, 0.024), R),
        ]

    def down(p, n):
        up = n[:, 1] * 0.5 + 0.5
        c = lay(ramp(up, [(0, cool), (0.4, "ecdcc6"), (0.7, white), (1, white)]), warm, 0.7 * smooth(0.3, 1, n[:, 1]))
        # A little straw colour on the crown and breast.
        c = lay(c, "f6d9a4", 0.3 * smooth(0.055, 0.02, np.linalg.norm(p - (skull + R @ V(0.03, 0.03, 0)), axis=1)))
        return c * (1 + 0.03 * mottle(p, 26, 7))[:, None]

    pelt = hide(m, form, 200 if far else 740, down, soft=0.014, keep=lambda p: 1 + (1.2 if far else 2.2) * smooth(0.075, 0.05, np.linalg.norm(p - skull, axis=1)))
    field = pelt[0]
    for s in BOTH:
        at, back, rise = (-0.066, 0.241, 0.087), (-0.15, 0.014, -0.027), (0.006, 0.054, -0.016)
        rows = [
            (7, ((-0.1, -0.5), (-0.1, 0.5)), ((0.62, -0.56), (1.16, 0.3)), 0.043, "flight", (0.001, 0.004), 0.1),
            (6, ((-0.62, -0.66), (-0.6, 0.6)), ((0.05, -0.8), (0.5, 0.52)), 0.047, "covert", (0.001, 0.007), 0.08),
            (5, ((-1.04, -0.54), (-1.0, 0.54)), ((-0.42, -0.78), (-0.08, 0.64)), 0.057, "small", (-0.004, 0.0095), 0.04),
        ]
        if far:
            rows = [(2, ((-0.3, -0.3), (-0.3, 0.35)), ((0.8, -0.42), (1.18, 0.24)), 0.085, "flight", (0.002, 0.006), 0.08), (2, ((-1.0, -0.3), (-1.0, 0.3)), ((0.0, -0.52), (0.4, 0.3)), 0.09, "covert", (-0.004, 0.012), 0.04)]
        folded(m, field, s, at, back, rise, 0.028, rows)
        foot = V(0.004, 0.012, s * 0.058)
        tone = "e58a26"
        if far:
            m.pipe([(-0.02, 0.14, s * 0.056), foot], [0.013, 0.011], tint(tone, 0.95), 4, ref=X, caps=False)
        else:
            shank(m, [(-0.022, 0.14, s * 0.055), (-0.026, 0.096, s * 0.056), (-0.008, 0.05, s * 0.057), foot], [0.017, 0.0145, 0.0112, 0.0125], tint(tone, 0.97), n=6)
        webbed(m, foot, tone, 0.092, 0.0105, yaw=-s * 7, far=far)
        eye_at = land(field, skull + R @ V(0.024, 0.017, s * 0.2), skull + R @ V(0.02, 0.013, 0), -0.0016 if not far else 0.0012)
        if far:
            w = R @ unit(V(0.32, 0.16, s))
            u = unit(np.cross(Y, w))
            m.face([eye_at + (u * cos(a) + np.cross(w, u) * sin(a)) * 0.0125 for a in np.arange(5) * tau / 5], "2a1f22", w, norm=w)
        else:
            eye(m, eye_at, R @ V(0.32, 0.16, s), 0.0112, "ee9a35", n=10, front=R @ X)
            # Furrows run down the side of the neck.
            for k in range(4):
                t = np.linspace(0.92 - 0.1 * (k % 2), 0.42 + 0.07 * k, 4)
                c = np.column_stack([np.interp(t, np.linspace(0, 1, len(neck)), neck[:, i]) for i in range(3)])
                a = (0.35 + 0.42 * k) + 0.5 * (1 - t)
                stripe(m, field, [q + V(cos(b), 0, s * sin(b)) * 0.05 for q, b in zip(c, a)], [0.0005, 0.0038, 0.0034, 0.0005], "dcc9b2", 0.0016, 2)
    # Tail feathers, tilted up.
    for k in (0, 1, -1) if far else (0, 1, -1, 2, -2, 3, -3):
        z = 0.017 * k * (1.7 if far else 1)
        start = V(-0.2, 0.262, z * 0.7)
        feather(m, [start, start + V(-0.03, 0.008, z * 0.3), start + V(-0.066 + 0.004 * abs(k), 0.024 - 0.003 * abs(k), z * 0.75)], 0.045 if far else 0.036, "covert", V(0.25, 1, 0.12 * k), field=field, gap=(-0.004, 0.003 + 0.001 * (3 - abs(k))), cup=0.1, hug=None)
    # Bill, with a dark grin line.
    n = 5 if far else 8
    o = skull + R @ V(0.052, -0.006, 0)
    sections = [(0, 0.006, 0.0275, 0.031, 0.007), (0.026, 0.002, 0.026, 0.0225, 0.006), (0.056, -0.0065, 0.0205, 0.0145, 0.005), (0.08, -0.012, 0.0155, 0.0105, 0.0045), (0.0935, -0.0155, 0, 0, 0)]
    if far:
        sections = sections[::2]
    loft(m, [o + R @ V(x, y, 0) for x, y, *_ in sections], [q[2:] for q in sections], ["cf7a1c", "f0952c", "f7a63c", "f3a548", "f8d3a0"][:: 2 if far else 1], n, side=R @ Z)
    J = R @ rot(-gape, Z)
    lower = [(0, -0.009, 0.0225, 0.008, 0.0125), (0.032, -0.0105, 0.0195, 0.007, 0.0095), (0.062, -0.0145, 0.014, 0.006, 0.007), (0.078, -0.0165, 0, 0, 0)]
    if far:
        lower = lower[::3]
    loft(m, [o + J @ V(x, y, 0) for x, y, *_ in lower], [q[2:] for q in lower], ["a85a14", "d67e20", "dd8a2c", "e2943a"][:: 3 if far else 1], n, side=R @ Z)
    if not far:
        for s in BOTH:
            w = R @ unit(V(0, 0.72, s))
            u = R @ X
            m.face([o + R @ V(0.034, 0.0135, s * 0.0175) + (u * cos(a) * 0.006 + np.cross(w, u) * sin(a) * 0.0026) + w * 0.0006 for a in np.arange(6) * tau / 6], "8f4d14", w, norm=w)
        if gape:
            m.face([o + R @ V(0.004, -0.006, -0.016), o + R @ V(0.004, -0.006, 0.016), o + J @ V(0.058, -0.0085, 0.005), o + J @ V(0.058, -0.0085, -0.005)], ["8e3b38", "8e3b38", "d8766a", "d8766a"], R @ Y)


def geese(far=False):
    """Three on the bank: one on watch, one glancing back and one telling somebody off."""
    m = Stock(
        soft=70,
        ao=0.05,
        rough=0.86,
        both=True,
        paint=Sheet(
            flight=(38, 104, plume("ddd0c2", "fffaf0", root="b3a392", shaft="fff6e6", seed=1, edge=0.17)),
            covert=(44, 76, plume("ece0d0", "fffcf4", root="c2b3a2", shaft="fff8ec", seed=2, barbs=14, edge=0.17)),
            small=(44, 60, plume("f4e8d7", "fffdf6", root="fbeedb", shaft="fffaf0", seed=3, barbs=11, edge=0.17)),
            eye=(40, 40, gaze("5d87a6", "ee9a35", droop=0.66)),
        ),
    )
    poses = [
        ((-0.39, -0.179), 41, [(0.088, 0.25, 0), (0.132, 0.33, 0), (0.126, 0.41, 0), (0.15, 0.492, 0)], (14, 4), 0),
        ((0.013, 0.216), 78, [(0.088, 0.25, 0), (0.137, 0.318, -0.004), (0.128, 0.386, -0.012), (0.142, 0.462, -0.018)], (46, -4), 0),
        ((0.341, -0.184), -21, [(0.09, 0.25, 0), (0.146, 0.316, 0), (0.158, 0.396, 0), (0.172, 0.472, 0)], (-8, 13), 19),
    ]
    for (x, z), angle, bend, look, gape in poses:
        bird = Mesh(paint=m.paint)
        goose(bird, bend, look, gape=gape, far=far)
        m.put(bird, V(x, 0, z), rot(angle - 90))
    return m


# Duckling


def duckling(far=False):
    """Yellow down, a brown cap and an eye stripe. It floats, with the waterline at Y = 0."""
    yellow, pale, brown, soot = "fbd24e", "fff0a0", "74503a", "472d27"
    lo, hi = (-0.084, -0.024), (0.076, 0.112)

    def coat(x, y):
        c = lay(ramp(y, [(-0.022, "e9b53a"), (0.012, yellow), (0.05, "fddb62"), (0.09, yellow)]), pale, 0.5 * smooth(0.024, 0.004, np.hypot((x - 0.03) * 0.8, y - 0.024)))
        fuzz = 0.0013 * mottle(np.stack([x, y, 0 * x], axis=-1), 330, 3)
        # The cap runs over the crown and down the nape, then widens over the back.
        cap = smooth(-0.0007, 0.0007, y + fuzz - np.interp(x, [0.0, 0.0125, 0.03, 0.052, 0.066], [0.05, 0.081, 0.094, 0.0975, 0.092]))
        nape = smooth(0.0007, -0.0007, x + fuzz - np.interp(y, [0.04, 0.052, 0.07, 0.082], [0.026, 0.0215, 0.0145, 0.0118])) * smooth(0.036, 0.042, y)
        back = smooth(-0.0007, 0.0007, y + fuzz - np.interp(x, [-0.084, -0.05, -0.012, 0.012, 0.024], [0.024, 0.027, 0.033, 0.0375, 0.05])) * smooth(0.029, 0.024, x)
        dark = np.maximum(np.maximum(cap, nape), back)
        c = lay(c, lay(ramp(y, [(0.02, soot), (0.045, brown), (0.11, "84604a")]), soot, 0.35 * smooth(0.05, 0.03, x) * (y > 0.05)), dark)
        for a, b, r in ((-0.05, 0.0375, 0.0082), (0.001, 0.0405, 0.0068)):
            c = lay(c, "f6cd55", smooth(1.1, 0.9, np.hypot((x - a) / 1.15, y - b) / r + 60 * fuzz))
        # The stripe through the eye, thicker behind it.
        line = y - np.interp(x, [0.012, 0.03, 0.052, 0.071], [0.0815, 0.0852, 0.0832, 0.0765])
        wide = np.interp(x, [0.01, 0.024, 0.05, 0.062, 0.072], [0.0024, 0.0027, 0.0024, 0.0013, 0.0008])
        c = lay(c, soot, smooth(1.25, 0.85, (np.abs(line) + 0.4 * fuzz) / wide))
        c = lay(c, "e79a4a", 0.35 * smooth(0.009, 0.002, np.hypot(x - 0.05, y - 0.07)))
        # A stubby folded wing.
        r = np.hypot((x + 0.01 + (y - 0.026) * 0.4) / 0.027, (y - 0.0265) / 0.0118) + 12 * fuzz
        c = lay(c, "d59a3c", 0.75 * smooth(1.22, 1.02, r))
        return lay(c, ramp(x, [(-0.036, soot), (0.0, "8a6146"), (0.018, "b5823f")]), smooth(1.0, 0.86, r))

    def flow(x, y):
        if 0.076 < y < 0.0905 and x > 0.01:
            return -1, 0.03
        return (-0.5, -1) if y > 0.045 and x > 0.02 else (-1, -0.25)

    m = Stock(
        soft=70,
        ao=0.012,
        rough=0.92,
        both=True,
        paint=Sheet(
            side=(188, 164, flank(lo, hi, coat, count=950, length=0.0075, width=0.9, flow=flow, spread=0.075)),
            down=(24, 44, plume("f6c945", "ffe98c", root=yellow, shaft="ffe06a", edge=0.3, barbs=9, seed=1)),
            wing=(28, 48, plume("6d4c38", "dba74a", root="7c573f", shaft="8d6a4d", edge=0.2, barbs=10, seed=2)),
            eye=(44, 44, gaze("5a3a28", soot, droop=0.72, size=0.66)),
        ),
    )
    form = [
        ball((-0.014, 0.0145, 0), (0.058, 0.0345, 0.0345)),
        ball((0.027, 0.0175, 0), (0.034, 0.034, 0.0305)),
        ball((-0.057, 0.031, 0), (0.0205, 0.0155, 0.018), rot(-30, Z)),
        bone((0.034, 0.034, 0), (0.04, 0.066, 0), 0.0205, 0.0185),
        ball((0.04, 0.0805, 0), (0.0305, 0.0275, 0.026)),
    ]
    for s in BOTH:
        form.append(ball((0.052, 0.07, s * 0.0105), (0.0165, 0.0145, 0.0135)))
        form.append(ball((-0.012, 0.0255, s * 0.0275), (0.028, 0.013, 0.0105), rot(-14, Z)))

    pelt = hide(m, form, 210 if far else 1000, daylight, soft=0.0055, keep=lambda p: 1 + 1.6 * smooth(0.05, 0.062, p[:, 1]), uv=m.paint.side("side", lo, hi))
    field = pelt[0]
    for s in BOTH:
        at = land(field, (0.066, 0.086, s * 0.08), (0.052, 0.0832, 0), -0.0004)
        if far:
            dab(m, field, at, 0.0058, "2a1b1a", 0.0012, 6)
            continue
        eye(m, at, V(0.42, 0.14, s), 0.0068, "efc24c", n=12)
        for k, (y, end) in enumerate(((0.0215, -0.041), (0.0262, -0.0475), (0.0308, -0.0455))):
            feather(m, [(-0.021, y + 0.001, s * 0.036), (-0.032, y, s * 0.036), (end, y + 0.002, s * 0.034)], 0.0098, "wing", V(0, 0.25, s), field=field, gap=(-0.0014, 0.0012 + 0.0004 * k), cup=0.12)
    if not far:
        for k in (-2, 2, -1, 1, 0):
            a = V(-0.066, 0.037 - 0.001 * abs(k), 0.0036 * k)
            feather(m, [a, a + V(-0.008, 0.004, 0.0012 * k), a + V(-0.0125 + 0.001 * abs(k), 0.0125 - 0.0012 * abs(k), 0.0026 * k)], 0.0098, "wing" if k % 2 else "down", V(0.5, 1, 0.1 * k), shape=POINTED, cup=0.12)
        for k in (-1, 1, 0):
            a = V(0.034 + 0.002 * k, 0.1055, 0.0022 * k)
            feather(m, [a, a + V(-0.004, 0.0045, 0.001 * k), a + V(-0.0105, 0.0058 + 0.0006 * k, 0.004 * k)], 0.0058, "wing", V(0.6, 1, 0), shape=POINTED, cup=0.1)
    n = 5 if far else 9
    bill = [(0.0625, 0.0762, 0.0098, 0.0092, 0.003), (0.075, 0.0732, 0.0095, 0.0056, 0.0024), (0.087, 0.0702, 0.0108, 0.0036, 0.002), (0.0965, 0.0694, 0.0088, 0.0024, 0.0015), (0.101, 0.0688, 0, 0, 0)]
    under = [(0.062, 0.0688, 0.0085, 0.003, 0.0042), (0.078, 0.0672, 0.0082, 0.002, 0.0026), (0.0915, 0.0668, 0.0072, 0.0014, 0.0018), (0.0965, 0.067, 0, 0, 0)]
    if far:
        bill, under = bill[::2], under[::3]
    loft(m, [(x, y, 0) for x, y, *_ in bill], [q[2:] for q in bill], ["a55f2e", "d07d3a", "db8a45", "c77539", "8a5232"][:: 2 if far else 1], n)
    loft(m, [(x, y, 0) for x, y, *_ in under], [q[2:] for q in under], ["8f4f28", "b56a33", "bd7238", "a55f2e"][:: 3 if far else 1], n)
    if not far:
        for s in BOTH:
            w = unit(V(0.25, 1, s * 0.5))
            u = unit(np.cross(w, V(0, 0, 1)))
            m.face([V(0.0745, 0.0777, s * 0.0046) + u * 0.0021 * cos(a) + np.cross(w, u) * 0.0009 * sin(a) for a in np.arange(6) * tau / 6], "6b3a22", w, norm=w)
    return m

# Swallow

VANE = ((0, 0.55), (0.35, 0.95), (0.74, 1.0), (0.93, 0.6), (1, 0.12))
SHOULDER, WRIST = V(0, 0.028, 0.014), V(0, 0.096, 0.121)
BEAT = 2.4


def wingbeat(t, lag):
    """Three beats, a glide, then two. Degrees below the soaring pose at the shoulder, or at the wrist with a lag."""
    angle = 0.0
    for start, period, count in ((0.25, 0.1583, 3), (1.375, 0.1833, 2)):
        a, b = start - 0.045, start + period * count + 0.035
        ease = float(smooth(a - 0.012, a + 0.022, t) * smooth(b + 0.03, b - 0.022, t))
        angle += ease * (13.3 - (18.7 if not lag else 17.6) * cos(tau * (t - start) / period - lag))
    return angle


class Flier(Stock):
    """A bird whose wings bend at the shoulder and the wrist. The hand rides on the arm."""

    def glb(self, name):
        self.shade()
        data = Mesh.glb(self, name, clip_name=name)
        if not self.joints:
            return data
        doc, body = split(data)
        spot = {n["name"]: i for i, n in enumerate(doc["nodes"])}
        for hand, _, pivot, _ in [(label, *rest) for _, label, *rest in [(j[0], j[1], j[1], j[2], j[3]) for j in self.joints] if "primaries" in label]:
            arm = hand.replace("primaries", "wing")
            root = next(j[2] for j in self.joints if j[1] == arm)
            doc["nodes"][spot[hand]]["translation"] = [round(float(q), 6) for q in pivot - root]
            doc["nodes"][spot[arm]]["children"] = [spot[hand]]
            doc["nodes"][0]["children"].remove(spot[hand])
        return join(doc, body)


def flat(m, side, points, width, cell, height, *, shape=ROUND, tone=1.0):
    """A feather on the level wing. points give (forward, outward)."""
    feather(m, [(x, height + 0.0012 * i, side * r) for i, (x, r) in enumerate(points)], width, cell, Y, shape=shape, tone=tone, cup=0.05)


def spread_wing(side, sheet):
    """An open wing laid level, in two parts that each hinge on their own origin."""
    arm, hand = Mesh(paint=sheet), Mesh(paint=sheet)
    span = np.linalg.norm(WRIST - SHOULDER)

    def edge(r):
        return np.interp(r, [0, 0.035, 0.075, 0.105, span], [0.044, 0.061, 0.066, 0.06, 0.046])

    for i in range(9):
        r = 0.004 + i * (span - 0.012) / 8
        back = np.interp(r, [0, 0.05, span], [-0.062, -0.056, -0.053]) - 0.002 * (i % 2)
        flat(arm, side, [(edge(r) - 0.02, r), (0.0, r + 0.001), (back, r + 0.004)], 0.0215, "vane", 0.0004 + 0.00045 * (8 - i), tone=1 + 0.05 * (i % 2))
    for i in range(8):
        r = 0.003 + i * (span - 0.006) / 7
        flat(arm, side, [(edge(r) - 0.01, r), (edge(r) - 0.036, r + 0.001), (edge(r) - 0.062, r + 0.003)], 0.0235, "covert", 0.0036 + 0.0004 * (7 - i))
    for i in range(7):
        r = 0.004 + i * (span - 0.004) / 6
        flat(arm, side, [(edge(r) + 0.001, r), (edge(r) - 0.016, r), (edge(r) - 0.032, r + 0.002)], 0.0265, "small", 0.0056 + 0.0004 * (6 - i))
    r = np.linspace(-0.004, span, 7)
    blue = "28446f"
    arm.pipe([(edge(q) - 0.0015, 0.0034, side * q) for q in r], np.interp(r, [0, span], [0.0056, 0.0044]), blue, 7, ref=Y)
    lining = [[(edge(q) - 0.052 * k, -0.0012 - 0.0014 * (k < 0.1) + 0.0006 * k, side * q) for k in (0.02, 0.5, 1.0)] for q in np.linspace(0.004, span, 6)]
    grid(arm, lining if side > 0 else lining[::-1], V(255, 255, 255), arm.paint.at("lining", np.linspace(-1, 1, 6)[:, None], np.array([0.0, 0.5, 1.0])))
    # Primaries fan out from the wrist. The outermost makes the leading edge.
    tips = ((-0.056, 0.011), (-0.068, 0.024), (-0.08, 0.038), (-0.0915, 0.052), (-0.1015, 0.0655), (-0.1085, 0.078), (-0.112, 0.0885), (-0.1125, 0.0965))
    for i, (x, o) in enumerate(tips):
        f = i / 7
        a = V(0.03 - 0.004 * f, 0.0015 + 0.011 * f)
        mid = V(*[(a[k] + (x, o)[k]) / 2 for k in (0, 1)]) + V(0.012, 0.0125) * f**1.4
        flat(hand, side, [a, mid, (x, o)], 0.0205 - 0.006 * f, "vane", 0.0003 + 0.0005 * (7 - i), shape=VANE, tone=1 + 0.05 * (i % 2))
    for i in range(5):
        f = i / 4
        a = V(0.041 - 0.003 * f, 0.001 + 0.006 * f)
        b = V(-0.012 - 0.004 * f, 0.007 + 0.042 * f**1.15)
        flat(hand, side, [a, (a + b) / 2 + V(0.004, 0.006) * f, b], 0.0205 - 0.003 * f, "covert", 0.0042 + 0.0004 * (4 - i))
    lead = [(0.0455, 0.0034, side * -0.003), (0.0365, 0.0034, side * 0.0145), (0.0205, 0.0031, side * 0.0325), (-0.004, 0.0028, side * 0.05), (-0.034, 0.0024, side * 0.066)]
    hand.pipe(lead, [0.0042, 0.0041, 0.0034, 0.0024, 0.0008], blue, 7, ref=Y)
    lining = [[(np.interp(q, [0, 0.0145, 0.036], [0.044, 0.036, 0.018]) - (0.05 - 0.55 * q) * k, -0.0012 + 0.0006 * k, side * (q + 0.008 * k * q / 0.036)) for k in (0.02, 0.5, 1.0)] for q in np.linspace(0.0, 0.036, 4)]
    grid(hand, lining if side > 0 else lining[::-1], V(255, 255, 255), hand.paint.at("lining", np.linspace(-1, 1, 4)[:, None], np.array([0.0, 0.5, 1.0])))
    return arm, hand


def swallow(pose="soar"):
    """A blue swallow with a rust face, a pale belly and long tail streamers."""
    blue, night, buff, rust = "233d66", "16223f", "f2dcb6", "b9502c"
    lo, hi = (-0.094, -0.003), (0.098, 0.062)

    def coat(x, y):
        fuzz = 0.0011 * mottle(np.stack([x, y, 0 * x], axis=-1), 330, 5)
        c = ramp(y, [(0.014, night), (0.027, blue), (0.037, "294772"), (0.046, "3c5d8c"), (0.053, "2c4a77"), (0.06, blue)])
        c = lay(c, night, 0.5 * smooth(-0.045, -0.085, x))
        belly = smooth(0.001, -0.001, y + fuzz - np.interp(x, [-0.094, -0.06, 0.0, 0.03, 0.05], [0.028, 0.0215, 0.0165, 0.018, 0.013]))
        c = lay(c, ramp(x, [(-0.08, "e2b98a"), (-0.02, buff), (0.05, "f8e8cc")]), belly)
        # A dark band closes the rust bib.
        band = smooth(0.0012, -0.0012, np.abs(x + 0.35 * (y - 0.02) - 0.0475 + fuzz) - 0.0052) * smooth(0.031, 0.027, y)
        bib = smooth(-0.001, 0.001, x + 0.35 * (y - 0.02) - 0.052 + fuzz) * smooth(0.0318, 0.0298, y + fuzz)
        brow = smooth(-0.0008, 0.0008, x - 0.0835 + fuzz) * smooth(0.032, 0.034, y)
        c = lay(lay(c, ramp(y, [(0.012, "a5432a"), (0.032, rust), (0.045, "d3713c")]), np.maximum(bib, brow)), night, band)
        # Dark lores between the bill and the eye.
        return lay(c, "141a30", smooth(1.15, 0.85, np.hypot((x - 0.083) / 0.0135, (y - 0.0365) / 0.0042) + 60 * fuzz))

    sheet = Sheet(
        side=(208, 74, flank(lo, hi, coat, count=520, length=0.0085, width=0.9, spread=0.08, seed=4)),
        vane=(30, 104, plume("1f2f4d", "647f9f", root=night, shaft="38547c", edge=0.12, seed=1, tip=0.1)),
        covert=(32, 60, plume("253f6a", "5f80aa", root=night, shaft="41618f", edge=0.15, barbs=12, seed=2, tip=0.18)),
        small=(32, 40, plume("2b4a79", "6787b0", root=blue, shaft="476898", edge=0.16, barbs=9, seed=3, tip=0.2)),
        stream=(28, 104, plume("1d2c49", "5f7b9e", root=blue, shaft="38547c", edge=0.12, seed=6, tip=0.08, bar=("f4e7cf", 0.5, 0.68))),
        lining=(96, 48, scallops("dcc39b", "f3e3c2", "9c835f", rows=4, across=11, ground="1c2b47")),
        eye=(36, 36, gaze("4a3026", night, droop=0.74, size=0.7)),
    )
    m = Flier(soft=70, ao=0.012, rough=0.7, both=True, paint=sheet)
    form = [
        ball((-0.004, 0.0235, 0), (0.066, 0.0205, 0.0215)),
        ball((0.03, 0.022, 0), (0.037, 0.0225, 0.0225)),
        bone((-0.035, 0.0265, 0), (-0.078, 0.0315, 0), 0.0135, 0.0052),
        ball((0.067, 0.0345, 0), (0.0245, 0.021, 0.0195)),
        ball((0.08, 0.0325, 0), (0.0135, 0.0125, 0.0125)),
    ]

    field = hide(m, form, 760, daylight, soft=0.005, keep=lambda p: 1 + 1.6 * smooth(0.045, 0.06, p[:, 0]), uv=sheet.side("side", lo, hi))[0]
    for s in BOTH:
        eye(m, land(field, (0.092, 0.044, s * 0.06), (0.0745, 0.0372, 0), -0.0004), V(0.45, 0.22, s), 0.0052, "2a3557", n=11)
        # Tail feathers: short in the middle, with one long streamer at each edge.
        for i, (x, y, z, w) in enumerate(((-0.097, 0.0335, 0.004, 0.013), (-0.102, 0.034, 0.0115, 0.013), (-0.109, 0.0345, 0.019, 0.013), (-0.119, 0.0355, 0.0268, 0.0125), (-0.163, 0.04, 0.044, 0.011))):
            a = V(-0.05, 0.032, s * 0.0018 * i)
            b = V(x, y, s * z)
            feather(m, [a, a + (b - a) * 0.52 + V(0, 0.0004, s * (0.0012 + 0.0008 * i)), b], w, "stream", Y, shape=((0, 0.4), (0.3, 0.95), (0.62, 1.0), (0.84, 0.42), (1, 0.05)) if i == 4 else VANE, tone=1 + 0.05 * (i % 2), cup=0.06)
    bill = [(0.087, 0.0335, 0.0082, 0.0055, 0.0008), (0.0965, 0.0322, 0.0054, 0.0038, 0.0006), (0.1045, 0.0305, 0.0026, 0.0022, 0.0004), (0.109, 0.0288, 0, 0, 0)]
    under = [(0.087, 0.0305, 0.0078, 0.0006, 0.0042), (0.0965, 0.0298, 0.005, 0.0004, 0.0028), (0.1052, 0.0288, 0, 0, 0)]
    loft(m, [(x, y, 0) for x, y, *_ in bill], [q[2:] for q in bill], ["2b2a38", "3a3a4c", "323242", "20202c"], 8)
    loft(m, [(x, y, 0) for x, y, *_ in under], [q[2:] for q in under], ["6b3a2c", "4a3338", "2b2a38"], 7)
    raise_arm, raise_hand = (-12.5, -38.5) if pose == "down" else (32.4, 12.0)
    for s, label in ((-1, "Port"), (1, "Starboard")):
        arm, hand = spread_wing(s, sheet)
        root = SHOULDER * V(1, 1, s)
        A, H = rot(-s * raise_arm, X), rot(-s * raise_hand, X)
        wrist = root + A @ V(0, 0, s * np.linalg.norm(WRIST - SHOULDER))
        for part, at, R, title, lag in ((arm, root, A, "wing", 0), (hand, wrist, H, "primaries", 1.2)):
            if pose == "flight":
                keys = [(t, 0, s * wingbeat(t, lag), 0) for t in np.linspace(0, BEAT, 145)]
                m.joint(len(m.faces), f"{label} {title}", at, keys)
            m.put(part, at, R)
    return m


# River fish


def fin(m, base, tips, cell, *, rows=3, bow=(0, 0, 0), tone=1.0):
    """A rayed fin stretched between two curves, bellying out by bow."""
    n = max(len(base), len(tips))
    a, b = (np.column_stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), np.array(q, float)[:, k]) for k in range(3)]) for q in (base, tips))
    t = np.linspace(0, 1, rows + 1)
    grid(m, [a + (b - a) * k + V(*bow) * sin(pi * k) for k in t], V(255, 255, 255) * tone, m.paint.at(cell, np.linspace(-1, 1, n), t[:, None]))


def river_fish():
    """A plump teal river fish with painted scales. It rests on its belly fins."""
    lo, hi = (-0.17, 0.0), (0.23, 0.156)
    night, teal, aqua, milk = "245463", "3d8896", "86d0cc", "e2f1dc"

    def coat(x, y):
        fuzz = 0.004 * mottle(np.stack([x, y, 0 * x], axis=-1), 60, 2)
        wave = 0.076 + 0.006 * np.sin(x * 21 + 0.6) + 0.02 * smooth(0.13, 0.22, x) - 0.004 * smooth(-0.06, -0.14, x)
        c = ramp(y - wave + fuzz, [(-0.07, milk), (-0.035, "b4e2d6"), (-0.008, aqua), (0.008, teal), (0.045, "2f7282"), (0.075, night)])
        # Scales from the gill to the tail.
        d, down, i = tiles((y - lo[1]) / (hi[1] - lo[1]) * 2 - 1, (0.112 - x) / 0.28, 17, 10)
        on = smooth(0.108, 0.092, x + 14 * (y - 0.078) ** 2) * smooth(-0.165, -0.14, x)
        mark = np.random.default_rng(3).uniform(-1, 1, i.max() + 1)[i]
        c = c * (1 + on * (0.05 * mark - 0.13 * smooth(0.45, 0.0, down)))[..., None]
        c = lay(c, "d8f3e4", 0.34 * on * smooth(0.22, 0.05, d) * smooth(0.02, 0.1, y))
        # Freckles along the back.
        rng = Random(12)
        for _ in range(26):
            a, b = rng.uniform(-0.12, 0.15), rng.uniform(0.092, 0.145)
            c = lay(c, night, 0.55 * smooth(1.2, 0.7, np.hypot(x - a, (y - b) * 1.1) / rng.uniform(0.0022, 0.0052)))
        # Gill plate, with a shaded slit behind it and a warm cheek.
        gill = x + 9 * (y - 0.076) ** 2 - 0.104
        c = lay(c, night, 0.72 * smooth(0.0042, 0.0004, np.abs(gill + 0.0012)) * smooth(0.02, 0.034, y) * smooth(0.132, 0.12, y))
        c = lay(c, "f3fae6", 0.35 * smooth(0.0045, 0.001, np.abs(gill - 0.0062)) * smooth(0.024, 0.04, y) * smooth(0.126, 0.112, y))
        c = lay(c, "f0a184", 0.42 * smooth(1.0, 0.25, np.hypot((x - 0.137) / 0.024, (y - 0.069) / 0.0165)))
        return lay(c, "f6f4dd", 0.3 * smooth(1.0, 0.2, np.hypot((x - 0.05) / 0.12, (y - 0.03) / 0.018)))

    def rays(u, v):
        s = (u + 1) / 2 * 9
        k = np.abs(s - np.floor(s) - 0.5) * 2
        c = ramp(v, [(0, "2b7482"), (0.5, "2f8c98"), (0.86, "5db6b6"), (1, "c9ece0")])
        c = lay(c, "1f5f6e", 0.5 * smooth(0.55, 1.0, k) * smooth(1.0, 0.7, v))
        return lay(c, "bfe8dc", 0.3 * smooth(0.3, 0.0, k))

    m = Stock(
        soft=70,
        ao=0.03,
        rough=0.7,
        both=True,
        paint=Sheet(side=(232, 94, flank(lo, hi, coat, count=240, length=0.02, width=0.8, spread=0.05, seed=5)), fin=(76, 60, rays), eye=(48, 48, gaze("dca94a", "2c5b68", droop=0.78, size=0.66))),
    )
    form = [
        ball((0.03, 0.0755, 0), (0.15, 0.0665, 0.055)),
        ball((0.115, 0.077, 0), (0.09, 0.057, 0.0505)),
        bone((-0.07, 0.077, 0), (-0.146, 0.0735, 0), 0.034, 0.0165),
        ball((0.185, 0.0885, 0), (0.0375, 0.0215, 0.0325)),
        ball((0.178, 0.061, 0), (0.037, 0.0195, 0.0295)),
    ]

    field = hide(m, form, 1000, daylight, soft=0.0065, keep=lambda p: 1 + 1.4 * smooth(0.12, 0.17, p[:, 0]), uv=m.paint.side("side", lo, hi))[0]
    for s in BOTH:
        eye(m, land(field, (0.175, 0.118, s * 0.1), (0.15, 0.106, 0), -0.0042), V(0.34, 0.24, s), 0.0205, "f4e2ba", n=16, wide=1.24)
        # The mouth turns up at the corner.
        stripe(m, field, [(0.226, 0.0745, 0.0), (0.217, 0.0735, s * 0.016), (0.198, 0.0725, s * 0.0275), (0.179, 0.0775, s * 0.034)], [0.0045, 0.0044, 0.0036, 0.0008], "23434f", 0.0009, 3)
        dab(m, field, (0.212, 0.0985, s * 0.0135), 0.0024, "23434f", 0.0009, 6)
        fin(m, [(0.088, 0.066, s * 0.0535), (0.084, 0.058, s * 0.055), (0.079, 0.05, s * 0.0545)], [(0.028, 0.071, s * 0.0665), (0.017, 0.058, s * 0.0725), (0.018, 0.044, s * 0.074), (0.03, 0.0325, s * 0.071), (0.05, 0.0275, s * 0.065)], "fin", bow=(0, 0, s * 0.006), tone=1.05)
        fin(m, [(0.052, 0.017, s * 0.021), (0.036, 0.0155, s * 0.021)], [(0.024, 0.002, s * 0.034), (0.013, 0.0, s * 0.036), (0.006, 0.0045, s * 0.033)], "fin", rows=2, tone=0.96)
    fin(m, [(0.062, 0.1375, 0), (0.03, 0.14, 0), (0.0, 0.139, 0), (-0.03, 0.133, 0), (-0.052, 0.125, 0)], [(0.04, 0.158, 0), (0.014, 0.1695, 0.0008), (-0.02, 0.1665, 0.0015), (-0.052, 0.158, 0.0008), (-0.078, 0.147, 0)], "fin", bow=(0, 0, 0.002))
    fin(m, [(-0.05, 0.034, 0), (-0.07, 0.0385, 0), (-0.09, 0.0435, 0)], [(-0.066, 0.011, 0), (-0.086, 0.0135, 0), (-0.103, 0.0235, 0)], "fin", rows=2)
    root = [(-0.139, y, 0) for y in np.linspace(0.0865, 0.0605, 9)]
    tail = [(-0.205, 0.1455, 0.003), (-0.2225, 0.139, 0.004), (-0.2165, 0.117, 0.003), (-0.203, 0.096, 0.001), (-0.193, 0.0735, 0), (-0.203, 0.052, 0.001), (-0.2165, 0.032, 0.003), (-0.2225, 0.0105, 0.004), (-0.205, 0.0035, 0.003)]
    for s in BOTH:
        fin(m, [(x, y, s * 0.0055) for x, y, _ in root], [(x, y, s * 0.0008 + z) for x, y, z in tail], "fin", rows=3, bow=(0, 0, s * 0.004), tone=1.0)
    return m


# Toy ducks. Painted wood, by one maker: a worn coat over pale lime, a turned
# red collar, cream wings with red brush marks and bead eyes.

LIME_WOOD, POPPY, CREAM = "e9c791", ("b8402f", "d8604a", "7e2a22"), ("fbe5ae", "fff3d0", "d9b06a")


def grained(c, along, across, amount=0.05, seed=2):
    """Let the grain show through paint, running along the first axis."""
    p = np.stack([np.asarray(along, float) * 5, np.asarray(across, float) * 46, 0 * np.asarray(along, float)], axis=-1)
    wave = mottle(p, 1.0, seed)
    line = smooth(0.62, 0.95, np.abs(np.sin(np.asarray(across, float) * 92 + 2.4 * wave + 5 * mottle(p * V(0.6, 0.2, 1), 1.0, seed + 1))))
    return c * (1 + amount * wave - amount * 1.1 * line)[..., None]


def lacquer(tone, lo, hi, *, worn=(), seed=0):
    """Paint on carved wood, seen from the side. worn holds (x, y, radius) where it has rubbed off."""
    base, lit, dark = tone

    def coat(x, y):
        t = (y - lo[1]) / (hi[1] - lo[1])
        size = hi[0] - lo[0]
        c = lay(ramp(t, [(0, dark), (0.3, base), (1, base)]), lit, 0.5 * smooth(0.55, 1, t))
        c = grained(c, x / size, y / size * 1.6, 0.045, seed)
        p = np.stack([x / size, y / size, 0 * x], axis=-1)
        rough = 0.3 * mottle(p * V(9, 22, 1), 1.0, seed + 4) + 0.16 * mottle(p * V(30, 60, 1), 1.0, seed + 5)
        for a, b, r in worn:
            d = np.hypot(x - a, y - b) / r + rough
            c = lay(c, dark, 0.35 * smooth(1.14, 1.0, d))
            c = lay(c, grained(np.broadcast_to(rgb(LIME_WOOD), c.shape), x / size, y / size * 1.6, 0.12, seed), smooth(1.0, 0.95, d))
        return c

    return coat


def wing_board(u, v):
    """A cream wing with a red border, three rows of brush marks and a small flower. The front is at u = 1."""
    y = v * 2 - 1
    r = np.hypot(u, y)
    c = lay(ramp(v, [(0, CREAM[1]), (0.4, CREAM[0]), (1, "ecca86")]), CREAM[1], 0.3 * smooth(0.6, 0.0, r))
    c = grained(c, u * 0.5, y * 0.32, 0.05, 6)
    wob = 0.012 * np.sin(9 * np.arctan2(y, u)) + 0.008 * np.sin(17 * np.arctan2(y, u) + 1)
    c = lay(c, POPPY[0], 0.92 * smooth(0.036, 0.018, np.abs(r - 0.82 + wob)))
    # Each mark is one curved stroke, thick in the middle, with its hollow towards the shoulder.
    for row, (x, marks) in enumerate(((-0.62, (0,)), (-0.42, (-0.5, 0.5)), (-0.2, (-1, 0, 1)), (0.03, (-1.5, -0.5, 0.5, 1.5)))):
        for k in marks:
            q, w = u - x - 0.12 * k * k * 0.4, y - k * 0.3
            turn = np.arctan2(w, -q)
            thick = 0.04 * np.maximum(np.cos(turn * 1.25), 0)
            c = lay(c, POPPY[0] if row % 2 == 0 else "d9893a", 0.93 * smooth(0.012, -0.004, np.abs(np.hypot(q, w) - 0.105) - thick) * (np.abs(turn) < 1.25))
    for k in range(5):
        a = k * tau / 5 + 0.3
        c = lay(c, POPPY[1], 0.95 * smooth(0.082, 0.062, np.hypot(u - 0.42 - 0.115 * np.cos(a), (y - 0.115 * np.sin(a)) * 0.8)))
    c = lay(c, "f0a93a", smooth(0.074, 0.052, np.hypot(u - 0.42, y * 0.8)))
    rub = r + 0.05 * mottle(np.stack([u * 9, y * 9, 0 * u], axis=-1), 1.0, 9)
    return lay(c, grained(np.broadcast_to(rgb(LIME_WOOD), c.shape), u * 0.5, y * 0.32, 0.09, 6), smooth(0.955, 0.985, rub))


def carved_wing(m, field, side, at, reach, high, lean, lift):
    """A teardrop board let into the flank, thickest in the middle."""
    n = 22
    a = np.arange(n) * tau / n
    c, s = np.cos(a), np.sin(a)
    # Round at the shoulder, drawn out to a point behind.
    x = np.where(c > 0, c * 0.72, c * 1.16) * reach
    y = s * high * (0.74 + 0.3 * c) - 0.18 * high * np.minimum(c, 0) ** 2
    R = rot(lean, Z)
    rows, uv = [], []
    for q, h in ((1.0, 0.1), (0.95, 0.72), (0.62, 1.0), (0.0, 1.1)):
        ring = []
        for i in range(n):
            p = V(*at, 0) + R @ V(x[i] * q, y[i] * q, 0)
            ring.append(land(field, (p[0], p[1], side), (p[0], p[1], 0), lift * h))
        rows.append(ring if side > 0 else ring[::-1])
        w = m.paint.at("wing", c * q, 0.5 - s * q / 2)
        uv.append(w if side > 0 else w[::-1])
    grid(m, rows, V(255, 255, 255), uv, wrap=True)


def duck_bill(m, sections, tone):
    """A broad wooden bill with a sawn mouth line. sections hold (x, y, half width, above, below)."""
    base, lit, dark = tone
    fine = catmull([q[:3] for q in sections], 2)
    sections = [(*q, *w) for q, w in zip(fine, catmull([(*q[3:], 0) for q in sections], 2)[:, :2])]
    path = [(x, y, 0) for x, y, *_ in sections]
    loft(m, path, [(w, hi, lo * 0.24) for _, _, w, hi, lo in sections], [dark, tint(dark, 1.15), base, base, base, lit, lit, "eeb98a", LIME_WOOD], 12)
    drop = sections[2][4] * 0.34
    loft(m, [(x - 0.004 * (i == len(path) - 1), y - drop, 0) for i, (x, y, _) in enumerate(path)], [(w * 0.93, hi * 0.05, lo) for _, _, w, hi, lo in sections], [tint(dark, 0.9), dark, dark, dark, tint(base, 0.85), tint(base, 0.9), tint(base, 0.94), "cf9a70", "cfa873"], 12)


def turned_ring(m, at, radius, height, tone, *, R=None, n=26):
    """A turned collar with a bead and a groove."""
    base, lit, dark = tone
    rows = [(0.72, 0.0, dark), (0.93, 0.03, dark), (0.985, 0.16, base), (1.0, 0.36, lit), (0.985, 0.55, base), (0.945, 0.62, dark), (0.965, 0.72, base), (0.94, 0.94, lit), (0.72, 1.0, base)]
    part = Mesh(paint=m.paint)
    Turned([(q * radius, h * height) for q, h, _ in rows]).draw(part, n, lambda a, s, p, w: np.stack([np.broadcast_to(rgb(t), (n, 3)) for *_, t in rows]) * (1 + 0.05 * mottle(p, 60, 3))[..., None])
    m.put(part, V(*at), R)


def rocker(m, side):
    """One red runner, bent from a plank, with worn edges and two pegs. It meets the ground where the old one did."""
    x = np.array([-0.246, -0.194, -0.14, -0.086, -0.032, 0.024, 0.078, 0.131, 0.185, 0.237])
    y = np.array([0.049, 0.028, 0.013, 0.003, 0.0, 0.003, 0.013, 0.028, 0.05, 0.077])
    base, lit, dark = POPPY
    path = np.column_stack((x, y))
    path = np.vstack([[-0.2505, 0.0555], path, [0.2425, 0.084]])
    along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    up = np.column_stack((-along[:, 1], along[:, 0]))
    b, w, h = 0.0045, 0.0175, 0.036
    shape = [(-w + b, 0), (w - b, 0), (w, b), (w, h - b), (w - b, h), (-w + b, h), (-w, h - b), (-w, b)]
    rows, tones = [], []
    for i, (p, u) in enumerate(zip(path, up)):
        end = i in (0, len(path) - 1)
        rows.append([V(*(p + u * (h / 2 + (q - h / 2) * (0.62 if end else 1))), side * 0.085 + z * (0.8 if end else 1)) for z, q in shape])
        k = 1 + 0.05 * sin(7 * i)
        # The bevels have rubbed back to pale wood.
        edge = [tint(LIME_WOOD, 0.92), tint(LIME_WOOD, 0.92)]
        tones.append([tint(dark, k), tint(dark, k), *[lay(rgb(base), LIME_WOOD, np.array(0.22 + 0.14 * sin(3 * i))) * k] * 2, tint(lit, k), tint(lit, k), *[tint(base, k)] * 2] if not end else edge * 4)
    grid(m, np.array(rows)[:, ::-1], np.array(tones)[:, ::-1], wrap=True)
    for row, d in ((rows[0], -1), (rows[-1], 1)):
        m.face(row, LIME_WOOD, X * d)
    # A cream line along the outside.
    z = side * (0.085 + w + 0.0006)
    line = [(p + u * h * 0.5) for p, u in zip(path[1:-1], up[1:-1])]
    for a, c in pairwise(range(len(line))):
        u0, u1 = up[a + 1] * 0.0022, up[c + 1] * 0.0022
        m.face([V(*(line[a] - u0), z), V(*(line[c] - u1), z), V(*(line[c] + u1), z), V(*(line[a] + u0), z)], CREAM[0], Z * side, norm=Z * side)
    for x0, y0 in ((-0.118, 0.0265), (0.094, 0.0345)):
        m.lathe(V(x0, y0, side * (0.085 + w - 0.001)), [(0.0098, 0.0, "c99a5e"), (0.0092, 0.0032, "f0d29c"), (0, 0.0042, "f0d29c")], 10, LIME_WOOD, axis=Z * side, caps=False)


def carved_duck():
    """A yellow duck on red rockers, with a turned collar between the body and the head."""
    lo, hi = (-0.3, 0.0), (0.2, 0.3)
    top_lo, top_hi = (-0.03, 0.18), (0.215, 0.42)
    body, crown = ("e2a23c", "f7c768", "a9661f"), ("f8c457", "ffe08c", "cf8f33")
    m = Stock(
        soft=62,
        ao=0.035,
        rough=0.72,
        paint=Sheet(
            body=(252, 154, lambda u, v: lacquer(body, lo, hi, worn=((-0.29, 0.285, 0.026), (-0.2, 0.165, 0.009), (0.045, 0.108, 0.012), (0.062, 0.092, 0.006), (-0.128, 0.205, 0.007)), seed=3)(lo[0] + (u + 1) / 2 * (hi[0] - lo[0]), hi[1] - v * (hi[1] - lo[1]))),
            head=(150, 147, lambda u, v: lacquer(crown, top_lo, top_hi, worn=((0.012, 0.33, 0.008), (0.022, 0.314, 0.005), (0.075, 0.362, 0.0065)), seed=8)(top_lo[0] + (u + 1) / 2 * (top_hi[0] - top_lo[0]), top_hi[1] - v * (top_hi[1] - top_lo[1]))),
            wing=(112, 72, wing_board),
            eye=(40, 40, gaze("2c2433", "221c2a", droop=1.4, size=0.86)),
        ),
    )
    form = [ball((-0.032, 0.152, 0), (0.2, 0.131, 0.117)), ball((0.075, 0.146, 0), (0.1, 0.118, 0.106)), ball((-0.205, 0.222, 0), (0.095, 0.034, 0.05), rot(-33, Z)), bone((0.075, 0.18, 0), (0.09, 0.232, 0), 0.095, 0.09)]
    field = hide(m, form, 620, daylight, soft=0.013, uv=m.paint.side("body", lo, hi))[0]
    head = [ball((0.092, 0.312, 0), (0.107, 0.1, 0.104)), ball((0.115, 0.295, 0), (0.09, 0.078, 0.092))]
    face = hide(m, head, 440, daylight, soft=0.012, uv=m.paint.side("head", top_lo, top_hi))[0]
    turned_ring(m, (0.088, 0.2145, 0), 0.113, 0.042, POPPY, R=rot(-11, Z), n=28)
    duck_bill(m, [(0.17, 0.284, 0.046, 0.036, 0.024), (0.203, 0.283, 0.056, 0.026, 0.02), (0.243, 0.2795, 0.0635, 0.018, 0.0165), (0.277, 0.2775, 0.0535, 0.0115, 0.012), (0.294, 0.2765, 0, 0, 0)], POPPY)
    for s in BOTH:
        carved_wing(m, field, s, (-0.055, 0.166), 0.128, 0.062, -9, 0.013)
        eye(m, land(face, (0.16, 0.345, s * 0.3), (0.12, 0.336, 0), -0.002), V(0.42, 0.18, s), 0.0165, CREAM[0], n=14)
        rocker(m, s)
    for x0, y0 in ((-0.118, 0.0265), (0.094, 0.0345)):
        m.cylinder((x0, y0, -0.07), (x0, y0, 0.07), 0.0105, "c99a5e", 8, caps=False)
    return m


def rocking_duck():
    """The smaller duck. Its rounded belly rocks on the table."""
    lo, hi = (-0.18, 0.0), (0.125, 0.235)
    coat = ("f5a93a", "ffcd6e", "b96c1e")

    def paint(u, v):
        x, y = lo[0] + (u + 1) / 2 * (hi[0] - lo[0]), hi[1] - v * (hi[1] - lo[1])
        c = lacquer(coat, lo, hi, worn=((-0.176, 0.131, 0.017), (0.052, 0.062, 0.0065), (0.061, 0.053, 0.0035), (0.028, 0.196, 0.0055), (-0.082, 0.102, 0.0045)), seed=5)(x, y)
        # Two fine rings where the lathe marked the neck.
        ring = y - 0.106 - 0.33 * (0.1 - x) + 0.0008 * np.sin(x * 160)
        for d, w, tone in ((0.0, 0.0042, POPPY[0]), (0.0085, 0.0014, CREAM[0]), (-0.0085, 0.0014, CREAM[0])):
            c = lay(c, tone, 0.95 * smooth(w + 0.0008, w - 0.0004, np.abs(ring - d)) * smooth(-0.004, 0.0, x))
        return c

    m = Stock(soft=62, ao=0.02, rough=0.72, paint=Sheet(body=(240, 186, paint), wing=(112, 72, wing_board), eye=(40, 40, gaze("2c2433", "221c2a", droop=1.4, size=0.86))))
    form = [
        ball((-0.024, 0.07, 0), (0.127, 0.0705, 0.0685)),
        ball((0.05, 0.075, 0), (0.056, 0.061, 0.0585)),
        ball((-0.124, 0.095, 0), (0.056, 0.0195, 0.034), rot(-31, Z)),
        bone((0.05, 0.095, 0), (0.057, 0.14, 0), 0.044, 0.04),
        ball((0.06, 0.17, 0), (0.058, 0.0575, 0.0575)),
    ]
    field = hide(m, form, 1040, daylight, soft=0.0068, uv=m.paint.side("body", lo, hi), keep=lambda p: 1 + 0.8 * smooth(0.11, 0.13, p[:, 1]))[0]
    duck_bill(m, [(0.1, 0.1655, 0.0225, 0.0165, 0.0125), (0.121, 0.1645, 0.0275, 0.0125, 0.0105), (0.146, 0.162, 0.031, 0.009, 0.0085), (0.167, 0.1605, 0.0255, 0.006, 0.006), (0.177, 0.16, 0, 0, 0)], POPPY)
    for s in BOTH:
        carved_wing(m, field, s, (-0.036, 0.0815), 0.08, 0.042, -10, 0.0075)
        eye(m, land(field, (0.1, 0.189, s * 0.2), (0.074, 0.1845, 0), -0.0012), V(0.42, 0.18, s), 0.0092, CREAM[0], n=14)
    return m


# Garrison horse

CHESTNUT = ("a9532f", "d68049", "672c1d")
HAIR, LEATHER, BRASS = ("40272b", "7a4c3c", "27171c"), ("6e3626", "a9623b", "40201b"), ("dda33a", "ffd87c", "97651f")


def horse_form():
    """The horse down to its knees and hocks."""
    slope = rot(-35, Z)
    form = [
        ball((-0.03, 1.05, 0), (0.45, 0.28, 0.258)),
        ball((0.33, 1.04, 0), (0.22, 0.265, 0.195)),
        ball((0.13, 1.2, 0), (0.31, 0.175, 0.13), rot(-4, Z)),
        ball((-0.32, 1.13, 0), (0.28, 0.2, 0.2)),
        ball((-0.5, 1.125, 0), (0.235, 0.235, 0.188)),
        # Neck, deep at the shoulder and arched along the crest.
        ball((0.39, 1.25, 0), (0.215, 0.31, 0.135), rot(-28, Z)),
        ball((0.51, 1.5, 0), (0.165, 0.27, 0.098), rot(-26, Z)),
        ball((0.545, 1.66, 0), (0.125, 0.165, 0.076), rot(-38, Z)),
        # Head: a long wedge from the cheek to the lips.
        ball((0.675, 1.745, 0), (0.098, 0.092, 0.082)),
        ball((0.755, 1.728, 0), (0.09, 0.066, 0.078), slope),
        bone((0.755, 1.66, 0), (1.045, 1.477, 0), 0.1, 0.05),
        ball((0.9, 1.578, 0), (0.12, 0.083, 0.056), slope),
        ball((1.02, 1.5, 0), (0.075, 0.06, 0.045), slope),
        ball((1.05, 1.436, 0), (0.036, 0.02, 0.031), slope),
    ]
    for s in BOTH:
        form += [
            ball((0.33, 1.05, s * 0.118), (0.14, 0.245, 0.1), rot(17, Z)),
            ball((0.46, 0.98, s * 0.09), (0.092, 0.12, 0.085)),
            ball((-0.485, 1.045, s * 0.115), (0.195, 0.255, 0.112), rot(-16, Z)),
            ball((-0.47, 0.86, s * 0.145), (0.125, 0.17, 0.085), rot(-28, Z)),
            ball((0.8, 1.716, s * 0.05), (0.042, 0.026, 0.026), slope),
            ball((0.76, 1.625, s * 0.05), (0.088, 0.09, 0.044)),
            ball((1.068, 1.499, s * 0.028), (0.026, 0.02, 0.014), slope),
            bone((0.4, 0.92, s * 0.158), (0.4 + 0.012 * s, 0.7, s * 0.166), 0.088, 0.058),
            bone((0.4 + 0.012 * s, 0.7, s * 0.166), (0.4 + 0.029 * s, 0.535, s * 0.167), 0.054, 0.034),
            ball((0.4 + 0.032 * s, 0.505, s * 0.167), (0.043, 0.048, 0.041)),
            bone((-0.52, 0.78, s * 0.158), (-0.632 + 0.035 * s, 0.6, s * 0.166), 0.085, 0.043),
            bone((-0.632 + 0.035 * s, 0.6, s * 0.166), (-0.668 + 0.04 * s, 0.53, s * 0.167), 0.04, 0.035),
            ball((-0.672 + 0.04 * s, 0.525, s * 0.167), (0.048, 0.052, 0.039), rot(20, Z)),
        ]
    return form


def strands(tone, seed=0):
    """Paint for a lock of hair."""
    base, lit, dark = tone

    def paint(u, v):
        x = u + 0.1 * np.sin(v * 7 + 2 * u)
        p = np.stack([x * 5.5, v * 1.3, 0 * u], axis=-1)
        w = mottle(p, 1.0, seed) + 0.5 * mottle(p * V(2.6, 1, 1), 1.0, seed + 1)
        c = ramp(v, [(0, dark), (0.25, base), (0.75, base), (1, dark)])
        c = lay(c, lit, 0.6 * smooth(0.05, 0.9, w) * smooth(0, 0.25, v) * smooth(1.05, 0.7, v))
        return lay(c, dark, 0.75 * smooth(-0.1, -0.8, w) + 0.4 * smooth(0.75, 1, np.abs(u)))

    return paint


LOCK = ((0, 0.62), (0.28, 1.0), (0.6, 0.86), (0.84, 0.5), (1, 0.04))


def blanket_paint(u, v):
    """Red wool with a gold border, a line of stitches and a woven diamond in each corner."""
    x, y = 1 - np.abs(u), (0.5 - np.abs(v - 0.5)) * 3.1
    d = np.minimum(x, y)
    c = ramp(np.abs(v - 0.5) * 2, [(0, "c23a42"), (0.6, "a82a38"), (1, "8c2032")])
    c = c * (1 + 0.05 * np.sin(v * 260) * np.sin(u * 60) + 0.05 * mottle(np.stack([u * 5, v * 9, 0 * u], axis=-1), 1.0, 2))[..., None]
    c = lay(c, "e6ac3d", smooth(0.2, 0.18, d) * smooth(0.055, 0.075, d))
    c = lay(c, "b97a22", 0.7 * smooth(0.022, 0.008, np.abs(d - 0.127)))
    c = lay(c, "f3cf7a", smooth(0.02, 0.01, np.abs(d - 0.262)) * (np.sin(np.where(x < y, v * 170, u * 58)) > -0.1))
    k = np.abs(np.abs(u) - 0.56) + np.abs(y - 0.62)
    c = lay(c, "e6ac3d", smooth(0.17, 0.15, k))
    return lay(c, "a82a38", smooth(0.09, 0.07, k))


def flap_paint(u, v):
    """Saddle leather, pressed with a border and stitched near the edge."""
    base, lit, dark = LEATHER
    x, y = 1 - np.abs(u), 1 - v
    d = np.minimum(x, y * 1.5)
    c = lay(ramp(v, [(0, "5a2c22"), (0.5, base), (1, "5e2e22")]), lit, 0.4 * smooth(1.0, 0.2, np.hypot(u * 0.9, (v - 0.45) * 1.6)))
    c = c * (1 + 0.07 * mottle(np.stack([u * 3, v * 5, 0 * u], axis=-1), 1.0, 4))[..., None]
    c = lay(c, dark, 0.75 * smooth(0.035, 0.012, np.abs(d - 0.2)))
    c = lay(c, "e8c188", 0.85 * smooth(0.022, 0.01, np.abs(d - 0.1)) * (np.sin(np.where(x < y * 1.5, v * 75, u * 46)) > 0.05))
    return lay(c, "b87247", 0.8 * smooth(0.05, 0.015, d))


def drape(m, field, xs, turns, lift, cell, hem):
    """Cloth or leather over the back. turns are degrees from the spine, positive towards +Z. xs may vary down the drop."""
    axis = 1.04
    xs = np.broadcast_to(np.asarray(xs, float), (len(turns), np.shape(xs)[-1]))
    rows = [[land(field, (x, axis + 0.8 * cos(np.radians(a)), 0.8 * sin(np.radians(a))), (x, axis, 0), lift) for x in line] for a, line in zip(turns, xs)]
    rows = np.array(rows)[::-1]
    u, v = np.linspace(-1, 1, xs.shape[1]), np.linspace(1, 0, len(turns))
    grid(m, rows, V(255, 255, 255), m.paint.at(cell, u, v[:, None]))
    # The cut edge turns down to the skin.
    ring = np.vstack([rows[0], rows[1:, -1], rows[-1, -2::-1], rows[-2:0:-1, 0]])
    inner = seat(field, ring)[0]
    grid(m, [ring, inner + (ring - inner) * 0.1], np.stack([np.broadcast_to(rgb(hem), ring.shape), np.broadcast_to(tint(hem, 0.55), ring.shape)]), wrap=True)


def ear(m, root, tip, width, face, outer, inner):
    """A cupped ear, open towards face."""
    root, tip = V(*root), V(*tip)
    d = tip - root
    face = unit(V(*face) - unit(d) * (V(*face) @ unit(d)))
    side = np.cross(unit(d), face)
    t, k = np.linspace(0, 1, 5), np.linspace(-1, 1, 5)
    w = np.interp(t, [0, 0.3, 0.7, 1], [0.6, 1.0, 0.72, 0.05]) * width / 2
    shell = np.array([[root + d * a + face * (0.12 * np.linalg.norm(d) * a * a + b * 0.95 * q * q) + side * b * q for q in k] for a, b in zip(t, w)])
    grid(m, shell[:, ::-1], np.array([[tint(outer, 0.85 + 0.25 * a) for _ in k] for a in t]))
    lining = shell + face * 0.008 * (1 - np.abs(k)[None, :, None] ** 2) * (1 - t[:, None, None] ** 4)
    grid(m, lining, np.array([[lay(rgb(inner), outer, np.array(0.85 * abs(q) ** 3 + 0.4 * a * a)) * (0.7 + 0.35 * a) for q in k] for a in t]))


def horse():
    """A chestnut with a narrow blaze and two pale socks, saddled and bridled."""
    base, lit, dark = CHESTNUT
    m = Stock(
        soft=70,
        ao=0.1,
        rough=0.8,
        both=True,
        paint=Sheet(
            hair=(36, 120, strands(HAIR, 3)),
            blanket=(84, 170, blanket_paint),
            flap=(72, 84, flap_paint),
            eye=(48, 48, gaze("5a3120", "57271b", droop=0.62, size=0.7)),
        ),
    )

    def coat(p, n):
        up = n[:, 1] * 0.5 + 0.5
        c = lay(ramp(up, [(0, dark), (0.4, base), (1, base)]), lit, 0.62 * smooth(0.25, 1, n[:, 1]))
        c = lay(c, lit, 0.22 * smooth(0.3, 1, np.abs(n[:, 2])) * smooth(0.8, 1.2, p[:, 1]))
        c = lay(c, "56261b", 0.75 * smooth(0.82, 0.5, p[:, 1]))
        # A dark, soft muzzle.
        c = lay(c, "4c2722", 0.9 * smooth(0.14, 0.05, np.linalg.norm(p - V(1.085, 1.45, 0), axis=1)))
        return c * (1 + 0.05 * mottle(p, 6.5, 3))[:, None]

    def detail(p):
        head = np.linalg.norm((p - V(0.9, 1.6, 0)) / V(1.3, 1, 1), axis=1)
        return 1 + 5 * smooth(0.3, 0.2, head) + 2.5 * smooth(0.78, 0.7, p[:, 1])

    pelt = hide(m, horse_form(), 3240, coat, soft=0.021, cell=0.0235, keep=detail)
    field = pelt[0]
    # Legs below the knee, fetlocks and hooves.
    for s in BOTH:
        for front in BOTH:
            z = 0.167 * s
            if front > 0:
                a, b = 0.4 + 0.032 * s, 0.395 + 0.055 * s
                path, size = [(a, 0.505), (a + 0.004, 0.42), ((a + b) / 2 + 0.002, 0.3), (b, 0.215), (b + 0.002, 0.17), (b + 0.016, 0.122), (b + 0.026, 0.083)], [0.043, 0.0365, 0.0335, 0.0385, 0.0425, 0.0355, 0.042]
            else:
                a, b = -0.672 + 0.04 * s, -0.562 + 0.074 * s
                path, size = [(a, 0.52), (a + 0.012, 0.42), ((a + b) / 2, 0.3), (b - 0.016, 0.215), (b, 0.17), (b + 0.018, 0.122), (b + 0.028, 0.083)], [0.046, 0.0405, 0.0365, 0.041, 0.045, 0.037, 0.0435]
            tones = ["56261b", "5a281c", "592a1f", "4e251d", "4a231d", "452020", "3f1d1f"]
            if front == s:
                # The sock starts with a crisp line above the fetlock.
                path.insert(3, (path[3][0] - 0.0008, path[3][1] + 0.0025))
                size.insert(3, size[3])
                tones = tones[:3] + ["592a1f", "ffe9c6", "fff1d6", "f3d9b2", "e2c39a"]
            m.pipe([(x, y, z) for x, y in path], size, tones, 9, ref=Z, caps=False)
            foot = V(path[-1][0] + 0.004, 0, z)
            hoof = Turned([(0.0, 0.0), (0.079, 0.0), (0.0825, 0.012), (0.063, 0.072), (0.047, 0.092)], lambda q, r, y: (r * (1 + 0.12 * np.sin(q)), y))
            part = Mesh(paint=m.paint)
            hoof.draw(part, 12, lambda q, t, p, w: ramp(p[..., 1], [(0, "2c1c20"), (0.012, "6b4e47"), (0.05, "4a3134"), (0.092, "7c5a4c")]))
            for f in part.faces:
                f[0][:, 0] -= 0.3 * f[0][:, 1]
            m.put(part, foot + V(0.02, 0, 0))
    # Face.
    for s in BOTH:
        eye(m, land(field, (0.86, 1.74, s * 0.35), (0.792, 1.682, 0), -0.006), V(0.42, 0.16, s), 0.0315, "57271b", n=14, wide=1.3)
        dab(m, field, (1.088, 1.499, s * 0.036), 0.0165, "2a1518", 0.0025, 8, squash=0.62, turn=0.5)
        stripe(m, field, [(1.092, 1.452, 0.0), (1.075, 1.449, s * 0.026), (1.035, 1.452, s * 0.044), (0.995, 1.468, s * 0.05)], [0.007, 0.0075, 0.006, 0.0015], "35191a", 0.0022, 2)
        ear(m, (0.652, 1.815, s * 0.05), (0.645, 1.962, s * 0.088), 0.084, (0.75, 0.1, s * 0.5), tint(base, 0.95), "6b3a30")
    stripe(m, field, [(0.8, 1.79, 0), (0.86, 1.72, 0), (0.95, 1.63, 0), (1.045, 1.55, 0)], [0.004, 0.056, 0.05, 0.036, 0.004], "ffeccb", 0.003, 3, across=2)
    mane(m, field)
    tack(m, field)
    return m


def mane(m, field):
    """Mane, forelock and tail in separate locks."""
    spine = catmull([(0.22, 1.2, 0), (0.33, 1.32, 0), (0.42, 1.48, 0), (0.5, 1.64, 0), (0.62, 1.74, 0)], 6)
    normal = np.gradient(spine, axis=0)
    crest = np.array([land(field, p + unit(V(-d[1], d[0], 0)) * 0.6, p, 0.004) for p, d in zip(spine, normal)])

    def along(t):
        return V(*[np.interp(t, np.linspace(0, 1, len(crest)), crest[:, k]) for k in range(3)])

    # A dense ridge along the crest, which the locks grow from.
    ridge = [along(t) for t in np.linspace(0.02, 1, 9)]
    m.pipe(ridge, np.interp(np.linspace(0, 1, 9), [0, 0.2, 0.7, 1], [0.012, 0.03, 0.036, 0.026]), [HAIR[2], HAIR[0]] * 4 + [HAIR[0]], 6, ref=Z)
    for s, count, fall in ((1, 9, 0.24), (-1, 8, 0.21)):
        for i in range(count):
            t = 0.05 + 0.9 * (i + 0.5 * (s < 0)) / (count - 0.5)
            root = along(t) + V(0.004, 0.006, s * 0.006)
            drop = fall * (0.86 + 0.2 * sin(2.3 * i + s)) * np.interp(t, [0, 0.3, 1], [0.72, 1, 0.92])
            mid = root + V(-0.016, -drop * 0.34, s * 0.105)
            end = root + V(-0.035 - 0.02 * sin(3 * i), -drop, s * 0.13)
            feather(m, [root, mid, end], 0.106, "hair", V(-0.25, 0.35, s), hair=True, shape=LOCK, cup=0.34, field=field, gap=(0.004, 0.011 + 0.003 * (i % 2)), hug=0.012, tone=1 + 0.09 * (i % 2))
    for i, (z, reach) in enumerate(((-0.03, 0.13), (0.032, 0.15), (0.002, 0.18))):
        root = V(0.672, 1.845, z * 0.5)
        feather(m, [root, root + V(0.075, 0.0, z * 0.6), root + V(0.075 + reach * 0.55, -reach * 0.62, z * 1.1)], 0.062, "hair", V(0.6, 1, z * 4), hair=True, shape=LOCK, cup=0.3, field=field, gap=(0.0, 0.008 + 0.003 * i), hug=0.01, tone=1 + 0.07 * i)
    bend = catmull([(-0.7, 1.225, 0), (-0.785, 1.245, 0.002), (-0.862, 1.14, 0.008), (-0.895, 0.93, 0.02), (-0.915, 0.68, 0.036), (-0.965, 0.46, 0.042), (-1.02, 0.335, 0.036)], 2)
    size = np.interp(np.linspace(0, 1, len(bend)), [0, 0.14, 0.36, 0.62, 0.85, 1], [0.036, 0.044, 0.07, 0.072, 0.046, 0.006])
    rows, tones = [], []
    a = np.arange(10) * tau / 10
    for i, (p, d, r) in enumerate(zip(bend, np.gradient(bend, axis=0), size)):
        d = unit(d)
        u = unit(np.cross(Z, d))
        ripple = 1 + 0.13 * np.cos(5 * a)
        rows.append([p + (u * cos(q) + np.cross(d, u) * sin(q)) * r * k for q, k in zip(a, ripple)])
        tones.append([tint(HAIR[0], 0.78 + 0.5 * (k > 1)) for k in ripple])
    grid(m, rows, np.array(tones), wrap=True)
    for i in range(7):
        q = i * tau / 7 + 0.4
        out = V(-0.35 - 0.65 * cos(q), 0.1, sin(q))
        t0 = 0.1 + 0.07 * (i % 3)
        at = [V(*[np.interp(t, np.linspace(0, 1, len(bend)), bend[:, k]) for k in range(3)]) for t in np.linspace(t0, 0.97 - 0.09 * (i % 3), 4)]
        r = np.interp([0, 0.33, 0.66, 1], [0, 1], [0.05, 0.02]) + V(-0.012, 0.03, 0.034, -0.004)
        feather(m, [p + unit(out) * k for p, k in zip(at, r)], 0.082, "hair", out, hair=True, shape=LOCK, cup=0.26, tone=1 + 0.1 * (i % 2))


def tack(m, field):
    """Blanket, saddle, girth, stirrups and bridle."""
    drape(m, field, np.linspace(-0.4, 0.235, 7), np.linspace(-104, 104, 17), 0.015, "blanket", "d69a33")
    base, lit, dark = LEATHER

    def back(x):
        return land(field, (x, 2.2, 0), (x, 1.0, 0))[1]

    # The seat is one padded piece, high at both ends.
    y = back(-0.07) + 0.03
    form = [
        ball((-0.07, y, 0), (0.2, 0.036, 0.13)),
        bone((-0.225, y + 0.028, -0.085), (-0.225, y + 0.028, 0.085), 0.037),
        ball((-0.25, y + 0.052, 0), (0.042, 0.052, 0.12), rot(24, Z)),
        bone((0.095, y + 0.034, -0.06), (0.095, y + 0.034, 0.06), 0.036),
        ball((0.115, y + 0.066, 0), (0.036, 0.055, 0.075), rot(-20, Z)),
    ]

    def hidebound(p, n):
        c = lay(ramp(n[:, 1] * 0.5 + 0.5, [(0, dark), (0.5, base), (1, base)]), lit, 0.75 * smooth(0.35, 1, n[:, 1]))
        c = lay(c, "c98352", 0.45 * smooth(y + 0.085, y + 0.12, p[:, 1]))
        return c * (1 + 0.06 * mottle(p, 16, 5))[:, None]

    seatskin = hide(m, form, 460, hidebound, soft=0.016, cell=0.0125)[0]
    for x, h, w in ((-0.185, 0.03, 0.1), (0.055, 0.03, 0.085)):
        stripe(m, seatskin, [(x, y + h - 0.03, -w - 0.02), (x, y + h + 0.01, -w * 0.5), (x, y + h + 0.015, 0), (x, y + h + 0.01, w * 0.5), (x, y + h - 0.03, w + 0.02)], 0.0065, dark, 0.0016, 2)
    for s in BOTH:
        turns = s * np.array([8, 28, 47, 65, 81, 94, 105])
        # Straight at the front and rounded at the lower corners.
        cut = np.array([[-0.2, 0.125], [-0.205, 0.13], [-0.205, 0.132], [-0.2, 0.13], [-0.186, 0.12], [-0.158, 0.098], [-0.105, 0.05]])
        xs = np.array([np.linspace(a, b, 5) for a, b in cut])
        flap = Mesh(paint=m.paint)
        drape(flap, field, xs, abs(turns), 0.032, "flap", dark)
        m.put(flap, scale=V(1, 1, s))
        strap(m, field, [(0.012, 1.04 + 0.45 * cos(q), s * 0.45 * sin(q)) for q in np.radians([100, 122, 145, 168, 180])], 0.075, base, 0.012, 2, lift=0.002)
        strap(m, field, [(0.035, 1.04 + 0.4 * cos(q), s * 0.4 * sin(q)) for q in np.radians([10, 34, 58, 82, 98])], 0.044, base, 0.01, 2, lift=0.036)
        # Stirrup iron with a flat tread.
        hang = land(field, (0.035, 0.965, s * 0.8), (0.035, 0.965, 0), 0.044)
        o = V(0.035, 0, hang[2] + s * 0.004)
        loop = [(0.0, 0.982), (0.03, 0.962), (0.051, 0.91), (0.064, 0.845), (0.066, 0.795), (0.05, 0.779), (0.0, 0.777), (-0.05, 0.779), (-0.066, 0.795), (-0.064, 0.845), (-0.051, 0.91), (-0.03, 0.962)]
        m.pipe([o + V(x, h, 0) for x, h in loop], [0.011, 0.0095, 0.009, 0.0095, 0.0115, 0.013, 0.0135, 0.013, 0.0115, 0.0095, 0.009, 0.0095], [BRASS[1] if h > 0.93 else BRASS[0] for _, h in loop], 5, ref=Z, closed=True)
        buckle = land(field, (0.035, 1.15, s * 0.8), (0.035, 1.15, 0), 0.05)
        frame(m, buckle, V(0, 0.25, s), 0.056, 0.044, BRASS)
        # Bridle: cheekpiece, noseband, browband and throatlatch.
        poll, bit = (0.66, 1.828, s * 0.03), V(0.985, 1.478, s * 0.056)
        strap(m, field, [poll, (0.7, 1.76, s * 0.1), (0.752, 1.665, s * 0.11), (0.86, 1.57, s * 0.09), bit], 0.026, base, 0.007, 3)
        strap(m, field, [(0.888, 1.7, 0), (0.88, 1.66, s * 0.05), (0.845, 1.575, s * 0.085), (0.815, 1.5, s * 0.055), (0.808, 1.48, 0)], 0.028, base, 0.007, 2)
        strap(m, field, [(0.775, 1.8, 0), (0.752, 1.79, s * 0.05), (0.716, 1.755, s * 0.09)], 0.026, tint(base, 1.06), 0.0085, 2)
        strap(m, field, [(0.7, 1.77, s * 0.095), (0.668, 1.66, s * 0.12), (0.675, 1.575, s * 0.08), (0.685, 1.545, 0)], 0.022, base, 0.0065, 2)
        for at in ((0.716, 1.757, s * 0.12), (0.847, 1.58, s * 0.12)):
            stud = land(field, (at[0], at[1], s * 0.4), (at[0], at[1], 0), 0.006)
            m.lathe(stud, [(0.021, 0, BRASS[2]), (0.02, 0.006, BRASS[0]), (0.009, 0.0125, BRASS[1]), (0, 0.0135, BRASS[1])], 10, BRASS[0], axis=V(0.1, 0.15, s), caps=False)
        ring = land(field, (bit[0], bit[1], s * 0.4), (bit[0], bit[1], 0), 0.012)
        m.pipe([ring + V(0.031 * cos(q), 0.031 * sin(q), s * 0.002) for q in np.arange(10) * tau / 10], 0.0068, BRASS[0], 5, ref=Z, closed=True)
        rein = clear(field, catmull([ring + V(-0.03, -0.004, s * 0.004), (0.8, 1.375, s * 0.14), (0.58, 1.295, s * 0.2), (0.36, 1.32, s * 0.235), (0.2, 1.41, s * 0.17), (0.12, y + 0.105, s * 0.035)], 2), 0.02, V(0, 0, s))
        m.pipe(rein, 0.0105, [tint(base, 1.05 if i % 2 else 0.92) for i in range(len(rein))], 5, ref=Y)


def frame(m, at, out, wide, high, tone, bar=0.0085):
    """A cast buckle: a rounded frame with its tongue."""
    out = unit(out)
    side = unit(np.cross(Y, out))
    top = np.cross(out, side)
    w, h = wide / 2, high / 2
    ring = [(w, -h * 0.6), (w, h * 0.6), (w * 0.7, h), (-w * 0.7, h), (-w, h * 0.6), (-w, -h * 0.6), (-w * 0.7, -h), (w * 0.7, -h)]
    m.pipe([at + side * a + top * b + out * bar * 0.5 for a, b in ring], bar * 0.62, [tone[1] if b > 0 else tone[0] for _, b in ring], 5, ref=out, closed=True)
    m.pipe([at - top * h + out * bar * 0.8, at + top * h * 0.95 + out * bar * 1.1], [bar * 0.5, bar * 0.4], tone[0], 5, ref=out)

# Cloth, straw and timber for the figures

STRAW = ("e0a03f", "f8d27c", "9c6426")


def tiled(m, rows, tones, cell, wrap=False):
    """grid() with the cell repeated across every square, for weaves, braids and rings."""
    rows = np.asarray(rows, float)
    a, b = rows.shape[:2]
    tones = np.broadcast_to(np.asarray(rgb(tones), float), rows.shape)
    for i in range(a - 1):
        for j in range(b if wrap else b - 1):
            k = (j + 1) % b
            at = [(i, j), (i, k), (i + 1, k), (i + 1, j)]
            uv = m.paint.at(cell, np.array([-1, 1, 1, -1]), np.array([1, 1, 0, 0]))
            for f in ((0, 1, 2), (0, 2, 3)):
                x, y, z = (rows[at[q]] for q in f)
                if np.linalg.norm(np.cross(y - x, z - x)) > 2.4e-11:
                    m.face([x, y, z], [tones[at[q]] for q in f], uv=[uv[q] for q in f])


def wrapped(form, n, s):
    """Angles, points and normals of a turned form at stations s."""
    A, S = np.meshgrid(np.arange(n) * tau / n, s)
    return A, form.point(A, S), form.normal(A, S)


def weave(u, v):
    """Coarse sacking: threads over and under, both ways. Tiles."""
    x, y = (u + 1) * 4, v * 8
    over = (np.floor(x) + np.floor(y)) % 2 == 0
    a, b = np.abs(x % 1 - 0.5) * 2, np.abs(y % 1 - 0.5) * 2
    k = np.where(over, 1 - 0.2 * a**2 - 0.06 * b**3, 0.92 - 0.2 * b**2 - 0.06 * a**3)
    return 255 * (k - 0.2 * smooth(0.75, 1, np.minimum(a, b)))[..., None] * np.array([1, 0.985, 0.95])


def plait(u, v):
    """One straw braid running along u, with its two slanting strands. Tiles along u."""
    x, y = (u + 1) * 2, v * 2 - 1
    s = (x + np.abs(y) * 0.8) % 1
    k = 1 - 0.3 * smooth(0.72, 1.0, np.abs(s - 0.5) * 2) - 0.36 * smooth(0.78, 1.0, np.abs(y)) - 0.12 * smooth(0.12, 0.0, np.abs(y))
    k = k * (1 + 0.05 * np.sin((x * 2 + y * 3) * 7))
    return 255 * k[..., None] * np.array([1, 0.98, 0.93])


def knit(u, v):
    """Rows of knitted stitches. Tiles."""
    x, y = (u + 1) * 2, v * 4
    a = np.abs(x % 1 - 0.5) * 2
    s = (y + 0.45 * a) % 1
    k = 1 - 0.34 * smooth(0.7, 1.0, np.abs(s - 0.5) * 2) - 0.26 * smooth(0.18, 0.0, a) - 0.2 * smooth(0.85, 1.0, a)
    return 255 * k[..., None] * np.ones(3)


def patch_paint(ground, line, thread="f4dfae", squares=3):
    """A checked patch with big running stitches inside its edge."""

    def paint(u, v):
        x, y = (u + 1) / 2 * squares, v * squares
        c = np.broadcast_to(rgb(ground), (*u.shape, 3)).astype(float)
        for q in (x, y):
            c = lay(c, line, 0.5 * smooth(0.28, 0.2, np.abs(q % 1 - 0.5)))
        c = c * (1 + 0.05 * mottle(np.stack([u * 6, v * 9, 0 * u], axis=-1), 1.0, 4))[..., None]
        d, e = np.minimum(1 - np.abs(u), 1 - np.abs(v * 2 - 1)), np.where(1 - np.abs(u) < 1 - np.abs(v * 2 - 1), v * 2, u)
        c = lay(c, tint(ground, 0.6), 0.6 * smooth(0.1, 0.0, d))
        return lay(c, thread, smooth(0.05, 0.025, np.abs(d - 0.17)) * (np.sin(e * 16) > -0.25))

    return paint


def patch(m, form, a, y, wide, high, cell, *, turn=0.0, lo=0.0):
    """Sew a square patch on a turned form, centred at angle a and height y."""
    s0 = form.height(y, lo)
    r = np.interp(s0, form.s, form.p[:, 0])
    k = np.linspace(-1, 1, 4)
    rows, high_s = [], (form.height(y + 0.02, lo) - form.height(y - 0.02, lo)) / 0.04
    for q in k:
        line = []
        for p in k:
            x, h = p * wide / 2 * cos(turn) - q * high / 2 * sin(turn), p * wide / 2 * sin(turn) + q * high / 2 * cos(turn)
            line.append(form.point(a + x / r, s0 + h * high_s, 0.006 - 0.006 * max(abs(p), abs(q)) ** 8))
        rows.append(line)
    grid(m, rows, V(255, 255, 255), m.paint.at(cell, k, (1 - k[:, None]) / 2))


def wisp(m, a, b, r, tone, bend=(0, 0, 0)):
    """One stalk of straw."""
    a, b = V(*a), V(*b)
    m.pipe([a, (a + b) / 2 + V(*bend), b], [r, r * 0.92, r * 0.25], [tint(tone, 0.8), tone, tint(tone, 1.08)], 3, caps=False)


def button(m, at, out, r, tone, thread="6b4634"):
    """A turned button with four holes and crossed thread."""
    out = unit(out)
    side = unit(np.cross(Y, out))
    part = Mesh(paint=m.paint)
    part.lathe(V(0, 0, 0), [(r * 0.98, 0, tint(tone, 0.7)), (r, r * 0.2, tone), (r * 0.86, r * 0.34, tint(tone, 1.15)), (r * 0.7, r * 0.24, tint(tone, 0.88)), (0, r * 0.24, tint(tone, 0.96))], 12, tone, axis=Z, caps=False)
    for k in BOTH:
        d, w = unit(V(1, k, 0)), unit(V(-k, 1, 0))
        part.face([d * r * 0.42 * a + w * r * 0.075 * b + Z * r * (0.3 + 0.02 * k) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], thread, Z, norm=Z)
    m.put(part, at, np.column_stack((side, np.cross(out, side), out)))


def scarecrow(blue=False):
    """A button-eyed field guard: patched coat, sacking face, straw cuffs, red scarf and a carrot nose."""
    base = "2c6787" if blue else "4d6d4a"
    lit, dark = tint(base, 1.5), tint(base, 0.5)
    crown = ("b04a34", "d8785a", "6f2a22") if blue else STRAW
    town = TownSheet()
    sheet = Sheet(
        weave=(44, 44, weave),
        plait=(48, 32, plait),
        knit=(36, 36, knit),
        red=(48, 48, patch_paint("b8503c", "e59a62")),
        gold=(48, 48, patch_paint("d9a648", "a8703a", "6b4a35", 4)),
        plume=(28, 84, plume("39425a", "8c9bbb", root="252c40", shaft="9aa8c6", seed=3, edge=0.16)),
    )
    m = Stock(soft=66, ao=0.075, rough=0.88, both=True, paint=sheet)
    # Coat: gathered at the belt, flared below it and frayed at the hem.
    outline = [(0.262, 0.722), (0.252, 0.78), (0.226, 0.86), (0.202, 0.94), (0.19, 0.985), (0.189, 1.03), (0.199, 1.085), (0.222, 1.17), (0.24, 1.27), (0.243, 1.34), (0.226, 1.41), (0.176, 1.465), (0.105, 1.5)]

    def folds(a, y):
        skirt = smooth(1.0, 0.74, y)
        wave = np.sin(7 * a + 0.8 + 0.5 * np.sin(2 * a)) * 0.6 + 0.4 * np.sin(11 * a + 2.1)
        pinch = np.sin(16 * a + 1.3 * np.sin(3 * a)) * np.exp(-(((y - 1.005) / 0.085) ** 2))
        drag = np.sin(5 * a + y * 9) * smooth(1.05, 1.2, y) * 0.35
        return 0.085 * skirt * wave + 0.03 * pinch + 0.028 * drag

    def shape(a, r, y):
        fray = np.where(y < 0.73, 0.016 * np.sin(9 * a) + 0.013 * np.sin(23 * a + 1), 0)
        return r * (1 + folds(a, y)) * (1 - 0.05 * np.cos(a) ** 2), y + fray

    coat = Turned(outline, shape)
    A, P, N = wrapped(coat, 40, coat.s)
    f = folds(A, P[..., 1])
    c = ramp(P[..., 1], [(0.7, tint(base, 0.72)), (0.95, base), (1.3, base), (1.48, tint(base, 1.14))])
    c = lay(lay(c, dark, 0.9 * smooth(0.0, -0.06, f)), lit, 0.5 * smooth(0.005, 0.07, f) + 0.25 * smooth(0.4, 1, N[..., 1]))
    tiled(m, P, c * (1 + 0.05 * mottle(P, 11, 3))[..., None], "weave", wrap=True)
    # Button band down the front.
    band = [coat.height(y) for y in (0.735, 0.82, 0.9, 0.96, 1.045, 1.12, 1.22, 1.32, 1.4, 1.45)]
    for s0, s1 in pairwise(band):
        rows = [[coat.point(k / 0.22, q, 0.006) for k in (-0.03, 0.0, 0.034)] for q in (s0, s1)]
        grid(m, rows, tint(base, 1.17))
        coat.stroke(m, [(0.026 / 0.22, s0 + (s1 - s0) * 0.2), (0.026 / 0.22, s0 + (s1 - s0) * 0.75)], 0.0042, "e6d2a0", 0.0076, steps=1, taper=0.9)
    for y in (1.12, 1.212, 1.302):
        s = coat.height(y)
        button(m, coat.point(0.0, s, 0.007), coat.normal(0.0, s), 0.026, "f0dcae")
    patch(m, coat, 0.86, 0.845, 0.12, 0.105, "red", turn=0.18)
    patch(m, coat, -0.62, 1.262, 0.1, 0.1, "gold", turn=-0.2, lo=0.35)
    patch(m, coat, 2.7, 1.18, 0.14, 0.13, "gold", turn=0.12, lo=0.35)
    patch(m, coat, -2.2, 0.85, 0.12, 0.11, "red", turn=0.3)
    # Belt, buckle and the loose end.
    leather = ("5a3227", "95603f", "331c19")
    A, P, N = wrapped(coat, 30, np.array([coat.height(y) for y in (0.972, 0.978, 1.034, 1.041)]))
    flat = P * V(1, 0, 1)
    flat /= np.linalg.norm(flat, axis=2, keepdims=True)
    P = flat * (np.array([0.199, 0.21, 0.2085, 0.197])[:, None, None] * (1 - 0.05 * np.cos(A) ** 2)[..., None]) + Y * P[..., 1:2]
    tones = np.stack([np.broadcast_to(rgb(k), (30, 3)) for k in (leather[2], leather[0], leather[1], leather[0])])
    grid(m, P, tones * (1 + 0.07 * mottle(P, 16, 6))[..., None], wrap=True)
    frame(m, V(0, 1.0065, 0.2055), Z, 0.098, 0.088, BRASS, 0.013)
    m.pipe([(0.052, 1.004, 0.203), (0.085, 0.992, 0.203), (0.108, 0.95, 0.204), (0.114, 0.9, 0.212)], [0.012, 0.014, 0.014, 0.008], leather[0], 4, ref=Y)
    straw = Random(9)
    for i in range(24):
        a = i * tau / 24 + straw.uniform(-0.08, 0.08)
        d = V(sin(a), 0, cos(a))
        end = d * straw.uniform(0.215, 0.262) + Y * straw.uniform(0.612, 0.69)
        wisp(m, d * 0.2 + Y * 0.77, end, straw.uniform(0.0075, 0.0105), STRAW[1] if i % 3 else STRAW[0], d * 0.014)
    for s in BOTH:
        sleeve(m, s, base, lit, dark, straw)
    scarf(m)
    sack_head(m, straw)
    hat(m, crown, blue)
    # Stake and crosspiece, with the kit's grain.
    post = Mesh()
    plank(post, (0, 0.844, 0), (0.099, 1.688, 0.102), CUT, bevel=0.012)
    plank(post, (0, 1.342, 0), (1.429, 0.073, 0.074), OAK, bevel=0.01)
    for x in (-0.68, 0.68):
        nail(post, (x, 1.342, 0.037), Z, 0.011)
    return joined(town, sheet, m, post)


def joined(town, sheet, m, timber):
    """Put painted pieces and grained timber on one pair of sheets."""
    pair = Beside(town, sheet)
    out = Stock(soft=m.soft, ao=m.ao, rough=m.rough, both=m.both, paint=pair)
    out.put(plain(timber))
    out.put(pair.shift(m))
    return out


def sleeve(m, side, base, lit, dark, rng):
    """A crumpled sleeve on the crosspiece, with a turned cuff and a hand of straw."""
    a, b = V(side * 0.12, 1.36, 0), V(side * 0.592, 1.29, 0)
    axis = unit(b - a)
    up = unit(Y - axis * axis[1])
    out = np.cross(axis, up)
    t = np.linspace(0, 1, 11)
    q = np.arange(18) * tau / 18
    radius = np.interp(t, [0, 0.2, 0.42, 0.62, 0.8, 1], [0.146, 0.13, 0.112, 0.112, 0.122, 0.128])
    rows, tones = [], []
    for i, (k, r) in enumerate(zip(t, radius)):
        # Creases ring the elbow and cloth hangs below the arm.
        crease = 0.055 * np.sin(k * 34 + 1.4 * np.cos(q)) * smooth(0.12, 0.35, k) + 0.03 * np.sin(5 * q + k * 8)
        sag = 0.11 * np.maximum(-np.cos(q), 0) ** 2 * sin(pi * k)
        ring = r * (1 + crease + sag)
        rows.append(a + axis * np.linalg.norm(b - a) * k + (up * np.cos(q)[:, None] + out * np.sin(q)[:, None]) * ring[:, None])
        c = lay(ramp(np.cos(q), [(-1, tint(base, 0.68)), (0, base), (1, tint(base, 1.12))]), dark, 0.8 * smooth(0.0, -0.05, crease))
        tones.append(lay(c, lit, 0.45 * smooth(0.01, 0.055, crease)))
    rows, tones = np.array(rows), np.array(tones)
    if side < 0:
        rows, tones = rows[:, ::-1], tones[:, ::-1]
    tiled(m, rows, tones, "weave", wrap=True)
    cuff = [(0.852, 0.122, 0.8), (0.858, 0.139, 1.0), (0.975, 0.146, 1.08), (0.985, 0.136, 1.0), (0.96, 0.112, 0.6)]
    ring = np.array([a + axis * np.linalg.norm(b - a) * k + (up * np.cos(q)[:, None] + out * np.sin(q)[:, None]) * r for k, r, _ in cuff])
    tone = np.stack([np.broadcast_to(tint(lit, k), (18, 3)) for *_, k in cuff])
    tiled(m, ring[:, ::-1] if side < 0 else ring, tone, "weave", wrap=True)
    for i in range(18):
        k = q[i] + 0.1
        o = b + (up * cos(k) + out * sin(k)) * 0.144
        m.face([o - axis * 0.018 + np.cross(axis, up * cos(k) + out * sin(k)) * w + axis * h for w, h in ((-0.003, 0), (0.003, 0), (0.003, 0.016), (-0.003, 0.016))], "f0e2b6", up * cos(k) + out * sin(k), norm=up * cos(k) + out * sin(k))
    for i in range(22):
        k = i * 2.4
        w = up * cos(k) + out * sin(k)
        r = 0.035 + 0.058 * (i % 3) / 2
        reach = 0.1 + 0.075 * rng.random() + 0.02 * (i % 3 == 0)
        end = b + axis * reach + w * (r + 0.045 + 0.03 * rng.random()) - Y * 0.02
        end[0] = side * min(abs(end[0]), 0.774)
        wisp(m, b - axis * 0.06 + w * r * 0.8, end, rng.uniform(0.0085, 0.0125), STRAW[1] if i % 3 else STRAW[0], w * 0.008)


def scarf(m):
    """Red knitting wound once around the neck, with two fringed ends on the left."""
    base, lit, dark = "b7303d", "de5f5c", "701a2c"
    outline = [(0.1, 1.4), (0.158, 1.405), (0.204, 1.43), (0.222, 1.47), (0.212, 1.505), (0.198, 1.522), (0.208, 1.545), (0.186, 1.582), (0.13, 1.592)]

    def shape(a, r, y):
        return r * (1 + 0.045 * np.sin(4 * a + (y - 1.4) * 30) * (r > 0.15)) * (1 - 0.04 * np.cos(a) ** 2), y + 0.014 * np.sin(2 * a + 0.8) + 0.006 * np.sin(5 * a)

    wound = Turned(outline, shape)
    A, P, N = wrapped(wound, 30, wound.s)
    c = ramp(N[..., 1], [(-0.9, dark), (0, base), (0.8, lit)])
    c = lay(c, dark, 0.8 * np.exp(-(((P[..., 1] - 0.014 * np.sin(2 * A + 0.8) - 1.523) / 0.012) ** 2)))
    tiled(m, P, c, "knit", wrap=True)
    for i, (x0, x1, low, turn) in enumerate(((-0.05, -0.205, 1.168, 0.16), (-0.085, -0.318, 1.268, 0.36))):
        path = catmull([(x0, 1.535, 0.168), (x0 * 0.55 + x1 * 0.45 - 0.012, 1.445, 0.244 + 0.012 * i), (x0 * 0.25 + x1 * 0.75, (low + 1.42) / 2, 0.268 + 0.012 * i), (x1, low, 0.262 + 0.012 * i)], 2)
        t = np.linspace(0, 1, len(path))
        across = V(cos(turn), sin(turn) * 0.6, 0.12)
        wide = np.interp(t, [0, 0.35, 1], [0.05, 0.092, 0.1])
        rows = [[p + across * w * k / 2 + Z * 0.012 * (1 - k * k) for k in np.linspace(-1, 1, 5)] for p, w in zip(path, wide)]
        stripes = [base, base, base, base, "f1d9a2", base, "f1d9a2"]
        tones = [[tint(stripes[j], 0.88 + 0.12 * (1 - abs(k)) + 0.08 * (j % 2)) for k in np.linspace(-1, 1, 5)] for j in range(len(path))]
        tiled(m, np.array(rows)[::-1], np.array(tones)[::-1], "knit")
        down = unit(path[-1] - path[-2])
        for k in np.linspace(-0.92, 0.92, 7):
            o = path[-1] + across * wide[-1] * k / 2 + Z * 0.006
            m.face([o - across * 0.0062, o + across * 0.0062, o + down * (0.036 + 0.006 * sin(9 * k)) + across * 0.002], [lit, base, dark], Z)


def sack_head(m, rng):
    """Stuffed sacking tied at the neck, with a seam, button eyes, stitched smile and carrot nose."""
    base, lit, dark = "e2bd83", "f8e1b4", "a87a48"
    outline = [(0.112, 1.545), (0.16, 1.572), (0.2, 1.618), (0.219, 1.68), (0.224, 1.75), (0.22, 1.82), (0.206, 1.875), (0.165, 1.915)]

    def shape(a, r, y):
        gather = 0.05 * np.sin(13 * a + 0.6 * np.sin(4 * a)) * smooth(1.64, 1.55, y)
        return r * (1 + gather + 0.012 * np.sin(3 * a + 1) + 0.03 * np.exp(-(((np.abs(a - pi) - pi + 0.75) / 0.4) ** 2) - ((y - 1.665) / 0.05) ** 2)) * (1 - 0.035 * np.cos(a) ** 2), y

    head = Turned(outline, shape)
    A, P, _ = wrapped(head, 34, head.s)
    c = ramp(P[..., 1], [(1.54, dark), (1.6, "cfa56a"), (1.68, base), (1.84, lit), (1.9, base)])
    c = lay(c, dark, 0.7 * smooth(0.0, -0.05, 0.05 * np.sin(13 * A + 0.6 * np.sin(4 * A)) * smooth(1.64, 1.55, P[..., 1])))
    side = np.abs((A + pi) % tau - pi)
    c = lay(c, "e58a62", 0.72 * smooth(1.0, 0.2, np.hypot((side - 0.72) / 0.3, (P[..., 1] - 1.69) / 0.048)))
    tiled(m, P, c, "weave", wrap=True)
    # Side seam with big stitches.
    for y in np.linspace(1.6, 1.84, 8):
        for s in BOTH:
            q = head.height(y)
            head.stroke(m, [(s * 1.42 - 0.055, q - 0.012), (s * 1.42 + 0.055, q + 0.012)], 0.0075, "8a6038", 0.0022, steps=1, taper=0.8)
    for s in BOTH:
        head.stroke(m, [(s * 1.42, head.height(y)) for y in (1.58, 1.68, 1.78, 1.87)], 0.0055, "b58a54", 0.0018, steps=2, taper=0.9)
        q = head.height(1.776)
        button(m, head.point(s * 0.4, q, 0.001), head.normal(s * 0.4, q) + V(0, 0.05, 0.4), 0.0345 if s > 0 else 0.031, "4a3638", "f0dcae")
        head.stroke(m, [(s * 0.27, head.height(1.826 + 0.004 * s)), (s * 0.4, head.height(1.84 + 0.004 * s)), (s * 0.54, head.height(1.827))], 0.011, "7a5232", 0.002, steps=2, taper=0.3)
    # The smile: one thread with short stitches across it.
    smile = [(-0.52, 1.672), (-0.34, 1.64), (-0.12, 1.624), (0.12, 1.624), (0.34, 1.641), (0.53, 1.675)]
    head.stroke(m, [(a, head.height(y)) for a, y in smile], 0.0085, "5a3528", 0.0026, steps=3, taper=0.7)
    for a, y in ((-0.44, 1.656), (-0.26, 1.633), (-0.08, 1.6235), (0.1, 1.6235), (0.28, 1.6345), (0.45, 1.6585)):
        q, tip = head.height(y), 0.06 * a
        head.stroke(m, [(a - tip, q - 0.03), (a + tip, q + 0.032)], 0.0065, "5a3528", 0.0034, steps=1, taper=0.8)
    carrot = [(0, 1.722, 0.196), (-0.001, 1.716, 0.226), (-0.003, 1.706, 0.258), (-0.006, 1.694, 0.288), (-0.008, 1.682, 0.309)]
    tones = ["c65f1f", "ee8a36", "e67a2a", "ee8a36", "d96a22"]
    m.pipe(carrot, [0.0425, 0.0385, 0.029, 0.0185, 0.0055], tones, 11, ref=Y)
    for i, (k, r) in enumerate(((0.35, 0.0415), (1.25, 0.0368), (2.2, 0.0275))):
        p = V(*carrot[int(k)]) + (V(*carrot[int(k) + 1]) - V(*carrot[int(k)])) * (k % 1)
        arc = [p + V(cos(q), sin(q), 0) * r * 1.012 for q in np.linspace(0.5 + i, 2.4 + i, 5)]
        m.pipe(arc, 0.0016, "b2521a", 3, ref=Z, caps=False)
    for i in range(16):
        # Straw hair pokes out under the hat.
        a = 0.95 + i * (tau - 1.9) / 15 + rng.uniform(-0.05, 0.05)
        d = V(sin(a), 0, cos(a))
        wisp(m, d * 0.19 + Y * 1.89, d * rng.uniform(0.245, 0.285) + Y * rng.uniform(1.76, 1.815), rng.uniform(0.007, 0.01), STRAW[1] if i % 2 else STRAW[0], d * 0.02)


def hat(m, tone, felt):
    """A plaited straw hat with a frayed brim, or the same shape in rust felt with a stitched edge."""
    base, lit, dark = tone
    part = Mesh(paint=m.paint)
    brim = [(0.2, 0.052), (0.226, 0.046), (0.254, 0.036), (0.282, 0.027), (0.31, 0.02), (0.338, 0.015), (0.364, 0.013), (0.388, 0.015)]
    crown = [(0.196, 0.054), (0.191, 0.09), (0.184, 0.125), (0.176, 0.16), (0.168, 0.194), (0.16, 0.226), (0.142, 0.252), (0.108, 0.266), (0.06, 0.262), (0.0, 0.256)]

    def flop(a, r, y):
        k = smooth(0.22, 0.39, r) * (y < 0.056)
        dent = 0.02 * np.exp(-((np.sin(a) * r / 0.05) ** 2)) * (y > 0.24)
        return r * (1 + 0.012 * np.sin(3 * a) * k), y + k * (0.017 * np.sin(2 * a + 0.5) + 0.011 * np.sin(5 * a + 1)) - dent

    n = 38
    for outline, rows in ((brim[::-1], len(brim)), (crown, len(crown))):
        form = Turned(outline, flop)
        A, P, N = wrapped(form, n, form.s)
        r = np.hypot(P[..., 0], P[..., 2])
        c = lay(ramp(P[..., 1], [(0, base), (0.05, base), (0.2, base), (0.27, lit)]), lit, 0.45 * smooth(0.3, 0.39, r) + 0.25 * smooth(0.3, 1, np.cos(A + 0.5)))
        c = lay(c, dark, 0.55 * np.exp(-(((P[..., 1] - 0.05) / 0.02) ** 2)) * (r < 0.225))
        c = c * (1 + 0.06 * mottle(P, 14, 2) + 0.05 * (np.arange(rows) % 2)[:, None])[..., None]
        if felt:
            grid(part, P, c, wrap=True)
        else:
            tiled(part, P, c, "plait", wrap=True)
    under = Turned([(0.19, 0.03), (0.28, 0.012), (0.35, 0.002), (0.391, 0.009), (0.3885, 0.0145)], flop)
    _, P, _ = wrapped(under, n, under.s)
    c = ramp(np.hypot(P[..., 0], P[..., 2]), [(0.19, tint(dark, 0.7)), (0.3, dark), (0.38, base)])
    grid(part, P, c, wrap=True)
    band = ("2f3a4c", "5a6a84", "1c2432") if felt else ("24706c", "4aa196", "123f40")
    ribbon = Turned([(0.199, 0.056), (0.2015, 0.062), (0.194, 0.112), (0.1885, 0.118)], flop)
    A, P, _ = wrapped(ribbon, 30, ribbon.s)
    c = lay(ramp(P[..., 1], [(0.056, band[2]), (0.066, band[0]), (0.105, band[0]), (0.118, band[1])]), band[1], 0.35 * smooth(0.2, 1, np.cos(A + 0.5)))
    grid(part, P * V(1.012, 1, 1.012), c, wrap=True)
    top = Turned(crown, flop)
    o = top.point(1.05, top.height(0.075), 0.012)
    d = unit(V(sin(1.05), 0, cos(1.05)))
    along = np.cross(Y, d)
    feather(part, [o - along * 0.02 - Y * 0.008, o + along * 0.075 + Y * 0.075 + d * 0.022, o + along * 0.115 + Y * 0.175 + d * 0.03], 0.052, "plume", d, cup=0.2)
    if felt:
        rim = Turned(brim[::-1], flop)
        for i in range(30):
            a = i * tau / 30
            rim.stroke(part, [(a, 0.07), (a + 0.11, 0.07)], 0.0065, "f0c9a0", 0.0022, steps=1, taper=0.9)
        patch(part, top, -0.5, 0.17, 0.09, 0.075, "gold", turn=0.2)
    else:
        for i in range(22):
            a = i * tau / 22 + 0.1 * sin(5 * i)
            d = V(sin(a), 0, cos(a))
            y = float(flop(np.array(a), np.array(0.385), np.array(0.014))[1])
            side = np.cross(Y, d)
            end = d * (0.4 + 0.008 * sin(3 * i)) + side * 0.02 * sin(2 * i)
            part.face([d * 0.378 + Y * y - side * 0.005, d * 0.378 + Y * y + side * 0.005, end + Y * (y + 0.004 * sin(i))], [base, lit, lit], Y)
    m.put(part, V(0, 1.88, 0), rot(7 if felt else -6, Z))


# Armour

STEEL, IRONWORK, PLUM = ("626878", "a3aaba", "343745"), ("4c474f", "8d858e", "27242b"), ("706a79", "b2abbb", "3e3946")
TEALS = ("1f6663", "4a9b92", "123f40")


def mail(count=4):
    """Paint for rows of linked rings, each lapping the row below. count is even. Tiles."""

    def paint(u, v):
        x, y = (u + 1) * 1.5, v * count
        c = np.full(u.shape, 0.36)
        for r in range(count + 1, -2, -1):
            q = x + 0.5 * (r % 2)
            d = np.hypot((q % 1 - 0.5) * 1.02, (y - r - 0.42) * 0.86)
            ring = smooth(0.17, 0.08, np.abs(d - 0.44))
            shine = 0.66 + 0.4 * smooth(0.4, -0.5, y - r - 0.42)
            c = c * (1 - ring) + shine * ring
        return 255 * np.clip(c, 0, 1)[..., None] * np.ones(3)

    return paint


def rivet(m, at, out, r, tone=BRASS, n=5):
    """A domed rivet head. Large ones, with more sides, get a rim."""
    rings = [(r, -r * 0.1, tone[2]), (r * 0.62, r * 0.48, tone[1]), (0, r * 0.62, tone[1])]
    if n > 6:
        rings.insert(1, (r * 0.94, r * 0.26, tone[0]))
    m.lathe(V(*at), rings, n, tone[0], axis=V(*out), caps=False)


def plated(tone, form, seed=0):
    """Hand-beaten metal: dark low, pale along ridges, with faint hammer marks."""
    base, lit, dark = tone
    y0, y1 = form.p[:, 1].min(), form.p[:, 1].max()

    def colour(a, s, p, n):
        c = ramp((p[..., 1] - y0) / (y1 - y0), [(0, dark), (0.22, base), (0.8, base), (1, lit)])
        c = lay(c, lit, 0.5 * smooth(0.25, 1, n[..., 1]) + 0.34 * smooth(0.35, 1, np.cos(a - 0.55)))
        c = lay(c, dark, 0.3 * smooth(-0.1, -0.8, n[..., 1]))
        return c * (1 + 0.075 * mottle(p, 21, seed))[..., None]

    return colour


def sash(m, form, path, width, tone, *, thick=0.008, lift=0.0, steps=3, stitch=None):
    """A strap lying on a turned form, through (angle, station) points."""
    q = catmull([(a, s, 0) for a, s in path], steps)[:, :2] if len(path) > 2 else np.linspace(path[0], path[1], steps + 1)
    p, n = form.point(q[:, 0], q[:, 1]), form.normal(q[:, 0], q[:, 1])
    along = np.gradient(p, axis=0)
    side = np.cross(along, n)
    side /= np.linalg.norm(side, axis=1)[:, None]
    w = width / 2
    base, lit, dark = tone
    rows = np.stack([p + side * w * k + n * (lift + h * thick) for k, h in ((-1, -0.5), (-0.88, 1), (0, 1.12), (0.88, 1), (1, -0.5))], axis=1)
    tones = np.stack([np.broadcast_to(rgb(k), p.shape) for k in (dark, lit, base, lit, dark)], axis=1)
    grid(m, rows, tones)
    if stitch:
        for k in (-0.62, 0.62):
            for i in range(len(p) - 1):
                a, b = (p[j] + side[j] * w * k + n[j] * (lift + thick * 1.22) for j in (i, i + 1))
                x, y = a + (b - a) * 0.2, a + (b - a) * 0.75
                o = side[i] * 0.0022
                m.face([x - o, y - o, y + o, x + o], stitch, n[i], norm=n[i])
    return p, n


def helmet(m, y, tone):
    """A pointed helm, facing +Z: rolled rim, riveted brow band, nasal, eye slots and breaths."""
    lit, trim = tone[1], BRASS
    outline = [(0.149, 0.0), (0.157, 0.004), (0.17, 0.022), (0.1735, 0.055), (0.172, 0.11), (0.1705, 0.17), (0.1675, 0.225), (0.153, 0.262), (0.122, 0.299), (0.083, 0.331), (0.045, 0.356), (0.021, 0.367)]

    def ridge(a, r, h):
        d = np.abs((a + pi) % tau - pi)
        k = np.exp(-((d / 0.13) ** 2)) + np.exp(-(((pi - d) / 0.13) ** 2))
        return r * (1 + 0.045 * k * smooth(0.02, 0.1, r) * smooth(0.0, 0.06, h)), h

    form = Turned([(r, h + y) for r, h in outline], lambda a, r, h: (ridge(a, r, h - y)[0], h))
    n = 30

    def metal(a, s, p, w):
        c = plated(tone, form, 6)(a, s, p, w)
        d = np.abs((a + pi) % tau - pi)
        c = lay(c, lit, 0.6 * np.exp(-((np.minimum(d, pi - d) / 0.1) ** 2)))
        return lay(c, lit, 0.55 * (p[..., 1] < y + 0.03) * (p[..., 1] > y + 0.003))

    form.draw(m, n, metal)
    m.lathe(V(0, y + 0.362, 0), [(0.024, 0, trim[2]), (0.0225, 0.006, trim[0]), (0.012, 0.0115, trim[1]), (0.0, 0.019, trim[1])], 10, trim[0], caps=False)
    # Four riveted ribs over the skull.
    for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
        rib = [(a, form.height(y + h, 0.4)) for h in (0.222, 0.262, 0.31, 0.36)]
        sash(m, form, rib, 0.026, trim, thick=0.0045, steps=1)
    ring = [(form.height(y + h), k) for h, k in ((0.178, 0.0), (0.184, 0.0115), (0.22, 0.0115), (0.226, 0.0))]
    A = np.arange(n) * tau / n
    P = np.array([form.point(A, np.full(n, s), k) for s, k in ring])
    grid(m, P, np.stack([np.broadcast_to(rgb(t), (n, 3)) for t in (trim[2], trim[0], trim[1], trim[2])]), wrap=True)
    for i in range(10):
        a = (i + 0.5) * tau / 10
        s = form.height(y + 0.202)
        rivet(m, form.point(a, s, 0.012), form.normal(a, s), 0.0085, trim)
    # Eye slots, framed by a raised lip.
    for k in BOTH:
        a = np.linspace(0.13, 0.76, 6)
        hi, lo = 0.158 - 0.006 * ((a - 0.4) / 0.36) ** 2, 0.118 + 0.007 * ((a - 0.4) / 0.36) ** 2
        rows = [[form.point(k * q, form.height(y + h), 0.0025) for q, h in zip(a, row)] for row in (lo, (lo + hi) / 2, hi)]
        if k < 0:
            rows = [r[::-1] for r in rows]
        grid(m, rows, np.stack([np.broadcast_to(rgb(t), (6, 3)) for t in ("2c2830", "17141a", "0f0d12")]))
        loop = [form.point(k * q, form.height(y + h), 0.004) for q, h in [*zip(a, lo), *zip(a[::-1], hi[::-1])]]
        m.pipe(loop, 0.006, [tint(lit, 0.82 if i < 6 else 1.05) for i in range(12)], 4, ref=Y, closed=True)
        for i in range(3):
            q = k * (0.2 + 0.17 * i)
            s0, s1 = form.height(y + 0.05 + 0.004 * i), form.height(y + 0.092 - 0.004 * i)
            form.stroke(m, [(q, s0), (q, (s0 + s1) / 2), (q, s1)], 0.0125, "19161c", 0.0025, steps=2, taper=0.55)
    bar = [(0.0, form.height(y + h)) for h in (0.036, 0.09, 0.15, 0.196)]
    p, w = sash(m, form, bar, 0.036, trim, thick=0.0125, steps=2, lift=0.002)
    for i in (0, len(p) - 1):
        rivet(m, p[i] + w[i] * 0.0135 + Y * (0.012 if i == 0 else 0.0), w[i], 0.0075, trim)


def strapped(m, form, y0, y1, tone, *, n=30, thick=0.012):
    """A broad belt around a turned form."""
    base, lit, dark = tone
    A = np.arange(n) * tau / n
    P = []
    for y, k in ((y0, 0.0), (y0 + 0.006, 1.0), ((y0 + y1) / 2, 1.12), (y1 - 0.006, 1.0), (y1, 0.0)):
        P.append(form.point(A, np.full(n, form.height(y)), k * thick))
    P = np.array(P)
    grid(m, P, np.stack([np.broadcast_to(rgb(t), (n, 3)) for t in (dark, lit, base, lit, dark)]) * (1 + 0.06 * mottle(P, 15, 7))[..., None], wrap=True)


def armour_stand():
    """A plate and mail coat with a brass-banded helm on a cross-footed rack. The buckle faces -Z."""
    town = TownSheet()
    sheet = Sheet(mail=(36, 36, mail()))
    m = Stock(soft=52, ao=0.085, rough=0.66, both=True, paint=sheet)
    squash = V(1, 1, 0.6)
    body = Mesh(paint=sheet)
    leather = ("7a452d", "b27346", "45251c")
    # Quilted teal skirt under the plates.
    skirt = Turned([(0.306, 0.537), (0.317, 0.544), (0.321, 0.58), (0.31, 0.63), (0.284, 0.69)], lambda a, r, y: (r * (1 + 0.035 * np.abs(np.sin(11 * a)) ** 0.6 - 0.012), y + 0.007 * np.abs(np.sin(11 * a)) * (y < 0.6)))

    def quilt(a, s, p, n):
        k = np.abs(np.sin(11 * a))
        c = lay(ramp(p[..., 1], [(0.53, "123f40"), (0.6, TEALS[0]), (0.75, TEALS[0])]), TEALS[1], 0.42 * smooth(0.45, 1, k))
        c = lay(c, "0f3436", 0.8 * smooth(0.3, 0.05, k))
        return lay(c, "d9a540", 0.9 * (p[..., 1] < 0.5475 + 0.007 * k))

    skirt.draw(body, 44, quilt)
    # Four hoops hang below the belt, each lapping the next.
    for i, (y, r) in enumerate(((0.646, 0.306), (0.72, 0.296), (0.797, 0.288), (0.872, 0.28))):
        hoop = Turned([(r - 0.002, y - 0.003), (r + 0.0205, y + 0.002), (r + 0.0205, y + 0.013), (r + 0.012, y + 0.045), (r - 0.012, y + 0.086)], lambda a, q, h: (q * (1 + 0.012 * np.exp(-((np.abs((a + pi) % tau - pi) / 0.12) ** 2))), h - 0.012 * np.exp(-((np.abs((a + pi) % tau - pi) / 0.22) ** 2))))

        def tone(a, s, p, n, y=y, i=i):
            c = plated(STEEL if i % 2 else PLUM, hoop, i)(a, s, p, n)
            c = lay(c, "c3c8d4", 0.7 * smooth(0.024, 0.012, np.abs(p[..., 1] - y - 0.004)))
            return lay(c, "2f313d", 0.45 * smooth(0.055, 0.08, p[..., 1] - y))

        hoop.draw(body, 30, tone)
        for k in (-2.35, -1.25, -0.42, 0.42, 1.25, 2.35):
            s = hoop.height(y + 0.034, 0.4)
            rivet(body, hoop.point(k, s, 0.001), hoop.normal(k, s), 0.0088)
    # Breast and back plate with a raised keel.
    plate = Turned(
        curve([(0.252, 0.955), (0.256, 1.02), (0.272, 1.1), (0.306, 1.19), (0.322, 1.265), (0.308, 1.335), (0.262, 1.386), (0.196, 1.418), (0.17, 1.426)], 2)[[0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16]],
        lambda a, r, y: (r * (1 + 0.06 * np.exp(-((np.abs((a + pi) % tau - pi) / 0.2) ** 2)) * smooth(1.43, 1.3, y) + 0.02 * np.exp(-(((pi - np.abs((a + pi) % tau - pi)) / 0.2) ** 2))), y),
    )

    def breast(a, s, p, n):
        d = np.abs((a + pi) % tau - pi)
        c = lay(plated(STEEL, plate, 9)(a, s, p, n), STEEL[1], 0.55 * np.exp(-((d / 0.09) ** 2)))
        # The side seam, and an engraved line around the neck.
        c = lay(c, STEEL[2], 0.6 * np.exp(-(((d - pi / 2) / 0.05) ** 2)))
        return c

    plate.draw(body, 34, breast)
    s = plate.height(1.36, 0.5)
    sash(body, plate, [(a, s) for a in np.linspace(-1.35, 1.35, 9)], 0.0085, BRASS, thick=0.0032, lift=0.002, steps=2)
    for k in BOTH:
        for y in (1.07, 1.15, 1.23):
            s = plate.height(y)
            rivet(body, plate.point(k * (pi / 2 - 0.13), s, 0.001), plate.normal(k * (pi / 2 - 0.13), s), 0.0085)
        # Shoulder straps run from the belt over the shoulders and down the back.
        route = ((0.2, 1.045, 0.0), (0.42, 1.2, 0.3), (0.62, 1.32, 0.5), (0.95, 1.386, 0.5), (1.57, 1.398, 0.5), (2.2, 1.378, 0.5), (2.6, 1.28, 0.4), (2.78, 1.16, 0.2), (2.9, 1.045, 0.0))
        path = [(k * a, plate.height(y, lo, 0.62 if lo == 0 else 1.0)) for a, y, lo in route][::-1]
        sash(body, plate, path, 0.066, leather, thick=0.013, steps=2, stitch="e2bd84")
        s = plate.height(1.2, 0.3, 0.8)
        rivet(body, plate.point(k * 0.42, s, 0.014), plate.normal(k * 0.42, s), 0.021, n=10)
    neck = Turned([(0.166, 1.404), (0.178, 1.41), (0.181, 1.424), (0.172, 1.438), (0.158, 1.442)])
    neck.draw(body, 22, lambda a, s, p, n: ramp(p[..., 1], [(1.404, BRASS[2]), (1.412, BRASS[0]), (1.43, BRASS[1]), (1.442, BRASS[0])]))
    strapped(body, plate, 0.962, 1.03, ("5a3227", "8f5a3c", "2f1a18"), n=28, thick=0.02)
    m.put(body, scale=squash)
    frame(m, V(0, 0.996, 0.173), Z, 0.128, 0.104, BRASS, 0.0155)
    m.pipe([(0.066, 0.992, 0.172), (0.1, 0.98, 0.166), (0.122, 0.92, 0.176), (0.128, 0.85, 0.188)], [0.014, 0.017, 0.016, 0.009], "6d3f2b", 4, ref=Y)
    for d in BOTH:
        mail_sleeve(m, V(d * 0.262, 1.262, 0), V(d * 0.441, 0.878, 0), (0.128, 0.105), 0.6, trim=BRASS)
        spaulder(m, d, IRONWORK)
    helmet(m, 1.436, PLUM)
    rack = Mesh()
    plank(rack, (0, 0.051, 0), (0.833, 0.102, 0.14), OAK, bevel=0.017)
    plank(rack, (0, 0.121, 0), (0.154, 0.08, 0.676), CUT, bevel=0.015)
    for end in BOTH:
        plank(rack, (0, 0.041, end * 0.272), (0.136, 0.082, 0.108), "5a3026", bevel=0.014)
        nail(rack, (0, 0.161, end * 0.272), Y, 0.014, "c9a060")
        nail(rack, (end * 0.34, 0.102, 0), Y, 0.012)
    plank(rack, (0, 0.826, 0), (0.116, 1.507, 0.106), HONEY, bevel=0.015)
    plank(rack, (0, 1.29, 0), (0.7, 0.08, 0.1), CUT, bevel=0.014)
    return turned_about(joined(town, sheet, m, rack))


def turned_about(m):
    """Face -Z instead of +Z."""
    out = Stock(soft=m.soft, ao=m.ao, rough=m.rough, both=m.both, paint=m.paint)
    return out.put(m, R=rot(180))


def mail_sleeve(m, a, b, radii, squash, *, trim=BRASS, n=15, rows=7):
    """Mail over an arm, ending in a brass-edged cuff."""
    axis = unit(b - a)
    fore = Z
    up = unit(np.cross(fore, axis))
    q = np.arange(n) * tau / n
    t = np.linspace(0, 1, rows)
    ring, tones = [], []
    for k in t:
        r = (radii[0] + (radii[1] - radii[0]) * k) * (1 + 0.035 * np.sin(3 * q + 9 * k) * k)
        ring.append(a + (b - a) * k + (up * np.cos(q)[:, None] + fore * np.sin(q)[:, None] * squash * 1.35) * r[:, None])
        tones.append(lay(ramp(np.cos(q), [(-1, "6a6e7c"), (0, "8b90a0"), (1, "b3b8c6")]), "4e505e", 0.35 * smooth(0.35, 0.0, k) * np.ones(n)))
    # Rings follow the outward side of the arm on both sleeves.
    ring, tones = np.array(ring), np.array(tones)
    hand = np.cross(ring[0][1] - ring[0][0], ring[1][0] - ring[0][0]) @ (ring[0][0] - a) > 0
    tiled(m, ring if hand else ring[:, ::-1], tones if hand else tones[:, ::-1], "mail", wrap=True)
    cuff = []
    for k, w, tone in ((0.945, 1.0, trim[2]), (0.95, 1.09, trim[1]), (1.0, 1.1, trim[0]), (1.045, 1.11, trim[1]), (1.05, 1.0, trim[2])):
        cuff.append((a + (b - a) * k + (up * np.cos(q)[:, None] + fore * np.sin(q)[:, None] * squash * 1.35) * radii[1] * w, tone))
    P = np.array([p for p, _ in cuff])
    grid(m, P if hand else P[:, ::-1], np.stack([np.broadcast_to(rgb(c), (n, 3)) for _, c in cuff]), wrap=True)


def spaulder(m, side, tone):
    """Three lapped shoulder plates, riveted at the edge."""
    base, lit, dark = tone
    axis = unit(V(side * 0.42, -1, 0))
    out = unit(V(side, 0.42, 0))
    top = V(side * 0.268, 1.335, 0)
    turn = np.linspace(-1.95, 1.95, 11)
    for i, (at, r0, r1, reach) in enumerate(((0.132, 0.143, 0.158, 0.078), (0.072, 0.146, 0.166, 0.082), (0.0, 0.05, 0.172, 0.1))):
        rows, tones = [], []
        lip = [(0.0, 0.0), (0.3, 0.62), (0.62, 0.9), (0.9, 1.0), (0.97, 1.035), (1.0, 1.0)] if i == 2 else [(0.0, 0.0), (0.45, 0.6), (0.88, 1.0), (0.96, 1.05), (1.0, 1.0)]
        for h, k in lip:
            r = r0 + (r1 - r0) * k
            rows.append([top + axis * (at + reach * h) + out * r * cos(q) + Z * r * sin(q) * 0.66 for q in turn])
            shine = [tint(lay(lay(rgb(base), lit, np.array(0.55 * max(cos(q - 0.4 * side), 0) ** 2 + (0.5 if h > 0.93 else 0))), dark, np.array(0.5 * (h < 0.1))), 1 + 0.06 * sin(5 * q + 3 * i)) for q in turn]
            tones.append(shine)
        rows, tones = np.array(rows), np.array(tones)
        flip = np.cross(rows[1][6] - rows[1][5], rows[2][5] - rows[1][5]) @ out < 0
        grid(m, rows[:, ::-1] if flip else rows, tones[:, ::-1] if flip else tones)
        for q in (-1.35, 0.0, 1.35):
            w = out * cos(q) + Z * sin(q) * 0.66
            rivet(m, top + axis * (at + reach * 0.74) + w * (r0 + (r1 - r0) * 0.96), w + axis * -0.1, 0.0095)


def thatch(u, v):
    """Straw stalks lying side by side. Tiles across."""
    x = (u + 1) * 3.5 + 0.12 * np.sin(v * tau)
    i = np.floor(x).astype(int) % 7
    a = np.abs(x % 1 - 0.5) * 2
    k = np.array([1.0, 0.86, 0.97, 0.8, 1.0, 0.9, 0.84])[i] * (1 - 0.34 * a**3)
    node = np.array([0.2, 0.65, 0.4, 0.9, 0.1, 0.55, 0.78])[i]
    return 255 * (k * (1 - 0.16 * smooth(0.035, 0.0, np.abs(v - node))))[..., None] * np.array([1, 0.955, 0.88])


def stone_paint(u, v):
    """The dressed face of a block, with chisel strokes and paler worn edges."""
    p = np.stack([u * 2.2, v * 2.2, 0 * u], axis=-1)
    c = lay(ramp(0.5 + 0.5 * mottle(p, 1.4, 4), [(0, "7d675f"), (0.5, "8f7a70"), (1, "a08c80")]), "6d5953", 0.45 * smooth(0.25, 0.8, mottle(p * 2.4, 1.0, 8)))
    s = (u * 5 + v * 11) + 0.5 * mottle(p * 1.5, 1.0, 5)
    c = c * (1 + 0.06 * np.sin(s * 5) * smooth(-0.2, 0.5, mottle(p * 1.8, 1.0, 2)))[..., None]
    d = np.minimum(1 - np.abs(u), 1 - np.abs(v * 2 - 1)) + 0.03 * mottle(p * 5, 1.0, 3)
    return lay(c, "c3b1a2", 0.6 * smooth(0.11, 0.02, d))


def shield_face(u, v):
    """Six red boards with a gold ring, scuffed where blows have landed."""
    y = 1 - 2 * v
    r = np.hypot(u, y)
    x = (u + 1) * 3
    i = np.floor(x).astype(int).clip(0, 5)
    a = np.abs(x - i - 0.5) * 2
    p = np.stack([u * 14, y * 2.2, 0 * u], axis=-1)
    c = lay(ramp(0.5 + 0.5 * y, [(0, "8a2130"), (0.5, "b02c3c"), (1, "c94650")]), "7a1d2b", 0.35 * smooth(0.0, 0.8, mottle(p, 1.0, 3)))
    c = c * np.array([1.0, 0.9, 1.05, 0.94, 1.02, 0.9])[i][..., None]
    c = lay(c, "4c1520", 0.85 * smooth(0.93, 0.99, a))
    c = lay(c, "e0a93c", 0.95 * smooth(0.022, 0.012, np.abs(r - 0.79 + 0.006 * np.sin(11 * np.arctan2(y, u)))))
    for x0, y0, x1, y1, w in ((-0.55, 0.42, -0.24, 0.18, 0.011), (0.3, -0.3, 0.62, -0.42, 0.013), (0.2, 0.5, 0.36, 0.3, 0.008), (-0.5, -0.36, -0.36, -0.56, 0.009)):
        t = np.clip(((u - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        d = np.hypot(u - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0)) + 0.004 * np.sin(t * 40)
        c = lay(c, "e2b887", 0.9 * smooth(w + 0.006, w - 0.003, d) * np.sin(pi * np.clip(t, 0.06, 0.94)) ** 0.5)
        c = lay(c, "5a1a24", 0.6 * smooth(0.007, 0.0, np.abs(d - w - 0.004)))
    return c


def boards_paint(u, v):
    """Bare boards on the back of a shield."""
    x = (u + 1) * 3
    i = np.floor(x).astype(int).clip(0, 5)
    a = np.abs(x - i - 0.5) * 2
    c = grained(lay(rgb("93553a") * np.array([1.0, 0.88, 1.06, 0.93, 1.03, 0.9])[i][..., None], "c98a58", 0.2 * smooth(0.6, 0.0, a)), v * 0.7 + i, u * 0.45, 0.09, 4)
    return lay(c, "3f231c", 0.85 * smooth(0.92, 0.99, a))


def slab(m, size, cell):
    """A squared block on the ground with every edge chamfered."""
    w, h, d = np.array(size) / 2
    b, o = 0.022, V(0, size[1] / 2, 0)
    corner = {(i, j, k): V(i * w, j * h, k * d) for i in BOTH for j in BOTH for k in BOTH}

    def cut(key, axis):
        """The corner's point on the face across axis."""
        q = corner[key].copy()
        for n in range(3):
            if n != axis:
                q[n] -= key[n] * b
        return q + o

    for axis in range(3):
        e, f = [n for n in range(3) if n != axis]
        for side in BOTH:
            keys = []
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                key = [0, 0, 0]
                key[axis], key[e], key[f] = side, x, y
                keys.append(tuple(key))
            out = np.eye(3)[axis] * side
            uv = m.paint.at(cell, np.array([-1, 1, 1, -1]), np.array([1, 1, 0, 0]))
            m.face([cut(k, axis) for k in keys], V(255, 255, 255) * (1.0 if axis != 1 or side > 0 else 0.6), out, uv=uv)
    for a, b_ in ((0, 1), (1, 2), (0, 2)):
        c = 3 - a - b_
        for i in BOTH:
            for j in BOTH:
                ends = []
                for k in BOTH:
                    key = [0, 0, 0]
                    key[a], key[b_], key[c] = i, j, k
                    ends.append(tuple(key))
                out = np.eye(3)[a] * i + np.eye(3)[b_] * j
                m.face([cut(ends[0], a), cut(ends[1], a), cut(ends[1], b_), cut(ends[0], b_)], "b9a698" if out[1] >= 0 else "6d5a53", out)
    for key in corner:
        m.face([cut(key, n) for n in range(3)], "c3b1a2", V(*key))


def pole(m, half, y, r):
    """A round arm through the post, with pale sawn ends and a few sword cuts."""
    n, tone = 14, HONEY
    streak = 1 + 0.11 * np.random.default_rng(3).uniform(-1, 1, n)
    q = np.arange(n) * tau / n
    ring = [(-half, 0.9 * r), (-half + 0.008, r), (-half * 0.45, r * 0.985), (half * 0.45, r * 0.985), (half - 0.008, r), (half, 0.9 * r)]
    rows = np.array([[V(x, y + k * cos(a), -k * sin(a)) for a in q] for x, k in ring])
    c = ramp(np.cos(q), [(-1, tint(tone, 0.66)), (0.2, tone), (1, tint(tone, 1.2))]) * streak[:, None]
    grid(m, rows[:, ::-1], np.stack([lay(c, "e6b98a", np.array(0.5)) if i in (0, 5) else c for i in range(6)])[:, ::-1], wrap=True)
    for s in BOTH:
        m.lathe(V(s * half, y, 0), [(0.9 * r, 0, "c98d5c"), (0.72 * r, 0.0012, "e8bd8c"), (0.62 * r, 0.0012, "c08250"), (0.4 * r, 0.0014, "e3b482"), (0.3 * r, 0.0014, "bb7c4a"), (0, 0.0016, "d9a673")], n, tone, axis=X * s, caps=False)
    for x, a, w in ((-0.41, 0.5, 0.05), (0.44, 0.75, 0.045), (0.37, 0.35, 0.03)):
        for d, t in ((0.0, "5b2c1c"), (0.0045, "edc495")):
            pts = [V(x + d + 0.012 * k, y + (r + 0.0012) * cos(a + k * w / r / 2), (r + 0.0012) * sin(a + k * w / r / 2)) for k in (-1, -0.3, 0.3, 1)]
            for i, (e, f) in enumerate(pairwise(pts)):
                g = 0.0026 if i == 1 else 0.0016
                m.face([e - X * g, f - X * g, f + X * g, e + X * g], t, e - Y * y, norm=unit((e - Y * y) * V(0, 1, 1)))


def round_board(m, at, r):
    """A painted shield seen from +Z: gilt cross, iron rim and boss, boards behind."""
    part = Mesh(paint=m.paint)
    n = 26
    dome = Turned([(0.905 * r, 0.0), (0.7 * r, 0.0105), (0.46 * r, 0.018), (0.22 * r, 0.0225), (0.0, 0.024)])
    _, P, _ = wrapped(dome, n, dome.s)
    # Up on the shield is -Z here, before it is stood on edge.
    grid(part, P, V(255, 255, 255), part.paint.at("face", P[..., 0] / (0.92 * r), 0.5 + P[..., 2] / (1.84 * r)), wrap=True)
    iron = IRONWORK
    rim = Turned([(0.86 * r, -0.05), (0.97 * r, -0.052), (r, -0.044), (r, 0.004), (0.975 * r, 0.013), (0.905 * r, 0.0125), (0.885 * r, 0.004)])
    rim.draw(part, n, lambda a, s, p, w: lay(lay(np.broadcast_to(rgb(iron[0]), p.shape), iron[1], 0.7 * smooth(0.5, 1, w[..., 1])), iron[2], 0.6 * smooth(0.3, -0.6, w[..., 1])) * (1 + 0.07 * mottle(p, 26, 3))[..., None])
    back = [[V(q * r * sin(a), -0.046, q * r * cos(a)) for a in np.arange(n) * tau / n] for q in (0.0, 0.87)]
    grid(part, back, V(255, 255, 255) * 0.92, part.paint.at("boards", np.array([[p[0] / (0.9 * r) for p in row] for row in back]), np.array([[0.5 + p[2] / (1.8 * r) for p in row] for row in back])), wrap=True)
    for k in range(4):
        a = k * pi / 2
        path = [(a, dome.height(h)) for h in (0.0225, 0.0185, 0.0105, 0.0012)]
        sash(part, dome, path, 0.066, BRASS, thick=0.0105, steps=1, lift=0.001)
        for q in (0.8, 0.42):
            s = np.interp(q * r, dome.p[::-1, 0], dome.s[::-1])
            rivet(part, dome.point(a, s, 0.0115), dome.normal(a, s), 0.0105)
        rivet(part, V(0.94 * r * sin(a + pi / 4), 0.0125, 0.94 * r * cos(a + pi / 4)), Y, 0.0125)
        rivet(part, V(0.94 * r * sin(a), 0.0125, 0.94 * r * cos(a)), Y, 0.0125)
    boss = Turned([(0.268 * r, 0.02), (0.262 * r, 0.033), (0.225 * r, 0.036), (0.213 * r, 0.046), (0.168 * r, 0.068), (0.09 * r, 0.081), (0.0, 0.0845)])
    boss.draw(part, 18, lambda a, s, p, w: lay(lay(np.broadcast_to(rgb(iron[0]), p.shape), iron[1], 0.8 * smooth(0.55, 1, w[..., 1] * 0.8 - w[..., 2] * 0.35)), iron[2], 0.5 * smooth(0.4, -0.2, w[..., 1])))
    # Grip and arm loop behind.
    for x in (-0.045, 0.045):
        part.box((x, -0.054, 0), (0.05, 0.016, r * 1.1), "5e3426", b=0.006)
    part.pipe([(-0.05, -0.062, 0.02), (-0.03, -0.088, 0.02), (0.03, -0.088, 0.02), (0.05, -0.062, 0.02)], 0.011, "8a5a3a", 6, ref=Z)
    m.put(part, V(*at), rot(90, X))


def bullseye(m, at, r):
    """A turned target in three steps, painted red and cream, with arrow holes."""
    part = Mesh(paint=m.paint)
    red, cream = ("b52c3c", "d6525a", "7a1d2c"), ("ecd08e", "faebbd", "b8924e")
    steps = [(1.0, 0.0, red[2]), (1.0, 0.052, red[0]), (0.97, 0.0615, red[1]), (0.9, 0.063, red[0]), (0.652, 0.067, red[0]), (0.645, 0.068, cream[2]), (0.636, 0.0815, cream[1]), (0.6, 0.086, cream[1]), (0.386, 0.089, cream[0]), (0.379, 0.09, red[2]), (0.372, 0.103, red[1]), (0.335, 0.108, red[1]), (0.0, 0.112, red[0])]
    form = Turned([(q * r, h) for q, h, _ in steps])
    n = 30
    tones = np.stack([np.broadcast_to(rgb(t), (n, 3)) for *_, t in steps])

    def paint(a, s, p, w):
        x = np.stack([p[..., 0] * 6, p[..., 2] * 60, 0 * a], axis=-1)
        return tones * (1 + 0.09 * mottle(x, 1.0, 5) + 0.04 * mottle(p, 40, 2))[..., None]

    form.draw(part, n, paint)
    for a, q, w in ((0.7, 0.8, 1.0), (2.9, 0.5, 0.9), (4.0, 0.14, 1.1), (5.6, 0.74, 0.8)):
        s = np.interp(q * r, form.p[::-1, 0], form.s[::-1])
        form.spot(part, a, s, 0.0095 * w, "f2d3a2", 0.0012, 7)
        form.spot(part, a + 0.004, s, 0.0058 * w, "3c1d1a", 0.0022, 6)
    m.put(part, V(*at), rot(90, X))


def practice_stand(target=False):
    """A post on a stone foot, dressed in mail with a shield, or as a straw dummy with a bullseye. Faces -Z."""
    town = TownSheet()
    cells = dict(stone=(64, 48, stone_paint))
    if target:
        cells |= dict(straw=(56, 48, thatch), plait=(48, 32, plait), weave=(44, 44, weave))
    else:
        cells |= dict(mail=(36, 54, mail(6)), face=(148, 148, shield_face), boards=(80, 80, boards_paint))
    sheet = Sheet(**cells)
    m = Stock(soft=52, ao=0.085, rough=0.7, both=True, paint=sheet)
    slab(m, (0.466, 0.122, 0.456), "stone")
    pole(m, 0.535, 1.297, 0.072)
    if target:
        dummy(m)
    else:
        shirt = Turned([(0.249, 0.63), (0.251, 0.65), (0.24, 0.735), (0.222, 0.82), (0.212, 0.905), (0.213, 0.985), (0.232, 1.07), (0.254, 1.155), (0.263, 1.24), (0.251, 1.32), (0.208, 1.39), (0.152, 1.435), (0.118, 1.46)], lambda a, r, y: (r * (1 + 0.05 * smooth(0.95, 0.66, y) * (np.sin(6 * a + 0.6) * 0.7 + 0.3 * np.sin(10 * a)) + 0.022 * np.sin(14 * a) * np.exp(-(((y - 0.94) / 0.07) ** 2))), y - 0.024 * np.abs(np.sin(9 * a)) * (y < 0.655)))
        A, P, N = wrapped(shirt, 36, shirt.s)
        c = lay(ramp(P[..., 1], [(0.62, "6b6f7e"), (0.95, "888d9d"), (1.45, "a7acba")]), "c3c8d4", 0.5 * smooth(0.3, 1, N[..., 1]) + 0.25 * smooth(0.3, 1, np.cos(A - 0.6)))
        c = lay(c, "4d505e", 0.55 * smooth(0.0, -0.06, shirt.shape(A, 1.0, P[..., 1])[0] - 1))
        tiled(m, P, c, "mail", wrap=True)
        hem = [shirt.point(a, 0.0, 0.002) - Y * 0.002 for a in np.arange(36) * tau / 36]
        m.pipe(hem, 0.0085, [BRASS[1] if i % 2 else BRASS[0] for i in range(36)], 4, ref=Y, closed=True)
        strapped(m, shirt, 0.892, 0.98, ("56301f", "8a5638", "2d1916"), n=30, thick=0.014)
        frame(m, V(0, 0.936, 0.23), Z, 0.118, 0.102, BRASS, 0.014)
        m.pipe([(0.058, 0.93, 0.23), (0.088, 0.918, 0.226), (0.104, 0.862, 0.232), (0.108, 0.8, 0.24)], [0.012, 0.015, 0.014, 0.008], "6d3f2b", 4, ref=Y)
        for d in BOTH:
            mail_sleeve(m, V(d * 0.17, 1.317, 0), V(d * 0.4, 1.3, 0), (0.15, 0.145), 0.74, n=18, rows=4)
        round_board(m, (-0.158, 0.3625, 0.281), 0.36)
        helmet(m, 1.452, STEEL)
    post = Mesh()
    plank(post, (0, 0.9, 0), (0.147, 1.634, 0.148), CUT, bevel=0.016)
    plank(post, (0, 0.146, 0), (0.17, 0.05, 0.171), "4c464e", bevel=0.01)
    for s in BOTH:
        nail(post, (s * 0.05, 0.146, 0.0855), Z, 0.0105, "8b8590")
        nail(post, (s * 0.05, 0.146, -0.0855), -Z, 0.0105, "8b8590")
    return turned_about(joined(town, sheet, m, post))


def dummy(m):
    """Bound straw, a sacking head under an old helm and a turned target on the chest."""
    base, lit, dark = "eba445", "ffdb8e", "b06a2a"
    form = Turned([(0.055, 0.688), (0.112, 0.7), (0.176, 0.768), (0.226, 0.85), (0.24, 0.905), (0.2355, 0.936), (0.247, 0.985), (0.252, 1.06), (0.25, 1.14), (0.24, 1.215), (0.2335, 1.252), (0.236, 1.295), (0.205, 1.36), (0.155, 1.408), (0.105, 1.425)], lambda a, r, y: (r * (1 + 0.018 * np.sin(18 * a + 2 * np.sin(3 * a)) + 0.012 * np.sin(5 * a + y * 6)), y))
    A, P, N = wrapped(form, 36, form.s)
    c = lay(ramp(P[..., 1], [(0.69, dark), (0.82, base), (1.1, base), (1.42, lit)]), lit, 0.4 * smooth(0.2, 1, N[..., 1]) + 0.25 * smooth(0.3, 1, np.cos(A - 0.6)))
    for y in (0.936, 1.252):
        c = lay(c, dark, 0.6 * np.exp(-(((P[..., 1] - y) / 0.03) ** 2)))
    tiled(m, P, c * (1 + 0.09 * np.random.default_rng(4).uniform(-1, 1, 36))[:, None], "straw", wrap=True)
    for y in (0.936, 1.252):
        q = np.arange(28) * tau / 28
        rows = np.array([[form.point(a, form.height(y + h), k) for a in q] for h, k in ((-0.024, -0.004), (-0.017, 0.013), (0.0, 0.017), (0.017, 0.013), (0.024, -0.004))])
        tiled(m, rows, np.stack([np.broadcast_to(rgb(t), (28, 3)) for t in ("6b4630", "a97b4c", "c8996a", "b98a5a", "6b4630")]), "plait", wrap=True)
        for i in range(2):
            knot = form.point(2.2, form.height(y), 0.014)
            wisp(m, knot, knot + V(0.05 + 0.03 * i, -0.075 - 0.02 * i, 0.012), 0.0095, "b98a5a", (0.008, 0.012, 0))
    rng = Random(3)
    for i in range(20):
        a = i * 2.4
        d = V(sin(a), 0, cos(a))
        r = 0.02 + 0.075 * (i % 4) / 3
        wisp(m, Y * 0.725 + d * r, Y * rng.uniform(0.595, 0.665) + d * (r + rng.uniform(0.012, 0.04)), rng.uniform(0.0075, 0.0105), STRAW[1] if i % 3 else STRAW[0], d * 0.006)
    for i in range(18):
        a = i * tau / 18 + rng.uniform(-0.1, 0.1)
        d = V(sin(a), 0, cos(a))
        wisp(m, Y * 1.395 + d * 0.125, Y * rng.uniform(1.42, 1.47) + d * rng.uniform(0.185, 0.225), rng.uniform(0.007, 0.0095), STRAW[1] if i % 2 else STRAW[0], Y * 0.018)
    for a, y in ((0.95, 0.99), (-1.15, 1.16), (2.6, 1.05), (-2.4, 1.0), (1.7, 1.18), (-0.9, 0.86)):
        o = form.point(a, form.height(y), 0.002)
        w = form.normal(a, form.height(y))
        wisp(m, o - Y * 0.012, o + w * 0.045 - Y * rng.uniform(0.03, 0.065), 0.0072, STRAW[1], w * 0.014)
    bullseye(m, (0, 1.102, 0.2145), 0.181)
    head = Turned([(0.088, 1.392), (0.09, 1.41), (0.128, 1.436), (0.158, 1.482), (0.17, 1.54), (0.168, 1.6), (0.15, 1.65)], lambda a, r, y: (r * (1 + 0.05 * np.sin(11 * a) * smooth(1.48, 1.4, y) + 0.012 * np.sin(3 * a)), y))
    A, P, _ = wrapped(head, 30, head.s)
    c = lay(ramp(P[..., 1], [(1.39, "7c4d2c"), (1.45, "b9804d"), (1.56, "cf9a62"), (1.65, "a8703f")]), "e5b981", 0.3 * smooth(0.2, 1, np.cos(A - 0.5)))
    tiled(m, P, c, "weave", wrap=True)
    smile = [(-0.5, 1.482), (-0.25, 1.4915), (0.0, 1.4935), (0.25, 1.4915), (0.5, 1.482)]
    head.stroke(m, [(a, head.height(y)) for a, y in smile], 0.009, "4c2b20", 0.0026, steps=3, taper=0.7)
    for a in (-0.38, -0.19, 0.0, 0.19, 0.38):
        q = head.height(1.4915 - 0.02 * a * a * 2)
        head.stroke(m, [(a - 0.02, q - 0.062), (a + 0.02, q + 0.062)], 0.0068, "4c2b20", 0.0034, steps=1, taper=0.8)
    tie = [V(0.098 * sin(a), 1.4135 + 0.004 * sin(2 * a), 0.098 * cos(a)) for a in np.arange(18) * tau / 18]
    m.pipe(tie, 0.0105, ["8b5c38" if i % 2 else "c8996a" for i in range(18)], 5, ref=Y, closed=True)
    helmet(m, 1.601, IRONWORK)


# Figurehead

AZURE, GILT, FLESH = ("20588e", "5a97c9", "123659"), ("dc9b34", "ffd57e", "8d5a1d"), ("f1cfa1", "ffeccb", "c08a5e")
GOWN = np.array(
    [  # height, centre, half width, half depth
        (0.318, -0.028, 0.222, 0.158), (0.332, -0.022, 0.236, 0.17), (0.368, -0.012, 0.242, 0.175), (0.46, 0.01, 0.248, 0.178), (0.58, 0.039, 0.249, 0.175),
        (0.72, 0.074, 0.238, 0.168), (0.88, 0.114, 0.221, 0.157), (1.02, 0.15, 0.2, 0.145), (1.12, 0.178, 0.182, 0.134), (1.2, 0.203, 0.171, 0.128),
        (1.28, 0.232, 0.176, 0.134), (1.36, 0.258, 0.189, 0.142), (1.43, 0.279, 0.2, 0.147), (1.49, 0.292, 0.199, 0.139), (1.535, 0.299, 0.193, 0.127), (1.56, 0.302, 0.186, 0.119),
    ]
)


def gown_at(a, y, lift=0.0):
    """A place on the gown, with its cut folds. Angles run from the front towards +X."""
    a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float))
    c, w, d = (np.interp(y, GOWN[:, 0], GOWN[:, k]) for k in (1, 2, 3))
    fold = gown_fold(a, y)
    bust = sum(0.034 * np.exp(-(((a - s * 0.56) / 0.36) ** 2) - ((y - 1.432) / 0.062) ** 2) for s in BOTH)
    dip = 0.026 * np.cos(a) * smooth(1.5, 1.56, y)
    return np.stack([np.sin(a) * (w * (1 + fold) + lift), y - dip, c + np.cos(a) * (d * (1 + fold) + lift + bust)], axis=-1)


def gown_fold(a, y):
    """Rounded pleats with narrow cuts between them, sweeping down from the waist."""
    b = a + 0.16 * np.sin(2 * a + 0.4) + 0.2 * (y - 0.7) * np.sin(a)
    ridge = np.abs(np.sin(6.5 * b)) ** 0.62
    return (0.105 * smooth(1.13, 0.4, y) + 0.012 * smooth(1.28, 1.14, y)) * (ridge - 0.72)


def visage(u, v):
    """The painted face, seen from the front. Its edges are plain flesh."""
    x, y = u * 0.13, (0.5 - v) * 0.31
    base, lit, _ = FLESH
    c = lay(np.broadcast_to(rgb(base), (*u.shape, 3)).astype(float), "dcab7c", 0.55 * smooth(0.062, 0.118, np.abs(x)) + 0.4 * smooth(-0.1, -0.15, y))
    c = lay(c, lit, 0.55 * np.exp(-((x / 0.05) ** 2) - ((y - 0.062) / 0.035) ** 2) + 0.4 * np.exp(-((x / 0.009) ** 2) - ((y + 0.004) / 0.032) ** 2))
    c = grained(c, y * 4 + 3, x * 1.4, 0.02, 7)
    m, s = np.abs(x), np.sign(x)
    c = lay(c, "e57f68", 0.7 * np.exp(-(((m - 0.062) / 0.022) ** 2) - ((y + 0.034) / 0.019) ** 2))
    ex, ey = m - 0.047, y - 0.012
    k = 1 - (ex / 0.0235) ** 2
    top, low = 0.0145 * np.maximum(k, 0) ** 0.8, -0.0085 * np.maximum(k, 0)
    c = lay(c, "e7a985", 0.6 * smooth(0.012, 0.0, np.abs(ey - top - 0.004)) * (np.abs(ex) < 0.026))
    inside = smooth(-0.0006, 0.0006, np.minimum(top - ey, ey - low)) * (k > 0)
    white = ramp(ey, [(-0.008, "fffaf0"), (0.012, "d9cdbd")])
    r = np.hypot(x - s * 0.0465, y - 0.0135)
    iris = lay(ramp(ey, [(-0.01, "7ab6d6"), (0.012, "2d6488")]), "1c3e58", smooth(0.008, 0.0108, r))
    ball_ = smooth(0.0112, 0.0102, r)[..., None]
    white = white * (1 - ball_) + iris * ball_
    white = lay(white, "1a1520", smooth(0.0056, 0.0046, r))
    white = lay(white, "ffffff", smooth(0.0034, 0.0022, np.hypot(x - s * 0.0465 - 0.0036, y - 0.0178)))
    c = c * (1 - inside)[..., None] + white * inside[..., None]
    c = lay(c, "35211f", smooth(0.0034, 0.0018, np.abs(ey - top) + 0.0016 * smooth(0.0, -0.022, ex)) * (np.abs(ex) < 0.0255))
    c = lay(c, "35211f", 0.9 * smooth(0.0024, 0.0008, np.abs(ey - 0.0035 - 0.55 * (ex - 0.022))) * (ex > 0.0205) * (ex < 0.03))
    c = lay(c, "a8694a", 0.7 * smooth(0.0016, 0.0004, np.abs(ey - low)) * (np.abs(ex) < 0.021))
    c = lay(c, "c98a62", 0.6 * smooth(0.0017, 0.0005, np.abs(ey - top - 0.0085)) * (np.abs(ex) < 0.022))
    brow = 0.0395 + 0.0075 * (1 - ((ex - 0.004) / 0.033) ** 2)
    c = lay(c, "a0682c", 0.92 * smooth(0.0012, 0.0, np.abs(ey + 0.012 - brow) - 0.0034 * np.clip(1 - ((ex + 0.004) / 0.033) ** 2, 0, 1)) * (np.abs(ex) < 0.034))
    c = lay(c, "b8694c", 0.85 * smooth(1.2, 0.7, np.hypot((m - 0.0098) / 0.0042, (y + 0.0405) / 0.0026)))
    c = lay(c, "d79c72", 0.5 * np.exp(-(((m - 0.017) / 0.0045) ** 2) - ((y + 0.022) / 0.016) ** 2))
    t = x / 0.0305
    seam = -0.0692 + 0.0078 * t * t
    up = seam + 0.0098 * np.maximum(1 - np.abs(t) ** 1.7, 0) - 0.0024 * np.exp(-((t / 0.15) ** 2))
    down = seam - 0.0118 * np.maximum(1 - t * t, 0) ** 0.8
    c = lay(c, "b23a40", smooth(-0.0004, 0.0008, np.minimum(up - y, y - seam)) * (np.abs(t) < 1))
    c = lay(c, "cc4f50", smooth(-0.0004, 0.0008, np.minimum(seam - y, y - down)) * (np.abs(t) < 1))
    c = lay(c, "f0a294", 0.7 * np.exp(-((x / 0.009) ** 2) - ((y + 0.0765) / 0.0022) ** 2))
    c = lay(c, "6d2328", 0.95 * smooth(0.0016, 0.0006, np.abs(y - seam)) * (np.abs(t) < 1.06))
    return lay(c, "d59b70", 0.55 * np.exp(-((x / 0.018) ** 2) - ((y + 0.0895) / 0.0045) ** 2))


def nameboard(u, v):
    """GANNET in gilt strokes on a blue board."""
    c = lay(ramp(v, [(0, "2b6aa3"), (0.5, AZURE[0]), (1, "184a7a")]), "123659", 0.3 * mottle(np.stack([u * 9, v * 4, 0 * u], axis=-1), 1.0, 5).clip(0, 1))
    c = grained(c, u, v * 0.4, 0.05, 3)
    d = np.minimum((1 - np.abs(u)) * 3.2, 1 - np.abs(v * 2 - 1))
    c = lay(c, GILT[0], smooth(0.05, 0.03, np.abs(d - 0.16)))
    c = lay(c, "e9c791", 0.7 * smooth(0.06, 0.02, d + 0.03 * np.sin(u * 40)))
    letters = dict(
        G=[(0.92, 0.2, 0.55, 0.0), (0.55, 0.0, 0.12, 0.22), (0.12, 0.22, 0.02, 0.5), (0.02, 0.5, 0.12, 0.8), (0.12, 0.8, 0.55, 1.0), (0.55, 1.0, 0.92, 0.84), (0.92, 0.84, 0.92, 0.55), (0.92, 0.55, 0.58, 0.55)],
        A=[(0.0, 1.0, 0.48, 0.0), (0.48, 0.0, 0.98, 1.0), (0.18, 0.64, 0.8, 0.64)],
        N=[(0.06, 1.0, 0.06, 0.0), (0.06, 0.0, 0.92, 1.0), (0.92, 1.0, 0.92, 0.0)],
        E=[(0.08, 0.0, 0.08, 1.0), (0.08, 0.0, 0.88, 0.0), (0.08, 0.5, 0.72, 0.5), (0.08, 1.0, 0.9, 1.0)],
        T=[(0.0, 0.0, 1.0, 0.0), (0.5, 0.0, 0.5, 1.0)],
    )
    x, y = (u + 1) / 2 * 8.2 - 0.62, (v - 0.29) / 0.42
    for i, ch in enumerate("GANNET"):
        for x0, y0, x1, y1 in letters[ch]:
            a, b = (x0 * 0.84 + i * 1.19, y0), (x1 * 0.84 + i * 1.19, y1)
            dx, dy = b[0] - a[0], (b[1] - a[1]) * 1.25
            t = np.clip(((x - a[0]) * dx + (y - a[1]) * 1.25 * dy) / (dx * dx + dy * dy), 0, 1)
            e = np.hypot(x - a[0] - t * dx, (y - a[1]) * 1.25 - t * dy)
            c = lay(c, "0d2a47", 0.6 * smooth(0.2, 0.1, np.hypot(x - 0.05 - a[0] - t * dx, (y - 0.06 - a[1]) * 1.25 - t * dy)))
            c = lay(c, GILT[1], smooth(0.125, 0.085, e))
    return c


def figurehead():
    """The woman from Gannet's bow in blue and gilt, a gannet on her arm, bolted to a length of stem. Faces -Z."""
    town = TownSheet()
    sheet = Sheet(
        face=(176, 208, visage),
        gilt=(34, 104, strands(GILT, 5)),
        name=(150, 52, nameboard),
        vane=(28, 84, plume("ece0cb", "fffaf0", root="c5b49c", seed=1, edge=0.16)),
        tip=(28, 84, plume("37323d", "8f8a94", root="2a2630", shaft="6a6470", seed=2, edge=0.13)),
        eye=(36, 36, gaze("a9d3e2", "3c3a48", droop=0.8, size=0.5)),
    )
    m = Stock(soft=60, ao=0.075, rough=0.72, both=True, paint=sheet)
    gown(m)
    skull = V(-0.022, 1.852, 0.424)
    turn = rot(-9) @ rot(4, X) @ rot(-3, Z)
    bust(m, skull, turn)
    tresses(m, skull, turn)
    for s in BOTH:
        arm(m, s)
    bird = Mesh(paint=sheet)
    gannet(bird)
    m.put(bird, V(-0.306, 1.372, 0.555), rot(-90))
    timber = Mesh()
    footing(m, timber)
    return turned_about(joined(town, sheet, m, timber))


def gown(m):
    """Blue cloth cut in pleats, with gilt borders, a knotted sash and a brooch."""
    base, lit, dark = AZURE
    n = 37
    a = np.arange(n) * tau / n
    # Extra rings make crisp gilt borders at the hem and the neck.
    ys = np.sort(np.r_[GOWN[:-1, 0], 0.3695, 1.5355, 1.56])
    rows, tones = [], []
    for y in ys:
        p = gown_at(a, np.full(n, y), 0.0025 if y < 0.369 or y > 1.5352 else 0.0)
        f = gown_fold(a, np.full(n, y)) / 0.085
        c = lay(ramp(np.full(n, y), [(0.32, tint(base, 0.8)), (0.7, base), (1.5, tint(base, 1.1))]), dark, 0.95 * smooth(-0.05, -0.5, f))
        c = lay(c, lit, 0.6 * smooth(0.02, 0.26, f) + 0.2 * smooth(0.2, 1, np.cos(a + 0.5)))
        if y < 0.369 or y > 1.5352:
            c = lay(lay(np.broadcast_to(rgb(GILT[0]), (n, 3)), GILT[2], 0.8 * smooth(0.0, -0.5, f)), GILT[1], 0.6 * smooth(0.02, 0.26, f) + 0.25 * (y > 1.5))
        rows.append(p)
        tones.append(c * (1 + 0.05 * mottle(p, 14, 3))[:, None])
    grid(m, rows, np.array(tones), wrap=True)
    m.face(rows[0], dark, -Y)
    # A row of gilt scales above the hem, and chips where the paint has gone from the pleats.
    for i in range(26):
        q = i * tau / 26
        mark = [gown_at(q + dx, y, 0.0035) for dx, y in ((-0.05, 0.405), (0.0, 0.384), (0.05, 0.405), (0.0, 0.452))]
        m.face(mark, [GILT[0], GILT[2], GILT[0], GILT[1]], V(sin(q), 0, cos(q)))
    chips = Random(6)
    for q, y, r in ((0.32, 0.62, 0.013), (-0.55, 0.86, 0.01), (-0.2, 0.53, 0.009), (0.75, 0.47, 0.012), (-1.3, 0.7, 0.014), (1.75, 0.58, 0.013), (2.6, 0.9, 0.016), (-2.4, 0.66, 0.015)):
        shape = [gown_at(q + r * 4.2 * cos(k) * chips.uniform(0.75, 1.1), y + r * 1.7 * sin(k) * chips.uniform(0.75, 1.1), 0.0025) for k in np.arange(7) * tau / 7]
        m.face(shape, [lay(rgb(LIME_WOOD), "a8784a", np.array(chips.uniform(0.1, 0.5))) for _ in shape], V(sin(q), 0, cos(q)))
    # Sash, brooch and two hanging ends.
    red, pale, deep = "b32e40", "df6462", "701a2c"
    P, T = [], []
    for y, k, t in ((1.1, 0.002, deep), (1.12, 0.019, pale), (1.143, 0.011, deep), (1.161, 0.0185, pale), (1.18, 0.011, deep), (1.202, 0.0175, pale), (1.224, 0.002, deep)):
        b = np.arange(28) * tau / 28
        P.append(gown_at(b, y + 0.012 * np.cos(b + 0.6) - 0.004, k + 0.003 * np.sin(5 * b + y * 60)))
        T.append(np.broadcast_to(rgb(t), (28, 3)) * (1 + 0.06 * mottle(P[-1], 26, 4))[:, None])
    grid(m, P, np.array(T), wrap=True)
    for i, (x, low) in enumerate(((0.86, 0.79), (1.08, 0.88))):
        path = [gown_at(x + 0.05 * k, y, 0.02 + 0.004 * i) for k, y in enumerate(np.linspace(1.14, low, 6))]
        rows = []
        for k, p in enumerate(path):
            side = unit(np.cross(Y, V(sin(x), 0, cos(x))))
            w = 0.026 + 0.0065 * k
            rows.append([p + side * w * q + V(sin(x), 0, cos(x)) * 0.008 * (1 - q * q) + Y * (0.016 * q if k == 5 else 0) for q in (-1, 0, 1)])
        grid(m, rows[::-1], np.array([[rgb(t) for t in (deep, tint(red, 1 + 0.06 * k), pale)] for k in range(6)])[::-1])
    knot = gown_at(0.95, 1.15, 0.02)
    m.lathe(knot - Y * 0.03, [(0.012, 0, deep), (0.031, 0.014, red), (0.034, 0.03, pale), (0.028, 0.05, red), (0.01, 0.062, deep)], 10, red)
    o = gown_at(0.0, 1.158, 0.0225)
    out = unit(V(0, 0.16, 1))
    m.lathe(o, [(0.07, 0, GILT[2]), (0.066, 0.012, GILT[1]), (0, 0.0125, GILT[0])], 4, GILT[0], axis=out, ref=X, caps=False)
    gem(m, o + out * 0.013, out, 0.03, "2a8d86", GILT[0])
    for y in (1.262, 1.342, 1.42):
        p = gown_at(0.0, y, 0.002)
        m.lathe(p, [(0.0185, 0, GILT[2]), (0.0165, 0.008, GILT[0]), (0, 0.0155, GILT[1])], 9, GILT[0], axis=V(0, 0.1, 1), caps=False)


def bust(m, skull, turn):
    """Head, neck and shoulders in one carved piece, with the face painted on."""
    size = 1.1

    def at(x, y, z):
        return skull + turn @ V(x, y, z) * size

    def lump(at_, radii):
        return ball(at_, np.array(radii) * size, turn)

    form = [
        ball((0, 1.522, 0.295), (0.165, 0.062, 0.092)),
        ball((0, 1.556, 0.285), (0.2, 0.04, 0.07)),
        bone((0, 1.57, 0.292), at(0, -0.075, -0.018), 0.058, 0.046),
        lump(at(0, 0.03, -0.004), (0.098, 0.106, 0.1)),
        lump(at(0, -0.038, 0.032), (0.076, 0.074, 0.07)),
        lump(at(0, -0.1, 0.066), (0.028, 0.022, 0.024)),
        lump(at(0, 0.052, 0.045), (0.074, 0.05, 0.05)),
        bone(at(0, 0.02, 0.105), at(0, -0.027, 0.122), 0.0085, 0.0115),
        lump(at(0, -0.063, 0.1), (0.02, 0.0065, 0.009)),
        lump(at(0, -0.0765, 0.098), (0.0175, 0.0065, 0.008)),
    ]
    for s in BOTH:
        form += [ball((s * 0.195, 1.565, 0.283), (0.056, 0.044, 0.052)), lump(at(s * 0.05, -0.036, 0.062), (0.032, 0.031, 0.029)), lump(at(s * 0.0465, 0.012, 0.079), (0.02, 0.0115, 0.0135)), lump(at(s * 0.01, -0.0335, 0.113), (0.0075, 0.006, 0.007))]

    def light(p, n):
        k = 0.93 + 0.07 * smooth(-0.2, 0.8, n[:, 1]) - 0.2 * smooth(-0.1, -0.9, n[:, 1])
        return 255 * k[:, None] * lay(np.ones((len(p), 3)), np.array([0.93, 0.84, 0.76]), smooth(-0.3, -0.95, n[:, 1]))

    def spot(p, n):
        q = (p - skull) @ turn / size
        return m.paint.at("face", np.clip(q[:, 0] / 0.13, -1, 1), np.clip(0.5 - q[:, 1] / 0.31, 0, 1))

    def detail(p):
        q = (p - skull) @ turn / size
        return 1 + 7 * smooth(0.05, 0.075, q[:, 2]) * smooth(-0.12, -0.1, q[:, 1]) * smooth(0.07, 0.05, q[:, 1])

    hide(m, form, 1040, light, soft=0.0075, cell=0.0078, keep=detail, uv=spot)


def tresses(m, skull, turn):
    """Gilded hair, parted in the middle, coiled on top and falling down the back."""
    base, lit, dark = GILT
    size = 1.1

    def at(x, y, z):
        return skull + turn @ V(x, y, z) * size

    cap = [ball(at(0, 0.05, -0.034), np.array((0.118, 0.1, 0.1)) * size, turn), ball(at(0, 0.0, -0.062), np.array((0.1, 0.1, 0.07)) * size, turn), ball(at(0, 0.0905, 0.016), np.array((0.088, 0.056, 0.066)) * size, turn)]
    for s in BOTH:
        cap.append(ball(at(s * 0.088, -0.005, -0.008), np.array((0.024, 0.062, 0.05)) * size, turn))

    def gold(p, n):
        return lay(ramp(n[:, 1] * 0.5 + 0.5, [(0, dark), (0.45, base), (1, base)]), lit, 0.6 * smooth(0.2, 1, n[:, 1])) * (1 + 0.08 * mottle(p, 40, 4))[:, None]

    field = hide(m, cap, 210, gold, soft=0.008, cell=0.0135)[0]
    for s in BOTH:
        for i in range(5):
            # Waves run from the parting, over the temple and back to the nape.
            z = 0.07 - 0.034 * i
            path = [at(s * 0.003, 0.138 - 0.008 * abs(i - 1.5), z), at(s * (0.066 + 0.006 * i), 0.112 - 0.004 * i, z + 0.004), at(s * 0.114, 0.045 - 0.012 * i, z - 0.016), at(s * (0.112 - 0.006 * i), -0.03 - 0.016 * i, z - 0.056)]
            feather(m, path, 0.054 if i == 0 else 0.066, "gilt", V(s * 0.9, 1, 0.3), hair=True, shape=((0, 0.75), (0.25, 1.0), (0.5, 1.0), (0.8, 0.8), (1, 0.12)), cup=0.24, field=field, gap=(-0.006, 0.005 + 0.0012 * (4 - i)), hug=0.006, tone=1 + 0.05 * (i % 2))
    for i, (x, low) in enumerate(((-0.088, 1.6), (0.088, 1.6), (-0.056, 1.555), (0.056, 1.555), (-0.02, 1.53), (0.022, 1.535))):
        top = at(x * 0.9, 0.0, -0.1)
        path = [top, V(x * 1.25 - 0.012, 1.77, 0.238 - 0.01 * (i % 2)), V(x * 1.18 - 0.006, 1.67, 0.182), V(x * 1.05, low, 0.158)]
        feather(m, path, 0.078, "gilt", V(x * 3, 0.1, -1), hair=True, shape=LOCK, cup=0.34, tone=1 + 0.06 * (i % 3))
    # The coil: a rope of hair wound to a knot.
    o, d = at(0.0, 0.17, -0.084), turn @ unit(V(0, 0.9, -0.45))
    side = unit(np.cross(d, Z))
    fore = np.cross(side, d)
    n = 15
    q = np.arange(n) * tau / n
    outline = [(0.05, -0.052), (0.074, -0.03), (0.077, -0.008), (0.062, 0.012), (0.063, 0.023), (0.05, 0.043), (0.031, 0.0495), (0.025, 0.061), (0.0, 0.069)]
    rows, tones = [], []
    for i, (r, h) in enumerate(outline):
        twist = 0.5 + 0.5 * np.cos(9 * q + i * 1.5)
        rows.append([o + d * h + (side * sin(a) + fore * cos(a)) * r * (1 + 0.045 * k) for a, k in zip(q, twist)])
        groove = i in (3, 6)
        tones.append(lay(lay(np.broadcast_to(rgb(base), (n, 3)), lit, 0.75 * twist * (0.4 + 0.6 * h / 0.07 if h > 0 else 0.4)), dark, 0.75 * (1 - twist) ** 2 + 0.6 * groove))
    up = np.cross(np.array(rows[1][1]) - rows[1][0], np.array(rows[2][0]) - rows[1][0]) @ (np.array(rows[1][0]) - o)
    grid(m, rows if up > 0 else [r[::-1] for r in rows], np.array(tones) if up > 0 else np.array(tones)[:, ::-1], wrap=True)


def arm(m, side):
    """A bare arm with jointed fingers below a puffed sleeve. -X carries the bird, +X rests on the heart."""
    base, lit, dark = FLESH
    shoulder = V(side * 0.228, 1.562, 0.285)
    form = []
    if side < 0:
        elbow, wrist = V(-0.338, 1.345, 0.405), V(-0.3, 1.338, 0.735)
        fwd, across, palm = V(0.02, -0.03, 1), V(1, 0, 0), V(-0.297, 1.336, 0.772)
        curl = V(0, -1, 0)
    else:
        elbow, wrist = V(0.322, 1.35, 0.362), V(0.142, 1.437, 0.484)
        fwd, across, palm = V(-1, 0.3, 0.03), V(-0.3, -1, 0.04), V(0.092, 1.4555, 0.494)
        curl = V(0, 0, -1)
    fwd = unit(fwd)
    across = unit(across - fwd * (across @ fwd))
    back = np.cross(fwd, across)
    form += [bone(shoulder, elbow, 0.047, 0.037), bone(elbow, wrist, 0.0365, 0.024), ball(palm, (0.035, 0.0165, 0.041), np.column_stack((across, back, fwd)))]
    for k, (reach, bend) in enumerate(((0.92, 0.7), (1.06, 0.5), (1.0, 0.6), (0.8, 0.9))):
        # Fingers fan a little, so each one stands clear of the next.
        way = unit(fwd + across * (k - 1.5) * 0.115)
        o = palm + across * (k - 1.5) * 0.0195 + way * 0.03
        mid = o + way * 0.036 * reach + curl * 0.004 * bend
        end = mid + way * 0.03 * reach + curl * 0.016 * bend
        form += [bone(o, mid, 0.0087, 0.0078), bone(mid, end, 0.0074, 0.0058)]
    thumb = palm - across * 0.027
    form += [bone(thumb - fwd * 0.012, thumb - across * 0.02 + fwd * 0.02, 0.0105, 0.0085), bone(thumb - across * 0.02 + fwd * 0.02, thumb - across * 0.021 + fwd * 0.048, 0.008, 0.0062)]

    def skin_tone(p, n):
        c = lay(ramp(n[:, 1] * 0.5 + 0.5, [(0, dark), (0.45, base), (1, base)]), lit, 0.6 * smooth(0.25, 1, n[:, 1]))
        c = lay(c, "e08f74", 0.28 * smooth(0.055, 0.02, np.linalg.norm(p - palm - fwd * 0.05, axis=1)))
        return lay(c, "d99a70", 0.35 * smooth(0.05, 0.02, np.linalg.norm(p - elbow, axis=1))) * (1 + 0.035 * mottle(p, 30, 6))[:, None]

    hide(m, form, 470, skin_tone, soft=0.003, cell=0.0064, keep=lambda p: 1 + 9 * smooth(0.11, 0.08, np.linalg.norm(p - palm - fwd * 0.04, axis=1)))
    # Puffed sleeve gathered into a gilt band.
    axis = unit(elbow - shoulder)
    u = unit(np.cross(axis, Z))
    w = np.cross(axis, u)
    n = 16
    q = np.arange(n) * tau / n
    rows, tones = [], []
    for h, r, band in ((-0.057, 0.0, 0), (-0.046, 0.055, 0), (-0.02, 0.081, 0), (0.018, 0.089, 0), (0.052, 0.079, 0), (0.074, 0.058, 0), (0.0755, 0.0585, 1), (0.084, 0.0635, 1), (0.099, 0.052, 1)):
        gather = 0 if band else 0.05 * np.abs(np.sin(4 * q + 0.4)) ** 0.7 * (1.3 if h > 0.03 or h < -0.03 else 0.8)
        ring = [shoulder + axis * h + (u * cos(a) + w * sin(a)) * r * (0.97 + g) for a, g in zip(q, np.broadcast_to(gather, n))]
        rows.append(ring)
        tone = GILT if band else AZURE
        c = lay(np.broadcast_to(rgb(tone[0]), (n, 3)), tone[2], (0 if band else 0.75) * (1 - np.abs(np.sin(4 * q + 0.4))) ** 1.6)
        tones.append(lay(c, tone[1], 0.5 * smooth(0.0, 1.0, np.array([(p - shoulder - axis * h)[1] / max(r, 0.01) for p in ring]))))
    flip = np.cross(rows[3][1] - rows[3][0], rows[4][0] - rows[3][0]) @ (rows[3][0] - shoulder) < 0
    grid(m, [r[::-1] for r in rows] if flip else rows, np.array(tones)[:, ::-1] if flip else np.array(tones), wrap=True)


def gannet(m):
    """The seabird, looking along +X with its feet at the origin. Cream, with a honey head and black wing tips."""
    white, warm, shade = "fdf0d8", "fffcf2", "c9b397"

    def down(p, n):
        c = lay(ramp(n[:, 1] * 0.5 + 0.5, [(0, shade), (0.45, white), (1, white)]), warm, 0.6 * smooth(0.3, 1, n[:, 1]))
        return lay(c, "eebd62", 0.85 * smooth(0.12, 0.2, p[:, 0] * 0.55 + (p[:, 1] - 0.12) * 0.9)) * (1 + 0.03 * mottle(p, 40, 3))[:, None]

    form = [ball((-0.025, 0.118, 0), (0.158, 0.068, 0.07), rot(4, Z)), ball((0.075, 0.13, 0), (0.09, 0.07, 0.066)), bone((0.12, 0.165, 0), (0.198, 0.235, 0), 0.046, 0.034), ball((0.215, 0.252, 0), (0.056, 0.047, 0.043)), ball((0.248, 0.244, 0), (0.03, 0.028, 0.027)), ball((-0.15, 0.13, 0), (0.07, 0.028, 0.04))]
    for s in BOTH:
        form += [ball((-0.03, 0.135, s * 0.058), (0.12, 0.042, 0.021)), ball((0.0, 0.082, s * 0.027), (0.034, 0.026, 0.02))]
    field = hide(m, form, 440, down, soft=0.009, keep=lambda p: 1 + 2 * smooth(0.13, 0.17, p[:, 0]))[0]
    for s in BOTH:
        rows = [
            (4, ((-0.1, -0.5), (-0.1, 0.45)), ((0.95, -0.4), (1.5, 0.3)), 0.042, "tip", (0.001, 0.0035), 0.08),
            (5, ((-0.45, -0.6), (-0.45, 0.55)), ((0.25, -0.66), (0.85, 0.44)), 0.04, "vane", (0.001, 0.007), 0.07),
            (4, ((-0.98, -0.42), (-0.96, 0.45)), ((-0.3, -0.7), (0.1, 0.52)), 0.045, "vane", (-0.003, 0.0095), 0.03),
        ]
        folded(m, field, s, (-0.045, 0.138, 0.062), (-0.12, 0.004, -0.018), (0.004, 0.045, -0.012), 0.018, rows, 0.0008)
        eye(m, land(field, (0.25, 0.262, s * 0.15), (0.226, 0.2555, 0), -0.0012), V(0.4, 0.14, s), 0.0108, "4c5a6c", n=11)
        # Webbed feet fold over the round of her arm.
        foot = Mesh(paint=m.paint)
        webbed(foot, (0.012, 0.004, s * 0.017), "6f6c74", 0.052, 0.008, yaw=-s * 5, spread=24, far=True)
        for f in foot.faces:
            f[0][:, 1] += 0.004 - 14 * f[0][:, 2] ** 2
        m.put(foot)
        m.pipe([(0.0, 0.085, s * 0.026), (-0.004, 0.045, s * 0.023), (0.012, 0.004, s * 0.017)], [0.016, 0.0088, 0.0085], ["e6d3b4", "85818a", "6f6c74"], 6, ref=X, caps=False)
    for k in (0, 1, -1, 2, -2):
        a = V(-0.19, 0.133, 0.008 * k)
        feather(m, [a, a + V(-0.04, 0.004, 0.005 * k), a + V(-0.088 + 0.007 * abs(k), 0.012, 0.011 * k)], 0.026, "vane" if k else "tip", V(0.1, 1, 0.08 * k), cup=0.1)
    bill = [(0.262, 0.247, 0.0165, 0.0175, 0.003), (0.3, 0.242, 0.0145, 0.0135, 0.003), (0.35, 0.231, 0.0095, 0.009, 0.0025), (0.395, 0.217, 0.0045, 0.005, 0.0018), (0.4175, 0.207, 0, 0, 0)]
    under = [(0.262, 0.236, 0.0145, 0.003, 0.0105), (0.3, 0.232, 0.0125, 0.003, 0.0085), (0.35, 0.2235, 0.008, 0.0025, 0.0055), (0.405, 0.2095, 0, 0, 0)]
    loft(m, [(x, y, 0) for x, y, *_ in bill], [q[2:] for q in bill], ["4a5260", "8d9aa8", "9fadba", "8593a1", "5b6673"], 8)
    loft(m, [(x, y, 0) for x, y, *_ in under], [q[2:] for q in under], ["3f4652", "6d7a88", "76838f", "555f6b"], 7)


def footing(m, timber):
    """Scrolled bracket with its nameboard, a chamfered plinth, and the ship's stem behind."""
    base, lit, dark = "8f5033", "c98656", "4c2a22"
    c0, r0 = V(0, 0.188, 0.176), 0.129
    q = np.radians(np.linspace(72, -112, 14))
    outline = [(-0.298, 0.1), (-0.285, 0.27), (-0.262, 0.345), (-0.21, 0.372), (-0.13, 0.36), (-0.04, 0.33), (0.06, 0.322), (0.14, 0.325), *[(c0[2] + r0 * cos(a), c0[1] + r0 * sin(a)) for a in q], (0.05, 0.086), (-0.29, 0.086)]
    shade = [lay(lay(rgb(base), lit, np.array(0.5 * max(0, (h - 0.15) / 0.23))), dark, np.array(0.55 * (h < 0.13))) for _, h in outline]
    k = len(outline)
    rows = [[V(x, h, d) for d, h in outline] for x in (-0.2, -0.066, 0.066, 0.2)]
    tones = np.array([[tint(c, 1 + 0.05 * sin(3 * i + 9 * x)) for i, c in enumerate(shade)] for x in (0, 1, 2, 3)])
    grid(m, [r[::-1] for r in rows], tones[:, ::-1], wrap=True)
    for s in BOTH:
        side = Mesh(paint=m.paint)
        centre = V(s * 0.2, 0.22, -0.05)
        for i in range(k):
            j = (i + 1) % k
            if np.linalg.norm(np.cross(rows[0][i] - rows[0][j], centre - rows[0][j]) * V(1, 0, 0)) > 1e-8:
                side.face([V(s * 0.2, *rows[0][i][1:]), V(s * 0.2, *rows[0][j][1:]), centre], [shade[i], shade[j], tint(base, 0.92)], X * s)
        m.put(side)
        # Volute: a disc with a gilt spiral wound in to its boss.
        o = V(s * 0.2, c0[1], c0[2])
        m.lathe(o, [(r0 + 0.0005, 0.0, dark), (r0 + 0.0005, 0.03, lit), (r0 - 0.01, 0.036, lit), (0.0, 0.034, "7a4330")], 24, base, axis=X * s, caps=False)
        t = np.linspace(0, 1, 22)
        a, r = 1.9 - t * 9.6, 0.107 * (1 - t) ** 0.85 + 0.028
        m.pipe([o + V(s * 0.034, rr * sin(aa), rr * cos(aa)) for aa, rr in zip(a, r)], np.interp(t, [0, 0.1, 1], [0.003, 0.0095, 0.006]), [GILT[1] if sin(aa) > 0 else GILT[0] for aa in a], 4, ref=X)
        m.lathe(o + V(s * 0.032, 0, 0), [(0.036, 0, GILT[2]), (0.034, 0.008, GILT[0]), (0.02, 0.0165, GILT[1]), (0, 0.0195, GILT[1])], 12, GILT[0], axis=X * s, caps=False)
        for x0, x1, rr in ((0.0, 0.196, 0.0275), (0.196, 0.226, 0.034)):
            m.lathe(V(s * x0, 0.318, 0.19), [(rr, 0, GILT[0]), (rr, x1 - x0 - 0.006, GILT[0]), (rr * 0.8, x1 - x0, GILT[1]), (0, x1 - x0 + 0.001, GILT[0])], 9, GILT[0], axis=X * s, caps=False)
    a = np.radians(np.linspace(-26, 28, 6))
    rows = [[V(x, c0[1] + (r0 + 0.007) * sin(t), c0[2] + (r0 + 0.007) * cos(t)) for x in (-0.158, 0.0, 0.158)] for t in a]
    grid(m, rows, V(255, 255, 255), m.paint.at("name", np.array([-1.0, 0, 1.0]), np.linspace(1, 0, 6)[:, None]))
    edge = [V(x, c0[1] + (r0 + 0.006) * sin(t), c0[2] + (r0 + 0.006) * cos(t)) for x, t in [(-0.161, a[0]), (0.161, a[0]), *[(0.161, t) for t in a[1:]], *[(-0.161, t) for t in a[::-1][:-1]]]]
    m.pipe(edge, 0.0055, GILT[0], 4, ref=V(0.2, 0.3, 1), closed=True)
    tier(timber, 0.636, 0.784, 0.021, 0.108, 0.065, OAK, 0.012, z=0.006)
    tier(m, 0.684, 0.832, 0.0, 0.044, 0.081, TEALS[0], 0.009, z=0.006, edge=TEALS[1])
    # The stem leans back from the plinth. Iron stays hold the carving to it.
    lean = rot(6.94, X)
    foot = V(0, 0.084, -0.355)

    def stem(x, h, d):
        return foot + lean @ V(x, h, d)

    plank(timber, stem(-0.081, 0.783, 0.041), (0.156, 1.566, 0.08), "6d4433", R=lean, bevel=0.012)
    plank(timber, stem(0.081, 0.776, 0.041), (0.156, 1.552, 0.08), "7a4d39", R=lean, bevel=0.012)
    for h in (0.42, 1.17):
        plank(timber, stem(0, h, 0.084), (0.33, 0.058, 0.014), "453f49", R=lean, bevel=0.004)
        for x in (-0.125, 0.125):
            nail(timber, stem(x, h, 0.09), lean @ Z, 0.0165, "77707c")
        y = stem(0, h, 0)[1]
        for x in (-0.055, 0.055):
            a, b = stem(x, h, 0.084), gown_at(pi - x * 4, y + 0.01, -0.012)
            m.pipe([a, (a + b) / 2, b], 0.0125, ["3a353e", "5d5663", "3a353e"], 6, ref=X)


def tier(m, w, d, y0, y1, corner, tone, bevel, *, z=0.0, edge=None):
    """A low plinth with cut corners and a softened top edge."""
    from boards import fibres

    def ring(y, inset):
        a, b, c = w / 2 - inset, d / 2 - inset, corner - inset * 0.4
        return [V(x, y, z + q) for x, q in ((-a + c, b), (a - c, b), (a, b - c), (a, -b + c), (a - c, -b), (-a + c, -b), (-a, -b + c), (-a, b - c))]

    low, high, top = ring(y0, 0), ring(y1 - bevel, 0), ring(y1, bevel)
    grain = edge is None
    for i in range(8):
        j = (i + 1) % 8
        for quad, t in (((low[i], low[j], high[j], high[i]), 1.0), ((high[i], high[j], top[j], top[i]), 1.22)):
            p = np.array(quad)
            n = unit(np.cross(p[1] - p[0], p[3] - p[0]))
            m.face(p, tint(tone, t) if grain or t == 1 else edge, uv=fibres(p, n, p[1] - p[0], 260, i) if grain else None)
    p = np.array(top)
    m.face(p, tint(tone, 1.1), Y, uv=fibres(p, Y, Z, 260, 3) if grain else None)


MODELS = {
    "wk-gannet-figurehead": {None: figurehead},
    "wk-practice-stand": {"armour": practice_stand, "target": partial(practice_stand, True)},
    "wk-armour-stand": {None: armour_stand},
    "wk-scarecrow": {"straw": scarecrow, "blue": partial(scarecrow, True)},
    "wk-garrison-horse": {None: horse},
    "tw-carved-toy-duck": {None: carved_duck},
    "tw-rocking-duck": {None: rocking_duck},
    "tw-river-fish": {None: river_fish},
    "coast-swallow": {k: partial(swallow, k) for k in ("soar", "down", "flight")},
    "lb-mallard-chick": {"near": duckling, "distant": partial(duckling, True)},
    "wk-village-geese": {"near": geese, "distant": partial(geese, True)},
    "wk-chicken": {k: partial(fowl, k) for k in HENS},
}

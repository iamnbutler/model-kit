"""Rounded forms for animals, cloth and glass. All lengths in metres.

blob() blends balls and limbs into one closed skin with true surface normals.
soften() rounds the shading of any mesh wherever two faces meet gently, and
keeps its deliberate edges. Faces with their own normals stay as they are.
"""

from random import Random

import numpy as np
from mesh import Mesh, V, blend, mix, rgb, tint, unit


def catmull(points, steps=4):
    """A smooth path through every point."""
    p = np.array([V(*q) for q in points])
    p = np.vstack((2 * p[0] - p[1], p, 2 * p[-1] - p[-2]))
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array([*out, p[-2]])


def soften(m, angle=42, start=0):
    """Average the normals of neighbouring faces that meet within the angle."""
    limit = np.cos(np.radians(angle))
    table = {}
    faces = m.faces[start:]
    for i, (p, *_, n, _g) in enumerate(faces):
        area = np.linalg.norm(sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1)))
        for q in p:
            table.setdefault(tuple(np.round(q, 5)), []).append((n, area))
    for i, (p, c, uv, norm, n, group) in enumerate(faces):
        if norm is not None:
            continue
        rows = []
        for q in p:
            near = [w * a for w, a in table[tuple(np.round(q, 5))] if w @ n > limit]
            rows.append(unit(sum(near)) if near and np.linalg.norm(sum(near)) > 1e-9 else n)
        faces[i] = (p, c, uv, np.array(rows), n, None)
    m.faces[start:] = faces
    return m


def ball(at, radii, turn=None):
    return "ball", V(*at), np.broadcast_to(radii, 3).astype(float), np.eye(3) if turn is None else turn


def bone(a, b, ra, rb=None):
    return "bone", V(*a), V(*b), (ra, ra if rb is None else rb)


def distance(parts, soft):
    """Signed distance to the blend. The radius of each fillet follows soft."""

    def field(p):
        total = np.zeros(len(p))
        for kind, a, b, c in parts:
            if kind == "ball":
                q = (p - a) @ c
                k0 = np.linalg.norm(q / b, axis=1)
                k1 = np.linalg.norm(q / (b * b), axis=1)
                d = np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -b.min())
            else:
                v = b - a
                t = np.clip((p - a) @ v / (v @ v), 0, 1)
                d = np.linalg.norm(p - a - t[:, None] * v, axis=1) - (c[0] + (c[1] - c[0]) * t)
            total += np.exp(np.clip(-d / soft, -60, 60))
        return -soft * np.log(np.maximum(total, 1e-26))

    return field


def gradient(field, p, h=1e-4):
    g = np.column_stack([field(p + h * e) - field(p - h * e) for e in np.eye(3)])
    return g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]


def blob(m, parts, cell, colour, soft=0.012):
    """Wrap the parts in one skin. colour(points, normals) paints each vertex."""
    field = distance(parts, soft)
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for kind, a, b, c in parts:
        ends, r = ([a], b.max()) if kind == "ball" else ([a, b], max(c))
        for e in ends:
            lo, hi = np.minimum(lo, e - r), np.maximum(hi, e + r)
    lo, hi = lo - cell * 2.3, hi + cell * 2.3
    n = np.ceil((hi - lo) / cell).astype(int) + 1
    axes = [lo[i] + cell * np.arange(n[i]) for i in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1)
    d = field(grid.reshape(-1, 3)).reshape(n)
    count, total = np.zeros(n - 1), np.zeros((*(n - 1), 3))
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]

    def part(arr, o):
        return arr[tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))]

    for a in corners:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(1 if i == axis else a[i] for i in range(3))
            da, db = part(d, a), part(d, b)
            cross = (da < 0) != (db < 0)
            t = np.where(cross, da / np.where(cross, da - db, 1), 0)[..., None]
            total += np.where(cross[..., None], part(grid, a) * (1 - t) + part(grid, b) * t, 0)
            count += cross
    active = count > 0
    index = np.full(n - 1, -1)
    index[active] = np.arange(active.sum())
    p = total[active] / count[active][:, None]
    quads = []
    for axis in range(3):
        u, v = [i for i in range(3) if i != axis]
        s = d < 0
        a = np.take(s, range(n[axis] - 1), axis)
        b = np.take(s, range(1, n[axis]), axis)
        for at in np.argwhere(a != b):
            if not (0 < at[u] < n[u] - 1 and 0 < at[v] < n[v] - 1):
                continue
            ids = []
            for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                c = at.copy()
                c[u] += du
                c[v] += dv
                ids.append(index[tuple(c)])
            quads.append(ids)
    quads = np.array(quads)
    # Even out the net before seating it on the true surface.
    for _ in range(2):
        near, hits = np.zeros_like(p), np.zeros(len(p))
        for k in range(4):
            for e in (1, 3):
                np.add.at(near, quads[:, k], p[quads[:, (k + e) % 4]])
                np.add.at(hits, quads[:, k], 1)
        p = 0.5 * p + 0.5 * near / hits[:, None]
        for _ in range(2):
            p = p - field(p)[:, None] * gradient(field, p)
    normal = gradient(field, p)
    c = np.clip(colour(p, normal), 0, 255)
    for q in quads:
        a, b, e, f = q
        if np.linalg.norm(p[a] - p[e]) > np.linalg.norm(p[b] - p[f]):
            q = (b, e, f, a)
        for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            tri = list(tri)
            if np.linalg.norm(np.cross(p[tri[1]] - p[tri[0]], p[tri[2]] - p[tri[0]])) > 1e-9:
                m.face(p[tri], c[tri], normal[tri].sum(0), norm=normal[tri])
    return field, p, normal


def shaded(base, lit, dark, *, patches=()):
    """Coat colour. Pale along the back, deep underneath, with soft-edged patches."""

    def paint(p, n):
        up = np.clip(n[:, 1:2] * 0.5 + 0.5, 0, 1)
        c = rgb(dark) * (1 - up) + rgb(base) * up
        c = c + (rgb(lit) - c) * np.clip(n[:, 1:2] * 1.5 - 0.62, 0, 1)
        for at, size, tone in patches:
            f = np.linalg.norm((p - V(*at)) / np.broadcast_to(size, 3), axis=1)[:, None]
            f = np.clip((1.12 - f) / 0.24, 0, 1)
            c = c + (rgb(tone) - c) * f * f * (3 - 2 * f)
        return c

    return paint


def strokes(m, skin, count, flow, tone, size=(0.03, 0.0042), seed=1, where=None, lift=0.0011):
    """Short painted hairs lying on a blob, along flow(point)."""
    field, p, normal = skin
    rng = Random(seed)
    order = list(range(len(p)))
    rng.shuffle(order)
    done = 0
    for i in order:
        if done >= count:
            break
        at, n = p[i], normal[i]
        if where and not where(at, n):
            continue
        d = flow(at)
        d = d - n * (n @ d)
        if np.linalg.norm(d) < 0.2:
            continue
        d = unit(d)
        length = size[0] * rng.uniform(0.7, 1.25)
        side = np.cross(n, d) * size[1] * rng.uniform(0.75, 1.2)
        bend = np.cross(n, d) * length * rng.uniform(-0.12, 0.12)
        pts = np.array([at, at + d * length * 0.36 + bend + side, at + d * length, at + d * length * 0.36 + bend - side])
        for _ in range(2):
            pts = pts - field(pts)[:, None] * gradient(field, pts)
        g = gradient(field, pts)
        m.face(pts + g * lift, tint(tone, rng.uniform(0.94, 1.08)), n, norm=g)
        done += 1


def seat(field, x, y, front=1.0, lift=0.0):
    """The point on a blob seen at (x, y) from +Z."""
    a, b = 0.0, front
    for _ in range(28):
        z = (a + b) / 2
        if field(np.array([[x, y, z]]))[0] < 0:
            a = z
        else:
            b = z
    return V(x, y, b + lift)


def tube(m, points, radii, colours, n=9, steps=3, squash=1.0):
    """A rounded limb through the points. Colours and radii ease between them."""
    path = catmull(points, steps)
    t = np.linspace(0, 1, len(path))
    r = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    c = np.array([rgb(x) for x in colours])
    c = np.column_stack([np.interp(t, np.linspace(0, 1, len(c)), c[:, i]) for i in range(3)])
    # Close each end with a small dome.
    d0, d1 = unit(path[0] - path[1]), unit(path[-1] - path[-2])
    path = np.vstack((path[0] + d0 * r[0] * 0.8, path[0] + d0 * r[0] * 0.45, path, path[-1] + d1 * r[-1] * 0.45, path[-1] + d1 * r[-1] * 0.8))
    r = np.r_[r[0] * 0.35, r[0] * 0.8, r, r[-1] * 0.8, r[-1] * 0.35]
    c = np.vstack((c[:1], c[:1], c, c[-1:], c[-1:]))
    m.pipe(path, r, list(c), n, smooth=True)
    return path


def sheet(m, rows, colours, *, side=None, both=False, thick=0.0):
    """Skin a grid of points with smooth shading. colours is one row of tones per row, or one tone."""
    rows = np.array(rows, float)
    a, b = rows.shape[:2]
    du = np.gradient(rows, axis=1)
    dv = np.gradient(rows, axis=0)
    n = np.cross(du, dv)
    size = np.linalg.norm(n, axis=2)
    n /= np.maximum(size, 1e-15)[..., None]
    # Every column of a fan meets at one point. Borrow the next row there.
    for i in np.flatnonzero((size < 1e-9).any(axis=1)):
        n[i] = n[i + 1] if i == 0 else n[i - 1]
    if side is not None and (n.reshape(-1, 3) @ np.asarray(side)).sum() < 0:
        n = -n
    def single(c):
        return isinstance(c, str) or np.ndim(c) == 1 and not isinstance(c[0], str)

    tones = np.empty((a, b, 3))
    for i in range(a):
        row = colours if single(colours) else colours[i]
        for j in range(b):
            tones[i, j] = rgb(row if single(row) else row[j])
    for i in range(a - 1):
        for j in range(b - 1):
            ids = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for tri in (ids[:3], [ids[0], ids[2], ids[3]]):
                p = [rows[q] for q in tri]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 1e-10:
                    continue
                w = np.array([n[q] for q in tri])
                m.face(p, [tones[q] for q in tri], w.sum(0), norm=w)
                if both:
                    m.face([x - v * thick for x, v in zip(p, w)], [tint(tones[q], 0.72) for q in tri], -w.sum(0), norm=-w)
    return m


__all__ = ["Mesh", "ball", "blend", "blob", "bone", "catmull", "mix", "seat", "shaded", "sheet", "soften", "strokes", "tube"]

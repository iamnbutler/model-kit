"""Turned and joined woodwork, a brick stack, and household cloth.

Everything stands on Y = 0 with its front towards +Z. Lengths are in metres.
"""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from boards import PLAIN, TownSheet
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, unit
from town_finish import exterior
from turned import Soft, Turned, catmull, curve, lay, mottle, pairwise, ramp, ribbon, smooth, soften

UMBER, PEG, END, INK, IRON = "754131", "dda768", "e6b276", "38241f", ("4b4c58", "7d7f8c", "2f2f39")
BRASS = ("f6c65f", "dd9a3e", "96602a")


# Timber


def loft(m, rows, tones, uv=None, way=None, paint=False):
    """Join rows of points, with texture coordinates.

    Seen from outside, points run left to right and rows run up, over and down.
    An open sheet may give the way it faces instead. Paint lies on another surface and casts no contact shade.
    """
    rows = np.asarray(rows, float)
    tones = np.broadcast_to(rgb(tones) if isinstance(tones, str) else np.asarray(tones, float), rows.shape)
    uv = np.broadcast_to(PLAIN if uv is None else np.asarray(uv, float), (*rows.shape[:2], 2))
    if way is not None and np.cross(rows[1:, 1:] - rows[:-1, :-1], rows[1:, :-1] - rows[:-1, 1:]).sum((0, 1)) @ np.asarray(way) < 0:
        rows, tones, uv = rows[:, ::-1], tones[:, ::-1], uv[:, ::-1]
    if paint:
        w = np.cross(np.gradient(rows, axis=1), np.gradient(rows, axis=0))
        w /= np.maximum(np.linalg.norm(w, axis=2, keepdims=True), 1e-15)
    for i in range(rows.shape[0] - 1):
        for j in range(rows.shape[1] - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if np.linalg.norm(rows[q[0]] - rows[q[2]]) > np.linalg.norm(rows[q[1]] - rows[q[3]]) * 1.02:
                q = q[1:] + q[:1]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                p = [rows[k] for k in t]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 2.4e-11:
                    m.face(p, [tones[k] for k in t], uv=[uv[k] for k in t], norm=[w[k] for k in t] if paint else None)
    return m


def fan(m, ring, tone, way):
    """Close a flat outline from its centre. Points along a straight side are fine."""
    hub = np.mean(ring, axis=0)
    for a, b in pairwise([*ring, ring[0]]):
        m.face([hub, a, b], tone, way, uv=[PLAIN] * 3)


def fibre(length, width, seed, density=300):
    """Scale and offset that place a length and a width of timber on the grain sheet."""
    ku, kv = min(density, 244 / max(length, 1e-6)), min(density, 40 / max(width, 1e-6))
    a, b = (seed * 0.61803) % 1, (seed * 0.41421) % 1
    return lambda s, t: np.stack(np.broadcast_arrays(5 + a * (244 - length * ku) + np.asarray(s) * ku, 163.5 + b * (40 - width * kv) + np.asarray(t) * kv), axis=-1)


def board(m, a, b, wide, thick, tone, out=Z, *, bevel=0.005, sag=0.0, bow=0.0, lean=0.0, seg=1, near=0.0, ends=2, end=END, edge=1.16, seed=0, taper=(1, 1), grain=300):
    """A planed board from a to b. `out` is the way its broad face looks.

    ends: 2 chamfers the end grain, 1 leaves it square, 0 leaves it open where it is housed.
    near adds a ring of vertices that far from each end, so contact shading stays local.
    """
    a, b, rng = V(*a), V(*b), Random(seed * 7919 + 13)
    d = unit(b - a)
    out = unit(V(*out) - d * (V(*out) @ d))
    side = np.cross(d, out)
    length = np.linalg.norm(b - a)
    w, h, c = wide / 2, thick / 2, min(bevel, wide * 0.3, thick * 0.34)
    at = {c, length - c, *np.linspace(0, length, seg + 1)[1:-1]} if ends == 2 else {0.0, length, *np.linspace(0, length, seg + 1)[1:-1]}
    if near:
        at |= {near, length - near}
    at = sorted(at)
    skew = [rng.uniform(-0.012, 0.012) * wide for _ in range(2)]

    def ring(s, inset=0.0):
        t = s / length
        k = taper[0] + (taper[1] - taper[0]) * t
        x, y, e = w * k - inset, h * (k if taper != (1, 1) else 1) - inset, c * (1 if not inset else 0.5)
        lift = 4 * t * (1 - t)
        turn = lean * (t - 0.5)
        u, v = side * cos(turn) + out * sin(turn), out * cos(turn) - side * sin(turn)
        p = a + d * s - Y * sag * lift + out * bow * lift
        # The saw never leaves an end quite square.
        slip = skew[0] * max(0, 1 - 6 * t) + skew[1] * max(0, 6 * t - 5)
        return np.array([p + u * q + v * r + d * slip * q / w for q, r in ((-x + e, y), (x - e, y), (x, y - e), (x, -y + e), (x - e, -y), (-x + e, -y), (-x, -y + e), (-x, y - e))])

    rows = [ring(s) for s in at]
    tone = rgb(tone)
    along, back = fibre(length, wide, seed + 0.3, grain), fibre(length, thick, seed + 2.7, grain)
    mean = a + (b - a) / 2
    for i, (lo, hi) in enumerate(pairwise(rows)):
        for j in range(8):
            k = (j + 1) % 8
            flat = j % 2 == 0
            c0 = tint(tone, 1.0 if j == 0 else 0.97 if flat else edge)
            across = (0, 1) if flat else (0.99, 1) if j in (1, 3) else (0, 0.01)
            span = wide if j in (0, 4, 1, 7) else thick
            f = along if span == wide else back
            uv = [f(at[i], across[0] * span), f(at[i], across[1] * span), f(at[i + 1], across[1] * span), f(at[i + 1], across[0] * span)]
            m.face([lo[j], lo[k], hi[k], hi[j]], c0, (lo[j] + lo[k] + hi[k] + hi[j]) / 4 - (mean + d * ((at[i] + at[i + 1]) / 2 - length / 2)), uv=uv)
    if ends:
        for s, r, way in ((0, rows[0], -d), (length, rows[-1], d)):
            if ends == 2:
                cap = ring(s, c * 0.8)
                for j in range(8):
                    k = (j + 1) % 8
                    m.face([r[j], r[k], cap[k], cap[j]], tint(tone, edge), (r[j] + r[k]) / 2 - r.mean(0) + way * c, uv=[PLAIN] * 4)
                r = cap
            m.face(r, tint(end, 1.0), way, uv=[PLAIN] * 8)
    return m


def turn(m, profile, n, tone, *, at=(0, 0, 0), R=None, shape=None, seed=0, wear=0.2, pits=0.4, grain=300, lo=0.0, hi=1.0, spin=0.0, coat=None):
    """A lathe-turned part with the grain along it. Crests are worn pale and coves stay dark. coat glazes over the wood."""
    form = Turned(profile, shape)
    t = np.diff(form.p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    bend = np.r_[0, np.degrees(np.arcsin(np.clip(t[:-1, 0] * t[1:, 1] - t[:-1, 1] * t[1:, 0], -1, 1))), 0]
    span = np.ptp(form.p[:, 1])
    part = Mesh()

    def colour(a, s, p, q):
        k = np.interp(s, form.s, bend)
        c = rgb(tone) * (1 + 0.055 * mottle(p, 9, seed) + 0.03 * np.sin(3 * a + seed))[..., None]
        c = lay(c, tint(tone, 1.55), wear * np.clip(k / 40, 0, 1))
        c = lay(c, tint(tone, 0.5), pits * np.clip(-k / 40, 0, 1))
        return coat(c, a, s, p, q) if coat else c

    form.draw(part, n, colour, lo, hi, spin)
    y0, wide = form.p[:, 1].min(), pi * form.p[:, 0].max()
    f = fibre(span, wide, seed + 0.17, grain)
    for p, c, uv, _, q, _ in part.faces:
        if abs(q[1]) > 0.93:
            uv[:] = PLAIN
            continue
        a = np.arctan2(p[:, 0], p[:, 2])
        r = np.hypot(p[:, 0], p[:, 2])
        a = np.where(r > 1e-6, a, a[r.argmax()])
        if np.ptp(a) > pi:
            a = np.where(a < 0, a + tau, a)
        # Run the sheet out and back, so the grain closes without a seam.
        uv[:] = f(p[:, 1] - y0, np.abs((a / pi) % 2 - 1) * wide)
    m.put(part, V(*at), R)
    return form


def deck(m, r, y0, y1, cuts, tone, *, rim=0.012, seed=0, n=40, gap=0.0035, dish=0.0, worn=None, spread=0.07, under=True, rows=(0.62, 0.22, -0.22, -0.62), at=(0, 0, 0), R=None):
    """A round panel of edge-jointed boards running along Z, with a rounded rim. cuts are the joints between boards."""
    part, rng, q = Mesh(), Random(seed + 5), rim
    edge = [(q * 0.9, y0), (q * 0.22, y0 + q * 0.24), (0.0, y0 + q), (0.0, y1 - q), (q * 0.24, y1 - q * 0.26), (q, y1)]
    if y1 - y0 < 2.4 * q:
        edge = [(q * 0.6, y0), (0.0, (y0 + y1) / 2), (q * 0.4, y1 - q * 0.2), (q, y1)]
    core = tint(tone, 0.34)
    # A dark core shows in the joints. It dips with the boards above it.
    bed = [((r - q) * k, y1 - 0.0055 - dish * (1 - k * k)) for k in ((0.75, 0.5, 0.25, 0.0) if dish else (0.0,))]
    part.lathe(V(0, 0, 0), [(r - e - 0.0026, min(max(y, y0 + 0.003), y1 - 0.0055)) for e, y in edge] + bed, n, core, caps=False)
    inner = len(part.faces)
    if under:
        part.lathe(V(0, 0, 0), [(0.0, y0 + 0.0005), (r - q * 0.88, y0 + 0.0005)], n, tint(tone, 0.8), caps=False)
    lanes = [(1, e) for e in edge] + [(u, (q, y1)) for u in rows] + [(-1, e) for e in edge[::-1]]
    for i, (x0, x1) in enumerate(pairwise((-r, *cuts, r))):
        x0, x1 = x0 + gap / 2 * (i > 0), x1 - gap / 2 * (i < len(cuts))
        own = tint(tone, 1 + rng.uniform(-spread, spread))
        f0, f1 = np.arccos(np.clip([x0 / r, x1 / r], -1, 1))
        # Columns between the joints follow the rim. Joints and their worn arrises stay straight.
        phi = np.linspace(f0, f1, max(2, round((f0 - f1) / (tau / n))) + 1)[1:-1]
        # A thin joint takes one flat tone. A steep blend across it would sparkle from afar.
        left = [(None, pi, 0, 0)] if i == 0 else [(x0, 0, 1, 1), (x0 + 0.004, 0, 0, 1), (x0 + 0.004, 0, 0, 0)]
        right = [(None, 0.0, 0, 0)] if i == len(cuts) else [(x1 - 0.004, 0, 0, 0), (x1 - 0.004, 0, 0, 1), (x1, 0, 1, 1)]
        cols = [*left, *((None, f, 0, 0) for f in phi), *right]
        drop, joint = np.array([c[2] for c in cols]), np.array([c[3] for c in cols])
        grid, tones, uvs = [], [], []
        f = fibre(2 * r, x1 - x0, seed * 3 + i + 0.4)
        for u, (inset, y) in lanes:
            rr = r - inset
            ang = np.array([np.arccos(np.clip(x / rr, -1, 1)) if x is not None else a for x, a, *_ in cols])
            x, z = rr * np.cos(ang), rr * np.sin(ang) * u
            y = np.full(len(cols), y)
            if y[0] > y1 - 1e-6:
                y = y - dish * np.clip(1 - (x * x + z * z) / (r - q) ** 2, 0, 1) - 0.0032 * drop
            p = np.stack([x, y, z], axis=-1)
            c = own * (1 + 0.05 * mottle(p, 7, seed + i))[..., None]
            if 0 < inset < q and y[0] > (y0 + y1) / 2:
                c = lay(c, tint(tone, 1.6), 0.24)
            if y[0] < (y0 + y1) / 2:
                c = c * 0.86
            grid.append(p)
            tones.append(lay(worn(c, p) if worn else c, core, 0.5 * joint))
            uvs.append(f(z + r, x - x0))
        loft(part, grid, np.array(tones), np.array(uvs))
    start = len(m.faces)
    m.put(part, V(*at), R)
    hold(m, start, inner)
    return m


def stud(m, at, axis, r=0.006, tone=IRON[0], n=7, tall=0.5):
    """A domed nail, with the bruise it left in the wood."""
    axis, part = unit(axis), Mesh()
    part.lathe(V(0, 0, 0), [(r, 0.0), (r * 0.8, r * tall * 0.75), (0.0, r * tall)], n, tone, axis=axis, caps=False)
    for _, c, uv, _, q, _ in part.faces:
        c[:] = tint(tone, 1.0 + 0.45 * max(0, q @ unit(axis + Y * 0.8)))
        uv[:] = PLAIN
    m.put(part, V(*at))


def peg(m, at, axis, r=0.011, tone=PEG, n=9, proud=0.0025):
    """A round oak peg in its hole."""
    axis, at = unit(axis), V(*at)
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r * 1.22, 0.0004), (r, 0.0006)], n, INK, axis=axis, caps=False)
    part.lathe(V(0, 0, 0), [(r, 0.0), (r * 0.96, proud * 0.8), (r * 0.72, proud)], n, tint(tone, 0.92), axis=axis, caps=(False, True))
    for f in part.faces:
        f[2][:] = PLAIN
        if len(f[0]) > 4:
            f[1][:] = tint(tone, 1.1)
    m.put(part, at)


def knot(m, at, out, along, size, tone):
    """A pin knot painted in the grain."""
    out, at = unit(out), V(*at)
    u = unit(V(*along) - out * (V(*along) @ out))
    v = np.cross(out, u)
    for k, c, lift in ((1.0, 0.8, 0.0007), (0.66, 0.98, 0.0011), (0.4, 0.55, 0.0015)):
        ring = [at + out * lift + u * cos(q) * size * k * 1.7 + v * sin(q) * size * k for q in np.arange(9) * tau / 9 + k]
        m.face(ring, tint(tone, c), out, uv=[PLAIN] * 9, norm=out)


def shake(m, at, out, along, length, width, tone):
    """A drying crack that runs in from the end of a board."""
    out, at = unit(out), V(*at)
    u = unit(V(*along) - out * (V(*along) @ out))
    v = np.cross(out, u) * width / 2
    p = [at - v, at + v, at + u * length * 0.55 + v * 0.9, at + u * length + v * 0.4, at + u * length * 0.5 - v * 0.1]
    m.face([q + out * 0.0008 for q in p], tint(tone, 0.42), out, uv=[PLAIN] * 5, norm=out)


def rings(m, at, out, side, w, h, seed=0, tone=END, count=3):
    """Growth rings across the sawn end of a board. The heart of the tree lies below it."""
    rng, out, side = Random(seed * 31 + 7), unit(V(*out)), unit(V(*side))
    up, at = np.cross(out, side), V(*at) + unit(V(*out)) * 0.0006
    cx, cy = rng.uniform(-0.3, 0.3) * w, -h * rng.uniform(0.7, 1.1)
    for i in range(count):
        r = h * (0.62 + 0.42 * i + rng.uniform(-0.05, 0.05)) - cy - h * 0.5
        x = np.linspace(-w * 0.46, w * 0.46, 7)
        y = cy + np.sqrt(np.maximum(r * r - (x - cx) ** 2, 0))
        t = 0.0012 + 0.00022 * i
        for k in range(6):
            if min(y[k], y[k + 1]) - t > -h * 0.46 and max(y[k], y[k + 1]) + t < h * 0.46:
                m.face([at + side * u + up * v for u, v in ((x[k], y[k] - t), (x[k + 1], y[k + 1] - t), (x[k + 1], y[k + 1] + t), (x[k], y[k] + t))], tint(tone, 0.8), out, uv=[PLAIN] * 4, norm=out)


def settle(m, top, *, low=0.84, high=1.05, scale=5.0, amount=0.05, seed=0, start=0, base=0.0):
    """Colour the whole piece: deeper at the foot, paler above, with soft patches."""
    for p, c, *_ in m.faces[start:]:
        h = np.clip((p[:, 1] - base) / (top - base), 0, 1)
        c[:] = np.clip(c * (low + (high - low) * h**0.7 + amount * mottle(p, scale, seed))[:, None], 0, 255)
    return m


def hold(m, start, count=None):
    """Keep a dark core that is only seen through the joints. The cull below can't tell that it shows."""
    m.held = [*getattr(m, "held", []), *m.faces[start : None if count is None else start + count]]


def finish(m, top, *, cull=True, **kw):
    """Drop faces buried between boards, then colour the whole piece."""
    for f in m.faces:
        # Whatever has no grain reads the white of the sheet.
        if (f[2] == 6).all():
            f[2][:] = PLAIN
    if cull:
        exterior(m)
        left = {id(f) for f in m.faces}
        m.faces += [f for f in getattr(m, "held", []) if id(f) not in left]
    return settle(m, top, **kw)


# Turned pieces


def barrel():
    """Eighteen bulged staves, two riveted hoops, a head let in below the chime and a bung."""
    m = Soft(soft=52, ao=0.05, rough=0.66, paint=TownSheet())
    staves, rng, g = 18, Random(4), 0.01
    level = np.array([0.0, 0.014, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.784, 0.8])

    def bulge(y):
        return 0.29 + 0.004 * np.asarray(y) + 0.0425 * (1 - ((np.asarray(y) - 0.4) / 0.4) ** 2)

    edges = np.cumsum([rng.uniform(0.9, 1.12) for _ in range(staves)])
    edges = np.r_[0, edges] / edges[-1] * tau + 0.1
    wood = ("9c6238", "8a5230", "a86d40", "935a34", "7f4a2c", "9f683c")
    for i, (a0, a1) in enumerate(pairwise(edges)):
        tone, lip = rgb(wood[(i * 5 + i // 4) % 6]), rng.uniform(-0.0015, 0.0025)
        mid = (a0 + a1) / 2
        # Outside, from left to right: joint, arris, face, arris, joint. A joint takes one flat dark tone.
        cols = [(a0, -0.007), (a0 + g, 0.0), (a0 + g, 0.0), (mid, 0.0022), (a1 - g, 0.0), (a1 - g, 0.0), (a1, -0.007)]
        rows, tones = [], []
        for k, y in enumerate(level):
            end = k in (0, len(level) - 1)
            r = bulge(y) - 0.0075 * end
            top = [0.0 if o < -0.006 else lip for _, o in cols] if k == len(level) - 1 else [0.0] * 7
            rows.append([V((r + o) * sin(a), y + t, (r + o) * cos(a)) for (a, o), t in zip(cols, top)])
            tones.append([tone * (0.8 + 0.24 * (y / 0.8) ** 0.8 + 0.16 * end) * q for q in (0.45, 0.45, 1.07, 1.0, 1.04, 0.45, 0.45)])
        f = fibre(0.8, 0.12, i * 1.7 + 0.2)
        loft(m, rows, np.array(tones), [[f(y, (a - a0) * 0.32) for a, _ in cols] for y in level])
        # Over the chime and down to the head.
        # Joints dip to one shared line, so no light shows between the staves.
        cols = [(a0, 1), (a0 + g, 0), (a0 + g, 0), (mid, -0.3143), (a1 - g, 0), (a1 - g, 0), (a1, 1)]
        pale = lay(tone, END, 0.55)
        turn_in = [(bulge(0.8) - 0.0075, 0.8 + lip, 0.8, 1.0, pale), (0.268, 0.8 + lip, 0.795, 1.0, pale), (0.2635, 0.794 + lip, 0.79, 0.86, tone), (0.26, 0.748, 0.748, 0.45, tone)]
        loft(m, [[V((r - 0.007 * j * (k == 0)) * sin(a), h if j == 1 else y, (r - 0.007 * j * (k == 0)) * cos(a)) for a, j in cols] for k, (r, y, h, *_) in enumerate(turn_in)], np.array([[c * s * q for q in (0.5, 0.5, 1.06, 1.0, 1.02, 0.5, 0.5)] for *_, s, c in turn_in]))
    deck(m, 0.268, 0.74, 0.765, (-0.16, -0.052, 0.058, 0.155), "a06a3f", rim=0.003, seed=3, n=32, under=False)
    m.lathe(V(0, 0, 0), [(0.0, 0.001), (0.284, 0.001)], 18, "5a3524", caps=False)
    for y0, y1, lap, seed in ((0.174, 0.226, 0.95, 1), (0.574, 0.626, -0.35, 2)):
        hoop(m, bulge, y0, y1, lap, seed)
    # The bung, driven into the widest stave.
    a = 0.5
    out = V(sin(a), 0, cos(a))
    at = out * (bulge(0.42) + 0.001) + Y * 0.42
    part = Mesh()
    part.lathe(V(0, 0, 0), [(0.034, -0.004), (0.033, 0.0035), (0.0285, 0.005), (0.0275, 0.002)], 14, "6b3f26", axis=Z, caps=False)
    part.lathe(V(0, 0, 0), [(0.0275, 0.0), (0.0265, 0.011), (0.022, 0.0145), (0.0, 0.0155)], 14, "d3a064", axis=Z, caps=False)
    m.put(part, at, rot(np.degrees(a)))
    return finish(m, 0.8, seed=2)


def hoop(m, bulge, y0, y1, lap, seed):
    """An iron band, closed by a riveted lap."""
    base, lit, dark = IRON

    def iron(a, s, p, q):
        c = ramp(q[..., 1], [(-1, dark), (0, base), (0.6, lit), (1, lit)])
        c = lay(c, lit, 0.5 * smooth(0.25, 1, np.cos(a - 0.1)) * smooth(-0.2, 0.4, q[..., 1]))
        return lay(c, "6b4334", 0.35 * smooth(0.1, 0.6, mottle(p, 11, seed)))

    w = y1 - y0
    edge = [(-0.002, y0), (0.005, y0 + 0.002), (0.0062, y0 + w * 0.3), (0.0062, y1 - w * 0.3), (0.0052, y1 - 0.002), (-0.002, y1)]
    part = Mesh()
    Turned([(bulge(y) + o, y) for o, y in edge]).draw(part, 36, iron)
    a = np.linspace(lap - 0.13, lap + 0.13, 4)
    rows = [[V((bulge(y) + o) * sin(q), y, (bulge(y) + o) * cos(q)) for q in a] for o, y in ((0.004, y0 - 0.001), (0.0085, y0 + 0.002), (0.0092, (y0 + y1) / 2), (0.0085, y1 - 0.002), (0.004, y1 + 0.001))]
    loft(part, rows, np.array([[tint(base, k)] * 4 for k in (0.7, 1.0, 1.1, 1.25, 1.3)]))
    for k in (0, -1):
        # The lap's cut ends.
        e = [r[k] for r in rows]
        w0 = [V((bulge(p[1]) + 0.004) * sin(a[k]), p[1], (bulge(p[1]) + 0.004) * cos(a[k])) for p in e[1:-1]]
        part.face([*e, *w0[::-1]], tint(base, 0.8), V(cos(a[k]), 0, -sin(a[k])) * (-1 if k == 0 else 1))
    m.put(part)
    y = (y0 + y1) / 2
    for q, o in [(lap - 0.07, 0.0088), (lap + 0.07, 0.0088), *((lap + i * tau / 7, 0.006) for i in range(1, 7))]:
        stud(m, V(sin(q), 0, cos(q)) * (bulge(y) + o) + Y * y, V(sin(q), 0, cos(q)), 0.0095, tint(lit, 0.86), n=8, tall=0.5)


def stool():
    """A four-board seat, wedged on a turned pedestal."""
    m = Soft(soft=50, ao=0.06, rough=0.62, paint=TownSheet())
    turn(m, [
        (0.0, 0.0), (0.176, 0.0), (0.188, 0.008), (0.19, 0.022), (0.184, 0.036), (0.168, 0.042), (0.158, 0.048), (0.154, 0.058),
        (0.161, 0.066), (0.163, 0.076), (0.156, 0.086), (0.147, 0.09), (0.149, 0.12), (0.146, 0.17), (0.134, 0.235), (0.119, 0.29), (0.11, 0.325),
        (0.121, 0.332), (0.125, 0.343), (0.121, 0.354), (0.107, 0.36), (0.098, 0.374), (0.099, 0.4), (0.109, 0.43), (0.124, 0.452),
        (0.138, 0.46), (0.142, 0.472), (0.142, 0.492),
    ], 24, UMBER, seed=2, wear=0.32)
    pale = lambda c, p: lay(lay(c, "f0b877", 0.3 * smooth(0.12, 0.3, np.hypot(p[..., 0] - 0.05, p[..., 2] + 0.02)) * (p[..., 1] > 0.55)), "9a5c2c", 0.3 * smooth(0.12, 0.02, np.hypot(p[..., 0], p[..., 2])))
    deck(m, 0.33, 0.492, 0.57, (-0.172, 0.006, 0.18), "bd7a3e", rim=0.02, seed=6, n=36, dish=0.006, worn=pale)
    # The pedestal's square tenon comes up through the seat, tightened by a wedge.
    m.box((0, 0.5642, 0), (0.096, 0.0012, 0.096), INK, skip="y")
    board(m, (0, 0.53, 0), (0, 0.5685, 0), 0.09, 0.09, "b97a42", Z, bevel=0.004, end="e0ab6c", seed=4)
    rings(m, (0, 0.5686, 0), Y, X, 0.08, 0.08, 3, "e0ab6c", 4)
    m.face([V(x, 0.5697, z) for x, z in ((-0.0035, 0.0405), (0.0035, 0.0405), (0.0055, -0.0405), (-0.0055, -0.0405))], ["9a5f35", "9a5f35", "a86a3c", "a86a3c"], Y)
    knot(m, (-0.105, 0.5665, 0.13), Y, Z, 0.009, "a5662f")
    knot(m, (0.24, 0.5695, -0.1), Y, Z, 0.007, "a5662f")
    return finish(m, 0.57, seed=1)


def kick_wheel():
    """A planked flywheel with an iron tyre, a turned shaft and a grooved wheel head."""
    m = Soft(soft=50, ao=0.07, rough=0.66, paint=TownSheet())
    base, lit, dark = IRON
    # The shaft stands in an iron cup.
    m.lathe(V(0, 0, 0), [(0.0, 0.0), (0.112, 0.0), (0.116, 0.008), (0.112, 0.022), (0.092, 0.03), (0.086, 0.046), (0.086, 0.1)], 20, base, caps=False)
    turn(m, [
        (0.112, 0.176), (0.114, 0.2), (0.106, 0.212), (0.094, 0.218), (0.092, 0.228), (0.099, 0.238), (0.1, 0.25), (0.093, 0.262), (0.08, 0.268),
        (0.076, 0.285), (0.082, 0.34), (0.085, 0.4), (0.081, 0.47), (0.072, 0.54), (0.064, 0.6), (0.061, 0.632), (0.071, 0.64), (0.076, 0.652), (0.071, 0.664), (0.06, 0.672),
        (0.057, 0.69), (0.062, 0.72), (0.076, 0.75), (0.082, 0.765), (0.078, 0.778), (0.083, 0.786), (0.104, 0.802), (0.134, 0.826), (0.142, 0.84), (0.142, 0.856),
    ], 20, "7d4632", seed=3, wear=0.34)

    def kicked(c, p):
        # Years of boots have worn a pale track near the rim.
        k = np.hypot(p[..., 0], p[..., 2])
        return lay(c, "c98d5c", 0.42 * smooth(0.3, 0.4, k) * smooth(0.52, 0.47, k) * smooth(-0.5, 0.7, np.cos(np.arctan2(p[..., 0], p[..., 2]) - 0.5)) * (p[..., 1] > 0.17))

    deck(m, 0.532, 0.09, 0.18, (-0.352, -0.172, 0.01, 0.186, 0.36), "84492f", rim=0.016, seed=2, n=44, worn=kicked, rows=(0.76, 0.5, 0.2, -0.2, -0.5, -0.76))
    tyre = Mesh()
    tyre.lathe(V(0, 0, 0), [(0.528, 0.112), (0.5385, 0.1135), (0.54, 0.12), (0.54, 0.15), (0.5385, 0.1565), (0.528, 0.158)], 44, base, caps=False)
    for _, c, _, _, q, _ in tyre.faces:
        c[:] = ramp(q[1], [(-1, dark), (0, base), (1, lit)])
    m.put(tyre)
    for i in range(12):
        a = i * tau / 12 + 0.12
        stud(m, V(sin(a) * 0.5395, 0.135, cos(a) * 0.5395), V(sin(a), 0, cos(a)), 0.011, tint(lit, 0.86), n=8)
    # An iron flange bolts the flywheel to the shaft.
    m.lathe(V(0, 0, 0), [(0.188, 0.178), (0.188, 0.186), (0.184, 0.19), (0.11, 0.191)], 26, base, caps=False)
    for i in range(6):
        a = i * tau / 6 + 0.3
        bolt = Mesh()
        bolt.lathe(V(0, 0, 0), [(0.016, 0), (0.016, 0.009), (0.013, 0.012), (0.0, 0.0125)], 6, lit, caps=False)
        m.put(bolt, V(sin(a) * 0.15, 0.19, cos(a) * 0.15), rot(20 * i))
    grooves = [(0.35, 0.94), *[q for k in (0.302, 0.244, 0.186, 0.128) for q in ((k + 0.005, 0.94), (k, 0.9368), (k - 0.005, 0.94))], (0.06, 0.94), (0.0, 0.94)]

    def slip(c, a, s, p, q):
        # Dried slip, thrown out from the centre.
        k = np.hypot(p[..., 0], p[..., 2])
        k = k + (0.018 * np.sin(3 * a + 1) + 0.01 * np.sin(7 * a)) * smooth(0.05, 0.12, k)
        return lay(c, "c7a98c", 0.56 * smooth(0.31, 0.2, k) * (0.8 + 0.2 * np.sin(2 * a + 30 * k) * smooth(0.05, 0.12, k)) * (q[..., 1] > 0.3))

    turn(m, [(0.13, 0.85), (0.3, 0.852), (0.35, 0.858), (0.366, 0.868), (0.37, 0.882), (0.37, 0.914), (0.366, 0.93), (0.359, 0.9375), *grooves], 40, "84492f", seed=8, wear=0.4, pits=0.7, coat=slip)
    return finish(m, 0.94, low=0.86, seed=4)


def side_table():
    """Five pegged boards on an arched apron and four turned legs."""
    m = Soft(soft=48, ao=0.06, rough=0.62, paint=TownSheet())
    rng = Random(11)
    for i in range(5):
        x = (i - 2) * 0.1596
        tone = tint("c98548", (1.0, 0.93, 1.05, 0.97, 1.02)[i])
        k = rng.uniform(0.0, 0.004)
        board(m, (x, 0.75, -0.51 + k), (x, 0.75, 0.51 - rng.uniform(0, 0.004)), 0.156, 0.09, tone, Y, bevel=0.008, seg=5, near=0.05, seed=i + 1, end="dfa96c")
        for z in (-1, 1):
            rings(m, (x, 0.75, z * 0.5098), Z * z, X * z, 0.146, 0.08, 2 * i + z, "dfa96c")
        for z in (-0.405, 0.405):
            peg(m, (x + rng.uniform(-0.004, 0.004), 0.795, z), Y, 0.0135, "9a5b30", proud=0.0012)
    for at, d, size in (((0.165, 0.795, -0.12), Z, 0.012), ((-0.3, 0.795, 0.17), Z, 0.0095), ((-0.03, 0.795, 0.31), Z, 0.008)):
        knot(m, at, Y, d, size, "ae6f3b")
    for at, out, d in (((-0.13, 0.795, 0.499), Y, -Z), ((0.29, 0.795, 0.499), Y, -Z), ((0.03, 0.795, -0.499), Y, Z)):
        shake(m, at, out, d, 0.075, 0.0045, "a8672f")
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 0.274, sz * 0.355
            leg(m, x, z, seed=5 + 3 * sx + sz)
            # Pegs through the tenons of both aprons.
            for y in (0.617, 0.668):
                peg(m, (x + 0.0655 * sx, y, z + 0.018 * sz * (1 if y > 0.64 else -1)), X * sx, 0.0085, "a9683a", proud=0.0014, n=7)
                peg(m, (x + 0.018 * sx * (1 if y > 0.64 else -1), y, z + 0.0655 * sz), Z * sz, 0.0085, "a9683a", proud=0.0014, n=7)
    for s in (-1, 1):
        apron(m, V(0, 0, s * 0.404), 0.42, Z * s, 7 + s)
        apron(m, V(s * 0.324, 0, 0), 0.582, X * s, 11 + s)
    return finish(m, 0.795, low=0.8, seed=5)


def apron(m, at, span, out, seed):
    """A rail between two legs, with a shallow arch cut from its lower edge."""
    side = np.cross(Y, out)
    t = np.linspace(-0.5, 0.5, 11)
    low = 0.584 + 0.032 * np.clip(1 - (2 * np.abs(t)) ** 3.2, 0, 1)
    tone, f = tint("a55c35", 1.0), fibre(span, 0.12, seed)
    rows, tones, uv = [], [], []
    for h, depth, k in ((0, -0.018, 0.6), (0, 0.007, 0.84), (0.006, 0.0115, 1.22), (0.6, 0.0115, 1.0), (1.0, 0.0115, 0.9)):
        y = low + (h if h < 0.1 else (h * (0.708 - low)))
        rows.append([at + side * u * span + Y * v + out * depth for u, v in zip(t, y)])
        tones.append([tone * k] * len(t))
        uv.append([f((u + 0.5) * span, 0.708 - v) for u, v in zip(t, y)])
    loft(m, rows, np.array(tones), np.array(uv))
    m.face([at + side * u + Y * v - out * 0.018 for u, v in ((-span / 2, 0.708), (span / 2, 0.708), *((q * span, h) for q, h in zip(t[::-1], low[::-1])))], tone * 0.6, -out)


def leg(m, x, z, seed):
    """A vase-turned table leg under a square block."""
    turn(m, [
        (0.0, 0.0), (0.036, 0.0), (0.047, 0.006), (0.0525, 0.022), (0.049, 0.04), (0.038, 0.05), (0.036, 0.057), (0.044, 0.063), (0.046, 0.071), (0.041, 0.079), (0.038, 0.084),
        (0.052, 0.112), (0.063, 0.15), (0.064, 0.18), (0.057, 0.235), (0.047, 0.29), (0.04, 0.335), (0.038, 0.352), (0.048, 0.358), (0.052, 0.368), (0.048, 0.378), (0.038, 0.383),
        (0.042, 0.398), (0.063, 0.424), (0.076, 0.454), (0.077, 0.478), (0.066, 0.506), (0.049, 0.524), (0.045, 0.533), (0.056, 0.54), (0.059, 0.549), (0.054, 0.56),
    ], 16, "8e4c31", at=(x, 0, z), seed=seed, wear=0.34)
    board(m, (x, 0.556, z), (x, 0.708, z), 0.131, 0.131, "8e4c31", Z, bevel=0.007, seg=2, seed=seed + 20, end="8e4c31")


# Seats and houses


PLUM, WINE, TEAL = "6a2d4a", "96394f", ("187a70", "46a898", "0c4746")


def tea_chair():
    """A painted chair with a carved crest, short spindles and a buttoned cushion."""
    m = Soft(soft=50, ao=0.06, rough=0.62, paint=TownSheet())
    rng = Random(3)
    worn = dict(edge=1.42, end="8a4663")
    for i in range(3):
        z = (i - 1) * 0.2425
        board(m, (-0.41, 0.4525, z), (0.41, 0.4525, z), 0.2395, 0.053, tint(PLUM, rng.uniform(0.94, 1.08)), Y, bevel=0.009, seg=3, near=0.04, seed=i + 2, **worn)
    for s in (-1, 1):
        x = s * 0.33
        # Front legs are turned below a square block.
        turn(m, [
            (0.0, 0.0), (0.026, 0.0), (0.034, 0.008), (0.036, 0.022), (0.031, 0.036), (0.022, 0.044), (0.025, 0.06), (0.033, 0.105), (0.036, 0.15), (0.032, 0.2), (0.025, 0.232),
            (0.023, 0.24), (0.034, 0.247), (0.037, 0.256), (0.034, 0.265), (0.024, 0.272), (0.03, 0.29), (0.041, 0.31), (0.041, 0.322), (0.031, 0.336),
        ], 14, PLUM, at=(x, 0, 0.28), seed=4 + s, wear=0.5)
        board(m, (x, 0.334, 0.28), (x, 0.43, 0.28), 0.086, 0.086, PLUM, Z, bevel=0.007, seed=8 + s, **worn)
        # Back posts run from the floor to the crest.
        board(m, (x, 0.002, -0.284), (x, 0.52, -0.28), 0.078, 0.074, PLUM, -Z, bevel=0.01, seg=4, near=0.02, taper=(0.76, 1.0), seed=11 + s, **worn)
        turn(m, [
            (0.036, 0.0), (0.038, 0.012), (0.033, 0.022), (0.024, 0.03), (0.026, 0.055), (0.031, 0.09), (0.031, 0.125), (0.026, 0.15), (0.034, 0.158), (0.034, 0.215), (0.026, 0.223),
            (0.024, 0.25), (0.028, 0.29), (0.029, 0.33), (0.024, 0.365), (0.033, 0.374), (0.036, 0.384), (0.031, 0.394), (0.026, 0.42),
        ], 12, PLUM, at=(x, 0.516, -0.28), seed=14 + s, wear=0.5)
        board(m, (x, 0.398, -0.25), (x, 0.398, 0.25), 0.062, 0.03, tint(PLUM, 0.9), X * s, bevel=0.005, near=0.04, ends=0, seed=17 + s, **worn)
        board(m, (-0.3, 0.398, s * 0.284), (0.3, 0.398, s * 0.284), 0.062, 0.03, tint(PLUM, 0.9), Z * s, bevel=0.005, near=0.04, ends=0, seed=20 + s, **worn)
        rod(m, (x, 0.155, -0.27), (x, 0.155, 0.27), 0.013, 0.019, PLUM, 22 + s)
        for z in (0.2425 * k for k in (-1, 0, 1)):
            peg(m, (s * 0.352, 0.479, z), Y, 0.0085, "a3587a", n=7, proud=0.0014)
    rod(m, (-0.325, 0.155, 0.0), (0.325, 0.155, 0.0), 0.013, 0.02, PLUM, 25)
    # A low rail carries three spindles up to the crest.
    board(m, (-0.31, 0.698, -0.286), (0.31, 0.698, -0.286), 0.052, 0.034, WINE, Z, bevel=0.008, seg=4, near=0.03, bow=-0.012, ends=0, seed=26, edge=1.3)
    for i in (-1, 0, 1):
        reach = 1.24 if i else 1.0
        turn(m, [(r, h * reach) for r, h in ((0.012, 0.0), (0.017, 0.012), (0.013, 0.024), (0.012, 0.04), (0.019, 0.078), (0.02, 0.1), (0.014, 0.135), (0.012, 0.15), (0.018, 0.16), (0.018, 0.17), (0.012, 0.18), (0.012, 0.205))], 10, PLUM, at=(i * 0.145, 0.718, -0.297 + 0.004 * abs(i)), seed=30 + i, wear=0.5)
    crest(m)
    cushion(m)
    return finish(m, 1.18, low=0.8, high=1.08, seed=7)


def rod(m, a, b, r, belly, tone, seed):
    """A round stretcher, fuller at its middle."""
    a, b = V(*a), V(*b)
    h, d = np.linalg.norm(b - a), unit(b - a)
    side = unit(np.cross(d, Y if abs(d[1]) < 0.9 else X))
    turn(m, [(r, 0.0), (r * 1.02, h * 0.2), (belly * 0.95, h * 0.4), (belly * 1.15, h * 0.47), (belly * 1.15, h * 0.53), (belly * 0.95, h * 0.6), (r * 1.02, h * 0.8), (r, h)], 9, tone, at=a, R=np.column_stack((side, d, np.cross(side, d))), seed=seed, wear=0.5)


def crest(m):
    """The top rail: hollowed for the back, arched above, with a heart let into it."""
    q = np.r_[-0.41, -0.406, -0.392, -0.365, np.linspace(-0.31, 0.31, 11), 0.365, 0.392, 0.406, 0.41]
    k = np.abs(q) / 0.41
    round_off = np.interp(np.abs(q), [0.31, 0.365, 0.392, 0.406, 0.41], [0, 0.006, 0.02, 0.043, 0.07])
    top = 1.18 - 0.03 * k**2.4 - round_off
    low = 0.932 - 0.024 * np.cos(np.clip(np.abs(q) / 0.31, 0, 1) * tau) * (k < 0.757) - 0.024 * (k >= 0.757) + round_off * 1.1
    z = -0.306 + 0.062 * k**2
    f = fibre(0.82, 0.3, 4.2)
    rows, tones, uv = [], [], []
    for t, d, c in ((0.0, -0.014, 0.7), (0.0, 0.014, 0.84), (0.04, 0.024, 1.22), (0.09, 0.0265, 1.0), (0.5, 0.0275, 0.96), (0.91, 0.0265, 1.0), (0.96, 0.024, 1.24), (1.0, 0.014, 1.22), (1.0, -0.014, 1.18), (0.96, -0.024, 1.12), (0.5, -0.026, 0.84), (0.04, -0.024, 0.8), (0.0, -0.014, 0.7)):
        y = low + (top - low) * t
        rows.append(np.stack([q, y, z + d], axis=1))
        tones.append(np.broadcast_to(tint(WINE, c), (len(q), 3)))
        uv.append(f(q + 0.41, y - 0.88))
    loft(m, rows, np.array(tones), np.array(uv))
    for i, way in ((0, -X), (-1, X)):
        m.face([r[i] for r in rows[:-1]], tint(WINE, 1.1), way)
    # Painted ornament follows the hollow of the rail.
    face = lambda x, y, lift: V(x, y, -0.306 + 0.062 * (abs(x) / 0.41) ** 2 + 0.0276 + lift)
    for size, tone, lift in ((1.0, "f0bd62", 0.0008), (0.72, "5a2039", 0.0016)):
        a = np.linspace(0, tau, 20, endpoint=False)
        pts = [face(0.0032 * size * 16 * sin(t) ** 3, 1.052 + 0.0032 * size * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)), lift) for t in a]
        hub = face(0, 1.05, lift)
        for u, v in pairwise([*pts, pts[0]]):
            m.face([hub, u, v], tone, Z, norm=Z)
    for s in (-1, 1):
        for x0, y0, x1, y1, w in ((0.078, 1.045, 0.165, 1.066, 0.024), (0.084, 1.032, 0.15, 1.018, 0.018), (0.176, 1.05, 0.232, 1.052, 0.014)):
            a, b = V(s * x0, y0, 0), V(s * x1, y1, 0)
            d, n = b - a, np.array([-(b - a)[1], (b - a)[0], 0]) / np.linalg.norm(b - a)
            pts = [a + d * t + n * w * r for t, r in ((0, 0), (0.25, -0.42), (0.55, -0.45), (1, 0), (0.55, 0.45), (0.25, 0.42))]
            m.face([face(p[0], p[1], 0.001) for p in pts], ["d99a48", "f0bd62", "f0bd62", "ffd98a", "f0bd62", "f0bd62"], Z, norm=Z)


def cushion(m):
    """A round cushion, drawn in by a button and corded round its seam."""
    base, lit, dark = TEAL

    def shape(a, r, y):
        k = r / 0.4
        r = r / np.sqrt(np.sin(a) ** 2 + (np.cos(a) * 1.13) ** 2) * (1 + 0.012 * np.cos(9 * a) * smooth(0.6, 1, k))
        fold = np.exp(-(((k - 0.32) / 0.22) ** 2)) * 0.011 * np.abs(np.cos(4 * a + 0.3)) ** 6 + np.exp(-(((k - 0.86) / 0.1) ** 2)) * 0.005 * np.cos(18 * a)
        return r, y - fold * (y > 0.54)

    form = Turned(curve([(0.3, 0.482), (0.375, 0.5), (0.4, 0.538), (0.388, 0.568), (0.33, 0.604), (0.235, 0.624), (0.14, 0.624), (0.07, 0.606), (0.028, 0.588), (0.0, 0.584)], 2), shape)

    def felt(a, s, p, q):
        k = np.hypot(p[..., 0], p[..., 2]) / 0.4
        c = ramp(q[..., 1], [(-0.4, dark), (0.1, base), (1, base)])
        c = lay(c, lit, 0.34 * smooth(0.5, 1, q[..., 1]) * smooth(0.12, 0.5, k) + 0.2 * smooth(0.2, 1, np.cos(a - 0.4)) * smooth(0.5, 0.9, k))
        c = lay(c, dark, 0.7 * np.exp(-((k / 0.13) ** 2)) + 0.4 * np.exp(-(((k - 0.32) / 0.2) ** 2)) * np.abs(np.cos(4 * a + 0.3)) ** 6)
        return c * (1 + 0.05 * mottle(p, 14, 3))[..., None]

    form.draw(m, 40, felt)
    seam = [form.point(a, form.height(0.538, 0, 0.5)) * V(1.012, 1, 1.012) for a in np.arange(40) * tau / 40]
    m.pipe(seam, 0.0105, "efbf63", 5, closed=True)
    m.lathe(V(0, 0.583, 0), [(0.03, 0.0), (0.0285, 0.008), (0.02, 0.013), (0.0, 0.0145)], 12, "efbf63", caps=False)
    for s in (-1, 1):
        # Ribbon ties round the back posts.
        o = V(s * 0.322, 0.6, -0.232)
        for k in (-1, 1):
            loop = catmull([o, o + V(0.03 * k, 0.014, 0.012), o + V(0.058 * k, 0.014, 0.014), o + V(0.052 * k, -0.006, 0.01), o + V(0.0, -0.002, 0.004)], 2)
            ribbon(m, loop, Y, 0.024, ["d9a349", "efbf63", "f7d48a", "efbf63", "e0ac50", "d9a349", "c99443", "b98638", "b98638"], n=1)
            end = catmull([o, o + V(0.014 * k, -0.03, 0.016), o + V(0.03 * k, -0.075, 0.018)], 2)
            ribbon(m, end, X, [0.012, 0.017, 0.021, 0.024, 0.027], ["c99443", "e0ac50", "efbf63", "efbf63", "f7d48a"], n=1)
        m.lathe(o + V(0, -0.009, 0.004), [(0.0, 0.0), (0.011, 0.004), (0.012, 0.012), (0.0, 0.018)], 7, "e0ac50", caps=False)
        m.pipe([V(s * 0.33 + 0.034 * sin(a), 0.6 - 0.004 * cos(a), -0.28 + 0.034 * cos(a)) for a in np.arange(12) * tau / 12], 0.0055, "d9a349", 5, closed=True)


def cladding(m, at, right, out, joints, foot, head, tone, *, seed=0, gap=0.0035, dip=0.0055, spread=0.08):
    """Upright boards side by side, cut to the line head(u) along their tops."""
    rng, at, right, out = Random(seed), V(*at), V(*right), V(*out)
    for i, (u0, u1) in enumerate(pairwise(joints)):
        own = tint(tone, rng.uniform(1 - spread, 1 + spread))
        peak = [0.0] if u0 < -0.02 and u1 > 0.02 else []
        u = [u0, u0 + gap, u0 + gap, *peak, u1 - gap, u1 - gap, u1]
        d = [-dip, *([0.0] * (len(u) - 2)), -dip]
        k = [0.45, 0.45, 1.1, *(1.0 for _ in peak), 1.1, 0.45, 0.45]
        f = fibre(0.8, u1 - u0, seed * 2.3 + i)
        rows, tones, uv = [], [], []
        for t in (0, 0.07, 0.34, 0.66, 0.93, 1):
            y = [foot + (head(q) - foot) * t for q in u]
            rows.append([at + right * a + Y * b + out * c for a, b, c in zip(u, y, d)])
            tones.append([own * c for c in k])
            uv.append([f(b - foot, a - u0) for a, b in zip(u, y)])
        loft(m, rows, np.array(tones), np.array(uv))


def birdhouse():
    """A boarded nest box under scalloped shingles, on a bracket that pegs to the wall."""
    m = Soft(soft=50, ao=0.07, rough=0.68, paint=TownSheet())
    rng, wall, trim = Random(9), "c4713f", "8c4b2f"
    slope, ridge = 0.77, 1.132
    head = lambda u: ridge - 0.03 - slope * abs(u)
    cladding(m, (0, 0, 0.074), X, Z, (-0.243, -0.148, -0.05, 0.052, 0.15, 0.243), 0.338, head, wall, seed=1)
    cladding(m, (0, 0, -0.251), -X, -Z, (-0.243, -0.12, 0.004, 0.122, 0.243), 0.338, head, wall, seed=2)
    for s in (-1, 1):
        cladding(m, (s * 0.249, 0, -0.0885), Z * -s, X * s, (-0.157, -0.053, 0.05, 0.157), 0.338, lambda u: 0.916, wall, seed=4 + s)
        for z in (0.064, -0.241):
            board(m, (s * 0.24, 0.336, z), (s * 0.24, 0.93, z), 0.036, 0.034, trim, Z * np.sign(z), bevel=0.006, seg=3, ends=0, seed=8 + s)
    for i in range(2):
        z = -0.1645 + 0.2605 * i
        board(m, (-0.284, 0.3095, z), (0.284, 0.3095, z), 0.257, 0.058, tint("7a4432", 1.06 - 0.08 * i), Y, bevel=0.009, seg=3, near=0.04, seed=12 + i, end="c98a55")
        for s in (-1, 1):
            rings(m, (s * 0.2844, 0.3095, z), X * s, Z * -s, 0.24, 0.048, 3 + i, "c98a55", 2)
            stud(m, (s * 0.262, 0.3385, z + 0.07), Y, 0.0075)
            stud(m, (s * 0.262, 0.3385, z - 0.07), Y, 0.0075)
    hole = V(0, 0.692, 0.074)
    # A turned ring round the doorway, with last year's straw showing.
    ring = [(0.119, 0.0), (0.121, 0.012), (0.115, 0.022), (0.105, 0.026), (0.096, 0.021), (0.092, 0.01), (0.0915, 0.002)]
    turn(m, ring, 28, "f0c08a", at=hole, R=np.column_stack((X, Z, -Y)), seed=5, wear=0.3, grain=0)
    n = 28
    a = np.arange(n) * tau / n
    for r0, r1, c0, c1 in ((0.0925, 0.06, "4a2c26", "33242a"), (0.06, 0.0, "33242a", "2c2129")):
        lit = lambda q, c: [lay(rgb(c), "8a5234", 0.55 * smooth(-0.6, -1.0, sin(t)) * (q > 0.08)) for t in a]
        outer, inner = ([hole + V(r * cos(t), r * sin(t), 0.0022) for t in a] for r in (r0, r1))
        c_out, c_in = lit(r0, c0), lit(r1, c1)
        for i in range(n):
            j = (i + 1) % n
            q = [outer[i], outer[j], inner[j], inner[i]] if r1 else [outer[i], outer[j], hole + Z * 0.0022]
            m.face(q, [c_out[i], c_out[j], c_in[j], c_in[i]][: len(q)], Z)
    for i in range(9):
        x = rng.uniform(-0.055, 0.055)
        y = hole[1] - np.sqrt(0.088**2 - x * x) + 0.006
        tip = V(x + rng.uniform(-0.04, 0.04), y + rng.uniform(0.012, 0.045), hole[2] + rng.uniform(0.024, 0.05))
        m.pipe([V(x, y, hole[2] + 0.004), (V(x, y, hole[2]) + tip) / 2 + Y * 0.008, tip], [0.0028, 0.0024, 0.0008], tint("e6bd62", rng.uniform(0.85, 1.1)), 4)
    perch = [(0.021, 0.0), (0.021, 0.008), (0.017, 0.012), (0.0165, 0.165), (0.0175, 0.172), (0.027, 0.18), (0.031, 0.194), (0.027, 0.208), (0.014, 0.216), (0.0, 0.218)]
    turn(m, perch, 12, "f2ad54", at=(0, 0.517, 0.074), R=np.column_stack((X, Z, -Y)), seed=6, wear=0.3)
    m.lathe(V(0, 0.517, 0.074), [(0.034, 0.0), (0.032, 0.007), (0.02, 0.01)], 12, "b87236", axis=Z, caps=False)
    roof(m, slope, ridge, rng)
    # Wall plate, curved brace and pegs.
    board(m, (0, 0.0, -0.281), (0, 0.29, -0.281), 0.104, 0.026, "9a5a34", Z, bevel=0.008, seg=2, near=0.03, seed=30, end="d79c5e")
    for y in (0.035, 0.232):
        stud(m, (0, y, -0.268), Z, 0.0105, IRON[1], n=8)
    path = catmull([V(0, 0.062, -0.268), V(0, 0.088, -0.2), V(0, 0.142, -0.105), V(0, 0.215, -0.022), V(0, 0.283, 0.03)], 2)
    rows, tones, uv = [], [], []
    f = fibre(0.44, 0.2, 6.6)
    section = [(-1, 0.7), (-0.76, 1), (0.76, 1), (1, 0.7), (1, -0.7), (0.76, -1), (-0.76, -1), (-1, -0.7), (-1, 0.7)]
    for i, q in enumerate(path):
        d = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        up, h = np.cross(d, X), 0.034 + 0.012 * abs(i / (len(path) - 1) - 0.5)
        rows.append([q + X * 0.036 * u - up * h * v for u, v in section])
        tones.append([tint("b06a3c", 1.2 if j in (1, 2, 5, 6) else 0.98) for j in range(9)])
        uv.append([f(i * 0.05, j * 0.02) for j in range(9)])
    loft(m, rows, np.array(tones), np.array(uv))
    for s in (-1, 1):
        peg(m, (s * 0.036, 0.248, 0.002), X * s, 0.0105, "e3a758")
    return finish(m, 1.16, low=0.84, seed=8)


def roof(m, slope, ridge, rng):
    """Boards under five courses of scalloped shingles a side."""
    navy, pitch = "263457", np.hypot(1, slope)
    z0, z1 = -0.276, 0.233
    for s in (-1, 1):
        d, n = V(s, -slope, 0) / pitch, V(s * slope, 1, 0) / pitch
        o = V(0, ridge, 0)
        board(m, o + d * 0.02 - n * 0.013 + Z * (z0 + z1) / 2, o + d * 0.462 - n * 0.013 + Z * (z0 + z1) / 2, z1 - z0 - 0.02, 0.024, "8a4f33", -n, bevel=0.005, seg=2, near=0.05, seed=40 + s, end="c98a55")
        # A starter strip lies under the lowest course, as on a real roof, so its joints stay dark.
        board(m, o + d * 0.4 + n * 0.0005 + Z * (z0 + z1) / 2, o + d * 0.4745 + n * 0.0005 + Z * (z0 + z1) / 2, z1 - z0 + 0.004, 0.007, tint(navy, 0.62), n, bevel=0.0015, ends=1, seed=42 + s, end=navy)
        # Barge boards finish the gables.
        for z, face in ((z1 + 0.002, 1), (z0 - 0.002, -1)):
            board(m, o + d * 0.012 - n * 0.009 + Z * z, o + d * 0.474 - n * 0.009 + Z * z, 0.058, 0.016, "d99550", Z * face, bevel=0.005, seg=3, near=0.05, seed=44 + s + face, end="ecbc7c")
        for j in range(5):
            foot = 0.478 - 0.094 * j
            count = 6 if j % 2 == 0 else 7
            wide = (z1 - z0 + 0.012) / 6
            for i in range(count):
                a = z0 - 0.006 + wide * (i - (0.5 if j % 2 else 0))
                b = a + wide
                a, b = max(a, z0 - 0.006), min(b, z1 + 0.006)
                c = tint(navy, rng.uniform(0.86, 1.16))
                if rng.random() < 0.16:
                    c = lay(c, "2c5963", 0.6)
                mid, h = (a + b) / 2, (b - a) / 2 - 0.0016
                slip, up = rng.uniform(-0.004, 0.004), rng.uniform(0.0, 0.003)
                curl = [(-1, 0.03), (-0.93, 0.013), (-0.6, 0.002), (0, -0.002), (0.6, 0.002), (0.93, 0.013), (1, 0.03)]
                lip = [o + d * (foot + slip - q) + n * (0.017 + up) + Z * (mid + h * t) for t, q in curl]
                # Each butt comes down to the shingle below it, all along its curve.
                under = [p - n * (0.0202 + up - 0.019 * max(0.041 - q, 0) / 0.135) for p, (_, q) in zip(lip, curl)]
                rear = [o + d * max(foot - 0.135, 0.0) - n * 0.002 + Z * (mid + h * t) for t in (1, -1)]
                m.face([*lip, *rear], [*[tint(c, 1.14)] * 7, tint(c, 0.8), tint(c, 0.8)], n)
                for k, r, way in ((0, 1, -Z), (6, 0, Z)):
                    if (i, k) in ((0, 0), (count - 1, 6)):
                        m.face([lip[k], under[k], rear[r]], tint(c, 0.9), way)
                for k in range(6):
                    m.face([lip[k], lip[k + 1], under[k + 1], under[k]], [tint(c, 1.5)] * 2 + [tint(c, 0.9)] * 2, d + Z * (k - 2.5) * 0.2)
                    if j == 0:
                        # Low light would show through the joints from behind, so the eave has a back.
                        m.face([lip[k], lip[k + 1], under[k + 1], under[k]], tint(c, 0.6), -d - Z * (k - 2.5) * 0.2)
                        hold(m, len(m.faces) - 1)
    # A ridge pole, dipping a little between its ends.
    z = np.linspace(z0 - 0.014, z1 + 0.014, 6)
    dip = 0.008 * (1 - ((z - z.mean()) / np.ptp(z) * 2) ** 2)
    prof = [(-0.05, -0.022), (-0.043, 0.004), (-0.022, 0.026), (0.0, 0.033), (0.022, 0.026), (0.043, 0.004), (0.05, -0.022)]
    loft(m, [[V(x, ridge + y - q, w) for x, y in prof] for w, q in zip(z[::-1], dip[::-1])], np.array([[tint(navy, k) for k in (0.8, 1.0, 1.2, 1.32, 1.2, 1.0, 0.8)]] * 6))
    for w, q, way in ((z[-1], dip[-1], 1), (z[0], dip[0], -1)):
        m.face([V(x, ridge + y - q, w) for x, y in prof], tint(navy, 0.95), Z * way)


# Yard and stores


def log():
    """A round of firewood. Its ends carry the detail, because scenes stack it nine at a time."""
    m = Soft(soft=58, ao=0.045, rough=0.86, paint=TownSheet())
    rng, plates, split, cy = Random(12), 13, 0.5, 0.23
    # Bark in plates: a crest at each side, then a furrow. The outline is shared by every ring.
    a = np.cumsum([rng.uniform(0.75, 1.3) for _ in range(plates)])
    a = split + 0.13 + (np.r_[0, a] / a[-1]) * (tau - 0.26)
    line = []
    for i, (u, v) in enumerate(pairwise(a)):
        w, r = v - u, 0.2305 + rng.uniform(-0.0025, 0.0008)
        line += [(u + 0.2 * w, r - 0.001, 1), (u + 0.76 * w, r, 2), *([(v, 0.2145, 0)] if i < plates - 1 else [])]
    bark = [rgb(c) for c in ("4a2a22", "94573f", "a66a4a")]

    def outline(z, gape, relief):
        """From one lip of the split round to the other."""
        pts = [V(r0 * sin(t), cy + r0 * cos(t), z) for t, r0 in ((t, r + (0.2305 - r) * (1 - relief)) for t, r, _ in line)]
        return [V(0.223 * sin(split + gape), cy + 0.223 * cos(split + gape), z), *pts, V(0.223 * sin(split - gape), cy + 0.223 * cos(split - gape), z)]

    shade = lambda k: [bark[1] * k, *[bark[c] * k * (1 + 0.1 * sin(2.6 * t)) for t, _, c in line], bark[1] * k]
    hoop = [outline(-0.285, 0.0, 1.0), outline(-0.05, 0.03, 0.7), outline(0.268, 0.08, 1.0), outline(0.285, 0.084, 1.0)]
    # The front edge of the bark is knocked round.
    hoop[-1] = [V(0, cy, 0) + (q - V(0, cy, 0)) * V(0.982, 0.982, 1) for q in hoop[-1]]
    f = lambda q, z: np.array([6 + (0.285 - z) * 170, 164 + 38 * abs((q * 2.2) % 2 - 1)])
    turns = [split + 0.08, *(t for t, *_ in line), split + tau - 0.08]
    loft(m, hoop[::-1], np.array([shade(k) for k in (1.32, 1.1, 0.96, 1.18)]), [[f(q, z) for q in turns] for z in (0.285, 0.268, -0.05, -0.285)])
    for i in range(16):
        # Flaked and shadowed patches, laid along the plates.
        k = rng.choice([j for j in range(len(line) - 1) if line[j][2] == 1])
        t = line[k][0] + rng.uniform(0.25, 0.75) * (line[k + 1][0] - line[k][0])
        z, h, w = rng.uniform(-0.19, 0.2), rng.uniform(0.035, 0.075), rng.uniform(0.0025, 0.0045)
        at = lambda dz, dt: V(0.2316 * sin(t + dt), cy + 0.2316 * cos(t + dt), z + dz)
        way = V(sin(t), cos(t), 0)
        m.face([at(-h, -0.008), at(0.55 * h, w / 0.23), at(h, 0.012), at(-0.6 * h, -w / 0.23)], rng.choice(("6f3f30", "b57a5a", "64382b")), way, norm=way)
    grain, sap = "bd7f45", "f0c388"
    for z, ring, way, gape in ((0.285, hoop[-1], 1, 0.084), (-0.285, hoop[0], -1, 0.0)):
        # A sawn face: bark rim, sapwood, heart, then the rings.
        heart = V(0.01, 0.238, z)
        t = np.linspace(split + gape, tau + split - gape, 25)
        disc = lambda r, dz: [V(0.004 + r * (1 + 0.012 * sin(3 * q + 1)) * sin(q), cy + 0.002 + r * (1 + 0.012 * sin(3 * q + 1)) * cos(q), z + way * dz) for q in t]
        inner = disc(0.1985, 0.0)
        if gape:
            # The sawn face runs right up to both walls of the split.
            for k in (0, -1):
                lip = ring[k]
                inner[k] = lip + (heart - lip) * (1 - 0.1985 / np.linalg.norm(heart - lip))
        # The rim has more points than the disc. Join each bark point to the nearest sapwood point.
        near = [int(round(k)) for k in np.linspace(0, 24, len(ring))]
        for i in range(len(ring) - 1):
            a0, a1 = (lay(bark[1], "6b3d2c", 0.6 if i % 3 == k else 0.15) for k in (2, 1))
            m.face([ring[i], ring[i + 1], inner[near[i]]], [a0, a1, "7a4731"], Z * way)
            for q in range(near[i], near[i + 1]):
                m.face([ring[i + 1], inner[q + 1], inner[q]], [a1, "7a4731", "7a4731"], Z * way)
        for q in range(24):
            m.face([inner[q], inner[q + 1], heart], [sap, sap, "c98a4c"], Z * way, norm=Z * way)
        for r, w in ((0.168, 0.0052), (0.128, 0.0046), (0.088, 0.004), (0.05, 0.0036))[: 4 if way > 0 else 3]:
            step = 2 if r < 0.1 or (way < 0 and r < 0.16) else 1
            out, back = disc(r + w / 2, 0.0008)[::step], disc(r - w / 2, 0.0008)[::step]
            for q in range(len(out) - 1):
                m.face([out[q], out[q + 1], back[q + 1], back[q]], tint(grain, 1.0 - 0.3 * (0.168 - r)), Z * way, norm=Z * way)
        for q, r0, r1 in ((2.2, 0.06, 0.15), (4.4, 0.085, 0.19), (5.35, 0.05, 0.12)) if way > 0 else ((split, 0.02, 0.2),):
            # Drying checks.
            d, e = V(sin(q), cos(q), 0), V(cos(q), -sin(q), 0) * 0.0032
            m.face([heart + d * r0 + Z * way * 0.0012, heart + d * r1 + e + Z * way * 0.0012, heart + d * r1 - e + Z * way * 0.0012], "8a5430", Z * way, norm=Z * way)
    # The split runs down to the heart at the front and closes towards the back.
    core = [V(0.01, 0.238, -0.285), V(0.04, 0.3, -0.05), V(0.01, 0.238, 0.268), V(0.01, 0.238, 0.285)]
    for side in (0, -1):
        lips = [h[side] for h in hoop]
        for i in range(3):
            q = [lips[i], lips[i + 1], core[i + 1], core[i]]
            m.face(q, ["f0c388", "f0c388", "a5683a", "a5683a"], V(cos(split), -sin(split), 0) * (-1 if side == 0 else 1))
    return finish(m, 0.46, cull=False, low=0.8, high=1.06, scale=7, amount=0.07, seed=3)


def trough():
    """Planked sides housed over the ends, cleats outside, and a braced leg at each corner."""
    m = Soft(soft=50, ao=0.09, rough=0.7, paint=TownSheet())
    rng, wood = Random(5), "d88f4c"
    for i in range(3):
        z = (i - 1) * 0.262
        board(m, (-1.292, 0.521, z), (1.292, 0.521, z), 0.257, 0.056, tint("b87a42", rng.uniform(0.93, 1.04)), Y, bevel=0.006, seg=6, near=0.07, seed=i + 1)
    for s in (-1, 1):
        for k, (y, h) in enumerate(((0.602, 0.157), (0.763, 0.156))):
            tone = tint(wood, (0.93, 1.04)[k] * rng.uniform(0.96, 1.03))
            board(m, (-1.326, y, s * 0.402), (1.326, y, s * 0.402), h, 0.05, tone, Z * s, bevel=0.007, seg=8, near=0.09, sag=0.006 * k, bow=0.004, seed=4 + k + s, end="e2ae70")
            for e in (-1, 1):
                rings(m, (e * 1.3264, y, s * 0.402), X * e, Y, 0.14, 0.042, 3 * k + s + 5, "e2ae70", 2)
        for x in (-1.1, 0.0, 1.1):
            board(m, (x, 0.488, s * 0.44), (x, 0.852, s * 0.44), 0.1, 0.03, tint("a4642f", rng.uniform(0.95, 1.05)), Z * s, bevel=0.006, seg=3, near=0.03, seed=int(9 + 3 * x + s), end="d79c5e")
            for y in (0.56, 0.645, 0.725, 0.805):
                stud(m, (x + rng.uniform(-0.024, 0.024), y, s * 0.455), Z * s, 0.0085)
    for e in (-1, 1):
        for k, (y, h) in enumerate(((0.602, 0.157), (0.763, 0.15))):
            board(m, (e * 1.262, y, -0.38), (e * 1.262, y, 0.38), h, 0.05, tint(wood, 0.9 + 0.09 * k), X * e, bevel=0.007, seg=3, near=0.05, ends=0, seed=12 + k + e)
        for s in (-1, 1):
            for y in (0.565, 0.64, 0.73, 0.8):
                stud(m, (e * 1.262, y, s * 0.427), Z * s, 0.0085)
            # Legs lean out a little. The knee is let into the leg and the floor.
            top, foot = V(e * 1.085, 0.496, s * 0.292), V(e * 1.112, 0.004, s * 0.308)
            board(m, foot, top, 0.122, 0.116, tint("7d4932", rng.uniform(0.95, 1.05)), Z * s, bevel=0.012, seg=4, near=0.03, taper=(0.86, 1.0), seed=20 + e + 3 * s, end="6a3d2a")
            board(m, (e * 1.06, 0.2, s * 0.3), (e * 0.79, 0.484, s * 0.3), 0.062, 0.056, "8c5437", Z * s, bevel=0.007, seg=2, near=0.05, ends=0, seed=27 + e + s)
            peg(m, top * V(1, 0, 0) + V(e * 0.013, 0.262, s * 0.3575), Z * s, 0.0125, "c08a52")
            peg(m, V(e * 0.832, 0.44, s * 0.3285), Z * s, 0.0105, "c08a52")
        # The rail between the legs runs right through them.
        board(m, (e * 1.103, 0.165, -0.392), (e * 1.103, 0.165, 0.392), 0.084, 0.044, "8c5437", X * e, bevel=0.006, seg=3, near=0.06, seed=33 + e, end="d79c5e")
        board(m, (e * 1.085, 0.468, -0.4), (e * 1.085, 0.468, 0.4), 0.05, 0.12, "8c5437", X * e, bevel=0.008, seg=2, near=0.05, seed=35 + e, end="d79c5e")
    # Old water marks on every face that looks inwards.
    for p, c, _, _, n, _ in m.faces:
        at = p.mean(0)
        if abs(at[0]) < 1.26 and abs(at[2]) < 0.39 and at[1] > 0.53 and n @ (V(0, 0.8, 0) - at) > 0.02:
            c[:] = lay(c, "7a623f", 0.42 * smooth(0.72, 0.55, p[:, 1]))
    for x, z, size in ((-0.62, 0.427, 0.016), (0.46, 0.427, 0.019), (0.72, -0.427, 0.016)):
        knot(m, (x, 0.75, z), Z * np.sign(z), X, size, "a4672f")
    return finish(m, 0.84, low=0.82, seed=3)


def crate():
    """A planked box in a nailed frame, with crossed braces front and back."""
    m = Soft(soft=50, ao=0.05, rough=0.7, paint=TownSheet())
    rng, dark, pale = Random(7), "934b34", "d98a4c"
    m.box((0, 0.236, 0), (0.44, 0.44, 0.46), "42261f", skip="y")
    m.plane(V(0, 0.0015, 0), 0.5, 0.53, "42261f", -Y)
    hold(m, 0)
    for s in (-1, 1):
        for i in range(5):
            x = (i - 2) * 0.0935
            tone = tint(dark, rng.uniform(0.88, 1.12))
            board(m, (x, 0.012, s * 0.236), (x, 0.468, s * 0.236), 0.0905, 0.018, tone, Z * s, bevel=0.004, seg=1, near=0.07, ends=0, seed=i + 6 + s)
            z = (i - 2) * 0.097
            board(m, (s * 0.226, 0.012, z), (s * 0.226, 0.468, z), 0.094, 0.018, tint(dark, rng.uniform(0.88, 1.12)), X * s, bevel=0.004, seg=1, near=0.07, ends=0, seed=i + 16 + s)
        # Crossed braces, the second let into the first.
        for k, (a, b) in enumerate((((-0.2, 0.05), (0.2, 0.43)), ((-0.2, 0.43), (0.2, 0.05)))):
            board(m, (*a, s * (0.2525 + 0.0035 * k)), (*b, s * (0.2525 + 0.0035 * k)), 0.054, 0.018, tint(pale, (0.93, 1.04)[k]), Z * s, bevel=0.005, seg=2, near=0.05, ends=0, seed=26 + k + 2 * s)
        for i, x in enumerate((-1, 1)):
            board(m, (x * 0.2265, 0.0, s * 0.257), (x * 0.2265, 0.48, s * 0.257), 0.057, 0.026, tint(pale, rng.uniform(0.95, 1.06)), Z * s, bevel=0.005, seg=1, near=0.06, seed=31 + i + 2 * s, end="e6b276")
            board(m, (x * 0.2445, 0.0, s * 0.2165), (x * 0.2445, 0.478, s * 0.2165), 0.057, 0.021, tint(pale, rng.uniform(0.92, 1.0)), X * x, bevel=0.005, seg=1, near=0.06, seed=38 + i + 2 * s, end="e6b276")
            for y in (0.034, 0.446):
                stud(m, (x * 0.2265 + rng.uniform(-0.006, 0.006), y, s * 0.27), Z * s, 0.0075, n=6)
                stud(m, (x * 0.255, y, s * 0.2165 + rng.uniform(-0.006, 0.006)), X * x, 0.0075, n=6)
        for y in (0.034, 0.446):
            board(m, (-0.212, y, s * 0.2565), (0.212, y, s * 0.2565), 0.062, 0.024, tint(pale, rng.uniform(0.95, 1.06)), Z * s, bevel=0.005, seg=1, near=0.05, ends=0, seed=int(44 + 9 * y + 2 * s))
            board(m, (s * 0.244, y, -0.202), (s * 0.244, y, 0.202), 0.062, 0.02, tint(pale, rng.uniform(0.9, 1.0)), X * s, bevel=0.005, seg=1, near=0.05, ends=0, seed=int(50 + 9 * y + 2 * s))
        stud(m, (0, 0.24, s * 0.265), Z * s, 0.0075, n=6)
    for i in range(5):
        z = (i - 2) * 0.0985
        tone = tint(dark, rng.uniform(0.96, 1.2))
        board(m, (-0.2365, 0.4695, z), (0.2365, 0.4695, z), 0.0945, 0.021, tone, Y, bevel=0.004, seg=1, near=0.06, ends=1, seed=60 + i, end="c98a55")
        for x in (-0.205, 0.205):
            stud(m, (x, 0.48, z + rng.uniform(-0.012, 0.012)), Y, 0.0065, n=6, tall=0.25)
    knot(m, (0.07, 0.48, -0.1), Y, X, 0.007, "8a4a30")
    return finish(m, 0.48, low=0.82, seed=6)


def fence():
    """Two sagging rails tenoned into capped posts. Kept light, because scenes repeat it."""
    m = Soft(soft=50, ao=0.05, rough=0.72, paint=TownSheet())
    post, pale = "8c4a35", "c57c47"
    for s in (-1, 1):
        x = s * 0.415
        board(m, (x, 0.0, 0), (x, 0.59, 0), 0.122, 0.122, tint(post, 1 + 0.04 * s), Z, bevel=0.011, seg=3, near=0.03, ends=0, seed=3 + s)
        # A weathered cap, sloped to shed the rain.
        rows = [[V(x + a * w, y, b * w) for a, b in ((-0.8, 1), (0.8, 1), (1, 0.8), (1, -0.8), (0.8, -1), (-0.8, -1), (-1, -0.8), (-1, 0.8), (-0.8, 1))] for w, y in ((0.052, 0.58), (0.07, 0.581), (0.074, 0.588), (0.074, 0.612), (0.0665, 0.619), (0.03, 0.643), (0.018, 0.646))]
        f = fibre(0.15, 0.2, s + 2.4)
        loft(m, rows, np.stack([np.broadcast_to(tint(pale, k), (9, 3)) for k in (0.6, 0.7, 1.0, 1.04, 1.2, 1.1, 1.14)]), [[f(q[0] - x + 0.074, q[2] + 0.074 + q[1] - 0.58) for q in r] for r in rows])
        m.face(rows[-1][:8], tint(pale, 1.14), Y)
        for y in (0.2245, 0.4825):
            for z in (-1, 1):
                peg(m, (x - s * 0.006, y + 0.004 * s, z * 0.061), Z * z, 0.0105, "d39c60", n=7, proud=0.003)
            m.box((s * 0.4765, y, 0), (0.007, 0.058, 0.05), "d9a266", skip="Xx"[s > 0])
    for k, y in enumerate((0.2245, 0.4825)):
        board(m, (-0.36, y, 0), (0.36, y, 0), 0.068, 0.084, tint(pale, 0.95 + 0.1 * k), Z, bevel=0.011, seg=4, near=0.03, sag=0.007, ends=0, lean=0.05 * (1 - 2 * k), seed=8 + k)
        for z in (-1, 1):
            knot(m, (0.12 - 0.2 * k, y - 0.005, z * 0.0425), Z * z, X, 0.0065, "9c5a32")
    return finish(m, 0.646, low=0.8, seed=4)


BRICKS = ("b9573a", "a94b33", "c4654a", "9c4a36", "b2583f", "c66f4e", "a5523c")


def chimney():
    """Twenty-one lapped courses, corbelled out under a dark capstone and a short clay pot."""
    m = Soft(soft=50, ao=0.045, rough=0.82)
    rng = Random(21)
    n, head = 21, 1.985
    pitch = head / n
    m.box((0, head / 2, 0), (0.462, head, 0.522), "6d4a40", skip="Yy")
    m.plane(V(0, 0.001, 0), 0.46, 0.52, "5a3d36", -Y)
    for j in range(n):
        course(m, pitch * j, pitch, 0.24, 0.27, j, rng)
    # Three courses step out to carry the cap.
    y = head
    for k, (h, grow) in enumerate(((0.052, 0.018), (0.052, 0.038), (0.05, 0.058))):
        m.box((0, y + h / 2, 0), (2 * (0.24 + grow) - 0.02, h, 2 * (0.27 + grow) - 0.02), "6d4a40", skip="Y")
        course(m, y, h, 0.24 + grow, 0.27 + grow, k, rng, corbel=True)
        y += h
    slab(m, y, 0.074, 0.325, 0.35)
    y += 0.074
    # The pot sits in a collar of mortar.
    collar = Turned([(0.2, y - 0.006), (0.192, y + 0.008), (0.16, y + 0.026), (0.13, y + 0.03)], lambda a, r, h: (r * (1 + 0.03 * np.sin(5 * a) + 0.02 * np.sin(11 * a + 1) * (r > 0.15)), h))
    collar.draw(m, 24, lambda a, s, p, q: rgb("a78f7a") * (1 + 0.09 * mottle(p, 16, 2))[..., None])

    def clay(a, s, p, q):
        c = ramp(p[..., 1], [(y + 0.01, "9a4a30"), (y + 0.05, "c4694a"), (y + 0.08, "d98260")])
        hole = np.hypot(p[..., 0], p[..., 2]) < 0.114
        c = np.where(hole[..., None], ramp(p[..., 1], [(y - 0.03, "2f2325"), (y + 0.08, "6a3a2e")]), c)
        return c * (1 + 0.06 * mottle(p, 14, 5))[..., None]

    Turned([(0.137, y + 0.02), (0.131, y + 0.04), (0.129, y + 0.05), (0.143, y + 0.056), (0.147, y + 0.066), (0.143, y + 0.078), (0.132, y + 0.084), (0.12, y + 0.083), (0.1135, y + 0.076), (0.108, y - 0.03), (0.0, y - 0.03)]).draw(m, 24, clay)
    return settle(m, 2.2, low=0.88, high=1.04, scale=2.2, amount=0.05, seed=4)


def course(m, y, h, w, d, j, rng, corbel=False):
    """One course round a stack w and d half-wide. Each corner brick shows a long face and a short one."""
    gap, b = 0.011, 0.0048

    def tone():
        c = tint(rng.choice(BRICKS), rng.uniform(0.92, 1.1))
        return lay(c, "5c3431", 0.62) if rng.random() < 0.1 else c

    corner = [tone() for _ in range(4)]
    for side in range(4):
        R = rot(90 * side)
        half, reach = (w, d) if side % 2 == 0 else (d, w)
        long = (j + side) % 2 == 0
        if side % 2 == 0:
            cuts = (-1, 0, 1) if long else (-1, -0.5, 0.5, 1)
        else:
            cuts = (-1, -0.2, 0.2, 1) if long else (-1, -0.5, 0.5, 1)
        last = len(cuts) - 2
        for i, (x0, x1) in enumerate(pairwise(half * c for c in cuts)):
            c = corner[side] if i == 0 else corner[(side + 1) % 4] if i == last else tone()
            push = rng.uniform(-0.002, 0.0035) if 0 < i < last else 0.0
            l, r = x0 + gap / 2 * (i > 0), x1 - gap / 2 * (i < last)
            lo, hi, z = y + gap / 2, y + h - gap / 2, reach + push
            tilt, chip = rng.uniform(-0.0014, 0.0014) * (0 < i < last), 0.012 * (rng.random() < 0.14)
            front = [(l + b, lo + b), (r - b, lo + b + tilt), (r - b - chip * (i < last), hi - b - chip * 0.5 * (i < last) + tilt), (l + b, hi - b)]
            back = [(l, lo), (r, lo + tilt), (r, hi + tilt), (l, hi)]
            f, k = [R @ V(u, v, z) for u, v in front], [R @ V(u, v, z - b) for u, v in back]
            m.face(f, [tint(c, q) for q in (0.93, 0.93, 1.06, 1.06)], R @ Z)
            for e, (q, way) in enumerate(zip((0.7, 0.92, 1.3, 0.92), ((0, -1, 0.6), (1, 0, 0.6), (0, 1, 0.6), (-1, 0, 0.6)))):
                if e == 3 and i == 0:
                    continue  # The neighbouring side has already softened this corner.
                n = (e + 1) % 4
                m.face([k[e], k[n], f[n], f[e]], tint(c, q), R @ V(*way))
                if e % 2 == 0:
                    deep = R @ Z * (0.05 if corbel else 0.011)
                    m.face([k[e], k[n], k[n] - deep, k[e] - deep], tint(c, q * 0.75), R @ V(0, way[1], 0))


def slab(m, y, h, w, d):
    """The dark capstone, with a worn drip edge."""
    rows, tones = [], []
    ring = lambda u, v, c: [V(a, 0, b) for a, b in ((-u + c, v), (u - c, v), (u, v - c), (u, -v + c), (u - c, -v), (-u + c, -v), (-u, -v + c), (-u, v - c), (-u + c, v))]
    for inset, t, c in ((0.05, 0.0, 0.5), (0.014, 0.0, 0.6), (0.0, 0.14, 0.95), (0.0, 0.66, 1.0), (0.012, 0.86, 1.45), (0.03, 0.94, 1.3), (0.1, 1.0, 1.12), (0.19, 1.0, 1.0)):
        rows.append([p + Y * (y + h * t) for p in ring(w - inset, d - inset, 0.02)])
        tones.append([tint("57303d", c * (1 + 0.05 * sin(3 * i))) for i in range(9)])
    loft(m, rows, np.array(tones))


# Waterside and orchard


def oar():
    """A spruce oar lying on the ground: carved grip, leathered collar, and a painted blade with a coppered tip."""
    m = Soft(soft=46, ao=0.04, rough=0.6, paint=TownSheet())
    # It rests on the collar button and on the neck of the blade.
    lie = lambda x: 0.0594 + 0.0228 * (x - 0.455)
    a, b = V(-0.86, lie(-0.86), 0), V(1.225, lie(1.225), 0)
    d = unit(b - a)
    R = np.column_stack((Z, d, np.cross(Z, d)))
    prof = [(0.02, 0.0), (0.026, 0.05), (0.031, 0.16), (0.036, 0.4), (0.0405, 0.75), (0.043, 1.05), (0.043, 1.5), (0.041, 1.72), (0.036, 1.8), (0.0295, 1.832), (0.0285, 1.86), (0.031, 1.93), (0.032, 1.965), (0.029, 2.02), (0.0275, 2.04), (0.034, 2.052), (0.0375, 2.066), (0.035, 2.08), (0.022, 2.0865), (0.0, 2.0875)]
    turn(m, prof, 14, "7c4633", at=a, R=R, seed=2, wear=0.4)
    along = lambda x: a + d * (x - a[0]) / d[0]
    # Leather sleeve, sewn along the front, with a raised button to stop it slipping.
    hide = Turned([(0.044, 0.0), (0.0475, 0.003), (0.0485, 0.012), (0.0485, 0.148), (0.053, 0.151), (0.0578, 0.158), (0.0585, 0.172), (0.0578, 0.186), (0.052, 0.193), (0.0485, 0.196), (0.0485, 0.27), (0.0475, 0.279), (0.044, 0.282)])
    part = Mesh()

    def leather(q, s, p, n):
        c = ramp(n[..., 1], [(-1, "8f5a2c"), (0, "c0803f"), (1, "e0a55e")])
        return lay(c, "f0c07a", 0.45 * smooth(0.0535, 0.058, np.hypot(p[..., 0], p[..., 2]))) * (1 + 0.07 * mottle(p, 26, 4))[..., None]

    hide.draw(part, 16, leather)
    for i in range(14):
        y = 0.018 + i * 0.0188
        if 0.143 < y < 0.2:
            continue
        for k in (-1, 1):
            hide.stroke(part, [(0.62, hide.height(y)), (0.62 + 0.2 * k, hide.height(y + 0.009))], 0.0042, "5c3520", 0.0009, steps=1, taper=0.8)
    m.put(part, along(0.285), R)
    blade(m, lie)
    return finish(m, 0.118, cull=False, low=0.86, high=1.04, seed=3)


def blade(m, lie):
    """A narrow spooned blade with a spine running into the loom."""
    x = np.array([-0.66, -0.7, -0.75, -0.81, -0.87, -0.93, -1.0, -1.06, -1.105, -1.15, -1.18, -1.203, -1.217, -1.225])
    wide = np.array([0.016, 0.026, 0.041, 0.06, 0.076, 0.085, 0.0895, 0.09, 0.089, 0.0865, 0.082, 0.072, 0.056, 0.034])
    spine = np.interp(x, [-1.225, -1.12, -0.9, -0.76, -0.66], [0.004, 0.0065, 0.013, 0.021, 0.0285])
    edge = np.interp(x, [-1.225, -0.9, -0.74, -0.66], [0.0032, 0.0048, 0.0075, 0.009])
    # The tip curls up a little, so the blade grips the water.
    mid = lie(x) - 0.004 + 0.022 * np.clip((-x - 0.9) / 0.325, 0, 1) ** 2
    f = fibre(0.6, 0.18, 5.3)
    across = np.array([-1, -0.94, -0.55, -0.16, 0, 0.16, 0.55, 0.94, 1])
    rib = np.interp(np.abs(across), [0, 0.16, 0.55, 0.94, 1], [1, 0.86, 0.3, 0.05, 0.0])
    base, lit = "e29b49", "f7c276"

    def side(way):
        rows, tones, uv = [], [], []
        for i, u in enumerate(x):
            t = edge[i] + (spine[i] - edge[i]) * rib
            t = np.where(np.abs(across) == 1, edge[i] * 0.35, t)
            curl = 0.0035 * across**2 * np.clip((-u - 0.8) / 0.3, 0, 1)
            rows.append([V(u, mid[i] + way * h + c, w * wide[i]) for w, h, c in zip(across, t, curl)])
            c = np.array([rgb(q) for q in (lit, lit, base, base, lit, base, base, lit, lit)]) * (1.0 if way > 0 else 0.86)
            if u > -0.715:
                c = lay(c, "7c4633", smooth(-0.735, -0.7, np.full(9, u)))
            tones.append(c)
            uv.append(f(-0.66 - u, (across + 1) * 0.09))
        return np.array(rows), np.array(tones), np.array(uv)

    for way in (1, -1):
        rows, tones, uv = side(way)
        flip = slice(None, None, -way)
        loft(m, rows[:, flip], tones[:, flip], uv[:, flip])
    top, *_ = side(1)
    low, *_ = side(-1)
    rim = lay(np.array([rgb("ffcf87")] * len(x)), "7c4633", smooth(-0.8, -0.72, x))
    loft(m, [low[:, 0], top[:, 0]], np.array([rim, rim]))
    loft(m, [top[:, -1], low[:, -1]], np.array([rim, rim]))
    loft(m, [top[-1], low[-1]], "c27a50")
    # Painted chevrons and the copper tip follow the surface.
    def on(u, w, way, lift):
        r = np.array([[np.interp(-u, -x, side_rows[:, j, k]) for k in range(3)] for j in range(9)])
        return V(*[np.interp(w, across, r[:, k]) for k in range(3)]) + Y * way * lift

    for way in (1, -1):
        side_rows = top if way > 0 else low
        for at, thick, tone in ((-0.93, 0.03, "7d2f3f"), (-0.972, 0.012, "fbe6b4"), (-0.895, 0.012, "fbe6b4")):
            for w0, w1 in pairwise((-0.985, -0.55, -0.16, 0.0, 0.16, 0.55, 0.985)):
                q = [(at + 0.05 * abs(w0) - thick / 2, w0), (at + 0.05 * abs(w1) - thick / 2, w1), (at + 0.05 * abs(w1) + thick / 2, w1), (at + 0.05 * abs(w0) + thick / 2, w0)]
                m.face([on(u, w, way, 0.0014) for u, w in q], tint(tone, 1.0 if abs(w0 + w1) > 0.3 else 1.12), Y * way)
        for u0, u1 in ((-1.165, -1.18), (-1.18, -1.203), (-1.203, -1.217), (-1.217, -1.225)):
            for w0, w1 in pairwise((-1.0, -0.55, 0.0, 0.55, 1.0)):
                near, far = ("d99468", "a9583a") if u0 == -1.165 else (["a9583a", "b5633f", "9a4f35"][w0 > -0.6 and w1 < 0.6], "8f4a33")
                m.face([on(u, w, way, 0.0018) for u, w in ((u0, w0), (u0, w1), (u1, w1), (u1, w0))], [near, near, far, far], Y * way)
        for w in (-0.72, -0.28, 0.28, 0.72):
            stud(m, on(-1.175, w, way, 0.0018), Y * way, 0.0045, "e8b48a", n=6)


def bushel():
    """A splint basket: lapped slats between hoops, stapled, with a wire handle folded down each side."""
    m = Soft(soft=48, ao=0.07, rough=0.76, paint=TownSheet())
    rng, count = Random(6), 20
    wall = lambda y: 0.386 + 0.094 * (np.asarray(y) / 0.58) ** 0.9 + 0.014 * np.sin(np.asarray(y) / 0.58 * pi)
    level = [0.0, 0.05, 0.14, 0.25, 0.36, 0.47, 0.592]
    wood = ("8f583a", "7c4932", "9f6643", "865136", "a66d48")
    for i in range(count):
        # Every other slat laps over its neighbours.
        over, a0 = 0.0035 if i % 2 else -0.0025, (i + 0.5) * tau / count
        h = tau / count * (0.52 if i % 2 else 0.5)
        tone = tint(wood[(i * 3 + i // 5) % 5], rng.uniform(0.95, 1.06))
        f = fibre(0.6, 0.15, i * 1.3 + 0.4)
        cols = [(a0 - h, -0.001), (a0, 0.0035), (a0 + h, -0.001)]
        outer = [[V((wall(y) + over + o) * sin(a), y, (wall(y) + over + o) * cos(a)) for a, o in cols] for y in level]
        inner = [[V((wall(y) + over + o - 0.009) * sin(a), y, (wall(y) + over + o - 0.009) * cos(a)) for a, o in cols] for y in level]
        uv = [[f(y, (a - a0 + h) * 0.45) for a, _ in cols] for y in level]
        fade = np.array([[tone * (0.86 + 0.2 * y / 0.6) * q for q in (1.08, 0.98, 1.05)] for y in level])
        loft(m, outer, fade, uv)
        loft(m, [r[::-1] for r in inner], fade[:, ::-1] * np.linspace(0.6, 0.92, 7)[:, None, None], [u[::-1] for u in uv])
        for j, turn_ in ((0, 1), (-1, -1)):
            loft(m, [[r[j], q[j]][:: -turn_] for r, q in zip(outer, inner)], tint(tone, 1.2 if i % 2 else 0.6))
        loft(m, [outer[-1], inner[-1]], tint(tone, 1.25))
    deck(m, 0.384, 0.018, 0.044, (-0.25, -0.125, 0.004, 0.13, 0.256), "8a5438", rim=0.004, seed=5, n=30)
    # Hoops: outside at the foot and belly, and a broad pair that clasps the rim.
    n = 40
    bands = [
        ("cc8750", [(wall(0.022) + 0.002, 0.018), (wall(0.022) + 0.013, 0.02), (wall(0.07) + 0.014, 0.068), (wall(0.07) + 0.011, 0.074), (wall(0.07), 0.075)]),
        ("cc8750", [(wall(0.27) + 0.002, 0.27), (wall(0.27) + 0.0125, 0.272), (wall(0.32) + 0.0135, 0.318), (wall(0.32) + 0.0105, 0.324), (wall(0.32), 0.325)]),
        ("e8a45e", [(0.484, 0.512), (0.4965, 0.513), (0.5, 0.519), (0.5085, 0.588), (0.5075, 0.597), (0.502, 0.6), (0.4845, 0.6)]),
        ("e8a45e", [(0.4845, 0.6), (0.4705, 0.6), (0.465, 0.5955), (0.4625, 0.586), (0.4575, 0.536), (0.4605, 0.53), (0.472, 0.529)]),
    ]
    for b, (tone, prof) in enumerate(bands):
        f = fibre(0.8, 0.09, b + 3.3)
        ring = np.linspace(0, tau, n + 1) + 0.09 * min(b, 2)
        grid = [[V(r * sin(a), y, r * cos(a)) for a in ring] for r, y in prof]
        worn = [1.0 if 0 < k < len(prof) - 2 else 1.12 for k in range(len(prof))]
        inside = 0.86 if b == 3 else 1.0
        tones = [[tint(tone, w * inside * (0.96 + 0.05 * sin(5 * a + b))) for a in ring] for w in worn]
        uv = [[f(0.8 * abs((a / tau * 3) % 2 - 1), k * 0.012) for a in ring] for k in range(len(prof))]
        loft(m, grid, np.array(tones), np.array(uv))
        if b == 3:
            continue
        # The hoop overlaps itself, and staples hold it to the slats.
        y0, y1 = prof[1][1], prof[-3][1] if b == 2 else prof[-2][1]
        skin = lambda y, o: np.interp(y, [h for _, h in prof[1:-2]], [r for r, _ in prof[1:-2]]) + o
        a = np.linspace(0.62 - 0.45 * b, 0.86 - 0.45 * b, 4)
        lap = [[V(skin(y, o) * sin(q), y, skin(y, o) * cos(q)) for q in a] for y, o in ((y0 + 0.001, 0.0005), (y0 + 0.002, 0.0055), (y1 - 0.003, 0.0055), (y1 - 0.001, 0.0005))]
        loft(m, lap, np.array([[tint(tone, k)] * 4 for k in (0.8, 1.05, 1.08, 1.2)]), [[f(j * 0.06, k * 0.015) for j in range(4)] for k in range(4)])
        for i in range(10):
            q = (i + 0.5) * tau / 10 + 0.05
            mid = (y0 + y1) / 2 + (0.008 if i % 2 else -0.008)
            out = V(sin(q), 0, cos(q))
            m.box(out * skin(mid, 0.0012) + Y * mid, (0.0042, 0.026, 0.004), "565560", R=rot(np.degrees(q)) @ rot(8 if i % 2 else -8, Z), skip="z")
    for s in (-1, 1):
        # Wire bails with turned grips.
        eye = [V(s * 0.507, 0.553, k * 0.115) for k in (-1, 1)]
        low = [V(s * 0.506, 0.415, k * 0.062) for k in (-1, 1)]
        wire = catmull([eye[0] + V(s * 0.012, 0.004, 0), V(s * 0.524, 0.52, -0.112), V(s * 0.515, 0.452, -0.092), low[0], V(s * 0.506, 0.41, 0), low[1], V(s * 0.515, 0.452, 0.092), V(s * 0.524, 0.52, 0.112), eye[1] + V(s * 0.012, 0.004, 0)], 3)
        m.pipe(wire, 0.0046, IRON[0], 6)
        for e in eye:
            m.pipe([e + V(-s * 0.003, 0.012, 0), e + V(s * 0.013, 0.01, 0), e + V(s * 0.015, -0.002, 0), e + V(-s * 0.003, -0.006, 0)], 0.0042, IRON[1], 5)
        turn(m, [(0.0, 0.0), (0.0125, 0.0), (0.0155, 0.004), (0.0165, 0.012), (0.0145, 0.02), (0.0165, 0.03), (0.0178, 0.056), (0.0165, 0.082), (0.0145, 0.092), (0.0165, 0.1), (0.0155, 0.108), (0.0125, 0.112), (0.0, 0.112)], 12, "d99a50", at=(s * 0.506, 0.4115, -0.056), R=np.column_stack((X, Z, -Y)), seed=7, wear=0.35)
    return finish(m, 0.6, low=0.84, seed=2)


# Brass, paper and pencils


def gild(part, tones=BRASS, light=(-0.3, 0.8, 0.52), soft=50):
    """Paint warm brass by the way each surface turns. It stays a painted finish, with no reflections."""
    lit, base, dark = tones
    twin = Mesh()
    twin.faces = [(p, c, uv, None, n, None) for p, c, uv, _, n, _ in part.faces]
    soften(twin, soft)
    for (_, c, *_), (_, _, _, w, _, _) in zip(part.faces, twin.faces):
        k = w @ unit(V(*light))
        c[:] = np.clip(ramp(k, [(-0.7, tint(dark, 0.72)), (-0.1, dark), (0.38, base), (0.86, lit), (1.0, "ffdd8c")]) * c / 255, 0, 255)
    return part


def pill(w, h, r, z, at=(0, 0), k=5):
    """A round-cornered rectangle, anticlockwise from the lower right."""
    out = []
    for cx, cy, a in ((w - r, -h + r, -pi / 2), (w - r, h - r, 0), (-w + r, h - r, pi / 2), (-w + r, -h + r, pi)):
        out += [V(at[0] + cx + r * cos(a + t), at[1] + cy + r * sin(a + t), z) for t in np.linspace(0, pi / 2, k)]
    return np.array([*out, out[0]])


def letter_plate():
    """A cast brass plate round a dark opening, and a sprung flap embossed with an envelope."""
    m = Soft(soft=46, ao=0.014, rough=0.46)
    mid = (0, 0.047)
    part = Mesh()
    rows = [pill(0.196 - i, 0.047 - i, max(0.012 - i * 0.6, 0.003), z, mid) for i, z in ((0, -0.03), (0, -0.0175), (0.0014, -0.0145), (0.0045, -0.013), (0.0085, -0.0128), (0.0095, -0.0105), (0.012, -0.009), (0.0145, -0.0105), (0.0155, -0.0128))]
    rows += [pill(0.158 + i, 0.0275 + i, 0.004, z, (0, 0.0465)) for i, z in ((0.0035, -0.0128), (0.002, -0.0112), (0.0, -0.0118), (0.0, -0.0145))]
    worn = (0.9, 0.96, 1.05, 1.0, 0.84, 0.86, 1.08, 0.84, 0.74, 0.74, 1.06, 0.92, 0.7)
    loft(part, rows, np.array([[tint("ffffff", k)] * 21 for k in worn]))
    gild(part)
    m.put(part)
    m.face(rows[0][:-1], "b07a34", -Z)
    loft(m, [pill(0.158, 0.0275, 0.004, z, (0, 0.0465)) for z in (-0.0145, -0.0262)], np.array([[rgb("7a4f2c")] * 21, [rgb("33241f")] * 21]))
    m.face(pill(0.158, 0.0275, 0.004, -0.0262, (0, 0.0465))[:-1], "33241f", Z)
    # The flap hangs from its pin and stands a little open.
    hinge, tilt = V(0, 0.0775, -0.0045), np.radians(24)
    down, out = V(0, -cos(tilt), sin(tilt)), V(0, sin(tilt), cos(tilt))
    at = lambda x, s_, t: hinge + X * x + down * s_ + out * t
    arc = lambda s_, t, r, a0, a1, k: [(s_ + r * sin(a), t + r * cos(a)) for a in np.linspace(a0, a1, k)]
    # Section from the back of the barrel, over the front, round the rolled lip and up behind.
    sec = [*arc(0, 0, 0.0052, -2.6, 0.5, 6), (0.0075, 0.0026), (0.0105, 0.0026), (0.0118, 0.0042), (0.042, 0.0042), (0.0435, 0.0026), (0.0455, 0.0026), *arc(0.0502, 0.0018, 0.0046, -0.6, 3.9, 8), (0.0462, -0.0012), (0.006, -0.0012)]
    sec.append(sec[0])
    xs = [-0.151, -0.1495, -0.1, -0.05, 0.05, 0.1, 0.1495, 0.151]
    part = Mesh()
    # Darker under the barrel, brightest along the lip that hands polish.
    glow = [float(np.interp(a, [-0.005, 0.0, 0.0105, 0.012, 0.04, 0.0425, 0.046, 0.055], [0.94, 1.0, 0.72, 0.84, 0.98, 0.8, 0.86, 1.08])) for a, _ in sec]
    loft(part, [[at(x * (0.994 if k in (0, 7) else 1), a, b) for k, x in enumerate(xs)] for a, b in sec][::-1], np.array([[tint("ffffff", g * (1.04 if k in (3, 4) else 0.94 if k in (0, 1, 6, 7) else 1.0)) for k in range(8)] for g in glow][::-1]))
    for x, way in ((xs[0] * 0.994, -X), (xs[-1] * 0.994, X)):
        for ring in ((*range(6), 21), (21, 5, 6, 7), (21, 7, 8, 9), (21, 9, 10, 11, 20), (20, 11, 12, 19), range(12, 20)):
            part.face([at(x, *sec[k]) for k in ring], "ffffff", way)
    # Finger pull: a scalloped tongue on the lip.
    tongue = [(-0.021, 0.0), (-0.0185, 0.0055), (-0.012, 0.0085), (0.0, 0.0098), (0.012, 0.0085), (0.0185, 0.0055), (0.021, 0.0)]
    front = [at(x, 0.0515 + d, 0.0058 + 0.12 * d) for x, d in tongue]
    back = [p - out * 0.0032 for p in front]
    part.face(front[::-1], "ffffff", out)
    part.face(back, "ffffff", -out)
    for (p, q), (r, t) in zip(pairwise(front), pairwise(back)):
        part.face([p, q, t, r], "ffffff", down)
    # Envelope, embossed as fine ridges.
    c0, c1, r0, r1 = -0.029, 0.029, 0.0145, 0.0395
    for (x0, s0), (x1, s1) in (((c0, r0), (c1, r0)), ((c1, r0), (c1, r1)), ((c1, r1), (c0, r1)), ((c0, r1), (c0, r0)), ((c0, r0), (0.0, 0.0285)), ((0.0, 0.0285), (c1, r0)), ((c0, r1), (-0.0095, 0.0245)), ((c1, r1), (0.0095, 0.0245))):
        p, q = at(x0, s0, 0.0042), at(x1, s1, 0.0042)
        side = unit(np.cross(out, q - p)) * 0.00125
        crest = out * 0.0013
        part.face([p - side, q - side, q + crest], "ffffff", out - side * 400)
        part.face([p - side, q + crest, p + crest], "ffffff", out - side * 400)
        part.face([p + side, p + crest, q + crest], "ffffff", out + side * 400)
        part.face([p + side, q + crest, q + side], "ffffff", out + side * 400)
    gild(part, soft=40)
    m.put(part)
    # Paint on the flap: the envelope's paper, a scribed border, and two brushed lights.
    flap = lambda pts, tones: m.face([at(x, d, 0.0045) for x, d in pts], tones, out, norm=out)
    flap([(c0, r0), (c0, r1), (c1, r1), (c1, r0)], ["e9ab4c", "f3c064", "f3c064", "e9ab4c"])
    w, r0, r1 = 0.00055, 0.0148, 0.0392
    for x0, x1 in ((-0.143, -0.034), (0.034, 0.143)):
        for a0, b0, a1, b1 in ((x0, r0, x1, r0), (x0, r1, x1, r1), (x0, r0, x0, r1), (x1, r0, x1, r1)):
            flap([(a0 - w, b0 - w), (a1 + w, b0 - w), (a1 + w, b1 + w), (a0 - w, b1 + w)], "a86d2c")
    for x, w in ((-0.112, 0.011), (-0.093, 0.0045), (0.088, 0.011), (0.107, 0.0045)):
        flap([(x + 0.012, 0.0162), (x, 0.0378), (x + w, 0.0378), (x + w + 0.012, 0.0162)], ["efb455", "f7cb72", "f7cb72", "efb455"])
    for s_ in (-1, 1):
        # Knuckles at each end of the pin, a coil spring, and a slotted screw.
        coil = [(0.0, 0.0), (0.0034, 0.0)]
        for k in range(5):
            coil += [(0.0049, 0.0009 + 0.0022 * k), (0.0036, 0.002 + 0.0022 * k)]
        coil += [(0.0062, 0.0115), (0.0066, 0.0125), (0.0066, 0.0185), (0.0056, 0.0198), (0.0, 0.02)]
        part = Mesh()
        part.lathe(V(0, 0, 0), coil, 10, "ffffff", axis=X, caps=False)
        gild(part, soft=36)
        m.put(part, hinge + X * 0.1512 * s_, np.diag([s_, 1.0, 1.0]))
        lug = Mesh()
        lug.box((s_ * 0.1675, 0.0775, -0.0092), (0.0085, 0.0125, 0.0085), "ffffff", b=0.0015)
        gild(lug)
        m.put(lug)
        screw, x = Mesh(), s_ * 0.1735
        screw.lathe(V(0, 0, 0), [(0.0098, -0.0005), (0.0094, 0.0011), (0.0082, 0.0006)], 14, "ffffff", axis=Z, caps=False)
        screw.lathe(V(0, 0, 0), [(0.0082, -0.0008), (0.0079, 0.0012), (0.0062, 0.0026), (0.0, 0.0032)], 14, "f4e6cc", axis=Z, caps=False)
        gild(screw)
        m.put(screw, V(x, 0.0405, -0.0126))
        turn_ = rot(24 * s_ + 12, Z)
        m.face([V(x, 0.0405, -0.0089) + turn_ @ V(a, b, -0.0004 * (abs(a) > 0.004)) for a, b in ((-0.0066, -0.0011), (0.0, -0.0011), (0.0066, -0.0011), (0.0066, 0.0011), (0.0, 0.0011), (-0.0066, 0.0011))], "6b4424", Z, norm=Z)
    return settle(m, 0.094, low=0.9, high=1.03, scale=24, amount=0.045, seed=5)


def ledger():
    """A thick ledger lying open: leather boards, brass corners, faintly ruled leaves and a ribbon in the gutter."""
    m = Soft(soft=50, ao=0.05, rough=0.78)
    red, gold = "b8302c", "f0bd62"
    for s in (-1, 1):
        # Board with a turned-in edge. Points run anticlockwise seen from above.
        def edge(i, y, s=s):
            x0, x1, z, r = 0.012 + i, 0.828 - i, 0.52 - i, max(0.034 - i * 0.5, 0.008)
            q = [(x0, -z), (x0, z), (x1 - 0.2, z)]
            q += [(x1 - r + r * sin(t), z - r + r * cos(t)) for t in np.linspace(0, pi / 2, 5)] + [(x1, 0.15), (x1, -0.15)]
            q += [(x1 - r + r * cos(t), -z + r - r * sin(t)) for t in np.linspace(0, pi / 2, 5)] + [(x1 - 0.2, -z), (x0, -z)]
            return [V(s * x, y, z_) for x, z_ in q][::s]

        prof = ((0.016, 0.0, 0.5), (0.003, 0.003, 0.66), (0.0, 0.012, 0.8), (0.0, 0.034, 1.0), (0.004, 0.043, 1.26), (0.013, 0.046, 1.12), (0.075, 0.046, 0.92))
        loft(m, [edge(i, y) for i, y, _ in prof], np.array([[tint(red, k)] * 17 for *_, k in prof]))
        fan(m, edge(0.016, 0.0)[:-1], tint(red, 0.45), -Y)
        for a, b in ((0.021, 0.0245), (0.028, 0.0295)):
            loft(m, [edge(a, 0.0471), edge(b, 0.0471)], gold, way=Y, paint=True)
        for e in (-1, 1):
            # Brass cap over each outer corner.
            o, r = V(s * 0.828, 0, e * 0.52), 0.034
            c = o - V(s * r, 0, e * r)
            arc = [c + V(s * sin(t), 0, e * cos(t)) * r for t in np.linspace(0, pi / 2, 5)]
            path = [o - V(s * 0.125, 0, 0), *arc, o - V(0, 0, e * 0.125)]
            out = [V(0, 0, e), *[V(s * sin(t), 0, e * cos(t)) for t in np.linspace(0, pi / 2, 5)], V(s, 0, 0)]
            hyp = [path[0] + (path[-1] - path[0]) * t for t in np.linspace(0, 1, 7)]
            cap = [[p + n * 0.0035 + Y * 0.002 for p, n in zip(path, out)], [p + n * 0.0035 + Y * 0.039 for p, n in zip(path, out)], [p - n * 0.003 + Y * 0.0495 for p, n in zip(path, out)], [h * 0.35 + p * 0.65 + Y * 0.0495 for h, p in zip(hyp, path)], [h + Y * 0.0495 for h in hyp]]
            part = Mesh()
            loft(part, [r[:: s * e] for r in cap], "ffffff")
            gild(part, light=(-0.3, 0.85, 0.4))
            m.put(part)
            stud(m, o - V(s * 0.032, -0.0495, e * 0.032), Y, 0.0072, "d9a548", n=8)
    # Rounded spine between the boards.
    loft(m, [[V(x, y, z) for z in (0.518, -0.518)] for x, y in ((-0.06, 0.044), (-0.035, 0.05), (0.0, 0.052), (0.035, 0.05), (0.06, 0.044))], np.array([[tint(red, k)] * 2 for k in (0.86, 1.0, 1.12, 1.0, 0.86)]), way=Y)
    for z, way in ((0.518, 1), (-0.518, -1)):
        m.face([V(x, y, z) for x, y in ((-0.06, 0.001), (0.06, 0.001), (0.06, 0.044), (0.035, 0.05), (0.0, 0.052), (-0.035, 0.05), (-0.06, 0.044))], tint(red, 0.86), Z * way)
    leaves(m)
    loft(m, [[V(x, 0.114, z) for z in (-0.4805, 0.4805)] for x in (-0.006, 0.006)], "8f6638", way=Y)
    for z in (-0.4805, 0.4805):
        m.face([V(-0.006, 0.05, z), V(0.006, 0.05, z), V(0.006, 0.114, z), V(-0.006, 0.114, z)], "a97c48", Z * z)
    # The ribbon lies in the gutter and runs out over the tail.
    path = catmull([V(0.002, 0.118, -0.476), V(0.0, 0.124, -0.3), V(0.003, 0.124, 0.0), V(-0.001, 0.124, 0.3), V(0.004, 0.126, 0.45), V(0.009, 0.117, 0.492), V(0.013, 0.07, 0.507), V(0.019, 0.053, 0.527), V(0.025, 0.012, 0.539), V(0.031, 0.004, 0.556), V(0.04, 0.005, 0.578)], 2)
    t = np.linspace(0, 1, len(path))
    blue = ramp(0.5 + 0.5 * np.sin(t * 17 + 1), [(0, "173f97"), (0.6, "2457c4"), (1, "5c88e4")])
    wide = 0.021
    along = np.gradient(path, axis=0)
    grid = []
    for p, d in zip(path, along):
        n = unit(np.cross(d, X))
        n = n if n[1] > 0 or (abs(n[1]) < 0.3 and n[2] > 0) else -n
        grid.append([p - X * wide, p - n * 0.003, p + X * wide])
    grid[-1][0], grid[-1][2] = grid[-1][0] + Z * 0.014, grid[-1][2] + Z * 0.012
    tones = [[tint(c, 1.18), c, tint(c, 1.18)] for c in blue]
    loft(m, grid, np.array(tones), way=Y + Z * 0.5)
    loft(m, [[q - Y * 0.0012 for q in g] for g in grid], np.array(tones) * 0.7, way=-Y - Z * 0.5)
    return settle(m, 0.23, low=0.92, high=1.03, scale=4, amount=0.03, seed=3)


def leaves(m):
    """Two swelling blocks of paper, their edges layered, with one leaf lifting at the corner."""
    rim, depth = [(0.004, 0.115), (0.018, 0.15), (0.05, 0.194), (0.115, 0.2175), (0.23, 0.2215), (0.4, 0.213), (0.58, 0.198), (0.71, 0.184), (0.772, 0.176)], 0.481
    top = catmull([(x, y, 0) for x, y in rim], 2)[:, :2]
    paper, warm, deep = "fbe9bd", "efcf8f", "cda768"
    zs = np.array([-depth, -0.462, -0.2, 0.2, 0.462, depth])
    fore = [(0.7765, 0.166), (0.778, 0.14), (0.781, 0.1), (0.785, 0.064), (0.789, 0.047)]
    for s in (-1, 1):
        rows = [[V(s * x, y - 0.0025 * (abs(z) > 0.47), z) for z in zs] for x, y in top]
        shade = ramp(top[:, 0], [(0.004, "a97c48"), (0.03, "d9b678"), (0.09, "f3dda9"), (0.24, paper), (0.55, "fdefca"), (0.772, "f6dfa8")])
        tones = np.array([[lay(c, warm, 0.55 * (abs(z) > 0.45)) for z in zs] for c in shade])
        loft(m, rows, tones, way=Y)
        # Fore-edge, then head and tail.
        side = [(top[-1][0], top[-1][1]), *fore]
        loft(m, [[V(s * x, y - 0.0025 * (i == 0 and abs(z) > 0.47), z) for z in zs] for i, (x, y) in enumerate(side)], np.array([[tint(warm, k)] * 6 for k in (1.06, 1.0, 0.95, 0.9, 0.82, 0.7)]), way=X * s)
        foot = np.interp(top[:, 0], [0.004, 0.06, 0.1, 0.78], [0.056, 0.05, 0.047, 0.047])
        for z, way in ((depth, 1), (-depth, -1)):

            def line(t, lift):
                out = []
                for (x, y), f in zip(top, foot):
                    h = f + (y - 0.0025 - f) * t
                    # Towards the fore-edge the leaves lean out with it.
                    lean = np.interp(h, [q[1] for q in side[::-1]], [q[0] for q in side[::-1]]) - side[0][0]
                    out.append(V(s * (x + lean * np.clip((x - 0.6) / 0.172, 0, 1)), h, z + way * lift))
                return out

            # These heights are the fore-edge's own, so the two faces share their corner.
            layers = [*((h - 0.047) / 0.1265 for _, h in fore[::-1]), 1.0]
            loft(m, [line(t, 0.0) for t in layers], np.array([[tint(warm, 0.7 + 0.3 * t) * (0.82 + 0.18 * min(1, x / 0.06)) for x, _ in top] for t in layers]), way=Z * way)
            for i, t in enumerate((0.14, 0.27, 0.41, 0.53, 0.66, 0.78, 0.9)):
                w = 0.0085 if i % 3 else 0.013
                loft(m, [line(t - w, 0.0009)[1::2], line(t + w, 0.0009)[1::2]], tint(deep, 1.0 + 0.12 * (i % 2)), way=Z * way, paint=True)
        for i, t in enumerate((0.13, 0.27, 0.4, 0.55, 0.68, 0.82)):
            y = 0.047 + (0.172 - 0.047) * t
            x = np.interp(y, [q[1] for q in side[::-1]], [q[0] for q in side[::-1]]) + 0.0009
            w = 0.0011 if i % 3 else 0.0016
            q = [V(s * x, y - w, -depth * 0.995), V(s * x, y - w, depth * 0.995), V(s * x, y + w, depth * 0.995), V(s * x, y + w, -depth * 0.995)]
            m.face(q, tint(deep, 1.0 + 0.12 * (i % 2)), X * s, norm=X * s)
    # The top leaf on the right has come away and curls at its outer corner.
    u = np.array([0.0, 0.06, 0.16, 0.3, 0.46, 0.6, 0.7, 0.79, 0.87, 0.94, 1.0])
    v = np.array([0.0, 0.3, 0.55, 0.68, 0.79, 0.88, 0.95, 1.0])

    def leaf_at(a, b, lift=0.0):
        x = 0.03 + 0.744 * a
        y = np.interp(x, top[:, 0], top[:, 1]) + 0.0015 + 0.0045 * smooth(0, 0.3, a)
        # The corner rolls up about a diagonal line, on a wide even curve.
        far = max(0.0, (0.744 * a + 0.95 * b) / 2**0.5 - 0.955)
        rise, back = 0.62 * (1 - cos(far / 0.62)), (far - 0.62 * sin(far / 0.62)) / 2**0.5
        return V(x - back, y + rise + lift, -0.472 + 0.95 * b - back)

    grid = np.array([[leaf_at(a, b) for b in v] for a in u])
    c = np.array([[lay(rgb(paper), warm, 0.5 * (b in (0.0, 1.0)) + 0.6 * smooth(0.14, 0.0, a) + 0.3 * (a == 1.0)) * (1 + 0.03 * k * a) for b, k in zip(v, np.interp(v, [0.5, 1.0], [0, 1]))] for a in u])
    loft(m, grid, c, way=Y)
    loft(m, grid - Y * 0.0012, c * 0.84, way=-Y)
    # Faint rules, with a double line at the head. They bend where the paper below them bends.
    loose = lambda a, b: np.array([np.interp(b, v, [np.interp(a, u, grid[:, j, k]) for j in range(len(v))]) for k in range(3)])
    bound = lambda a, b: V(-(0.03 + 0.744 * a), np.interp(0.03 + 0.744 * a, top[:, 0], top[:, 1]), -0.472 + 0.95 * b)
    for page, stops in ((loose, u), (bound, (top[:, 0] - 0.03) / 0.744)):
        for i in range(15):
            b = 0.095 + 0.058 * i
            xs = np.r_[0.075, stops[(stops > 0.09) & (stops < 0.94)], 0.95]
            for off in (0.0, 0.0085) if i == 0 else (0.0,):
                near, far = ([page(a, b + off + q) + Y * 0.0017 for a in xs] for q in (0.0015, -0.0015))
                loft(m, [near, far], "c98f86" if i == 0 else "a9bcae", way=Y, paint=True)


PENCILS = (("c2562f", "f0b04c"), ("e6a23a", "2f6f6b"), ("2f7771", "f0c878"))


def pencils():
    """Three sharpened pencils that lean together, points up."""
    m = Soft(soft=34, ao=0.004, rough=0.5)
    stand = (((0.0142, 0.0022, -0.0282), (-0.0166, 0.1945, 0.0416)), ((0.0117, 0.0021, -0.0141), (-0.0012, 0.1945, 0.0232)), ((0.0098, 0.0021, 0.0005), (0.0124, 0.1843, -0.0412)))
    for i, ((foot, tip), (coat, band)) in enumerate(zip(stand, PENCILS)):
        foot, tip = V(*foot), V(*tip)
        d, length = unit(tip - foot), np.linalg.norm(tip - foot)
        u = unit(np.cross(d, X + Z * 0.3))
        part, r, cut = Mesh(), 0.0044, length - 0.029
        # Twelve columns: six flats with narrow worn arrises between them.
        a = np.array([k * pi / 3 + e for k in range(8) for e in (-0.11, 0.11)])[1:14]
        ring = lambda y, q: [V(q * sin(t), y, q * cos(t)) for t in a]
        body = ((0.022, 0.94), (0.05, 1.0), (0.11, 1.03), (cut - 0.002, 1.06))
        loft(part, [ring(y, r) for y, _ in body], np.array([[tint(coat, k * (1.24 if j % 2 else 1.0)) for j in range(13)] for _, k in body]))
        # Shaved wood. The lacquer ends in scallops, higher along each flat.
        t = np.linspace(a[0], a[0] + tau, 25)
        disc = lambda y, k: [V(r * k * sin(q), y, r * k * cos(q)) for q in t]
        edge = [p + Y * 0.0028 * abs(sin(3 * (q - a[0]))) for p, q in zip(disc(cut, 0.97), t)]
        loft(part, [disc(cut - 0.0035, 1.0), edge], np.array([[tint(coat, 1.06)] * 25, [tint(coat, 1.2)] * 25]))
        loft(part, [edge, disc(cut + 0.0045, 0.86), disc(length - 0.0085, 0.31)], np.array([[tint(k, 1 + 0.07 * sin(5 * q)) for q in t] for k in ("e0ab6c", "eebf85", "d9a368")]))
        lead = ((length - 0.0085, 0.31, "4a4a55"), (length - 0.0082, 0.3, "4a4a55"), (length - 0.0012, 0.07, "6d6d7a"), (length, 0.0, "5a5a66"))
        loft(part, [disc(y, k) for y, k, _ in lead], np.array([[rgb(c)] * 25 for *_, c in lead]))
        # Brass ferrule with a rubber, or a dipped end.
        prof, tone = ([(0.0, 0.0), (0.0036, 0.0), (0.0043, 0.0007), (0.0044, 0.0092)], "d9828a") if i != 2 else ([(0.0, 0.0), (0.0038, 0.0), (0.0046, 0.0009), (0.0046, 0.0223), (0.0036, 0.0227)], band)
        part.lathe(V(0, 0, 0), prof, 12, tone, caps=False)
        if i != 2:
            sleeve = Mesh()
            sleeve.lathe(V(0, 0, 0), [(0.0046, 0.0088), (0.0049, 0.0092), (0.0049, 0.0112), (0.0045, 0.0118), (0.0045, 0.0126), (0.0049, 0.0132), (0.0049, 0.0146), (0.0045, 0.0152), (0.0045, 0.016), (0.0049, 0.0166), (0.0049, 0.0222), (0.0046, 0.0228), (0.0035, 0.0229)], 12, "ffffff", caps=False)
            gild(sleeve, light=(-0.4, 0.3, 0.85), soft=30)
            part.put(sleeve)
        for y in (0.0285, 0.0325):
            loft(part, [ring(y - 0.0002, r), ring(y, r * 1.04), ring(y + 0.0018, r * 1.04), ring(y + 0.002, r)], tint(band, 1.05))
        m.put(part, foot, np.column_stack((u, d, np.cross(u, d))))
    return settle(m, 0.195, low=0.86, high=1.06, scale=60, amount=0.03, seed=2)


# Cloth


def runner():
    """A woven runner lying on a table and falling over its edge in soft folds, with a fringe at each end."""
    m = Soft(soft=80, ao=0.05, rough=0.92)
    base, lit, dark, cream = "146f66", "2f8f83", "0c4a46", "f3dba4"
    flat, bend = 1.186, 0.028 * pi / 2
    total = flat + bend + 0.689

    def cloth(u, d, lift=0.0):
        """Point and normal at u across the cloth and d along it, measured from the back hem."""

        def at(u, d):
            f = max(0.0, d - flat - bend)
            k = smooth(0.0, 0.62, f)
            if d < flat:
                y, z = 0.757, -0.62 + d
            elif d < flat + bend:
                a = (d - flat) / 0.028
                y, z = 0.729 + 0.028 * cos(a), 0.566 + 0.028 * sin(a)
            else:
                y, z = 0.729 - f, 0.594
            wave = 0.55 * sin(9.6 * u + 0.5) + 0.3 * sin(16.5 * u + 2.1) + 0.15 * sin(4.1 * u - 1)
            z += k * (0.029 * wave + 0.012)
            # The folds begin as gentle swells on the table.
            near = smooth(flat - 0.3, flat + bend, d) * (1 - smooth(0, 0.2, f))
            y += (0.0035 * near * wave + 0.0022 * sin(5 * d + 3 * u) * sin(3.1 * d - 4 * u) + 0.0018 * (abs(u) > 0.97)) * (d < flat + bend)
            x = u * (0.418 - 0.012 * k) + 0.004 * sin(7 * d + 1.5 * u) * (0.4 + k)
            return V(x, y, z)

        p = at(u, d)
        n = unit(np.cross(at(u, d + 2e-3) - at(u, d - 2e-3), at(u + 2e-3, d) - at(u - 2e-3, d)))
        return p + n * lift, n

    us = np.array([-1, -0.955, *np.linspace(-0.86, 0.86, 21), 0.955, 1])
    ds = np.r_[0, 0.02, np.linspace(0.12, flat - 0.12, 7), flat - 0.04, flat, flat + bend * 0.33, flat + bend * 0.67, flat + bend, flat + bend + np.array([0.04, 0.1, 0.17, 0.25, 0.33, 0.41, 0.49, 0.57, 0.63, 0.669, 0.689])]
    grid = [[cloth(u, d) for u in us] for d in ds]
    p, n = (np.array([[q[k] for q in r] for r in grid]) for k in (0, 1))
    c = np.empty_like(p)
    for i, d in enumerate(ds):
        for j, u in enumerate(us):
            fold = np.clip(0.5 + 9.0 * (p[i, j, 2] - 0.606), -0.2, 1) if d > flat + bend else 0.5 + 0.5 * n[i, j][1] ** 8 - 0.3
            q = ramp(fold, [(0, dark), (0.45, base), (1, lit)])
            hem = abs(u) > 0.94 or d < 0.03 or d > total - 0.025
            c[i, j] = lay(q, lit, 0.32) if hem else q
    c = c * (1 + 0.05 * mottle(p, 9, 4))[..., None]
    loft(m, p, c, way=Y + Z)
    under = p - n * 0.0075
    loft(m, under, c * 0.66, way=-Y - Z)
    for j, side in ((0, -X), (-1, X)):
        loft(m, np.stack([under[:, j], p[:, j]], axis=1), np.stack([c[:, j] * 0.8, c[:, j] * 1.14], axis=1), way=side)
    for i, side in ((0, -Z), (-1, -Y)):
        loft(m, [under[i], p[i]], tint(lit, 0.9), way=side)

    def band(d0, d1, u0, u1, tone, across):
        """A woven stripe that follows the cloth."""
        if across:
            uu = us[(us > u0 + 0.01) & (us < u1 - 0.01)]
            uu = np.r_[u0, uu, u1]
            rows = [[cloth(u, d, 0.0016)[0] for u in uu] for d in (d0, d1)]
        else:
            dd = ds[(ds > d0 + 0.01) & (ds < d1 - 0.01)]
            dd = np.r_[d0, dd, d1]
            rows = [[cloth(u, d, 0.0016)[0] for u in (u0, u1)] for d in dd]
        rows = np.array(rows)
        t = np.array([[rgb(tone) * (0.94 + 0.1 * np.clip(9 * (q[2] - 0.6), -0.8, 1) * (q[1] < 0.72)) for q in r] for r in rows])
        loft(m, rows, t, way=Y + Z, paint=True)

    for s in (-1, 1):
        for a, b, tone in ((0.8, 0.852, cream), (0.745, 0.76, "e3b65c")):
            band(0.05, total - 0.045, *sorted((s * a, s * b)), tone, False)
    for start, way in ((0.05, 1), (total - 0.05, -1)):
        for a, b, tone in ((0.0, 0.014, "e3b65c"), (0.026, 0.05, cream), (0.158, 0.182, cream), (0.194, 0.206, "e3b65c")):
            band(*sorted((start + way * a, start + way * b)), -0.735, 0.735, tone, True)
        for k in range(9):
            # Lozenges between the stripes, each with a dark heart.
            u, d = (k - 4) * 0.158, start + way * 0.104
            for size, tone, lift in ((1.0, cream if k % 2 == 0 else "e3b65c", 0.0018), (0.42, "8c3348", 0.0026)):
                hub, w = cloth(u, d, lift)
                tips = [cloth(u + a * size, d + b * size, lift) for a, b in ((0.062, 0), (0, 0.041), (-0.062, 0), (0, -0.041))]
                for (q0, n0), (q1, n1) in pairwise([*tips, tips[0]]):
                    m.face([hub, q0, q1], tone, w, norm=[w, n0, n1] if np.cross(q0 - hub, q1 - hub) @ w > 0 else [w, n1, n0])
    fringe(m, cloth, total)
    return settle(m, 0.76, low=0.9, high=1.02, scale=6, amount=0.03, seed=2)


def fringe(m, cloth, total):
    """Knotted tassels along both ends."""
    rng, count = Random(7), 30
    for d, way in ((total, 1), (0.0, -1)):
        for i in range(count):
            u = (i + 0.5) / count * 1.96 - 0.98
            (a, _), wide = cloth(u, d, -0.0035), 0.0095
            tone = tint("f3dba4" if i % 3 else "e3b65c", rng.uniform(0.9, 1.06))
            fall = V(rng.uniform(-0.006, 0.006), -0.0385, rng.uniform(0.0, 0.006)) if way > 0 else V(rng.uniform(-0.006, 0.006), 0, -0.036)
            side = X * wide / 2
            thick = (Z if way > 0 else Y) * 0.0034
            knot_, end = a + fall * 0.24, a + fall
            if way < 0:
                knot_, end = knot_ * V(1, 0, 1) + Y * 0.7535, end * V(1, 0, 1) + Y * 0.7515
            else:
                end[1] = 0.0012
            rings_ = [(a, 0.55, 0.8), (knot_, 0.95, 1.12), (knot_ + (end - knot_) * 0.16, 0.6, 0.72), (end, 1.0, 1.0)]
            rows = [[q + side * w, q + thick * w, q - side * w, q - thick * w, q + side * w] for q, w, _ in rings_]
            loft(m, [r[::way] for r in rows], np.array([[tint(tone, k * e) for e in (0.86, 1.08, 0.86, 0.7, 0.86)][::way] for *_, k in rings_]))


def linen(tones, stripes, sprig, leaf):
    """A tea towel folded in three. Each fold shows its round nose at the front and two edges at the sides."""
    base, lit, dark = tones
    m = Soft(soft=70, ao=0.012, rough=0.95)
    n = 44
    t = np.arange(n + 1) * tau / n
    # Superellipse outline, seen from above. The nose of every fold faces +Z.
    sx, sz = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.34, np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.34
    nose = smooth(0.55, 0.95, sz) * smooth(1.0, 0.86, np.abs(sx) * (sz < 0.97))
    folds = ((0.0, 0.0166, 0.1655, 0.1475, 0.002, 0.0), (0.0156, 0.0166, 0.1625, 0.145, -0.002, -0.0015), (0.0312, 0.0172, 0.1645, 0.1455, 0.0015, 0.001))
    # A dark core fills the stack, so no light shows between the folds.
    core = [np.stack([0.154 * sx, np.full(n + 1, y), 0.1355 * sz], axis=-1) for y in (0.0006, 0.046)]
    loft(m, core, tint(dark, 0.7))
    fan(m, core[0][:-1], tint(dark, 0.6), -Y)
    for j, (y0, h, w, d, dx, dz) in enumerate(folds):
        grid, tint_ = [], []
        for v in (0.0, 0.1, 0.3, 0.46, 0.54, 0.7, 0.9, 1.0):
            round_ = np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1))
            # Two thicknesses show at the sides and back, one round fold at the front.
            pair = np.sqrt(np.clip(1 - (4 * (v % 0.5) - 1) ** 2, 0, 1)) if v not in (0.46, 0.54) else 0.35
            push = nose * round_ + (1 - nose) * (0.35 + 0.65 * pair)
            inset = 0.0095 * (1 - push) + (1 - nose) * 0.002
            sway = 0.0009 * np.sin(5 * t + 2 * j) + 0.0007 * np.sin(11 * t + j)
            x, z = (w - inset + sway) * sx + dx, (d - inset + sway) * sz + dz
            y = y0 + h * v + 0.0009 * np.sin(3 * t + j) * (v > 0.5) * (j < 2)
            grid.append(np.stack([x, np.broadcast_to(y, x.shape), z], axis=-1))
            k = 0.74 + 0.34 * v - 0.26 * (1 - push)
            tint_.append(lay(rgb(base) * np.broadcast_to(k, x.shape)[:, None], lit, 0.5 * smooth(0.6, 1.0, v) * push))
        if j < 2:
            # The fold above sits a little askew, so carry the cloth in underneath it.
            grid.append((grid[-1] - [0, y0 + h, 0]) * [0.86, 0, 0.86] + [0, y0 + h, 0])
            tint_.append(tint_[-1] * 0.7)
        loft(m, grid, np.array(tint_))
    # The top panel, gently quilted by the layers below.
    rim, half, deep = grid[-1], folds[2][2] - 0.0095, folds[2][3] - 0.0095

    def cloth(a, b, lift=0.0):
        """A point on the upper face. a and b run from -1 to 1."""
        g = np.maximum(abs(a), abs(b))
        soft = 0.0018 * (1 - g**4) + 0.0006 * sin(5 * a + 1) * sin(4 * b) * (1 - g)
        return V(a * half + folds[2][4], 0.0484 + soft + lift, b * deep + folds[2][5])

    inward = [[cloth(*((p[[0, 2]] - folds[2][4:]) / (half, deep) * k)) for p in rim] for k in (0.9, 0.62, 0.3, 0.0)]
    loft(m, [rim, *inward], np.array([[lay(rgb(base), lit, q)] * (n + 1) for q in (0.5, 0.18, 0.26, 0.34, 0.38)]))
    # Woven stripes run over the top and round the nose of every fold.
    def nosed(x, j, v):
        """The front of fold j at height v, as the skin above draws it."""
        y0, h, w, d, dx, dz = folds[j]
        inset = 0.0095 * (1 - np.sqrt(max(0, 1 - (2 * v - 1) ** 2)))
        a = abs(x - dx) / (w - inset)
        c = (1 - a ** (2 / 0.34)) ** (0.34 / 2)
        q = np.arctan2(np.sign(x - dx) * a ** (1 / 0.34), c ** (1 / 0.34))
        sway = 0.0009 * sin(5 * q + 2 * j) + 0.0007 * sin(11 * q + j)
        lift = 0.0007
        return V(x, y0 + h * v + lift * (2 * v - 1), (d - inset + sway) * c + dz + lift * np.sqrt(max(0, 1 - (2 * v - 1) ** 2)))

    for x0, x1, tone in stripes:
        # Each edge of a stripe stops where the outline curves away.
        a = np.array([x0, x1]) / half
        reach = (1 - np.abs(a) ** (2 / 0.34)) ** (0.34 / 2)
        bs = np.linspace(-0.985, 0.99, 9)
        loft(m, [[cloth(q, b * r, 0.0007) for q, r in zip(a, reach)] for b in bs] + [[nosed(x, 2, 1.0) for x in (x0, x1)]], np.array([[tint(tone, 0.96 + 0.05 * k)] * 2 for k in np.linspace(0, 1, 10)]), way=Y, paint=True)
        for j in range(3):
            sweep = np.linspace(1.0, 0.04, 9)
            loft(m, [[nosed(x, j, v) for x in (x0, x1)] for v in sweep], np.array([[tint(tone, 0.72 + 0.3 * v)] * 2 for v in sweep]), way=Z, paint=True)
    for i in range(22):
        # Stitches along the hem at the back.
        a = (i - 10.5) * 0.0135 / half
        m.face([cloth(a + q, b, 0.0006) for q, b in ((-0.022, -0.885), (0.022, -0.885), (0.022, -0.868), (-0.022, -0.868))], tint(sprig, 0.9), Y, norm=Y)
    # A small embroidered sprig in the front corner.
    dot = lambda x, z, lift: cloth((0.112 + x) / half, (0.098 + z) / deep, lift)
    for i in range(5):
        q = i * tau / 5 + 0.3
        petal = [(0.0062 * sin(q) + 0.0042 * sin(e), 0.0062 * cos(q) + 0.0042 * cos(e)) for e in np.arange(6) * tau / 6]
        m.face([dot(x, z - 0.002, 0.0008) for x, z in petal], tint(sprig, 0.96 + 0.05 * (i % 2)), Y, norm=Y)
    m.face([dot(0.003 * sin(e), 0.003 * cos(e) - 0.002, 0.0012) for e in np.arange(6) * tau / 6], "f2bd55", Y, norm=Y)
    for k in (-1, 1):
        m.face([dot(k * x, z, 0.0008) for x, z in ((0.0085, 0.006), (0.0135, 0.0045), (0.0205, 0.0095), (0.0135, 0.0105))], leaf, Y, norm=Y)
    return settle(m, 0.05, low=0.94, high=1.02, scale=22, amount=0.03, seed=3)


MODELS = {
    "iron-hoop-barrel": {None: barrel},
    "tw-potters-stool": {None: stool},
    "tw-potters-kick-wheel": {None: kick_wheel},
    "tw-pine-side-table": {None: side_table},
    "tw-plum-tea-chair": {None: tea_chair},
    "tw-gabled-birdhouse": {None: birdhouse},
    "tw-open-blank-ledger": {None: ledger},
    "tw-draped-teal-runner": {None: runner},
    "tw-folded-cream-linen": {None: partial(linen, ("f1dfb9", "fdf2d6", "c9ac7c"), ((-0.118, -0.107, "bf5344"), (-0.098, -0.094, "bf5344"), (-0.088, -0.0705, "35757a")), "bf5344", "6f8f4a")},
    "tw-folded-green-linen": {None: partial(linen, ("3a7159", "5f9a79", "234a3b"), ((-0.12, -0.115, "f3dfb0"), (-0.108, -0.09, "f3dfb0"), (-0.083, -0.078, "f3dfb0")), "f3dfb0", "b9cf8e")},
    "tw-wooden-rowing-oar": {None: oar},
    "tw-orchard-bushel": {None: bushel},
    "tw-letter-slot": {None: letter_plate},
    "pencil-bunch": {None: pencils},
    "tw-split-firewood-log": {None: log},
    "tw-brick-chimney": {None: chimney},
    "timber-trough": {None: trough},
    "cross-braced-crate": {None: crate},
    "two-rail-fence": {None: fence},
}

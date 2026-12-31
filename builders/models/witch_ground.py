"""The round clearing and painted night around the witch's hut.

The clearing is 17 m across. The path enters at (1.5, 8.4) on +Z and climbs to
the doorstep at (-0.95, 1.1). height(x, z) gives the turf under a placed prop.

The backdrop is a shallow dome of three painted layers. Its faces look
inwards, so the near side disappears from any camera outside it.
"""

import json
import struct
from functools import lru_cache
from io import BytesIO
from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, Paint, V, Y, blend, mix, rgb, tint, unit
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates
from softform import catmull
from wildleaf import radial
from witchwood import ROCK, Lit, boulder

EDGE = 8.5
PATH = [(1.5, 8.6), (1.35, 7.4), (0.55, 6.1), (0.5, 4.9), (0.15, 3.7), (-0.75, 2.75), (-0.95, 1.55)]
POND = (-4.55, 3.55, 1.75, 1.3)
PLOT = (0.55, -1.75)
TRACK = catmull([(x, 0, z) for x, z in PATH], 6)[:, ::2]


def rim(angle):
    """An uneven round edge. The path meets it square on."""
    return EDGE + 0.2 * sin(3 * angle + 0.6) + 0.13 * sin(7 * angle + 1.1)


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def from_path(x, z):
    return min(hypot(x - a, z - b) for a, b in _track())


@lru_cache(None)
def _track():
    pts = []
    for a, b in pairwise(TRACK):
        pts.extend(tuple(a + (b - a) * k / 4) for k in range(4))
    return [*pts, tuple(TRACK[-1])]


def pond(x, z):
    """Below 1 inside the waterline."""
    cx, cz, a, b = POND
    u, v = (x - cx) / a, (z - cz) / b
    return hypot(u, v) * (1 + 0.09 * sin(3 * atan2(v, u) + 0.5) + 0.05 * sin(5 * atan2(v, u)))


def height(x, z):
    """Level under the hut, falling gently to the path and rising into the trees."""
    r = hypot(x, z)
    y = 0.05 * sin(0.8 * x + 0.3) * cos(0.7 * z - 0.4) + 0.034 * sin(1.7 * x - 1.1 * z)
    y += 0.42 * ease((r - 5.6) / 2.8) * ease((2.8 - z) / 4.2)
    y += 0.16 * ease((-0.6 - z) / 4)
    # A flat bed for the hut and its workshop.
    away = max(abs(x - PLOT[0]) - 4.2, abs(z - PLOT[1]) - 2.75, 0)
    y = float(0.26 + (y - 0.26) * ease(away / 1.7))
    near = from_path(x, z)
    y -= 0.05 * (1 - ease((near - 0.35) / 0.5)) * ease(away / 0.5)
    q = pond(x, z)
    if q < 1.75:
        shore = 0.02
        y = shore + (y - shore) * float(ease((q - 1.05) / 0.7))
        y -= 0.42 * float(1 - ease((q - 0.55) / 0.5))
    return y


def paint_turf():
    size = 1024
    k = size / (2 * EDGE + 0.8)
    paint = Paint(size, size, ss=1, bg="466a43")
    rng = Random(51)

    def px(x, z):
        return size / 2 + k * x, size / 2 + k * z

    def patch(x, z, a, b, colour, rough=0.2, n=11):
        pts = []
        for i in range(n):
            t = i * tau / n
            q = 1 + rng.uniform(-rough, rough)
            pts.append(px(x + cos(t) * a * q, z + sin(t) * b * q))
        paint.poly(pts, colour)

    def free(x, z):
        return hypot(x, z) < 8.9

    # Cool moss drifting into violet under the trees.
    for _ in range(900):
        x, z = rng.uniform(-9, 9), rng.uniform(-9, 9)
        r = hypot(x, z)
        shade = blend("4a6b48", "46506a", 0.75 * float(ease((r - 5.4 + rng.uniform(-0.8, 0.8)) / 3.2)))
        q = rng.uniform(0.3, 1.0)
        patch(x, z, q, q * 0.74, tint(shade, rng.uniform(0.95, 1.05)), 0.28)
    paint.im = paint.im.filter(ImageFilter.GaussianBlur(9))
    paint.d = ImageDraw.Draw(paint.im)
    # The trodden path has a broken, mossy verge.
    track = _track()
    for width, colour in ((1.42, "4f6a48"), (1.24, "5a6550"), (1.05, "675f5c"), (0.86, "75676b")):
        for i, (x, z) in enumerate(track):
            q = width / 2 * (1 + 0.1 * sin(i * 0.9) + rng.uniform(-0.08, 0.08))
            patch(x, z, q, q, colour, 0.1)
    for _ in range(330):
        x, z = rng.choice(track)
        x, z = x + rng.uniform(-0.42, 0.42), z + rng.uniform(-0.36, 0.36)
        q = rng.uniform(0.02, 0.09)
        patch(x, z, q, q * 0.7, rng.choice(["85767c", "675a60", "8f8188", "5d5156", "7a7f5c"]), 0.25, 7)
    # Worn earth by the cauldron and round the hut.
    for cx, cz, a in ((3.85, 3.05, 1.5), (3.2, 0.9, 1.0), (-0.9, 1.35, 0.9)):
        for _ in range(60):
            t, q = rng.random() * tau, rng.random() ** 0.6
            patch(cx + cos(t) * a * q, cz + sin(t) * a * 0.8 * q, 0.3, 0.2, blend("675f5c", "4b6a45", q * 0.9), 0.3, 8)
    # Wet margin, then the bed of the pool.
    cx, cz, a, b = POND
    for q, colour in ((1.42, "46664a"), (1.24, "455a4c"), (1.1, "3c4a48"), (0.96, "2f3d42")):
        paint.poly([px(cx + a * q * cos(t) * (1 - 0.09 * sin(3 * t + 0.5)), cz + b * q * sin(t) * (1 - 0.09 * sin(3 * t + 0.5))) for t in np.arange(44) * tau / 44], colour)

    def turf(x, z):
        return free(x, z) and from_path(x, z) > 0.5 and pond(x, z) > 1.15

    # Grass marks gather in drifts, a shade or two from the turf beneath them.
    for _ in range(46):
        cx, cz, spread = rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(0.3, 0.8)
        for _ in range(rng.randint(6, 14)):
            x, z = cx + rng.gauss(0, spread), cz + rng.gauss(0, spread * 0.7)
            if not turf(x, z):
                continue
            deep = ease((hypot(x, z) - 5) / 3)
            colour = blend("5b7d52", "586180", 0.8 * float(deep))
            u, v = px(x, z)
            for i in range(3):
                w = u + i * 2.4
                paint.line([(w, v), (w + rng.uniform(-2, 2), v - rng.uniform(3, 8))], tint(colour, rng.uniform(0.94, 1.08)), 1.5)
    # Violets grow in five small patches, not everywhere.
    for cx, cz in ((-2.6, 2.6), (4.9, 5.2), (-6.6, 0.6), (6.6, -0.6), (-3.4, 6.4)):
        for _ in range(13):
            x, z = cx + rng.gauss(0, 0.36), cz + rng.gauss(0, 0.26)
            if not turf(x, z):
                continue
            petal = rng.choice(["9c80c0", "b79ad4"])
            patch(x, z, 0.036, 0.029, tint(petal, 0.62), 0.1, 6)
            patch(x, z - 0.009, 0.026, 0.021, petal, 0.1, 6)
    paint.fill((0, 0, 11, 11), "ffffff")
    return paint, px


def clearing():
    """Turf, soil and a bog pool. Flagstones follow the path to the door."""
    paint, px = paint_turf()
    sheet = paint.im.quantize(colors=224, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB")
    sheet.paste("white", (0, 0, 12, 12))
    sheet = sheet.quantize(colors=256, dither=Image.Dither.NONE)
    paint.image = lambda: sheet
    paint.size = paint.im.size
    m = Lit(ao=0.24, paint=paint)
    n, rings = 72, 25
    rows = []
    for j in range(rings + 1):
        t = (j / rings) ** 0.9
        row = []
        for i in range(n):
            a = i * tau / n
            r = rim(a) * t
            x, z = r * cos(a), r * sin(a)
            row.append(V(x, height(x, z), z))
        rows.append(row)

    def normal(p):
        e = 0.05
        return unit(V(height(p[0] - e, p[2]) - height(p[0] + e, p[2]), 2 * e, height(p[0], p[2] - e) - height(p[0], p[2] + e)))

    norms = [[normal(p) for p in row] for row in rows]
    for j, (lo, hi) in enumerate(pairwise(rows)):
        for i in range(n):
            k = (i + 1) % n
            corners = [(lo[i], norms[j][i]), (hi[i], norms[j + 1][i]), (hi[k], norms[j + 1][k]), (lo[k], norms[j][k])]
            for tri in ((0, 1, 2), (0, 2, 3)):
                p = [corners[q][0] for q in tri]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-7:
                    m.face(p, "ffffff", Y, uv=[px(v[0], v[2]) for v in p], norm=np.array([corners[q][1] for q in tri]))
    # A cut bank with roots of moss, earth and a rocky foot.
    rng = Random(3)
    edge = rows[-1]
    layers = [(0.0, 1.0, "4c6b48"), (0.13, 1.006, "3f5a42"), (0.2, 0.992, "5b4557"), (0.52, 0.975, "4a3749"), (0.86, 0.93, "382b3d")]
    wobble = [[rng.uniform(-0.05, 0.05) for _ in range(n)] for _ in layers]
    for k, ((d0, s0, c0), (d1, s1, c1)) in enumerate(pairwise(layers)):
        for i in range(n):
            j = (i + 1) % n

            def low(q, d, s, w, level):
                base = q[1] * (1 - ease(level / 3)) - d + (w if 0 < level < 4 else 0)
                return V(q[0] * s, base, q[2] * s)

            p = [low(edge[i], d0, s0, wobble[k][i], k), low(edge[j], d0, s0, wobble[k][j], k), low(edge[j], d1, s1, wobble[k + 1][j], k + 1), low(edge[i], d1, s1, wobble[k + 1][i], k + 1)]
            tone = tint(blend(c0, c1, 0.4), rng.uniform(0.9, 1.1))
            for f in ([p[0], p[1], p[2]], [p[0], p[2], p[3]]):
                m.face(f, tone, edge[i] * V(1, 0, 1))
    m.face([V(q[0] * 0.93, -0.86, q[2] * 0.93) for q in edge[::2]], "2c2231", -Y)
    # Boulders and hanging roots break the line of the bank.
    for i in range(19):
        a = i * tau / 19 + rng.uniform(-0.1, 0.1)
        q = rim(a) * rng.uniform(0.95, 0.985)
        size = rng.uniform(0.16, 0.36)
        boulder(m, (q * cos(a), rng.uniform(-0.66, -0.4), q * sin(a)), V(size * 1.3, size, size), i, n=6)
    flags(m)
    pool(m)
    tufts(m)
    return m


def flags(m):
    """Irregular stepping stones, set slightly proud of the worn earth."""
    rng = Random(14)
    along = np.array(_track())
    gap = np.r_[0, np.cumsum(np.linalg.norm(np.diff(along, axis=0), axis=1))]
    d, side = 0.35, 1
    while d < gap[-1] - 0.1:
        x, z = (np.interp(d, gap, along[:, i]) for i in (0, 1))
        size = rng.uniform(0.3, 0.42)
        for k in (0, 1) if rng.random() < 0.55 else (0,):
            q = size * (0.55 if k else 1)
            u = x + side * (0.14 if not k else -0.34) + rng.uniform(-0.05, 0.05)
            v = z + (0.0 if not k else rng.uniform(-0.12, 0.12))
            n = 8
            turn = rng.random() * tau
            pts = [(u + cos(i * tau / n + turn) * q * rng.uniform(0.86, 1.1), v + sin(i * tau / n + turn) * q * 0.8 * rng.uniform(0.86, 1.1)) for i in range(n)]
            y = height(u, v) + rng.uniform(0.035, 0.055)
            tilt = V(rng.uniform(-0.03, 0.03), 0, rng.uniform(-0.03, 0.03))
            tone = tint(rng.choice(ROCK), rng.uniform(1.0, 1.2))
            top = [V(a + (u - a) * 0.09, y + (a - u) * tilt[0] + (b - v) * tilt[2], b + (v - b) * 0.09) for a, b in pts]
            low = [V(a, y - 0.028, b) for a, b in pts]
            foot = [V(a, y - 0.12, b) for a, b in pts]
            hub = sum(top) / n + Y * 0.004
            for i in range(n):
                j = (i + 1) % n
                out = top[i] + top[j] - 2 * hub
                m.face([hub, top[i], top[j]], tint(tone, 1.0 + 0.05 * (i % 3 - 1)), Y)
                m.face([top[i], top[j], low[j], low[i]], tint(tone, 1.14), out + Y * 0.02)
                m.face([low[i], low[j], foot[j], foot[i]], tint(tone, 0.74), out)
        d += size * 2.05
        side = -side


def pool(m):
    """Luminous green water with lily pads and stones around the lip."""
    cx, cz, a, b = POND
    rng = Random(8)
    water = Mesh()
    n, level = 36, -0.085

    def at(q, t):
        s = q / (1 + 0.09 * sin(3 * t + 0.5) + 0.05 * sin(5 * t))
        return V(cx + a * s * cos(t), level, cz + b * s * sin(t))

    tones = [(0.0, "86b552"), (0.3, "669a49"), (0.58, "437a47"), (0.84, "2c5a48"), (1.08, "213f3a")]
    for (q0, c0), (q1, c1) in pairwise(tones):
        for i in range(n):
            t0, t1 = i * tau / n, (i + 1) * tau / n
            wave = 1 + 0.1 * sin(5 * t0 + q0 * 9)
            p = [at(q0, t0), at(q1, t0), at(q1, t1), at(q0, t1)]
            c = [tint(c0, wave), c1, c1, tint(c0, wave)]
            water.face(p if q0 else p[1:], c if q0 else c[1:], Y)
    m.part("Bog pool", water, "pool")
    # Everything after this stands still again.
    fixed = Mesh()
    for i in range(17):
        t = i * tau / 17 + rng.uniform(-0.08, 0.08)
        p = at(1.14 + rng.uniform(-0.04, 0.06), t)
        size = rng.uniform(0.12, 0.27)
        boulder(fixed, (p[0], level - 0.06, p[2]), V(size * 1.25, size * 0.95, size), i + 30, n=7)
    for i, (q, t, r) in enumerate(((0.55, 0.6, 0.2), (0.7, 1.15, 0.15), (0.62, 3.5, 0.22), (0.8, 4.05, 0.15), (0.36, 2.4, 0.13))):
        p = at(q, t) + Y * 0.012
        k = 15
        ring = [p + radial(0.5 + i + j * (tau - 0.6) / k) * r + Y * 0.014 for j in range(k + 1)]
        for j in range(k):
            fixed.face([p, ring[j], ring[j + 1]], [tint("5f9a45", 0.8), tint("77b451", 1 + 0.08 * (j % 2)), "77b451"], Y)
            fixed.face([ring[j], ring[j + 1], ring[j + 1] - Y * 0.024, ring[j] - Y * 0.024], "3f7040", ring[j] - p)
        if i in (0, 2):
            for layer, (s, h, count) in enumerate(((0.1, 0.05, 8), (0.075, 0.08, 6))):
                for j in range(count):
                    d = radial(j * tau / count + layer * 0.4)
                    w = V(-d[2], 0, d[0]) * 0.024
                    root = p + Y * 0.018 + d * 0.008
                    fixed.face([root, p + d * s * 0.6 + w + Y * h * 0.75, p + d * s + Y * h * 1.25, p + d * s * 0.6 - w + Y * h * 0.75], ["8c5fc0", "b98fe0", "ecd9f8", "b98fe0"], Y)
            fixed.lathe(p + Y * 0.02, [(0.018, 0), (0.021, 0.02), (0.008, 0.034)], 8, "f4d35e")
    m.part("Pool edge", fixed)


def tufts(m):
    """Grass and small ferns where turf meets stone, tree or bank."""
    rng = Random(90)
    part = Mesh()
    placed = 0
    while placed < 58:
        a = rng.random() * tau
        if placed % 4 == 0:
            x, z = POND[0] + 2.35 * cos(a), POND[1] + 1.85 * sin(a)
        else:
            r = rng.uniform(6.5, 8.2)
            x, z = r * cos(a), r * sin(a)
        if z > 5.4 and abs(x) < 4:
            continue
        if from_path(x, z) < 0.62 or pond(x, z) < 1.12 or (abs(x - PLOT[0]) < 3.95 and abs(z - PLOT[1]) < 2.6):
            continue
        placed += 1
        o = V(x, height(x, z) - 0.015, z)
        violet = rng.random() < 0.3
        for i in range(rng.randint(4, 7)):
            d = radial(i * 2.4 + a * 9)
            h = rng.uniform(0.13, 0.33)
            w = V(-d[2], 0, d[0]) * rng.uniform(0.014, 0.024)
            c = rng.choice(("5f4a86", "755fa0") if violet else ("3f6644", "547d49", "6b9150"))
            bend = o + d * h * 0.3 + Y * h * 0.7
            tip = o + d * h * 0.72 + Y * h
            n = unit(Y + d * 0.4)
            for f, tones in (([o - w, o + w, bend], (0.62, 0.62, 1.0)), ([bend - w * 0.8, o - w, bend + w * 0.8], (1.0, 0.62, 1.0)), ([bend - w * 0.8, bend + w * 0.8, tip], (1.0, 1.0, 1.25))):
                for s in (1, -1):
                    part.face(f, [tint(c, t) for t in tones], n * s, norm=n)
    m.part("Grass", part)


# The painted night. Colours are display values and need no lights.
RADIUS, FLOOR, TOP = 12.6, -1.05, 13.2
SWATCH = 1 / 32
MOON = (0.072, 0.548, 0.08)


def noise(u, v, seed, octaves=5):
    """Value noise that repeats once around the dome."""
    rng = np.random.default_rng(seed)
    out, amp = 0, 1
    for k in range(octaves):
        n = 4 * 2**k
        table = rng.standard_normal((n * 2, n))
        out = out + amp * map_coordinates(table, [np.mod(v * n, n * 2), np.mod(u * n, n)], order=1, mode="grid-wrap")
        amp *= 0.52
    return out


def night():
    """Aubergine sky, a green afterglow and one large moon over -Z. U runs around, V up."""
    w, h = 3072, 1024
    u, v = np.meshgrid((np.arange(w) + 0.5) / w, 1 - (np.arange(h) + 0.5) / h)
    stops = [(0.0, "5c8f72"), (0.14, "86b57e"), (0.24, "a3b596"), (0.35, "9c86b4"), (0.5, "7150a0"), (0.68, "49337c"), (0.86, "2e235c"), (1.0, "1f1843")]
    at = [s for s, _ in stops]
    sky = np.stack([np.interp(v + 0.012 * noise(u, v, 2, 3), at, [rgb(c)[i] for _, c in stops]) for i in range(3)], axis=-1)

    def over(colour, alpha):
        nonlocal sky
        alpha = np.clip(alpha, 0, 1)[..., None]
        sky = sky * (1 - alpha) + rgb(colour) * alpha

    # The dome is 79 m around and 14.3 m high. Keep the moon round.
    wide = tau * RADIUS / (TOP - FLOOR)
    mu, mv, mr = MOON
    du = (u - 0.5 - mu + 0.5) % 1 - 0.5
    dx, dy = du * wide, v - mv
    dist = np.hypot(dx, dy)
    glow = np.exp(-np.maximum(dist - mr, 0) / 0.11)
    over("b7d99a", 0.4 * glow)
    over("e9efb8", 0.42 * np.exp(-np.maximum(dist - mr, 0) / 0.035))
    # Long curls of cloud, brighter on the side facing the moon.
    swirl_u = u + 0.018 * noise(u, v * 1.6, 11, 4)
    swirl_v = v + 0.03 * noise(u, v, 12, 4)
    for base, thick, seed, tone, amount in ((0.8, 0.05, 21, "6d55a2", 0.5), (0.63, 0.045, 22, "8a6db8", 0.55), (0.47, 0.055, 23, "a78cc4", 0.55), (0.34, 0.045, 24, "b8b9b6", 0.45)):
        band = np.exp(-(((swirl_v - base - 0.035 * np.sin(tau * 3 * u + seed)) / thick) ** 2))
        streak = noise(swirl_u, swirl_v * 7, seed, 5)
        alpha = band * np.clip(0.18 + 0.46 * streak, 0, 1)
        over(tone, amount * alpha)
        over("d9e6b0", 0.55 * alpha * np.exp(-dist / 0.24))
    sky = np.clip(sky, 0, 255)
    im = Image.fromarray(sky.astype("uint8")).convert("RGB")
    big = im.resize((w * 2, h * 2), Image.Resampling.BICUBIC)
    d = ImageDraw.Draw(big)
    sx, sy = 2 * w / (wide * 1.0), 2 * h
    cx, cy = ((0.5 + mu) % 1) * 2 * w, (1 - mv) * 2 * h
    rx, ry = mr * sx, mr * sy
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), "#f3f0c4")
    rng = Random(4)
    for x, y, q in ((-0.36, -0.22, 0.24), (0.3, -0.38, 0.16), (0.12, 0.24, 0.3), (-0.3, 0.42, 0.15), (0.55, 0.12, 0.13), (-0.62, 0.1, 0.1), (0.02, -0.66, 0.12), (0.4, 0.56, 0.12)):
        d.ellipse((cx + (x - q) * rx, cy + (y - q) * ry, cx + (x + q) * rx, cy + (y + q) * ry), "#dcdca6")
        d.ellipse((cx + (x - q * 0.82) * rx, cy + (y - q * 0.92) * ry, cx + (x + q * 0.96) * rx, cy + (y + q * 0.84) * ry), "#e6e5b2")
    # Stars thin out towards the horizon. A few have four long points.
    for i in range(230):
        y = 0.93 - rng.random() ** 1.3 * 0.54
        x = rng.random()
        if abs((x - 0.5 - mu + 0.5) % 1 - 0.5) * wide < 0.16 and abs(y - mv) < 0.16:
            continue
        q = rng.choice((1.4, 1.8, 2.4, 3.2))
        c = rng.choice(("#f6f1da", "#d9c9f2", "#cfeeb0", "#ffffff"))
        X0, Y0 = x * 2 * w, (1 - y) * 2 * h
        d.ellipse((X0 - q, Y0 - q, X0 + q, Y0 + q), c)
        if i % 23 == 0:
            s = rng.uniform(12, 24)
            d.polygon([(X0 - s, Y0), (X0, Y0 - 2.4), (X0 + s, Y0), (X0, Y0 + 2.4)], c)
            d.polygon([(X0, Y0 - s * 1.3), (X0 - 2.4, Y0), (X0, Y0 + s * 1.3), (X0 + 2.4, Y0)], c)
    sheet = Image.new("RGB", (w, h), "white")
    sheet.paste(big.resize((w, round(h * (1 - SWATCH))), Image.Resampling.LANCZOS))
    return sheet


class Night:
    """Three painted layers on inward faces: sky, far hills and a near wood."""

    def surface(self, a, v, inset=0.0):
        """A wall that rises straight, then closes gently over the top."""
        q = max(0.0, (v - 0.55) / 0.45)
        r = (RADIUS - inset) * (1 - q**2.2 * 0.62)
        return V(r * sin(a), FLOOR + (TOP - FLOOR) * (v - 0.1 * q**2), -r * cos(a))

    def layers(self):
        n = 72
        p, uv, f = [], [], []
        rows = np.linspace(0, 1, 15)
        for v in rows:
            for i in range(n + 1):
                p.append(self.surface(tau * (i / n - 0.5), v))
                uv.append((i / n, 1 - v))
        for j in range(len(rows) - 1):
            for i in range(n):
                a, b = j * (n + 1) + i, j * (n + 1) + i + 1
                c, d = a + n + 1, b + n + 1
                f += [(a, b, d), (a, d, c)]
        # Close the top with a small disc of the darkest sky.
        top = len(p)
        p.append(V(0, p[-1][1] + 0.12, 0))
        uv.append((0.5, 0.0))
        last = (len(rows) - 1) * (n + 1)
        f += [(last + i, last + i + 1, top) for i in range(n)]
        uv = np.array(uv)
        # The lowest strip of the sheet stays white for the vertex-coloured layers.
        uv[:, 1] *= 1 - SWATCH
        yield np.array(p), uv, np.full((len(p), 3), 255.0), np.array(f)
        for p, c, f in (self.hills(), self.wood(), self.mist()):
            yield p, np.full((len(p), 2), (0.5, 1 - SWATCH / 3)), c, f

    def hills(self):
        n, inset = 144, 0.45
        p, c, f = [], [], []
        for i in range(n + 1):
            a = tau * (i / n - 0.5)
            q = a * 1.0
            h = 2.5 + 0.75 * sin(2 * q + 0.8) + 0.42 * sin(5 * q + 2) + 0.2 * sin(11 * q) + 0.12 * sin(23 * q + 1)
            for y, tone in ((-1.0, "6c9a76"), (h * 0.45, "6f7f92"), (h, "5b4a86")):
                p.append(V((RADIUS - inset) * sin(a), y, -(RADIUS - inset) * cos(a)))
                c.append(rgb(tone))
        for i in range(n):
            for k in range(2):
                a = i * 3 + k
                f += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
        # Rows of distant firs along the ridges.
        rng = Random(12)
        for i in range(170):
            a = rng.random() * tau - pi
            base = np.interp((a / tau + 0.5) * n, range(n + 1), [q[1] for q in p[2 : 3 * (n + 1) : 3]])
            h, w = rng.uniform(0.35, 0.95), rng.uniform(0.012, 0.02)
            y = base - rng.uniform(0.1, 0.5)
            r = RADIUS - inset - 0.03
            tone = rgb(rng.choice(("54457d", "5e4f8a", "4d4376")))
            for t, s in ((0.0, 1.0), (0.3, 0.76), (0.58, 0.5)):
                k = len(p)
                for da, dy in ((-w * s, t), (w * s, t), (0, min(1, t + 0.5))):
                    p.append(V(r * sin(a + da), y + h * dy, -r * cos(a + da)))
                    c.append(tone * (0.94 + 0.12 * dy))
                f.append((k, k + 1, k + 2))
        return np.array(p), np.array(c), np.array(f)

    def wood(self):
        """Curling silhouettes with lit eyes between the trunks."""
        p, c, f = [], [], []
        r = RADIUS - 1.05
        rng = Random(33)

        def quad(points, tone):
            k = len(p)
            for (a, y), t in zip(points, tone):
                p.append(V(r * sin(a), y, -r * cos(a)))
                c.append(rgb(t) if isinstance(t, str) else t)
            for i in range(1, len(points) - 1):
                f.append((k, k + i, k + i + 1))

        def limb(path, w0, w1, dark):
            pts = catmull([(a * r, y, 0) for a, y in path], 4)[:, :2]
            for i in range(len(pts) - 1):
                (x0, y0), (x1, y1) = pts[i], pts[i + 1]
                d = np.array([x1 - x0, y1 - y0])
                m = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6)
                ta, tb = i / (len(pts) - 1), (i + 1) / (len(pts) - 1)
                wa, wb = w0 + (w1 - w0) * ta**0.7, w0 + (w1 - w0) * tb**0.7
                q = [(x0 - m[0] * wa, y0 - m[1] * wa), (x1 - m[0] * wb, y1 - m[1] * wb), (x1 + m[0] * wb, y1 + m[1] * wb), (x0 + m[0] * wa, y0 + m[1] * wa)]
                tone = [mix(rgb("3f6a58"), rgb(dark), float(ease((y + 0.6) / 1.9))) for _, y in q]
                area = sum(q[k][0] * q[(k + 1) % 4][1] - q[(k + 1) % 4][0] * q[k][1] for k in range(4))
                if area < 0:
                    q, tone = q[::-1], tone[::-1]
                quad([(x / r, y) for x, y in q], tone)

        n = 96
        for i in range(n):
            a, b = tau * (i / n - 0.5), tau * ((i + 1) / n - 0.5)
            h = [0.65 + 0.3 * sin(5 * q + 1) + 0.16 * sin(13 * q) for q in (a, b)]
            quad([(a, -1.0), (b, -1.0), (b, h[1]), (a, h[0])], ["5c8f72", "5c8f72", "453f70", "453f70"])
        count = 23
        for i in range(count):
            a = tau * ((i + rng.uniform(-0.28, 0.28)) / count - 0.5)
            tall = rng.uniform(3.1, 6.2) * (0.78 if abs(a - 0.49) < 0.26 else 1)
            lean = rng.uniform(-0.05, 0.05)
            dark = rng.choice(("423b6c", "473e74", "3d3866"))
            w = 0.09 + 0.028 * tall
            s = rng.choice((-1, 1))
            # Leaders end in a hook, like the crooked tree.
            top = a + lean
            spine = [(a, -0.4), (a - s * 0.012, tall * 0.35), (a + s * 0.014, tall * 0.68), (top + s * 0.02, tall * 0.92), (top + s * 0.055, tall), (top + s * 0.082, tall * 0.94), (top + s * 0.074, tall * 0.875), (top + s * 0.06, tall * 0.9)]
            limb(spine, w, 0.022, dark)
            for q in (-1, 1):
                limb([(a, 0.25), (a + q * 0.018, 0.02), (a + q * 0.045, -0.35)], w * 0.8, 0.03, dark)
            for k in range(rng.randint(3, 5)):
                y = tall * (0.32 + 0.14 * k)
                q = (-1) ** k * s
                e = rng.uniform(0.045, 0.085)
                x = a + (0.014 * s if y > tall * 0.5 else -0.008 * s)
                limb([(x, y), (x + q * e * 0.5, y + 0.26), (x + q * e, y + 0.38), (x + q * e * 1.2, y + 0.62), (x + q * e * 0.98, y + 0.74), (x + q * e * 0.86, y + 0.6)], w * 0.42, 0.016, dark)
            if i % 3 == 0:
                # Heavy crowns fill some of the gaps.
                for k in range(4):
                    x, y, q = top + rng.uniform(-0.07, 0.07), tall * rng.uniform(0.74, 1.02), rng.uniform(0.35, 0.72)
                    m = 11
                    quad([(x + q * 1.25 * cos(t) / r * (1 + 0.12 * (j % 2)), y + q * 0.7 * sin(t) * (1 + 0.12 * (j % 2))) for j, t in enumerate(np.arange(m) * tau / m)], [mix(rgb("473c76"), rgb("594a8a"), 0.5 + 0.5 * sin(t)) for t in np.arange(m) * tau / m])
        for i in range(6):
            a, y = rng.random() * tau - pi, rng.uniform(0.7, 1.9)
            tone = rng.choice(("d8f57c", "ffd36a", "d8f57c"))
            for s in (-1, 1):
                q = a + s * 0.0088
                quad([(q + 0.0047 * cos(t), y + 0.052 * sin(t) + 0.012 * s * cos(t)) for t in np.arange(8) * tau / 8], [tone] * 8)
                quad([(q + 0.0014 * cos(t), y + 0.036 * sin(t)) for t in np.arange(6) * tau / 6], ["1f1b3a"] * 6)
        # Step the eyes and crowns forward so equal depths never compete.
        p = np.array(p)
        order = np.arange(len(p)) / len(p) * 0.12
        flat = np.hypot(p[:, 0], p[:, 2])
        p[:, [0, 2]] *= ((flat - order) / flat)[:, None]
        return p, np.array(c), np.array(f)

    def mist(self):
        """A soft skirt between the clearing and the wood."""
        n = 144
        rows = np.linspace(8.05, 11.55, 13)
        a, r = np.meshgrid(np.linspace(0, tau, n + 1), rows)
        drift = noise(a / tau, r / 5, 7, 4)
        p, c, f = [], [], []
        for j in range(len(rows)):
            for i in range(n + 1):
                q = r[j, i] + 0.12 * sin(5 * a[j, i] + rows[j])
                t = j / (len(rows) - 1)
                p.append(V(q * sin(a[j, i]), -0.62 + 0.17 * sin(pi * min(1, t * 1.15)) + 0.03 * drift[j, i], -q * cos(a[j, i])))
                # Banks of pale mist lie across dark, violet ground.
                base = blend("3f3f5e", "5c8f72", float(ease(t * 1.1)))
                bank = float(np.clip(drift[j, i] * 0.55 + 0.12, 0, 0.8)) * sin(pi * min(1, 0.1 + t))
                c.append(blend(base, "93b79a", bank))
        for j in range(len(rows) - 1):
            for i in range(n):
                a = j * (n + 1) + i
                b, d, e = a + 1, a + n + 1, a + n + 2
                f += [(a, b, e), (a, e, d)]
        return np.array(p), np.array(c), np.array(f)

    def glb(self, key):
        raw, views, accessors = bytearray(), [], []

        def store(data, **kw):
            views.append(dict(buffer=0, byteOffset=len(raw), byteLength=len(data), **kw))
            raw.extend(data)
            raw.extend(bytes(-len(raw) % 4))
            return len(views) - 1

        def attr(x, kind, code, target=34962, **kw):
            accessors.append(dict(bufferView=store(x.tobytes(), target=target), componentType=code, type=kind, count=len(x), **kw))
            return len(accessors) - 1

        doc = dict(
            asset=dict(version="2.0", copyright="CC0-1.0", generator="Model Kit workshop"),
            extensionsUsed=["KHR_materials_unlit"],
            scene=0,
            scenes=[dict(name=key, nodes=[])],
            nodes=[],
            meshes=[],
            materials=[],
            accessors=accessors,
            bufferViews=views,
            samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=33071)],
        )
        # Draw order is painter's order: sky, hills, wood, then mist. One mesh
        # keeps it, because a blended layer never writes depth.
        layers = list(self.layers())
        start = np.cumsum([0, *(len(p) for p, *_ in layers)])
        p, uv, colour = (np.concatenate([layer[k] for layer in layers]) for k in range(3))
        f = np.concatenate([layer[3] + k for layer, k in zip(layers, start)])
        normal = np.zeros_like(p)
        tri = p[f]
        face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        for k in range(3):
            np.add.at(normal, f[:, k], face)
        normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
        p = p.astype("<f4")
        c = np.clip(colour / 255, 0, 1)
        linear = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        rgba = np.column_stack((np.rint(linear * 65535), np.full(len(c), 65535))).astype("<u2")
        data = BytesIO()
        night().save(data, format="JPEG", quality=92, subsampling=0, optimize=True)
        doc["images"] = [dict(name="Night sky", bufferView=store(data.getvalue()), mimeType="image/jpeg")]
        doc["textures"] = [dict(source=0, sampler=0)]
        attrs = dict(
            POSITION=attr(p, "VEC3", 5126, min=p.min(0).tolist(), max=p.max(0).tolist()),
            NORMAL=attr(normal.astype("<f4"), "VEC3", 5126),
            TEXCOORD_0=attr(uv.astype("<f4"), "VEC2", 5126),
            COLOR_0=attr(rgba, "VEC4", 5123, normalized=True),
        )
        # Blended faces cast no shadow in the viewer. Their alpha is always one.
        pbr = dict(metallicFactor=0.0, roughnessFactor=1.0, baseColorTexture=dict(index=0))
        doc["materials"] = [dict(name="Painted night", pbrMetallicRoughness=pbr, alphaMode="BLEND", extensions={"KHR_materials_unlit": {}})]
        index = attr(f.astype("<u2").ravel(), "SCALAR", 5123, 34963)
        doc["meshes"] = [dict(name="Painted night", primitives=[dict(attributes=attrs, indices=index, material=0)])]
        doc["nodes"] = [dict(name="Painted night", mesh=0)]
        doc["scenes"][0]["nodes"] = [0]
        doc["buffers"] = [dict(byteLength=len(raw))]
        head = json.dumps(doc, separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        return struct.pack("<4s4I", b"glTF", 2, 28 + len(head) + len(raw), len(head), 0x4E4F534A) + head + struct.pack("<2I", len(raw), 0x004E4942) + raw


MODELS = {"witch-clearing": {None: clearing}, "witch-night": {None: Night}}

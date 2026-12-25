"""Small repairs, broken lights, clinker and volunteers. Wall space faces +Z."""

from itertools import pairwise
from math import cos, sin

import numpy as np
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, unit
from thimblewick import BOTH, DARK, IRON, OAK

SLATS = ("996042", "6e4431", "bd814a", "915d41", "b77c50", "795338")
CLINKER = ("ae5438", "a96649", "923e2f", "964939", "b26644", "854131")
FERNS = ("47663b", "6f8c33", "8a9c36", "537531", "37623e")
SOOT = "34262a"


def wash(m, severity):
    """Keep the sign colours readable against lime, damp stone and aged oak."""
    for p, c, *_ in m.faces:
        f = np.minimum(1, np.maximum(0, 1 - p[:, 1:2] / 1.34))
        lum = c @ V(0.29, 0.59, 0.12)
        gray = lum[:, None] * V(1.065, 0.993, 0.89)
        c[:] = np.clip(
            (c * (1 - severity) + gray * severity) * (1 - 0.12 * severity - f * 0.227) + f * V(2, 7, 1),
            0,
            255,
        )
    return m


def plate(m, points, z, c):
    m.face([V(x, y, z) for x, y in points], c, Z)


def stain(m, x, y, w, h, c, z=0.006):
    """Irregular damp edge under a sill or at the foot of the plaster."""
    heights = [0.64, 0.52, 0.16, 0.58, 0.33, 0.96, 0.73, 0.47, 0.34]
    for i, (a, b) in enumerate(pairwise(heights)):
        u = x + w * (i / 8 - 0.5)
        v = u + w / 8
        plate(m, [(u, y), (v, y), (v, y + h * b), (u, y + h * a)], z, c)


def missing_render(m, rng, x, y, w, rows, stone=False):
    """Cut a stepped outline in pale plaster, exposing a few full and half bricks."""
    pitch = min(w * 0.435, 0.38)
    h = pitch * 0.457
    c = ("918478", "ae9b82", "988673", "837364") if stone else CLINKER
    for j in range(rows):
        a = x - w * 0.5 + w * (0.17 if j % 2 else 0) + rng.uniform(0, 0.075)
        b = x + w * 0.5 - w * (0.285 if j == rows - 1 else 0.02) - rng.uniform(0, 0.081)
        v = y + j * h
        if b < a + 0.115:
            continue
        plate(
            m,
            [
                (a - 0.032, v),
                (a + 0.019, v - 0.018),
                (b + 0.06, v + 0.006),
                (b + 0.02, v + h - 0.001),
                (a - 0.027, v + h - 0.008),
            ],
            0.024 + (j % 2) * 0.007,
            "816051",
        )
        count = max(1, round((b - a) / pitch))
        for k in range(count):
            q = a + (b - a) * k / count + 0.011
            r = a + (b - a) * (k + 1) / count - 0.011
            plate(
                m,
                [
                    (q, v + 0.024),
                    (r - 0.032, v + 0.017),
                    (r, v + 0.041),
                    (r - 0.009, v + h - 0.015),
                    (q + 0.021, v + h - 0.017),
                    (q, v + h - 0.05),
                ],
                0.043 + (k % 2) * 0.007,
                rng.choice(c),
            )


def crack(m, rng, x, y, length, turn=0, z=0.012):
    points = [
        (0, 0),
        (-0.094, 0.21),
        (0.052, 0.343),
        (-0.144, 0.564),
        (-0.032, 0.61),
        (-0.197, 0.838),
        (-0.173, 1),
    ]
    R = rot(turn, Z)
    p = [V(x, y, z) + R @ V(a * length, -b * length, 0) for a, b in points]
    for k, line in enumerate(
        (p, [p[2], p[2] + R @ V(0.14, -0.054, 0) * length, p[2] + R @ V(0.203, -0.192, 0) * length])
    ):
        for i, (a, b) in enumerate(pairwise(line)):
            v = 0.024 * X * (length**0.5)
            u = v * (1 - i / (len(line) - 1))
            t = v * (1 - (i + 1) / (len(line) - 1))
            # The break tapers down to a hairline.
            if k:
                a = a + 0.006 * Z
                b = b + 0.006 * Z
            m.face([a - u, a + u, b + t] + ([b - t] if i < len(line) - 2 else []), DARK, Z)


def batten(m, rng, x, y, z, w, angle=0, h=0.173, nails=True):
    """A tapered plank with a split end. Two clenched iron nails hold it."""
    b = Mesh()
    w *= 0.5
    h *= 0.5
    top = [
        (-w, -h),
        (w - 0.043, -h),
        (w, h * 0.224),
        (w - 0.095, h * 0.35),
        (w - 0.014, h),
        (-w + 0.028, h),
    ]
    pts = [V(u, v, 0.028) for u, v in top]
    c = rng.choice(SLATS)
    for i, j, k in ((0, 1, 3), (1, 2, 3), (3, 4, 5), (0, 3, 5)):
        b.face([pts[i], pts[j], pts[k]], c, Z)
    for a, d in pairwise(pts + [pts[0]]):
        b.face([a, d, d - 0.068 * Z, a - 0.068 * Z], tint(c, 0.777), V(d[1] - a[1], a[0] - d[0], 0))
    for i, j, k in ((0, 1, 3), (1, 2, 3), (3, 4, 5), (0, 3, 5)):
        b.face([pts[a] - 0.068 * Z for a in (i, j, k)], tint(c, 0.77), -Z)
    if nails:
        for s in BOTH:
            q = s * (w - 0.147)
            b.face(
                [
                    V(q + dx, 0.008 + dy, 0.036)
                    for dx, dy in [(0, -0.025), (0.026, 0), (0, 0.025), (-0.026, 0)]
                ],
                IRON,
                Z,
            )
    b.face(
        [V(-w * 0.776, -0.041, 0.039), V(0.24 * w, -0.058, 0.039), V(0.627 * w, -0.028, 0.039)],
        tint(c, 0.714),
        Z,
    )
    m.put(b, V(x, y, z), rot(angle, Z))


def glass(wall):
    """Local glazing rectangles shared by sash, display and signal windows."""
    for p, c, uv, norm, n, group in wall.faces:
        if len(p) != 4 or n[2] < 0.99999:
            continue
        x, y, z = p.mean(axis=0)
        w, h, _ = np.ptp(p, axis=0)
        if (
            min(w, h) < 0.355
            or y < 0.55
            or not np.isclose(
                z, [0.114, 0.191, 0.135, 0.132, 0.139, 0.806, 0.2, 0.368, 0.223], atol=0.0005
            ).any()
        ):
            continue
        if c[:, 1].max() < 139 or c[:, 2].min() < 85:
            continue
        yield x, y, z, w, h, c


def shatter(m, window, rng, heavy, blocked=False):
    x, y, z, w, h, c = window
    # The glass breaks inside the sash. Keep a bevel of glass at the edges.
    c[:2] = rgb("3e4d50" if heavy else "4d6968")
    c[2:] = rgb("7a9189" if heavy else "bdc3a1")
    cols = max(2, round(w / 0.57)) if w > 1.55 else 2
    a = w / cols
    u = x - w / 2 + a * 0.5
    v = y + h * 0.225
    ph = h * 0.397
    col = rng.randrange(cols)
    u += col * a
    lo, hi = u - a * 0.459, u + a * 0.46
    top, bottom = v + ph * 0.51, v - ph * 0.5
    if heavy:
        c[:] = rgb("312b30")
        for j in BOTH:
            x0 = x + j * w * 0.489
            plate(
                m,
                [(x0, y - 0.439 * h), (x0 - j * 0.14 * w, y - 0.5 * h), (x0, y - 0.247 * h)],
                z + 0.01,
                "69827d",
            )
            plate(
                m,
                [
                    (x0, y + 0.482 * h),
                    (x0 - j * min(0.269, 0.21 * w), y + 0.48 * h),
                    (x0 - j * 0.057, y + 0.198 * h),
                ],
                z + 0.011,
                "84a3a0",
            )
    else:
        plate(
            m,
            [(lo, bottom), (hi, bottom), (hi, v + 0.13 * ph), (u + 0.16 * a, top), (lo, v)],
            z + 0.010,
            "2d3134",
        )
        plate(m, [(hi, v + 0.13 * ph), (u + 0.16 * a, top), (hi, v + 0.279 * ph)], z + 0.018, "ebe0bc")
    if blocked:
        width = min(w + 0.248, 2.13)
        dx = (w + 0.248 - width) / 2 * rng.choice(BOTH)
        offset = z + 0.131
        for s in BOTH:
            m.box((x + dx + s * (width * 0.5 - 0.132), y, z + 0.046), (0.103, 0.836 * h, 0.165), OAK)
        batten(m, rng, x + dx, y + 0.164 * h, offset, width, rng.choice(BOTH) * 6)
        batten(m, rng, x + dx, y - 0.195 * h, offset, width * 1.031, rng.choice(BOTH) * 5)
        if h > 1.26:
            batten(m, rng, x + dx, y + 0.013, offset + 0.074, min(width * 1.093, h * 1.31), -32, h=0.152)


def offcut(m, rng, x, z, a=0, length=0.853):
    """A fallen board with a pale end, keeping the bottom at Y=0."""
    r = Mesh()
    r.box((0, 0.048, 0), (length, 0.096, 0.184), rng.choice(SLATS), tones={"X": "cf955d"})
    r.box((length * 0.382, 0.101, 0.033), (0.039, 0.025, 0.038), IRON)
    m.put(r, V(x, 0, z), rot(a))


def clinker(m, rng, x, y, z, n, size=1, stone=False):
    """Loose bricks with chipped edges and occasional cut faces."""
    for i in range(n):
        c = rng.choice(("76675d", "897662", "998773", "948571") if stone else CLINKER)
        w = rng.uniform(0.114, 0.345) * size
        h = rng.uniform(0.062, 0.14) * size
        d = rng.uniform(0.104, 0.197) * size
        point = V(x + (i // 2) * 0.364 * (-1 if i % 2 else 1) * size, y, z + (i % 2) * 0.441 * size)
        q = rot(rng.uniform(-68, 69))
        m.box(point + Y * h / 2, (w, h, d), c, R=q, b=0)


def tuft(m, rng, point, h, n=7, autumn=False):
    """Folded leaves, growing from a common basal clump."""
    for j in range(n):
        t = j * 2.39 + rng.random() * 0.42
        height = h * (0.94 - j * 0.548 / n) * rng.uniform(0.83, 1.18)
        width = V(-sin(t), 0, cos(t)) * h * rng.uniform(0.045, 0.106)
        out = V(cos(t), 0, sin(t))
        base = point + out * rng.random() * h * 0.134
        mid = base + out * (0.123 + 0.161 * j / n) * h + Y * height * 0.54
        tip = base + out * (0.194 + 0.571 * j / n) * h + Y * height
        c = rng.choice(("97602e", "c78934", "a89644", "7e8a3a") if autumn else FERNS)
        for k in BOTH:
            m.face(
                [base, mid + width * k, tip],
                [tint(c, 0.632), tint(c, 0.892 if k == 1 else 1.182), tint(c, 1.23)],
                Y - out * 0.225,
            )


def scramble(m, rng, x, y, z, width, height, colour=None):
    """Faceted, asymmetric mounds form a low mass behind the leaf silhouettes."""
    c = colour or rng.choice(FERNS)
    bush = Mesh()
    bush.lathe(
        V(0, 0, 0),
        [
            (0.53, 0, tint(c, 0.622)),
            (0.997, 0.284, tint(c, 0.821)),
            (0.813, 0.759, c),
            (0.331, 1, tint(c, 1.164)),
        ],
        6,
        c,
    )
    m.put(bush, V(x, y, z), rot(rng.randint(0, 360)), (width, height, width * 0.871))


def moss(m, point, h, i, normal=Y):
    """Rough tufts reach over an eave and into a joint in the roof."""
    rng = np.random.default_rng(4780 + int(i))
    u = unit(np.cross(normal, Z if abs(normal[2]) < 0.81 else X))
    v = np.cross(u, normal)
    for j in range(5):
        col = ("425629", "596626", "80922e", "8a9d36", "526b2b")[(j + i) % 5]
        size = h * (0.95 - 0.097 * j) * rng.uniform(0.55, 1.21)
        p = point + u * rng.uniform(-1.714, 1.672) * h + v * rng.uniform(-0.34, 0.41) * h
        top = p + normal * size
        p = p - normal * h * 0.22
        axis = u * size
        width = v * size * 0.974
        ring = [p + axis, p + width, p - axis, p - width]
        for a, b in pairwise(ring + [ring[0]]):
            m.face(
                [a, b, top + u * size * 0.127 * j],
                [tint(col, 0.86), col, tint(col, 1.27)],
                normal + unit(a + b - 2 * p),
            )


def sprig(m, p, rng, h):
    """Thin seed heads lean away from the window jamb."""
    for j in range(4):
        q = p + Z * (0.073 - 0.055 * j) + Y * (h * (1 - j * 0.13)) + X * h * rng.uniform(-0.49, 0.47)
        m.face([p - 0.025 * X, p + 0.025 * X, q], "725f26", Z)
        for t in BOTH:
            a = q - (q - p) * (0.257 if t == 1 else 0.412)
            m.face([a, a + V(0.112 * t, 0.136, 0.048 * t), a + 0.082 * Y + 0.013 * Z], rng.choice(FERNS), Z)
        m.face([q - 0.031 * X, q + 0.033 * X, q + V(0.039, 0.153, 0.017)], "bea54b", Z)

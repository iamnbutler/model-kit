"""Rock ledges, wet faces, snow and upland vegetation for terrain models."""

from math import cos, pi, sin
from random import Random

import numpy as np
from fieldstone import STRATA, block, facets, snow_cap
from mesh import V, Y, blend, tint, unit
from wildground import BED
from wildleaf import radial

from landform import BORDER, STONE, fan

GRANITE = ('847d84', '6e6871', 'a59d90', '54515a')
GRAVEL = ('897064', 'a69076', '725f50', '8e887b', 'b0a592')
DARK = ('444458', '525365', '454554', '5f6271')
SUMMER = ('789b35', '678430', 'a1ad3a', 'babb47', '769745')
DRY = ('a3712e', 'ad8440', 'c59033', 'af6531', 'd7a447')
STRAW = ('998457', 'b99858', 'b7a278', '80633d')


def chart(m, ps, n, rng):
    across = unit(np.cross(n, Y)) if abs(n[1]) < 0.92 else unit(ps[1] - ps[0])
    vertical = np.cross(n, across)
    if vertical[1] > 0:
        vertical = -vertical
    uv = np.column_stack([ps @ across, ps @ vertical])
    uv -= uv.min(axis=0)
    uv *= min(115, (STONE - 20) / max(0.001, uv.max()))
    free = STONE - uv.max(axis=0) - 17
    return uv + [m.paint.width + 2 * BORDER + 8 + rng.random() * free[0], 8 + rng.random() * free[1]]


def outcrop(
    m,
    at,
    size,
    seed,
    stone='gneiss',
    style='slab',
    *,
    snow=False,
    wet=False,
    far=False,
    slope=0,
    lean=0,
    shade=1,
):
    """The dimensions are full spans. Anchor at the middle of the flat sole.
    Slope tilts the bed around Z. Lean shifts upper layers towards +Z.
    """
    rng = Random(seed)
    w, h, d = size
    raw, polys = block(size, seed, style, rng.random() * pi)
    pts = (raw - raw.min(axis=0)) / np.ptp(raw, axis=0)
    pts = (pts - V(0.5, 0, 0.5)) * size
    pts[:, 2] += pts[:, 1] * lean
    pts[:, 1] += slope * pts[:, 0]
    pts += at
    # Account for the downhill corner of an inclined base.
    pts[:, 1] += max(0, BED + 0.003 - pts[:, 1].min())
    low, mid, hi, vein = STRATA[stone]
    middle = blend(mid, vein, rng.uniform(0.03, 0.24))
    if wet:
        middle = blend(middle, low, 0.61)
    shadow = blend(low, middle, 0.38 if wet else 0.57)
    rim = blend(hi, middle, 0.53)
    large = max(size) > 0.37
    if far or not large:
        planes = ((pts[face], 'plane') for face in polys)
    else:
        planes = facets(pts, polys, min(w, d, h * 1.7) * (0.041 if style == 'column' else 0.054), rng)
    for face, kind in planes:
        normal = unit(np.cross(face[1] - face[0], face[2] - face[0]))
        uv = None
        if kind == 'plane':
            f = normal[1]
            lit = blend(shadow, middle, np.clip(0.78 + 0.59 * f, 0, 1))
            if f > 0.55:
                lit = blend(lit, hi, 0.19)
            value = rng.uniform(0.93, 1.14) * shade
            if large and f > -0.75 and not far:
                uv = chart(m, face, normal, rng)
                value *= 1.08
        else:
            lit = blend(middle, rim, 0.72 if normal[1] > 0 else 0.21)
            value = shade
        layer = np.clip((face[:, 1] - at[1]) / h, 0, 1)
        cols = tint(lit, value * (0.74 + 0.30 * layer[:, None]))
        m.face(face, cols, uv=uv)
    if snow and large and not far:
        snow_cap(m, pts, polys, pts.mean(axis=0), min(w, d), seed * 3 + 1)


def rock_group(m, land, items, seed, stone='gneiss', style='slab', *, split=0.57):
    """x, z, width, exposed height, depth. Embed each stone by its radius."""
    for i, (x, z, w, h, d) in enumerate(items):
        base = land.surface(x, z)
        exposed = h * (0.80 if land.span == 4 else 0.63)
        low = min(
            land.surface(x + u * w * 0.49, z + v * d * 0.49) for u in (-1, 0, 1) for v in (-1, 0, 1)
        )
        burial = max(0.083, min(w, d) * 0.41, base - low + 0.03)
        at = V(x, max(-0.28, base - burial), z)
        height = exposed + base - at[1]
        shape = 'round' if style == 'slab' and i % 3 == 0 else style
        outcrop(
            m,
            at,
            (w, height, d),
            seed + 13 * i,
            stone,
            shape,
            snow=land.winter,
            far=land.far,
            slope=0.18 * sin(3 * i + seed),
            shade=0.91 + i % 4 * 0.045,
        )
        if w > split and h > 0.14 and not land.far:
            # The broken toe of a bed breaks up the otherwise straight foot.
            sign = -1 if i % 2 else 1
            a, b = x + 0.26 * sign * w, z + d * 0.36
            if max(abs(a) + 0.39 * w, abs(b) + 0.4 * d) > land.half - 0.03:
                continue
            p = land.point(a, b)
            low = min(land.surface(a + u * w * 0.33, b + v * d * 0.33) for u in (-1, 1) for v in (-1, 1))
            tuck = max(-0.24, low - 0.08)
            outcrop(
                m,
                V(a, tuck, b),
                (0.66 * w, p[1] - tuck + 0.44 * exposed, 0.64 * d),
                seed + 66 * i + 21,
                stone,
                'round',
                snow=land.winter,
                slope=0.09 * sin(i * 12 + 2.13),
                shade=0.88,
            )


def bloom(m, p, rng, colour, height):
    """Tiny flower accents for an established patch of grass."""
    p1 = p + height * V(rng.uniform(-0.25, 0.39), 1, rng.uniform(-0.18, 0.15))
    m.cylinder(p, p1, (height * 0.026, height * 0.017), '6d8039', n=3, caps=False)
    rad = height * rng.uniform(0.13, 0.19)
    for j in range(5):
        u = radial(j * 2 * pi / 5)
        v = V(-u[2], 0, u[0])
        q = p1 + rad * u
        m.face(
            [p1, q + v * rad * 0.43, q + rad * (u * 0.36 + Y * 0.36), q - v * rad * 0.43],
            [tint(colour, 0.68), colour, colour, colour],
            Y,
        )
    m.lathe(p1, [(rad * 0.49, -rad * 0.08), (rad * 0.31, rad * 0.26)], 5, 'ecaa39', caps=(False, True))


def tussocks(m, land, centres, seed, *, blossoms=(), count=7):
    """Cluster tufts along a contour, giving snowy states a few bare stalks."""
    if land.far:
        return
    rng = Random(seed)
    blooms = Random(seed + 28)
    palette = STRAW if land.winter else DRY if land.season == 'autumn' else SUMMER
    for i, (x, z, r) in enumerate(centres):
        for k in range(count):
            a = x + r * rng.uniform(-1, 1)
            b = z + r * rng.uniform(-0.57, 0.57)
            reach = rng.uniform(0.083, 0.181)
            if max(abs(a), abs(b)) > land.half - 1.16 * reach:
                continue
            if land.winter and k % 4:
                continue
            p = land.point(a, b, -0.008)
            fan(m, p, reach * (0.76 if land.winter else 1.05), rng, palette, blades=5)
            if blossoms and not land.winter and land.season == 'summer' and k % 2 and i % 3 != 2:
                bloom(m, p, blooms, blooms.choice(blossoms), reach * 1.43)


class FaceDepth:
    """Nearest point looking down −Z or −Y on a finished piece of rock.
    Use the exported triangles for draping stems and hanging icicles."""

    def __init__(self, m, *, axis=2, start=0):
        triangles = np.array(
            [[ps[0], ps[i], ps[i + 1]] for ps, *_ in m.faces[start:] for i in range(1, len(ps) - 1)]
        )
        plan = triangles[:, :, [0, 3 - axis]]
        mats = plan[:, 1:] - plan[:, :1]
        keep = abs(np.linalg.det(mats)) > 1e-9
        self.maps = np.linalg.inv(mats[keep])
        self.origin = plan[keep, 0]
        self.depth = triangles[keep, :, axis]

    def __call__(self, x, q, first=False):
        uv = np.einsum('ni,nij->nj', V(x, q) - self.origin, self.maps)
        sel = (uv[:, 0] >= -1e-8) & (uv[:, 1] >= -1e-8) & (uv.sum(axis=1) <= 1 + 1e-8)
        if not np.any(sel):
            return None
        tri = self.depth[sel]
        hits = tri[:, 0] + np.sum((tri[:, 1:] - tri[:, :1]) * uv[sel], axis=1)
        if first:
            roof = hits[hits > 0.01]
            return float(roof.min()) if len(roof) else None
        return float(hits.max())


def trailers(m, face, seed, spots, winter=False):
    """Tapered runners follow the front of an overhang. Let them hang
    clear of its underside rather than tracing the recess backwards."""
    rng = Random(seed)
    for x0, y0, length in spots:
        for j in range(5):
            dx = (j - 2) * 0.083 + rng.uniform(-0.023, 0.023)
            x = x0 + dx
            n = max(3, int(length * (1 - abs(dx) * 2.31) / 0.078))
            points = []
            for i in range(n):
                u = x + 0.043 * sin(2 * dx + 1.52 * j + 0.67 * i)
                h = y0 - i * 0.078
                d = face(u, h)
                if d is None:
                    break
                if points:
                    d = max(d + 0.035, points[-1][2] - 0.018)
                else:
                    d -= 0.04
                points.append(V(u, h, d))
            if len(points) < 3:
                continue
            if winter:
                # A few empty runners remain after the leaves fall.
                if j % 2:
                    m.pipe(points, [0.011 - 0.006 * i / n for i in range(len(points))], '5d4936', n=4)
                continue
            m.pipe(points, [0.014 - 0.008 * i / n for i in range(len(points))], '60622f', n=4)
            for i, p in enumerate(points[1:]):
                c = rng.choice(['9eab3c', '6c8939', '577637', '6a933b', '849c3b'])
                angle = 0.73 * (-1 if (i + j) % 2 else 1) + rng.uniform(-0.3, 0.3)
                r = 0.126 * (1 - 0.49 * i / n) * rng.uniform(0.82, 1.18)
                axis = V(sin(angle), -cos(angle), 0.25) * r
                wing = V(cos(angle), sin(angle), -0.06) * r * 0.58
                tip = p + axis
                rib = p + 0.4 * axis + V(0, 0, 0.24 * r)
                for sign in (-1, 1):
                    lobe = p + wing * sign + 0.169 * axis
                    m.face([p, lobe, rib], [tint(c, 0.67), c, tint(c, 1.26)], V(0, 0, 1))
                    m.face([rib, lobe, tip], [tint(c, 1.22), c, tint(c, 1.07)], V(0, 0, 1))

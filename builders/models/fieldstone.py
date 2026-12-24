"""Cut a block on bedding and joint planes, bevel each edge once, then paint
the exposed planes in their own charts. Coordinates below are in metres.
"""

from collections import defaultdict
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, blend, mix, rgb, tint, unit
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull, HalfspaceIntersection

# Shadow, matrix, fresh fracture and mineral inclusion.
STRATA = {
    'granite': ('494458', '898493', 'cdc4b7', 'b99073'),
    'gneiss': ('394553', '777f89', 'c2c6bd', 'b6a188'),
    'chalk': ('68555a', 'baa589', 'f9e5bb', '998978'),
    'slate': ('35394b', '697488', 'a1b4c3', '7c7889'),
    'sandstone': ('743d3b', 'bd714b', 'ffca84', 'd98c65'),
    'basalt': ('2c2e3f', '545764', '999695', '817473'),
    'jasper': ('4d3540', 'a55645', 'efa571', 'd27942'),
}


def block(size, seed, style, yaw):
    """Convex intersection in block coordinates. A flat sole survives every cut."""
    rng = Random(seed)
    planes = [V(0, -1, 0), V(rng.uniform(-0.17, 0.17), 1, rng.uniform(-0.16, 0.1))]
    sides = {'column': 6, 'slab': 6, 'round': 8, 'fin': 5}.get(style, 7)
    for i in range(sides):
        a = (i + rng.uniform(-0.16, 0.16)) * tau / sides + yaw
        taper = rng.uniform(-0.17, 0.19)
        if style == 'fin':
            taper += 0.25
        if style == 'column':
            taper *= 0.18
        radial = X * cos(a) + Z * sin(a)
        planes.append((radial + taper * Y) / rng.uniform(0.86, 1.02))
        # Shoulder and foot cuts, deliberately staggered along the joint.
        if style != 'column' and (i % 2 == 0 or style == 'round'):
            b = a + rng.uniform(-0.31, 0.38)
            cut = X * cos(b) + Z * sin(b)
            h = {'fin': 1.14, 'slab': 1.65, 'round': 1.32}.get(style, 1.49)
            planes.append((cut + Y * 0.92) / (h + rng.uniform(-0.14, 0.14)))
            planes.append((radial - Y * 0.85) / rng.uniform(1.24 if style == 'round' else 1.37, 1.73))
        elif style == 'column' and i % 3 == 1:
            planes.append((radial + Y * 0.75) / 1.61)
    planes = np.array(planes)
    raw = HalfspaceIntersection(np.column_stack((planes, -np.ones(len(planes)))), O).intersections
    points = (raw + Y) * np.array(size) * 0.5
    polys = []
    for normal, mask in zip(planes / size, np.abs(planes @ raw.T - 1) < 1e-7):
        face = np.flatnonzero(mask)
        if len(face) < 3:
            continue
        offsets = points[face] - points[face].mean(0)
        u = unit(offsets[0])
        v = unit(np.cross(normal, u))
        polys.append(face[np.argsort(np.arctan2(offsets @ v, offsets @ u))].tolist())
    return points, polys


def facets(points, polys, width, rng):
    """Stop bevels short of the next vertex, even on narrow chips."""
    edges = defaultdict(list)
    corners = defaultdict(list)
    for poly in polys:
        face = points[poly]
        centre = face.mean(0)
        edge = face - np.roll(face, 1, axis=0)
        room = np.linalg.norm(np.cross(centre - face, edge), axis=1) / np.linalg.norm(edge, axis=1)
        # Keep each inset parallel to its parent. Thin faces get smaller cuts.
        amount = min(0.24, width * rng.uniform(0.68, 1.18) / np.mean(room))
        inner = mix(face, centre, amount)
        for idx, q in zip(poly, inner):
            corners[idx].append(q)
        yield np.array(inner), 'plane'
        for i, idx in enumerate(poly):
            j = poly[i - 1]
            edges[min(j, idx), max(j, idx)].append([inner[i - 1], inner[i]])
    for edge in edges.values():
        a, b = edge
        # Both faces share the same cut along this edge.
        yield np.array([a[1], a[0], b[1]]), 'lip'
        yield np.array([b[1], b[0], a[1]]), 'lip'
    for i, ps in corners.items():
        a, b, c = ps
        if np.dot(np.cross(b - a, c - a), points[i] - a) < 0:
            b, c = c, b
        yield np.array([a, b, c]), 'chip'


def streak(draw, a, b, w, ink):
    a, b = np.array(a), np.array(b)
    dx, dy = b - a
    side = np.array([-dy, dx]) * w / max(0.0001, np.hypot(dx, dy))
    draw.polygon(
        [
            tuple(p)
            for p in (
                a,
                a * 0.82 + b * 0.18 + side,
                a * 0.21 + b * 0.79 + side * 0.5,
                b,
                a * 0.36 + b * 0.64 - side * 0.57,
                a - side * 0.24,
            )
        ],
        ink,
    )


def ink(c):
    return tuple(np.clip(c, 0, 255).astype(int))


def wash(chart):
    """A few broad gouache strokes, mineral seams and a split from an edge."""
    pts, colour, stone, rng, cracked = chart
    shade, mid, light, vein = map(rgb, STRATA[stone])
    w, h = np.ceil(pts.max(0) + 4).astype(int)
    im = Image.new('RGB', (w, h), ink(colour))
    d = ImageDraw.Draw(im)
    slope = rng.uniform(-0.29, 0.16)
    for scale, count in ((0.39, 13), (0.18, 27), (0.065, 31)):
        for i in range(count):
            a = np.array([rng.uniform(-0.3, 1.2) * w, rng.random() * h])
            length = w * rng.uniform(0.45, 1.65) * scale
            b = a + [length, length * (slope + rng.uniform(-0.19, 0.19))]
            pigment = rng.choice((light, shade, vein, mid))
            c = blend(colour, pigment, rng.uniform(0.06, 0.26))
            streak(d, a, b, h * scale * rng.uniform(0.035, 0.44), ink(c))
    if stone in ('sandstone', 'slate', 'gneiss', 'jasper'):
        for _ in range(rng.randint(1, 4)):
            y = rng.random() * h
            a, b = (0, y), (w, y + w * slope)
            streak(d, a, b, 0.022 * h, ink(blend(colour, shade, 0.42)))
            streak(
                d,
                np.array(a) - [0, 0.023 * h],
                np.array(b) - [0, 0.023 * h],
                0.014 * h,
                ink(blend(colour, vein, 0.59)),
            )
    for i, b in enumerate(pts):
        a = pts[i - 1]
        if rng.random() < 0.62:
            streak(
                d,
                mix(a, b, rng.uniform(0.02, 0.33)),
                mix(a, b, rng.uniform(0.55, 0.95)),
                min(w, h) * 0.034,
                ink(blend(colour, light, 0.45)),
            )
    if cracked:
        i = max(range(len(pts)), key=lambda j: np.linalg.norm(pts[j] - pts[j - 1]))
        start = mix(pts[i], pts[i - 1], rng.uniform(0.22, 0.8))
        vec = (pts.mean(0) - start) * 1.45
        side = np.array([-vec[1], vec[0]])
        last = start
        for t in (0.16, 0.36, 0.48, 0.86, 1.0):
            q = start + vec * t + side * rng.uniform(-0.11, 0.11)
            width = min(w, h) * 0.026 * (1.14 - t)
            offset = [width, -width * 0.85]
            streak(d, last + offset, q + offset, width, ink(blend(colour, light, 0.77)))
            streak(d, last, q, max(0.6, width), ink(blend(shade, colour, t * 0.44)))
            if t == 0.36:
                streak(d, q, q + 0.25 * side + 0.13 * vec, max(0.55, width * 0.55), ink(shade))
            last = q
    return im


class Mineral:
    """Pack projected plane charts by height. Each gets a paint bleed border."""

    def __init__(self, charts, size=512, moss=False):
        self.size = (size + 192 if moss else size, size)
        self.pic = Image.new('RGB', self.size, 'white')
        if moss:
            self.pic.paste(felt(), (size, 0))
        pending = sorted(charts, key=lambda c: max(c[1][:, 1]), reverse=True)
        scale = size * 0.97 / np.sqrt(sum(np.prod(uv.max(0)) for _, uv, *_ in charts))
        while True:
            x, y, high = 24, 0, 0
            jobs = []
            for index, uv, *params in pending:
                pts = uv * scale + 4
                w, h = np.ceil(pts.max(0) + 4).astype(int)
                if x + w > size:
                    x, y, high = 0, y + max(24, high), 0
                if y + h > size or w > size:
                    break
                jobs.append((index, x, y, pts, params))
                x += w
                high = max(high, h)
            else:
                break
            scale *= 0.935
        self.coords = {}
        for index, x, y, pts, params in jobs:
            self.pic.paste(wash((pts, *params)), (x, y))
            self.coords[index] = pts + [x, y]

    def image(self):
        return self.pic.quantize(224, dither=Image.Dither.NONE)


def felt():
    """Tiny overlapping green leaves, painted once for all the cushions."""
    img = Image.new('RGB', (192, 192), '#d5dac3')
    d = ImageDraw.Draw(img)
    rng = Random(23)
    for i in range(3070):
        x, y = rng.random() * 192, rng.random() * 192
        r = rng.uniform(0.4, 3.9) if i < 750 else rng.uniform(0.38, 1.5)
        c = rng.choice(('#ffffde', '#bfd6a3', '#edf4b3', '#87b180', '#99af7a', '#ffffca', '#e2eb97'))
        d.ellipse((x - r, y - r * 0.77, x + r, y + r * 0.77), c)
    return img


def moss_blanket(m, crust, centre, size, seed, density):
    """Fit a second, soft shell around the chiselled hull. Its margin rolls
    into the rock, leaving the stone mesh and its painted faces unchanged.
    """
    rng = np.random.default_rng(seed)
    i = np.arange(density)
    turns = i * 2.39996323
    y = 1.0 - 1.65 * (i + 0.5) / density
    r = np.sqrt(1 - y * y)
    dirs = np.column_stack((r * np.cos(turns), y, r * np.sin(turns)))
    # Close the underside with a ring that stays buried in the stone.
    dirs = np.vstack((dirs, -Y))
    shell = ConvexHull(dirs)
    planes = ConvexHull(crust - centre).equations
    rays = dirs * size
    length = 1 / np.max(rays @ (planes[:, :3] / -planes[:, 3:]).T, axis=1)
    surface = rays * length[:, None]
    rel = surface / size

    def noise(freq):
        waves = rng.normal(0, 1, (3, 9))
        return np.cos(rel @ waves * freq + rng.uniform(0, tau, 9)).sum(1) * 0.42

    large = noise(7.5)
    small = noise(18.0)
    speck = noise(43.0)
    # Thickest above sheltered shoulders. Bare windows break up the outline.
    margin = rel[:, 1] + 0.103 * large + 0.058 * small + 0.041 * speck - 0.278
    cover = np.clip(margin * 9, 0, 1)
    depth = 0.014 + 0.014 * cover + 0.005 * large + 0.006 * small + 0.002 * speck
    depth = np.minimum(0.085, np.maximum(0.014, depth))
    lift = np.where(
        margin > 0, depth * (0.16 + 0.89 * np.sqrt(cover)), np.maximum(-0.09, margin * 0.35 - 0.007)
    )
    outward = dirs / size
    outward /= np.linalg.norm(outward, axis=1)[:, None]
    scale = min(1.6, min(size) * 1.12)
    pos = centre + surface * (1 + lift[:, None] * 1.82)
    colour = blend('213e2e', '5c853c', np.clip(1.06 * cover + 0.19 * small, 0, 1)[:, None])
    colour = blend(
        colour,
        'b7c959',
        np.clip(0.31 * small + 0.25 * large + 0.23 * speck + 0.12, 0, 0.84)[:, None] * cover[:, None],
    )
    uv = 96 + np.column_stack((dirs[:, 0], dirs[:, 2])) * 89
    for tri in shell.simplices:
        m.face(pos[tri], colour[tri], pos[tri].mean(0) - centre, uv=uv[tri], smooth='moss')

    # Short individual shoots on the ridges catch the light in profile.
    for k in rng.permutation(np.flatnonzero((cover > 0.29) & (dirs[:, 1] > 0.12)))[: density // 3]:
        p = pos[k]
        up = unit(outward[k] + Y)
        for j in range(3):
            a = rng.uniform(0, tau)
            d = V(cos(a), 0, sin(a))
            side = unit(np.cross(up, d))
            height = rng.uniform(0.014, 0.032) * scale
            tip = p + up * height + d * height * 0.65
            w = 0.34 * height * side
            colour = rng.choice(['809c39', '74973b', '97b844', 'abc455', '618331'])
            m.face(
                [p - up * height * 0.31 - w, p + up * height * 0.2 + w, tip],
                ['315127', colour, tint(colour, 1.34)],
                up + d,
            )
    # Small groups of spore capsules break the skyline where the moss is deep.
    for k in rng.permutation(np.flatnonzero((cover > 0.8) & (dirs[:, 1] > 0.4)))[: max(2, density // 125)]:
        p = pos[k]
        for _ in range(3):
            q = p + scale * (
                Y * rng.uniform(0.019, 0.054) + X * rng.uniform(-0.014, 0.014) + Z * rng.uniform(-0.012, 0.012)
            )
            m.cylinder(p - 0.008 * scale * Y, q, 0.0018 * scale, '9a6836', n=3)
            m.lathe(
                q,
                [(0.0036 * scale, 0), (0.004 * scale, 0.006 * scale), (0, 0.01 * scale)],
                4,
                'd09d40',
                axis=q - p,
            )


def snow_cap(m, points, polys, centre, scale, seed):
    """Build a closed mantle over all the upward ledges and turn its edge under."""
    rng = Random(seed)
    samples, edge = [], set()
    depth = 0.079 * min(1.5, scale)
    for face in polys:
        ps = points[face]
        n = unit(np.cross(ps[1] - ps[0], ps[2] - ps[0]))
        if n[1] < 0.35 or (min(ps[:, 1]) <= min(points[:, 1]) + 0.13 * np.ptp(points[:, 1]) and n[1] < 0.86):
            continue
        core = ps.mean(0)
        edge.update(face)
        samples.append(core + depth * 1.32 * Y)
        for p in ps:
            samples.append(mix(p, core, 0.13) + depth * rng.uniform(0.61, 1.18) * Y)
    for idx in sorted(edge):
        p = points[idx]
        out = p - centre
        outward = unit(V(out[0], 0, out[2]))
        samples.extend(
            [
                p + depth * (outward * 0.31 + Y * 0.24),
                p + depth * (outward * 0.21 - Y * rng.uniform(0.14, 0.52)),
                mix(p, centre, 0.2) - Y * depth * 0.4,
            ]
        )
    s = np.array(samples)
    hull = ConvexHull(s)
    for f, equation in zip(hull.simplices, hull.equations):
        normal = equation[:3]
        col = blend('91a7bf', 'fffef5', min(1, 0.56 + normal[1] * 0.6))
        m.face(s[f], col, normal, smooth='snow' if normal[1] > -0.3 else None)


def rock(m, charts, at, size, stone, seed, style='block', yaw=0, state='dry', slope=0, density=0):
    rng = Random(seed * 137)
    points, polys = block(size, seed, style, yaw)
    points[:, 1] += slope * points[:, 0]
    points += at
    shade, mid, light, vein = STRATA[stone]
    centre = points.mean(0)
    big = min(size) > 0.28
    width = min(size) * (0.033 if style == 'column' else 0.048)
    # Small pebbles keep the silhouette cuts but do not need edge loops.
    faces = (
        facets(points, polys, width, rng) if max(size) > 0.18 else ((points[poly], 'plane') for poly in polys)
    )
    first = len(m.faces)
    for i, (ps, kind) in enumerate(faces):
        n = unit(np.cross(ps[1] - ps[0], ps[2] - ps[0]))
        h = (ps[:, 1] - at[1]) / size[1]
        c = blend(mid, shade, max(0, 0.32 - 0.32 * n[1]))
        c = blend(c, rng.choice([light, vein, mid]), rng.uniform(0.03, 0.31))
        if kind != 'plane':
            c = blend(c, light, 0.30 if n[1] > -0.36 else 0.12)
        if state == 'wet':
            c = blend(c, shade, 0.43)
        colours = [tint(c, 0.82 + 0.24 * t) for t in h]
        if max(size) > 0.18 and kind == 'plane' and n[1] > -0.75:
            # Plumb faces follow the bedding, upper faces the longest edge.
            u = (
                unit(np.cross(n, Y))
                if abs(n[1]) < 0.81
                else unit(max((ps[j] - p for j, p in enumerate(np.roll(ps, 1, axis=0))), key=np.linalg.norm))
            )
            v = np.cross(u, n)
            if v[1] > 0:
                v = -v
            uv = np.column_stack([ps @ u, ps @ v])
            uv -= uv.min(0)
            if min(uv.max(0)) > max(size) * 0.092:
                charts.append(
                    (
                        len(m.faces),
                        uv,
                        c,
                        stone,
                        Random(seed * 103 + i),
                        big
                        and kind == 'plane'
                        and ((i == 1 and seed % 2 == 0) or (n[2] > 0.78 and 0.29 < h.mean() < 0.69)),
                    )
                )
                colours = [tint('ffffff', 0.78 + 0.26 * t) for t in h]
        m.face(ps, colours)
    if state == 'mossy':
        crust = np.concatenate([p for p, *_ in m.faces[first:]])
        moss_blanket(m, crust, centre, np.array(size), seed, density)
    if state == 'snowy':
        snow_cap(m, points, polys, centre, min(size[0], size[2]), seed)


def mass(parts, state='dry'):
    m = Mesh(rough=0.37 if state == 'wet' else 0.88, ao=0.13, both=state == 'mossy')
    charts = []
    density = max(150, round(1070 / len(parts) ** 0.81))
    for at, size, mineral, seed, kind, yaw, slope in parts:
        rock(m, charts, V(*at), size, mineral, seed, kind, yaw, state, slope, density)
    if charts:
        width = 512 if len(charts) < 55 else 768
        m.paint = Mineral(charts, width, state == 'mossy')
        if state == 'mossy':
            for p, c, uv, norm, n, group in m.faces:
                if group == 'moss':
                    uv[:, 0] += width
        for i, uv in m.paint.coords.items():
            ps, c, _, norm, n, s = m.faces[i]
            m.faces[i] = ps, c, uv, norm, n, s
    return m


def stone(size, mineral, seed, kind='block', at=(0, 0, 0), yaw=0, slope=0):
    return (at, size, mineral, seed, kind, yaw, slope)


def beds(width, depth, heights, mineral, seed, lean=0.05, slope=0.06):
    parts = []
    y = 0
    for i, h in enumerate(heights):
        w, d = width * (1 + 0.13 * sin(3.69 * i)), depth * (1 - 0.18 * sin(2.2 * i))
        dx = lean * i + 0.094 * width * sin(5 * i)
        parts.append(
            stone(
                (w, h, d),
                mineral,
                seed + i,
                'slab',
                (dx, y + dx * slope, 0.04 * depth * sin(i)),
                0.24 + 0.17 * i,
                slope if i else 0,
            )
        )
        y += h * 0.77
    return parts


def columns():
    parts = []
    for i, (x, z, h) in enumerate(
        [
            (-0.7, -0.57, 2.19),
            (0.04, -0.63, 3.12),
            (0.75, -0.53, 2.77),
            (-1.01, 0.02, 1.24),
            (-0.32, 0, 2.77),
            (0.38, 0.02, 2.1),
            (1.08, 0.12, 1.31),
            (-0.66, 0.64, 0.7),
            (0.01, 0.61, 1.27),
            (0.66, 0.72, 0.81),
        ]
    ):
        parts.append(stone((0.75, h, 0.78), 'basalt', 61 + i, 'column', (x, 0, z), 0))
    return parts


def scatter(minerals, seed, size, kind='round'):
    rng = Random(seed)
    stones = []
    for i in range(220):
        w = size * (0.23 + 0.81 * (1 - i / 220) ** 5)
        x = rng.uniform(-1.64, 1.64) * size
        z = rng.uniform(-1.08, 1.08) * size
        if (x / (size * 1.68)) ** 2 + (z / (size * 1.22)) ** 2 > 1:
            continue
        if any(np.hypot(x - a, z - b) < (width + w) * 0.48 for (a, _, b), (width, _, _), *_ in stones):
            continue
        stones.append(
            stone(
                (w, w * rng.uniform(0.36, 0.77), w * rng.uniform(0.49, 1.0)),
                rng.choice(minerals),
                seed + i,
                kind,
                (x, 0, z),
                rng.random() * pi,
            )
        )
        if len(stones) >= 17:
            break
    return stones


def make(add):
    shapes = [
        (
            'glacial-erratic',
            'Glacial erratic',
            'granite boulder',
            'A blunt granite shoulder with a deep split near the crown.',
            [stone((2.19, 1.56, 1.88), 'granite', 32, 'round')],
        ),
        (
            'gneiss-cleft',
            'Split gneiss',
            'gneiss boulder split pair',
            'A diagonal cleft between the high face and its smaller toe.',
            [
                stone((1.62, 1.84, 1.36), 'gneiss', 23, 'block', (-0.47, 0, -0.18), 0.4),
                stone((1.3, 1.01, 1.02), 'gneiss', 27, 'fin', (0.56, 0, 0.22), 0.15),
                stone((0.66, 0.53, 0.55), 'gneiss', 26, 'block', (0.2, 0, 0.68), 0.8),
            ],
        ),
        (
            'limestone-fin',
            'Limestone fin',
            'limestone chalk pinnacle',
            'A narrow blade of pale rock with two short buttresses on its sunward face.',
            [
                stone((1.47, 3.87, 1.15), 'chalk', 11, 'fin'),
                stone((0.71, 1.75, 0.86), 'chalk', 42, 'fin', (-0.46, 0, 0.31)),
                stone((0.92, 0.68, 0.68), 'chalk', 90, 'block', (0.62, 0, 0.18)),
            ],
        ),
        (
            'shale-shelf',
            'Shale shelf',
            'shale cliff ledge slate stacked',
            'Thin sloping beds step out over a dark cleft. The lip projects towards +Z.',
            beds(2.4, 1.64, [0.54, 0.23, 0.39, 0.22], 'slate', 17, -0.036),
        ),
        (
            'organ-pipes',
            'Basalt organ pipes',
            'basalt rock columns cliff hexagonal',
            'A crescent of jointed basalt with short broken columns across the front.',
            columns(),
        ),
        (
            'desert-hoodoo',
            'Sandstone hoodoo',
            'desert tower sandstone hoodoo red cliff',
            'A broad cap rests on a wind-scoured pillar of soft red sandstone.',
            [
                stone((1.94, 0.81, 1.46), 'jasper', 20, 'round'),
                stone((1.38, 1.83, 1.25), 'sandstone', 59, 'fin', (-0.03, 0.52, 0.03), 0.1),
                stone((1.13, 0.32, 0.91), 'jasper', 20, 'slab', (0.03, 2.08, 0.01)),
                stone((2.08, 0.63, 1.58), 'sandstone', 17, 'slab', (0.14, 2.29, -0.02), 0.35),
            ],
        ),
        (
            'red-rock-arch',
            'Red rock arch',
            'sandstone desert arch gateway',
            'Walk through along Z. The opening is narrowest just under the lintel.',
            beds(1.69, 1.83, [0.67, 0.96, 0.83, 0.96], 'sandstone', 51, 0.14, 0.085)
            + [
                ((x - 3.29, y, z), s, c, k, t, a, r)
                for (x, y, z), s, c, k, t, a, r in beds(
                    1.84, 1.74, [0.96, 1.6, 1.05], 'jasper', 32, -0.06, -0.052
                )
            ]
            + [
                stone((5.12, 1.08, 1.69), 'sandstone', 36, 'slab', (-1.52, 2.51, 0.04), 0.03, 0.05),
                stone((2.24, 0.51, 1.43), 'jasper', 37, 'slab', (-0.79, 3.34, 0.04), 0.09, 0.014),
            ],
        ),
        (
            'river-shingle',
            'River shingle',
            'river cobbles pebbles gravel beach',
            'A fan of river pebbles in slate, chalk and warm jasper.',
            scatter(['gneiss', 'slate', 'chalk', 'jasper'], 27, 0.23),
        ),
        (
            'slate-scree',
            'Slate scree',
            'scree talus flakes gravel slate',
            'Loose angular fragments for the toe of a cliff.',
            scatter(['slate', 'slate', 'gneiss'], 85, 0.48, 'slab'),
        ),
        (
            'limestone-seat',
            'Limestone table rock',
            'limestone rock shelf slab flat',
            'A flat cap with a recessed foot for a ledge or a seat.',
            [
                stone((1.23, 0.38, 0.77), 'chalk', 65, 'block'),
                stone((1.91, 0.34, 1.29), 'chalk', 42, 'slab', (0.02, 0.28, 0.06)),
            ],
        ),
        (
            'tor-of-stones',
            'Granite tor',
            'granite boulders summit weathered pile',
            'Rounded blocks ride high on an uneven base. The top block leans to the left.',
            [
                stone((2.09, 1.31, 1.74), 'granite', 33, 'round'),
                stone((1.6, 0.94, 1.43), 'granite', 44, 'round', (0.27, 1.12, 0.08), 0.24),
                stone((1.71, 0.94, 1.49), 'granite', 38, 'round', (-0.07, 1.82, 0.06), 0.58, -0.13),
                stone((0.94, 0.94, 0.95), 'granite', 36, 'round', (-0.75, 0, 0.48), 0.91),
            ],
        ),
        (
            'river-paver',
            'Skipping stone',
            'river cobble stepping stone flat boulder',
            'A low blue-grey cobble with a flat crown for a shallow river crossing.',
            [stone((0.68, 0.22, 0.5), 'gneiss', 82, 'round')],
        ),
    ]
    for slug, name, tags, text, parts in shapes:
        if slug == 'red-rock-arch':
            parts = [((x + 1.5, y, z), *rest) for (x, y, z), *rest in parts]
        choices = []
        small = slug in ('river-paver', 'slate-scree', 'river-shingle')
        if slug in ('glacial-erratic', 'gneiss-cleft', 'tor-of-stones'):
            choices.append(
                (
                    'mossy',
                    'Mossy',
                    'Deep green cushions with short shoots and amber spore capsules grow across the shoulders.',
                )
            )
        if not small:
            choices.append(('snowy', 'Snowy', 'Wind-packed snow rests on the exposed ledges.'))
        if small:
            choices.append(('wet', 'Wet', 'Darker, smoother surfaces fresh from the water.'))
        add(
            slug,
            name,
            'Nature',
            'rock rocks stone formation environment ' + tags,
            text + ' Set the base at ground level.',
            lambda p=parts: mass(p),
            (24, 39 if small else 24),
            base=('dry', 'Dry'),
            states=[(s, n, d, lambda p=parts, s=s: mass(p, s)) for s, n, d in choices],
            section='Rocks',
        )

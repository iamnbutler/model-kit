"""Four free-standing reliefs with a common datum at the foot of the nearest hill.
Keep the projected skyline and bake the fine-scale rock and ice into an unlit map.
"""

from functools import lru_cache

import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import maximum_filter
from scipy.spatial import Delaunay

from alpinesky import blend, display, sat, smooth, tone

# Profile coordinates, distance from the mill, half-depth and snow line in metres.
PROFILES = [
    # Far forest edge, exposed saddle, two snow ranges.
    (
        [
            (-73, 18),
            (-46, 23),
            (-35, 21),
            (-29, 22),
            (-19, 19),
            (-12, 17),
            (-6, 15),
            (1, 10),
            (9, 9),
            (21, 14),
            (36, 19),
            (47, 24),
            (65, 22),
        ],
        61,
        18,
        32,
    ),
    (
        [
            (-92, 29),
            (-60, 31),
            (-48, 30),
            (-35, 25),
            (-18, 19),
            (-4, 16),
            (0, 18),
            (5, 20),
            (8, 19),
            (18, 25),
            (33, 28),
            (52, 38),
            (61, 42),
            (80, 32),
        ],
        91,
        27,
        35,
    ),
    (
        [
            (-119, 35),
            (-88, 48),
            (-61, 36),
            (-41, 39),
            (-17, 22),
            (-11, 25),
            (-4, 29),
            (2, 34),
            (8, 37),
            (12, 42),
            (19, 47),
            (21, 51),
            (24, 55),
            (31, 43),
            (36, 41),
            (40, 44),
            (46, 42),
            (47, 39),
            (55, 38),
            (60, 35),
            (70, 31),
            (86, 52),
            (114, 39),
        ],
        136,
        40,
        37.4,
    ),
    (
        [
            (-121, 32),
            (-83, 34),
            (-67, 42),
            (-55, 36),
            (-50, 51),
            (-41, 47),
            (-36, 45),
            (-30, 46),
            (-21, 39),
            (-16, 40),
            (-11, 37),
            (-8, 37),
            (9, 31),
            (29, 31),
            (56, 39),
            (72, 49),
            (105, 45),
            (128, 44),
        ],
        157,
        35,
        37.1,
    ),
]

FRONT = PROFILES[0][1] - 1.15 * PROFILES[0][2]
EYE = (0.0, 5.68, round(29.6 + FRONT, 2))


def rgb(value):
    c = tone(list(bytes.fromhex(value))) / 255.0
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def mix(a, b, u):
    if isinstance(a, str):
        a = rgb(a)
    if isinstance(b, str):
        b = rgb(b)
    return blend(a, b, u[..., None])


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)


NOISE = np.random.default_rng(296).uniform(-1, 1, (512, 512)).astype('f')


def noise(x, y, seed):
    p = np.floor(x).astype('i')
    q = np.floor(y).astype('i')
    a = smooth(0.0, 1.0, x - p)
    b = smooth(0.0, 1.0, y - q)

    def at(i, j):
        return NOISE[(q + j + seed * 13) & 511, (p + i + seed * 47) & 511]

    return blend(blend(at(0, 0), at(1, 0), a), blend(at(0, 1), at(1, 1), a), b)


def hills(x, y, s, seed):
    return (
        noise(x / s, y / s, seed)
        + 0.47 * noise((x + y * 1.91) / s, (y - x * 1.91) / s, seed + 1)
        + 0.225 * noise(x * 4.54 / s, y * 4.54 / s, seed + 2)
    )


def reduce(x, y, h, budget):
    """Preserve the skyline in the approach view and the footprint on Y=0.
    Refine the broad triangulation at the worst remaining height errors.
    """
    rows, cols = h.shape
    xy = np.column_stack([x.ravel(), y.ravel()])
    keep = np.zeros(h.shape, bool)
    keep[::12, ::11] = True
    keep[[0, -1], ::11] = True
    keep[::12, [0, -1]] = True
    keep[-1, -1] = True
    angle = (h - EYE[1]) / (y + EYE[2] - FRONT)
    keep[angle.argmax(axis=0), np.arange(cols)] = True
    while True:
        ids = np.flatnonzero(keep)
        triangulation = Delaunay(xy[ids])
        if len(ids) >= budget:
            break
        predicted = LinearNDInterpolator(triangulation, h.ravel()[ids])(x, y)
        err = np.abs(h - predicted)
        err[keep] = 0.0
        # Weight projection and local spacing to avoid throwing most of the
        # budget at either the back slopes or a single fractured face.
        score = err * (0.37 + 0.78 * smooth(-0.018, 0.21, angle))
        best = np.flatnonzero((score == maximum_filter(score, 5)) & (score > 0.016))
        left = min(budget - len(ids), max(96, budget // 4))
        if not len(best):
            break
        keep.flat[best[np.argsort(score.ravel()[best])[-left:]]] = True
    row, col = np.divmod(ids, cols)
    p = np.stack([x.ravel()[ids], h.ravel()[ids], FRONT - y.ravel()[ids]], axis=-1)
    uv = np.stack([(col + 0.5) / cols, (row + 0.5) / rows], axis=-1)
    faces = triangulation.simplices
    normals = np.zeros_like(p)
    a, b, c = p[faces].transpose(1, 0, 2)
    area = np.cross(b - a, c - a)
    for corners in faces.T:
        np.add.at(normals, corners, area)
    return p, unit(normals), uv, faces


@lru_cache(maxsize=4)
def terrain(n):
    """Generate the same spurs and rock faces in all four seasons."""
    knots, depth, reach, snowline = PROFILES[n]
    res = (0.46, 0.47, 0.34, 0.41)[n]
    w = (76.0, 90.0, 100.0, 100.0)[n]

    def axis(a, b):
        return np.linspace(a, b, round(abs(a - b) / res) + 1, dtype='f')

    x, y = np.meshgrid(axis(-w, w), axis(depth - reach * 1.15, depth + reach * 1.15))
    rng = np.random.default_rng(99 + n)
    x[:, 1:-1] += rng.uniform(-0.28, 0.28, x[:, 1:-1].shape) * res
    y[1:-1] += rng.uniform(-0.28, 0.28, y[1:-1].shape) * res
    centre = depth + 2.8 * np.sin(x * 0.145 + n * 2.2) + noise(x * 0.069, y * 0.001, n * 4) * 3.9
    t = y - centre
    shift = 0.61 * hills(x, y, 6.1, 55)
    crest = np.interp(x + shift, *np.array(knots).T)
    foot = np.abs(t) / reach
    ridge = 1.0 - foot**1.047 * 0.91
    u = x + 0.24 * np.sin(0.129 * x) * t + 0.53 * hills(x, y, 7.0, 39)
    chutes = np.abs(hills(u * 0.77, y * 0.16, 4.13, 42 + n * 7))
    needles = np.abs(hills(u * 0.93, y * 0.42, 1.54, 32 + n * 3))
    striae = noise(x * 2.9, y * 0.9, 41)
    scatter = hills(x, y, 10.0, n + 5) * 1.7 + 0.78 * hills(x, y, 4.0, 41) + 0.46 * hills(x, y, 1.82, 43)
    crinkle = 0.53 * noise(u * 1.1, y * 0.62, 21) + 0.13 * striae
    relief = (0.34, 0.66, 1.0, 1.0)[n]
    height = crest * ridge + relief * (
        scatter + (chutes - 0.57) * 4.69 * sat(foot * 3.13) + 1.31 * needles + crinkle
    )
    height -= 4.5 * smooth(0.84, 1.12, foot)
    # Bring every edge right down to ground, including the reverse slope.
    height = np.maximum(height, 0.19) * smooth(0.0, w * 0.21, w - np.abs(x))
    height *= smooth(0.0, 0.154, 1.15 - np.abs(y - depth) / reach)
    height[[0, -1], :] = 0.0
    height[:, [0, -1]] = 0.0
    mesh = reduce(x, y, height, (1460, 1940, 3500, 2700)[n])
    # Compare the local normal with a much broader one taken along each spur.
    dy, dx = np.gradient(height, res)
    dx2 = (np.roll(height, -5, 1) - np.roll(height, 5, 1)) / (10.0 * res)
    dy2 = (np.roll(height, -5, 0) - np.roll(height, 5, 0)) / (10.0 * res)
    slope = 0.64 * np.hypot(dx, dy) + 0.36 * np.hypot(dx2, dy2)
    normal = unit(np.stack([-dx, -dy, np.ones_like(dx)], axis=-1))
    wide = unit(np.stack([-dx2, -dy2, np.full_like(dx, 0.79)], axis=-1))
    look = unit(normal * 0.48 + wide * 0.52)
    iron = sat(0.41 + 0.19 * hills(x, y, 4.87, 51) + 0.14 * striae + 0.086 * crinkle)
    local = 1.9 * hills(x, y, 7.5, 35) + noise(x * 0.68, y * 0.36, 22) * 0.78
    local += 0.84 * hills(u * 0.8, y * 0.32, 1.04, 22)
    ice = height - snowline + (1.42 - slope) * 8.14 + 0.34 * local + 2.56 * chutes + 1.76 * needles
    foothill = smooth(11.0, 22.0, height + 1.76 * slope + chutes)
    return mesh, height, look, iron, foothill, ice, res


def paint(n, season):
    mesh, h, normals, iron, foothill, ice, res = terrain(n)

    def pick(*variants):
        return variants[season]

    key = unit(tone([pick(-1, 1, 1, -1) * 1.53, -0.21, 0.5 if season == 3 else 0.92]))
    ndl = (normals * key).sum(-1)
    # Broad overlapping spurs cast shadows across their neighbours.
    blocked = 0.0
    for s in (2, 5, 9, 14, 20, 28, 39):
        front = np.roll(h, -int(s * np.sign(key[0])), 1)
        front = np.roll(front, round(0.15 * s), 0)
        blocked = np.maximum(
            blocked, smooth(-0.26, 0.29, (front - h) / (s * res) - key[2] / abs(key[0]))
        )
    direct = smooth(-0.14, 0.73, ndl) * (1.0 - blocked)
    direct = 0.74 * direct + 0.26 * np.round(direct * 3.0) / 3.0
    rock = mix('283554', '5b6275', iron)
    toe = mix(
        pick('234957', '1b4042', '303b48', '33486c'), pick('53847b', '517658', '8d6944', 'a2b0cb'), iron
    )
    coat = mix(toe, rock, foothill)
    snow = smooth(-0.81, 0.91, ice - pick(-5.5, 3.62, 0.03, -16.5))
    if n == 0 and season != 3:
        snow *= 0.0
    coat = mix(coat, 'f4f7ff', snow)
    ambient = rgb(pick('809bc5', '799bd0', '7b8ebb', '7484b1'))
    sun = rgb(pick('fff0df', 'ffe9d4', 'ffc688', 'ffa082'))
    coat *= ambient * (0.79 + 0.3 * sat(h / 57.0))[..., None] + (direct * 1.31)[..., None] * sun
    # Separate successive ridges with a shallow band of lit valley mist.
    blue = rgb(pick('85acc6', '6298c9', '9489a3', '9b8da9'))
    mist = rgb(pick('c4eaf9', 'b1ddfa', 'ffcca0', 'faaca4'))
    fog = blend(blue, mist, smooth(24.0, 5.0, h)[..., None] * 0.76)
    optical = (0.205, 0.34, 0.437, 0.545)[n] + 0.12 * sat((35.0 - h) / 20.0)
    optical += 0.2 * np.exp(-(((h - 10.3) / 4.24) ** 2)) + pick(0.061, 0, 0, 0.067)
    coat = mix(coat, fog, optical)
    air = tone(pick((0.59, 0.80, 1.05), (0.37, 0.60, 0.926), (0.56, 0.654, 0.851), (0.67, 0.65, 0.80)))
    if n == 0:
        coat = blend(coat, air, 0.24)
    else:
        coat = mix(coat, air * 0.87, 0.26 + 0.50 * smooth(31.0, 9.0, h))
    return (*mesh, Image.fromarray(np.uint8(display(coat, season) * 255 + 0.5)))


def fir_sheet(season):
    """Eight small evergreen silhouettes. Frost stays on the upper branch edges."""
    from PIL import ImageDraw

    base = tone([(121, 160, 184), (88, 129, 164), (132, 123, 144), (146, 128, 161)][season])
    fog = tone([(170, 199, 213), (133, 173, 200), (189, 159, 156), (189, 155, 180)][season])
    sheet = Image.new('RGBA', (320, 288), (*base.astype(int), 0))
    draw = ImageDraw.Draw(sheet)
    rng = np.random.default_rng(2216)
    for slot in range(8):
        x0 = 80 * (slot % 4) + 40
        y0 = 144 * (slot // 4) + 6
        bend = rng.uniform(-4.0, 4.0)
        shade = base + rng.uniform(-7, 9)
        draw.line((x0 + bend, y0 + 3, x0, y0 + 140), fill=tuple(shade.astype(int)), width=2)
        for i in range(18, 0, -1):
            t = i / 19.0
            y = y0 + 4 + 117 * t
            x = x0 + bend * (1.0 - t)
            hue = blend(shade, fog, 0.63 * t**2) + rng.uniform(-3, 6)
            for side in [-1, 1]:
                reach = side * (3.0 + 30 * t**0.8) * rng.uniform(0.56, 1.03)
                dip = rng.uniform(6, 12) + t * rng.uniform(-4, 3)
                pts = [
                    (x, y - 10),
                    (x + reach * 0.85, y + dip * 0.41),
                    (x + reach, y + dip),
                    (x + reach * 0.55, y + dip * 0.71),
                    (x + reach * 0.48, y + dip + 2),
                    (x, y + dip * 0.36),
                ]
                draw.polygon(pts, fill=tuple(hue.astype(int)))
                if season == 3 and (i + slot) % 3:
                    draw.line(pts[:2], fill=(219, 197, 219), width=3)
    return sheet


def timberline(season):
    """Thin stands flanking the saddle. Crossed planes keep them visible from either bank."""
    points = terrain(0)[0][0]
    floor = LinearNDInterpolator(points[:, [0, 2]], points[:, 1])
    # Centre along the ridge, spread, depth below the skyline and stand size.
    groups = [
        (-54, 4, 2, 12),
        (-44, 3, 1, 15),
        (-37, 4, 5, 9),
        (-30, 5, 1.2, 24),
        (-26, 2.6, 5.8, 13),
        (-20, 2.9, 2.0, 20),
        (-16, 3.6, 5.0, 16),
        (-13, 2.8, 0.24, 17),
        (-9.3, 2.8, 2.6, 11),
        (-5.5, 1.9, 1.3, 8),
        (12.8, 1.5, 2.4, 4),
        (16.6, 2.3, 0.89, 8),
        (20, 2.7, 4.5, 14),
        (23.7, 2.8, 0.65, 18),
        (28.4, 3.8, 2.0, 14),
        (33, 3.5, 5.9, 10),
        (37, 2.7, 0.95, 15),
        (41, 3.1, 3.9, 14),
        (46.7, 3.3, 1.0, 19),
        (54.0, 4.4, 3.0, 13),
    ]
    rng = np.random.default_rng(851)
    verts = []
    normals = []
    uv = []
    faces = []
    # Limit overdraw through the cutouts to three trees along a sightline
    # from the lookout. Deep stacks can exceed a path tracer's transparency limit.
    density = np.zeros((400, 1400), dtype='u1')
    for cx, spread, near, count in groups:
        for k in range(count):
            x = cx + rng.uniform(-spread, spread)
            z = (
                -20.7
                - 2.8 * np.sin(0.145 * x)
                - noise(x * 0.069, 0.061, 0) * 3.9
                + near
                + rng.uniform(-1.3, 1.9)
            )
            h = rng.uniform(1.24, 3.65)
            y = float(floor(x, z)) - 0.14 * h
            w = h * rng.uniform(0.196, 0.292)
            rot = rng.uniform(-0.69, 0.69)
            tiles = rng.integers(8, size=2)
            scale = 700 / (EYE[2] - z)
            i = 700 + x * scale
            j = 152 + (y - EYE[1]) * scale
            patch = density[int(j) : int(j + h * scale) + 1, int(i - w * scale) : int(i + w * scale) + 1]
            if np.any(patch >= 3):
                continue
            patch += 1
            for a, tile in zip((rot, rot + np.pi * 0.5), tiles):
                dx, dz = np.cos(a), np.sin(a)
                j = len(verts)
                for u, v in [(0, 0), (0, 1), (1, 1), (1, 0)]:
                    side = (u * 2 - 1) * w
                    verts.append((x + side * dx, y + h * (1.0 - v), z + side * dz))
                    normals.append((-dz, 0, dx))
                    uv.append(((tile % 4 + u) / 4, (tile // 4 + v) / 2))
                faces.extend([(j, j + 1, j + 2), (j, j + 2, j + 3)])
    return np.array(verts), np.array(normals), np.array(uv), np.array(faces), fir_sheet(season)

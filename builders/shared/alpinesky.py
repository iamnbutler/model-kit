"""Colour in the high valley, with six overlapping views onto the cloud banks."""

from math import pi

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates


def sat(x):
    return np.clip(x, 0, 1)


def blend(a, b, t):
    return a + (b - a) * t


def smooth(a, b, t):
    v = sat((t - a) / (b - a))
    return v * v * (3.0 - 2.0 * v)


def tone(values):
    return np.asarray(values, dtype=np.float32)


def gamma(x):
    return np.where(x < 0.0031308, 12.92 * x, 1.055 * np.maximum(x, 0.0) ** (1.0 / 2.4) - 0.055)


def display(linear, season):
    """Roll bright snow and cloud tops into display space. No exposure expected at runtime."""
    gain = [1.025, 1.042, 1.068, 0.89][season]
    c = linear * gain
    lum = 0.264 * c[:, :, 0] + 0.67 * c[:, :, 1] + 0.066 * c[:, :, 2]
    factor = [1.035, 1.054, 1.029, 1.065][season]
    sat1 = blend(factor, 0.958, smooth(0.42, 1.29, lum))
    c = blend(lum[..., None], c, sat1[..., None])
    knee = 0.494
    c = np.maximum(0, c)
    s = np.maximum(c - knee, 0.0)
    rgb = np.minimum(c, knee) + (1.0 - np.exp(-s / (1 - knee))) * (1 - knee)
    rgb = gamma(rgb)
    rgb = blend(rgb, tone((1.0, 0.96, 0.756)), 0.27 * smooth(1.32, 3.05, lum)[..., None])
    return sat(rgb * (0.94 + 0.104 * smooth(0.035, 0.75, rgb)))


def field(u, v, seed):
    table = np.random.default_rng(seed).standard_normal((256, 256), dtype='f') * 0.66
    return map_coordinates(table, np.broadcast_arrays(v, u), mode='grid-wrap', order=1, prefilter=False)


def fbm(x, y, size, seed=0, n=4):
    u, v = x / size, y / size
    z = 0.0
    for i in range(n):
        z = z + field(u, v, seed + i) * (0.52**i)
        if i < n - 1:
            u, v = u * 0.98 + v * 1.8, v * 0.98 - u * 1.8
    return z


# Low cumulus and high cirrus, in the view from the mill.
CLOUDS = [
    [
        (0.25, 0.156, 0.22, 0.088, 0.78),
        (0.49, 0.207, 0.13, 0.064, 0.71),
        (0.772, 0.158, 0.19, 0.089, 0.84),
        (0.658, 0.087, 0.092, 0.019, 0.64),
        (0.4, 0.056, 0.063, 0.015, 0.48),
    ],
    [
        (0.154, 0.199, 0.29, 0.143, 0.97),
        (0.449, 0.207, 0.155, 0.071, 0.91),
        (0.854, 0.192, 0.226, 0.106, 0.93),
        (0.591, 0.059, 0.118, 0.036, 0.63),
        (0.478, 0.076, 0.096, 0.011, 0.44),
    ],
    [
        (0.27, 0.148, 0.219, 0.052, 0.67),
        (0.371, 0.125, 0.19, 0.012, 0.48),
        (0.538, 0.229, 0.136, 0.042, 0.72),
        (0.841, 0.169, 0.209, 0.049, 0.74),
        (0.74, 0.085, 0.171, 0.019, 0.43),
    ],
    [
        (0.157, 0.161, 0.24, 0.056, 0.39),
        (0.391, 0.115, 0.16, 0.034, 0.36),
        (0.783, 0.181, 0.209, 0.037, 0.46),
        (0.654, 0.056, 0.137, 0.019, 0.21),
    ],
]
BLUE = [(0.21, 0.582, 0.932), (0.036, 0.275, 0.683), (0.15, 0.296, 0.659), (0.094, 0.16, 0.42)]
LOW = [(1.45, 1.14, 0.979), (0.87, 1.27, 1.28), (1.77, 0.86, 0.37), (1.42, 0.53, 0.438)]
HIGH = [(0.066, 0.24, 0.54), (0.021, 0.094, 0.342), (0.079, 0.109, 0.318), (0.041, 0.061, 0.189)]
DUSK = [(0.26, 0.426, 0.568), (0.202, 0.372, 0.517), (0.348, 0.329, 0.43), (0.223, 0.21, 0.399)]


def cloud(air, x, y, blown, idx, scale, bank, seed):
    cx, cy, span, tall, fog = bank
    # Limit the expensive erosion and shadow field to one small patch of sky.
    keep = (abs(x - cx) < 1.6 * span) & (y > cy - 2.01 * tall) & (y < cy + 1.13 * tall)
    if not keep.any():
        return
    u0, u1 = np.flatnonzero(keep.any(axis=0))[[0, -1]]
    v0, v1 = np.flatnonzero(keep.any(axis=1))[[0, -1]]
    box = np.s_[v0 : v1 + 1, u0 : u1 + 1]
    xx = (x[box] - cx) / span
    yy = (y[box] - cy) / tall
    fluff = fbm(xx, yy * 0.54, 0.39, seed + 5, 5)
    curl = fbm(xx * 2.44, yy, 0.31, seed + 10, 4)
    u = xx + 0.077 * fluff + 0.049 * curl
    v = yy + 0.226 * fluff + 0.135 * curl
    density = -50.0
    shade = 0.0
    rng = np.random.default_rng(seed)
    for k in range(16):
        x0 = rng.uniform(-1.0, 0.99)
        width = rng.uniform(0.14, 0.39)
        height = (1.0 - 0.69 * abs(x0)) * rng.uniform(0.38, 1.08)
        y0 = -height * 0.38 + rng.uniform(-0.053, 0.051)
        d = (u - x0) / width
        f = (v - y0) / (0.8 * height)
        m = 1.0 - d * d - f * f
        lit = sat(0.32 - 0.43 * f + (0.16 if idx in (1, 2) else -0.16) * d)
        shade = np.where(m > density, lit, shade)
        density = np.maximum(density, m)
    wispy = fbm(xx, yy * 0.73, 0.211, seed + 20, 6)
    density += 0.39 * wispy + 0.18 * curl
    base = smooth(0.44, -0.18, v * 0.51 + yy * 0.49 - 0.097 * blown[box])
    optical = smooth(-0.71, 0.63, density) * base
    above = gaussian_filter(optical, max(0.7, 0.082 * scale * tall))
    above = np.roll(above, max(1, int(0.22 * scale * tall)), axis=0)
    breathing = fbm(xx * 0.47, yy, 0.49, seed + 25, 5)
    light = 1.0 - 0.76 * above + 0.18 * breathing
    alpha = smooth(-0.44, 0.41, density) * base
    alpha = gaussian_filter(alpha, max(0.65, 0.013 * scale * tall))
    shape = smooth(1.48, 0.98, np.abs(xx)) * smooth(1.81, 1.09, -yy) * smooth(0.97, 0.43, yy)
    glow = tone([(1.75, 1.66, 1.38), (2.15, 1.96, 1.79), (2.72, 1.47, 0.79), (1.81, 0.91, 0.697)][idx])
    shade_color = tone(
        [(0.693, 0.816, 1.04), (0.44, 0.691, 1.09), (0.90, 0.636, 0.568), (0.57, 0.407, 0.633)][idx]
    )
    pct = smooth(0.19, 1.38, -yy * 0.25 + 0.135 * shade + fluff * 0.19 + 0.82 * light + 0.137 * curl)
    pct = gaussian_filter(pct, max(0.8, 0.008 * scale * tall))
    lit = blend(shade_color, glow, pct[..., None])
    air[box] = blend(air[box], lit, (fog * shape * alpha)[..., None])


def sector(bearing, elevation, idx, side, scale):
    # Rectilinear projection of a unit ray. The high part and the low mist fade
    # to a function of latitude alone, so there is a single colour at each pole.
    slope = 0.43 / 33.6
    az = bearing[None, :]
    el = elevation[:, None]
    denom = np.cos(az) - slope * np.tan(el)
    x = 0.5 + (29.9 / 36) * (1 + slope**2) ** 0.5 * np.sin(az) / denom
    y = 0.5 - (29.9 / 24) * (np.tan(el) + slope * np.cos(az)) / denom
    zenith = tone(BLUE[idx])
    edge = tone(LOW[idx])
    line = [0.314, 0.365, 0.303, 0.262][idx]
    start = sat((y + 0.016) / line)
    air = blend(zenith, edge, start[..., None] ** 1.43)
    if idx in (2, 3):
        air += np.exp(-(((y - 0.132) / 0.107) ** 2))[..., None] * tone([0.07, 0.036, 0.12])
    if idx == 1:
        air += np.exp(-(((y - 0.148) / 0.154) ** 2))[..., None] * tone([0.0, 0.072, 0.094])
    high = smooth(0.324, 1.154, el)
    air = blend(air, tone(HIGH[idx]), high[..., None])
    seed = 239 + idx * 37 + side * 1041
    wisps = fbm(x + 0.21 * y, 5 * y + 0.18 * x, 0.134, seed, 5)
    blown = fbm(x, 10 * y, 0.24, seed + 10, 3)
    veil = smooth(0.45, 1.92, wisps + 0.38 * blown)
    air = blend(
        air,
        tone([1.5, 1.17, 0.97]),
        (0.18 * veil * smooth(0.85, 0.32, el) * smooth(0.02, 0.16, el))[..., None],
    )
    rng = np.random.default_rng(seed + 306)
    banks = CLOUDS[idx]
    if side:
        # Long, quiet gaps between a windward bank and detached clouds.
        banks = [
            [],
            [
                (0.72, 0.217, 0.33, 0.158, 0.92),
                (0.533, 0.141, 0.204, 0.154, 0.95),
                (0.26, 0.168, 0.169, 0.048, 0.68),
            ],
            [
                (0.17, 0.25, 0.348, 0.096, 0.83),
                (0.42, 0.054, 0.146, 0.022, 0.56),
                (0.814, 0.232, 0.115, 0.029, 0.5),
            ],
            [
                (0.34, 0.213, 0.374, 0.138, 0.86),
                (0.115, 0.226, 0.174, 0.075, 0.72),
                (0.781, 0.101, 0.143, 0.052, 0.94),
            ],
            [
                (0.3, 0.224, 0.31, 0.078, 0.68),
                (0.82, 0.224, 0.34, 0.185, 0.83),
                (0.95, 0.192, 0.25, 0.102, 0.8),
                (0.21, 0.087, 0.109, 0.038, 0.48),
            ],
            [
                (0.14, 0.182, 0.23, 0.143, 0.75),
                (0.646, 0.248, 0.207, 0.066, 0.86),
                (0.58, -0.059, 0.29, 0.034, 0.38),
            ],
        ][side]
    for i, bank in enumerate(banks):
        if side:
            cx, cy, width, depth, density = bank
            # Vary the weather all the way around the hills.
            loft = [0.92, 1.0, 0.54, 0.437][idx]
            bank = (
                cx + rng.uniform(-0.073, 0.073),
                cy + rng.uniform(-0.079, 0.038),
                width * rng.uniform(0.82, 1.21),
                depth * rng.uniform(0.82, 1.28) * loft,
                density * [0.92, 1.0, 0.91, 0.71][idx],
            )
        cloud(air, x, y, blown, idx, scale, bank, seed + i * 37)
    if side == 4:
        cloud(air, x, y, blown, idx, scale, (0.858, 0.005, 0.178, 0.087, 0.59), seed + 256)
    if side == 3:
        cloud(air, x, y, blown, idx, scale, (0.294, -0.059, 0.24, 0.091, 0.78), seed + 256)
    if side == 2:
        cloud(air, x, y, blown, idx, scale, (0.576, 0.168, 0.122, 0.041, 0.51), seed + 256)
    # High wisps and scattered cloud banks rise behind the lower shelf.
    for j in range(3):
        bank = (
            rng.uniform(0.04, 0.96),
            rng.uniform(0.28, 0.381),
            rng.uniform(0.13, 0.36),
            rng.uniform(0.016, 0.056),
            rng.uniform(0.34, 0.68),
        )
        cloud(air, x, y, blown, idx, scale, bank, seed + 470 + j * 17)
    air = blend(air, edge, smooth(0.116, -0.015, el)[..., None])
    return blend(air, tone(DUSK[idx]), smooth(0.037, -0.63, el)[..., None])


def panorama(idx, width=4096):
    """A complete 2:1 sphere. Pixel centres straddle the join at +Z."""
    h = width // 2
    az = ((np.arange(width, dtype='f') + 0.5) / width - 0.5) * (2 * pi)
    el = (0.5 - (np.arange(h, dtype='f') + 0.5) / h) * pi
    image = Image.new('RGB', (width, h))
    ymin, ymax = np.flatnonzero((el < 0.968) & (el > -0.082))[[0, -1]]
    band = np.zeros((ymax - ymin, width, 3), 'f')
    for i in range(6):
        delta = (az - i * pi / 3 + pi) % (2 * pi) - pi
        # Blend over 12 degrees so opposite edges meet on the same ray.
        fade = smooth(pi / 5, 2 * pi / 15, np.abs(delta))
        use = np.flatnonzero(fade > 0)
        use = use[np.argsort(delta[use])]
        sample = sector(delta[use], el[ymin:ymax], idx, i, width * 24 / (2 * pi * 29.9))
        band[:, use] += sample * fade[use][None, :, None]
    for row in range(0, h, 128):
        a = el[row : row + 128]
        z = blend(tone(BLUE[idx]), tone(HIGH[idx]), smooth(0.324, 1.154, a)[:, None])
        haze = blend(tone(LOW[idx]), tone(DUSK[idx]), smooth(0.037, -0.63, a)[:, None])
        line = np.where(a[:, None] < 0, haze, z)
        tile = np.repeat(line[:, None, :], width, axis=1)
        lo, hi = max(row, ymin), min(row + len(a), ymax)
        if lo < hi:
            tile[lo - row : hi - row] = band[lo - ymin : hi - ymin]
        image.paste(Image.fromarray(np.uint8(255 * display(tile, idx) + 0.5)), (0, row))
    return image

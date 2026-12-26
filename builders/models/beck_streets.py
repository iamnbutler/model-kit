"""Beckford, hand-set streets and changes of level.

Run python builders/models/beck_streets.py -o _work/streets [beck-cobble-lane ...]
Use the gallery for previews. The long direction is +X. The first end of a
slope always starts at grade, even though its plan pivot is in the middle.
"""

import argparse
import json
import sys
from functools import lru_cache, partial
from itertools import pairwise
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from finish import Pixels, Surface
from mesh import Mesh, V, Y, Z, blend, rot, tint

BAY = 1.25
LENGTH = 4 * BAY
HALF = LENGTH / 2
RISE = BAY / 2
DECK = 0.10
SET = 0.022
BOTH = (-1, 1)
# A cool flint cobble beside ochre sandstone, stock brick and cast iron.
FLINT = ("ab9b86", "92877b", "b39c84", "807978", "9a8c81", "948575",
         "a3907f", "897f72", "b2a18c", "847a73", "8e8379", "957765", "736962")
FLAGS = ("b2a083", "a79882", "b9a48c", "bbab91", "b7a489", "bca78a")
CAPS = ("c9b594", "d2bf9e", "c4ad8d", "cfb999", "c4b196")
STOCK = ("a06751", "915944", "945744", "8b4d3c", "a05b43", "824838", "985c44")
BED = ("997e65", "b79d7b", "a08568", "a98d71", "b5997c", "b29576")
TAR, IRON, GILT, LEAF = "443d3a", "353f40", "c18947", "758045"
BEND = np.array([-0.625, -0.625, -0.525, -0.30, 0, 0.30, 0.525, 0.625, 0.625])
STATIONS = np.linspace(-HALF, HALF, len(BEND))


@lru_cache(maxsize=1)
def mineral():
    """A repeatable wash of fines and dark grains. Colour belongs to the stone."""
    rng = np.random.default_rng(1793)
    s = 192
    a = rng.standard_normal((s, s))
    v = 237 + 4 * a
    for scale, depth in [(1.1, 5), (4.1, 3.75), (14, 2.4)]:
        layer = gaussian_filter(a, scale, mode="wrap")
        v += layer * depth / layer.std()
    v = np.clip(v - 28 * (a < -2.1), 170, 255)
    return Pixels(Image.fromarray(v.astype("uint8")).convert("RGB").quantize(48, dither=0))


def finish(source, *, climb=False, bend=0, far=False):
    """Set the grade after cutting the flags. All bays meet on the same profile."""
    m = Surface(paint=source.paint if far else mineral(), rough=0.84)
    for p, c, uv, _, n, _ in source.faces:
        q = p.copy()
        if not far:
            axes = ((2, 1), (0, 2), (0, 1))[np.abs(n).argmax()]
            # Scale down the grain on broad surfaces to avoid visible tiling.
            pitch = 56 if np.ptp(q, axis=0).max() > 2.9 else 152
            uv = (q[:, axes] @ np.array(((0.96, -0.28), (0.28, 0.96)))) * pitch
            c = np.minimum(c * 1.064, 255)
        if climb:
            q[:, 1] += (q[:, 0] + HALF) * RISE / LENGTH
        if bend:
            q[:, 2] += bend * np.interp(q[:, 0], STATIONS, BEND)
        m.face(q, c, uv=uv)
    return m


def slab(m, depth, top, bottom=-DECK, width=LENGTH, colour=TAR, bends=False):
    """The mortar bed. Segment both sides at every vertex of the offset street."""
    stations = STATIONS if bends else [-width / 2, width / 2]
    for i, (a, b) in enumerate(pairwise(stations)):
        hidden = ("x" if i else "") + ("X" if i < len(stations) - 2 else "")
        m.box(((a + b) / 2, (top + bottom) / 2, 0), (b - a, top - bottom, depth),
              colour, skip=hidden)


def bake(m, depth, top, lo, *, width=LENGTH, segments=8):
    """Paint the distant pavement from the same cut stones before bending it."""
    h, w, ss = int(320 * depth / LENGTH), int(320 * width / LENGTH), 3
    sheet = Image.new("RGB", (w * ss, h * ss), "#605249")
    brush = ImageDraw.Draw(sheet)
    for p, c, _, _, n, _ in m.faces:
        if n[1] <= 0:
            continue
        poly = [((x + width / 2) * w * ss / width, (z / depth + 0.5) * h * ss) for x, _, z in p]
        light = np.clip(0.7 + 0.3 * n[1] - 0.095 * n[0] + 0.09 * n[2], 0.5, 1.2)
        brush.polygon(poly, fill=tuple(np.rint(tint(c.mean(axis=0), light)).astype(int)))
    image = sheet.resize((w, h), Image.Resampling.LANCZOS)
    pad = np.pad(np.asarray(image), ((14, 14), (14, 14), (0, 0)), mode="edge")
    pad[:12, :12] = 255  # A white swatch at the default UV leaves side colours intact.
    image = Image.fromarray(pad).quantize(192, dither=0)
    simple = Mesh(paint=Pixels(image))
    stations = np.linspace(-width / 2, width / 2, segments + 1)
    for i, (a, b) in enumerate(pairwise(stations)):
        x0, x1 = 14 + w * i / segments, 14 + w * (i + 1) / segments
        hidden = ("x" if i else "") + ("X" if i < segments - 1 else "")
        simple.box(((a + b) / 2, (top + lo) / 2, 0), (b - a, top - lo, depth), "82705e" if top else "695948",
                   skip=hidden, tones={"Y": "ffffff"},
                   uvs={"Y": [(x0, h + 14), (x1, h + 14), (x1, 14), (x0, 14)]})
    return simple


def paver(m, rng, corners, bed, top, color, wear, bevel):
    """Cut back the corners of a flag, sett or triangular closing piece."""
    centre = np.mean(corners, axis=0)
    border = []
    for i, p in enumerate(corners):
        for j in (i - 1, (i + 1) % len(corners)):
            arm = corners[j] - p
            border.append(p + arm * min(0.31, rng.uniform(0.45, 1.5) * wear / np.linalg.norm(arm)))
    # Inset each bevel toward the crown. A dark foot gives shadow in the joints.
    def position(p, level):
        return V(p[0], level, p[1])

    bottom = [position(p, bed) for p in border]
    upper = [position(p + (centre - p) * bevel, top) for p in border]
    colours = [tint(color, rng.uniform(0.94, 1.06)) for _ in upper]
    m.face(upper, colours, Y)
    shade = tint(color, 0.64)
    for i, j in pairwise([*range(len(border)), 0]):
        m.face([bottom[i], bottom[j], upper[j], upper[i]], [shade, shade, colours[j], colours[i]], Y)


def corners(a, b, front, back):
    return np.array([(a, front), (b, front), (b, back), (a, back)])


def cuts(rng, a, b, n, variation=0.19):
    pitch = (b - a) / n
    return [a] + [a + pitch * (i + rng.uniform(-variation, variation)) for i in range(1, n)] + [b]


def grate(m, x, z):
    """A shallow, framed gully with parallel slots and a lift bar."""
    for sign in BOTH:
        m.box((x, -0.013, z + sign * 0.101), (0.582, 0.021, 0.021), IRON, skip="y")
        m.box((x + sign * 0.28, -0.013, z), (0.022, 0.021, 0.181), IRON, skip="y")
    m.box((x, -0.012, z), (0.025, 0.022, 0.181), "725039", skip="y")
    for i in range(1, 7):
        for sign in BOTH:
            m.box((x + sign * 0.041 * i, -0.013, z), (0.019, 0.021, 0.181), "4d5351", skip="y")


def lane(climb=False, bend=0, far=False):
    m = Mesh()
    rng = Random(1471 + bend)
    slab(m, LENGTH, -SET, bends=bool(bend), colour="695948")
    # Old flint setts run across the street. Each course bows gently toward the kerb.
    n = 21
    xs = cuts(rng, -HALF, HALF, n, 0.106)
    waves = [rng.uniform(-0.053, 0.053) if 0 < i < n else 0 for i in range(n + 1)]

    def seam(i, z):
        return xs[i] + waves[i] * cos(z * 1.34)

    edge = 2.245
    for i in range(n):
        for a, b in pairwise(cuts(rng, -edge, edge, rng.randint(12, 15), 0.25)):
            z0, z1 = a + 0.004, b - 0.004
            pts = np.array([(seam(i, z0) + 0.005, z0), (seam(i + 1, z0) - 0.005, z0),
                            (seam(i + 1, z1) - 0.005, z1), (seam(i, z1) + 0.005, z1)])
            c = rng.choice(FLINT)
            if abs((a + b) / 2) > 1.79 and rng.random() < 0.22:
                c = blend(c, LEAF, 0.27)
            paver(m, rng, pts, -SET, rng.uniform(-0.006, -0.001), c, 0.048, 0.13)
    for side in BOTH:
        for i, (a, b) in enumerate(pairwise(STATIONS)):
            if i == (1 if side == 1 else 6):
                grate(m, (a + b) / 2, side * 2.373)
                continue
            z = side * 2.373
            paver(m, rng, corners(a + 0.006, b - 0.006, z - 0.12, z + 0.12),
                  -SET, 0, rng.choice(BED), 0.023, 0.066)
    if far:
        m = bake(m, LENGTH, 0, -DECK)
    return finish(m, climb=climb, bend=bend, far=far)


def pavement(climb=False, bend=0, side=1, far=False):
    """Two broken courses of flags backed by thin cross-laid stock bricks."""
    m = Mesh()
    rng = Random(246 + side * 11 + bend)
    slab(m, BAY, DECK - SET, colour="80705e", bends=bool(bend))
    for z, width, count, palette, trim in [
        (-0.498, 0.239, 8, CAPS, 0.022), (-0.149, 0.439, 7, FLAGS, 0.031),
        (0.265, 0.373, 8, FLAGS, 0.028), (0.54, 0.154, 20, STOCK, 0.017)
    ]:
        if count == 20 and bend:
            # The small headers need three cuts within each angled section.
            rows = [-HALF]
            for u, v in pairwise(STATIONS):
                rows.extend(cuts(rng, u, v, 3, 0.08)[1:])
        else:
            rows = STATIONS if bend or count == 8 else cuts(rng, -HALF, HALF, count)
        for i, (a, b) in enumerate(pairwise(rows)):
            z0 = z * side - width / 2
            z1 = z0 + width
            level = DECK if i % 3 == 0 else DECK - rng.uniform(0.001, 0.004)
            paver(m, rng, corners(a + 0.004, b - 0.004, z0, z1),
                  DECK - SET, level, rng.choice(palette), trim, 0.048)
    if far:
        m = bake(m, BAY, DECK, -DECK)
    return finish(m, climb=climb, bend=bend, far=far)


def shop_flags(bend=0, side=1):
    """Cut the wedge between a meandering brick verge and a straight shop line.

    Both sides use the same nominal offset of 4.375 m from the street axis.
    The dogleg itself has an additional 0.625 m offset towards +Z.
    """
    m, rng = Mesh(), Random(879 + side * 11 + bend)
    shop = side * BAY / 2
    displacement = RISE + bend * BEND if bend else np.zeros_like(BEND)
    widths = BAY - side * displacement
    bed = DECK - SET
    for (a, b), (wa, wb) in zip(pairwise(STATIONS), pairwise(widths)):
        if wa == wb == 0:
            # At the inside apex the existing brick verge reaches the shop.
            continue

        def cell(t0, t1, a=a, b=b, wa=wa, wb=wb):
            # Keep three distinct corners where the last cut closes to a point.
            points = [(a, shop - side * wa * t0), (b, shop - side * wb * t0)]
            if wb:
                points.append((b, shop - side * wb * t1))
            if wa:
                points.append((a, shop - side * wa * t1))
            return np.array(points)

        footprint = cell(0, 1)
        base = [V(x, -DECK, z) for x, z in footprint]
        top = [V(x, bed, z) for x, z in footprint]
        m.face(base, "74614e", -Y)
        m.face(top, "80705e", Y)
        for i, j in pairwise([*range(len(top)), 0]):
            if base[i][0] == base[j][0] and abs(base[i][0]) != HALF:
                continue
            # Only the two exposed ends need closing. There are no internal walls.
            outward = np.cross(base[j] - base[i], Y) * side
            m.face([base[i], base[j], top[j], top[i]], "907c65", outward)
        # At either end the same 625 mm pitch continues onto a straight module.
        count = max(1, round((wa + wb) / BAY))
        for j in range(count):
            pts = cell(j / count, (j + 1) / count)
            pts += (pts.mean(axis=0) - pts) * 0.014
            paver(m, rng, pts, bed, DECK, rng.choice(FLAGS), 0.024, 0.042)
    return finish(m)


def square(size=5, far=False):
    """Setts fan out from a bronze-bound iron cover in the full square."""
    m, rng = Mesh(), Random(982 + int(8 * size))
    slab(m, size, -SET, colour="6b5b50", width=size)
    if size == 5:
        # Concentric flint arcs meet the four sides with the same joint at each corner.
        r0 = 0.461
        for ring in range(8):
            for quarter in range(4):
                n = 5 + 2 * ring

                def point(i, r, n=n, quarter=quarter):
                    a = (i / n - 0.5) * pi / 2 + quarter * pi / 2
                    x, z = cos(a), sin(a)
                    extent = HALF / max(abs(x), abs(z))
                    radius = r0 + r * (extent - r0)
                    return np.array([radius * x, radius * z])

                for i in range(n):
                    pts = np.array([point(a, b) for a, b in [
                        (i, ring / 8), (i + 1, ring / 8),
                        (i + 1, (ring + 1) / 8), (i, (ring + 1) / 8)]])
                    pts += (pts.mean(axis=0) - pts) * 0.054
                    pal = CAPS if ring in (0, 7) else FLINT
                    paver(m, rng, pts, -SET, rng.uniform(-0.004, 0), rng.choice(pal), 0.033, 0.089)
        m.lathe(V(0, -SET, 0), [(0.451, 0, IRON), (0.443, 0.022, "94734f"),
                                  (0.403, 0.022, GILT), (0.394, 0.010, IRON)], 32, IRON, caps=(False, True))
        for j in range(8):
            # A fluted water lily in relief, with a brass central plug.
            theta = tau * j / 8
            p = [V(r * cos(theta + a), -0.011, r * sin(theta + a))
                 for r, a in [(0.105, 0), (0.220, 0.235), (0.34, 0), (0.220, -0.235)]]
            for a, b in pairwise(p + p[:1]):
                m.face([a, b, V(0.22 * cos(theta), -0.001, 0.22 * sin(theta))], "6b6254", Y)
        m.cylinder(V(0, -0.012, 0), V(0, 0, 0), 0.075, "b38445", 12, caps=(False, True))
    else:
        n = int(size / 0.25)
        for a, b in pairwise(cuts(rng, -size / 2, size / 2, n, 0.1)):
            for u, v in pairwise(cuts(rng, -size / 2, size / 2, int(size / 0.3125))):
                paver(m, rng, corners(a + 0.005, b - 0.005, u + 0.005, v - 0.005),
                      -SET, rng.choice((0, -0.004)), rng.choice(FLINT), 0.044, 0.136)
    if far:
        m = bake(m, size, 0, -DECK, width=size, segments=1)
    return finish(m, far=far)


def ashlar(m, left, right, bottom, top, depth, colour, projection=0.021):
    """One dressed block. The reveal darkens smoothly towards the lime bed."""
    lower, upper = [], []
    for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        x = left if i < 0 else right
        y = bottom if j < 0 else top
        lower.append(V(x, y, depth))
        upper.append(V(x - i * 0.012, y - j * 0.009, depth + projection))
    shade = tint(colour, 0.73)
    m.face(upper, colour, Z)
    for i, j in pairwise([0, 1, 2, 3, 0]):
        m.face([lower[i], lower[j], upper[j], upper[i]], [shade, shade, colour, colour], Z)


def courses(m, rng, width, face, height, *, piers=False):
    """Break the vertical joints between courses. Keep the corners straight."""
    h = height - 0.125
    count = 2 if h < 0.6 else 5 if h < 1.2 else 11
    for i in range(count):
        y0, y1 = h * i / count, h * (i + 1) / count
        stones = i == 0 or count <= 2 or (count > 5 and i in (1, count - 1))
        n = round(width / (0.625 if stones else 0.405))
        x = cuts(rng, -width / 2, width / 2, n, 0.095)
        if i % 2 and n > 1:
            x = [x[0]] + [(a + b) / 2 for a, b in pairwise(x)] + [x[-1]]
        for a, b in pairwise(x):
            tinting = rng.choice(BED if stones else STOCK)
            if i == 0:
                tinting = blend(tinting, "665e47", rng.uniform(0.15, 0.46))
            ashlar(m, a + 0.003, b - 0.003, y0 + 0.003, y1 - 0.003,
                   face, tinting, 0.021 if stones else rng.uniform(0.012, 0.018))
    if not piers:
        return
    for x in (-1.875, 0, 1.875):
        # A shallow projecting pier widens into a coarse foot below the brick panels.
        m.box((x, h / 2, face + 0.063), (0.326, h, 0.15), "7d604a", skip="Yy")
        for j in range(count):
            lo = h * j / count
            hi = h * (j + 1) / count
            ashlar(m, x - 0.163, x + 0.163, lo, hi - 0.004, face + 0.138,
                   rng.choice(BED if j < count - 1 else CAPS))
        m.box((x, h - 0.057, face + 0.082), (0.408, 0.114, 0.20),
              rng.choice(FLAGS), b=0.017, skip="Y")
        m.box((x, 0.068, face + 0.101), (0.438, 0.136, 0.202),
              "897054", b=0.018)
    if height < BAY:
        return
    for x in (-0.925, 0.925):
        p = V(x, 0.332, face + 0.018)
        m.lathe(p, [(0.202, -0.018), (0.198, 0.044), (0.15, 0.057), (0.145, 0.014)],
                12, "d0b690", Z, caps=(False, True))
        m.cylinder(p + Z * 0.014, p + Z * 0.021, 0.144, "3b3329", 12, caps=(False, True))
        for i in range(-2, 3):
            hbar = 2 * (0.15**2 - (i * 0.057)**2)**0.5
            m.box(p + V(i * 0.057, 0, 0.031), (0.017, hbar, 0.019), IRON)


def masonry(depth=LENGTH, height=HALF, wall=False):
    """Brick-cored terrace or pierced buttressed revetment on the same coursing."""
    m, rng = Mesh(), Random(928)
    h = height - 0.125
    width = LENGTH - 0.05
    d = depth - (0.235 if wall else 0.05)
    m.box((0, h / 2, 0), (width, h, d), "887361", skip="Y")
    for theta, w, f in [(0, width, d), (180, width, d), (90, d, width), (-90, d, width)]:
        row = Mesh()
        courses(row, rng, w, f / 2, height, piers=wall and theta == 0)
        m.put(row, R=rot(theta, Y))
    if wall:
        z = 0.087
        # Rounded ends fit against the raised walkway at either abutment.
        m.box((0, h + 0.043, z), (LENGTH, 0.086, depth), "8d7a65")
        for a, b in pairwise(STATIONS):
            m.box(((a + b) / 2, height - 0.0195, z), (b - a - 0.007, 0.039, depth + 0.016),
                  rng.choice(CAPS), b=0.017)
    else:
        # A continuous unobstructed surface takes buildings, trees and other paving.
        m.box((0, h + 0.0625, 0), (LENGTH, 0.125, depth), "aa9276", tones={"Y": "c0ad90"})
        m = Mesh().put(m, at=-Y * height)
    return finish(m)


def steps(count=8, width=HALF):
    """Stone flights finish on the last tread at the nominated landing height."""
    m, rng = Mesh(), Random(5141)
    pitch = BAY / 4
    rise = pitch / 2
    left = -count * pitch / 2
    for i in range(count):
        x = left + (i + 0.5) * pitch
        level = (i + 1) * rise
        # Brick fill, lower two courses darkened by the rain.
        m.box((x, (level - 0.067) / 2, 0), (pitch, level - 0.067, width - 0.062),
              "8e735e", skip="Y" + ("X" if i + 1 < count else ""))
        for side in BOTH:
            facing = Mesh()
            for j in range(i + 1):
                shade = rng.choice(BED if j == 0 else STOCK)
                ashlar(facing, -pitch / 2 + 0.004, pitch / 2 - 0.004,
                       j * rise + 0.004, min(level - 0.067, (j + 1) * rise - 0.004),
                       width / 2 - 0.031, shade)
            m.put(facing, at=V(x, 0, 0), R=rot(180 if side < 0 else 0))
        m.box((x + 0.004, level - 0.0525, 0), (pitch - 0.008, 0.029, width - 0.022), "806851")
        edges = cuts(rng, -width / 2, width / 2, round(width / 0.62))
        for j, (a, b) in enumerate(pairwise(edges)):
            fill = rng.choice(CAPS if j in (0, len(edges) - 2) else FLAGS)
            lo, hi = a + (0.003 if j else 0), b - (0.003 if j < len(edges) - 2 else 0)
            mid = (lo + hi) / 2
            m.box((x, level - 0.019, mid), (pitch - 0.006, 0.038, hi - lo), fill, b=0.014)
        # A buff band on the leading edge picks out the rise in silhouette.
        m.box((x - pitch / 2 + 0.004, level - 0.0525, 0), (0.008, 0.029, width - 0.024),
              "c8ae84", b=0.002, skip="X")
    return finish(m)


def rail(span=LENGTH, climb=False, stair=False, far=False):
    """A double handrail, picked out with brass collars and forged ogees."""
    m = Mesh()
    half = span / 2
    slope = 0.5 if stair else 0
    n = round(span / BAY)

    def line(x, y, z=0):
        return V(x, y + slope * (x + half), z)

    # The rail retains a level seat above either slope at each junction.
    for h, width, thickness, color in [(0.194, 0.037, 0.041, IRON),
                                       (0.874, 0.036, 0.044, IRON),
                                       (1.002, 0.057, 0.070, "374143")]:
        band = Mesh()
        band.box((0, h, 0), (span, width, thickness), color)
        for p, c, *_ in band.faces:
            m.face([line(*point) for point in p], c)
    if stair:
        xs = [-half + (i + 0.5) * (BAY / 4) for i in range(round(span * 4 / BAY))]
        posts = {0, len(xs) - 1}
    else:
        xs = np.linspace(-half + 0.081, half - 0.081, 1 + 6 * n)
        posts = set(range(0, len(xs), 6))
    for i, x in enumerate(xs):
        if i in posts:
            # On stone flights, land in the middle of a tread.
            y = BAY / 16 if stair else 0
            if far:
                # Keep every foot, gilded cap and handrail at the same height.
                m.lathe(line(x, 0), [(0.073, y), (0.044, y + 0.093), (0.044, 1.033),
                                      (0.064, 1.074), (0, 1.206, GILT)], 4, IRON)
                continue
            profile = [(0.073, y), (0.073, y + 0.042), (0.056, y + 0.064), (0.044, y + 0.105),
                       (0.044, 0.829), (0.053, 0.849), (0.053, 0.907), (0.046, 0.923),
                       (0.046, 1.032), (0.065, 1.052), (0.065, 1.076), (0.037, 1.113)]
            m.lathe(line(x, 0), profile, 8, IRON)
            m.lathe(line(x, 0), [(0.026, 1.102), (0.042, 1.136), (0, 1.206)], 8, GILT)
            m.cylinder(line(x, 0.925), line(x, 0.942), 0.051, GILT)
            continue
        m.box(line(x, 0.535), (0.027, 0.706, 0.027), "354244", skip="Yy")
        if far or (not stair and i % 6 not in (2, 4)):
            continue
        for sign in BOTH:
            path = [line(x + sign * dx, y) for dx, y in [
                (0, 0.285), (0.019, 0.341), (0.084, 0.468), (0.093, 0.535),
                (0.081, 0.607), (0.023, 0.714), (0, 0.779)]]
            m.pipe(path, 0.012, "485959", n=5, caps=False)
        m.lathe(line(x, 0.531), [(0.012, -0.074), (0.034, -0.013),
                                  (0.034, 0.013), (0.012, 0.074)], 6, GILT, caps=False)
    return finish(m, climb=climb)



def bank(index):
    """A common foundation line with a brick face cut to the rake of the pavement."""
    rng, m = Random(112 + index), Mesh()
    bottom = -0.20 - index * RISE
    face = 3 * BAY - 0.024
    trim = 0.071

    def slope(x):
        return (x + HALF) / 8 - DECK

    def profile(x):
        return [V(x, slope(x) - trim, -face), V(x, slope(x) - trim, face),
                V(x, bottom, face), V(x, bottom, -face)]

    left, right = profile(-HALF), profile(HALF)
    m.face(left, "977959", V(-1, 0, 0))
    m.face(right, "977959", V(1, 0, 0))
    m.face([left[2], left[3], right[3], right[2]], "78634e", -Y)
    for sign in BOTH:
        m.face([V(-HALF, bottom, sign * face), V(HALF, bottom, sign * face),
                V(HALF, slope(HALF) - trim, sign * face),
                V(-HALF, slope(-HALF) - trim, sign * face)], "816552", sign * Z)
    # Clip each projecting brick at the underside of the rising limestone cap.
    for sign in BOTH:
        for j in range(4 * (index + 1) + 1):
            course = Mesh()
            cuts_x = cuts(rng, -HALF, HALF, 13, 0.086)
            if j % 2:
                cuts_x = [-HALF] + [(a + b) / 2 for a, b in pairwise(cuts_x)] + [HALF]
            low = bottom + j * (RISE / 4) + 0.003
            for a, b in pairwise(cuts_x):
                if slope(b) - trim <= low:
                    continue
                ashlar(course, a + 0.003, b - 0.003, low, low + RISE / 4 - 0.006,
                       face, rng.choice(BED if j == 0 else STOCK))
            for p, c, _, _, n, _ in course.faces:
                p[:, 2] *= sign
                polygon, colour = [], []
                distance = slope(p[:, 0]) - trim - p[:, 1]
                for k, d in enumerate(distance):
                    before = distance[k - 1]
                    if (d >= 0) != (before >= 0):
                        t = before / (before - d)
                        polygon.append(p[k - 1] + t * (p[k] - p[k - 1]))
                        colour.append(c[k - 1] + t * (c[k] - c[k - 1]))
                    if d >= 0:
                        polygon.append(p[k])
                        colour.append(c[k])
                if len(polygon) >= 3:
                    m.face(polygon, colour, n * V(1, 1, sign))
    band = Mesh()
    band.box((0, -trim / 2, 0), (LENGTH, trim, 6 * BAY), "ae9274")
    for p, c, *_ in band.faces:
        p[:, 1] += slope(p[:, 0])
        m.face(p, c)
    return finish(m)


def street_views(kind):
    """Lay the same adjoining profiles on either kerb. Distant views follow the same grade."""
    road = [
        ("flat", "Level", "Level from end to end.", False, 0),
        ("rise", "Uphill", "Rises 0.625 m along +X over a 5 m run.", True, 0),
        ("right", "Right dogleg", "Level. The centreline shifts from Z −0.625 to +0.625 m.", False, 1),
        ("left", "Left dogleg", "Level. The centreline shifts from Z +0.625 to −0.625 m.", False, -1),
    ]
    for key, title, detail, climb, bend in road:
        if (kind == "cobble-lane" and bend) or (kind == "dogleg" and not bend):
            continue
        for side in ((1, -1) if kind == "flag-pavement" else (1,)):
            if kind == "flag-pavement":
                origin = "+3.125" if side > 0 else "−3.125"
                side_note = f" Centre on Z {origin} m relative to the road. Walking surface 0.10 m above road level."
                build = partial(pavement, climb, bend, side)
                suffix = " · " + ("+Z side" if side > 0 else "−Z side")
            else:
                side_note, suffix, build = "", "", partial(lane, climb, bend)
            ident = key if side > 0 else key + "-far"
            distant = ident + "-distant"
            yield ident, title + suffix, detail + side_note, build, [distant]
            yield distant, title + suffix + " · distant", detail + side_note, partial(build, far=True), []


def shop_views():
    yield "flat", "Straight", "A 5 × 1.25 m strip for either side. Centre at Z ±4.375 m.", shop_flags, []
    for key, name, z, detail, bend, side in [
        ("right", "Right dogleg · +Z", "+4.375", "Tapers to the shop line at the +X end.", 1, 1),
        ("left", "Left dogleg · +Z", "+4.375", "Tapers to the shop line at the −X end.", -1, 1),
        ("right-far", "Right dogleg · −Z", "−4.375", "Widens to 2.5 m at the +X end.", 1, -1),
        ("left-far", "Left dogleg · −Z", "−4.375", "Widens to 2.5 m at the −X end.", -1, -1),
    ]:
        placement = f"Centre at Z {z} m for a bend centred at Z +0.625 m. "
        yield key, name, placement + detail, partial(shop_flags, bend, side), []


def detail_levels(states):
    """Keep the placement of every square and railing at either distance."""
    for key, title, detail, build, _ in states:
        distant = key + "-distant"
        yield key, title, detail, build, [distant]
        yield distant, title + " · distant", detail, partial(build, far=True), []


def collection():
    road_notes = "Run along X. Ends at X ±2.5 m, gutters 2.373 m either side of centre and bed 0.10 m below road level."
    yield ("cobble-lane", "Hand-set flint lane", "cobbles cobblestone road paving gutter grate ramp slope",
           "Worn courses of river flint bow towards two sandstone gutters. Slotted iron grates sit at opposite ends.",
           road_notes, (-24, 43), street_views("cobble-lane"))
    yield ("dogleg", "Dogleg in the cobbles", "cobbles road curve bend alley paving gutter",
           "A gentle jog in a narrow cobbled street. Both ends straighten to meet the next bay.",
           "Five metres wide with both ends parallel to Z. " + road_notes,
           (-18, 51), street_views("dogleg"))
    yield ("flag-pavement", "Flags and a brick verge", "pavement sidewalk paving footpath kerb curb brick ramp",
           "Honey-coloured flags sit between a limestone kerb and a narrow band of red brick.",
           "Five metres long and 1.25 m wide. Match the road shape and choose the side facing its gutter.",
           (-28, 37), street_views("flag-pavement"))
    yield ("shop-flags", "Shopfront paving", "flagstone pavement sidewalk curve bend infill shop sandstone",
           "Sandstone flags fill the gap between a winding brick verge and a straight line of shops.",
           "Place at Y 0, every 5 m along X. Keep the shop edge at Z ±5 m. The surface is at Y +0.10 m.",
           (-26, 39), shop_views())
    yield ("sett-square", "Lily cover and flint setts", "paving cobbles square manhole cover iron path",
           "Bands of flint radiate from a brass-bound cover with eight cast petals. Small plain inserts fill gaps.",
           "Centre at the walking surface. The bed extends 0.10 m below grade.", (24, 56), [
               ("decor", "Lily cover", "Five metres square with a decorative iron drain cover.", square, []),
               ("plain", "Plain square", "A plain 2.5 m square of flint.", partial(square, HALF), []),
               ("small", "Small insert", "A plain 1.25 m square for narrow gaps.", partial(square, BAY), []),
           ])
    yield ("terrace", "Raised brick terrace", "stone plinth landing brick platform foundation wall",
           "A level sandstone deck on four finished walls with limestone footings and warm stock brick.",
           "Centre on the flat top at Y 0. Lower by 0.10 m when covering with flint paving.", (29, 27), [
               (key, name, f"Five metres along X and {d:g} m deep. The base sits at Y −{h:g} m.",
                partial(masonry, d, h), []) for key, name, d, h in [
                   ("high", "Full terrace", LENGTH, HALF), ("half", "Half depth", HALF, HALF),
                   ("narrow", "Narrow landing", BAY, HALF), ("low", "Low terrace", LENGTH, BAY),
                   ("step", "Single rise", LENGTH, RISE)]])
    yield ("retaining-wall", "Buttressed garden wall", "retaining revetment coping masonry brick drain",
           "Three buff stone piers support a run of old brick under limestone coping. The taller walls have iron drain grilles.",
           "Centre on the wall core at ground level. Repeat every 5 m along X. Piers project towards +Z.",
           (26, 19), [
               (key, name, f"Coping at Y {h:g} m.", partial(masonry, RISE, h, True), [])
               for key, name, h in [("high", "High wall", HALF), ("low", "Low wall", BAY),
                                    ("step", "Garden edging", RISE)]])
    yield ("stone-steps", "Worn sandstone steps", "steps stairs stair flight landing stairway sandstone",
           "Buff nosings pick out each tread. Staggered sandstone slabs sit above red brick cheeks.",
           "Centre in plan at the foot level. Climb +X with a going of 0.3125 m and a rise of 0.15625 m per step.",
           (-34, 26), [
               (key, name, f"{count} treads over {count * BAY / 4:g} m. Width {w:g} m, rise {count * BAY / 8:g} m.",
                partial(steps, count, w), []) for key, name, count, w in [
                   ("flight", "Full flight", 8, HALF), ("short", "Half flight", 4, HALF),
                   ("narrow", "Narrow flight", 8, BAY), ("stoop", "Narrow half flight", 4, BAY)]])
    yield ("iron-railing", "Gilt-tipped iron railing", "railings fence rail stair guard wrought iron balustrade",
           "Curved iron bars enclose tiny brass lozenges between collared posts and a double handrail.",
           "Run along X. Set the pivot at the lower walking level. Allow 0.08 m either side of the centreline.",
           (-25, 17), [
               ("flat", "Level", "Five metres along a level footway.", rail, []),
               ("rise", "Uphill", "Follows the 0.625 m rise of a 5 m pavement.", partial(rail, climb=True), []),
               ("half", "Short", "For a level 2.5 m landing.", partial(rail, HALF), []),
               ("quarter", "Return", "For the end of a 1.25 m walkway.", partial(rail, BAY), []),
               ("stair", "Full flight", "Centred on eight treads. Matches a 1.25 m rise.", partial(rail, HALF, stair=True), []),
               ("stoop", "Half flight", "Centred on four treads. Matches a 0.625 m rise.", partial(rail, BAY, stair=True), []),
           ])
    yield ("street-bank", "Brick bank for a rising street", "viaduct ramp incline plinth support embankment",
           "A brick embankment carries a flint lane and both footways over level ground. Dressed limestone follows the slope.",
           "Place at the same origin as the uphill lane. Add 5 m in X and 0.625 m in Y per section. Width 7.5 m.",
           (-24, 21), [
               (key, f"Section {i + 1}", f"Start at Y {i * RISE:g} m for a common footing at Y −0.20 m.",
                partial(bank, i), []) for i, key in enumerate(["first", "second", "third", "fourth"])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    pending = set(args.ids)
    for slug, name, tags, description, notes, (az, el), states in collection():
        key = "beck-" + slug
        if args.ids and key not in pending:
            continue
        pending.discard(key)
        folder = args.output / key
        (folder / "states").mkdir(exist_ok=True, parents=True)
        rows = []
        if slug in ("sett-square", "iron-railing"):
            states = detail_levels(states)
        for state, title, detail, make, lods in states:
            path = folder / ("states/" + state + ".glb" if rows else "model.glb")
            row = {"id": state, "name": title, "description": description + " " + detail}
            if lods:
                row["lods"] = lods
            rows.append(row)
            mesh = make()
            path.write_bytes(mesh.glb(key))
            print(f"{key}/{state} {sum(len(p) - 2 for p, *_ in mesh.faces):5d} tris {path.stat().st_size:7d} bytes")
        data = {
            "id": key, "name": name, "category": "Architecture", "kind": "model", "origin": "original",
            "scale": "Metres, Y up.", "credit": "Model Kit workshop", "license": "CC0-1.0",
            "createdFor": "Model Kit", "source": "builders/models/beck_streets.py",
            "provenance": "Original procedural geometry and finishes made for Model Kit.",
            "tags": ["beckford", "street", "low-poly", "stylized", *tags.split()],
            "description": description, "notes": notes, "preview": {"azimuth": az, "elevation": el},
            "defaultState": rows[0]["id"], "states": rows,
        }
        (folder / "metadata.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    if pending:
        parser.error(f"Unknown model IDs: {sorted(pending)}")


if __name__ == "__main__":
    main()

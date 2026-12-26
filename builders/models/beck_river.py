"""Beckford river masonry, crossings and water.

python builders/models/beck_river.py -o _work/water [beck-bridge-bay ...]

Metres. Water Y=0, quay Y=2.5. Spans grow along X, water flows along Z.
The bridge recipe keeps the pier noses independent of the arch bays.
"""
import argparse
import json
import sys
from functools import lru_cache
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from mesh import Mesh, V, X, Y, Z, blend, rgb, rot, tint, unit, uvbox
from thimblewick import BOTH, BRICKS, CUT, GOLD, IRON, OAK, STONE

LIME, PALE, SHALE = "d8be94", "e7d2ad", "786557"
BRASS, GUNMETAL, BLACK = "d19a48", "404245", "282930"
WET, MOSS, FERN = "4f5447", "6e7e37", "94a744"
BAY, GRADE = 7.5, 2.5


def ink(c):
    return tuple(np.clip(rgb(c), 0, 255).astype(int))


class MillSheet:
    """One painted sheet, with separate courses for brick, ashlar and setts."""
    compact = True

    @staticmethod
    @lru_cache(maxsize=1)
    def image():
        rng = Random(7926)
        im = Image.new("RGB", (768, 768), "white")
        brush = ImageDraw.Draw(im)
        for y0, rows, cols, h, mortar, palette in [
            (20, 12, 24, 14, "aa8169", (*BRICKS, "ae6046", "a86348", "7c4439", "974232")),
            (192, 8, 12, 23, "615950", ("958571", "a59981", "b6a38a", "a78f78", "90816d", "988475")),
            (384, 14, 20, 17, "68635e", ("998b7b", "ae9f8e", "80807b", "91877e", "a2968b", "8c8680")),
        ]:
            brush.rectangle((0, y0 - 2, 767, y0 + h * rows + 1), ink(mortar))
            for j in range(rows):
                w = 768 / cols
                start = -int(0.5 * w) if j % 2 else 0
                while start < 768:
                    a = start + 1
                    b = start + (int(w) if y0 != 384 else rng.randint(26, 50)) - 1
                    start = b + 1
                    y = y0 + j * h + 1
                    end = y + h - 2
                    c = tint(rng.choice(palette), rng.uniform(0.94, 1.06))
                    cut = rng.randint(1, 4)
                    outline = [(a, y + 2), (a + 2, y), (b - cut, y), (b, y + cut),
                               (b, end - 1), (b - 2, end), (a + cut, end), (a, end - cut)]
                    brush.polygon(outline, ink(c))
                    brush.line(outline[:3], ink(c * 1.12))
                    brush.line(outline[4:], ink(c * 0.76))
                    for _ in range(9):
                        x, v = rng.randint(a + 2, b - 5), rng.randint(y + 2, end - 2)
                        brush.line((x, v, x + rng.randint(1, 4), v), ink(c * rng.uniform(0.87, 1.09)))
        # Lime bloom and chips collect along the recessed mortar joints.
        for y0, rows, h, colors in [
            (20, 12, 14, ("c89978", "ce9674", "e0b589", "deb28c", "be876c")),
            (192, 8, 23, ("c8b598", "cfc0a5", "aa9d85", "beac96", "736757")),
        ]:
            for _ in range(88):
                x = rng.randrange(1, 767)
                y = y0 + rng.randrange(1, rows) * h
                c = rgb(rng.choice(colors))
                for _ in range(rng.randint(8, 26)):
                    vx = x + int(rng.gauss(0, 7.5))
                    vy = y + int(rng.gauss(0, 1.8))
                    brush.line((vx, vy, vx + rng.randint(0, 5), vy), ink(c * rng.uniform(0.84, 1.02)))
        # Grain band and a band of pitted limestone, tinted again per face.
        rng2 = np.random.default_rng(96)
        yy, xx = np.indices((64, 768))
        wave = yy + 0.8 * np.cos(xx * 0.058 + yy * 0.13) + 0.6 * np.sin(0.14 * xx)
        grain = 224 + 9 * np.sin(wave * 1.85) + 6 * rng2.normal(size=xx.shape)
        grain[(wave % 6.3) < 0.81] -= 17
        im.paste(Image.fromarray(np.clip(grain, 0, 255).astype("uint8")), (0, 630))
        stone = 238 + 5 * np.cos(xx * 0.06 + yy * 0.21) + 6 * rng2.normal(size=xx.shape)
        stone[rng2.random(xx.shape) < 0.015] -= 42
        im.paste(Image.fromarray(np.clip(stone, 0, 255).astype("uint8")), (0, 701))
        return im.quantize(128, dither=Image.Dither.NONE)


def mason():
    return Mesh(ao=0.18, rough=0.84, paint=MillSheet)


def triangulate_bends(m):
    """Resolve the folded quads at a changing pitch or a sharp turn in a coil."""
    panels, m.faces = m.faces, []
    for record in panels:
        points, colors, uv, norm, normal, smooth = record
        if len(points) != 4 or abs((points[2] - points[0]) @ normal) < 0.00001:
            m.faces.append(record)
            continue
        for idx in ([0, 1, 2], [0, 2, 3]):
            m.face(points[idx], colors[idx], uv=uv[idx], norm=norm[idx] if norm is not None else None, smooth=smooth)
    return m


def face(m, points, color, normal, uv=None):
    """A face with winding fixed even on a mirrored elevation."""
    m.face(points, color, normal, uv=uv)


def wall_uv(points, x0, w, y0, h, *, stone=False):
    v, height = (194, 180) if stone else (21, 166)
    return [(1 + 766 * (x - x0) / w, v + height * (1 - (y - y0) / h)) for x, y, _ in points]


def chip(m, p, z, thickness, color, *, bevel=0.0, joint=0.0):
    """A convex dressed stone seen from +Z, with a splayed arris."""
    points = np.array(p)
    mid = points.mean(axis=0)
    outside = points + (mid - points) * joint
    inside = outside + (mid - outside) * bevel
    offset = V(0, 0, min(0.024, thickness * 0.3))
    bottom = [V(x, y, z - thickness) for x, y in outside]
    seat = [v + Z * thickness - (offset if bevel else 0) for v in bottom]
    front = [V(x, y, z) for x, y in inside]
    center = V(*mid, z)
    for i in range(len(p)):
        j = (i + 1) % len(p)
        edge = (seat[i] + seat[j]) / 2 - center
        side = V(edge[0], edge[1], 0)
        face(m, [bottom[i], bottom[j], seat[j], seat[i]], tint(color, 0.86), side)
        if bevel:
            face(m, [seat[i], seat[j], front[j], front[i]], tint(color, 1.05), Z)
    left = int((mid[0] * 16 + mid[1] * 11) % 590)
    size = np.maximum(np.ptp(inside, axis=0), 0.01)
    uv = [(left + 80 + (v[0] - mid[0]) * 95 / size[0], 733 - (v[1] - mid[1]) * 42 / size[1]) for v in front]
    face(m, front, color, Z, uv)


def coping(m, left, right, y, z, depth, count, color, *, h=0.135, seed=37):
    """Clipped coping blocks on a continuous bed. Top is the stated grade."""
    rng = Random(seed)
    w = (right - left) / count
    m.box(((left + right) / 2, y - h * 0.71, z), (right - left - 0.08, h * 0.82, depth - 0.074), SHALE)
    for i in range(count):
        x = left + w * (i + 0.5)
        l = left if i == 0 else x - w * 0.5 + 0.005
        r = right if i == count - 1 else x + w * 0.5 - 0.005
        m.box(((l + r) * 0.5, y - h * 0.5, z), (r - l, h, depth),
              tint(color, rng.uniform(0.9, 1.05)), b=0.033)


def vine(m, x, y, z, length, seed):
    """Ivory-veined leaves in short, asymmetric drapes."""
    rng = Random(seed)
    n = round(length / 0.063)
    prev = V(x, y, z - 0.04)
    for i in range(n):
        q = i / n
        p = V(x + 0.037 * sin(0.8 * i + seed), y - length * q, z + rng.uniform(-0.005, 0.009))
        m.cylinder(prev, p, 0.008, "647238", 4, caps=False)
        prev = p
        a = (-1 if i % 2 else 1) * rng.uniform(0.05, 0.1)
        d = V(a, rng.uniform(-0.117, -0.063), rng.uniform(0.027, 0.070)) * (1 - 0.37 * q)
        k = unit(V(-d[1], d[0], 0)) * rng.uniform(0.046, 0.071) * (1 - q * 0.51)
        tip = p + d
        mid = p + d * 0.54 + Z * 0.034
        color = rng.choice((MOSS, FERN, "8c9a42", "5b7d38"))
        for sign in BOTH:
            edge = p + d * 0.36 + k * sign
            c = tint(color, 1.05 if sign == 1 else 0.91)
            for a0, b0 in [(p, mid), (mid, tip)]:
                face(m, [a0, b0, edge], c, Z)
                face(m, [a0, b0, edge], tint(c, 0.78), -Z)


def arch(x):
    # Segmental arch, 6.26 m clear between skewbacks, 2.035 m headroom.
    return 2.035 - 1.087 * (x / 3.13) ** 2


def ring(x):
    """The outside line of the band splays towards the abutment."""
    slope = 2 * 1.087 * x / (3.13 ** 2)
    tangent = unit(V(slope, 1, 0))
    return x + 0.29 * tangent[0], arch(x) + 0.29 * tangent[1]


def arch_front(m, detail):
    """Spandrel, pale dressed ring, keystone and brick parapet on one face."""
    rng = Random(716)
    width = BAY * 0.5
    cuts = np.linspace(-3.13, 3.13, 22)
    # The outer line forms the bottom edge of the brick wall.
    section = [(-width, 0.92), (-3.13, 0.92)] + [ring(x) for x in cuts[1:-1]] + [(3.13, 0.92), (width, 0.92)]
    for (a, ya), (b, yb) in zip(section, section[1:]):
        p = [(a, ya, 2.342), (b, yb, 2.342), (b, 2.43, 2.342), (a, 2.43, 2.342)]
        face(m, p, "ffffff", Z, wall_uv(p, -width, BAY, 0.92, 2.32))
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        p = [(a, arch(a)), (b, arch(b)), ring(b), ring(a)]
        for lo, hi in [(0, 1), (1, 2), (2, 3)]:
            if lo == 1:
                continue
            side = [V(*p[lo], 2.31), V(*p[hi], 2.31), V(*p[hi], 2.39), V(*p[lo], 2.39)]
            face(m, side, SHALE, -Y if lo == 0 else Y)
        face(m, [(x, y, 2.39) for x, y in p], "99816a", Z)
        chip(m, p, 2.46 if i == 10 else 2.433, 0.067, tint(LIME, rng.uniform(0.9, 1.08)),
             bevel=0.092 if detail else 0, joint=0.04)
    for s in BOTH:
        # Stepped, water-darkened feet under each springing.
        for j in range(5):
            x0, x1 = sorted((s * 3.13, s * width))
            y0 = -0.35 + 0.265 * j
            face(m, [(x0, y0, 2.344), (x1, y0, 2.344), (x1, y0 + 0.265, 2.344),
                     (x0, y0 + 0.265, 2.344)], SHALE, Z)
            c = ("524f44", "57604e", "85816a", "aba189", "d0b38e")[j]
            chip(m, [(x0, y0), (x1, y0), (x1, y0 + 0.258), (x0, y0 + 0.258)], 2.402, 0.058, c)
        if detail:
            # Escutcheons on tie rods.
            x = s * 2.49
            m.cylinder((x, 2.04, 2.33), (x, 2.04, 2.383), 0.112, IRON, 8)
            m.cylinder((x, 2.04, 2.37), (x, 2.04, 2.42), 0.043, BRASS, 6)
    # Recessed brick parapet and proud sandstone table.
    m.box((0, 2.406, 2.195), (BAY - 0.03, 0.112, 0.566), "b89a76")
    z0, z1 = 2.023, 2.394
    p = [(-width, 2.462, z1), (width, 2.462, z1), (width, 3.143, z1), (-width, 3.143, z1)]
    uv = [(2, 91), (766, 91), (766, 21), (2, 21)]
    face(m, p, "ffffff", Z, uv)
    face(m, [(x, y, z0) for x, y, _ in p], "f2ede6", -Z, uv)
    for s in BOTH:
        x = s * width
        face(m, [(x, 2.462, z0), (x, 2.462, z1), (x, 3.143, z1), (x, 3.143, z0)], BRICKS[2], X * s)
    m.box((0, 3.168, 2.21), (BAY, 0.050, 0.474), SHALE)
    coping(m, -width, width, 3.328, 2.21, 0.58, 13 if detail else 8, "c6ab88")
    if detail:
        for x, k in ((-2.885, 74), (-2.67, 7), (1.83, 10)):
            vine(m, x, 3.201, 2.417, 0.34 if k == 7 else 0.615, k)
        chip(m, [(-0.156, 2.023), (0.156, 2.023), (0.2, 2.338), (-0.2, 2.338)],
             2.478, 0.056, PALE, bevel=0.08)
        m.cylinder((0, 2.19, 2.468), (0, 2.19, 2.49), 0.081, "725438", 4)
        m.cylinder((0, 2.19, 2.482), (0, 2.19, 2.5), 0.055, GOLD, 4)


def bridge(detail=True):
    m = mason()
    for s in BOTH:
        side = Mesh()
        arch_front(side, detail)
        m.put(side, R=rot(90 - 90 * s))
    cuts = np.linspace(-3.13, 3.13, 22)
    for a, b in zip(cuts, cuts[1:]):
        # The dark crown and lighter springings share the same brick bond.
        p = [(a, arch(a), -2.31), (b, arch(b), -2.31), (b, arch(b), 2.31), (a, arch(a), 2.31)]
        uv = [(1 + (x + 3.13) / 6.26 * 766, 104 + 17.8 * z) for x, _, z in p]
        face(m, p, "c7ab91", -Y, uv)
    for s in BOTH:
        a, b = s * 3.13, s * BAY / 2
        p = [(a, -0.35, -2.344), (a, -0.35, 2.344), (a, arch(a), 2.344), (a, arch(a), -2.344)]
        face(m, p, ["929077", "929077", "e4cbaa", "e4cbaa"], -X * s, uvbox(1, 194, 765, 128))
        face(m, [(b, -0.35, -2.344), (b, -0.35, 2.344), (b, 2.406, 2.344), (b, 2.406, -2.344)],
             "d3b994", X * s, uvbox(1, 194, 765, 179))
        face(m, [(a, -0.35, -2.344), (a, -0.35, 2.344), (b, -0.35, 2.344), (b, -0.35, -2.344)], SHALE, -Y)
        face(m, [(b, 2.406, -1.58), (b, 2.406, 1.58), (b, 2.5, 1.58), (b, 2.5, -1.58)], SHALE, X * s)
        for side in BOTH:
            face(m, [(b, 2.406, side * 2.03), (b, 2.406, side * 2.344),
                     (b, 2.462, side * 2.344), (b, 2.462, side * 2.03)], "b89a76", X * s)
        # Stone kerbs follow the edges of the lane.
        coping(m, -3.75, 3.75, GRADE, s * 1.805, 0.450, 14 if detail else 7, STONE, h=0.094)
    face(m, [(-3.75, GRADE, -1.58), (3.75, GRADE, -1.58), (3.75, GRADE, 1.58),
             (-3.75, GRADE, 1.58)], "faf5ed", Y, uvbox(2, 385, 764, 235))
    return m


def pier_head(m):
    """A lancet pair and a steep pitched hood over a pointed cutwater."""
    # Nose shape narrows toward the impost. Back edge disappears into the pier.
    def profile(w, z, y):
        return [V(-w, y, 2.305), V(-w, y, 2.585), V(-0.071, y, z), V(0.071, y, z),
                V(w, y, 2.585), V(w, y, 2.305)]

    last = None
    for w, z, y, color in [
        (0.598, 3.514, -0.339, "565147"), (0.598, 3.514, -0.055, "535147"),
        (0.59, 3.496, 0.012, WET), (0.583, 3.452, 0.282, "60624d"),
        (0.562, 3.422, 0.334, "7c7863"), (0.55, 3.414, 0.598, "9c8b70"),
        (0.55, 3.414, 0.619, SHALE), (0.537, 3.392, 0.913, "ab967a"),
        (0.57, 3.44, 0.95, "b8a176"), (0.57, 3.44, 1.057, "e4cba3"),
        (0.55, 3.413, 1.112, PALE), (0.525, 2.735, 1.636, "b59e7c"),
    ]:
        ring_row = profile(w, z, y)
        if last is None:
            face(m, ring_row, color, -Y)
        else:
            for i in range(5):
                cols = tint(color, (0.88, 1.01, 1.065, 0.946, 0.86)[i])
                face(m, [last[i], last[i + 1], ring_row[i + 1], ring_row[i]],
                     cols, (V(-1, 0, 0), V(-1, 0, 1), Z, V(1, 0, 1), X)[i])
            face(m, [last[-1], last[0], ring_row[0], ring_row[-1]], color, -Z)
        last = ring_row
    face(m, last, LIME, Y)
    m.box((0, 2.038, 2.486), (1.047, 0.982, 0.44), "a85740",
          uvs={"Z": uvbox(256, 22, 124, 104)}, tones={"Z": "ffffff"})
    # A pair of blind brick relieving arches, sheltered by a projecting stringcourse.
    for x in (-0.235, 0.235):
        pts = [(x - 0.18, 1.675), (x + 0.18, 1.675)]
        pts += [(x + cos(k * pi / 8) * 0.18, 2.004 + sin(k * pi / 8) * 0.198) for k in range(9)]
        face(m, [(a, b, 2.716) for a, b in pts], "573937", Z)
        for i in range(8):
            a, b = i * pi / 8, (i + 1) * pi / 8
            strip = [(x + cos(q) * r, 2.004 + sin(q) * (r + 0.018)) for q, r in
                     [(a, 0.16), (b, 0.16), (b, 0.222), (a, 0.222)]]
            chip(m, strip, 2.761, 0.072, PALE if i % 3 else LIME, joint=0.025)
    for x in (-0.438, 0.0, 0.438):
        m.box((x, 1.85, 2.718), (0.095 if x else 0.134, 0.371, 0.108), "c9b488")
        m.box((x, 1.987, 2.731), (0.143 if x else 0.178, 0.071, 0.114), PALE)
    m.box((0, 1.665, 2.563), (1.116, 0.098, 0.438), LIME, b=0.044)
    m.box((0, 2.366, 2.539), (1.132, 0.105, 0.41), "987958", b=0.029)
    m.box((0, 2.498, 2.536), (1.197, 0.169, 0.478), "dfc699", b=0.049)
    for x in (-0.364, 0.364):
        vine(m, x, 2.424, 2.768, 0.348 if x > 0 else 0.185, 381 if x > 0 else 15)


def cutwater():
    m = mason()
    for s in BOTH:
        end = Mesh()
        pier_head(end)
        m.put(end, R=rot(90 - 90 * s))
    return triangulate_bends(m)


def eye(m, x, y, z, r=0.116):
    m.cylinder((x, y, z - 0.095), (x, y, z + 0.034), 0.114, BLACK, 8)
    m.cylinder((x, y, z + 0.021), (x, y, z + 0.144), 0.048, GUNMETAL, 8)
    m.pipe([(x + cos(a) * r, y - r + sin(a) * r, z + 0.087) for a in np.arange(14) * tau / 14],
           0.021, GUNMETAL, n=6, closed=True)


def buttress(m, x):
    # A recessed panel either side of a projecting batter.
    for y0, y1, front, w, c in [
        (-0.342, 0.134, 0.0, 0.498, WET), (0.134, 0.305, -0.004, 0.475, "6c7057"),
        (0.305, 0.717, -0.012, 0.446, "938772"), (0.717, 0.743, -0.027, 0.424, SHALE),
        (0.743, 1.151, -0.021, 0.41, "beae8b"), (1.151, 1.176, -0.036, 0.387, SHALE),
        (1.176, 1.603, -0.029, 0.378, "baab8d"), (1.603, 1.624, -0.043, 0.357, SHALE),
        (1.624, 1.932, -0.042, 0.339, "c6b28f"), (1.932, 2.044, -0.006, 0.428, PALE),
    ]:
        rear = -0.217
        m.box((x, (y0 + y1) / 2, (front + rear) / 2), (w, y1 - y0, front - rear),
              c, b=0.038, skip="z")


def grating(m):
    """Arched brick relief over a recessed iron grille."""
    # Ring lies proud of dark backing. Jambs follow the same projection.
    p = [(-0.69, -0.315), (0.69, -0.315)] + [(0.69 * cos(a), 0.62 + 0.61 * sin(a))
                                             for a in np.linspace(0, pi, 13)]
    face(m, [(x, y, -0.122) for x, y in p], "282831", Z)
    for s in BOTH:
        for i in range(3):
            x0, x1 = sorted([0.677 * s, 0.866 * s])
            y0 = -0.33 + 0.318 * i
            c = (WET, SHALE, STONE)[i]
            chip(m, [(x0, y0), (x1, y0), (x1, y0 + 0.31), (x0, y0 + 0.31)], -0.017, 0.179, c, bevel=0.08)
    for i in range(13):
        a, b = pi * i / 13, pi * (i + 1) / 13
        pts = [(cos(t) * r, 0.619 + sin(t) * (r - 0.08)) for t, r in
               [(a, 0.671), (b, 0.671), (b, 0.878), (a, 0.878)]]
        chip(m, pts, -0.008 if i == 6 else -0.027, 0.179, "dac7a4" if i % 4 else "bd9d7e", bevel=0.08, joint=0.033)
    for x in np.arange(-3, 4) * 0.174:
        top = 0.658 + 0.61 * (1 - (x / 0.689) ** 2) ** 0.5
        m.cylinder((x, -0.21, -0.082), (x, top, -0.082), 0.025, "51534b", 6)
    for y in (0.168, 0.727):
        m.box((0, y, -0.054), (1.412, 0.082, 0.042), GUNMETAL)
        for x in np.arange(-3, 4) * 0.174:
            m.cylinder((x, y, -0.037), (x, y, -0.021), 0.022, "986441", 6)


def quay(kind="bond"):
    m = mason()
    m.box((0, 0.8205, -0.322), (5, 2.341, 0.356), "967e67", skip="Z",
          tones={"z": "f1e7d9"}, uvs={"z": uvbox(3, 195, 762, 177)})
    # Extend the battered foot through the water surface, so a recessed
    # vertical panel never opens a slot beside a flush river tile.
    for s in BOTH:
        x = s * 2.5
        face(m, [(x, -0.35, -0.144), (x, -0.366, 0.052), (x, 0.086, 0.013),
                 (x, 0.387, -0.144)], WET, s * X)
    face(m, [(-2.5, -0.35, -0.144), (-2.5, -0.366, 0.052), (2.5, -0.366, 0.052),
             (2.5, -0.35, -0.144)], WET, -Y)
    # Ascending gradient in the blocks follows the wet mark on each pier.
    for low, high, c, c2 in [
        (-0.35, 0.086, "797760", "8f956e"), (0.086, 0.387, "9ca473", "ccc698"),
        (0.387, 0.798, "ccc698", "f8ecd9"), (0.798, 1.991, "f8ecd9", "fffefa"),
    ]:
        battered = {-0.35: 0.052, 0.086: 0.013}
        u, v = battered.get(low, -0.144), battered.get(high, -0.144)
        low = -0.366 if low == -0.35 else low
        p = [(-2.5, low, u), (2.5, low, u), (2.5, high, v), (-2.5, high, v)]
        face(m, p, [c, c, c2, c2], Z, wall_uv(p, -2.5, 5, -0.35, 2.42, stone=True))
    for x in [-1.25, 1.25]:
        buttress(m, x)
    m.box((0, 2.054, -0.26), (5, 0.126, 0.48), "b3a084")
    m.box((0, 2.241, -0.2825), (5, 0.248, 0.435), "ae6946",
          tones={"Z": "fff9e7"}, uvs={"Z": uvbox(2, 34, 555, 29)})
    coping(m, -2.5, 2.5, 2.5, -0.25, 0.50, 9, "cdb996")
    for x, n in [(-2.074, 4), (1.681, 7), (1.937, 6)]:
        vine(m, x, 2.401, 0.003, n * 0.086, n * 74)
    if kind == "culvert":
        grating(m)
    if kind == "mooring":
        for x in (-1.25, 1.25):
            eye(m, x, 1.258, -0.018, 0.155)
    return m


def steps(reverse=False):
    m = mason()
    back = Mesh()
    back.box((0, 0.9995, -1.55), (5, 2.699, 0.4), "a7947d", tones={"Z": "ffffff", "z": "e9dcca"},
             uvs={"Z": uvbox(1, 195, 766, 177), "z": uvbox(1, 195, 766, 177)})
    coping(back, -2.5, 2.5, 2.5, -1.55, 0.4, 9, LIME, h=0.151)
    # A continuous oak handrail on forged knees, clear of the quay deck.
    a, b = V(-0.646, 2.299, -1.195), V(1.719, 1.055, -1.195)
    for pt in (a, b):
        back.cylinder(pt, pt - Z * 0.23, 0.033, IRON, 7)
        back.cylinder(pt - Z * 0.133, pt - Z * 0.184, 0.091, IRON, 8)
    back.cylinder(a + V(-0.139, 0.073, 0), b + V(0.139, -0.073, 0), 0.046, CUT, 8)
    # The top tread and low landing extend to the exact modular boundaries.
    pitch = 0.303
    for i in range(13):
        y = GRADE - 0.19 * i
        x0 = -2.5 if not i else -2.056 + (i - 1) * pitch
        x1 = x0 + pitch if i else -2.056
        if i == 12:
            x1 = 2.5
        w = x1 - x0
        stain = blend("ab987d", WET, max(0, 1 - y / 0.62))
        back.box(((x0 + x1) * 0.5, (y - 0.468) * 0.5, -0.6925),
                 (w, y + 0.232, 1.315), stain, skip="zZ")
        for bottom, top, lo, hi in [(-0.35, 0.384, "898b68", "ede5d1"), (0.384, 2.5, "ede5d1", "f8f1df")]:
            if bottom >= y - 0.118:
                continue
            high = min(y - 0.118, top)
            upper = blend(lo, hi, (high - bottom) / (top - bottom))
            p = [(x0, bottom, -0.035), (x1, bottom, -0.035), (x1, high, -0.035), (x0, high, -0.035)]
            face(back, p, [lo, lo, upper, upper], Z, wall_uv(p, -2.5, 5, -0.35, 2.74, stone=True))
        c = tint(LIME, [1.024, 0.936, 0.99, 0.963, 0.901][i % 5])
        l = x0 + (0.006 if i else 0.0)
        r = x1 + (0.012 if i < 12 else 0.0)
        back.box(((l + r) / 2, y - 0.059, -0.675), (r - l, 0.118, 1.35), c, b=0.021)
    back.box((0, -0.141, -0.005), (5.0, 0.418, 0.06), WET)
    eye(back, 2.144, 0.915, -1.288)
    vine(back, 1.869, 2.374, -1.272, 0.517, 642)
    vine(back, 2.074, 2.371, -1.272, 0.646, 667)
    m.put(back, scale=(-1, 1, 1) if reverse else 1)
    return m


class Riffles:
    """A five-metre repeat with longer reflections inside the wider reaches."""

    compact = True

    def __init__(self, bays, shade):
        self.bays, self.shade = bays, shade

    def image(self):
        ox, oy = np.meshgrid(np.linspace(0, self.bays, 256 * self.bays + 1), np.linspace(0, 1, 257))
        x, z = ox * tau, oy * tau
        # The edge function and its first derivative match on every side.
        mid = np.sin(z / 2) ** 2 * np.sin(x / self.bays / 2) ** 2
        a = z + 0.021 * np.sin(x + 2 * z) + 0.016 * np.cos(3 * x - z)
        a += 0.008 * np.sin(6 * x + z) + 0.004 * np.cos(10 * x - 2 * z)
        a += 0.064 * mid * np.cos(7 * x / self.bays - 4 * z)
        a += 0.016 * np.cos(13 * x + 2 * z) + 0.004 * np.sin(23 * x - 4 * z)
        # Subtle, broader areas of reflected sky run between puddles of shade.
        drift = np.cos(x / self.bays + 3.6 * np.sin(a)) * mid
        bank = np.cos(2 * x / self.bays - 0.37 * np.cos(2 * z)) * mid
        slow = (np.sin(x + 2 * a) + 0.6 * np.cos(2 * x - a) + np.cos(5 * x + 2 * a)) / 2.6
        chop = (np.sin(17 * a + x) + 0.82 * np.cos(23 * a - 2 * x) + 0.41 * np.sin(31 * a + 3 * x))
        chop += 0.42 * np.sin(11 * a + 8 * x) + 0.34 * np.cos(47 * a + x)
        d = np.clip(0.37 + 0.28 * slow + 0.097 * chop + 0.23 * drift - 0.31 * bank, 0, 1)
        deep, pale = rgb("183e3d"), rgb("6995a1")
        c = deep + (pale - deep) * d[:, :, None]
        c += ((1 - d) * (1 + np.sin(x - 2 * a)) * 0.5)[:, :, None] * V(8, 6, -8)
        fleck = np.clip((chop + 1.1 * slow + 0.6 * drift - 1.91) * 2.5, 0, 1)
        c += fleck[:, :, None] ** 2 * V(56, 55, 51)
        c += np.clip(8 * (chop + 0.5 * slow - 2.67), 0, 1)[:, :, None] * V(45, 43, 34)
        if self.shade:
            bank = np.clip(18 * mid, 0, 1)
            c *= 1 - (bank * 0.44)[:, :, None]
        return Image.fromarray(np.round(c / 2).astype("uint8") * 2)


def water(bays=1, shade=False):
    m = Mesh(rough=0.31, metal=0.16, paint=Riffles(bays, shade))
    # A level top keeps the punt datum exact. The relief is in the normals.
    n, k = 12 * bays, 24

    def vertex(i, j):
        a, b = i / n, j / k
        u, v = a * bays * tau, b * tau
        return (V((a - 0.5) * 5 * bays, 0, (b - 0.5) * 5), (0.5 + a * bays * 256, 0.5 + b * 256),
                unit(V(0.042 * sin(2 * u + 3 * v), 1, 0.063 * sin(11 * v + 2 * u) + 0.024 * cos(4 * u - 7 * v))))

    for i in range(n):
        for j in range(k):
            coords = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            p, uv, norm = zip(*(vertex(ii, jj) for ii, jj in coords))
            m.face(p, "ffffff", Y, uv=uv, norm=norm)
    # Dark enamel sides reach just above the toe of the adjoining quay.
    top = [V(a * bays * 2.5, 0, b * 2.5) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bottom = [p - V(np.sign(p[0]) * 0.028, 0.328, np.sign(p[2]) * 0.028) for p in top]
    for i in range(4):
        face(m, [bottom[i - 1], bottom[i], top[i], top[i - 1]], "7a9291", top[i] + top[i - 1])
    face(m, bottom, "5d6765", -Y)
    return m


def bollard(m, x, z, h):
    profile = [(0.121, 0), (0.121, 0.071), (0.091, 0.089), (0.086, 0.126),
               (0.068, 0.159), (0.062, h - 0.191), (0.078, h - 0.162),
               (0.079, h - 0.085), (0.092, h - 0.078, BRASS), (0.092, h - 0.057, BRASS),
               (0.084, h - 0.044), (0.04, h), (0.022, h + 0.004)]
    m.lathe(V(x, 0, z), profile, 9, GUNMETAL)


def rail(iron=False):
    m = Mesh(ao=0.16, rough=0.62, metal=0.25)
    for x in (-2.37, 0, 2.37):
        bollard(m, x, 0, 1.039)
    for a in (-2.37, 0):
        if iron:
            # Cast fish-bladder motifs between pairings of forged bars.
            for y in (0.185, 0.741, 0.937):
                m.box((a + 1.185, y, 0), (2.307, 0.052, 0.056 if y < 0.9 else 0.086), IRON)
            for i in range(1, 14):
                x = a + i * 2.37 / 14
                m.box((x, 0.563, 0), (0.026, 0.755, 0.026), GUNMETAL, R=rot(45))
                if i % 2:
                    m.box((x, 0.839, 0), (0.095, 0.095, 0.029), BRASS, R=rot(45, Z))
                else:
                    m.pipe([(x + 0.15 * cos(t), 0.477 + 0.245 * sin(t), 0) for t in np.arange(12) * tau / 12],
                           0.013, IRON, n=4, closed=True, smooth=False)
            continue
        # Forty-degree alternating link tilt gives a readable chain from above.
        for i in range(18):
            u = (i + 0.5) / 18
            center = V(a + u * 2.37, 0.892 - 1.112 * u * (1 - u), 0)
            h = unit(V(2.37, 1.112 * (2 * u - 1), 0))
            up = rot(42 if i % 2 else -42, h) @ V(-h[1], h[0], 0)
            gloss = tint("746057", (0.93, 1.07, 1.0)[i % 3])
            m.pipe([center + 0.092 * h * cos(t) + 0.049 * up * sin(t) for t in np.arange(10) * tau / 10],
                   0.013, gloss, n=5, closed=True, smooth=False, ref=np.cross(h, up))
    return m


def landing():
    m = mason()
    rng = Random(649)
    for i in range(21):
        x = (i - 10) * 5 / 21
        c = rng.choice(("9f7551", "ad8058", "b28b66", "9e7d58", "977151"))
        j = rng.randint(1, 420)
        m.box((x, 0.181, 0.734), (5 / 21 - 0.008, 0.078, 1.468), c,
              uvs={"Y": [(j, 631), (j, 683), (j + 297, 683), (j + 297, 631)]})
        for z in (0.126, 1.337):
            m.cylinder((x, 0.211, z), (x, 0.225, z), 0.014, BLACK, 6, caps=(False, True))
    for z in (0.126, 1.305):
        m.box((0, 0.069, z), (5, 0.153, 0.182), OAK, uvs={"Z": uvbox(2, 633, 764, 46)})
        for x in (-2.07, 0, 2.07):
            m.cylinder((x, -0.372, z), (x, 0.097, z), 0.125, WET, 8)
    for x in (-2.07, 0, 2.07):
        m.box((x, 0.089, 1.551), (0.207, 0.528, 0.193), CUT, b=0.029)
        for y in (0.25, 0.058):
            m.box((x, y, 1.55), (0.224, 0.064, 0.2), IRON, b=0.026)
            m.cylinder((x, y, 1.643), (x, y, 1.664), 0.022, BRASS, 6)
        m.box((x, 0.081, 1.422), (0.122, 0.115, 0.19), OAK)
    for x in (-1.687, 1.687):
        m.box((x, 0.239, 1.23), (0.206, 0.042, 0.176), GUNMETAL, b=0.031)
        m.lathe(V(x, 0.251, 1.23), [(0.089, 0), (0.063, 0.046), (0.072, 0.141),
                  (0.096, 0.153), (0.093, 0.184), (0.055, 0.193)], 9, BLACK)
    # A loop tied around the left cleat, then coiled loosely on the planks.
    rope = [V(-1.687 + 0.085 * cos(t), 0.33 - 0.009 * t, 1.23 + 0.085 * sin(t))
            for t in np.linspace(0, 1.5 * pi, 9)]
    rope += [V(-1.47, 0.24, 1.032), V(-1.374, 0.239, 0.926)]
    for t in np.linspace(0, 6.24 * pi, 66):
        r = 0.256 - 0.0063 * t
        rope.append(V(-1.374 + sin(t) * r, 0.239, 0.704 + cos(t) * r))
    m.pipe(rope, 0.017, "d7b46d", n=5)
    return triangulate_bends(m)


def entries():
    """Shared placement and selection data for the gallery and local exports."""
    def item(key, title, description, tags, view, placement, *states):
        data = dict(id=f"beck-{key}", name=title, kind="model" if states else "recipe",
                    category="Waterfront", origin="original", createdFor="Model Kit",
                    credit="Model Kit workshop", source="Model Kit workshop", license="CC0-1.0",
                    provenance="Original procedural work by Codex for Model Kit. Editable in builders/models/beck_river.py.",
                    scale="Metres, Y up.", tags=["beckford", *tags.split(), "waterfront", "stylized", "low-poly"],
                    description=description, preview=dict(azimuth=view[0], elevation=view[1]), placement=placement)
        if len(states) > 1:
            data["defaultState"] = states[0][0]
            data["states"] = [dict(id=s, name=label, description=text) for s, label, text, _ in states]
            if states[1][0] == "distant":
                data["states"][0]["lods"] = ["distant"]
        return data, states

    yield item("bridge-bay", "Pale arch bridge bay",
               "A shallow arch of dressed limestone carries a cobbled lane between ivy and low red brick parapets.",
               "river bridge arch road crossing masonry span stone brick cobbles", (23, 15),
               {"Origin": "Centre of span at water level", "Pitch": "7.5 m along X, parapets at Z ±2.5 m",
                "Road": "Y 2.5 m, clear lane 3.16 m", "Opening": "6.26 m wide, 2.03 m high at the crown"},
               ("near", "Near", "Clipped voussoirs, bronze ties and ivy at the coping.", bridge),
               ("distant", "Distant", "Broad capstones over the same clear arch.", lambda: bridge(False)))
    yield item("cutwater", "Twin niche cutwaters",
               "Two pointed stone noses split the current around a bridge pier. A pair of blind arches crowns each one.",
               "bridge river pier breakwater buttress arch masonry cutwater", (53, 19),
               {"Origin": "Centre of a joint between bridge bays at water level",
                "Fit": "Straddles the 5 m wide deck, noses at Z ±3.514 m"},
               ("pair", "Pair", "", cutwater))
    yield item("quay-wall", "Ivy quay wall",
               "A pale coping and brick band run above two tapered buttresses. The lowest courses are dark with river moss.",
               "river stone retaining wall quayside harbour dock culvert iron grating", (27, 19),
               {"Origin": "Waterline on the quay face, water on +Z", "Span": "5 m along X",
                "Coping": "Y 2.5 m, Z −0.5 to 0 m", "Foot": "Lowest point at Y −0.366 m"},
               ("bond", "Plain", "Unbroken stone bond between the buttresses.", quay),
               ("culvert", "Culvert", "An arched outlet with a riveted iron grille.", lambda: quay("culvert")),
               ("mooring", "Mooring", "A heavy iron mooring ring on each buttress.", lambda: quay("mooring")))
    yield item("quay-steps", "Ferry stairs",
               "A worn flight of stone steps descends beside the river, with a timber handrail and a ring for tying up.",
               "quay stairs stone steps ferry landing river stairway", (29, 26),
               {"Origin": "Waterline on the quay face, water on +Z", "Span": "5 m along X, Z −1.75 to 0 m",
                "Levels": "From Y 2.5 m to a landing at Y 0.22 m"},
               ("right", "Down right", "Descends towards +X.", steps),
               ("left", "Down left", "Descends towards −X.", lambda: steps(True)))
    yield item("river", "Willow reach",
               "Short ripples break up the blue of the sky and the deep green reflections of the bank.",
               "river tile water willows canal ripples channel stream", (23, 34),
               {"Origin": "Centre of the water surface at Y 0 m", "Flow": "Along Z on a 5 m pitch",
                "Width": "5 m square or 15 m across X"},
               ("reach", "Reach", "A square five-metre tile.", water),
               ("wide", "Wide", "A continuous fifteen-metre reach to fit the twin arches.", lambda: water(3)),
               ("bridge-shadow", "Bridge shadow", "A darker reach under the bridge with sunlit edges.", lambda: water(3, True)))
    yield item("river-landing", "Rope coil landing",
               "Oak planks on driven piles with fenders, paired bollards and a loose coil of line.",
               "river landing ferry pier jetty platform dock mooring timber rope", (26, 24),
               {"Origin": "Waterline against the wall at Z 0 m", "Span": "5 m along X, projecting 1.664 m towards +Z",
                "Deck": "Y 0.22 m, level with the foot of the ferry stairs"},
               ("landing", "Landing", "", landing))
    yield item("quay-rail", "Quayside rail",
               "Three turned iron posts with narrow brass collars carry two lengths of barrier along the quay.",
               "chain rail railing quay fence promenade iron post bollard", (25, 16),
               {"Origin": "Centre post at paving level", "Pitch": "5 m along X",
                "Wall": "Place at Y 2.5 m and Z −0.25 m on the ivy quay wall"},
               ("chain", "Chain", "Hanging lengths of interlocked iron chain.", rail),
               ("iron", "Railing", "Oval ironwork with brass lozenges beneath a continuous rail.", lambda: rail(True)))
    recipe, _ = item("twin-arches", "Beckford twin arches",
                     "Two brick bays meet above a pointed pier, carrying a cobbled road between the riverbanks.",
                     "river bridge crossing cobblestone brick stone cutwater arch", (22, 13),
                     {"Origin": "Central pier at water level", "Road": "Y 2.5 m at X ±7.5 m",
                      "River": "15 m wide, flowing along Z"})
    recipe["parts"] = [dict(id="beck-bridge-bay", state="near", translation=[x, 0, 0]) for x in (-3.75, 3.75)]
    recipe["parts"].append(dict(id="beck-cutwater"))
    yield recipe, ()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output folder for model and recipe directories")
    parser.add_argument("ids", nargs="*", help="Only rebuild these entries")
    args = parser.parse_args()
    items = {info["id"]: (info, states) for info, states in entries()}
    for key in (args.ids or items):
        if key not in items:
            parser.error(f"Unknown river entry {key}")
        data, states = items[key]
        root = args.output / key
        root.mkdir(parents=True, exist_ok=True)
        path = root / ("metadata.json" if states else "recipe.json")
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
        for i, (sid, name, _, make) in enumerate(states):
            glb = root / (f"states/{sid}.glb" if i else "model.glb")
            glb.parent.mkdir(exist_ok=True)
            model = make()
            glb.write_bytes(model.glb(data["name"] + (f" · {name}" if i else "")))
            print(key, sid, sum(len(row[0]) - 2 for row in model.faces), glb.stat().st_size)


if __name__ == "__main__":
    main()

"""Lighten the original Thimblewick mill, keeping its painted timber and clay.

The two inputs are the first published meshes, before this reduction. Triangle
ranges below refer to those immutable files. The wheel is in shaft-local space.
"""

from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin

import millstock
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from finish import Pixels
from mesh import O, V, X, Y, Z, tint, unit, uvbox
from PIL import Image, ImageFilter
from projectors import sample, tosRGB
from revolving import join, split
from scipy.interpolate import RegularGridInterpolator
from streets import MovingBuilding

MODELS = ("tw-timber-watermill",)
RIDGE = -1.236423262
LOFT = -1.579181254
LEFT, RIGHT = -3.349181254, 3.360818746
BOTH = (-1, 1)


def states(key):
    return ("near", "distant")


class Stock:
    """Read the original expanded triangles, including vertex paint and grain UVs."""

    def __init__(self, name):
        doc, raw = millstock.original(MODELS[0], name)
        self.grain = millstock.picture(doc, raw, 0).convert("RGB")
        parts = [millstock.faces(doc, raw, part) for part in doc["meshes"]]
        self.p, self.n, self.color, self.uv = (
            np.vstack([part[k] for part in parts]).astype(float)
            for k in ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0")
        )
        self.rgb = tosRGB(self.color)
        self.axis = np.array(doc["nodes"][3]["translation"])
        self.times = millstock.array(doc, raw, doc["animations"][0]["samplers"][0]["input"]).ravel()
        self.keys = [(float(t), 0, 0, 45 * i) for i, t in enumerate(self.times)]

    def keep(self, m, start, stop, shift=O, omit=()):
        """Preserve complete faces. Omit a direction only where a solid hides it."""
        for j in range(start, stop):
            if any(np.dot(self.n[j, 0], d) > 0.99999 for d in omit):
                continue
            m.face(self.p[j] + shift, self.rgb[j], uv=self.uv[j] * 256, norm=self.n[j])

    def grid(self, indices, long, cross):
        """Recover the two-dimensional sweep of a roof from its original soffit."""
        pts = np.unique(self.p[indices].reshape(-1, 3).round(5), axis=0)
        u, v = np.unique(pts[:, long]), np.unique(pts[:, cross])
        y = pts[np.lexsort((pts[:, cross], pts[:, long])), 1].reshape(len(u), len(v))
        return RegularGridInterpolator((u, v), y, bounds_error=False, fill_value=None)


@lru_cache(maxsize=2)
def source(name):
    return Stock(name)


class Mill(MovingBuilding):
    """Keep the repeating grain separate from the sheet of baked shingles."""

    def __init__(self, stock, sheet):
        super().__init__("Waterwheel", paint=Pixels(stock.grain), rough=0.65, both=True)
        self.sheet = sheet

    def face(self, p, c, side=None, uv=None, **kw):
        # The second mesh samples the clay sheet. Plain faces use the
        # unpainted paper in its margin, not the corner of the first tile.
        if len(self.joints) == 1 and uv is None:
            uv = [(0.57, 0.57)] * len(p)
        super().face(p, c, side, uv=uv, **kw)

    def glb(self, name):
        doc, b = split(super().glb(name))
        doc["samplers"][0].update(wrapS=10497, wrapT=10497)
        prim = doc["meshes"][1]["primitives"][0]
        prim["material"] = 1
        base, relief = self.sheet
        paint = millstock.texture(doc, b, base, quality=89 if base.width > 1200 else 84)
        normal = millstock.texture(doc, b, relief)
        doc["materials"].append(
            {
                "name": "Clay and stone",
                "doubleSided": True,
                "normalTexture": {"index": normal},
                "pbrMetallicRoughness": {
                    "roughnessFactor": 0.65,
                    "metallicFactor": 0,
                    "baseColorTexture": {"index": paint},
                },
            }
        )

        millstock.tangents(doc, b, prim)
        return join(doc, b)


# Each slope gets its own area of the sheet. U runs along the ridge. V runs
# down the pitch. The end grain is visible to this projection, even on the
# tiny bevels between neighbouring shingles.
SIZE = np.array((2016, 1760))
STONE = ((1380, 1050, 560, 76), (-2.95, 0.50, 2.99, 1.06))
STACK = ((1380, 1152, 230, 344), (1.45, 5.817, 2.430, 7.5475))


def tileset(stock, lofted):
    # Every tile was twenty triangles, each moss bud ten. Split the green
    # buds from the clay before projection and put them back as geometry.
    ix = np.r_[16376:17976, 18354:19854] if lofted else np.r_[3866:8726, 9310:14430]
    blocks = ix.reshape(-1, 10)
    red, green, _ = stock.color[blocks].mean((1, 2)).T
    moss = green > red
    return blocks[~moss].ravel(), blocks[moss, 0].reshape(-1, 4)


def slope(lofted, sign):
    if lofted:
        rect = (1380, 12 if sign > 0 else 532, 600, 492)
        u, span = Z, sign * X
        root = LOFT * X + 6.086 * Y
        l, r, depth = -0.986423262, 1.983576738, 2.4
    else:
        rect = (12, 12 if sign > 0 else 896, 1344, 848)
        u, span = X, sign * Z
        root = RIDGE * Z + 6.49 * Y
        l, r, depth = LEFT, RIGHT, 4.19
    v, n = unit(span * 0.68 - Y), unit(span + 0.68 * Y)
    return (rect, (l, root @ v - 0.05, r, root @ v + depth)), np.column_stack((u, v, n))


def project(stock, indices, box, basis, w, h, fill, relief):
    """Ray cast each slope in its own frame. Store albedo and surface
    direction separately so the bevels follow the light as the mill turns.
    """
    shingles = basis[1, 1] < 0
    ss = 2 if shingles else 1
    w *= ss
    h *= ss
    pts = stock.p[indices] @ basis
    scene = EmbreeScene()
    _geometry = TriangleMesh(scene, np.ascontiguousarray(pts, dtype="f"))
    x, y, r, t = box
    out = Image.new("RGB", (w, h), fill)
    normal = Image.new("RGB", (w, h), (128, 128, 255))
    piece = np.full((h, w), -1, dtype=np.int16)
    depth = np.full((h, w), -100, dtype=np.float32)
    for start in range(0, h, 64):
        v, u = np.mgrid[start : min(h, start + 64), 0:w].reshape(2, -1) + 0.5
        origin = np.array([x + u * (r - x) / w, y + v * (t - y) / h, np.full(len(u), 12.0)], dtype="f").T.copy()
        rays = np.zeros_like(origin)
        rays[:, 2] = -1
        hits = scene.run(origin, rays, query="INTERSECT")
        mask = hits >= 0
        g = pts[hits[mask]]
        tri = indices[hits[mask]]
        a = g[:, 0, :2]
        b = g[:, 1, :2] - a
        c = g[:, 2, :2] - a
        d = origin[mask, :2] - a

        def cross(p, q):
            return p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]

        area = cross(b, c)
        i = cross(d, c) / area
        j = cross(b, d) / area
        weight = np.column_stack((1 - i - j, i, j))[:, :, None]
        color = (stock.color[tri] * weight).sum(1)
        st = (stock.uv[tri] * weight).sum(1)
        color *= sample(stock.grain, st % 1)
        # The source is double sided. Point visible normals out of the tiles.
        n = stock.n[tri, 0] @ basis
        n[n[:, 2] < 0] *= -1
        p = (g * weight).sum(1) + n * 0.0008
        if shingles:
            piece[start : start + 64].reshape(-1)[mask] = hits[mask] // 20
            depth[start : start + 64].reshape(-1)[mask] = p[:, 2]
        for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            direction = np.tile(unit(V(*q, 1.2)), (len(p), 1))
            dist = scene.run(np.ascontiguousarray(p, dtype="f"), direction.astype("f"), query="DISTANCE")
            color *= 1 - relief * np.maximum(1 - dist[:, None] / 0.038, 0)
        for image, pixels, bg in ((out, tosRGB(color), fill), (normal, (1 + n) * 127.5, (128, 128, 255))):
            block = np.full((len(u), 3), bg, "uint8")
            block[mask] = np.rint(pixels).astype("uint8")
            image.paste(Image.fromarray(block.reshape(-1, w, 3)), (0, start))
    if shingles:
        # Keep a hairline of shadow on the lower tile where the real cuts
        # change depth. Supersample the small bevels and the wood grain.
        dark = np.zeros_like(depth)
        for axis in (0, 1):
            for step in BOTH:
                delta = np.roll(depth, step, axis) - depth
                seam = piece != np.roll(piece, step, axis)
                dark = np.maximum(dark, seam * np.clip(0.07 + delta * 10, 0, 0.34))
        c = np.asarray(out).astype("f") * (1 - dark[:, :, None])
        out = Image.fromarray(np.rint(c).astype("uint8")).resize((w // ss, h // ss), Image.Resampling.LANCZOS)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.1, percent=57, threshold=3))
        normal = normal.resize(out.size, Image.Resampling.LANCZOS)
    return out, normal


@lru_cache(maxsize=2)
def sheet(far):
    stock = source("model")
    scale = 2 if far else 1
    base = Image.new("RGB", tuple(SIZE // scale), "#ffffff")
    normal = Image.new("RGB", base.size, (128, 128, 255))

    def bake(region, ix, basis, fill, relief):
        rect, box = region
        x, y, w, h = np.array(rect) // scale
        result = project(stock, ix, box, basis, w, h, fill, relief)
        for sheet, tile in zip((base, normal), result):
            sheet.paste(tile, (x, y))
            for i in range(1, 1 + 6 // scale):
                sheet.paste(tile.crop((0, 0, 1, h)), (x - i, y))
                sheet.paste(tile.crop((w - 1, 0, w, h)), (x + w - 1 + i, y))
                sheet.paste(tile.crop((0, 0, w, 1)), (x, y - i))
                sheet.paste(tile.crop((0, h - 1, w, h)), (x, y + h - 1 + i))

    for sign in BOTH:
        for lofted in (True, False):
            region, basis = slope(lofted, sign)
            ix, _ = tileset(stock, lofted)
            dim, center = (0, LOFT) if lofted else (2, RIDGE)
            keep = (stock.p[ix, :, dim].mean(1) - center) * sign > 0
            bake(region, ix[keep], basis, (94, 40, 24), 0.178)
    bake(STONE, np.r_[830:1274], np.eye(3), (69, 57, 49), 0.312)
    bake(STACK, np.r_[20754:21774], np.eye(3), (95, 56, 43), 0.314)
    base.paste(stock.grain.resize((256 // scale, 256 // scale)), (1696 // scale, 1160 // scale))
    return base, normal.quantize(127, dither=Image.Dither.NONE)


def coords(region, u, v):
    (x, y, w, h), (l, b, r, t) = region
    return np.array([x + w * (u - l) / (r - l), y + h * (v - b) / (t - b)]) * 256 / SIZE


def walls(m, s):
    """Close up to the swept roof, including both gables above the plaster box."""
    roof, _ = eaves(s)
    s.keep(m, 0, 12, omit=(Y, -Y))
    for sign, src in ((-1, 24), (1, 829)):
        x = s.p[src, 0, 0]
        z = -1.231423 + 2.175 * sign
        # The plaster meets the underside without coming through a tile.
        for a, b in pairwise([-3.406423, -2.953, -2.38, -1.808, RIDGE, -0.664, -0.092, 0.4796, 0.943577]):
            high = [V(x, float(roof((x, t))) - 0.043, t) for t in (a, b)]
            q = [V(x, 3.86, a), V(x, 3.86, b), *high[::-1]]
            uv = [[(r[2] + 3.55) * 162, (r[1] - 3.81) * 294] for r in q]
            m.face(q, s.rgb[src, 1], sign * X, uv=uv)
        for a, b in pairwise([-2.779181, -1.95, -1.35, -0.469, 0.341, 1.33, 2.019, 2.820819]):
            high = [V(t, float(roof((t, z))) - 0.039, z) for t in (a, b)]
            m.face([V(a, 3.86, z), V(b, 3.86, z), *high[::-1]], s.rgb[src, 1], sign * Z)


def timbers(m, s):
    # The studs, rails and braces were all flush. Recess the braces, bring
    # the rails forward and keep the original peg heads just proud of them.
    walls(m, s)
    for sign, base in ((-1, 589), (1, 1382)):
        for level in range(3):
            j = base + 24 * level
            s.keep(m, j, j + 12, Z * sign * 0.012, omit=(-Z * sign,))
            s.keep(m, j + 12, j + 24, X * sign * 0.011 + Y * 0.012 - Z * 0.032, omit=(-X * sign,))
        s.keep(m, base + 72, base + 144, omit=(-Z * sign, Y, -Y))
        s.keep(m, base + 144, base + 180, omit=(-X * sign, Y, -Y))
        for j in range(base + 180, base + 192):
            q = s.p[j].copy() + X * sign * 0.006
            q[q[:, 1] > 5.9, 1] = 6.182 if sign > 0 else 6.233
            m.face(q, s.rgb[j], uv=s.uv[j] * 256)
        for j in [base + 192, base + 216]:
            s.keep(m, j, j + 12, -X * sign * 0.009, omit=(-X * sign,))
            s.keep(m, j + 12, j + 24, -X * sign * (0.026 if j == base + 192 else 0.039), omit=(-X * sign,))
    for peg in range(1622, 1882, 52):
        s.keep(m, peg, peg + 40, Z * 0.008, omit=(-Z,))
        # Seat the projecting braces below the curved eave.
        for j in range(peg + 40, peg + 52):
            q = s.p[j].copy()
            q[:, 1] -= 0.34 * (q[:, 2] - 0.998)
            m.face(q, s.rgb[j], uv=s.uv[j] * 256)
    s.keep(m, 1882, 1918, -Z * 0.027, omit=(-Z,))
    # Both boarded shutters and the ironwork are original geometry.
    s.keep(m, 3066, 3282, omit=(-X,))


def entrance(m, s):
    # Unite the fifteen blocks of the arch on shared mitres. The individual
    # timber colours and the two reveals still run all the way round.
    s.keep(m, 1918, 2038, omit=(-Z, -Y))
    s.keep(m, 2038, 2062, omit=(-Z,))
    for i in range(15):
        a, b = (pi * j / 15 for j in (i, i + 1))

        def edge(angle, r):
            return V(LOFT + r * cos(angle), 2.335 + r * sin(angle), 1.198576738)

        u, v = edge(a, 0.578), edge(b, 0.578)
        p, q = edge(a, 0.755), edge(b, 0.755)
        d = Z * 0.226
        c = s.rgb[2062 + 12 * i, 0]
        m.face([u, p, q, v], c, Z)
        m.face([u - 0.091 * Z, v - 0.091 * Z, V(LOFT, 2.325, 1.107576738)], "1c5e58", Z)
        m.face([u, v, v - d, u - d], tint(c, 0.807), u - p)
        m.face([p, q, q - d, p - d], c, p - u)
    s.keep(m, 2242, 2358)
    # The front and dormer windows have matching cut glass, frames and boxes.
    for start in [2358, 20046]:
        s.keep(m, start, start + 24, omit=(-Z,))
        s.keep(m, start + 24, start + 36, omit=(-Z, Y, -Y))
        s.keep(m, start + 36, start + 48, omit=(-Z,))
        s.keep(m, start + 48, start + 72, omit=(-Z, Y, -Y))
        s.keep(m, start + 72, start + 84, Z * 0.009, omit=(-Z,))
        s.keep(m, start + 84, start + 108)
    for j in range(24411, 24443, 4):
        # Put the pale reflection into the pane itself.
        lo = s.p[j : j + 2].min((0, 1))
        hi = s.p[j : j + 2].max((0, 1))
        a, b = s.p[j + 2 : j + 4, :, 1].min(), s.p[j + 2 : j + 4, :, 1].max()
        for u, v, k in ((lo[1], a, j), (a, b, j + 2), (b, hi[1], j)):
            m.plane(V((lo[0] + hi[0]) / 2, (u + v) / 2, lo[2]), hi[0] - lo[0], v - u, s.rgb[k, 0])


def loft(m, s):
    s.keep(m, 15946, 15962)
    s.keep(m, 15962, 15974, omit=(-Z,))
    # The tie used to poke through the tiles at both ends.
    for j in range(15974, 15986):
        q = s.p[j].copy()
        q[:, 0] = LOFT + (q[:, 0] - LOFT) * 0.896
        q[:, 1] -= 0.067
        m.face(q, s.rgb[j], uv=s.uv[j] * 256)
    s.keep(m, 15986, 15998, -Z * 0.014, omit=(-Z,))
    for j in (15998, 17976):
        s.keep(m, j, j + 12, omit=(-Z,))
        s.keep(m, j + 12, j + 24, -Z * 0.01, omit=(-Z,))
        s.keep(m, j + 24, j + 36, Z * (0.018 if j == 15998 else 0.031) - Y * 0.051, omit=(-Z,))


def growth(m, s, far):
    """Use the original buds as four-sided sprigs, keeping the coloured tips."""
    main, small = eaves(s)

    def bud(j, out, root=None):
        verts = s.p[j : j + 10].reshape(-1, 3)
        lo = verts.min(0)
        hi = verts.max(0)
        p = (lo + hi) / 2
        size = (hi - lo) / 2
        if root is None and 14430 <= j < 15946:
            size *= V(1.16, 0.92, 1.17)
        # The base follows the wall or roof. Keep some depth to the spray
        # so it still has thickness when viewed edge on.
        d = unit(out)
        u = unit(np.cross(X, d))
        a = (j % 19) * 0.69
        ring = [p + size * (cos(a + t) * X + sin(a + t) * u - 0.279 * d) * 1.109 for t in np.arange(4) * pi / 2]
        anchor = p.copy()
        if root is not None:
            # Form a low tuft whose base intersects the slope all around.
            p[1] = root + 0.076
            across = unit(np.cross(d, Y))
            rise = unit(np.cross(across, d))
            for i in range(4):
                angle = a + pi / 2 * i
                ring[i] = p + size[0] * (cos(angle) * across + sin(angle) * rise) * 1.22 - d * 0.016
            apex = p + d * max(0.048, size[1] * 1.12)
            for i, (v, w) in enumerate(pairwise(ring + [ring[0]])):
                m.face([apex, v, w], s.rgb[j + i, 0], d, uv=s.uv[j + i] * 256)
            return
        elif j >= 21839:
            anchor[2] = 0.932
            anchor[0] = np.clip(p[0], -2.75, 2.8)
        elif j >= 20154:
            anchor[1] = 3.946
            anchor[2] = 1.883
        elif j >= 14430:
            anchor[1] = float(main((p[0], RIDGE))) + 0.109
            p[1] = max(p[1], anchor[1] + 0.145)
            anchor[2] = RIDGE
        else:
            anchor[1] = 1.963
            anchor[2] = 1.225
            anchor[0] = min(anchor[0], 0.414)
        ring[np.argmin([np.linalg.norm(q - anchor) for q in ring])] = anchor
        for i, (v, w) in enumerate(pairwise(ring + [ring[0]])):
            m.face([p + size * d, v, w], s.rgb[j + 2 * i, 0], d, uv=s.uv[j + 2 * i] * 256)

    for a, b in [(2466, 3066), (20154, 20754), (21839, 23839)]:
        for i in range(a, b, 10):
            flower = s.rgb[i, 0, 0] > 175
            if (i - a) % (40 if far else 20) and not flower:
                continue
            bud(i, Z + 0.71 * Y if a == 21839 else Y + 0.56 * Z)
    # The clay caps include eight tufts on three of every four pieces.
    j = 14430
    for i in range(17):
        j += 28
        if i % 4 != 1:
            offsets = [0, 40] if far else [0, 20, 40, 60]
            if not far and i and i % 2 == 0:
                offsets.append(50)
            for k in offsets:
                if k == 0 and i == 0 and not far:
                    s.keep(m, 14488, 14498)  # westernmost sprig
                else:
                    bud(j + k, Y)
            j += 80
    # Keep three tufts at each exposed patch on the pitches, one at a distance.
    for lofted in (True, False):
        _, groups = tileset(s, lofted)
        for group in groups:
            x, y, z = s.p[group].mean((0, 1))
            high = float(main((x, z))) if z < 1.72 else -10
            low = float(small((z, x))) if abs(x - LOFT) < 1.41 and z > RIDGE + 0.25 else -10
            if max(high, low) > y - 0.012 or abs(x - 1.942) < 0.35 and abs(z + 1.076) < 0.412:
                continue
            for j in group[: 1 if far else 3]:
                if j == 8566 and not far:
                    s.keep(m, j, j + 10)
                    continue
                a, _, b = s.p[j : j + 10].mean((0, 1))
                if lofted:
                    bud(j, unit(Y + np.sign(a - LOFT) * X), float(small((b, a))))
                else:
                    bud(j, unit(Y + np.sign(b - RIDGE) * Z), float(main((a, b))))


def gear(m, s):
    # Original sacks, cast brackets, bracing and axle supports.
    for j in range(23839, 24151, 104):
        # Keep the tied sacks. The caps inside the knot and waist are hidden.
        for i in range(104):
            if i in range(5, 26, 4) or i in range(32, 53, 4) or i in range(84, 101, 4):
                continue
            s.keep(m, j + i, j + i + 1)
    m.box((-2.848, 0.485, 1.338), (1.144, 0.128, 0.84), "796755")
    s.keep(m, 24327, 24411)
    p = s.axis
    m.cylinder(p - 2.73 * Z, p - 0.523 * Z, 0.19, "38211f", 8, caps=False)
    for z in (1.37, 1.89, 2.64):
        m.cylinder((p[0], p[1], z - 0.057), (p[0], p[1], z + 0.057), 0.225, "38322c", 8)
    s.keep(m, 21774, 21824)
    for j in range(21824, 21836):
        q = s.p[j].copy()
        # Let the brass arrowhead and tail emerge cleanly beyond the bar.
        q[:, 2] = RIDGE + (q[:, 2] - RIDGE) * 0.64
        m.face(q, s.rgb[j], uv=s.uv[j] * 256)
    s.keep(m, 21836, 21839)


def rotor(m, s, far):
    # One of each pair of rim ends shared the same plane. Join segments
    # across that seam and let the iron form the edge of the rim itself.
    p = s.axis
    m.joint(len(m.faces), "Waterwheel", p, s.keys)
    j = 6427
    for i in range(16):
        s.keep(m, j, j + 12, p)
        j += 12
        for sign in BOTH:
            if i % 2 == 0:
                # Ends of the spokes and stays are buried in wood at both ends.
                for first in (j, j + 12):
                    for k in (0, 6, 10):
                        s.keep(m, first + k, first + (4 if k == 0 else k + 2), p)
                j += 24
            a, b = i * pi / 8, (i + 1) * pi / 8
            u, v = V(cos(a), sin(a), 0), V(cos(b), sin(b), 0)
            inner, outer = (1.123, 1.317) if far else (1.111, 1.342)
            for r, n in [(inner, -1), (outer, 1)]:
                m.face(
                    [p + x * r + Z * sign * z for x, z in ((u, 0.376), (v, 0.376), (v, 0.516), (u, 0.516))],
                    "412422" if n > 0 else "bd793f",
                    n * (u + v),
                )
            wood = s.rgb[j, 0]
            for z, n, bands in [
                (0.376, -sign, [(inner, outer, wood)]),
                (
                    0.516,
                    sign,
                    [(inner, outer, wood)]
                    if far
                    else [(inner, 1.145, "cc8a43"), (1.145, 1.274, wood), (1.274, outer, "472323")],
                ),
            ]:
                for lo, hi, c in bands:
                    m.face([p + Z * sign * z + x * r for x, r in ((u, lo), (v, lo), (v, hi), (u, hi))], c, Z * n)
            j += 14
    assert j == 7451
    s.keep(m, j, 7479, p)
    s.keep(m, 7479, 7535, p, omit=(-Z,))


def eaves(s):
    def lattice(first, second, n, along, across):
        # Each original strip consists of five quads then one fascia timber.
        ix = [j + 22 * i + k for j in (first, second) for i in range(n) for k in range(10)]
        return s.grid(ix, along, across)

    return lattice(3282, 8726, 20, 0, 2), lattice(16034, 18012, 9, 2, 0)


def patch(m, quad, color, normal, uv=None):
    for j in (1, 2):
        ix = (0, j, j + 1)
        m.face([quad[i] for i in ix], color, normal, uv=[uv[i] for i in ix] if uv is not None else None)


def cover(m, s, far):
    """Rebuild the two roof surfaces on their surveyed heights.
    Run a continuous raised lip below each shingle course in the near mesh.
    """
    main, loft = eaves(s)

    def grain(length, height):
        return np.array(uvbox(1706, 1184, min(length * 200, 230), min(height * 411, 220))) * 256 / SIZE

    def pitch(lofted):
        center, run = (LOFT, 1.41) if lofted else (RIDGE, 2.86)
        face, along = (X, Z) if lofted else (Z, X)
        grid = loft if lofted else main
        if lofted:
            positions = [RIDGE + 0.25, -0.3264, 0.6636, 1.3236, 1.983576738]
            count = 4 if far else 7
        else:
            positions = [LEFT, -2.69, -1.95, -1.35, -0.469, 0.341, 1.33, 2.019, 2.68, RIGHT]
            count = 6 if far else 12

        def point(u, v):
            # Tuck the dormer into the valley. No return can run through the
            # outside of the west gable, even from a view under the eaves.
            if lofted and u < 0.66:
                h = abs(v - center) / run
                u += h**1.32 * 1.396 * (0.664 - u) / 1.65
            return u * along + float(grid((u, v))) * Y + v * face

        for sign in BOTH:
            lines = np.linspace(center, center + sign * run, count + 1)
            if not far:
                lines[1:-1] += sign * 0.011
            span = face * sign
            region, basis = slope(lofted, sign)

            def tiles(quad, n, region=region, basis=basis):
                uv = [coords(region, *((p @ basis)[:2])) for p in quad]
                for ix in ((0, 1, 2), (0, 2, 3)):
                    m.face([quad[i] for i in ix], "ffffff", n, uv=[uv[i] for i in ix], norm=basis[:, 2])

            for i, (a, b) in enumerate(pairwise(lines)):
                for j, (l, r) in enumerate(pairwise(positions)):
                    if not lofted and sign > 0 and j in (1, 2, 3) and a >= 0.17:
                        continue
                    u, v = point(l, a), point(r, a)
                    x, y = point(l, b), point(r, b)
                    # The top edges meet exactly under the roll and at the toe.
                    top = [q + Y * (0.079 if far else 0.05) for q in (u, v)]
                    foot = [q + Y * (0.079 if far else 0.106) for q in (x, y)]
                    quad = top + foot[::-1]
                    tiles(quad, Y)
                    last = i == count - 1
                    if not far and not last:
                        tiles([*foot, y + Y * 0.05, x + Y * 0.05], span)
                    if last and lofted:
                        m.face([*foot, y - Y * 0.105, x - Y * 0.105], "612f21", span)
                    if last and not lofted:
                        front = span * 0.105
                        for a1, b1, normal in (
                            (0.079 if far else 0.106, 0.079 if far else 0.106, Y),
                            (-0.105, -0.105, -Y),
                        ):
                            m.face(
                                [x + Y * a1, y + Y * b1, y + Y * b1 + front, x + Y * a1 + front], "663822", normal
                            )
                        m.face(
                            [foot[0] + front, foot[1] + front, y - 0.105 * Y + front, x - 0.105 * Y + front],
                            "6c3823",
                            span,
                            uv=grain(r - l, 0.186),
                        )
                    if last:
                        # Timber soffit inside the overhang.
                        q = point(l, b - sign * 0.821)
                        p = point(r, b - sign * 0.821)
                        patch(m, [x - 0.105 * Y, y - 0.105 * Y, p - 0.118 * Y, q - 0.118 * Y], "552a1d", -Y)
            for k in BOTH:
                if lofted and k < 0:
                    continue
                u = positions[0 if k < 0 else -1]
                dir = along * k
                boards = [point(u, v) for v in np.linspace(center, center + sign * run, 5 if lofted else 7)]
                boards[-1] += span * 0.018
                for j, (a, b) in enumerate(pairwise(boards)):
                    q, r = a + 0.111 * Y, b + 0.111 * Y
                    h = 0.09 * dir
                    c = ("653525", "703b26", "592f22")[j % 3]
                    m.face([q - h, q + h, r + h, r - h], c, Y, uv=grain(0.18, 0.49))
                    m.face([q + h, r + h, r + h - 0.217 * Y, q + h - 0.217 * Y], c, dir, uv=grain(0.71, 0.217))
                    under = u - 0.71 * k
                    patch(
                        m,
                        [
                            q + h - 0.217 * Y,
                            r + h - 0.217 * Y,
                            point(under, b @ face) - 0.145 * Y,
                            point(under, a @ face) - 0.145 * Y,
                        ],
                        "603023",
                        -Y,
                    )
                p = boards[-1]
                m.face(
                    [p + h + 0.111 * Y, p - h + 0.111 * Y, p - h - 0.106 * Y, p + h - 0.106 * Y], "693726", span
                )

        # Fold the ridge over the top course. Keep a separate paint colour for
        # every cap with a common edge so there is no doubled surface.
        def ridge(u):
            return point(u, center)

        length = 8 if lofted else 17
        rad = 0.133 if lofted else 0.162
        xs = np.linspace(positions[0] - 0.012, positions[-1] + 0.012, length + 1)
        angles = np.linspace(0, pi, 4 if far else 5)
        profile = [(face * cos(a) + Y * sin(a)) * rad + Y * 0.098 for a in angles] + [
            -face * rad * 0.57 - Y * 0.058,
            face * rad * 0.57 - Y * 0.058,
        ]
        for i, (x, y) in enumerate(pairwise(xs)):
            # The small caps run in reverse. On the long roof, skip the
            # groups of eight moss buds between successive rolls.
            first = 19854 + (7 - i) * 24 if lofted else 14430 + 28 * i + 80 * (i - (i + 2) // 4)
            c = s.rgb[first : first + 4].mean((0, 1))
            for u, v in pairwise(profile + [profile[0]]):
                m.face(
                    [ridge(x) + u, ridge(x) + v, ridge(y) + v, ridge(y) + u],
                    c,
                    u + v,
                    uv=np.roll(grain(y - x, 0.135), 1, axis=0),
                )
        for x, d in ((xs[0], -along), (xs[-1], along)):
            m.face([ridge(x) + v for v in profile], "a94b27", d)

    pitch(False)
    pitch(True)


def masonry(m, s):
    # Copy the full two courses of stone to the four foundation faces.
    a, b = V(-2.948, 0.430, -3.566), V(2.992, 1.051, 1.078)
    uv = [coords(STONE, x, y) for x, y in [(-2.93, 0.502), (2.965, 0.502), (2.965, 1.052), (-2.93, 1.052)]]
    m.box((a + b) / 2, b - a, "51473e", uvs={k: uv for k in "XxZz"}, tones={k: "ffffff" for k in "XxZz"})
    # Each band keeps the small lean and overhang of the actual shaft.
    for j in range(4, 12):
        row = s.p[20754 + 84 * j : 20754 + 84 * (j + 1)]
        a = row.min((0, 1))
        b = row.max((0, 1))
        x = (a[0] + b[0]) / 2
        uvs = [
            coords(STACK, x + dx, y)
            for dx, y in [
                (-0.299, a[1] + 0.002),
                (0.299, a[1] + 0.002),
                (0.299, b[1] - 0.002),
                (-0.299, b[1] - 0.002),
            ]
        ]
        m.box((a + b) / 2, b - a, "963e25", uvs={k: uvs for k in "XxZz"}, tones={k: "ffffff" for k in "XxZz"})
    m.box((1.98082, 7.53, -1.07642), (0.57, 0.035, 0.57), "281d1b")


def build(key, state):
    far = state == "distant"
    s = source("model")
    m = Mill(s, sheet(far))
    timbers(m, s)
    entrance(m, s)
    loft(m, s)
    growth(m, s, far)
    gear(m, s)
    m.joints.append((len(m.faces), "Shingles and brickwork", O, []))
    cover(m, s, far)
    masonry(m, s)
    rotor(m, source("states/distant"), far)
    return m

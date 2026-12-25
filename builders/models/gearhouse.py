"""The open mill frame and the same workshop with walls and a roof.

Measurements and triangle indices refer to the first published stone-loft-frame.
The two layouts keep their common datum with the bank and the mill race.
"""

import itertools
from functools import lru_cache
from math import cos, sin, tau

import millstock
import milltiles
import numpy as np
from finish import Pixels
from mesh import Mesh, O, V, X, Y, Z, tint, unit, uvbox
from projectors import tosRGB
from revolving import join, split
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

MODELS = ("stone-loft-frame",)
BOTH = (-1, 1)


def states(key):
    return ("cutaway", "exterior")


# The near side of each shoulder, its bore, radius, and the exposed end
# positions of the two bronze flanges, all on the original wheel and jack axes.
JOURNALS = {
    0: (0.930, 1.470, 20, 0.165, 0.270, -0.154, 0.224, 0.164, 0.220, -0.174, 0.244),
    1424: (0.930, 1.470, 16, 0.157, 0.254, 0.647, 1.053, 0.165, 0.229, 0.625, 1.075),
    13592: (-0.51206, 2.59666, 16, 0.139, 0.205, -2.663, -2.405, 0.137, 0.173, -2.691, -2.377),
}

# Seat the members of a joint at different depths. Offsets refer to the
# two ends along each world axis, applied to the original millimetre cuts.
CUTS = {
    # Floor nosings and the wheel-side toe board
    3252: (O, 0.008 * X),
    3964: (O, 0.008 * X),
    7124: (O, 0.009 * X),
    7168: (O, -0.008 * Z),
    7468: (0.023 * Z, 0.023 * Z),
    7768: (-0.006 * X, 0.006 * X),
    7984: (-0.006 * X, 0.006 * X),
    # Wall, casement, loading door and diagonal
    4936: (0.013 * Z, O),
    5464: (0.009 * X, -0.009 * X),
    9476: (-0.009 * X, 0.009 * X),
    10060: (-0.012 * Z, 0.012 * Z),
    11028: (O, -0.009 * Z),
    # Roof ties and rear truss
    11680: (O, -0.008 * Y),
    11724: (O, -0.008 * Y),
    12376: (-0.014 * Z, 0.014 * Z),
    12852: (O, 0.023 * Z),
    13068: (0.019 * Z, -0.019 * Z),
    13196: (0.019 * Z, -0.019 * Z),
    13240: (-0.016 * Z, 0.016 * Z),
    # Hanger above the jackshaft
    13548: (-0.010 * Z, 0.010 * Z),
}


class Frame:
    """Recover individual boards, pins and fittings in their authored order."""

    def __init__(self):
        doc, raw = millstock.original(MODELS[0])
        wood, glass = [millstock.faces(doc, raw, p) for p in doc["meshes"]]
        self.paint, self.normal, self.orm = (millstock.picture(doc, raw, i) for i in range(3))
        self.materials = doc["materials"]
        self.p, self.n, self.uv = (wood[k].astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
        self.uv *= 256
        self.colours = tosRGB(wood["COLOR_0"][:, :, :3])
        self.glass = tosRGB(glass["COLOR_0"][:, :, :3])
        self.panes = glass["POSITION"].astype(float)
        pts, indices = np.unique(self.p.reshape(-1, 3), axis=0, return_inverse=True)
        edges = indices.reshape(-1, 3)
        graph = coo_matrix(
            (np.ones(edges.size), (edges.ravel(), np.roll(edges, 1, axis=1).ravel())), shape=(len(pts), len(pts))
        )
        _, island = connected_components(graph, directed=False)
        starts = np.r_[0, np.flatnonzero(np.diff(island[edges[:, 0]])) + 1, len(self.p)]
        self.pieces = list(zip(starts[:-1].tolist(), np.diff(starts).tolist()))

    def keep(self, m, start, count, shift=O):
        for i in range(start, start + count):
            m.face(self.p[i] + shift, self.colours[i], uv=self.uv[i], norm=self.n[i])

    def bearing(self, m, start):
        x, y, sides, inner, iron, a, b, throat, flange, l, r = JOURNALS[start]
        # One turned profile joins the iron and bronze along common edges.
        # The inner shoulders taper to the original bore on the inside.
        profile = [
            (l, throat),
            (l, flange),
            (a, flange),
            (a, iron),
            (b, iron),
            (b, flange),
            (r, flange),
            (r, throat),
            (b, inner),
            (a, inner),
            (l, throat),
        ]
        for j in range(sides):
            u, v = (V(cos(tau * i / sides), sin(tau * i / sides), 0) for i in (j, j + 1))
            for k, ((z, r0), (w, r1)) in enumerate(itertools.pairwise(profile)):
                side = (r0 - r1) * Z + (w - z) * (u + v) / 2
                material = start + sides * 8 * (1 if k in (0, 1, 9) else 2 if k in (5, 6, 7) else 0)
                q = [V(x, y, t) + p * rho for t, rho, p in [(z, r0, u), (z, r0, v), (w, r1, v), (w, r1, u)]]
                m.face(
                    q, self.colours[material, 0], side, uv=uvbox(j * 26, 138 if material == start else 183, 28, 21)
                )

    def timber(self, m, start):
        # The six large faces of a chamfered beam start every six triangles.
        # Extend them to the corners in the beam's own frame. Reuse their
        # individual light and grain, including the cut ends of the boards.
        q = self.p[start : start + 44].reshape(-1, 3)
        axes = self.n[start : start + 36 : 12, 0]
        low = (q @ axes.T).min(0)
        high = (q @ axes.T).max(0)
        center = (high + low) / 2
        for j in range(start, start + 36, 6):
            p = self.p[j : j + 2].reshape(-1, 3)
            ix = np.sort(np.unique(p, axis=0, return_index=True)[1])
            corners = np.where(p[ix] @ axes.T < center, low, high) @ axes
            if start in CUTS:
                l, r = CUTS[start]
                corners += np.where(corners < q.mean(0), l, r)
            if start in (11856, 11900):
                # The bevel on the original rear rafter set the high point.
                corners[:, 1] = np.minimum(corners[:, 1], q[:, 1].max())
            colours = self.colours[j : j + 2].reshape(-1, 3)[ix]
            uv = self.uv[j : j + 2].reshape(-1, 2)[ix]
            m.face(corners, colours, self.n[j, 0], uv=uv)

    def peg(self, m, j):
        # Retain the hexagonal head and let its base enter the board.
        n = self.n[j + 16, 0]
        ring = self.p[j : j + 12 : 2, 0]
        center = ring.mean(0)
        tip = center + n * ((self.p[j : j + 20] - center) @ n).max()
        if j == 7512:
            ring = ring + 0.023 * Z
            center += 0.023 * Z
            tip += 0.023 * Z
        # The nails sit on sloping weatherboards. Fit the rim just into the
        # face itself so the whole head is visible, even from the valley.
        if 9520 < j < 10016 or 10104 < j < 11028:
            end = j < 10016
            board = 9520 + (j - 9520) // 124 * 124 if end else 10104 + (j - 10104) // 84 * 84 + 30
            normal = self.n[board, 0]
            ring = ring + (((self.p[board, 0] - ring) @ normal - 0.0015) / (normal @ n))[:, None] * n
        else:
            ring = center + (ring - center) * 1.11
        for i in range(6):
            m.face([ring[i], ring[(i + 1) % 6], tip], self.colours[j + 16, 0], n, uv=self.uv[j + 16])

    def casement(self, m):
        # Join each diagonal reflection to its pane on both sides of the wall.
        for i in range(0, len(self.panes), 16):
            a, b = self.panes[i : i + 12].min((0, 1)), self.panes[i : i + 12].max((0, 1))
            c = self.glass[i, 0]
            for sign, x in [(-1, a[0]), (1, b[0])]:
                lo, hi = self.panes[i + 12 : i + 14, :, 1].min(), self.panes[i + 12 : i + 14, :, 1].max()
                lines = [(a[1], a[1]), (lo + 0.009, lo), (hi, hi - 0.019), (b[1], b[1])]
                for k, ((l, r), (u, v)) in enumerate(itertools.pairwise(lines)):
                    m.face(
                        [V(x, l, a[2]), V(x, r, b[2]), V(x, v, b[2]), V(x, u, a[2])],
                        self.glass[i + 12, 0] if k == 1 else c,
                        sign * X,
                    )


@lru_cache(maxsize=1)
def original():
    return Frame()


class Workshop(Mesh):
    """Use the published oak, limewash, iron and casement materials."""

    def __init__(self, s):
        super().__init__(paint=Pixels(s.paint))
        self.stock = s
        self.glass = []

    def glb(self, name):
        doc, b = split(super().glb(name))
        doc.pop("animations", None)
        doc["samplers"][0].update(wrapS=10497, wrapT=10497)
        doc["materials"] = list(self.stock.materials)
        doc["meshes"][1]["primitives"][0]["material"] = 1
        millstock.texture(doc, b, self.stock.normal)
        millstock.texture(doc, b, self.stock.orm)
        millstock.tangents(doc, b, doc["meshes"][0]["primitives"][0])
        if len(doc["meshes"]) == 3:
            milltiles.finish(doc, b)
        return join(doc, b)


def fit_truss(q, i):
    """Seat the rafters under the removable mill-gable at its published offset."""
    p = q.copy()
    if 11196 <= i < 11592 or i in (13372, 13416):
        p[:, 0] = -2.04 + (q[:, 0] + 2.04) * 0.92
        p[:, 1] = 5.84 + (q[:, 1] - 6.0) * 0.96
        if i < 11328:
            p[:, 2] -= 0.482
        elif i in (13372, 13416):
            p[:, 2] = np.minimum(q[:, 2], -0.717)
    elif 11592 <= i < 11856:
        p[:, 1] = np.where(q[:, 1] > 5.8, 5.892, q[:, 1])
        if i in (11592, 11636):
            p[:, 2] -= 0.302
    elif i in (11856, 11900):
        side = -1 if i == 11856 else 1
        p[:, 0] = -2.04 + side * np.maximum(0.025, side * (q[:, 0] + 2.04) * 0.835)
        p[:, 2] -= 0.018
        p[:, 1] = 5.855 + (q[:, 1] - 6.028) * 0.924
    elif 12984 <= i < 13240 and i not in (13068, 13196):
        p[:, 0] = -2.04 + (q[:, 0] + 2.04) * 0.905
        p[:, 1] = 5.802 + (q[:, 1] - 5.937) * 0.963
    elif i in (13068, 13196):
        p[:, 1] = np.where(q[:, 1] > 6, 6.218, q[:, 1])
    elif i == 13240:
        p[:, 0] = -2.04 + (q[:, 0] + 2.04) * 0.907
        p[:, 1] -= 0.186
    elif i == 13284:
        # The king post tenon locates the roll and sets the same high point.
        p[:, 1] = np.where(q[:, 1] > 7, 7.859729, q[:, 1])
    elif i == 13328:
        p[:, 1] = np.where(q[:, 1] > 7.67, 7.799, 7.463)
        p[:, 2] = np.clip(q[:, 2], -3.125, -0.741)
    return p


def structure(m, s, closed):
    for i, count in s.pieces:
        if closed:
            # Retain the two bearings and hanger, the landing and ladder, and
            # the door and casement. Enclosed bays get continuous floorboards.
            keep = i < 1808 or 3076 <= i < 3208 or 4936 <= i < 11196 or 13460 <= i < 13976
            if not keep or 5908 <= i < 6104:
                continue
            if count == 20 and i >= 8692:
                continue
            if 5684 <= i < 5908:
                v = s.p[i : i + count]
                stock(m, v.min((0, 1)), v.max((0, 1)), s.colours[i + 12, 0], skip="XyY")
                continue
        first = len(m.faces)
        if i in JOURNALS:
            s.bearing(m, i)
        elif count in (128, 160):
            continue  # flanges are part of the turned profile
        elif count == 44:
            s.timber(m, i)
        elif count == 20:
            s.peg(m, i)
        elif count != 2:
            s.keep(m, i, count)
        if 11196 <= i < 11944 or 12984 <= i < 13460:
            parts = m.faces[first:]
            del m.faces[first:]
            for p, c, uv, norm, n, shade in parts:
                m.face(fit_truss(p, i), c, n, uv=uv)


def build(key, state):
    s = original()
    closed = state == "exterior"
    m = Workshop(s)
    structure(m, s, closed)
    if closed:
        m.ao = 0.127
        workshop(m)
        elevations(m)
        flowers(m)
        hardware(m)
        milltiles.edging(m)
        milltiles.sprouts(m)
    m.joint(len(m.faces), "West casement", O, [])
    s.casement(m)
    for args in m.glass:
        m.face(*args)
    if closed:
        m.joint(len(m.faces), "Swept roof", O, [])
        milltiles.cover(m)
    return m


OAK = "754a33"
DARK = "603c2c"
BOARD = "986646"
LIME = "edcd98"
Z_FRONT = 0.052
Z_REAR = -3.374
WEST = -3.19
EAST = 2.394


def stock(m, lo, hi, paint=OAK, skip=""):
    a, b = np.array(lo), np.array(hi)
    assert np.all(b > a), (a, b)
    size = b - a
    uvs = {}
    for pair, u, v in [("Xx", 2, 1), ("Zz", 0, 1), ("Yy", 0, 2)]:
        length, depth = size[u], size[v]
        grain = uvbox(244 * a.sum(), 4, length * 245, min(115, depth * 245))
        if depth > length:
            grain = np.roll(uvbox(244 * a.sum(), 4, depth * 245, min(115, length * 245)), 1, axis=0)
        for side in pair:
            uvs[side] = grain
    m.box((a + b) / 2, size, paint, skip=skip, uvs=uvs)


def workshop(m):
    # Bottom boards. The step, apron and bearing shoe follow the same loading datum.
    stock(m, (-3.668, -0.095, -3.518), (2.715, 0.046, 0.818), "906b47")
    # Leave the actual spindle passage through the loft deck.
    left, right = -0.65106, -0.37306
    for x0, x1, z0, z1 in [
        (-3.569, left, -3.458, 0.377),
        (right, 1.32, -3.458, 0.377),
        (left, right, -3.458, -1.599),
        (left, right, -1.321, 0.377),
    ]:
        stock(m, (x0, 3.509, z0), (x1, 3.65, z1), "8e693e")
    # Close the west wall around the original door and casement.
    # The joins between door planks look into a darkened room.
    m.plane(V(-3.17, 1.192, -1.569), 1.27, 2.288, "291e1b", -X)
    for a, b in [(-3.37, -2.21), (-0.927, 0.04)]:
        stock(m, (-3.243, 0.04, a), (-3.14, 0.397, b), "886045")
    stock(m, (-3.213, 0.197, -3.396), (-3.139, 3.47, -3.047), LIME)
    stock(m, (-3.226, 3.214, -3.33), (-3.132, 3.528, 0.034), LIME)
    stock(m, (-3.184, 3.59, -3.381), (-3.096, 5.62, -2.918), LIME)
    for z in (Z_REAR, Z_FRONT):
        stock(m, (-3.307, 0.043, z - 0.103), (-3.083, 3.503, z + 0.103), DARK)
        stock(m, (-3.208, 3.619, z - 0.093), (-3.058, 6.154, z + 0.093), DARK)
        stock(m, (EAST - 0.102, 0.036, z - 0.126), (EAST + 0.117, 3.781, z + 0.108), DARK)
    # Continuous wall plates under the two slopes.
    for side, x in [(-1, -3.14), (1, EAST)]:
        for a, b in [(Z_REAR, -1.48), (-1.48, Z_FRONT)]:
            q, r = (milltiles.height(x, z) - 0.102 for z in (a, b))
            y = 5.402 if side < 0 else 0.044
            m.face([V(x, y, a), V(x, y, b), V(x, r, b), V(x, q, a)], LIME, side * X)
            stock(m, (x - 0.097, min(q, r) - 0.139, a), (x + 0.099, min(q, r) + 0.019, b), OAK)
    for sign, z in ((-1, Z_REAR), (1, Z_FRONT)):
        # The outboard post is built around a real opening for the shaft.
        for x0, x1, y0, y1 in (
            [(-3.19, 2.394, 0.041, 3.547)]
            if sign < 0
            else [
                (-3.19, 0.753, 0.041, 3.547),
                (1.107, EAST, 0.041, 3.547),
                (0.753, 1.107, 0.041, 1.293),
                (0.753, 1.107, 1.647, 3.547),
            ]
        ):
            stock(m, (x0, y0, z - 0.044), (x1, y1, z + 0.044), LIME)
        for a, b in [(-3.176, milltiles.RIDGE), (milltiles.RIDGE, EAST)]:
            m.face(
                [
                    V(a, 3.49, z),
                    V(b, 3.49, z),
                    V(b, milltiles.height(b, z) - 0.10, z),
                    V(a, milltiles.height(a, z) - 0.10, z),
                ],
                LIME,
                sign * Z,
            )
        for y in (0.197, 3.479):
            stock(m, (WEST, y - 0.094, z - 0.112), (EAST, y + 0.094, z + (0.112 if sign > 0 else 0.055)), OAK)
        for x in [-2.072, 0.93]:
            for y, h in [(0.117, 1.259), (1.661, 3.424)] if sign > 0 and x > 0.5 else [(0.117, 3.43)]:
                stock(m, (x - 0.129, y, z - 0.099), (x + 0.129, h, z + (0.099 if sign > 0 else 0.052)), OAK)
    # Close the outside edge of the weatherboards into an oak upright.
    for z in (-3.026, -0.056):
        stock(m, (-3.278, 3.65, z - 0.087), (-3.175, 5.614, z + 0.087), DARK)


class Wall:
    """Work in the plane of any elevation, measuring depth outward."""

    def __init__(self, m, n, d):
        self.m = m
        self.n = n
        self.u = Z if n[0] else X
        self.o = abs(n) * d

    def at(self, x, y, d):
        # The doors on the rear return sit inside the deck edge.
        if self.n[2] < 0:
            d = d * 0.66 + 0.012
        return self.o + x * self.u + y * Y + d * self.n

    def rail(self, x, y, w, h, d, c=OAK, back=-0.023, ends=True):
        self.brace((x - w / 2, y), (x + w / 2, y), h, d, c, back, ends)

    def brace(self, a, b, h, d, c=OAK, back=-0.023, ends=True):
        n = self.n
        p = self.at(*a, d)
        q = self.at(*b, d)
        v = unit(np.cross(n, q - p)) * h / 2
        r = p - self.at(*a, back)
        points = [p - v, q - v, q + v, p + v]
        uv = uvbox((a[0] + b[1]) * 167, 13, np.linalg.norm(q - p) * 232, min(98, h * 232))
        self.m.face(points, c, n, uv)
        for i in [0, 1, 2, 3] if ends else [0, 2]:
            a, b = points[i], points[(i + 1) % 4]
            self.m.face(
                [a, b, b - r, a - r], tint(c, 0.91), a + b - p - q, uvbox(22, 14, np.linalg.norm(b - a) * 247, 22)
            )

    def upright(self, x, lo, hi, w, d, c=OAK):
        self.brace((x, lo), (x, hi), w, d, c)

    def pane(self, x, y, w, h, d, c):
        return (
            [self.at(x + u * w / 2, y + v * h / 2, d) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]],
            c,
            self.n,
        )

    def window(self, x, y, w, h, columns=2, sill=BOARD):
        # A single glazed opening, with proud mullions and an extended sill.
        self.m.glass.append(self.pane(x, y, w, h, 0.066, "edac57"))
        self.rail(x, y - h / 2, w + 0.315, 0.115, 0.18 if self.n[2] < 0 else 0.221, sill)
        self.rail(x, y + h / 2, w + 0.19, 0.126, 0.158, DARK)
        for sign in BOTH:
            self.upright(x + sign * w / 2, y - h / 2, y + h / 2, 0.101, 0.141, DARK)
        for i in range(1, columns):
            cx = x + w * (i / columns - 0.5)
            self.brace((cx, y - h / 2 + 0.019), (cx, y + h / 2 - 0.021), 0.05, 0.094, DARK, 0.058, False)
        self.rail(x, y + 0.045, w - 0.064, 0.052, 0.108, DARK, 0.062, False)

    def slats(self, x, y, w, h, count=5):
        self.rail(x, y, w, h, 0.073, "293330")
        for i in range(count):
            self.rail(
                x,
                y + h * ((i + 0.5) / count - 0.5),
                w - 0.035,
                h / count - 0.019,
                0.106,
                ["25625c", "206960", "2d7469"][i % 3],
                0.068,
            )
        self.rail(x, y + h / 2 + 0.031, w + 0.12, 0.081, 0.138, DARK)
        self.rail(x, y - h / 2 - 0.032, w + 0.10, 0.087, 0.149, BOARD)


def elevations(m):
    front = Wall(m, Z, Z_FRONT)
    rear = Wall(m, -Z, Z_REAR)
    bank = Wall(m, X, EAST)
    for wall in (front, rear):
        # Against the two rakes, meet the king post under the ridge.
        wall.upright(-2.04, 6.562 if wall is front else 5.429, 7.452, 0.143, 0.112)
        wall.rail(-1.437, 5.493, 3.398, 0.177, 0.155 if wall is front else 0.136, DARK)
        wall.brace((-3.14, 6.18), (-2.04, 7.415), 0.118, 0.144)
        wall.brace((-2.04, 7.415), (2.39, 3.713), 0.123, 0.127)
        wall.upright(-0.881, 3.53, 6.47, 0.18, 0.096, DARK)
        wall.upright(0.904, 3.51, 4.972, 0.133, 0.17)
        wall.brace((1.024, 3.53), (2.18, 3.894), 0.117, 0.083)
        wall.rail(0.122, 3.365, 4.27, 0.079, 0.123, BOARD)
        wall.brace((1.09, 3.205), (2.28, 2.225), 0.132, 0.086)
        wall.brace((-3.044, 0.276), (-2.15, 1.17), 0.122, 0.081)
        wall.rail(-0.416, 2.904, 5.486, 0.132, 0.121)
    front.rail(-2.033, 5.383, 2.399, 0.168, 0.171)
    front.rail(-2.59, 4.413, 0.813, 1.782, 0.086, "567a6d")
    front.brace((-2.962, 3.659), (-2.182, 5.198), 0.095, 0.124, BOARD)
    for y in [3.79, 5.135]:
        front.rail(-2.618, y, 0.705, 0.082, 0.147, DARK)
    front.upright(-2.073, 3.528, 5.454, 0.163, 0.135)
    # A brass latch at the top of the ladder.
    front.rail(-2.26, 4.328, 0.084, 0.213, 0.132, "32333a", 0.072)
    m.cylinder((-2.26, 4.326, 0.17), (-2.26, 4.326, 0.243), 0.046, "ce9449", 6)
    front.window(-0.618, 1.889, 1.367, 1.223, 3)
    for side in BOTH:
        front.slats(-0.618 + 1.041 * side, 1.895, 0.487, 1.166, 5)
    front.window(-2.047, 6.16, 0.906, 0.85, 2)
    front.window(0.015, 4.235, 0.863, 0.778, 2)
    front.brace((-2.957, 5.53), (-2.52, 6.12), 0.108, 0.086)
    front.brace((-0.993, 5.531), (-1.585, 6.181), 0.112, 0.083)
    front.rail(0.932, 1.922, 0.66, 0.132, 0.139, DARK)
    # Paired casements above the bank and a little boarded skirt.
    for x in [-2.306, -0.996]:
        bank.window(x, 1.984, 0.854, 1.164)
    bank.upright(-1.666, 0.081, 3.656, 0.157, 0.105)
    for y in [0.239, 1.262, 2.805, 3.439]:
        bank.rail(-1.646, y, 3.36, 0.143, 0.126)
    for side in BOTH:
        bank.brace((-1.666 + side * 0.055, 0.243), (-1.666 + side * 1.58, 1.255), 0.136, 0.096)
        bank.brace((-1.666 + side * 0.893, 3.434), (-1.666 + side * 1.61, 2.817), 0.126, 0.084)
    # Rear sack doors and drying louvres.
    rear.rail(-0.56, 1.353, 1.938, 2.382, 0.077, DARK)
    for j in range(10):
        x = -1.418 + 0.191 * j
        rear.rail(x, 1.359, 0.182, 2.33, 0.102, ["226a69", "286f6b", "307571"][j % 3], 0.069)
    for j in BOTH:
        x = -0.56 + j * 0.481
        rear.upright(-0.56 + j, 0.146, 2.666, 0.149, 0.179)
        for y in [0.527, 2.17]:
            rear.rail(x, y, 0.906, 0.119, 0.153, BOARD)
        rear.brace((x + j * 0.399, 0.581), (x - j * 0.407, 2.136), 0.105, 0.141, BOARD)
    rear.rail(-0.56, 2.58, 2.242, 0.152, 0.186, DARK)
    rear.window(-2.119, 4.445, 1.076, 1.2)
    rear.slats(-0.025, 4.252, 0.797, 0.78)
    rear.rail(-2.011, 6.031, 2.271, 0.119, 0.076)
    rear.slats(1.695, 1.716, 0.746, 0.761)


def flowers(m):
    # The flower box sits below the loading loft's small upper casement.
    stock(m, (-2.646, 5.56, 0.183), (-1.425, 5.712, 0.451), "934727")
    stock(m, (-2.674, 5.69, 0.184), (-1.413, 5.752, 0.48), "b66436")
    colours = ("65832e", "507426", "415d24", "8fa236")
    for i in range(10):
        u = -2.54 + i * 0.112
        for j in range(3 if i % 3 == 0 else 2):
            flower = j == 2
            x = u + (0.0, 0.032, -0.024)[j]
            t = V(x, 5.747, (0.318, 0.4, 0.357)[j])
            p = t + V(0.028 * cos(i * 1.6), 0.197 if flower else 0.105 + 0.042 * sin(i + j * 0.58), 0.019)
            c = ("f8f3d1" if i == 3 else "ed4138") if flower else colours[(3 * i + j) % 4]
            radius = 0.054 if flower else 0.076
            ring = [t + radius * d + (0.13 if flower else 0.018) * Y for d in (X, Z, -X, -Z)]
            for k, a in enumerate(ring):
                b = ring[(k + 1) % 4]
                m.face([a, b, p], c, a + b - 2 * t + 0.084 * Y)
                if flower:
                    m.face([a, b, t], tint(c, 0.81), a + b - 2 * t - 0.4 * Y)


def hardware(m):
    for sign in BOTH:
        x = -0.56 + 0.112 * sign
        m.cylinder((x, 1.257, -3.448), (x, 1.257, -3.505), 0.047, "c98e3b", 6)
        for y in (0.535, 2.174):
            rear = Wall(m, -Z, Z_REAR)
            rear.rail(-0.56 + sign * 0.842, y, 0.334, 0.07, 0.193, "383232", 0.145, False)

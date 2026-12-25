"""Small exterior-only meshes. A single opaque draw per house.
All cuts come from the same painted panels and the same roof section.
The most detailed view has visible returns behind the windows, real
projecting shutters, an iron rail and masonry at the base of each wall.
The far mesh retains the original front line and stack heights."""

from dataclasses import dataclass
from itertools import pairwise

import hillcolour as paint
import numpy as np
import thimblewick as t
from build import part
from finish import Pixels
from hillcolour import GATE, LOFT, PALE, PORTHOLE, SAGE, SEA
from mesh import Mesh, V, X, Y, Z, cos, pi, rect, rot, sin, tint
from streets import badge

HEIGHT = 2.928
WHITE = "ffffff"
DARK = "372b25"
TRIM = "75412e"
DEFAULT = "e5ccb0"
LENTIL = "bb9b77"
POT = "994126"


@dataclass(frozen=True)
class Cottage:
    width: float
    depth: float
    plans: tuple
    wash: str
    hip: float
    pitch: float
    flue: float
    extension: float = 0.19
    gable: bool = False
    door: int = 0

    @property
    def stories(self):
        return len(self.plans)


def mesh():
    return Mesh()


def coat(m, l):
    # Only scale a surface on the final copy. Bake a common
    # corner for plain timbers in the same texture.
    g = Mesh(paint=Pixels(paint.sheet_at(l)), rough=0.769, ao=0.124 if not l else 0)
    for p, c, uv, n, d, s in m.faces:
        a = uv.copy()
        if (a == [6.0, 6.0]).all():
            a[:] = paint.WHITE
        g.faces.append((p, c, a * (0.5**l), n, d, s))
    return g


def points(x, y, u, v):
    return np.array([(x, v), (u, v), (u, y), (x, y)], float)


def panel(i, w, l, shade, door=0):
    m = mesh()
    corner = np.asarray(paint.sheet(i))
    ry = HEIGHT / paint.H
    sx = w / paint.W

    def loc(p, z=0.0):
        u, v = p
        return V((u - 80.0) * sx, HEIGHT - v * ry, z)

    inset = bool(door) and i == GATE

    def uv(a):
        if i == PALE or (i == PORTHOLE and not l):
            return np.array(paint.sheet(PORTHOLE)) + [0.0, 100.0] + a * [1.0, 64.0 / 164.0]
        if inset:
            return paint.sheet(PALE) + np.array([(door - 1) * 85.0, 0.0]) + (a - [32.0, 0.0]) * [75.0 / 96.0, 1.0]
        return corner + a

    def tile(a, scale=1.0, z=0.0):
        a = np.array(a, float)
        m.face([loc(q, z) for q in a], tint(shade, scale), Z, uv(a))

    def tunnel(inner, depth):
        inner = np.asarray(inner)
        for j, b in enumerate(inner):
            a = inner[j - 1]
            toward = loc(inner.mean(0)) - loc((a + b) * 0.5)
            # Shadows are painted into the front band. Retain the
            # stone colour for the solid reveal, darkest by the glass.
            m.face(
                [loc(b), loc(a), loc(a, -depth), loc(b, -depth)], ["b08a68", "b08a68", "64422c", "64422c"], toward
            )

    def trim(x, y, u, v, z, c=LENTIL):
        p = loc(((x + u) * 0.5, (y + v) * 0.5), z * 0.5)
        uv0 = uv(points(x, y, u, v))
        m.box(
            p,
            V((u - x) * sx, (v - y) * ry, z),
            c,
            skip="z",
            tones={"Z": shade, "y": tint(c, 0.71), "Y": tint(c, 1.13)},
            uvs={"Z": uv0},
        )

    ring = points(0.0, 0.0, 160.0, 164.0)
    if inset:
        ring = points(32.0, 0.0, 128.0, 164.0)
        for x in (0.0, 128.0):
            strip = points(x, 0.0, x + 32.0, 164.0)
            m.face([loc(q) for q in strip], shade, Z, strip + paint.sheet(GATE))
    if i == GATE and l == 0:
        arch = np.array([[80 + 26 * cos(t), 69 + 26 * sin(t)] for t in np.linspace(2 * pi, pi, 11)])
        curve = [(54.0, 160.0), (106.0, 160.0), *arch]
        # The fanlight has the same recess as the door. Surround a
        # segmented crown with short triangles and leave the sill whole.
        tile(points(ring[0, 0], 0.0, 54.0, 164.0))
        tile(points(106.0, 0.0, ring[1, 0], 164.0))
        tile(points(54, 160.0, 106.0, 164.0))
        for a, b in pairwise(arch):
            tile([b, a, (a[0], 0.0), (b[0], 0.0)])
        tunnel(curve, 0.126)
        entrance(m, w, door)
        if door == 2:
            for a, b in pairwise(arch):
                tile([b, a, (80.0, 69.0)], 1, -0.126)
        else:
            center = loc((80, 69), -0.126)
            for a, b in pairwise(arch):
                m.face([loc(a, -0.126), loc(b, -0.126), center], ["ffc559", "ffc559", "ffe187"], Z)
            for q in arch[1:-1:2]:
                axis = loc(q, -0.102) - loc((80, 69), -0.102)
                m.beam(center + Z * 0.023 + axis * 0.163, center + Z * 0.023 + axis, 0.032, 0.059, t.CUT, Z)
            t.disc(m, 0, center[1], -0.014, 0.099, t.GOLD, 10, 0.131)
            t.panel(m, 0, center[1], -0.042, 52 * sx, 0.062, 0.097, t.OAK)
        tile(points(54.0, 69.0, 106.0, 160.0), 0.91, -0.126)
    elif l == 0 and i in (SEA, LOFT, SAGE):
        a, b = {SEA: (33, 118), LOFT: (30, 157), SAGE: (40, 116)}[i]
        inner = points(51.0, a, 109.0, b)
        for j in range(4):
            tile([ring[j - 1], ring[j], inner[j], inner[j - 1]])
        tunnel(inner, 0.089)
        tile(inner, 0.956, -0.089)
    else:
        tile(ring)
    if l == 2 and i == GATE:
        trim(41.0, 160.0, 119.0, 164.0, 0.145)
    if l != 2 and i in (GATE, SEA, SAGE, LOFT, PORTHOLE):
        if i == GATE:
            trim(41.0, 160.0, 119.0, 164.0, 0.217)
        elif i == PORTHOLE:
            if l:
                trim(57.0, 87.0, 103.0, 91.0, 0.123)
        else:
            a, b = {SEA: (33, 118), LOFT: (30, 157), SAGE: (40, 116)}[i]
            trim(40.0, b, 120.0, b + 5.0, 0.149 if i != LOFT else 0.246)
            if l == 0:
                if i in (SEA, LOFT):
                    timber = "365341" if i == SEA else "7f3e31"
                    for x in (19.0, 113.0):
                        trim(x, a + 2, x + 28, b - 1, 0.073, timber)
                trim(44.0, a - 4.0, 116.0, a, 0.066)
            if i == LOFT:
                balustrade(m, l, w, (164.0 - b) * ry)
    return m


def skirting(width, ignore):
    m = mesh()
    a = -width * 0.5

    def course(x, u):
        d = u - x
        assert d > 0.02
        h = 0.314
        v = min(117.0, d / 0.0114)
        x0, y0 = paint.PLINTH[:2]
        uv = [(x0, y0 + v), (x0, y0), (x0 + 40, y0), (x0 + 40, y0 + v)]
        m.box(
            V((x + u) * 0.5, h * 0.5, 0.022), V(d, h, 0.044), LENTIL, skip="zy", tones={"Z": WHITE}, uvs={"Z": uv}
        )

    if ignore:
        x, u = ignore
        # The door has its own footstone. Leave the stone below each
        # jamb and the raised limestone cap visible.
        course(a, x)
        course(u, -a)
    else:
        course(a, -a)
    return m


def balustrade(m, l, w, y):
    # Front and sides of a shallow Juliet rail. Rear ends of both
    # returns die into the lime just outside the shutter line.
    a = w * (31.0 / 160.0)
    b = 0.181
    c = "48332b"
    f = "6d4733"
    size = 0.042
    h = 0.87
    m.box(V(0.0, y + h, b), V(2 * a + size, size, size), f)
    for s in [-1, 1]:
        m.box(V(s * a, y + h, b * 0.5 - size * 0.25), V(size, size, b - size * 0.5), c, skip="zZ")
    for i in range(-4, 5, 2 if l else 1):
        x = i * 0.25 * a
        t = 0.024 if abs(i) < 4 else 0.037
        m.box(V(x, y + (h - size * 0.5) * 0.5, b), V(t, h - size * 0.5, t), c, skip="yY")
        if not l and i % 2 == 0:
            m.box((x, y + 0.487, 0.206), (0.106, 0.106, 0.044), "f7b945", R=rot(45, Z))
    m.box((0, y + 0.177, b), (2 * a + 0.064, 0.046, 0.057), f)


def runside(plans, l, side, a, d, shade, door):
    m = mesh()
    space = None
    for j, k in enumerate(plans):
        faces = k[side]
        w = a / len(faces)
        for index, key in enumerate(faces):
            x = -a * 0.5 + (index + 0.5) * w
            if key == GATE:
                assert not j and space is None
                space = (x - 39 * w / 160, x + 39 * w / 160)
            m.put(panel(key, w, l, shade, door), V(x, j * HEIGHT, 0.0))
    m.put(skirting(a, space))
    return mesh().put(m, V(0.0, 0.0, 0.5 * d))


def cap(m, center, size, y, d):
    # Aligned caps with four visible return strips on the underside.
    a, b = size * 0.5, d * 0.5
    x, z = center
    c = "ab7451"
    m.box(V(x, y + 0.058, z), V(size, 0.116, size), c, skip="y")
    for i in range(4):
        ring = [V(-a, 0.0, a), V(a, 0.0, a), V(b, 0.0, b), V(-b, 0.0, b)]
        m.face(np.asarray(ring) @ rot(i * 90.0).T + V(x, y, z), "714832", -Y)


def stock(m, deck, l, shift, at, level):
    # The plane through the four points of a real opening on the back
    # slope. The stack does not emerge through hidden roof triangles.
    base = np.asarray(deck)
    up = base.copy()
    up[:, 1] = level
    for i in range(4):
        a, b = i - 1, i
        normal = (base[a] + base[b]) * 0.5 - V(shift, 0.0, at)
        m.face([base[a], base[b], up[b], up[a]], ["653822", "653822", "be7959", "be7959"], normal * [1, 0, 1])
    size = np.ptp(up[:, 0])
    if l == 2:
        cap(m, (shift, at), size + 0.073, level, size)
        m.box((shift, level + 0.2425, at), (0.202, 0.253, 0.202), POT, skip="y", tones={"Y": "442211"})
        return
    cap(m, (shift, at), size + 0.095, level, size)
    if l == 0:
        m.lathe(
            V(shift, level + 0.116, at),
            [
                (0.116, 0.0, POT),
                (0.091, 0.192, "bb5b39"),
                (0.116, 0.207, "bc6b49"),
                (0.116, 0.253, "ad4a31"),
                (0.071, 0.253, "7b412a"),
                (0.071, 0.149, "432a1f"),
            ],
            8,
            TRIM,
            caps=False,
        )
        disk = [V(shift + 0.071 * cos(t), level + 0.265, at + 0.071 * sin(t)) for t in np.arange(8) * pi * 0.25]
        m.face(disk, "3b2118", Y)
    else:
        m.box(V(shift, level + 0.116 + 0.1265, at), V(0.195, 0.253, 0.195), POT, skip="y", tones={"Y": "40251d"})


def crown(m, a, b, h, hip):
    # The underside is hidden above the gable. End returns stop
    # at the fascia. Keep the thickness of the lip at all grades.
    inner = rect(2 * (a - h), 2 * (b - h))
    outer = rect(2 * a, 2 * b)
    for j in range(4):
        p, q = outer[j - 1], outer[j]
        x, z = inner[j - 1], inner[j]
        pts = [V(*[u, 0.0, v]) for u, v in (p, q, z, x)]
        if not hip:
            if j % 2 == 0:
                continue
            m.face([V(u, 0, z) for u, z in ((x[0], x[1]), (z[0], z[1]), (z[0], q[1]), (x[0], p[1]))], DARK, -Y)
            pts[0][0] = np.sign(p[0]) * (a - 0.061)
            pts[1][0] = np.sign(q[0]) * (a - 0.061)
        else:
            m.face(pts, "5b372a", -Y)
        p, q = pts[:2]
        m.face([p, q, q + 0.125 * Y, p + 0.125 * Y], ["552c20", "552c20", "875240", "875240"], p + q)


def roof(f, l):
    """Cut the rear tiling around the existing stack, one course at a time."""
    m = mesh()
    a = 0.5 * (f.depth if f.gable else f.width) + f.extension
    b = 0.5 * (f.width if f.gable else f.depth) + f.extension
    crown(m, a, b, f.extension, f.hip)
    c = a - f.hip * b if f.hip else a - 0.061
    peak = b * f.pitch + 0.125
    x = f.flue
    z = -b * 0.52
    left, right = x - 0.226, x + 0.226
    low, high = -z - 0.226, -z + 0.226
    assert -c < left < right < c

    def height(v):
        return peak - f.pitch * v

    # Both slopes fold up at the same position on the hip.
    rows = (6, 5, 3)[l]
    lip = (0.052, 0.049, 0.042)[l]
    for j in range(rows):
        foot = b * (1 - j / rows)
        head = b * (1 - (j + 1) / rows)

        def deck(v, head=head, foot=foot):
            return height(v) + lip * (v - head) / (foot - head)

        def uv(u, v, j=j, head=head, foot=foot):
            px, py, w, h = paint.ROOF
            return px + w * (0.5 + u / (2 * a)), py + (h / 6) * (
                (5 - j) + 0.04 + 0.92 * (v - head) / (foot - head)
            )

        for side in (-1, 1):
            cuts = [head, foot]
            if side < 0:
                cuts += [v for v in (low, high) if head < v < foot]
            for top, bottom in pairwise(sorted(cuts)):
                u = c + f.hip * top
                v = c + f.hip * bottom
                spans = [(-v, v, u, -u)]
                if side < 0 and low <= (top + bottom) / 2 <= high:
                    spans = [(-v, left, left, -u), (right, v, u, right)]
                for i, k, r, s in spans:
                    vals = [(i, bottom), (k, bottom), (r, top), (s, top)]
                    pts = [V(w, deck(t), side * t) for w, t in vals]
                    m.face(pts, WHITE, Y, [uv(*p) for p in vals])
                    if bottom == foot:
                        p, q = pts[:2]
                        m.face([p, q, q - Y * lip, p - Y * lip], "88321f", side * Z)
            if f.hip:

                def edge(v, t, side=side):
                    return V(side * (c + f.hip * v), deck(v), t * v)

                pts = [edge(foot, -1), edge(foot, 1), edge(head, 1)]
                if head > 0:
                    pts.append(edge(head, -1))
                m.face(pts, WHITE, Y, [uv(p[2], abs(p[2])) for p in pts])
                p, q = pts[:2]
                m.face([p, q, q - Y * lip, p - Y * lip], "8d3b22", side * X)
    if not f.hip:
        for side in (-1, 1):
            gable_end(m, side, a, b, peak, f, l)
    end = c if f.hip else a + (0.088 if not l else 0) - 0.025
    m.cylinder(V(-end, peak, 0), V(end, peak, 0), 0.091, "a43e24", 8)

    opening = [V(u, height(abs(v)), v) for u, v in [(left, -high), (right, -high), (right, -low), (left, -low)]]
    level = peak + 0.342
    stock(m, opening, l, x, z, level)
    if l < 2:
        # A folded metal collar spans the tile lips. Its inner seam ends
        # on the stack and its outside skirt stops below the lowest course.
        edge = [
            p + V(0.06 * np.sign(p[0] - x), 0.092 + 0.06 * f.pitch * np.sign(p[2] - z), 0.06 * np.sign(p[2] - z))
            for p in opening
        ]
        for j, p in enumerate(edge):
            q = edge[j - 1]
            m.face([p, q, opening[j - 1] + Y * 0.114, opening[j] + Y * 0.114], t.IRON, Y)
            m.face([p, q, q - Y * 0.118, p - Y * 0.118], t.IRON, (p + q - 2 * V(x, 0, z)) * V(1, 0, 1))
        m.box((x, level - 0.065, z), (0.493, 0.078, 0.493), t.CUT)
        if not l:
            brick = mesh()
            n = int((level - 0.13 - height(low) - 0.104) / 0.134)
            for i in range(n):
                t.course(brick, 0, level - 0.176 - i * 0.134, 0.248, 0.458, 0.134, 2 + (i % 2))
            for angle in (0, 90, 180, -90):
                m.put(brick, V(x, 0, z), R=rot(angle))
    return m


def gable_end(m, side, a, b, peak, f, l):
    # The gable sits on the wall. A sloping soffit spans to the outer
    # bargeboard, closing the eaves even from pavement height.
    span = a - f.extension
    tip = a + (0.088 if not l else 0.0)
    wall = mesh()
    wall.face([V(-b, 0, 0), V(b, 0, 0), V(0, peak - 0.125, 0)], tint(f.wash, [0.952, 0.818, 0.656]), Z)
    if l < 2:
        t.panel(wall, 0, 0.084, 0.071, 1.715 * b, 0.133, 0.093, t.CUT)
        for sign in (-1, 1):
            wall.beam(
                (0.203 * sign * b, 0.092, 0.029),
                (0.514 * sign * b, 0.462 * (peak - 0.125), 0.029),
                0.097,
                0.076,
                TRIM,
                Z,
            )
        t.porthole(wall, 0, 0.141 + 0.394 * (peak - 0.125), 0.043, 0.244, True)
    m.put(wall, side * span * X, R=rot(side * 90.0))
    for sign in (-1, 1):
        p, q = V(side * tip, 0.199, sign * b), V(side * tip, peak + 0.074, 0)
        d = 0.199 * Y
        inside = side * X * (tip - a + 0.061)
        back = side * X * (tip - span)
        m.face([p, q, q - d, p - d], TRIM, side * X)
        m.face([p, q, q - inside, p - inside], t.CUT, Y)
        m.face([p - inside, q - inside, q - inside - 0.074 * Y, p - inside - 0.074 * Y], TRIM, -side * X)
        m.face([p - d, q - d, q - d - back, p - d - back], DARK, -Y)
        m.face([p, p - inside, p - d - inside, p - d], TRIM, sign * Z)


def entrance(m, w, kind):
    """Leave the curved fanlight, grille and panelling down in the reveal."""
    sx, sy = w / 160, HEIGHT / 164
    spring = HEIGHT - 69 * sy
    for i in range(13):
        a = i * pi / 13 + 0.015
        b = (i + 1) * pi / 13 - 0.015
        radius = 41 if i == 6 else 37.5
        points = [
            V(r * sx * cos(q), spring + r * sy * sin(q), 0.087)
            for q, r in ((a, 26), (a, radius), (b, radius), (b, 26))
        ]
        m.face(points, tint("ecc395", (1, 0.909, 1.071)[i % 3]), Z)
        for u, v in pairwise(points + points[:1]):
            m.face([u, v, v - Z * 0.109, u - Z * 0.109], LENTIL, V(v[1] - u[1], u[0] - v[0], 0))
    for s in (-1, 1):
        for i in range(6):
            t.panel(
                m,
                s * 32.42 * sx,
                spring - (i + 0.5) * 15.166 * sy,
                0.064,
                11.35 * sx,
                15.166 * sy - 0.012,
                0.082,
                ("d9b278", "ecc698", "f4d3a0")[(s + i) % 3],
            )
        t.panel(m, s * 32 * sx, spring, 0.104, 15 * sx, 0.097, 0.127, "ffdfa6")
    x, y = ((14.0, 118.0), (12.0, 112.0), (8.0, 109.0))[kind]
    t.disc(m, x * sx, HEIGHT - y * sy, -0.074, 0.068, t.IRON, 8, 0.064)
    t.disc(m, x * sx, HEIGHT - y * sy, -0.023, 0.046, t.GOLD, 8, 0.072)
    if kind == 1:
        t.panel(m, 0, HEIGHT - 126 * sy, -0.089, 28 * sx, 0.117, 0.059, "bc762b")
        t.panel(m, 0, HEIGHT - 125 * sy, -0.066, 23 * sx, 0.041, 0.048, t.DARK)
        t.porthole(m, 0, HEIGHT - 93 * sy, -0.096, 0.183, True, False)


def frame(m, f, l):
    """Join the four painted walls with oak posts and stone feet."""
    a, b = f.width / 2, f.depth / 2
    h = f.stories * HEIGHT
    for x in (-a, a):
        for z in (-b, b):
            m.box((x, 0.5 * h, z), (0.159, h, 0.153), TRIM, skip="yY" if l < 2 else "Y")
            if l < 2:
                m.box((x, 0.213, z), (0.257, 0.426, 0.252), t.STONE)
                m.box((x, 0.424, z), (0.233, 0.075, 0.212), "dfbe92")
    m.box((0, h - 0.085, 0), (2 * a + 0.195, 0.177, 2 * b + 0.198), t.OAK)
    if f.stories > 1:
        m.box((0, HEIGHT - 0.115, 0), (2 * a + 0.202, 0.186, 2 * b + 0.205), t.CUT)
        if l < 2:
            m.box((0, HEIGHT - 0.019, 0), (2 * a + 0.214, 0.065, 2 * b + 0.227), t.HONEY)


def fittings(m, f, l, side):
    """Keep all wall furniture inside the eaves and the original step depth."""
    if l == 2:
        return
    width = f.depth if side % 2 else f.width
    wall = mesh()

    def box(x, y, w):
        flowers = mesh()
        t.flowerbox(flowers, x, y, w, l == 1, blooms=[t.RED, "ffdf90", "ee5a32"])
        wall.put(flowers, V(0, 0.067 - 0.18 * y, 0.034), scale=(1, 1.18, 0.458 if not side else 0.316))

    if not side:
        gate = {0: (0.38, 1.991), 1: (0.951, 2.037), 2: (-0.284, 2.01)}
        if not l:
            lantern = mesh()
            t.lantern(lantern, *gate[f.door], False)
            wall.put(lantern, scale=(1, 1, 0.479))
        if f.door == 0:
            box(-width / 4, 0.536, 1.229)
        if f.door == 1:
            box(0, HEIGHT + 0.545, 1.272)
            if not l:
                pts = [V(-1.152 + 0.071 * sin(0.938 * i), 0.431 + 0.264 * i, 0.103) for i in range(7)]
                pts.extend(
                    V(-0.668 - 0.484 * cos(u), 2.238 + 0.484 * sin(u), 0.103) for u in np.linspace(0, pi / 2, 6)
                )
                pts.extend(V(-0.668 + 0.194 * i, 2.722 - 0.033 * sin(i), 0.103) for i in range(1, 4))
                runner = mesh()
                t.vine(runner, pts, berry="ffb437")
                wall.put(runner, scale=(1, 1, 0.715))
        if f.door == 2:
            box(width / 4, 0.562, 1.149)
    elif side == 2 and f.door != 1:
        box(-width / 4, 0.514, 1.152)
    if not l:
        for j, plan in enumerate(f.plans):
            fields = plan[side]
            w = width / len(fields)
            for i, key in enumerate(fields):
                x = (i + 0.5) * w - width / 2
                y = j * HEIGHT
                if key == PALE:
                    t.panel(wall, x + w * 0.5, y + 1.425, 0.078, 0.143, 2.755, 0.098, t.OAK)
                    for sign in (-1, 1):
                        wall.beam(
                            (x + sign * (w / 2 - 0.077), y + 1.794, 0.017),
                            (x, y + HEIGHT - 0.124, 0.017),
                            0.136,
                            0.107,
                            t.CUT,
                            Z,
                        )
                    badge(wall, x, y + 1.602, 0.033, 0.303, t.TEAL)
                if key == PORTHOLE:
                    yc = y + HEIGHT * (1 - 62 / 164)
                    t.disc(wall, x, yc, 0.021, 0.396, "dca574", 16, 0.035)
                    t.porthole(wall, x, yc, 0.043, 0.316, True, False)
                    t.panel(wall, x, yc - 0.448, 0.143, 0.854, 0.092, 0.167, t.CUT)
                if key in (SEA, LOFT, SAGE):
                    top, foot = {SEA: (33, 118), LOFT: (30, 157), SAGE: (40, 116)}[key]
                    hi = y + HEIGHT * (1 - top / 164)
                    lo = y + HEIGHT * (1 - foot / 164)
                    t.panel(wall, x, hi + 0.041, 0.111, w * 0.511, 0.119, 0.131, t.CUT)
                    if key != LOFT:
                        t.panel(wall, x, lo - 0.085, 0.103, w * 0.538, 0.068, 0.128, t.OAK)
                    if key != SAGE:
                        t.panel(wall, x, (hi + lo) / 2, -0.044, 0.057, hi - lo - 0.055, 0.068, t.OAK)
                        for d in (-1, 1):
                            for k in (hi - 0.147, lo + 0.155):
                                t.panel(wall, x + d * w * 0.313, k, 0.092, 0.154, 0.057, 0.046, t.INK)
                                t.stud(wall, x + d * w * 0.326, k, 0.107, 0.025)
                    else:
                        t.panel(wall, x, (hi + lo) * 0.5, -0.059, 0.138, 0.057, 0.047, t.IRON)
                        t.stud(wall, x + 0.023, (hi + lo) * 0.5, -0.045, 0.021)
                if key == GATE:
                    for d in (-1, 1):
                        t.panel(wall, x + d * w * 0.223, 0.784, 0.029, 0.027, 0.913, 0.047, t.CUT)
    if l < 2:
        for d in (-1, 1):
            x = width * 0.5 * d
            y = f.stories * HEIGHT - 0.083
            t.panel(wall, x, y, 0.113, 0.178, 0.125, 0.061, t.CUT)
            if l == 0:
                t.stud(wall, x, y, 0.135, 0.039)
        if f.hip:
            for d in (-1, 1):
                wall.beam(
                    (d * (width * 0.5 - 0.019), 2.416, 0.033),
                    (d * (width * 0.5 - 0.463), 2.865, 0.033),
                    0.105,
                    0.078,
                    t.CUT,
                    Z,
                )
    t.elevation(m, wall, side * 90, (f.width if side % 2 else f.depth) / 2)


def shape(c, l):
    m = mesh()
    for q in range(4):
        a, b = (c.depth, c.width) if q % 2 else (c.width, c.depth)
        r = runside(c.plans, l, q, a, b, c.wash, c.door)
        m.put(r, R=rot(90.0 * q))
        fittings(m, c, l, q)
    m.face([V(x, 0.015, z) for x, z in rect(c.width, c.depth)], DARK, -Y)
    frame(m, c, l)
    m.put(roof(c, l), V(0.0, c.stories * HEIGHT, 0.0), R=rot(90.0 if c.gable else 0.0))
    return coat(m, l)


# All doors face local +Z. The outer footprint includes the eaves.
COOL = Cottage(
    5.368, 3.904, (((SEA, GATE), (SEA, PORTHOLE), (SAGE, SEA), (SAGE, PORTHOLE)),), "fff6e9", 0.976, 0.514, -0.436
)
RED = Cottage(
    4.88,
    3.66,
    (
        ((GATE, SAGE), (PORTHOLE, SEA), (SEA, PORTHOLE), (PALE, SAGE)),
        ((SAGE, LOFT), (SEA, SAGE), (SAGE, SEA), (SEA, PORTHOLE)),
    ),
    "ffccbf",
    0.0,
    0.435,
    -1.746,
    door=2,
)
SLIM = Cottage(
    2.928,
    3.904,
    (((GATE,), (SEA, SAGE), (PORTHOLE,), (SAGE, PORTHOLE)), ((SEA,), (PORTHOLE, SEA), (SAGE,), (PALE, SEA))),
    "faf9f2",
    0.0,
    0.676,
    1.212,
    extension=0.159,
    gable=True,
    door=1,
)


def cottage(l=0):
    return shape(COOL, l)


def upstairs(l=0):
    return shape(RED, l)


def narrow(l=0):
    return shape(SLIM, l)


STOCK = {
    "lime-cottage": (
        cottage,
        COOL,
        "Cottage with sea-green shutters",
        "Warm limestone, an arched oak door and a low hipped pantile roof.",
        "cottage small green single-storey hip",
    ),
    "upper-rooms": (
        upstairs,
        RED,
        "The rooms with the iron rail",
        "A double bay in old rose stucco. A Juliet rail crosses the tall upper window.",
        "house upper lodging balcony terracotta red iron gable",
    ),
    "narrow-gable": (
        narrow,
        SLIM,
        "The narrow gable",
        "A pale attic house just one bay wide with a steep front gable and a green upper window.",
        "narrow house green white gable attic",
    ),
}


def make(add):
    for j, (key, (build, c, name, text, tags)) in enumerate(STOCK.items()):
        add(
            key,
            name,
            "Buildings",
            tags
            + " street exterior lowpoly village distant shutter painted plaster mediterranean hill town day roof pantile",
            text
            + f" Exterior only. Set the origin on the pavement beneath the centre. The closed street door faces +Z. Wall footprint {c.width:g} × {c.depth:g} m. Allow space for eaves on all sides.",
            build,
            [(26, 18), (-27, 18), (29, 17)][j],
            summary="An opaque single-draw exterior with a common wall and roof atlas. The close state adds recessed lights, projecting sills and hollow chimney pots.",
            states=[
                (
                    "room",
                    "Across the street",
                    "Simpler masonry and windows. Matching 256 px paint sheet.",
                    lambda build=build: build(1),
                ),
                (
                    "distant",
                    "Over the roofs",
                    "Retains the roof profile and the chimney. The complete surface uses one 128 px sheet.",
                    lambda build=build: build(2),
                ),
            ],
        )

    add(
        "three-doorways",
        "Three doorways",
        "Buildings",
        "row street town house village lane cottage exterior terrace shutters tile pitch low-poly",
        "Three independently placeable houses in one narrow street. Set the row on level ground facing +Z. Pitch along X at 15.616 m to extend the line. Clear depth 5.368 m.",
        row(0),
        (-24, 16),
        summary="The low cottage, iron rail and attic house share one painted sheet at each distance.",
        creatorModel="GPT-6",
        states=[
            (
                "near",
                "Near",
                "Three independently placeable houses in one narrow street. Set the row on level ground facing +Z. Pitch along X at 15.616 m to extend the line. Clear depth 5.368 m.",
            ),
            ("room", "Street", "Lighter parts at the same placements, for the far side of a room.", row(1)),
            ("distant", "Distant", "Distant parts at the same placements, for views across a street.", row(2)),
        ],
    )


def row(l=0):
    return [
        part(k, x, 0.0, z, state=(None, "room", "distant")[l])
        for k, (x, z) in zip(STOCK, [(-4.88, 0.244), (0.976, 0.0), (5.856, -0.366)])
    ]

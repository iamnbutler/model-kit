"""Long street plots for Thimblewick. All face +Z, spaced 6.48 m along X.

The street wall is at Z=0. The step, side passage and entry bays are set out
from the same marks as bakery.shop(), lodgings.row() and square.lower().
Recess the narrow side bays behind the verge so either party wall is finished
when seen alone and still fits beside the next house.
"""

from itertools import pairwise
from math import cos, pi, sin

import fanlight
import fronts
import numpy as np
import shoproom
import thimblewick as t
import trades
from mesh import Mesh, Paint, V, X, Y, Z, rot, tint, uvbox
from revolving import join, split
from shops import loaf
from streets import arch, badge, blind, flashing, palette, pitched, rack, rake
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIGHT,
    LIME,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    panel,
)

BAKERY = "lb-bakery"
BRICK = "lb-brick-lodging"
CORNER = "lb-corner-store"
LIMEWASH = "lb-green-shutters"
END = "lb-passage-house"
SMALL = "lb-hip-cottage"
MODELS = (BAKERY, BRICK, CORNER, LIMEWASH, SMALL, END)
HALF = 3.041
BACK = -8.48
FLOOR = 0.24
PLATE = 3.24
BLUE = "275478"
WARM, SKY, COOL = 0, 1, 2


def states(key):
    if key == SMALL:
        return ("near", "room", "distant")
    return ("near", "distant")


def build(key, state):
    if key == SMALL:
        return shoproom.build(states(key).index(state))
    return house(key, state == "distant")


def workshop():
    """One small opaque paint sheet for sash lights, leadwork and shutters."""
    p = Paint(448, 376)
    for n, (sky, base) in enumerate([("ffe8a3", "f3af59"), ("a3c5c1", "517b8c"), ("648897", "354a60")]):
        x = 14 + n * 104
        p.fill((x, 14, x + 89, 162), DARK)
        for i in range(3):
            for j in range(4):
                u, v = x + 5 + i * 27, 19 + j * 35
                p.grad((u, v, u + 25, v + 31), sky, base)
                p.fill((u, v, u + 25, v + 4), tint(base, 0.94))
                p.poly([(u + 1, v + 4), (u + 11, v + 4), (u + 1, v + 14)], tint(sky, 1.105))
    p.fill((326, 13, 369, 164), "ffffff")
    for j in range(11):
        v = 22 + 12 * j
        p.fill((330, v, 365, v + 4), "948787")
        p.fill((331, v + 4, 365, v + 9), "e0dbcf")
    # Diamond glazing, tinted by the time of day.
    p.fill((382, 13, 438, 164), "ffffff")
    for y in range(-48, 206, 25):
        for a in (1, -1):
            p.line([(382, y), (438, y + 58 * a)], OAK, 2.13)
    # Running bond at the same course height on all four elevations.
    colors = ["ad4f34", "a44632", "ab5136", "b65534", "9d4331", "a94937", "a44532"]
    p.fill((12, 184, 436, 366), "d29067")
    for j in range(12):
        for i in range(15):
            x = 14 + i * 30 - 15 * (j % 2)
            y = 185 + j * 15
            c = colors[(i * 3 + j * 5 + (i + j * 4) // 5) % len(colors)]
            p.fill((x, y, x + 29, y + 14), c)
            p.fill((x, y + 12, x + 29, y + 14), tint(c, 0.912))
    return p


def sash(m, x, y, w, h, glass=0, *, far=False, shutters=None, diamond=False):
    """Window and sill sit within a 175 mm reveal, including the folded leaves."""
    tone = ("ffcd73", "89abb2", "436377")[glass]
    uv = uvbox(385, 17, 50, 142) if diamond else uvbox(14 + 104 * glass, 14, 89, 148)
    panel(m, x, y, 0.082, w, h, 0.106, OAK, tones={"Z": tone if diamond else "ffffff"}, uvs={"Z": uv})
    if not far:
        if diamond:
            panel(m, x, y, 0.126, 0.054, h + 0.042, 0.073, DARK)
        panel(m, x, y + 0.065, 0.146, w + 0.064, 0.069, 0.088, CUT)
    lintel = OAK if diamond else "efcf96"
    panel(m, x, y + h / 2 + 0.044, 0.118, w + 0.136, 0.118, 0.146, lintel)
    panel(m, x, y - h / 2 - 0.038, 0.169, w + 0.174, 0.134, 0.195, lintel)
    if shutters:
        for s in BOTH:
            u = x + s * (w / 2 + 0.167)
            panel(m, u, y, 0.072, 0.271, h, 0.112, shutters, uvs={"Z": uvbox(326, 13, 43, 151)})
            if not far:
                for dy in (-0.366, 0.366):
                    m.plane(V(u, y + dy * h, 0.088), 0.228, 0.065, INK)
                    m.plane(V(u + s * 0.056, y + dy * h, 0.103), 0.051, 0.051, GOLD)


def step(m, x, far):
    reach = 0.98 if far else 0.993
    for i, (w, d) in enumerate(((2.164, reach), (1.904, 0.578))):
        start = 0.1165
        m.box(
            (x, 0.047 + 0.12 * i, (d + start - 0.036) / 2), (w - 0.043, 0.094, d - start - 0.036), STONE, skip="z"
        )
        m.box((x, 0.107 + 0.12 * i, (d + start) / 2), (w, 0.026, d - start), "edca95", skip="z")


def parlour_door(m, paint, far):
    spring = 2.327
    arch(m, 0, FLOOR, 0.755, spring, 0.089, 0.117, "dab98a")
    arch(m, 0, FLOOR, 0.624, spring, 0.121, 0.061, OAK)
    arch(m, 0, spring - 0.024, 0.544, spring, 0.151, 0.058, LIGHT)
    for j in range(1, 6):
        a = j * pi / 6
        m.beam((0, spring, 0.164), (0.535 * cos(a), spring + 0.535 * sin(a), 0.164), 0.036, 0.032, OAK, Z)
    panel(m, 0, 1.277, 0.153, 1.063, 2.071, 0.081, paint)
    panel(m, 0, spring, 0.208, 1.301, 0.097, 0.146, CUT)
    t.disc(m, 0, spring, 0.243, 0.084, GOLD, 9, 0.101)
    if not far:
        for j in range(11):
            a, b = j * pi / 11 + 0.009, (j + 1) * pi / 11 - 0.009
            r = 0.809 if j == 5 else 0.756
            pts = [V(u * cos(q), spring + u * sin(q), 0.139) for u, q in ((0.636, a), (r, a), (r, b), (0.636, b))]
            m.face(pts, "ffe3ab" if j % 2 else "edd29e", Z)
            for p, q in pairwise(pts + pts[:1]):
                m.face([p, q, q - 0.09 * Z, p - 0.09 * Z], LIME, V(q[1] - p[1], p[0] - q[0], 0))
        for s in BOTH:
            for y, h in ((0.711, 0.587), (1.736, 0.886)):
                panel(m, s * 0.242, y, 0.168, 0.414, h, 0.048, DARK)
                panel(m, s * 0.242, y, 0.187, 0.36, h - 0.056, 0.044, paint)
        t.disc(m, 0, 1.653, 0.211, 0.109, IRON, 9, 0.082)
        ring = [
            V(0.083 * cos(a), 1.573 + 0.083 * sin(a), 0.243) for a in np.linspace(0, 2 * pi, 10, endpoint=False)
        ]
        m.pipe(ring, 0.019, GOLD, 4, ref=Z, closed=True, smooth=False)
        t.disc(m, 0, 1.658, 0.269, 0.044, GOLD, 8, 0.094)
    panel(m, 0, 1.154, 0.203, 0.336, 0.088, 0.069, GOLD)
    panel(m, 0, 1.169, 0.219, 0.269, 0.026, 0.044, DARK)
    panel(m, 0, 0.303, 0.193, 0.984, 0.082, 0.095, "d78d38")


def front_room(m, key, far):
    brick = key == BRICK
    parlour_door(m, "a53224" if brick else BLUE, far)
    for s in BOTH:
        x = s * 1.931
        shade = (SKY if s < 0 else WARM) if brick else (WARM if s < 0 else COOL)
        sash(m, x, 1.711, 1.258, 1.857, shade, far=far, shutters="27724b" if key == LIMEWASH else None)
        if not far and (s == 1 or not brick):
            t.flowerbox(m, x, 0.592, 1.176, True, blooms=[RED, LIGHT, "eb6443"])
    if not far:
        t.lantern(m, 1.063, 2.377, False)
    step(m, 0, far)


def brick_face(m, w, h, z):
    m.box(
        (0, PLATE + h / 2, z),
        (w, h, 8.48),
        "a45038",
        uvs={k: uvbox(14, 185, 420, 180) for k in "xXzZ"},
        tones={k: "ffffff" for k in "XxzZ"},
    )


def gable_cap(m, x, z, w, d, base, top, long=False):
    """The chimney cap and both open pots share the original height mark."""
    level = top - 0.514
    # Map full courses onto the long and short faces of the stack.
    rows = min(12, max(3, round((level - base) / 0.203)))
    uvs = {k: uvbox(14, 185, 30 * (3 if span > 0.71 else 2), 15 * rows) for k, span in zip("xXzZ", (d, d, w, w))}
    m.box((x, (base + level) / 2, z), (w, level - base, d), "98492f", tones={k: "ffffff" for k in uvs}, uvs=uvs)
    m.box((x, level - 0.132, z), (w + 0.089, 0.111, d + 0.083), OAK)
    m.box((x, level - 0.013, z), (w + 0.142, 0.151, d + 0.125), "d2804e")
    for s in BOTH:
        p = V(x, level, z) + s * 0.213 * (Z if long else X)
        m.lathe(
            p,
            [
                (0.166, 0),
                (0.131, 0.37),
                (0.163, 0.383),
                (0.163, 0.514),
                (0.105, 0.514, DARK),
                (0.092, 0.357, DARK),
            ],
            7,
            "a74328",
            caps=(False, True),
        )


def cross_roof(m, key, far, skin):
    """Ridge parallel to the street, with a split skirt over the crown."""
    eave = 0.291 if far else 0.444
    depth = 4.24 + eave
    tiles = palette("ba4424" if key == BRICK else "45617c")
    n = 6 if far else 10
    profile = [(v, 9.074 - 0.625 * v) for v in np.linspace(depth, 0, n + 1)]
    upper = Mesh()
    pitched(upper, HALF * 2, 8.48, 6.477, profile, tiles, skin, across=True, far=far, bottom=6.125)
    for s in BOTH:
        trim = Mesh()
        rake(trim, profile, 4.24, 0.148)
        t.porthole(trim, 0, 7.316, 0.063, 0.386, True)
        panel(trim, 0, 6.271, 0.119, 8.167, 0.164, 0.131, CUT)
        for dx in BOTH:
            trim.beam((dx * 2.165, 6.295, 0.037), (dx * 0.831, 8.283, 0.037), 0.134, 0.138, OAK, Z)
        if not far:
            panel(trim, 0, 8.214, 0.108, 1.962, 0.103, 0.128, OAK)
            badge(trim, 0, 7.948, 0.122, 0.19, TEAL)
        t.elevation(upper, trim, s * 90, HALF)
    x = -2.419 if key == BRICK else 2.575
    gable_cap(upper, x, 0, 0.814, 0.536, 8.696, 10.7455)
    for s in BOTH:
        a = V(x, 9.245, 0)
        b = V(x, 9.074 - 0.625 * 0.45 + 0.098, s * 0.45)
        u = 0.486 * X
        upper.face([a - u, a + u, b + u, b - u], IRON, Y)
        upper.face([b - u, b + u, b + u - Y * 0.19, b - u - Y * 0.19], IRON, Z * s)
        for d in BOTH:
            upper.face([p + u * d for p in (a, b, b - Y * 0.19, a - Y * 0.19)], IRON, X * d)
    m.put(upper, Z * (BACK / 2))


def lintels(m, key, far, skin):
    brick = key == BRICK
    if brick:
        brick_face(m, HALF * 2, 2.945, -4.24)
    else:
        m.box((0, 4.71, -4.24), (2 * HALF, 2.94, 8.48), skin)
    moods = {BRICK: (COOL, SKY, WARM), LIMEWASH: (SKY, WARM, WARM), CORNER: (WARM, SKY, COOL)}[key]
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        side = angle % 180
        xs = (-2.784, 0, 2.462) if side else (-1.931, 0, 1.931)
        for i, x in enumerate(xs):
            shutters = None
            if key == BRICK and i == 1 and not angle:
                shutters = BLUE
            elif key == LIMEWASH and not side and i != 1:
                shutters = TEAL
            elif key == CORNER and side:
                shutters = "24756a"
            sash(wall, x, 4.825, 1.165, 1.745, moods[2 - i if angle == 180 else i], far=far, shutters=shutters)
        if angle == 180 and not far and key != CORNER:
            flower = Mesh()
            t.flowerbox(flower, 0, 3.648, 1.143, True)
            wall.put(flower, scale=(1, 1, 0.895))
        if not side and not far:
            for dx in (-0.977, 0.977):
                panel(wall, dx, 4.752, 0.039, 0.092, 2.841, 0.063, "d39b6b" if brick else CUT)
        t.elevation(m, wall, angle, HALF if side else 4.24, -4.24)
    cross_roof(m, key, far, skin)


def timber_loft(m, key, far):
    """Jettied upper storey. Preserve the kicked eaves and original ridge."""
    half = 3.238 if far else 3.239
    peak = 10.262
    eave = 6.433
    points = [(half, eave)] + [
        (u, peak - (peak - 6.922) * u / 2.694) for u in np.linspace(2.694, 0, 5 if far else 10)
    ]
    rear = 8.75 if far else 8.858479
    length = (rear - 4.097) * 2
    loft = Mesh()
    tiles = palette("bf4525" if key == END else "405973")
    pitched(
        loft, 2 * HALF, 8.758, length, points, tiles, "f5ce91" if key == END else "ebc294", far=far, bottom=3.176
    )
    for y, h in ((3.389, 0.207), (3.868, 0.148), (5.682, 0.154), (6.197, 0.183)):
        loft.box((0, y, 0), (2 * HALF + 0.192, h, 8.95), OAK)
    for angle in (0, 90, 180, -90):
        side = angle % 180
        wall = Mesh()
        if not side:
            rake(wall, points, HALF, 0.116)
            for s in BOTH:
                for pos in (0.706, 1.43, 2.196):
                    x = s * pos
                    top = peak - (peak - 6.922) * pos / 2.694 - 0.267
                    bottom = 3.423 if pos != 0.706 else 6.312
                    panel(wall, x, (top + bottom) / 2, 0.074, 0.119, top - bottom, 0.098, CUT)
                wall.beam((s * 1.449, 3.911, 0.012), (s * 2.184, 5.629, 0.012), 0.141, 0.098, CUT, Z)
                wall.beam((s * 0.731, 6.539, 0.032), (s * 1.417, 8.064, 0.032), 0.109, 0.112, CUT, Z)
                glow = WARM if angle == 0 or s == 1 else SKY
                sash(wall, s * 0.706, 4.826, 1.129, 1.467, glow, far=far, diamond=True)
            panel(wall, 0, 4.843, 0.106, 0.15, 2.936, 0.132, OAK)
            panel(wall, 0, 7.029, 0.092, 4.277, 0.152, 0.146, OAK)
            panel(wall, 0, 8.61, 0.092, 1.778, 0.121, 0.147, OAK)
            sash(wall, 0, 7.86, 0.967, 1.184, SKY if angle == 0 and key == BAKERY else WARM, far=far, diamond=True)
            if not far:
                badge(wall, 0, 9.118, 0.094, 0.31, TEAL)
        else:
            for x in (-2.424, 0, 2.424):
                panel(wall, x, 4.818, 0.122, 0.173, 2.879, 0.131, CUT)
            for s in BOTH:
                sash(wall, s * 3.264, 4.818, 1.018, 1.425, SKY if s == 1 else WARM, far=far, diamond=True)
                for d in BOTH:
                    wall.beam(
                        (s * 0.089, 4.821 + d * 0.859, 0.012 + 0.013 * d),
                        (s * 2.356, 4.821 - d * 0.859, 0.012 + 0.013 * d),
                        0.12,
                        0.119 + 0.035 * d,
                        OAK,
                        Z,
                    )
        t.elevation(loft, wall, angle, HALF if side else 4.379)
    for s in BOTH:
        for d in BOTH:
            loft.box((s * HALF, 4.906, d * 4.379), (0.173, 3.051, 0.173), OAK, skip="yY")
    x, z = 0.958, -6.723 + 4.097
    base = flashing(loft, points, x, z, 0.756)
    gable_cap(loft, x, z, 0.568, 0.932, base, 12.001279, True)
    m.put(loft, Z * -4.097)


def ground(m, key, far, skin):
    brick = key == BRICK
    entry = key in (CORNER, BAKERY)
    m.box((0, 0.12, -4.24), (6.363, 0.24, 8.713), STONE)
    if entry:
        shop_front(m, key, far)
    elif brick:
        m.box(
            (0, 1.74, -4.24),
            (2 * HALF, 3, 8.48),
            "9e4030",
            uvs={k: uvbox(14, 185, 420, 180) for k in "xXzZ"},
            tones={k: "ffffff" for k in "XxzZ"},
        )
    else:
        m.box((0, 1.74, -4.24), (2 * HALF, 3, 8.48), skin)
    if not entry:
        front_room(m, key, far)
    for angle in (90, 180, -90):
        side = angle % 180
        wall = Mesh()
        if not side:
            t.door(wall, -2, 0.24, 1.088, 2.184, TEAL, far or entry)
            sash(wall, 1.676, 1.762, 1.393, 1.396, WARM, far=far, shutters=TEAL)
            if not far:
                lamp = Mesh()
                t.lantern(lamp, -1.107, 2.253, True)
                wall.put(lamp, scale=(1, 1, 0.84))
                if entry:
                    t.boards(wall, 0, 0.659, 0.205, 0.914, 0.813, CUT, 5)
                    panel(wall, 0, 1.07, 0.224, 1.039, 0.067, 0.245, OAK)
                else:
                    rack(wall, 0.013, 0.295, 1.561, 2, True)
        else:
            lane = (angle == 90 and key == END) or (angle == -90 and entry)
            if lane:
                door = Mesh()
                t.door(door, 0, 0.24, 1.107, 2.245, TEAL, far or entry)
                wall.put(door, V(1 if angle == 90 else -1, 0, 0), scale=(1, 1, 0.771))
                if key == BAKERY:
                    serving_window(m, far)
                else:
                    light = Mesh()
                    sash(light, 0, 1.686, 1.516, 1.41, WARM if entry else COOL, far=far, shutters=TEAL)
                    reach = (0.264 if far else 0.3755) if key == END else 0.149
                    wall.put(light, V(-3 if angle == 90 else 3, 0, 0), scale=(1, 1, reach / 0.169))
            else:
                for s in BOTH:
                    sash(
                        wall,
                        s * 2.553,
                        1.735,
                        1.34,
                        1.526,
                        SKY if s == 1 else WARM,
                        far=far,
                        shutters=TEAL if not brick else BLUE,
                    )
                panel(wall, 0, 1.733, 0.114, 0.173, 2.917, 0.129, CUT)
                if not far:
                    sign = Mesh()
                    badge(sign, 0, 1.932, 0.139, 0.347, TEAL)
                    wall.put(sign, scale=(1, 1, 0.879))
            panel(wall, 0, 0.354, 0.143, 8.552, 0.189, 0.172, "ddb282")
        t.elevation(m, wall, angle, HALF if side else 4.24, -4.24)


class Shop(Mesh):
    """The jug and the street door are independent clips, as in the shop plan."""

    def glb(self, name):
        data = super().glb(name)
        if len(self.joints) < 2:
            return data
        doc, body = split(data)
        original = doc["animations"][0]
        doc["animations"] = [
            {
                "name": doc["nodes"][channel["target"]["node"]]["name"],
                "channels": [dict(channel, sampler=0)],
                "samplers": [original["samplers"][channel["sampler"]]],
            }
            for channel in original["channels"]
        ]
        return join(doc, body)


def bay(m, x, far):
    """Canted bakery display. Return both shelves right up to the bay posts."""
    burgundy = "852c32"
    profile = [(-1.072, -0.013), (-0.763, 0.449), (0.763, 0.449), (1.072, -0.013)]
    for y, h, col in (
        (0.241, 0.062, OAK),
        (0.529, 0.514, burgundy),
        (0.844, 0.116, HONEY),
        (1.638, 0.067, CUT),
        (2.742, 0.178, burgundy),
        (2.916, 0.158, OAK),
    ):
        pts = [V(x + u, y + h / 2, z) for u, z in profile]
        m.face(pts, col, Y)
        m.face([p - h * Y for p in pts], DARK, -Y)
        for a, b in pairwise(pts):
            m.face([a, b, b - h * Y, a - h * Y], col, V(a[2] - b[2], 0, b[0] - a[0]))
    panel(m, x, 1.725, 0.077, 2.096, 1.898, 0.104, "613128")
    for row in range(2):
        m.plane(V(x, 1.31 + 0.823 * row, 0.091), 1.57, 0.792, ["99502c"] * 2 + ["e8a552"] * 2)
    for u, z in profile:
        m.box((x + u, 1.72, z), (0.089, 1.979, 0.124), CUT)
        if not far:
            t.stud(m, x + u, 1.666, z + 0.075, 0.033)
    for y in (0.899, 1.671):
        for i in range(3):
            loaf(m, x + 0.518 * (i - 1), y, 0.285, 0.469, far, i + int(y))
    for s in BOTH:
        m.box((x + 0.235 * s, 1.753, 0.455), (0.042, 1.817, 0.056), HONEY)
    if not far:
        for j in range(3):
            u = x + (j - 1) * 0.448
            panel(m, u, 0.557, 0.479, 0.372, 0.327, 0.056, CUT)
            t.stud(m, u, 0.557, 0.498, 0.038)
        panel(m, x, 2.779, 0.489, 1.498, 0.034, 0.061, GOLD)


def serving_window(m, far):
    # The hinged leaf keeps the 78 degree opening and the old serving height.
    wall = Mesh()
    reach = 1.449609 if far else 1.456392
    panel(wall, 0, 1.586, 0.063, 1.779, 1.614, 0.291, OAK)
    panel(wall, 0, 1.565, 0.101, 1.488, 1.343, 0.084, "553028")
    for s in BOTH:
        panel(wall, s * 0.841, 1.629, 0.162, 0.144, 1.591, 0.374, CUT)
        wall.beam((s * 0.691, 0.566, -0.117), (s * 0.691, 0.845, 0.399), 0.093, 0.084, t.CUT, X)
    for row in range(2):
        y = 0.842 + 0.632 * row
        panel(wall, 0, y, 0.491 if not row else 0.467, 1.902 if not row else 1.652, 0.102, 0.672, CUT)
        for j in range(3):
            loaf(wall, 0.464 * (j - 1), y + 0.051, 0.268, 0.438, True, j + row)
    panel(wall, 0, 2.345, 0.172, 1.979, 0.168, 0.398, OAK)
    wall.cylinder((-0.985, 2.261, 0.134), (0.985, 2.261, 0.134), 0.057, IRON, 7)
    n = 5 if far else 7
    for i in range(n):
        a = 1.758 * (i / n - 0.5)
        b = a + 1.758 / n
        v = V(0, -0.074, 0)
        pts = [V(a, 2.269, 0.134), V(b, 2.269, 0.134), V(b, 1.99, reach), V(a, 1.99, reach)]
        col = RED if i % 2 == 0 else "d54a33"
        wall.face(pts, col, Y)
        wall.face([p + v for p in pts], CUT, -Y)
        wall.face([pts[2], pts[3], pts[3] + v, pts[2] + v], GOLD, Z)
        if i in (0, n - 1):
            p, q = (pts[0], pts[3]) if not i else (pts[1], pts[2])
            wall.face([p, q, q + v, p + v], OAK, -X if not i else X)
    m.put(wall, V(-3.238, FLOOR, -1.24), rot(-90))


def crock_shop(m, far):
    # Recess all eight glazed ewers behind the jamb. Leave the adjacent
    # display clear in front for the street door to fold back over it.
    x = -0.74
    panel(m, x, 1.777, -0.502, 4.135, 1.769, 0.138, "573028")
    panel(m, x, 0.676, 0.079, 4.235, 0.831, 0.216, TEAL)
    for i in range(4):
        panel(m, x + (i - 1.5) * 1.013, 0.674, 0.095, 0.892, 0.518, 0.081, INK)
    for i in range(9):
        u = x + (i - 4) * 0.51
        if i % 2 == 0:
            panel(m, u, 1.894, 0.106, 0.057, 1.781, 0.683 if i in (0, 8) else 0.089, TEAL)
        if i < 8:
            c = BLUE if i % 2 else LINEN
            pots = Mesh()
            pots.lathe(
                V(0, 0, 0),
                [
                    (0.132, 0),
                    (0.2, 0.186),
                    (0.182, 0.285, GOLD),
                    (0.094, 0.412),
                    (0.126, 0.496),
                    (0.069, 0.496, DARK),
                ],
                5 if far else 6,
                c,
                caps=(False, True),
            )
            m.put(pots, V(u + 0.255, 1.097, -0.214), scale=0.973 if i % 3 == 1 else 0.846)
    for y, h, w, colour in ((1.032, 0.13, 4.262, CUT), (2.825, 0.291, 4.319, TEAL)):
        m.box((x, y, -0.263), (w, h, 0.75), colour)
    panel(m, x, 1.851, 0.074, 4.098, 0.076, 0.638, CUT)
    # The back lights sit in the oak lining of the display.
    for i in range(5):
        u = x + (i - 2) * 0.801
        panel(m, u, 2.249, -0.391, 0.782, 0.784, 0.132, DARK)
        m.plane(V(u, 2.249, -0.371), 0.645, 0.647, ["d38a40"] * 2 + ["eaa853"] * 2)

    # Keep the lower end of each brace clear of the open door.
    blind(
        m,
        x,
        4.626,
        2.966,
        1.458455 if far else 1.461,
        RED,
        11,
        0.291,
        far,
        second="e44031",
        jamb=0.037,
        inset=0.243,
        brace_drop=0.161,
    )


def ironwork(m, far):
    """Use the kit's hanging point and two of its iron curls at the lane corner."""
    bar = trades.bracket(True)
    if far:
        bar.box((0, -0.027, 1.324), (0.062, 0.104, 0.111136), IRON)
    else:
        curls = Mesh()
        trades.curl(
            curls,
            [(0.052, -0.47), (0.074, -0.331), (0.111, -0.193), (0.159, -0.111)]
            + trades.coil(0.282, -0.175, 0.137, 2.48, -2 * pi * 1.08, 12),
            0.013,
            IRON,
        )
        trades.curl(curls, [(1.313, 0.012)] + trades.coil(1.331, -0.073, 0.097, pi / 2, -2 * pi, 11), 0.019, IRON)
        bar.put(curls)
        for points, c, _, _, n, _ in curls.faces:
            bar.face(points, c, -n)
    m.box((-3.18, 3.786, -0.129), (0.116, 1.045, 0.148), CUT)
    m.put(bar, V(-3.238, 3.819, -0.129), rot(-90))


def shop_front(m, key, far):
    bread = key == BAKERY
    x = 0 if bread else 2.18
    width = 1.166 if bread else 1.224
    colour = "892e36" if bread else TEAL
    holes = [(x - width / 2, FLOOR, x + width / 2, 2.505)]
    if not bread:
        holes.insert(0, (-2.78, 1.097, 1.3, 2.784))
    shoproom.pierced(m, -HALF, HALF, FLOOR, PLATE, 0.211, "ebc898", holes)
    # A full room behind the moving door, including a floor, ceiling and
    # counter. Keep the first metre and a half clear for the inward swing.
    for s in BOTH:
        m.box((s * (HALF - 0.11), 1.74, -4.2375), (0.22, 3, 8.053), "f5d2a1", skip="yYzZ")
    m.box((0, 1.74, -8.372), (2 * HALF, 3, 0.216), "f2d1a3", skip="yY")
    m.box((0, 3.18, -4.24), (5.869, 0.162, 8.154), OAK)
    m.box((0, 0.723, -3.037), (5.693, 0.98, 0.601), "8e5537")
    m.box((0, 1.211, -3.023), (5.804, 0.117, 0.798), HONEY)
    panel(m, 0, 1.993, -6.682, 5.784, 3.532, 0.126, CUT)
    panel(m, 0, 2.289, -6.51, 5.362, 1.752, 0.265, "f8c580")
    for p in (-1.594, 0, 1.594):
        panel(m, p, 2.275, -6.411, 0.13, 1.755, 0.143, OAK)
    panel(m, x, 2.736, 0.078, width, 0.433, 0.113, colour)
    # Rebated stops face outward on the bakery and inward on the pottery
    # shop. Both moving leaves sweep away from the lip at the jamb.
    m.box((x, 0.258, -0.006), (width + 0.019, 0.036, 0.445), HONEY)
    stop = -0.064 if bread else -0.114
    m.box((x, 2.448, stop), (width + 0.08, 0.112, 0.039), OAK)
    panel(m, x, 2.705, 0.102, width - 0.152, 0.245, 0.061, LIGHT)
    for s in BOTH:
        m.box((x + s * (width / 2 - 0.013), 1.372, stop), (0.075, 2.221, 0.03), OAK)
        panel(m, x + s * (width / 2 + 0.078), 1.57, 0.092, 0.138, 2.675, 0.162, colour)
        panel(m, x + s * 0.198, 2.702, 0.134, 0.044, 0.26, 0.087, CUT)
    panel(m, x, 2.53, 0.113, width + 0.292, 0.109, 0.186, OAK)
    step(m, 0 if bread else 2.117, far)
    if bread:
        for side in BOTH:
            bay(m, 1.82 * side, far)
    else:
        crock_shop(m, far)
        ironwork(m, far)


def moving_parts(m, key, far):
    # Read the same rotation curves and local pivot as the component plans.
    bread = key == BAKERY
    hinge = fanlight.entrance(move=True) if bread else fronts.door(move=True)
    _, label, pivot, keys = hinge.joints[0]
    x = 0 if bread else 2.18
    w = 1.106 if bread else 1.174
    z = -0.153 if bread else 0
    offset = V(x, FLOOR, 0)
    paint = "863239" if bread else TEAL
    if not bread:
        m.box((-3.238 - trades.pin[2], 3.743, -0.129), (0.026, 0.10, 0.035), IRON)
    # The hinge knuckles sit behind the baker's jamb and ahead of the
    # potter's door frame. Each iron strap turns with its own leaf.
    pin = offset + pivot
    for y in (0.62, 2.057):
        centre = pin + Y * y
        m.box(centre + V(-0.064, 0, 0.049 if bread else -0.065), (0.112, 0.124, 0.084 if bread else 0.114), IRON)
        m.cylinder(centre - Y * 0.116, centre + Y * 0.116, 0.023, GOLD, 5)
    if not far:
        m.joint(len(m.faces), label, pin, keys)
    for y in (0.62, 2.057):
        m.box(pin + V(0.037, y, 0.038 if bread else -0.071), (0.058, 0.091, 0.06 if bread else 0.126), IRON)
    m.box((x, 1.353, z - 0.017), (w, 2.141, 0.108), paint)
    for s in BOTH:
        panel(m, x + s * 0.237, 0.776, z + 0.052, 0.394, 0.521, 0.049, DARK if bread else INK)
        panel(m, x + s * 0.237, 0.776, z + 0.078, 0.318, 0.442, 0.068, paint)
    t.light(m, x, 1.823, z + 0.067, w - 0.248, 0.969, "f9ce7d" if bread else "92b0ac", 2, 2)
    panel(m, x, 1.211, z + 0.085, 0.348, 0.095, 0.059, GOLD)
    panel(m, x, 1.217, z + 0.103, 0.309, 0.027, 0.041, DARK)
    if not far:
        # Both sides of the folding leaf can face the street during its swing.
        # Match the interior stiles, lower panels and four panes to the front.
        back = z - 0.071
        m.plane(V(x, 1.823, back - 0.006), w - 0.248, 0.969, DARK, -Z)
        for s in BOTH:
            for v in BOTH:
                glass = "f3c778" if bread else "acccc3"
                m.plane(
                    V(x + s * (w - 0.345) / 4, 1.823 + v * 0.223, back - 0.013),
                    (w - 0.43) / 2,
                    0.394,
                    [tint(glass, 0.831)] * 2 + [glass] * 2,
                    -Z,
                )
            m.plane(V(x + s * 0.237, 0.776, back - 0.006), 0.394, 0.521, DARK, -Z)
            m.plane(V(x + s * 0.237, 0.776, back - 0.013), 0.318, 0.442, paint, -Z)
        m.plane(V(x, 1.211, back - 0.006), 0.348, 0.095, HONEY, -Z)
    for sign in BOTH:
        at = V(x + w * 0.416, 1.327, z)
        m.cylinder(at + sign * Z * 0.025, at + sign * Z * 0.114, 0.047, GOLD, 8)
    if not bread:
        jug = trades.emblem(False, move=True)
        index, label, pivot, keys = jug.joints[0]
        r = rot(-90)
        position = V(-3.238 - trades.pin[2], 3.819 + trades.pin[1], -0.129)
        if not far:
            m.joint(len(m.faces), label, position + r @ pivot, [(time, 0, 0, angle) for time, _, angle, _ in keys])
        clay = Mesh()
        clay.faces = jug.faces[index:]
        m.put(clay, position, r)


def house(key, far):
    entry = key in (BAKERY, CORNER)
    m = Shop(ao=0.135, paint=workshop()) if entry else Mesh(ao=0.156, paint=workshop())
    skin = {LIMEWASH: "f2d399", BRICK: "e0b786", BAKERY: "f4dcaa", END: "edc999", CORNER: "f6d19c"}[key]
    ground(m, key, far, skin)
    if key in (BAKERY, END):
        timber_loft(m, key, far)
    else:
        lintels(m, key, far, skin)
    for y, h, w, d, col in (
        (3.107, 0.15, 6.373, 8.87, OAK),
        (3.245, 0.157, 6.433, 8.932, "deae73"),
        (6.097, 0.146, 6.34, 8.696, CUT),
    ):
        m.box((0, y, -4.24), (w, h, d), col)
    for s in BOTH:
        for q in BOTH:
            m.box((s * HALF, 3.172, -4.24 + q * 4.205), (0.248, 5.94, 0.222), OAK)
            if not far and (q > 0 or not entry):
                for i in range(5):
                    m.box(
                        (s * HALF, 0.59 + 0.489 * i, -4.24 + q * 4.205),
                        (0.343 if i % 2 else 0.379, 0.449, 0.33),
                        "deb989" if key != BRICK else "d39a63",
                    )
    if entry:
        moving_parts(m, key, far)
    return m

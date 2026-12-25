"""Riverside terraces. Front doors face +Z. A row starts at its −X end."""

from typing import NamedTuple

import thimblewick as t
from mesh import Mesh, V, X, Z, rot, tint
from shops import sash, shop_door
from streets import (
    badge,
    blind,
    brace,
    curve,
    flashing,
    palette,
    pitched,
    rake,
    round_door,
    threshold,
)
from thimblewick import (
    BOTH,
    CUT,
    GOLD,
    HONEY,
    IRON,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    panel,
)


class Terrace(NamedTuple):
    height: float
    stack: float
    plaster: str
    paint: str
    tiles: str
    feature: str
    width: float = 5.442


MODELS = {
    "tw-apricot-terrace-house": Terrace(11.07806, 1.753, "f4b881", "b3332c", "495c7c", "roses", 5.53),
    "tw-corner-terrace-house": Terrace(11.0048, -1.440, "e2946d", TEAL, "64526b", "bay", 5.926),
    "tw-cream-terrace-house": Terrace(11.132632, -1.382, "ffe1a5", "a52630", "b85229", "hood"),
    "tw-honey-terrace-house": Terrace(10.898384, -0.479, "ecab56", "a43126", "405878", "sun", 5.53),
    "tw-ochre-slate-terrace": Terrace(10.72737, -0.158, "e7a761", "99352b", "39536e", "rail"),
    "tw-ochre-tile-terrace": Terrace(10.324706, 1.664, "edb664", RED, "b94427", "herbs"),
    "tw-teal-door-terrace": Terrace(11.11483, -1.659, "e9aa62", "16615c", "3e526c", "arch"),
    "tw-teal-shutter-terrace": Terrace(11.245425, 0.831, "f4ba82", "197069", "455c7e", "awning", 5.53),
}


def states(key):
    return ("near", "distant", "start", "start-distant", "end", "end-distant")


def rail(m, x, y, w, far):
    """A shallow iron Juliet balcony with a turned oak top rail."""
    panel(m, x, y, 0.475, w + 0.168, 0.116, 0.53, CUT)
    for s in BOTH:
        u = x + s * (w / 2 - 0.042)
        panel(m, u, y + 0.632, 0.446, 0.075, 0.075, 0.469, IRON)
        panel(m, u, y + 0.328, 0.431, 0.07, 0.641, 0.073, IRON)
        m.beam(V(u, y - 0.302, 0.03), V(u, y - 0.043, 0.387), 0.081, 0.092, OAK, X)
        if not far:
            m.lathe(V(u, y + 0.665, 0.402), [(0.049, 0), (0.072, 0.075), (0.013, 0.156)], 6, GOLD)
    m.box((x, y + 0.635, 0.399), (w + 0.132, 0.108, 0.123), HONEY)
    for i in range(-3, 4):
        u = x + i * w / 8
        m.box((u, y + 0.31, 0.394), (0.042, 0.582, 0.042), IRON, skip="yY")
        if not far:
            m.box((u, y + 0.308, 0.421), (0.09, 0.09, 0.038), GOLD, R=rot(45, Z))


def shutters(m, x, y, w, h, paint, far, lit):
    """A pair of narrow folding leaves flanking the upstairs sash."""
    t.window(m, x, y, w, h, paint, far, "ffcc7b" if lit else "83b0bb", rows=2 if far else 3)
    if far:
        return
    a = min(0.31, 0.247 * w)
    for s in BOTH:
        u = x + s * (w / 2 + a / 2 + 0.035)
        for j in range(-2, 3):
            m.plane(V(u, y + j * 0.135, 0.103), a - 0.071, 0.078, tint(paint, 1.18))
        m.plane(V(u, y + h * 0.413, 0.104), a - 0.086, 0.077, tint(paint, 0.74))


def bay(m, x, paint, far):
    """Glazed front and two glazed returns on a stone seat."""
    for y, h, w, d, c in [
        (0.101, 0.178, 1.942, 0.558, STONE),
        (0.54, 0.776, 1.868, 0.524, paint),
        (0.932, 0.105, 2.097, 0.595, CUT),
        (2.392, 0.244, 2.018, 0.591, OAK),
    ]:
        panel(m, x, y, d, w, h, d + 0.03, c)
    for s in BOTH:
        panel(m, x + s * 0.86, 1.608, 0.53, 0.135, 1.63, 0.553, paint)
        cheek = Mesh()
        t.light(cheek, 0, 1.637, 0.045, 0.458, 1.325, "efb15a", 1, 2)
        m.put(cheek, V(x + s * 0.904, 0, 0.257), rot(s * 90))
    t.light(m, x, 1.637, 0.521, 1.652, 1.348, "ffd887", 3, 2)
    if not far:
        for i in (-1, 0, 1):
            panel(m, x + i * 0.55, 0.63, 0.55, 0.492, 0.431, 0.085, t.INK)
            panel(m, x + i * 0.55, 0.63, 0.576, 0.391, 0.314, 0.055, paint)
    blind(m, x, 2.38, 2.837, 0.88, paint, n=7, drop=0.314, far=far)


def front(m, c, foot, far):
    w = c.width
    f = c.feature
    x = w * 0.224
    a = -w * 0.195
    threshold(m, x, 1.18, 1.115 if f == "bay" else 0.749224, 0.126)
    if f in ("arch", "sun", "herbs"):
        round_door(m, x, 0.126, 0.976, 2.378, c.paint, far, stones=f == "arch", lattice=f != "sun")
        if f != "arch":
            badge(m, x, 2.681, 0.094, 0.146, c.paint)
    else:
        shop_door(m, x, 0.126, c.paint, far, 0.972, 1.942)
    lamp = {"arch": 2.225, "rail": 2.225, "bay": 0.302}.get(f, 0.214)
    t.lantern(m, lamp, 2.228, far)
    # Return the stone plinth to the door jambs, keeping the threshold clear.
    if f != "bay":
        panel(m, a, 0.379, 0.092, 2.289, 0.204, 0.112, STONE)
        if not far:
            t.course(
                m, a, 0.39, 0.113, 2.19, 0.18, 5, ["c5a182", "b79371", "dab88b", "bc9576", "d1b096", "c19e81"]
            )
    if f == "bay":
        bay(m, a, c.paint, far)
    else:
        t.light(m, a, 1.689, 0.126, 1.624, 1.578, "ffda81", 3, 2 if far else 3)
        panel(m, a, 0.851, 0.233, 1.874, 0.127, 0.249, CUT)
        panel(m, a, 2.519, 0.175, 1.904, 0.134, 0.188, OAK)
        if f in ("roses", "sun", "herbs"):
            colors = {"roses": [RED, "ec5c5b", "fff7d2"], "sun": ["ffe146", "f68b39"], "herbs": [LINEN, "f9c662"]}[
                f
            ]
            t.flowerbox(m, a, 0.61, 1.57, far, pots=f == "herbs", blooms=colors)
        if f in ("hood", "awning", "sun"):
            blind(m, a, 2.017, 2.786, 0.711, c.paint if f != "sun" else "e69327", n=7, drop=0.251, far=far)
        if f in ("rail", "arch"):
            for s in BOTH:
                u = a + s * 1.038
                panel(m, u, 1.678, 0.098, 0.351, 1.548, 0.128, c.paint)
                for k in BOTH:
                    panel(m, u, 1.678 + k * 0.47, 0.127, 0.338, 0.073, 0.084, IRON)
    if f in ("hood", "rail"):
        blind(m, x, 1.608, 2.821, 0.683, c.paint, n=5, drop=0.216, far=far, second=tint(c.paint, 1.15))
    for j in (-1, 0, 1):
        u = j * (w / 3 - 0.058)
        shutters(m, u, 4.574, 1.002, 1.56, c.paint, far, j != (-1 if f in ("rail", "bay", "sun") else 1))
        if j == 0 and f in ("bay", "rail", "hood"):
            rail(m, u, 3.464, 1.831, far)
        if f in ("roses", "awning", "arch") and (j == 0) == (f == "arch"):
            t.flowerbox(m, u, 3.464, 1.104, far, blooms=[RED, LINEN, "fbb53d"])
    # The four little braces are cut to suit the different eave heights.
    top = foot - 0.198
    panel(m, 0, 5.553, 0.121, w - 0.109, 0.117, 0.155, CUT)
    for j in (-3, -1, 1, 3):
        u = j * (w - 0.361) / 6
        panel(m, u, (top + 5.54) / 2, 0.105, 0.136, top - 5.54, 0.154, OAK)
        brace(m, (u, 5.569), (u - (0.57 if u > 0 else -0.57), top - 0.021))
    if f in ("arch", "sun", "bay", "awning"):
        badge(m, 0, (top + 5.608) / 2, 0.1, 0.204, c.paint)


def garden(m, c, foot, far):
    threshold(m, 0, 1.16, 0.6265)
    t.door(m, 0, 0.151, 1.016, 2.02, c.paint, far)
    for s in BOTH:
        x = s * c.width * 0.319
        sash(m, x, 1.614, 1.064, 1.316, None, far)
        if s == 1:
            t.flowerbox(m, x, 0.696, 1.05, far, blooms=["f78b30", LINEN])
    for i in (-1, 0, 1):
        sash(m, i * c.width * 0.318, 4.526, 1.143, 1.484, c.paint if not i else None, far, rows=2 if far else 3)
    for s in BOTH:
        x = s * (c.width * 0.5 - 0.042)
        brace(m, (x, 2.343), (x - s * 0.676, 3.017))
        brace(m, (x, foot - 0.937), (x - s * 0.691, foot - 0.191))


def gable(m, c, profile, foot, far, end, party):
    rake(m, profile, 3.405)
    if party:
        # Solid firebreak on the adjoining side. No glass looking into the next house.
        for x in (-1.64, 0, 1.64):
            panel(m, x, foot / 2, 0.072, 0.136, foot - 0.225, 0.097, CUT)
        return
    t.porthole(m, 0, foot + 0.767, 0.105, 0.467, far, c.feature not in ("bay", "rail"))
    for s in BOTH:
        brace(m, (s * 2.312, foot - 0.202), (s * 0.821, profile[-1][1] - 0.789))
        u = s * 1.626
        sash(m, u, 4.584, 1.286, 1.524, c.paint if end or c.feature == "bay" else None, far)
        brace(m, (s * 3.148, 3.964), (s * 2.591, 3.185))
        brace(m, (s * 3.149, 2.217), (s * 2.483, 2.98))
    panel(m, 0, (foot + 2.945) / 2, 0.107, 0.161, foot - 3.25, 0.147, OAK)
    if not far or end:
        box = Mesh()
        t.flowerbox(box, -1.626, 3.451, 1.259, far, blooms=[RED, LINEN, "eab546"])
        m.put(box, scale=(1, 1, 0.778))
    if end:
        # A ground-floor pair, a middle pier and the lane light under its lintel.
        for s in BOTH:
            shutters(m, s * 1.626, 1.667, 1.183, 1.409, c.paint, far, s > 0)
        panel(m, 0, 1.635, 0.098, 0.221, 2.942, 0.139, OAK)
        lamp = Mesh()
        t.lantern(lamp, 0, 2.336, far)
        m.put(lamp, scale=(1, 1, 0.741))
        for x in (-1.626, 1.626):
            badge(m, x, 5.893, 0.096, 0.189, c.paint)
    else:
        for s in BOTH:
            sash(m, s * 1.626, 1.62, 1.173, 1.399, c.paint if s > 0 else None, far)
        panel(m, 0, 1.627, 0.082, 0.199, 2.91, 0.123, CUT)
        badge(m, 0, 2.304, 0.136, 0.186, c.paint)


def build(key, state):
    c = MODELS[key]
    far = state.endswith("distant")
    corner = c.feature == "bay"
    w, d = c.width, 6.81
    cx, cz = (-0.19288, -0.24425) if corner else (0, -0.061362)
    half = 3.47088 if corner else w / 2 + 0.315
    profile = curve(3.95, c.height - 4.18, c.height - 1.47, 9)
    house = Mesh()
    foot = pitched(house, w, d, 2 * half, profile, palette(c.tiles), c.plaster, True, far, offset=-cx)
    for y, h, r, col in (
        (0.158, 0.316, 0.055, STONE),
        (3.081, 0.231, 0.133, OAK),
        (3.216, 0.078, 0.149, HONEY),
        (foot - 0.184, 0.212, 0.122, OAK),
    ):
        house.box((0, y, 0), (w + 2 * r, h, d + 2 * r), col)
    for s in BOTH:
        # Masonry piers finish the narrow spaces between the aligned frontages.
        reach = half - s * cx - w / 2
        for sign in BOTH:
            x = s * (w / 2 + (reach - 0.086) / 2)
            z = sign * (d / 2 - 0.11)
            house.box((x, foot / 2, z), (reach + 0.019, foot - 0.263, 0.349), OAK)
            house.box((x, 0.291, z), (reach + 0.076, 0.55, 0.453), STONE)
            house.box((x, 0.604, z), (reach + 0.048, 0.106, 0.421), CUT)
            if not far:
                for j in range(3):
                    block = V(x, 0.832 + 0.336 * j, z + sign * 0.083)
                    house.box(block, (reach + 0.084 - (j % 2) * 0.074, 0.312, 0.254), tint(STONE, 1.1 - j * 0.044))
                for y in (3.066, foot - 0.194):
                    house.box((x, y, z), (reach + 0.061, 0.298, 0.573), CUT)
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        if not angle:
            front(wall, c, foot, far)
        elif angle == 180:
            garden(wall, c, foot, far)
        else:
            left = angle < 0
            end = state.startswith("start" if left else "end")
            party = state.startswith("end" if left else "start")
            gable(wall, c, profile, foot, far, end, party)
        t.elevation(house, wall, angle, w / 2 if angle % 180 else d / 2)
    stack = c.stack - cx
    low = flashing(house, profile, stack, -0.608, 0.735, across=True)
    t.chimney(house, stack, -0.608, low, c.height - 0.45, 0.735, far, True)
    result = Mesh(ao=0.188)
    result.put(house, V(cx, 0, cz))
    return result

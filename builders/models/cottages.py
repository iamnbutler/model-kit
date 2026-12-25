"""Single-storey Thimblewick cottages. Rebuild with exteriors.py."""

from math import cos, sin
from typing import NamedTuple

import numpy as np
import thimblewick as t
from mesh import Mesh, V, X, Y, Z, rot
from streets import (
    badge,
    blind,
    brace,
    curve,
    flashing,
    palette,
    pitched,
    pot,
    rack,
    rake,
    round_door,
    threshold,
)
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    HONEY,
    LINEN,
    OAK,
    RED,
    TEAL,
    disc,
    panel,
    porthole,
    window,
)


class Cottage(NamedTuple):
    height: float
    plaster: str
    tiles: str
    paint: str
    feature: str


MODELS = {
    "tw-blue-gable-cottage": Cottage(5.571, "ffdfa4", "316182", "1d597b", "star"),
    "tw-plum-gable-cottage": Cottage(5.721, "f6bc9b", "704062", "623355", "plum"),
    "tw-red-gable-cottage": Cottage(5.071, "f8d289", "b73530", "aa2731", "cherry"),
    "tw-terracotta-gable-cottage": Cottage(5.001, "edbb95", "b94e25", "994627", "herbs"),
    "tw-blue-shutter-cottage": Cottage(4.691, "a4c79d", "416188", "244868", "dormer"),
    "tw-crimson-awning-cottage": Cottage(4.941, "f2b776", "ab3331", RED, "rose"),
    "tw-mint-awning-cottage": Cottage(4.641, "a1c9ae", "c45b2b", "b05a29", "mint"),
    "tw-potters-cottage": Cottage(5.141, "e6bc88", "19756d", TEAL, "pottery"),
}


def states(key):
    return [None]


def runner(m, x, y, length, turn, color):
    points = [V(x + 0.055 * sin(i * 1.86), y - 0.188 * (length - i), 0.147) for i in range(length)]
    points.extend(V(x + 0.173 * i * turn, y + 0.034 * sin(i * 1.6), 0.16) for i in range(5))
    t.vine(m, points, berry=color)


def rack_of_pots(m, x, y, w, count):
    panel(m, x, y, 0.348, w + 0.141, 0.083, 0.391, CUT)
    for s in BOTH:
        panel(m, x + s * (w * 0.33), y - 0.117, 0.219, 0.093, 0.171, 0.237, OAK)
    for i in range(count):
        a = x + w * ((i + 0.5) / count - 0.5)
        pot(
            m,
            V(a, y + 0.042, 0.178),
            [0.325, 0.42, 0.281][i % 3],
            min(0.143, w / (count * 2.15)),
            ["ad4e2d", "266b67", LINEN][i % 3],
            far=count > 3,
        )


def trellis(m, x, top, c):
    for dx in (-0.296, 0.296):
        panel(m, x + dx, (0.396 + top) / 2, 0.076, 0.069, top - 0.396, 0.121, CUT)
    for i in range(6):
        panel(m, x, 0.66 + i * (top - 0.78) / 5, 0.103, 0.856, 0.069, 0.068, HONEY)
    points = [V(x + 0.224 * cos(i * 0.872), 0.59 + i * (top - 0.64) / 12, 0.151) for i in range(13)]
    t.vine(m, points, berry=c)


BLOOMS = {
    "star": (LINEN, "ec6031", "ffc327"),
    "plum": ("ce4560", "ffe4e2", "ee6880"),
    "cherry": (RED, "ffdf89", RED),
    "herbs": ("e17833", "eeb633", LINEN),
    "dormer": ("ffbe27", "fff8da", "ffc03a"),
    "rose": ("a71931", "ff5b48", "b12931"),
    "mint": ("fff0a3", "f26438", "fff6d6"),
    "pottery": ("e85026", "faba31", LINEN),
}


def entry(m, c):
    stone = c.feature in ("herbs", "mint")
    round_door(
        m, 0, 0.149, 1.126, 2.26, c.paint, stones=stone, lattice=c.feature not in ("star", "rose", "dormer")
    )
    threshold(m, 0, 1.338, 0.456)
    for s in BOTH:
        x = s * 1.383
        window(m, x, 1.505, 0.783, 0.975, c.paint if c.feature in ("dormer", "cherry", "rose") else None)
        if c.feature == "pottery" and s == -1:
            rack_of_pots(m, x, 0.814, 1.022, 3)
        else:
            t.flowerbox(m, x, 0.744, 0.988, pots=c.feature == "herbs", blooms=BLOOMS[c.feature][::s])
            if c.feature != "herbs":
                for i in range(5):
                    # Bright leaves just over the lip, folded around a centre vein.
                    p = V(x + (i - 2) * 0.173, 0.907, 0.294)
                    q = p + V(0.081 * sin(i * 3.8 + s), 0.052 - 0.115 * (i % 2), 0.143)
                    r = (p + q) / 2 + Y * 0.067
                    for side in BOTH:
                        leaf = (p + q) * 0.5 + X * (0.078 * side)
                        col = ("598329", "89a933", "779730")[(i + side) % 3]
                        m.face([p, leaf, r], col, Y)
                        m.face([leaf, q, r], col, Z)
        if c.feature in ("pottery", "star"):
            panel(m, x, 0.731, 0.38, 1.065, 0.19, 0.052, c.paint)
            for j in range(-2, 3):
                m.plane(V(x + j * 0.192, 0.726, 0.397), 0.031, 0.169, LINEN)
    if c.feature not in ("dormer", "cherry", "rose"):
        t.lantern(m, 0.826, 1.865, False)
    if c.feature in ("plum", "star"):
        runner(m, -1.995, 2.586, 6, 1, "ae4773" if c.feature == "plum" else "f7694e")
    if c.feature == "plum":
        # A second runner twines around the two upper mullions.
        t.vine(m, [V(-0.611 + 0.061 * cos(i * 1.88), 2.834 + 0.162 * i, 0.153) for i in range(8)], berry="7e3062")
    if c.feature in ("rose", "mint", "pottery"):
        blind(m, 0, 4.236, 2.526, 0.728001, c.paint if c.feature != "mint" else "dd7530", 13, 0.289)


def loft(m, w, foot, profile, c, front):
    """Join the two rake boards above a differently lit loft at either end."""
    y = foot - 0.015
    high = profile[-1][1] - 0.214
    h = high - y
    rake(m, profile, w / 2 - 0.035)
    for s in BOTH:
        if c.feature not in ("plum", "star", "cherry"):
            brace(m, (s * w * 0.355, y - 0.053), (s * w * 0.188, y + h * 0.61), z=0.007)
    if not front and c.feature in ("star", "dormer", "rose", "cherry"):
        # A pigeon loft with timber landing shelf.
        span = min(0.771, 0.76 * h)
        for s in BOTH:
            disc(m, s * span * 0.287, y + h * 0.34, 0.112, span * 0.189, OAK)
            disc(m, s * span * 0.287, y + h * 0.34, 0.136, span * 0.119, "301c1c")
        panel(m, 0, y + h * 0.34 - span * 0.209, 0.258, span + 0.18, 0.077, 0.284, HONEY)
        panel(m, 0, y + 0.702 * h, 0.079, 0.138, 0.524 * h, 0.116, OAK)
    elif not front and c.feature in ("plum", "herbs"):
        window(m, 0, y + h * 0.315, 0.87, 0.39 * h, c.paint)
    elif c.feature in ("pottery", "mint"):
        # A small louvred drying vent with a brass-headed tie.
        r = min(0.32, h * 0.26)
        disc(m, 0, y + h * 0.403, 0.092, r, DARK)
        for i in range(-2, 3):
            panel(m, 0, y + h * 0.403 + i * r * 0.303, 0.139, r * (1.79 - 0.14 * i * i), 0.046, 0.069, CUT)
    else:
        r = min(0.402, h * 0.267)
        porthole(m, 0, y + h * 0.345, 0.125, r, False, c.feature in ("rose", "plum"))
        if c.feature == "star":
            badge(m, 0, y + 0.709 * h, 0.135, 0.182, c.paint)
            for s in BOTH:
                brace(m, (s * 0.564, y), (s * 1.16, y + 0.426 * h))
        if c.feature == "plum":
            for s in BOTH:
                panel(m, s * 0.603, y + 0.313 * h, 0.069, 0.095, h * 0.652, 0.111, CUT)
        if c.feature == "cherry":
            for s in BOTH:
                brace(m, (s * 0.62, y), (s * 1.362, y + 0.353 * h))
    for s in BOTH:
        t.stud(m, s * (w / 2 - 0.199), y - 0.072, 0.11, 0.047)


def dormer(m, paint):
    """A little roof over a glazed eyebrow, seated into the main slope."""
    cap = Mesh()
    # Cheeks run back into the roof. The visible front sits just inside the eave.
    cap.box((0, 3.057, -0.854), (1.198, 0.74, 1.708), t.LINEN, skip="zyY")
    attic = Mesh()
    t.gable(attic, 1.198, 3.427, 3.769, 1.708, cream=LINEN)
    cap.put(attic, -Z * 0.854)
    t.light(cap, 0, 3.18, 0.077, 0.948, 0.506, cols=3, rows=1)
    panel(cap, 0, 2.93, 0.157, 1.29, 0.099, 0.259, CUT)
    panel(cap, 0, 3.419, 0.141, 1.208, 0.07, 0.171, OAK)
    for s in BOTH:
        panel(cap, s * 0.558, 3.18, 0.096, 0.11, 0.562, 0.176, OAK)
    small = Mesh()
    t.roof(small, 2.086, curve(0.774, 3.431, 3.894, 4), palette("416188"))
    cap.put(small, -Z * 0.826)
    # Put the crest on the front of the fascia, clear of the overhang.
    badge(cap, 0, 3.785, 0.258, 0.091, paint)
    # A folded apron covers the joint below the sill and turns down over a tile.
    a, b = V(0, 2.937, -0.05), V(0, 2.733, 0.243)
    end = b - 0.155 * Y
    u = X * 0.624
    cap.face([a - u, b - u, b + u, a + u], t.IRON, Y)
    cap.face([b - u, b + u, end + u, end - u], "524956", Z)
    for side in BOTH:
        cap.face([a + side * u, b + side * u, end + side * u, a + side * u - 0.155 * Y], t.IRON, side * X)
    m.put(cap, V(0, 0, 1.846))


def back(m, c):
    if c.feature in ("plum", "rose", "pottery"):
        t.door(m, -1.054, 0.158, 1.015, 2.092, c.paint)
        threshold(m, -1.054, 1.17, 0.382, 0.159)
        window(m, 0.804, 1.603, 1.178, 1.003, c.paint)
        if c.feature == "pottery":
            rack_of_pots(m, 0.802, 0.89, 1.393, 4)
        else:
            rack(m, 0.823, 0.428, 1.584, 2)
    elif c.feature == "mint":
        window(m, -0.675, 1.538, 1.496, 1.045, c.paint)
        t.flowerbox(m, -0.675, 0.74, 1.43, pots=True)
        trellis(m, 1.175, 2.272, "f2af32")
    else:
        for s in BOTH:
            x = s * 1.082
            window(m, x, 1.525, 1.142, 1.04, c.paint)
            if s == 1 and c.feature == "herbs":
                t.flowerbox(m, x, 0.749, 1.175, True)
            else:
                brace(m, (s * 1.899, 0.391), (s * 0.49, 0.915))
        panel(m, 0, 1.511, 0.065, 0.141, 2.201, 0.107, OAK)
        badge(m, 0, 1.589, 0.126, 0.139, c.paint)


def cheek(m, c, s, foot):
    feature = c.feature
    if (feature, s) in (("plum", 1), ("mint", -1), ("cherry", 1), ("rose", -1)):
        trellis(m, -0.935, foot - 0.194, "bc4143" if feature == "rose" else "984876" if feature == "plum" else RED)
        window(m, 0.553, 1.515, 1.019, 1.168, c.paint)
        brace(m, (0.107, 0.386), (1.157, 0.873))
    elif feature == "cherry" and s == -1:
        window(m, -0.847, 1.545, 0.887, 1.118)
        # Small battened loft hatch and a dry place to stack the winter wood.
        t.boards(m, 0.556, 1.597, 0.089, 1.061, 1.181, c.paint, 5)
        for k in BOTH:
            panel(m, 0.556, 1.597 + k * 0.334, 0.127, 1.094, 0.091, 0.068, OAK)
            t.stud(m, 0.141, 1.597 + k * 0.334, 0.151)
        brace(m, (0.119, 1.243), (0.962, 1.939), OAK, 0.053, 0.082)
        rack(m, 0, 0.427, 2.199, 2)
    elif feature == "pottery" and s == -1:
        window(m, 0, 1.873, 1.727, 0.713, c.paint)
        rack_of_pots(m, 0, 1.106, 1.924, 6)
        rack_of_pots(m, 0, 0.553, 1.924, 5)
    else:
        logs = (s == -1 and feature in ("herbs", "plum", "star", "cherry")) or (
            s == 1 and feature in ("rose", "dormer")
        )
        if (feature, s) in (("star", 1), ("herbs", 1), ("dormer", -1)):
            for sign in BOTH:
                window(m, sign * 0.698, 1.559, 0.747, 1.087)
            panel(m, 0, 1.494, 0.065, 0.139, 2.135, 0.109, OAK)
        else:
            window(m, 0.098 * s, 1.56, 1.347, 1.044, c.paint)
        for j in BOTH:
            brace(m, (j * 1.55, foot - 0.754), (j * 1.11, foot - 0.088))
        if logs:
            rack(m, 0, 0.423, 1.643, 2)
        elif feature == "herbs":
            t.flowerbox(m, 0, 0.718, 1.781, True, True)
        else:
            panel(m, 0, 0.883, 0.052, 3.182, 0.122, 0.103, CUT)
            for j in BOTH:
                brace(m, (j * 1.404, 0.395), (j * 0.093, 0.843), OAK, 0.015, 0.094)


def build(key, state):
    c = MODELS[key]
    cross = "gable" not in key
    awning = cross and c.feature != "dormer"
    w, d = 4.31, 3.3
    half = 2.182461 if cross else 2.604439
    length = (5.073564 if cross else 4.243526) - 0.044
    peak = c.height - 0.651
    sweep = {"plum": 0.39, "star": 0.146, "pottery": 0.29}.get(c.feature, 0)
    eave = 2.59 if cross else 2.717 - (peak - 2.717) * 0.209 + sweep * 0.164
    profile = curve(half, eave, peak, 7 if cross else 9, sweep)
    m = Mesh(ao=0.155)
    rolled = c.feature in ("herbs", "mint")
    if rolled:
        # Roll tops project above the field tiles. Keep the outside eave line.
        dx = half
        dy = peak - eave
        profile = curve(half - 0.07 * dy / np.hypot(dx - 0.07 * dy / np.hypot(dx, dy), dy), eave, peak, 8)
    foot = pitched(m, w, d, length, profile, palette(c.tiles), c.plaster, cross, rolled=rolled)
    t.timber(m, w, foot - 0.028, d)
    for angle in (0, 90, 180, -90):
        gable = (angle in (90, -90)) == cross
        wall = Mesh()
        if angle == 0:
            entry(wall, c)
        elif angle == 180:
            back(wall, c)
        else:
            cheek(wall, c, angle // 90, foot)
        if gable:
            loft(wall, d if cross else w, foot, profile, c, angle in (0, -90))
        t.elevation(m, wall, angle, w / 2 if angle in (-90, 90) else d / 2)
    # Peg the open ridge ends, like the through pin on the toll house.
    for sign in BOTH:
        end = rot(90 if cross else 0) @ Z * sign
        p = Y * peak + end * (length / 2 - 0.028)
        m.cylinder(p - end * 0.058, p + end * 0.05, 0.06, t.GOLD, 8, caps=(False, True))
    if c.feature == "dormer":
        dormer(m, c.paint)
    twin = c.feature in ("pottery", "herbs")
    x, z = (-1.261, -0.773) if cross else (-1.068, -0.457)
    width = 0.612 if twin else 0.488
    flare = flashing(m, profile, x, z, width, cross)
    t.chimney(m, x, z, flare, c.height - (0.45 if twin else 0.018), width, twin=twin)
    return Mesh(ao=0.155).put(m, -0.09777 * Z) if awning else m

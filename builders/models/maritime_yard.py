"""Dock furniture and quays from World Kit 1.7.0 by iamnbutler, CC0.
python builders/models/maritime_yard.py WORLD_KIT/export -o _work/yard

Names after the first in each group are aligned states. Long piers, hawsers
and the launching ways also expose the component pieces for changing length.
"""

import argparse
import sys
from math import cos, pi, sin
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import itertools

import numpy as np
from maritime import refit, write
from mesh import Mesh, O, Paint, V, X, Y, Z, rot, tint, uvbox
from shipwright import ASH, RED, TAR
from thimblewick import CLAY, CUT, DARK, GOLD, HONEY, IRON, OAK, TEAL, roof

STOCK = {
    "quay-crane": {"hoisting": "crane_quay_a"},
    "harbour-derrick": {"outboard": "crane_derrick_a", "inboard": "crane_derrick_b"},
    "dock-span": {"whole": "dock_span_a", "broken": "dock_span_b"},
    "dock-end": {"end": "dock_end_a"},
    "dock-junction": {"junction": "dock_junction_a"},
    "stilt-deck": {"plain": "dock_stilt_deck_a", "ladder": "dock_stilt_deck_edge_a"},
    "dock-post": {"post": "dock_post_a"},
    "mooring-dolphin": {"lashed": "dock_dolphin_a", "single": "dock_dolphin_b"},
    "dock-rope-rail": {"span": "dock_rail_rope_a", "end": "dock_rail_rope_end_a"},
    "quay-fence": {
        "span": "fence_bollard_chain_a",
        "short": "fence_bollard_chain_short_a",
        "corner": "fence_bollard_chain_corner_a",
        "end": "fence_bollard_chain_end_a",
    },
    "quay-bollard": {"bare": "bollard_b", "roped": "bollard_a", "timber": "bollard_c"},
    "stone-bollard": {
        "dressed": "bollard_square_a",
        "weathered": "bollard_square_b",
        "cannon": "bollard_square_c",
    },
    "bollard-chain": {"chain": "bollard_square_chain_a"},
    "harbour-capstan": {"bars": "capstan_a"},
    "stock-anchor": {"stocked": "anchor_a"},
    "unfinished-anchor": {"upright": "anchor_b"},
    "anchor-chain": {"heap": "chain_heap_a"},
    "ship-gangway": {"foot": "gangway_a", "freight": "gangway_b"},
    "pile-pier": {"pier": "pier_pile_a"},
    "pier-bay": {"span": "pier_pile_mid_a", "land": "pier_pile_l"},
    "pier-head": {"landing": "pier_pile_r"},
    "pier-abutment": {"abutment": "dock_abutment_a"},
    "mooring-hawser": {"complete": "rope_mooring_a"},
    "hawser-eye": {"eye": "rope_mooring_l"},
    "hawser-span": {"plain": "rope_mooring_mid_a", "guarded": "rope_mooring_mid_b"},
    "hawser-fairlead": {"head": "rope_mooring_r"},
    "salvaged-timber": {"stack": "timber_salvage_a", "loose": "timber_salvage_b"},
    "rope-coil": {"coil": "rope_coil_a"},
    "launching-slip": {"single": "slipway_a"},
    "slipway-bay": {"plain": "slipway_mid_a", "staging": "slipway_mid_b"},
    "slipway-end": {"left": "slipway_l", "right": "slipway_r"},
    "boat-cradle": {"cradle": "slipway_cradle_a"},
    "granite-quay": {
        "plain": "edge_quay_h18_mid_a",
        "mooring": "edge_quay_h18_mid_b",
        "culvert": "edge_quay_h18_mid_culvert_a",
        "steps": "step_quay_h18_a",
        "left": "edge_quay_h18_l",
        "right": "edge_quay_h18_r",
    },
    "granite-quay-corner": {"inside": "edge_quay_h18_corner_in_a", "outside": "edge_quay_h18_corner_out_a"},
    "low-quay": {
        "plain": "edge_quay_a",
        "mooring": "edge_quay_b",
        "steps": "step_quay_a",
        "short": "edge_quay_short_a",
    },
    "low-quay-corner": {"corner": "edge_quay_corner_a"},
    "river-outfall": {"sill": "river_mouth_quay_a"},
    "creels": {"pair": "creels_a"},
    "net-rack": {"drying": "net_rack_a"},
    "fishing-net": {"heap": "net_heap_a"},
}

STONE = {
    "stone": "8a7773",
    "stone.001": "c1a58a",
    "stone.301": "ad9078",
    "stone.212": "746467",
    "stone.216": "b49c87",
    "stone.217": "675962",
    "dirt.207": "676337",
    "grass.201": "69814d",
}
FIBRE = {"bone.209": "eab26b", "bone.105": "f2c486", "dirt.301": "d69b56", "wood.302": "c47d39"}


def rim(m, p, r, y, c=GOLD, h=0.045):
    m.cylinder(p + Y * y, p + Y * (y + h), r, c, 10)


def post(m, p, r, h):
    for y, c, w in [(h - 0.185, IRON, 0.074), (h - 0.095, TEAL, 0.069), (h - 0.026, GOLD, 0.025)]:
        rim(m, p, r, y, c, w)


def davit(m):
    # Sling the original crate under the hoist, clear of the water.
    for q in (-1, 1):
        for r in (-1, 1):
            m.cylinder((q * 0.21, 0.855, -1.7 + r * 0.21), (0, 1.135, -1.68), 0.014, ASH, 5)
        m.box((q * 0.148, 0.691, -1.70), (0.032, 0.443, 0.467), TEAL)
        m.box((q * 0.19, 0.986, 0.18), (0.09, 0.27, 0.505), CUT, b=0.026)
        m.cylinder((q * 0.279, 1, 0.30), (q * 0.314, 1, 0.30), 0.082, GOLD, 8)
        m.cylinder((q * 0.045, 2.792, -1.68), (q * 0.086, 2.792, -1.68), 0.058, GOLD, 8)
    m.pipe([(0, 1.25, -1.68), (0, 1.14, -1.68), (0, 1.108, -1.744), (0, 1.177, -1.793)], 0.022, IRON)
    for y, c in [(0.33, IRON), (0.462, GOLD), (1.48, IRON), (2.39, TEAL), (2.565, GOLD), (2.895, IRON)]:
        m.box((0, y, 0), (0.28, 0.083, 0.28), c, b=0.018)
    for x in np.arange(-0.126, 0.142, 0.046):
        m.cylinder((x - 0.022, 1, 0.30), (x + 0.022, 1, 0.30), 0.138, ASH, 9)
    for q in (-1, 1):
        for x in (-0.291, 0.291):
            rim(m, V(x, 0, 0.291 * q), 0.039, 0.296, IRON, 0.037)


def netstand():
    """Open mesh over a crossbar. Both hems follow the sag of the net."""
    m = Mesh(ao=0.105)
    for x in (-1, 1):
        m.box((x, 0.85, 0), (0.132, 1.7, 0.132), CUT, b=0.014)
        m.box((x, 0.045, 0), (0.195, 0.09, 0.74), OAK, b=0.024)
        for y, c in [(1.478, TEAL), (1.55, GOLD), (0.166, IRON)]:
            m.box((x, y, 0), (0.157, 0.064, 0.157), c)
    m.box((0, 1.64, 0), (2.22, 0.112, 0.102), HONEY)
    for q in (-1, 1):

        def at(i, j, q=q):
            u = (i + 0.5 * (j % 2)) / 12
            v = j / 6
            return V((u - 0.5) * 1.8, 1.696 - (1.285 - 0.17 * (u * 2 - 1) ** 2) * v, q * (0.047 + 0.258 * v))

        for i in range(12):
            for step in (0, 1):
                m.pipe(
                    [at(i + step * (1 - j % 2), j) for j in range(7)],
                    0.009,
                    ASH if step else CUT,
                    3,
                    smooth=False,
                )
        m.pipe([at(i, 6) for i in range(13)], 0.018, OAK, 5)
        for i in (2, 5, 7, 10):
            m.lathe(
                at(i, 6),
                [(0.041, -0.068), (0.073, -0.036), (0.072, 0.032), (0.036, 0.068)],
                7,
                RED if i % 2 else GOLD,
            )
    return m


def ropewalk(src):
    m = Mesh(ao=0.22, both=True)
    for i, key in enumerate(["l", "mid_a", "mid_b", "mid_a", "r"]):
        piece = refit(
            src, "ropewalk_" + key, omit=("roof",), palette=STONE | FIBRE | {"wood.001": TEAL, "wood": CUT}
        )
        m.put(piece, X * (i - 2) * 2.5)
    # A continuous Thimblewick tiled roof over the five joined bays.
    cap = Mesh()
    roof(cap, 13.08, [(1.49 * (1 - f), 2.021 + 0.916 * f) for f in np.linspace(0, 1, 6)], CLAY)
    m.put(cap, O, rot(90))
    for q in (-1, 1):
        m.box((0, 1.885, q * 1.416), (12.88, 0.122, 0.105), TEAL)
        for x in np.arange(-6, 6.1, 1.2):
            m.cylinder((x, 1.885, q * 1.446), (x, 1.885, q * 1.487), 0.032, GOLD, 6)
    return m


def quay(key):
    """Low waterside blocks with a separately bonded coping and blue tide line."""
    m = Mesh(ao=0.141)
    size = 1.25 if "short" in key else 2.5
    for level, (y, h, c) in enumerate(
        [
            (-0.492, 0.216, "796768"),
            (-0.285, 0.198, "706263"),
            (-0.104, 0.16, "b09b8a"),
            (0.018, 0.084, "d8b99a"),
        ]
    ):
        n = (2 if size < 2 else 4) + level % 2
        depth = 0.48 if level == 3 else 0.46
        for j in range(n):
            m.box(
                (-size / 2 + (j + 0.5) * size / n, y, depth / 2 - 0.4),
                (size / n - 0.003, h, depth),
                tint(c, 0.96 + 0.07 * cos(j * 4 + level)),
                b=0.017 if level == 3 else 0,
            )
    if key == "edge_quay_b":
        m.lathe(
            (0.642, 0.059, -0.14),
            [(0.184, 0), (0.181, 0.054), (0.131, 0.082), (0.131, 0.324), (0.176, 0.34), (0.174, 0.412)],
            8,
            IRON,
        )
        rim(m, 0.642 * X - 0.14 * Z, 0.144, 0.333, GOLD)
        for x in (-0.88, -0.337):
            m.cylinder((x, -0.58, 0.134), (x, 0.092, 0.134), 0.035, IRON, 7)
            for y in (-0.48, 0.012):
                m.cylinder((x, y, 0.012), (x, y, 0.13), 0.041, OAK)
        for y in (-0.525, -0.342, -0.159, 0.024):
            m.cylinder((-0.88, y, 0.134), (-0.337, y, 0.134), 0.029, ASH, 6)
    return m


def beach():
    """Tidal mud below the launching ways. The smooth edge meets the quay at −Z."""
    m = Mesh(ao=0.083)
    half = 4.375
    profile = [
        (-3.75, 0, "ba9470"),
        (-0.8, 0, "c7a07a"),
        (1.65, 0, "b78e6a"),
        (2.48, -0.06225, "9c795e"),
        (3.01, -0.102, "8f7060"),
        (3.75, -0.1575, "765a51"),
    ]
    for a, b in itertools.pairwise(profile):
        for q in (-1, 1):
            m.face(
                [V(q * half, y, z) for z, y in [(a[0], a[1]), (b[0], b[1]), (b[0], -0.75), (a[0], -0.75)]],
                "93705c",
                q * X,
            )
        for j in range(8):
            u, v = half * (j / 4 - 1), half * ((j + 1) / 4 - 1)
            m.face(
                [V(x, y, z) for (z, y, c), x in [(a, u), (a, v), (b, v), (b, u)]],
                [tint(row[2], 0.99 + 0.023 * cos(j * 5)) for row in (a, a, b, b)],
                Y,
            )
    for q, (z, y, c) in [(-1, profile[0]), (1, profile[-1])]:
        m.face(
            [V(x, h, z) for x, h in [(-half, y), (half, y), (half, -0.75), (-half, -0.75)]], "906d59", q * Z
        )
    m.plane((0, -0.75, 0), 2 * half, 7.5, "705248", -Y)
    for i in range(23):
        x = 3.96 * sin(i * 3.91)
        z = 2.19 + 1.28 * (0.5 + 0.5 * cos(9 * i))
        h = np.interp(z, *np.array([v[:2] for v in profile]).T)
        r = 0.047 + 0.033 * cos(i * 5)
        m.lathe(
            (x, h, z),
            [(r, -r * 0.39), (r * 0.91, r * 0.31), (r * 0.56, r * 0.56)],
            5,
            "75615c" if i % 2 else "aa8670",
        )
    return m


def surface(high):
    """Paint the joints so a long run costs just two solids per bay."""
    sheet = Paint(224, 544)
    sheet.fill((12, 12, 212, 532), "88736a")
    for i in range(8):
        offset = 32 * (i % 2)
        for j in range(-(i % 2), 3):
            x, y = 16 + 64 * j + offset, 16 + 64 * i
            a, b = max(16, x) + 0.56, min(208, x + 64) - 0.56
            c = tint("c5af98", 0.97 + 0.05 * cos(i * 3 + j * 2))
            sheet.fill((a, y + 0.54, b, y + 63.46), c)
            sheet.line([(a + 1, y + 62), (a + 1, y + 1.5), (b - 2, y + 1.5)], tint(c, 1.116), 1.6)
            sheet.line([(b - 1, y + 4), (b - 1, y + 62), (a + 2, y + 62)], tint(c, 0.903), 1.3)
            if (i + 3 * j) % 5 == 0:
                sheet.poly([(a, y), (a + 6, y), (a + 2, y + 2), (a, y + 5)], "917d70")
            for k in range(4):
                u = a + (b - a) * (0.5 + 0.36 * cos(i + j * 12 + k * 3.1))
                v = y + 32 + 24 * sin(4 * i + j + k * 12)
                sheet.line([(u, v), (u + 2 + k, v + 1)], tint(c, 0.912), 1.43)
    m = Mesh(paint=sheet)
    d, h = (6.5, 2.25) if high else (7.1, 0.6)
    m.box((0, -(h + 0.06) / 2, 0), (2.5, h - 0.06, d), "927f76", skip="Y")
    lip = 0.45 if high else 0
    m.box(
        (0, -0.03, lip / 2),
        (2.5, 0.06, d + lip),
        "ffffff",
        uvs={"Y": uvbox(16, 16, 192, 512)},
        tones=dict.fromkeys("yXxZz", "b79b84"),
    )
    return m


def water():
    """Quiet water over a deep green return. Positive Z meets the low wall."""
    sheet = Paint(512, 480)
    sheet.grad((0, 12, 512, 434), "286276", "408f8c")
    rng = np.random.default_rng(444)
    for i in range(220):
        x, y = rng.uniform([0, 18], [512, 418])
        r = rng.uniform(3, 24)
        c = "76b7af" if i % 4 == 0 else "478f94" if i % 3 else "377885"
        if not i % 11:
            c = "c3e4ce"
        for shift in (-480, 0, 480):
            a = x + shift
            sheet.poly([(a - r, y), (a + 2, y - 1.6), (a + r, y - 0.4), (a + 0.38 * r, y + 0.7)], c)
    sheet.grad((0, 435, 512, 479), "438d8b", "1f4256")
    m = Mesh(paint=sheet, rough=0.54)
    trim = dict.fromkeys("XxZz", uvbox(16, 437, 480, 39))
    m.box(
        (0, -0.455, 0),
        (8.75, 0.31, 7.5),
        "ffffff",
        tones={"y": "203f4c"},
        uvs={"Y": uvbox(16, 16, 480, 408), **trim},
    )
    return m


def heap():
    """A gathered net with a crossed cord lattice and cork floats."""
    m = Mesh(ao=0.092)
    m.lathe(O, [(0.514, 0.0), (0.553, 0.087), (0.38, 0.279), (0.127, 0.417)], 12, "98704e")
    for i in range(14):
        a = i * pi / 7

        def point(r, h, v=0, a=a):
            return V(r * cos(a + v), h, r * sin(a + v))

        for q in (-1, 1):
            m.pipe(
                [
                    point(0.545, 0.023),
                    point(0.555, 0.104, 0.11 * q),
                    point(0.389, 0.285, 0.354 * q),
                    point(0.114, 0.429, 0.739 * q),
                ],
                0.013,
                ASH,
                4,
            )
        if i % 2:
            m.lathe(
                point(0.498, 0.173),
                [(0.034, -0.078), (0.083, -0.031), (0.082, 0.034), (0.034, 0.078)],
                7,
                RED if i % 4 == 1 else GOLD,
            )
    rim(m, O, 0.122, 0.409, TEAL, 0.04)
    return m


def hawser(key):
    """Round the rope section and serve the splices. All seams lie at Y zero."""
    if key == "rope_mooring_a":
        m = Mesh(ao=0.081)
        for k, z in [("l", -0.625), ("mid_a", -2.5), ("r", -5)]:
            m.put(hawser("rope_mooring_" + k), Z * z)
        return m
    m = Mesh(ao=0.081)
    if key.endswith("_l"):
        m.pipe(
            [
                V(0.215 * cos(a), 0, 0.625 + 0.215 * sin(a))
                for a in np.linspace(0, 2 * pi, 16, endpoint=False)
            ],
            0.04,
            ASH,
            8,
            closed=True,
        )
        for q in (-1, 1):
            m.cylinder((0.168 * q, 0, 0.487), (0.024 * q, -0.03, -0.005), 0.04, ASH, 8)
        m.pipe([(0, -0.03, 0.017), (0, -0.04, -0.215), (0, 0, -0.625)], 0.041, ASH, 8)
        for i in range(8):
            a = V(0, -0.031 - i * 0.001, 0.034 - 0.029 * i)
            m.cylinder(a, a - 0.03 * Z, 0.066, TEAL if i in (0, 1, 6, 7) else OAK, 8)
    elif key.endswith("_r"):
        path = [V(0, 1.8 * t * t - 0.24 * t * (1 - t), 1.25 - 2.5 * t) for t in np.linspace(0, 1, 14)]
        m.pipe([*path, (0, 1.821, -1.38), (0, 1.747, -1.468), (0, 1.55, -1.512)], 0.041, ASH, 8)
        m.box((0, 1.73, -1.25), (0.32, 0.063, 0.212), IRON, b=0.017)
        for q in (-1, 1):
            rim(m, V(q * 0.123, 0, -1.25), 0.048, 1.748, IRON, 0.156)
            rim(m, V(q * 0.123, 0, -1.25), 0.056, 1.873, GOLD, 0.041)
    else:
        m.pipe([V(0, -0.4 * t * (1 - t), 1.25 - 2.5 * t) for t in np.linspace(0, 1, 17)], 0.041, ASH, 8)
        if key.endswith("_b"):
            m.lathe((0, -0.096, -0.25), [(0.052, -0.12), (0.24, 0), (0.24, 0.025)], 12, "708399", axis=-Z)
            m.cylinder((0, -0.096, -0.248), (0, -0.096, -0.277), 0.246, GOLD, 12)
    return m


def line_coil():
    m = Mesh(ao=0.069)
    path = [V(0.259 * cos(t), 0.031 + t * 0.00796, 0.259 * sin(t)) for t in np.linspace(0, 8 * pi, 85)]
    m.pipe(path, 0.029, ASH, 7)
    for q in (-1, 1):
        for z in (-0.031, 0.006, 0.043):
            m.pipe(
                [
                    V(q * 0.259 + 0.055 * cos(a), 0.131 + 0.126 * sin(a), z)
                    for a in np.linspace(0, 2 * pi, 14, endpoint=False)
                ],
                0.021,
                TEAL,
                5,
                closed=True,
            )
    return m


def piling_bands(m):
    """Add rivets to the existing joist positions under the landing boards."""
    for z in (-0.938, 0, 0.938):
        for x in np.linspace(-1.1458, 1.1458, 12):
            rim(m, V(x, 0, z), 0.017, -0.006, IRON, 0.011)


def seat(key, stock, points):
    """Correct contact surfaces before calculating the normals and washes."""
    _x, y, z = points.transpose(2, 0, 1)
    if "quay_h18" in key and stock in ("pine", "dirt.207"):
        # Extend the back of the wrack through the irregular granite face.
        z[(z > 0.039) & (z < 0.047)] = -0.004
    if key.startswith("slipway_") and stock in ("dirt.204", "steel.201"):
        # Rake the mud and chips to the same grade as the beach.
        y[:] -= 0.075 * np.maximum(0, z - 5.4)
    if key == "slipway_cradle_a" and stock == "wood.001":
        y[y < 0.79] -= 0.006
    if key in ("timber_salvage_a", "anchor_b"):
        np.maximum(y, 0, out=y)


def furniture(src, key):
    if key == "step_quay_a":
        m = quay("edge_quay_a")
        for i in range(4):
            h = 0.48 - 0.15 * i
            m.box(
                (-0.95 + 0.60 * i, -0.60 + h / 2, 0.53),
                (0.599, h, 0.941),
                tint("ad9585", 1 - 0.113 * i),
                b=0.013,
            )
        m.box((0.30, -0.4, 1.079), (1.899, 0.4, 0.16), "89716a", b=0.015)
        m.box((-0.95, -0.27, 1.079), (0.598, 0.66, 0.16), "b69c84", b=0.014)
        return m
    if key == "edge_quay_corner_a":
        m = Mesh(ao=0.101)
        for h, y, c in [(0.218, -0.491, "776467"), (0.191, -0.286, "857478"), (0.164, -0.107, "b29986")]:
            m.box((-0.2, y, 0.20), (0.441, h, 0.441), c, b=0.015)
        m.box((-0.17, 0.017, 0.17), (0.5, 0.086, 0.5), "d4b599", b=0.02)
        return m
    if key == "rope_coil_a":
        return line_coil()
    if key.startswith("rope_mooring"):
        return hawser(key)
    if key == "net_heap_a":
        return heap()
    if key == "net_rack_a":
        return netstand()
    if key in ("edge_quay_a", "edge_quay_b", "edge_quay_short_a"):
        return quay(key)
    palette = STONE | FIBRE
    if key.startswith(("dock_", "pier_pile", "gangway")):
        palette.update({"wood": OAK, "wood.001": "c2814f"})

    if key.startswith("slipway"):
        palette.update({"wood.001": DARK, "ink.201": TAR, "steel.201": TEAL})
    if key.startswith("timber_salvage"):
        palette.update({"ink": "573e37", "ink.301": "55403b", "stone.302": "996952"})
    if key.startswith("crane_"):
        palette.update({"wood": CUT, "wood.001": HONEY, "wood.601": TEAL})

    def paint(stock, p, span, col):
        _x, y, z = p
        if stock == "wood" and key.startswith(("pier_pile", "dock_")):
            if y < -0.24:
                return "493b3c"
            if y > 0.63 and span[1] < 0.14:
                return TEAL
        if stock == "stone.216" and y > 1.41:
            return "d7b798"
        if stock == "wood" and key.startswith("gangway") and y > 0.52 and span[1] > 0.68:
            return TEAL
        if stock == "wood" and "crane_derrick" in key and y > 4.62 and span[1] < 0.44:
            return RED
        if key == "crane_quay_a" and stock == "wood" and y > 1.39 and z < -1.6:
            return ASH
        if stock == "steel" and key.startswith("bollard") and y > 0.48 and span[1] < 0.118:
            return "b17945"
        return col

    m = refit(src, key, palette=palette, paint=paint, radius=0.134, fit=seat)
    if key == "edge_quay_h18_corner_in_a":
        for i in range(5):
            y = -0.534 + i * 0.428
            shade = tint("766569" if i < 2 else "ac9280", 0.91 + 0.074 * sin(i * 4))
            m.box((-0.52, y, -0.006), (0.962, 0.415, 0.039), shade, b=0.009)
            m.box((0.006, y, 0.52), (0.039, 0.411, 0.963), shade, b=0.009)
    elif key == "crane_quay_a":
        for p, *_ in m.faces:
            if p[:, 2].max() < -1.4 and p[:, 1].max() < 0.5:
                p[:, 1] += 0.479
        davit(m)
    elif key.startswith("dock_span") or key == "dock_end_a":
        n = 6 if key == "dock_end_a" else 12
        for i in range(n):
            if key == "dock_span_b" and i == 7:
                continue
            for q in (-1, 1):
                x = (i + 0.5 - n / 2) * 2.5 / 12
                m.cylinder((x, 0.194, q * 0.714), (x, 0.205, q * 0.714), 0.021, IRON, 5, caps=(False, True))
        for q in (-1, 1):
            x = -1.15 if n == 12 else -0.52
            m.box((x, -0.103, q * 0.8), (0.18, 0.091, 0.18), TEAL)
            if n == 6:
                post(m, V(0.53, 0, 0.8 * q), 0.119, 0.85)
                m.box((0.626, 0.158, q * 0.27), (0.116, 0.035, 0.073), IRON)
    elif key == "dock_post_a":
        post(m, O, 0.131, 1)
        rim(m, O, 0.113, -0.387, TAR, 0.219)
    elif key.startswith("dock_rail"):
        x = 0.075 if "end" in key else -1.175
        for y, c in ((0.12, IRON), (0.86, TEAL), (0.97, GOLD)):
            m.box((x, y, 0.1), (0.168, 0.052, 0.17), c)
    elif key in ("bollard_square_a", "bollard_square_b"):
        for q in (-1, 1):
            m.pipe(
                [
                    V(0.188 * q + 0.072 * cos(a), 0.601 + 0.084 * sin(a), 0)
                    for a in np.linspace(0, 2 * pi, 10, endpoint=False)
                ],
                0.016,
                IRON,
                6,
                closed=True,
            )
    elif key.startswith("bollard_") and "square" not in key:
        for i in range(6):
            a = i * pi / 3
            rim(m, V(0.146 * cos(a), 0, 0.146 * sin(a)), 0.022, 0.04, GOLD, 0.047)
        if key.endswith("_c"):
            rim(m, O, 0.154, 0.565, TEAL, 0.059)
    elif key == "capstan_a":
        rim(m, O, 0.207, 1.062, TEAL, 0.055)
        rim(m, O, 0.081, 1.108, GOLD)
    elif key == "creels_a":
        for x, y, z, angle in [(0, 0, 0, 0), (0.75, 0.295, -0.1, 20)]:
            for j in range(-3, 4):
                m.pipe(
                    [
                        V(x, y, z) + rot(angle) @ V(j * 0.089, 0.225 * sin(a), 0.225 * cos(a))
                        for a in np.linspace(0, pi, 9)
                    ],
                    0.013,
                    DARK if j % 3 == 0 else ASH,
                    4,
                )
    elif key.startswith("dock_stilt_deck"):
        piling_bands(m)
        if "edge" in key:
            for q in (-1, 1):
                m.box((q * 0.274, 0.018, 1.252), (0.092, 0.084, 0.181), IRON)
                m.box((q * 0.274, 0.288, 1.298), (0.083, 0.043, 0.098), GOLD)
    elif key.startswith("dock_junction"):
        for x in np.linspace(-1.1458, 1.1458, 12):
            for z in (-0.854, 0.854):
                rim(m, V(x, 0, z), 0.022, 0.193, IRON, 0.011)

    elif key.startswith("fence_bollard"):
        x = -0.15 if "corner" in key else 0.15 if "end" in key else -0.475 if "short" in key else -1.10
        for h, c in [(0.091, IRON), (0.488, TEAL), (0.808, GOLD)]:
            m.box((x, h, 0.15), (0.319, 0.044, 0.319), c, b=0.018)
    elif key == "anchor_a":
        for x in (-0.91, -0.64, 0.64, 0.91):
            m.cylinder((x, 0.164, 0.455), (x, 0.338, 0.455), 0.039, GOLD, 7)
    elif key.startswith("crane_derrick"):
        # Crimp the four slings into a ferrule below the hook.
        at = -4.67 * Z if key.endswith("_a") else 4.67 * X
        rim(m, at, 0.125, 3.61, IRON, 0.17)
        rim(m, at, 0.131, 3.705, GOLD, 0.056)
        for q in (-1, 1):
            for r in (-1, 1):
                rim(m, V(q * 1.21, 0, r * 1.21), 0.072, 0.569, IRON, 0.079)
    elif key == "timber_salvage_a":
        # Lay the short frame on two bearers across the upper planks.
        for x in (-0.953, 0.896):
            m.box((x, 0.477, 0.022), (0.108, 0.046, 0.252), CUT)
    elif key == "river_mouth_quay_a":
        m.box((0, -0.38, -2.923), (5, 0.44, 4.154), "327b83", tones={"Y": "498f9a"})
        m.box((0, -0.449, -0.23), (5, 0.302, 0.532), "286570", tones={"Y": "46939a"})
        m.box((0, -0.144, -0.688), (5, 0.032, 0.304), "509ca3")
    elif key == "slipway_cradle_a":
        for q in (-1, 1):
            m.box((q * 0.41, 0.511, 1.298), (0.096, 0.091, 0.096), IRON)
            m.cylinder((q * 0.41, 0.512, 1.275), (q * 0.41, 0.512, 1.349), 0.032, GOLD, 7)
        for z in (1.55, 2.9, 4.25):
            for q in (-1, 1):
                m.box((q * 0.586, 1.389, z), (0.312, 0.112, 0.222), TEAL, R=rot(q * 26, Z))
                m.cylinder((q * 0.579, 1.311, z - 0.101), (q * 0.579, 1.311, z + 0.101), 0.028, GOLD, 6)
            m.box((0, 0.899, z), (0.325, 0.055, 0.234), OAK)
    if key in ("anchor_a", "anchor_b", "chain_heap_a", "timber_salvage_a", "timber_salvage_b", "capstan_a"):
        foot = min(p[:, 1].min() for p, *_ in m.faces)
        for p, *_ in m.faces:
            p[:, 1] -= foot
    return m


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("src", type=Path)
    cli.add_argument("-o", type=Path, required=True)
    args = cli.parse_args()
    for key, states in STOCK.items():
        for i, (state, name) in enumerate(states.items()):
            write(args.o, key + ("/states/" + state if i else ""), furniture(args.src, name))
    write(args.o, "slipway-beach", beach())
    write(args.o, "ropewalk", ropewalk(args.src))
    write(args.o, "quay-paving", surface(False))
    write(args.o, "quay-paving/states/high", surface(True))
    write(args.o, "harbour-water", water())

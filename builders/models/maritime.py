"""The landmark fleet. World Kit 1.7.0 by iamnbutler, CC0.
Run python builders/models/maritime.py WORLD_KIT/export -o _work/fleet
with the builders dependencies. Source GLBs are needed only at build time.
Station tables and the wreck transforms follow World Kit families/landmarks.
"""

import argparse
import json
import struct
import sys
from itertools import pairwise
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import numpy as np
from mesh import Mesh, V, X, Y, Z, rot, tint, unit
from shipwright import ASH, BLUE, LINEN, RED, TAR, pennant, write
from thimblewick import CUT, DARK, GOLD, HONEY, IRON, LIGHT, OAK, TEAL

STOCK = {
    "wood": HONEY,
    "wood.001": "934f32",
    "wood.601": "46333a",
    "ink": "2c2330",
    "bone": LINEN,
    "dirt": "b88e61",
    "dirt.301": "d5a35d",
    "dirt.302": "804735",
    "dirt.304": "af8568",
    "red": RED,
    "blue": BLUE,
    "gold": GOLD,
    "pine": "386253",
    "glow": "ffca57",
    "steel": "474051",
    "grass": "6e8942",
    "stone": "998887",
    "stone.001": "c7ae93",
    "stone.302": "887779",
    "stone.502": "6c5a60",
    "autumn": "d76f39",
    "roof": "903c35",
    "shallows": "41898d",
}


def faces(path):
    """Read just the untransformed triangle stock in the World Kit exports."""
    blob = path.read_bytes()
    end = 20 + struct.unpack_from("<I", blob, 12)[0]
    doc = json.loads(blob[20:end])
    (node,) = doc["nodes"]
    assert not node.keys() & {"matrix", "scale", "rotation", "translation"}

    def read(index):
        a = doc["accessors"][index]
        v = doc["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v
        d = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        offset = end + 8 + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        size = 3 if a["type"] == "VEC3" else 1
        return np.frombuffer(blob, d, count=a["count"] * size, offset=offset).reshape(-1, 3)

    for group in doc["meshes"][node["mesh"]]["primitives"]:
        stock = doc["materials"][group["material"]]["name"]
        pts = read(group["attributes"]["POSITION"])[read(group["indices"])].astype(float)
        yield stock, pts


def plank(m, p, normal):
    """Split the deck surface itself along plank seams, retaining hull edges."""

    def cut(poly, z, sgn):
        out = []
        for a, b in zip(poly, [*poly[1:], poly[0]]):
            if sgn * (a[2] - z) >= 0:
                out.append(a)
            if (a[2] - z) * (b[2] - z) < 0:
                out.append(a + (b - a) * ((z - a[2]) / (b[2] - a[2])))
        return out

    for j in range(int(np.floor(p[:, 2].min() / 0.45)), int(np.ceil(p[:, 2].max() / 0.45))):
        edge = j * 0.45
        a = cut(p, edge, 1)
        if len(a) < 3:
            continue
        for poly, c in (
            (cut(a, edge + 0.434, -1), tint(ASH, 0.90 + 0.046 * np.cos(j * 5))),
            (
                cut(cut(a, edge + 0.434, 1), edge + 0.45, -1) if max(r[2] for r in a) > edge + 0.434 else [],
                OAK,
            ),
        ):
            for i in range(2, len(poly)):
                v = np.array([poly[0], poly[i - 1], poly[i]], dtype="f")
                if np.linalg.norm(np.cross(v[1] - v[0], v[2] - v[0])) > 1e-7:
                    m.face(v, c, normal)


def refit(src, name, *, palette=None, paint=None, radius=0.25, omit=(), fit=None):
    """Flat normals, independent washes per cut face and short-range contact shade.
    Weld matching colours at edges. Drop coincident triangles at board joints.
    """
    m = Mesh(ao=radius, rough=0.72, both=True)
    seen = set()
    colors = STOCK | (palette or {})
    for stock, pts in faces(next(src.glob("*/" + name + ".glb"))):
        if stock in omit:
            continue
        if fit:
            fit(name, stock, pts)
        c = colors.get(stock) or colors[stock.split(".")[0]]
        normals = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
        for p, n in zip(pts, normals):
            if np.linalg.norm(n) < 1e-9:
                continue
            key = tuple(sorted(map(tuple, p)))
            if key in seen:
                continue
            seen.add(key)
            low, high = p.min(axis=0), p.max(axis=0)
            # Retire the rectangular bilge fill that pierced Lark's curved hull.
            if name == "hull_small_beached_a" and stock == "ink" and low[1] > 0.16 and high[1] < 0.4:
                continue
            if name == "hull_small_beached_a" and stock == "wood.001" and high[1] < 0.43:
                # Bevel the sole inward where it meets the turn of the bilge.
                p[:, 2] *= np.where(p[:, 1] < 0.40, 0.75, 0.922)
            if name == "hull_small_beached_a" and stock == "dirt.301":
                # Keep the net between the garboards on the narrower sole.
                p[:, 2] = p[:, 2] * 0.68 + 0.04
                p[:, 1] += 0.019
            if name == "figurehead_a" and stock == "stone.302" and low[2] < 0.17:
                continue
            if name == "boat_wreck_a" and stock == "dirt.304":
                p[p[:, 1] < 0.001, 1] -= 0.011
            if name == "ship_wreck_reef_a" and stock == "wood.601" and high[1] > 6.5:
                continue
            center = (low + high) * 0.5
            col = paint(stock, center, high - low, c) if paint else c
            normal = unit(n)
            if (
                stock == "wood.001"
                and normal[1] > 0.77
                and high[2] - low[2] > 1.75
                and name in {"ship_deck_hull_a", "ship_cog_a", "ship_cargo_a", "hull_beached_a"}
            ):
                plank(m, p, normal)
                continue
            # Face extents keep both halves of a sawn board the same colour.
            shade = 0.985 + 0.065 * np.sin(np.round(center @ V(4, 19, 8), 1))
            if stock.startswith("wood") and normal[1] > 0.9:
                shade += 0.093
            m.face(p, tint(col, shade))
    return m


def bottom(m, stations, fraction, extra=0):
    """Close the seam between garboards and keel. Recess the upper lining."""

    def ring(row):
        x, b, _, k = row
        z = b * fraction + extra
        return [V(x, k + 0.008, -z), V(x, k + 0.008, z), V(x, k + 0.084, z), V(x, k + 0.084, -z)]

    for i, (a, b) in enumerate(pairwise(stations)):
        u, v = ring(a), ring(b)
        for j, n in enumerate((-Z, -Y, Z, Y)):
            m.face([u[j - 1], u[j], v[j], v[j - 1]], TAR if i % 2 else "382a32", n)
        if i == 0:
            m.face(u, TAR, -X)
        if i == len(stations) - 2:
            m.face(v, TAR, X)


# From stern to bow, metres. Positive Z is starboard.
COG = [
    (-6.05, 1.55, 3.2, 0.05),
    (-5.45, 2.25, 3, -0.12),
    (-4.2, 2.72, 2.82, -0.2),
    (-2.2, 2.88, 2.7, -0.2),
    (0.4, 2.9, 2.66, -0.2),
    (2.6, 2.8, 2.74, -0.2),
    (4.3, 2.36, 2.98, -0.16),
    (5.4, 1.5, 3.28, -0.04),
    (6.05, 0.3, 3.58, 0.2),
]
CARGO = [
    (-10.4, 2.3, 3.05, -0.55),
    (-9.6, 2.8, 2.85, -0.95),
    (-7.8, 3.15, 2.62, -1.2),
    (-4.5, 3.3, 2.42, -1.25),
    (-0.5, 3.32, 2.35, -1.25),
    (3.2, 3.2, 2.42, -1.25),
    (6, 2.8, 2.62, -1.18),
    (8.2, 2.05, 2.88, -0.95),
    (9.6, 1.1, 3.1, -0.55),
    (10.4, 0.1, 3.3, 0.05),
]
KESTREL = [
    (-11, 2.55, 3.6, -1.9),
    (-10, 2.95, 3.52, -2.15),
    (-8, 3.22, 3.44, -2.3),
    (-5, 3.34, 3.36, -2.35),
    (-2, 3.38, 3.3, -2.38),
    (-0.2, 3.38, 3.3, -2.38),
    (1, 3.37, 3.3, -2.38),
    (3.5, 3.3, 3.34, -2.36),
    (6, 3.05, 3.46, -2.25),
    (8, 2.55, 3.66, -2),
    (9.4, 1.8, 3.86, -1.55),
    (10.4, 0.85, 4.06, -0.85),
    (10.9, 0.12, 4.2, -0.1),
]


def trim(m, lines, elev, ratio, col, width=0.072, depth=0.074):
    """Bent external rubbing rail and brass studs, measured along the plank."""
    for q in (-1, 1):
        run = [V(x, elev(s, k), q * (b * ratio + 0.027)) for x, b, s, k in lines]
        for a, b in pairwise(run):
            m.beam(a, b, width, depth, col, ref=Y)
            n = unit(np.cross(b - a, Y)) * q
            for f in (0.18, 0.82):
                p = a + (b - a) * f
                m.cylinder(p, p + n * (depth * 0.5 + 0.024), min(0.055, width * 0.4), GOLD, 6)


def truck(m, x, y, col, length):
    p = V(x, y, 0)
    m.lathe(p, [(0.166, -0.19), (0.187, -0.10), (0.164, 0.04), (0.091, 0.106)], 8, GOLD)
    pennant(m, p - 0.16 * Y, length, col)
    for h in (0.36, 1.32):
        m.cylinder(p - h * Y, p - (h - 0.11) * Y, 0.153, col, 8)


def lights(m, x, y, spacing, tilt=0):
    for z in spacing:
        base = V(x, y, z)
        R = rot(tilt, Z)
        m.box(base, (0.058, 0.51, 0.45), LIGHT, R=R)
        for q in (-1, 0, 1):
            m.box(base + R @ V(-0.04, 0.241 * q, 0), (0.068, 0.042, 0.52), DARK, R=R)
            m.box(base + R @ V(-0.042, 0, 0.219 * q), (0.069, 0.54, 0.037), OAK, R=R)


def cog(src):
    def finish(stock, p, span, col):
        _x, y, z = p
        if stock == "wood.001" and y > 3 and abs(z) > 1.25 and span[0] > 0.45 and y < 4.9:
            return TEAL
        return col

    m = refit(src, "ship_cog_a", paint=finish, palette={"bone.601": "f7d998"})
    under = Mesh()
    bottom(under, COG, 0.5, 0.044)
    # Transoms close the ends of the round clinker body.
    for x, b, s, k in (COG[0], COG[-1]):
        for h, r, h1, r1 in [
            (0, 0.5, 0.1, 0.8),
            (0.1, 0.8, 0.25, 0.93),
            (0.25, 0.93, 0.45, 0.99),
            (0.45, 0.99, 1, 0.97),
        ]:
            for d in (0, 0.055):
                face = [
                    V(x - np.sign(x) * d, k + f * (s - k), q * b * w)
                    for f, w, q in [(h, r, -1), (h, r, 1), (h1, r1, 1), (h1, r1, -1)]
                ]
                under.face(face, OAK if h < 0.2 else CUT, X * x)
    trim(under, COG, lambda s, k: k + 0.811 * (s - k), 1, TEAL, 0.176, 0.103)
    m.put(under, -0.3 * Y)
    truck(m, 0.6, 12.45, TEAL, 2.55)
    # Castle badges on both sides of the high stern.
    for q in (-1, 1):
        p = V(-6.415, 3.538, q * 0.874)
        m.box(p, (0.074, 0.807, 0.807), TEAL, R=rot(45, X))
        m.box(p - 0.049 * X, (0.05, 0.605, 0.605), GOLD, R=rot(45, X))
        m.cylinder(p - 0.067 * X, p - 0.137 * X, 0.287, RED, 10)
        m.cylinder(p - 0.115 * X, p - 0.164 * X, 0.112, GOLD, 8)
    return m


def merchant(src):
    def glaze(stock, p, span, col):
        x, y, z = p
        if stock == "ink" and abs(z) > 2 and x < -6 and 2.37 < y < 2.83 and span[1] < 0.46:
            return LIGHT
        return col

    m = refit(src, "ship_cargo_a", paint=glaze, palette={"bone.601": "edc485"})
    bottom(m, CARGO, 0.08)
    trim(m, CARGO, lambda s, k: k + 0.584 * (s - k), 0.979, "9c2635", 0.172, 0.255)
    trim(m, CARGO, lambda s, k: k + 0.93 * (s - k), 0.966, RED, 0.21, 0.117)
    lights(m, -10.818, 2.375, [-1.35, -0.45, 0.45, 1.35], 5.71)
    for x, y, l in ((5.5, 14.6, 1.83), (-0.9, 16.7, 2.92)):
        truck(m, x, y, RED, l)
    return m


def kestrel(src):
    hull = refit(src, "ship_deck_hull_a", palette={"blue": "184c78"})
    bottom(hull, KESTREL, 0.08)
    lights(hull, -11.187, 2.875, [-1.3, -0.45, 0.45, 1.3])
    trim(hull, KESTREL[:4], lambda s, k: 4.208, 0.96, BLUE, 0.35, 0.111)
    trim(hull, KESTREL[:-3], lambda s, k: 1.779, 1, GOLD, 0.081, 0.127)
    # Brass-framed deadlights just above the wale.
    for q in (-1, 1):
        for x, b, s, k in KESTREL[1:9]:
            if -0.21 <= x <= 1:
                continue
            p = V(x, 2.195, q * (b * 0.987 - 0.034))
            hull.cylinder(p, p + Z * q * 0.149, 0.183, GOLD, 10)
            hull.cylinder(p + Z * q * 0.131, p + Z * q * 0.169, 0.125, "274354", 10)
    rig = refit(src, "ship_deck_rig_a", palette={"bone.601": "ffe3ae"})
    truck(rig, -1.28, 16, BLUE, 3.12)
    truck(rig, 6.92, 14.2, RED, 2.13)
    load = refit(src, "ship_deck_cargo_a", radius=0.13)
    for state, pieces in [
        ("", [rig, load]),
        ("/states/unladen", [rig]),
        ("/states/hull", []),
        ("/states/loaded", [load]),
    ]:
        m = Mesh(ao=0.21, both=True)
        for piece in [hull, *pieces]:
            m.faces.extend(piece.faces)
        yield "kestrel" + state, m


def lark(src):
    m = refit(src, "hull_small_beached_a", palette={"wood.601": "433032", "wood.001": ASH})
    lines = [
        (-2.4, 0.54, 1.56, 0.38),
        (-1.9, 0.7, 1.45, 0.22),
        (-0.85, 0.79, 1.36, 0.15),
        (0.4, 0.78, 1.36, 0.15),
        (1.3, 0.67, 1.44, 0.17),
        (1.95, 0.42, 1.6, 0.28),
        (2.4, 0.04, 1.8, 0.52),
    ]
    bottom(m, lines, 0.14, 0.04)
    trim(m, lines, lambda s, k: s - 0.074, 1, OAK, 0.064, 0.057)
    for y in (1.67, 1.85):
        m.box((2.421, y, 0), (0.192, 0.058, 0.165), GOLD if y > 1.8 else IRON)
    for y in (0.57, 1.17):
        m.box((-2.49, y, 0), (0.184, 0.064, 0.162), IRON)
    return m


def gannet(src):
    m = refit(src, "hull_beached_a", palette={"wood.601": "684039", "blue": "22668b"})
    lines = [
        (-5.2, 1.18, 2.92, 0.4),
        (-4.6, 1.48, 2.76, 0.12),
        (-3.3, 1.7, 2.62, 0),
        (-1.3, 1.78, 2.55, 0),
        (0.9, 1.75, 2.55, 0),
        (2.7, 1.55, 2.64, 0.04),
        (3.9, 1.1, 2.82, 0.18),
        (4.7, 0.52, 3.02, 0.42),
        (5.15, 0.05, 3.18, 0.8),
    ]
    lining = Mesh()
    bottom(lining, lines, 0.10)
    trim(lining, lines, lambda s, k: s - 0.118, 1, ASH, 0.065, 0.047)
    # The dry harbour model is heeled 30 degrees, port bilge buried .30 m.
    m.put(lining, Y * (0.46 * 1.78 * 0.5 - 0.12 * 2.55 * np.cos(np.pi / 6) - 0.30), rot(30, X))
    return m


def stripped(src):
    m = refit(src, "ship_hull_stripped_a", palette={"wood": "986142", "wood.001": "ae7151"})
    lining = Mesh()
    bottom(lining, CARGO, 0.08)
    for frames in (CARGO[:2], CARGO[-3:]):
        trim(lining, frames, lambda s, k: k + 0.932 * (s - k), 0.965, "83363a", 0.14, 0.122)
    m.put(lining, 0.65 * Y, rot(5, X))
    return m


def reef(src):
    m = refit(
        src,
        "ship_wreck_reef_a",
        palette={"wood.601": "4c3431", "wood.001": "87553b", "bone.601": "cc9e68", "stone.502": "746663"},
    )
    # Lead the three surviving stays to the leaning spar, not its former position.
    tackle = Mesh()
    for f, to in [(0.78, (5, 3.4, 3.1)), (0.87, (11, 4.4, 0)), (0.72, (5.6, 2.2, -3.6))]:
        p = V(6.6, 2, 0) + V(1.3, 8.5, -1.9) * f
        tackle.cylinder(p, to, 0.038, TAR, 5)
    # Torn cloth lengths share the slope of the fallen yard.
    for i, h in enumerate((1.8, 2.5, 1.25, 0.63, 1.6, 0.89)):

        def start(t):
            return V(7.5, 8.3, 3.4) + V(-0.7, -5, -7.3) * (0.14 + t * 0.102)

        a, b = start(i), start(i + 0.986)
        tackle.face(
            [a, b, b + V(0.22, -h, 0.089), a + V(0.25, -h * 0.81, 0.09)], tint(LINEN, 0.77 + 0.1 * (i % 2)), X
        )
    R = rot(13, Z) @ rot(9, X)
    m.put(tackle, V(0.75, -2.1, 0) - R @ V(-0.5, -2.38, 0) * 0.8, R, 0.8)
    # Follow each fragment independently, including the change of pitch.
    for rows, pivot, roll, pitch, move in [
        ([(-0.5, 3.38, 3.3, -2.38), *KESTREL[5:]], -0.5, 9, 13, V(0.75, -2.1, 0)),
        ([*KESTREL[:5], (-1.9, 3.38, 3.3, -2.38)], -1.6, -24, -5, V(-1.1, -2.2, -0.25)),
    ]:
        lining = Mesh()
        bottom(lining, rows, 0.08)
        trim(lining, rows[-4:] if pivot > -1 else rows[:2], lambda s, k: 1.9, 0.995, "2e5458", 0.184, 0.092)
        R = rot(pitch, Z) @ rot(roll, X)
        m.put(lining, move - R @ V(pivot, -2.38, 0) * 0.8, R, 0.8)
    return m


def ribs(src):
    m = refit(
        src,
        "boat_wreck_a",
        palette={"wood": "8a5741", "wood.001": "486662", "ink.301": "533530"},
        radius=0.145,
    )
    # Fastenings at the feet of the surviving frames, and an old painter ring.
    for x in (-1.30, -1.02, -0.74, -0.46, -0.18, 0.10, 0.38, 0.66, 0.94, 1.18):
        m.cylinder((x, 0.132, 0), (x, 0.17, 0), 0.026, "a77e47", 7)
    m.box((1.65, 0.60, 0), (0.159, 0.074, 0.153), IRON, R=rot(-14, Z))
    m.pipe(
        [V(1.696 + 0.094 * np.cos(a), 0.509 + 0.094 * np.sin(a), 0.094) for a in np.arange(12) * np.pi / 6],
        0.018,
        "b0854a",
        5,
        closed=True,
    )
    m.cylinder((1.675, 0.59, 0.045), (1.675, 0.59, 0.124), 0.031, IRON, 7)
    return m


def carving(src):
    # Renew the sash and gilded details before applying the original seven degree lean.
    m = refit(
        src,
        "figurehead_a",
        palette={"blue": "1e5991", "gold": "eba538", "bone": "ffe1b2", "stone.302": "795542"},
        radius=0.108,
    )
    trim_mesh = Mesh()
    for q in (-1, 1):
        x = 0.039 + q * 0.047
        trim_mesh.cylinder((x, 1.864, -0.279), (x, 1.864, -0.339), 0.012, DARK, 6)
        trim_mesh.cylinder((0.3 + q * 0.025, 1.676, -0.585), (0.3 + q * 0.07, 1.676, -0.585), 0.011, TAR, 6)
    trim_mesh.box((0, 1.128, -0.231), (0.092, 0.092, 0.036), GOLD, R=rot(45, Z))
    trim_mesh.cylinder((0, 1.128, -0.241), (0, 1.128, -0.261), 0.032, TEAL)
    for y in (1.235, 1.333, 1.424):
        trim_mesh.cylinder((0, y, -0.191), (0, y, -0.29), 0.019, GOLD, 6)
    R = rot(-7, X)
    m.put(trim_mesh, 0.36 * Z - R @ (0.36 * Z), R)
    # Plinth seats the leaning wood on dry ground.
    m.box((0, -0.029, -0.006), (0.636, 0.087, 0.784), OAK, b=0.065)
    m.box((0, -0.071, -0.006), (0.684, 0.044, 0.832), TEAL, b=0.081)
    for p, *_ in m.faces:
        p[:, 1] += 0.093
    return m


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("src", type=Path)
    cli.add_argument("-o", type=Path, required=True)
    args = cli.parse_args()
    for key, builder in [
        ("castle-cog", cog),
        ("merchantman", merchant),
        ("lark", lark),
        ("gannet", gannet),
        ("stripped-hulk", stripped),
        ("reef-wreck", reef),
        ("boat-wreck", ribs),
        ("gannet-figurehead", carving),
    ]:
        write(args.o, key, builder(args.src))
    for key, model in kestrel(args.src):
        write(args.o, key, model)

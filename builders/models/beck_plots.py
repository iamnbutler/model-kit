"""Beckford foundations for level ground, the quays and a 1 in 8 street.

python builders/models/beck_plots.py -o _work/foundations [beck-hill-plot ...]
Centre each house at the foundation's origin. Its door should face +Z.
"""

import argparse
import json
import sys
from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import numpy as np
from beck_elm import elm
from beck_garden import briar, garden
from beck_streets import BED, CAPS, FLAGS, GILT, IRON, STOCK, TAR, cuts
from finish import Pixels, Surface, normals
from mesh import Paint, V, X, Y, Z, tint, uvbox

DEPTH = 7.5
# The last six stone treads reach a 7.5 m plot, five serve a narrower one.
PITCH = 0.3125
RISER = PITCH / 2
IVORY = "ffffff"


@lru_cache(maxsize=1)
def surface_maps():
    """A single sheet shared by running bond walls and sandstone paving."""
    rng = Random(813)
    p = Paint(512, 704, ss=2)
    relief = Paint(512, 704, ss=2, bg="1e1e1e")

    def band(top, rows, h, dx, colors, sandstone=False):
        for j in range(rows):
            cols = cuts(rng, 16, 496, 480 // dx, 0.20 if sandstone else 0.07)
            if j % 2:
                cols = [cols[0], *((a + b) / 2 for a, b in pairwise(cols)), cols[-1]]
            for x0, x1 in pairwise(cols):
                y0 = top + j * h
                c = rng.choice(colors)
                a, b, d, e = x0 + 0.37, y0 + 0.39, x1 - 0.37, y0 + h - 0.39
                bevel = rng.uniform(0.72, 2.4)
                pts = [
                    (a, b + bevel),
                    (a + bevel, b),
                    (d - 0.5 * bevel, b),
                    (d, b + bevel),
                    (d, e - 0.8 * bevel),
                    (d - bevel, e),
                    (a + bevel, e),
                    (a, e - 0.56 * bevel),
                ]
                p.poly(pts, c)
                z = rng.randint(145, 202)
                relief.poly(pts, (z, z, z))
                p.line(pts[:4], tint(c, 1.112), 0.8)
                p.line(pts[4:], tint(c, 0.78), 0.9)
                for _ in range(int((d - a) * 0.31)):
                    x, y = rng.uniform(a + 0.5, d - 0.5), rng.uniform(b + 1, e - 0.5)
                    p.line(
                        [(x, y), (min(d, x + rng.uniform(0.6, 3)), y - 0.31)],
                        tint(c, rng.uniform(0.81, 1.14)),
                        0.63,
                    )

    p.fill((12, 12, 503, 500), "766652")
    p.fill((11, 504, 505, 699), "76564a")
    band(16, 15, 32, 48, FLAGS, True)
    band(511, 12, 15, 30, STOCK)
    value = np.array(relief.image().convert("L"), float) / 255
    normal = normals(value * 0.016, pixel=0.0147, sigma=0.52, wrap=False)
    return Pixels(p.image()), normal


def stonework():
    color, bump = surface_maps()
    return Surface(paint=color, normal=bump, repeat=False, rough=0.83, relief=0.99)


def base(m, width, depth, height):
    """Tile around a continuous level top. Trim stays inside the lot lines."""
    x, z = width / 2, depth / 2
    h = height - 0.12
    if height < 0.4:
        m.box((0, -height + 0.04, 0), (width, 0.08, depth), "897362", skip="Y")
    else:
        # Bottom course is below the waterline on the two waterside plots.
        m.box((0, -height + 0.079, 0), (width, 0.158, depth), "6c5a47", skip="Y")
        y0, y1 = 0.158 - height, -0.12
        for k in (-1, 1):
            for along, half, normal in ((X, x, Z * k), (Z, z, X * k)):
                distance = z if along is X else x
                a = distance * normal
                rows = max(3, round((h - 0.158) * 4.7))
                for j in range(0, rows, 12):
                    n = min(rows - j, 12)
                    b, t = (y0 + (y1 - y0) * i / rows for i in (j, j + n))
                    uv = uvbox(16, 511, 480 * half / 3.75, 15 * n)
                    m.face(
                        [
                            a - half * along + b * Y,
                            a + half * along + b * Y,
                            a + half * along + t * Y,
                            a - half * along + t * Y,
                        ],
                        IVORY,
                        normal,
                        uv=uv,
                    )
    # Use a continuous coping at the top so adjacent sections meet at grade.
    m.box(
        (0, -0.06, 0),
        (width, 0.12, depth),
        "ab9277",
        tones={"Y": IVORY},
        uvs={"Y": uvbox(16, 16, 480 * width / 7.5, 480 * depth / 7.5)},
        skip="y",
    )


def tree_ring(m):
    """The root collar clears an octagonal seat centred on the same point."""
    # Soil and cast vents. All but the open trunk space lie under the seat.
    m.lathe(
        (0, 0.002, 0),
        [(0.996, 0), (0.996, 0.024), (0.864, 0.032), (0.833, 0.017)],
        32,
        IRON,
        caps=(False, True),
    )
    m.cylinder((0, 0.006, 0), (0, 0.027, 0), 0.826, "694937", 32, caps=(False, True))
    m.lathe(
        (0, 0.004, 0),
        [(1.018, 0), (1.018, 0.033), (0.986, 0.036), (0.977, 0.025)],
        32,
        "655036",
        caps=False,
    )
    rng = Random(37)
    for i in range(32):
        a = tau * (i + 0.5) / 32
        d = V(cos(a), 0, sin(a))
        s = V(-sin(a), 0, cos(a))
        for k in (-1, 0, 1):
            p = V(0, 0.028, 0) + d * 0.906 + k * s * 0.049
            m.beam(p - d * 0.056, p + d * 0.06, 0.026, 0.021, "425654", s)
        if i % 2 == 1:
            m.cylinder(
                d * 0.989 + Y * 0.025, d * 0.989 + Y * 0.052, (0.022, 0.016), GILT, 6, caps=(False, True)
            )
        if i % 3:
            m.lathe(
                0.742 * d,
                [(0.033, 0.023), (0.021, 0.036), (0, rng.uniform(0.04, 0.061))],
                5,
                rng.choice(BED),
                caps=False,
            )


def flat_plot(width=7.5, height=0.2, tree=False, depth=DEPTH):
    m = stonework()
    base(m, width, depth, height)
    if tree:
        tree_ring(m)
    return m


def stairs(m, width, height, count):
    """A level walkway with an uphill entrance and a smaller low-end flight."""
    rng = Random(421)
    x = -width / 2
    z = DEPTH / 2
    rise = count * RISER
    edges = [x + PITCH * i for i in range(count)] + [-x]
    # Fill to the street face with no step on the building side.
    for i, (left, right) in enumerate(pairwise(edges)):
        y = -rise + (i + 1) * RISER
        pts = [
            V(left, -height, z + 1.25),
            V(right, -height, z + 1.25),
            V(right, y - 0.075, z + 1.25),
            V(left, y - 0.075, z + 1.25),
        ]
        u, v = (16 + 64 * (pos - x) for pos in (left, right))
        # Sample one running bond through the full flight.
        pixels = (height + y - 0.075) / (height - 0.075) * min(180, round(height * 4.7) * 15)
        m.face(pts, IVORY, Z, uv=uvbox(u, 691 - pixels, v - u, pixels))
        m.face([V(left, -height, z), V(right, -height, z), pts[1], pts[0]], "715748", -Y)
        for end, normal, bottom in ((left, -X, -height if i == 0 else y - RISER), (right, X, -height)):
            if normal[0] > 0 and i < count - 1:
                continue
            m.face(
                [
                    V(end, bottom, z),
                    V(end, bottom, z + 1.25),
                    V(end, y - 0.075, z + 1.25),
                    V(end, y - 0.075, z),
                ],
                IVORY,
                normal,
                uv=uvbox(16, 691 - pixels, 80, pixels) if bottom == -height else uvbox(16, 511, 80, 14),
            )
        # Cut sandstone landings and a proud nosing on each riser.
        m.box(((left + right) / 2, y - 0.0525, z + 0.625), (right - left, 0.045, 1.25), TAR, skip="y")
        blocks = max(1, round((right - left) / 0.64))
        for a, b in pairwise(cuts(rng, left, right, blocks, 0.08)):
            stone = rng.choice(CAPS)
            m.box(
                ((a + b) / 2, y - 0.015, z + 0.625),
                (b - a - 0.005, 0.03, 1.25),
                stone,
                skip="y",
                b=0.017,
            )
    # A light rail along the open edge, leaving the top 1.25 m for entry.
    z += 1.13
    a = x + PITCH / 2
    b = a + (count - 1) * PITCH
    end = -x - 1.25
    for start, finish in (((a, RISER - rise, z), (b, 0, z)), ((b, 0, z), (end, 0, z))):
        for t, d, c in ((0.237, 0.041, IRON), (0.909, 0.036, IRON), (1.017, 0.069, "444941")):
            m.beam(V(*start) + t * Y, V(*finish) + t * Y, d, d, c, Z)
    posts = [(a + i * PITCH, RISER * (i + 1) - rise) for i in range(count)]
    n = round((end - b) / 1.31)
    dx = (end - b) / (n * 5)
    for i in range(n):
        posts.append((b + (i + 1) * 5 * dx, 0))
        for j in range(1, 5):
            p = V(b + (i * 5 + j) * dx, 0, z)
            m.box(p + Y * 0.591, (0.027, 0.72, 0.027), IRON, skip="Yy")
            if j in (2, 3):
                m.lathe(p, [(0.018, 0.418), (0.049, 0.573, GILT), (0.018, 0.72)], 5, IRON, caps=False)
    for x, y in posts:
        m.lathe(
            (x, y, z),
            [
                (0.069, 0),
                (0.069, 0.06),
                (0.039, 0.091),
                (0.035, 0.864),
                (0.053, 0.898),
                (0.042, 1.032),
                (0.06, 1.053),
                (0.033, 1.083, GILT),
                (0, 1.154, GILT),
            ],
            8,
            IRON,
        )


def uphill(index):
    width = (6.25, 6.25, 7.5)[index]
    # Bottom at −0.2, pavement 0.1 m above the cobbles.
    height = (6.25, 12.5, 20)[index] / 8 + 0.30
    m = flat_plot(width, height)
    stairs(m, width, height, round(width / 1.25))
    return m


def vault(shut=False):
    """Arched coal store beneath a square half-landing, with its top at Y=0."""
    m = stonework()
    base(m, 2.5, 2.5, 1.25)
    spring = -0.68
    stone = 1.331
    a = np.linspace(0, pi, 14)

    def point(t, ring=0):
        return V(
            (0.638 + 0.15 * ring) * cos(t),
            spring + (0.335 + 0.141 * ring) * sin(t),
            stone - 0.07 * (1 - ring),
        )

    # Dark backing is forward of the brickwork, behind the bars or split doors.
    outline = [V(-0.65, -1.172, 1.265), V(0.65, -1.172, 1.265)]
    outline.extend(V(0.65 * cos(t), spring + 0.35 * sin(t), 1.265) for t in a)
    m.face(outline, "272529", Z)
    m.box((0, -1.161, 1.292), (1.673, 0.091, 0.149), "85715a", b=0.019)
    for k in (-1, 1):
        for j in range(3):
            m.box((k * 0.717, -1.049 + j * 0.147, 1.293), (0.171, 0.141, 0.12), CAPS[j % 3], b=0.017)
    for j, (t, u) in enumerate(pairwise(a)):
        # Slightly dropped keystone. Project the faced stones onto a common arris.
        border = [point(t + 0.007), point(u - 0.007), point(u - 0.007, 1), point(t + 0.007, 1)]
        front = [V(p[0], p[1], stone + (0.04 if j == 6 else 0.02 * (j % 2))) for p in border]
        if j == 6:
            front[0] -= 0.047 * Y
            front[1] -= 0.047 * Y
        color = CAPS[(2 * j) % len(CAPS)]
        m.face(front, color, Z)
        for i, b in enumerate(front):
            d = front[i - 1]
            n = np.cross(Z, b - d)
            m.face([d, b, b - (b[2] - 1.242) * Z, d - (d[2] - 1.242) * Z], tint(color, 0.8), n)
    for k in range(-5, 6):
        x = k * 0.113
        top = spring + 0.346 * sqrt(1 - (x / 0.65) ** 2)
        if shut:
            color = ("6f4031", "915134", "8e5136")[k % 3]

            def post(xp, spring=spring):
                return V(xp, spring + 0.356 * sqrt(1 - (xp / 0.65) ** 2), 1.299)

            p, q = post(x - 0.054), post(x + 0.054)
            front = [V(p[0], -1.12, p[2]), V(q[0], -1.12, q[2]), q, p]
            m.face(front, color, Z)
            for j, r in enumerate(front):
                t = front[j - 1]
                m.face((t, r, r - 0.04 * Z, t - 0.04 * Z), tint(color, 0.76), np.cross(r - t, Z))
        else:
            m.cylinder((x, -1.124, 1.294), (x, top, 1.294), 0.021, "374444", 6)
    if shut:
        for side in (-1, 1):
            for h in (-0.718, -1.018):
                m.box((side * 0.432, h, 1.309), (0.43, 0.047, 0.03), IRON)
                for dx in (-0.155, 0.155):
                    m.cylinder(
                        (side * 0.432 + dx, h, 1.319), (side * 0.432 + dx, h, 1.333), 0.014, GILT, 6
                    )
        m.pipe(
            [
                (0.084 * cos(t), -0.89 + 0.082 * sin(t), 1.344)
                for t in np.linspace(0, tau, 16, endpoint=False)
            ],
            0.016,
            IRON,
            6,
            ref=Z,
            closed=True,
        )
        m.cylinder((0, -0.81, 1.294), (0, -0.81, 1.357), 0.031, GILT, 8)
    else:
        for h in (-0.695, -0.941):
            m.box((0, h, 1.316), (1.292, 0.036, 0.046), IRON)
    return m


def entries():
    yield (
        "building-plot",
        "Sandstone building plot",
        "A level foundation paved with worn sandstone. Deep brick bases meet the quay and the low towpath.",
        {
            "Origin": "Centre of the level top, aligned with a building pivot",
            "House plots": "7.5 m deep along Z, 7.5 m wide or 6.25 m on the narrow plot",
            "Inserts": "Square bases for a raised street or a stair landing",
        },
        ["foundation", "terrace", "paving", "square", "courtyard", "quay", "tree", "grate", "yard"],
        [
            (
                "street",
                "Pavement",
                "A 7.5 m square plot, 20 cm thick, flush with a shopfront walk.",
                flat_plot,
            ),
            (
                "narrow",
                "Narrow",
                "A 6.25 m frontage with the same level pavement and depth.",
                lambda: flat_plot(6.25),
            ),
            (
                "tree",
                "Tree court",
                "A full square with an iron root collar for a street tree and matching seat.",
                lambda: flat_plot(tree=True),
            ),
            (
                "quay",
                "High quay",
                "Seat at Y 2.5 m beside the river. The brick base reaches 35 cm below water.",
                lambda: flat_plot(height=2.85),
            ),
            (
                "towpath",
                "Towpath",
                "Seat at Y 0.625 m behind a low bank. The back and sides are finished brick.",
                lambda: flat_plot(height=0.975),
            ),
            (
                "plinth",
                "Street support",
                "A 5 m square support, 2.75 m deep. Set the top at Y 2.4 m under a street crossing the quay.",
                lambda: flat_plot(width=5, height=2.75, depth=5),
            ),
            (
                "landing",
                "Top landing",
                "A 2.5 m square landing at the head of two flights. Set the top at Y 2.5 m.",
                lambda: flat_plot(width=2.5, height=2.5, depth=2.5),
            ),
        ],
    )
    yield (
        "hill-plot",
        "Shop steps on the hill",
        "Level building plots climb beside a sloping pavement. Each has a short stone flight and an iron rail.",
        {
            "Origin": "Centre of the building at threshold level",
            "Front": "Steps run along +X, 5 m forward on +Z",
            "Row": "Place the three in order at X 3.125, 9.375 and 16.25 m from the start of the slope",
            "Heights": "Y 0.88125, 1.6625 and 2.6 m above the start of the road",
        },
        ["stairs", "hill", "grade", "ramp", "railing", "street", "entrance", "foundation", "sloping"],
        [
            (
                "lower",
                "Lower",
                "Five steps to a 6.25 m frontage, base 1.08125 m deep.",
                lambda: uphill(0),
            ),
            (
                "middle",
                "Middle",
                "Five steps to the next 6.25 m frontage, base 1.8625 m deep.",
                lambda: uphill(1),
            ),
            ("upper", "Upper", "Six steps to a 7.5 m frontage, base 2.8 m deep.", lambda: uphill(2)),
        ],
    )

    yield (
        "garden-plot",
        "Riverside garden",
        "A gravel path forks beneath a fringe of wildflowers. The centre is clear for a tree or a bench.",
        {
            "Origin": "Centre of turf at walking height",
            "Size": "7.5 m square",
            "Path": "Through from −X to +X with a spur to +Z",
        },
        ["wildflowers", "park", "grass", "meadow", "garden", "river", "path", "fork", "gravel"],
        [
            (
                "street",
                "Street",
                "A shallow park bed 20 cm deep, level with the pavement.",
                lambda: garden(surface_maps(), base, 0.2),
            ),
            (
                "quay",
                "Quay",
                "Brick garden wall 2.85 m deep for the high quay.",
                lambda: garden(surface_maps(), base, 2.85),
            ),
            (
                "towpath",
                "Towpath",
                "A 0.975 m wall beside the low towpath.",
                lambda: garden(surface_maps(), base, 0.975),
            ),
        ],
    )
    yield (
        "square-elm",
        "Market square elm",
        "A broad-crowned elm with a fluted trunk, arching forks and curled sprays of sunlit leaves.",
        {
            "Origin": "Ground centre",
            "Seat": "Use the ring bench and tree plot. Raise the elm 27 mm to soil height.",
            "Street": "Longest bough faces −Z.",
        },
        ["elm", "tree", "green", "street", "leaves", "summer", "park", "town", "shade"],
        [
            ("near", "Near", "Ridged roots, painted bark and folded leaf sprays.", elm),
            ("distant", "Distant", "The same branching crown with simpler shoots.", lambda: elm(True)),
        ],
    )
    yield (
        "dog-rose",
        "Wild dog rose",
        "A tangle of arching briars with folded leaflets and pale five-petalled flowers.",
        {"Origin": "Between the stems at soil level", "Spread": "Longer along X"},
        ["rose", "briar", "hedge", "flower", "hips", "wild", "bush", "shrub", "garden", "bank"],
        [
            ("blossom", "Blossom", "Pale pink flowers among new green leaflets.", briar),
            ("hips", "Rose hips", "Bright red hips on stems turning to ochre.", lambda: briar(True)),
            (
                "blossom-distant",
                "Blossom · distant",
                "Simpler petals and leaves on the same arching canes.",
                lambda: briar(far=True),
            ),
            (
                "hips-distant",
                "Rose hips · distant",
                "Small scarlet hips on the same ochre foliage.",
                lambda: briar(True, far=True),
            ),
        ],
    )
    yield (
        "coal-vault",
        "Coal cellar landing",
        "A square stair landing on a brick coal store with a low stone arch.",
        {
            "Origin": "Centre of the landing",
            "Seat": "2.5 m square, 1.25 m above the foot",
            "Hatch": "On +Z, projects up to 12.1 cm",
        },
        ["landing", "cellar", "store", "brick", "grate", "hatch", "coal", "vault", "steps", "stairs"],
        [
            ("bars", "Iron grille", "A barred opening with a slightly dropped keystone.", vault),
            ("boards", "Boarded", "Oak hatch with paired straps and an iron pull.", lambda: vault(True)),
        ],
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("ids", nargs="*")
    args = ap.parse_args()
    items = {"beck-" + key: fields for key, *fields in entries()}
    if set(args.ids) - items.keys():
        ap.error("expected " + ", ".join(items))
    for key in args.ids or items:
        name, desc, placement, tags, states = items[key]
        folder = args.output / key
        folder.mkdir(parents=True, exist_ok=False)
        row = {
            "id": key,
            "name": name,
            "category": {
                "beck-garden-plot": "Garden",
                "beck-dog-rose": "Nature",
                "beck-square-elm": "Nature",
            }.get(key, "Architecture"),
            "kind": "model",
            "origin": "original",
            "scale": "Metres, Y up.",
            "createdFor": "Model Kit",
            "credit": "Model Kit workshop",
            "source": "Model Kit workshop",
            "license": "CC0-1.0",
            "provenance": "Original work by Codex for Model Kit. Editable in builders/models/beck_plots.py.",
            "tags": ["beckford", *tags, "stylized", "low-poly"],
            "description": desc,
            "placement": placement,
            "preview": {
                "azimuth": -29 if key.endswith("hill-plot") else 26,
                "elevation": 34 if key.endswith("hill-plot") else 41,
            },
            "defaultState": states[0][0],
            "states": [{"id": s, "name": n, "description": d} for s, n, d, _ in states],
        }
        if key == "beck-square-elm":
            row["section"] = "Trees"
            row["preview"] = {"azimuth": -24, "elevation": 14}
            row["states"][0]["lods"] = ["distant"]
        if key == "beck-dog-rose":
            row["section"] = "Shrubs & ferns"
            for state in row["states"][:2]:
                state["lods"] = [state["id"] + "-distant"]
            row["preview"] = {"azimuth": 21, "elevation": 24}
        if key == "beck-coal-vault":
            row["preview"] = {"azimuth": 27, "elevation": 21}
        for i, (sid, _, _, mesh) in enumerate(states):
            model = mesh()
            target = folder / ("states/" + sid + ".glb" if i else "model.glb")
            target.parent.mkdir(exist_ok=True)
            data = model.glb(name)
            target.write_bytes(data)
            print(key, sid, sum(len(f[0]) - 2 for f in model.faces), len(data))
        (folder / "metadata.json").write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

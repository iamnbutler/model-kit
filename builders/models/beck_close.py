"""Sparrow Hill's winding street and the level plots that flank both pavements.

Run python builders/models/beck_close.py -o _work/hill [beck-pebble-rise ...].
The local datum is at the low end of the road. The plan pivot is at the centre.
"""

import argparse
import json
import sys
from functools import lru_cache, partial
from itertools import pairwise
from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from beck_court import entries as garden_entries
from beck_plots import flat_plot
from beck_streets import CAPS, FLAGS, IRON, mineral
from finish import Pixels, Surface, normals
from mesh import Mesh, V, X, Y, Z, rgb, tint, unit

WIDTH = 6.25
HALF = WIDTH / 2
RADIUS = 1.5625
GUTTER = 1.764
CURB = 1.935
RISE = 0.3125
STEP = 0.10
BENDS = (0, 0.525, 0, -0.525, 0)
BAYS = ("first", "second", "third", "fourth")
FLINT = (
    "967a61",
    "bb9a7b",
    "9e8b78",
    "746664",
    "756867",
    "b5a391",
    "b9ab9e",
    "8b8584",
    "6e6e70",
    "9c9290",
    "868389",
    "d0b493",
    "afa89d",
    "625e60",
    "afa08b",
    "a88f79",
    "c6b8a6",
    "514f59",
    "666b77",
    "888993",
    "9d8e83",
    "726c6b",
)
SETTS = ("75685c", "706761", "725f55", "88776a", "817575")
TILE = 800
GAP = 20


@lru_cache(maxsize=1)
def rounded_flints():
    """Bed a mix of knapped and river-worn stones into gritty lime mortar.

    Relax jittered stones over a periodic patch. A stone's distance from the
    nearest joints shapes the chipped rim. Its distance from the seed rounds
    the crown. Both the colour and tangent map follow that same relief.
    """
    w, h = 4 * TILE, TILE // 2
    rng = np.random.default_rng(8465)
    y, x = np.indices((h, w), dtype=float)
    grid = np.stack((x + 0.5, y + 0.5), axis=-1)
    dims = np.array((w, h))
    centers = rng.uniform(size=(4456, 2)) * dims
    for _ in range(2):
        tree = cKDTree(centers, boxsize=dims)
        sites = grid[::3, ::3].reshape(-1, 2)
        ix = tree.query(sites)[1]
        weights = np.maximum(1, np.bincount(ix, minlength=len(centers)))
        step = (sites - centers[ix] + dims / 2) % dims - dims / 2
        for i in range(2):
            centers[:, i] += 0.75 * np.bincount(ix, weights=step[:, i], minlength=len(centers)) / weights
        centers %= dims
    # Slightly uneven edges and changes of scale among neighbouring stones.
    noise = rng.standard_normal((h, w))
    grain = gaussian_filter(noise, 0.68, mode="wrap")
    rough = gaussian_filter(noise, 2.7, mode="wrap")
    pts = (grid + np.dstack([rough, np.roll(rough, 118, axis=1)]) * 6.1) % dims
    sizes = rng.uniform(0.84, 1.19, len(centers))
    distances, ids = cKDTree(centers, boxsize=dims).query(pts, k=4)
    d = distances / sizes[ids]
    stone = np.take_along_axis(ids, d.argmin(-1)[..., None], axis=2)[..., 0]
    a, b, c, e = np.sort(d, axis=2).transpose(2, 0, 1)
    inward = np.minimum(0.69 * (b - a), 0.35 * (b - a) + 0.14 * (c - a) + 0.04 * (e - a))
    shoulder = inward - (1.01 + 0.0054 * a * a) + 0.39 * grain
    cap = np.clip((shoulder + 0.38) / 4.0, 0, 1)
    rounded = 1 - np.power(1 - cap, 2.3)
    top = rng.uniform(0.009, 0.021, len(centers))[stone]
    relief = top * rounded + grain * 0.0017 + rough * 0.005
    edge = np.clip(shoulder + 0.58, 0, 1)
    rock = np.array([rgb(t) for t in FLINT])[rng.integers(0, len(FLINT), len(centers))[stone]]
    rock = rock * (0.694 + 0.284 * rounded + 0.43 * rough + 0.041 * grain)[..., None]
    # A thin chalky edge and flecks of quartz catch the light.
    rock += np.clip(1.15 - abs(shoulder - 1.36), 0, 1)[..., None] * 15.0
    rock += np.maximum(grain - 0.57, 0)[..., None] * 44.0
    bed = rgb("95806f") * (0.88 + grain * 0.21 + rough * 0.34)[..., None]
    base = bed * (1 - edge[..., None]) + rock * edge[..., None]
    return np.clip(base, 0, 255).astype("uint8"), relief


def sheet(bay, far):
    base, height = rounded_flints()
    pad = ((GAP, GAP), (GAP, GAP))
    # Cut all four sections from one painting. Carry the neighbours into the padding.
    crop = slice(bay * TILE, (bay + 1) * TILE + 2 * GAP)
    band = np.pad(base, (*pad, (0, 0)), mode="wrap")[:, crop].copy()
    band[:12, :12] = 255
    if not far:
        # Reserve a square of the same stone wash used on Beckford's pavements.
        band = np.pad(band, ((0, 192), (0, 0), (0, 0)), constant_values=252)
        band[-192:, :192, :] = np.array(mineral().image().convert("RGB"))
    skin = Image.fromarray(band)
    if far:
        skin = skin.resize((skin.width // 2, skin.height // 2), Image.Resampling.LANCZOS)
        bump = None
    else:
        relief = np.pad(height, pad, mode="wrap")[:, crop].copy()
        relief[:12, :12] = 0
        bump = normals(np.pad(relief, ((0, 192), (0, 0))), WIDTH / TILE, sigma=0.58, wrap=False)
    return Pixels(skin.quantize(158, dither=0)), bump


def sway(x, bay):
    """Cubic shifts meet their neighbours with parallel kerbs."""
    u = x / WIDTH + 0.5
    return BENDS[bay] + (BENDS[bay + 1] - BENDS[bay]) * u * u * (3 - 2 * u)


def grade(x):
    return (x + HALF) * RISE / WIDTH


def ledge(x):
    """A level doorstep across the middle half of each plot."""
    return RISE * max(0, min(1, 0.5 + np.sign(x) * max(0, abs(x) / HALF - 0.5)))


def surface(m, bay, far):
    """A shallow crown drains to the two rows of dark setts in the gutters."""
    ns = 16 if far else 32
    across = 4 if far else 10
    shade = object()

    def sample(i, j):
        t = i / ns
        a = 2 * j / across - 1
        x = WIDTH * t - HALF
        z = sway(x, bay) + RADIUS * a
        y = grade(x) - 0.035 * a * a
        tone = tint("fffdf9", 1 - 0.065 * a * a)
        uv = (GAP + TILE * t, GAP + 0.25 * TILE * (1 + a))
        return V(x, y, z), tone, uv

    grid = [[sample(i, j) for j in range(across + 1)] for i in range(ns + 1)]
    for l, r in pairwise(grid):
        for j in range(across):
            p, c, uv = zip(l[j], l[j + 1], r[j + 1], r[j])
            m.face(p, c, Y, uv=uv, smooth=shade)
    for row, n in [(grid[0], -X), (grid[-1], X)]:
        for a, b in pairwise(row):
            p, q = a[0], b[0]
            m.face(
                [p, q, q - (q[1] - grade(q[0]) + 0.102) * Y, p - (p[1] - grade(p[0]) + 0.102) * Y],
                "7e6b59",
                n,
            )


def stone(m, corners, color, chamfer=0.016):
    """A dressed top slopes back to the dark edge of the neighbouring slab."""
    p = np.array(corners)
    rim = []
    for i, q in enumerate(p):
        for j in (i - 1, (i + 1) % 4):
            delta = p[j] - q
            rim.append(q + unit(delta) * min(chamfer, 0.15 * np.linalg.norm(delta)))
    middle = p.mean(0)
    top = np.array([s + 0.008 * unit(middle - s) for s in rim])
    # The same local patches recur with different grain at each stone.
    x, z = middle[0], middle[2]
    offset = (74 + (x + 2 * z) * 19 % 58, 2 * GAP + TILE / 2 + 56 + (6 * x - z) * 11 % 80)
    m.face(top, color, Y, uv=offset + (top[:, [0, 2]] - middle[[0, 2]]) * 128)
    for a, b in pairwise([*range(len(rim)), 0]):
        m.face(
            [rim[a] - 0.041 * Y, rim[b] - 0.041 * Y, top[b], top[a]],
            [tint(color, 0.59), tint(color, 0.66), color, color],
            Y,
        )


def verge(m, bay, side, far):
    """Gutter, half-round kerb and staggered flags that flare towards the bends."""
    rng = Random(510 + bay + side * 19)
    count = 16 if far else 32

    def point(x, d, h):
        return V(x, grade(x) + h, sway(x, bay) + side * d)

    def edge(x, t, h):
        kerb = sway(x, bay) + side * CURB
        return V(x, grade(x) * (1 - t) + ledge(x) * t + h, kerb * (1 - t) + side * HALF * t)

    def profile(x):
        return [
            point(x, RADIUS, -0.035),
            point(x, GUTTER, -0.035),
            point(x, GUTTER, 0.066),
            point(x, GUTTER + 0.026, 0.10 if far else 0.087),
            point(x, CURB, 0.10 if far else 0.087),
            edge(x, 0.5, 0.10 if far else 0.074),
            edge(x, 1, 0.10 if far else 0.074),
            V(x, -0.20 - bay * RISE, side * HALF),
        ]

    # The kerb and plinth continue through all the joints in the dressed stone.
    stations = np.linspace(-HALF, HALF, count + 1)
    for i, (x, u) in enumerate(pairwise(stations)):
        a, b = profile(x), profile(u)
        for j, (color, n) in enumerate(
            [
                ("544a41", Y),
                ("987a5e", -side * Z),
                ("cbb18c", Y),
                ("8b755c", Y),
                ("927f67", Y),
                ("927f67", Y),
                ("967560", side * Z),
            ]
        ):
            if far and 3 <= j <= 5:
                color = rng.choice(CAPS if j == 3 else FLAGS)
            m.face([a[j], a[j + 1], b[j + 1], b[j]], color, n)
        # The channel stones run twice as fast as the kerb stones.
        if not far:
            for d, w in ((RADIUS, 0.097), (RADIUS + 0.102, 0.095)):
                stone(
                    m,
                    [
                        point(x, d, -0.023),
                        point(u, d, -0.023),
                        point(u, d + w, -0.023),
                        point(x, d + w, -0.023),
                    ],
                    rng.choice(SETTS),
                    chamfer=0.009,
                )
        if not far and i % 2 == 0:
            v = stations[i + 2]
            stone(
                m,
                [
                    point(x, GUTTER + 0.024, 0.10),
                    point(v, GUTTER + 0.024, 0.10),
                    point(v, CURB, 0.10),
                    point(x, CURB, 0.10),
                ],
                rng.choice(CAPS),
            )
    for j in range(0 if far else 3):
        i = 0
        while i < count:
            run = rng.choice((2, 3, 3, 4))
            if i == 0 and j == 1:
                run = 1
            run = min(run, count // 4 - i % (count // 4))
            x, v = stations[i], stations[i + run]
            i += run
            top = 0.1 if j == 2 else rng.uniform(0.096, 0.1)
            color = rng.choice(FLAGS)
            a, b = j / 3, (j + 1) / 3
            stone(m, [edge(x, a, top), edge(v, a, top), edge(v, b, top), edge(x, b, top)], color)

    for x, normal in [(-HALF, -X), (HALF, X)]:
        row = profile(x)
        floor = -0.20 - bay * RISE
        # Close the riser, the edge behind the kerb and the end of the pavement.
        for j in (0, 2, 3, 4, 5):
            p, q = row[j], row[j + 1]
            m.face([p, q, V(x, floor, q[2]), V(x, floor, p[2])], "866e58", normal)


def cover(m, bay, far):
    """An inset drain cover with an oak leaf and two diagonal lifting keys."""
    lid = Mesh()
    iron = "414244"
    lid.lathe(
        (0, 0, 0), [(0.418, -0.024), (0.399, 0.007), (0.361, 0.007, "967e60"), (0.354, 0.004)], 12, iron
    )
    lid.lathe(
        (0, 0, 0),
        [(0.341, 0), (0.341, 0.012), (0.318, 0.018, "6c5b4c")],
        16,
        "555250",
        caps=(False, True),
    )
    if not far:
        for j in range(16):
            a = tau * j / 16
            v = V(cos(a), 0, sin(a))
            u = V(-v[2], 0, v[0])
            lid.cylinder(
                v * 0.285 + 0.013 * Y, v * 0.285 + 0.025 * Y, 0.013, "a8885f", 5, caps=(False, True)
            )
            if j % 4 in (1, 2):
                p = v * 0.28
                lid.beam(p - 0.061 * v + 0.021 * Y, p - 0.192 * v + 0.021 * Y, 0.012, 0.01, IRON, u)
        for j in (-1, 1):
            x = 0.2 * j
            lid.box((x, 0.021, 0), (0.044, 0.009, 0.103), "2f3432")
            lid.box((x, 0.028, 0), (0.061, 0.008, 0.016), "a18d6d")
        lid.cylinder(0.015 * Y, 0.033 * Y, 0.112, iron, 12, caps=(False, True))
        lid.box((0, 0.039, 0), (0.017, 0.02, 0.19), "b48e5f")
        for j in (-1, 1):
            for a in (-0.056, 0, 0.054):
                # Two rows of veins spring from the raised midrib.
                p = V(j * 0.006, 0.037, a)
                q = V(j * (0.066 - abs(a) * 0.4), 0.037, a + 0.038)
                lid.beam(p, q, 0.012, 0.014, "be9c65", Y)
    for p, c, *_ in lid.faces:
        pts = p.copy()
        pts[:, 2] += sway(0, bay)
        pts[:, 1] += grade(pts[:, 0])
        m.face(pts, c)


def rise(bay, far=False):
    color, normal = sheet(bay, far)
    m = Surface(paint=color, normal=normal, rough=0.8, repeat=False, relief=0.97)
    surface(m, bay, far)
    for side in (-1, 1):
        verge(m, bay, side, far)
    floor = -0.20 - bay * RISE
    for x, direction in ((-HALF, -X), (HALF, X)):
        edge = sway(x, bay)
        a = V(x, grade(x) - 0.102, edge - RADIUS)
        b = a + 2 * RADIUS * Z
        m.face([a, b, V(x, floor, b[2]), V(x, floor, a[2])], "856d56", direction)
    m.face([V(HALF * i, floor, HALF * j) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], "624b37", -Y)
    if bay in (0, 3):
        cover(m, bay, far)
    if far:
        # Texture coordinates are expressed in pixels, including the plain swatch.
        for _, _, uv, *_ in m.faces:
            uv *= 0.5
    return m


def entries():
    paving = []
    plots = []
    for i, key in enumerate(BAYS):
        h = i * RISE
        axis = f"Place at Y {h:g} m. The road centre shifts from Z {BENDS[i]:g} to {BENDS[i + 1]:g} m."
        name = ["Lower bend", "Lower return", "Upper bend", "Upper return"][i]
        paving.extend(
            [
                (key, name, axis, partial(rise, i), [key + "-distant"]),
                (key + "-distant", name + " · distant", axis, partial(rise, i, True), []),
            ]
        )
        top = h + RISE / 2 + STEP
        plots.append(
            (
                key,
                "Plot " + str(i + 1),
                f"Meet the {name.lower()} on either side of the street at Y {top:g} m.",
                partial(flat_plot, WIDTH, top + 0.20),
                [],
            )
        )
    plots.append(
        (
            "court",
            "Tree court",
            "Lay the root grille at the upper bend at Y 0.88125 m.",
            partial(flat_plot, WIDTH, 0.88125 + 0.20, True),
            [],
        )
    )
    plots.append(
        (
            "gate",
            "Gate apron",
            "A 7.5 m square level with the road at Y 1.25 m for the coaching house.",
            partial(flat_plot, 7.5, 1.45),
            [],
        )
    )
    yield (
        "pebble-rise",
        "River pebble lane",
        "Round flints and twin rows of dark setts wind uphill between narrow flagstone walks. Cast covers mark the ends.",
        "road lane pebbles cobblestones cobbles flint paving curb kerb path footway hill street slope curve bend pavement elevation",
        {
            "Origin": "Centre in plan at the lower road height",
            "Run": "6.25 m towards +X and 0.3125 m up per section",
            "Width": "6.25 m including both footways",
            "Order": "First through fourth. Begin at Y 0 for a common base at −0.20 m.",
        },
        (-28, 44),
        paving,
    )
    yield (
        "wayside-plot",
        "Hillside doorstep",
        "A level sandstone footing beside the curving pebble lane. The four bases keep door sills level with the middle of each pavement.",
        "foundation terrace plot pavement footway flags shop doorstep building slope plinth hill courtyard",
        {
            "Origin": "Centre of the level top",
            "Plots": "6.25 × 7.5 m. Centre the long axis at Z ±6.875 m.",
            "Layout": "Place the plots 6.25 m apart along X beside the corresponding sections of the pebble lane.",
        },
        (-25, 32),
        plots,
    )
    yield from garden_entries()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    items = {"beck-" + slug: fields for slug, *fields in entries()}
    if set(args.ids) - items.keys():
        parser.error("expected " + ", ".join(items))
    for key in args.ids or items:
        name, desc, tags, placement, view, choices = items[key]
        directory = args.output / key
        (directory / "states").mkdir(parents=True, exist_ok=False)
        meta = {
            "id": key,
            "name": name,
            "kind": "model",
            "category": "Architecture",
            "origin": "original",
            "scale": "Metres, Y up.",
            "createdFor": "Model Kit",
            "credit": "Model Kit workshop",
            "source": "Model Kit workshop",
            "license": "CC0-1.0",
            "provenance": "Original work by Codex for Model Kit. Editable in builders/models/beck_close.py.",
            "description": desc,
            "tags": ["beckford", *tags.split(), "stylized", "low-poly"],
            "placement": placement,
            "preview": dict(zip(("azimuth", "elevation"), view)),
            "defaultState": choices[0][0],
            "states": [],
        }
        for i, (s, label, note, make, lods) in enumerate(choices):
            state = {"id": s, "name": label, "description": note}
            if lods:
                state["lods"] = lods
            meta["states"].append(state)
            mesh = make()
            title = name + " · " + label
            data = mesh.glb(title, clip_name="Open the wicket") if key == "beck-yard-wicket" else mesh.glb(title)
            file = directory / ("states/" + s + ".glb" if i else "model.glb")
            file.write_bytes(data)
            print(key, s, sum(len(p) - 2 for p, *_ in mesh.faces), len(data))
        (directory / "metadata.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()

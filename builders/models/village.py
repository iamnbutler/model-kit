"""World Kit village. Run python builders/models/village.py -o _work/out wk-cob-cottage
from the repository root. Keep the public World Kit credits in each asset folder.

Work in metres on 2.5 m bays. Fit each elevation in local +Z and rotate into
place. Eave heights are taken at the wall, before the overhanging courses.
"""

import argparse
import sys
from itertools import pairwise
from math import sin
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
    sys.modules["village"] = sys.modules[__name__]

import thimblewick as t
from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import curve, palette
from thimblewick import CUT, IRON, STONE, panel

SLATES = "495d79"
TILES = "ae482c"
COB = "f4d8ab"
ROCK = ("b69e8b", "ad9582", "98877f", "bfaa93", "ad9e96", "a58c7d")


def blocks(m, w, h, bottom=0, z=0.036, size=0.68, rows=1, colors=ROCK):
    """Stagger stone faces and break the corners. Mortar is the wall behind."""
    for j in range(rows):
        pitch = h / rows
        n = round(w / size)
        edges = (
            [-w / 2]
            + [w * (i / n - 0.5) + size * (0.31 * (j % 2) + 0.13 * sin(i * 5 + j)) for i in range(1, n)]
            + [w / 2]
        )
        y = bottom + j * pitch
        for i, (a, b) in enumerate(pairwise(edges)):
            a, b = a + 0.012, b - 0.012
            cut = 0.033 + 0.02 * sin(i + 8 * j)
            u, v = y + 0.011, y + pitch - 0.011
            c = colors[(i * 7 + j * 3 + i // 4 + j // 3) % len(colors)]
            m.face(
                [
                    V(x, r, z)
                    for x, r in ((a, u + cut), (a + cut, u), (b, u), (b, v - cut), (b - cut, v), (a, v))
                ],
                c,
                Z,
            )


def cladding(m, w, h, style, base=0, far=False):
    if style == "boards":
        n = round(h / 0.25)
        for i in range(n):
            c = tint("65423c", 1 + 0.076 * sin(i * 12.9))
            m.plane(
                V(0, base + h * (i + 0.5) / n, 0.035), w, h / n - 0.018, [c, c, tint(c, 0.84), tint(c, 0.84)]
            )
    elif style == "stone" and not far:
        blocks(m, w, h, base, 0.017, 0.78, round(h / 0.37))
    if style != "stone" or far:
        panel(m, 0, base + 0.172, 0.057, w, 0.344, 0.09, "766259")
        if not far:
            blocks(m, w, 0.344, base, 0.068)
    panel(m, 0, base + 0.379, 0.088, w, 0.086, 0.107, STONE if style != "boards" else CUT)


def tiled(m, length, half, h, color, rows=8, rise=2.28, offset=0, far=False):
    profile = curve(half + 0.46, h - 0.17, h + rise, rows, 0.32)
    roof = Mesh()
    t.roof(roof, length, profile, palette(color), far)
    m.put(roof, offset * X, rot(90))
    return profile


def stack(m, x, base, top, z=0, twin=False, far=False):
    t.chimney(m, x, z, base, top, 0.73, twin=twin, far=far)
    if not twin:
        m.lathe(
            V(x, top, z),
            [(0.21, 0), (0.17, 0.27), (0.222, 0.28), (0.222, 0.37), (0.13, 0.37), (0.13, 0.16, IRON)],
            8,
            "ae5033",
            caps=(False, True),
        )


def entry(m, x, paint, low=False, bottom=0):
    from streets import round_door, threshold

    sub = Mesh()
    threshold(sub, x, 1.48)
    if low:
        t.door(sub, x, 0.136, 1.16, 1.68, paint, True)
    else:
        round_door(sub, x, 0.133, 1.34, 2.43, paint)
    m.put(sub, Y * bottom + Z * 0.055)


def main():
    import village_green
    import village_halls
    import village_houses
    import village_paths
    import village_timber

    families = (village_houses, village_timber, village_halls, village_green, village_paths)
    registry = {k: f for f in families for k in f.MODELS}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="+", choices=registry)
    args = parser.parse_args()
    for key in args.ids:
        family = registry[key]
        for i, state in enumerate(family.MODELS[key]):
            mesh = family.build(key, state)
            n = sum(len(p) - 2 for p, *_ in mesh.faces)
            data = mesh.glb(key)
            print(key, state, n, len(data))
            if n >= 6000 or len(data) >= 2_000_000:
                raise ValueError(f"{key} {state} exceeds the building budget")
            path = args.output / key / (f"states/{state}.glb" if i else "model.glb")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


if __name__ == "__main__":
    main()

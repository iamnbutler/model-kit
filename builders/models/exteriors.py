"""Build one or more exteriors whose original game credits stay in metadata.json.

python builders/models/exteriors.py -o _work/village tw-blue-gable-cottage
"""

import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import coast
import conservatory
import cottages
import crofts
import gearhouse
import millwright
import observatory
import rows
import shops
import watermill

FAMILIES = (coast, conservatory, cottages, crofts, gearhouse, millwright, observatory, rows, shops, watermill)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    root = args.output.resolve()
    kit = Path(__file__).resolve().parents[2] / "kit"
    if args.output.is_symlink() or root.exists() or any(p.exists() and p.samefile(kit) for p in root.parents):
        parser.error("Choose a new directory outside kit/")
    models = {key: family for family in FAMILIES for key in family.MODELS}
    if not set(args.ids) <= models.keys():
        parser.error("Choose from " + ", ".join(models))
    for key in dict.fromkeys(args.ids):
        family = models[key]
        for i, state in enumerate(family.states(key)):
            mesh = family.build(key, state)
            triangles = sum(len(face[0]) - 2 for face in mesh.faces)
            data = mesh.glb(key)
            if triangles >= 6000 or len(data) >= 2_000_000:
                raise ValueError(
                    f"{key} {state} exceeds the building budget ({triangles} triangles, {len(data)} bytes)"
                )
            path = root / key / (f"states/{state}.glb" if i else "model.glb")
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
            print(path, triangles, len(data))


if __name__ == "__main__":
    main()

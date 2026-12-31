"""Rebuild food, hats, animals, plants, lamps and other small props.

python builders/models/props.py -o _work/pantry tw-berry-jam mb-fluted-pumpkin
"""

import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import bakes
import brassware
import canopy
import crockery
import larder
import menagerie
import millinery
import potting_bench
import quayside
import turnery

FAMILIES = (bakes, brassware, canopy, crockery, larder, menagerie, millinery, potting_bench, quayside, turnery)
MODELS = {key: states for family in FAMILIES for key, states in family.MODELS.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    dest = args.output.resolve()
    kit = Path(__file__).resolve().parents[2] / "kit"
    if args.output.is_symlink() or dest.exists() or any(p.exists() and p.samefile(kit) for p in dest.parents):
        parser.error("Choose a new folder outside kit/")
    if not set(args.ids) <= MODELS.keys():
        parser.error("Choose from " + ", ".join(sorted(MODELS)))
    for key in dict.fromkeys(args.ids):
        for index, (state, build) in enumerate(MODELS[key].items()):
            path = dest / key / (f"states/{state}.glb" if index else "model.glb")
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as file:
                file.write(build().glb(key))
            print(path)


if __name__ == "__main__":
    main()

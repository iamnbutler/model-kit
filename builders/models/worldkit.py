"""Rebuild selected World Kit adaptations from their editable dimensions.

python builders/models/worldkit.py -o _work/parish wk-parish-chapel wk-lychgate
"""

import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import crops
import encampment
import farmyard
import harvest
import parish
import smithy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    dest = args.output.resolve()
    kit = Path(__file__).resolve().parents[2] / "kit"
    if (
        args.output.is_symlink()
        or dest.exists()
        or any(p.exists() and p.samefile(kit) for p in dest.parents)
    ):
        parser.error("Specify a new folder outside kit/")
    models = {
        **parish.MODELS,
        **crops.MODELS,
        **harvest.MODELS,
        **farmyard.MODELS,
        **smithy.MODELS,
        **encampment.MODELS,
    }
    if not set(args.ids) <= models.keys():
        parser.error("Choose from " + ", ".join(sorted(models)))
    for key in dict.fromkeys(args.ids):
        for index, (state, build) in enumerate(models[key].items()):
            path = dest / key / (f"states/{state}.glb" if index else "model.glb")
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as file:
                file.write(build().glb(key))
            print(path)


if __name__ == "__main__":
    main()

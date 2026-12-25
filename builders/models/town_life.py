"""Village buildings. From the repository root with the builders dependencies:

python builders/models/town_life.py -o _work/town [town-post-office ...]
Previews are made separately with the Model Kit viewer.
"""

import argparse
import json
import sys
from pathlib import Path


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
    import town_civic
    import town_homes
    import town_shops
    import town_square
    import town_trades

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    plans = {
        "town-" + key: (module, func, name, tags, description, view)
        for module in (
            town_square,
            town_homes,
            town_trades,
            town_shops,
            town_civic,
        )
        for key, func, name, tags, description, view in module.PLANS
    }
    unknown = set(args.ids) - plans.keys()
    if unknown:
        parser.error("Unknown building " + ", ".join(sorted(unknown)))
    for key in args.ids or plans:
        module, func, name, tags, description, view = plans[key]
        target = args.o / key
        target.mkdir(parents=True, exist_ok=True)
        model = func()
        triangles = sum(len(f[0]) - 2 for f in model.faces)
        glb = model.glb(key)
        if triangles >= 6000 or len(glb) >= 2_000_000:
            raise ValueError(f"{key} exceeds the building budget")
        print(key, triangles, len(glb), flush=True)
        data = dict(
            id=key,
            name=name,
            category="Buildings",
            kind="model",
            origin="original",
            scale="Metres, Y up.",
            credit="Model Kit workshop",
            license="CC0-1.0",
            createdFor="Model Kit",
            source="Model Kit workshop",
            provenance=f"Original procedural building by Codex for Model Kit. Plan in builders/models/{module.__name__}.py. Rebuild with builders/models/town_life.py. Uses shared Thimblewick exterior details.",
            description=description,
            tags=list(dict.fromkeys((tags + " building village town architecture low-poly stylized town-life").split())),
            preview=dict(azimuth=view[0], elevation=view[1]),
        )
        (target / "metadata.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        (target / "model.glb").write_bytes(glb)


if __name__ == "__main__":
    main()

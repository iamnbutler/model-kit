"""Movable fittings and props for the inn. Run with -o DIR and, optionally, a list of IDs.

Every part is usable on its own. A state is a replacement at the same origin.
The counter is fronted towards the customers, all other stations face the cook.
"""

import argparse
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "shared"))
    sys.modules["inn"] = sys.modules["__main__"]

from catalog_fields import classification

MODELS = {}
MODULES = ["inn_bar", "inn_stoneware", "inn_fire", "inn_room", "inn_keeping", "inn_oddments"]


def model(slug, name, section, tags, materials, view, description, *, states=None, small=False):
    """Register a stand-alone model. Use the Kit's stored classification on rebuild."""
    key = "inn-" + slug
    category, section = section.split("/")
    if key in MODELS:
        raise ValueError(f"Repeated ID {key}")

    def put(builder):
        info = {
            "id": key,
            "name": name,
            "kind": "model",
            "category": category,
            "section": section,
            "tags": tags.split(),
            "materials": materials.split(),
            "styles": ["stylized"],
        }
        if (HERE.parents[1] / "kit" / "originals" / key / "metadata.json").is_file():
            info.update(classification(key))
        info.update(
            origin="original",
            scale="Metres, Y up. Sized for the tableware in the cooking game set."
            if small
            else "Metres, Y up. Fits a 1 m grid.",
            credit="Model Kit workshop",
            license="CC0-1.0",
            createdFor="Undercooked · Dungeon tavern set",
            source=f"builders/models/{builder.__module__}.py",
            provenance="Original procedural forms and surface painting by Codex for Model Kit.",
            description=description,
            preview={"azimuth": view[0], "elevation": view[1]},
        )
        if states:
            info["defaultState"] = next(iter(states))
            info["states"] = [
                {"id": k, "name": k.replace("-", " ").capitalize(), "description": v} for k, v in states.items()
            ]
        MODELS[key] = info, builder
        return builder

    return put


def load():
    for module in MODULES:
        importlib.import_module(module)
    return MODELS


def export(dest, key):
    info, builder = MODELS[key]
    folder = dest / key
    folder.mkdir(exist_ok=True, parents=True)
    for i, row in enumerate(info.get("states", [{}])):
        state = row.get("id")
        path = folder / (f"states/{state}.glb" if i else "model.glb")
        path.parent.mkdir(parents=True, exist_ok=True)
        piece = builder(state) if state else builder()
        data = piece.glb(key)
        path.write_bytes(data)
        print(path, len(data), flush=True)
    (folder / "metadata.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    load()
    unknown = set(args.ids) - set(MODELS)
    if unknown:
        parser.error("Unknown: " + ", ".join(sorted(unknown)))
    for key in args.ids or MODELS:
        export(args.output, key)


if __name__ == "__main__":
    main()

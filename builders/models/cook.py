"""Export the cooking game set: counters, food, tools, dining rooms and staff.

python builders/models/cook.py -o _work/cook [cook-counter cook-patty ...]

Each builder registers its models with @entry. Models go to one folder each
with their states and metadata.json. Recipes come from cook_scenes.py. The kit
JSON owns the category, section, tags and materials.
"""

import argparse
import importlib
import json
import sys
from pathlib import Path

from catalog_fields import classification

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
    # The builders import this file by name. Let them find this copy.
    sys.modules["cook"] = sys.modules["__main__"]

MODULES = ["cook_counters", "cook_stations", "cook_gadgets", "cook_tools", "cook_tableware", "cook_produce", "cook_meat", "cook_bakes", "cook_dishes", "cook_dining", "cook_decor", "cook_rooms", "cook_service", "cook_people", "cook_effects"]
CREDIT, SET = "Model Kit workshop", "Cooking game set"
SCALE = {
    "life": "Metres, Y up. Fits a 1 m grid.",
    "game": "Metres, Y up. Drawn about twice life size, to read from above on a 1 m grid.",
}
MODELS = {}


def entry(key, name, view, text=None, *, scale="game", titles=None, views=None, **states):
    """Register a builder. Keyword arguments name its states and describe them, the default first.

    view is the preview's azimuth and elevation. views overrides it for some states.
    """

    def register(build):
        rows = [(None, None, text)] if not states else [(k.replace("_", "-"), (titles or {}).get(k) or k.replace("_", " ").capitalize(), v) for k, v in states.items()]
        MODELS[key] = dict(name=name, view=view, states=rows, scale=scale, build=build, source=build.__module__, text=text, views={k.replace("_", "-"): v for k, v in (views or {}).items()})
        return build

    return register


def load():
    for name in MODULES:
        if (Path(__file__).parent / f"{name}.py").exists():
            importlib.import_module(name)
    return MODELS


def look(view):
    return view if isinstance(view, dict) else {"azimuth": view[0], "elevation": view[1]}


def metadata(key):
    row = MODELS[key]
    first = row["states"][0]
    info = {
        "id": key,
        "name": row["name"],
        **classification(key),
        "origin": "original",
        "scale": SCALE[row["scale"]],
        "credit": CREDIT,
        "license": "CC0-1.0",
        "createdFor": SET,
        "source": f"builders/models/{row['source']}.py",
        "provenance": "Original procedural geometry, painted textures and motion by Claude for Model Kit.",
        "description": row["text"] or first[2],
        "preview": look(row["views"].get(first[0], row["view"])),
    }
    if first[0]:
        info["defaultState"] = first[0]
        info["states"] = [{"id": s, "name": label, "description": about, **({"preview": look(row["views"].get(s, row["view"]))} if row["views"] and i else {})} for i, (s, label, about) in enumerate(row["states"])]
    return info


def build(key, state=None):
    f = MODELS[key]["build"]
    piece = f(state) if state else f()
    return piece.glb(key), piece


def write(dest, key):
    folder = dest / key
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "metadata.json").write_text(json.dumps(metadata(key), indent=2, ensure_ascii=False) + "\n")
    for i, (state, *_) in enumerate(MODELS[key]["states"]):
        path = folder / (f"states/{state}.glb" if i else "model.glb")
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(build(key, state)[0])
        print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    load()
    from cook_scenes import RECIPES, recipe

    known = {**dict.fromkeys(MODELS, write), **dict.fromkeys(RECIPES, recipe)}
    if unknown := set(args.ids) - known.keys():
        parser.error("Unknown: " + ", ".join(sorted(unknown)))
    for key in args.ids or known:
        known[key](args.output, key)


if __name__ == "__main__":
    main()

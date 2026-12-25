"""Village buildings. From the repository root with the builders dependencies:

python builders/models/town_life.py -o _work/town [town-post-office ...]
Previews are made separately with the Model Kit viewer.
"""

import argparse
import json
import sys
from pathlib import Path


def write_model(model, key, path):
    triangles = sum(len(f[0]) - 2 for f in model.faces)
    glb = model.glb(key)
    if triangles >= 6000 or len(glb) >= 2_000_000:
        raise ValueError(f"{key} exceeds the building budget")
    print(key, path.stem, triangles, len(glb), flush=True)
    path.write_bytes(glb)


def write_conditions(target, slug, data):
    import town_weather as weather

    if slug not in weather.PLANS:
        return
    states = [{"id": "intact", "name": "Intact", "description": data["description"]}]
    (target / "states").mkdir(exist_ok=True)
    for state, description in zip(weather.states(slug), weather.DESCRIPTIONS[slug], strict=True):
        model = weather.build(slug, state)
        write_model(model, data["id"], target / "states" / (state + ".glb"))
        info = {"id": state, "name": state.capitalize(), "description": description}
        if view := weather.VIEWS.get(slug, {}).get(state):
            info["preview"] = {"azimuth": view[0], "elevation": view[1]}
        states.append(info)
    data["defaultState"] = "intact"
    data["states"] = states
    data["tags"] += ["weathered", "neglected", "derelict", "ruined", "ruins", "abandoned"]
    if weather.PLANS[slug].wild:
        data["tags"].extend(["overgrown", "ivy"])


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
    import town_civic
    import town_finish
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
        slug = key.removeprefix("town-")
        write_model(town_finish.finish(func()), key, target / "model.glb")
        data = {
            "id": key,
            "name": name,
            "category": "Buildings",
            "kind": "model",
            "origin": "original",
            "scale": "Metres, Y up.",
            "credit": "Model Kit workshop",
            "license": "CC0-1.0",
            "createdFor": "Model Kit",
            "source": "Model Kit workshop",
            "provenance": f"Original procedural building by Codex for Model Kit. Plan in builders/models/{module.__name__}.py. Rebuild with builders/models/town_life.py. Uses shared Thimblewick exterior details.",
            "description": description,
            "tags": list(
                dict.fromkeys(
                    (tags + " building village town architecture low-poly stylized town-life").split()
                )
            ),
            "preview": {"azimuth": view[0], "elevation": view[1]},
        }
        write_conditions(target, slug, data)
        (target / "metadata.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()

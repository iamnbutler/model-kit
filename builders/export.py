"""Export one edited model or recipe to a new directory outside kit/."""
import argparse
import importlib
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "kit"


def source(key):
    if re.fullmatch(r"[a-z0-9-]+", key):
        for folder, filename in (("originals", "metadata.json"), ("sourced", "metadata.json"), ("recipes", "recipe.json")):
            path = KIT / folder / key / filename
            if not path.is_file():
                continue
            row = json.loads(path.read_bytes())
            file = row.get("source", "").partition("#")[0]
            if (re.fullmatch(r"builders/models/\w+\.py", file)
                    and (HERE.parent / file).is_file() and row["id"] == key):
                return row, Path(file).stem
    raise ValueError(f"No Python builder for {key}")


def export(row, module):
    from build import ident

    key = row["id"]
    files = {}

    def add(slug, name, category, tags, description, build, view=(29, 23), *,
            base=("near", "Close view"), states=(), **notes):
        if ident(slug) != key:
            return
        # The saved entry owns classification, credit, license and detail groupings.
        row.update(description=description.strip(),
                   preview=view if isinstance(view, dict) else dict(azimuth=view[0], elevation=view[1]))
        for field in ("family", "summary"):
            if field in notes:
                row[field] = notes[field]
        recipe = row["kind"] != "model"
        if recipe:
            row["parts"] = build
        else:
            files["model.glb"] = build().glb(key)
            if states:
                states = [(*base, row["description"]), *states]

        previous = {s["id"]: s for s in row.pop("states", [])}
        row.pop("defaultState", None)
        # A recipe may also have variants contributed by other builders.
        # Retain their editable placements, attribution and detail groups.
        ids = {s[0] for s in states}
        variants = [s for key, s in previous.items() if recipe and s.get("source") and key not in ids]
        if states:
            row["defaultState"] = states[0][0]
            row["states"] = []
            ids.update(s["id"] for s in variants)
            for sid, title, text, *alternate in states:
                if not re.fullmatch(r"[a-z0-9-]+", sid):
                    raise ValueError(f"Invalid state ID {sid}")
                state = dict(id=sid, name=previous.get(sid, {}).get("name", title), description=text)
                lods = [s for s in previous.get(sid, {}).get("lods", []) if s in ids]
                if lods:
                    state["lods"] = lods
                if alternate:
                    if recipe:
                        state["parts"] = alternate[0]
                    else:
                        files[f"states/{sid}.glb"] = alternate[0]().glb(key)
                row["states"].append(state)
            row["states"].extend(variants)
        filename = "recipe.json" if recipe else "metadata.json"
        files[filename] = (json.dumps(row, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()

    module.make(add)
    if not files:
        raise ValueError(f"{module.__name__} did not register {key}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="kit ID, e.g. lb-door-ring")
    parser.add_argument("-o", "--output", type=Path, required=True, help="new directory")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(HERE / "shared"), str(HERE / "models"), str(HERE.parent / "bin")]
    try:
        requested = args.output.expanduser()
        dest = requested.resolve()
        # samefile also catches "KIT" on case-insensitive filesystems.
        if requested.is_symlink() or dest.exists() or any(
            p.is_dir() and p.samefile(KIT) for p in dest.parents
        ):
            parser.error("Choose a new directory outside kit/")
        row, name = source(args.id)
        files = export(row, importlib.import_module(name))
        dest.mkdir(parents=True)
        for path, data in files.items():
            target = dest / path
            target.parent.mkdir(exist_ok=True)
            with target.open("xb") as f:
                f.write(data)
            print(target)
    except ModuleNotFoundError as exc:
        parser.error(f"Missing {exc.name}. See builders/README.md for dependencies.")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

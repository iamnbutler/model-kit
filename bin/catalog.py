"""Read models and recipes straight from kit/. A state selects a file or a list of parts."""

import json
import os
import re
import shutil
import struct
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

import budgets
from assembly import placement
from bounds import rest_bounds
from glb import check_glb, parse_json, require

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "kit"
SHELVES = {"model": "models", "assembly": "assemblies", "scene": "scenes"}
DIRECTORIES = ("originals", "sourced", "recipes")
# Bump when the same GLB can yield different measurements, as with skinned bounds.
MEASUREMENT_VERSION = 2
# Reserve common material, style and technical terms for their dedicated fields.
NON_SUBJECTS = frozenset("""
    wood timber wooden brass iron metal steel bronze copper glass gold silver zinc enamel
    fabric cloth canvas linen silk wool wicker ceramic stone marble plaster slate leather
    paper clay plastic rubber wax low-poly stylized stylised detailed animated animation
    lod textured modular original sourced
""".split())
ID = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def check_id(key):
    require(isinstance(key, str) and re.fullmatch(ID, key), "expected a lowercase slug for the ID")
    return key


def folder(row):
    return KIT / row["directory"] / row["id"]


def sidecar(row):
    return folder(row) / ("recipe.json" if row["kind"] != "model" else "metadata.json")


def alternate(row):
    return row.get("state") != row.get("defaultState")


def glb_path(row):
    if alternate(row):
        return folder(row) / "states" / (row["state"] + ".glb")
    return folder(row) / "model.glb"


def preview_path(row):
    if alternate(row):
        return folder(row) / "states" / (row["state"] + ".webp")
    return folder(row) / "preview.webp"


def regular(path):
    require(path.is_file() and path.resolve() == path, f"missing file or symlink: {path}")
    return path


def write_cache(path, data):
    """Publish complete files even when the server and CLI run together."""
    if path.parent.resolve() != path.parent:
        raise OSError("linked cache directory")
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        tmp = Path(directory) / path.name
        tmp.write_bytes(data)
        tmp.replace(path)


def select(row, state=None):
    """Each measured choice is complete, so switching back restores the default parts too."""
    if state is None or state == row.get("state"):
        return row
    choice = next((s for s in row.get("states", []) if s["id"] == state), None)
    require(choice, f"unknown state {state} on {row['id']}")
    view = dict(row, state=state, stateName=choice["name"])
    view.update({k: v for k, v in choice.items() if k not in ("id", "name", "lods")})
    return view


def views(row):
    if "states" in row:
        for choice in row["states"]:
            yield select(row, choice["id"])
    else:
        yield row


def lookup(rows, key, state=None):
    require(key in rows, f"unknown ID {key}")
    return select(rows[key], state)


def categories(row):
    """One entry may be browsed in more than one category."""
    return (row["category"], *row.get("alsoIn", []))


def metadata(raw, kind, directory=None):
    """Fill in presentation defaults. Source and credit are plain text supplied by the author."""
    row = parse_json(raw)
    check_id(row.get("id"))
    if kind == "recipe":
        require(row.get("kind") in ("assembly", "scene"), "set recipe kind to assembly or scene")
    else:
        require(row.setdefault("kind", "model") == "model", "expected a model")
    row.setdefault("description", "")
    row.setdefault("scale", "Metres, Y up.")
    row.setdefault("origin", "adaptation" if directory == "sourced" or row.get("sourcedInputs") else "original")
    for field in ("name", "category", "section"):
        value = row.get(field)
        require(isinstance(value, str) and value and value == value.strip(), f"missing or invalid {field}")
    require(row["category"] != "Objects", "choose a specific category")
    if "alsoIn" in row:
        extra = row["alsoIn"]
        require(isinstance(extra, list) and all(isinstance(c, str) and c.strip() == c and c for c in extra),
                "expected additional category names")
        require(len({c.casefold() for c in categories(row)}) == len(extra) + 1, "duplicate category")
    for field in ("source", "credit", "license", "description", "origin", "provenance", "notes"):
        require(isinstance(row.get(field, ""), str), f"expected text for {field}")
    for field in ("tags", "materials", "styles", "sourcedInputs", "references"):
        values = row.get(field, [])
        require(isinstance(values, list) and all(isinstance(x, str) and x for x in values),
                f"{field} must be a list of strings")
    require(1 <= len(row.get("tags", [])) <= 3, "use one to three subject tags")
    require(NON_SUBJECTS.isdisjoint(row["tags"]), "keep materials, styles and technical terms out of tags")
    seen = set()
    for field in ("tags", "materials", "styles"):
        for term in row.setdefault(field, []):
            require(re.fullmatch(ID, term) and term not in seen, f"invalid or repeated {field} term: {term}")
            seen.add(term)
    for url in row.get("references", []):
        link = urlsplit(url)
        require(link.scheme in ("https", "http") and link.hostname, f"invalid reference {url}")
    require((kind == "recipe") == ("parts" in row), "only a recipe has parts")
    require("state" not in row, "use defaultState to name the default selection")
    if "states" in row or "defaultState" in row:
        choices = row.get("states")
        require(isinstance(choices, list) and choices, "expected named states")
        ids = set()
        for s in choices:
            require(isinstance(s, dict), "expected a state object")
            require(not s.keys() & {"kind", "scope", "directory", "category", "alsoIn", "section", "tags", "materials",
                                    "styles", "state", "states", "defaultState"},
                    "invalid state field")
            key = check_id(s.get("id"))
            require(key not in ids, f"duplicate state {key}")
            ids.add(key)
            s.setdefault("name", key.replace("-", " ").capitalize())
            s.setdefault("description", row["description"])
            require(isinstance(s["name"], str) and isinstance(s["description"], str), "invalid state text")
            require(("parts" in s) == (kind == "recipe" and key != row.get("defaultState")),
                    "only alternate recipe states have their own parts")
        require(row.get("defaultState") in ids, "missing default state")
        grouped = set()
        for s in choices:
            if "lods" in s:
                levels = s["lods"]
                require(isinstance(levels, list) and levels, "expected an array of lighter state IDs")
                for key in [s["id"], *levels]:
                    require(key in ids and key not in grouped, f"unknown or repeated detail state {key}")
                    grouped.add(key)
    return row


def measure(path):
    with path.open("rb") as f:
        doc = check_glb(f)
        bounds = rest_bounds(f, doc)
    count = 0
    pending = list(doc["scenes"][doc.get("scene", 0)]["nodes"])
    while pending:
        node = doc["nodes"][pending.pop()]
        pending.extend(node.get("children", []))
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                mode = prim.get("mode", 4)
                require(mode in (4, 5, 6), "expected triangles")
                index = prim.get("indices", prim["attributes"]["POSITION"])
                n = doc["accessors"][index]["count"]
                count += n // 3 if mode == 4 else max(0, n - 2)
    require(count > 0, "empty geometry")
    dimensions = bounds and [round(b - a, 6) for a, b in zip(bounds["min"], bounds["max"])]
    return dict(triangles=count, sizeBytes=path.stat().st_size, animated=bool(doc.get("animations")),
                dimensionsMeters=dimensions, boundsMeters=bounds)


def check_preview(path):
    with path.open("rb") as f:
        header = f.read(20)
    require(len(header) == 20 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"
            and header[12:16] in (b"VP8 ", b"VP8L", b"VP8X")
            and struct.unpack_from("<I", header, 4)[0] + 8 == path.stat().st_size,
            f"expected a WebP preview at {path}")


def components(parts, rows):
    require(isinstance(parts, list) and len(parts) >= 2, "an assembly or scene needs at least two placements")
    for part in parts:
        placement(part)
        child = lookup(rows, check_id(part.get("id")), part.get("state"))
        require(child["kind"] == "model", f"{part['id']} is not a model")
        yield child


def describe(row, rows, stats):
    """Count every placement, but only download each distinct component file once."""
    choices = row.get("states", [{}])
    # A selection made from another state must restore the original camera
    # and attribution just as it restores the original parts.
    for field in ("source", "creatorModel", "summary", "preview"):
        if any(field in s for s in choices):
            for s in choices:
                s.setdefault(field, row.get(field))
    for choice in choices:
        view = dict(row, state=choice.get("id"))
        if row["kind"] == "model":
            choice.update(stats(glb_path(view)), usedIn=[])
        else:
            parts = choice.setdefault("parts", row["parts"])
            children = list(components(parts, rows))
            distinct = {glb_path(c): c for c in children}
            choice["subjects"] = sorted({word for c in children for word in (c["name"], *c["tags"])})
            choice.update(triangles=sum(c["triangles"] for c in children),
                          sizeBytes=sum(c["sizeBytes"] for c in distinct.values()),
                          animated=any(c["animated"] for c in children))
            # An omitted state resolves to the component's default. Store the exact recipe route.
            route = row["id"] + ("/" + view["state"] if alternate(view) else "")
            for child in distinct.values():
                child["usedIn"].append(route)
    main = next(s for s in choices if s.get("id") == row.get("defaultState"))
    if row["kind"] == "model":
        tier = budgets.tier({**row, **main})
        for choice in choices:
            choice["cost"] = budgets.assess(choice, tier)
    if "states" in row:
        row.update(state=main["id"], stateName=main["name"])
    row.update({k: v for k, v in main.items() if k not in ("name", "id", "lods")})
    return row


def load(validate=False, *, measurements=None):
    # Only the expensive geometry measurements are cached. Always read the editable JSON.
    cache = ROOT / ".cache" / "measurements.json"
    saved, current = {}, {}
    if not validate and cache.is_file():
        try:
            saved = parse_json(cache.read_bytes())
        except (OSError, ValueError):
            pass

    def stats(path):
        info = regular(path).stat()
        stamp = [MEASUREMENT_VERSION, info.st_mtime_ns, info.st_ctime_ns, info.st_size]
        key = path.relative_to(KIT).as_posix()
        old = saved.get(key)
        values = measurements.get(key) if measurements else None
        if values is None:
            values = old[1] if old and old[0] == stamp else measure(path)
        current[key] = [stamp, values]
        return values

    rows = {}
    for directory in DIRECTORIES:
        shelf = KIT / directory
        require(shelf.is_dir() and shelf.resolve() == shelf, f"missing or linked {shelf}")
        for base in sorted(shelf.iterdir()):
            if base.name.startswith("."):
                continue
            try:
                kind = "recipe" if directory == "recipes" else "model"
                path = base / ("recipe.json" if kind == "recipe" else "metadata.json")
                row = metadata(regular(path).read_bytes(), kind, directory)
                key = row["id"]
                require(key == base.name and key not in rows, "mismatched or duplicate ID")
                row["directory"] = directory
                row["scope"] = SHELVES[row["kind"]]
                rows[key] = describe(row, rows, stats)
                if validate:
                    for view in views(row):
                        check_preview(regular(preview_path(view)))
            except (ValueError, KeyError, IndexError, TypeError, AttributeError, OSError) as exc:
                raise ValueError(f"{base.name}: {exc}") from exc

    if current != saved:
        try:
            write_cache(cache, json.dumps(current).encode())
        except OSError:
            pass  # Read-only checkouts work too.
    return rows


def add(source, preview=None, glb=None):
    """Check a new folder before making it visible. Never replace another entry."""
    row = metadata(source.read_bytes(), "model" if glb else "recipe")
    directory = "recipes" if not glb else "originals" if row["origin"] == "original" else "sourced"
    key = row["id"]
    require(not any(os.path.lexists(KIT / s / key) for s in DIRECTORIES), f"ID already exists: {key}")
    rows = {} if glb else load()
    dest = KIT / directory / key
    require(dest.parent.resolve() == dest.parent, "linked kit directory")
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".new-") as name:
        tmp = Path(name) / key
        tmp.mkdir()
        (tmp / ("metadata.json" if glb else "recipe.json")).write_bytes(encode(row))
        for state in row.get("states", [{}]):
            other = state.get("id") != row.get("defaultState")
            stem = Path("states") / state["id"] if other else Path("preview")
            target = tmp / stem.with_suffix(".webp")
            target.parent.mkdir(exist_ok=True)
            image = preview if preview and not other else source.parent / stem.with_suffix(".webp")
            shutil.copyfile(image, target)
            check_preview(target)
            if glb:
                path = stem.with_suffix(".glb") if other else Path("model.glb")
                shutil.copyfile(source.parent / path if other else glb, tmp / path)
                measure(tmp / path)
            else:
                list(components(state.get("parts", row["parts"]), rows))
        tmp.rename(dest)
    return dest

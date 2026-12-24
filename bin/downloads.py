"""Selected files, editable recipe packs, and the complete kit download."""

import io
import zipfile

import catalog
from assembly import compose
from catalog import glb_path, lookup, preview_path, regular, sidecar
from glb import parse_json


def metadata(row):
    """A single download contains just the chosen state, even for a named default."""
    raw = regular(sidecar(row)).read_bytes()
    if "state" not in row:
        return raw
    result = parse_json(raw)
    result.pop("states")
    result.pop("defaultState")
    result["description"] = row["description"]
    if row["kind"] == "recipe":
        result["parts"] = row["parts"]
    note = f"Exported state {row['state']} ({row['stateName']})."
    result["notes"] = (result.get("notes", "") + " " + note).strip()
    return catalog.encode(result)


def path(row):
    """Alternate recipes share one editable source. Give CLI consumers a usable selection."""
    if row["kind"] == "model":
        return glb_path(row)
    if not catalog.alternate(row):
        return sidecar(row)
    target = catalog.ROOT / ".cache" / "recipes" / row["id"] / (row["state"] + ".json")
    data = metadata(row)
    if not target.is_file() or regular(target).read_bytes() != data:
        catalog.write_cache(target, data)
    return target


def payload(rows, row):
    if row["kind"] == "model":
        return regular(glb_path(row)).read_bytes()

    def read(key, state=None):
        return regular(glb_path(lookup(rows, key, state))).read_bytes()

    # A license on the arrangement alone doesn't describe a mixed set of inputs.
    if any(rows[p["id"]].get("license") != row.get("license") for p in row["parts"]):
        row = dict(row, license=None)
    return compose(row, read)


def credit(row):
    title = f"{row['name']} ({row['id']})"
    if "state" in row:
        title += f" · {row['stateName']} ({row['state']})"
    lines = [title, row.get("credit"), row.get("source"), row.get("provenance")]
    if row.get("sourcedInputs"):
        lines.append("Sourced " + ", ".join(row["sourcedInputs"]))
    lines.extend(row.get("references", []))
    if row.get("license"):
        lines.append(row["license"])
    return "\n".join(filter(None, lines))


def pack(rows, row):
    parts = {}
    for part in row.get("parts", []):
        child = lookup(rows, part["id"], part.get("state"))
        name = "parts/" + child["id"] + "/"
        if catalog.alternate(child):
            name += "states/" + child["state"] + "/"
        parts[name] = child
    records = [row, *parts.values()]
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as archive:
        archive.writestr(sidecar(row).name, metadata(row))
        archive.writestr("model.glb", payload(rows, row))
        for prefix, child in parts.items():
            archive.writestr(prefix + "model.glb", payload(rows, child))
            archive.writestr(prefix + "metadata.json", metadata(child))
        archive.writestr("CREDITS.txt", "\n\n".join(map(credit, records)) + "\n")
        if any(r.get("license") == "CC0-1.0" for r in records):
            archive.write(regular(catalog.KIT / "LICENSE-CC0.txt"), "LICENSE-CC0.txt")
    return out.getvalue()


def whole_kit(rows, output):
    """Include only catalog files. No generated assemblies or intermediate folders."""
    def files():
        yield catalog.KIT / "README.md"
        yield catalog.KIT / "LICENSE-CC0.txt"
        for row in rows.values():
            yield sidecar(row)
            for view in catalog.views(row):
                if row["kind"] == "model":
                    yield glb_path(view)
                yield preview_path(view)

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for path in files():
            archive.write(regular(path), path.relative_to(catalog.ROOT).as_posix())

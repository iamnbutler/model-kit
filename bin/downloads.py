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
    for field in ("description", "preview", "source", "summary", "creatorModel"):
        if row.get(field) is not None:
            result[field] = row[field]
    if row["kind"] != "model":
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


def write_entry(archive, name, data):
    # Keep identical downloads byte-stable across builds and fresh checkouts.
    entry = zipfile.ZipInfo(name)  # Fixed ZIP epoch instead of build time or file mtime.
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=archive.compression, compresslevel=archive.compresslevel)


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
        write_entry(archive, sidecar(row).name, metadata(row))
        write_entry(archive, "model.glb", payload(rows, row))
        for prefix, child in parts.items():
            write_entry(archive, prefix + "model.glb", payload(rows, child))
            write_entry(archive, prefix + "metadata.json", metadata(child))
        write_entry(archive, "CREDITS.txt", "\n\n".join(map(credit, records)) + "\n")
        if any(r.get("license") == "CC0-1.0" for r in records):
            write_entry(archive, "LICENSE-CC0.txt", regular(catalog.KIT / "LICENSE-CC0.txt").read_bytes())
    return out.getvalue()


def kit_files(rows):
    """Include only catalog files. No generated assemblies or intermediate folders."""
    yield catalog.KIT / "README.md"
    yield catalog.KIT / "LICENSE-CC0.txt"
    for row in rows.values():
        yield sidecar(row)
        for view in catalog.views(row):
            if row["kind"] == "model":
                yield glb_path(view)
            yield preview_path(view)


def whole_kit(rows, output):
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for path in kit_files(rows):
            write_entry(archive, path.relative_to(catalog.ROOT).as_posix(), regular(path).read_bytes())

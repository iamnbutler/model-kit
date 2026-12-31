#!/usr/bin/env python3
"""Export the public Model Kit gallery to a new directory for static hosting."""

import argparse
import json
import shutil
from pathlib import Path

import catalog
import downloads
import server
import undercooked


# Copy only the viewer and its public dependencies, even in a working checkout.
APP_FILES = (
    "index.html", "style.css", "main.js", "controls.js", "files.js", "modal.js",
    "panel.js", "search.js", "viewer.js", "surfaces.js", "vendor/three.js", "vendor/LICENSE.txt",
    "hero/stargazers-roof.webp", "hero/willow-cove.webp", "hero/window-table-carriage.webp",
)


def links(row):
    """Replace state queries and API routes with distinct files, including named defaults."""
    urls = server.links(row)
    key = row["id"]
    if "state" in row:
        key += "/" + row["state"]
        urls["metadataUrl"] = f"/choices/{key}.json"
        if row["kind"] != "model":
            urls["url"] = urls["metadataUrl"]
    urls["packUrl"] = f"/packs/{key}.zip"
    return urls


def pack_inputs(rows, view):
    """A recipe ZIP includes each selected component and its credits."""
    yield catalog.KIT / "LICENSE-CC0.txt"
    yield catalog.sidecar(view)
    if view["kind"] == "model":
        yield catalog.glb_path(view)
    else:
        yield catalog.ROOT / "bin" / "assembly.py"
    for part in view.get("parts", []):
        child = catalog.lookup(rows, part["id"], part.get("state"))
        yield catalog.sidecar(child)
        yield catalog.glb_path(child)


def export(output, *, reuse=None, measurements=None):
    """Write a complete local site unless the publisher can reuse unchanged outputs."""
    output.mkdir(parents=True)

    def target(url):
        path = output / url.lstrip("/")
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def write_json(name, data):
        text = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        (output / name).write_text(text, encoding="utf-8")

    def copy(path, url):
        if not reuse or not reuse(url, [path]):
            shutil.copyfile(catalog.regular(path), target(url))

    rows = server.gallery_rows(validate=True, measurements=measurements)
    for name in APP_FILES:
        copy(catalog.ROOT / "app" / name, "/" + name)
    for path in downloads.kit_files(rows):
        copy(path, "/" + path.relative_to(catalog.ROOT).as_posix())
    for row in rows.values():
        for view in catalog.views(row):
            urls = links(view)
            if "state" in view and (not reuse or not reuse(urls["metadataUrl"], [catalog.sidecar(view)])):
                target(urls["metadataUrl"]).write_bytes(downloads.metadata(view))
            if not reuse or not reuse(urls["packUrl"], pack_inputs(rows, view)):
                target(urls["packUrl"]).write_bytes(downloads.pack(rows, view))
    if not reuse or not reuse("/downloads/model-kit.zip", [catalog.KIT]):
        downloads.whole_kit(rows, target("downloads/model-kit.zip"))
    bundle_inputs = [catalog.KIT, Path(undercooked.__file__), catalog.ROOT / "bin" / "assembly.py"]
    if "inn-tavern" in rows and (not reuse or not reuse(undercooked.URL, bundle_inputs)):
        undercooked.bundle(rows, target(undercooked.URL))
    write_json("featured.json", server.featured(rows, links))
    write_json("catalog.json", [server.card(row, links) for row in rows.values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory to create")
    args = parser.parse_args()
    try:
        export(args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(args.output.resolve())

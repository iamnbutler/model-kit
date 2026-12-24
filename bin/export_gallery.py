#!/usr/bin/env python3
"""Export the public Model Kit gallery to a new directory for static hosting."""

import argparse
import json
import shutil
from pathlib import Path

import catalog
import downloads
import server


# Copy only the viewer and its public dependencies, even in a working checkout.
APP_FILES = (
    "index.html", "style.css", "main.js", "controls.js", "files.js", "modal.js",
    "panel.js", "search.js", "viewer.js", "vendor/three.js", "vendor/LICENSE.txt",
    "hero/stargazers-roof.webp", "hero/willow-cove.webp", "hero/window-table-carriage.webp",
)


def links(row):
    """Replace state queries and API routes with distinct files, including named defaults."""
    urls = server.links(row)
    key = row["id"]
    if "state" in row:
        key += "/" + row["state"]
        urls["metadataUrl"] = f"/choices/{key}.json"
        if row["kind"] == "recipe":
            urls["url"] = urls["metadataUrl"]
    urls["packUrl"] = f"/packs/{key}.zip"
    return urls


def export(output):
    output.mkdir(parents=True)

    def target(url):
        path = output / url.lstrip("/")
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def write_json(name, data):
        text = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        (output / name).write_text(text, encoding="utf-8")

    rows = catalog.load(validate=True)
    for name in APP_FILES:
        shutil.copyfile(catalog.regular(catalog.ROOT / "app" / name), target(name))
    for path in downloads.kit_files(rows):
        shutil.copyfile(catalog.regular(path), target(path.relative_to(catalog.ROOT).as_posix()))
    for row in rows.values():
        for view in catalog.views(row):
            urls = links(view)
            if "state" in view:
                target(urls["metadataUrl"]).write_bytes(downloads.metadata(view))
            target(urls["packUrl"]).write_bytes(downloads.pack(rows, view))
    downloads.whole_kit(rows, target("downloads/model-kit.zip"))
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

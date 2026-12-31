"""The Undercooked download includes the editable Kit sources and assembled GLBs."""

import zipfile

import catalog
import downloads

URL = "/downloads/undercooked.zip"
RIG = (
    "SK_Player.blend",
    "SK_Player.fbx",
    "SK_Scarf.fbx",
    "T_Player_Paint.png",
    "T_Scarf_Paint.png",
    "player.json",
)


def included(row):
    return row.get("createdFor") == "Undercooked · Dungeon tavern set"


def bundle(rows, output):
    """Select catalog files explicitly. Include the models used by the recipes, once per ID."""
    selection = {key: row for key, row in rows.items() if included(row)}
    dependencies = {
        part["id"]
        for row in selection.values()
        for view in catalog.views(row)
        for part in view.get("parts", [])
    }
    selection.update((key, rows[key]) for key in sorted(dependencies - selection.keys()))
    index = {}
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as archive:

        def add(name, data):
            downloads.write_entry(archive, name, data)

        def copy(name, path):
            add(name, catalog.regular(path).read_bytes())

        copy("README.md", catalog.KIT / "UNDERCOOKED.md")
        copy("wardrobe.webp", catalog.KIT / "wardrobe.webp")
        for name in RIG:
            copy("rig/" + name, catalog.KIT / "originals" / "inn-player" / "rig" / name)
        for path in downloads.kit_files(selection):
            copy(path.relative_to(catalog.ROOT).as_posix(), path)

        for key, row in selection.items():
            entry = index[key] = {
                "name": row["name"],
                "kind": row["kind"],
                "license": row.get("license"),
                "metadata": catalog.sidecar(row).relative_to(catalog.ROOT).as_posix(),
                "defaultState": row.get("defaultState", "default"),
                "states": {},
            }
            if "socket" in row:
                entry["socket"] = row["socket"]
            for view in catalog.views(row):
                if row["kind"] == "model":
                    glb = catalog.glb_path(view).relative_to(catalog.ROOT).as_posix()
                else:
                    suffix = "-" + view["state"] if catalog.alternate(view) else ""
                    glb = "assembled/" + key + suffix + ".glb"
                    add(glb, downloads.payload(rows, view))
                entry["states"][view.get("state", "default")] = {
                    "glb": glb,
                    "preview": catalog.preview_path(view).relative_to(catalog.ROOT).as_posix(),
                }
        add("manifest.json", catalog.encode(index))
        add("CREDITS.txt", "\n\n".join(downloads.credit(r) for r in selection.values()) + "\n")

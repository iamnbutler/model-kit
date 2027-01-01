"""The Undercooked download includes the editable Kit sources and assembled GLBs."""

import zipfile

import catalog
import downloads
from bounds import IDENTITY, multiply, transform
from glb import check_glb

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


def model_info(path):
    """Read attachment points and clip lengths from the selected GLB, including posed states."""
    with catalog.regular(path).open("rb") as file:
        doc = check_glb(file)
    joints = {i for skin in doc.get("skins", []) for i in skin["joints"]}
    sockets = {}

    def visit(index, parent, matrix):
        node = doc["nodes"][index]
        local = transform(node)
        rest = multiply(matrix, local)
        # Kit sockets are named, empty leaf nodes. A joint at the end of a bone chain is not a socket.
        if node.get("name") and "mesh" not in node and not node.get("children") and index not in joints:
            sockets[node["name"]] = {"parent": parent, "local": local, "rest": rest}
        for child in node.get("children", []):
            visit(child, node.get("name"), rest)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, None, IDENTITY)
    clips = {
        clip["name"]: max(doc["accessors"][s["input"]]["max"][0] for s in clip["samplers"])
        for clip in doc.get("animations", [])
    }
    return {"sockets": sockets, "clipSeconds": clips}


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
        copy("guests.webp", catalog.KIT / "guests.webp")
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
                state = entry["states"][view.get("state", "default")] = {
                    "glb": glb,
                    "preview": catalog.preview_path(view).relative_to(catalog.ROOT).as_posix(),
                }
                if row["kind"] == "model":
                    state.update(model_info(catalog.glb_path(view)))
        add("manifest.json", catalog.encode(index))
        add("CREDITS.txt", "\n\n".join(downloads.credit(r) for r in selection.values()) + "\n")

"""Compose a glTF scene from placements. Keep each part's local pivot and mesh hierarchy."""

import copy
import hashlib
import json
import math
import struct

from glb import ref, require

TRANSFORMS = {"matrix": 16, "translation": 3, "rotation": 4, "scale": 3}
ARRAYS = ("accessors", "bufferViews", "images", "materials", "meshes", "nodes", "samplers", "textures", "skins")
EXTENSIONS = {
    "KHR_materials_emissive_strength",
    "KHR_materials_unlit",
    "KHR_texture_transform",
    "KHR_materials_ior",
    "KHR_materials_specular",
    "KHR_materials_transmission",
    "KHR_materials_clearcoat",
    "KHR_materials_sheen",
    "KHR_materials_volume",
}


def placement(part):
    require(
        isinstance(part, dict) and set(part) <= TRANSFORMS.keys() | {"id", "state"},
        "unknown placement field",
    )
    require(
        "matrix" not in part or len(part.keys() & TRANSFORMS.keys()) == 1,
        "cannot combine matrix and TRS",
    )
    for field, n in TRANSFORMS.items():
        if field in part:
            v = part[field]
            require(
                isinstance(v, list)
                and len(v) == n
                and all(type(x) in (int, float) and math.isfinite(x) for x in v),
                f"invalid {field}",
            )
            if field == "rotation":
                require(abs(sum(x * x for x in v) - 1) < 1e-5, "expected unit quaternion")
            if field == "scale":
                require(all(x != 0 for x in v), "zero scale")
            if field == "matrix":
                require(v[3::4] == [0, 0, 0, 1], "expected column-major affine matrix")


def rebase_material(node, textures):
    for key, value in node.items():
        if isinstance(value, dict):
            if key.endswith("Texture") and "index" in value:
                value["index"] = textures[value["index"]]
            else:
                rebase_material(value, textures)


def remap_buffers(doc, binary, source, data, pictures):
    """Pack aligned buffer views, sharing an embedded image across independently exported GLBs."""
    images = {i["bufferView"]: i for i in source.get("images", [])}
    map_view = {}
    for index, view in enumerate(source["bufferViews"]):
        start = view.get("byteOffset", 0)
        chunk = data[start : start + view["byteLength"]]
        if index in images:
            key = (images[index]["mimeType"], hashlib.sha256(chunk).digest())
            if key in pictures:
                map_view[index] = pictures[key]
                continue
            pictures[key] = len(doc["bufferViews"])
        view["byteOffset"] = len(binary)
        binary.extend(chunk)
        binary.extend(b"\0" * (-len(binary) % 4))
        map_view[index] = len(doc["bufferViews"])
        doc["bufferViews"].append(view)
    for acc in source["accessors"]:
        if "bufferView" in acc:
            acc["bufferView"] = map_view[acc["bufferView"]]
        if "sparse" in acc:
            for field in ("indices", "values"):
                part = acc["sparse"][field]
                part["bufferView"] = map_view[part["bufferView"]]

    def intern(collection, value):
        if value not in collection:
            collection.append(value)
        return collection.index(value)

    image_ids, texture_ids = [], []
    for img in source.get("images", []):
        img["bufferView"] = map_view[img["bufferView"]]
        image_ids.append(intern(doc["images"], img))
    sampler_ids = [intern(doc["samplers"], s) for s in source.get("samplers", [])]
    for tex in source.get("textures", []):
        tex["source"] = image_ids[tex["source"]]
        if "sampler" in tex:
            tex["sampler"] = sampler_ids[tex["sampler"]]
        texture_ids.append(intern(doc["textures"], tex))
    for material in source.get("materials", []):
        rebase_material(material, texture_ids)


def remap_skin(skin, nodes):
    """Bind a skin to the joints of one placement. Bind matrices stay in mesh space."""
    joints = skin.get("joints")
    require(isinstance(joints, list) and joints, "missing skin joints")

    def joint(index):
        require(type(index) is int and index in nodes, "invalid skin joint")
        return nodes[index]

    result = dict(skin, joints=[joint(i) for i in joints])
    if "skeleton" in skin:
        result["skeleton"] = joint(skin["skeleton"])
    return result


def join(doc, binary, source, data, pictures):
    """Append one unique part, rebasing every cross-array reference."""
    require(len(source["scenes"]) == 1, "select one scene before using a model in recipes")
    require(
        not any(source.get(k) for k in ("cameras", "extensions")),
        "recipes use meshes without lights or cameras",
    )
    require(
        len(source["buffers"]) == 1
        and "uri" not in source["buffers"][0]
        and all("uri" not in i for i in source.get("images", [])),
        "recipes require BIN-embedded resources",
    )
    require(set(source.get("extensionsUsed", [])) <= EXTENSIONS, "unsupported part extension")
    for k in ("extensionsUsed", "extensionsRequired"):
        if source.get(k):
            doc[k] = sorted(set(doc.get(k, [])) | set(source[k]))
    offsets = {a: len(doc[a]) for a in ARRAYS}
    remap_buffers(doc, binary, source, data, pictures)
    if source.get("skins"):
        nodes = {i: i + offsets["nodes"] for i in range(len(source["nodes"]))}
        for skin in source["skins"]:
            mapped = remap_skin(skin, nodes)
            if "inverseBindMatrices" in skin:
                accessor = ref(source["accessors"], skin["inverseBindMatrices"], "inverse bind matrix")
                require(accessor["type"] == "MAT4" and accessor["componentType"] == 5126
                        and accessor["count"] >= len(skin["joints"]), "invalid inverse bind matrices")
                mapped["inverseBindMatrices"] += offsets["accessors"]
            doc["skins"].append(mapped)
    for mesh in source["meshes"]:
        for prim in mesh["primitives"]:
            if "indices" in prim:
                prim["indices"] += offsets["accessors"]
            if "material" in prim:
                prim["material"] += offsets["materials"]
            for attrs in [prim["attributes"], *prim.get("targets", [])]:
                for k in attrs:
                    attrs[k] += offsets["accessors"]
    for node in source["nodes"]:
        if "skin" in node:
            ref(source.get("skins", []), node["skin"], "skin")
            node["skin"] += offsets["skins"]
        if "mesh" in node:
            node["mesh"] += offsets["meshes"]
        if "children" in node:
            node["children"] = [i + offsets["nodes"] for i in node["children"]]
    for key in ("accessors", "materials", "meshes", "nodes"):
        doc[key].extend(source.get(key, []))
    children = [i + offsets["nodes"] for i in source["scenes"][source.get("scene", 0)]["nodes"]]
    clips = []
    for clip in source.get("animations", []):
        # Sampler numbers are local to each clip. Accessors and target nodes are global.
        require(
            isinstance(clip, dict)
            and type(clip.get("channels")) is list
            and clip["channels"]
            and type(clip.get("samplers")) is list
            and clip["samplers"],
            "invalid animation",
        )
        for sampler in clip["samplers"]:
            for key in ("input", "output"):
                index = sampler.get(key) if isinstance(sampler, dict) else None
                require(
                    type(index) is int and 0 <= index < len(source["accessors"]),
                    "invalid animation accessor",
                )
                sampler[key] += offsets["accessors"]
        for channel in clip["channels"]:
            require(
                isinstance(channel, dict)
                and type(channel.get("sampler")) is int
                and 0 <= channel["sampler"] < len(clip["samplers"]),
                "invalid animation sampler",
            )
            target = channel.get("target")
            require(
                isinstance(target, dict)
                and target.get("path") in ("translation", "rotation", "scale", "weights")
                and type(target.get("node")) is int
                and 0 <= target["node"] < len(source["nodes"]),
                "invalid animation target",
            )
            target["node"] += offsets["nodes"]
        doc.setdefault("animations", []).append(clip)
        clips.append((clip, tuple(clip["channels"])))
    return children, clips


def compose(recipe, load):
    doc = {k: [] for k in ARRAYS}
    roots, binary, seen, pictures = [], bytearray(), {}, {}
    doc.update(
        asset={"version": "2.0", "generator": "Model Kit"},
        scene=0,
        scenes=[{"name": recipe["name"], "nodes": roots}],
    )
    if recipe.get("license"):
        doc["asset"]["copyright"] = recipe["license"]

    def instance(i, copies):
        # A glTF node cannot have two parents. Its immutable mesh and texture data can.
        node = copy.deepcopy(doc["nodes"][i])
        if "children" in node:
            node["children"] = [instance(c, copies) for c in node["children"]]
        copies[i] = len(doc["nodes"])
        doc["nodes"].append(node)
        return copies[i]

    for part in recipe["parts"]:
        key = (part["id"], part.get("state"))
        if key in seen:
            original, clips = seen[key]
            copies = {}
            children = [instance(i, copies) for i in original]
            # Joints may live in another root of the same scene. Resolve them
            # only after the entire instance has been copied.
            skins = {}
            for index in copies.values():
                node = doc["nodes"][index]
                if "skin" in node:
                    skin = node["skin"]
                    if skin not in skins:
                        skins[skin] = len(doc["skins"])
                        doc["skins"].append(remap_skin(doc["skins"][skin], copies))
                    node["skin"] = skins[skin]
            for clip, channels in clips:
                # Every instance shares one timeline. Duplicate only the original tracks.
                for channel in channels:
                    track = copy.deepcopy(channel)
                    track["target"]["node"] = copies[track["target"]["node"]]
                    clip["channels"].append(track)
        else:
            data = load(*key) if key[1] is not None else load(key[0])
            end = 20 + struct.unpack_from("<I", data, 12)[0]
            source = json.loads(data[20:end])
            seen[key] = join(doc, binary, source, memoryview(data)[end + 8 :], pictures)
            children, _ = seen[key]
        # Skinning already places the surface through its transformed joints.
        # Keep standalone skinned mesh roots beside the placed skeleton so
        # importers cannot apply the placement to the surface a second time.
        placed = []
        for child in children:
            node = doc["nodes"][child]
            if "skin" in node and not node.get("children"):
                roots.append(child)
            else:
                placed.append(child)
        roots.append(len(doc["nodes"]))
        doc["nodes"].append(
            dict(
                name="/".join(filter(None, key)),
                children=placed,
                **{k: v for k, v in part.items() if k in TRANSFORMS},
            )
        )
    doc["buffers"] = [{"byteLength": len(binary)}]
    header = json.dumps(
        {k: v for k, v in doc.items() if v != []},
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode()
    header += b" " * (-len(header) % 4)
    return (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(binary), len(header), b"JSON")
        + header
        + struct.pack("<I4s", len(binary), b"BIN\0")
        + binary
    )

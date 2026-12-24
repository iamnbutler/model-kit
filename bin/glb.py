"""Offline structural checks for a self-contained glTF 2.0 model."""

import base64
import json
import os
import struct


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse_json(raw, *, model=False):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate JSON key")
        if model and "uri" in obj:
            require(
                isinstance(obj["uri"], str) and obj["uri"].startswith("data:"),
                "external resources are not allowed",
            )
        return obj

    def invalid(number):
        raise ValueError(f"invalid JSON number {number}")

    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)
    require(isinstance(value, dict), "expected a JSON object")
    return value


def number(n, minimum=0):
    require(type(n) is int and n >= minimum, f"expected an integer >= {minimum}")
    return n


def ref(items, index, kind):
    require(type(index) is int and 0 <= index < len(items), f"invalid {kind} reference")
    return items[index]


def objects(parent, key):
    items = parent.get(key, [])
    require(isinstance(items, list) and all(isinstance(x, dict) for x in items), f"invalid {key} array")
    return items


def data_length(uri, kind):
    require(
        isinstance(uri, str) and uri.startswith("data:" + kind), "external resources are not allowed"
    )
    header, sep, payload = uri.partition(",")
    require(sep and header.endswith(";base64") and payload, "expected embedded base64 data")
    return len(base64.b64decode(payload, validate=True))


def check_glb(file):
    """Check framing and references without loading the binary geometry into memory."""
    size = os.fstat(file.fileno()).st_size
    require(size >= 20, "incomplete GLB header")
    magic, version, length, n, kind = struct.unpack("<4sIII4s", file.read(20))
    require((magic, version, length) == (b"glTF", 2, size), "invalid GLB header or length")
    require(kind == b"JSON" and 0 < n <= size - 20 and n % 4 == 0, "invalid GLB JSON chunk")
    doc = parse_json(file.read(n), model=True)
    asset = doc.get("asset")
    require(isinstance(asset, dict) and asset.get("version") == "2.0", "expected glTF 2.0")

    binary = 0
    if file.tell() < size:
        require(size - file.tell() >= 8, "incomplete GLB chunk")
        binary, kind = struct.unpack("<I4s", file.read(8))
        require(
            kind == b"BIN\0" and binary % 4 == 0 and file.tell() + binary == size,
            "invalid GLB BIN chunk or trailing data",
        )

    lengths = []
    for i, buf in enumerate(objects(doc, "buffers")):
        declared = number(buf.get("byteLength"), 1)
        if i == 0 and binary:
            require("uri" not in buf and 0 <= binary - declared <= 3, "BIN length mismatch")
        else:
            require(data_length(buf.get("uri"), "application/") == declared, "buffer length mismatch")
        lengths.append(declared)
    require(lengths, "no model buffers")

    views = objects(doc, "bufferViews")
    for view in views:
        limit = ref(lengths, view.get("buffer"), "buffer")
        end = number(view.get("byteOffset", 0)) + number(view.get("byteLength"), 1)
        require(end <= limit, "bufferView exceeds buffer")
        if "byteStride" in view:
            stride = number(view["byteStride"], 4)
            require(stride <= 252 and stride % 4 == 0, "invalid bufferView stride")

    images = objects(doc, "images")
    for image in images:
        if "uri" in image:
            require("bufferView" not in image, "ambiguous image source")
            data_length(image["uri"], "image/")
        else:
            ref(views, image.get("bufferView"), "image bufferView")
            require(str(image.get("mimeType")).startswith("image/"), "missing embedded image type")
    samplers = objects(doc, "samplers")
    textures = objects(doc, "textures")
    for texture in textures:
        if "source" in texture:
            ref(images, texture["source"], "texture image")
        if "sampler" in texture:
            ref(samplers, texture["sampler"], "texture sampler")

    materials = objects(doc, "materials")
    for material in materials:
        pbr = material.get("pbrMetallicRoughness", {})
        require(isinstance(pbr, dict), "invalid PBR material")
        for group, fields in (
            (pbr, ("baseColorTexture", "metallicRoughnessTexture")),
            (material, ("normalTexture", "occlusionTexture", "emissiveTexture")),
        ):
            for field in fields:
                if field in group:
                    require(isinstance(group[field], dict), f"invalid {field}")
                    ref(textures, group[field].get("index"), field)

    def fits(part, count, width):
        view = ref(views, part["bufferView"], "bufferView")
        stride = view.get("byteStride", width)
        end = number(part.get("byteOffset", 0)) + (count - 1) * stride + width
        require(stride >= width and end <= view["byteLength"], "accessor exceeds bufferView")

    sizes = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
    components = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
    accessors = objects(doc, "accessors")
    for item in accessors:
        count = number(item.get("count"), 1)
        unit = sizes.get(number(item.get("componentType")))
        dims = components.get(str(item.get("type")))
        require(unit and dims, "invalid accessor format")
        if "bufferView" in item:
            fits(item, count, unit * dims)
        if "sparse" in item:
            sparse = item["sparse"]
            require(isinstance(sparse, dict), "invalid sparse accessor")
            n = number(sparse.get("count"), 1)
            idx, values = sparse.get("indices"), sparse.get("values")
            require(
                n <= count
                and isinstance(idx, dict)
                and isinstance(values, dict)
                and idx.get("componentType") in (5121, 5123, 5125)
                and "bufferView" in idx
                and "bufferView" in values,
                "invalid sparse data",
            )
            fits(idx, n, sizes[idx["componentType"]])
            fits(values, n, unit * dims)

    meshes = objects(doc, "meshes")
    for mesh in meshes:
        primitives = objects(mesh, "primitives")
        require(primitives, "empty mesh")
        for prim in primitives:
            attrs = prim.get("attributes")
            require(isinstance(attrs, dict) and "POSITION" in attrs, "missing POSITION")
            pos = ref(accessors, attrs["POSITION"], "POSITION")
            require(pos["type"] == "VEC3", "expected POSITION VEC3")
            for attr in attrs.values():
                require(
                    ref(accessors, attr, "attribute")["count"] == pos["count"],
                    "attribute count mismatch",
                )
            if "indices" in prim:
                idx = ref(accessors, prim["indices"], "indices")
                require(
                    idx["type"] == "SCALAR" and idx["componentType"] in (5121, 5123, 5125),
                    "invalid index accessor",
                )
            if "material" in prim:
                ref(materials, prim["material"], "material")

    nodes = objects(doc, "nodes")
    scene = ref(objects(doc, "scenes"), doc.get("scene", 0), "default scene")
    roots = scene.get("nodes")
    require(isinstance(roots, list), "expected a scene with nodes")
    stack, seen, visible = list(roots), set(), False
    while stack:
        index = stack.pop()
        node = ref(nodes, index, "node")
        require(index not in seen, "cycle or repeated node in scene")
        seen.add(index)
        if "mesh" in node:
            ref(meshes, node["mesh"], "mesh")
            visible = True
        children = node.get("children", [])
        require(isinstance(children, list), "invalid child nodes")
        stack.extend(children)
    require(visible, "no mesh in default scene")
    file.seek(0)
    return doc

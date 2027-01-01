"""Rest bounds for agent search. Units are metres in the model's own coordinate frame."""

import math
import struct

from glb import ref, require


IDENTITY = (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)


def transform(node):
    if "matrix" in node:
        mat = node["matrix"]
        require(len(mat) == 16 and all(math.isfinite(v) for v in mat), "invalid transform")
        return tuple(mat)
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    a, b, c = node.get("scale", [1, 1, 1])
    i, j, k = node.get("translation", [0, 0, 0])
    return (
        a * (1 - 2 * (y * y + z * z)),
        a * 2 * (x * y + z * w),
        a * 2 * (x * z - y * w),
        0,
        b * 2 * (x * y - z * w),
        b * (1 - 2 * (x * x + z * z)),
        b * 2 * (y * z + x * w),
        0,
        c * 2 * (x * z + y * w),
        c * 2 * (y * z - x * w),
        c * (1 - 2 * (x * x + y * y)),
        0,
        i,
        j,
        k,
        1,
    )


def multiply(a, b):
    if a == IDENTITY:
        return b
    if b == IDENTITY:
        return a
    return tuple(sum(a[i + 4 * n] * b[n + 4 * j] for n in range(4)) for j in range(4) for i in range(4))


def rest_bounds(file, doc):
    """Exact static AABB for ordinary float positions, including rotated parts, each instance and skins at rest.
    Apply default morph weights. Leave bounds unset for compressed inputs.
    """
    if any(
        x in doc.get("extensionsUsed", [])
        for x in ("EXT_mesh_gpu_instancing", "KHR_draco_mesh_compression", "EXT_meshopt_compression")
    ):
        return None
    file.seek(12)
    start = 28 + struct.unpack("<I", file.read(4))[0]

    def elements(attr, kind):
        if "sparse" in attr or "bufferView" not in attr:
            return None
        view = doc["bufferViews"][attr["bufferView"]]
        if "uri" in doc["buffers"][view["buffer"]]:
            return None
        size = struct.calcsize(kind)
        stride = view.get("byteStride", size)
        file.seek(start + view.get("byteOffset", 0) + attr.get("byteOffset", 0))
        data = file.read(stride * (attr["count"] - 1) + size)
        return (struct.unpack_from(kind, data, i * stride) for i in range(attr["count"]))

    def points(attr):
        return elements(attr, "<fff") if attr["type"] == "VEC3" and attr["componentType"] == 5126 else None

    def displaced(vertices, offsets, weight):
        for pos, delta in zip(vertices, offsets):
            yield tuple(x + weight * y for x, y in zip(pos, delta))

    def bent(vertices, prim, skin):
        """Apply the rest joint transforms to morphed vertices, as in the viewer."""
        attrs = prim["attributes"]
        # Leave unsupported skins unmeasured instead of dropping influences.
        if "JOINTS_1" in attrs or "WEIGHTS_1" in attrs:
            return None
        ja = ref(doc["accessors"], attrs.get("JOINTS_0"), "joint accessor")
        wa = ref(doc["accessors"], attrs.get("WEIGHTS_0"), "weight accessor")
        require(ja["type"] == wa["type"] == "VEC4", "invalid joint or weight vectors")
        types = {5121: "<4B", 5123: "<4H", 5126: "<4f"}
        require(ja["componentType"] in (5121, 5123) and wa["componentType"] in types, "invalid skin format")
        joints = elements(ja, types[ja["componentType"]])
        weights = elements(wa, types[wa["componentType"]])
        bones = skin.get("joints")
        require(isinstance(bones, list) and bones and all(type(j) is int and j in world for j in bones),
                "invalid joint node")
        binds = [IDENTITY] * len(bones)
        if "inverseBindMatrices" in skin:
            attr = ref(doc["accessors"], skin["inverseBindMatrices"], "inverse bind accessor")
            require(attr["type"] == "MAT4" and attr["componentType"] == 5126 and attr["count"] >= len(bones),
                    "invalid inverse bind matrices")
            binds = elements(attr, "<16f")
        if joints is None or weights is None or binds is None:
            return None
        places = [multiply(world[joint], bind) for joint, bind in zip(bones, binds)]

        def moved():
            for (x, y, z), indices, shares in zip(vertices, joints, weights):
                # Dividing by the sum also decodes normalized byte and short weights.
                whole = sum(shares)
                require(math.isfinite(whole) and whole > 0 and min(shares) >= 0, "invalid skin weights")
                X = Y = Z = 0.0
                for j, w in zip(indices, shares):
                    if w:
                        a = ref(places, j, "joint")
                        X += w * (x * a[0] + y * a[4] + z * a[8] + a[12])
                        Y += w * (x * a[1] + y * a[5] + z * a[9] + a[13])
                        Z += w * (x * a[2] + y * a[6] + z * a[10] + a[14])
                yield X / whole, Y / whole, Z / whole

        return moved()

    lo, hi = [math.inf] * 3, [-math.inf] * 3
    world = {}
    stack = [(index, IDENTITY) for index in doc["scenes"][doc.get("scene", 0)]["nodes"]]
    while stack:
        idx, parent = stack.pop()
        world[idx] = multiply(parent, transform(doc["nodes"][idx]))
        stack.extend((child, world[idx]) for child in doc["nodes"][idx].get("children", []))
    for idx, m in world.items():
        node = doc["nodes"][idx]
        if "mesh" not in node:
            continue
        # A skinned mesh goes where its joints are, wherever its own node may be.
        skin = ref(doc.get("skins", []), node["skin"], "skin") if "skin" in node else None
        mesh = doc["meshes"][node["mesh"]]
        weights = node.get("weights", mesh.get("weights", []))
        for prim in mesh["primitives"]:
            pos = doc["accessors"][prim["attributes"]["POSITION"]]
            if "sparse" in pos or pos["componentType"] != 5126 or "bufferView" not in pos:
                return None
            # For permutations of axes, accessor extrema are sufficient. For general
            # rotations, projecting those box corners would overstate the true size.
            if (
                skin is None
                and not prim.get("targets")
                and "min" in pos
                and "max" in pos
                and all(sum(abs(v) > 1e-12 for v in m[i:12:4]) <= 1 for i in range(3))
            ):
                vertices = (pos["min"], pos["max"])
            else:
                vertices = points(pos)
                if vertices is None:
                    return None
                for target, weight in zip(prim.get("targets", []), weights):
                    if not weight or "POSITION" not in target:
                        continue
                    delta = doc["accessors"][target["POSITION"]]
                    require(delta["count"] == pos["count"], "invalid morph count")
                    offsets = points(delta)
                    if offsets is None:
                        return None
                    vertices = displaced(vertices, offsets, weight)
                if skin is not None:
                    vertices = bent(vertices, prim, skin)
                    if vertices is None:
                        return None
            a, b, c, _, d, e, f, _, g, h, i, _, tx, ty, tz, _ = IDENTITY if skin is not None else m
            for x, y, z in vertices:
                X, Y, Z = (
                    x * a + y * d + z * g + tx,
                    x * b + y * e + z * h + ty,
                    x * c + y * f + z * i + tz,
                )
                if X < lo[0]:
                    lo[0] = X
                if Y < lo[1]:
                    lo[1] = Y
                if Z < lo[2]:
                    lo[2] = Z
                if X > hi[0]:
                    hi[0] = X
                if Y > hi[1]:
                    hi[1] = Y
                if Z > hi[2]:
                    hi[2] = Z
    require(all(math.isfinite(v) for v in lo + hi), "invalid model bounds")
    return {"min": [round(v, 6) for v in lo], "max": [round(v, 6) for v in hi]}

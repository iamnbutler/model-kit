"""Rest bounds for agent search. Units are metres in the model's own coordinate frame."""

import math
import struct

from glb import require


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
    """Exact static AABB for ordinary float positions, including rotated parts and each instance.
    Apply default morph weights. Leave bounds unset for compressed or skinned inputs.
    """
    if doc.get("skins") or any(
        x in doc.get("extensionsUsed", [])
        for x in ("EXT_mesh_gpu_instancing", "KHR_draco_mesh_compression", "EXT_meshopt_compression")
    ):
        return None
    file.seek(12)
    start = 28 + struct.unpack("<I", file.read(4))[0]

    def points(attr):
        if "sparse" in attr or attr["componentType"] != 5126 or "bufferView" not in attr:
            return None
        view = doc["bufferViews"][attr["bufferView"]]
        if "uri" in doc["buffers"][view["buffer"]]:
            return None
        stride = view.get("byteStride", 12)
        file.seek(start + view.get("byteOffset", 0) + attr.get("byteOffset", 0))
        data = file.read(stride * (attr["count"] - 1) + 12)
        return (struct.unpack_from("<fff", data, i * stride) for i in range(attr["count"]))

    def displaced(vertices, offsets, weight):
        for pos, delta in zip(vertices, offsets):
            yield tuple(x + weight * y for x, y in zip(pos, delta))

    lo, hi = [math.inf] * 3, [-math.inf] * 3
    stack = [(index, IDENTITY) for index in doc["scenes"][doc.get("scene", 0)]["nodes"]]
    while stack:
        idx, parent = stack.pop()
        node = doc["nodes"][idx]
        m = multiply(parent, transform(node))
        stack.extend((child, m) for child in node.get("children", []))
        if "mesh" not in node:
            continue
        mesh = doc["meshes"][node["mesh"]]
        weights = node.get("weights", mesh.get("weights", []))
        for prim in mesh["primitives"]:
            pos = doc["accessors"][prim["attributes"]["POSITION"]]
            if "sparse" in pos or pos["componentType"] != 5126 or "bufferView" not in pos:
                return None
            # For permutations of axes, accessor extrema are sufficient. For general
            # rotations, projecting those box corners would overstate the true size.
            if (
                not prim.get("targets")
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
            a, b, c, _, d, e, f, _, g, h, i, _, tx, ty, tz, _ = m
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

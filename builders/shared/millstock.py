"""Read the two workshop mills as first published, and repack their finishes.

Use the original meshes in the local history as the editable source of the
timber, mechanical parts and grain. No external files or services are needed.
"""

import subprocess
from io import BytesIO
from pathlib import Path

import numpy as np
from finish import tangent_vectors
from PIL import Image
from revolving import accessor, split

SOURCE = "12861988de3f3dba15ac33fb0027ae209a5ab917"


def original(key, name="model"):
    path = f"kit/originals/{key}/{name}.glb"
    return split(subprocess.check_output(["git", "show", f"{SOURCE}:{path}"], cwd=Path(__file__).parent))


def array(doc, raw, i):
    """Read a dense accessor with the byte stride and offsets of the source."""
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f"}[a["componentType"]]
    item = np.dtype(dt).itemsize
    data = np.ndarray(
        (a["count"], size),
        dtype=dt,
        buffer=raw,
        offset=v.get("byteOffset", 0) + a.get("byteOffset", 0),
        strides=(v.get("byteStride", item * size), item),
    )
    return data.astype(float) / 255 if a.get("normalized") else data


def faces(doc, raw, part):
    """Expand one indexed primitive in the original triangle order."""
    (p,) = part["primitives"]
    ix = array(doc, raw, p["indices"]).reshape(-1, 3)
    return {k: array(doc, raw, attr)[ix] for k, attr in p["attributes"].items()}


def picture(doc, raw, i):
    buf = doc["bufferViews"][doc["images"][i]["bufferView"]]
    a = buf.get("byteOffset", 0)
    return Image.open(BytesIO(raw[a : a + buf["byteLength"]]))


def texture(doc, raw, image, quality=None):
    f = BytesIO()
    if quality:
        image.save(f, format="JPEG", quality=quality, subsampling=1, optimize=True)
    else:
        image.save(f, format="PNG", optimize=True)
    doc["images"].append(
        {"bufferView": len(doc["bufferViews"]), "mimeType": "image/jpeg" if quality else "image/png"}
    )
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(raw), "byteLength": f.tell()})
    raw.extend(f.getvalue())
    raw.extend(b"\0" * (-len(raw) % 4))
    doc["textures"].append({"source": len(doc["images"]) - 1, "sampler": 0})
    return len(doc["textures"]) - 1


def tangents(doc, raw, prim):
    """Export the tangent frame, including the sign of the mirrored pitches."""
    attrs = prim["attributes"]
    tangent = tangent_vectors(
        *(array(doc, raw, attrs[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0")),
        array(doc, raw, prim["indices"]).reshape(-1, 3),
    )
    attrs["TANGENT"] = accessor(doc, raw, tangent, "VEC4")
    doc["bufferViews"][-1]["target"] = 34962

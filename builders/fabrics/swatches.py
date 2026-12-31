"""Make one physical repeat per GLB from the flat fabric artwork.

python swatches.py PATTERN_FOLDER OUTPUT_FOLDER
"""

import argparse
import hashlib
import io
import itertools
import json
import struct
import zlib
from pathlib import Path

import numpy as np
from catalogue import metadata
from PIL import Image

SOURCE = "https://github.com/iamnbutler/model-kit/tree/main/builders/fabrics"
BYTE_TARGET = 990_000
REPEAT, CLAMP = 10497, 33071
LINEAR, TRILINEAR = 9729, 9987


def sha(b):
    return hashlib.sha256(b).hexdigest()


def write_json(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def png(image):
    f = io.BytesIO()
    image.save(f, "PNG", compress_level=9)
    result = f.getvalue()
    # Irregular thread coverage compresses much better without predictive
    # row filtering. Compare both lossless encodings of the same pixels.
    if image.mode == "RGBA":

        def chunk(label, raw):
            return (
                struct.pack(">I", len(raw))
                + label
                + raw
                + struct.pack(">I", zlib.crc32(label + raw))
            )

        rows = np.asarray(image).reshape(image.height, -1)
        scan = np.pad(rows, ((0, 0), (1, 0))).tobytes()
        head = struct.pack(">IIBBBBB", *image.size, 8, 6, 0, 0, 0)
        plain = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", head)
            + chunk(b"IDAT", zlib.compress(scan, 9))
            + chunk(b"IEND", b"")
        )
        result = min([result, plain], key=len)
    return result


def compact_thread(image, n):
    """Cluster very close yarn tones, including RGB under openings. No alpha remap."""
    a = np.asarray(image)
    rgb = a[..., :3]
    axis = np.argmax(np.ptp(rgb.reshape(-1, 3), axis=0))
    tone = rgb[..., axis].astype(np.int32)
    idx = (tone - tone.min()) * n // (np.ptp(tone) + 1)
    count = np.maximum(1, np.bincount(idx.ravel()))
    means = [
        np.bincount(idx.ravel(), weights=c.ravel()) / count
        for c in rgb.transpose(2, 0, 1)
    ]
    palette = np.stack(means, -1).round().astype(np.uint8)
    return Image.fromarray(np.dstack([palette[idx], a[..., 3]]))


def indexed(image, n):
    return image.quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def colour_image(image, setting):
    if setting == "lossless":
        return png(image)
    if setting.startswith("jpeg"):
        f = io.BytesIO()
        assert image.mode == "RGB"
        image.save(f, "JPEG", quality=int(setting[4:]), subsampling=0, optimize=True)
        return f.getvalue()
    if setting.startswith("thread"):
        return png(compact_thread(image, int(setting[6:])))
    if setting.startswith("index"):
        return png(indexed(image, int(setting[5:])))
    raise ValueError(setting)


def relief(image, tones):
    # The source encodes +green toward image top, -Z. Our UVs and Mikk
    # tangent sign -1 give B = +Z, so reverse G on the embedded copy.
    # Leave normal.png and its technical convention intact.
    a = np.array(image)
    a[..., 1] = 255 - a[..., 1]
    rgb = Image.fromarray(a)
    if tones == "thread-directions":
        return png(direction_palette(a))
    return png(indexed(rgb, tones) if tones else rgb)


def direction_palette(pixels):
    """Budget directions by slope, keeping rare steep threads legible.

    A conventional colour quantizer spends too many entries on near-flat
    background normals. Sample concentric rings to cover the full slope
    range of these fabrics, including the steepest petal edges.
    """
    rings = [
        (0, 1),
        (5, 8),
        (9, 16),
        (13, 20),
        (17, 24),
        (21, 28),
        (25, 32),
        (29, 36),
        (33, 40),
        (37, 48),
    ]
    x, y, z = np.moveaxis(pixels.astype(np.float32) - 127.5, -1, 0)
    turn = np.arctan2(y, x) / (2 * np.pi)
    slope = np.degrees(np.arctan2(np.hypot(x, y), z))
    if slope.max() > 39:
        raise ValueError("Increase angular range to cover steeper threads")
    boundaries = [(a[0] + b[0]) / 2 for a, b in itertools.pairwise(rings)]
    ring = np.searchsorted(boundaries, slope)
    counts = np.array([n for _, n in rings])
    starts = counts.cumsum() - counts
    slot = (turn * counts[ring]).round().astype(np.int32) % counts[ring]
    pic = Image.fromarray((starts[ring] + slot).astype(np.uint8))
    palette = []
    for degrees, count in rings:
        a = np.radians(degrees)
        for b in 2 * np.pi * np.arange(count) / count:
            palette.extend([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])
    inks = np.rint((np.array(palette) + 1) * 127.5).astype(np.uint8)
    inks[:3] = [128, 127, 255]
    pic.putpalette(inks.tolist())
    return pic


def metal_map(folder, spec, levels):
    # The packed mask uses G for roughness and B for metal, with an
    # unused white red channel. The generator supplies only the mask.
    file = "metal-mask.png" if "metal-mask.png" in spec["maps"] else "coverage.png"
    image = Image.open(folder / "maps" / file)
    ramp = np.linspace(0, 1, levels)
    i = np.rint(np.asarray(image).astype(float) * ((levels - 1) / 255)).astype(np.uint8)
    packed = Image.fromarray(i)
    # Material metallicFactor further scales the metallic thread.
    packed.putpalette(
        np.stack(
            [np.full(levels, 255), np.rint(213 - 103 * ramp), np.rint(255 * ramp)], -1
        )
        .astype(np.uint8)
        .ravel()
        .tolist()
    )
    return png(packed)


def settings(spec):
    """In order of preference, common across all three colourways."""
    key = spec["id"]
    if key == "tw-cherry-blossom-print":
        return [(f"jpeg{q}", 0, 0) for q in range(93, 87, -1)]
    if key == "tw-constellation-embroidery":
        return [
            ("index256", n, m)
            for n, m in [(128, 64), (96, 32), (64, 32), (48, 24), (32, 16)]
        ]
    if key in ("tw-star-and-moon-border", "tw-star-brocade-band"):
        return [("lossless", 0, 256)]
    if key in ("tw-garden-flower-lace", "tw-scrolling-flower-lace"):
        return [(f"thread{n}", "thread-directions", 0) for n in (8, 6, 4)]
    if key == "tw-sprig-stripe-sheer":
        return [("lossless", "thread-directions", 0)]
    return [("lossless", 0, 0), ("lossless", 256, 0)]


def pack_maps(folder, spec):
    keys = list(spec["colourways"])
    images = {s: Image.open(folder / "colourways" / s / "basecolor.png") for s in keys}
    normals = (
        Image.open(folder / "maps/normal.png") if "normal.png" in spec["maps"] else None
    )
    colours, bumps, metals = {}, {}, {}
    for colour, normal, metal in settings(spec):
        if colour not in colours:
            colours[colour] = {s: colour_image(im, colour) for s, im in images.items()}
        total = max(map(len, colours[colour].values()))
        if total > BYTE_TARGET:
            continue
        if normals is not None and normal not in bumps:
            bumps[normal] = relief(normals, normal)
        if metal and metal not in metals:
            metals[metal] = metal_map(folder, spec, metal)
        total += len(bumps.get(normal, b"")) + len(metals.get(metal, b""))
        if total <= BYTE_TARGET:
            return (
                colours[colour],
                bumps.get(normal),
                metals.get(metal),
                {
                    "base": colour,
                    "normalPalette": normal or None,
                    "metalSteps": metal or None,
                },
            )
    raise ValueError(f"No full-resolution encoding within the target for {spec['id']}")


def swatch(spec, state, base, normal, metal):
    """One repeat in real metres. Origin is the centre of the fabric on XZ."""
    w, d = [spec["sizeMm"][k] / 2000 for k in ("width", "height")]
    label = f"{spec['name']} · {state}"
    blob = bytearray()
    views, accessors, images, textures = [], [], [], []

    def store(raw, target=None):
        view = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)}
        if target is not None:
            view["target"] = target
        views.append(view)
        blob.extend(raw)
        blob.extend(b"\x00" * (-len(blob) % 4))
        return len(views) - 1

    def array(values, dimensions, bounds=False, indices=False):
        a = np.array(values, dtype="<u2" if indices else "<f4")
        view = store(a.tobytes(), 34963 if indices else 34962)
        accessor = {
            "bufferView": view,
            "componentType": 5123 if indices else 5126,
            "type": dimensions,
            "count": len(a),
        }
        if bounds:
            accessor.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        accessors.append(accessor)
        return len(accessors) - 1

    def texture(name, raw):
        mime = "image/png" if raw.startswith(b"\x89PNG") else "image/jpeg"
        images.append({"name": name, "mimeType": mime, "bufferView": store(raw)})
        textures.append({"source": len(images) - 1, "sampler": 0})
        return {"index": len(textures) - 1}

    attributes = {
        "POSITION": array(
            [[-w, 0, -d], [w, 0, -d], [w, 0, d], [-w, 0, d]], "VEC3", True
        ),
        "NORMAL": array([[0, 1, 0]] * 4, "VEC3"),
        "TEXCOORD_0": array([[0, 0], [1, 0], [1, 1], [0, 1]], "VEC2"),
    }
    if normal:
        attributes["TANGENT"] = array([[1, 0, 0, -1]] * 4, "VEC4")
    primitive = {
        "attributes": attributes,
        "indices": array([0, 3, 2, 0, 2, 1], "SCALAR", indices=True),
        "material": 0,
    }
    pbr = {
        "baseColorTexture": texture("Base colour", base),
        "metallicFactor": 0,
        "roughnessFactor": 0.83,
    }
    material = {
        "name": label,
        "doubleSided": True,
        "pbrMetallicRoughness": pbr,
        "alphaMode": "BLEND"
        if spec["baseColour"]["alpha"].startswith("straight")
        else "OPAQUE",
    }
    if normal:
        material["normalTexture"] = texture("Thread relief", normal)
    if metal:
        pbr.update(
            metallicFactor=0.68,
            roughnessFactor=1,
            metallicRoughnessTexture=texture("Thread finish", metal),
        )
    data = {
        "asset": {"version": "2.0", "generator": "Model Kit fabric swatches"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": label, "mesh": 0}],
        "meshes": [{"primitives": [primitive]}],
        "accessors": accessors,
        "bufferViews": views,
        "materials": [material],
        "images": images,
        "textures": textures,
        "samplers": [
            {
                "magFilter": LINEAR,
                "minFilter": TRILINEAR,
                "wrapS": REPEAT,
                "wrapT": REPEAT if spec["repeats"]["v"] else CLAMP,
            }
        ],
        "buffers": [{"byteLength": len(blob)}],
    }
    head = json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode()
    head += b" " * (-len(head) % 4)
    return (
        struct.pack(
            "<4sIII4s", b"glTF", 2, len(head) + len(blob) + 28, len(head), b"JSON"
        )
        + head
        + struct.pack("<I4s", len(blob), b"BIN\x00")
        + blob
    )


def instructions(spec):
    size = spec["sizeMm"]
    info = {
        "Swatch": f"{size['width']:g} × {size['height']:g} mm",
        "Origin": "Centre, face up on XZ",
        "UV axes": "Right +X, top −Z",
        "Wrap": "Repeat U and V"
        if spec["repeats"]["v"]
        else "Repeat U, clamp V to edge",
    }
    if spec.get("edges"):
        info["Sewn edge"] = "−Z, scallops toward +Z"
    elif spec["id"] in ("tw-sprig-stripe-sheer", "tw-herringbone-tweed"):
        info["Grain"] = "Lengthwise along Z"
    elif spec["id"] in (
        "tw-star-and-moon-border",
        "tw-constellation-embroidery",
        "tw-diamond-flower-sheer",
    ):
        info["Direction"] = "Keep the top toward −Z"
    if spec["baseColour"]["alpha"].startswith("straight"):
        info["Alpha"] = "Straight thread coverage"
    return info


def build(source, out):
    index = {}
    specs = sorted((source / "source").glob("*/pattern.json"))
    if not specs:
        raise ValueError(f"No patterns in {source / 'source'}")
    for path in specs:
        folder = path.parent
        key = folder.name
        spec = json.loads(path.read_text(encoding="utf-8"))
        entry = metadata(spec)
        if (
            key != spec["id"]
            or not spec["repeats"]["u"]
            or [k for k, v in spec["colourways"].items() if v["default"]]
            != [entry["defaultState"]]
            or [s["id"] for s in entry["states"]] != list(spec["colourways"])
        ):
            raise ValueError(f"Check the ID, UVs and colourways in {path}")
        entry["references"] = [f"{SOURCE}/source/{key}", SOURCE]
        target = out / "models" / key
        (target / "states").mkdir(exist_ok=True, parents=True)
        entry["preview"] = {"azimuth": 0, "elevation": 89}
        entry["placement"] = instructions(spec)
        colour, normal, metal, encoding = pack_maps(folder, spec)
        record = {
            "sizeMm": spec["sizeMm"],
            "repeat": spec["repeats"],
            "pixels": spec["pixels"],
            "encoding": encoding,
            "states": {},
        }
        for state in entry["states"]:
            sid = state["id"]
            state["description"] = entry["description"]
            path = target / (
                "model.glb" if sid == entry["defaultState"] else f"states/{sid}.glb"
            )
            raw = swatch(spec, sid, colour[sid], normal, metal)
            if len(raw) >= 1_000_000:
                raise ValueError(f"Swatch exceeds the file budget for {key}/{sid}")
            path.write_bytes(raw)
            record["states"][sid] = {
                "path": path.relative_to(out).as_posix(),
                "bytes": len(raw),
                "sha256": sha(raw),
            }
        write_json(target / "metadata.json", entry)
        index[key] = record
        print(
            key, encoding, [s["bytes"] for s in record["states"].values()], flush=True
        )
    write_json(out / "swatches.json", index)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patterns", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists() and (
        not args.output.is_dir() or any(args.output.iterdir())
    ):
        parser.error("Choose a new or empty output directory")
    if args.output.resolve().is_relative_to((args.patterns / "source").resolve()):
        parser.error("Keep swatches outside the source artwork")
    build(args.patterns, args.output)

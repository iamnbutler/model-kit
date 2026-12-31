"""Build the fabric masters.  python build.py --out NEW_FOLDER [--only ID ...] [--jobs 4]"""

import argparse
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import fabric_patterns as F
import numpy as np
from catalogue import MEANING, PATTERNS, metadata
from PIL import Image

SWATCH = (1000, 800)


def rgb(h):
    return np.array([int(h[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def u8(a):
    return (np.clip(a, 0, 1) * 255).round().astype(np.uint8)


def write(path, a):
    """Lossless PNG, pixels exactly as given, with no embedded text, profile or time."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(a).save(path, "PNG", compress_level=6)


def normal(height, size_mm, relief, both):
    """Tangent-space normals with +X right and +Y towards the top of the picture. relief is the depth of the full height range in mm."""
    z = np.pad(
        height.astype(np.float32) / 255 * relief,
        ((1, 1), (0, 0)),
        mode="wrap" if both else "edge",
    )
    z = np.pad(z, ((0, 0), (1, 1)), mode="wrap")
    H, W = height.shape
    dx = (z[1:-1, 2:] - z[1:-1, :-2]) / (2 * size_mm[0] / W)
    dv = (z[2:, 1:-1] - z[:-2, 1:-1]) / (2 * size_mm[1] / H)
    n = np.stack([-dx, dv, np.ones_like(dx)], -1)
    return u8(n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5)


def base_colour(p, raw, c):
    """Flat sRGB colour with no light or shadow in it. Lace and sheers carry coverage as straight alpha."""
    if p["family"] == "print":
        return raw[..., :3]
    R, G, B, A = [raw[..., i].astype(np.float32) / 255 for i in range(4)]
    solid = np.ones((*R.shape, 3), np.float32)
    if p["family"] == "embroidery":
        return u8(
            mix(
                mix(
                    mix(solid * rgb(c["ground"]), rgb(c["sparkle"]), B * 0.85),
                    rgb(c["thread"]),
                    R,
                ),
                rgb(c["star"]),
                G,
            )
        )
    if p["family"] == "band":
        return u8(mix(solid * rgb(c["ground"]), rgb(c["metal"]), R))
    if p["family"] == "tweed":
        return u8(
            mix(
                mix(solid * rgb(c["dark"]), rgb(c["light"]), R),
                rgb(c["fleck"]),
                B * 0.6,
            )
            * (0.86 + 0.28 * A[..., None])
        )
    thread = mix(solid * rgb(c["thread"]), rgb(c["cord"]), B) * (
        0.94 + 0.10 * A[..., None]
    )
    return np.dstack([u8(thread), raw[..., 0]])


def sample(a, size, both, px_per_unit, W, H, at):
    """Repeat a map across a W x H picture, averaging where it is drawn smaller than its pixels."""
    ss = 3
    a = a.astype(np.float32)
    X = ((np.arange(W * ss) + 0.5) / (px_per_unit * ss) + at[0]) * a.shape[1] / size[
        0
    ] - 0.5
    Y = ((np.arange(H * ss) + 0.5) / (px_per_unit * ss) + at[1]) * a.shape[0] / size[
        1
    ] - 0.5
    p = 2
    a = cv2.copyMakeBorder(a, 0, 0, p, p, cv2.BORDER_WRAP)
    a = cv2.copyMakeBorder(
        a, p, p, 0, 0, cv2.BORDER_WRAP if both else cv2.BORDER_REPLICATE
    )
    h = a.shape[0] - 2 * p
    inside = np.ones(len(Y), bool) if both else (Y > -0.5) & (Y < h - 0.5)
    Y = Y % h if both else np.clip(Y, 0, h - 1)
    gx, gy = np.meshgrid(
        (X % (a.shape[1] - 2 * p) + p).astype(np.float32), (Y + p).astype(np.float32)
    )
    o = cv2.remap(a, gx, gy, cv2.INTER_LINEAR)
    if o.ndim == 2:
        o = o[..., None]
    o = np.dstack([o, np.repeat(inside[:, None], W * ss, 1).astype(np.float32) * 255])
    return cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA) / 255


def swatch(p, size, base, nrm, c):
    """An ordinary picture of the cloth lying flat, softly lit from the top left. Returns it and the width it shows in mm."""
    W, H = SWATCH
    both = p["repeat"] == "both"
    wide = size[0] * (1.0 if both and size[0] >= 300 else 1.5 if both else 0.8)
    k = W / wide
    at = (0, 0) if both else (0, (size[1] - H / k) / 2)
    b = sample(base, size, both, k, W, H, at)
    cloth, inside = b[..., :3], b[..., -1]
    if nrm is not None:
        n = sample(nrm, size, both, k, W, H, at)[..., :3] * 2 - 1
        light = np.array([-0.42, 0.50, 0.76])
        cloth = (
            cloth
            * np.clip(1 + 0.75 * ((n * light).sum(-1) - light[2]), 0.55, 1.35)[
                ..., None
            ]
        )
    alpha = inside * (b[..., 3] if base.shape[-1] == 4 else 1)
    return u8(
        mix(
            np.ones((H, W, 3), np.float32) * rgb(c.get("backing", "#e6e0d6")),
            cloth,
            alpha,
        )
    ), round(wide * F.UNIT_MM, 2)


def build(job):
    out, id_ = job
    p = PATTERNS[id_]
    raw, size = p["make"]()
    mm = [v * F.UNIT_MM for v in size]
    both = p["repeat"] == "both"
    folder = f"{out}/source/{id_}"
    H, W = raw.shape[:2]
    maps, nrm = {}, None
    if p["family"] != "print":
        write(f"{folder}/maps/raw-rgba.png", raw)
        maps["raw-rgba.png"] = {"colourSpace": "linear data", "channels": p["channels"]}
        for i, ch in enumerate("RGBA"):
            write(f"{folder}/maps/{p['channels'][ch]}.png", raw[..., i])
            maps[f"{p['channels'][ch]}.png"] = {
                "colourSpace": "linear data",
                "from_": f"raw-rgba.png {ch}",
                "meaning": MEANING[p["channels"][ch]],
            }
        height = raw[
            ...,
            "RGBA".index(next(k for k, v in p["channels"].items() if v == "height")),
        ]
        nrm = normal(height, mm, p["relief"], both)
        write(f"{folder}/maps/normal.png", nrm)
        maps["normal.png"] = {
            "colourSpace": "linear data",
            "convention": "glTF tangent space, +Y",
            "from_": "height.png",
            "reliefMm": p["relief"],
        }
        if p["family"] == "embroidery":
            write(f"{folder}/maps/metal-mask.png", np.maximum(raw[..., 0], raw[..., 1]))
            maps["metal-mask.png"] = {
                "colourSpace": "linear data",
                "from_": "beaded-thread.png and stars.png, whichever is greater",
                "meaning": "Where the surface is metallic thread.",
            }
        if p.get("edging"):
            write(f"{folder}/maps/outline.png", F.outline(raw[..., 0]))
            maps["outline.png"] = {
                "colourSpace": "linear data",
                "from_": "coverage.png",
                "meaning": "Outer silhouette with net and eyelets filled. Use it to cut the scalloped shape.",
            }
    ways = {}
    for i, (w, c) in enumerate(p["colours"].items()):
        art = raw if p["family"] != "print" or i == 0 else p["make"](c)[0]
        base = base_colour(p, art, c)
        write(f"{folder}/colourways/{w}/basecolor.png", base)
        pic, shown = swatch(p, size, base, nrm, c)
        write(f"{folder}/colourways/{w}/swatch.png", pic)
        ways[w] = {
            "default": i == 0,
            "colours": {k: v for k, v in c.items() if k != "backing"},
            "swatchShowsMm": [shown, round(shown * SWATCH[1] / SWATCH[0], 2)],
        }
        if "backing" in c:
            ways[w]["swatchBacking"] = c["backing"]
    info = {
        "id": id_,
        "name": p["name"],
        "use": "all-over fabric" if both else "trim",
        "repeatMm": {"width": mm[0], "height": mm[1]} if both else {"length": mm[0]},
        "sizeMm": {"width": mm[0], "height": mm[1]},
        "pixels": [W, H],
        "pixelsPerMm": [round(W / mm[0], 4), round(H / mm[1], 4)],
        "repeats": {"u": True, "v": both},
        "wrap": {"u": "repeat", "v": "repeat" if both else "clamp to edge"},
        "axes": "u runs right and v runs down the picture. On a flat swatch, right is +X and the top is -Z.",
        "direction": p["direction"],
        "baseColour": {
            "colourSpace": "sRGB",
            "alpha": "straight, thread coverage"
            if p["family"] == "lace"
            else "none, opaque",
            "bakedLight": False,
        },
        "maps": {k: {a.rstrip("_"): b for a, b in v.items()} for k, v in maps.items()},
        "colourways": ways,
    }
    if p.get("edging"):
        info["edges"] = {
            "sewn": "v = 0, top of the picture",
            "scallops": "towards +v",
            "deepestThreadMm": round(
                float(np.nonzero(raw[..., 0].any(1))[0].max() + 1) / H * mm[1], 2
            ),
        }
    with open(f"{folder}/pattern.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)
        f.write("\n")
    meta = metadata(info)
    os.makedirs(f"{out}/models/{id_}", exist_ok=True)
    with open(
        f"{out}/models/{id_}/metadata.json", "w", encoding="utf-8", newline="\n"
    ) as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return id_


def overview(out, ids):
    """One labelled sheet: a row for each pattern, a column for each colourway."""
    w, h, g = 330, 264, 14
    n = max(len(PATTERNS[i]["colours"]) for i in ids)
    rows = (len(ids) + 1) // 2
    im = np.full((rows * (h + 40) + g, 2 * (n * (w + g) + g), 3), 250, np.uint8)
    for q, i in enumerate(ids):
        x, y = (q % 2) * (n * (w + g) + g) + g, (q // 2) * (h + 40) + 30
        cv2.putText(
            im,
            f"{PATTERNS[i]['name']}  ({i})",
            (x, y - 9),
            0,
            0.5,
            (40, 40, 40),
            1,
            cv2.LINE_AA,
        )
        for j, c in enumerate(PATTERNS[i]["colours"]):
            s = np.asarray(Image.open(f"{out}/source/{i}/colourways/{c}/swatch.png"))
            im[y : y + h, x + j * (w + g) : x + j * (w + g) + w] = cv2.resize(
                s, (w, h), interpolation=cv2.INTER_AREA
            )
    write(f"{out}/overview.png", im)


def checksums(out):
    root = Path(out)
    files = sorted(
        p
        for folder in ("models", "source")
        for p in (root / folder).rglob("*")
        if p.is_file()
    )
    if (root / "overview.png").is_file():
        files.append(root / "overview.png")
    with (root / "SHA256SUMS").open("w", encoding="utf-8", newline="\n") as manifest:
        manifest.writelines(
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(root).as_posix()}\n"
            for path in files
        )


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--out", required=True)
    a.add_argument("--only", nargs="+", choices=list(PATTERNS))
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    ids = a.only or list(PATTERNS)
    if len(ids) != len(set(ids)):
        a.error("Specify each pattern once")
    if Path(a.out).exists() and (
        not Path(a.out).is_dir() or any(Path(a.out).iterdir())
    ):
        a.error("Choose a new or empty output directory")
    with ProcessPoolExecutor(a.jobs) as ex:
        for i in ex.map(build, [(a.out, i) for i in ids]):
            print("built", i, flush=True)
    if not a.only:
        overview(a.out, ids)
    checksums(a.out)

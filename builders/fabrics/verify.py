"""Check a built folder.  python verify.py FOLDER [--rebuild]   With --rebuild it also builds again and compares every file."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import fabric_patterns as F
import numpy as np
from catalogue import PATTERNS
from PIL import Image

HERE = Path(__file__).resolve().parent
bad = []


def need(ok, what):
    if not ok:
        bad.append(what)
        print("FAILED", what)


def chunks(path):
    b = Path(path).read_bytes()
    i, o = 8, []
    while i < len(b):
        n = int.from_bytes(b[i : i + 4], "big")
        o.append(b[i + 4 : i + 8].decode())
        i += 12 + n
    return set(o)


def seam(a, axis):
    """Step across the seam, as a share of the largest step between neighbours inside."""
    x = a.astype(np.float32).reshape(*a.shape[:2], -1)
    d = np.abs(x - np.roll(x, 1, axis)).mean(axis=(1 - axis, 2))
    return d[0] / max(d[1:].max(), 1e-6)


def check(root, id_):
    p, d = PATTERNS[id_], f"{root}/source/{id_}"
    info = json.loads(Path(d, "pattern.json").read_text(encoding="utf-8"))

    def read(f):
        with Image.open(Path(d, f)) as image:
            return np.asarray(image)

    raw, size = p["make"]()
    both, worst = info["repeats"]["v"], 0
    files = [f"maps/{m}" for m in info["maps"]] + [
        f"colourways/{c}/basecolor.png" for c in info["colourways"]
    ]
    for f in files:
        a = read(f)
        need(
            chunks(f"{d}/{f}") == {"IHDR", "IDAT", "IEND"},
            f"{id_} {f}: no embedded extras",
        )
        need([a.shape[1], a.shape[0]] == info["pixels"], f"{id_} {f}: size")
        s = [seam(a, 1)] + ([seam(a, 0)] if both else [])
        worst = max(worst, *s)
        need(max(s) <= 1.05, f"{id_} {f}: seam {max(s):.2f}")
    need(
        np.allclose([v * F.UNIT_MM for v in size], list(info["sizeMm"].values())),
        f"{id_}: size in mm",
    )
    if p["family"] == "print":
        need((raw[..., 3] == 255).all(), f"{id_}: opaque")
        need(
            np.array_equal(read("colourways/rose/basecolor.png"), raw[..., :3]),
            f"{id_}: print matches generator",
        )
        note = "opaque"
    else:
        stored = read("maps/raw-rgba.png")
        need(
            np.array_equal(stored, raw),
            f"{id_}: raw map matches generator in all four channels",
        )
        clear = raw[..., 3] == 0
        need(
            np.array_equal(stored[clear], raw[clear]), f"{id_}: data kept where A is 0"
        )
        for i, ch in enumerate("RGBA"):
            need(
                np.array_equal(read(f"maps/{p['channels'][ch]}.png"), raw[..., i]),
                f"{id_}: {ch} split",
            )
        n = read("maps/normal.png").astype(float) / 127.5 - 1
        need(
            abs(np.linalg.norm(n, axis=-1) - 1).max() < 0.02 and n[..., 2].min() > 0,
            f"{id_}: normals",
        )
        note = f"A is 0 on {clear.mean() * 100:.0f}% of pixels, colour data there on {(clear & raw[..., :3].any(-1)).mean() * 100:.0f}%"
        if p["family"] == "lace":
            for c in info["colourways"]:
                need(
                    np.array_equal(
                        read(f"colourways/{c}/basecolor.png")[..., 3], raw[..., 0]
                    ),
                    f"{id_} {c}: alpha is coverage",
                )
                need(
                    read(f"colourways/{c}/basecolor.png")[..., :3].max(-1).min() > 0,
                    f"{id_} {c}: colour continues under clear areas",
                )
        if p.get("edging"):
            o = read("maps/outline.png")
            need(
                not raw[-5:, :, 0].any() and not o[-5:].any(),
                f"{id_}: clear past the scallops",
            )
            need(
                (o >= raw[..., 0]).all()
                and (np.diff(o.astype(int), axis=0) <= 0).all(),
                f"{id_}: outline",
            )
    print(f"{id_:30s} {len(files):2d} maps, worst seam {worst:.2f}, {note}", flush=True)


def verify(folder, rebuild):
    master = folder / "source"
    patterns = sorted(p.parent.name for p in master.glob("*/pattern.json"))
    if not patterns:
        raise ValueError(f"No patterns in {master}")
    for key in patterns:
        check(folder, key)

    # A build includes its own manifest, the gallery metadata and rendered colour charts.
    # The source tree ships just the flat maps and repeat specifications.
    sums = folder / "SHA256SUMS"
    if sums.exists():
        files = {}
        for line in sums.read_text(encoding="utf-8").splitlines():
            digest, filename = line.split("  ", 1)
            path = folder / filename
            if not path.resolve().is_relative_to(folder.resolve()):
                raise ValueError(f"Invalid path in manifest: {filename}")
            files[filename] = digest
            need(
                hashlib.sha256(path.read_bytes()).hexdigest() == digest,
                f"checksum {filename}",
            )
        print(len(files), "checksums compared")
    else:
        need(set(patterns) == set(PATTERNS), "all catalogue patterns present")

    if rebuild:
        with tempfile.TemporaryDirectory() as t:
            args = [sys.executable, str(HERE / "build.py"), "--out", t]
            if not (folder / "overview.png").exists():
                args.extend(["--only", *patterns])
            subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
            if sums.exists():
                need(
                    (Path(t) / "SHA256SUMS").read_bytes() == sums.read_bytes(),
                    "rebuild is byte-identical",
                )
            else:
                n = 0
                for path in (Path(t) / "source").rglob("*"):
                    if path.is_file() and path.name != "swatch.png":
                        name = path.relative_to(t)
                        need(
                            (folder / name).read_bytes() == path.read_bytes(),
                            f"rebuild {name}",
                        )
                        n += 1
                print(n, "source files compared")
            print("second build compared")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    verify(args.folder, args.rebuild)
    print("all good" if not bad else f"{len(bad)} failed")
    sys.exit(bool(bad))

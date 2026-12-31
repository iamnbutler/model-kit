"""Build and verify the wooden innkeeper and scarf rigs from the saved Kit models."""

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "bin"), str(ROOT / "builders/models"), str(ROOT / "builders/shared")]
from inn_player import EYES, LOOKS, POSES, linear
from inn_scenes import anchors
from revolving import split

TYPES = {5120: "<i1", 5121: "<u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# Kit axes (metres, +Y up, +Z front) to Blender's (+Z up, -Y front).
BLENDER = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
# A 16-bit UV step is 1.5e-5, so this can't hide an error of one step.
CLOSE = 1e-6


def raw(doc, body, index):
    """The numbers exactly as an accessor stores them. Use this only to copy them."""
    a = doc["accessors"][index]
    view = doc["bufferViews"][a["bufferView"]]
    assert "byteStride" not in view and "sparse" not in a, "unexpected accessor layout"
    n = WIDTH[a["type"]]
    at = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(body), TYPES[a["componentType"]], a["count"] * n, at).reshape(-1, n)


def read(doc, body, index):
    """The values an accessor means. Normalized integers stand for 0 to 1, or -1 to 1 when signed."""
    a, v = doc["accessors"][index], raw(doc, body, index)
    if not a.get("normalized"):
        return v
    top = np.iinfo(v.dtype).max
    return np.maximum(v.astype(float) / top, -1.0)


def bone(name):
    return name.lower().replace(" ", "_").replace("-", "_")


def skeleton(doc):
    """Bones as (name, parent, place in centimetres) from the root down, the bone each node's mesh follows, and where each node stands."""
    nodes = doc["nodes"]
    up = {c: i for i, n in enumerate(nodes) for c in n.get("children", ())}
    root = doc["scenes"][0]["nodes"][0]

    def name(i):
        return "root" if i == root or nodes[i]["name"] == "Fixed" else bone(nodes[i]["name"])

    def at(i):
        assert "rotation" not in nodes[i] and "scale" not in nodes[i], "expected a resting pose"
        return np.array(nodes[i].get("translation", (0, 0, 0)), float) + (at(up[i]) if i in up else 0)

    order, todo = [], [root]
    while todo:
        i = todo.pop(0)
        order += [i] if nodes[i]["name"] != "Fixed" else []
        todo += nodes[i].get("children", [])
    bones = [
        (name(i), name(up[i]) if i in up else None, (BLENDER @ at(i) * 100).round(4).tolist()) for i in order
    ]
    return bones, name, at


def gather(data):
    """The whole mesh as arrays: one entry per triangle corner for normals and UVs, one per triangle for its material."""
    doc, body = split(data)
    bones, name, at = skeleton(doc)
    where = {n: k for k, (n, *_) in enumerate(bones)}
    P, N, T, F, S, O, slots, n = [], [], [], [], [], [], [], 0
    for i, node in enumerate(doc["nodes"]):
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():

            def get(key, attributes=prim["attributes"]):
                return read(doc, body, attributes[key])

            m = doc["materials"][prim["material"]]
            m = m["name"], tuple(m["pbrMetallicRoughness"].get("baseColorFactor", (1, 1, 1, 1))[:3])
            slots += [m] if m not in slots else []
            f = read(doc, body, prim["indices"]).reshape(-1, 3).astype(int)
            P.append((get("POSITION") + at(i)) @ BLENDER.T * 100)
            N.append(get("NORMAL") @ BLENDER.T)
            # glTF measures V down from the top of the picture, Blender and FBX up from the bottom.
            T.append(get("TEXCOORD_0") * (1, -1) + (0, 1))
            F.append(f + n)
            S.append(np.full(len(f), slots.index(m)))
            O.append(np.full(len(P[-1]), where[name(i)]))
            n += len(P[-1])
    P, N, T, F, S, O = map(np.concatenate, (P, N, T, F, S, O))
    if T.min() < -CLOSE or T.max() > 1 + CLOSE:
        raise ValueError(
            f"UVs run from {T.min():g} to {T.max():g}, not 0 to 1. Was a normalized accessor read raw?"
        )
    # Corners in the same place on the same bone share a point.
    _, first, same = np.unique(
        np.column_stack((np.round(P, 4), O)), axis=0, return_index=True, return_inverse=True
    )
    corner = F.ravel()
    mesh = dict(
        points=P[first], faces=same.ravel()[F], normals=N[corner], uv=T[corner], slot=S, owner=O[first]
    )
    return mesh, dict(bones=bones, weighted=sorted({bones[k][0] for k in O}), materials=slots)


def blender(script, *args):
    """Run one of the scripts beside this one inside Blender, in background mode."""
    r = subprocess.run(
        [
            "blender",
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--offline-mode",
            "-t",
            "2",
            "--python-exit-code",
            "1",
            "--python",
            HERE / script,
            "--",
            *args,
        ],
        # The factory startup screen otherwise saves the user's home folder.
        env={**os.environ, "HOME": Path.cwd().anchor},
        capture_output=True,
        check=False,
        text=True,
        timeout=170,
    )
    if r.returncode:
        raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])


def readback(file, folder):
    """What is really in a saved FBX or Blender file."""
    out = Path(folder) / (Path(file).name + ".npz")
    blender("rig_read.py", file, out)
    got = dict(np.load(out))
    return got, json.loads(str(got.pop("info")))


def same_uvs(got, mesh, name):
    """Every corner of a saved file must have the UV that the GLB gives it."""
    if got["uv"].shape != mesh["uv"].shape:
        raise ValueError(f"{name} has {len(got['uv'])} UV corners, not {len(mesh['uv'])}")
    off = np.abs(got["uv"] - mesh["uv"]).max()
    if off > CLOSE:
        raise ValueError(
            f"{name}: UVs are up to {off:g} away from the GLB. They run from {got['uv'].min():g} to {got['uv'].max():g}"
        )
    return off


def rig(data, folder, name, poses=None):
    """Export a GLB as NAME.fbx, plus NAME.blend when there are poses to put in it."""
    ends = ("fbx", "blend") if poses else ("fbx",)
    folder = Path(folder)
    for end in ends:
        if (folder / f"{name}.{end}").exists():
            raise FileExistsError(f"{folder / name}.{end} is already there. Export to a new folder.")
    mesh, info = gather(data)
    with tempfile.TemporaryDirectory(prefix="rig-") as t:
        t = Path(t)
        np.savez(
            t / "mesh.npz",
            **mesh,
            info=json.dumps({**info, "name": name, "mesh": name, "poses": poses or {}}),
        )
        paint = paint_map(data)
        (t / "paint.png").write_bytes(paint)
        blender("rig_blend.py", t / "mesh.npz", *(t / f"{name}.{end}" for end in ends))
        for end in ends:
            got, details = readback(t / f"{name}.{end}", t)
            same_uvs(got, mesh, f"{name}.{end}")
            if set(details["bones"]) != {row[0] for row in info["bones"]}:
                raise ValueError(f"{name}.{end} has different bones")
            if end == "blend" and set(details["actions"]) != set(poses):
                raise ValueError("Missing player poses")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / ("T_" + name[3:] + "_Paint.png")).write_bytes(paint)
        for end in ends:
            shutil.copyfile(t / f"{name}.{end}", folder / f"{name}.{end}")
    return info["bones"]


# Optional tool and dish placements for the corresponding key poses.
PROPS = {
    "Carry": {"trencher": {"position": [52.649, 0.0, 78.0], "rotation": [0.0, 0.0, 0.0, 1.0]}},
    "Run": {"trencher": {"position": [66.964, 0.0, 78.0], "rotation": [0.0, 0.0, 0.0, 1.0]}},
    "Chop": {
        "board": {"position": [55.0, 0.0, 90.0], "rotation": [0.0, 0.0, 0.0, 1.0]},
        "carrot": {"position": [55.0, 4.0, 97.1], "rotation": [0.0, 0.0, 0.06976, 0.99756]},
        "cleaver": {
            "position": [22.052, 43.579, 135.371],
            "rotation": [0.48343, -0.49913, -0.27067, 0.66626],
        },
    },
    "Mop": {"mop": {"head": [70.0, -14.0, 0.0], "top_of_pole": [27.183, 36.846, 99.907]}},
}


def paint_map(data):
    doc, binary = split(data)
    view = doc["bufferViews"][doc["images"][0]["bufferView"]]
    start = view.get("byteOffset", 0)
    source = io.BytesIO(binary[start : start + view["byteLength"]])
    out = io.BytesIO()
    with Image.open(source) as image:
        image.convert("RGB").save(out, format="PNG", optimize=True)
    return out.getvalue()


def rounded(vector, places=3):
    return [round(float(v), places) + 0.0 for v in vector]


def key_poses():
    """Convert each socket and joint in the six saved GLBs to component space."""
    unreal = np.array([[0, 0, 1], [-1, 0, 0], [0, 1, 0]], float)
    blend, engine = {}, {}
    for pose in POSES:
        title = pose.title()
        blend[title] = {}
        engine[title] = dict(bones={}, props=PROPS.get(title, {}))
        for name, values in anchors(pose).items():
            key = "root" if name == "inn-player" else bone(name)
            world = np.array(values).reshape(4, 4).T
            position = world[:3, 3] * 100
            rotation = world[:3, :3]
            q = Rotation.from_matrix(BLENDER @ rotation @ BLENDER.T).as_quat()
            blend[title][key] = [(BLENDER @ position).tolist(), [q[3], *q[:3]]]
            q = Rotation.from_matrix(unreal @ rotation @ unreal.T).as_quat()
            engine[title]["bones"][key] = dict(position=rounded(unreal @ position), rotation=rounded(q, 5))
    return blend, engine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True, help="New output directory")
    out = parser.parse_args().output.resolve()
    if out.exists():
        parser.error("Choose a new directory to keep existing rigs intact.")
    models = ROOT / "kit/originals"
    blend, engine = key_poses()
    bones = rig((models / "inn-player/model.glb").read_bytes(), out, "SK_Player", blend)
    rig((models / "inn-wear-scarf/model.glb").read_bytes(), out, "SK_Scarf")
    legend = dict(
        about="Unreal component space in centimetres. +X forward, +Y right, +Z up. Rotations are XYZW turns from rest. Every bone is upright and unrotated at rest.",
        height=122,
        mitten_radius=8.5,
        bones={n: dict(parent=p, rest=rounded((-y, -x, z))) for n, p, (x, y, z) in bones},
        colours={
            k: {
                part: dict(srgb="#" + tone, linear=linear(tone))
                for part, tone in {**look, "eyes": EYES}.items()
            }
            for k, look in LOOKS.items()
        },
        poses=engine,
    )
    (out / "player.json").write_text(json.dumps(legend, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(bones)} player bones and {len(blend)} poses in {out}")


if __name__ == "__main__":
    main()

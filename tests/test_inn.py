"""Assembly checks for the inn. Use the GLB transforms the game receives."""

import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))

import catalog
from bounds import IDENTITY, multiply, transform
from glb import check_glb


def document(view):
    with catalog.glb_path(view).open("rb") as stream:
        return check_glb(stream)


def sockets(view):
    doc = document(view)
    stack = [(i, IDENTITY) for i in doc["scenes"][doc.get("scene", 0)]["nodes"]]
    result = {}
    while stack:
        idx, frame = stack.pop()
        node = doc["nodes"][idx]
        pose = multiply(frame, transform(node))
        if "mesh" not in node and not node.get("children"):
            result[node["name"]] = tuple(round(x, 5) for x in pose[12:15])
        stack.extend((i, pose) for i in node.get("children", []))
    return result


class InnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_work_surfaces_and_dining_sockets_match_the_cooking_set(self):
        for key, previous, names in (
            ("counter", "counter", ("top",)),
            ("hearth", "hob", ("top",)),
            ("wash", "sink", ("basin", "top")),
            ("prep", "prep-counter", ("top",)),
            ("pantry", "shelf-counter", ("top", "shelf", "floor-shelf")),
            ("chair", "trattoria-chair", ("seat",)),
            ("table", "harbour-table", ("plate-front", "drink-front", "plate-back", "drink-back", "top")),
            ("trencher", "plate", ("top",)),
        ):
            expected = sockets(self.rows["cook-" + previous])
            for view in catalog.views(self.rows["inn-" + key]):
                with self.subTest(key=key, state=view.get("state")):
                    actual = sockets(view)
                    for name in names:
                        self.assertEqual(actual[name], expected[name])

    def test_grid_and_support_surfaces(self):
        for key in ("floor", "prep", "counter", "hearth", "pantry", "table", "wash"):
            for view in catalog.views(self.rows["inn-" + key]):
                with self.subTest(key=key, state=view.get("state")):
                    limits = view["boundsMeters"]
                    self.assertEqual(limits["max" if key == "floor" else "min"][1], 0)
                    for axis in (0, 2):
                        self.assertGreaterEqual(limits["min"][axis], -0.5)
                        self.assertLessEqual(limits["max"][axis], 0.5)
                    if key not in ("floor", "wash"):
                        self.assertEqual(limits["max"][1], sockets(view)["top"][1])
        for wall in catalog.views(self.rows["inn-wall"]):
            self.assertEqual(wall["boundsMeters"], {"min": [-0.5, 0, -0.06], "max": [0.5, 2.2, 0.06]})
        table = sockets(self.rows["inn-table"])
        self.assertEqual(table["chair-front"], (0, 0, 0.8))
        self.assertEqual(table["chair-back"], (0, 0, -0.8))

    def test_motion_and_finish(self):
        for key, clips in {
            "butter-sword": {"Wobble"},
            "dragon-kettle": {"Rattle"},
            "hearth": {"Flicker"},
            "helm-light": {"Flicker"},
            "wash": {"Pump"},
            "pantry": {"Open", "Close"},
        }.items():
            for view in catalog.views(self.rows["inn-" + key]):
                with self.subTest(key=key, state=view.get("state")):
                    doc = document(view)
                    self.assertEqual(view["cost"]["level"], "none")
                    for mat in doc["materials"]:
                        pbr = mat["pbrMetallicRoughness"]
                        self.assertEqual(pbr["metallicFactor"], 0)
                        self.assertGreaterEqual(pbr["roughnessFactor"], 0.8)
                    intended = set() if view.get("state") in ("cold", "out") else clips
                    self.assertEqual({a["name"] for a in doc.get("animations", [])}, intended)

    def test_shutter_clips_meet_the_two_rest_poses(self):
        """Let a game swap to a static state after either direction of travel."""
        states = {v["state"]: v for v in catalog.views(self.rows["inn-pantry"])}
        poses = {key: {n["name"]: n for n in document(v)["nodes"]} for key, v in states.items()}
        for view in states.values():
            doc = document(view)
            glb = catalog.glb_path(view).read_bytes()
            start = 28 + struct.unpack_from("<I", glb, 12)[0]
            for anim in doc["animations"]:
                ends = ("shut", "open") if anim["name"] == "Open" else ("open", "shut")
                for ch in anim["channels"]:
                    node = doc["nodes"][ch["target"]["node"]]["name"]
                    path = ch["target"]["path"]
                    attr = doc["accessors"][anim["samplers"][ch["sampler"]]["output"]]
                    buf = doc["bufferViews"][attr["bufferView"]]
                    width = {"rotation": 4, "translation": 3}[path]
                    offset = start + buf.get("byteOffset", 0) + attr.get("byteOffset", 0)
                    for state, i in zip(ends, [0, attr["count"] - 1]):
                        frame = struct.unpack_from(
                            f"<{width}f", glb, offset + i * buf.get("byteStride", 4 * width)
                        )
                        target = poses[state][node].get(path, (0, 0, 0, 1)[:width])
                        for actual, expected in zip(frame, target):
                            self.assertAlmostEqual(actual, expected, delta=0.000001)

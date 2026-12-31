"""Check what a game built on the cooking set relies on: levels, layers, sockets and loops."""

import json
import math
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
import catalog

TABLES = ("cook-trattoria-table", "cook-diner-table", "cook-noodle-table", "cook-harbour-table")


def document(row):
    glb = catalog.glb_path(row).read_bytes()
    length = struct.unpack_from("<I", glb, 12)[0]
    return json.loads(glb[20:20 + length]), memoryview(glb)[28 + length:]


def sockets(row):
    """Named nodes without a mesh, at their rest position in the model."""
    doc, _ = document(row)
    found = {}
    stack = [(i, (0, 0, 0)) for i in doc["scenes"][0]["nodes"]]
    while stack:
        index, base = stack.pop()
        node = doc["nodes"][index]
        at = tuple(a + b for a, b in zip(base, node.get("translation", (0, 0, 0))))
        if "mesh" not in node:
            found[node["name"]] = at
        stack.extend((child, at) for child in node.get("children", []))
    return found


def turned(q, v):
    """v rotated by the quaternion q, x y z w."""
    x, y, z, w = q
    t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]
    return (v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0])


def heights(doc, raw, clip, name):
    """The lowest point of a part, tool included, at every key of a clip."""

    def values(index):
        attr = doc["accessors"][index]
        size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[attr["type"]]
        start = doc["bufferViews"][attr["bufferView"]]["byteOffset"]
        flat = struct.unpack_from(f"<{attr['count'] * size}f", raw, start)
        return [flat[i:i + size] for i in range(0, len(flat), size)]

    clip = next(c for c in doc["animations"] if c["name"] == clip)
    moves = {}
    for channel in clip["channels"]:
        sampler = clip["samplers"][channel["sampler"]]
        moves[channel["target"]["node"], channel["target"]["path"]] = values(sampler["output"])
    index = next(i for i, n in enumerate(doc["nodes"]) if n["name"] == name)
    parents = {child: i for i, n in enumerate(doc["nodes"]) for child in n.get("children", [])}
    vertices = [v for p in doc["meshes"][doc["nodes"][index]["mesh"]]["primitives"]
                for v in values(p["attributes"]["POSITION"])]
    for k in range(max(len(v) for (n, _), v in moves.items() if n == index)):
        points, node = vertices, index
        while node is not None:
            still = doc["nodes"][node]
            rest = {"translation": still.get("translation", (0, 0, 0)), "rotation": still.get("rotation", (0, 0, 0, 1))}
            at, turn = (moves[node, path][k] if (node, path) in moves else rest[path] for path in ("translation", "rotation"))
            points = [tuple(a + b for a, b in zip(turned(turn, v), at)) for v in points]
            node = parents.get(node)
        yield k, min(p[1] for p in points)


class Cooking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {k: r for k, r in catalog.load().items() if r.get("createdFor") == "Cooking game set"}

    def pick(self, key, state=None):
        return catalog.lookup(self.rows, key, state)

    def test_every_model_and_state_is_within_the_size_limits(self):
        for key, row in self.rows.items():
            for view in catalog.views(row) if row["kind"] == "model" else ():
                with self.subTest(model=key, state=view.get("state")):
                    self.assertEqual(view["cost"]["level"], "none")

    def test_worktops_are_level_and_neighbours_do_not_overlap(self):
        for key in ("cook-counter", "cook-drawer-counter", "cook-corner-counter", "cook-shelf-counter", "cook-pass", "cook-oven"):
            for view in catalog.views(self.rows[key]):
                with self.subTest(model=key, state=view["state"]):
                    self.assertAlmostEqual(sockets(view)["top"][1], 0.9, delta=0.005)
                    self.assertGreaterEqual(view["boundsMeters"]["min"][0], -0.501)
                    self.assertLessEqual(view["boundsMeters"]["max"][0], 0.501)

    def test_burger_layers_rest_on_one_another(self):
        for view in catalog.views(self.rows["cook-burger"]):
            if view["state"] == "apart":
                continue
            level = 0
            for part in view["parts"]:
                layer = self.pick(part["id"], part.get("state"))
                with self.subTest(burger=view["state"], layer=part["id"]):
                    self.assertAlmostEqual(part["translation"][1], level, delta=0.002)
                level += sockets(layer).get("top", (0, 0))[1]

    def test_food_fits_the_pan_at_every_stage(self):
        for key in ("cook-scrambled-eggs", "cook-pan-mushrooms", "cook-pancake", "cook-patty", "cook-egg"):
            for view in catalog.views(self.rows[key]):
                box = view["boundsMeters"]
                with self.subTest(food=key, state=view["state"]):
                    self.assertLess(max(abs(box[side][axis]) for side in box for axis in (0, 2)), 0.2)

    def test_two_plates_and_two_drinks_fit_each_table(self):
        for key in TABLES:
            at = sockets(self.rows[key])
            with self.subTest(table=key):
                self.assertGreater(math.dist(at["plate-front"], at["plate-back"]), 0.54)
                for side in ("front", "back"):
                    self.assertGreater(math.dist(at["plate-" + side], at["drink-" + side]), 0.33)

    def test_walks_and_other_loops_end_where_they_began(self):
        for key in ("cook-chef", "cook-waiter", "cook-guest"):
            doc, raw = document(self.rows[key])
            self.assertIn("Walk", [clip["name"] for clip in doc["animations"]])
            for clip in doc["animations"]:
                for sampler in clip["samplers"]:
                    attr = doc["accessors"][sampler["output"]]
                    view = doc["bufferViews"][attr["bufferView"]]
                    size = {"VEC3": 3, "VEC4": 4}[attr["type"]]
                    values = struct.unpack_from(f"<{attr['count'] * size}f", raw, view["byteOffset"])
                    for a, b in zip(values[:size], values[-size:]):
                        self.assertAlmostEqual(a, b, delta=1e-4, msg=f"{key} {clip['name']}")

    def test_paws_and_tools_rest_on_the_surface_without_sinking_in(self):
        # Surfaces with the station centred 0.8 m ahead, or a table in front of a seat.
        board, rim, table = 0.935, 1.0, 0.75
        for key, state, clip, limits in (
            ("cook-chef", None, "Chop", {"Hand L": board, "Hand R": board}),
            ("cook-chef", "rabbit", "Stir", {"Hand L": 0.9, "Hand R": rim}),
            ("cook-guest", None, "Sit", {"Hand L": table, "Hand R": table}),
            ("cook-guest", "fox", "Eat", {"Hand L": table, "Hand R": table}),
            ("cook-staff-at-work", "chopping", "Chop", {"Hand L": board, "Hand R": board}),
            ("cook-seated-guest", "bear", "Sit", {"Hand L": table, "Hand R": table}),
        ):
            doc, raw = document(self.pick(key, state))
            for name, surface in limits.items():
                lowest = min(low for _, low in heights(doc, raw, clip, name))
                with self.subTest(model=key, state=state, clip=clip, part=name):
                    self.assertGreaterEqual(lowest, surface - 0.006)
                    if surface != rim and name == "Hand L" and clip != "Stir":
                        self.assertLessEqual(lowest, surface + 0.01)

    def test_breakfast_follows_eight_steps(self):
        steps = self.rows["cook-breakfast-steps"]["states"]
        self.assertEqual([s["id"] for s in steps], ["gather", "chop", "toast", "whisk", "fry", "juice", "plate", "wash"])
        self.assertEqual({p.get("state") for p in steps[4]["parts"] if p["id"] == "cook-scrambled-eggs"}, {"raw", "setting", "cooked"})


if __name__ == "__main__":
    unittest.main()

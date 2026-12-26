"""Check the exported town, including joints and moving parts, using only the standard library."""

import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
import catalog
import downloads


def geometry(glb):
    length = struct.unpack_from("<I", glb, 12)[0]
    return json.loads(glb[20:20 + length]), memoryview(glb)[28 + length:]


def vectors(doc, raw, index):
    attr = doc["accessors"][index]
    view = doc["bufferViews"][attr["bufferView"]]
    assert attr["componentType"] == 5126 and attr["type"] == "VEC3"
    start = view.get("byteOffset", 0) + attr.get("byteOffset", 0)
    step = view.get("byteStride", 12)
    return [struct.unpack_from("<3f", raw, start + step * i) for i in range(attr["count"])]


def points(row):
    doc, raw = geometry(catalog.glb_path(row).read_bytes())
    for prim in doc["meshes"][0]["primitives"]:
        yield from vectors(doc, raw, prim["attributes"]["POSITION"])


class Beckford(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_model_budgets_and_building_footprints(self):
        for key, row in self.rows.items():
            if not key.startswith("beck-") or row["kind"] != "model":
                continue
            for pick in catalog.views(row):
                with self.subTest(model=key, state=pick.get("state")):
                    self.assertEqual(pick["cost"]["level"], "none")
                    if row["category"] == "Buildings":
                        self.assertEqual(pick["boundsMeters"]["min"][1], 0)
                        for side in ("min", "max"):
                            for axis in (0, 2):
                                self.assertAlmostEqual(pick["boundsMeters"][side][axis],
                                                       row["boundsMeters"][side][axis], delta=0.025)

    def test_distant_scenes_retain_every_placement_and_use_declared_levels(self):
        for key, row in self.rows.items():
            if not key.startswith("beck-") or row["kind"] != "recipe" or "states" not in row:
                continue
            with self.subTest(recipe=key):
                far = catalog.select(row, "distant")
                self.assertLess(far["triangles"], row["triangles"])
                self.assertLess(far["sizeBytes"], row["sizeBytes"])
                self.assertEqual(len(far["parts"]), len(row["parts"]))
                for part, other in zip(row["parts"], far["parts"]):
                    model = self.rows[part["id"]]
                    state = part.get("state", model.get("defaultState"))
                    pick = next((s for s in model.get("states", []) if s["id"] == state), {})
                    expected = dict(part)
                    if pick.get("lods"):
                        expected["state"] = pick["lods"][-1]
                    self.assertEqual(other, expected)

    def test_road_climbs_to_the_two_bays_and_the_opposite_quay(self):
        for town in catalog.views(self.rows["beck-old-town"]):
            def parts(key, plan=town["parts"]):
                return [p for p in plan if p["id"] == key]

            bays = sorted(p["translation"] for p in parts("beck-bridge-bay"))
            span = self.rows["beck-bridge-bay"]["dimensionsMeters"][0]
            width = catalog.select(self.rows["beck-river"], "wide")["dimensionsMeters"][0]
            self.assertEqual(bays, [[-span / 2, 0, 0], [span / 2, 0, 0]])
            self.assertEqual(span * 2, width)
            quay = self.rows["beck-quay-wall"]
            level = quay["boundsMeters"]["max"][1]
            for side in (-1, 1):
                wall = side * width / 2
                self.assertIn([wall, 0, 0], [p["translation"] for p in parts("beck-quay-wall")])
                lane = min(parts("beck-cobble-lane"), key=lambda p, w=wall: abs(p["translation"][0] - w))
                x, y, z = lane["translation"]
                model = catalog.lookup(self.rows, lane["id"], lane["state"])
                end = -side * model["dimensionsMeters"][0] / 2
                self.assertEqual(z, 0)
                self.assertEqual(x + end, wall - side * quay["boundsMeters"]["min"][2])
                # The mortar bed is continuous, even under the worn flint edges.
                bottom = min(py for px, py, _ in points(model) if px == end)
                self.assertAlmostEqual(y + bottom + 0.10, level)
        for bay in catalog.views(self.rows["beck-bridge-bay"]):
            for end in (-span / 2, span / 2):
                deck = [y for x, y, z in points(bay) if x == end and abs(z) < 1.9]
                self.assertAlmostEqual(max(deck), level, delta=0.01)

    def test_water_rings_loop_in_the_standalone_and_assembled_glbs(self):
        self.assertFalse(catalog.select(self.rows["beck-kingfisher-fountain"], "dry")["animated"])
        for key in ("beck-kingfisher-fountain", "beck-rose-steps"):
            doc, raw = geometry(downloads.payload(self.rows, self.rows[key]))
            clip = next(c for c in doc["animations"] if c["name"] == "Water rings")
            rings = set()
            for channel in clip["channels"]:
                sampler = clip["samplers"][channel["sampler"]]
                samples = vectors(doc, raw, sampler["output"])
                self.assertEqual(samples[0], samples[-1])
                self.assertGreater(len(set(samples)), 2)
                if channel["target"]["path"] == "scale":
                    rings.add(channel["target"]["node"])
                    self.assertTrue(all(x == z and x > 0 and y == 1 for x, y, z in samples))
            self.assertEqual(len(rings), 3)

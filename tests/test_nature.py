"""Check the saved assets directly, without the optional builder dependencies."""

import json
import struct
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
import catalog
import search
from server import card


def positions(row):
    """These builders put the fixed mesh first, with local float32 vertices."""
    data = catalog.glb_path(row).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    index = doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
    attr = doc["accessors"][index]
    view = doc["bufferViews"][attr["bufferView"]]
    start = 28 + size + view.get("byteOffset", 0) + attr.get("byteOffset", 0)
    stride = view.get("byteStride", 12)
    return (struct.unpack_from("<3f", data, start + i * stride) for i in range(attr["count"]))


def edges(row):
    """Collect the upper surface at each joint, ignoring the soil underneath."""
    sides = [{}, {}, {}, {}]
    for x, y, z in positions(row):
        for side, (distance, along) in zip(sides, ((-z, x), (x, z), (z, x), (-x, z))):
            if distance == 2:
                t = round(along, 5)
                side[t] = max(y, side.get(t, -1))
    return sides


class Nature(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_section_belongs_to_the_object(self):
        item = dict(id="elm", name="Elm", category="Nature")
        self.assertNotIn("section", catalog.metadata(json.dumps(item).encode(), "model"))
        for fields in (dict(section=" "), dict(section=2),
                       dict(defaultState="bare", states=[dict(id="bare", section="Trees")])):
            with self.assertRaises(ValueError):
                catalog.metadata(json.dumps(dict(item, **fields)).encode(), "model")

    def test_section_filters_follow_the_selected_state(self):
        rocks = search.find(self.rows, category="nature", section="rOcKs", state="mossy", limit=0)
        by_id = {r["id"]: r for r in rocks}
        for key in ("lb-glacial-erratic", "lb-gneiss-cleft", "lb-tor-of-stones"):
            moss = card(by_id[key])
            self.assertEqual(moss["section"], "Rocks")
            self.assertTrue(moss["thumbnail"].endswith("/states/mossy.webp"))
            self.assertGreater(moss["triangles"], self.rows[key]["triangles"])
        paths = search.find(self.rows, scope="recipes", section="Paths & trails", state="winter")
        self.assertIn("lb-brook-walk", [r["id"] for r in paths])
        self.assertTrue(all(r["section"] == "Paths & trails" for r in paths))

    def test_cli_counts_named_sections_on_both_shelves(self):
        result = subprocess.check_output([sys.executable, ROOT / "bin/models", "sections",
                                          "--category", "Nature", "--scope", "all", "--json"])
        expected = Counter(r["section"] for r in self.rows.values()
                           if r["category"] == "Nature" and "section" in r)
        self.assertEqual(json.loads(result), expected)

    def test_flower_heads_change_on_fixed_stems(self):
        stems = set(positions(catalog.lookup(self.rows, "lb-meadow-spray", "bare")))
        for view in catalog.views(self.rows["lb-meadow-spray"]):
            self.assertTrue(stems.issubset(positions(view)), view["state"])
        heads = self.rows["lb-wildflower-head"]
        recipe = self.rows["lb-mixed-wildflowers"]
        for view in catalog.views(recipe):
            base, *tips = view["parts"]
            self.assertEqual(base, {"id": "lb-meadow-spray", "state": "bare"})
            self.assertEqual(len(tips), 3)
            for tip, original in zip(tips, recipe["parts"][1:]):
                self.assertEqual(tip["id"], heads["id"])
                self.assertEqual(tip, dict(original, state=tip["state"]))

    def test_orchard_root_position_and_lighter_crowns(self):
        tree = self.rows["lb-crabapple"]
        trunk = {p for p in positions(tree) if p[1] <= 0.25}
        self.assertTrue(trunk)
        orchard = self.rows["lb-orchard-year"]
        original = next(p for p in orchard["parts"] if p["id"] == tree["id"])
        for view in catalog.views(orchard):
            part = next(p for p in view["parts"] if p["id"] == tree["id"])
            self.assertEqual(part, dict(original, state=part["state"]))
            self.assertTrue(trunk.issubset(positions(catalog.select(tree, part["state"]))))
        for state in tree["states"]:
            for key in state.get("lods", []):
                self.assertLess(catalog.select(tree, key)["triangles"], state["triangles"])

    def test_tile_edges_match_after_rotation_and_elevation(self):
        # In order -Z, +X, +Z, -X. Dots mark grass. Dashes are sloping banks.
        tiles = {
            "meadow-ground": "....", "meadow-pond": "....",
            "trail-straight": "T.T.", "trail-bend": "T.T.", "trail-turn": "TT..",
            "trail-end": "..T.", "trail-fork": "TT.T", "trail-crossroads": "TTTT", "trail-rise": "T-T-",
            "brook-straight": "W.W.", "brook-bend": "W.W.", "brook-turn": "WW..",
            "brook-island": "W.W.", "brook-pool": "W.W.", "brook-crossing": "WTWT",
            "brook-spring": "..W.", "brook-merge": "W.WW", "brook-rapids": "W-W-", "brook-falls": "W-W-",
        }
        uphill = {"trail-rise": 1, "brook-rapids": 1, "brook-falls": 2}
        profiles = {}
        for code, key, centre in [(".", "meadow-ground", 0), ("T", "trail-straight", -0.023),
                                  ("W", "brook-straight", -0.14)]:
            side = edges(self.rows["lb-" + key])[0]
            self.assertEqual(set(side), {i / 10 for i in range(-20, 21)})
            self.assertAlmostEqual(side[0], centre)
            profiles[code] = {-t: round(y, 5) for t, y in side.items()}
        for key, layout in tiles.items():
            for view in catalog.views(self.rows["lb-" + key]):
                for i, (edge, code) in enumerate(zip(edges(view), layout)):
                    if code != "-":
                        rise = uphill.get(key, 0) if i == 0 else 0
                        actual = {t: round(y - rise, 5) for t, y in edge.items()}
                        self.assertEqual(actual, profiles[code], (key, view["state"], i))

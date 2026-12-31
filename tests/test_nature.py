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


def geometry(row):
    data = catalog.glb_path(row).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + size]), memoryview(data)[28 + size:]


def positions(row):
    """These builders put the fixed mesh first, with local float32 vertices."""
    doc, data = geometry(row)
    index = doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
    return vectors(doc, data, index)


def vectors(doc, data, index):
    attr = doc["accessors"][index]
    view = doc["bufferViews"][attr["bufferView"]]
    start = view.get("byteOffset", 0) + attr.get("byteOffset", 0)
    stride = view.get("byteStride", 12)
    return (struct.unpack_from("<3f", data, start + i * stride) for i in range(attr["count"]))


def edges(row, half=2):
    """Collect the upper surface at each joint, ignoring the soil underneath."""
    sides = [{}, {}, {}, {}]
    for x, y, z in positions(row):
        for side, (distance, along) in zip(sides, ((-z, x), (x, z), (z, x), (-x, z))):
            if distance == half:
                t = round(along, 5)
                side[t] = max(y, side.get(t, -1))
    return sides


class Nature(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_section_belongs_to_the_object(self):
        item = dict(id="elm", name="Elm", category="Nature", tags=["tree"])
        with self.assertRaises(ValueError):
            catalog.metadata(json.dumps(item).encode(), "model")
        item["section"] = "Trees"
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
        paths = search.find(self.rows, scope="scenes", section="Paths & trails", state="winter")
        self.assertIn("lb-brook-walk", [r["id"] for r in paths])
        self.assertTrue(all(r["section"] == "Paths & trails" for r in paths))

    def test_cli_counts_named_sections_on_both_shelves(self):
        result = subprocess.check_output([sys.executable, ROOT / "bin/models", "sections",
                                          "--category", "Nature", "--scope", "all", "--json"])
        expected = Counter(r["section"] for r in self.rows.values()
                           if r["category"] == "Nature" and "section" in r)
        self.assertEqual(json.loads(result), expected)

    def test_sky_and_ranges_share_their_own_category_with_the_pass(self):
        results = search.find(self.rows, category="Backdrops", scope="all",
                              state="winter", limit=0)
        winter = {r["id"]: r for r in results}
        for key in ("lb-alpine-sky", "lb-alpine-ranges", "lb-alpine-pass"):
            self.assertEqual(winter[key]["state"], "winter")
            self.assertEqual(winter[key]["section"], "Skies" if key == "lb-alpine-sky" else "Landscapes")

    def test_alpine_pass_centres_the_matching_sky_on_the_camera(self):
        recipe = self.rows["lb-alpine-pass"]
        self.assertEqual(recipe["preview"], self.rows["lb-alpine-ranges"]["preview"])
        self.assertEqual([s["id"] for s in recipe["states"]], ["spring", "summer", "autumn", "winter"])
        for view in catalog.views(recipe):
            sky, hills = view["parts"]
            self.assertEqual(sky, dict(id="lb-alpine-sky", state=view["state"],
                                       translation=recipe["preview"]["position"]))
            self.assertEqual(hills, dict(id="lb-alpine-ranges", state=view["state"]))

    def test_backdrops_change_colour_without_moving_the_skyline(self):
        for key in ("lb-alpine-sky", "lb-alpine-ranges"):
            original = None
            textures = set()
            for view in catalog.views(self.rows[key]):
                doc, data = geometry(view)

                def buffer(index):
                    buf = doc["bufferViews"][index]
                    offset = buf.get("byteOffset", 0)
                    return data[offset:offset + buf["byteLength"]]

                textures.add(tuple(buffer(image["bufferView"]) for image in doc["images"]))
                layers = {}
                for mesh in doc["meshes"]:
                    prim, = mesh["primitives"]
                    material = doc["materials"][prim["material"]]
                    self.assertIn("KHR_materials_unlit", material["extensions"])
                    # Each layer has its own packed vertex and index buffers.
                    indices = (prim["attributes"]["POSITION"], prim["indices"])
                    layers[mesh["name"]] = tuple(buffer(doc["accessors"][i]["bufferView"]) for i in indices)
                if original is None:
                    original = layers
                self.assertEqual(layers, original, (key, view["state"]))
            self.assertEqual(len(textures), 4, key)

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


class Terrain(unittest.TestCase):
    """Compare the actual upper edges of exported GLBs at the shared grid spacing."""

    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_joins_including_corners_and_lighter_states(self):
        def profile(key, side=0):
            return edges(self.rows["lb-" + key])[side]

        level = profile("meadow-ground")
        path = profile("trail-straight")
        brook = profile("brook-straight")
        slope = profile("brook-rapids", 1)
        cliff = profile("brook-falls", 1)
        lake = {t: -0.14 for t in level}
        bank = profile("shell-beach", 1)
        self.assertEqual(bank[-2], 0)
        self.assertAlmostEqual(bank[2], -0.14)
        self.assertGreater(bank[0], bank[2])
        self.assertLess(bank[0], bank[-2])

        def raised(side, height):
            return {t: y + height for t, y in side.items()}

        def check(names, sides, half=2):
            for name in names.split():
                for view in catalog.views(self.rows["lb-" + name]):
                    for i, (actual, expected) in enumerate(zip(edges(view, half), sides)):
                        with self.subTest(name=name, state=view["state"], edge=i):
                            self.assertEqual(actual.keys(), expected.keys())
                            self.assertLess(max(abs(actual[t] - y) for t, y in expected.items()), 1e-5)

        # Order is −Z, +X, +Z, −X. The coordinate along each edge increases with X or Z.
        check("hill-knoll forest-floor alpine-pasture peat-bog clay-pan lava-field mineral-spring",
              [level] * 4)
        for wall, spur, hollow, rise, side in [
            ("moor-rise scree-fan", "hill-spur", "hill-hollow", 1, slope),
            ("bluff-wall bluff-ledge basalt-steps", "bluff-turn", "bluff-recess", 2, cliff),
        ]:
            high = raised(level, rise)
            check(wall, [high, side, level, side])
            check(spur, [side, level, level, side])
            check(hollow, [high, side, side, high])

        check("open-water lake-skerry lake-sandbar beaver-lodge", [lake] * 4)
        check("shell-beach shingle-bank mudflats willow-roots rock-pools", [level, bank, lake, bank])
        check("brook-mouth", [brook, bank, lake, bank])
        check("landing-beach", [path, bank, lake, bank])
        check("shore-cove", [level, bank, bank, level])
        check("shore-point", [bank, lake, lake, bank])

        # The larger pieces still use 10 cm steps and centred 4 m openings.
        def extend(side):
            return {i / 10: side.get(i / 10, 0) for i in range(-40, 41)}

        flat, road, stream = map(extend, [level, path, brook])
        ridge = edges(self.rows["lb-wind-ridge"], 4)[1]
        self.assertEqual(ridge.keys(), flat.keys())
        self.assertAlmostEqual(ridge[0], 1.97)
        check("rolling-downs terraced-hill dune-field", [flat] * 4, 4)
        check("wind-ridge", [flat, ridge, flat, ridge], 4)
        check("shepherd-pass", [road, ridge, road, ridge], 4)
        check("ridge-end", [flat, flat, flat, ridge], 4)
        check("sandstone-defile", [road, flat, road, flat], 4)
        check("plunge-basin oxbow-bend", [stream, flat, stream, flat], 4)
        for name, upper, lower in [
            ("high-falls", cliff, cliff), ("stair-cascade", cliff, slope), ("boulder-run", slope, slope),
        ]:
            side = {round(t - 2, 1): y + lower[-2] for t, y in upper.items()}
            side.update({round(t + 2, 1): y for t, y in lower.items()})
            check(name, [raised(stream, side[-4]), side, stream, side], 4)

    def test_larch_falls_keeps_its_trees_in_place(self):
        row = self.rows["lb-larch-falls"]
        self.assertEqual([s["id"] for s in row["states"]], ["spring", "summer", "autumn", "winter"])
        for view in catalog.views(row):
            self.assertEqual(view["animated"], view["state"] != "winter")
            for tree in ("golden-larch", "fir-sapling", "mountain-rowan", "crabapple"):
                original, = (p for p in row["parts"] if p["id"] == "lb-" + tree)
                selected, = (p for p in view["parts"] if p["id"] == original["id"])
                self.assertEqual(selected, dict(original, state=selected["state"]))

    def test_open_water_moves_and_ice_stays_still(self):
        for name in ("high-falls", "stair-cascade", "boulder-run", "plunge-basin", "oxbow-bend",
                     "open-water", "beaver-lodge", "brook-mouth", "peat-bog"):
            model = self.rows["lb-" + name]
            self.assertTrue(catalog.select(model, "flow")["animated"], name)
            self.assertFalse(catalog.select(model, "ice")["animated"], name)

    def test_lake_ripples_stay_inside_each_tile(self):
        # The reflections reach close to a joint, even on a rotated shore.
        # Linear tracks have their extrema at the keyframes.
        def check_track(doc, data, node, track):
            self.assertEqual(track.get("interpolation", "LINEAR"), "LINEAR")
            for primitive in doc["meshes"][node["mesh"]]["primitives"]:
                box = doc["accessors"][primitive["attributes"]["POSITION"]]
                for offset in vectors(doc, data, track["output"]):
                    for axis in (0, 2):
                        self.assertGreaterEqual(box["min"][axis] + offset[axis], -2)
                        self.assertLessEqual(box["max"][axis] + offset[axis], 2)

        for key, row in self.rows.items():
            if row["kind"] != "model" or row["category"] != "Terrain":
                continue
            if row.get("section") != "Shorelines" and key not in ("lb-open-water", "lb-beaver-lodge"):
                continue
            for view in catalog.views(row):
                if view["state"] == "ice":
                    continue
                doc, data = geometry(view)
                for clip in doc["animations"]:
                    for channel in clip["channels"]:
                        track = clip["samplers"][channel["sampler"]]
                        target = channel["target"]
                        with self.subTest(model=key, state=view["state"], node=target["node"]):
                            self.assertEqual(target["path"], "translation")
                            check_track(doc, data, doc["nodes"][target["node"]], track)

    def test_detail_changes_keep_the_same_playback_mode(self):
        for name in ("high-falls", "stair-cascade", "boulder-run", "plunge-basin", "oxbow-bend",
                     "open-water", "long-pass", "shepherd-pass", "dune-field"):
            row = self.rows["lb-" + name]
            self.assertIn("distant", row["states"][0]["lods"])
            distant = catalog.select(row, "distant")
            self.assertLess(distant["triangles"], row["triangles"], name)
            self.assertEqual(distant["animated"], row["animated"], name)

"""Exercise the shipped rigs, costumes and kitchen placements without builder dependencies."""

import json
import math
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))

import catalog
import downloads
import undercooked
from assembly import remap_skin
from bounds import IDENTITY, multiply, transform
from glb import check_glb


def frames(doc):
    stack = [(i, IDENTITY) for i in doc["scenes"][doc.get("scene", 0)]["nodes"]]
    result = {}
    while stack:
        idx, parent = stack.pop()
        node = doc["nodes"][idx]
        matrix = multiply(parent, transform(node))
        result[node["name"]] = matrix
        stack.extend((i, matrix) for i in node.get("children", []))
    return result


class UndercookedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def read(self, key, state=None):
        view = catalog.lookup(self.rows, key, state)
        with catalog.glb_path(view).open("rb") as file:
            return check_glb(file)

    def test_dressed_assemblies_use_the_actual_socket_positions(self):
        sockets = {"neck", "outfit", "hat", "hair", "face-wear", "back"}
        rest = frames(self.read("inn-player"))
        for look in ["oak", "walnut", "maple"]:
            pose = frames(self.read("inn-player", look))
            for key in sockets:
                self.assertEqual(pose[key], rest[key])

        outfits = [r for k, r in self.rows.items() if k.startswith("inn-outfit-")]
        self.assertGreaterEqual(len(outfits), 25)
        worn = set()
        for row in outfits:
            with self.subTest(outfit=row["id"]):
                self.assertEqual(row["kind"], "assembly")
                body, *parts = row["parts"]
                self.assertEqual(body["id"], "inn-player")
                for p in parts:
                    worn.add(p["id"])
                    socket = self.rows[p["id"]]["socket"]
                    self.assertIn(socket, sockets)
                    for value, target in zip(transform(p), rest[socket]):
                        self.assertAlmostEqual(value, target, places=6)
        self.assertEqual(worn, {k for k in self.rows if k.startswith("inn-wear-")})

    def test_player_pose_locations_agree_with_the_centimetre_rig(self):
        rig = json.loads((catalog.KIT / "originals/inn-player/rig/player.json").read_bytes())
        self.assertEqual(set(rig["poses"]), {"Stand", "Carry", "Run", "Mop", "Worktop", "Chop"})
        for key, pose in rig["poses"].items():
            nodes = frames(self.read("inn-player", key.lower()))
            self.assertEqual(len(nodes), len(rig["bones"]))
            for n, matrix in nodes.items():
                bone = "root" if n == "inn-player" else n.lower().replace(" ", "_").replace("-", "_")
                x, y, z = matrix[12:15]
                for expected, value in zip((100 * z, -100 * x, 100 * y), pose["bones"][bone]["position"]):
                    self.assertAlmostEqual(expected, value, delta=0.00051)
        stand = frames(self.read("inn-player", "stand"))
        self.assertAlmostEqual(stand["Head"][6], -math.sin(math.radians(22)), places=5)
        self.assertAlmostEqual(stand["Head"][14], 0.05505, places=4)

    def test_four_place_settings_leave_room_between_rims(self):
        parts = self.rows["inn-table-for-four"]["parts"]
        plates = [p for p in parts if p["id"] in ("inn-trencher", "cook-plate")]
        chairs = [p for p in parts if p["id"] == "inn-chair"]
        self.assertEqual(len(plates), 4)
        self.assertEqual(len(chairs), 4)
        for i, plate in enumerate(plates):
            x, y, z = plate["translation"]
            self.assertEqual(y, 0.75)
            self.assertEqual(plate["scale"], [0.742] * 3)
            self.assertIn((abs(x), abs(z)), [(0.29, 0), (0, 0.29)])
            self.assertTrue(
                any(math.dist(c["translation"], (x * 0.8 / 0.29, 0, z * 0.8 / 0.29)) < 1e-6 for c in chairs)
            )
            for other in plates[:i]:
                self.assertGreater(math.dist(plate["translation"], other["translation"]), 0.54 * 0.742)

    def test_last_orders_faces_all_five_guests_toward_their_plates(self):
        parts = catalog.lookup(self.rows, "inn-tavern", "last-orders")["parts"]
        seats = [transform(p) for p in parts if p["id"] == "inn-chair"]
        plates = [p["translation"] for p in parts if p["id"] == "cook-plate"]
        guests = [p for p in parts if "guest" in self.rows[p["id"]]["tags"]]
        self.assertEqual(len(guests), 5)
        self.assertEqual(len({p["id"] for p in guests}), 5)
        for guest in guests:
            with self.subTest(guest=guest["id"]):
                self.assertEqual(guest["state"], "seated")
                pivot = transform(guest)
                self.assertIn(pivot, seats)
                seats.remove(pivot)
                # A guest faces +Z, 0.8 m from the table centre. The plate is 0.29 m on the same side.
                target = multiply(pivot, transform({"translation": [0, 0.75, 0.8 - 0.29]}))[12:15]
                self.assertLess(min(math.dist(target, p) for p in plates), 1e-6)

    def test_guest_states_include_both_chair_approaches(self):
        seated = {"Wait", "Fidget", "Drop", "Grumble", "Served", "Eat", "Patience"}
        for guest in ("inn-chest-mimic", "inn-jelly-cube", "inn-ghost", "inn-skeleton", "inn-gorgon"):
            for state, wanted in (
                ("seated", seated),
                ("seated-impatient", seated),
                (
                    "standing",
                    {"Walk", "Idle", "Hop up left", "Hop up right", "Hop down left", "Hop down right"},
                ),
            ):
                with self.subTest(guest=guest, state=state):
                    doc = self.read(guest, state)
                    self.assertLessEqual(wanted, {a["name"] for a in doc["animations"]})
                    # The skeleton needs no skin, since each of its bones moves whole.
                    self.assertEqual(bool(doc.get("skins")), guest != "inn-skeleton")

    def test_repeated_skinned_guests_have_independent_skeletons(self):
        row = {
            "kind": "scene",
            "id": "test",
            "name": "Two cubes",
            "parts": [
                {"id": "inn-chair"},
                {"id": "inn-jelly-cube", "translation": [-1, 0, 0]},
                {"id": "inn-jelly-cube", "translation": [1, 0, 0]},
            ],
        }
        with tempfile.TemporaryFile() as file:
            file.write(downloads.payload(self.rows, row))
            file.seek(0)
            combined = check_glb(file)
        source = self.read("inn-jelly-cube")
        ns = len(source["skins"])
        self.assertEqual(len(combined["skins"]), ns * 2)
        roots = set(combined["scenes"][0]["nodes"])
        owners = {}
        for i in roots:
            node = combined["nodes"][i]
            if "skin" in node:
                self.assertNotIn(node["skin"], owners)
                owners[node["skin"]] = node["mesh"]
        self.assertEqual(len(owners), 2 * ns)
        for i, original in enumerate(source["skins"]):
            a, b = (combined["skins"][k] for k in (i, i + ns))
            self.assertEqual(owners[i], owners[i + ns])
            self.assertTrue(set(a["joints"]).isdisjoint(b["joints"]))
            self.assertEqual(a["inverseBindMatrices"], b["inverseBindMatrices"])
            acc = combined["accessors"][a["inverseBindMatrices"]]
            self.assertEqual((acc["type"], acc["count"]), ("MAT4", len(original["joints"])))
            for skin in (a, b):
                self.assertEqual(
                    [combined["nodes"][j]["name"] for j in skin["joints"]],
                    [source["nodes"][j]["name"] for j in original["joints"]],
                )
        for dest, src in zip(combined["animations"], source["animations"]):
            self.assertEqual(len(dest["channels"]), 2 * len(src["channels"]))
            targets = {ch["target"]["node"] for ch in dest["channels"]}
            self.assertIn(combined["skins"][0]["joints"][0], targets)
            self.assertIn(combined["skins"][ns]["joints"][0], targets)

    def test_malformed_skin_cannot_bind_to_another_placement(self):
        for skin in ({"joints": []}, {"joints": [True]}, {"joints": [2]}, {"joints": [1], "skeleton": -1}):
            with self.assertRaises(ValueError):
                remap_skin(skin, {1: 5})
        self.assertEqual(
            remap_skin({"joints": [1], "skeleton": 0}, {1: 7, 0: 4}), {"joints": [7], "skeleton": 4}
        )

    def test_bundle_opens_offline_with_all_recipe_dependencies(self):
        with tempfile.TemporaryFile() as f:
            undercooked.bundle(self.rows, f)
            with zipfile.ZipFile(f) as archive:
                names = set(archive.namelist())
                self.assertEqual(len(names), len(archive.namelist()))
                for sheet in ("wardrobe.webp", "guests.webp"):
                    self.assertIn(f"({sheet})".encode(), archive.read("README.md"))
                    self.assertEqual(archive.read(sheet)[8:12], b"WEBP")
                index = json.loads(archive.read("manifest.json"))
                expected = {k for k in self.rows if k.startswith("inn-")}
                for key in sorted(expected):
                    for v in catalog.views(self.rows[key]):
                        expected.update(p["id"] for p in v.get("parts", []))
                self.assertEqual(set(index), expected)
                guests = {key for key in expected if "guest" in self.rows[key]["tags"] and key.startswith("inn-")}
                self.assertEqual(guests, {"inn-chest-mimic", "inn-jelly-cube", "inn-ghost", "inn-skeleton", "inn-gorgon"})
                for guest in guests:
                    self.assertEqual(index[guest]["defaultState"], "seated")
                    states = index[guest]["states"]
                    self.assertEqual(set(states), {"standing", "seated", "seated-impatient"})
                    for state in ("seated", "seated-impatient"):
                        self.assertGreater(states[state]["clipSeconds"]["Drop"], 0)
                        self.assertTrue({"food", "bubble"} <= states[state]["sockets"].keys())
                hat = index["inn-player"]["states"]["carry"]["sockets"]["hat"]
                self.assertEqual(hat["parent"], "Head")
                self.assertEqual(hat["rest"], list(frames(self.read("inn-player", "carry"))["hat"]))
                clips = index["inn-wear-tentacles"]["states"]["default"]["clipSeconds"]
                self.assertAlmostEqual(clips["Stride"], 0.8, places=5)
                self.assertAlmostEqual(clips["Curl"], 3.2, places=5)
                for key, data in index.items():
                    self.assertEqual(data["license"], "CC0-1.0")
                    self.assertIn(data["metadata"], names)
                    for view in catalog.views(self.rows[key]):
                        state = data["states"][view.get("state", "default")]
                        self.assertIn(state["preview"], names)
                        self.assertIn(state["glb"], names)
                self.assertEqual({n[4:] for n in names if n.startswith("rig/")}, set(undercooked.RIG))
                for state in ("supper", "empty", "last-orders"):
                    glb = archive.read(index["inn-tavern"]["states"][state]["glb"])
                    self.assertEqual(
                        glb, downloads.payload(self.rows, catalog.lookup(self.rows, "inn-tavern", state))
                    )

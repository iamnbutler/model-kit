"""Run with python3 -m unittest discover -s tests."""

import base64
import io
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
import catalog
import downloads
import search
from server import card


class Selections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_materials_are_surfaces_and_fabrics_keep_one_identity(self):
        surfaces = search.find(self.rows, category="Materials", scope="all", limit=0)
        ids = {r["id"] for r in surfaces}
        self.assertTrue({"lb-fan-mosaic", "lb-sage-skim", "lb-trowel-lime", "tw-herringbone-tweed"} <= ids)
        self.assertFalse(ids.intersection({"lb-cobalt-pot", "tw-rust-yarn-ball", "lb-cut-clay", "firewood-stack"}))
        self.assertIn("lb-cobalt-pot", [r["id"] for r in search.find(self.rows, "pigment", category="Containers")])
        self.assertEqual(ids, {r["id"] for r in search.find(self.rows, "textures", category="Materials", limit=0)})
        for key in ("lb-blue-sprig", "lb-terrace-face", "lb-sage-skim"):
            self.assertIn(key, ids)
            self.assertEqual(catalog.categories(self.rows[key]), ("Materials", "Architecture"))
            self.assertEqual(self.rows[key]["section"], "Wall finishes")

        def patterns(category=None):
            return search.find(self.rows, section="Fabric patterns", category=category, limit=0)

        fabrics = patterns()
        self.assertIn("tw-eyelet-scallop-edging", {r["id"] for r in fabrics})
        self.assertEqual(len(fabrics), len({r["id"] for r in fabrics}))
        self.assertEqual(patterns("Textiles"), fabrics)
        self.assertEqual(patterns("materials"), fabrics)
        for fabric in fabrics:
            for view in catalog.views(fabric):
                self.assertEqual(catalog.categories(view), ("Materials", "Textiles"))
                self.assertEqual(view["section"], "Fabric patterns")
        counts = subprocess.check_output([sys.executable, ROOT / "bin/models", "categories",
                                          "--section", "Fabric patterns", "--json"])
        self.assertEqual(json.loads(counts), {"Materials": len(fabrics), "Textiles": len(fabrics)})

    def test_additional_categories_are_distinct_and_shared_by_states(self):
        item = dict(id="cloth", name="Cloth", category="Materials", section="Fabric patterns", tags=["lace"])
        for extra in ("Textiles", [" "], [1], ["materials"], ["Textiles", "textiles"]):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                catalog.metadata(json.dumps(dict(item, alsoIn=extra)).encode(), "model")
        item.update(defaultState="green", states=[dict(id="green", alsoIn=["Textiles"])])
        with self.assertRaises(ValueError):
            catalog.metadata(json.dumps(item).encode(), "model")

    def test_used_in_recipes_follows_the_selected_parts(self):
        jug = card(catalog.lookup(self.rows, "lb-flax-jug", "room"))
        self.assertCountEqual(jug["usedIn"], ["lb-blue-flax-table/room", "lb-glaze-stand/room"])
        for route in jug["usedIn"]:
            recipe = catalog.lookup(self.rows, *route.split("/"))
            self.assertTrue(any(p["id"] == jug["id"] and p.get("state") == "room" for p in recipe["parts"]))
        bowls = catalog.lookup(self.rows, "lb-flax-bowl", "room")
        self.assertEqual(bowls["usedIn"].count("lb-blue-flax-table/room"), 1)

    def test_recipe_round_trip(self):
        for row in self.rows.values():
            if row["kind"] != "model" and row.get("states"):
                for choice in catalog.views(row):
                    default = catalog.select(choice, row["defaultState"])
                    self.assertEqual(default["parts"], row["parts"], row["id"])
                    data = json.loads(downloads.metadata(choice))
                    self.assertEqual(data["parts"], choice["parts"])
                    self.assertNotIn("states", data)
                    self.assertNotIn("defaultState", data)

    def test_cli_recipe_paths_contain_the_requested_placements(self):
        search_paths = ["--scope", "assemblies", "--paths", "-n", "1"]
        for key, state, command in [
            ("lb-blue-flax-table", "room", ["get", "--state", "room"]),
            ("lb-blue-flax-table", "room", ["search", *search_paths, "--state", "room"]),
            ("lb-by-post", "unseal", ["search", *search_paths, "--animated"]),
        ]:
            path = subprocess.check_output([sys.executable, ROOT / "bin/models", *command, key], text=True).strip()
            recipe = json.loads(Path(path).read_bytes())
            self.assertEqual(recipe["parts"], catalog.lookup(self.rows, key, state)["parts"])
            self.assertNotIn("states", recipe)

    def test_recipe_pack_includes_each_selected_component_once(self):
        for state in (None, "room"):
            table = catalog.lookup(self.rows, "lb-blue-flax-table", state)
            with zipfile.ZipFile(io.BytesIO(downloads.pack(self.rows, table))) as archive:
                recipe = json.loads(archive.read("recipe.json"))
                self.assertNotIn("states", recipe)
                self.assertEqual(recipe["parts"], table["parts"])
                glbs = [p for p in archive.namelist() if p.startswith("parts/") and p.endswith(".glb")]
                self.assertEqual(len(glbs), 4)
                jug = catalog.lookup(self.rows, "lb-flax-jug", state)
                path = "parts/lb-flax-jug/" + ("states/room/" if state else "") + "model.glb"
                self.assertEqual(archive.read(path), catalog.glb_path(jug).read_bytes())

    def test_animated_selects_one_file_that_meets_every_limit(self):
        def letters(**options):
            return [r["state"] for r in search.find(self.rows, "lb-by-post", scope="assemblies", **options)
                    if r["id"] == "lb-by-post"]

        self.assertEqual(letters(), ["sealed"])
        self.assertEqual(letters(animated=True), ["unseal"])
        self.assertEqual(letters(animated=True, state="sealed"), [])
        self.assertEqual(letters(animated=True, max_bytes=self.rows["lb-by-post"]["sizeBytes"]), [])
        expected = {k for k, row in self.rows.items() if any(v["animated"] for v in catalog.views(row))}
        found = search.find(self.rows, scope="all", animated=True, limit=0)
        self.assertEqual({r["id"] for r in found if r["animated"]}, expected)

    def test_download_tracks_pose_and_lod(self):
        box = card(catalog.lookup(self.rows, "tw-sewing-box", "open-empty"))
        self.assertTrue(box["url"].endswith("states/open-empty.glb"))
        self.assertTrue(box["thumbnail"].endswith("states/open-empty.webp"))
        self.assertTrue(box["packUrl"].endswith("?state=open-empty"))
        roof = self.rows["lb-oak-verge"]
        self.assertEqual({s["id"]: s["lods"] for s in roof["states"] if "lods" in s},
                         {"slate": ["distant"], "clay": ["clay-far"]})
        with self.assertRaises(ValueError):
            catalog.select(roof, "absent")


def triangle():
    """A small new mesh with no license field."""
    doc = {
        "asset": {"version": "2.0"}, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "buffers": [{"byteLength": 36}], "bufferViews": [{"buffer": 0, "byteLength": 36}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                       "min": [0, 0, 0], "max": [1, 1, 0]}],
    }
    data = json.dumps(doc).encode()
    data += b" " * (-len(data) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, 64 + len(data), len(data), b"JSON") + data
            + struct.pack("<I4s9f", 36, b"BIN\0", 0, 0, 0, 1, 0, 0, 0, 1, 0))


class Authoring(unittest.TestCase):
    def test_new_object_and_recipe_in_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "bin", root / "bin")
            for scope in catalog.DIRECTORIES:
                (root / "kit" / scope).mkdir(parents=True)

            def cli(*args, check=True):
                return subprocess.run([sys.executable, "bin/models", *args], cwd=root, check=check,
                                      capture_output=True, text=True)

            (root / "part.glb").write_bytes(triangle())
            image = base64.b64decode("UklGRjQAAABXRUJQVlA4TCgAAAAvCcABAA9wvf+H/N/yf/7jAYoaSYpqL55IQArSkI6OiP4HadmO6/kA")
            (root / "preview.webp").write_bytes(image)
            meta = dict(id="sky-chip", name="Sky chip", category="Backdrops", section="Skies", tags=["sky"], source="Custom drawing", credit="Blue Studio")
            (root / "part.json").write_text(json.dumps(meta))
            cli("add", "part.glb", "part.json", "--preview", "preview.webp")
            self.assertNotEqual(cli("add", "part.glb", "part.json", check=False).returncode, 0)
            self.assertEqual(json.loads(cli("show", "sky-chip").stdout)["source"], meta["source"])
            self.assertEqual(Path(cli("get", "sky-chip", "--preview").stdout.strip()).read_bytes(), image)
            recipe = dict(id="pair", name="Pair", kind="assembly", category="Backdrops", section="Skies", tags=["sky"], parts=[{"id": "sky-chip"}, {"id": "sky-chip", "translation": [1, 0, 0]}])
            (root / "recipe.json").write_text(json.dumps(recipe))
            cli("recipe", "recipe.json")
            cli("validate")
            cli("pack", "pair")
            with zipfile.ZipFile(root / "pair.zip") as archive:
                self.assertIn(b"Blue Studio", archive.read("CREDITS.txt"))
                self.assertNotIn("LICENSE-CC0.txt", archive.namelist())
                self.assertNotIn(b"CC0", archive.read("model.glb"))
                self.assertEqual(archive.read("parts/sky-chip/model.glb"), triangle())

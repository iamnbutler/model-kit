"""Catalog rules shared by the CLI, static export, API and gallery."""

import json
import subprocess
import sys
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
import catalog
import downloads
import search
import server


class Organization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load()

    def test_home_collections_and_artwork(self):
        class Collections(HTMLParser):
            inside = False

            def handle_starttag(self, tag, attrs):
                data = dict(attrs)
                if data.get("id") == "home-link":
                    self.home = data["href"]
                if data.get("id") == "collections":
                    self.inside = True
                if self.inside and tag == "a":
                    destinations.append(data["href"])
                if self.inside and tag == "img":
                    artwork.append(data["src"])

            def handle_endtag(self, tag):
                if tag == "nav":
                    self.inside = False

        destinations, artwork = [], []
        parser = Collections()
        parser.feed((ROOT / "app/index.html").read_text())
        self.assertEqual(parser.home, "./")
        for target in ("?scope=models", "?scope=assemblies", "?scope=scenes",
                       "?category=Materials", "?category=Backdrops"):
            self.assertIn(target, destinations)
        for url in destinations:
            self.assertTrue(search.find(self.rows, **dict(parse_qsl(urlsplit(url).query))), url)
        self.assertGreaterEqual(len(artwork), len(destinations))
        previews = {server.links(row)["thumbnail"] for row in self.rows.values()}
        for src in artwork:
            if src.startswith("./kit/"):
                self.assertIn(src[1:], previews)
            else:
                self.assertTrue((ROOT / "app" / src).is_file(), src)

    def test_family_search_expands_the_group_without_a_subject_tag(self):
        rows = search.find(self.rows, "family:double-six", limit=0)
        self.assertEqual(len(rows), 28)
        self.assertTrue(all(row["family"] == "double-six" and "double-six" not in row["tags"] for row in rows))

    def test_shelves_partition_the_catalog(self):
        found = Counter()
        for kind, scope in catalog.SHELVES.items():
            matches = search.find(self.rows, scope=scope, limit=0)
            self.assertTrue(matches)
            for row in matches:
                self.assertEqual(row["kind"], kind)
                self.assertEqual("parts" in row, kind != "model")
                self.assertTrue(row["section"])
                found[row["id"]] += 1
        self.assertEqual(found, Counter(self.rows.keys()))
        with self.assertRaises(ValueError):
            search.find(self.rows, scope="recipes")

    def test_subjects_materials_and_styles(self):
        boat = self.rows["lb-canal-houseboat"]
        self.assertEqual((boat["category"], boat["section"]), ("Transport", "Boats"))
        self.assertCountEqual(boat["tags"], ["boat", "narrowboat"])
        self.assertTrue({"wood", "brass"} <= set(boat["materials"]))
        self.assertIn("low-poly", boat["styles"])
        self.assertEqual(search.find(self.rows, tags=["brass"]), [])
        query = ["search", "timber", "--section", "Boats", "--tag", "narrowboat",
                 "--material", "wood", "--material", "brass", "--style", "low-poly", "--json"]
        result = subprocess.check_output([sys.executable, ROOT / "bin/models", *query])
        self.assertIn(boat["id"], {item["id"] for item in json.loads(result)})
        self.assertIn("tw-sage-chair", {r["id"] for r in search.find(self.rows, "wooden chairs")})
        for field in ("tags", "materials", "styles"):
            self.assertEqual(server.card(boat)[field], catalog.select(boat, "distant")[field])

    def test_components_are_searchable_without_inflating_tags(self):
        scene = self.rows["lb-wisteria-landing"]
        self.assertEqual(scene["kind"], "scene")
        self.assertNotIn("narrowboat", scene["tags"])
        self.assertIn(scene, search.find(self.rows, "narrowboat", scope="scenes"))
        self.assertIn(scene["id"], self.rows["lb-canal-houseboat"]["usedIn"])
        self.assertEqual(self.rows["tea-service"]["kind"], "assembly")
        self.assertEqual(self.rows["double-six"]["kind"], "assembly")
        self.assertEqual(self.rows["willow-cove"]["kind"], "scene")

    def test_variations_keep_their_own_parts_source_and_detail_levels(self):
        daybed = self.rows["lb-reading-chaise"]
        linen = catalog.select(daybed, "linen")
        self.assertEqual(len(linen["parts"]), 3)
        self.assertNotEqual(linen["source"], daybed["source"])
        saved = json.loads(downloads.metadata(linen))
        for field in ("parts", "source", "preview", "description"):
            self.assertEqual(saved[field], linen[field])
            self.assertEqual(catalog.select(linen, "near")[field], daybed[field])
        self.assertNotIn("states", saved)
        shelf = self.rows["lb-pottery-display"]
        self.assertIn("distant", shelf["states"][0]["lods"])
        self.assertLess(catalog.select(shelf, "distant")["triangles"], catalog.select(shelf, "room")["triangles"])

    def test_search_includes_components_of_alternate_views(self):
        scope = self.rows["vale-small-scope"]
        self.assertIn(scope, search.find(self.rows, "lens cap", scope="assemblies"))
        self.assertNotIn(scope, search.find(self.rows, "lens cap", scope="assemblies", state="default"))
        self.assertIn("vale-small-scope/capped", self.rows["vale-lens-cap"]["usedIn"])

    def test_unclassified_or_ambiguous_metadata_is_rejected(self):
        item = dict(id="houseboat", name="Houseboat", category="Transport", section="Boats", tags=["boat"])
        for fields in (dict(tags=[]), dict(tags=["a", "b", "c", "d"]), dict(tags=["boat", "boat"]),
                       dict(tags=["brass"]), dict(tags=["low-poly"]), dict(tags=["in space"]),
                       dict(styles=["boat"]), dict(materials="wood"), dict(category="Objects"),
                       dict(defaultState="open", states=[dict(id="open", materials=["wood"])])):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                catalog.metadata(catalog.encode(dict(item, **fields)), "model")
        for kind in ("model", "recipe", None):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                catalog.metadata(catalog.encode(dict(item, parts=[{"id": "a"}], kind=kind)), "recipe")

    def test_category_and_facet_counts_are_distinct(self):
        surfaces = search.find(self.rows, category="Materials", limit=0)
        wood = search.find(self.rows, materials=["wood"], limit=0)
        self.assertIn(self.rows["lb-oak-course"], surfaces)
        self.assertIn(self.rows["lb-oak-course"], wood)
        self.assertNotIn(self.rows["tw-sage-chair"], surfaces)
        self.assertIn(self.rows["tw-sage-chair"], wood)
        self.assertIn(self.rows["lb-alpine-sky"], search.find(self.rows, "backgrounds"))

"""Exercise the static command against a small checkout of real saved assets."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def files(root):
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


class GalleryExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.site = cls.root / "site"
        for folder in ("bin", "app", "kit/originals/lb-lined-envelope", "kit/originals/lb-three-panel-letter",
                       "kit/originals/lb-canal-houseboat", "kit/sourced/wk-produce-stall", "kit/recipes/lb-by-post"):
            shutil.copytree(ROOT / folder, cls.root / folder, ignore=shutil.ignore_patterns(".*", "__pycache__"))
        for name in ("kit/README.md", "kit/LICENSE-CC0.txt"):
            shutil.copyfile(ROOT / name, cls.root / name)
        cls.kit = files(cls.root / "kit")
        cls.app = files(cls.root / "app")
        for name in (".env", "app/private.js", "kit/draft.txt", "kit/originals/lb-lined-envelope/states/draft.glb"):
            (cls.root / name).write_text("private")
        cls.command = [sys.executable, "bin/export_gallery.py"]
        subprocess.run([*cls.command, cls.site], cwd=cls.root, check=True, capture_output=True)
        cls.cards = {row["id"]: row for row in json.loads((cls.site / "catalog.json").read_bytes())}

    def test_only_viewer_and_catalog_files_are_published(self):
        for name, data in self.app.items():
            self.assertEqual((self.site / name).read_bytes(), data)
        self.assertFalse((self.site / "private.js").exists())
        self.assertFalse((self.site / ".env").exists())
        self.assertEqual(files(self.site / "kit"), self.kit)
        with zipfile.ZipFile(self.site / "downloads/model-kit.zip") as archive:
            self.assertEqual({name: archive.read(name) for name in archive.namelist()},
                             {"kit/" + name: data for name, data in self.kit.items()})
        featured = json.loads((self.site / "featured.json").read_bytes())
        self.assertEqual(featured["total"], 4)
        self.assertIn(self.cards["lb-canal-houseboat"], featured["rows"])

    def test_each_state_and_default_link_serves_the_selected_files(self):
        packs = set()
        for key, row in self.cards.items():
            source = self.root / "kit" / row["scope"] / key
            recipe = row["kind"] == "recipe"
            for choice in row.get("states", [row]):
                state = choice["id"] if "states" in row else None
                with self.subTest(key=key, state=state):
                    default = state == row.get("defaultState")
                    for field in ("url", "thumbnail", "metadataUrl", "packUrl"):
                        if default:
                            self.assertEqual(choice[field], row[field])
                        self.assertNotIn("?", choice[field])
                        self.assertNotIn("/api/", choice[field])
                    preview = "preview.webp" if default else f"states/{state}.webp"
                    self.assertEqual((self.site / choice["thumbnail"].lstrip("/")).read_bytes(),
                                     (source / preview).read_bytes())
                    data = (self.site / choice["metadataUrl"].lstrip("/")).read_bytes()
                    metadata = json.loads(data)
                    self.assertNotIn("states", metadata)
                    self.assertNotIn("defaultState", metadata)
                    if state:
                        self.assertIn("Exported state " + state + " ", metadata["notes"])
                    self.assertNotIn(choice["packUrl"], packs)
                    packs.add(choice["packUrl"])
                    with zipfile.ZipFile(self.site / choice["packUrl"].lstrip("/")) as archive:
                        self.assertEqual(archive.read("recipe.json" if recipe else "metadata.json"), data)
                        self.assertIn("CREDITS.txt", archive.namelist())
                        self.assertTrue(archive.read("model.glb").startswith(b"glTF"))
                        if recipe:
                            self.assertEqual(choice["url"], choice["metadataUrl"])
                            self.assertEqual(metadata["parts"], choice["parts"])
                        else:
                            model = "model.glb" if default else f"states/{state}.glb"
                            glb = (self.site / choice["url"].lstrip("/")).read_bytes()
                            self.assertEqual(glb, (source / model).read_bytes())
                            self.assertEqual(archive.read("model.glb"), glb)

    def test_reproducible_in_new_directories_only(self):
        before = files(self.site)
        result = subprocess.run([*self.command, self.site], cwd=self.root, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, files(self.site))
        for name in self.kit:
            os.utime(self.root / "kit" / name, (1000000000, 1000000000))
        other = self.root / "next"
        subprocess.run([*self.command, other], cwd=self.root, env=dict(os.environ, TZ="UTC+11"),
                       check=True, capture_output=True)
        self.assertEqual(before, files(other))

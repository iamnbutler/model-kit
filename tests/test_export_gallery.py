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
from unittest.mock import patch

from deploy import publish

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

    @unittest.skipUnless(shutil.which("git"), "requires Git history")
    def test_last_update_tracks_the_entry_including_its_states(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for folder in ("bin", "app", "kit"):
                shutil.copytree(self.root / folder, root / folder)

            def git(*args, date=1000000000):
                env = dict(os.environ, GIT_AUTHOR_DATE=f"{date} +0000", GIT_COMMITTER_DATE=f"{date} +0000")
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                                "-c", "commit.gpgsign=false", *args], cwd=root, env=env, check=True,
                               capture_output=True)

            git("init")
            houseboat = root / "kit/originals/lb-canal-houseboat/metadata.json"
            envelope = root / "kit/originals/lb-lined-envelope/states/unseal.glb"
            stall = root / "kit/sourced/wk-produce-stall/model.glb"
            recipe = root / "kit/recipes/lb-by-post/states/unseal.webp"
            houseboat.write_bytes(houseboat.read_bytes() + b"\n")
            shutil.copyfile(envelope.with_name("open.glb"), envelope)
            shutil.copyfile(houseboat.with_name("model.glb"), stall)
            shutil.copyfile(recipe.with_name("open.webp"), recipe)
            git("add", "kit/originals")
            git("commit", "-m", "Original models")
            git("add", "kit/sourced", "kit/recipes")
            git("commit", "-m", "Sourced model and recipe", date=1000000100)
            for path in (houseboat, stall):
                shutil.copyfile(self.root / path.relative_to(root), path)
            git("commit", "-am", "Edit metadata and a model in one batch", date=1000000200)
            for path in (envelope, recipe):
                shutil.copyfile(self.root / path.relative_to(root), path)
            git("commit", "-am", "Change one state and a recipe preview", date=1000000300)
            git("add", "app")
            git("commit", "-m", "Update the viewer only", date=1000000400)
            subprocess.run([*self.command, "site"], cwd=root, check=True, capture_output=True)
            cards = json.loads((root / "site/catalog.json").read_bytes())
            self.assertEqual({row["id"]: row["updatedAt"] for row in cards}, {
                "lb-three-panel-letter": 1000000000,
                "lb-canal-houseboat": 1000000200,
                "wk-produce-stall": 1000000200,
                "lb-lined-envelope": 1000000300,
                "lb-by-post": 1000000300,
            })
            for row in cards:
                self.assertEqual(row["addedAt"], 1000000000 if row["scope"] == "originals" else 1000000100)
                self.assertNotIn("updatedAt", self.cards[row["id"]])  # Export without Git metadata
                self.assertNotIn("addedAt", self.cards[row["id"]])
            featured = json.loads((root / "site/featured.json").read_bytes())
            self.assertIn(next(row for row in cards if row["id"] == "lb-canal-houseboat"), featured["rows"])
            self.assertEqual((root / "site/downloads/model-kit.zip").read_bytes(),
                             (self.site / "downloads/model-kit.zip").read_bytes())

    def test_incremental_downloads_follow_changed_components(self):
        self.addCleanup(setattr, sys, "path", sys.path.copy())
        sys.path.insert(0, str(ROOT / "bin"))
        import catalog
        import downloads
        import server

        objects = {}
        old = publish.pack(self.site, {}, objects.__setitem__)
        prior = {"sha": "old", "files": old, "blocks": list(objects)}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for name in ("kit", "app", "bin"):
                shutil.copytree(self.root / name, root / name)
            change = root / "kit/originals/lb-lined-envelope/metadata.json"
            change.write_text(json.dumps(dict(json.loads(change.read_bytes()), name="Name change")))
            with patch.dict(os.environ, GITHUB_ACTIONS="false"), patch.object(publish, "ROOT", root), \
                    patch.object(catalog, "ROOT", root), patch.object(catalog, "KIT", root / "kit"), \
                    patch.object(server, "ROOT", root), \
                    patch.object(publish, "changes_since", return_value={change}), \
                    patch.object(publish, "request", return_value=(self.site / "catalog.json").read_bytes()), \
                    patch.object(catalog, "measure", side_effect=AssertionError("remeasured unchanged GLB")), \
                    patch.object(downloads, "pack", wraps=downloads.pack) as made:
                latest = publish.build(root / "delta", prior, objects.__setitem__)
            self.assertEqual({call.args[1]["id"] for call in made.call_args_list}, {"lb-lined-envelope", "lb-by-post"})
            self.assertEqual(set(latest), set(old))
            self.assertNotEqual(latest["/downloads/model-kit.zip"], old["/downloads/model-kit.zip"])
            subprocess.run([*self.command, root / "full"], cwd=root, check=True, capture_output=True)
            for name, entry in latest.items():
                digest, size, offset, *keys = entry
                actual = b"".join(objects[k] for k in keys)[offset:offset + size]
                self.assertEqual(actual, (root / "full" / name[1:]).read_bytes(), name)

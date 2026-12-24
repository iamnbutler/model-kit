"""Content reuse, small file offsets and large downloads in the gallery publisher."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from deploy import publish


class GalleryPacking(unittest.TestCase):
    @patch.object(publish, "BLOCK", 8)
    def test_only_new_content_uploads_and_deleted_paths_disappear(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a").write_bytes(b"one")
            (root / "b").write_bytes(b"two")
            (root / "c").write_bytes(b"two")
            (root / "d").write_bytes(bytes(range(18)))
            objects = {}
            files = publish.pack(root, {}, objects.__setitem__)
            self.assertEqual(len(objects), 4)
            self.assertEqual(files["/b"], files["/c"])
            self.assertEqual(files["/b"][2], 3)
            for path, (digest, size, offset, *keys) in files.items():
                data = b"".join(objects[key] for key in keys)[offset:offset + size]
                self.assertEqual(data, (root / path[1:]).read_bytes())
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)

            self.assertEqual(publish.pack(root, files, lambda *_: self.fail("uploaded unchanged file")), files)
            resumed = {}
            self.assertEqual(publish.pack(root, {}, resumed.__setitem__, objects), files)
            self.assertEqual(resumed, {})
            (root / "a").unlink()
            (root / "b").write_bytes(b"new")
            (root / "c").rename(root / "e")
            delta = {}
            updated = publish.pack(root, files, delta.__setitem__)
            self.assertEqual(list(delta.values()), [b"new"])
            self.assertEqual(set(updated), {"/b", "/d", "/e"})
            self.assertEqual(files["/c"], updated["/e"])
            self.assertEqual(files["/d"], updated["/d"])


class GalleryActivation(unittest.TestCase):
    @patch("deploy.publish.changes_since", return_value=set())
    def test_non_gallery_push_needs_no_export_or_upload(self, changes):
        files = {"/index.html": ["hash", 5, 0, "block"]}
        prior = {"sha": "old", "files": files, "blocks": ["block"]}
        with tempfile.TemporaryDirectory() as root:
            output = Path(root) / "unused"
            self.assertEqual(publish.build(output, prior, lambda *_: self.fail("uploaded")), files)
            self.assertFalse(output.exists())
            changes.assert_called_once_with("old")

    @patch.dict("os.environ", {"GITHUB_SHA": "a" * 40})
    @patch("deploy.publish.time.sleep")
    @patch("deploy.publish.request", side_effect=OSError)
    @patch("deploy.publish.subprocess.check_output", side_effect=[b"a" * 40, b"b" * 40])
    def test_retry_skips_when_main_advances(self, refs, send, sleep):
        client = publish.Publisher()
        client.refresh = float("inf")
        self.assertIsNone(client.call("POST", data=b"{}"))
        self.assertEqual(refs.call_count, 2)
        self.assertEqual(send.call_count, 1)

    @patch.dict("os.environ", {"GITHUB_SHA": "a" * 40})
    @patch("deploy.publish.time.sleep")
    @patch("deploy.publish.request", return_value=b'{"sha":"old"}')
    @patch("deploy.publish.Publisher.call", side_effect=[b'{"sha":"old","files":{},"blocks":[]}', b'Published'])
    @patch("deploy.publish.subprocess.check_output", return_value="a" * 40)
    def test_success_requires_a_matching_public_version(self, head, send, check, sleep):
        with patch.object(publish, "build", return_value={}), self.assertRaises(RuntimeError):
            publish.main(Path("unused"))

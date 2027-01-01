"""Small skinned triangle with known rest positions, independent of the artists' rigs."""

import io
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
from bounds import IDENTITY, rest_bounds


class SkinBounds(unittest.TestCase):
    def setUp(self):
        blob = bytearray()
        views, accessors = [], []

        def add(layout, component, shape, rows):
            data = b"".join(struct.pack(layout, *row) for row in rows)
            views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(data)))
            blob.extend(data)
            i = len(accessors)
            accessors.append(dict(bufferView=i, componentType=component, type=shape, count=len(rows)))
            return i

        self.attrs = {
            "POSITION": add("<3f", 5126, "VEC3", [(0, 0, 0), (1, 0, 0), (0, 2, 1)]),
            "JOINTS_0": add("<4H", 5123, "VEC4", [(0, 1, 0, 0)] * 3),
            "WEIGHTS_0": add("<4B", 5121, "VEC4", [(255, 0, 0, 0), (0, 255, 0, 0), (85, 170, 0, 0)]),
        }
        accessors[self.attrs["WEIGHTS_0"]]["normalized"] = True
        delta = add("<3f", 5126, "VEC3", [(0, 0, 2)] * 3)
        binds = add("<16f", 5126, "MAT4", [(*IDENTITY[:12], -1, y, 0, 1) for y in (0, -1)])
        self.skin = dict(joints=[1, 2], inverseBindMatrices=binds)
        self.doc = dict(
            accessors=accessors, bufferViews=views, buffers=[{}], skins=[self.skin],
            meshes=[dict(primitives=[dict(attributes=self.attrs, targets=[dict(POSITION=delta)])])],
            scenes=[dict(nodes=[0, 3])],
            nodes=[
                dict(translation=[0.5, 3, -4], scale=[1, 1, 2], children=[1]),
                dict(translation=[1, 0, 0], children=[2]),
                dict(translation=[0, 4, 0]),
                dict(mesh=0, skin=0, weights=[0.5], translation=[100, 100, 100]),
            ],
        )
        # rest_bounds receives the parsed JSON and locates the BIN chunk via the JSON length.
        self.file = io.BytesIO(bytes(28) + blob)

    def test_morph_then_skin_in_joint_space(self):
        self.assertEqual(rest_bounds(self.file, self.doc), {"min": [0.5, 3, -2], "max": [1.5, 7, 0]})

    def test_absent_bind_matrices_are_identity(self):
        del self.skin["inverseBindMatrices"]
        self.assertEqual(rest_bounds(self.file, self.doc), {"min": [1.5, 3, -2], "max": [2.5, 7.666667, 0]})

    def test_extra_influences_cannot_give_partial_bounds(self):
        self.attrs.update(JOINTS_1=self.attrs["JOINTS_0"], WEIGHTS_1=self.attrs["WEIGHTS_0"])
        self.assertIsNone(rest_bounds(self.file, self.doc))

    def test_zero_weight_vertex_reports_a_model_error(self):
        self.file.seek(28 + self.doc["bufferViews"][self.attrs["WEIGHTS_0"]]["byteOffset"])
        self.file.write(bytes(4))
        with self.assertRaisesRegex(ValueError, "skin weights"):
            rest_bounds(self.file, self.doc)

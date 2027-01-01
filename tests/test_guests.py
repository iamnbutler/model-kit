"""Check how the clips of the tavern's guests lead to one another, and where the guests stand and sit."""

import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
import catalog
from test_cooking import document, sockets

GUESTS = ("inn-chest-mimic", "inn-jelly-cube", "inn-ghost", "inn-skeleton", "inn-gorgon")
LOOPS = {"seated": ("Wait", "Fidget", "Grumble"), "standing": ("Walk", "Idle")}
SIZE = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}


def ends(doc, raw, name):
    """The first and the last value of everything a clip moves, by the name of the part and what moves."""
    clip = next(c for c in doc["animations"] if c["name"] == name)
    first, last = {}, {}
    for channel in clip["channels"]:
        sampler = clip["samplers"][channel["sampler"]]
        keys, attr = (doc["accessors"][sampler[k]] for k in ("input", "output"))
        size = SIZE[attr["type"]] * attr["count"] // keys["count"]
        start = doc["bufferViews"][attr["bufferView"]]["byteOffset"]
        values = struct.unpack_from(f"<{size * keys['count']}f", raw, start)
        what = doc["nodes"][channel["target"]["node"]]["name"], channel["target"]["path"]
        first[what], last[what] = values[:size], values[-size:]
    return first, last


def apart(a, b):
    """The largest difference between two poses in what both of them move. A turn equals its negative."""
    far = 0
    for what in a.keys() & b.keys():
        p, q = a[what], b[what]
        if what[1] == "rotation" and sum(x * y for x, y in zip(p, q)) < 0:
            q = [-x for x in q]
        far = max(far, *(abs(x - y) for x, y in zip(p, q)))
    return far


class Guests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = catalog.load()
        cls.views = {(key, state): catalog.lookup(rows, key, state) for key in GUESTS for state in LOOPS}
        cls.files = {k: document(view) for k, view in cls.views.items()}

    def ends(self, key, state, name):
        return ends(*self.files[key, state], name)

    def test_loops_end_where_they_began(self):
        for key, state in self.files:
            for name in LOOPS[state]:
                with self.subTest(guest=key, clip=name):
                    self.assertLess(apart(*self.ends(key, state, name)), 2e-3)

    def test_drop_joins_the_restless_loop_to_the_fed_up_one(self):
        for key in GUESTS:
            with self.subTest(guest=key):
                first, last = self.ends(key, "seated", "Drop")
                self.assertLess(apart(first, self.ends(key, "seated", "Fidget")[0]), 2e-3)
                self.assertLess(apart(last, self.ends(key, "seated", "Grumble")[0]), 2e-3)

    def test_hops_join_the_walk_to_the_chair_on_either_side(self):
        """A short blend hides a small step, but not a large one."""
        for key in GUESTS:
            walk, wait = self.ends(key, "standing", "Walk")[0], self.ends(key, "seated", "Wait")[0]
            for side, x in (("left", 0.70), ("right", -0.70)):
                up, down = (self.ends(key, "standing", f"Hop {way} {side}") for way in ("up", "down"))
                for floor, chair in (up, down[::-1]):
                    with self.subTest(guest=key, side=side):
                        self.assertLess(apart(chair, wait), 0.05)
                        place = floor["Body", "translation"]
                        self.assertAlmostEqual(place[0], x, delta=0.001)
                        self.assertAlmostEqual(place[2], -0.20, delta=0.001)
                        where = ("Body", "translation"), ("Body", "rotation")
                        self.assertLess(
                            apart(
                                *({k: v for k, v in pose.items() if k not in where} for pose in (floor, walk))
                            ),
                            0.05,
                        )

    def test_they_stand_on_the_floor_and_fit_their_chair(self):
        for (key, state), view in self.views.items():
            low, high = view["boundsMeters"]["min"], view["boundsMeters"]["max"]
            with self.subTest(guest=key, state=state):
                self.assertLessEqual(view["triangles"], 6500)
                self.assertLess(view["sizeBytes"], 1_000_000)
                self.assertLessEqual(max(-low[0], high[0]), 0.45)
                if state == "standing":
                    self.assertAlmostEqual(low[1], 0.045, delta=0.055)
                else:
                    self.assertLess(high[1], 1.35)
                    self.assertGreater(sockets(view)["bubble"][1], high[1])


if __name__ == "__main__":
    unittest.main()

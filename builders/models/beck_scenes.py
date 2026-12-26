"""Editable streets and waterside scenes for Beckford.

Run python builders/models/beck_scenes.py -o _work/scenes [beck-bridge-end ...].
Only the placement plans are written. The gallery resolves the original GLBs.
"""

import argparse
import json
import math
from functools import cache
from pathlib import Path


class Scene:
    def __init__(self):
        self.parts = []

    def add(self, key, x, y, z, yaw=0, state=None):
        """Positive yaw turns +Z towards +X, in degrees."""
        item = {"id": key, "translation": [round(v, 6) for v in (x, y, z)]}
        if state:
            item["state"] = state
        if yaw:
            angle = math.radians(yaw) / 2
            item["rotation"] = [0, round(math.sin(angle), 10), 0, round(math.cos(angle), 10)]
        self.parts.append(item)

    def include(self, parts, x=0, y=0, z=0):
        """Keep each component editable when joining blocks at a common datum."""
        for part in parts:
            pos = [round(v + d, 6) for v, d in zip(part["translation"], (x, y, z))]
            self.parts.append({**part, "translation": pos})

    def ducks(self, x, z, yaw):
        self.add("lb-mallard-hen", x, 0, z, yaw, "still")
        a = math.radians(yaw)
        for dx, dz, turn in ((-0.493, 0.14, 12), (-0.674, -0.107, -15), (-0.921, 0.068, 9)):
            self.add(
                "lb-mallard-chick",
                x + dx * math.cos(a) + dz * math.sin(a),
                0,
                z - dx * math.sin(a) + dz * math.cos(a),
                yaw + turn,
            )

    def street(self, shape, x, y, z=0, shops=False):
        # A dogleg starts and ends 0.625 m either side of its centre.
        key = "beck-dogleg" if shape in ("right", "left") else "beck-cobble-lane"
        self.add(key, x, y, z, state=shape)
        for side, suffix in ((1, ""), (-1, "-far")):
            self.add("beck-flag-pavement", x, y, z + side * 3.125, state=shape + suffix)
            if shops:
                self.add(
                    "beck-shop-flags",
                    x,
                    y,
                    side * 4.375,
                    state=shape + suffix if shape != "flat" else "flat",
                )


def bridge_end():
    """A 15 m river. The coping extends 0.5 m inland, or 1.75 m at the stair."""
    scene = Scene()
    add = scene.add
    for z in (-5, 0, 5, 10):
        add("beck-river", 0, 0, z, state="bridge-shadow" if not z else "wide")
    for s in (-1, 1):
        angle = -s * 90
        add("beck-bridge-bay", 3.75 * s, 0, 0, state="near")
        for z in (-5, 0, 5, 10):
            if z == 10 and s == 1:
                add("beck-quay-steps", 7.5, 0, z, angle, "right")
                add("beck-river-landing", 7.5, 0, z, angle)
                add("beck-quay-rail", 9.05, 2.5, z, angle, "iron")
            else:
                wall = "mooring" if (s, z) == (-1, 5) else "culvert" if z == -5 else "bond"
                add("beck-quay-wall", 7.5 * s, 0, z, angle, wall)
                if z:
                    add(
                        "beck-quay-rail",
                        7.75 * s,
                        2.5,
                        z,
                        angle,
                        "chain" if (z == 10 or (s == -1 and z == 5)) else "iron",
                    )
        # A narrow landing separates the bridge parapets from the projecting shopfronts.
        for z in (-5, 0, 5):
            add("beck-terrace", 8.625 * s, 2.5, z, angle, "narrow")
        for z in (-3.75, 3.75):
            garden = s < 0 and z > 0
            add(
                "beck-garden-plot" if garden else "beck-building-plot",
                13 * s,
                2.5,
                z,
                90 if garden else 0,
                "quay",
            )
        add("beck-terrace", 14.25 * s, 2.5, 10, state="high")
        add("beck-terrace", 10.5 * s, 2.5, 10, angle, "half")
        if s < 0:
            add("beck-terrace", -8.625, 2.5, 10, angle, "narrow")
    add("beck-cutwater", 0, 0, 0)
    add("beck-river-inn", 13.78, 2.5, 5.86, -90, "near")
    add("beck-trout-sign", 13.78, 5.87, 3.39, 180)
    add("beck-slate-board", 9.44, 2.5, 3.25, -64, "supper")
    add("beck-craft-house", 13.58, 2.5, -4.25, 0, "near")
    add("beck-lattice-shop", -13.43, 2.5, -4.16, 0, "near")
    add("beck-gas-standard", -8.41, 2.5, -2.93, 90, "lit")
    add("beck-gas-standard", 8.41, 2.5, -2.93, 90, "lit")
    add("lb-river-willow", -12.61, 2.5, 4.05, -22, "near")
    add("coast-park-bench", -13.57, 2.5, 9.32, 90)
    add("beck-dog-rose", -15.22, 2.5, 6.76, -5, "blossom")
    add("beck-dog-rose", -15.46, 2.5, 1.76, 98, "hips")
    add("tw-red-flower-bed", -13.71, 2.5, 11.51)
    add("tw-pointed-garden-fence", -16.57, 2.5, 5.18, 90)
    add("tw-pointed-garden-fence", -16.57, 2.5, 1.9, 90)
    add("beck-flower-urn", 16.1, 2.5, 9.34, 20, "planted")
    add("beck-acorn-post", -9.12, 2.5, -1.92)
    add("beck-acorn-post", 9.32, 2.5, -1.92)
    add("beck-skiff", 5.07, 0, 10, -90, "hire")
    add("wk-river-punt", -6.64, 0.3, 5.32, 90)
    scene.ducks(0.5, 7.73, 161)
    return scene.parts


def bend():
    scene = Scene()
    add = scene.add
    for i, shape in enumerate(("flat", "right", "left", "flat")):
        scene.street(shape, 5 * i - 7.5, 0, 0.625 if i in (1, 2) else 0, shops=True)
    for x, plot, model in (
        (-6.875, "narrow", "beck-craft-house"),
        (-0.625, "narrow", "beck-flint-shop"),
        (6.25, "street", "beck-coach-arch"),
    ):
        add("beck-building-plot", x, 0.1, -8.75, state=plot)
        add(model, x, 0.1, -8.75, state="near")
    add("beck-building-plot", 6.875, 0.1, 8.75, 180, "narrow")
    add("beck-lattice-shop", 6.875, 0.1, 8.75, 180, "near")
    add("beck-building-plot", 0.625, 0.1, 8.75, 180, "narrow")
    add("beck-chimney-house", 0.625, 0.1, 8.75, 180, "near")
    add("beck-building-plot", -6.25, 0.1, 8.75, 180, "tree")
    add("beck-tree-seat", -6.25, 0.1, 8.75, state="ring")
    add("beck-square-elm", -6.25, 0.127, 8.75, 0, "near")
    add("coast-park-bench", -6.3, 0.1, 12, 180)
    add("beck-gas-standard", -3.17, 0.1, 5.43, 0, "lit")
    add("beck-acorn-post", 3.11, 0.1, 4.92)
    add("beck-acorn-post", 5.87, 0.097, 3.03)
    add("beck-flower-urn", 8.38, 0.1, 5.12, 24, "planted")
    add("beck-acorn-post", -2.67, 0.097, -2.38)
    add("beck-acorn-post", -1.35, 0.097, -1.83)
    add("beck-flower-urn", -3.84, 0.1, -4.86, -36, "planted")
    return scene.parts


def sparrow_hill():
    """Four flint sections on a 1 in 20 grade, with a level plot either side."""
    scene = Scene()
    add = scene.add
    north = ("lattice-shop", "craft-house", "chimney-house", "physic-house")
    south = ("flint-shop", "clockmaker", None, "parget-house")
    for i, key in enumerate(("first", "second", "third", "fourth")):
        x = (i - 1.5) * 6.25
        y = i * 0.3125
        level = y + 0.25625
        add("beck-pebble-rise", x, y, 0, state=key)
        add("beck-wayside-plot", x, level, -6.875, state=key)
        add("beck-wayside-plot", x, level, 6.875, state=key if south[i] else "court")
        add("beck-" + north[i], x, level, (-7.196, -6.456, -6.435, -6.355)[i], state="near")
        if south[i]:
            add("beck-" + south[i], x, level, (6.49, 7.14, None, 6.72)[i], 180, "near")
        else:
            add("beck-tree-seat", x, level, 6.875, state="ring")
            add("beck-square-elm", x, level + 0.027, 6.875, 15, "near")
            scene.parts[-1]["scale"] = [0.69] * 3
    add("beck-wayside-plot", 16.25, 1.25, 0, -90, "gate")
    add("beck-coach-arch", 16.25, 1.25, 0, -90, "near")
    add("beck-slate-board", -8.33, 0.25625, -3.634, -58, "tailor")
    add("beck-slate-board", -4.987, 0.56875, 3.636, -116, "clock")
    add("beck-flower-urn", -7.356, 0.25625, -3.608, 11, "planted")
    add("beck-flower-urn", -1.04, 0.56875, 3.713, 113, "planted")
    add("beck-flower-urn", 6.785, 1.19375, 3.681, 150, "planted")
    add("beck-acorn-post", -9.753, 0.25625, 3.432)
    add("beck-acorn-post", -4.617, 0.56875, -3.292)
    add("beck-acorn-post", -3.124, 0.56875, -3.292)
    add("beck-acorn-post", 1.195, 0.88125, 3.388)
    add("beck-acorn-post", 4.426, 0.88125, 3.388)
    add("beck-acorn-post", 7.16, 1.19375, -3.288)
    add("beck-gas-standard", 5.511, 0.88125, 4.102, 90, "lit")
    # Two flint screens and a swinging wicket span the rear of the elm court.
    for x, bed in ((1.25, "flowers"), (5, "empty")):
        add("beck-flint-screen", x, 0.88125, 10.38, 180, "high")
        add("beck-raised-bed", x, 0.88125, 9.389, 180, bed)
    add("beck-yard-wicket", 3.125, 0.88125, 10.38, 180, "swing")
    add("beck-dog-rose", 5, 1.19625, 9.389, 180, "blossom")
    scene.parts[-1]["scale"] = [0.6] * 3
    add("beck-yard-wicket", -6.25, 0.56875, -4.57, 0, "step")
    scene.parts[-1]["scale"] = [0.902, 1, 1]
    return scene.parts


def hill():
    scene = Scene()
    add = scene.add
    for i, section in enumerate(("first", "second", "third", "fourth")):
        x, y = 5 * i - 7.5, 0.625 * i
        add("beck-street-bank", x, y, 0, state=section)
        scene.street("rise", x, y)
        add("beck-iron-railing", x, y + 0.10, 3.44, state="rise")
    rows = (
        (-6.875, 0.88125, "lower", "beck-chimney-house"),
        (-0.625, 1.6625, "middle", "beck-craft-house"),
        (6.25, 2.6, "upper", "beck-weavers-hall"),
    )
    for x, y, level, model in rows:
        add("beck-hill-plot", x, y, -8.75, state=level)
        add(model, x, y, -9.15 if level == "lower" else -8.75, state="near")
    add("beck-flower-urn", -5.59, 0.88125, -5.03, 30, "planted")
    add("beck-flower-urn", 7.98, 2.6, -5.19, 95, "planted")
    add("beck-gas-standard", -3.97, 0.88125, -5.39, 0, "lit")
    return scene.parts


def maltings():
    scene = Scene()
    add = scene.add
    for z in (-5, 0, 5):
        add("beck-river", 0, 0, z, state="reach")
        for s in (-1, 1):
            add("beck-towpath-bank", s * 2.5, 0, z, -s * 90, "flowering" if z else "abutment")
    add("beck-footbridge", 0, 0, 0, state="near")
    for s in (-1, 1):
        add(
            "beck-garden-plot" if s < 0 else "beck-building-plot",
            s * 8.75,
            0.625,
            -3.75,
            -s * 90,
            "towpath",
        )
        add("beck-garden-plot", s * 8.75, 0.625, 3.75, -s * 90, "towpath")
    add("beck-maltings", 8.75, 0.625, -3.75, -90, "near")
    add("lb-river-willow", -8.32, 0.625, -3.76, 6, "near")
    add("lb-reed-tuft", -2.08, 0, 5.12, 16)
    add("lb-river-sedge", 1.96, 0, -4.53, -120)
    add("lb-bulrushes", 2.11, 0, 3.12, 32, "near")
    add("beck-dog-rose", -11.55, 0.625, -0.72, -10, "blossom")
    add("beck-dog-rose", 10.51, 0.625, 6.23, 207, "blossom")
    add("beck-dog-rose", 10.64, 0.625, 1.47, 116, "hips")
    add("tw-pollarded-lane-tree", 9.21, 0.625, 3.68, 211)
    add("coast-park-bench", -8.46, 0.625, 3.64, 90)
    add("tw-summer-broadleaf", -10.39, 0.625, 4.22, -18)
    add("lb-hawser", 5.12, 0.625, -1.77, 16, "near")
    add("iron-hoop-barrel", 5.18, 0.625, -6.82, 25)
    add("iron-hoop-barrel", 5.24, 0.625, -6.03, 41)
    add("tw-market-packing-crate", 5.19, 0.625, -0.86, 4)
    add("wk-river-punt", 1.12, 0.30, 5.19, -88)
    scene.ducks(-0.88, 3.48, -64)
    return scene.parts


def hire():
    """Ten metres of quay, with access to a floating stage beside the workshop."""
    scene = Scene()
    add = scene.add
    for s in (-1, 1):
        add("beck-river", 2.5 * s, 0, 2.5, state="reach")
        if s == -1:
            add("beck-quay-wall", -2.5, 0, 0, state="mooring")
            add("beck-quay-rail", -2.5, 2.5, -0.25, state="chain")
            add("beck-terrace", -2.5, 2.5, -1.125, 0, "narrow")
        else:
            add("beck-quay-steps", 2.5, 0, 0, state="right")
            add("beck-river-landing", 2.5, 0, 0)
            add("beck-quay-rail", 2.5, 2.5, -1.55, 0, "iron")
    add("beck-building-plot", -1.25, 2.5, -5.5, state="quay")
    add("beck-terrace", 3.75, 2.5, -4.25, 90, "half")
    # Behind the loft two flights meet at a cellar, level with the quay at the top.
    add("beck-coal-vault", 3.75, 1.25, -8, 90, "boards")
    for z, y in ((-10.5, 0), (-8, 1.25)):
        add("beck-stone-steps", 3.75, y, z, -90, "flight")
        for x in (2.65, 4.85):
            add("beck-iron-railing", x, y, z, -90, "stair")
    add("beck-sail-loft", -1.25, 2.5, -5.5, state="near")
    add("beck-skiff", 2.44, 0, 2.45, 2, "hire")
    add("wk-river-punt", -2.67, 0.3, 0.88, 4)
    add("beck-slate-board", -0.77, 2.5, -1.15, 18, "hire")
    add("beck-gas-standard", -4.62, 2.5, -1.06, 0, "lit")
    add("lb-hawser", 2.76, 2.5, -3.42, 20, "near")
    add("tw-market-packing-crate", 2.92, 2.5, -5.43, 21)
    add("tw-market-packing-crate", 2.74, 2.5, -4.47, 8)
    scene.ducks(-2.82, 3.19, 25)
    return scene.parts


def rose_steps(district=False):
    """Two flights from a flint court. A narrow landing leaves room for the water stairs."""
    scene = Scene()
    add = scene.add
    # Use the bronze drain cover as the origin. The upper terrace sits 2.5 m above it.
    add("beck-sett-square", 0, 0, 0, state="decor")
    for x in (-1.25, 1.25):
        add("beck-sett-square", x, 0, 3.75, state="plain")
    add("beck-garden-plot", -6.25, 0, 1.25, state="street")
    for x in (-7.5, -2.5):
        add("beck-flag-pavement", x, -0.10, -3.125, state="flat")
        add("beck-terrace", x + 10, 2.50, -3.125, state="narrow")
    add("beck-terrace", 5, 2.5, 0, state="high")
    add("beck-retaining-wall", 2.266, 0, 0, -90, "high")
    add("beck-building-plot", 8.75, 2.5, -1.25, state="landing")
    if district:
        add("beck-terrace", 8.125, 2.5, 2.5, 90, "narrow")
    else:
        add("beck-terrace", 8.75, 2.5, 2.5, 90, "half")
    add("beck-coal-vault", 6.25, 1.25, 3.75, 0, "bars")
    for x, y in ((3.75, 0), (6.25, 1.25)):
        add("beck-stone-steps", x, y, 3.75, 0, "flight")
        for z in (2.659, 4.841):
            add("beck-iron-railing", x, y, z, 0, "stair")
    # Guard the open edges of the upper landing.
    add("beck-iron-railing", 2.223, 2.5, 0, -90, "flat")
    add("beck-iron-railing", 1.405, 2.5, -2.75, 0, "half")
    add("beck-iron-railing", 0.12, 2.5, -3.125, -90, "quarter")
    add("beck-iron-railing", 2.655, 2.5, -3.465, 0, "flat")
    if not district:
        add("beck-iron-railing", 6.405, 2.5, -3.465, 0, "half")
    # The two planting levels have quite different views.
    add("lb-pleached-lime", 5.72, 2.5, -2.51, 90)
    add("coast-park-bench", 5.68, 2.5, -1.4)
    add("beck-gas-standard", 7.985, 2.5, -1.16, 0, "lit")
    add("beck-flower-urn", 2.98, 2.5, -1.92, 35, "planted")
    add("beck-flower-urn", 2.92, 2.5, 1.94, -61, "planted")
    add("beck-square-elm", -6.14, 0, 0.91, 180, "near")
    add("coast-park-bench", -6.05, 0, 2.18, 0)
    add("beck-dog-rose", -8.23, 0, -1.38, -23, "blossom")
    add("beck-dog-rose", -4.8, 0, -1.49, 19, "hips")
    add("beck-dog-rose", -8.38, 0, 1.69, 4, "blossom")
    add("beck-kingfisher-fountain", 5.57, 2.5, 0.81, -5, "running")
    return scene.parts


def market_bank():
    """A raised bent market street to the east of the bridge."""
    scene = Scene()
    add = scene.add
    for i, shape in enumerate(("flat", "right", "left", "flat")):
        x = 5 * i + 10.5
        for z in (-10, -5, 0, 5, 10):
            add("beck-building-plot", x, 2.4, z, state="plinth")
        scene.street(shape, x, 2.5, 0.625 if i in (1, 2) else 0, shops=True)
    for x, plot, model in (
        (11.125, "narrow", "beck-lattice-shop"),
        (17.375, "narrow", "beck-flint-shop"),
        (24.25, "street", "beck-coach-arch"),
    ):
        add("beck-building-plot", x, 2.6, -8.75, state=plot)
        add(model, x, 2.6, -8.75, state="near")
    add("beck-building-plot", 11.75, 2.6, 8.75, state="street")
    add("beck-river-inn", 12.61, 2.6, 8.25, -90, "near")
    add("beck-trout-sign", 12.61, 5.97, 5.78, 180)
    add("beck-slate-board", 9.25, 2.6, 4.71, -30, "supper")
    add("beck-building-plot", 19.25, 2.6, 8.75, state="tree")
    add("beck-tree-seat", 19.25, 2.6, 8.75, state="ring")
    add("beck-square-elm", 19.25, 2.627, 8.75, 180, "near")
    add("beck-sett-square", 25.5, 2.5, 7.5, state="decor")
    for x in (24.25, 26.75):
        add("beck-sett-square", x, 2.5, 11.25, state="plain")
    add("wk-produce-stall", 25.26, 2.5, 10.98, 180)
    add("tw-market-packing-crate", 27.32, 2.5, 10.66, 14)
    add("beck-acorn-post", 21.11, 2.6, 4.92)
    add("beck-acorn-post", 15.33, 2.597, -2.38)
    add("beck-acorn-post", 16.65, 2.597, -1.83)
    add("beck-gas-standard", 22.62, 2.6, 5.68, 0, "lit")
    add("beck-flower-urn", 14.18, 2.6, -4.86, -36, "planted")
    return scene.parts


def town():
    """From the lower street to the market. The water datum is common to all blocks."""
    scene = Scene()
    add = scene.add
    scene.include(hill(), -18)
    scene.include(rose_steps(district=True), -18, 0, 7.5)
    for z in (-10, -5, 0, 5, 10):
        add("beck-river", 0, 0, z, state="wide" if z else "bridge-shadow")
        for s in (-1, 1):
            if s < 0 and z == 10:
                add("beck-quay-steps", -7.5, 0, 10, 90, "left")
                add("beck-river-landing", -7.5, 0, 10, 90)
                add("beck-quay-rail", -9.05, 2.5, 10, 90, "iron")
                continue
            wall = "mooring" if s > 0 and z == 10 else "culvert" if z == -5 else "bond"
            add("beck-quay-wall", s * 7.5, 0, z, -90 * s, wall)
            if z:
                add("beck-quay-rail", s * 7.75, 2.5, z, -90 * s, "chain" if abs(z) == 10 else "iron")
    for x in (-3.75, 3.75):
        add("beck-bridge-bay", x, 0, 0, state="near")
    add("beck-cutwater", 0, 0, 0)
    add("beck-skiff", -5.1, 0, 10, 90, "hire")
    add("wk-river-punt", 6.69, 0.3, 9.54, -90)
    scene.ducks(1.12, 4.95, 4)
    scene.include(market_bank())
    return scene.parts


@cache
def lighter_state(key, state):
    """Choose only a detail level supplied for this particular state."""
    root = Path(__file__).resolve().parents[2] / "kit"
    for collection in ("originals", "sourced"):
        path = root / collection / key / "metadata.json"
        if path.is_file():
            meta = json.loads(path.read_text(encoding="utf-8"))
            for pick in meta.get("states", []):
                if pick["id"] == (state or meta.get("defaultState")) and pick.get("lods"):
                    return pick["lods"][-1]
            return None
    raise FileNotFoundError(f"Missing kit model {key}")


def distant(parts):
    """Every object retains its transform, including the fittings and wildlife."""
    for part in parts:
        lod = lighter_state(part["id"], part.get("state"))
        yield {**part, "state": lod} if lod else part


def scenes():
    yield (
        "sparrow-hill",
        "Sparrow Hill",
        "Buildings",
        sparrow_hill,
        (-105, 22),
        "A double bend climbs past a clockmaker’s bow window and a potter’s shop. Follow the pebble road up to the coach arch or slip through the green wicket into the elm court.",
        "street elm timber historic hill apothecary coach arch brick flint cobbles pebble shops pavement slope town clockmaker garden hinged gate",
        {
            "Origin": "Height of the lower road beneath the middle of the block",
            "Rise": "1.25 m towards +X over a run of 25 m",
            "Shop plots": "Set each floor 0.25625 m above the start of its road section.",
        },
    )
    yield (
        "old-town",
        "Beckford old town",
        "Buildings",
        town,
        (-29, 29),
        "Climb the flint street, cross the twin arches and turn into the market. A second route follows the rose steps down to the elm.",
        "district town river old street market hill buildings bridge quay landing shop waterfront",
        {
            "Origin": "Waterline at the cutwater",
            "Levels": "The lane rises from Y 0 to 2.5 m towards +X.",
            "Banks": "At X ±7.5 m, with stairs on the west bank",
        },
    )
    yield (
        "rose-steps",
        "Rose Steps",
        "Garden",
        rose_steps,
        (-24, 23),
        "Two flights of steps link a shady rose garden with a drinking fountain above the brick wall. A little cellar sits under the top flight.",
        "park stairs garden tree elm shade court terrace bench railing elevation fountain kingfisher",
        {
            "Origin": "Centre of the cast iron drain cover",
            "Levels": "Court at Y 0 and terrace at Y 2.5 m",
        },
    )
    yield (
        "bridge-end",
        "Bridge End",
        "Waterfront",
        bridge_end,
        (-19, 17),
        "Two brick arches carry the road to a blue inn. A skiff waits at the ferry steps opposite a willow and a red punt.",
        "river quay bridge pub inn willow landing ferry shop town water",
        {
            "Origin": "Waterline at the cutwater",
            "Banks": "X ±7.5 m",
            "Road": "Y 2.5 m at both ends of the bridge",
        },
    )
    yield (
        "mercers-bend",
        "Mercers’ Bend",
        "Buildings",
        bend,
        (-53, 29),
        "The flint street bends between a tailor, a potter and a stationer. A ring of seats faces the yellow coach arch.",
        "cobbles shop lane coach arch pottery tree bench street corner town",
        {"Origin": "Road level between the bends", "Street": "20 m along X, shop plots start at Z ±5 m"},
    )
    yield (
        "lantern-hill",
        "Lantern Hill",
        "Buildings",
        hill,
        (-33, 21),
        "Three level doorsteps overlook a cobbled climb. Short flights link each shop to the rising footway.",
        "hill stairs grade slope elevation street town shops houses railing",
        {"Origin": "Base road height at the centre of the plan", "Rise": "2.5 m over 20 m towards +X"},
    )
    yield (
        "maltings-walk",
        "Maltings Walk",
        "Waterfront",
        maltings,
        (26, 22),
        "A timber footbridge joins two flower-lined towpaths. Barrels stand beneath the maltings hoist across from the willow.",
        "path river towpath footbridge warehouse hoist ducks punt willow walking",
        {
            "Origin": "Under the footbridge at water level",
            "Path": "Y 0.625 m at both ends of the crossing",
        },
    )
    yield (
        "boat-hire",
        "Boats for hire",
        "Waterfront",
        hire,
        (27, 25),
        "A boatman’s chalkboard stands between the sail loft and a flight down to a landing. A red punt and blue skiff lie alongside.",
        "boat hire oar rowing skiff landing quay stairs sail loft river",
        {
            "Origin": "Waterline at the head of the steps",
            "Levels": "Landing at 0.22 m and quay at 2.5 m",
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    items = {"beck-" + key: fields for key, *fields in scenes()}
    if set(args.ids) - items.keys():
        parser.error("expected " + ", ".join(items))
    for key in args.ids or items:
        title, category, compose, view, desc, tags, placement = items[key]
        row = {
            "id": key,
            "name": title,
            "kind": "recipe",
            "category": category,
            "origin": "original",
            "scale": "Metres, Y up.",
            "description": desc,
            "tags": ["beckford", *tags.split(), "stylized", "low-poly"],
            "credit": "Model Kit workshop. Individual models retain their credits.",
            "source": "Model Kit workshop",
            "license": "CC0-1.0",
            "createdFor": "Model Kit",
            "provenance": "Original arrangement for Model Kit. Editable in builders/models/beck_scenes.py.",
            "placement": placement,
            "preview": dict(zip(("azimuth", "elevation"), view)),
            "parts": compose(),
        }
        row["defaultState"] = "near"
        row["states"] = [
            {"id": "near", "name": "Near", "description": desc, "lods": ["distant"]},
            {
                "id": "distant",
                "name": "Distant",
                "description": desc + " The same arrangement uses lighter parts for a wider view.",
                "parts": list(distant(row["parts"])),
            },
        ]
        out = args.output / key
        out.mkdir(exist_ok=False, parents=True)
        (out / "recipe.json").write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n")
        print(key, len(row["parts"]))


if __name__ == "__main__":
    main()

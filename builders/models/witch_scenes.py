"""Export the witch's hut set, or lay out its recipes.

python builders/models/witch_scenes.py -o _work/witches [witch-hut witch-hollow ...]

Models go to one folder each with their states and metadata.json. The two
recipes read heights from witch_ground.py, so props follow the turf.
"""

import argparse
import json
import sys
from math import cos, radians, sin
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

HOME = (-0.15, 0.24, -1.75)
CREDIT = "Model Kit workshop"


def put(key, x, y, z, turn=0, scale=1, state=None, tilt=(0, 0)):
    """A placement in metres. tilt is pitch and roll in degrees, applied before the turn."""
    a, b, c = radians(turn) / 2, radians(tilt[0]) / 2, radians(tilt[1]) / 2
    # Quaternion for yaw * pitch * roll, as x, y, z, w.
    q = [
        cos(a) * sin(b) * cos(c) + sin(a) * cos(b) * sin(c),
        sin(a) * cos(b) * cos(c) - cos(a) * sin(b) * sin(c),
        cos(a) * cos(b) * sin(c) - sin(a) * sin(b) * cos(c),
        cos(a) * cos(b) * cos(c) + sin(a) * sin(b) * sin(c),
    ]
    part = {"id": key}
    if state:
        part["state"] = state
    part["translation"] = [round(float(v), 4) for v in (x, y, z)]
    if turn or any(tilt):
        n = sum(v * v for v in q) ** 0.5
        part["rotation"] = [round(v / n, 8) for v in q]
    if scale != 1:
        part["scale"] = [scale] * 3
    return part


def ground(key, x, z, turn=0, scale=1, state=None, sink=0.0, **kw):
    from witch_ground import height

    return put(key, x, height(x, z) - sink, z, turn, scale, state, **kw)


def around(at, turn, x, z):
    """A point in the frame of something already placed."""
    a = radians(turn)
    return at[0] + x * cos(a) + z * sin(a), at[1] - x * sin(a) + z * cos(a)


def bench(at, turn=0):
    """The workbench and everything on it. The top is 0.82 m above its feet."""
    x0, y0, z0 = at

    def on(key, x, y, z, spin=0, **kw):
        u, v = around((x0, z0), turn, x, z)
        return put(key, u, y0 + y, v, turn + spin, **kw)

    top = 0.822
    return [
        on("witch-workbench", 0, 0, 0),
        on("witch-alembic", -0.47, top, -0.06, 0),
        on("witch-potions", 0.19, top, -0.13, 8, state="bench"),
        on("witch-spellbook", 0.55, top, 0.1, -14, state="open"),
        on("witch-mortar", 0.13, top, 0.17, 20),
        on("witch-candles", 0.72, top, -0.2, 30, scale=0.72),
        on("witch-spellbook", -0.42, 0.223, 0.02, 24, state="closed"),
        on("witch-spellbook", -0.4, 0.322, 0.0, 6, state="closed", scale=0.9),
        on("witch-crystal-ball", 0.34, 0.223, 0.04, 0),
    ]


def workshop():
    x, y, z = HOME
    floor = y + 0.182
    return [
        *bench((x + 3.42, floor, z - 1.04)),
        put("witch-potions", x + 3.55, y + 1.385, z - 1.47, state="shelf"),
        put("witch-potions", x + 3.52, y + 1.745, z - 1.48, 180, state="shelf"),
        put("lb-saddle-seat", x + 3.62, floor, z - 0.1, 25),
        put("witch-black-cat", x + 4.12, floor, z + 0.78, -36, state="asleep"),
        put("wk-wooden-pail", x + 2.66, floor, z + 1.1, 40),
    ]


def under_cabin():
    from witch_ground import height

    x, _, z = HOME
    y = height(x, z - 0.6)
    return [
        *bench((x + 0.2, y, z - 1.1)),
        ground("lb-saddle-seat", x + 0.5, z - 0.2, 25),
        ground("witch-black-cat", x - 1.0, z + 0.6, 36, state="asleep"),
        ground("wk-wooden-pail", x + 1.35, z + 0.7, 40),
    ]


def woods():
    """A quiet wall of trees behind the house. One hangs a lantern over the pool."""
    from witch_ground import height
    from witchwood import hook

    crook, turn, size = (-7.0, 3.3), 12, 0.95
    p = hook() * size
    u, v = around(crook, turn, p[0], p[2])
    return [
        ground("witch-hollow-tree", -5.5, -1.2, 40, 1.0, "violet", 0.05),
        ground("witch-gloam-tree", -4.3, -6.1, 40, 1.24, "moss", 0.05),
        ground("witch-gloam-tree", 0.2, -7.3, 210, 1.3, "violet", 0.05),
        ground("witch-gloam-tree", 7.0, -3.6, 300, 1.0, "moss", 0.05),
        ground("lb-blue-spruce", 3.8, -6.6, 30, 0.8, sink=0.06),
        ground("lb-blue-spruce", 7.4, -0.7, 200, 0.56, sink=0.06),
        ground("witch-crooked-tree", *crook, turn, size, "mossy", 0.04),
        put("witch-lantern", u, height(*crook) - 0.04 + p[1], v, turn),
    ]


def garden():
    """Three groups with open lawn between them: the pool, the gate and the fire."""
    return [
        # The fire.
        ground("witch-cauldron", 4.0, 3.0, 20, 1.08, "bubbling", 0.02),
        ground("witch-broom", 1.85, 2.2, 24, 1.0, "sweeping"),
        ground("witch-toadstools", 6.65, 2.3, 220, 1.5, "violet", 0.02),
        # The pool.
        ground("witch-runestone", -5.35, 1.72, 20, 1.05, "moon"),
        ground("witch-toadstools", -3.0, 1.95, 40, 1.45, "violet", 0.01),
        ground("lb-sword-fern", -7.1, 5.15, 30, 0.9),
        put("witch-wisps", -4.5, -0.02, 3.5, 30, 1.0),
        # The gate.
        ground("witch-gate", 1.38, 7.1, -4, 1.0),
        ground("witch-fence", -0.62, 7.28, 6, 1.0, "whole", 0.03),
        ground("witch-fence", 3.32, 6.74, -16, 1.0, "gappy", 0.03),
        ground("witch-brambles", -1.95, 7.1, 0, 0.95),
        # By the door.
        ground("witch-pumpkin-lantern", 0.55, 1.4, 12, 1.05, "lit"),
        ground("witch-black-cat", -2.05, 1.6, 26, 1.05, "sitting"),
    ]


def home(kind):
    """The house, its smoke and the things that belong to it."""
    from mesh import Mesh, V
    from witch_hut import stack

    x, y, z = HOME
    if kind == "witch-stilt-cabin":
        from witch_cottages import FLOOR

        level = y - 0.05
        return [
            put(kind, x + 0.3, level, z + 0.1),
            put("witch-chimney-smoke", x + 0.3 + 1.0, level + FLOOR + 4.86, z - 0.92, 0, 0.62),
            *under_cabin(),
        ]
    if kind == "witch-hut":
        flue, h, lean, flare = stack(Mesh()), 3.1, 0.052, 0.014
    else:
        flue, h, lean, flare = stack(Mesh(), -4.6 / 2 - 0.36, -0.5, 5.7, "96543c"), 2.86, 0.03, 0.01
    flue = V(flue[0] * (1 + flare * h) - lean * h, flue[1], flue[2] * (1 + flare * h))
    return [
        put(kind, x, y, z),
        put("witch-chimney-smoke", x + flue[0], y + flue[1] - 0.08, z + flue[2], 0, 0.8),
        *workshop(),
    ]


def hollow(kind="witch-hut", backdrop=True):
    parts = [{"id": "witch-clearing"}]
    if backdrop:
        parts.append({"id": "witch-night"})
    # The viewer opens on the first clip, so the cauldron leads.
    parts += [*garden(), *home(kind), *woods()]
    if backdrop:
        parts.append(put("witch-bats", 5.9, 7.9, -5.2, -6, 1.0))
    return parts


# id: name, category, section, tags, view, then states as (id, name, description).
# A single entry without a state id describes a model with one form.
MODELS = {
    "witch-hut": ("Witch’s hat hut", "Buildings", None, "house cottage cabin crooked hat shingle alchemy workshop chimney", (25, 14), [
        (None, None, "A crooked timber cabin under a shingled witch’s hat, with a buckled band and a moon hanging from the tip. The open workshop on +X has a clear floor at Y = 0.18 m. The door faces +Z and has a flap for the cat."),
    ]),
    "witch-hedge-cottage": ("Hedge witch’s cottage", "Buildings", None, "house timber crooked slate moss herbs alchemy workshop chimney", (28, 15), [
        (None, None, "A low timber house under sagging heather slates. Drying herbs, moss and a small brass moon are the only clues to who lives here. It shares its door position and workshop floor with the hat hut."),
    ]),
    "witch-stilt-cabin": ("Cabin on bog-oak stilts", "Buildings", None, "house swamp marsh treehouse stilts raised balcony stairs boarded", (24, 13), [
        (None, None, "Boarded rooms on six crooked trunks, with a balcony, side stair and bent stovepipe. Leaves 1.9 m of headroom below for a workbench. The door faces +Z."),
    ]),
    "witch-chimney-smoke": ("Curling chimney smoke", "Objects", None, "smoke chimney puff steam effect animated", (22, 10), [
        (None, None, "Six lilac puffs rise 2.7 m, swell and thin out in an eight second loop. Put the pivot at the mouth of a flue."),
    ]),
    "witch-hollow-tree": ("Old hollow tree", "Nature", "Trees", "tree hollow gnarled ancient roots curled", (16, 12), [
        ("violet", "Violet", "A stout old trunk that has opened in one tall hollow, under a violet crown. The hollow faces +Z."),
        ("moss", "Moss", "The same trunk under a deep green crown."),
        ("bare", "Bare", "Leafless, with every limb wound into a curl."),
    ]),
    "witch-crooked-tree": ("Crooked curl tree", "Nature", "Trees", "tree spooky bare curl spiral gnarled hook", (12, 10), [
        ("mossy", "Mossy", "A thin trunk that bows over and winds up at the top, hung with moss. The big curl takes a lantern at (1.10, 3.48, 0.06) m."),
        ("bare", "Bare", "The same trunk without moss or brackets."),
    ]),
    "witch-gloam-tree": ("Gloaming tree", "Nature", "Trees", "tree forest purple violet broadleaf twilight", (20, 12), [
        ("violet", "Violet", "A bowed forest tree with uneven violet crowns and two curled lower limbs."),
        ("moss", "Moss", "Deep green crowns on the same branches."),
        ("distant-violet", "Distant violet", "The violet tree with simpler limbs for the back of a wood."),
        ("distant-moss", "Distant moss", "The green tree with simpler limbs for the back of a wood."),
    ]),
    "witch-toadstools": ("Glowing toadstools", "Nature", "Forest floor", "mushroom fungus glowing gills spotted ring", (24, 12), [
        ("violet", "Violet", "Five violet caps in a ring of moss. The gills give off a green light."),
        ("green", "Green", "Five green caps with violet gills."),
    ]),
    "witch-brambles": ("Curled brambles", "Nature", "Shrubs & ferns", "bramble bush berries thorn undergrowth", (24, 24), [
        (None, None, "Wound runners with violet and green leaves and small plum berries. Use it to soften a fence line or the foot of a wall."),
    ]),
    "witch-runestone": ("Leaning runestone", "Nature", "Rocks", "stone standing menhir rune glowing moon marker", (20, 10), [
        ("moon", "Moon", "A leaning violet slab cut with a glowing crescent and three points."),
        ("runes", "Runes", "Three glowing runes run down the same slab."),
    ]),
    "witch-black-cat": ("Black cat", "Nature", "Wildlife", "cat kitten familiar pet animal animated", (26, 12), [
        ("sitting", "Sitting", "Upright with a moon on the collar. Looks about and flicks the tail in an eight second loop. Faces +Z."),
        ("asleep", "Asleep", "Curled up with the tail over one paw. The back rises and falls."),
        ("arched", "Arched", "Back up and tail bristling. Blinks twice a loop."),
    ]),
    "witch-crow": ("Watchful crow", "Nature", "Wildlife", "crow raven bird familiar perched animated", (-50, 12), [
        (None, None, "A glossy violet-black crow that turns, tilts and bobs its head. The feet meet at the origin, ready for a post or branch."),
    ]),
    "witch-bats": ("Three small bats", "Nature", "Wildlife", "bat flying night wings animated", (16, 8), [
        (None, None, "Three round bats flap along separate looping paths. Set the pivot about 7 m up and keep 1.5 m clear on every side."),
    ]),
    "witch-wisps": ("Marsh wisps", "Lighting", None, "wisp firefly spirit glowing swamp light animated", (20, 8), [
        (None, None, "Five green lights drift above a tuft of grass in an eight second loop. Set the grass on turf or just below water."),
    ]),
    "witch-cauldron": ("Bubbling cauldron", "Kitchen", None, "cauldron potion brew pot fire alchemy animated", (24, 18), [
        ("bubbling", "Bubbling", "A pot-bellied cauldron froths over a log fire while its paddle stirs. The hearth is 1.9 m across."),
        ("still", "Still", "The fire is out and the brew has settled."),
    ]),
    "witch-alembic": ("Copper alembic", "Equipment", None, "alchemy still distillation potion laboratory animated", (22, 16), [
        (None, None, "A riveted copper still over a spirit lamp. The brew cools through a glass coil and drips into a flask. Fits a 0.8 m length of bench."),
    ]),
    "witch-potions": ("Potion bottles", "Containers", None, "potion bottle flask vial alchemy glass", (18, 12), [
        ("shelf", "Shelf row", "Eight corked bottles in a 1.35 m row. Turn it round for a second shelf with a different order."),
        ("bench", "Bench group", "Five bottles gathered in a 0.4 m group."),
    ]),
    "witch-spellbook": ("Book of spells", "Stationery", None, "book grimoire magic spell moon", (24, 34), [
        ("open", "Open", "Open at a glowing star circle, with the method written opposite."),
        ("closed", "Closed", "Shut with two straps. A brass moon marks the cover."),
    ]),
    "witch-mortar": ("Mortar and pestle", "Kitchen", None, "mortar pestle alchemy herbs stone grinding", (24, 20), [
        (None, None, "Violet stone with crushed leaves in the bowl and a few still to go."),
    ]),
    "witch-crystal-ball": ("Crystal ball", "Objects", None, "crystal ball seeing glass fortune magic animated", (20, 12), [
        (None, None, "Violet glass on a brass claw stand. The mist inside turns once every eight seconds."),
    ]),
    "witch-candles": ("Melted candles", "Lighting", None, "candle wax flame cluster animated", (20, 14), [
        (None, None, "Five candles have run together into one pool of wax. Each flame flickers separately."),
    ]),
    "witch-hat": ("Witch’s hat", "Textiles", None, "hat felt buckle costume pointed", (22, 16), [
        (None, None, "Slumped purple felt with a brass buckle, a stitched patch and a sprig under the ribbon. The brim sits on Y = 0 and clears a 0.24 m post top."),
    ]),
    "witch-workbench": ("Alchemist’s workbench", "Furniture", None, "bench table desk alchemy drawers workshop", (24, 18), [
        (None, None, "A thick plank on turned legs with two green drawers and a low shelf. The stained top is 0.82 m high and 1.7 m long."),
    ]),
    "witch-broom": ("Birch besom", "Tools", None, "broom besom sweep twig handle magic", (18, 10), [
        ("standing", "Standing", "Birch twigs bound with ribbon to a crooked handle. Tip it about the foot to lean it on a wall."),
        ("sweeping", "Sweeping", "The broom sweeps by itself in a four second loop."),
    ]),
    "witch-pumpkin-lantern": ("Carved pumpkin lantern", "Lighting", None, "pumpkin jack-o-lantern halloween gourd carved", (12, 14), [
        ("lit", "Lit", "A hollow pumpkin with a crooked grin, cut right through its thick flesh. A green squash sits beside it. The face looks along +Z."),
        ("unlit", "Unlit", "The candle is out and the hollow is dark."),
    ]),
    "witch-lantern": ("Hanging witch light", "Lighting", None, "lantern hanging lamp chain glowing animated", (20, 6), [
        (None, None, "A violet cap over green glass, swinging on a short chain. The pivot is the hook."),
    ]),
    "witch-fence": ("Crooked picket fence", "Garden", None, "fence picket boundary garden", (22, 16), [
        ("whole", "Whole", "Uneven pickets between two capped posts. Set panels 2 m apart along X so they share a post."),
        ("gappy", "Missing a picket", "One picket has gone and another has snapped off."),
    ]),
    "witch-gate": ("Moonlit garden gate", "Garden", None, "gate arch entrance garden moon vine animated", (20, 10), [
        (None, None, "Two bent trunks meet over a gate that creaks on its hinge. A brass moon and herbs hang in the arch. Keep 1.2 m clear on +Z."),
    ]),
    "witch-signpost": ("Crooked signpost", "Signs & decor", None, "sign signpost direction arrow moon cat", (14, 10), [
        (None, None, "Three painted boards for the moon, the toadstools and the cat. Something small can perch at (0.03, 1.82, 0) m."),
    ]),
    "witch-clearing": ("Witch’s clearing", "Terrain", "Ground surfaces", "ground clearing forest path bog pond island", (15, 34), [
        (None, None, "A round clearing 17 m across, with a flagstone path, a glowing bog pool and a level plot for a house. The path enters on +Z. Place props with height(x, z) in builders/models/witch_ground.py."),
    ]),
    "witch-night": ("Moonlit witch wood", "Backdrops", "Landscapes", "backdrop sky night moon forest stars dome purple green", None, [
        (None, None, "A painted dome of violet sky, green afterglow, far hills and curling trees with a few watching eyes. It fits around a 17 m clearing. Faces look inwards, so the near side vanishes and you can orbit from outside. Keep the unlit material and turn off shadow casting."),
    ]),
}
LODS = {"witch-gloam-tree": {"violet": ["distant-violet"], "moss": ["distant-moss"]}}
STILL = {"position": [7.4, 7.0, 25.0], "target": [0.6, 3.3, -0.6], "fov": 28}
NIGHT_VIEW = {"position": [1.2, 1.2, 8], "target": [2.3, 4.7, -11], "fov": 40}

RECIPES = {
    "witch-hollow": ("Witch’s hollow", "Buildings", "scene house cottage forest night halloween cat cauldron alchemy animated", [
        ("hat-hut", "Hat hut", "Smoke curls from the hat hut while the cauldron froths, the broom sweeps and the cat keeps watch by the step. Orbit from any side. The backdrop opens towards the camera.", lambda: hollow("witch-hut"), STILL),
        ("hedge-cottage", "Hedge cottage", "The same garden around a quiet slate-roofed cottage.", lambda: hollow("witch-hedge-cottage"), STILL),
        ("stilt-cabin", "Stilt cabin", "A cabin on stilts, with the workbench set up in the dry space below.", lambda: hollow("witch-stilt-cabin"), STILL),
        ("open", "Without backdrop", "The hat hut and its garden without the painted night, ready for another sky.", lambda: hollow("witch-hut", False), {"azimuth": 17, "elevation": 20}),
    ]),
    "witch-stillroom": ("Alchemist’s bench", "Equipment", "alchemy potion laboratory still spellbook desk animated", [
        (None, None, "A copper still drips beside an open book of spells. Everything is a separate piece on the 0.82 m bench.", lambda: bench((0, 0, 0)), {"azimuth": 20, "elevation": 16}),
    ]),
}


def common(key, name, category, tags, description, source):
    return {
        "id": key,
        "name": name,
        "category": category,
        "origin": "original",
        "scale": "Metres, Y up.",
        "credit": CREDIT,
        "license": "CC0-1.0",
        "createdFor": "Model Kit",
        "source": source,
        "provenance": "Original procedural geometry, colours and motion by Claude for Model Kit. Uses shared Model Kit builders.",
        "description": description,
        "tags": list(dict.fromkeys(["witch", *tags.split(), "spooky", "fantasy", "low-poly", "stylized"])),
    }


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def model(dest, key):
    import witch_cottages
    import witch_familiars
    import witch_ground
    import witch_hut
    import witch_workshop
    import witchwood

    module = next(m for m in (witch_hut, witch_cottages, witch_familiars, witch_ground, witch_workshop, witchwood) if key in m.MODELS)
    name, category, section, tags, view, states = MODELS[key]
    info = {"kind": "model", **common(key, name, category, tags, states[0][2], f"builders/models/{module.__name__}.py")}
    if section:
        info["section"] = section
    info["preview"] = NIGHT_VIEW if view is None else {"azimuth": view[0], "elevation": view[1]}
    if states[0][0]:
        info["defaultState"] = states[0][0]
        info["states"] = []
        for state, label, text in states:
            row = {"id": state, "name": label, "description": text}
            if levels := LODS.get(key, {}).get(state):
                row["lods"] = levels
            info["states"].append(row)
    write(dest / key / "metadata.json", info)
    for index, (state, *_) in enumerate(states):
        path = dest / key / (f"states/{state}.glb" if index else "model.glb")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(module.MODELS[key][state]().glb(key))
        print(path)


def recipe(dest, key):
    name, category, tags, states = RECIPES[key]
    _, _, text, parts, view = states[0]
    info = {"kind": "recipe", **common(key, name, category, tags, text, "builders/models/witch_scenes.py"), "preview": view, "parts": parts()}
    info["credit"] = CREDIT + ". Individual models retain their credits."
    if states[0][0]:
        info["defaultState"] = states[0][0]
        info["states"] = [{"id": s, "name": label, "description": about, "preview": look, **({"parts": place()} if i else {})} for i, (s, label, about, place, look) in enumerate(states)]
    write(dest / key / "recipe.json", info)
    print(dest / key / "recipe.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    known = {**dict.fromkeys(MODELS, model), **dict.fromkeys(RECIPES, recipe)}
    if unknown := set(args.ids) - known.keys():
        parser.error("Choose from " + ", ".join(known) + ". Unknown: " + ", ".join(sorted(unknown)))
    for key in args.ids or known:
        known[key](args.output, key)


if __name__ == "__main__":
    main()

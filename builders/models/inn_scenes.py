"""Place the Undercooked wardrobe on the wooden innkeeper and furnish the inn."""

import argparse
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "builders/shared"), str(ROOT / "bin")]

from bounds import IDENTITY, multiply, transform
from inn_cast import OUTFITS, part_id
from revolving import split

MODELS = ROOT / "kit/originals"

# Name, subject, wood finish, azimuth, elevation and caption. Show the back
# first when the instrument, pack or tail carries the silhouette.
LOOKS = {
    "tavern-cook": ("Tavern cook", "cook", "birch", 28, 22,
                    "A copper saucepan, a mustard scarf and a striped apron tied in a bow."),
    "washing-up-diver": ("Washing-up diver", "diver", "birch", 24, 20,
                         "Brass diving gear and a pair of thick yellow mitts for the deep end of the sink."),
    "hungry-chest": ("Hungry chest", "backpack", "birch", 158, 21,
                     "The spare lunch has teeth. Play Snap to see the backpack bite."),
    "curtain-mage": ("Curtain mage", "mage", "maple", 22, 16,
                     "A pleated lampshade and a starry robe with the hem drawn up for running."),
    "snail": ("Snail", "snail", "maple", 133, 22,
              "Two feelers bob above a padded hood. A raised cream spiral winds around the shell."),
    "lute": ("Travelling lute player", "lute", "maple", -154, 19,
             "A plume curls over the beret and the lute swings on a shoulder strap."),
    "fried-egg": ("Fried egg", "egg", "birch", 28, 42,
                  "A runny yolk on top and two strings of sausages down the back."),
    "bread-ranger": ("Bread ranger", "baguette", "walnut", 149, 24,
                     "The quiver holds four baguettes. A red kerchief keeps the flour out."),
    "pot-lid-knight": ("Pot-lid knight", "knight", "birch", 26, 21,
                       "An upturned pot for a helmet, a lid for a shield and two spoons crossed behind."),
    "tuba": ("Tuba player", "tuba", "birch", -165, 19,
             "Three loops of brass and a flared bell balance on a padded sling."),
    "dragon": ("Kitchen dragon", "dragon", "birch", 43, 20,
               "Orange spines run over the hood and along a swinging green tail."),
    "spare-eyeball": ("Spare eyeball", "eye", "birch", 14, 29,
                      "Play Look to send the big amber eye searching around the room."),
    "doughnut": ("Iced doughnut", "doughnut", "maple", 25, 40,
                 "A knitted ring with pink icing and five woolly sprinkles."),
    "chimney-sweep": ("Chimney sweep", "brush", "oak", -32, 17,
                       "A high hat, a dark cape and a long twisted brush for the inn chimney."),
    "baby-kraken": ("Baby kraken", "kraken", "oak", 26, 14,
                    "A sleeping kraken trails six arms. Play Curl to see one tip stir."),
    "broom-valkyrie": ("Broom Valkyrie", "broom", "maple", 14, 22,
                       "A jelly mould with two winged brooms, spanning just over a metre."),
    "axolotl": ("Axolotl", "axolotl", "oak", 38, 21,
                "A pink hood with branching gills, a peach bib and a paddling tail."),
    "accordion": ("Accordion player", "accordion", "walnut", 159, 23,
                  "A striped boater sits above a little keyboard and red bellows that pump as the wearer walks."),
    "pea-pod": ("Pea pod", "pea", "walnut", 153, 48,
                "Three peas bounce in sequence along the opening in a green cap."),
    "washing-line": ("Washing line", "laundry", "maple", 162, 20,
                     "Two socks and a shirt dry on a cord strung between two poles."),
    "dragon-egg": ("Dragon egg", "hatchling", "walnut", -158, 31,
                   "A spotted egg cradled in a sling. Play Look to see who is hatching."),
    "hearth-rug-barbarian": ("Hearth-rug barbarian", "barbarian", "oak", -22, 18,
                             "Ladle horns rise over a pot lid and a shaggy fleece hangs from the shoulders."),
    "whale": ("Spouting whale", "whale", "maple", 39, 23,
              "A navy hood with a spout and forked tail, worn with an ivory belly panel."),
    "big-drum": ("Bass drummer", "drum", "oak", 153, 24,
                 "A plumed shako and a bass drum with a little cymbal that shakes with each step."),
    "fish": ("Knitted herring", "fish", "oak", -46, 30,
             "A blue knitted fish stretches between a round eye and a forked tail."),
}


def place(key, x=0, y=0, z=0, *, state=None, yaw=0, scale=1):
    part = {"id": key}
    if state:
        part["state"] = state
    if x or y or z:
        part["translation"] = [round(v, 7) for v in (x, y, z)]
    if yaw:
        a = math.radians(yaw) / 2
        part["rotation"] = [0, round(math.sin(a), 9), 0, round(math.cos(a), 9)]
    if scale != 1:
        part["scale"] = [scale] * 3
    return part


@lru_cache(maxsize=None)
def anchors(state):
    """Read socket transforms from the actual GLB, including the raised head in working poses."""
    src = "model.glb" if state == "birch" else f"states/{state}.glb"
    doc, _ = split((MODELS / "inn-player" / src).read_bytes())
    matrices = {}

    def visit(index, parent):
        node = doc["nodes"][index]
        world = multiply(parent, transform(node))
        matrices[node["name"]] = world
        for child in node.get("children", []):
            visit(child, world)

    for index in doc["scenes"][doc["scene"]]["nodes"]:
        visit(index, IDENTITY)
    return matrices


def dress(slug, x=0, z=0, *, pose=None, yaw=0):
    state = pose or LOOKS[slug][2]
    figure = place("inn-player", x, 0, z, state=state, yaw=yaw)
    parts = [figure]
    for make in OUTFITS[slug]:
        key = part_id(make)
        socket = json.loads((MODELS / key / "metadata.json").read_bytes())["socket"]
        matrix = multiply(transform(figure), anchors(state)[socket])
        if matrix[:12] == IDENTITY[:12]:
            parts.append(place(key, *matrix[12:15]))
        else:
            parts.append({"id": key, "matrix": [round(v, 9) for v in matrix]})
    return parts


def recipe(key, name, category, section, tags, view, caption, parts, *, scene=False):
    return dict(
        id="inn-" + key, name=name, kind="scene" if scene else "assembly",
        category=category, section=section, tags=tags.split(), materials=[], styles=["stylized"],
        origin="original", scale="Metres, Y up.",
        credit="Model Kit workshop. Individual models retain their credits.",
        license="CC0-1.0", createdFor="Undercooked · Dungeon tavern set",
        source="builders/models/inn_scenes.py",
        provenance="Arranged by Codex for Model Kit from its own models.",
        description=caption, preview=dict(azimuth=view[0], elevation=view[1]), parts=parts,
    )


def wardrobe():
    for slug, (name, tag, _, az, el, caption) in LOOKS.items():
        yield recipe("outfit-" + slug, name, "Characters", "Staff & guests",
                     "innkeeper costume " + tag, (az, el), caption, dress(slug))


def breakfast():
    """Place a still life on any flat surface, with the sword at the origin."""
    return [
        place("inn-butter-sword", yaw=-10),
        place("inn-helm-light", -0.593, 0, -0.241, state="lit", yaw=51),
        place("inn-tankard", 0.332, 0, -0.132, state="full", yaw=-32),
        place("inn-trencher", -0.512, 0, 0.187, state="clean", yaw=12),
        place("cook-bread", -0.512, 0.022, 0.187, state="burnt", yaw=-11),
        place("cook-cutlery", 0.403, 0, 0.22, yaw=-18),
    ]


def seats(x, z, settings, *, turn=0):
    """The tabletop stays one metre square. Use the 40 cm dishes for four covers."""
    parts = [place("inn-table", x, 0, z, yaw=turn)]
    for side, meal, guest in settings:
        yaw = side + turn
        dx, dz = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        chair = (x - 0.8 * dx, 0, z - 0.8 * dz)
        parts.append(place("inn-chair", *chair, yaw=yaw))
        if guest:
            parts.append(place("inn-" + guest, *chair, yaw=yaw, state="seated"))
        if not meal:
            continue
        px, pz = x - 0.29 * dx, z - 0.29 * dz
        plate = "inn-trencher" if meal == "dirty" else "cook-plate"
        state = "dirty" if meal == "dirty" else "clean"
        parts.append(place(plate, px, 0.75, pz, yaw=yaw - 180, state=state, scale=0.742))
        if meal == "soup":
            parts.extend([
                place("cook-bowl", px, 0.766324, pz, state="clean", scale=0.92008),
                place("cook-soup", px, 0.87243, pz, state="tomato", scale=0.92008),
            ])
        elif meal == "steak":
            parts.append(place("cook-steak", px, 0.766324, pz, state="medium", scale=0.742, yaw=turn - 20))
    return parts


def counter():
    return [
        place("inn-counter", -1, state="left"),
        place("inn-counter", state="run"),
        place("inn-counter", 1, state="right"),
    ]


def service():
    return [
        *counter(),
        *dress("tavern-cook", -0.55, -0.81, pose="worktop"),
        *dress("baby-kraken", 0.46, -0.81, pose="worktop"),
        place("inn-helm-light", -1.21, 0.90, -0.09, yaw=19, state="lit"),
        place("inn-tankard", -0.03, 0.90, 0.20, yaw=-27, state="full"),
        place("cook-service-bell", 1.17, 0.90, 0.15, yaw=15),
    ]


def hall(shift):
    open_for_business = shift != "empty"
    parts = [
        place("inn-floor", x, 0, z, state="flags" if z < 0 else "boards")
        for x in range(-4, 5) for z in range(-3, 4)
    ]
    rear = "plaster stone stone window doorway stone plaster window plaster".split()
    for x, wall in enumerate(rear, -4):
        parts.append(place("inn-wall", x, 0, -3.5, state=wall))
    for z in range(-3, 4):
        if z == 0:
            parts.append(place("inn-lintel", -4.5, 0, z, yaw=90))
            parts.extend(place("inn-post", -4.5, 0, edge) for edge in (-0.5, 0.5))
            continue
        wall = "window" if z in (-2, 1) else "stone"
        parts.append(place("inn-wall", -4.5, 0, z, state=wall, yaw=90))
    for x, z in ((-4.5, -3.5), (-4.5, 3.5), (4.5, -3.5)):
        parts.append(place("inn-post", x, 0, z))
    parts.extend([
        place("inn-pantry", -3, 0, -2.94, state="shut"),
        place("inn-wash", -2, 0, -2.94, state="suds" if open_for_business else "empty"),
        place("inn-prep", -1, 0, -2.94, state="clean"),
        place("inn-hearth", 1, 0, -2.94, state="lit" if open_for_business else "cold"),
        place("inn-hearth", 2, 0, -2.94, state="cold"),
        place("inn-pantry", 3, 0, -2.94, state="open"),
        place("inn-plate-rack", -3, 1.24, -3.44),
        place("inn-plate-rack", 2, 1.24, -3.44),
        place("inn-prep", -3, 0, -0.70, state="floured" if open_for_business else "clean", yaw=90),
        place("inn-pantry", 3, 0, 0.15, state="shut", yaw=-90),
    ])
    if open_for_business:
        parts.extend(service())
        parts.extend([
            place("cook-crate", 3, 0, -0.85, state="potato", yaw=-90),
            place("inn-dragon-kettle", 2, 0.925, -2.94, yaw=-146),
            place("cook-frying-pan", 1, 0.925, -2.94, yaw=-58),
            place("cook-pan-mushrooms", 1, 0.943, -2.94, yaw=-58, state="burnt"),
            place("cook-fire", 1, 0.943, -2.94, yaw=-58, state="small"),
            place("inn-butter-sword", -3, 0.90, -0.70, yaw=24),
        ])
        if shift == "last-orders":
            parts.extend(seats(-2.68, 2.04, [(0, "clean", "skeleton"), (90, "clean", "jelly-cube")], turn=-19))
            parts.extend(seats(0, 2.24, [(0, "clean", "ghost"), (180, "dirty", None)]))
            parts.extend(seats(2.82, 2.24, [(0, "clean", "gorgon"), (90, "steak", "chest-mimic")], turn=-22))
        else:
            parts.extend(seats(-2, 2, [(0, "steak", "chest-mimic"), (180, "dirty", None)]))
            parts.extend(seats(2, 2, [(0, "soup", "jelly-cube"), (180, "clean", None)]))
    else:
        parts.extend(counter())
        for x in (-2, 2):
            parts.extend(seats(x, 2, [(0, None, None), (180, None, None)]))
    return parts


def inn():
    yield recipe("breakfast", "The sword in the butter", "Kitchen", "Tableware", "breakfast toast sword",
                 (22, 26), "Burnt toast, a tankard of ale and a sword stuck fast in the butter. Play Wobble to try your luck.",
                 breakfast())
    yield recipe("table-for-four", "Dungeon table for four", "Furniture", "Tables", "table chair dinner",
                 (29, 32), "Four removable oak chairs and four 40 cm place settings on a one-metre table. "
                 "The mimic has steak, the jelly cube has soup and two guests have already left.",
                 seats(0, 0, [(0, "soup", "jelly-cube"), (90, "steak", "chest-mimic"),
                              (180, "dirty", None), (270, "dirty", None)]))
    yield recipe("service", "At the tavern pass", "Interiors", "Kitchens", "bar innkeeper counter",
                 (12, 16), "Two wooden innkeepers on the late shift, with a bell, a full tankard and a candle burning in a helmet.",
                 service(), scene=True)
    supper = "A mimic and a jelly cube wait for dinner. Neither cook has noticed the pan on fire behind the pass."
    tavern = recipe("tavern", "Undercooked tavern", "Interiors", "Kitchens", "tavern kitchen restaurant",
                    (23, 36), supper, hall("supper"), scene=True)
    tavern.update(defaultState="supper", states=[
        dict(id="supper", name="Supper rush", description=supper),
        dict(id="empty", name="Before opening", description="An empty dining room with a clear pass and cold stoves. "
             "The boards and flagstones follow a nine-by-seven grid.", parts=hall("empty")),
        dict(id="last-orders", name="Last orders", description="All five guests are here. The mimic got the last steak. "
             "Across the table, the gorgon has six hungry snakes to feed.", preview=dict(azimuth=23, elevation=30),
             parts=hall("last-orders")),
    ])
    yield tavern


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    for row in (*wardrobe(), *inn()):
        dst = args.output / row["id"] / "recipe.json"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(dst)


if __name__ == "__main__":
    main()

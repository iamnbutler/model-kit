"""Rebuild Undercooked characters and wearable parts into a separate directory."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "shared"))

import inn_cube
import inn_ghost
import inn_gorgon
import inn_mimic
import inn_outfits
import inn_outfits_two
import inn_outfits_three
import inn_outfits_four
import inn_skeleton
from inn_player import LOOKS, POSES, player
from inn_wear import apron, pan, scarf
from revolving import join, split

GUESTS = {
    "inn-chest-mimic": (inn_mimic.mimic, inn_mimic.STATES),
    "inn-jelly-cube": (inn_cube.cube, inn_cube.STATES),
    "inn-ghost": (inn_ghost.ghost, inn_ghost.STATES),
    "inn-skeleton": (inn_skeleton.skeleton, inn_skeleton.STATES),
    "inn-gorgon": (inn_gorgon.gorgon, inn_gorgon.STATES),
}
OUTFITS = {
    "tavern-cook": (pan, apron, scarf),
    **inn_outfits.OUTFITS,
    **inn_outfits_two.OUTFITS,
    **inn_outfits_three.OUTFITS,
    **inn_outfits_four.OUTFITS,
}


def part_id(make):
    return "inn-wear-" + ("saucepan" if make is pan else make.__name__)


PARTS = {part_id(make): make for pieces in OUTFITS.values() for make in pieces}


def build(key):
    """Yield (filename, GLB bytes) in catalog order, with the default first."""
    if key == "inn-player":
        figure = player()
        for look in LOOKS:
            yield "model" if look == "birch" else "states/" + look, figure.glb(key, look=look)
        figure.moods.update(POSES)
        for pose in POSES:
            yield "states/" + pose, figure.glb(key, pose)
    elif key in GUESTS:
        make, states = GUESTS[key]
        for state, (mood, _) in states.items():
            guest = make(state)
            if state == "seated":
                yield "model", guest.glb(key, mood)
                yield "states/seated-impatient", guest.glb(key, "cross")
            else:
                yield "states/" + state, guest.glb(key, mood)
    else:
        make = PARTS[key]
        data = make().glb(key)
        # Preserve the embedded notice on the original twenty-four outfit sets.
        if make not in OUTFITS["tavern-cook"]:
            doc, body = split(data)
            doc["asset"]["copyright"] = "CC0 1.0 · Dungeon tavern set"
            data = join(doc, body)
        yield "model", data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    keys = ["inn-player", *GUESTS, *PARTS]
    unknown = set(args.ids) - set(keys)
    if unknown:
        parser.error("Unknown: " + ", ".join(sorted(unknown)))
    for key in args.ids or keys:
        for path, data in build(key):
            out = args.output / key / (path + ".glb")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            print(out, len(data), flush=True)


if __name__ == "__main__":
    main()

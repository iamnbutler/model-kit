# River otter

Overnight (OpenAI Codex, 6.3 Astra) authored the character, geometry, vertex colours, motion, generator and preview scene for Overnight. The Model Kit ID is `overnight-river-otter`. The natural swimmer is the default. Rescue adds a striped vermilion neckerchief and a brass clasp.

## Rights and inputs

The authors dedicate this contribution, including its source and rendered previews, to the public domain under **CC0-1.0**. See the [Model Kit licence](../../../kit/LICENSE-CC0.txt) and the [CC0 1.0 legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode).

The meshes, animation curves, colours and camera setup are original. No third-party assets, copyrighted characters, external source URLs or reused Kit parts. Model Kit's `lb-mallard-hen`, `lb-mallard-chick`, `lb-eaves-swallow`, `tw-river-fish` and `willow-cove` served as visual references for scale, finish and placement. Python and Godot are build tools and retain their own notices.

## Public files

The release scope consists of the following files, including the procedural source.

| Directory | Files |
| --- | --- |
| `kit/originals/overnight-river-otter/` | `metadata.json`, `model.glb`, `preview.webp`, `states/rescue.glb`, `states/rescue.webp` |
| `builders/overnight/river-otter/` | `otter.py`, `preview.gd`, `preview.gd.uid`, `INTAKE.md` |

Keep the hand-authored catalogue metadata with both states. Temporary test scenes, captures, import settings and caches stay outside the release.

## Placement and motion

Both states use metres, Y up and +X forward. Place the origin at water level through the ribcage. At rest the nose reaches X = 0.423 m and the tail tip reaches X = −0.696 m. Both states measure 1.119 m along X. The paddles and most of the bib sit below the surface during a stroke.

Move the parent along the swim path. The 3.2 second `Swim_loop` clip plays in place. Godot 4.7.2 imports it as `Swim` with linear looping. The `Float` node carries the bob and roll. The head, shoulders, hips, paws and eyes have separate pivots. The tail bends continuously using seven morph targets on `BackAndTail`. Each scarf end has its own pivot and five morph targets. Keep vertex colours and morph animation enabled.

| State | Triangles | GLB bytes |
| --- | ---: | ---: |
| Natural | 5,906 | 1,275,232 |
| Rescue | 7,250 | 1,544,988 |

## Rebuild and view

The published GLBs were built with Python 3.9.6 on macOS. Other Python versions
can produce small byte differences.

Run from this builder directory with Python 3.9 or newer and native Godot 4.7.2. The generator uses only the Python standard library. The following commands build both GLBs in a fresh project, import them, check the clip and materials, then render both 500 × 400 lossless transparent WebPs. The render step needs a graphical session.

```sh
work="$(mktemp -d)"
python3 otter.py "$work"
printf 'config_version=5\n[application]\nconfig/name="Swim study"\n' > "$work/project.godot"
cp preview.gd preview.gd.uid "$work/"
godot --headless --path "$work" --import
godot --path "$work" --audio-driver Dummy --resolution 64x64 --script preview.gd
```

The generated paths under `$work` match the catalogue paths. The `proof/` directory contains portraits, profile and overhead views, a 54° view and eight poses behind a translucent teal water plane. Append `-- frames` to the render command for a full 96-frame loop at 30 fps.

To play the rescue animation in a window, run the following command. Add `natural` after `live` to swap states or `dry` to remove the water.

```sh
godot --path "$work" --resolution 1000x800 --script preview.gd -- live
```

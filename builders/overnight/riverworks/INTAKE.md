# Riverworks

Overnight (OpenAI Codex, 6.3 Astra) designed and built both models for Oxbow.
All meshes, finishes, animation, previews, metadata, authoring code and this note
are original work dedicated to the public domain under **CC0-1.0**. See the
[Model Kit licence](../../../kit/LICENSE-CC0.txt) and the [CC0 1.0 legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode).

The inputs are the measurements, profiles, colours and keyframes in this directory.
No Kit IDs were reused. No external assets, source URLs, copied code, textures,
scans or copyrighted characters are involved. The Kit mallards, Willow Cove, river
fish, lifebuoy, toy ferry and bronze bell served as visual checks for scale and
finish. The build needs no Kit checkout. Python, Godot and cwebp are separate
tools under their own licences. No tool binaries are included.

## Public scope

The CC0 release includes exactly the following files, relative to the repository root.
The metadata files are hand-authored. The images are native Godot renders.

```text
kit/originals/overnight-clockwork-pike/model.glb
kit/originals/overnight-clockwork-pike/metadata.json
kit/originals/overnight-clockwork-pike/preview.webp
kit/originals/overnight-bell-buoy/model.glb
kit/originals/overnight-bell-buoy/metadata.json
kit/originals/overnight-bell-buoy/preview.webp
kit/originals/overnight-bell-buoy/states/lit.glb
kit/originals/overnight-bell-buoy/states/lit.webp
builders/overnight/riverworks/INTAKE.md
builders/overnight/riverworks/build.py
builders/overnight/riverworks/lathe.py
builders/overnight/riverworks/pike.py
builders/overnight/riverworks/buoy.py
builders/overnight/riverworks/preview.gd
```

## Rebuild and inspect

The published GLBs were built with Python 3.9.6 on macOS. Other Python versions
can produce small byte differences.

Run from the directory containing this note. Python 3.9 or later builds the
three self-contained GLBs with its standard library. The output argument is the
parent directory for the two model IDs. An existing build there will be replaced.
The commands below write into a fresh temporary directory.

```sh
work=$(mktemp -d)
python3 -B build.py "$work/models"
python3 -B build.py "$work/models" --previews --inspect "$work/views"
python3 -B build.py "$work/models" --live
```

The last two commands require Godot 4.7.2 on PATH or an absolute executable path
via `--godot`. They import an isolated temporary project headlessly and render
using the native Mobile renderer and a display. The preview option also needs
`cwebp` on PATH for lossless 500 × 400 transparent WebPs. Inspect writes PNGs
including enlarged views, an orbit, bite and swing details, and 56° motion strips
at roughly 61 pixels per metre. Live playback runs once through both models and
the illuminated variant, then exits. These options leave the hand-authored
metadata untouched.

## Placement and motion

All coordinates are metres with +Y up and +X forward. The origin marks the
centre of the waterline. The materials use linear COLOR_0 with metallic and
roughness factors. No textures or additional resources are required.

A fresh Godot 4.7.2 import can leave the pike's Kiln enamel or the buoy's Waxed
wood uncoloured. Enable **Vertex Color → Use as Albedo** for those materials,
or set `vertex_color_use_as_albedo = true` as in [preview.gd](preview.gd).
The imported colours are already present in the GLBs.

- **overnight-clockwork-pike** measures 1.235 × 0.472 × 0.609 m in XYZ order
  at rest, including its fins and key. The belly reaches 0.091 m below water.
  Loop `swim` every 0.8 s for the two tail joints and winding key. In Godot set
  `Animation.LOOP_LINEAR` on that clip. Move the parent along +X. The separate
  `nip` clip opens at 0.15 s, snaps at 0.25 s and recovers at 0.5 s. For a
  sustained warning rotate Jaw by −9° and UpperJaw by +9° about their local Z
  axes. Neither pivot is keyed by the swim cycle.
- **overnight-bell-buoy** measures 0.846 × 0.937 × 0.846 m including the
  grab line, with 0.094 m below water. Both `day` and `lit` use the same pivot,
  meshes and 1.6 s `toll` clip. Bell swings around the axle under the beacon and
  Clapper swings within it. The lit lens uses emissive amber. Add a scene light
  separately if the glow should reach other objects.

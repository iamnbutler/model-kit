# Model Kit assets

Browse the [gallery](https://model-kit.nate.rip/) or open a `model.glb` directly. The models use metres with Y up. Keep their local origins when positioning them.

- `originals/<id>/` and `sourced/<id>/` contain a self-contained GLB, a `metadata.json` and a `preview.webp`. Outside inputs are listed with their credits and links.
- `recipes/<id>/recipe.json` places models by ID. For each part apply its matrix or its scale, rotation (quaternion XYZW) and translation. Repeated IDs are separate instances.
- The default state uses the top-level GLB or recipe `parts`. Other states have `states/<state>.glb` or their own `parts` in the recipe. Their stills are `states/<state>.webp`. A state's `lods` list gives its lighter versions in order.

See each entry’s JSON for author, source and license information. The [CC0 1.0 text](LICENSE-CC0.txt) accompanies entries marked `CC0-1.0`.

## Nature

### Join paths and waterways

The `lb-trail-*` and `lb-brook-*` terrain models, `lb-meadow-ground` and `lb-meadow-pond` occupy 4 × 4 m squares. Put the first pivot at the origin and space neighbouring pivots 4 m apart along X or Z. Rotate around Y in quarter turns. Each opening meets the centre of an edge. Match path to path and water to water. Level grass is at Y = 0 and water at Y = −0.14 m.

| Model | Connections before rotation |
| --- | --- |
| `lb-trail-straight`, `lb-trail-bend` | −Z to +Z |
| `lb-trail-turn`, `lb-brook-turn` | −Z to +X |
| `lb-trail-fork`, `lb-trail-crossroads` | −Z and both X edges. The crossroads also opens at +Z. |
| `lb-trail-end`, `lb-brook-spring` | One opening at +Z |
| `lb-brook-straight`, `lb-brook-bend`, `lb-brook-island`, `lb-brook-pool` | Flow from −Z to +Z |
| `lb-brook-merge` | Tributaries from −Z and −X flow out at +Z |
| `lb-brook-crossing` | Water from −Z to +Z, trail along X |
| `lb-trail-rise`, `lb-brook-rapids`, `lb-brook-falls` | −Z to +Z. Raise the neighbour at −Z by 1 m for the rise and rapids, 2 m for the falls. |
| `lb-meadow-ground`, `lb-meadow-pond` | Grass on all sides |

For a three-tile cascade, put a spring at `[0, 2, -4]`, the falls at `[0, 0, 0]` and a pool at `[0, 0, 4]`. Use `flow` for moving water or `ice` for winter. [Walk to the spring](recipes/lb-brook-walk/recipe.json) joins four tiles and pairs an earth trail with a bridge, paving with a ford, or snow with ice.

### Mix flowers on one plant

[Meadow wildflowers](originals/lb-meadow-spray/metadata.json) keeps its stems and leaves fixed. For different blooms on each stem, copy [Mixed wildflowers](recipes/lb-mixed-wildflowers/recipe.json). Leave the first part on `bare` and change the `state` of each `lb-wildflower-head` independently to `cosmos`, `daisy`, `chicory`, `susan` or `spent`. Keep the three placements. A detached head has its pivot at the base of the flower, with +Y pointing out along the stem.

### Change the season

Keep each tree's transform when switching states. [Orchard year](recipes/lb-orchard-year/recipe.json) follows one crabapple from blossom to fruit and winter snow. [Forest return](recipes/lb-forest-return/recipe.json) keeps the same mature trunks through fire and regrowth. Where a state lists `lods`, take the lighter version from that list to keep the same foliage.

### Frame a mountain backdrop

[Alpine pass](recipes/lb-alpine-pass/recipe.json) pairs a 360° [sky](originals/lb-alpine-sky/metadata.json) with [four mountain ridges](originals/lb-alpine-ranges/metadata.json). Switch both parts together using `spring`, `summer`, `autumn` or `winter`. The textures include the light and haze. Use the unlit materials and disable shadow casting on the sky.

For the gallery view, place the camera at `[0, 5.68, 69.9]` and aim at `[0, 19.8, -10.1]` with a 26° vertical field of view. Set the far clip beyond 288 m. If the camera moves, keep the sky centred on it and leave the ridges fixed. Their pivot is at the foot of the nearest hill and the peaks extend towards −Z.

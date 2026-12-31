# Model Kit assets

Browse the [gallery](https://model-kit.nate.rip/) or open a `model.glb` directly. The models use metres with Y up. Keep their local origins when positioning them.

- `originals/<id>/` and `sourced/<id>/` contain a self-contained GLB, a `metadata.json` and a `preview.webp`. Outside inputs are listed with their credits and links.
- `recipes/<id>/recipe.json` places models by ID. A recipe with `kind` set to `assembly` builds one reusable unit, such as a stocked shelf. A `scene` stages a place, activity or still life. For each part apply its matrix or its scale, rotation (quaternion XYZW) and translation. Repeated IDs are separate instances.
- The default state uses the top-level GLB or recipe `parts`. Other states have `states/<state>.glb` or their own `parts` in the recipe. Their stills are `states/<state>.webp`. A state's `lods` list gives its lighter versions in order.

Browse by `kind`, `category` and `section`. Each entry has one to three subject `tags`. Optional `materials` and `styles` describe appearance. For example, the houseboat has the tags `boat` and `narrowboat`, with `wood`, `brass` and `fabric` under materials. GLB material counts describe rendering resources.

See each entry’s JSON for author, source and license information. The [CC0 1.0 text](LICENSE-CC0.txt) accompanies entries marked `CC0-1.0`.

## Materials

The [material viewer](https://model-kit.nate.rip/?category=Materials) wraps a surface around a sphere or cube for comparison. Choose **Flat** to see the swatch face on. The GLB contains one repeat at the authored size. Use **Texture maps** to download individual images from the current state. Read the GLB's material factors and UVs when applying them. In packed maps, red carries occlusion when present, green carries roughness and blue carries metallic.

### Fabric patterns

Each swatch is one repeat centred on XZ, with the front facing up. U runs toward +X and V toward +Z. Repeat both axes for all-over fabrics. For a border or edging, repeat U and clamp V to each edge at every mip level. Use the straight alpha on lace and sheers as thread coverage.

The [flat maps and generator](https://github.com/iamnbutler/model-kit/tree/main/builders/fabrics) are available separately. Each swatch’s `references` links to its original PNGs and `pattern.json` with dimensions, directions and channel meanings.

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

## Backdrops

Pick a **sky** and a **landscape**. Every one shares the eye point of [Alpine pass](recipes/lb-alpine-pass/recipe.json), so any pair fits together.

- Put the camera at `[0, 5.68, 69.9]`, facing −Z, with a far clip beyond 288 m.
- Centre the sky on the camera and keep it there if the camera moves. Leave the landscape at the origin.
- Turn off shadow casting for both. Their materials are unlit, with the light and haze already in the textures.

| Scene | Sky | Landscape |
| --- | --- | --- |
| [Morning in the fir valley](recipes/lb-valley-morning/recipe.json) | `lb-fair-sky` | `lb-fir-valley` |
| [Dusk over the harbour](recipes/lb-harbour-dusk/recipe.json) | `lb-evening-sky` | `lb-harbour-town` |
| [Dawn at the red canyon](recipes/lb-canyon-dawn/recipe.json) | `lb-dawn-sky` | `lb-red-canyon` |

To change a pairing, edit the `id` of the sky in the recipe. The landscapes are in daylight, apart from `lb-harbour-town` at dusk.

The land is a set of layers that slide past each other as the camera moves. Keep the camera near its starting height and within about 10° either side of the initial view. For Sea cliffs, keep within 5°. Further round, thin gaps can show between the rocks. Your own models go between the camera and Z = 0. For water, aim a little lower than for hills to see the reflections. Each entry’s `preview` has its camera.

[Alpine pass](recipes/lb-alpine-pass/recipe.json) also changes with the season. Switch its [sky](originals/lb-alpine-sky/metadata.json) and [ridges](originals/lb-alpine-ranges/metadata.json) together using `spring`, `summer`, `autumn` or `winter`.

## Terrain

The five Terrain sections share the [Nature grid](#join-paths-and-waterways). For square tiles, the pivot is at the centre in plan, at the height of the lower bank. Place adjacent centres half the sum of their widths apart along X or Z. Use 4 m for two small tiles, 8 m for two large tiles, and 6 m for a small tile centred on a large opening. Turn pieces in 90° steps around Y. Grass is at Y = 0 and open water at Y = −0.14 m.

### Run a brook downhill

For a spring feeding a waterfall and a lake, place `lb-brook-spring` at `[0, 4, -6]`, `lb-high-falls` at `[0, 0, 0]`, `lb-brook-mouth` at `[0, 0, 6]` and `lb-open-water` at `[0, 0, 10]`. Change all four from `flow` to `ice` for winter. Keep their positions.

All five large river tiles are 8 m squares. Water enters at −Z and leaves at +Z. You can place two 4 m slopes along either X edge. Use the heights in the last two columns for their pivots.

| River | Raise the upstream brook by | Rear slope at Z = −2 m | Front slope at Z = +2 m |
| --- | ---: | --- | --- |
| `lb-high-falls` | 4 m | Bluff at Y = 2 | Bluff at Y = 0 |
| `lb-stair-cascade` | 3 m | Bluff at Y = 1 | Moor at Y = 0 |
| `lb-boulder-run` | 2 m | Moor at Y = 1 | Moor at Y = 0 |
| `lb-plunge-basin`, `lb-oxbow-bend` | 0 m | Level at Y = 0 | Level at Y = 0 |

Use `lb-moor-rise` or `lb-scree-fan` for a moor slope. Use `lb-bluff-wall`, `lb-bluff-ledge` or `lb-basalt-steps` for a bluff. [Valley crossing](recipes/lb-valley-crossing/recipe.json) joins the one-metre rise to a trail and brook. [Falls in the bluff](recipes/lb-split-bluff/recipe.json) does the same with the two-metre falls.

### Turn a slope or follow a ridge

The high corner of `lb-hill-spur` and `lb-bluff-turn` lies at −X, −Z. Their inside corners, `lb-hill-hollow` and `lb-bluff-recess`, have two high edges at −X and −Z. The one-metre and two-metre pieces form separate sets.

Join `lb-wind-ridge` and `lb-shepherd-pass` along X, 8 m apart. The high end of `lb-ridge-end` faces −X. Turn it 180° to close the left end as in [Through the high pass](recipes/lb-long-pass/recipe.json). A 4 m trail meets the middle of either Z edge of the pass or `lb-sandstone-defile`.

### Close a lake

Straight shores face open water on +Z. Join their half-wet X edges side by side. On −Z, `lb-brook-mouth` accepts the brook and `lb-landing-beach` accepts the earth trail. [Trail to the lake](recipes/lb-brook-landing/recipe.json) shows both connections.

Turn `lb-shore-cove` with its wet corner (+X, +Z) towards the lake. Turn `lb-shore-point` with its dry corner (−X, −Z) towards land. Use `lb-open-water`, `lb-lake-skerry`, `lb-lake-sandbar` or `lb-beaver-lodge` for a square surrounded by water. [Beaver lake](recipes/lb-beaver-lake/recipe.json) closes a 12 × 12 m basin.

### Place a freestanding piece

The two caves, painted butte, wind-carved shelter and snowbank have ground pivots and free outlines. Overlap their feet with the terrain. [Under the mountain](recipes/lb-crag-road/recipe.json) sinks the arch floor 55 mm below bank level so the trail continues through a clear 2 m wide, 2.3 m high lane.

## Witch’s hollow

[Witch’s hollow](recipes/witch-hollow/recipe.json) sets a house in a [round clearing](originals/witch-clearing/metadata.json) inside a [painted night](originals/witch-night/metadata.json). Choose the hat hut, hedge cottage or stilt cabin, or take the `open` state to use your own sky.

- Centre the clearing and backdrop on the same origin. The backdrop faces inwards, so its near side disappears from outside. Leave it unlit and turn off its shadows.
- Put `witch-hut` or `witch-hedge-cottage` at `[-0.15, 0.24, -1.75]`. Both doors meet the path and both workshop floors are 0.18 m above the pivot. `witch-stilt-cabin` goes at `[0.15, 0.19, -1.65]`, with the bench on the turf below.
- Pieces for the [alchemist’s bench](recipes/witch-stillroom/recipe.json) sit at Y = 0.822 m on the bench, or 0.223 m on its low shelf.
- Hang `witch-lantern` from the big curl of `witch-crooked-tree` at `[1.10, 3.48, 0.06]`. `witch-hat` fits over a fence post at Y = 1.03 m.

## Cooking game

[Restaurants on the grid](recipes/cook-restaurant/recipe.json) shows five finished rooms. [Cooking breakfast](recipes/cook-breakfast-steps/recipe.json) follows avocado toast, scrambled eggs, mushrooms and orange juice from crate to plate. Search for “cooking game” to list every part.

### Set out a kitchen

- Tiles are 1 m. Counters, hobs, sinks, crates and the other stations fill one tile with the front facing +Z. `cook-pizza-oven` takes 2 × 2. Worktops are level at Y = 0.9 m and meet edge to edge.
- Walls are 1 m long, 2.2 m high and centred on the tile edge, so the wall face is 0.06 m from it. Turn a side wall 90°. Cover each corner with `cook-wall-post`. Put `cook-kitchen-door` or `cook-front-door` at the pivot of `cook-wall-door`.
- `cook-floor-tile` has its top at Y = 0. Every pattern joins on all four sides.
- On `cook-pass` and `cook-wall-hatch` the cooks stand on the −Z side.
- Counters, bar counters and passes share the finishes teal, olive, cherry, navy and walnut. Walls, chairs, lamps and rugs come in trattoria, diner, noodle and harbour.

### Put one thing on another

Many models have a `top` node, an empty that marks where the next thing rests. A counter’s is 0.9 m up, the pan stand on `cook-hob` 0.925 m and the well of `cook-plate` 0.022 m. Stack a burger the same way, each layer at the `top` of the last. Food, cookware and tableware are about twice life size, so they read from above. Leave them at scale 1.

- `grip` is where a hand holds a tool. `cook-chef` has `hands` for a carried plate, `tool` in the right hand and `bubble` above the head.
- Dining tables have `plate-front`, `drink-front`, `plate-back` and `drink-back`. Chairs have `seat`.
- A fill such as `cook-soup` sits at the bowl’s `top`. Scale it by 1.2 for the noodle bowl and 1.36 for the stockpot.

### Cook, chop and wash

States of one ID share a pivot, so a change of state is a swap in place. Food goes from `raw` to `cooked` to `burnt`, produce from `whole` to `sliced` or `chopped`, and crockery from `clean` to `dirty`. The sliced state of a vegetable is one flat layer, sized for a burger.

The staff and guests have no skeleton. Hands, feet, head and body are separate nodes with looping clips, such as Walk, Carry, Chop and Sit. Stand a cook 0.8 m from the middle of a counter.

## Beckford

In [Beckford old town](recipes/beck-old-town/recipe.json), +X runs uphill across the bridge. Y = 0 is the waterline. A building sits on the centre of its plot with the front facing +Z. To turn a house towards +X, use the quaternion `[0, 0.70710678, 0, 0.70710678]`.

### Follow a street

- [Lantern Hill](recipes/beck-lantern-hill/recipe.json) climbs 2.5 m in four sections. Place the first `beck-cobble-lane/rise` at the height of the lower end. Advance 5 m along X and 0.625 m along Y for each repeat. Put a `beck-street-bank` at each lane origin, in order from `first` to `fourth`.
- Centre the matching `beck-flag-pavement` on Z +3.125 m and its `-far` counterpart on Z −3.125 m. Both are 10 cm above the road. The `-distant` suffix selects a lighter mesh on the same side.
- [Mercers’ Bend](recipes/beck-mercers-bend/recipe.json) uses `beck-dogleg/right` followed by `left`. Offset both centres by +0.625 m in Z to meet a straight lane on either end. Add `beck-shop-flags` on Z ±4.375 m to keep the shopfronts straight.
- [Sparrow Hill](recipes/beck-sparrow-hill/recipe.json) climbs 1.25 m over 25 m. Set `beck-pebble-rise` sections `first` to `fourth` in order, advancing 6.25 m in X and 0.3125 m in Y. The flints and gutters follow the bends. Centre the matching `beck-wayside-plot` on Z ±6.875 m, with its top 0.25625 m above the low end of that section. Put each shop at the height of the plot.
- In the elm court, two `beck-flint-screen` walls and a `beck-yard-wicket` gate fill a 6.25 m frontage. Leave 1 m clear on the +Z side of the moving gate. For an alley between plots, use `step` at the higher level with the lower plot on the −X side.
- [Rose Steps](recipes/beck-rose-steps/recipe.json) climbs from the garden to the quay on two flights. Place the second flight 2.5 m along X and 1.25 m higher. Each `beck-iron-railing/stair` shares the flight’s X and Y.

### Cross the river

- [Bridge End](recipes/beck-bridge-end/recipe.json) uses 15 m wide `beck-river` tiles on 5 m centres along Z. Use `bridge-shadow` beneath the crossing. At Y = 0, centre the two `beck-bridge-bay` pieces at X ±3.75 m, then place `beck-cutwater` between them. The deck ends meet the tops of the quay walls at Y = 2.5 m.
- Point the +Z face of each `beck-quay-wall` towards the water, 7.5 m to either side of the channel centre. The [boat hire landing](recipes/beck-boat-hire/recipe.json) fits at the same origin as the quay steps. Put the skiff’s origin on the waterline.
- [Maltings Walk](recipes/beck-maltings-walk/recipe.json) uses a 5 m `reach` and a timber footbridge. Centre the bridge on the water, set the two `beck-towpath-bank/abutment` faces at X ±2.5 m and turn +Z towards the river. The paths and bridge ends meet at Y = 0.625 m.

# Edit a model or recipe

The kit and viewer work without these tools. For an editable entry, follow
the `source` field in its `metadata.json` or `recipe.json` to the Python
file under [models/](models/). Its `make(add)` function lists the IDs and
states it supplies. Some builders use other parts from the checkout.

The [fabric generator](fabrics/) builds the Thimblewick patterns as flat
PNG maps and physical swatches. It also works independently of the model exporter.

## Set up Python 3.12 from the repository root

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python3 -m pip install numpy scipy Pillow embreex 'shapely>=2.1' trimesh
```

## Try a less glossy knocker

Change `rough=.338` to `rough=.55` in [brass.py](models/brass.py). Run
the exporter with the same ID you use in the viewer.

```sh
python3 builders/export.py lb-door-ring -o _work/knocker
```

Open `_work/knocker/model.glb` for the still version or `states/rap.glb`
for the motion. The export includes `metadata.json` with the original
credits. A recipe ID produces `recipe.json` with editable placements.
Use a new directory outside `kit/` each time. Previews are separate.

Simulated cloth also needs a C++17 compiler named `c++`. The builder
compiles [drape.cpp](shared/drape.cpp) in a temporary directory.

## Edit a Thimblewick exterior

The five buildings listed in [thimblewick.py](models/thimblewick.py)
keep Thimblewick as their source. Use the file's own command to rebuild
one building and its levels of detail in a new directory.

```sh
python builders/models/thimblewick.py -o _work/houses tw-forest-cottage
```

The GLBs appear under `_work/houses/tw-forest-cottage/`. The roofs,
timber frames, windows and planting boxes are shared functions. Build a
wall facing +Z, then use `elevation` to place it on another side.

## Rebuild cottages, shops and terraces

Use [exteriors.py](models/exteriors.py) for the eight cottages in
[cottages.py](models/cottages.py), the shops and town hall in
[shops.py](models/shops.py), the Minebound houses in
[crofts.py](models/crofts.py), the harbour buildings in
[coast.py](models/coast.py) or the riverside terraces in
[rows.py](models/rows.py). Pass one or more IDs. The command
writes the GLBs under the selected directory, one folder per ID.

```sh
python builders/models/exteriors.py -o _work/village tw-blue-gable-cottage tw-potters-cottage
```

Terraces face +Z. Use `start` at the left end of a street and `end`
at the right, as seen from the front. The lantern and paired shutters
face the lane. Each end has its own distant version, at the same pivot.

[Streets](models/streets.py) adds round doors, striped blinds, pottery and
log racks to the Thimblewick parts above. A roof profile runs from eave
to ridge. Pass it to `pitched`, `rake` and `flashing` so the plaster,
bargeboards and chimney skirt follow the same roof.

## Rebuild a glasshouse, windmill or observatory

[Conservatory](models/conservatory.py) fits the panes to the iron ribs of
the barrel roof. [Millwright](models/millwright.py) sets out a tapered
tower and turning linen sails. [Observatory](models/observatory.py)
uses the same offset axis for the dome and the moving orrery.

```sh
python3 builders/models/exteriors.py -o _work/towers canvas-sail-windmill tw-copper-dome-observatory
```

## Rebuild the timber watermill

[Watermill](models/watermill.py) reads the original Thimblewick meshes
from commit `12861988` in the local Git history. Use a checkout that
includes that commit. The two exported GLBs are self-contained.

```sh
python3 builders/models/exteriors.py -o _work/bank tw-timber-watermill
```

`sheet` projects the original grain, colours and bevel normals onto the
four pitches. `cover` follows the curved eaves and steps each row of
shingles on the near model. `rotor` keeps the paddles in shaft space.

## Fit the open or enclosed mill to the race

[Gearhouse](models/gearhouse.py) uses the same local history through
[millstock](shared/millstock.py). Both states share the origin of
`mill-race-bank` and `mill-race-water`. The wheel turns about Z at
X = 0.930 m, Y = 1.470 m. The loft floor sits at Y = 3.650 m.

```sh
python3 builders/models/exteriors.py -o _work/race stone-loft-frame
```

The default `cutaway` leaves room to inspect the shafts. Set `mill-gable`
at (−0.460, 1.811, −2.180) m to cover its trusses. The `exterior` state
already has a roof. [Milltiles](models/milltiles.py) samples the matching
gable's shingles and extends the right pitch over the running stone.

## Rebuild a shop or lodging

[Stores](models/stores.py) sets the street wall at Z = 0 for the bakery,
corner store and three lodgings on 6.48 m plots. [Shoproom](models/shoproom.py)
builds the smaller shop with a removable roof. Each ID exports a single
model with its original levels of detail. Use the standard exporter.

```sh
python3 builders/export.py lb-bakery -o _work/bakery
```

The original part placements are still available through
[bakery.shop](models/bakery.py), [lodgings.row and flight](models/lodgings.py),
[square.lower, high, roofline, mask and wares](models/square.py) and
[hipcot.shell](models/hipcot.py).

## Rebuild the waterfront

`coast-baths` is a single model. Its upper node uses the same lodging
as `coast-pensione`, with lighter joinery to leave room for the arcade.
The promenade is at Y = 0 and the rooms start at Y = 3.66 m.
The [original plan](plans/coast-baths.json) keeps the individual part
IDs and their placements for anyone assembling the quay by hand.

```sh
python builders/models/exteriors.py -o _work/waterfront coast-baths coast-belfry
```

## Edit a planting or terrain tile

[Wildflowers](models/wildflowers.py) defines three stem tips in `SOCKETS`.
Each gives the position, outward direction and flower radius in metres.
[Plantings](models/plantings.py) uses the same tips for `mixed_heads`.
It turns each detached flower's +Y axis to the stem direction and scales
its 55 mm radius to fit. When moving a tip, export both the stems and the
arrangement.

```sh
python3 builders/export.py lb-meadow-spray -o _work/stems
python3 builders/export.py lb-mixed-wildflowers -o _work/flowers
```

[Trails](models/trails.py) and [brooks](models/brooks.py) share the edge
profiles in [wildground.py](shared/wildground.py). Use `Tile.surface(x, z)`
for the actual mesh height under a placed object. See
[waterside.py](models/waterside.py) for a crossing and waterfall, and the
[placement guide](../kit/README.md#nature) for connection directions.

[Terrain](../kit/README.md#terrain) uses the same 10 cm spacing at the
edges of 4 m and 8 m squares. [Land](shared/landform.py) triangulates
the interior independently. Use `land.surface(x, z)` to place a root on
the resulting triangles. The [example scenes](models/terrainplots.py)
show how to keep the same placements across seasons.

```sh
python3 builders/export.py lb-high-falls -o _work/high-falls
python3 builders/export.py lb-larch-falls -o _work/larch-falls
```

## Rebuild food, hats, animals and other props

[Props](models/props.py) rebuilds [food](models/larder.py),
[baking](models/bakes.py), [crockery](models/crockery.py),
[hats and thread](models/millinery.py), [animals and figures](models/menagerie.py),
[trees and hedges](models/canopy.py), [garden plants](models/potting_bench.py),
[lamps and brass](models/brassware.py), [woodwork and cloth](models/turnery.py)
and [harbour and camp gear](models/quayside.py).

[Turned](shared/turned.py) makes smooth round forms with painted bands and
marks. `Soft(soft=48)` shades bends below 48° smoothly and keeps sharper
edges crisp. [Boards](shared/boards.py) adds bevelled timber with the
building sheet's grain.

```sh
python builders/models/props.py -o _work/pantry tw-berry-jam mb-fluted-pumpkin
```

## Edit World Kit models

The [chapel plot](../kit/recipes/wk-chapel-yard/recipe.json) uses pieces
from [parish.py](models/parish.py) with the kit's yews, turf and flowers.
The wall and paving snap to 2.5 m centres. The bell tower uses a 7 m base,
6 m intermediate stages and a separate belfry. The small boats float at
Y = −0.30 m.

[Camp in the pines](../kit/recipes/wk-campsite/recipe.json) uses
[encampment.py](models/encampment.py) for its tents, provisions and clearing.
The tents face −Z. The hearth and oven have lit and cold states.
The clearing spans four 4 m tiles per side with the path on the +Z edge.

```sh
python builders/models/worldkit.py -o _work/camp wk-ridge-tent wk-camp-hearth
python builders/models/worldkit.py -o _work/parish wk-parish-chapel wk-lychgate
python builders/models/watchtowers.py -o _work/towers wk-slender-bell-tower
python builders/models/shipwright.py -o _work/boats
```

## Build a town or village

The post office and other [town buildings](models/town_life.py) share
[woodwork and roof finishes](models/town_finish.py).
Ten buildings also have [weathered states](models/town_weather.py).
Building one of these writes the intact `model.glb` and the alternatives in
`states/` at the same origin. In the gallery, search for `state:neglected`,
`state:derelict`, `state:ruined` or `state:overgrown` to preview a condition.
Use `python3 bin/models states town-post-office` to see an example.

The World Kit houses and halls use
[village.py](models/village.py). For a connected row, place the start,
middle and end houses from left to right at 7.5 m intervals along X.
The [terrace recipe](../kit/recipes/wk-terrace-row/recipe.json) shows
the full row and a lighter version.

```sh
python builders/models/town_life.py -o _work/town town-post-office town-train-station
python builders/models/village.py -o _work/village wk-terrace-house wk-market-hall
```

## Build a street in Beckford

[Beckford old town](../kit/recipes/beck-old-town/recipe.json) joins a
sloping street to a bridge and a market. The [placement guide](../kit/README.md#beckford)
gives the heights and the directions the pieces face. Each command takes a
new output folder and an optional list of IDs.

```sh
python builders/models/beck_houses.py -o _work/shops beck-lattice-shop beck-river-inn
python builders/models/beck_streets.py -o _work/paving beck-cobble-lane beck-flag-pavement
python builders/models/beck_river.py -o _work/crossing beck-twin-arches beck-bridge-bay beck-cutwater
python builders/models/beck_plots.py -o _work/plots beck-hill-plot beck-square-elm
python builders/models/beck_furniture.py -o _work/street-furniture beck-kingfisher-fountain
python builders/models/beck_close.py -o _work/garden beck-pebble-rise beck-yard-wicket beck-raised-bed
python builders/models/beck_scenes.py -o _work/district beck-old-town beck-sparrow-hill
```

Change the coordinates in [beck_scenes.py](models/beck_scenes.py) to
rearrange a block. It reads each model’s `lods` in the local kit and
writes two plans using the same placements. The distant plan keeps the
original part wherever the selected state has no lighter version.

The [hillside shops](models/beck_houses_close.py) share the house builder.
To edit the moving gate or the flowers, see [beck_court.py](models/beck_court.py).
The four sections of [Sparrow Hill](../kit/recipes/beck-sparrow-hill/recipe.json)
share a pebble pattern. If you change its layout in [beck_close.py](models/beck_close.py),
export all four sections together.

## Build the witch’s hollow

[witch_scenes.py](models/witch_scenes.py) exports the set, its metadata and both
recipes. Pass IDs to rebuild only some of them. Previews are separate.

```sh
python builders/models/witch_scenes.py -o _work/witches witch-hut witch-black-cat
```

[witch_hut.py](models/witch_hut.py) sets out the walls square and leans the
finished house with `warp`. The [quieter homes](models/witch_cottages.py) use the
same steps. `height(x, z)` in [witch_ground.py](models/witch_ground.py) gives the
turf under each prop. Change the placements in `garden` and `woods`.

[softform.py](shared/softform.py) shapes the animals, felt and glass. `blob`
blends balls and limbs into one skin, `tube` and `sheet` make tails and wings, and
`soften` smooths a faceted mesh while keeping its sharp edges.

## Build the cooking game set

[cook.py](models/cook.py) exports the counters, food, tools, rooms and staff
with their metadata, and the recipes in [cook_scenes.py](models/cook_scenes.py).
Pass IDs to rebuild only some of them. Previews are separate.

```sh
python builders/models/cook.py -o _work/cook cook-patty cook-hob cook-burger
```

Each builder registers its model and states with `@entry`. Pick a file by what
you want to change, such as [cook_stations.py](models/cook_stations.py) for the
hob or [cook_bakes.py](models/cook_bakes.py) for the buns. Shared colours and
timber are in [cook_paint.py](models/cook_paint.py). Slices, heaps and leaves
are in [cook_shapes.py](models/cook_shapes.py).

[handpaint.py](shared/handpaint.py) paints a small texture onto simple forms. A
`Piece` collects boxes, turned shapes, tubes and sheets, each with a paint
function that receives every texel's position. Use `joint` for a moving part,
`clip` for its motion, and `socket` for the empty node where the next part goes.

To rearrange a restaurant, edit the room functions in cook_scenes.py. `put`
places one model and `moved` carries a group.

## Build the dungeon tavern

[inn.py](models/inn.py) exports one folder per model with its GLBs and metadata.
Omit the IDs to build the full set. Render previews separately.

```sh
python3 builders/models/inn.py -o _work/inn-export inn-counter inn-hearth inn-pantry
```

The stations fit a 1 m grid. Place `inn-counter` sections along X with the
cook on −Z and guests on +Z. The other stations face the cook on +Z.
The `top` socket matches the equivalent cooking station. For the pass the
equivalent is `cook-counter`. Fit chairs to the table's `chair-front` and
`chair-back` floor sockets and use the matching plate and drink sockets.

[inn_finish.py](models/inn_finish.py) supplies the painted wood, stone and
metal. [inn_keeping.py](models/inn_keeping.py) contains the moving shutter,
pump and table settings. Run [test_inn.py](../tests/test_inn.py) with
`python3 -m unittest discover -s tests -p test_inn.py` after adjusting a
work surface, pivot or animation.

Rebuild the [Undercooked](../kit/UNDERCOOKED.md) characters and loose clothing
with [inn_cast.py](models/inn_cast.py). Pass model IDs after the directory to
limit the export. This writes GLBs only. Keep the descriptive metadata and
previews with each model. Run [test_guests.py](../tests/test_guests.py) after
changing a guest's clips. [inn_scenes.py](models/inn_scenes.py) reads sockets
from the models in `kit/` and writes the outfit, furniture and room recipes.

```sh
python3 builders/models/inn_cast.py -o _work/inn-cast
python3 builders/models/inn_scenes.py -o _work/inn-scenes
```

To rebuild the optional [player rig](inn_rig/rig.py), put Blender 5.3 on
your path and choose a new output directory. The exporter reads the birch
innkeeper and scarf from the Kit, writes the poses and paint maps, then
reopens the Blender and FBX files to check their mesh and UV coordinates.

```sh
python3 builders/inn_rig/rig.py -o _work/inn-rig
```

## Build towers and ships

For the tower stages and wall joints, see [towerworks.py](models/towerworks.py)
and [walltowers.py](models/walltowers.py). The ship builder
[maritime.py](models/maritime.py) takes the World Kit 1.7.0 export folder
with the original [boat GLBs](https://world-kit.iamnbutler.workers.dev/c/boats)
in their family subfolders.

## Edit a backdrop

[Vistas](models/vistas.py) lists the landscapes and the scenes that pair them with a sky. Each landscape is a
short file such as [vista_castle.py](models/vista_castle.py): it shapes the ground, places kit models by ID and sets
the sun and the mist. Rendering needs Blender 5 on your path and a C++17 compiler named `c++`. Allow a few minutes.

```sh
python3 builders/export.py lb-castle-ridge -o _work/castle
```

[Scenes](shared/vistascene.py) are split by distance. Blender renders each layer from the same eye, then
[vistarelief.py](shared/vistarelief.py) lays the pictures on light meshes at their true depth. For a quick look at
the composition, render a small framed view instead of the full strip:

```python
from vistascene import View
from vista_castle import castle
picture = castle(View(size=(800, 640), spp=32)).picture(lambda d: d * 0 + 0.6)
```

[Skies](models/skies.py) needs only the C++ compiler. The clouds are volumes. `cumulus.npz` holds one patch of
fair-weather cloud that repeats to the horizon. To grow different clouds, call `keep(grow(seed=5))` from
[vistaclouds.py](shared/vistaclouds.py), which takes about 15 minutes.

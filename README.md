# Model Kit

[Browse the gallery](https://model-kit.nate.rip/) · [Models](kit/originals/) · [Models with sourced inputs](kit/sourced/) · [Recipes](kit/recipes/)

Reusable 3D objects in metres, Y up. Pick a model to inspect its geometry, try its animation or download a self-contained GLB. Recipes arrange models by ID. Open one of these scenes to explore its parts.

<p>
  <a href="https://model-kit.nate.rip/#willow-cove"><img src="app/hero/willow-cove.webp" width="32%" alt="Willow cove with a mallard and ducklings among lily pads"></a>
  <a href="https://model-kit.nate.rip/#stargazers-roof"><img src="app/hero/stargazers-roof.webp" width="32%" alt="Stargazer’s roof with a brass telescope beside twin chimneys"></a>
  <a href="https://model-kit.nate.rip/#window-table-carriage"><img src="app/hero/window-table-carriage.webp" width="32%" alt="Cutaway of a green railway carriage with two seats at a window table"></a>
</p>

## Run locally

Run this from the checkout with Python 3.9 or newer.

```sh
python3 bin/models serve
```

Open the printed address. The viewer, GLBs and previews are included. The first run measures the models and caches the results locally. Press Ctrl-C to stop.

Sort by **Last updated** to see recently changed [models](https://model-kit.nate.rip/?sort=newest) or [recipes](https://model-kit.nate.rip/?scope=recipes&sort=newest). The gallery uses the latest commit that changed the entry’s geometry, metadata, recipe, previews or alternate states. Items updated together sort by name.

Use `/` to search and `?` for shortcuts. Try `state:open` or `has:states`. The detail button switches levels of detail (LOD). Each selection has its own link and download, like the [open sewing box](https://model-kit.nate.rip/#tw-sewing-box/open). **Kit ZIP** downloads the collection. **Get parts ZIP** includes the selected recipe, its parts and credits.

Browse [Materials](https://model-kit.nate.rip/?category=Materials) for fabric patterns, flooring, paving and wall finishes. Switch between **Flat**, **Sphere** and **Cube** and choose **1×**, **2×** or **4×** to check the repeat. **Texture maps** downloads the images embedded in the selected swatch. The GLB keeps its original geometry and physical scale.

You can also find [Fabric patterns](https://model-kit.nate.rip/?category=Textiles&section=Fabric+patterns) under Textiles. For the source PNGs and the Python generator, see [Thimblewick fabrics](builders/fabrics/).

## Use the CLI

The CLI also works without a running server. Use `--help` on any command.

```sh
./bin/models search "wooden chair" -n 5 --json
./bin/models search --scope recipes --animated
./bin/models states tw-sewing-box
./bin/models get tw-sewing-box --state open-empty -o box.glb
./bin/models get tw-sewing-box --state open-empty --preview -o box.webp
./bin/models get lb-blue-flax-table --state room -o table.glb
./bin/models pack watch-room -o room.zip
```

`show ID` prints details and measurements. `get ID` and `search --paths` print paths. Alternate recipe paths point to the selected placements in `.cache/recipes/`. Edit the source in `kit/recipes/`. Use `-o` with a new filename to save a GLB or a single selection’s JSON. Animated searches pick a state with a clip that also meets any size limits.

## Nature

Choose **Nature** in the gallery, then narrow the results to **Trees**, **Paths & trails**, **Waterways** or another section. Switch to **Recipes** to see arrangements in the same section when available. Copy the address to share a filtered view or a particular state.

<p>
  <a href="kit/recipes/lb-orchard-year/"><img src="kit/recipes/lb-orchard-year/preview.webp" width="32%" alt="Flowering crabapple in spring"></a>
  <a href="kit/recipes/lb-brook-walk/"><img src="kit/recipes/lb-brook-walk/preview.webp" width="32%" alt="A footpath meeting a brook at a wooden bridge"></a>
  <a href="kit/recipes/lb-waterfall-pool/"><img src="kit/recipes/lb-waterfall-pool/states/winter.webp" width="32%" alt="Frozen waterfall and pool with snow-covered trees"></a>
</p>

```sh
./bin/models sections --category Nature
./bin/models search --category Nature --section Trees --state snowy
./bin/models search --section "Paths & trails" --scope recipes
./bin/models states lb-meadow-spray
./bin/models pack lb-brook-walk --state paved -o crossing.zip
```

See the [Nature placement guide](kit/README.md#nature) for joining terrain, swapping flower heads and changing seasons.

## Terrain

Choose **Terrain** for hills, cliffs, caves, shorelines, water and ground surfaces. The 4 m and 8 m tiles connect to the trails and brooks in Nature. See the [placement guide](kit/README.md#terrain) for matching heights, corners and waterlines.

<p>
  <a href="kit/recipes/lb-larch-falls/"><img src="kit/recipes/lb-larch-falls/preview.webp" width="32%" alt="Blossoming crabapple below the four-metre Larch Falls"></a>
  <a href="kit/recipes/lb-crag-road/"><img src="kit/recipes/lb-crag-road/preview.webp" width="32%" alt="Trail passing through a limestone arch"></a>
  <a href="kit/recipes/lb-beaver-lake/"><img src="kit/recipes/lb-beaver-lake/preview.webp" width="32%" alt="Beaver lodge inside four joined shore corners"></a>
</p>

## Add a model

Put a GLB, a WebP still and a `metadata.json` like this together. A transparent 500 × 400 image works well in the grid.

```json
{
  "id": "brass-hinge",
  "name": "Brass hinge",
  "category": "Hardware",
  "tags": ["brass", "door", "hinge"],
  "description": "The pivot runs through the pin.",
  "source": "Workshop fittings",
  "credit": "River Workshop"
}
```

```sh
./bin/models add model.glb metadata.json --preview preview.webp
./bin/models validate
```

Refresh the gallery to see the new entry. You can also edit the folders directly. Use a unique lower-case ID with hyphens. For outside inputs, include `sourcedInputs` (for example `["textures"]`) and any source URLs in `references`. Use `license` for the asset’s license when known.

An optional `section` on the model or recipe groups it within its category. Use the same spelling as the other entries in that section. To list the same asset in another category, add `"alsoIn": ["Textiles"]` or the appropriate category names. All states share these categories and the section. Searches return each ID once.

- **States** share a pivot and scale. The default uses `model.glb` and `preview.webp`. Give each alternate a `states/<id>.glb` and `states/<id>.webp`. See the [sewing box](kit/originals/tw-sewing-box/metadata.json) and [roof with two finishes and two detail levels](kit/originals/lb-oak-verge/metadata.json).
- **Recipes** use `./bin/models recipe recipe.json --preview preview.webp`. Each part names a model and optionally its state, translation, rotation (quaternion XYZW) and scale. Alternate states supply their own `parts` and still. See [blue flax tableware](kit/recipes/lb-blue-flax-table/recipe.json).
- **Source files** for the procedural collection are in [builders](builders/README.md). The gallery and CLI use the saved assets.

## Credits and development

See each model or recipe’s metadata for credits and licence information. The [CC0 1.0 notice](kit/LICENSE-CC0.txt) applies to entries marked `CC0-1.0`. See the [software notices](app/vendor/LICENSE.txt) for the bundled viewer dependencies.

Edit the gallery and renderer in [app](app/). To rebuild just the controls and Three.js bundle, run `npm ci && npm run build` in [ui](ui/). Run the tests with `python3 -m unittest discover -s tests`.

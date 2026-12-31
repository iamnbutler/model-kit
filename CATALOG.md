# Model Kit organization audit

The 31 December 2026 review covered the 1,914 entries in `fa49435`, including Witch’s hollow. It produced **1,620 models, 190 assemblies and 87 scenes**. No geometry was added or removed.

| Measure | Before | After |
| --- | ---: | ---: |
| Catalog entries | 1,914 | 1,897 |
| Entries with a browse section | 281 | 1,897 |
| Subject and keyword assignments in tags | 21,029 | 2,911 |
| Distinct tag values | 3,107 | 1,109 |
| Entries with visible materials recorded | 0 | 1,542 |
| Entries with a visual style recorded | 0 | 1,538 |
| Selectable views including detail levels | 3,743 | 3,739 |

## How to find things

Choose a shelf by what you want to place. Choose a category by function and a section by object family. The review changed 259 primary categories across the retained entries. There are 26 primary categories and 174 category and section combinations.

- Look for a whole house in **Buildings**, a door in **Architecture → Doors** and its hinges in **Hardware → Fittings**. A group of houses forming a street scene appears under **Scenes → Buildings**.
- Look for a boat in **Transport → Boats**. Find parts, piers and moorings in **Waterfront**. Follow **Used in** from the selected boat to the scenes or assemblies that use that version.
- Start in **Nature** for plants, wildlife and small path and brook tiles. Larger landforms and shorelines belong in **Terrain**. Use the [placement guide](kit/README.md#terrain) for compatible edges.
- The former Objects category mixed unrelated subjects. Clothing, household supplies and effects now have named destinations. A cleaning brush and a paintbrush have different uses and sections.
- Use **Materials** as a category for reusable surfaces. The material filter works across shelves. It finds a wooden chair, a floor swatch or a timber building. A material label describes what an asset depicts. The GLB material count measures rendering resources.

The [green canal houseboat](kit/originals/lb-canal-houseboat/metadata.json) had 13 tags. It now has two subjects, `boat` and `narrowboat`, three visible materials, `wood`, `brass` and `fabric`, and the style `low-poly`. Search understands “timber” and “wooden”. Words in names, descriptions, named states and component subjects remain searchable without becoming tags. Material and style coverage reflects the evidence available in the kit. These fields can be empty, especially for food, plants and effects. They describe the principal appearance across an entry's states.

## Consolidation

A functional unit can have many parts. A staged scene can have very few. Inspect the arrangement and ask whether a designer would place it as one unit or use it to depict a place or activity. For variations around the same pivot, prefer one entry with named states.

The review compared every recipe's placements and previews. Four low-value arrangements were removed. The two pears, paired pillows, three repeated tile panels and pair of suitcases can all be placed using the existing assets. Thirteen other listings became 23 selectable views on 11 entries. Each retained its placements, source and preview.

| Entry | Choices kept together |
| --- | --- |
| [Cane daybed](kit/recipes/lb-reading-chaise/) | Striped cushion, linen cover, pillow and towel |
| [Cane steamer chair](kit/recipes/lb-flower-deck-set/) | Cushion only or dressed |
| [Pot of sable brushes](kit/recipes/lb-brush-cluster/) | Two nine-brush pots and a twelve-brush pot |
| [Open sash window](kit/recipes/lb-dressed-sash/) | Bare, curtained or moving |
| [Winter espalier](kit/recipes/lb-an-espalier/) | Untied or tied to wires |
| [Glaze shelf](kit/recipes/lb-oxide-ledge/) | Samples alone or with stock |
| [Table telescope](kit/recipes/vale-small-scope/) | Capped or uncapped |
| [Lectern](kit/recipes/vale-reading-stand/) | Folded page or marked copy |
| [Laundry](kit/recipes/vale-white-wash/) | Sheets or towels |
| [Dry pots](kit/recipes/lb-clay-stock/) and [potter’s shelves](kit/recipes/lb-pottery-display/) | Through-glass views as lower detail levels |

## Preview checks for future additions

| Asset | What to check in the thumbnail and viewer |
| --- | --- |
| Model | One readable silhouette, useful pivot and actual scale. Check alternate poses on the same axes. |
| Assembly | Show the complete unit and list removable parts. Check repeated instances and selected detail levels. |
| Scene | Frame the composition with its intended focal point. Use the larger gallery cards to check spacing. A background is optional. |
| Backdrop | Open inside the authored view with horizon and sky in frame. Record camera position, target and vertical field of view. Check the whole mesh with F and restore the shot with R. |
| Material | Compare the sphere with flat and cube views. Check repeat, edging, straight alpha, swatch dimensions and map downloads. |
| Animation or effect | Check the rest frame, scrub the motion and verify readability on the studio background. Preserve physical size and timing. |
| Modular terrain | Show connecting edges, level changes and the waterline. Verify the footprint against adjoining tiles. |

All 3,743 source stills were checked for size and visible bounds. Seven thumbnails needed more contrast or a closer crop across the water drop, soda and damp plaster entries. The GLBs remain unchanged. The gallery check sampled representative assets at full size and on narrow screens. It did not involve manually orbiting every file.

See [authoring and search](README.md#use-the-cli) for current commands. The catalog uses the current shelf names and state links directly. Retired IDs and URL formats have no redirects.

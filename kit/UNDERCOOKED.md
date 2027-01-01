# Undercooked

Start with [the tavern](https://model-kit.nate.rip/#inn-tavern) or [download the collection](https://model-kit.nate.rip/downloads/undercooked.zip). These Model Kit assets are released under [CC0 1.0](https://model-kit.nate.rip/kit/LICENSE-CC0.txt).

## In the ZIP

- Open `assembled/inn-tavern-last-orders.glb` to see [all five guests together](https://model-kit.nate.rip/#inn-tavern/last-orders). The original supper scene is `assembled/inn-tavern.glb`. Start with `assembled/inn-tavern-empty.glb` for the room before opening.
- Each entry in `manifest.json` lists the paths to its GLBs, previews and editable metadata. The archive includes the cooking props needed by the recipes.
- `kit/originals/` holds individual models. `kit/recipes/` gives the placement of each part by ID. Keep the original pivots. Translations are in metres, Y is up and the figures face +Z.
- `rig/` contains the optional Blender and FBX versions of the player, a rigged scarf, paint maps and pose data. Credits are in `CREDITS.txt` and the license text is in `kit/LICENSE-CC0.txt`.

For each individual model state, `manifest.json` lists animation durations in `clipSeconds` and attachment points in `sockets`. Each socket has a parent node, a `local` matrix relative to that parent and a `rest` matrix in model space. Both use glTF column order, with XYZ translation at indices 12 to 14. For example, read the `serve` socket on `inn-counter` to place a dish. For a moving attachment like the innkeeper's hat, use its parent and local transform.

## Dress the innkeeper

Browse the [assembled outfits](https://model-kit.nate.rip/?scope=assemblies&q=Undercooked&tag=costume). Each of the 24 costumes and the tavern cook's starter set has its own GLB under `assembled/inn-outfit-*.glb`. Use these to try a look or play its accessory clips. Use the individual pieces for a character that changes clothes.

![Front and back views of all 25 innkeeper outfits](wardrobe.webp)

The [wooden innkeeper](https://model-kit.nate.rip/#inn-player) stands 1.22 m tall. Birch, oak, maple and walnut share one fit. The six working poses are separate stills. The loose clothing parts mount at the `socket` named in their metadata with identity local transforms. The sockets are `hat`, `hair`, `face-wear`, `neck`, `outfit` and `back`. For the diver, move the two glove nodes with the corresponding mittens in outfit space.

Play Stride over two steps in 0.8 seconds. The hungry backpack has Snap. The spare eye and hatchling have Look. The kraken has Curl. Outfit choice is independent of gameplay abilities.

## Animate the player

Open `rig/SK_Player.blend` for the six one-frame actions. The FBXs carry bind poses. Use the neutral paint maps as sRGB textures multiplied by the material colours. `player.json` supplies the four palettes and component-space bone transforms in centimetres for Unreal (+X forward, +Z up). Rotations are XYZW quaternions from rest. Preserve the head's animated translation. The working poses tip the face up around the middle of the head, 27.4 cm above the neck joint.

## Seat a party

Browse [all five tavern guests](https://model-kit.nate.rip/?scope=models&q=Undercooked&tag=guest). Each opens seated. Choose **Seated, impatient** to start in a bad mood or **Standing** to walk in. The [chair](https://model-kit.nate.rip/#inn-chair) is a separate model.

![The mimic, jelly cube, ghost, skeleton and gorgon walking, waiting, losing patience and eating](guests.webp)

Choose [the table for four](https://model-kit.nate.rip/#inn-table-for-four) for four independently removable seats. Chair pivots are 0.80 m from the middle of a 1 m square top. Four 40 cm plates fit when scaled to 0.742 and centred on the four axes at 0.29 m. The two-place table sockets keep their full-size plates and drinks.

Put each guest at the chair's floor pivot facing the table. The standing state carries Walk, Idle and the left and right hops. Walk loops in place at 1.2 m/s. Approach from 0.70 m to either side of a chair and 0.20 m behind it. At the start of a hop use the chair transform, since the clip contains the entire movement. Read each guest's hop length from `clipSeconds`. The ghost floats up in 2.2 seconds and down in 1.8.

Blend from Wait to Fidget over the first 80% of the wait. Finish the current Fidget loop, play Drop once, then loop Grumble. To set the mood directly, scrub Patience from 0 to 1. Preserve its original keys when importing. The final change takes just 6 ms.

### Serve a meal

1. Blend into Served. The impatient skeleton rests its skull on the table, so begin the blend at least 0.15 seconds before setting down its plate.
2. Leave the food on the plate throughout Served. When Eat starts, attach the morsel to the guest's `food` socket and leave the plate on the table. The socket shrinks the food as the guest eats. Attaching it earlier puts the meal inside the jelly cube too soon.
3. The mimic picks up food with its tongue. At 0.45 seconds into Eat, parent the morsel to `food` while preserving its world transform. Ease its local position and rotation to the socket by 0.52 seconds. Remove the morsel at 1 second, when the lid shuts.

The `bubble` socket marks the place for an order above each head. The gorgon also has `snout 1` through `snout 6` at the ends of her snakes. Preserve the ghost's two-sided sheet and its ripple weights from −1 to 1.

## Rearrange the room

The [stations and props](https://model-kit.nate.rip/?q=Undercooked) share a 1 m grid with the cooking set. Join counter sections along X with the cook on −Z. Set dishes at 0.90 m on the counter or 0.75 m on the table. The hob is 0.925 m high. The wall centres sit on tile edges.

See the [builders and rebuild instructions](https://github.com/iamnbutler/model-kit/blob/main/builders/README.md#build-the-dungeon-tavern) for the procedural sources.

# Model Kit assets

Browse the [gallery](https://model-kit.nate.rip/) or open a `model.glb` directly. The models use metres with Y up. Keep their local origins when positioning them.

- `originals/<id>/` and `sourced/<id>/` contain a self-contained GLB, a `metadata.json` and a `preview.webp`. Outside inputs are listed with their credits and links.
- `recipes/<id>/recipe.json` places models by ID. For each part apply its matrix or its scale, rotation (quaternion XYZW) and translation. Repeated IDs are separate instances.
- The default state uses the top-level GLB or recipe `parts`. Other states have `states/<state>.glb` or their own `parts` in the recipe. Their stills are `states/<state>.webp`. A state's `lods` list gives its lighter versions in order.

See each entry’s JSON for author, source and license information. The [CC0 1.0 text](LICENSE-CC0.txt) accompanies entries marked `CC0-1.0`.

# Working on Model Kit

- Run `python3 bin/models serve` and open the printed URL. Search first with `python3 bin/models search "wooden chair" --scope all`. Use `states ID` to see existing poses and levels of detail.
- Keep one ID per object or arrangement. Preserve existing IDs, defaults, placement and credits. Edit the affected files directly. Keep scratch work under `_work/`. Leave unrelated models and previews alone.
- For a new model, use `python3 bin/models add model.glb metadata.json --preview preview.webp`. See the [example](README.md#add-a-model). Use a self-contained GLB in metres, Y up, with a useful pivot. Include the author and source. Keep any license and source links with the asset.
- Use the existing category and section vocabulary. Run `python3 bin/models sections --category Furniture --scope all` as an example. Give each entry one to three narrow subject `tags`. Put appearance in `materials` and `styles`, using lowercase slugs. Leave missing data empty. The kit JSON owns these fields.
- A model is one asset. Set recipe `kind` to `assembly` for a reusable unit or `scene` for a visual composition. Use aligned states for variations such as a cover, load or finish. Check for existing recipes before adding a new one.
- Models live in `kit/originals/<id>/` or `kit/sourced/<id>/`. Recipes use `kit/recipes/<id>/recipe.json` and place models by ID. Each folder has a `preview.webp`. For another state use `states/<state>.glb` or alternate recipe `parts`, plus `states/<state>.webp`. Keep all states aligned. List lighter versions in the detailed state's `lods` array.
- Check the changed object in the viewer at thumbnail and full size. Check materials, pivots, motion and neighboring parts. Keep the detailed original when adding a lighter version. Try its state link and download.
- Run `python3 bin/models validate`. For code changes also run `python3 -m unittest discover -s tests`.

## Visual style

Use the [produce stall](kit/sourced/wk-produce-stall/preview.webp), [roadside toll gate](kit/sourced/wk-roadside-toll-gate/preview.webp) and [smith’s forge](kit/sourced/wk-smiths-forge/preview.webp) as the visual references for new models and imports. Compare them side by side in the viewer. Keep the source’s silhouette and function. Match the depth of the joinery, subtle variation across boards and stone, and sparing use of bright paint and brass. Reuse kit pieces and shared details such as [roofs, windows and planting](builders/models/thimblewick.py).

For buildings, take the [timber watermill](kit/originals/tw-timber-watermill/preview.webp) as the colour reference. Use warm amber windows, muted timber, plaster and roofs, shaped braces, gently bowed eaves and varied shingle edges.

Finish buildings on all four sides. For attached rows, include start and end variants with finished outer walls. Orbit close to the model to catch flicker, gaps and buried trim. Keep each building state below the yellow thresholds in [budgets.py](bin/budgets.py). A complete building belongs in Buildings. Use recipes for scenes assembled from reusable models.

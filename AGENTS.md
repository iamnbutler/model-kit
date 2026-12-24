# Working on Model Kit

- Run `python3 bin/models serve` and open the printed URL. Search first with `python3 bin/models search "wooden chair" --scope all`. Use `states ID` to see existing poses and levels of detail.
- Keep one ID per object or arrangement. Preserve existing IDs, defaults, placement and credits. Edit the affected files directly. Keep scratch work under `_work/`. Leave unrelated models and previews alone.
- For a new model, use `python3 bin/models add model.glb metadata.json --preview preview.webp`. See the [example](README.md#add-a-model). Use a self-contained GLB in metres, Y up, with a useful pivot. Include the author and source. Keep any license and source links with the asset.
- Models live in `kit/originals/<id>/` or `kit/sourced/<id>/`. Recipes use `kit/recipes/<id>/recipe.json` and place models by ID. Each folder has a `preview.webp`. For another state use `states/<state>.glb` or alternate recipe `parts`, plus `states/<state>.webp`. Keep all states aligned. List lighter versions in the detailed state's `lods` array.
- Check the changed object in the viewer at thumbnail and full size. Check materials, pivots, motion and neighboring parts. Keep the detailed original when adding a lighter version. Try its state link and download.
- Run `python3 bin/models validate`. For code changes also run `python3 -m unittest discover -s tests`.

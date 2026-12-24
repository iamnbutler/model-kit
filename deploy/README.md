# Publishing Model Kit

Every push to `main` starts [Publish gallery](https://github.com/iamnbutler/model-kit/actions/workflows/gallery.yml). Compare the `sha` at [version.json](https://model-kit.nate.rip/version.json) with [main](https://github.com/iamnbutler/model-kit/commits/main/). Pull requests and other branches do not run this workflow.

Actions reads committed GLBs and previews. It never checks out `builders/` or runs model builders or preview renderers. It compares with the live commit and reuses unchanged files. It packs only affected downloads, including recipes that use a changed part. When the kit changes, it repacks the [complete ZIP](https://model-kit.nate.rip/downloads/model-kit.zip). A change confined to documentation outside `app/`, `bin/` and `kit/` updates the live SHA without exporting.

The existing `model-kit` Worker verifies short-lived GitHub OIDC tokens for this repository, workflow and branch. No Cloudflare secret is stored in GitHub. After uploading new data, Actions rechecks main. One conditional write to the `model-kit-archives` R2 bucket switches the [gallery](https://model-kit.nate.rip/) and downloads together. The run then verifies the public SHA.

To preview a full export locally, run these commands from the repository root with a new output directory.

```sh
python3 bin/export_gallery.py _work/gallery
python3 -m http.server 8000 --bind 127.0.0.1 --directory _work/gallery
```

Only changes to the delivery Worker itself need Wrangler. From `deploy/`, run `npm ci` and `npm test`, then `wrangler deploy` with access to the existing Worker and bucket.

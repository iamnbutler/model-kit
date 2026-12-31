# Thimblewick fabrics

The Thimblewick workshop drew these twelve designs procedurally. Each has three colourways.
Choose a name to open a [swatch in Model Kit](https://model-kit.nate.rip/?category=Materials&section=Fabric+patterns)
or **Maps** for the unlit PNGs and the pattern specification. The GLB shows one repeat
at its physical size. Use the lossless maps for editing.

## All-over fabrics

Repeat U and V. Keep the physical proportions in `pattern.json` when scaling the artwork.

| Swatch | Repeat in mm | Source |
| --- | ---: | --- |
| [Cherry blossom print](https://model-kit.nate.rip/#tw-cherry-blossom-print) | 315 × 315 | [Maps](source/tw-cherry-blossom-print/) |
| [Constellation embroidery](https://model-kit.nate.rip/#tw-constellation-embroidery) | 675 × 675 | [Maps](source/tw-constellation-embroidery/) |
| [Diamond flower sheer](https://model-kit.nate.rip/#tw-diamond-flower-sheer) | 123.75 × 123.75 | [Maps](source/tw-diamond-flower-sheer/) |
| [Garden flower lace](https://model-kit.nate.rip/#tw-garden-flower-lace) | 225 × 225 | [Maps](source/tw-garden-flower-lace/) |
| [Herringbone tweed](https://model-kit.nate.rip/#tw-herringbone-tweed) | 72 × 72 | [Maps](source/tw-herringbone-tweed/) |
| [Scrolling flower lace](https://model-kit.nate.rip/#tw-scrolling-flower-lace) | 225 × 225 | [Maps](source/tw-scrolling-flower-lace/) |
| [Sprig stripe sheer](https://model-kit.nate.rip/#tw-sprig-stripe-sheer) | 123.75 × 123.75 | [Maps](source/tw-sprig-stripe-sheer/) |

## Trims

Repeat U along the length. Clamp V to the edge on every texture, including mipmaps.
Keep opposite edges separate when generating mip levels. For a scalloped edging,
place the straight sewn edge at V = 0. The scallops point toward increasing V.

| Swatch | Repeat × depth in mm | Source |
| --- | ---: | --- |
| [Eyelet scallop edging](https://model-kit.nate.rip/#tw-eyelet-scallop-edging) | 180 × 33.75 | [Maps](source/tw-eyelet-scallop-edging/) |
| [Flower scallop edging](https://model-kit.nate.rip/#tw-flower-scallop-edging) | 180 × 33.75 | [Maps](source/tw-flower-scallop-edging/) |
| [Garland scallop edging](https://model-kit.nate.rip/#tw-garland-scallop-edging) | 180 × 33.75 | [Maps](source/tw-garland-scallop-edging/) |
| [Star and moon border](https://model-kit.nate.rip/#tw-star-and-moon-border) | 360 × 45 | [Maps](source/tw-star-and-moon-border/) |
| [Star brocade band](https://model-kit.nate.rip/#tw-star-brocade-band) | 195 × 36 | [Maps](source/tw-star-brocade-band/) |

## Apply a fabric

The swatches lie flat on XZ, centred at the origin with the face toward +Y.
U runs right (+X) and V runs down the picture (+Z). The top edge is at −Z.
To fit two repeats of [flower scallop edging](source/tw-flower-scallop-edging/)
on a 360 × 33.75 mm strip, use U from 0 to 2 and V from 0 to 1.

- Read `colourways/<state>/basecolor.png` as sRGB. In lace and sheers the alpha channel
  is straight thread coverage. Preserve colour in transparent pixels. The gallery
  thumbnails place a backing behind the openwork for readability.
- Treat `maps/raw-rgba.png` as four independent data channels. Keep RGB where A is zero.
  Disable premultiplication, colour conversion and transparent-pixel cleanup.
  Each channel is also available separately as a greyscale PNG. See `pattern.json`
  for the meanings, which vary by pattern. The blossom print uses only base colour.
- Read `maps/normal.png` as linear data. Red points right and green points up the
  picture. If your tangent frame has a downward bitangent, invert green once.
  The GLB builder does this for its UV orientation.
- Use `metal-mask.png` for the constellation embroidery and `coverage.png` for the
  metallic threads on the star and moon border and star brocade band. For a
  scalloped trim, `outline.png` gives the silhouette with internal holes filled.

## Rebuild

Use Python 3.12 from the repository root. The generator runs locally without scene files.
Use a fresh output folder each time.

```sh
python3.12 -m venv _work/fabric-env
. _work/fabric-env/bin/activate
python -m pip install -r builders/fabrics/requirements.txt
python builders/fabrics/swatches.py builders/fabrics _work/swatches
```

The last command builds 36 self-contained GLBs from the supplied PNGs. Look under
`_work/swatches/models/<id>/` for the default and alternate states. `swatches.json`
records their dimensions, encoding choices and hashes. Gallery previews are separate.

To draw the patterns again, edit [the motifs](fabric_patterns.py) or
[the colourways](catalogue.py) and run the generator. A full build includes
`overview.png`, the individual colour charts and a checksum manifest.

```sh
python builders/fabrics/build.py --out _work/fabric-art
python builders/fabrics/verify.py _work/fabric-art --rebuild
python builders/fabrics/swatches.py _work/fabric-art _work/new-swatches
```

For a single pattern, add `--only tw-herringbone-tweed` to the build command.
Run `python builders/fabrics/verify.py --rebuild` to compare fresh artwork with
the maps in this checkout. The checks cover seams, scale, channel splits,
coverage and normals. Byte comparisons use the pinned dependencies.

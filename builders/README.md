# Edit a model or recipe

The kit and viewer work without these tools. For an editable entry, follow
the `source` field in its `metadata.json` or `recipe.json` to the Python
file under [models/](models/). Its `make(add)` function lists the IDs and
states it supplies. Some builders use other parts from the checkout.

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

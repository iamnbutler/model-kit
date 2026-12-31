"""Distant landscapes planted with kit models, and scenes that pair them with a sky.

Export with python3 builders/export.py lb-fir-valley -o _work/firs. Rendering needs Blender 5 on the path.
Each landscape has its own vista_*.py. The layers face the eye of Alpine pass, so any sky fits behind them.
"""

from functools import partial
from math import radians, tan

from alpinehill import EYE
from build import part
from vista_canyon import canyon
from vista_castle import castle
from vista_cliffs import cliffs
from vista_firs import fir_valley
from vista_harbour import harbour
from vistascene import View


class Vista:
    def __init__(self, scene, spp=128):
        self.scene, self.spp = scene, spp

    def glb(self, key):
        return self.scene(View(spp=self.spp)).glb(key)


def lookout(tilt, fov=26):
    """The Alpine eye, aimed `tilt` degrees above the horizon. Water needs a lower view to show its reflections."""
    return dict(position=list(EYE), target=[0, round(EYE[1] + 80 * tan(radians(tilt)), 2), round(EYE[2] - 80, 2)], fov=fov)


LANDSCAPES = [
    ('fir-valley', 'Fir valley', fir_valley, 10, 'mountain forest valley', 'A horned grey wall stands in mist above timbered hills and bright pasture.'),
    ('harbour-town', 'Harbour town', harbour, 6.5, 'harbour town', 'Houses climb a hill above moored ships as the lamps come on. The windows shine in the water.'),
    ('red-canyon', 'Red canyon', canyon, 10, 'desert canyon', 'Banded sandstone buttes line a dry river, with an arch and balanced rocks on the near flats.'),
    ('castle-ridge', 'Castle ridge', castle, 10, 'castle village', 'Towers and walls on a crag, with a village, windmills and hedged fields below.'),
    ('sea-cliffs', 'Sea cliffs', cliffs, 6.5, 'cliff sea lighthouse', 'Pale headlands and sea stacks above the surf, with a lighthouse on the nearest point.'),
]
SCENES = [
    ('valley-morning', 'Morning in the fir valley', 'fair-sky', 'fir-valley', 'Summer clouds build behind the horned wall.'),
    ('harbour-dusk', 'Dusk over the harbour', 'evening-sky', 'harbour-town', 'The last sun on the clouds and the first lamps on the quay.'),
    ('canyon-dawn', 'Dawn at the red canyon', 'dawn-sky', 'red-canyon', 'Rose-coloured ripples of cloud over the buttes.'),
]


def make(add):
    tilts = {key: tilt for key, _, _, tilt, _, _ in LANDSCAPES}
    for key, name, scene, tilt, tags, text in LANDSCAPES:
        limit = 5 if key == 'sea-cliffs' else 10
        add(key, name, 'Backdrops', tags, f'{text} Look along −Z from (0, 5.68, 69.9) m. The unlit layers slide past each other as the camera moves. Keep within about {limit}° either side.',
            partial(Vista, scene, 24 if key in ('castle-ridge', 'sea-cliffs', 'red-canyon') else 128), lookout(tilt), section='Landscapes')
    for key, name, sky, land, text in SCENES:
        add(key, name, 'Backdrops', ' '.join(next(row[4] for row in LANDSCAPES if row[0] == land).split()[:2]) + ' sky',
            f'{text} Place the camera at (0, 5.68, 69.9) m, facing −Z. Keep the sky centred on it and the far clip beyond 288 m.',
            [part(sky, *EYE), part(land)], lookout(tilts[land]), section='Landscapes')

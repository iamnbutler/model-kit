"""Small, editable plantings. Positions use the model pivots, in metres."""

from math import sqrt

import numpy as np
from build import part
from mesh import Y

from wildflowers import SOCKETS


def mixed_heads(names):
    parts = [part('meadow-spray', state='bare')]
    for (point, axis, r), kind in zip(SOCKETS, names):
        # Shortest rotation from the detached flower's +Y to its stem.
        q = [*np.cross(Y, axis), 1 + axis[1]]
        rotation = (np.array(q) / sqrt(sum(v * v for v in q))).round(8).tolist()
        parts.append(
            dict(part('wildflower-head', *point, state=kind, scale=round(r / 0.055, 7)), rotation=rotation)
        )
    return parts


def field(season):
    plants = [
        part('meadow-grass', -0.014, 0, 0.035, 13, 0.74, state='dry' if season == 'late' else 'green'),
        part('fine-fescue', 0.55, 0, -0.31, 32, 0.83, state='dry' if season == 'late' else 'green'),
    ]
    if season == 'spring':
        for j, (x, z) in enumerate(
            [(-0.27, -0.13), (-0.15, 0.041), (0.04, -0.16), (0.24, -0.32), (0.31, -0.21)]
        ):
            plants.append(
                part(
                    'hoop-daffodil', x, 0, z, j * 41 - 46, 1 - j * 0.056, state='pheasant' if j % 2 else 'gold'
                )
            )
        plants += [
            part('wood-bluebell', 0.24, 0, 0.13, 33),
            part('wood-bluebell', 0.39, 0, 0.023, 77, 0.83),
            part('wood-bluebell', -0.36, 0, 0.089, -45, 0.76),
            part('snowdrop', -0.17, 0, 0.23, 14, 1.26),
            part('snowdrop', -0.082, 0, 0.323, 21, 1.26),
        ]
    else:
        for j, (x, z) in enumerate([(-0.39, -0.25), (0.082, -0.12), (0.43, -0.11), (-0.23, 0.196)]):
            plants.append(
                part(
                    'field-poppy',
                    x,
                    0,
                    z,
                    [37, -32, 52, -17][j],
                    0.83 + 0.1 * (j % 2),
                    state='pod' if season == 'late' else 'scarlet',
                )
            )
        for i, (x, z) in enumerate([(-0.206, -0.21), (0.33, -0.297)]):
            plants.append(
                part(
                    'wild-barley' if season == 'late' else 'lupine',
                    x,
                    0,
                    z,
                    18 + 64 * i,
                    0.89,
                    state='dry' if season == 'late' else 'violet',
                )
            )
        plants += [
            part('meadow-spray', 0.173, 0, 0.219, -14, 0.93, state='spent' if season == 'late' else 'daisy'),
            part('dandelion', -0.055, 0, 0.276, 27, 0.93, state='clock' if season == 'late' else 'gold'),
        ]
    return plants


def orchard(season):
    winter = season == 'winter'
    tree_state = {
        'spring': 'flowering',
        'summer': 'summer',
        'harvest': 'fruiting',
        'autumn': 'autumn',
        'winter': 'snowy',
    }
    floor = 'snowy' if winter else 'autumn' if season == 'autumn' else 'green'
    parts = [
        part('meadow-ground', state=floor),
        part('crabapple', -0.31, 0, -0.38, 11, 0.834, state=tree_state[season]),
        part('limestone-seat', 0.84, 0, 0.75, -37, 0.71, state='snowy' if winter else 'dry'),
        part('river-paver', 1.14, 0, 0.189, -26, 0.74),
        part(
            'dog-rose',
            -1.24,
            0,
            0.51,
            58,
            0.56,
            state={
                'spring': 'flowering',
                'summer': 'green',
                'harvest': 'fruiting',
                'autumn': 'autumn',
                'winter': 'snowy',
            }[season],
        ),
    ]
    if winter:
        return parts
    dry = season == 'autumn'
    parts += [
        part('verge-grass', -0.68, 0, -1.44, 12, 0.83, state='dry' if dry else 'distant'),
        part('meadow-grass', -0.035, 0, 0.937, 44, 0.664, state='dry' if dry else 'distant'),
        part('fine-fescue', 0.091, 0, 0.42, 67, 1.15, state='dry' if dry else 'green'),
    ]
    if dry:
        parts += [
            part('oak-leaf-drift', -0.68, 0, 0.098, 48, 0.97),
            part('oak-leaf-drift', 0.63, 0, -1.12, 102, 1.16),
        ]
    elif season == 'spring':
        for j, (x, z) in enumerate([(-0.56, 0.94), (-0.73, 1.14), (-0.88, 0.99), (-0.39, 1.061), (0.19, 0.81)]):
            parts.append(part('hoop-daffodil', x, 0, z, j * 68 - 37, 1.05 + j * 0.022))
    else:
        parts += [
            part('meadow-spray', -0.36, 0, 1.16, -18, 1.23, state='susan' if season == 'harvest' else 'daisy'),
            part('meadow-spray', -0.71, 0, 1.28, 32, 0.88, state='spent' if season == 'harvest' else 'chicory'),
        ]
    return parts


def regrowth(stage):
    alive = stage == 'green'
    young = stage == 'return'
    parts = [
        part('meadow-ground', state='green' if alive or young else 'burnt'),
        part('clifftop-pine', -0.946, 0, -0.813, 141, 0.646, state='green' if alive else 'burnt'),
        part('silver-fir', 1.042, 0, 0.039, 21, 0.616, state='distant' if alive else 'burnt'),
        part(
            'oak-stump', -0.928, 0, 0.584, 81, 0.912, state='shoots' if young else 'cut' if alive else 'burnt'
        ),
        part('gneiss-cleft', 1.252, 0, -1.292, 68, 0.482, state='dry'),
    ]
    if alive or young:
        parts += [
            part('fir-sapling', 0.058, 0, 1.139, 38, 0.79 if young else 0.92),
            part('meadow-grass', -0.47, 0, 0.924, 46, 0.79, state='distant'),
        ]
    if young:
        parts += [
            part('foxglove', -1.14, 0, 0.074, -9, 0.768),
            part('foxglove', -1.32, 0, 0.363, 57, 0.63, state='peach'),
            part('cushion-moss', -0.636, 0, 1.107, 27, 1.27),
        ]
    return parts


def nurse_log(season):
    winter = season == 'winter'
    parts = [
        part('fallen-birch', 0.071, 0, -0.12, 11, 1.09, state='snowy' if winter else 'brackets'),
        part('fir-sapling', 0.432, 0, -0.689, 124, 0.833, state='snowy' if winter else 'green'),
        part('cushion-moss', 0.181, 0, 0.256, 67, 1.041, state='snowy' if winter else 'spores'),
        part('cushion-moss', -0.287, 0, 0.391, 6, 0.77, state='snowy' if winter else 'green'),
    ]
    if not winter:
        parts += [
            part('lady-fern', -0.619, 0, -0.259, 59, 1.248, state='curled' if season == 'spring' else 'green'),
            part('fly-agarics', -0.428, 0, 0.636, 127, 1.43, state='young' if season == 'spring' else 'grown'),
            part('fine-fescue', -0.824, 0, 0.37, 18, 0.907, state='distant'),
            part('wood-rush', 0.904, 0, 0.163, 24, 0.894, state='green' if season == 'spring' else 'seed'),
        ]
    if season == 'spring':
        parts += [
            part('wood-bluebell', 0.587, 0, 0.266, 31),
            part('wood-bluebell', 0.681, 0, 0.417, -44, 0.871, state='lilac'),
        ]
    elif not winter:
        parts.append(part('oak-leaf-drift', -0.606, 0, 0.641, 49, 0.93))
    return parts


def recipe(add, slug, name, section, tags, description, build, view, states):
    choices = []
    for i, (key, title, summary, *args) in enumerate(states):
        parts = build(*(args or [key]))
        if not i:
            default = parts
            choices.append((key, title, summary))
        else:
            choices.append((key, title, summary, parts))
    add(
        slug,
        name,
        'Nature',
        'landscape environment ' + tags,
        description,
        default,
        view,
        states=choices,
        section=section,
        summary=description,
    )


def make(add):
    recipe(
        add,
        'mixed-wildflowers',
        'Mixed wildflowers',
        'Flowers',
        'flowers stem petals head daisy cosmos chicory',
        'Three separate heads on the same leafed stems. Each flower can be swapped at its calyx.',
        mixed_heads,
        (17, 24),
        [
            ('meadow', 'Meadow', 'A daisy, a pink cosmos and blue chicory.', ('daisy', 'cosmos', 'chicory')),
            (
                'warm',
                'Warm colours',
                'Two golden flowers with a rose-coloured centre.',
                ('susan', 'cosmos', 'susan'),
            ),
            ('late', 'Late summer', 'A seed head between two open flowers.', ('chicory', 'spent', 'susan')),
        ],
    )
    recipe(
        add,
        'field-edge',
        'Field margin',
        'Flowers',
        'wildflowers poppies grasses meadow blooms seasons',
        'A small patch of changing wildflowers, centred on the planting area.',
        field,
        (17, 22),
        [
            ('summer', 'Summer', 'Poppies, lupines and daisies above the grass.'),
            ('spring', 'Spring', 'Daffodils, bluebells and the last snowdrops.'),
            ('late', 'Late summer', 'Grain, poppy pods and the round seed head of a dandelion.'),
        ],
    )
    recipe(
        add,
        'orchard-year',
        'A year under the crabapple',
        'Trees',
        'orchard tree seasons flowering autumn winter snow',
        'The same crooked tree, stone seat and rose in five stages of the year. One four-metre cell.',
        orchard,
        (27, 22),
        [
            ('spring', 'Spring', 'Pink blossom and daffodils.'),
            ('summer', 'Summer', 'A full green crown over summer wildflowers.'),
            ('harvest', 'Harvest', 'Ripe crabapples and rose hips.'),
            ('autumn', 'Autumn', 'Leaves turn gold and begin to fall.'),
            ('winter', 'Winter', 'Bare branches and snow over the stone seat.'),
        ],
    )
    recipe(
        add,
        'forest-return',
        'After the fire',
        'Trees',
        'burnt forest pine fire regrowth charred',
        'A pine and a silver fir above a small woodland clearing. One four-metre cell.',
        regrowth,
        (22, 22),
        [
            ('return', 'New growth', 'A young fir, new oak shoots and foxgloves under the burnt trunks.'),
            ('green', 'Before the fire', 'A sheltered clearing under the pine and silver fir.'),
            ('burnt', 'After the fire', 'Blackened trunks and a broken stump remain.'),
        ],
    )
    recipe(
        add,
        'nurse-log',
        'Life around a fallen birch',
        'Forest floor',
        'fungi moss fern sapling log mushrooms',
        'Moss, fungi and young plants around the shaded side of a fallen birch.',
        nurse_log,
        (-22, 24),
        [
            ('autumn', 'Early autumn', 'White-spotted caps and freshly fallen leaves.'),
            ('spring', 'Spring', 'Uncurling fronds and bluebells.'),
            ('winter', 'Winter', 'Snow alights on the birch and the young fir.'),
        ],
    )

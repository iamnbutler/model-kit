"""Examples of joining terrain and planting at the land and water datums."""

from build import part

from plantings import recipe
from wildground import WATER


def walk(stage):
    winter = stage == 'winter'
    stone = stage == 'paved'
    ground = 'snowy' if winter else 'stone' if stone else 'earth'
    parts = [
        part('brook-crossing', -2, 0, 2, state='ice' if winter else 'ford' if stone else 'bridge'),
        part('brook-spring', -2, 0, -2, state='ice' if winter else 'flow'),
        part('trail-turn', 2, 0, 2, 90, state=ground),
        part('trail-end', 2, 0, -2, state=ground),
        part('mountain-rowan', 0.39, 0, -2.96, -42, 0.828, state='snowy' if winter else 'distant'),
        part('gneiss-cleft', -3.035, 0, -3.411, -17, 0.584, state='snowy' if winter else 'dry'),
        part('fallen-birch', 3.267, 0, -0.429, 87, 0.74, state='snowy' if winter else 'dry'),
        part('limestone-seat', 2.236, 0, -3.351, 5, 0.699, state='snowy' if winter else 'dry'),
        part('glacial-erratic', 0.014, 0, 0.038, 108, 0.576, state='snowy' if winter else 'mossy'),
        part('creeping-juniper', 3.274, 0, 1.763, -71, 0.643, state='snowy' if winter else 'distant'),
    ]
    if not winter:
        parts += [
            part('cotton-grass', -3.317, 0, 0.661, 74, 1.093),
            part('river-sedge', -0.764, 0, 3.216, 17, 0.67, state='green'),
            part('verge-grass', 0.803, 0, 2.973, 17, 0.85, state='distant'),
            part('field-poppy', 1.074, 0, -1.176, 22, 1.13),
            part('field-poppy', 0.829, 0, -1.017, -66, 0.79, state='apricot'),
        ]
    return parts


def falls(stage):
    winter = stage == 'winter'
    parts = [
        part('brook-falls', 0, 0, -2, state='ice' if winter else 'flow'),
        part('brook-pool', 0, 0, 2, state='ice' if winter else 'flow'),
        part('golden-larch', -1.27, 2, -3.24, -27, 0.588, state='snowy' if winter else 'autumn'),
        part('fir-sapling', 1.256, 2, -3.024, 47, 0.821, state='snowy' if winter else 'green'),
        part('glacial-erratic', -1.372, 0, -0.251, -42, 0.464, state='snowy' if winter else 'mossy'),
        part('river-paver', -1.492, 0, 2.729, 42, 0.826, state='wet'),
        part('oak-stump', 1.511, 0, 0.324, -43, 0.681, state='snowy' if winter else 'cut'),
    ]
    if not winter:
        parts += [
            part('river-sedge', 1.593, 0, 1.291, -8, 0.698),
            part('fine-fescue', -1.551, 0, 2.179, 67, 0.978),
            part('fine-fescue', -1.611, 0, 1.844, -8, 0.837, state='dry'),
        ]
    return parts


def gate(stage):
    winter = stage == 'winter'
    stone = 'snowy' if winter else 'dry'
    ground = 'snowy' if winter else 'green'
    parts = [
        part('trail-straight', state='snowy' if winter else 'earth'),
        part('meadow-ground', -4, 0, 0, -90, state=ground),
        part('meadow-ground', 4, 0, 0, 90, state=ground),
        part('red-rock-arch', 0.104, 0, -0.059, state=stone),
        part('desert-hoodoo', -4.073, 0, -0.467, 32, 1.095, state=stone),
        part('clifftop-pine', 3.866, 0, -0.739, 21, 0.606, state=ground),
        part('creeping-juniper', 3.146, 0, 0.865, -47, 0.802, state=ground),
        part('limestone-seat', 4.793, 0, 0.389, -23, 0.942, state=stone),
    ]
    if not winter:
        parts += [
            part('slate-scree', -2.952, 0, 0.779, 41, 1.117),
            part('blue-oat-grass', 0.884, 0, 1.206, 87, 0.783),
            part('verge-grass', -1.709, 0, 1.522, 7, 0.843, state='dry'),
            part('wild-barley', -4.309, 0, 0.719, 91, 1.291),
        ]
    return parts


def pond(stage):
    frozen = stage == 'ice'
    parts = [
        part('meadow-pond', state='ice' if frozen else 'lilies'),
        part('red-osier', -0.994, 0, -1.488, 22, 0.593, state='snowy' if frozen else 'flowering'),
        part('glacial-erratic', 1.17, 0, -1.276, 139, 0.571, state='snowy' if frozen else 'mossy'),
        part('cushion-moss', 1.497, 0, -0.63, 39, 0.872, state='snowy' if frozen else 'green'),
        part('river-paver', -1.492, 0, 0.721, -39, 0.97, state='wet'),
    ]
    if not frozen:
        parts += [
            part('bulrushes', -0.655, WATER, -0.684, -16, 0.884),
            part('cotton-grass', -1.496, 0, 0.887, 12, 0.94),
            part('cotton-grass', -1.352, 0, 1.136, 57, 0.885),
            part('river-sedge', 1.38, 0, 0.814, 19, 0.751, state='green'),
            part('mallard-hen', -0.401, WATER, -0.05, 143, 0.97, state='watching'),
            part('mallard-chick', -0.056, WATER, 0.248, 123),
            part('mallard-chick', 0.043, WATER, 0.452, 148),
            part('mallard-chick', 0.252, WATER, 0.423, 169),
        ]
    return parts


def outcrop(stage):
    winter = stage == 'winter'
    rocky = 'snowy' if winter else 'mossy'
    parts = [
        part('gneiss-cleft', -0.42, 0, -0.341, 11, 0.897, state=rocky),
        part('glacial-erratic', 0.962, 0, 0.073, 119, 0.662, state=rocky),
        part('creeping-juniper', 0.361, 0, -1.045, 16, 0.812, state='snowy' if winter else 'distant'),
        part('moor-heather', -0.056, 0, 0.783, 82, 1.231, state='snowy' if winter else 'flowering'),
        part('cushion-moss', -0.741, 0, 0.891, 52, 1.029, state='snowy' if winter else 'spores'),
    ]
    if not winter:
        parts += [
            part('maidenhair', 0.618, 0, 0.768, 39, 1.422),
            part('fine-fescue', -1.332, 0, 0.267, -9, 1.193),
            part('forget-me-not', -0.923, 0, 0.716, 51, 1.392),
        ]
    return parts


def make(add):
    recipe(
        add,
        'brook-walk',
        'Walk to the spring',
        'Paths & trails',
        'paths hiking ford crossing brook rowan trail',
        'Four connected tiles. Follow the path across the stream, round a right-angle bend and up to the seat.',
        walk,
        (28, 34),
        [
            ('bridge', 'Footbridge', 'A dirt trail and a wooden bridge below a fruiting rowan.'),
            ('paved', 'Stone path', 'Flagstones lead to a crossing of five stepping stones.'),
            ('winter', 'Winter', 'The rowan and footbridge under snow. The stream has frozen over.'),
        ],
    )
    recipe(
        add,
        'waterfall-pool',
        'Pool below the falls',
        'Waterways',
        'brook waterfall larch alpine pool',
        'A high bank, a two-metre drop and a deeper pool in two connected four-metre cells.',
        falls,
        (34, 26),
        [
            ('autumn', 'Autumn', 'A golden larch catches the light above the water.'),
            ('winter', 'Winter', 'Two frozen cascades descend to a sheet of blue ice.'),
        ],
    )
    recipe(
        add,
        'arch-pass',
        'Red arch pass',
        'Paths & trails',
        'arch sandstone trail path gateway',
        'A walk between the red sandstone pillars. The path runs along Z through the centre of three cells.',
        gate,
        (21, 19),
        [
            ('summer', 'Summer', 'Sun-bleached grasses below a windswept pine.'),
            ('winter', 'Winter', 'Snow rests on the lintel above a track of footprints.'),
        ],
    )
    recipe(
        add,
        'duck-pond',
        'Duck pond',
        'Waterways',
        'lily water ducks mallard reeds bank',
        'A sheltered pool framed by dogwood, reeds and a boulder. One four-metre cell.',
        pond,
        (26, 32),
        [
            ('brood', 'With ducklings', 'Three ducklings follow the hen among the lily pads.'),
            ('ice', 'Frozen pond', 'Only the red stems and snow-dusted banks remain above the ice.'),
        ],
    )
    recipe(
        add,
        'heather-outcrop',
        'Heather outcrop',
        'Rocks',
        'rock moss heather alpine juniper',
        'A sheltered pocket of heather between a gneiss outcrop and a granite boulder.',
        outcrop,
        (24, 22),
        [
            ('bloom', 'In bloom', 'Bell heather and fern fronds beside a mossy cleft.'),
            ('winter', 'Winter', 'Snow covers the rocks and evergreen shrubs.'),
        ],
    )

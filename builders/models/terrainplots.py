"""Examples of connecting the terrain and planting directly on its triangles.
All translations are in metres. Rotations about Y are in degrees.
"""

from build import part

from escarpments import Bank
from foothills import Hill
from habitats import Clearing
from headwaters import Reach
from lakes import Tufa
from lakeshore import Shore


def plant(land, key, x, z, angle, scale, state, *, sink=0.035, offset=(0, 0)):
    return part(key, x + offset[0], land.surface(x, z) - sink, z + offset[1], angle, scale, state=state)


def larch_falls(season):
    winter = season == 'winter'
    land = Reach('high-falls', 930, 'flow', 8)
    blooms = {'spring': 'flowering', 'summer': 'summer', 'autumn': 'autumn', 'winter': 'snowy'}[season]
    larch = {'spring': 'green', 'summer': 'green', 'autumn': 'autumn', 'winter': 'snowy'}[season]
    group = [
        part('high-falls', state='ice' if winter else 'flow'),
        plant(land, 'golden-larch', -2.68, -2.76, -43, 0.59, larch, sink=0.076),
        plant(land, 'fir-sapling', -1.64, -2.89, 37, 1.17, 'snowy' if winter else 'green'),
        plant(
            land,
            'mountain-rowan',
            2.59,
            -2.72,
            71,
            0.59,
            'fruiting' if season == 'autumn' else blooms,
            sink=0.06,
        ),
        plant(land, 'crabapple', -2.59, 2.28, -37, 0.57, blooms, sink=0.049),
        plant(land, 'fallen-birch', 2.24, 2.92, 23, 0.77, 'snowy' if winter else 'dry', sink=0.043),
    ]
    if not winter:
        group.append(
            plant(
                land,
                'moor-heather',
                1.74,
                2.57,
                17,
                0.94,
                {'spring': 'white', 'summer': 'flowering', 'autumn': 'spent'}[season],
                sink=0.017,
            )
        )
        for j, (x, z) in enumerate([(-1.61, 2.74), (-1.94, 3.09), (1.28, 3.26)]):
            group.append(
                plant(
                    land,
                    'fine-fescue',
                    x,
                    z,
                    j * 47,
                    1.26,
                    'dry' if season == 'autumn' else 'green',
                    sink=0.012,
                )
            )
    return group


def split_bluff(season):
    winter = season == 'winter'
    ground = 'snowy' if winter else 'summer'
    wall = Bank('bluff-wall', 91)
    steps = Bank('basalt-steps', 218)
    return [
        part('bluff-wall', -4, 0, 0, state=ground),
        part('brook-falls', state='ice' if winter else 'flow'),
        part('basalt-steps', 4, 0, 0, state=ground),
        plant(
            wall, 'blue-spruce', -0.37, -1.41, -73, 0.59, 'snowy' if winter else 'green', offset=(-4, 0)
        ),
        plant(wall, 'fir-sapling', 0.78, -1.23, 49, 1.19, 'snowy' if winter else 'green', offset=(-4, 0)),
        plant(
            steps,
            'mountain-rowan',
            0.12,
            -1.49,
            -71,
            0.49,
            'snowy' if winter else 'fruiting',
            offset=(4, 0),
        ),
        plant(
            steps,
            'glacial-erratic',
            -0.86,
            1.43,
            -36,
            0.56,
            'snowy' if winter else 'mossy',
            offset=(4, 0),
        ),
        plant(wall, 'oak-stump', 0.43, 1.24, 52, 0.79, 'snowy' if winter else 'shoots', offset=(-4, 0)),
    ]


def tarn(season):
    winter = season == 'winter'
    water = 'ice' if winter else 'flow'
    result = []
    # On the north-west tile the only wet corner is +X,+Z. Rotate that
    # corner towards the middle to close the other three sides of the lake.
    for x, z, yaw in [(-4, -4, 0), (4, -4, -90), (-4, 4, 90), (4, 4, 180)]:
        result.append(part('shore-cove', x, 0, z, yaw, state=water))
    for name, x, z, yaw in [
        ('willow-roots', 0, -4, 0),
        ('mudflats', 4, 0, -90),
        ('shingle-bank', -4, 0, 90),
        ('shell-beach', 0, 4, 180),
    ]:
        result.append(part(name, x, 0, z, yaw, state=water))
    result.append(part('open-water' if season == 'spring' else 'beaver-lodge', state=water))
    corner = Shore('shore-cove', 180, 'flow')
    result.extend(
        [
            plant(
                corner,
                'mountain-rowan',
                -0.61,
                -0.38,
                141,
                0.97,
                'snowy' if winter else 'flowering' if season == 'spring' else 'distant',
                offset=(-4, -4),
            ),
            part(
                'glacial-erratic',
                3.49,
                corner.surface(-0.01, 0.51) - 0.106,
                -4.01,
                61,
                0.77,
                state='snowy' if winter else 'dry',
            ),
            part(
                'fallen-birch',
                -4.36,
                corner.surface(-0.15, -0.36) - 0.043,
                4.15,
                24,
                0.76,
                state='snowy' if winter else 'dry',
            ),
        ]
    )
    result.append(
        part(
            'wind-hawthorn',
            4.74,
            corner.surface(-0.79, -0.74) - 0.061,
            -4.79,
            -22,
            0.82,
            state='bare' if winter else 'distant',
        )
    )
    return result


def crossing(season):
    winter = season == 'winter'
    water = 'ice' if winter else 'flow'
    path = 'snowy' if winter else 'earth'
    return [
        part('moor-rise', -4, 0, -2, state='snowy' if winter else 'summer'),
        part('brook-rapids', 0, 0, -2, state=water),
        part('trail-rise', 4, 0, -2, state=path),
        part('trail-end', -4, 0, 2, 90, state=path),
        part('brook-crossing', 0, 0, 2, state='ice' if winter else 'bridge'),
        part('trail-turn', 4, 0, 2, 90, state=path),
        plant(
            Hill('moor-rise', 33),
            'crabapple',
            -0.68,
            -0.69,
            47,
            0.79,
            'snowy' if winter else 'distant',
            sink=0.062,
            offset=(-4, -2),
        ),
        part('oak-stump', 5.04, -0.018, 2.49, 73, 0.79, state='snowy' if winter else 'cut'),
    ]


def ridgeline(season):
    low = season == 'distant'
    winter = season == 'winter'
    surface = 'snowy' if winter else season
    larch = 'snowy' if winter else 'autumn' if season == 'autumn' else 'distant' if low else 'green'
    end = Hill('ridge-end', 72, surface, 8, low)
    group = [
        part('ridge-end', -8, 0, 0, 180, state=surface),
        part('shepherd-pass', state=surface),
        part('ridge-end', 8, 0, 0, state=surface),
        plant(end, 'golden-larch', -0.38, 1.58, 173, 0.71, larch, offset=(8, 0), sink=0.17),
        # The flat sole follows the hillside instead of projecting from it.
        part(
            'glacial-erratic',
            -7.69,
            end.surface(-0.31, -1.47) - 0.171,
            1.47,
            scale=1.04,
            angles=(0, 46, 4),
            state='snowy' if winter else 'dry',
        ),
        part(
            'wind-hawthorn',
            -10.48,
            end.surface(2.48, 0.94) - 0.085,
            -0.94,
            32,
            0.89,
            state='bare' if winter else 'autumn' if season == 'autumn' else 'distant',
        ),
    ]
    return group


def landing(season):
    winter = season == 'winter'
    water = 'ice' if winter else 'flow'
    path = 'snowy' if winter else 'earth'
    wood = Clearing('forest-floor', 213)
    return [
        part('forest-floor', -4, 0, -2, state='snowy' if winter else 'summer'),
        part('brook-bend', 0, 0, -2, state=water),
        part('trail-straight', 4, 0, -2, state=path),
        part('rock-pools', -4, 0, 2, state=water),
        part('brook-mouth', 0, 0, 2, state=water),
        part('landing-beach', 4, 0, 2, state=water),
        plant(
            wood,
            'mountain-rowan',
            -0.77,
            -0.52,
            -12,
            0.86,
            'snowy' if winter else 'summer',
            offset=(-4, -2),
        ),
        part('fir-sapling', 2.91, -0.021, -1.48, 91, 1.28, state='snowy' if winter else 'green'),
        part('oak-stump', 5.18, -0.016, -0.73, -26, 0.69, state='snowy' if winter else 'cut'),
    ]


def tunnel(season):
    winter = season == 'winter'
    path = 'snowy' if winter else 'earth'
    land = 'snowy' if winter else 'green'
    # Sink its own floor under the worn surface of the path.
    group = [part('karst-passage', 0, -0.055, 0, state='snowy' if winter else 'summer')]
    for z in (-2, 2):
        group.append(part('trail-straight', 0, 0, z, state=path))
        for x in (-4, 4):
            group.append(part('meadow-ground', x, 0, z, 90 if x * z < 0 else 180, state=land))
    return group + [
        part('blue-spruce', -4.82, -0.024, 1.36, 52, 0.77, state='snowy' if winter else 'green'),
        part('fir-sapling', 4.11, -0.021, 2.14, 143, 1.27, state='snowy' if winter else 'green'),
        part('glacial-erratic', 4.72, -0.078, 1.56, -18, 0.79, state='snowy' if winter else 'mossy'),
    ]


def oak_floor(season):
    winter = season == 'winter'
    leaf = 'autumn' if season == 'autumn' else 'summer'
    wood = Clearing('forest-floor', 213)
    group = [
        part('forest-floor', state='snowy' if winter else leaf),
        plant(
            wood,
            'pasture-oak',
            -0.77,
            -0.52,
            82,
            0.52,
            'snowy' if winter else 'bare' if season == 'spring' else leaf,
        ),
        plant(wood, 'glacial-erratic', 1.08, -0.73, 33, 0.56, 'snowy' if winter else 'mossy', sink=0.077),
        plant(wood, 'fallen-birch', -0.36, 0.96, 16, 0.72, 'snowy' if winter else 'brackets', sink=0.079),
        plant(wood, 'oak-stump', 1.29, 0.49, 58, 0.59, 'snowy' if winter else 'shoots', sink=0.044),
    ]
    if not winter:
        group.extend(
            [
                plant(
                    wood,
                    'lady-fern',
                    -0.94,
                    0.34,
                    33,
                    1.04,
                    {'spring': 'curled', 'summer': 'green', 'autumn': 'autumn'}[season],
                ),
                plant(
                    wood, 'lady-fern', 0.62, -0.14, 119, 0.78, 'autumn' if season == 'autumn' else 'green'
                ),
                plant(
                    wood,
                    'fine-fescue',
                    1.37,
                    0.021,
                    88,
                    1.03,
                    'dry' if season == 'autumn' else 'green',
                    sink=0.008,
                ),
            ]
        )
        if season == 'autumn':
            group.extend(
                [
                    plant(wood, 'fly-agarics', 0.54, 1.22, 22, 1.07, 'grown', sink=0.012),
                    plant(wood, 'oak-leaf-drift', 0.13, 0.61, 32, 0.71, 'autumn', sink=0.029),
                ]
            )
        if season == 'spring':
            group.append(plant(wood, 'wood-bluebell', 0.51, 1.17, -17, 1.34, 'indigo', sink=0.015))
    return group


def baths(season):
    land = Tufa('mineral-spring', 691)
    winter = season == 'winter'
    return [
        part('mineral-spring', state='snowy' if winter else 'dry' if season == 'autumn' else 'flow'),
        plant(
            land,
            'golden-larch',
            -1.41,
            -1.56,
            11,
            0.56,
            'snowy' if winter else 'autumn' if season == 'autumn' else 'green',
        ),
        plant(land, 'fir-sapling', -1.75, -0.23, -38, 0.89, 'snowy' if winter else 'green'),
        plant(land, 'fir-sapling', 1.39, -1.68, 71, 1.25, 'snowy' if winter else 'green'),
        plant(
            land,
            'creeping-juniper',
            1.66,
            0.33,
            81,
            0.43,
            'snowy' if winter else 'fruiting' if season == 'autumn' else 'green',
        ),
    ]


SPRING = ('spring', 'Spring', 'The first growth appears.')
SUMMER = ('summer', 'Summer', 'Full foliage in summer.')
AUTUMN = ('autumn', 'Autumn', 'Leaves turn to autumn colours.')
WINTER = ('winter', 'Winter', 'Snow settles on the ground and branches.')


def make(add):
    items = [
        (
            'larch-falls',
            'Larch falls',
            'Water features',
            'tree alpine waterfall cascade orchard larch rowan crabapple seasons',
            'A split waterfall framed by a larch, a rowan and a crabapple. All four seasons share one camera and the same tree placements.',
            larch_falls,
            (-18, 19),
            [
                ('spring', 'Spring', 'White and pink blossom on the banks.'),
                SUMMER,
                ('autumn', 'Autumn', 'Red fruit below a gold larch.'),
                ('winter', 'Winter', 'The falls freeze into curtains of ice.'),
            ],
        ),
        (
            'split-bluff',
            'Falls in the bluff',
            'Cliffs & caves',
            'cliff brook falls waterfall rock ledge basalt',
            'A split rock face and a basalt staircase fit either side of Twin falls. The back edge rises two metres.',
            split_bluff,
            (18, 19),
            [('summer', 'Summer', 'Rowan berries above running water.'), WINTER],
        ),
        (
            'beaver-lake',
            'Beaver lake',
            'Shorelines',
            'lake cove closed shore beaver lodge wetland island pond bank',
            'Four inward corners and four banks enclose a lake. Each side has a different waterline.',
            tarn,
            (25, 39),
            [
                ('summer', 'Summer', 'A beaver lodge sits among the reeds.'),
                ('spring', 'Before the lodge', 'The middle of the lake is open water.'),
                ('winter', 'Winter', 'Ice closes around the sticks.'),
            ],
        ),
        (
            'valley-crossing',
            'Valley crossing',
            'Hills & slopes',
            'path trail ford crossing bridge woodland brook slope hill walk',
            'A trail comes down the one-metre slope beside the rapids. At the foot of the hill it doubles back across the water.',
            crossing,
            (24, 31),
            [
                ('summer', 'Summer', 'A footbridge spans the brook.'),
                ('winter', 'Winter', 'The bridge spans a frozen stream.'),
            ],
        ),
        (
            'long-pass',
            'Through the high pass',
            'Hills & slopes',
            'mountain grassland trail pass ridge path highland hill sheep',
            'Three ridge sections form a 24 m skyline. The central trail is level at both ends.',
            ridgeline,
            (-42, 26),
            [
                ('summer', 'Summer', 'Green hills above a worn trail.'),
                AUTUMN,
                WINTER,
                ('distant', 'Summer, distant', 'Simplified summer slopes and trees.'),
            ],
        ),
        (
            'brook-landing',
            'Trail to the lake',
            'Shorelines',
            'beach river inlet estuary shore creek path landing riverbank',
            'A brook and a trail reach the same beach. The three shore tiles share a continuous open-water edge.',
            landing,
            (25, 34),
            [
                ('summer', 'Summer', 'The brook spills out between rock pools and sand.'),
                ('winter', 'Winter', 'The mouth of the stream is frozen.'),
            ],
        ),
        (
            'crag-road',
            'Under the mountain',
            'Cliffs & caves',
            'cave arch stone tunnel passage path trail mountain',
            'A path runs through both openings of the limestone arch. The grass and path tiles form a 12 × 8 m rectangle.',
            tunnel,
            (13, 16),
            [('summer', 'Summer', 'Climbing plants trail over the entrance.'), WINTER],
        ),
        (
            'oak-hollow',
            'Oak hollow',
            'Ground surfaces',
            'woodland forest leaves tree fern fungi mushrooms mossy roots seasons',
            'An oak grows from the exposed roots of the forest floor. The fern and fungi change with the season.',
            oak_floor,
            (27, 23),
            [
                ('spring', 'Early spring', 'Bluebells and curled fern beneath bare branches.'),
                SUMMER,
                ('autumn', 'Autumn', 'Fly agarics beside a fallen birch.'),
                WINTER,
            ],
        ),
        (
            'forest-springs',
            'Woodland springs',
            'Water features',
            'spa hot springs forest pool water winter snow thermal limestone',
            'A larch, two young firs and a juniper stand around the warm mineral springs.',
            baths,
            (-16, 28),
            [
                ('summer', 'High water', 'The pools reach the rims.'),
                ('autumn', 'Low water', 'Rusty streaks mark the old waterline.'),
                ('winter', 'Winter', 'The pools remain open under snow-laden firs.'),
            ],
        ),
    ]
    for key, name, section, tags, desc, build, view, choices in items:
        default = build(choices[0][0])
        variants = [choices[0]] + [(s, label, note, build(s)) for s, label, note in choices[1:]]
        lods = {'summer': 'distant'} if key == 'long-pass' else {}
        add(
            key,
            name,
            'Terrain',
            'terrain landscape nature scene environment arrangement ' + tags,
            desc,
            default,
            view,
            states=variants,
            section=section,
            summary=desc,
            lods=lods,
        )

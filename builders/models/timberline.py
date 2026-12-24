"""A winter skeleton determines each summer silhouette. All lengths in metres.

Branches attach to numbered knots on the trunk. Each fork gives the index,
absolute position of its outer crook and the radius of foliage it carries.
"""

from dataclasses import dataclass
from functools import partial
from math import cos, sin, tau
from random import Random

from mesh import Mesh, V, X, Y, basis, mix, tint, unit

from forestbrush import bough_snow, cloud, paint, pillow, roots, timber
from wildleaf import pip, radial


@dataclass(frozen=True)
class Tree:
    slug: str
    name: str
    look: str
    tags: str
    seed: int
    bark: str
    summer: tuple
    autumn: tuple
    spine: list
    limbs: list
    text: str
    flowers: tuple = ()
    fruit: str = ''
    view: tuple = (19, 14)


HONEY = ('894628', 'cf752b', 'edac36', 'ffd764')
EMBER = ('80243c', 'bd3330', 'e65a2d', 'ff9136')
LEAF = ('2e5540', '508142', '7ba342', 'b4ca53')
OLIVE = ('334d36', '627735', '849341', 'b4b858')


def trees():
    yield Tree(
        'pasture-oak',
        'Old pasture oak',
        'oak',
        'oak broadleaf ancient spreading meadow',
        37,
        '79523a',
        OLIVE,
        ('763e29', '995626', 'c47a2e', 'e59c3b'),
        [
            (0, 0, 0, 0.63),
            (-0.18, 0.83, 0.05, 0.482),
            (-0.25, 1.7, -0.08, 0.411),
            (0.11, 2.47, -0.12, 0.31),
            (0.26, 3.36, -0.31, 0.26),
            (-0.25, 4.16, -0.55, 0.154),
            (-0.37, 5.04, -0.49, 0.063),
        ],
        [
            (2, -3.61, 2.86, 1.06, 1.29),
            (2, 2.88, 3.15, 2.18, 1.34),
            (3, -1.1, 3.29, -2.69, 1.51),
            (3, 3.12, 3.34, -1.58, 1.38),
            (3, -1.37, 3.65, 2.37, 1.43),
            (4, 0.97, 4.61, 1.43, 1.52),
            (4, -2.33, 4.58, -0.26, 1.47),
            (5, 1.42, 5.07, -1.52, 1.48),
            (5, -0.34, 5.93, 0.17, 1.32),
        ],
        'A broad old oak with a low left limb, gnarled forks and seven exposed roots. Plant at the root flare.',
    )
    yield Tree(
        'crabapple',
        'Orchard crabapple',
        'apple',
        'crabapple apple orchard fruit pink blossom',
        17,
        '815237',
        LEAF,
        HONEY,
        [
            (0, 0, 0, 0.25),
            (0.086, 0.49, 0.03, 0.175),
            (-0.12, 1.12, -0.02, 0.148),
            (0.0, 1.68, -0.07, 0.113),
            (-0.21, 2.18, -0.16, 0.097),
            (-0.39, 2.62, -0.06, 0.054),
        ],
        [
            (2, -1.45, 1.75, 0.39, 0.69),
            (2, 1.48, 1.86, 0.42, 0.73),
            (2, -0.43, 1.64, -1.31, 0.76),
            (3, 0.81, 2.09, -1.07, 0.67),
            (3, -0.26, 2.13, 1.26, 0.64),
            (4, -1.35, 2.57, -0.48, 0.68),
            (4, 0.91, 2.77, 0.31, 0.74),
            (4, -0.34, 3.22, 0.17, 0.64),
        ],
        'A crooked orchard tree under blush-pink blossom. The low fork and planting point stay fixed through the year.',
        ('f890a3', 'ffcfcb', 'fff3db'),
        'd43028',
        (20, 14),
    )
    yield Tree(
        'sugar-maple',
        'Sugar maple',
        'maple',
        'maple red scarlet forest deciduous canada',
        88,
        '764a38',
        ('24543c', '417f3b', '6aa637', 'a4c943'),
        EMBER,
        [
            (0, 0, 0, 0.374),
            (0.043, 1.04, 0.021, 0.281),
            (0.135, 2.19, 0.087, 0.218),
            (0.08, 3.13, 0.13, 0.192),
            (-0.19, 4.18, 0.044, 0.138),
            (-0.26, 5.05, -0.08, 0.085),
            (-0.13, 5.98, 0.05, 0.05),
        ],
        [
            (2, -2.17, 3.31, -0.13, 1.03),
            (2, 1.96, 3.37, 1.14, 1.16),
            (2, -0.64, 3.42, 1.96, 1.03),
            (3, 0.51, 3.93, -1.76, 1.41),
            (3, -1.61, 4.74, -1.17, 1.17),
            (3, 1.7, 4.76, -0.15, 1.18),
            (4, -0.99, 5.16, 1.34, 1.1),
            (4, 0.77, 5.31, 1.01, 0.87),
            (5, -0.15, 6.11, 0.28, 0.96),
        ],
        'A five-lobed maple with a tall central leader and a scarlet autumn crown. The roots meet at the origin.',
    )
    yield Tree(
        'quaking-aspen',
        'Quaking aspen',
        'aspen',
        'aspen poplar silver pale trunk grove',
        24,
        'eee3ce',
        ('376837', '658e41', '97b748', 'c8dc63'),
        HONEY,
        [
            (0, 0, 0, 0.215),
            (-0.055, 1.1, 0.11, 0.152),
            (0.035, 2.39, 0.06, 0.134),
            (0.16, 3.64, 0.18, 0.108),
            (0.22, 4.95, 0.03, 0.088),
            (0.12, 6.15, -0.03, 0.054),
            (0.26, 7.68, 0.06, 0.031),
        ],
        [
            (2, -0.98, 3.31, 0.11, 0.72),
            (2, 0.87, 3.87, 0.65, 0.78),
            (3, -0.31, 4.73, -0.83, 0.82),
            (3, -0.87, 5.16, 0.54, 0.76),
            (4, 1.17, 5.71, 0.15, 0.94),
            (4, 0.15, 6.56, 0.84, 0.84),
            (5, -0.71, 6.88, -0.12, 0.79),
            (5, 0.26, 7.69, 0.06, 0.69),
        ],
        'A slim white trunk under a high, narrow crown. Dark horizontal marks break up the pale bark.',
    )
    yield Tree(
        'fan-ginkgo',
        'Fan-leaf ginkgo',
        'ginkgo',
        'ginkgo maidenhair golden fan avenue',
        91,
        '906549',
        ('49732d', '678c26', '98b637', 'c4d341'),
        ('ae691e', 'e2a10e', 'ffcb16', 'fff05c'),
        [
            (0, 0, 0, 0.319),
            (0.05, 1.42, 0.04, 0.241),
            (-0.02, 2.13, 0.03, 0.19),
            (-0.17, 3.66, 0.04, 0.137),
            (0.09, 4.85, -0.17, 0.12),
            (0.22, 5.88, -0.12, 0.074),
            (0.31, 6.51, -0.1, 0.028),
        ],
        [
            (2, -1.49, 2.98, -0.69, 0.93),
            (2, 1.92, 3.15, -0.38, 0.93),
            (2, -0.62, 3.39, 1.44, 0.79),
            (2, 0.76, 3.91, 1.1, 0.68),
            (3, -1.38, 4.19, 0.66, 0.95),
            (3, 0.24, 4.32, -1.49, 0.89),
            (3, 1.28, 4.74, 0.38, 1.07),
            (4, -0.65, 5.65, -0.23, 0.84),
            (4, 0.74, 5.64, 0.26, 0.65),
            (5, 0.32, 6.62, 0, 0.61),
        ],
        'Tiers of fan-shaped leaves turn luminous yellow in autumn. Centre on a verge or avenue.',
    )
    yield Tree(
        'white-magnolia',
        'Star magnolia',
        'magnolia',
        'magnolia white blossom pale park garden',
        66,
        '8c654d',
        ('254632', '42673e', '67944c', 'abc056'),
        HONEY,
        [
            (0, 0, 0, 0.233),
            (-0.13, 0.46, -0.09, 0.168),
            (0.11, 1.02, -0.05, 0.137),
            (0.31, 1.61, -0.02, 0.108),
            (0.22, 2.19, -0.039, 0.065),
            (0.36, 2.72, 0.068, 0.038),
        ],
        [
            (1, -1.31, 1.44, -0.16, 0.56),
            (1, -0.63, 1.76, 1.12, 0.48),
            (2, -0.63, 2.03, -1.01, 0.67),
            (2, 1.39, 1.81, 0.61, 0.69),
            (3, 1.45, 2.47, -0.59, 0.51),
            (3, -0.41, 2.68, 0.35, 0.67),
            (4, 0.42, 3.19, 0, 0.68),
        ],
        'A small spreading tree with ivory stars on an open network of slender branches. Plant at the low fork.',
        ('fcf7eb', 'fff6e9', 'f4cfce'),
    )
    yield Tree(
        'wind-hawthorn',
        'Windblown hawthorn',
        'thorn',
        'windswept hawthorn hill hedgerow blossom berries',
        53,
        '735143',
        OLIVE,
        ('6d2f22', '9f4b32', 'ba672e', 'dd8a31'),
        [
            (0, 0, 0, 0.286),
            (0.19, 0.49, -0.06, 0.221),
            (0.32, 0.87, -0.12, 0.18),
            (0.74, 1.52, -0.04, 0.114),
            (1.12, 1.87, -0.14, 0.092),
            (1.86, 2.19, -0.22, 0.051),
        ],
        [
            (2, -0.48, 1.58, 0.28, 0.47),
            (2, 1.61, 1.23, 0.72, 0.64),
            (2, 1.39, 1.54, -0.85, 0.51),
            (3, 2.29, 1.94, 0.41, 0.56),
            (4, 0.83, 2.34, -0.41, 0.68),
            (4, 1.69, 2.48, 0.44, 0.65),
            (5, 2.87, 2.37, -0.21, 0.66),
        ],
        'The trunk bows into a low crown. Orient +X downwind along a ridge or a boundary.',
        ('fff6d9', 'fffbf2', 'ffe7d8'),
        'b11b1b',
        (18, 13),
    )
    yield Tree(
        'mountain-rowan',
        'Mountain rowan',
        'rowan',
        'rowan mountain ash berries red orange',
        264,
        '876951',
        LEAF,
        EMBER,
        [
            (0, 0, 0, 0.206),
            (-0.057, 0.94, 0.04, 0.156),
            (-0.03, 1.76, 0.02, 0.134),
            (0.12, 2.51, -0.09, 0.091),
            (0.27, 3.18, -0.07, 0.074),
            (0.22, 4.18, -0.06, 0.042),
        ],
        [
            (2, -1.43, 2.35, 0.37, 0.71),
            (2, 0.75, 2.27, 1.09, 0.75),
            (3, 1.37, 3.07, -0.39, 0.77),
            (3, -0.47, 3.23, -1.01, 0.91),
            (3, -0.79, 3.62, 0.74, 0.72),
            (4, 0.56, 3.73, 0.71, 0.72),
            (4, 0.12, 4.58, 0.03, 0.70),
        ],
        'Orange-red berry clusters hang below an irregular crown on a slim grey trunk.',
        ('fffce6', 'ffe8bd', 'f4f2d2'),
        'ff5423',
    )


def cover(species, state):
    if state in ('bare', 'snowy', 'burnt'):
        return None, None
    if state == 'flowering':
        if species.look == 'apple':
            return ('8e3d5a', 'd36c88', 'f7a6ab', 'ffe6cb'), species.flowers
        if species.look == 'magnolia':
            return ('975953', 'dba8a3', 'f2e0d8', 'fff9e8'), species.flowers
        return species.summer, species.flowers
    return (species.autumn if state == 'autumn' else species.summer), None


def ornament(m, species, state, centre, r, rng):
    """Blossom stars and short fruiting spurs on the outside of the crown."""
    flowering = state == 'flowering'
    if flowering:
        normal = unit(centre * V(0.43, 0, 0.43) + Y * rng.uniform(0.05, 0.88))
        B = basis(normal)
        size = 0.103 if species.look == 'magnolia' else 0.072 if species.look == 'apple' else 0.042
        amount = 7 if species.look == 'magnolia' else 5
        for k in range(amount):
            a = k * tau / amount
            d = B @ [cos(a), sin(a), 0]
            w = V(-sin(a), cos(a), 0)
            c = rng.choice(species.flowers)
            edge = centre + size * (d * 0.69 + normal * 0.21)
            side = B @ w * size * 0.4
            m.face(
                [centre, edge - side, centre + size * (d + normal * 0.39), edge + side],
                ['eba99c', c, 'fff9ef', c],
                normal,
            )
        pip(m, centre + normal * size * 0.23, size * 0.2, 'ffa739', normal, sides=4)
    else:
        apple = species.look == 'apple'
        r = 0.073 if apple else 0.036
        m.cylinder(centre, centre + Y * (r + 0.28), r * 0.077, '7b5439', n=4)
        c = tint(species.fruit, rng.uniform(0.79, 1.3))
        if apple:
            m.lathe(
                centre,
                [
                    (0.022, -0.065, 'a52d26'),
                    (0.07, -0.023, c),
                    (0.074, 0.022, c),
                    (0.042, 0.067, tint(c, 1.17)),
                    (0.008, 0.051, 'db7331'),
                ],
                6,
                c,
                smooth=True,
            )
        else:
            for j in range(5):
                pip(
                    m,
                    centre + radial(j * 2.4) * 0.035 - Y * 0.016 * (j % 3),
                    r,
                    tint(c, 0.87 + 0.066 * j),
                    sides=5,
                )


def deciduous(species, state, far=False):
    palette, blooms = cover(species, state)
    d = species.spine
    style = species.look
    burnt = state == 'burnt'
    snow = state == 'snowy'
    char = '352f32' if burnt else species.bark
    bark = 'char' if burnt else style
    m = Mesh(rough=0.91, both=bool(palette), cut=bool(palette), paint=paint(bark, palette, blooms))
    rng = Random(species.seed)
    points = [V(*p[:3]) for p in d]
    rs = [p[3] for p in d]
    roots(m, rs[0], char, rng, far)
    timber(m, points, rs, char, 7 if far else 10, end='84705e' if burnt else None)
    if snow:
        bough_snow(m, points, rs, rng)
        for i in range(7):
            r = rs[0]
            pillow(m, radial(0.9 * i) * r * 1.15 + Y * r * 0.236, r * V(1.2, 0.218, 1.17), rng, 17)

    for index, (k, x, y, z, r) in enumerate(species.limbs):
        # Keep bark and structural random draws independent of the season.
        forks = Random(species.seed * 50 + index)
        decoration = Random(species.seed * 600 + index)
        start = points[k]
        end = V(x, y, z)
        out = unit((end - start) * V(1, 0, 1))
        side = V(-out[2], 0, out[0])
        bend = r * (side * forks.uniform(-0.28, 0.31) - Y * forks.uniform(0.09, 0.29))
        elbow = mix(start, end, 0.45) + bend
        wrist = mix(elbow, end, 0.59) + Y * r * forks.uniform(-0.25, 0.13) - bend * 0.36
        path = [start, elbow, wrist, end]
        thick = min(rs[k] * 0.68, 0.14 * r)
        radii = [thick, thick * 0.76, thick * 0.47, thick * 0.23]
        timber(m, path, radii, char, 4 if far else 6, grain=not far, end='786151' if burnt else None)
        if snow:
            bough_snow(m, path, radii, decoration)
        for j in range(3):
            arm = side * [-1, 1, 0.0][j]
            root = wrist if j < 2 else end
            offset = r * (
                arm * forks.uniform(0.54, 0.84)
                + out * forks.uniform(-0.24, 0.27)
                + Y * forks.uniform(0.19, 0.59)
            )
            if style == 'thorn':
                offset += X * 0.46 * r
            if j == 2:
                offset = Y * r * 0.74 + out * r * 0.13
            tip = end + offset
            hinge = mix(root, tip, 0.68) + r * (arm * 0.132 - 0.163 * Y)
            tr = [thick * 0.46, thick * 0.258, thick * 0.094]
            if burnt and (index + 3 * j) % 5 == 2:
                continue
            if not far:
                timber(
                    m,
                    [root, hinge, mix(hinge, tip, 0.44) if burnt else tip],
                    tr,
                    char,
                    4,
                    grain=False,
                    end='a48972' if burnt else None,
                )
                if snow:
                    bough_snow(m, [root, hinge, tip], tr, decoration)
            if not palette:
                if burnt:
                    if (index + j) % 3 == 0:
                        p = mix(hinge, tip, 0.44)
                        m.cylinder(p, p + (arm + out + Y) * r * 0.08, [tr[-1], 0.001], 'ad866b', n=4)
                    continue
                for l in range(4):
                    parent = mix(hinge, tip, l * 0.28)
                    twig = Random(1000 * index + 19 * l + 2 * j)
                    v = radial(l * 2.4 + index * 1.57 + j * 2 + twig.uniform(-0.46, 0.46)) * r
                    node = parent + v * twig.uniform(0.12, 0.44) + Y * r * twig.uniform(-0.02, 0.25)
                    top = node + v * twig.uniform(-0.07, 0.24) + Y * r * twig.uniform(0.13, 0.42)
                    radius = max(0.009, thick * 0.11)
                    timber(m, [parent, node, top], [radius, radius * 0.66, radius * 0.21], char, 4, grain=False)
                    fork = (
                        node
                        + twig.uniform(0.06, 0.23) * r * Y
                        + side * (twig.uniform(0.11, 0.27) * r * (-1) ** l)
                    )
                    m.cylinder(node, fork, [radius * 0.71, radius * 0.14], char, n=4)
                    if snow and l % 2 == 0:
                        bough_snow(m, [parent, node], [radius, radius * 0.66], decoration)
                        if l == 0:
                            pillow(m, parent + Y * 0.038 * r, r * V(0.256, 0.106, 0.246), decoration, 13)
                continue
            h = 0.78 if style == 'aspen' else 0.38 if style == 'thorn' else 0.53
            rad = V(0.8, h, 0.79) * r * forks.uniform(0.86, 1.14)
            if style == 'magnolia' and blooms:
                rad *= 0.67
            centre = mix(hinge, tip, 0.87)
            cloud(m, centre, rad, decoration, strength=decoration.uniform(0.91, 1.13), far=far, sprays=14)
            if state == 'fruiting' and far:
                for f in (-1, 1):
                    q = centre + rad * V(0.64 * f, -0.86, 0.29)
                    pip(m, q, 0.071, species.fruit, sides=5)
            if state in ('fruiting', 'flowering') and not far:
                for l in range(6 if blooms else 3):
                    a = l * 2.4 + j + index
                    q = centre + rad * (
                        radial(a) * (0.94 if blooms else 0.84)
                        + Y * (decoration.uniform(-0.31, 0.53) if blooms else -0.91)
                    )
                    ornament(m, species, state, q, r, decoration)
    return m


NOTES = {
    'summer': ('Summer', 'Full summer foliage on the same trunk and forks.'),
    'flowering': ('Flowering', 'Open blossom clusters along the outer twigs.'),
    'fruiting': ('Fruiting', 'Ripening fruit hangs just below the summer leaves.'),
    'autumn': ('Autumn', 'Warm autumn foliage on the same branches.'),
    'bare': ('Bare', 'The leaves have fallen, exposing the fine terminal forks.'),
    'snowy': ('Snowy', 'Uneven snow rests along the tops of the exposed limbs.'),
    'burnt': ('Burnt', 'Scorched bark and pale splinters on broken branches. The root remains in place.'),
}


def register(add, spec, callback, order):
    first = order[0]
    variants, lods = [], {}
    for s in order:
        label, text = NOTES[s]
        if s != first:
            variants.append((s, label, text, partial(callback, spec, s)))
        if s in ('summer', first):
            level = s + '-distant' if s != first else 'distant'
            lods[s] = level
            variants.append(
                (
                    level,
                    label + ' · distant',
                    'A lighter canopy for distant trees. Same root, trunk and main limbs.',
                    partial(callback, spec, s, True),
                )
            )
    add(
        spec.slug,
        spec.name,
        'Nature',
        'tree trees woodland forest environment ' + spec.tags,
        spec.text,
        partial(callback, spec, first),
        spec.view,
        base=(first, NOTES[first][0]),
        states=variants,
        lods=lods,
        section='Trees',
    )


def make(add):
    for spec in trees():
        order = ['summer', 'autumn', 'bare', 'snowy', 'burnt']
        if spec.flowers:
            order.insert(0, 'flowering')
        if spec.fruit:
            order.insert(2, 'fruiting')
        primary = {'maple': 'autumn', 'ginkgo': 'autumn', 'rowan': 'fruiting', 'thorn': 'summer'}.get(spec.look)
        if primary:
            order.remove(primary)
            order.insert(0, primary)
        register(add, spec, deciduous, order)

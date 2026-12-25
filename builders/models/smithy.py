"""The smith's cottage faces +Z. Fit the forge against its +X gable."""

from functools import partial

import thimblewick as t
from mesh import Mesh, V, X, Y, Z
from streets import round_door
from thimblewick import BOTH, CUT, DARK, GOLD, LIGHT, OAK, TEAL, disc, panel, stud
from village import blocks, stack
from village_houses import range_house


def anvil_sign(m, far):
    """Cut the gold anvil silhouette into three faces above a flared foot."""
    m.cylinder((0, 0, -0.069), (0, 0, 0.116), 0.547, DARK, 12)
    disc(m, 0, 0, 0.152, 0.498, GOLD, 12, 0.062)
    disc(m, 0, 0, 0.177, 0.443, TEAL, 12, 0.057)
    profile = [
        [(-0.367, 0.166), (0.309, 0.166), (0.309, 0.05), (-0.144, 0.05)],
        [(-0.156, 0.065), (0.193, 0.065), (0.131, -0.073), (-0.063, -0.073)],
        [(-0.064, -0.063), (0.131, -0.063), (0.248, -0.198), (-0.203, -0.198)],
    ]
    for i, outline in enumerate(profile):
        z = 0.195 + i * 0.008
        m.face([V(x, y, z) for x, y in outline], LIGHT, Z)
    if not far:
        for s in BOTH:
            stud(m, 0, 0.319 * s, 0.216, 0.05)
            for d in BOTH:
                stud(m, 0.343 * s, 0.145 * d, 0.207, 0.028)


def smith_house(far=False):
    m = Mesh(ao=0.535)
    range_house(
        m,
        7.5,
        3.444,
        "slate",
        "9e3330",
        [
            (-2.245, "f"),
            (0.165, "l"),
        ],
        [(-1.502, "s"), (1.668, "w")],
        ([(0, "s")], None),
        far,
    )
    # The single plinth covers the whole underside, including the feet
    # of the corner posts and the return around the forge ledger.
    m.faces = [f for f in m.faces if f[0][:, 1].max() > 0.0001]
    m.box((0.089, 0.046, 0), (7.952, 0.092, 5.266), "786862", b=0.094)
    m.box((1.34, 0.063, 2.814), (1.758, 0.126, 0.361), "998474")
    m.box((1.34, 0.128, 2.738), (1.695, 0.058, 0.457), "d6b996", b=0.013)
    door = Mesh()
    round_door(door, 1.34, 0.14, 1.34, 2.43, "9e3330", far, stones=not far)
    t.elevation(m, door, 0, 2.555)
    stack(m, -1.873, 4.732, 6.575, z=-0.091, far=far)
    if far:
        for angle in (0, 180, -90):
            veneer = Mesh()
            veneer.plane(V(0, 1.92, 0.022), 4.988 if angle == -90 else 7.49, 3.17, "ac9380")
            t.elevation(m, veneer, angle, 3.75 if angle == -90 else 2.50)
    # Thick masonry below the truss takes the hood ledger. Leave the
    # whole rectangle clear of timber and raised courses at hood height.
    wall = Mesh()
    wall.box((0, 1.765, 0.133), (4.948, 3.53, 0.334), "8b7870", skip="y")
    if not far:
        blocks(wall, 4.922, 3.412, 0.093, 0.315, 0.66, 10)
    else:
        panel(wall, 0, 1.814, 0.315, 4.93, 3.41, 0.042, "ae9181")
    wall.face([V(-2.463, 3.51, 0.278), V(2.463, 3.51, 0.278), V(0, 5.594, 0.278)], "f1d1a2", Z)
    for s in BOTH:
        wall.face(
            [V(s * 2.463, 3.51, z) for z in (0.278, -0.047)] + [V(0, 5.594, z) for z in (-0.047, 0.278)],
            OAK,
            s * X + Y,
        )
        wall.box((s * 2.467, 1.692, 0.136), (0.128, 3.384, 0.272), CUT, b=0.019, skip="y")
    web = Mesh()
    t.truss(web, 4.862, 3.512, 5.475, False)
    t.porthole(web, 0, 4.207, 0.105, 0.402, far)
    wall.put(web, 0.269 * Z)
    panel(wall, 0, 3.483, 0.392, 5.085, 0.186, 0.261, OAK)
    t.elevation(m, wall, 90, 3.75)
    for angle in (0, 180):
        wall = Mesh()
        panel(wall, 0, 3.18, 0.13, 7.28, 0.154, 0.169, CUT)
        if angle == 0:
            badge = Mesh()
            anvil_sign(badge, far)
            wall.put(badge, V(2.838, 2.054, 0.048))
        for x in (-0.551, 3.362):
            if angle and x < 0:
                continue
            panel(wall, x, 1.779, 0.093, 0.136, 2.897, 0.163, OAK)
        t.elevation(m, wall, angle, 2.5)
    return m


MODELS = {"wk-smiths-house": {"near": smith_house, "distant": partial(smith_house, True)}}

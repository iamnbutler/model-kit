"""Flint screens, a working wicket and hollyhock beds for Beckford's elm court.

Run beck_close.py to export these at the same pitch as the four street bays.
"""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from beck_garden import leaf
from beck_houses_detail import (
    BRASS,
    BRICK,
    COAL,
    EVERGREEN,
    FLINT,
    GILT,
    IVORY,
    MILK,
    PITCH,
    SANDSTONE,
    finish,
)
from beck_river import coping, vine
from mesh import Mesh, V, X, Y, Z, blend, rot, tint, unit
from thimblewick import BOTH, CUT, OAK, disc, panel

WALL = 2.5
HALF = WALL / 2
HINGE = V(-0.399, 0, 0.091)
SWING = -87


def brick_core(m, x, y, z, w, h, d, color=BRICK):
    m.box((x, y + h * 0.5, z), (w, h, d), color)


def screen(low=False, far=False):
    """Two-sided flushwork and brick piers with a through coping."""
    m = Mesh(ao=0.115)
    h = 1.026 if low else 1.882
    brick_core(m, 0, 0, 0, WALL - 0.024, 0.228, 0.312)
    brick_core(m, 0, 0.221, 0, WALL - 0.26, h - 0.221, 0.238, FLINT)
    m.box((0, 0.249, 0), (WALL, 0.093, 0.327), SANDSTONE)
    for s in BOTH:
        x = s * 1.11
        brick_core(m, x, 0.264, 0, 0.266, h - 0.267, 0.337)
        m.box((x, h - 0.122, 0), (0.28, 0.104, 0.382), SANDSTONE)
    m.box((0, h - 0.058, 0), (WALL - 0.26, 0.14, 0.268), BRICK)
    if far:
        m.box((0, h + 0.053, 0), (WALL, 0.112, 0.361), IVORY)
    else:
        coping(m, -HALF, HALF, h + 0.111, 0, 0.381, 7, SANDSTONE, h=0.114)
    if not low:
        m.box((0, 0.634, 0), (WALL - 0.26, 0.127, 0.311), BRICK)
        m.box((0, 1.604, 0), (WALL - 0.26, 0.097, 0.292), BRICK)
        # Inlaid diamonds of pale stone and dark knapped flint, on both faces.
        for side in BOTH:
            face = Mesh()
            for i in (-1, 0, 1):
                x = i * 0.569
                panel(face, x, 1.141, 0.14, 0.352, 0.352, 0.068, SANDSTONE, R=rot(45, Z))
                panel(face, x, 1.141, 0.153, 0.253, 0.253, 0.041, "3c4347", R=rot(45, Z))
                if not far:
                    panel(face, x, 1.141, 0.167, 0.107, 0.107, 0.044, MILK, R=rot(45, Z))
            if not far:
                for i, (x, d) in enumerate(
                    ((-0.928, 0.692), (-0.857, 0.392), (-0.746, 0.25), (0.807, 0.337), (0.965, 0.784))
                ):
                    vine(face, x, 1.952, 0.201, d, 43 + i + side)
            m.put(face, R=rot(90 - 90 * side))
    return finish(m, far)


def pier(m, x, y, far):
    """A narrow gatepost and rain cap occupying one side of the 1.25 m bay."""
    h = 2.032
    brick_core(m, x, y + 0.072, 0, 0.166, h - 0.072, 0.266)
    for k in (0.193, 1.693, 1.985):
        m.box((x, k + y, 0), (0.19, 0.106, 0.332), SANDSTONE)
    m.box((x, y + 0.076, 0), (0.178, 0.152, 0.31), PITCH)
    m.box((x, h + 0.052 + y, 0), (0.20, 0.124, 0.391), IVORY)
    m.lathe(
        (x, h + 0.102 + y, 0),
        [(0.087, 0), (0.083, 0.067), (0.038, 0.118), (0.089, 0.19), (0.061, 0.247), (0, 0.289)],
        6 if far else 8,
        "706253",
    )
    if not far:
        m.cylinder((x, y + 1.84, -0.158), (x, y + 1.84, 0.158), 0.063, BRASS, 8)


def wicket_leaf(far):
    """The iron ledges, thumb latch and stop beads move on the same two pintles."""
    m = Mesh(ao=0.065)
    n = 7
    pitch = 0.116
    for i in range(n):
        x = (i - 3) * pitch
        # Saw the heads of the planks along a shallow arc.
        u = x - pitch * 0.5 + 0.002
        v = x + pitch * 0.5 - 0.002
        a, b = (1.79 - 1.088 * q * q for q in (u, v))
        pts = [V(xx, y, 0.032) for xx, y in ((u, 0.072), (v, 0.072), (v, b), (u, a))]
        wood = ("226554", EVERGREEN, "25584d", "226253")[i % 4]
        for s in BOTH:
            m.face([p * V(1, 1, s) for p in pts], wood, Z * s)
        for j, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
            m.face([p, q, q - 0.064 * Z, p - 0.064 * Z], tint(wood, 0.682), [-Y, X, Y, -X][j])
        if not far:
            p, q = pts[3], pts[2]
            m.beam(p - 0.032 * Z + 0.006 * X, q - 0.032 * Z - 0.006 * X, 0.077, 0.031, "458368", Z)
    # A diagonal brace transfers weight from the latch to the bottom hinge.
    m.box((0, 0.337, -0.074), (0.787, 0.135, 0.099), OAK)
    m.box((0, 1.344, -0.078), (0.786, 0.125, 0.107), OAK)
    m.beam((-0.329, 0.389, -0.066), (0.331, 1.29, -0.066), 0.081, 0.117, CUT, Z)
    for y in (0.337, 1.344):
        panel(m, -0.103, y, 0.074, 0.593, 0.083, 0.067, COAL)
        disc(m, 0.19, y, 0.082, 0.063, COAL, 8, 0.085)
        m.cylinder(HINGE + Y * (y - 0.067), HINGE + Y * (y + 0.067), 0.026, "515450", 8)
        if not far:
            for x in (-0.314, -0.088, 0.193):
                disc(m, x, y, 0.092, 0.027, BRASS, 6, 0.031)
    disc(m, 0.302, 0.935, 0.057, 0.074, COAL, 10, 0.057)
    disc(m, 0.302, 0.935, 0.111, 0.033, BRASS, 7, 0.078)
    m.box((0.223, 0.929, 0.097), (0.196, 0.044, 0.048), GILT)
    if not far:
        # A small brass oval carries the finger ring.
        disc(m, 0, 1.566, 0.053, 0.085, BRASS, 12, 0.047)
        disc(m, 0, 1.572, 0.089, 0.029, GILT, 8, 0.047)
        m.pipe(
            [
                V(0.062 * cos(t), 1.506 + 0.067 * sin(t), 0.094 - 0.017 * sin(t))
                for t in np.linspace(0, tau, 12, endpoint=False)
            ],
            0.013,
            GILT,
            4,
            closed=True,
        )
    return finish(m, far)


def wicket(state="swing", far=False):
    step = 0.3125 if state == "step" else 0
    m = Mesh(ao=0.078)
    for s in BOTH:
        pier(m, 0.525 * s, 0, far)
    for y in (0.337, 1.344):
        # The left post carries the lower and upper straps through the jamb.
        for side in BOTH:
            y1 = y + 0.096 * side
            m.box((-0.452, y1, 0.091), (0.117, 0.038, 0.074), COAL)
            m.cylinder(HINGE + Y * (y + side * 0.085), HINGE + Y * (y + side * 0.06), 0.019, BRASS, 6)
    if step:
        # A doorstep on the lower (-X) side completes the high half.
        # Map the two courses above the shared atlas origin even though the
        # lower shoe sits below the hinge datum.
        first = len(m.faces)
        brick_core(m, -0.3125, -step, 0, 0.58, step - 0.063, 0.291)
        for p, _, uv, _, n, _ in m.faces[first:]:
            if abs(n[1]) < 0.2:
                uv[:, 0] = 127.5 + 42 * p[:, 0 if abs(n[2]) > 0.5 else 2]
                uv[:, 1] = 509 - 28 * (p[:, 1] + step)
        m.box((-0.3125, -0.037, 0), (0.625, 0.074, 0.325), SANDSTONE)
        m.box((-0.3125, -step * 0.8, 0.29275), (0.60, step * 0.4, 0.2945), PITCH)
        m.box((-0.3125, -step * 0.58, 0.301), (0.616, step * 0.16 + 0.012, 0.311), IVORY)
    fixed = finish(m, far)
    leaf_mesh = wicket_leaf(far)
    if state == "swing":
        # Ease away from the stop and pause at full travel.
        arc = [(i / 12, SWING * (1 - cos(pi * i / 18)) / 2, 0, 0) for i in range(19)]
        keys = arc + [(4.5 - t, a, b, c) for t, a, b, c in reversed(arc)]
        fixed.joint(len(fixed.faces), "Wicket", HINGE, keys)
    rotation = rot(SWING if state == "open" else 0)
    fixed.put(leaf_mesh, HINGE - rotation @ HINGE, rotation)
    return fixed


def bloom(m, o, n, phase, color, far):
    """A shallow trumpet with five folded petals and golden pollen."""
    n = unit(n)
    u = unit(np.cross(n, X if abs(n[0]) < 0.9 else Z))
    v = np.cross(n, u)
    if far:
        m.lathe(
            o,
            [(0.006, -0.013), (0.113, 0.065, color), (0.0, 0.012, "fdd078")],
            6,
            "792e42",
            axis=n,
            caps=False,
        )
        return
    for j in range(5):
        t = phase + j * tau / 5
        d = cos(t) * u + sin(t) * v
        a = cos(t) * v - sin(t) * u
        heart = o + 0.019 * d
        tip = o + 0.133 * d + 0.068 * n
        for s in BOTH:
            m.face(
                [heart, o + 0.076 * d + s * 0.061 * a + 0.03 * n, tip + s * 0.041 * a - 0.01 * d, tip],
                ["902339", color, blend(color, "ffedd6", 0.298), color],
                n,
            )
    m.lathe(
        o, [(0.024, -0.027), (0.024, 0.031, "ffac32"), (0.015, 0.047, "ffe678")], 5, "819537", axis=n
    )


def hollyhocks(m, far):
    """Spirals of single flowers, from open lower blooms to tight green buds."""
    rng = Random(719)
    for i in range(6):
        x = -0.939 + i * 0.378
        z = 0.148 if i % 2 else -0.196
        root = V(x, 0.296, z)
        h = (1.243, 1.029, 1.508, 1.113, 1.422, 0.861)[i]
        tip = V(0.085 * sin(i * 7), h, 0.072 * cos(i * 4))
        shade = ("ad2c54", "ffc2aa", "f4dfb9", "bf396d", "de6e83", "ffeac2")[i]
        phase = rng.uniform(0, tau)

        def node(t, root=root, tip=tip):
            return root + tip * t + Z * 0.061 * sin(t * pi)

        m.pipe([node(t) for t in np.linspace(0, 1, 6)], np.linspace(0.024, 0.012, 6), "567140", 4)
        for j in range(9):
            t = phase + j * 2.397
            foot = node(0.073 + 0.064 * j)
            direction = V(cos(t), 0.489 + 0.161 * sin(3 * t), sin(t))
            length = 0.252 - 0.013 * j
            p = foot + direction * 0.044
            m.cylinder(foot, p + 0.012 * direction, 0.011, "54732e", 3, caps=False)
            leaf(
                m, p, p + direction * length, length * 0.455, ("517532", "6b8c3a", "5a863e")[j % 3], far
            )
        for j in range(4):
            t = phase + j * 2.399
            foot = node(0.446 + 0.131 * j)
            n = V(cos(t), 0.349 + j * 0.187, sin(t))
            p = foot + 0.123 * n
            m.cylinder(foot, p, 0.012, "73963d", 4, caps=False)
            bloom(m, p, n, t, shade, far)
        for j in range(3):
            t = j * 3.07 + phase
            foot = node(0.904 + 0.044 * j)
            m.lathe(
                foot,
                [(0.023, 0), (0.057, 0.082), (0.042, 0.14, shade), (0, 0.163, shade)],
                5,
                "618230",
                axis=V(0.55 * cos(t), 0.835, 0.55 * sin(t)),
            )
    # Front rosettes and a few low cups soften the coping.
    for i in range(7):
        o = V(-0.956 + i * 0.314, 0.309, 0.338)
        for j in range(5):
            a = j * 2.399 + i * 0.69
            leaf(m, o, o + V(0.213 * cos(a), 0.117 + 0.044 * j, 0.178 * sin(a)), 0.077, "548336", far)
        p = o + V(0.041, 0.271, 0.077)
        m.cylinder(o, p, 0.012, "708633", 4, caps=False)
        bloom(m, p, Y + Z, i * 0.51, ("ffc566", "f09a77", "fff4c0")[i % 3], far)


def planter(plant=True, far=False):
    """Brick edging, a level surface for loose plants and worn stone coping."""
    m = Mesh(ao=0.074)
    brick_core(m, 0, 0, 0, 2.404, 0.284, 1.152)
    m.box((0, 0.29, 0), (2.264, 0.05, 0.982), "75513c")
    for s in BOTH:
        if far:
            m.box((0, 0.334, s * 0.536), (2.5, 0.116, 0.178), SANDSTONE)
            m.box((1.159 * s, 0.334, 0), (0.182, 0.116, 0.89), SANDSTONE)
        else:
            coping(m, -1.25, 1.25, 0.392, s * 0.536, 0.178, 7, SANDSTONE, h=0.116, seed=40 + s)
            short = Mesh()
            coping(short, -0.447, 0.447, 0.392, 0, 0.182, 3, SANDSTONE, h=0.116, seed=73 + s)
            m.put(short, 1.159 * s * X, rot(90))
    if not far:
        rng = Random(312)
        pebbles = []
        for _ in range(51):
            a = rng.uniform(-1, 1)
            z = rng.uniform(-0.414, 0.414)
            if any((x - a) ** 2 + (d - z) ** 2 < 0.094**2 for x, d in pebbles):
                continue
            pebbles.append((a, z))
            m.lathe(
                (a, 0.311, z),
                [(0.045, 0), (0.036, 0.012), (0.017, 0.022)],
                5,
                rng.choice(("573726", "5a3928", "936749")),
                caps=(False, True),
            )
    if plant:
        m.both = True
        hollyhocks(m, far)
    return finish(m, far)


def entries():
    yield (
        "flint-screen",
        "Knapped flint garden wall",
        "Pale diamond inlays and dark flints between brick piers, with ivy trailing over the coping on both sides.",
        "wall garden flint limestone panel screen boundary fence ivy climbing plant brick",
        {"Origin": "Ground at the midpoint", "Run": "Join along X on a 2.5 m pitch, either way round."},
        (27, 18),
        [
            (
                "high",
                "High",
                "Two courses of brick frame the inlaid flintwork.",
                partial(screen),
                ["high-distant"],
            ),
            (
                "low",
                "Low",
                "Low coping leaves the garden in view.",
                partial(screen, True),
                ["low-distant"],
            ),
            (
                "high-distant",
                "High · distant",
                "A single long coping with simpler insets.",
                partial(screen, False, True),
                [],
            ),
            (
                "low-distant",
                "Low · distant",
                "Short wall with a single coping.",
                partial(screen, True, True),
                [],
            ),
        ],
    )
    yield (
        "yard-wicket",
        "Green garden wicket",
        "Seven teal boards curve between two brick posts. Iron straps turn on a pair of brass pintles.",
        "gate hinged wooden arch door pivot swing garden fence brass shop alley threshold yard entry wicket steps",
        {
            "Origin": "Centre at ground level",
            "Width": "1.25 m along X between joints",
            "Swing": "The left hinge opens 87° towards +Z. Leave 1 m clear.",
        },
        (-32, 16),
        [
            (
                "swing",
                "Hinged",
                "The wicket opens, waits, then closes.",
                partial(wicket),
                ["swing-distant"],
            ),
            ("open", "Open", "The gate stands open at 87°.", partial(wicket, "open"), ["open-distant"]),
            (
                "step",
                "Stepped sill",
                "Place on the high side of a joint. The −X half sits 0.3125 m below the +X half.",
                partial(wicket, "step"),
                ["step-distant"],
            ),
            (
                "swing-distant",
                "Hinged · distant",
                "Lighter hinges keep the same motion.",
                partial(wicket, "swing", True),
                [],
            ),
            (
                "open-distant",
                "Open · distant",
                "Open with simpler ironwork.",
                partial(wicket, "open", True),
                [],
            ),
            (
                "step-distant",
                "Stepped sill · distant",
                "A lighter gate across a 0.3125 m change of level.",
                partial(wicket, "step", True),
                [],
            ),
        ],
    )
    yield (
        "raised-bed",
        "Hollyhock bed",
        "Spires of pale yellow, pink and crimson hollyhocks flower above a brick bed. An empty version takes other plants.",
        "architecture garden edging raised bed bricks herbs hollyhock flowers planting cottage summer",
        {
            "Origin": "Ground at the centre",
            "Footprint": "2.5 × 1.25 m",
            "Soil": "Plant roots at Y 0.315 m.",
        },
        (31, 24),
        [
            (
                "flowers",
                "Hollyhocks",
                "Full spires and a low border of flowers.",
                partial(planter),
                ["flowers-distant"],
            ),
            (
                "empty",
                "Soil",
                "Leave the earth bare or plant other shrubs.",
                partial(planter, False),
                ["empty-distant"],
            ),
            (
                "flowers-distant",
                "Hollyhocks · distant",
                "Simpler leaves and petals.",
                partial(planter, True, True),
                [],
            ),
            (
                "empty-distant",
                "Soil · distant",
                "Simple coping on a level bed.",
                partial(planter, False, True),
                [],
            ),
        ],
    )

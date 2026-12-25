"""Castle and town gate supplies. Horse looks down +X, as in World Kit.

python builders/models/garrison.py -o _work/garrison
Lay paving on 2.5 m centres with the walking surface at zero.
"""

import sys
from itertools import pairwise
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from mesh import Mesh, V, X, Y, Z, rot, tint
from thimblewick import BOTH, CUT, DARK, GOLD, LINEN, OAK, RED
from watchtowers import export


def loft(m, sections, c, axis=X, n=10):
    """Loft elliptical cross sections through the barrel, neck and joints."""
    u = Y if axis is X else X
    rings = []
    for x, y, z, a, b in sections:
        rings.append([V(x, y, z) + a * cos(tau * i / n) * u + b * sin(tau * i / n) * Z for i in range(n)])
    m.face(rings[0], c, -axis)
    for p, q in pairwise(rings):
        for i in range(n):
            a = tau * (i + 0.5) / n
            j = (i + 1) % n
            m.face([p[i], p[j], q[j], q[i]], c, u * cos(a) + Z * sin(a))
    m.face(rings[-1], c, axis)


def horse():
    m = Mesh()
    coat, mane, hide = "a6502e", "3c252b", "622e23"
    loft(
        m,
        [
            (-0.784, 1.064, 0, 0.103, 0.127),
            (-0.677, 1.059, 0, 0.258, 0.237),
            (-0.476, 1.068, 0, 0.306, 0.284),
            (-0.18, 1.022, 0, 0.313, 0.31),
            (0.137, 1.032, 0, 0.327, 0.307),
            (0.374, 1.066, 0, 0.345, 0.284),
            (0.56, 1.078, 0, 0.239, 0.197),
            (0.611, 1.098, 0, 0.156, 0.099),
        ],
        coat,
        n=12,
    )
    loft(
        m,
        [
            (0.341, 1.084, 0, 0.243, 0.205),
            (0.421, 1.309, 0, 0.234, 0.188),
            (0.515, 1.539, 0, 0.187, 0.142),
            (0.612, 1.704, 0, 0.138, 0.114),
            (0.681, 1.784, 0, 0.08, 0.071),
        ],
        coat,
        Y,
    )
    loft(
        m,
        [
            (0.191, 1.328, 0, 0.071, 0.081),
            (0.29, 1.533, 0, 0.127, 0.109),
            (0.414, 1.725, 0, 0.116, 0.108),
            (0.586, 1.807, 0, 0.08, 0.104),
            (0.682, 1.846, 0, 0.066, 0.058),
        ],
        mane,
        Y,
        8,
    )
    loft(
        m,
        [
            (-0.984, 0.327, 0.042, 0.066, 0.038),
            (-0.92, 0.492, 0.051, 0.113, 0.082),
            (-0.873, 0.885, 0.019, 0.081, 0.071),
            (-0.793, 1.182, 0, 0.072, 0.091),
            (-0.644, 1.262, 0, 0.076, 0.054),
        ],
        mane,
        Y,
        8,
    )
    loft(
        m,
        [
            (0.569, 1.667, 0, 0.08, 0.091),
            (0.671, 1.657, 0, 0.158, 0.135),
            (0.798, 1.637, 0, 0.161, 0.122),
            (0.875, 1.588, 0, 0.123, 0.106),
            (1.014, 1.448, 0, 0.095, 0.103),
        ],
        coat,
    )
    loft(
        m,
        [
            (0.953, 1.489, 0, 0.104, 0.097),
            (1.04, 1.432, 0, 0.111, 0.119),
            (1.125, 1.422, 0, 0.068, 0.084),
        ],
        hide,
    )
    for side in BOTH:
        z = 0.167 * side
        for front in BOTH:
            x = 0.395 if front > 0 else -0.55
            # Stagger the near and far fetlocks. A bent hock behind and a straight cannon in front.
            ankle = x + (0.055 if front > 0 else 0.083) * side
            knee = x + (0.029 * side if front > 0 else -0.116 + 0.04 * side)
            loft(
                m,
                [
                    (ankle, 0.11, z, 0.047, 0.047),
                    (ankle - 0.032, 0.206, z, 0.065, 0.06),
                    (knee, 0.51, z, 0.075, 0.062),
                    (x + 0.042, 0.767, z, 0.122, 0.085),
                    (x, 0.937, z, 0.178, 0.098),
                    (x, 1.134, z, 0.167, 0.097),
                ],
                coat,
                Y,
                8,
            )
            m.lathe(V(ankle + 0.018, 0, z), [(0.089, 0), (0.083, 0.066), (0.058, 0.128)], 8, mane)
            m.cylinder(
                (ankle, 0.102, z),
                (ankle - 0.035, 0.212, z),
                (0.063, 0.067),
                LINEN if front == side else hide,
                8,
            )
        p = V(0.649, 1.768, 0.074 * side)
        m.cylinder(p, p + V(-0.039, 0.19, 0.046 * side), (0.057, 0.014), coat, 6)
        m.cylinder(p + 0.025 * X, p + V(-0.029, 0.176, 0.047 * side), (0.04, 0.009), mane, 5)
        for x, y, r, d, c in [
            (0.792, 1.671, 0.038, 0.128, "201620"),
            (0.803, 1.684, 0.011, 0.137, LINEN),
            (1.067, 1.46, 0.019, 0.119, mane),
        ]:
            m.cylinder((x, y, side * (d - 0.031)), (x, y, side * d), r, c, 8)
        # Cheek strap, bit, rein and brass junctions.
        P = V(0.707, 1.611, 0.145 * side)
        bit = V(0.967, 1.449, 0.119 * side)
        m.pipe([V(0.675, 1.789, side * 0.087), P, bit, V(1.027, 1.535, side * 0.085)], 0.019, DARK, 5)
        m.pipe(
            [
                bit,
                V(0.591, 1.268, 0.214 * side),
                V(0.335, 1.236, 0.299 * side),
                V(0.145, 1.399, 0.175 * side),
            ],
            0.011,
            hide,
            5,
        )
        for q in (P, bit):
            m.cylinder(q - 0.013 * side * Z, q + 0.027 * side * Z, 0.037, GOLD, 8)
    m.pipe(
        [
            V(0.967, 1.458, -0.117),
            V(1.017, 1.546, -0.057),
            V(1.017, 1.546, 0.057),
            V(0.967, 1.458, 0.117),
        ],
        0.019,
        DARK,
        5,
    )
    m.face(
        [V(0.81, 1.793, -0.04), V(0.81, 1.793, 0.04), V(0.934, 1.653, 0.016), V(0.934, 1.653, -0.016)],
        LINEN,
        X,
    )
    # Curved blanket with contrasting border. The skirt falls below the belly's widest point.
    for w, h, z, c in [
        (0.647, 0.386, 0.325, GOLD),
        (0.596, 0.396, 0.339, RED),
        (0.482, 0.411, 0.35, hide),
    ]:
        a = -0.074
        curve = [V(a, 1.02 + h * cos(j * pi / 12), z * sin(j * pi / 12)) for j in range(-7, 8)]
        for p, q in pairwise(curve):
            m.face([p - X * w / 2, q - X * w / 2, q + X * w / 2, p + X * w / 2], c, p - V(a, 1.021, 0))
        for s in BOTH:
            m.face([p + s * X * w / 2 for p in curve], c, s * X)
    for s in BOTH:
        m.pipe(
            [V(0.071, 1.422, s * 0.135), V(0.069, 1.223, s * 0.328), V(0.051, 0.951, s * 0.36)],
            0.027,
            DARK,
            5,
        )
        m.pipe(
            [V(0.058, 0.972, s * 0.361), V(-0.036, 0.776, s * 0.356), V(0.156, 0.776, s * 0.356)],
            0.019,
            GOLD,
            6,
            closed=True,
        )
    m.box((-0.075, 1.429, 0), (0.372, 0.044, 0.243), DARK, b=0.051)
    for x in (-0.275, 0.127):
        m.cylinder((x, 1.437, -0.161), (x, 1.437, 0.161), 0.057, hide, 8)
    return m


def bale():
    m = Mesh()
    m.box((0, 0.201, 0), (0.874, 0.402, 0.683), "d7953b", b=0.053)
    rng = Random(6)
    for s in BOTH:
        for j in range(12):
            m.box(
                (0, 0.02 + j * 0.033, s * 0.341),
                (0.797 + rng.random() * 0.068, 0.029, 0.022),
                rng.choice(["ffd379", "e4a639", "f7c74b"]),
            )
        for i in range(9):
            m.box(
                (s * 0.435, 0.211, (i - 4) * 0.066),
                (0.024, 0.351, 0.065),
                rng.choice(["f8c549", "da9831", "e8b04d"]),
            )
        m.box((s * 0.241, 0.204, 0), (0.061, 0.428, 0.728), OAK)
        m.box((s * 0.241, 0.421, 0), (0.077, 0.041, 0.098), CUT)
    for i in range(10):
        m.box((0, 0.397, (i - 4.5) * 0.059), (0.842, 0.023, 0.059), tint("e9a542", 1 + 0.073 * (i % 3)))
    return m


def paving(mode):
    m = Mesh()
    rng = Random(763)
    earth = mode == "earth"
    m.box(
        (0, -0.032 if earth else -0.035, 0),
        (2.5, 0.056 if earth else 0.05, 2.5),
        "b88d64" if earth else "8d7970",
    )
    if earth:
        for j in range(34):
            x, z = rng.uniform(-1.08, 1.08), rng.uniform(-1.146, 1.146)
            m.box(
                (x, -0.006, z),
                (rng.uniform(0.043, 0.224), 0.012, rng.uniform(0.031, 0.087)),
                tint("b48759", rng.uniform(0.909, 1.218)),
                b=0.013,
                R=rot(j * 52),
            )
        return m
    n = 7 if mode == "cobbles" else 4
    for j in range(n):
        pitch = 2.5 / n
        count = (5 if n == 7 else 3) + j % 2
        edges = (
            [-1.25]
            + [2.5 * (k / count - 0.5) + rng.uniform(-0.096, 0.096) for k in range(1, count)]
            + [1.25]
        )
        for a, b in pairwise(edges):
            c = tint("bba797" if n == 7 else "c7b19c", rng.uniform(0.928, 1.07))
            m.box(
                ((a + b) / 2, -0.009, pitch * (j + 0.5) - 1.25),
                (b - a - 0.016, 0.018, pitch - 0.014),
                c,
                b=0.049 if n == 7 else 0.022,
                skip="y",
            )
    return m


def verge():
    """Grass on the field side, worn earth on +Z. Both ends meet at the same depth."""
    m = Mesh()
    rng = Random(42)
    m.box((0, -0.039, 0), (2.5, 0.042, 2.5), "87684f")
    xs = [-1.25 + i * 0.25 for i in range(11)]
    for i, (a, b) in enumerate(pairwise(xs)):
        l, r = [0.966 + 0.103 * sin(j * pi * 0.6) + 0.058 * sin(j * pi) for j in (i, i + 1)]
        for z1, z2, t, u, c in [(-1.25, -1.25, l, r, "899854"), (l, r, 1.25, 1.25, "b88d64")]:
            p, q, w, e = V(a, -0.003, z1), V(b, -0.003, z2), V(b, -0.003, u), V(a, -0.003, t)
            m.face([p, q, w, e], c, Y)
            m.face([p, q, q - Y * 0.016, p - Y * 0.016], c, -Z)
            m.face([e, w, w - Y * 0.016, e - Y * 0.016], c, Z)
            if not i:
                m.face([p, e, e - Y * 0.016, p - Y * 0.016], c, -X)
            if i == 9:
                m.face([q, w, w - Y * 0.016, q - Y * 0.016], c, X)
    for i in range(51):
        x, z = rng.uniform(-1.16, 1.16), rng.uniform(-1.17, 0.855)
        col = rng.choice(["7b8945", "9ba959", "a4b05c", "84944a"])
        p = V(x, 0, z)
        m.face([p - 0.066 * X, p + V(0.033, 0, 0.039), p + 0.074 * X, p - 0.039 * Z], col, Y)
        if i % 6 == 0:
            for j in range(3):
                a = p + V(0.04 * j - 0.037, 0, 0.025)
                m.face([a - 0.021 * X, a + X * 0.014, a + V(0.029 * (j - 1), 0, 0.072)], "bac175", Y)
    return m


def models():
    yield "garrison-horse", {"chestnut": horse()}
    a = bale()
    pile = Mesh()
    for s in BOTH:
        pile.put(a, X * (s * 0.479) + 0.01 * Y)
    pile.put(a, Y * 0.429, R=rot(7))
    yield "hay-bales", {"stack": pile, "single": Mesh().put(a, Y * 0.01)}
    yield (
        "yard-paving",
        {
            "cobbles": paving("cobbles"),
            "flags": paving("flags"),
            "earth": paving("earth"),
            "verge": verge(),
        },
    )


if __name__ == "__main__":
    export(models)

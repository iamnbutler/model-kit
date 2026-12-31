"""Castle and town gate supplies. Horse looks down +X, as in World Kit.

python builders/models/garrison.py -o _work/garrison
Lay paving on 2.5 m centres with the walking surface at zero.
"""

import sys
from itertools import pairwise
from math import pi, sin
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from menagerie import horse
from mesh import Mesh, V, X, Y, Z, rot, tint
from thimblewick import BOTH, CUT, OAK
from watchtowers import export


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
    export(models, limit=8000)

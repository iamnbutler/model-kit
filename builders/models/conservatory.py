"""A barrel-vaulted forcing house. The hoop centreline runs along X.

Two glazed doors above the front sill frame the growing bed.
The same arch profile sets the ribs, panes and radial bars at each end.
"""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, rot, tint, unit
from revolving import join, split
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    INK,
    JADE,
    LIGHT,
    TEAL,
    course,
    disc,
    elevation,
)

MODELS = ("barrel-roof-glasshouse",)
SILL = 0.56
SPRING = 1.60
R = 0.714
ARCH = np.linspace(0, pi, 15)
BAYS = (-0.944, -0.472, 0, 0.472, 0.944)
IRON = "193e43"


def states(key):
    return (None,)


class Vault(Mesh):
    """Keep the glass as one thin tint layer with no internal partitions."""

    def glb(self, name):
        doc, body = split(super().glb(name))
        del doc["animations"]
        doc["materials"].append(
            {
                "name": "Pale bottle glass",
                "alphaMode": "BLEND",
                "doubleSided": True,
                "pbrMetallicRoughness": {
                    "baseColorFactor": [0.63, 0.914, 0.964, 0.31],
                    "metallicFactor": 0,
                    "roughnessFactor": 0.22,
                },
            }
        )
        doc["meshes"][1]["primitives"][0]["material"] = 1
        return join(doc, body)


def foot(m):
    stone = ("ce9e73", "dda878", "d0a173", "bf8e67", "e4b788", "d49c6e")
    m.box((0, 0.247, 0), (1.97, 0.458, 1.453), "8b5a40")
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        w, reach, n = (1.947, 0.751, 5) if angle % 180 == 0 else (1.432, 1.006, 4)
        for j in range(3):
            course(wall, 0, 0.148 + j * 0.123, 0.002, w, 0.123, n + j % 2, stone)
        elevation(m, wall, angle, reach)
    for y, h, w, d, c in [
        (0.042, 0.084, 2.05, 1.55, "946443"),
        (0.077, 0.044, 2.037, 1.535, "e2b687"),
        (0.471, 0.068, 2.036, 1.544, "f5c687"),
        (0.515, 0.04, 2.013, 1.532, CUT),
        (0.548, 0.044, 2.0, 1.517, TEAL),
    ]:
        m.box((0, y, 0), (w, h, d), c)
    # The bed is set just inside the lower rail.
    m.box((0, 0.57, 0), (1.886, 0.024, 1.399), "593427")
    for s in BOTH:
        m.box((s * 0.944, 0.619, 0), (0.104, 0.117, 1.455), JADE)
        m.box((0, 0.624, s * 0.714), (1.954, 0.108, 0.077), TEAL)
        m.box((0, 0.574, s * 0.748), (1.962, 0.016, 0.041), GOLD)


def arch(a):
    return V(0, sin(a), cos(a))


def hoops(m):
    for i, x in enumerate(BAYS):
        h = 0.032 if i in (0, 4) else 0.021
        stem = X * x + Y * SPRING
        # A bent flat bar with a shadow on the intrados.
        for a, b in pairwise(ARCH):
            p, q = stem + arch(a) * (R + 0.027), stem + arch(b) * (R + 0.027)
            u, v = stem + arch(a) * (R - 0.029), stem + arch(b) * (R - 0.029)
            n = arch((a + b) / 2)
            for s in BOTH:
                m.face([k + s * h * X for k in [p, q, v, u]], TEAL if i in (0, 4) else IRON, X * s)
            m.face([p - h * X, q - h * X, q + h * X, p + h * X], JADE if i in (0, 4) else TEAL, n)
            m.face([u - h * X, v - h * X, v + h * X, u + h * X], INK, -n)
        for s in BOTH:
            m.box((x, 1.115, s * R), (h * 2, 0.982, 0.054), TEAL if i in (0, 4) else IRON, skip="yY")
            m.box((x, 0.701, s * R), (h * 2 + 0.024, 0.143, 0.089), INK)
            for y in (0.706, 1.593):
                m.cylinder((x, y, s * 0.745), (x, y, s * 0.771), 0.022, GOLD, 7, caps=(False, True))
    for s in BOTH:
        m.box((0, 1.589, s * R), (1.966, 0.071, 0.081), TEAL)
        m.box((0, 1.574, s * 0.748), (1.977, 0.019, 0.023), GOLD)
        a = ARCH[3] * s + pi * (s < 0)
        m.box(Y * SPRING + arch(a) * R, (1.893, 0.036, 0.049), INK, R=rot(-a * 180 / pi, X))
    m.box((0, 2.321, 0), (1.977, 0.054, 0.096), INK)
    m.box((0, 2.356, 0), (2.0, 0.028, 0.068), GOLD)


def ends(m):
    for s in BOTH:
        x = 0.944 * s
        m.box((x, SPRING, 0), (0.096, 0.062, 1.465), TEAL)
        m.box((x, 1.133, 0), (0.032, 0.043, 1.434), INK)
        for d in BOTH:
            m.box((x, 1.114, d * 0.229), (0.048, 0.949, 0.032), TEAL)
        # A sunrise fanlight. The ends of the brass rays land on rib vertices.
        hub = V(x, SPRING, 0)
        for j in [2, 4, 7, 10, 12]:
            m.beam(hub, hub + arch(ARCH[j]) * 0.704, 0.027, 0.023, GOLD, X, skip="zZ")
        m.cylinder(hub - s * 0.036 * X, hub + s * 0.055 * X, 0.107, INK, 10)
        m.cylinder(hub + s * 0.05 * X, hub + s * 0.067 * X, 0.074, GOLD, 10, caps=(False, True))
        for u in BOTH:
            m.box((s * 0.961, 0.87, u * 0.502), (0.046, 0.035, 0.382), INK)
            m.beam((x, 0.67, u * 0.339), (x, 1.09, u * 0.681), 0.033, 0.042, TEAL, X)


def doors(m):
    # A central pair of glazed leaves with a pull on each side of the meeting rail.
    m.box((0, 1.114, -0.716), (1.928, 0.04, 0.041), TEAL)
    for s in BOTH:
        m.box((s * 0.705, 1.12, 0.71), (0.439, 0.049, 0.048), TEAL)
        for x in (0.03, 0.439):
            m.box((s * x, 1.124, 0.728), (0.039, 0.885, 0.042), TEAL)
        for y in (0.719, 1.513):
            m.box((s * 0.235, y, 0.741), (0.44, 0.065, 0.047), JADE)
            m.cylinder((s * 0.516, y, 0.751), (s * 0.391, y, 0.751), 0.021, GOLD, 6)
        m.box((s * 0.24, 1.106, 0.72), (0.42, 0.025, 0.036), INK)
        m.box((s * 0.061, 1.112, 0.743), (0.053, 0.141, 0.037), INK)
        disc(m, s * 0.062, 1.11, 0.774, 0.019, GOLD, 7, 0.031)
    label = Mesh()
    label.box((0, 0, 0), (0.209, 0.209, 0.047), GOLD, R=rot(45, Z))
    label.box((0, 0, 0.018), (0.181, 0.181, 0.025), INK, R=rot(45, Z))
    for s in BOTH:
        a, b = V(0, -0.039, 0.037), V(s * 0.081, 0.05 + 0.037 * s, 0.037)
        mid = (a + b) * 0.5
        label.face([a, mid + V(-0.024 * s, 0.032, 0), b, mid + V(0.029 * s, -0.021, 0)], LIGHT, Z)
    label.plane(V(0, -0.057, 0.037), 0.014, 0.036, LIGHT, Z)
    m.put(label, V(0, 0.289, 0.7355))


def leaf(m, foot, v, colour):
    """A folded leaf, with a shaded underside visible through the vault."""
    side = unit(np.cross(v, Y)) * np.linalg.norm(v) * 0.325
    tip = foot + v
    centre = foot + v * 0.456
    spine = centre + 0.043 * Y
    for sign in BOTH:
        edge = centre + side * sign
        for a, b in [(foot, edge), (edge, tip)]:
            m.face([a, b, spine], tint(colour, 1 + 0.097 * sign), Y)
            m.face([a, b, spine], tint(colour, 0.76), -Y)


def pot(m, x, z, r):
    p = V(x, 0.582, z)
    rings = [(0.7, 0), (0.912, 1.148), (1, 1.186), (1, 1.434), (0.836, 1.434), (0.836, 1.296)]
    m.lathe(
        p,
        [(r * u, v * r, "de7a45" if i in (2, 3, 4) else "a54026") for i, (u, v) in enumerate(rings)],
        7,
        "b94727",
        caps=False,
    )
    m.cylinder(p + Y * 1.264 * r, p + Y * 1.337 * r, r * 0.859, DARK, 7, caps=(False, True))
    return p + Y * r * 1.321


def espalier(m, x, z, h, seed, fruit):
    """A tomato vine trained up a cane in a terracotta pot."""
    p = pot(m, x, z, 0.162)
    top = p + Y * h
    m.cylinder(p, top + Y * 0.033, 0.017, "688036", 6, caps=(False, True))
    m.cylinder(p - Z * 0.029, top - Z * 0.029 + Y * 0.087, 0.016, "c68841", 5, caps=(False, True))
    colours = ("72a037", "597c24", "91b532", "447132", "8da934")
    for i in range(18):
        v = rot(142 * i + 87 * seed) @ Z
        start = p + Y * h * (i + 1) / 19
        leaf(
            m,
            start,
            v * (0.193 + 0.026 * sin(i + seed)) + Y * (0.055 - 0.113 * cos(i + seed)),
            colours[(i + seed) % 5],
        )
    for i in range(5):
        v = rot(167 * i + 96 * seed) @ Z
        start = p + Y * h * (0.176 + 0.193 * i)
        end = start + v * 0.127 + Y * 0.048
        m.cylinder(start, end, 0.012, "537126", 4, caps=False)
        m.lathe(
            end,
            [(0, -0.129), (0.071, -0.093), (0.068, -0.035), (0.021, 0, "73932f")],
            6,
            fruit,
            caps=(False, True),
        )


def flowers(m, x, seed, colour):
    p = pot(m, x, 0.31, 0.153)
    for j in range(10):
        v = rot(137 * j + 32 * seed) @ Z
        leaf(m, p, v * 0.181 + Y * (0.209 + 0.108 * cos(j + seed)), ("7fac42", "71a634", "497225")[j % 3])
    for i in range(3):
        v = rot(120 * i + seed * 45) @ Z
        q = p + v * 0.111 + Y * (0.354 + 0.076 * cos(i + seed))
        m.cylinder(p, q, 0.014, "467232", 4, caps=False)
        m.lathe(
            q,
            [(0.019, -0.022), (0.067, 0.028), (0.086, 0.121), (0.041, 0.108, LIGHT)],
            6,
            colour,
            caps=(False, True),
        )


def growing_bed(m):
    for i, x in enumerate((-0.665, -0.225, 0.225, 0.665)):
        espalier(m, x, -0.278, (0.869, 1.183, 1.114, 0.809)[i], i, "fc921d" if i % 2 else "df241e")
        flowers(m, x, i, "ffcd37" if i in (0, 3) else "e7283b")


def panes(m):
    # Single continuous skin. The three joins at either end fall within the ironwork.
    p = V(0, SPRING, 0)
    x = 0.944 * X
    path = [V(0, 0.642, R)] + [p + R * arch(a) for a in ARCH] + [V(0, 0.642, -R)]
    for j, (a, b) in enumerate(pairwise(path)):
        side = V(0, a[2] - b[2], b[1] - a[1])
        c = "c8ebdf" if j in (0, len(path) - 2) else "d8f6ed"
        m.face([a - x, a + x, b + x, b - x], c, side)
    for s in BOTH:
        m.face([q + x * s for q in path], "e3fff9", X * s)


def build(key, state):
    m = Vault(ao=0.048, rough=0.625)
    foot(m)
    hoops(m)
    ends(m)
    doors(m)
    growing_bed(m)
    m.joint(len(m.faces), "Vault glass", O, [])
    panes(m)
    return m

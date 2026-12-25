"""Small craft from World Kit 1.7.0 by iamnbutler (CC0). Model Kit joinery and paint.

python builders/models/shipwright.py -o _work/fleet
Stations run aft to forward, in metres (X, half beam, sheer, bottom).
The water plane is at Y=-.30. Even the punt's floor clears it.
"""

import argparse
import sys
from math import cos, pi, sin, tau
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import itertools

import numpy as np
from dock import lantern
from mesh import Mesh, O, V, X, Y, Z, mix, rot, tint
from thimblewick import CUT, DARK, GOLD, HONEY, IRON, OAK, TEAL

RED, BLUE, LINEN, TAR, ASH = "bf3440", "23518a", "ffdfaa", "302637", "d49050"
ROW = [
    (-1.2, 0.055, 0.006, -0.405),
    (-0.9, 0.4, -0.035, -0.45),
    (-0.3, 0.48, -0.05, -0.48),
    (0.25, 0.5, -0.05, -0.48),
    (0.64, 0.475, -0.035, -0.46),
    (1, 0.3, 0.002, -0.43),
    (1.18, 0.055, 0.04, -0.38),
]
PUNT = [
    (-1.5, 0.45, -0.08, -0.422),
    (-1.18, 0.45, -0.08, -0.46),
    (1.1, 0.45, -0.08, -0.46),
    (1.5, 0.45, -0.08, -0.395),
]
LANDING = [
    (-1.98, 0.52, 0.4, -0.36),
    (-1.45, 0.70, 0.32, -0.44),
    (-0.55, 0.79, 0.26, -0.47),
    (0.4, 0.78, 0.26, -0.47),
    (1.1, 0.66, 0.30, -0.46),
    (1.62, 0.4, 0.4, -0.42),
    (1.98, 0.05, 0.54, -0.30),
]
TRADER = [(x * 1.08, b * 0.9, s, k) for x, b, s, k in LANDING]
FISHER = [
    (-2.55, 0.58, 0.52, -0.38),
    (-2.1, 0.8, 0.44, -0.44),
    (-1.1, 0.93, 0.37, -0.47),
    (0, 0.95, 0.35, -0.47),
    (1, 0.88, 0.38, -0.47),
    (1.8, 0.66, 0.48, -0.44),
    (2.35, 0.34, 0.62, -0.38),
    (2.72, 0.055, 0.78, -0.26),
]


def section(lines, x):
    positions, *values = np.array(lines).T
    return [np.interp(x, positions, col) for col in values]


def strip(m, a, b, c, side):
    m.face([a[0], b[0], b[1], a[1]], c, side)


def shell(lines, paint, floor):
    """Lapstrakes, closed bottom, inset sole, frames and a contrasting wale."""
    m = Mesh(ao=0.14, rough=0.68)
    flat = lines is PUNT
    small = lines in (PUNT, ROW)
    t = 0.028 if small else 0.046
    # The bright edge projects past the top plank. Recess each lap below it.
    bands = [
        (0.0, 0.42, TAR),
        (0.17, 0.72, OAK),
        (0.34, 0.86, CUT),
        (0.51, 0.94, HONEY),
        (0.67, 0.98, LINEN),
        (0.72, 0.99, paint),
        (0.94, 1, paint),
        (1, 1, ASH),
    ]

    def pos(row, i, side, offset=0):
        x, b, s, k = row
        k += 0.01 if flat else t * 0.42
        h, r, _ = bands[i]
        if flat:
            r = 0.89 + 0.11 * h
        return V(x, k + (s - k) * h, side * (b * r + offset))

    def inside(row, u):
        x, b, _s, _k = row
        return V(x, floor, u * max(0.009, b * (0.85 if flat else 0.76) - t))

    for j, (a, b) in enumerate(itertools.pairwise(lines)):
        for q in (-1, 1):
            for i, (_, _, col) in enumerate(bands[:-1]):
                lip = t * (0.65 if i == 6 else 0.35 if i in (1, 2, 3, 5) else 0)

                def lap(row, i=i, q=q, lip=lip):
                    return (pos(row, i, q, lip), pos(row, i + 1, q, lip if i == 6 else 0))

                l, r = lap(a), lap(b)
                strip(m, l, r, tint(col, 1 + 0.046 * sin(j * 4 + i * 7)), q * Z)
                if lip:
                    for row, n, edge in ((a, -X, l), (b, X, r)):
                        if row in (lines[0], lines[-1]) and row[1] > 0.1:
                            top = pos(row, i + 1, q)
                            patch = [pos(row, i, q), edge[0], edge[1]]
                            m.face(patch + ([top] if i == 6 else []), col, n)
                    strip(m, (pos(a, i, q), l[0]), (pos(b, i, q), r[0]), DARK, -Y)
                if i == 6:
                    strip(m, (l[1], pos(a, 7, q, -t)), (r[1], pos(b, 7, q, -t)), ASH, Y)
            strip(m, (pos(a, 7, q, -t), inside(a, q)), (pos(b, 7, q, -t), inside(b, q)), CUT, -q * Z)
            # Copper roves through the sheer plank.
            for f in (0.15, 0.85):
                p = mix(*[mix(pos(row, 5, q), pos(row, 6, q), 0.52) for row in (a, b)], f)
                m.cylinder(p - q * Z * t * 0.35, p + q * Z * t * 0.38, t * 0.47, GOLD, 7)
        strip(m, [pos(a, 0, q) for q in (-1, 1)], [pos(b, 0, q) for q in (-1, 1)], TAR, -Y)
        for i in range(9):
            u, v = i / 4.5 - 1, (i + 1) / 4.5 - 1
            for l, r, c in [(u, u + 0.012, DARK), (u + 0.012, v, tint(ASH, 0.88 + 0.09 * sin(i * 4 + j)))]:
                strip(m, [inside(a, l), inside(a, r)], [inside(b, l), inside(b, r)], c, Y)
        if not flat:
            m.beam(V(a[0], a[3] + t * 0.5, 0), V(b[0], b[3] + t * 0.5, 0), t * 2, t * 1.02, DARK, ref=Z)
        else:
            for q in (-1, 1):
                m.beam(
                    V(a[0], a[3] + 0.01, q * 0.29), V(b[0], b[3] + 0.01, q * 0.29), 0.052, 0.021, OAK, ref=Z
                )
    # End grain and transom. The inner face rises from the sole.
    for q, row in [(-1, lines[0]), (1, lines[-1])]:
        x, b, s, k = row
        for i, (_, _, col) in enumerate(bands[:-1]):
            strip(m, [pos(row, i, u) for u in (-1, 1)], [pos(row, i + 1, u) for u in (-1, 1)], col, q * X)
        if b > 0.1:
            m.box((x - q * t * 0.43, (s + floor) / 2, 0), (t * 0.85, s - floor, 2 * (b - t * 0.8)), CUT)
            m.box((x, s - 0.014, 0), (t * 2, 0.036, 2 * b + 0.012), ASH)
        else:
            m.box((x, (s + k) * 0.5 + t, 0), (t * 2.5, s - k + t * 2.5, b * 2 + t * 0.7), OAK, b=0.012)
            m.box((x, s + t * 2, 0), (t * 2.7, t * 0.83, b * 2 + t), GOLD, b=0.015)
    for x, beam, s, k in lines[1:-1]:
        if flat or lines is FISHER:
            continue
        for q in (-1, 1):
            m.beam(
                inside((x, beam, s, k), q) - Y * 0.01,
                V(x, s - t, q * (beam - t)),
                t * 1.42,
                t * 1.44,
                OAK,
                ref=X,
            )
    return m


def oar(span, paint=RED):
    """Grip at the origin. Rounded blade at the far end of the loom."""
    m = Mesh()
    m.lathe(
        O,
        [
            (0.026, 0, OAK),
            (0.033, 0.02, ASH),
            (0.028, 0.15, ASH),
            (0.029, 0.17, GOLD),
            (0.028, span - 0.36, HONEY),
            (0.018, span - 0.05, CUT),
        ],
        8,
        HONEY,
        axis=X,
    )
    for x in (0.29, 0.39, span - 0.59):
        m.cylinder(x * X, (x + 0.04) * X, 0.032, IRON, 8)
    for i, (a, b, c) in enumerate(
        [
            (0.5, 0.42, HONEY),
            (0.42, 0.15, paint),
            (0.15, 0.105, LINEN),
            (0.105, 0.028, paint),
            (0.028, 0, OAK),
        ]
    ):

        def blade(d):
            w = 0.04 if d == 0.5 else 0.069 if d in (0, 0.42) else 0.086
            return [V(span - d, y, z) for y, z in [(-0.014, -w), (0.014, -w), (0.014, w), (-0.014, w)]]

        u, v = blade(a), blade(b)
        for j in range(4):
            strip(m, [u[j - 1], u[j]], [v[j - 1], v[j]], c, (-Y, -Z, Y, Z)[j])
        if i == 0:
            m.face(u, c, -X)
        if not b:
            m.face(v, c, X)
    return m


def seats(m, lines, xs, y, paint):
    for x in xs:
        beam, _s, _k = section(lines, x)
        r = beam * (0.89 if lines is ROW else 0.86)
        m.box((x, y - 0.024, 0), (0.22, 0.048, 2 * r), HONEY, b=0.015)
        for q in (-1, 1):
            m.box((x, y - 0.07, q * (r - 0.05)), (0.26, 0.046, 0.1), OAK)
            m.cylinder((x, y - 0.01, q * (r - 0.09)), (x, y + 0.006, q * (r - 0.09)), 0.018, GOLD, 6)
    if paint:
        for q in (-1, 1):
            span = 1.77 if lines is ROW else 2.66
            m.put(oar(span, paint), (span / 2, y + 0.032, q * 0.135), rot(180))


def rowboat():
    m = shell(ROW, TEAL, -0.24)
    seats(m, ROW, [-0.36, 0.37], -0.125, RED)
    for q in (-1, 1):
        z = q * 0.49
        m.cylinder((0, -0.091, z), (0, -0.021, z), 0.04, GOLD, 8)
        m.pipe(
            [(0.052 * cos(a), 0.025 - 0.052 * sin(a), z) for a in np.linspace(-0.36, pi + 0.36, 8)],
            0.011,
            IRON,
        )
    return m


def punt():
    m = shell(PUNT, RED, -0.24)
    seats(m, PUNT, [-0.98, 1], -0.118, None)
    for x in (-0.98, 1):
        m.box((x, -0.091, 0), (0.145, 0.054, 0.125), OAK)
    m.cylinder((-1.7, -0.038, 0), (1.31, -0.038, 0), 0.026, ASH, 8)
    for x in (-1.7, -1.61, 1.24):
        m.cylinder((x, -0.038, 0), (x + 0.067, -0.038, 0), 0.033, IRON if x == -1.7 else GOLD, 8)
    return m


def landing():
    m = shell(LANDING, BLUE, -0.2)
    seats(m, LANDING, [-1.32, -0.41, 0.65], 0.142, TEAL)
    m.cylinder((1.7, -0.21, 0), (1.7, 0.708, 0), 0.052, OAK)
    for y in (0.38, 0.58, 0.665):
        m.cylinder((1.7, y, 0), (1.7, y + 0.04, 0), 0.074, GOLD)
    light = lantern()
    m.paint, m.glow = light.paint, light.glow
    m.put(light, (1.7, 0.7, 0))
    return m


def overturned():
    m = Mesh(ao=0.13)
    # Keel up with the transom held clear for air.
    h = shell(LANDING, BLUE, -0.2)
    seats(h, LANDING, [-0.55, 0.67], 0.135, None)
    R = rot(-5, Z) @ rot(180, X)
    m.put(h, O, R, (0.603, 0.68, 0.75))
    low = min(p[:, 1].min() for p, *_ in m.faces)
    for p, *_ in m.faces:
        p[:, 1] -= low
    y = (R @ V(-1.98 * 0.603, 0.41 * 0.68, 0))[1] - low
    m.box((-1.17, y / 2, 0), (0.21, y, 0.79), CUT, b=0.025)
    for q in (-1, 1):
        m.box((-1.17, y / 2, q * 0.285), (0.225, y, 0.042), IRON)
    return m


def pair():
    m = Mesh(ao=0.08)
    for q in (-1, 1):
        m.put(oar(2.65, BLUE), (0.15 * q, 2.588, 0.272), rot(14, X) @ rot(-90, Z))
    return m


def basket(m, x, z, fruit):
    base = V(x, -0.2, z)
    m.lathe(
        base,
        [(0.164, 0), (0.207, 0.239), (0.214, 0.252), (0.208, 0.276), (0.18, 0.276), (0.17, 0.22)],
        10,
        ASH,
    )
    for y, r in [(0.061, 0.179), (0.212, 0.205)]:
        m.cylinder(base + Y * y, base + Y * (y + 0.02), r, CUT, 10)
    for i in range(8):
        a = i * tau / 7
        p = base + (0.124 * V(cos(a), 0, sin(a)) if i < 7 else O) + Y * (0.276 + 0.016 * sin(i * 4))
        m.lathe(
            p,
            [(0.039, -0.054), (0.065, 0), (0.043, 0.053), (0.018, 0.054)],
            7,
            tint(fruit, 0.92 + 0.09 * cos(i)),
        )
        m.beam(p + Y * 0.04, p + V(0.018, 0.078, 0.013), 0.011, 0.011, TEAL)


def chest(m, x, y, z):
    m.box((x, y + 0.18, z), (0.48, 0.36, 0.4), HONEY)
    for q in (-1, 1):
        for j in range(3):
            m.box((x, y + 0.06 + j * 0.12, z + 0.202 * q), (0.482, 0.114, 0.017), tint(ASH, 1 - 0.07 * j))
        m.box((x + q * 0.174, y + 0.184, z), (0.051, 0.377, 0.44), OAK)
        for s in (-1, 1):
            m.cylinder((x + q * 0.174, y + 0.3, z), (x + q * 0.174, y + 0.3, z + s * 0.23), 0.019, GOLD, 6)


def trader(covered=True, loaded=True):
    m = shell(TRADER, TEAL, -0.2)
    seats(m, TRADER, [-1.63, 1.44], 0.15, None)
    if loaded:
        chest(m, -0.91, -0.2, 0.185)
        chest(m, -0.37, -0.2, 0.22)
        for i in range(4):
            basket(m, -0.9 + 0.45 * i, -0.23, [RED, "ed8127", "a4b748", RED][i])
        base = V(0.19, -0.2, 0.214)
        m.lathe(base, [(0.208, 0), (0.247, 0.28), (0.212, 0.55)], 12, CUT)
        for y, r in [(0.026, 0.221), (0.245, 0.254), (0.49, 0.23)]:
            m.cylinder(base + y * Y, base + (y + 0.043) * Y, r, IRON, 12)
        m.lathe(
            (0.71, -0.2, 0.178),
            [(0.142, 0), (0.184, 0.189), (0.17, 0.322), (0.06, 0.374), (0.07, 0.44)],
            9,
            LINEN,
        )
        m.cylinder((0.71, 0.183, 0.178), (0.71, 0.213, 0.178), 0.084, RED)
    # Bent ribs under a two-sided striped awning with bound ends.
    arc = np.linspace(0, pi, 17)

    def rib(x, a, r):
        return V(x, 0.252 + (0.999 + r) * sin(a), (0.661 + r) * cos(a))

    for x in [-0.8, 0, 0.8]:
        m.pipe([rib(x, a, 0) for a in arc], 0.038, OAK, 6)
        for q in (-1, 1):
            m.box((x, 0.302, q * 0.663), (0.108, 0.102, 0.09), GOLD)
    m.cylinder((-0.84, 1.24, 0), (0.84, 1.24, 0), 0.034, HONEY)
    if covered:
        stop = 14
        m.both = True
        for i in range(9):
            x = -1.035 + 0.23 * i
            c = LINEN if i % 2 else RED
            for j in range(2, stop):
                strip(
                    m,
                    [rib(x, a, 0.041) for a in arc[j : j + 2]],
                    [rib(x + 0.23, a, 0.041) for a in arc[j : j + 2]],
                    c,
                    Y,
                )
            for j in (2, stop):
                p = rib(x, arc[j], 0.041)
                v = [
                    p + V(x1, -y, 0)
                    for x1, y in [(0, 0), (0.23, 0), (0.23, 0.089), (0.17, 0.142), (0.06, 0.142), (0, 0.089)]
                ]
                m.face(v, c, p[2] * Z)
        for x in (-1.035, 1.035):
            m.pipe([rib(x, a, 0.041) for a in arc[2:15]], 0.02, ASH, 6)
    for q, x, h in [(-1, -2.14, 0.401), (1, 2.14, 0.59)]:
        m.cylinder((x, h - 0.079, 0), (x, h + 0.101, 0), 0.048, IRON)
        m.cylinder((x, h + 0.08, 0), (x, h + 0.116, 0), 0.072, GOLD)
        m.pipe(
            [
                (x, h + 0.063, 0),
                (x + q * 0.18, h - 0.07, -0.357),
                (x + q * 0.23, 0.014, -0.81),
                (x + q * 0.24, 0.021, -1.11),
            ],
            0.021,
            ASH,
        )
    return m


def pennant(m, p, length, c):
    def st(t):
        return p + length * V(-t, 0.046 * sin(t * 6), 0.085 * sin(t * 8))

    for i in range(5):

        def edge(t):
            return [st(t) - Y * (1 - t * 0.86) * length * d for d in (0, 0.38)]

        strip(m, edge(i / 5), edge((i + 1) / 5), LINEN if i == 1 else c, Z)


def fishing(rig=True):
    m = shell(FISHER, BLUE, 0.104)
    m.both = True
    # Rudder strapped to the transom, slatted hatch and a corked net.
    m.box((-2.727, 0.036, 0), (0.317, 0.82, 0.081), TEAL, b=0.025)
    m.box((-2.651, 0.155, 0), (0.125, 1.038, 0.113), OAK)
    for y in (-0.174, 0.288, 0.552):
        m.box((-2.625, y, 0), (0.189, 0.064, 0.145), IRON)
    m.beam((-2.69, 0.65, 0), (-1.94, 0.731, 0), 0.082, 0.07, ASH)
    m.box((-0.16, 0.18, 0), (0.86, 0.16, 0.89), DARK)
    for i in range(6):
        m.box((-0.51 + 0.14 * i, 0.269, 0), (0.129, 0.039, 0.818), HONEY)
    for q in (-1, 1):
        m.box((-0.16, 0.298, 0.304 * q), (0.838, 0.029, 0.056), IRON)
    chest(m, -1.98, 0.105, -0.352)
    p = V(-1.29, 0.104, 0.174)
    m.lathe(p, [(0.41, 0), (0.472, 0.116), (0.329, 0.285), (0.1, 0.39)], 12, "9e8351")
    for i in range(12):
        a = tau * i / 12

        def at(r, h, f=0, a=a):
            return p + V(r * cos(a + f), h, r * sin(a + f))

        for q in (-1, 1):
            m.pipe(
                [
                    at(0.46, 0.035),
                    at(0.486, 0.125, q * 0.12),
                    at(0.345, 0.291, q * 0.41),
                    at(0.072, 0.391, q * 0.68),
                ],
                0.012,
                LINEN,
                4,
            )
        m.lathe(at(0.471, 0.14), [(0.044, -0.068), (0.073, 0), (0.044, 0.068)], 7, RED if i % 2 else GOLD)
    m.cylinder((0.95, 0.097, 0), (0.95, 0.246, 0), 0.16, IRON, 10)
    if rig:
        m.cylinder((0.95, 0.23, 0), (0.95, 3.48, 0), (0.088, 0.057), HONEY, 10)
        for y in (0.26, 1.022, 1.415, 3.065, 3.426):
            m.cylinder((0.95, y, 0), (0.95, y + 0.078, 0), 0.1, GOLD if y > 3 else IRON, 8)
        m.cylinder((-2.29, 1.12, 0), (0.933, 1.12, 0), 0.056, OAK)
        m.cylinder((-2.08, 1.389, 0), (0.936, 1.389, 0), 0.042, HONEY)
        m.pipe([(0.97, 3.1, 0), (2.72, 0.835, 0)], 0.023, OAK)
        m.pipe([(0.93, 3.1, 0), (-2.207, 1.127, 0)], 0.017, OAK)
        pennant(m, V(0.95, 3.403, 0), 1.034, RED)
        for i in range(5):
            x = -2.084 + 0.574 * i
            m.lathe(
                (x, 1.234, 0),
                [(0.129, 0), (0.181, 0.121), (0.19, 0.374), (0.139, 0.574)],
                9,
                tint(RED, 0.97 + 0.06 * cos(i)),
                axis=X,
            )
            m.cylinder((x - 0.028, 1.234, 0), (x + 0.032, 1.234, 0), 0.152, LINEN, 9)
    return m


MODELS = {
    "harbour-rowboat": rowboat,
    "river-punt": punt,
    "landing-boat": landing,
    "upturned-dinghy": overturned,
    "rowing-oars": pair,
    "canopy-trader": trader,
    "canopy-trader/states/open": lambda: trader(False),
    "canopy-trader/states/empty": lambda: trader(False, False),
    "fishing-boat": fishing,
    "fishing-boat/states/unrigged": lambda: fishing(False),
}


def write(out, key, mesh):
    path = out / ("wk-" + key)
    path = path.with_suffix(".glb") if "/" in key else path / "model.glb"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(mesh.glb("wk-" + key.split("/")[0]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("-o", type=Path, required=True)
    output = cli.parse_args().o
    for key, model in MODELS.items():
        write(output, key, model())

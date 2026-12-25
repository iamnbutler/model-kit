"""World Kit octagonal stages, corner oriel and trestle tank.

python builders/models/towerworks.py -o _work/works
The upper corner of the host building is the oriel datum, not the drum centre.
"""

import sys
from math import cos, pi
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import palette
from thimblewick import (
    BOTH,
    CLAY,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIME,
    OAK,
    RED,
    TEAL,
    elevation,
    flowerbox,
    light,
    panel,
    stud,
    window,
)
from watchtowers import (
    FOOT,
    SHADE,
    TRIM,
    cone,
    course,
    export,
    finial,
    lancet,
    portal,
    shaft,
    slit,
)


def parapet(m, y, r, h, n=8, d=0.28, c=SHADE):
    k = 1 / cos(pi / n)
    m.lathe(
        Y * y,
        [(r * k, 0), (r * k, h), ((r - d) * k, h), ((r - d) * k, 0), (r * k, 0)],
        n,
        c,
        phase=pi / n,
        caps=False,
    )


def lozenge(f, y, z, r):
    for a, c, k in [(0, INK, 1), (0.027, GOLD, 0.71), (0.052, TEAL, 0.372)]:
        f.box((0, y, z + a), (r * k, r * k, 0.044), c, R=rot(45, Z), skip="z")


def mage():
    base, shaft8, top = Mesh(), Mesh(), Mesh()
    course(base, 0, 0.341, 3, FOOT)
    course(base, 0.341, 0.144, 3.01, TRIM, 4, 2.81)
    course(base, 0.485, 0.38, 2.72, SHADE, 8, 2.52)
    shaft(base, 2.5, 0.865, 6, 8, "c0aca6")
    f = Mesh()
    portal(f, 0.708, 0.53, "87344d")
    panel(f, 0, 0.26, 0.571, 2.112, 0.53, 0.861, SHADE)
    panel(f, 0, 0.103, 1.048, 2.277, 0.206, 0.57, FOOT)
    lozenge(f, 3.92, 0.077, 0.57)
    elevation(base, f, 180, 2.5)
    course(shaft8, 0, 0.208, 2.647, FOOT, 8)
    course(shaft8, 0.208, 0.136, 2.671, TRIM, 8, 2.53)
    shaft(shaft8, 2.5, 0.344, 8, 8, "c0aca6")
    course(top, 0, 0.641, 2.5, FOOT, 8, 2.928)
    course(top, 0.641, 0.146, 3.004, TRIM, 8)
    parapet(top, 0.781, 2.952, 0.824, c="b29da0")
    parapet(top, 1.521, 3.01, 0.146, d=0.39, c=TRIM)
    course(top, 0.781, 2.49, 1.926, "cdb6ae", 8)
    for i in range(8):
        if i != 4:
            f = Mesh()
            slit(f, 0, 3.092, 1.093)
            elevation(base, f, i * 45, 2.5)
        f = Mesh()
        if not i % 2:
            lancet(f, 0, 2.463, 0.432, 2.22)
        else:
            lozenge(f, 4, 0.066, 0.445)
        elevation(shaft8, f, i * 45, 2.5)
        f = Mesh()
        if not i % 2:
            lancet(f, 0, 1.14, 0.303, 1.174)
        else:
            slit(f, 0, 2.259)
        elevation(top, f, i * 45, 1.926)
        f = Mesh()
        lozenge(f, 1.151, 0.037, 0.316)
        f.box((0, 0.45, -0.152), (0.243, 0.403, 0.371), SHADE)
        elevation(top, f, i * 45, 2.952)
    course(top, 3.039, 0.219, 2.113, INK, 8)
    cone(top, 2.289, 3.297, 4.984, 8, 13, palette("4f4879"), True)
    finial(top, 8.128, 0.872)
    return base, shaft8, top


def oriel(stories):
    m = Mesh()
    h = stories * 2.8
    for y, r, t in [(-1.4, 0.23, 0.378), (-1.08, 0.413, 0.6), (-0.76, 0.63, 0.76), (-0.44, 0.804, 0.887)]:
        course(m, y, 0.321, r, SHADE if r < 0.8 else TRIM, 12, t)
    course(m, -0.127, 0.143, 0.94, FOOT, 12)
    course(m, 0.013, h - 0.042, 0.925, LIME, 12)
    for i in range(8):
        R = rot(45 * i)
        m.box(R @ Z * 0.939 + Y * h / 2, (0.105, h - 0.059, 0.122), OAK, R=R)
    for j in range(stories):
        y = 2.8 * j
        course(m, y, 0.164, 1.007, CUT, 12)
        course(m, y + 0.776, 0.101, 0.984, OAK, 12)
        course(m, y + 2.622, 0.178, 0.991, DARK, 12)
        for i in (0, 3, 4, 5, 6, 9):
            f = Mesh()
            if i in (3, 4, 5, 6):
                light(f, 0, 1.676, 0.096, 0.441, 1.13, "ffcf78")
                for v in BOTH:
                    panel(f, 0, 1.676 + v * 0.57, 0.152, 0.518, 0.092, 0.221, CUT)
            else:
                window(f, 0, 1.676, 0.599, 1.131, glass="ffcf78")
            if i in (0, 6):
                flowerbox(f, 0, 0.99, 0.697, True)
            for s in BOTH:
                panel(
                    f, s * (0.215 if i in (3, 4, 5, 6) else 0.314), 1.671, 0.118, 0.067, 1.293, 0.19, CUT
                )
                stud(f, s * (0.215 if i in (3, 4, 5, 6) else 0.314), 1.351, 0.146, 0.032)
            R = rot(30 * i)
            m.put(f, R @ Z * 0.937 + Y * y, R)
    return m


def water():
    m = Mesh()
    for x in BOTH:
        for z in BOTH:
            axis = V(x, 0, z)
            p = axis * 1.189
            m.box(p + 0.16 * Y, (0.516, 0.32, 0.516), FOOT, b=0.05)
            m.box(p + 0.346 * Y, (0.562, 0.117, 0.562), TRIM, b=0.05)
            m.beam(p + 0.375 * Y, axis * 0.926 + 3.433 * Y, 0.217, 0.217, OAK, X)
            m.box(p + 0.473 * Y, (0.252, 0.14, 0.252), IRON)
    for i in range(4):
        f = Mesh()
        for y in (0.749, 1.927, 3.177):
            d = 1.222 - 0.086 * y
            f.box((0, y, d + 0.067), (d * 2 + 0.224, 0.18, 0.151), CUT)
            for s in BOTH:
                stud(f, s * d, y, d + 0.177, 0.052)
        for y in (0.814, 1.989):
            d = 1.225 - 0.086 * y
            for s in BOTH:
                z = d + 0.018 + 0.093 * s
                f.beam(
                    (-s * d, y, z),
                    (s * (d - 0.1), y + 1.093, z - 0.094),
                    0.106,
                    0.131,
                    HONEY if s == 1 else CUT,
                    Z,
                )
        m.put(f, R=rot(i * 90))
    for s in BOTH:
        m.box((s * 0.931, 3.312, 0), (0.255, 0.192, 2.786), OAK)
        m.box((0, 3.442, s * 1.378), (2.885, 0.179, 0.141), DARK)
    for i in range(12):
        m.box(((i - 5.5) * 0.232, 3.462, 0), (0.225, 0.104, 2.721), tint(CUT, [0.88, 1, 1.1][i % 3]))
    course(m, 3.51, 2.026, 1.091, DARK, 24)
    for i in range(24):
        R = rot(i * 15)
        f = Mesh()
        f.box(
            (0, 4.52, 1.14),
            (0.287, 2.037, 0.105),
            tint(HONEY, [1, 0.899, 0.959, 1.06, 0.971][i % 5]),
            skip="zy",
        )
        for y in (3.779, 4.52, 5.219):
            if not i % 2:
                stud(f, 0, y, 1.253, 0.037)
        m.put(f, R=R)
    for y in (3.779, 4.52, 5.219):
        course(m, y - 0.063, 0.126, 1.223, IRON, 24)
    cone(m, 1.306, 5.626, 0.671, 16, 3, palette("704634"))
    course(m, 6.232, 0.129, 0.216, IRON, 12)
    # A second iron ladder starts at deck level and ends at the inspection hatch.
    for lo, hi, r, c in [(0, 3.813, 1.468, CUT), (3.616, 5.99, 1.318, IRON)]:
        for s in BOTH:
            m.box((r, (lo + hi) / 2, s * 0.291), (0.094, hi - lo, 0.094), c)
        for i in range(round((hi - lo) / 0.299)):
            m.cylinder((r, lo + 0.096 + i * 0.299, -0.3), (r, lo + 0.096 + i * 0.299, 0.3), 0.044, c, 7)
    m.box((0.999, 5.861, 0), (0.673, 0.161, 0.717), INK, R=rot(-26, Z))
    m.box((0.961, 5.955, 0), (0.533, 0.136, 0.554), TEAL, R=rot(-26, Z))
    for s in BOTH:
        m.box((1.212, 5.778, s * 0.29), (0.24, 0.093, 0.083), GOLD)
        m.box((1.334, 1.928, s * 0.292), (0.341, 0.096, 0.113), IRON)
        m.box((1.321, 3.45, s * 0.292), (0.349, 0.113, 0.102), IRON)
    m.pipe(
        [
            V(0, 4.012, -1.11),
            V(0, 4.012, -1.47),
            V(0, 3.912, -1.581),
            V(0, 1.044, -1.581),
            V(0, 0.981, -1.645),
            V(0, 0.981, -1.856),
            V(0, 0.824, -1.856),
        ],
        0.086,
        TEAL,
        9,
    )
    for y in (3.39, 1.941, 1.156):
        m.cylinder((0, y, -1.581), (0, y + 0.119, -1.581), 0.124, GOLD, 10)
        if y > 1.7:
            m.box((0, y + 0.055, -1.296), (0.109, 0.091, 0.578), IRON)
    m.cylinder((0, 1.216, -1.581), (0, 1.216, -1.826), 0.047, GOLD, 8)
    wheel = Mesh()
    parapet(wheel, 0, 0.168, 0.066, 10, 0.044, RED)
    m.put(wheel, V(0, 1.216, -1.799), rot(-90, X))
    for a in (0, 90):
        m.box((0, 1.216, -1.823), (0.292, 0.05, 0.048), RED, R=rot(a, Z))
    m.box((0, 0.159, -1.824), (1.594, 0.169, 0.667), OAK)
    m.box((0, 0.314, -1.824), (1.532, 0.216, 0.579), "4699a9")
    for s in BOTH:
        m.box((s * 0.779, 0.302, -1.824), (0.11, 0.44, 0.688), CUT)
        m.box((s * 0.543, 0.066, -1.824), (0.171, 0.132, 0.782), DARK)
        for j in range(3):
            m.box(
                (0, 0.171 + j * 0.138, -1.824 + s * 0.327),
                (1.49, 0.127, 0.083),
                tint(HONEY, 1 - 0.09 * j),
            )
        for z in BOTH:
            m.box((s * 0.565, 0.306, -1.824 + z * 0.335), (0.068, 0.43, 0.088), IRON)
    return m


def models():
    a, b, c = mage()
    yield "mage-tower", {"complete": Mesh().put(a).put(b, Y * 6).put(c, Y * 14)}
    yield "mage-tower-stage", {"base": a, "shaft": b, "gallery": c}
    yield "water-tower", {"complete": water()}
    p = V(0.25, 0, -0.25)
    cap = Mesh()
    cone(cap, 1.192, 0.054, 1.611, 12, 6, CLAY)
    finial(cap, 1.563, 1.345, True)
    yield (
        "corner-turret",
        {
            **{
                k: Mesh().put(oriel(i), p).put(cap, p + Y * (2.8 * i))
                for i, k in enumerate(("single", "double"), 1)
            },
            "drum": Mesh().put(oriel(1), p),
            "tall-drum": Mesh().put(oriel(2), p),
            "cap": Mesh().put(cap, p),
        },
    )


if __name__ == "__main__":
    export(models)

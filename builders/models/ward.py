"""Castle ward buildings. Fronts face +Z except for the two field sentry posts.

python builders/models/ward.py -o _work/ward
Barracks and stable have 7.5 by 5 metre masonry footprints before the eaves.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from curtains import shed
from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import pitched, round_door, threshold
from thimblewick import (
    BOTH,
    CLAY,
    CUT,
    DARK,
    GOLD,
    HONEY,
    IRON,
    LIME,
    OAK,
    RED,
    TEAL,
    boards,
    chimney,
    disc,
    elevation,
    flowerbox,
    lantern,
    panel,
    stud,
    truss,
    window,
)
from walltowers import WALL, badge, banner
from watchtowers import (
    FOOT,
    SHADE,
    SLATES,
    TRIM,
    arch,
    cone,
    course,
    export,
    finial,
    slit,
    stonework,
)


def stable_leaf(f, x):
    panel(f, x, 1.301, 0.068, 1.731, 2.571, 0.157, DARK)
    boards(f, x, 0.622, 0.14, 1.536, 1.117, CUT, 8)
    for s in BOTH:
        panel(f, x + s * 0.871, 1.272, 0.177, 0.149, 2.543, 0.253, OAK)
        panel(f, x, 0.621 + s * 0.394, 0.19, 1.549, 0.108, 0.122, HONEY)
        panel(f, x, 1.207, 0.215, 1.586, 0.104, 0.127, OAK)
        panel(f, x + s * 0.607, 0.62, 0.229, 0.098, 0.864, 0.064, IRON)
        for t in BOTH:
            stud(f, x + s * 0.606, 0.617 + t * 0.328, 0.25, 0.037)
    f.beam((x - 0.61, 0.244, 0.184), (x + 0.624, 1.037, 0.184), 0.064, 0.096, HONEY, Z)
    for j in range(5):
        panel(f, x + (j - 2) * 0.291, 1.92, 0.125, 0.046, 1.16, 0.089, IRON)


def house(stable):
    m = Mesh()
    profile = [(2.916 * (1 - i / 9), 3.35 + 2.322 * i / 9) for i in range(10)]
    pitched(m, 7.5, 5, 8.161, profile, SLATES, LIME, True, bottom=0.025)
    m.box((0, 0.112, 0), (7.592, 0.224, 5.09), FOOT)
    for a in (0, 90, 180, -90):
        w = 5 if abs(a) == 90 else 7.5
        f = Mesh()
        stonework(f, w, 0.225, 2.912, WALL, False, 0.381)
        panel(f, 0, 3.149, 0.137, w + 0.078, 0.173, 0.16, OAK)
        for s in BOTH:
            for j in range(7):
                width = 0.291 + 0.186 * (j % 2)
                panel(
                    f,
                    s * (w / 2 - width / 2 + 0.039),
                    0.416 + j * 0.418,
                    0.083,
                    width + 0.078,
                    0.407,
                    0.096,
                    tint(SHADE, 1 + 0.102 * (j % 2)),
                )
        if abs(a) == 90:
            truss(f, w, 3.194, 5.524)
            for x in BOTH:
                window(f, x * 1.199, 1.743, 0.887, 1.217, TEAL if not stable else None)
            if stable and a == 90:
                boards(f, 0, 3.943, 0.145, 1.241, 1.326, CUT, 8)
                panel(f, 0, 4.702, 1.137, 0.157, 0.184, 1.23, OAK)
                panel(f, 0, 4.372, 1.086, 0.074, 0.697, 0.083, IRON)
                disc(f, 0, 4.203, 1.155, 0.128, GOLD, 10, 0.12)
            else:
                f.put(banner_panel(), Y * 4.53)
        elif a == 180:
            for x in (-2.433, 0, 2.433):
                window(f, x, 1.742, 1.011, 1.17, TEAL, True)
        elif stable:
            for s in BOTH:
                stable_leaf(f, s * 1.528)
            lantern(f, 0, 2.056, False)
        else:
            round_door(f, 0, 0.177, 1.474, 2.815, RED, stones=True)
            threshold(f, 0, 1.805, height=0.192)
            for s in BOTH:
                window(f, s * 2.392, 1.961, 1.292, 1.458, TEAL)
                flowerbox(f, s * 2.392, 1.048, 1.415, True)
                lantern(f, s * 1.224, 2.196, False)
        elevation(m, f, a, 2.508 if w > 5 else 3.758)
    if stable:
        for x in (-3.31, 0, 3.31):
            m.box((x, 0.158, 4.136), (0.398, 0.316, 0.392), FOOT)
            m.box((x, 1.459, 4.136), (0.189, 2.535, 0.184), CUT)
            m.beam((x, 1.906, 4.127), (x, 2.864, 3.316), 0.176, 0.153, OAK, X)
            m.box((x, 0.408, 4.136), (0.241, 0.151, 0.231), IRON)
        m.box((0, 2.583, 4.14), (7.106, 0.198, 0.198), OAK)
        roof = Mesh()
        shed(roof, 7.483, -4.483, -2.457, 2.74, 0.489, 6)
        m.put(roof, R=rot(180))
        for s in BOTH:
            m.box((s * 1.613, 0.094, 2.638), (1.826, 0.188, 0.518), SHADE)
    else:
        chimney(m, -2.275, -0.34, 4.983, 6.584, 0.719)
        for s in BOTH:
            f = Mesh()
            badge(f, 1.55)
            elevation(m, f, s * 90, 3.753)
    return m


def banner_panel():
    m = Mesh()
    banner(m, 0)
    return m


def box_post():
    m = Mesh()
    m.box((0, 0.083, 0), (1.903, 0.166, 1.737), FOOT)
    for j in range(10):
        m.box(((j - 4.5) * 0.178, 0.205, 0), (0.169, 0.093, 1.645), tint(CUT, 0.924 + j % 3 * 0.076))
    for a in (0, 90, 180, -90):
        f = Mesh()
        w = 1.758 if a % 180 == 0 else 1.532
        panel(f, 0, 2.406, 0.083, w + 0.155, 0.194, 0.169, DARK)
        for s in BOTH:
            panel(f, s * w * 0.5, 1.326, 0.076, 0.157, 2.243, 0.154, OAK)
            for y in (0.38, 2.163):
                panel(f, s * w * 0.5, y, 0.091, 0.178, 0.096, 0.184, IRON)
                stud(f, s * w * 0.5, y, 0.122, 0.033)
        if a:
            for j in range(9):
                runs = [(0.23, 1.215), (1.818, 2.426)] if j == 4 else [(0.23, 2.426)]
                for lo, hi in runs:
                    f.box(
                        ((j - 4) * w / 9, (lo + hi) / 2, 0),
                        (w / 9 - 0.009, hi - lo, 0.068),
                        tint(CUT, 0.863 + 0.102 * (j % 3)),
                    )
            for y in (0.55, 1.121, 2.063):
                f.box((0, y, 0.021), (w, 0.123, 0.096), OAK)
        else:
            lantern(f, -w / 2, 1.864, False)
        elevation(m, f, a, 0.779 if w > 1.6 else 0.882)
    pitched(
        m,
        1.879,
        1.701,
        2.145,
        [(1.103, 2.531), (0.821, 2.667), (0.56, 2.83), (0.289, 3.039), (0, 3.281)],
        CLAY,
        LIME,
        bottom=2.388,
    )
    for s in BOTH:
        f = Mesh()
        badge(f, 2.711)
        elevation(m, f, 0 if s == 1 else 180, 0.851)
    return Mesh().put(m, R=rot(180))


def sentry():
    m = Mesh()
    course(m, 0, 0.233, 1.038, FOOT, 12)
    course(m, 0.233, 0.079, 1.052, TRIM, 12)
    # Leave two panels open at the field face. The reverse wall is visible through the arch.
    for i in range(1, 11):
        a, b = pi * i / 6, pi * (i + 1) / 6
        p, q = [V(sin(t), 0, cos(t)) for t in (a, b)]
        for j in range(7):
            y = 0.311 + j * 0.366
            for k in (1, 0.854):
                m.face(
                    [p * k + y * Y, q * k + y * Y, q * k + (y + 0.366) * Y, p * k + (y + 0.366) * Y],
                    tint(WALL, 0.899 + 0.053 * ((i + j) % 3)),
                    p if k == 1 else -p,
                )
            if i in (1, 10):
                v = p if i == 1 else q
                m.face(
                    [v + y * Y, v * 0.854 + y * Y, v * 0.854 + (y + 0.366) * Y, v + (y + 0.366) * Y],
                    SHADE,
                    Z,
                )
        if i in (2, 5, 8):
            f = Mesh()
            slit(f, 0, 1.51, 0.738)
            elevation(m, f, 30 * i + 15, 0.966)
    f = Mesh()
    arch(f, 0, 0.31, 0.443, 1.616, 0.138, TRIM, 9, 0.159, -0.219)
    for i in range(9):
        p, q = [V(0.45 * cos(j * pi / 9), 1.926 + 0.45 * sin(j * pi / 9), 0.007) for j in (i, i + 1)]
        f.face([p, q, V(q[0], 2.902, 0.007), V(p[0], 2.902, 0.007)], WALL, Z)
        f.face([v - 0.184 * Z for v in [p, q, V(q[0], 2.902, 0.007), V(p[0], 2.902, 0.007)]], FOOT, -Z)
    for s in BOTH:
        panel(f, s * 0.47, 2.393, 0.032, 0.127, 0.972, 0.211, WALL)
    elevation(m, f, 0, 0.857)
    course(m, 2.867, 0.154, 1.051, SHADE, 12)
    cone(m, 1.167, 3.046, 1.833, 12, 7, SLATES)
    finial(m, 4.77, 0.583)
    m.box((0, 0.138, 1.132), (1.153, 0.276, 0.534), SHADE)
    return Mesh().put(m, R=rot(180))


def models():
    yield "castle-barracks", {"complete": house(False)}
    yield "castle-stable", {"complete": house(True)}
    yield "sentry-box", {"timber": box_post()}
    yield "sentry-turret", {"stone": sentry()}


if __name__ == "__main__":
    export(models)

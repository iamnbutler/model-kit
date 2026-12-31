"""Static yard equipment and sculpture from World Kit's castle scene.

python builders/models/castle_yard.py -o _work/equipment
The display front is -Z. All feet stand on the ground plane.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from boards import Beside, TownSheet, nail, plain, plank
from fieldstone import STRATA
from menagerie import practice_stand
from mesh import Mesh, V, X, Y, Z, rot, tint
from quayside import Slabs, hew, hull, snug
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    IRON,
    OAK,
    RED,
    TEAL,
    disc,
    panel,
    stud,
)
from town_finish import exterior
from turned import Soft, unit
from watchtowers import FOOT, SHADE, TRIM, course, export, pennant

STEEL = "727583"
CORD = "d8ac73"


def ball(m, p, r, c):
    m.lathe(p, [(0 if j == 6 else r * sin(pi * j / 6), -r * cos(pi * j / 6)) for j in range(7)], 8, c)


def shield(m, x, y, z, r):
    m.cylinder((x, y, z - 0.064), (x, y, z), r, IRON, 16)
    m.cylinder((x, y, z - 0.078), (x, y, z - 0.057), r * 0.871, CUT, 16)
    m.box((x, y, z - 0.092), (0.077, r * 1.14, 0.045), DARK)
    disc(m, x, y, z + 0.023, r * 0.894, RED, 16, 0.037)
    panel(m, x, y, z + 0.042, 0.072, 1.698 * r, 0.031, GOLD)
    panel(m, x, y, z + 0.051, 1.695 * r, 0.064, 0.035, GOLD)
    disc(m, x, y, z + 0.077, r * 0.239, IRON, 10, 0.047)
    for j in range(8):
        stud(m, x + 0.814 * r * cos(j * pi / 4), y + 0.814 * r * sin(j * pi / 4), z + 0.039, 0.015)


def helm(m, y, c):
    m.lathe(Y * y, [(0.151, 0), (0.175, 0.043), (0.168, 0.234), (0.127, 0.291), (0.031, 0.381)], 10, c)
    course(m, y + 0.182, 0.044, 0.173, GOLD, 10)
    panel(m, 0, y + 0.138, 0.183, 0.256, 0.052, 0.064, IRON)
    panel(m, 0, y + 0.132, 0.202, 0.038, 0.174, 0.054, GOLD)
    for s in BOTH:
        for i in range(3):
            panel(m, s * (0.037 + 0.031 * i), y + 0.069, 0.169, 0.012, 0.043, 0.051, IRON)


def knight():
    m = Mesh()
    for y, h, r, c in [
        (0, 0.232, 0.815, FOOT),
        (0.232, 0.091, 0.778, TRIM),
        (0.323, 0.251, 0.676, SHADE),
        (0.574, 0.564, 0.62, SHADE),
        (1.138, 0.151, 0.687, TRIM),
        (1.289, 0.174, 0.751, FOOT),
    ]:
        course(m, y, h, r, c)
    panel(m, 0, 0.849, 0.661, 0.756, 0.392, 0.061, GOLD)
    for i in range(3):
        panel(m, 0, 0.769 + 0.081 * i, 0.676, 0.412 + 0.067 * i, 0.021, 0.021, FOOT)
    for s in BOTH:
        x = s * 0.199
        m.box((x, 1.559, 0.091), (0.246, 0.192, 0.432), FOOT, b=0.063)
        m.cylinder((x, 1.626, 0), (x, 2.463, 0), (0.102, 0.172), SHADE)
        m.cylinder((x, 1.932, 0), (x, 2.069, 0), 0.159, TRIM)
        m.cylinder((s * 0.367, 3.093, 0), (s * 0.459, 2.691, 0.11), (0.174, 0.133), SHADE)
        m.cylinder((s * 0.459, 2.691, 0.11), (s * 0.067, 2.686, 0.353), (0.142, 0.108), TRIM)
        ball(m, V(s * 0.387, 3.034, 0), 0.204, TRIM)
        ball(m, V(s * 0.068, 2.695, 0.369), 0.109, SHADE)
    m.lathe(
        Y * 2.18, [(0.442, 0), (0.338, 0.334), (0.366, 0.673), (0.411, 0.886), (0.141, 1.081)], 8, SHADE
    )
    course(m, 2.45, 0.114, 0.337, FOOT, 8)
    m.box((0, 2.034, 0.371), (0.087, 1.139, 0.073), TRIM)
    m.box((0, 2.417, 0.371), (0.514, 0.079, 0.108), FOOT)
    ball(m, V(0, 2.789, 0.373), 0.085, GOLD)
    helm(m, 3.208, FOOT)
    m.beam((-0.339, 2.711, 0.155), (-0.413, 2.186, 0.376), 0.104, 0.084, FOOT, X)
    shield(m, -0.414, 2.171, 0.431, 0.364)
    return Mesh().put(m, R=rot(180))


def rack(pikes):
    m = Mesh()
    w = 2.211 if pikes else 1.52
    for s in BOTH:
        x = s * w * 0.47
        m.box((x, 0.065, 0), (0.16, 0.13, 0.649), DARK)
        m.box((x, 0.786, 0), (0.126, 1.571, 0.123), CUT)
        for j in BOTH:
            m.beam((x, 0.121, j * 0.257), (x, 0.591, 0), 0.078, 0.091, HONEY, X)
    for y in (0.228, 1.174):
        m.box((0, y, 0), (w, 0.139, 0.151), OAK)
    n = 8 if pikes else 6
    for j in range(n):
        x = (j - (n - 1) / 2) * w / (n + 1)
        pole = pikes or j in (0, n - 1)
        y = 4.169 if pikes else 1.722
        if pole:
            m.cylinder((x, 0, 0.116), (x, y, 0.116), 0.038, CUT, 7)
            m.lathe(
                V(x, y - 0.117, 0.116), [(0.054, 0), (0.057, 0.112), (0.093, 0.139), (0, 0.356)], 6, STEEL
            )
            m.cylinder((x, y - 0.076, 0.116), (x, y, 0.116), 0.06, GOLD, 7)
        else:
            m.box((x, 0.783, 0.104), (0.083, 0.966, 0.049), STEEL)
            m.box((x, 1.281, 0.139), (0.216, 0.052, 0.079), GOLD)
            m.cylinder((x, 1.263, 0.123), (x, 1.582, 0.123), 0.034, CUT)
            ball(m, V(x, 1.561, 0.123), 0.047, IRON)
    if not pikes:
        shield(m, 0.286, 0.327, 0.239, 0.325)
    return Mesh().put(m, R=rot(180))


def standard():
    m = Mesh()
    m.box((0, 0.119, 0), (0.541, 0.238, 0.541), FOOT, b=0.072)
    m.cylinder(Y * 0.19, Y * 5.181, (0.097, 0.061), OAK, 10)
    for h in (0.288, 1.041, 4.36, 5.042):
        m.cylinder(Y * h, Y * (h + 0.076), 0.099, IRON, 10)
    ball(m, 5.231 * Y, 0.122, GOLD)
    pennant(m, Y * 5.03, 1.512, GOLD)
    for s in BOTH:
        for a, b in [
            (V(0.049, 4.982, 0.007), V(0.68, 5.045, 0.094)),
            (V(0.68, 5.045, 0.094), V(1.284, 4.957, 0.011)),
        ]:
            m.face(
                [
                    a + 0.008 * s * Z,
                    b + 0.008 * s * Z,
                    b - Y * (0.432 if b[0] < 1 else 0.185) + 0.008 * s * Z,
                    a - Y * (0.662 if a[0] < 0.5 else 0.432) + 0.008 * s * Z,
                ],
                RED,
                s * Z,
            )
    return m


def post():
    m = Mesh()
    m.box((0, 0.557, 0), (0.187, 1.114, 0.187), CUT, b=0.023)
    course(m, 1.101, 0.194, 0.111, OAK, 4, 0.018)
    for y in (0.091, 0.851, 1.064):
        course(m, y, 0.089, 0.109, IRON)
    m.cylinder((0, 0.871, -0.067), (0, 0.871, -0.204), 0.047, IRON)
    m.pipe(
        [V(0.088 * cos(i * pi / 6), 0.799 + 0.088 * sin(i * pi / 6), -0.172) for i in range(12)],
        0.016,
        GOLD,
        5,
        closed=True,
    )
    return m


def trough():
    m = Mesh()
    m.box((0, 0.295, 0), (1.878, 0.59, 0.722), SHADE, b=0.055)
    m.box((0, 0.589, 0), (1.762, 0.06, 0.584), "4b9ca3")
    for s in BOTH:
        m.box((0, 0.624, s * 0.334), (1.919, 0.128, 0.119), FOOT)
        m.box((s * 0.895, 0.624, 0), (0.126, 0.126, 0.572), FOOT)
        m.box((0, 0.484, s * 0.364), (1.794, 0.062, 0.056), IRON)
    m.box((1.013, 0.602, 0), (0.215, 1.204, 0.197), TEAL, b=0.037)
    m.pipe([V(1.022, 1.085, 0), V(0.716, 1.085, 0), V(0.656, 0.98, 0)], 0.065, GOLD, 8)
    course(m, 1.165, 0.109, 0.135, IRON, 8, at=1.013 * X)
    return m


def ballista():
    m = Mesh()
    for a in (0, 90):
        f = Mesh()
        f.box((0, 0.093, 0), (2.089, 0.186, 0.262), OAK)
        for s in BOTH:
            f.beam((s * 0.849, 0.146, 0), (s * 0.096, 0.857, 0), 0.123, 0.151, CUT, Z)
            f.box((s * 0.934, 0.107, 0), (0.171, 0.21, 0.291), IRON)
        m.put(f, R=rot(a))
    m.cylinder(Y * 0.107, Y * 1.268, 0.184, CUT, 10)
    course(m, 1.022, 0.158, 0.232, IRON, 10)
    m.box((0, 1.26, 0), (0.351, 0.242, 2.983), OAK)
    for s in BOTH:
        x = 0.504 * s
        m.box((0.171 * s, 1.406, 0), (0.096, 0.091, 2.993), HONEY)
        m.cylinder((x, 0.981, -0.952), (x, 1.774, -0.952), 0.124, CORD, 10)
        if s == 1:
            for y in (1.059, 1.724):
                m.box((0, y, -0.952), (1.329, 0.138, 0.358), CUT)
        m.beam((x, 1.467, -0.954), (s * 1.514, 1.46, -0.561), 0.143, 0.166, CUT, Y)
        m.cylinder((s * 1.488, 1.471, -0.568), (0, 1.502, 1.215), 0.019, CORD, 6)
        for y in (1.12, 1.658):
            m.cylinder((x, y - 0.044, -0.952), (x, y + 0.041, -0.952), 0.144, IRON, 9)
    for x in BOTH:
        for z in (-1.324, 0.271, 1.343):
            m.box((0.19 * x, 1.355, z), (0.129, 0.21, 0.087), IRON)
            m.cylinder((0.235 * x, 1.349, z), (0.278 * x, 1.349, z), 0.033, GOLD, 7)
        m.cylinder((x * 1.481, 1.382, -0.575), (x * 1.481, 1.576, -0.575), 0.091, IRON, 7)
        for y in (1.074, 1.736):
            m.cylinder((x * 0.502, y, -1.121), (x * 0.502, y, -1.175), 0.058, GOLD, 7)
    m.cylinder((0, 1.493, 1.215), (0, 1.493, -1.614), 0.052, HONEY)
    m.cylinder((0, 1.493, -1.592), (0, 1.493, -1.892), (0.131, 0.012), STEEL, 6)
    m.box((0, 1.496, 0.978), (0.045, 0.247, 0.317), RED)
    return m


def trebuchet():
    m = Mesh()
    for s in BOTH:
        x = s * 1.066
        m.box((x, 0.117, 0.531), (0.238, 0.234, 5.911), OAK)
        for z in (-2.232, 0.123, 3.25):
            m.box((x, 0.139, z), (0.329, 0.278, 0.206), IRON)
        for j in BOTH:
            m.beam((x, 0.193, j * 2.071), (x, 3.916, 0), 0.236, 0.271, CUT, X)
            m.beam((x, 0.169, j * 2.19), (x, 1.784, j * 0.863), 0.157, 0.163, HONEY, X)
        m.box((x, 1.672, 0), (0.266, 0.215, 2.889), OAK)
        m.box((x, 3.817, 0), (0.317, 0.281, 0.61), IRON)
        m.cylinder((x, 3.845, 0), (s * 1.371, 3.845, 0), 0.164, GOLD, 9)
        m.box((x, 0.899, 2.835), (0.231, 1.628, 0.238), CUT)
        m.box((x, 1.588, 2.835), (0.269, 0.254, 0.286), IRON)
    for z in (-2.181, -0.221, 2.853):
        m.box((0, 0.136, z), (2.256, 0.192, 0.229), CUT)
    m.cylinder((-1.179, 3.845, 0), (1.177, 3.845, 0), 0.151, IRON, 10)
    m.beam((0, 5.102, -1.684), (0, 0.513, 4.476), 0.279, 0.313, HONEY, X)
    m.cylinder((-0.86, 5.023, -1.596), (0.86, 5.023, -1.596), 0.104, IRON, 9)
    for s in BOTH:
        m.box((0.734 * s, 4.45, -1.596), (0.149, 1.342, 0.211), OAK)
        m.box((0.686 * s, 3.916, -1.598), (0.153, 1.049, 1.117), CUT)
        for j in range(8):
            m.box(
                ((j - 3.5) * 0.166, 3.923, -1.588 + s * 0.509),
                (0.157, 1.048, 0.119),
                tint(CUT, [0.874, 1, 1.161][j % 3]),
            )
        for y in (3.53, 4.356):
            m.box((0, y, -1.596 + s * 0.571), (1.527, 0.13, 0.096), IRON)
    m.box((0, 3.411, -1.595), (1.47, 0.106, 1.115), DARK)
    m.box((0, 4.284, -1.595), (1.208, 0.139, 0.922), FOOT)
    for i in (-1, 0, 1):
        for j in BOTH:
            ball(m, V(i * 0.357, 4.439, -1.599 + j * 0.221), 0.195, SHADE)
    m.cylinder((-1.373, 1.521, 2.834), (1.444, 1.521, 2.834), 0.146, OAK, 10)
    for i in range(8):
        m.cylinder((i * 0.087 - 0.352, 1.521, 2.834), (i * 0.087 - 0.274, 1.521, 2.834), 0.194, CORD, 10)
    for a in range(0, 180, 45):
        q = rot(a, X) @ Y * 0.698
        p = V(1.317, 1.522, 2.835)
        m.cylinder(p - q, p + q, 0.047, CUT, 7)
    m.pipe(
        [V(1.316, 1.521 + 0.655 * sin(i * pi / 9), 2.835 + 0.655 * cos(i * pi / 9)) for i in range(18)],
        0.063,
        IRON,
        6,
        closed=True,
    )
    m.box((0, 0.154, 3.758), (0.824, 0.293, 2.401), OAK)
    for s in BOTH:
        m.box((s * 0.354, 0.376, 3.758), (0.13, 0.241, 2.417), CUT)
        m.cylinder((0, 0.59, 4.454), (s * 0.222, 0.419, 3.612), 0.031, CORD, 6)
    ball(m, V(0, 0.562, 3.611), 0.273, FOOT)
    return m


def shot():
    """Fourteen dressed stones on a planked deck with a raised edge."""
    m = Soft(soft=44, ao=0.13, rough=0.88, paint=TownSheet())
    wood = Random(6)
    for s in BOTH:
        plank(m, (s * 0.369, 0.066, 0), (0.137, 0.132, 1.113), tint(CUT, 0.96), bevel=0.012, density=210)
        for z in (-0.33, 0.33):
            # Skids are pegged up into the deck.
            nail(m, (s * 0.4378, 0.082, z), X * s, 0.013, "5b3a2a")
    for i in range(5):
        plank(m, (0, 0.18, (i - 2) * 0.2192), (1.104 - 0.012 * (i % 2), 0.094, 0.2135), tint(OAK, wood.uniform(1.04, 1.26)), bevel=0.01, density=210)
        for s in BOTH:
            for k in BOTH:
                nail(m, (s * 0.369, 0.2272, (i - 2) * 0.2192 + k * 0.066), Y, 0.0105, "46424c")
    for s in BOTH:
        plank(m, (0, 0.2445, s * 0.526), (1.092, 0.036, 0.042), tint(CUT, 1.05), bevel=0.008, density=210)
        plank(m, (s * 0.526, 0.2445, 0), (0.042, 0.036, 1.004), tint(CUT, 0.98), bevel=0.008, density=210)
    # Six dressed stones, rounded and painted like the kit's river stones, then turned about.
    stones, sheet, waiting, ends = Mesh(), Slabs(768), [], [0]
    golden = (1 + 5**0.5) / 2
    faces = [unit(V(*q)) for a in BOTH for b in BOTH for q in ((0, a, b * golden), (a, b * golden, 0), (b * golden, 0, a))]
    for k in range(6):
        turn = rot(37 * k, V(1, 0.4, k - 2))
        ball = snug(*hull([turn @ q for q in faces]), 6, (-0.176,) * 3, (0.176,) * 3)
        waiting += hew(stones, sheet, *ball, STRATA["chalk" if k % 2 else "granite"], 11 + k, worn=6, fine=3, cracks=0.4, tone=1.06, flecks=20)
        ends.append(len(stones.faces))
    for i, key, q in waiting:
        stones.faces[i][2][:] = sheet.uv(key, q)
    m.paint = Beside(sheet, TownSheet())
    m.paint.shift(plain(m))
    count, turn = 0, Random(9)
    for i in range(3):
        for j in range(3 - i):
            for q in range(3 - i):
                part, k = Mesh(), (count * 5 // 2 + i) % 6
                part.faces = stones.faces[ends[k] : ends[k + 1]]
                R = rot(turn.uniform(0, 360)) @ rot(turn.uniform(-90, 90), X)
                at = V((j - 1 + i * 0.5) * 0.348, 0.401 + 0.254 * i, (q - 1 + i * 0.5) * 0.348)
                m.put(part, at, R)
                count += 1
    return exterior(m)


def models():
    yield "trebuchet", {"rest": trebuchet()}
    yield "ballista", {"rest": ballista()}
    yield "garrison-arms", {"swords": rack(False), "pikes": rack(True)}
    yield "knight-monument", {"statue": knight()}
    yield "practice-stand", {"armour": practice_stand(), "target": practice_stand(True)}
    yield "castle-standard", {"flag": standard()}
    yield "horse-trough", {"water": trough()}
    yield "hitching-post", {"post": post()}
    yield "shot-stack", {"stack": shot()}


if __name__ == "__main__":
    export(models, limit=8000)

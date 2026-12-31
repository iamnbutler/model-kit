"""Farmyard stock, coops and tools on the World Kit field grid.

Animals look along X. The henhouse ramp descends towards -Z. The
separate birds can be placed on the ramp or scattered on the ground.
"""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from menagerie import HENS, fowl
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, unit
from numpy import column_stack, cross
from softform import ball, blob, bone, catmull, shaded, strokes, tube
from streets import curve, pitched
from thimblewick import (
    BOTH,
    CLAY,
    CUT,
    DARK,
    GOLD,
    HONEY,
    IRON,
    LINEN,
    OAK,
    RED,
    STONE,
    TEAL,
    disc,
    panel,
    stud,
    truss,
)
from turned import Soft, Turned, land, lay, mottle, ramp, skin, smooth


def model():
    return Mesh(ao=0.136, rough=0.825)


def ear(m, root, tip, width, face, outer, inner, *, curl=0.3):
    """A cupped ear. face points out of its open side, and the tip nods that way."""
    root, tip, face = V(*root), V(*tip), unit(V(*face))
    d = tip - root
    length = np.linalg.norm(d)
    d = d / length
    face = unit(face - d * (face @ d))
    side = np.cross(d, face)
    back, front = [], []
    for t in np.linspace(0, 1, 7):
        w = width / 2 * float(np.interp(t, [0, 0.2, 0.45, 0.75, 0.93, 1], [0.72, 0.95, 1, 0.68, 0.28, 0.06]))
        mid = root + d * length * (t - 0.1 * t**3) + face * length * curl * t**2.2
        row = [mid + side * w * k + face * w * 0.62 * k * k for k in np.linspace(-1, 1, 7)]
        back.append(row)
        front.append([p + face * 0.016 * (1 - abs(k) ** 3) * (1 - t**5) for p, k in zip(row, np.linspace(-1, 1, 7))])
    t = np.linspace(0, 1, 7)[:, None]
    k = np.abs(np.linspace(-1, 1, 7))[None]
    skin(m, np.array(back)[:, ::-1], lay(np.broadcast_to(rgb(outer), (7, 7, 3)), tint(outer, 0.8), 0.7 * (1 - t) + 0 * k), wrap=False)
    skin(m, front, lay(np.broadcast_to(rgb(inner), (7, 7, 3)), outer, smooth(0.55, 1, k + 0 * t)), wrap=False)


def eye(m, at, out, r, *, iris="4a2f2c", lid="d98b7a", up=Y):
    """A dark glossy eye under a soft lid, with two highlights."""
    out = unit(out)
    side = unit(np.cross(up, out))
    R = column_stack((side, cross(out, side), out))
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r, 0, "2a1a1d"), (r * 0.9, r * 0.36, "2a1a1d"), (r * 0.56, r * 0.62, iris), (0, r * 0.72, iris)], 14, iris, axis=Z, caps=False)
    # The lid wraps the top of the eye and stands just proud of it.
    q = np.linspace(-0.12 * pi, 1.12 * pi, 9)
    rows = [[V(cos(a) * r * s, sin(a) * r * s, h * r) for a in q] for s, h in ((1.34, 0.02), (1.19, 0.34), (1.0, 0.44), (0.92, 0.36))]
    skin(part, rows, np.stack([np.broadcast_to(tint(lid, k), (9, 3)) for k in (1.0, 1.06, 0.92, 0.7)]), wrap=False)
    for x, y, s in ((0.3, 0.34, 0.24), (-0.3, -0.24, 0.11)):
        z = r * 0.72 * (1 - 0.5 * (x * x + y * y)) + r * 0.05
        part.face([V(r * (x + s * cos(a)), r * (y + s * sin(a)), z) for a in np.arange(7) * tau / 7], "fffaf0", Z, norm=Z)
    m.put(part, at, R)


def coat(base, lit, dark, patches):
    """Pale along the back and deep underneath, with soft watercolour patches."""
    ground = shaded(base, lit, dark)

    def paint(p, n):
        c = ground(p, n)
        for at, size, tone in patches:
            f = np.linalg.norm((p - V(*at)) / np.array(size), axis=1) + 0.12 * mottle(p, 7, 3)
            c = lay(c, tint(tone, 1.0) * (0.86 + 0.2 * np.clip(n[:, 1:2] * 0.5 + 0.5, 0, 1)), smooth(1.24, 0.68, f))
        return c

    return paint


def pig(spotted=False):
    """A plump sow. Looks along +X with her ears tipped forward."""
    m = Soft(soft=70, ao=0.12, rough=0.84)
    base, lit, dark = ("f0a590", "ffd0bf", "c96f5e") if not spotted else ("f3c4a2", "ffe4c9", "c58a69")
    muzzle, blush = ("df8176", "f28a78") if not spotted else ("dc9080", "ee9e84")
    form = [
        ball((-0.06, 0.41, 0), (0.44, 0.262, 0.27)),
        ball((-0.335, 0.43, 0), (0.24, 0.262, 0.256)),
        ball((0.18, 0.435, 0), (0.25, 0.264, 0.255)),
        ball((0.45, 0.465, 0), (0.215, 0.205, 0.208)),
        bone((0.52, 0.42, 0), (0.655, 0.392, 0), 0.134, 0.094),
    ]
    for s in BOTH:
        form += [
            ball((0.5, 0.375, s * 0.1), (0.125, 0.098, 0.088)),
            bone((0.2, 0.31, s * 0.148), (0.212, 0.075, s * 0.168), 0.104, 0.058),
            ball((-0.33, 0.32, s * 0.16), (0.155, 0.17, 0.095)),
            bone((-0.33, 0.24, s * 0.165), (-0.318, 0.075, s * 0.172), 0.088, 0.056),
        ]
    patches = [((0.535, 0.4, s * 0.19), (0.085, 0.06, 0.07), blush) for s in BOTH]
    if spotted:
        brown = "5d3c36"
        patches += [((-0.36, 0.62, 0.05), (0.2, 0.17, 0.2), brown), ((0.02, 0.6, 0.18), (0.15, 0.13, 0.13), brown), ((0.12, 0.63, -0.16), (0.17, 0.13, 0.15), brown), ((-0.2, 0.4, 0.28), (0.13, 0.1, 0.09), brown), ((-0.28, 0.36, -0.27), (0.17, 0.12, 0.09), brown), ((0.44, 0.56, 0.15), (0.12, 0.12, 0.1), brown)]
    hide = blob(m, form, 0.0385, coat(base, lit, dark, patches), 0.028)
    field = hide[0]
    if not spotted:
        strokes(m, hide, 26, lambda p: V(-1, -0.12, 0.2 * p[2]), tint(base, 1.09), (0.055, 0.0032), 5, lambda p, n: n[1] > 0.3 and p[0] < 0.3, 0.0022)
    # Snout, nostrils and a small smile.
    nose = Mesh()
    nose.lathe(V(0, 0, 0), [(0.09, -0.035, base), (0.1, -0.012, muzzle), (0.1015, 0.006, tint(muzzle, 1.08)), (0.09, 0.02, tint(muzzle, 1.12)), (0.06, 0.0205, muzzle), (0, 0.019, muzzle)], 20, muzzle, axis=X, ref=Y, caps=False)
    m.put(nose, V(0.736, 0.386, 0), scale=V(1, 0.92, 1.18))
    for s in BOTH:
        for r, tone, x in ((1.0, tint(muzzle, 0.74), 0.7583), (0.7, "5a2a2c", 0.7594)):
            m.face([V(x, 0.392 + 0.026 * r * cos(a), s * 0.042 + 0.0165 * r * sin(a)) for a in np.arange(10) * tau / 10], tone, X, norm=X)
        smile = [land(field, (0.9, y - 0.1, s * z), (x - 0.2, y, s * z * 0.6), 0.001) for x, y, z in ((0.69, 0.33, 0.06), (0.62, 0.318, 0.105), (0.575, 0.335, 0.15))]
        m.pipe(catmull(smile, 2), [0.0035, 0.005, 0.0058, 0.005, 0.003], "9a4e47", 5)
        at = land(field, (0.95, 0.56, s * 0.42), (0.45, 0.46, s * 0.06), -0.009)
        eye(m, at, V(0.7, 0.17, s * 0.74), 0.034, lid="5d3c36" if spotted and s == 1 else tint(base, 0.95))
        ear(m, (0.385, 0.612, s * 0.125), (0.425, 0.815, s * 0.27), 0.205, (0.85, 0.05, s * 0.32), "5d3c36" if spotted else tint(base, 0.98), blush, curl=0.36)
        for x, z in ((0.214, 0.17), (-0.317, 0.174)):
            hoof = Turned([(0.0, 0), (0.05, 0), (0.0655, 0.006), (0.066, 0.03), (0.0605, 0.066), (0.05, 0.078)], lambda a, r, y: (r * (1 - 0.34 * np.exp(-(((a - pi / 2) / 0.2) ** 2))), y))
            part = Mesh()
            hoof.draw(part, 18, lambda a, q, p, n: ramp(p[..., 1], [(0, "4f3432"), (0.03, "7a5450"), (0.078, "a87468")]))
            m.put(part, V(x, 0, s * z))
    curl = [(-0.545, 0.5, 0), (-0.6, 0.535, 0.004), (-0.65, 0.565, 0.018), (-0.682, 0.61, 0.004), (-0.66, 0.652, -0.022), (-0.615, 0.645, -0.012), (-0.606, 0.602, 0.018), (-0.645, 0.578, 0.04), (-0.695, 0.6, 0.036), (-0.72, 0.636, 0.02)]
    tube(m, curl, [0.024, 0.02, 0.0175, 0.016, 0.015, 0.0145, 0.014, 0.013, 0.011, 0.007], [base, tint(base, 0.95), tint(lit, 0.98)], 8, 2)
    return m


def henhouse():
    m = model()
    for s in BOTH:
        for t in BOTH:
            m.box((s * 0.964, 0.346, t * 0.877), (0.208, 0.692, 0.222), OAK)
        m.box((s * 0.937, 0.689, 0), (0.318, 0.204, 2.06), DARK)
    m.box((0, 0.781, 0), (2.287, 0.186, 2.114), CUT, b=0.026)
    pitched(m, 2.16, 2, 2.476, curve(1.412, 2.253, 3.047, 5, 0.325), CLAY, HONEY, bottom=0.853)
    for turn in (0, 180):
        gable = Mesh()
        for side in BOTH:
            gable.box((0.988 * side, 1.49, 1.043), (0.166, 1.407, 0.136), OAK)
        gable.box((0, 2.178, 1.069), (2.186, 0.129, 0.134), CUT)
        truss(gable, 1.81, 2.254, 2.683)
        if turn == 0:
            panel(gable, 0, 1.348, 1.067, 0.847, 0.987, 0.108, "39221d")
            for side in BOTH:
                panel(gable, side * 0.495, 1.423, 1.144, 0.142, 1.234, 0.182, OAK)
            panel(gable, 0, 1.968, 1.177, 1.216, 0.171, 0.191, OAK)
            panel(gable, 0, 1.864, 1.128, 0.837, 0.074, 0.101, TEAL)
        else:
            gable.box((0, 1.395, 1.056), (1.643, 1.032, 0.154), DARK)
            for i in range(6):
                panel(
                    gable,
                    (i - 2.5) * 0.266,
                    1.395,
                    1.175,
                    0.253,
                    0.986,
                    0.058,
                    tint(CUT, 1.06 + 0.07 * (i % 3)),
                )
            for t in BOTH:
                panel(gable, 0, 1.386 + t * 0.314, 1.245, 1.723, 0.134, 0.122, TEAL)
        disc(gable, 0, 2.424, 1.182, 0.142, LINEN, 10, 0.18)
        disc(gable, 0, 2.424, 1.207, 0.098, IRON, 10, 0.047)
        m.put(gable, R=rot(turn))
    for s in BOTH:
        wall = Mesh()
        wall.box((0, 1.682, 1.097), (1.32, 0.518, 0.111), DARK)
        for i in range(6):
            panel(wall, (i - 2.5) * 0.214, 1.684, 1.216, 0.15, 0.421, 0.136, TEAL)
        m.put(wall, R=rot(90 * s))
    a, b = V(0, 0.807, 1.08), V(0, 0.079, 2.788)
    m.beam(a, b, 0.917, 0.134, CUT, ref=X)
    for j in range(7):
        q = a + (b - a) * (0.103 + 0.137 * j)
        m.box(q + 0.094 * Y, (0.992, 0.101, 0.113), HONEY, b=0.014)
    return model().put(m, R=rot(180), scale=0.45)


def billet(m, x, y, front, length, radius, seed, rings=True):
    """Sawn firewood. The cambium ring and heartwood are in the end cap."""
    bark = ("633c2f", "82402e", "5d382e", "733d2a")[seed % 4]
    c = tint("eaa45f", 0.925 + (seed % 5) * 0.029)
    profile = [
        (0.96 * radius, -length, bark),
        (radius, -0.014, bark),
        (0.967 * radius, 0, bark),
        (0.887 * radius, 0, c),
    ]
    if rings:
        profile.extend(((0.63 * radius, 0, c), (0.55 * radius, 0, "b96737"), (0.49 * radius, 0, c)))
    m.lathe(V(x, y, front), profile, 8, c, axis=Z, phase=(seed % 3 - 1) * 0.079)


def woodpile(full=True):
    """Shingled woodshed. Open along -Z, with its sill 0.18 m above grade."""
    m = model()
    for x in (-1.16, 1.16):
        for z in (-0.448, 0.446):
            hi = 1.88 - z * 0.303
            m.box((x, 0.082, z), (0.236, 0.164, 0.227), STONE, b=0.023)
            m.box((x, 0.5 * hi + 0.061, z), (0.166, hi - 0.122, 0.207), OAK, b=0.017)
            m.box((x, 0.228, z), (0.192, 0.093, 0.231), IRON, b=0.016)
        for i in range(4):
            m.box((x, 0.416 + i * 0.336, 0), (0.112, 0.171, 1.012), tint(CUT, 0.961 + 0.047 * (i % 3)))
        m.beam((x, 1.566, 0.647), (x, 1.959, -0.655), 0.161, 0.132, CUT, ref=X)
    for i in range(11):
        m.box(
            ((i - 5) * 0.198, 1.048, -0.462),
            (0.188, 1.78, 0.108),
            tint(HONEY, 0.78 + 0.055 * ((7 * i) % 5)),
        )
    for z in (-0.453, 0.408):
        m.box((0, 0.096, z), (2.298, 0.158, 0.159), DARK)
        m.box((0, 1.694 - z * 0.302, z), (2.532, 0.132, 0.17), OAK)
    for i in range(6):
        m.box((0, 0.181, (i - 2.5) * 0.159), (2.149, 0.084, 0.153), CUT)
    for s in BOTH:
        m.beam((0.813 * s, 1.579, 0.428), (1.144 * s, 1.222, 0.428), 0.106, 0.118, HONEY, ref=Z)
        stud(m, s * 1.158, 1.529, 0.542, 0.04)
        stud(m, s * 1.152, 0.239, 0.577, 0.029)
    roof = Mesh()
    roof.box((0, 0, 0), (2.808, 0.084, 1.38), DARK)
    for i in range(5):
        z = (i - 2) * 0.278
        roof.box((0, 0.062, z), (2.771, 0.075, 0.313), CLAY[i], R=rot(-7, X))
    for s in BOTH:
        roof.box((s * 1.407, 0.028, 0), (0.093, 0.182, 1.47), OAK)
    roof.box((0, 0.092, -0.65), (2.824, 0.127, 0.113), CUT)
    m.put(roof, V(0, 1.867, 0), rot(16, X))
    if full:
        rng = Random(84)
        for row, n in enumerate((7, 6, 7, 6, 4)):
            for i in range(n):
                x = (i - 3 + 0.5 * (row % 2) + (1 if n == 4 else 0)) * 0.295
                z = rng.uniform(0.422, 0.554)
                billet(m, x, 0.368 + row * 0.248, z, z + 0.351, 0.148, 11 * row + i)
    return model().put(m, R=rot(180))


def barrow(loaded=False):
    """Barrow with a single iron tyre, resting on the wheel and two feet."""
    m = model()
    hub = V(0.608, 0.203, 0)
    m.lathe(
        hub,
        [
            (0.154, -0.034, CUT),
            (0.194, -0.034, CUT),
            (0.203, -0.031, IRON),
            (0.203, 0.031, IRON),
            (0.194, 0.034, CUT),
            (0.154, 0.034, CUT),
            (0.154, -0.034, CUT),
        ],
        16,
        CUT,
        axis=Z,
        caps=False,
    )
    for i in range(4):
        q = rot(22.5 + 45 * i, Z)
        m.box(hub, (0.342, 0.025, 0.026), HONEY, R=q)
    m.cylinder(hub - 0.078 * Z, hub + 0.078 * Z, 0.056, OAK, 10)
    m.cylinder(hub - 0.201 * Z, hub + 0.201 * Z, 0.027, IRON, 8)
    for side in BOTH:
        a = V(-0.689, 0.391, side * 0.295)
        b = V(0.657, 0.193, side * 0.118)
        m.beam(a, b, 0.057, 0.066, CUT, ref=Z)
        m.cylinder(a - 0.049 * unit(b - a), a + 0.207 * unit(b - a), 0.041, TEAL, 8)
        m.cylinder(a + 0.156 * unit(b - a), a + 0.194 * unit(b - a), 0.048, GOLD, 8)
        m.box((-0.273, 0.188, side * 0.245), (0.063, 0.351, 0.06), OAK)
        m.box((-0.273, 0.0295, side * 0.245), (0.075, 0.059, 0.069), IRON)
        m.beam((-0.273, 0.07, side * 0.245), (0.011, 0.293, side * 0.202), 0.04, 0.042, HONEY, ref=Z)
    for x in (-0.32, 0.23):
        m.box((x, 0.35 - 0.064 * x, 0), (0.078, 0.083 + 0.128 * x, 0.617), OAK)
    for i in range(5):
        m.box((-0.037, 0.406, (i - 2) * 0.108), (0.77, 0.049, 0.105), tint(HONEY, 0.94 + 0.033 * i))
    for s in BOTH:
        for i in range(2):
            y = 0.462 + 0.103 * i
            m.box(
                (-0.037, y, s * (0.281 + i * 0.034)),
                (0.855 + 0.088 * i, 0.105, 0.041),
                tint(CUT, 1 + 0.133 * i),
                R=rot(18 * s, X),
            )
            m.box(
                (-0.037 + s * (0.393 + i * 0.042), y, 0),
                (0.045, 0.108, 0.542 + i * 0.069),
                tint(HONEY, 0.95 + 0.109 * i),
                R=rot(-22 * s, Z),
            )
        m.box((-0.037, 0.626, s * 0.336), (0.967, 0.047, 0.053), TEAL, b=0.007)
        for e in BOTH:
            m.box((-0.037 + e * 0.316, 0.515, s * 0.334), (0.044, 0.208, 0.034), IRON, R=rot(18 * s, X))
            for j in BOTH:
                m.cylinder(
                    (-0.037 + e * 0.316, 0.515 + j * 0.052, s * (0.34 + j * 0.017)),
                    (-0.037 + e * 0.316, 0.515 + j * 0.052, s * (0.359 + j * 0.017)),
                    0.011,
                    GOLD,
                    6,
                )
    if loaded:
        for row, n in enumerate((5, 4, 3)):
            for i in range(n):
                x = -0.037 + (i - 0.5 * (n - 1)) * 0.142
                z = 0.231 + 0.016 * ((i * 3 + row) % 4)
                billet(m, x, 0.500 + row * 0.12, z, z + 0.216, 0.0717, i + row * 5)
    return m


def travis():
    """The horse stands at the frame pivot, both pointing along +X."""
    m = model()
    for s in BOTH:
        x = 1.106 * s
        m.box((x, 1.842, 0), (0.153, 0.158, 1.424), CUT, b=0.025)
        z = 0.562 * s
        m.box((0, 0.077, z), (2.546, 0.154, 0.25), OAK, b=0.041)
        for t in BOTH:
            m.box((x, 1.041, 0.562 * t), (0.178, 1.87, 0.18), CUT, b=0.023)
            m.box((x, 1.961, 0.562 * t), (0.189, 0.118, 0.195), TEAL, b=0.025)
            for y in (0.221, 1.708):
                m.box((x, y, 0.562 * t), (0.213, 0.094, 0.217), IRON, b=0.028)
                m.cylinder((x, y, 0.644 * t), (x, y, 0.69 * t), 0.027, GOLD, 6)
            m.beam((x, 0.572, 0.567 * t), (x * 0.69, 0.142, 0.567 * t), 0.086, 0.121, HONEY, ref=Z)
        for level, h in enumerate((0.625, 1.136)):
            m.box((0, h, z), (2.118, 0.129, 0.118), [OAK, HONEY][level])
            for t in BOTH:
                m.box((1.009 * t, h, 0.63 * s), (0.269, 0.055, 0.031), IRON)
                for dx in (-0.086, 0.086):
                    m.cylinder(
                        (1.009 * t + dx, h, 0.633 * s), (1.009 * t + dx, h, 0.659 * s), 0.017, GOLD, 6
                    )
    # Windlass and two leather slings hung on the outside of the rail.
    m.cylinder((-1.244, 1.359, -0.555), (1.328, 1.359, -0.555), 0.071, OAK, 10)
    for s in BOTH:
        x = -0.099 + s * 0.39
        m.cylinder((x - 0.08, 1.359, -0.555), (x + 0.08, 1.359, -0.555), 0.092, IRON, 10)
        sling = [
            V(x, 1.44, -0.555),
            V(x, 1.374, -0.65),
            V(x, 1.18, -0.731),
            V(x, 0.595, -0.802),
            V(x, 0.459, -0.768),
            V(x, 0.434, -0.726),
            V(x, 0.553, -0.701),
            V(x, 1.139, -0.653),
        ]
        belt = Mesh()
        belt.pipe([v - x * X for v in sling], 0.02, "973f2b", 4, ref=X, phase=pi / 4, smooth=False)
        m.put(belt, x * X, scale=(3.82, 1, 1))
        m.box((x, 1.041, -0.762), (0.14, 0.077, 0.043), GOLD)
        m.box((x, 1.048, -0.79), (0.104, 0.037, 0.017), DARK)
        m.cylinder((s * 1.198, 1.359, -0.555), (s * 1.235, 1.359, -0.555), 0.101, IRON, 10)
    m.cylinder((1.259, 1.182, -0.706), (1.259, 1.539, -0.404), 0.029, HONEY, 7)
    # Low block and padded fork for a lifted hoof.
    m.box((0.627, 0.177, 0.828), (0.152, 0.354, 0.148), CUT, b=0.019)
    m.box((0.627, 0.089, 0.787), (0.315, 0.121, 0.458), OAK, b=0.03)
    m.box((0.627, 0.366, 0.829), (0.313, 0.089, 0.197), "ac4a29", b=0.023)
    for s in BOTH:
        m.box((0.627 + s * 0.113, 0.403, 0.829), (0.073, 0.107, 0.17), DARK, R=rot(-s * 25, Z))
    return m


def grindstone():
    m = model()
    h = 0.604
    for s in BOTH:
        z = s * 0.159
        m.box((0, 0.041, z), (0.565, 0.082, 0.105), DARK, b=0.015)
        for t in BOTH:
            m.beam((t * 0.217, 0.053, z), (t * 0.044, h, z), 0.075, 0.077, CUT, ref=Z)
        m.box((0, 0.513, z), (0.392, 0.086, 0.098), HONEY)
        m.box((0, 0.58, z), (0.152, 0.138, 0.089), OAK, b=0.017)
        m.box((0, 0.649, z), (0.143, 0.037, 0.108), IRON, b=0.012)
        m.box((s * 0.187, 0.113, 0), (0.074, 0.065, 0.345), OAK)
        for t in BOTH:
            m.cylinder((0.122 * t, 0.513, 0.191 * s), (0.122 * t, 0.513, 0.219 * s), 0.019, GOLD, 6)
    # Whetstone bevels round into a thin ring of fresh-cut grit.
    m.lathe(
        V(0, h, 0),
        [
            (0.207, -0.081, "ad8c70"),
            (0.267, -0.081, "debd93"),
            (0.292, -0.071, "d8c3a6"),
            (0.303, -0.055, "ebd7ac"),
            (0.303, 0.055, "f3e1bf"),
            (0.292, 0.071, "d8c3a6"),
            (0.267, 0.081, "debd93"),
            (0.207, 0.081, "ad8c70"),
        ],
        18,
        STONE,
        axis=Z,
    )
    m.cylinder((0, h, -0.239), (0, h, 0.257), 0.039, IRON, 10)
    for s in BOTH:
        m.cylinder((0, h, 0.069 * s), (0, h, 0.104 * s), 0.098, IRON, 12)
        m.cylinder((0, h, 0.098 * s), (0, h, 0.119 * s), 0.065, HONEY, 8)
    m.beam((0, h, 0.239), (0.143, h - 0.146, 0.239), 0.039, 0.054, IRON, ref=Z)
    m.cylinder((0.143, h - 0.146, 0.209), (0.143, h - 0.146, 0.416), 0.03, TEAL, 8)
    disc(m, 0.143, h - 0.146, 0.426, 0.038, GOLD, 8, 0.025)
    disc(m, 0, h, 0.269, 0.027, GOLD, 8, 0.026)
    # Oak trough below the wheel.
    m.box((0, 0.263, 0), (0.486, 0.065, 0.288), CUT, b=0.011)
    for s in BOTH:
        m.box((0.231 * s, 0.311, 0), (0.038, 0.123, 0.263), CUT)
        m.box((0, 0.327, 0.103 * s), (0.444, 0.126, 0.03), OAK)
    m.box((0, 0.307, 0), (0.434, 0.038, 0.19), "347773")
    return m


def farrier_rack():
    """Peg rail, two hammers, pincers and rake."""
    m = model()
    for s in BOTH:
        x = 0.593 * s
        m.box((x, 0.048, 0), (0.148, 0.096, 0.663), OAK, b=0.018)
        m.box((x, 0.805, -0.031), (0.109, 1.511, 0.125), CUT, b=0.018)
        m.box((x, 1.532, -0.031), (0.133, 0.136, 0.152), TEAL, b=0.024)
        m.beam((x, 0.081, 0.282), (x, 0.482, 0.015), 0.061, 0.059, HONEY, ref=X)
        m.beam((x, 0.081, -0.288), (x, 0.482, -0.05), 0.061, 0.059, HONEY, ref=X)
    m.box((0, 0.156, 0), (1.172, 0.104, 0.28), DARK)
    for i, y in enumerate((0.478, 1.232, 1.382)):
        m.box((0, y, -0.026), (1.392, 0.132, 0.081), tint(HONEY, 1 - 0.095 * i))
        for s in BOTH:
            stud(m, 0.59 * s, y, 0.059, 0.026)
    for j, x in enumerate((-0.411, -0.136, 0.136, 0.411)):
        for d in BOTH:
            m.cylinder((x + 0.052 * d, 1.251, 0.003), (x + 0.052 * d, 1.274, 0.252), 0.018, IRON, 8)
            disc(m, x + 0.052 * d, 1.284, 0.258, 0.025, GOLD, 7, 0.036)
        if j <= 1:
            m.cylinder((x, 0.549 - 0.265 * j, 0.15), (x, 1.417, 0.15), 0.032, CUT, 8)
            m.cylinder((x, 0.519 - 0.265 * j, 0.15), (x, 0.757 - 0.265 * j, 0.15), 0.038, [TEAL, RED][j], 8)
            m.box((x, 1.343, 0.149), (0.229, 0.119, 0.124), IRON, b=0.025)
            for d in BOTH:
                m.box((x + d * 0.108, 1.343, 0.15), (0.038, 0.099, 0.107), "88808a", b=0.012)
        elif j == 2:
            for d in BOTH:
                jaw = [
                    (x + 0.083 * d, 0.55),
                    (x - 0.047 * d, 1.295),
                    (x - 0.091 * d, 1.371),
                    (x - 0.019 * d, 1.46),
                ]
                m.pipe([(a, b, 0.15 + 0.019 * d) for a, b in jaw], 0.021, IRON, n=6, ref=Z, smooth=False)
            disc(m, x, 1.025, 0.201, 0.044, GOLD, 8, 0.098)
        else:
            m.cylinder((x, 0.233, 0.15), (x, 1.329, 0.15), 0.026, CUT, 8)
            m.box((x, 1.303, 0.15), (0.216, 0.042, 0.056), IRON)
            for i in range(4):
                m.box((x + (i - 1.5) * 0.058, 1.402, 0.155), (0.023, 0.187, 0.033), IRON)
    return m


MODELS = {
    "wk-chicken": {kind: partial(fowl, kind) for kind in HENS},
    "wk-pig": {"pink": pig, "spotted": partial(pig, True)},
    "wk-henhouse": {None: henhouse},
    "wk-log-store": {"stacked": woodpile, "empty": partial(woodpile, False)},
    "wk-wheelbarrow": {"empty": barrow, "firewood": partial(barrow, True)},
    "wk-shoeing-frame": {None: travis},
    "wk-grindstone": {None: grindstone},
    "wk-farrier-rack": {None: farrier_rack},
}

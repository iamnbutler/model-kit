"""The black cat, crow and bats. Faces look along +Z. Every clip lasts eight seconds or divides it."""

from math import cos, pi, sin, tau

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, rot, tint, unit
from softform import ball, blob, bone, seat, shaded, sheet, soften, strokes, tube
from thimblewick import BOTH, GOLD
from witchwood import Lit, sway

COAT, SHEEN, DEEP, TUFT = "3b3252", "62557f", "231b34", "7c6e9b"
IRIS, PINK, COLLAR, PUPIL = "b7e34a", "c98a9e", "7a45a6", "130d1b"
FUR = shaded(COAT, SHEEN, DEEP)


def blink(period, shut, n=0.16):
    """Squash the eyes flat at each time in shut."""
    keys = [(0, 1, 1, 1)]
    for t in shut:
        keys += [(t - n / 2, 1, 1, 1), (t, 1, 0.08, 1), (t + n / 2, 1, 1, 1)]
    return {"scale": [*keys, (period, 1, 1, 1)]}


def ear(m, at, s, size=1.0):
    """A cupped ear with a rose lining, closed at the back and sunk into the fur."""
    part = Mesh()
    rings = []
    for v in (0.0, 0.25, 0.5, 0.74, 0.92, 1.0):
        w = 0.046 * (1 - v**1.9) + 0.0022
        mid = V(s * (0.004 + 0.024 * v), 0.112 * v, -0.012 * v)
        back = [mid + V(w * cos(q), 0, -0.027 * sin(q) * (1 - 0.8 * v)) for q in np.linspace(0, pi, 6)]
        front = [mid + V(-w * k, 0, -0.013 * (1 - k * k) * (1 - 0.7 * v) + 0.0035) for k in (0.82, 0.3, -0.3, -0.82)]
        rings.append(back + front)
    n = len(rings[0])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            k = (j + 1) % n
            inside = j in (6, 7, 8)
            out = V(0, 0.1, 1) if j >= 5 else (a[j] + a[k]) / 2 - rings[i][7] * V(1, 1, 0) + V(0, 0, -0.01)
            tone = [tint(PINK, 0.72 + 0.09 * i)] * 2 + [tint(PINK, 0.8 + 0.09 * i)] * 2 if inside and i < 4 else [tint(COAT, 0.9 + 0.07 * i)] * 4
            for f in ((0, 1, 2), (0, 2, 3)):
                q = [(a[j], a[k], b[k], b[j])[x] for x in f]
                if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-9:
                    part.face(q, [tone[x] for x in f], out)
    m.put(soften(part, 58), V(*at), rot(-s * 12, Z), size)


def head(m, eyes, at, awake=True, pupils=None):
    at = V(*at)
    face = [
        ball((0, 0.008, -0.004), (0.108, 0.092, 0.092)),
        ball((-0.055, -0.028, 0.034), (0.056, 0.05, 0.056)),
        ball((0.055, -0.028, 0.034), (0.056, 0.05, 0.056)),
        ball((-0.021, -0.038, 0.083), (0.026, 0.022, 0.024)),
        ball((0.021, -0.038, 0.083), (0.026, 0.022, 0.024)),
        ball((0, -0.016, 0.076), (0.02, 0.026, 0.024)),
        ball((0, -0.06, 0.066), (0.022, 0.014, 0.022)),
    ]
    part = Mesh()
    muzzle = [((0, -0.036, 0.095), (0.05, 0.034, 0.034), SHEEN)]
    skin = blob(part, face, 0.0242, shaded(COAT, SHEEN, DEEP, patches=muzzle), 0.008)
    strokes(part, skin, 10, lambda p: V(p[0] * 9, 0.25, -1), TUFT, (0.027, 0.0014), 4, lambda p, n: p[1] > 0.05 and abs(p[0]) < 0.08)
    strokes(part, skin, 12, lambda p: V(np.sign(p[0]) * 1.2, -0.55, -0.5), TUFT, (0.03, 0.0016), 6, lambda p, n: abs(p[0]) > 0.082 and p[1] < 0.02 and p[2] > -0.02)
    for s in BOTH:
        ear(part, (s * 0.056, 0.05, -0.012), s)
        for k in (-1, 0, 1):
            root = V(s * 0.034, -0.036 + k * 0.008, 0.1)
            part.pipe([root, root + V(s * 0.05, k * 0.011 + 0.006, 0.004), root + V(s * 0.112, k * 0.026 - 0.004, -0.02)], [0.0019, 0.0015, 0.0006], "c9bddb", 3)
        eye = V(s * 0.047, 0.012, 0.08)
        if awake:
            iris, dark = Mesh(), Mesh()
            iris.lathe(O, [(0.0285, 0.0, "5f8a24"), (0.0275, 0.005, "86b632"), (0.021, 0.0125, IRIS), (0.0105, 0.0165, "dcf785"), (0.003, 0.0172, "dcf785")], 12, IRIS, axis=Z, caps=(False, True))
            soften(iris, 60)
            dark.lathe(O, [(0.0305, -0.004, DEEP), (0.031, 0.0015, DEEP), (0.0275, 0.0032, DEEP)], 12, DEEP, axis=Z, caps=False)
            rim = np.arange(12) * tau / 12
            dark.face([V(cos(q) * 0.0092, sin(q) * 0.0205, 0.0184 - 0.002 * abs(sin(q))) for q in rim], PUPIL, Z)
            dark.face([V(0.0085 + 0.0052 * cos(q), 0.0105 + 0.0056 * sin(q), 0.0196) for q in rim[::2]], "ffffff", Z)
            dark.face([V(-0.006 + 0.0024 * cos(q), -0.009 + 0.0024 * sin(q), 0.0196) for q in rim[::3]], "e8f7ff", Z)
            turn = rot(s * 19) @ rot(-3, X)
            eyes.put(iris, at + eye, turn)
            (pupils if pupils is not None else part).put(dark, at + eye if pupils is not None else eye, turn)
        else:
            lid = [eye + V(0.027 * cos(q), 0.004 - 0.015 * sin(q), 0.004 + 0.012 * sin(q)) for q in np.linspace(0.05, pi - 0.05, 8)]
            part.pipe(lid, [0.0016, 0.0027, 0.0032, 0.0034, 0.0034, 0.0032, 0.0027, 0.0016], "b3a5cc", 5)
    nose = Mesh()
    nose.lathe(O, [(0.0125, 0), (0.0115, 0.0045), (0.006, 0.0075)], 9, PINK, axis=Z)
    tip = seat(skin[0], 0, -0.021, 0.2, -0.0025)
    part.put(soften(nose, 60), tip, scale=V(1, 0.72, 1))
    for s in BOTH:
        line = [seat(skin[0], s * x, y, 0.2, 0.0004) for x, y in ((0, -0.028), (0.003, -0.044), (0.016, -0.05), (0.03, -0.042))]
        part.pipe(line, [0.0014, 0.0017, 0.0016, 0.0007], "171021", 4)
    m.put(part, at)


def collar(m, at, r, tilt=0):
    R = rot(tilt, X)
    ring = Mesh()
    ring.lathe(O, [(r * 0.93, -0.014), (r, -0.007), (r, 0.007), (r * 0.93, 0.014)], 14, COLLAR, caps=False)
    m.put(soften(ring, 70), V(*at), R)
    from witch_hut import crescent

    tag = Mesh()
    crescent(tag, (0, 0, 0), 0.025, 0.009, GOLD, 8)
    m.put(tag, V(*at) + R @ V(0, -0.03, r + 0.004))


def sitting():
    """Upright with the tail curled beside the paws. Blinks, tips the head and flicks the tail."""
    m = Lit("Watching", ao=0.05)
    form = [
        ball((0, 0.118, -0.06), (0.112, 0.116, 0.126)),
        ball((0, 0.225, -0.012), (0.086, 0.132, 0.088), rot(10, X)),
        bone((0, 0.3, 0.012), (0, 0.4, 0.028), 0.066, 0.056),
        ball((0, 0.236, 0.042), (0.062, 0.088, 0.05)),
    ]
    for s in BOTH:
        form += [
            ball((s * 0.084, 0.094, -0.03), (0.055, 0.082, 0.096), rot(12, X)),
            bone((s * 0.05, 0.25, 0.03), (s * 0.05, 0.036, 0.084), 0.034, 0.022),
            ball((s * 0.05, 0.021, 0.1), (0.032, 0.022, 0.044)),
            ball((s * 0.104, 0.021, 0.05), (0.032, 0.022, 0.053), rot(s * 14)),
        ]
    bib = [((0, 0.27, 0.095), (0.05, 0.082, 0.05), SHEEN)] + [((s * x, 0.012, z), (0.036, 0.03, 0.036), SHEEN) for s in BOTH for x, z in ((0.05, 0.124), (0.11, 0.088))]
    skin = blob(m, form, 0.0315, shaded(COAT, SHEEN, DEEP, patches=bib), 0.011)
    strokes(m, skin, 26, lambda p: V(p[0] * 2, -1, -0.5), TUFT, (0.042, 0.0019), 2, lambda p, n: p[1] > 0.1 and n[2] < 0.5)
    strokes(m, skin, 12, lambda p: V(-p[0] * 6, -1, 0.1), "8879a6", (0.042, 0.0024), 3, lambda p, n: 0.2 < p[1] < 0.33 and n[2] > 0.6)
    skull, eyes = Mesh(), Mesh()
    neck = (0, 0.37, 0.02)
    head(skull, eyes, (0, 0.456, 0.045))
    collar(skull, (0, 0.374, 0.024), 0.066, 12)
    path = [(0.01, 0.05, -0.16), (0.12, 0.034, -0.2), (0.2, 0.032, -0.125), (0.222, 0.038, -0.01), (0.196, 0.062, 0.078), (0.15, 0.118, 0.098), (0.156, 0.172, 0.08)]
    brush = Mesh()
    tube(brush, path, [0.032, 0.029, 0.027, 0.026, 0.026, 0.027, 0.018], [COAT] * 5 + [SHEEN] * 2, 8, 2)
    flick = [(8 * i / 32, 7 * sin(tau * i / 16) * (0.35 + 0.65 * (i % 32 > 15)), 0, 4 * sin(tau * i / 8) * (i > 15)) for i in range(33)]
    look = [(0, 0, 0, 0), (1.6, 0, 0, 0), (2.0, 15, 2, -7), (3.7, 15, 2, -7), (4.2, -11, -2, 4), (5.6, -11, -2, 4), (6.1, 0, 0, 0), (8, 0, 0, 0)]
    m.part("Head", skull, None, neck, look)
    m.part("Eyes", eyes, "brew", neck, {"rotation": look})
    m.part("Tail", brush, None, path[0], flick)
    return m


def asleep():
    """Curled into a ring with the tail over the nose. The back rises and falls."""
    m = Lit("Asleep", ao=0.05)
    form = []
    ring = [V(0.112 * cos(a), 0.078 + 0.016 * sin(q), 0.112 * sin(a) - 0.02) for q, a in ((pi * i / 8, -0.65 + i * 3.8 / 8) for i in range(9))]
    size = [0.058, 0.074, 0.082, 0.086, 0.086, 0.082, 0.076, 0.07, 0.062]
    form += [bone(a, b, r, q) for a, b, r, q in zip(ring, ring[1:], size, size[1:])]
    form.append(ball((0, 0.062, -0.02), (0.12, 0.062, 0.12)))
    body = Mesh()
    skin = blob(body, form, 0.0282, FUR, 0.014)
    strokes(body, skin, 30, lambda p: V(-(p[2] + 0.02), 0.05, p[0]) * 8, TUFT, (0.042, 0.0019), 3, lambda p, n: n[1] > 0.05)
    skull = Mesh()
    head(skull, Mesh(), O, False)
    m.put(skull, V(0.09, 0.094, 0.118), rot(22) @ rot(16, X) @ rot(-9, Z))
    paw = Mesh()
    blob(paw, [bone((-0.09, 0.05, 0.1), (-0.045, 0.026, 0.165), 0.028, 0.022), ball((-0.034, 0.022, 0.182), (0.026, 0.02, 0.034), rot(-30))], 0.021, FUR, 0.006)
    m.put(paw)
    path = [(-0.15, 0.056, -0.07), (-0.196, 0.044, 0.03), (-0.17, 0.04, 0.13), (-0.085, 0.041, 0.2), (0.02, 0.045, 0.226), (0.1, 0.05, 0.228)]
    tube(m, path, [0.03, 0.031, 0.029, 0.028, 0.029, 0.019], [COAT] * 4 + [SHEEN] * 2, 8, 2)
    m.part("Back", body, None, O, {"scale": [(4 * i / 12, 1 + 0.018 * sin(tau * i / 12), 1 + 0.05 * sin(tau * i / 12), 1 + 0.018 * sin(tau * i / 12)) for i in range(25)]})
    return m


def arched():
    """Back up, tail like a bottle brush. For fence rails and rooftops."""
    m = Lit("Bristling", ao=0.05)
    form = [
        ball((0, 0.245, 0.135), (0.062, 0.07, 0.068)),
        ball((0, 0.31, 0.06), (0.066, 0.068, 0.076)),
        ball((0, 0.33, -0.03), (0.066, 0.064, 0.08)),
        ball((0, 0.262, -0.128), (0.07, 0.074, 0.074)),
        bone((0, 0.262, 0.15), (0, 0.285, 0.21), 0.05, 0.046),
    ]
    for s in BOTH:
        for z, k in ((0.15, 1), (-0.15, -1)):
            form += [
                bone((s * 0.034, 0.22, z * 0.92), (s * 0.044, 0.115, z * 1.02), 0.037, 0.025),
                bone((s * 0.044, 0.115, z * 1.02), (s * 0.046, 0.032, z * 1.06), 0.025, 0.02),
                ball((s * 0.046, 0.021, z * 1.06 + 0.012), (0.03, 0.022, 0.038)),
            ]
    skin = blob(m, form, 0.0352, FUR, 0.012)
    strokes(m, skin, 26, lambda p: V(0, -0.5, -1), TUFT, (0.04, 0.0018), 2, lambda p, n: p[1] > 0.2)
    # Raised hackles stand in soft, overlapping locks.
    for i in range(9):
        z = 0.12 - i * 0.031
        y = np.interp(z, [-0.17, -0.12, -0.03, 0.06, 0.13], [0.305, 0.338, 0.391, 0.375, 0.31])
        h = 0.045 + 0.012 * (i % 2)
        lock = Mesh()
        lock.lathe(O, [(0.017, -0.012, COAT), (0.011, h * 0.4, COAT), (0.0005, h, SHEEN)], 5, COAT, axis=V(0, 1, -0.7 - z), caps=False)
        m.put(soften(lock, 80), V(0.006 * (-1) ** i, y - 0.004, z))
    skull, eyes, pupils = Mesh(), Mesh(), Mesh()
    head(skull, eyes, (0, 0.3, 0.255), True, pupils)
    collar(skull, (0, 0.274, 0.186), 0.054, 68)
    m.put(skull)
    shut = blink(8, (2.4, 2.7, 6.3))
    m.part("Eyes", eyes, "brew", (0, 0.312, 0.335), shut)
    m.part("Pupils", pupils, None, (0, 0.312, 0.335), shut)
    brush = Mesh()
    path = [(0, 0.265, -0.19), (0, 0.32, -0.245), (0, 0.4, -0.26), (0.006, 0.48, -0.235), (0.012, 0.56, -0.24)]
    tube(brush, path, [0.026, 0.046, 0.056, 0.05, 0.012], [COAT, COAT, SHEEN, COAT, SHEEN], 8, 2)
    for i in range(16):
        a, t = i * 2.4, 0.1 + 0.84 * i / 16
        k = t * 4
        j = int(k)
        c = V(*path[j]) + (V(*path[j + 1]) - V(*path[j])) * (k - j)
        r = np.interp(t, np.linspace(0, 1, 5), [0.026, 0.046, 0.056, 0.05, 0.012])
        d = V(cos(a), 0.25, sin(a))
        lock = Mesh()
        lock.lathe(O, [(0.017, -0.012, COAT), (0.0005, 0.03, SHEEN)], 4, COAT, axis=unit(d + Y * 1.3), caps=False)
        brush.put(soften(lock, 80), c + unit(d) * r * 0.86)
    m.part("Tail", brush, None, path[0], sway(4, 0, 0, 7))
    return m


def quill(m, root, tip, w, tone, up=Y, curve=0.0, both=True):
    """One soft-edged feather with a pale shaft."""
    root, tip = V(*root), V(*tip)
    d = tip - root
    side = unit(np.cross(unit(d), up))
    lift = np.cross(side, unit(d))
    rows = []
    for t, k in ((0, 0.4), (0.3, 1), (0.74, 0.9), (0.93, 0.5), (1, 0.08)):
        c = root + d * t + lift * curve * sin(pi * t)
        rows.append([c - side * w * k - lift * w * 0.22 * k, c, c + side * w * k - lift * w * 0.22 * k])
    tones = [[tint(tone, 0.8), tint(tone, 1.22), tint(tone, 0.95)]] * 5
    sheet(m, rows, tones, side=lift, both=both, thick=0.0016)


def crow():
    """Glossy violet-black with a stout beak. Bobs and looks about. Feet meet at the origin."""
    m = Lit("Looking about", ao=0.045)
    gloss = shaded("332b4b", "5f5587", "1f1830")
    form = [ball((0, 0.142, -0.02), (0.058, 0.058, 0.102), rot(-26, X)), ball((0, 0.158, 0.034), (0.052, 0.062, 0.05)), bone((0, 0.18, 0.045), (0, 0.222, 0.06), 0.044, 0.04)]
    for s in BOTH:
        form.append(ball((s * 0.052, 0.156, -0.018), (0.017, 0.046, 0.074), rot(-28, X) @ rot(s * 5)))
    for s in BOTH:
        form.append(bone((s * 0.028, 0.11, 0.006), (s * 0.028, 0.076, 0.006), 0.02, 0.012))
    skin = blob(m, form, 0.0194, gloss, 0.008)
    strokes(m, skin, 26, lambda p: V(p[0] * 3, -1, 0.2), "5f5488", (0.026, 0.0032), 5, lambda p, n: n[2] > 0.35 and p[1] > 0.1)
    for s in BOTH:
        # Three layers of wing feathers lie along the flank and cross at the tail.
        for layer, (n, length, w, tone) in enumerate(((6, 0.185, 0.0155, "2b2342"), (5, 0.12, 0.0165, "3f365e"), (4, 0.066, 0.0165, "564b7b"))):
            for i in range(n):
                f = i / (n - 1)
                root = V(s * (0.0635 + 0.005 * sin(f * pi) + 0.0028 * layer), 0.202 - 0.07 * f, 0.034 - 0.022 * f)
                tip = root + V(-s * 0.026 * (1 - 0.3 * layer), -length * (0.5 - 0.16 * f), -length * (0.86 - 0.02 * f))
                quill(m, root, tip, w, tint(tone, 0.94 + 0.12 * (i % 2)), up=V(s, 0.3, -0.1), curve=0.01, both=False)
        leg = V(s * 0.028, 0, 0.012)
        m.pipe([leg + Y * 0.008, leg + V(0, 0.045, -0.006), leg + V(0, 0.082, -0.004)], [0.0062, 0.0052, 0.006], "6b5a49", 5)
        for d, r in ((-27, 0.05), (0, 0.055), (27, 0.05), (180, 0.034)):
            q = rot(d) @ Z
            m.pipe([leg + Y * 0.007, leg + q * r * 0.5 + Y * 0.0095, leg + q * r * 0.86 + Y * 0.005, leg + q * r * 1.1 + Y * 0.0015], [0.0056, 0.005, 0.004, 0.0009], ["6b5a49", "6b5a49", "5b4b3e", "2b2230"], 4)
    for k in range(-3, 4):
        quill(m, V(k * 0.007, 0.118, -0.082), V(k * 0.0135, 0.055 - abs(k) * 0.002, -0.212 + abs(k) * 0.006), 0.012, "2b2342" if k % 2 else "3b3258", up=V(k * 0.05, 1, -0.5))
    skull, eyes = Mesh(), Mesh()
    at = V(0, 0.238, 0.07)
    top = blob(skull, [ball(at, (0.046, 0.045, 0.05)), ball(at + V(0, -0.016, 0.018), (0.034, 0.03, 0.036)), bone((0, 0.2, 0.05), at, 0.04, 0.036)], 0.0168, gloss, 0.006)
    strokes(skull, top, 16, lambda p: V(0, 0.3, -1), "5f5488", (0.022, 0.0022), 7, lambda p, n: p[1] > 0.245)
    for k, h, c in ((0, 0, "6a6280"), (1, -0.0105, "4a435c")):
        beak = [(0.0185 - 0.004 * k, 0), (0.0172 - 0.004 * k, 0.018), (0.0128 - 0.003 * k, 0.042 - 0.004 * k), (0.0068, 0.062 - 0.007 * k), (0.0008, 0.077 - 0.01 * k)]
        part = Mesh()
        part.lathe(O, [(r, d, tint(c, 1.12 - 5 * d)) for r, d in beak], 10, c, axis=V(0, -0.13 - 0.05 * (1 - k), 1), caps=(True, False))
        skull.put(soften(part, 70), at + V(0, -0.004 + h, 0.036), scale=V(0.82, 1, 1))
    for i in range(5):
        a = (i - 2) * 0.34
        quill(skull, at + V(0.01 * (i - 2), 0.036, 0.002), at + V(0.026 * sin(a), 0.066 - 0.004 * abs(i - 2), -0.044 - 0.005 * (i % 2)), 0.0062, "4a416c", up=V(0, 0.6, 1), both=False)
    for s in BOTH:
        look, side = V(s, 0.12, 0.62), at + V(s * 0.0355, 0.0095, 0.025)
        iris = Mesh()
        iris.lathe(O, [(0.0122, 0, "5f8a24"), (0.0112, 0.0035, "9acb3b"), (0.0066, 0.0058, "d2f071"), (0.002, 0.0062, "d2f071")], 11, IRIS, axis=look, caps=(False, True))
        eyes.put(soften(iris, 60), side)
        dot = Mesh()
        dot.lathe(O, [(0.0142, -0.003, DEEP), (0.0142, 0.0008, DEEP), (0.0118, 0.0014, DEEP)], 11, DEEP, axis=look, caps=False)
        dot.lathe(unit(look) * 0.0058, [(0.0058, 0), (0.005, 0.0012)], 10, PUPIL, axis=look, caps=(False, True))
        dot.lathe(unit(look) * 0.0068 + V(0, 0.003, 0.0015), [(0.0019, 0), (0.0012, 0.0006)], 6, "ffffff", axis=look, caps=(False, True))
        skull.put(dot, side)
    neck = (0, 0.185, 0.045)
    turns = [(0, 0, 0, 0), (0.7, 0, 0, 0), (0.85, 34, 0, 8), (2.1, 34, 0, 8), (2.25, 20, 9, -13), (3.4, 20, 9, -13), (3.55, -30, 0, 0), (4.9, -30, 0, 0), (5.05, -8, 12, 0), (5.3, -8, -3, 0), (5.55, -8, 12, 0), (5.8, 0, 0, 0), (8, 0, 0, 0)]
    m.part("Head", skull, None, neck, turns)
    m.part("Eyes", eyes, "brew", neck, turns)
    return m


def bat_body():
    m = Mesh()
    fur = shaded("5c4684", "8b73b8", "3b2c58", patches=[((0, -0.012, 0.07), (0.045, 0.05, 0.05), "a893cc")])
    form = [ball((0, -0.006, 0), (0.062, 0.068, 0.058)), ball((0, 0.068, 0.026), (0.056, 0.05, 0.05)), ball((0, 0.056, 0.066), (0.021, 0.017, 0.016))]
    skin = blob(m, form, 0.0165, fur, 0.009)
    strokes(m, skin, 16, lambda p: V(p[0] * 5, -1, 0), "a893cc", (0.022, 0.003), 3, lambda p, n: n[2] < 0.75)
    for s in BOTH:
        part = Mesh()
        rows, inner = [], []
        for v in np.linspace(0, 1, 5):
            w = 0.028 * (1 - v**1.6) + 0.002
            c = V(s * (0.034 + 0.026 * v), 0.1 + 0.08 * v, 0.02 - 0.01 * v)
            rows.append([c + V(u * w, 0, -0.012 * (1 - u * u)) for u in np.linspace(-1, 1, 5)])
            inner.append([c + V(u * w * 0.96, 0, -0.007 * (1 - u * u) + 0.002) for u in np.linspace(-1, 1, 5)])
        sheet(part, rows, "5c4684", side=-Z)
        sheet(part, inner, [["5c4684" if j in (0, 4) else "c28bb0" for j in range(5)]] * 5, side=Z)
        m.put(part)
        eye = Mesh()
        eye.lathe(O, [(0.0135, 0, DEEP), (0.0135, 0.003, DEEP), (0.0115, 0.0035, "d8f57c"), (0.005, 0.0065, "f0ffc0")], 12, IRIS, axis=Z, caps=(False, True))
        eye.face([V(cos(a) * 0.0046, 0.0055 * sin(a), 0.0072) for a in np.arange(8) * tau / 8], PUPIL, Z)
        m.put(eye, V(s * 0.0235, 0.081, 0.069), rot(s * 14) @ rot(-10, X))
        m.lathe(V(s * 0.008, 0.044, 0.077), [(0.0033, 0), (0.0004, 0.0125)], 6, "fff6e8", axis=-Y)
        for k in (-1, 0, 1):
            m.pipe([V(s * (0.018 + 0.006 * k), -0.064, 0.012), V(s * (0.018 + 0.008 * k), -0.078, 0.018)], [0.0042, 0.002], "46356a", 5)
    m.lathe(V(0, 0.058, 0.081), [(0.0065, 0), (0.003, 0.004)], 8, "3b2c58", axis=Z)
    return m


def bat_wing(s):
    """Four finger bones carry a membrane that sags between them and scallops at the hem."""
    m = Mesh()
    wrist = V(s * 0.17, 0.165, -0.075)
    root = V(s * 0.045, 0.045, -0.02)
    tips = [V(s * 0.53, 0.0, -0.05), V(s * 0.39, -0.125, 0.012), V(s * 0.225, -0.14, 0.012), V(s * 0.05, -0.052, -0.006)]
    rays = [tips[0], tips[1], tips[2], tips[3]]
    first = [wrist, V(s * 0.37, 0.15, -0.09), tips[0]]
    fingers = [first] + [[wrist, wrist + (t - wrist) * 0.5 + V(s * 0.02, 0.018, -0.012), t] for t in rays[1:3]] + [[wrist, root + V(s * 0.03, 0.03, -0.01), tips[3]]]
    from softform import catmull

    lines = [catmull(f, 3) for f in fingers]
    for a, b in zip(lines, lines[1:]):
        rows = []
        for i in range(len(a)):
            t = i / (len(a) - 1)
            row = []
            for u in np.linspace(0, 1, 5):
                p = a[i] * (1 - u) + b[i] * u
                hang = 4 * u * (1 - u)
                # Pull the hem back towards the wrist and let the skin belly out behind.
                p = p + (wrist - p) * hang * 0.2 * t**3 - Z * hang * 0.03 * t
                row.append(p)
            rows.append(row)
        tones = [[tint("8468b2", 0.78 + 0.34 * t + 0.1 * sin(u * pi)) for u in np.linspace(0, 1, 5)] for t in np.linspace(0, 1, len(a))]
        sheet(m, rows, tones, side=Z, both=True, thick=0.001)
    for line, r in zip(lines[:3], (0.0085, 0.0075, 0.007)):
        m.pipe(line, np.linspace(r, 0.0026, len(line)), "4b3870", 6)
    m.pipe(catmull([root, V(s * 0.1, 0.07, -0.05), wrist], 3), np.linspace(0.0125, 0.009, 7), "5c4684", 7)
    m.lathe(wrist, [(0.006, 0), (0.0005, 0.03)], 6, "e9dcc4", axis=V(-s * 0.3, 1, 0.2))
    return m


def bat(m, name, at, scale, phase, heading):
    """Two hinged wings and a round body on one flight path."""
    R = rot(heading)
    at = V(*at)
    n, period, beats = 32, 8, 16

    def where(t):
        q = tau * t / period
        return V(0.32 * (sin(q + phase) - sin(phase)), 0.09 * (sin(4 * q + phase) - sin(phase)), 0.24 * (sin(2 * q + phase) - sin(phase)))

    move = [(period * i / n, *where(period * i / n)) for i in range(n + 1)]
    m.part(name + " body", Mesh().put(bat_body(), at, R, scale), None, at, {"translation": move})
    for s in BOTH:
        spin, path = [], []
        for i in range(beats * 4 + 1):
            t = period * i / (beats * 4)
            spin.append((t, *_roll(R, s * (8 + 34 * sin(tau * i / 4 + phase)))))
            path.append((t, *np.array([np.interp(t, [k[0] for k in move], [k[a] for k in move]) for a in (1, 2, 3)])))
        m.part(f"{name} wing {'R' if s > 0 else 'L'}", Mesh().put(bat_wing(s), at, R, scale), None, at, {"rotation": spin, "translation": path})


def _roll(R, deg):
    from scipy.spatial.transform import Rotation

    return Rotation.from_matrix(R @ rot(deg, Z) @ R.T).as_euler("YXZ", degrees=True)


def bats():
    """Three small bats on looping paths. Hang the pivot from a branch or a cloud."""
    m = Lit("Flight", ao=0.02)
    bat(m, "First", (-0.62, 0.12, 0.1), 1.0, 0.0, 24)
    bat(m, "Second", (0.42, 0.46, -0.24), 0.8, 2.1, -18)
    bat(m, "Third", (0.64, -0.2, 0.3), 0.66, 4.0, 8)
    return m


MODELS = {
    "witch-black-cat": {"sitting": sitting, "asleep": asleep, "arched": arched},
    "witch-crow": {None: crow},
    "witch-bats": {None: bats},
}

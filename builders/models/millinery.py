"""Felt hats, ribbon, thread and wool for the milliner's shop.

Hats rest on their brims at Y = 0. Bows face +Z, turned a little towards +X.
"""

from functools import partial
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, unit
from softform import catmull
from turned import Soft, Turned, curve, fillet, gem, lay, mottle, ramp, ribbon, skin, smooth

NAVY, GOLD, WINE, AMBER = ("3a3560", "6a6496", "221e3c"), ("f2b548", "ffda86", "b8792a"), ("a02c49", "cf5670", "6a1a33"), ("f0ab45", "ffd07a", "b0702a")
RUST, CREAM = ("dc7a42", "f6a870", "95441f"), ("f4d48c", "fff0c4", "c39a55")
TURN = 0.43  # Where a bow sits, from the front towards +X.


def felt(tone, top, seed=0):
    base, lit, dark = tone

    def colour(a, s, p, n):
        c = ramp(p[..., 1] / top, [(0, dark), (0.3, base), (1, base)])
        c = lay(c, lit, 0.55 * smooth(0.35, 0.95, n[..., 1]))
        c = lay(c, lit, 0.22 * smooth(0.2, 1, np.cos(a + 0.5)))
        return c * (1 + 0.05 * mottle(p, 22, seed))[..., None]

    return colour


def brim(m, r0, r1, under, facing, *, curl=0.02, dip=0.0, thick=0.013, margin=0.014, n=38, piped=False):
    """A stiffened brim, rolled up at the sides. facing covers the top inside a felt margin."""

    def lift(a, r):
        k = np.clip((r - r0) / (r1 - r0), 0, 1.02)
        return k**2.1 * (curl * (0.5 - 0.5 * np.cos(2 * a)) + dip * (0.5 + 0.5 * np.sin(3 * a + 0.8)))

    def shape(a, r, y):
        return r, y + lift(a, r)

    w = r1 - r0
    base, lit, dark = under

    def body(a, s, p, q):
        c = lay(ramp(q[..., 1], [(-1, dark), (0, base), (1, base)]), lit, 0.45 * smooth(r1 - 0.012, r1, np.hypot(p[..., 0], p[..., 2])) * (q[..., 1] > -0.3))
        return c * (1 + 0.04 * mottle(p, 24, 3))[..., None]

    edge = [(r1 - 0.45 * thick, 0), (r1 - 0.08 * thick, 0.22 * thick), (r1, 0.55 * thick), (r1 - 0.12 * thick, 0.86 * thick), (r1 - 0.5 * thick, thick)]
    if piped:
        edge = [(r1 - 0.3 * thick, 0), (r1, 0.5 * thick), (r1 - 0.3 * thick, thick)]
    Turned([(r0 - 0.012, 0.0), (r0 + 0.5 * w, 0.0), *edge, (r1 - margin * 1.15, thick)], shape).draw(m, n, body)
    top = Turned([(r1 - margin, thick - 0.0005), (r1 - margin - 0.0018, thick + 0.0022), *([] if piped else [(r1 - margin - 0.22 * w, thick + 0.0024)]), (r0 + 0.42 * w, thick + 0.0022), (r0 + 0.1 * w, thick + 0.0045), (r0 - 0.003, thick + 0.036)], shape)
    fair, pale, deep = facing

    def cloth(a, s, p, q):
        k = np.hypot(p[..., 0], p[..., 2])
        c = lay(ramp(k, [(r0, deep), (r0 + 0.2 * w, fair), (r1 - 0.25 * w, fair), (r1 - margin, pale)]), pale, 0.3 * smooth(0.3, 1, np.cos(a + 0.5)))
        return c * (1 + 0.035 * mottle(p, 30, 5))[..., None]

    top.draw(m, n, cloth)
    return top


def band(m, crown, y0, y1, tone, *, lift=0.0045, n=38, bow_at=TURN):
    """Ribbon wrapped around the crown, gathered towards the bow."""
    base, lit, dark = tone
    s = np.array([crown.height(y, 0.0, 0.7) for y in (y0, y0 + 0.002, y0 + 0.55 * (y1 - y0), y1 - 0.002, y1)])
    A, S = np.meshgrid(np.arange(n) * tau / n, s)
    P = crown.point(A, S, np.broadcast_to(np.array([0, 1, 1.15, 1, 0])[:, None] * lift, A.shape))
    d = (A - bow_at + pi) % tau - pi
    fold = np.exp(-((d / 0.62) ** 2)) * np.sin(np.array([0, 0.05, 0.55, 0.95, 1])[:, None] * 13 + 3 * d)
    c = ramp(np.broadcast_to(np.array([0, 0.12, 0.6, 0.9, 1])[:, None], A.shape), [(0, dark), (0.12, base), (0.6, lit), (0.9, base), (1, dark)])
    c = lay(c, lit, 0.4 * smooth(0.1, 1, np.cos(A + 0.5)))
    skin(m, P, c * (1 + 0.13 * fold)[..., None])


def bow(m, crown, y, tone, *, size=1.0, at=TURN, rest=0.02, centre=None, tails=True):
    """A tied bow. rest is the height of the brim under its tails."""
    base, lit, dark = tone
    s = crown.height(y, 0.0, 0.7)
    o, w = crown.point(at, s, 0.004), crown.normal(at, s)
    w = unit(w * V(1, 0, 1))
    u = np.cross(Y, w)

    def place(x, h, d):
        return o + (u * x + Y * h + w * d) * size

    for k in (-1, 1):
        loop = [(0, 0.0, 0.006), (0.02, 0.004, 0.019), (0.05, 0.012, 0.029), (0.079, 0.014, 0.025), (0.09, 0.009, 0.012), (0.074, 0.002, 0.004), (0.036, -0.002, 0.002), (0, 0, 0.002)]
        path = catmull([place(k * x, h, d) for x, h, d in loop], 2)
        t = np.linspace(0, 1, len(path))
        wide = np.interp(t, np.linspace(0, 1, 8), [0.017, 0.032, 0.05, 0.058, 0.057, 0.05, 0.034, 0.018]) * size
        ribbon(m, path, unit(Y + u * k * 0.16), wide, [blend3(q, [(0, dark), (0.2, base), (0.42, lit), (0.55, base), (0.75, dark), (1, dark)]) for q in t], cup=0.05, n=2, edge=1.1)
        if tails:
            end = (rest - o[1]) / size
            fall = [(0.002 * k, -0.004, 0.006), (k * 0.016, end * 0.45, 0.017), (k * 0.027, end + 0.016, 0.034), (k * 0.036, end + 0.007, 0.06), (k * 0.05, end + 0.007, 0.094)]
            path = catmull([place(*q) for q in fall], 2)
            t = np.linspace(0, 1, len(path))
            tail(m, path, [unit(u + w * k * -0.3 * q) for q in t], np.interp(t, [0, 0.3, 1], [0.016, 0.03, 0.04]) * size, [blend3(q, [(0, dark), (0.35, base), (0.7, lit), (1, base)]) for q in t])
    if centre:
        gem(m, place(0, 0.0, 0.026), w + Y * 0.12, 0.0165 * size, centre)
    knot = Mesh()
    knot.lathe(V(0, 0, 0), curve([(0.0, -0.021), (0.008, -0.0195), (0.0135, -0.01), (0.0125, 0.0), (0.0135, 0.01), (0.008, 0.0195), (0.0, 0.021)], 1), 10, base)
    for f in knot.faces:
        f[1][:] = tint(base, 1 + 0.16 * f[4][1] + 0.1 * f[4][2])
    m.put(knot, place(0, 0, 0.014), np.column_stack((u, Y, w)), size)


def tail(m, path, across, widths, tones):
    """A ribbon end cut to a swallowtail."""
    grid, c = [], []
    along = np.gradient(path, axis=0)
    for i, (p, a, d, w, t) in enumerate(zip(path, across, along, widths, tones)):
        a = unit(a - unit(d) * (a @ unit(d)))
        cut = unit(d) * w * 0.42 if i == len(path) - 1 else 0
        grid.append([p - a * w / 2 + cut, p - a * w / 4 + cut * 0.4, p - cut * 0.2, p + a * w / 4 + cut * 0.4, p + a * w / 2 + cut])
        c.append([tint(t, 1.12), t, tint(t, 0.97), t, tint(t, 1.12)])
    skin(m, grid, np.array(c), wrap=False, both=True, back=0.8)


def blend3(t, stops):
    return ramp(np.array(t), stops)


def plume(m, path, width, tone, quill, *, rows=16, seed=0, side=Z):
    """A feather with split barbs, curling along its quill."""
    rng = Random(seed)
    spine = catmull(path, max(1, round(rows / (len(path) - 1))))
    base, lit, dark = tone
    along = np.gradient(spine, axis=0)
    grid, tones = [], []
    for i, (p, d) in enumerate(zip(spine, along)):
        t = i / (len(spine) - 1)
        d = unit(d)
        a = unit(np.cross(d, side))
        out = np.cross(a, d)
        w = width / 2 * (sin(pi * (0.1 + 0.9 * t) ** 0.8) ** 0.75 if t < 1 else 0.02) + 0.001
        row, c = [], []
        for k in (-1, -0.55, 0, 0.55, 1):
            split = 1 - (0.3 * rng.random() if abs(k) == 1 and rng.random() < 0.4 else 0)
            # Barbs sweep towards the tip.
            row.append(p + a * w * k * split * (0.86 if k > 0 else 1) + d * w * abs(k) * 0.62 + out * w * 0.3 * abs(k))
            c.append(lay(ramp(np.array(t), [(0, dark), (0.35, base), (1, lit)]), lit if i % 2 else dark, 0.14 + 0.18 * abs(k)))
        grid.append(row)
        tones.append(c)
    skin(m, grid, np.array(tones), wrap=False, both=True, back=0.86)
    lift = [p + unit(np.cross(unit(np.cross(unit(d), side)), unit(d))) * 0.0015 for p, d in zip(spine, along)]
    m.pipe(lift, np.linspace(0.0042, 0.0008, len(lift)) * (width / 0.1), quill, 5)


def straight(r0, r1, h, waist=0.96):
    """A tall crown, drawn in at the waist and flared at the lip."""
    side = curve([(r0 * 1.01, 0.03), (r0 * waist, 0.11 * h / 0.52 + 0.02), (r0 * waist * 1.005, 0.42 * h), (r0 + (r1 - r0) * 0.5, 0.7 * h), (r1, 0.95 * h)], 2)
    return np.vstack([side, [(r1 * 1.002, 0.972 * h), (r1 * 0.985, 0.99 * h), (r1 * 0.94, h), (r1 * 0.86, 0.996 * h), (0.0, 0.992 * h)]])


def oval(a, r, y):
    return r * (1 + 0.018 * np.cos(2 * a)), y


def top_hat():
    m = Soft(soft=58, ao=0.06, rough=0.84)
    crown = Turned(straight(0.181, 0.205, 0.52), oval)
    crown.draw(m, 38, felt(NAVY, 0.52), lo=crown.height(0.05, 0, 0.6))
    brim(m, 0.18, 0.315, NAVY, GOLD, curl=0.03)
    band(m, crown, 0.034, 0.128, GOLD)
    bow(m, crown, 0.083, GOLD, size=1.25, rest=0.02, centre="ffb93c")
    return m


def hat_sign():
    """The shop's gilded hat, hung from a ring on two wires."""
    m = Soft(soft=58, ao=0.08, rough=0.62)
    crown = Turned(straight(0.272, 0.307, 0.45, 0.975), oval)
    crown.draw(m, 48, felt(AMBER, 0.45), lo=crown.height(0.05, 0, 0.6))
    brim(m, 0.268, 0.47, AMBER, WINE, curl=0.03, thick=0.018, margin=0.022, n=52)
    band(m, crown, 0.04, 0.135, WINE, n=48)
    bow(m, crown, 0.088, WINE, size=1.45, rest=0.026, centre="ffb93c")
    ring = [V(0.024 * sin(a), 0.576 + 0.0205 * cos(a), 0) for a in np.arange(16) * tau / 16]
    m.pipe(ring, 0.0055, "5a5160", 7, closed=True)
    for k in (-1, 1):
        eye = [V(k * 0.108 + 0.013 * sin(a), 0.461 + 0.013 * cos(a), 0) for a in np.arange(10) * tau / 10]
        m.pipe(eye, 0.0042, "c98f38", 6, closed=True)
        m.lathe(V(k * 0.108, 0.4455, 0), [(0.017, 0), (0.0165, 0.004), (0.008, 0.0065), (0.0, 0.007)], 12, "e2a84a", caps=False)
        # Two strands twisted together.
        a, b = V(k * 0.105, 0.473, 0), V(k * 0.012, 0.557, 0)
        side, out = unit(np.cross(b - a, Z)), Z
        for h in (0, pi):
            m.pipe([a + (b - a) * t + (side * cos(9 * t + h) + out * sin(9 * t + h)) * 0.0042 for t in np.linspace(0, 1, 13)], 0.0042, "6b6070", 5)
    return m


def feathered():
    """A crooked hat with its crown slumped to one side and a plume on the other."""
    m = Soft(soft=62, ao=0.06, rough=0.84)
    crown = Turned(curve([(0.185, 0.03), (0.181, 0.09), (0.176, 0.17), (0.168, 0.245), (0.156, 0.31), (0.15, 0.37), (0.15, 0.415), (0.138, 0.442), (0.1, 0.452), (0.0, 0.45)], 2)[[0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 18]])
    part = Mesh()
    crown.draw(part, 32, felt(RUST, 0.45), lo=crown.height(0.05, 0, 0.6))

    def slump(p):
        t = smooth(0.17, 0.36, p[1])
        q = rot(-52 * t, Z) @ (p - V(0.02, 0.2, 0)) + V(0.02, 0.2, 0)
        # Creases gather on the inside of the bend.
        fold = 0.012 * sin((p[1] - 0.16) * 62) * smooth(0.15, 0.2, p[1]) * smooth(0.36, 0.27, p[1])
        return q + unit(V(p[0], 0, p[2]) + 1e-9) * fold * (0.35 + 0.65 * (p[0] > 0)) - V(0.016, 0.01, 0) * t

    for f in part.faces:
        p = np.array([slump(q) for q in f[0]])
        m.face(p, f[1])
    brim(m, 0.182, 0.334, RUST, WINE, curl=0.045, dip=0.006, n=34)
    band(m, crown, 0.034, 0.126, WINE, n=32)
    bow(m, crown, 0.082, WINE, size=1.25, rest=0.02, centre="ffb93c")
    plume(m, [(-0.165, 0.09, 0.09), (-0.2, 0.2, 0.108), (-0.235, 0.33, 0.112), (-0.283, 0.46, 0.1), (-0.332, 0.556, 0.082)], 0.115, CREAM, "f0ab45", rows=12, seed=4)
    return m


def bonnet():
    m = Soft(soft=62, ao=0.06, rough=0.84)
    crown = Turned(curve([(0.185, 0.03), (0.181, 0.09), (0.181, 0.16), (0.172, 0.222), (0.147, 0.274), (0.108, 0.305), (0.056, 0.319), (0.0, 0.322)], 2)[[0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14]], lambda a, r, y: (r * (1 + 0.012 * np.cos(2 * a)), y - 0.007 * np.exp(-((np.sin(a) * r / 0.045) ** 2)) * (y > 0.27)))
    crown.draw(m, 38, felt(WINE, 0.32), lo=crown.height(0.05, 0, 0.6))
    brim(m, 0.182, 0.315, WINE, GOLD, curl=0.012, dip=0.016)
    band(m, crown, 0.034, 0.13, GOLD)
    bow(m, crown, 0.083, GOLD, size=1.3, rest=0.02, centre="d23b57")
    return m


def sun_hat(tone):
    """A broad brim with cream piping, a big bow and a spray of feathers."""
    m = Soft(soft=62, ao=0.055, rough=0.84)
    crown = Turned(curve([(0.189, 0.02), (0.186, 0.07), (0.183, 0.125), (0.17, 0.178), (0.143, 0.214), (0.1, 0.233), (0.045, 0.239), (0.0, 0.239)], 2)[[0, 2, 4, 5, 6, 7, 8, 9, 10, 12, 14]], lambda a, r, y: (r * (1 + 0.012 * np.cos(2 * a)), y - 0.008 * np.exp(-((np.sin(a) * r / 0.05) ** 2)) * (y > 0.2)))
    crown.draw(m, 32, felt(tone, 0.24), lo=crown.height(0.03, 0, 0.6))
    top = brim(m, 0.186, 0.334, tone, (tone[0], tone[1], tone[2]), curl=0.012, dip=0.02, margin=0.006, n=32, piped=True)
    edge = [top.point(a, 0.0) + V(sin(a), -0.0042, cos(a)) * V(0.0055, 1, 0.0055) for a in np.arange(32) * tau / 32]
    m.pipe(edge, 0.0072, CREAM[0], 5, closed=True)
    band(m, crown, 0.026, 0.102, CREAM, n=32)
    for i, (turn, length) in enumerate(((-4, 0.17), (16, 0.182), (36, 0.172), (57, 0.158))):
        o = crown.point(TURN + 0.04, crown.height(0.07, 0, 0.7), 0.012 + 0.004 * i)
        d = rot(-turn, unit(V(sin(TURN), 0, cos(TURN)))) @ Y
        out = V(sin(TURN), 0, cos(TURN))
        plume(m, [o, o + d * length * 0.4 + out * 0.012, o + d * length * 0.75 + out * 0.011, o + d * length - out * 0.002], 0.04, (CREAM[0], CREAM[1], "dcae62") if i % 2 else CREAM, "c99a4c", rows=5, seed=i, side=unit(out + Y * 0.01))
    bow(m, crown, 0.066, CREAM, size=1.4, rest=0.022)
    return m


GREEN, ROSE = ("1f6156", "3f9080", "0f3a37"), ("e0486f", "ff8fa6", "9a2348")


# Boxes, reels and wool


def hat_box():
    """A striped paper box with a pale lid and a framed label."""
    m = Soft(soft=50, ao=0.09, rough=0.84)
    box = Turned(fillet([(0.0, 0.0), (0.379, 0.0), (0.386, 0.012), (0.386, 0.79)], [0, 0.006, 0.006, 0], 2))
    n = 48

    def paper(a, s, p, q):
        c = ramp(p[..., 1], [(0, "b9502c"), (0.12, "ea7646"), (0.7, "f08552"), (0.79, "c95f38")])
        return c * (1 + 0.03 * mottle(p, 12, 2))[..., None]

    box.draw(m, n, paper)
    for i in range(16):
        # Printed stripes, edged with a finer line.
        for a0, a1, tone, lift in ((-0.075, 0.075, "ffa873", 0.0007), (-0.098, -0.09, "ffd9a0", 0.0007), (0.09, 0.098, "ffd9a0", 0.0007)):
            a = i * tau / 16 + np.array([a0, (a0 + a1) / 2, a1] if a1 - a0 > 0.1 else [a0, a1])
            s = np.array([box.height(y, 0.3, 1) for y in (0.06, 0.4, 0.768)])
            A, S = np.meshgrid(a, s)
            p, q = box.point(A, S, lift), box.normal(A, S)
            for r in range(2):
                for c in range(len(a) - 1):
                    at = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
                    m.face([p[k] for k in at], [tint(tone, 0.86 + 0.1 * k[0]) for k in at], q[r, c], norm=[q[k] for k in at])
    for y in (0.034, 0.05):
        Turned([(0.3872, y), (0.3872, y + 0.007)]).draw(m, n, "ffe3a8")
    lid = Turned(fillet([(0.383, 0.764), (0.4, 0.764), (0.409, 0.77), (0.41, 0.845), (0.398, 0.857), (0.33, 0.8565), (0.322, 0.852), (0.0, 0.852)], [0, 0.003, 0.003, 0.01, 0.008, 0.003, 0, 0], 2))

    def pale(a, s, p, q):
        k = np.hypot(p[..., 0], p[..., 2])
        c = ramp(p[..., 1], [(0.764, "c9a25e"), (0.785, "f3d594"), (0.845, "fbe6b4"), (0.857, "fff2cf")])
        c = lay(c, "e9c987", 0.5 * (k < 0.324))
        return c * (1 + 0.03 * mottle(p, 9, 6))[..., None]

    lid.draw(m, n, pale)
    for y in (0.783, 0.825):
        Turned([(0.4112, y), (0.4112, y + 0.006)]).draw(m, n, "d9693c")
    Turned([(0.334, 0.8576), (0.329, 0.8576)]).draw(m, n, "d9693c")
    # Label in a pressed brass frame, bent to the wall.
    spot = lambda x, y, lift: box.point(x / 0.386, box.height(0.446 + y, 0.3, 1), lift)
    skin(m, [[spot(0.103 * x, 0.083 * y, 0.0042) for x in (-1, -0.86, -0.4, 0, 0.4, 0.86, 1)] for y in (-1, -0.8, 0.8, 1)], "fff1cb", wrap=False)
    for y0, y1, x0, x1 in ((-0.098, -0.08, -0.118, 0.118), (0.08, 0.098, -0.118, 0.118), (-0.08, 0.08, -0.118, -0.1), (-0.08, 0.08, 0.1, 0.118)):
        x = np.linspace(x0, x1, 7 if x1 - x0 > 0.1 else 2)
        rows = [[spot(u, y0, 0.001) for u in x], [spot(u, y0 + 0.003, 0.0085) for u in x], [spot(u, y1 - 0.003, 0.0085) for u in x], [spot(u, y1, 0.001) for u in x]]
        skin(m, rows, np.stack([np.broadcast_to(tint("e9b044", k), (len(x), 3)) for k in (0.7, 1.1, 1.0, 0.75)]), wrap=False)
        for k in (0, -1):
            m.face([r[k] for r in rows], tint("e9b044", 0.8), V((-1 if k == 0 else 1), 0, 0))
    for i, (x0, x1, y) in enumerate(((-0.062, 0.062, 0.412), (-0.045, 0.045, 0.396))):
        box.stroke(m, [(x0 / 0.386, box.height(y, 0.3, 1)), (0.0, box.height(y + 0.001, 0.3, 1)), (x1 / 0.386, box.height(y, 0.3, 1))], 0.0055, "a8845a", 0.0052, steps=2, taper=0.7)
    # A small painted hat.
    box.stroke(m, [(x / 0.386, box.height(0.4555 + 0.0016 * (abs(x) > 0.03), 0.3, 1)) for x in (-0.054, -0.018, 0.018, 0.054)], 0.0085, "8f2c47", 0.0056, steps=2, taper=0.6)
    for pts, tone in (([(-0.027, 0.459), (0.027, 0.459), (0.03, 0.497), (0.0, 0.5), (-0.03, 0.497)], "8f2c47"), ([(-0.0275, 0.4605), (0.0275, 0.4605), (0.0285, 0.47), (-0.0285, 0.47)], "f2b548")):
        lift = 0.0056 if tone == "8f2c47" else 0.0062
        q = [spot(x, y - 0.446, lift) for x, y in pts]
        m.face(q, tone, Z, norm=Z)
    return m


def spool(tone):
    """Silk wound on a turned maple spool, with a loose end."""
    base, lit, dark = tone
    m = Soft(soft=46, ao=0.05, rough=0.6)
    n, turns = 24, 13
    rows = [(0.128, 0.036)]
    for i in range(turns):
        y = 0.0475 + 0.017 * i
        swell = 0.134 + 0.006 * sin(pi * (i + 0.5) / turns)
        rows += [(swell - 0.004, y - 0.0085), (swell, y)]
    rows += [(0.1305, 0.2595), (0.128, 0.27)]

    def silk(a, s, p, q):
        ridge = np.zeros(len(s))
        ridge[2:-1:2] = 1
        c = ramp(0.5 + 0.5 * np.cos(a + 0.45), [(0, dark), (0.45, base), (0.8, base), (1, lit)])
        return lay(c, dark, 0.5 * (1 - ridge[:, None])) * (1 + 0.06 * np.sin(5 * a + s * 40))[..., None]

    Turned(rows).draw(m, n, silk)

    def maple(a, s, p, q):
        k = np.hypot(p[..., 0], p[..., 2])
        c = ramp(q[..., 1], [(-1, "c49a5c"), (0, "eccb8b"), (1, "f7dfa8")])
        c = lay(c, "d9b06c", 0.55 * (np.sin(k * 260) > 0.2) * (np.abs(q[..., 1]) > 0.8))
        return c * (1 + 0.05 * np.sin(9 * a + 30 * p[..., 1]))[..., None]

    foot = Turned(fillet([(0.0, 0.0), (0.158, 0.0), (0.1645, 0.012), (0.1645, 0.032), (0.156, 0.044), (0.126, 0.05)], [0, 0.007, 0.006, 0.008, 0, 0], 1))
    foot.draw(m, 28, maple)
    head = Turned(fillet([(0.126, 0.266), (0.156, 0.272), (0.1645, 0.284), (0.1645, 0.306), (0.158, 0.3165), (0.112, 0.3155), (0.046, 0.3155), (0.041, 0.323), (0.031, 0.323), (0.026, 0.314), (0.026, 0.29), (0.0, 0.29)], [0, 0, 0.008, 0.006, 0.006, 0, 0, 0, 0, 0, 0, 0], 1))
    start = len(m.faces)
    head.draw(m, 28, maple)
    for f in m.faces[start:]:
        if np.hypot(f[0][:, 0], f[0][:, 2]).max() < 0.0265:
            f[1][:] = tint("4a2c24", 1.0 if f[4][1] < 0.5 else 0.7)
    for r in (0.062, 0.096, 0.134):
        # Turning marks on the end grain.
        Turned([(r + 0.0022, 0.3162), (r - 0.0022, 0.3162)]).draw(m, 28, "dcb473")
    # The end slips off the last turn and curls over the foot.
    end = [V(0.139 * sin(q), 0.075 - 0.01 * i, 0.139 * cos(q)) for i, q in enumerate((0.35, 0.6, 0.85))]
    end += [V(0.128, 0.053, 0.066), V(0.147, 0.049, 0.045), V(0.163, 0.043, 0.026), V(0.171, 0.022, 0.022), V(0.1705, 0.0065, 0.04), V(0.166, 0.0045, 0.066)]
    m.pipe(catmull(end, 2), 0.0042, tint(base, 1.08), 5)
    return m


SCARLET, TEAL = ("cf2c30", "ff7a66", "861722"), ("17877a", "5fc9b2", "0b4a4a")


def reel():
    """Satin ribbon on a printed card reel, with its end coming loose."""
    base, lit, dark = "cf3f58", "f58a94", "8c2039"
    m = Soft(soft=46, ao=0.07, rough=0.56)
    n = 36
    # The last wraps sit a little uneven, so their edges show.
    core = Turned([(0.168, 0.028), (0.176, 0.04), (0.177, 0.12), (0.1755, 0.122), (0.1775, 0.2), (0.1768, 0.3), (0.175, 0.302), (0.176, 0.362), (0.168, 0.374)])

    def satin(a, s, p, q):
        c = ramp(0.5 + 0.5 * np.cos(a + 0.45), [(0, dark), (0.4, base), (0.78, base), (0.96, lit), (1, "ffc0bd")])
        c = lay(c, lit, 0.3 * smooth(0.8, 1, np.cos(a - 1.5)))
        return lay(c, dark, 0.65 * smooth(0.05, 0.028, p[..., 1]) + 0.65 * smooth(0.352, 0.374, p[..., 1]))

    core.draw(m, n, satin)

    def card(a, s, p, q):
        c = ramp(q[..., 1], [(-1, "d2ac6c"), (0, "f0d59d"), (1, "fbe8bb")])
        return c * (1 + 0.03 * mottle(p, 16, 4))[..., None]

    for y in (0.0, 0.37):
        disc = Turned(fillet([(0.0, y), (0.21, y), (0.2165, y + 0.008), (0.2165, y + 0.022), (0.21, y + 0.03), (0.0, y + 0.03)], [0, 0.005, 0.006, 0.006, 0.005, 0], 2))
        disc.draw(m, n, card)
    for r0, r1, tone in ((0.2, 0.194, "cf3f58"), (0.187, 0.184, "e0a24a"), (0.075, 0.07, "cf3f58")):
        Turned([(r0, 0.4006), (r1, 0.4006)]).draw(m, n, tone)
    for i in range(12):
        a = i * tau / 12
        mark = [V(r * sin(a + b), 0.4008, r * cos(a + b)) for r, b in ((0.1, 0), (0.13, 0.13), (0.165, 0), (0.13, -0.13))]
        m.face(mark, "cf3f58" if i % 2 else "e0a24a", Y, norm=Y)
    Turned([(0.034, 0.4006), (0.03, 0.4006)]).draw(m, 20, "a5793e")
    Turned([(0.03, 0.4004), (0.0, 0.4004)]).draw(m, 20, "4a2c24")
    # The last wrap has sprung loose. It stands off the reel, with its end cut to a swallowtail.
    q = np.linspace(0.1, 1.34, 13)
    out = 0.1785 + 0.036 * smooth(0.25, 1.35, q)
    ys = np.linspace(1, -1, 7)  # Top to bottom, so the satin side faces out.
    grid, tones = [], []
    for k, (a, r) in enumerate(zip(q, out)):
        notch = 0.2 * (1 - np.abs(ys)) if k == len(q) - 1 else 0 * ys
        lean = 0.006 * sin(5 * a)
        grid.append([V(r * sin(a - n), 0.2 + 0.158 * y + lean * y, r * cos(a - n)) for y, n in zip(ys, notch)])
        shine = ramp(np.full(7, a), [(0.1, "f07d8a"), (0.36, base), (0.7, lit), (0.9, "ffb3b4"), (1.1, lit), (1.34, base)])
        tones.append(lay(shine, "ffc9c4", 0.5 * (np.abs(ys) > 0.9)))
    skin(m, grid, np.array(tones), wrap=False, both=True, back=0.62)
    return m


def yarn(tone, seed=1):
    """A hand-wound ball: one full winding, then two loose bands laid across it."""
    base, lit, dark = tone
    m = Soft(soft=80, ao=0.02, rough=0.95)
    rng, c0 = Random(seed), V(0, 0.0865, 0)

    def strand(R, r, lat, wide, wave, deep=0.003):
        """One raised turn of wool around the ball, at a latitude in radians."""
        k = max(8, round(22 * cos(lat)))
        q = np.arange(k) * tau / k
        rows = []
        for o, up in ((-wide, -deep), (0.0, 0.0022), (wide, -deep)):
            a = lat + o / r + wave * np.sin(2 * q + lat * 9)
            rows.append(np.stack([np.cos(a) * np.cos(q), np.sin(a), np.cos(a) * np.sin(q)], axis=1) * (r + up))
        rows = np.array(rows) @ R.T
        c = np.stack([np.broadcast_to(rgb(dark if n else base), (k, 3)) for n in (1, 0, 1)]).astype(float)
        # The twist of the ply shows as a pale fleck on every other bend.
        fleck = 0.12 + 0.3 * smooth(0, 1, rows[..., 1] / r) + 0.16 * (np.arange(k) % 2)
        c = lay(c, lit, fleck * np.array([0, 1, 0])[:, None])
        turn = np.r_[0:k, 0]
        skin(m, np.swapaxes(rows + c0, 0, 1)[turn], np.swapaxes(c, 0, 1)[turn], wrap=False)

    R = rot(25) @ rot(24, X)
    core = Turned([(0.0762 * sin(t), 0.0865 - 0.0762 * cos(t)) for t in np.linspace(0, pi, 8)])
    core.draw(m, 14, dark)
    for i in range(16):
        strand(R, 0.0785, -1.42 + i * 2.84 / 15, 0.0082, 0.02, 0.0042)
    # The open ends of the winding sit under the bands.
    for tilt, spin, r in ((90 + 24, 25, 0.0832), (62, -48, 0.0868)):
        R = rot(spin + rng.uniform(-6, 6)) @ rot(tilt, X)
        for j in range(5):
            strand(R, r, (j - 2) * 0.128 + rng.uniform(-0.012, 0.012), 0.0066, 0.03, 0.0075)
    end = catmull([(0.03, 0.018, 0.046), (0.047, 0.0075, 0.052), (0.064, 0.0046, 0.046), (0.077, 0.0044, 0.028), (0.074, 0.0044, 0.005), (0.058, 0.0044, -0.006)], 2)
    m.pipe(end, 0.0044, lit, 6)
    return m


MODELS = {
    "tw-ribbon-top-hat": {None: top_hat},
    "tw-hanging-hat-sign": {None: hat_sign},
    "tw-feathered-hat": {None: feathered},
    "tw-berry-bonnet": {None: bonnet},
    "tw-green-bow-hat": {None: partial(sun_hat, GREEN)},
    "tw-rose-bow-hat": {None: partial(sun_hat, ROSE)},
    "tw-round-hat-box": {None: hat_box},
    "tw-scarlet-silk-spool": {None: partial(spool, SCARLET)},
    "tw-teal-silk-spool": {None: partial(spool, TEAL)},
    "tw-rose-ribbon-reel": {None: reel},
    "tw-green-yarn-ball": {None: partial(yarn, ("7d9a45", "b4cc72", "43602a"))},
    "tw-rust-yarn-ball": {None: partial(yarn, ("a8653a", "dba06a", "5f3320"), 3)},
}

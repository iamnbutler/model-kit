"""Twelve original fabric patterns, drawn by code.

Four families: metallic embroidery, floral lace, patterned sheers, and wool and print.
Every pattern function returns (pixels, (width, height)). Pixels are uint8, H x W x 4. Width and
height are the repeat in drawing units; one unit is UNIT_MM millimetres. u runs right, v runs down.

All-over patterns repeat along u and v. Trims repeat along u only: clamp them along v.

Unless a function says otherwise, the four channels are data, not colour:
  R  thread coverage (0 open, 255 solid)   G  height   B  raised cord   A  slow tone variation
"""

import itertools

import cv2
import numpy as np
from scipy.spatial import Delaunay

UNIT_MM = 0.75
TAU = 2 * np.pi


class Cloth:
    """A drawing surface w x h units, W x H pixels, drawn ss times larger. What leaves one side comes back on the other, in the directions named by wrap."""

    def __init__(s, w, h, W, H, ss=2, wrap="xy"):
        s.w, s.h, s.W, s.H, s.ss = w, h, W, H, ss
        s.kx, s.ky = W * ss / w, H * ss / h
        s.k = (s.kx + s.ky) / 2
        s.shape = (H * ss, W * ss)
        s.ox = (-1, 0, 1) if "x" in wrap else (0,)
        s.oy = (-1, 0, 1) if "y" in wrap else (0,)
        s.wrap = wrap

    def layer(s):
        return np.zeros(s.shape, np.uint8)

    def _put(s, P, m, f):
        P = np.asarray(P, float)
        lo, hi = P.min(0) - m, P.max(0) + m
        for i in s.ox:
            for j in s.oy:
                o = np.array([i * s.w, j * s.h])
                if (hi + o > 0).all() and (lo + o < [s.w, s.h]).all():
                    f(np.round(((P + o) * [s.kx, s.ky] - 0.5) * 16).astype(np.int32))

    def fill(s, L, P, c=255):
        s._put(P, 1, lambda q: cv2.fillPoly(L, [q], c, cv2.LINE_AA, 4))
        return L

    def stroke(s, L, P, w, closed=False, c=255):
        """A line of width w, or of a width given at every point."""
        if np.ndim(w) == 0:
            t = max(1, round(w * s.k))
            s._put(P, w, lambda q: cv2.polylines(L, [q], closed, c, t, cv2.LINE_AA, 4))
            return L
        P = np.asarray(P, float)
        t = np.maximum(1, np.round(np.asarray(w) * s.k)).astype(int)
        i = 0
        while i < len(P) - 1:
            j = i + 1
            while j < len(P) - 1 and t[j] == t[i]:
                j += 1
            s._put(
                P[i : j + 1],
                w[i],
                lambda q, width=int(t[i]): cv2.polylines(
                    L, [q], False, c, width, cv2.LINE_AA, 4
                ),
            )
            i = j
        return L

    def dots(s, L, P, r, c=255):
        r = np.broadcast_to(r, (len(P),))
        for p, q in zip(P, r):
            s._put(
                [p],
                q + 1,
                lambda a, radius=int(q * s.k * 16): cv2.circle(
                    L, (int(a[0, 0]), int(a[0, 1])), radius, c, -1, cv2.LINE_AA, 4
                ),
            )
        return L

    def depth(s, L, most):
        """How far inside the drawn shape each point is, in units, up to most."""
        p = int(most * s.k) + 3
        m = (L > 127).astype(np.uint8)
        m = (
            cv2.copyMakeBorder(m, p, p, p, p, cv2.BORDER_WRAP)
            if s.wrap == "xy"
            else cv2.copyMakeBorder(
                cv2.copyMakeBorder(m, 0, 0, p, p, cv2.BORDER_WRAP),
                p,
                p,
                0,
                0,
                cv2.BORDER_CONSTANT,
            )
        )
        return np.minimum(
            cv2.distanceTransform(m, cv2.DIST_L2, 3)[p:-p, p:-p] / s.k, most
        )

    def round(s, L, r):
        """Height of a cord or a padded shape: rises in a quarter circle over r from its edge."""
        t = s.depth(L, r) / r
        return np.sqrt(np.maximum(1 - (1 - t) ** 2, 0))

    def soft(s, A, sg):
        """Blur by sg units, round the seam."""
        p = int(3 * sg * s.k) + 2
        m = cv2.BORDER_WRAP
        B = cv2.copyMakeBorder(A, 0, 0, p, p, m)
        B = cv2.copyMakeBorder(
            B, p, p, 0, 0, m if "y" in s.wrap else cv2.BORDER_REPLICATE
        )
        return cv2.GaussianBlur(B, (0, 0), sg * s.k)[p:-p, p:-p]

    def down(s, A):
        A = np.asarray(A, np.float32)
        return (
            cv2.resize(A, (s.W, s.H), interpolation=cv2.INTER_AREA) if s.ss > 1 else A
        )

    def unsteady(s, Ls, amp, size, seed=0):
        """Shift the drawing about a little, as thread worked by hand sits: amp and size in units."""
        H, W = s.shape
        p = int(amp * s.k * 2.5) + 3
        X, Y = np.meshgrid(
            np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)
        )
        X += p + noise(W, H, s.w / size, seed + 31).astype(np.float32) * amp * s.k
        Y += p + noise(W, H, s.w / size, seed + 32).astype(np.float32) * amp * s.k
        m = cv2.BORDER_WRAP
        f = lambda L: cv2.copyMakeBorder(
            cv2.copyMakeBorder(L, 0, 0, p, p, m),
            p,
            p,
            0,
            0,
            m if "y" in s.wrap else cv2.BORDER_REPLICATE,
        )
        return [cv2.remap(f(L), X, Y, cv2.INTER_LINEAR) for L in Ls]

    def grid(s):
        """u and v of every pixel, full size."""
        return np.meshgrid(
            (np.arange(s.W) + 0.5) * s.w / s.W, (np.arange(s.H) + 0.5) * s.h / s.H
        )


def noise(W, H, cells, seed=0):
    """Slow variation, -1..1, repeating both ways; cells: how many lumps across."""
    nx = max(3, int(cells))
    ny = max(3, round(cells * H / W))
    g = np.random.default_rng(seed).normal(size=(ny, nx)).astype(np.float32)
    p = 3
    g = cv2.copyMakeBorder(g, p, p, p, p, cv2.BORDER_WRAP)
    X, Y = np.meshgrid(
        (np.arange(W) + 0.5) * nx / W - 0.5 + p, (np.arange(H) + 0.5) * ny / H - 0.5 + p
    )
    a = cv2.remap(g, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC)
    return np.clip(a / 2.2, -1, 1)


def pack(*c):
    return (np.clip(np.stack(c, -1), 0, 1) * 255).round().astype(np.uint8)


def rot(P, a, at=(0, 0), k=1.0):
    c, s = np.cos(a), np.sin(a)
    return np.asarray(P, float) @ np.array([[c, s], [-s, c]]) * k + at


def smooth(P, n=12, closed=False):
    """A flowing line through the points given."""
    P = np.asarray(P, float)
    q = (
        np.concatenate([P[-1:], P, P[:2]])
        if closed
        else np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    )
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    o = []
    for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:]):
        o.append(
            0.5
            * (
                2 * b
                + (c - a) * t
                + (2 * a - 5 * b + 4 * c - d) * t * t
                + (3 * b - a - 3 * c + d) * t**3
            )
        )
    return np.concatenate(o + ([] if closed else [P[-1:]]))


def star(r, tall=1.0, wide=0.68, diag=0.40, waist=0.13, tilt=0.0):
    """An eight-point star: a long upright cross with a small one set between its arms."""
    R = []
    tip = [tall, diag, wide, diag] * 2
    for i in range(8):
        R += [(i * TAU / 8, tip[i] * r), ((i + 0.5) * TAU / 8, waist * r)]
    return rot([(np.sin(a) * q, -np.cos(a) * q) for a, q in R], tilt)


def constellations(w, h, rng, gap=(29, 62), share=0.60):
    """Star places scattered without a grid, some joined in branching chains that never cross. Returns places, chains (unbroken across the seam) and how many threads meet at each place."""
    P = []
    G = []
    for _ in range(5000):
        q = rng.random(2) * [w, h]
        g = rng.uniform(*gap)
        if all(
            np.hypot(*((q - p + [w / 2, h / 2]) % [w, h] - [w / 2, h / 2]))
            > max(g, e) * 0.92
            for p, e in zip(P, G)
        ):
            P.append(q)
            G.append(g)
    P = np.array(P)
    n = len(P)
    off = np.array([(i * w, j * h) for i in (0, -1, 1) for j in (0, -1, 1)])
    A = (P[None] + off[:, None]).reshape(-1, 2)
    nb = [{} for _ in range(n)]
    for t in Delaunay(A).simplices:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            i, j = t[a], t[b]
            for x, y in ((i, j), (j, i)):
                if x < n:
                    d = A[y] - A[x]
                    l = np.hypot(*d)
                    nb[x].__setitem__(
                        (y % n, tuple(np.round(d, 3))), d
                    ) if 24 < l < 92 else None
    deg = np.zeros(n, int)
    C = []
    free = set(range(n))
    goal = share * n
    while len(free) > n - goal:
        i = int(rng.choice(sorted(free)))
        free.discard(i)
        line = [P[i]]
        d0 = None
        stops = [(i, P[i])]
        for _ in range(int(rng.integers(3, 8))):
            o = [(j, d) for (j, _), d in nb[i].items() if j in free]
            if d0 is not None:
                o = [
                    (j, d)
                    for j, d in o
                    if d @ d0 / np.hypot(*d) / np.hypot(*d0) > -0.25
                ]
            if not o:
                break
            j, d = o[int(rng.integers(len(o)))]
            deg[i] += 1
            deg[j] += 1
            line.append(line[-1] + d)
            i = j
            d0 = d
            free.discard(i)
            stops.append((i, line[-1]))
        if len(line) > 1:
            C.append(line)
        for i, p in stops[1:-1]:  # a side branch now and then
            o = [(j, d) for (j, _), d in nb[i].items() if j in free]
            if o and rng.random() < 0.45:
                j, d = o[int(rng.integers(len(o)))]
                free.discard(j)
                deg[i] += 1
                deg[j] += 1
                C.append([p, p + d])
    return P, [np.array(c) for c in C], deg


def thread(c, T, B, p, q, rng, w=1.15, bead=8.0):
    """A couched gold thread from p to q, hung a little slack and strung with beads."""
    d = q - p
    l = np.hypot(*d)
    n = np.array([-d[1], d[0]]) / l
    t = np.linspace(0, 1, 14)[:, None]
    L = p + d * t + n * np.sin(np.pi * t) * l * rng.uniform(-0.035, 0.035)
    c.stroke(T, L, w)
    k = max(2, int(l / bead))
    s = (np.arange(1, k) + rng.uniform(-0.16, 0.16, k - 1)) / k
    Q = np.stack([np.interp(s, t[:, 0], L[:, a]) for a in (0, 1)], 1)
    c.dots(
        B,
        Q,
        np.where(np.arange(k - 1) % 3 == 1, 2.1, 1.45) * rng.uniform(0.9, 1.1, k - 1),
    )


def constellation_embroidery(seed=24):
    """Constellation embroidery, all-over. R beaded thread, G eight-point stars, B tiny scattered sparkles, A height."""
    w = h = 900
    c = Cloth(w, h, 2048, 2048)
    rng = np.random.default_rng(seed)
    T, D, G, B = [c.layer() for _ in range(4)]
    P, C, deg = constellations(w, h, rng)
    for l in C:
        for p, q in itertools.pairwise(l):
            thread(c, T, D, p, q, rng)
    far = lambda a, b: np.hypot(
        *(((np.asarray(a) - b + [w / 2, h / 2]) % [w, h] - [w / 2, h / 2]).T)
    )
    order = rng.permutation(len(P))
    size = np.zeros(len(P))
    big = []
    for r, n, gap in (
        (37, 7, 235),
        (22, 17, 120),
    ):  # the large ones keep well apart, so the repeat does not show
        k = 0
        for i in order:
            if (
                k < n
                and size[i] == 0
                and (not big or far(P[np.array(big)], P[i]).min() > gap)
            ):
                size[i] = r * rng.uniform(0.86, 1.1)
                big.append(i)
                k += 1
    size = np.where(
        size > 0,
        size,
        np.where(deg > 0, rng.uniform(7.5, 12.5, len(P)), rng.uniform(5.5, 11, len(P))),
    )
    for p, r, g in zip(P, size, deg):
        a = rng.normal(0, 0.07)
        c.fill(
            G,
            star(
                r,
                tilt=a,
                wide=0.66 if r > 16 else 0.82,
                diag=0.42 if r > 16 else 0.46,
                waist=0.125 if r > 16 else 0.19,
            )
            + p,
        )
        c.dots(G, [p], r * 0.15 if r > 16 else r * 0.2)
    for i in order[-9:]:  # short chains hanging from a star, with a drop at the end
        if size[i] < 16:
            l = rng.uniform(24, 44)
            p = P[i]
            q = p + [0, l]
            c.stroke(T, [p, q], 1.1)
            c.dots(D, [p + [0, y] for y in np.arange(9, l - 3, 6.5)], 1.3)
            c.fill(G, star(7.5, wide=0.6, diag=0.3, waist=0.2) + q)
    dens = noise(256, 256, 7, seed + 1)
    n = 0
    S = []
    while n < 2900:
        q = rng.random(2)
        if (
            rng.random()
            < 0.16
            + 0.84
            * np.clip(0.5 + 1.1 * dens[int(q[1] * 256), int(q[0] * 256)], 0, 1) ** 2
        ):
            S.append(q * [w, h])
            n += 1
    S = np.array(S)
    r = np.exp(rng.normal(-0.22, 0.30, len(S)))
    c.dots(B, S, np.clip(r, 0.55, 1.9))
    for p in S[rng.permutation(len(S))[:130]]:
        c.fill(B, star(rng.uniform(3.0, 5.6), wide=0.8, diag=0.22, waist=0.16) + p)
    for p in rng.random((210, 2)) * [w, h]:
        c.fill(
            G,
            star(
                rng.uniform(2.6, 4.6),
                wide=0.85,
                diag=0.3,
                waist=0.2,
                tilt=rng.normal(0, 0.1),
            )
            + p,
        )  # single gold stitches between
    ht = np.maximum(0.42 * c.round(T, 0.6), 0.62 * c.round(D, 1.5))
    ht = np.maximum(
        ht, (G > 127) * (0.35 + 0.65 * np.minimum(c.depth(G, 3.2) / 3.2, 1) ** 0.8)
    )
    ht = np.maximum(ht, 0.35 * c.round(B, 1.0))
    return pack(
        c.down(np.maximum(T, D)) / 255, c.down(G) / 255, c.down(B) / 255, c.down(ht)
    ), (w, h)


def crescent(r, a=0.0, bite=0.80, shift=0.38):
    """A moon with sharp horns: one disc with another taken out of its side."""
    x = (1 - bite**2 + shift**2) / (2 * shift)
    o = np.arccos(x)
    i = np.arctan2(np.sqrt(1 - x * x), x - shift)
    t = np.linspace(o, TAU - o, 30)
    q = np.linspace(TAU - i, i, 26)
    return rot(
        np.concatenate(
            [
                np.c_[np.cos(t), np.sin(t)],
                np.c_[np.cos(q) * bite + shift, np.sin(q) * bite],
            ]
        )
        * r,
        a,
    )


def gauze(c, pitch, slant=1.0):
    """Fine gold threads laid side by side, for a ground that is half gold and half cloth; pitch is rounded so that it repeats."""
    X, Y = np.meshgrid(
        (np.arange(c.shape[1]) + 0.5) / c.kx, (np.arange(c.shape[0]) + 0.5) / c.ky
    )
    n = round(c.w / pitch)
    return (0.5 + 0.5 * np.cos(TAU * (X * n / c.w + slant * Y * n / c.w))).astype(
        np.float32
    )


def finish_gold(c, line, pad, pipe, cell, inside, hatch, tone=0.62):
    """Puts a gold band together: laid ground, dark cells, cords, padded motifs and piping. R gold, G height, B dark cloth, A piping."""
    ln, pd, pp, ce, ins = [
        x.astype(np.float32) / 255 for x in (line, pad, pipe, cell, inside)
    ]
    gold = np.maximum.reduce([ln, pd, pp])
    ground = ins * (1 - ce) * (1 - gold) * hatch * tone
    h = np.maximum.reduce(
        [
            0.62 * c.round(line, 0.9),
            0.95 * np.minimum(c.depth(pad, 2.4) / 2.4, 1) ** 0.8,
            0.88 * c.round(pipe, 1.3),
            0.5 * ground,
        ]
    )
    return pack(
        c.down(np.maximum(gold, ground)), c.down(h), c.down(ce * (1 - gold)), c.down(pp)
    )


def star_and_moon_border():
    """Star and moon border, a trim. Two cords cross in a chain of pointed cells on a laid metallic ground.
    R metallic thread, G height, B open ground cloth, A piping along both edges."""
    w, h = 480, 60
    c = Cloth(w, h, 2048, 256, wrap="x")
    line, pad, pipe, cell, ins = [c.layer() for _ in range(5)]
    m = h / 2
    u = np.linspace(-20, w + 20, 900)
    amp = 17.5
    wave = lambda u, s: (
        m + s * amp * np.sin(np.pi * u / 60) * (1 + 0.10 * np.cos(TAU * u / 60))
    )
    c.fill(ins, [(-9, 4), (w + 9, 4), (w + 9, h - 4), (-9, h - 4)])
    for k in range(8):
        x = np.linspace(k * 60, k * 60 + 60, 50)
        a = np.abs(wave(x, 1) - m)
        c.fill(cell, np.r_[np.c_[x, m - a], np.c_[x, m + a][::-1]])
    for s in (-1, 1):
        c.stroke(line, np.c_[u, wave(u, s)], 1.9)
    for k in range(8):  # inside line of each cell, then what it holds
        x = np.linspace(k * 60 + 9, k * 60 + 51, 40)
        a = np.abs(wave(x, 1) - m) - 4.2
        [c.stroke(line, np.c_[x, m + s * np.maximum(a, 0)], 0.8) for s in (-1, 1)]
        X = k * 60 + 30
        if k % 2 == 0:
            c.fill(pad, star(13.2, wide=1.22, diag=0.62, waist=0.24) + [X, m])
            c.dots(pad, [(X, m)], 2.6)
            c.dots(pad, [(X - 20.5, m), (X + 20.5, m)], 1.3)
        elif k % 4 == 1:
            c.fill(pad, crescent(9.4, -0.45) + [X - 1.5, m])
            c.fill(pad, star(5.2, wide=0.9, diag=0.45, waist=0.2) + [X + 4.4, m - 1.6])
            c.dots(pad, [(X - 16, m), (X + 16, m)], 1.3)
        else:
            [
                c.fill(
                    pad,
                    rot(
                        [(0, 0), (2.6, -4.4), (0, -10.5), (-2.6, -4.4)],
                        i * TAU / 4,
                        (X, m),
                    ),
                )
                for i in range(4)
            ]
            [
                c.dots(pad, rot([(6.2, 0)], TAU / 8 + i * TAU / 4, (X, m)), 1.3)
                for i in range(4)
            ]
            c.dots(pad, [(X, m)], 1.9)
    for k in range(8):  # where the cords cross: a stud, a sprig above and below
        X = k * 60
        c.fill(pad, rot([(0, -4.6), (3.4, 0), (0, 4.6), (-3.4, 0)], 0, (X, m)))
        for s in (-1, 1):
            c.fill(
                pad,
                star(5.8 if k % 2 else 7.2, wide=0.86, diag=0.5, waist=0.22)
                + [X, m + s * 15.4],
            )
            c.stroke(line, [(X, m + s * 4), (X, m + s * 10)], 1.0)
            for f in (-1, 1):
                L = smooth(
                    [
                        (X + f * 2, m + s * 9),
                        (X + f * 9, m + s * 17.5),
                        (X + f * 17, m + s * 21.6),
                        (X + f * 21.5, m + s * 19.2),
                        (X + f * 19, m + s * 17.2),
                    ]
                )
                c.stroke(line, L, 1.05)
                c.fill(
                    pad,
                    rot(
                        [(0, 0), (2.9, -1.7), (6.6, 0), (2.9, 1.7)],
                        np.arctan2(-s * 0.9, f * 0.35),
                        (X + f * 12, m + s * 19.6),
                    ),
                )
                c.dots(pad, [(X + f * 19.4, m + s * 18.2)], 1.35)
    for y, t in ((2.2, 2.7), (h - 2.2, 2.7)):
        c.stroke(pipe, [(-9, y), (w + 9, y)], t)
    for y in (5.8, h - 5.8):
        c.stroke(pipe, [(-9, y), (w + 9, y)], 0.9)
    return finish_gold(c, line, pad, pipe, cell, ins, gauze(c, 1.9)), (w, h)


def star_brocade_band():
    """Star brocade band, a trim. Open frames and stars linked by scrolls. Channels as star_and_moon_border."""
    w, h = 260, 48
    c = Cloth(w, h, 1024, 192, ss=3, wrap="x")
    line, pad, pipe, cell, ins = [c.layer() for _ in range(5)]
    m = h / 2
    c.fill(ins, [(-9, 3), (w + 9, 3), (w + 9, h - 3), (-9, h - 3)])
    c.fill(cell, [(-9, 4), (w + 9, 4), (w + 9, h - 4), (-9, h - 4)])
    for k in range(2):
        X = 65 + 130 * k
        F = np.array(
            [
                (0, -18.2),
                (6, -12.5),
                (15.5, -9.5),
                (11.5, 0),
                (15.5, 9.5),
                (6, 12.5),
                (0, 18.2),
                (-6, 12.5),
                (-15.5, 9.5),
                (-11.5, 0),
                (-15.5, -9.5),
                (-6, -12.5),
            ]
        )
        c.stroke(line, F + [X, m], 2.7, True)
        c.stroke(line, F * 0.70 + [X, m], 0.9, True)
        for s in (-1, 1):
            c.fill(
                pad,
                rot(
                    [(0, 0), (2.6, -4), (0, -8.6), (-2.6, -4)],
                    0 if s < 0 else np.pi,
                    (X, m + s * 2.4),
                ),
            )
        for s in (-1, 1):
            c.fill(
                pad,
                rot(
                    [(0, 0), (2.1, -3.6), (0, -7.4), (-2.1, -3.6)],
                    s * TAU / 4,
                    (X + s * 2.4, m),
                ),
            )
            c.fill(
                pad,
                rot([(0, -3.1), (4.2, 0), (0, 3.1), (-4.2, 0)], 0, (X + s * 15.6, m)),
            )
        c.dots(pad, [(X, m)], 2.2)
        Y = X + 65
        c.fill(pad, star(12.5, wide=1.05, diag=0.52, waist=0.2) + [Y, m])
        c.dots(pad, [(Y, m)], 2.2)
        for s in (-1, 1):  # scrolls from each frame towards the star
            for q in (-1, 1):
                L = smooth(
                    [
                        (X + s * 19, m + q * 1.0),
                        (X + s * 27, m + q * 9),
                        (X + s * 37, m + q * 11.5),
                        (X + s * 43, m + q * 7),
                        (X + s * 39.5, m + q * 3.2),
                        (X + s * 36, m + q * 5.8),
                    ]
                )
                c.stroke(line, L, 1.35)
                c.fill(
                    pad,
                    rot(
                        [(0, 0), (3.4, -2.1), (8, 0), (3.4, 2.1)],
                        np.arctan2(q * 0.8, s * 0.9),
                        (X + s * 29, m + q * 9.8),
                    ),
                )
                c.dots(pad, [(X + s * 36.8, m + q * 6.0)], 1.5)
            c.dots(pad, [(X + s * 50, m)], 1.6)
            c.dots(pad, [(X + s * 24.5, m)], 1.3)
    for y in (2.1, h - 2.1):
        c.stroke(pipe, [(-9, y), (w + 9, y)], 2.5)
    for y in (5.2, h - 5.2):
        c.dots(pad, [(x, y) for x in (np.arange(52) + 0.5) * w / 52], 0.95)
    return finish_gold(c, line, pad, pipe, cell, ins, gauze(c, 1.9), 0.0), (w, h)


def net(c, pitch, w, full=False):
    """Six-sided net, one hole every pitch, thread w wide; fitted so that it repeats. Full: on the drawing's large grid."""
    H, W = c.shape if full else (c.H, c.W)
    a = c.w / round(c.w / pitch)
    n = 2 * max(1, round(c.h / (a * 0.8660) / 2))
    b = c.h / n
    X, Y = np.meshgrid(
        ((np.arange(W) + 0.5) * c.w / W).astype(np.float32),
        ((np.arange(H) + 0.5) * c.h / H).astype(np.float32),
    )
    best = None
    for ox, oy in ((0, 0), (a / 2, b)):
        x = X - ox
        y = Y - oy
        x = x - a * np.round(x / a)
        y = (y - 2 * b * np.round(y / (2 * b))) * (0.8660 * a / b)
        d = x * x + y * y
        e = np.maximum(
            np.abs(x),
            np.maximum(np.abs(0.5 * x + 0.8660 * y), np.abs(0.5 * x - 0.8660 * y)),
        )
        if best is None:
            best, E = d, e
        else:
            E = np.where(d < best, e, E)
    f = a / 2 - E
    px = c.w / W
    return np.clip((w / 2 - f) / px + 0.5, 0, 1)


class Lace:
    """Motifs laid one over another: whatever is put down later hides what is beneath it."""

    def __init__(s, c, cord):
        s.c = c
        s.cord = cord
        s.S, s.F, s.C, s.O, s.V = [
            c.layer() for _ in range(5)
        ]  # clothwork, light stitch, cord, open net inside a motif, veins

    def clear(s, P):
        [s.c.fill(L, P, 0) for L in (s.S, s.F, s.C, s.O, s.V)]

    def shape(s, P, kind="S", cord=1.0):
        """One closed piece: clothwork (S), light stitch (F) or a net window (O), with a cord round it."""
        s.clear(P)
        s.c.fill({"S": s.S, "F": s.F, "O": s.O}[kind], P)
        if cord:
            s.c.stroke(s.C, P, s.cord * cord, True)

    def line(s, P, w=1.0):
        s.c.stroke(s.C, P, s.cord * w)

    def vein(s, P, w=0.7):
        s.c.stroke(s.V, P, w)

    def eye(s, p, r, cord=0.6):
        """A worked eyelet: an open hole with a cord round it."""
        P = [
            (p[0] + np.cos(t) * r, p[1] + np.sin(t) * r)
            for t in np.linspace(0, TAU, 17)[:-1]
        ]
        s.shape(P, "O", cord)

    def petal(
        s,
        x,
        y,
        a,
        r,
        w,
        rng,
        ruffle=5,
        deep=0.075,
        kind="S",
        inner="F",
        cord=1.0,
        base=0.10,
        q=0.60,
    ):
        """A broad petal with a ruffled end; a lighter part near its root, and veins."""
        t = np.linspace(0, 1, 64)
        th = (t - 0.5) * 2
        e = 1 - np.abs(th) ** 2.6
        L = (
            r
            * (base + (1 - base) * e**0.42)
            * (1 + deep * np.abs(np.cos(np.pi * ruffle * t)) * (e > 0.25) - deep * 0.5)
        )
        X = w / 2 * np.sin(np.pi / 2 * th) * np.minimum(1.0, (L / r) ** 0.55 * 1.06)
        P = rot(np.stack([X, -L], 1), a, (x, y))
        P = np.concatenate([P, rot([(0, -base * r * 0.3)], a, (x, y))])
        s.shape(P, kind, cord)
        if inner:
            I = rot(np.stack([X * q, -L * q], 1), a, (x, y))
            s.c.fill(s.S, I, 0)
            s.c.fill(s.F if inner == "F" else s.O, I)
            if inner == "O":
                s.c.stroke(s.C, I, s.cord * 0.6, True)
        for k in (-0.30, -0.12, 0.05, 0.22) if inner != "O" else ():
            s.vein(
                rot(
                    smooth(
                        [
                            (k * w * 0.35, -r * 0.26),
                            (k * w * 0.8, -r * 0.55),
                            (k * w * 1.25, -r * (0.84 - abs(k) * 0.5)),
                        ],
                        6,
                    ),
                    a,
                    (x, y),
                )
            )

    def bloom(
        s,
        x,
        y,
        r,
        rng,
        n=5,
        a=0.0,
        inner="F",
        rings=2,
        centre="eyes",
        ruffle=5,
        second=0.53,
        q0=0.60,
    ):
        """A full flower seen from above."""
        for q in range(rings):
            k = 1 - (1 - second) * q
            o = list(range(n))
            o = o[::2] + o[1::2]
            for i in o:
                s.petal(
                    x,
                    y,
                    a + (i + 0.5 * q) * TAU / n + rng.normal(0, 0.05),
                    r * k * rng.uniform(0.95, 1.05),
                    r * k * TAU / n * (1.02 if n < 6 else 1.08),
                    rng,
                    ruffle=ruffle - q,
                    inner=inner if q == 0 else ("F" if inner else None),
                    cord=1.0 if q == 0 else 0.8,
                    q=q0 if q == 0 else 0.60,
                )
        h = r * (0.22 if rings > 1 else 0.30)
        s.shape(
            [
                (
                    x + np.cos(t) * h * (1 + 0.07 * np.cos(8 * t)),
                    y + np.sin(t) * h * (1 + 0.07 * np.cos(8 * t)),
                )
                for t in np.linspace(0, TAU, 49)[:-1]
            ],
            "S",
            0.8,
        )
        if centre == "eyes":
            [
                s.eye(
                    (x + np.cos(t) * h * 0.56, y + np.sin(t) * h * 0.56), h * 0.20, 0.42
                )
                for t in np.arange(5) * TAU / 5 + a
            ]
        else:
            s.shape(
                rot(
                    [(0, -h * 0.62), (h * 0.52, 0), (0, h * 0.62), (-h * 0.52, 0)],
                    a,
                    (x, y),
                ),
                "O",
                0.6,
            )

    def leaf(s, x, y, a, l, w, bend=0.12, kind="O", vein=True, edge=0, cord=1.0):
        """A long leaf from its root at x,y; edge>0 gives it that many teeth a side."""
        t = np.linspace(0, 1, 60)
        m = np.stack([bend * l * np.sin(np.pi * t), -l * t], 1)
        b = (
            w
            / 2
            * np.sin(np.pi * t**0.82) ** 0.9
            * (1 + (0.13 * np.abs(np.sin(np.pi * edge * t)) if edge else 0))
        )
        P = np.concatenate([m + np.c_[b, 0 * b], (m - np.c_[b, 0 * b])[::-1]])
        s.shape(rot(P, a, (x, y)), kind, cord)
        if vein:
            s.c.stroke(
                s.C if kind == "O" else s.V,
                rot(m[3:50], a, (x, y)),
                s.cord * 0.55 if kind == "O" else 0.9,
            )
            for q in (0.24, 0.40, 0.56, 0.70):
                i = int(q * 59)
                for f in (-1, 1):
                    s.vein(
                        rot(
                            [m[i], m[min(i + 9, 59)] + [f * b[i] * 0.72, 0]], a, (x, y)
                        ),
                        0.65,
                    )

    def finish(
        s,
        ground,
        window,
        seed=0,
        inside=None,
        solid=0.95,
        light=0.60,
        sheer=0.30,
        sway=0.5,
    ):
        c = s.c
        s.S, s.F, s.C, s.O, s.V = c.unsteady((s.S, s.F, s.C, s.O, s.V), sway, 9.0, seed)
        S, F, C, O, V = [c.down(L) / 255 for L in (s.S, s.F, s.C, s.O, s.V)]
        X, Y = c.grid()
        n1 = round(c.w / 1.9)
        q = noise(c.W, c.H, c.w / 11, seed + 8) * 1.3
        wv = 0.5 + 0.25 * (
            np.cos(TAU * ((X + Y) * n1 / c.w) + q)
            + np.cos(TAU * ((X - Y) * n1 / c.w) - q)
        )
        fuzz = noise(c.W, c.H, c.w / 1.6, seed + 9)
        dp = c.down(c.depth(cv2.max(s.S, s.F), 14.0))
        near = np.exp(-dp / 4.2)
        n2 = round(c.w / 2.3)
        hf = 0.5 + 0.5 * np.cos(TAU * (X + 0.5 * Y * 2) * n2 / c.w)
        tone = (
            noise(c.W, c.H, max(4, c.w / 26), seed + 5) * 0.5
            + noise(c.W, c.H, max(6, c.w / 9), seed + 6) * 0.5
        )
        bare = np.clip(1 - S - F - O - C, 0, 1)
        ins = 1.0 if inside is None else c.down(inside) / 255
        R = (
            bare * ins * ground
            + O * window
            + S
            * (
                solid
                - sheer * (1 - near)
                - 0.16 * (1 - wv) * (1 - 0.6 * near)
                + 0.07 * fuzz
            )
            + F * (light + 0.22 * (hf - 0.5) + 0.05 * fuzz)
        )
        R = np.maximum(R, V * 0.97 * (S + F > 0.3))
        R = np.maximum(R, C)
        up = c.round(s.C, s.cord * 0.55)
        pd = np.minimum(dp / 5.0, 1)
        G = np.maximum.reduce(
            [
                0.12 * bare * ins * ground,
                0.12 * O * window,
                S * (0.34 + 0.24 * pd + 0.07 * wv + 0.10 * near),
                F * (0.24 + 0.16 * pd),
                V * 0.62 * (S + F > 0.3),
                c.down(up) * 0.92 + 0.08 * C,
            ]
        )
        A = 0.62 + 0.16 * tone + 0.30 * S * (near - 0.45) - 0.13 * F - 0.08 * O
        return pack(R, G, C, A)


def floral_lace(kind="garden"):
    """Corded floral lace on six-sided net, all-over. 'garden' has open vines and leaves, 'scroll' broad scalloped bands and net windows."""
    w = h = 300
    c = Cloth(w, h, 1024, 1024)
    rng = np.random.default_rng(7 if kind == "garden" else 9)
    if kind == "garden":
        L = Lace(c, 2.3)
        st = lambda P, k=1.15: L.line(smooth(P), k)
        st(
            [
                (75, 78),
                (112, 120),
                (150, 152),
                (176, 196),
                (226, 230),
                (266, 262),
                (300, 318),
                (375, 378),
            ]
        )
        st([(75, 78), (128, 52), (196, 62), (246, 96), (300, 78), (375, 78)])
        st([(226, 230), (170, 262), (98, 246), (62, 212), (4, 226), (-74, 230)])
        st([(196, 62), (212, 18), (192, -30), (226, -70)], 1.0)
        st([(62, 212), (36, 170), (48, 130), (75, 78)], 1.0)
        for P in (
            [
                (196, 62),
                (224, 86),
                (228, 122),
                (204, 146),
                (176, 138),
                (172, 116),
                (188, 106),
                (198, 116),
            ],
            [(292, 160), (268, 190), (238, 186), (230, 160), (246, 146), (258, 158)],
            [(292, 160), (316, 186), (344, 182), (352, 158), (338, 146), (326, 156)],
            [
                (150, 152),
                (118, 150),
                (92, 168),
                (94, 196),
                (116, 206),
                (130, 192),
                (120, 180),
            ],
            [(62, 212), (86, 262), (130, 286), (160, 276), (162, 256), (146, 254)],
            [(226, 230), (262, 220), (292, 232), (296, 256), (278, 264), (268, 252)],
            [(246, 96), (262, 58), (252, 24), (228, 14), (218, 30), (230, 40)],
            [(75, 78), (48, 28), (16, 10), (-10, 22), (-8, 42), (8, 44)],
        ):
            Q = smooth(P)
            st(P, 1.15)
            d = np.arctan2(Q[-1, 0] - Q[-9, 0], -(Q[-1, 1] - Q[-9, 1]))
            L.leaf(*Q[-4], d, 15, 9, 0.14, "S", False, cord=0.85)
        for x, y, a, l, b in (
            (130, 130, 2.2, 62, 0.16),
            (160, 168, -1.0, 52, -0.14),
            (246, 96, 2.7, 62, 0.14),
            (150, 54, 3.3, 54, -0.15),
            (36, 168, -1.15, 54, 0.14),
            (44, 146, 1.35, 46, -0.12),
            (176, 258, 0.25, 60, 0.14),
            (120, 252, 2.75, 50, -0.14),
            (268, 264, 1.05, 50, 0.12),
            (284, 296, -1.45, 52, -0.12),
            (206, 30, 1.35, 50, 0.12),
            (200, -6, -1.35, 54, -0.12),
            (12, 224, 0.35, 50, 0.12),
            (292, 160, 0.15, 46, 0.12),
            (110, 24, 0.9, 46, 0.12),
        ):
            L.leaf(x, y, a, l, l * 0.42, b, "O", cord=1.25)
        for x, y, a in (
            (118, 96, 1.75),
            (268, 92, 0.55),
            (92, 244, -2.9),
            (30, 222, 2.5),
            (182, 208, 1.9),
            (232, 282, 2.6),
            (228, 122, 1.9),
            (94, 186, -1.6),
            (130, 286, 2.9),
            (292, 240, 1.5),
            (256, 34, 1.2),
        ):
            L.leaf(x, y, a, 24, 11, 0.1, "S", False, cord=0.8)
            L.leaf(x, y, a + 0.75, 18, 9, -0.1, "S", False, cord=0.8)
        L.bloom(75, 78, 52, rng, 5, 0.25, ruffle=6)
        L.bloom(226, 230, 47, rng, 5, -0.35, ruffle=6)
        L.bloom(196, 62, 25, rng, 6, 0.1, "F", 1, "diamond", 3)
        L.bloom(62, 212, 26, rng, 6, 0.4, "F", 1, "diamond", 3)
        L.bloom(150, 152, 20, rng, 5, 0.2, "F", 1, "diamond", 3)
        L.bloom(292, 160, 19, rng, 5, 0.7, "F", 1, "diamond", 3)
        return L.finish(net(c, 3.1, 0.62), net(c, 3.1, 0.52) * 0.85, 1), (w, h)
    L = Lace(c, 2.7)
    st = lambda P, k=1.0: L.line(smooth(P), k)

    def ribbon(P, wd, teeth):
        """A broad dark band that swells and tapers, one edge scalloped, with a row of eyelets."""
        M = smooth(P, 16)
        t = np.linspace(0, 1, len(M))
        d = np.gradient(M, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        n = np.stack([-d[:, 1], d[:, 0]], 1)
        b = wd * np.sin(np.pi * np.clip(t * 0.94 + 0.03, 0, 1)) ** 0.6
        L.shape(
            np.concatenate(
                [
                    M
                    + n
                    * (b * (0.42 + 0.17 * np.abs(np.sin(np.pi * teeth * t))))[:, None],
                    (M - n * (b * 0.40)[:, None])[::-1],
                ]
            ),
            "S",
            1.0,
        )
        for a, z in (
            (0.13, 0.36),
            (0.41, 0.62),
            (0.67, 0.88),
        ):  # long windows of open net, waved along one side
            i = np.arange(int(a * len(M)), int(z * len(M)))
            v = (i - i[0]) / (len(i) - 1)
            e = (np.sin(np.pi * v) ** 0.5 * b[i])[:, None]
            L.shape(
                np.concatenate(
                    [
                        M[i]
                        + n[i]
                        * e
                        * (0.20 + 0.10 * np.abs(np.sin(np.pi * 3 * v)))[:, None],
                        (M[i] - n[i] * e * 0.17)[::-1],
                    ]
                ),
                "O",
                0.62,
            )

    for P in (
        [(262, 120), (284, 142), (290, 170), (270, 184), (254, 172), (262, 160)],
        [(262, 120), (236, 96), (232, 66), (252, 52), (268, 64), (260, 76)],
        [(112, 272), (134, 294), (138, 322), (120, 336), (104, 326)],
        [(112, 272), (84, 250), (78, 222), (96, 206), (112, 218), (104, 230)],
    ):
        Q = smooth(P)
        st(P, 0.95)
        d = np.arctan2(Q[-1, 0] - Q[-9, 0], -(Q[-1, 1] - Q[-9, 1]))
        L.leaf(*Q[-4], d, 13, 9, 0.14, "S", False, cord=0.7)
    ribbon([(66, 84), (120, 58), (176, 72), (206, 116), (190, 158), (150, 168)], 36, 9)
    ribbon(
        [(222, 226), (276, 206), (330, 226), (352, 270), (332, 306), (296, 312)], 36, 8
    )
    ribbon([(66, 84), (40, 136), (58, 186), (108, 206), (148, 192)], 33, 8)
    ribbon([(222, 226), (196, 272), (214, 326), (262, 344), (300, 330)], 33, 8)
    for x, y, a, l, b in (
        (150, 168, -1.9, 50, 0.16),
        (296, 312, -1.8, 48, 0.15),
        (148, 192, 0.95, 44, -0.14),
        (0, 330, 0.9, 44, -0.14),
        (206, 112, 1.1, 60, 0.14),
        (28, 250, 2.7, 54, 0.14),
        (182, 74, 0.35, 52, -0.14),
        (56, 180, -2.1, 50, 0.14),
        (210, 322, -1.7, 50, -0.14),
        (110, 206, 2.7, 50, 0.14),
    ):
        L.leaf(x, y, a, l, l * 0.48, b, "S", True, 4)
    L.bloom(66, 84, 58, rng, 5, 0.1, "O", 2, "eyes", 6, 0.42, 0.76)
    L.bloom(222, 226, 54, rng, 5, -0.4, "O", 2, "eyes", 6, 0.42, 0.76)
    L.bloom(152, 180, 22, rng, 6, 0.2, None, 1, "diamond", 3)
    L.bloom(300, 320, 21, rng, 6, 0.5, None, 1, "diamond", 3)
    L.bloom(262, 120, 20, rng, 5, 0.0, None, 1, "diamond", 3)
    L.bloom(112, 272, 20, rng, 5, 0.6, None, 1, "diamond", 3)
    for x, y, a in ((290, 164, 1.6), (233, 72, -1.7), (138, 316, 1.6), (79, 228, -1.7)):
        L.leaf(x, y, a, 26, 13, 0.1, "S", True, 3, cord=0.8)
    L.bloom(262, 120, 21, rng, 5, 0.0, "F", 1, "diamond", 3)
    L.bloom(112, 272, 21, rng, 5, 0.6, "F", 1, "diamond", 3)
    return L.finish(
        net(c, 2.7, 0.66), net(c, 4.3, 0.72), 2, solid=0.96, light=0.66, sheer=0.20
    ), (w, h)


def lace_edging(kind="flower"):
    """Scalloped lace edging, a trim. v=0 is the straight sewn edge; past the scallops R is exactly 0.
    'flower' has six scallops to the repeat, 'garland' five broader ones, 'eyelet' ten small ones cut in plain cotton.
    """
    w, h = 240, 45
    c = Cloth(w, h, 1024, 192, wrap="x")
    rng = np.random.default_rng(3)
    n, top, deep = {
        "flower": (6, 27.5, 40.6),
        "garland": (5, 25.5, 40.6),
        "eyelet": (10, 33.0, 40.8),
    }[kind]
    L = Lace(c, {"flower": 1.5, "garland": 1.9, "eyelet": 1.35}[kind])
    p = w / n
    u = np.linspace(-p, w + p, (n + 2) * 48 + 1)
    f = (u / p) % 1
    edge = top + (deep - top) * np.sin(np.pi * f) ** 0.62
    ins = c.layer()
    c.fill(ins, np.concatenate([np.c_[u, edge], [(w + p, -5), (-p, -5)]]))
    P = []  # little loops along the edge
    for k in range(-1, n + 1):
        t = np.linspace(
            0.09, 0.91, 7 if kind == "flower" else (8 if kind == "garland" else 4)
        )
        P += [
            (k * p + q * p, top + (deep - top) * np.sin(np.pi * q) ** 0.62 + 0.9)
            for q in t
        ]
    c.dots(L.C, P, {"flower": 1.75, "garland": 1.9, "eyelet": 1.55}[kind])
    if kind == "eyelet":  # cotton broderie: solid cloth with eyelets
        c.fill(L.S, np.concatenate([np.c_[u, edge], [(w + p, -5), (-p, -5)]]))
        for k in range(-1, n + 1):
            x = (k + 0.5) * p
            [
                L.eye((x + a, b), r, 0.8)
                for a, b, r in (
                    (0, 30.6, 2.7),
                    (-5.8, 24.6, 1.75),
                    (5.8, 24.6, 1.75),
                    (0, 21.6, 1.9),
                )
            ]
            [L.eye((k * p + q * p, 8.5), 1.5, 0.7) for q in (0.25, 0.75)]
            L.vein(
                smooth(
                    [
                        (k * p, 28),
                        (k * p + 1.5, 19),
                        (x, 14.6),
                        (k * p + p - 1.5, 19),
                        (k * p + p, 28),
                    ]
                ),
                1.1,
            )
            L.leaf(k * p, 25.5, 0, 9.5, 4.4, 0, "O", False, cord=0.6)
    else:
        for k in range(-1, n + 1):
            x = (k + 0.5) * p
            o = k * p
            r = 9.6 if kind == "flower" else 11.0
            y = 25.2 if kind == "flower" else 24.6
            for s in (-1, 1):
                L.line(
                    smooth(
                        [
                            (x, y),
                            (x + s * p * 0.26, y - 10.5),
                            (x + s * p * 0.5, y - 13),
                        ]
                    ),
                    0.8,
                )
                L.leaf(
                    x + s * p * 0.14,
                    y + 1.0,
                    s * 1.9,
                    p * 0.30,
                    p * 0.13,
                    0.10 * s,
                    "O" if kind == "flower" else "S",
                    kind != "flower",
                    cord=0.75,
                )
                L.leaf(
                    x + s * p * 0.24,
                    y - 9.6,
                    s * 2.55,
                    p * 0.24,
                    p * 0.12,
                    -0.1 * s,
                    "S",
                    False,
                    cord=0.7,
                )
            L.bloom(
                x,
                y,
                r,
                rng,
                5 if kind == "flower" else 6,
                0,
                "F" if kind == "flower" else None,
                1,
                "diamond",
                3,
            )
            L.bloom(o, 12.4, 4.6, rng, 5, 0, None, 1, "diamond", 2)
            L.eye((x, 11.2), 1.7, 0.7)
        off = 2.9
        c.stroke(L.V, np.c_[u, edge - off], 0.0 + 0.8)
    c.stroke(L.C, np.c_[u, edge], L.cord * 1.15)
    head = 5.2 if kind != "eyelet" else 4.4
    c.fill(L.S, [(-9, -5), (w + 9, -5), (w + 9, head), (-9, head)])
    for y in (head,):
        c.stroke(L.C, [(-9, y), (w + 9, y)], L.cord * 0.8)
    m = round(w / 6.0)
    [
        L.eye(((i + 0.5) * w / m, 2.5), 1.05, 0.35) for i in range(m)
    ] if kind != "eyelet" else None
    a = L.finish(
        {
            "flower": net(c, 3.0, 0.62),
            "garland": net(c, 2.7, 0.66),
            "eyelet": 0 * net(c, 3.0, 0.6),
        }[kind],
        {
            "flower": net(c, 3.0, 0.5) * 0.9,
            "garland": net(c, 3.6, 0.7),
            "eyelet": 0 * net(c, 3.0, 0.6),
        }[kind],
        4,
        ins,
        solid=0.96,
        sheer=0.22 if kind != "eyelet" else 0.05,
        sway=0.28,
    )
    past = c.down(L.C) * (c.grid()[1] > top) + c.down(ins) < 2
    a[past, :3] = 0
    return a, (w, h)


def patterned_sheer(kind="stripe"):
    """Patterned sheer knit, all-over. 'stripe' has two lengthwise lace bands to the repeat, 'diamond' a lattice of two cells each way with a flower at each crossing."""
    w = h = 165
    c = Cloth(w, h, 1024, 1024)
    rng = np.random.default_rng(5)
    X, Y = c.grid()
    tone = noise(1024, 1024, 8, 3)
    if kind == "stripe":
        rib = 0.5 + 0.5 * np.cos(TAU * X * 110 / w)
        sheer = 0.27 + 0.10 * rib + 0.04 * np.cos(TAU * Y * 110 / h)
        L = Lace(c, 0.92)
        y = np.linspace(-12, h + 12, 500)
        for k in range(
            2
        ):  # each band: two crossing zigzags, a sprig in every cell, and fine lines beside it
            x = 41.25 + 82.5 * k
            b = 9.2
            e = 1.1 * np.abs(np.sin(np.pi * y / 7.5))
            c.fill(
                L.O, np.concatenate([np.c_[x - b - e, y], np.c_[x + b + e, y][::-1]])
            )

            def zz(y, f, center=x, phase=k * 0.5):
                return center + f * 5.9 * (
                    2 * np.abs(2 * ((y / 33 + phase) % 1) - 1) - 1
                )

            for q in (-1, 1):
                L.line(np.c_[x + q * (b + e), y], 0.95)
                [
                    c.stroke(L.F, np.c_[x + q * o + 0 * y, y], 0.8)
                    for o in (b + 4.2, b + 6.4, b + 15.0)
                ]
            for q in (-1, 1):
                Y2 = np.arange(-16.5, h + 17, 8.25)
                L.line(smooth(np.c_[zz(Y2, q), Y2], 8), 0.95)
            for n in range(-1, 12):  # the zigzags cross every 16.5
                y0 = n * 16.5 + 8.25
                y1 = n * 16.5
                for q in range(4):
                    L.leaf(
                        x,
                        y1,
                        q * TAU / 4,
                        4.6 if q % 2 == 0 else 4.0,
                        3.3,
                        0,
                        "S",
                        False,
                        cord=0.55,
                    )
                for q in (-1, 1):
                    L.leaf(
                        x + q * 2.6,
                        y0 + 3.6,
                        q * 0.95,
                        5.6,
                        2.7,
                        0.12 * q,
                        "S",
                        False,
                        cord=0.5,
                    )
                    L.leaf(
                        x + q * 2.6,
                        y0 - 3.6,
                        q * 2.19,
                        5.6,
                        2.7,
                        -0.12 * q,
                        "S",
                        False,
                        cord=0.5,
                    )
        a = L.finish(
            sheer, net(c, 2.2, 0.42) * 0.9, 5, solid=0.92, sheer=0.12, sway=0.22
        )
        return a, (w, h)
    L = Lace(c, 0.95)
    p = w / 2
    for i in range(-1, 3):
        for j in range(-1, 3):
            for s in (
                -1,
                1,
            ):  # each side of a diamond is a run of little stitches between two flowers
                A, B = (
                    np.array([i * p, j * p]),
                    np.array([(i + s * 0.5) * p, (j + 0.5) * p]),
                )
                A2, B2 = B, np.array([i * p, (j + 1) * p])
                for a, b in ((A, B), (A2, B2)):
                    d = b - a
                    t = np.linspace(0.09, 0.91, 17)
                    c.stroke(L.C, [a + d * 0.08, a + d * 0.92], 0.45)
                    c.dots(L.C, [a + d * q for q in t], 0.62)
    for i in range(2):
        for j in range(2):
            for o in (
                0,
                0.5,
            ):  # a small spray: four or five dabs of solid stitching round a gap
                x, y = (i + o) * p, (j + o) * p
                a0 = rng.uniform(-0.3, 0.3)
                for q, (l, b) in zip(
                    (-1.95, 1.95, -1.2, 1.2),
                    ((8.6, 3.6), (8.6, 3.6), (7.4, 3.2), (7.4, 3.2)),
                ):
                    L.leaf(
                        x + np.sign(q) * 2.6,
                        y + 0.5,
                        q + a0 * 0.4,
                        l * rng.uniform(0.9, 1.1),
                        b,
                        0.12 * np.sign(q),
                        "S",
                        False,
                        cord=0.5,
                    )
                for q in range(5):
                    a = a0 + q * TAU / 5
                    t = np.linspace(0, TAU, 17)[:-1]
                    m = np.array([x + np.sin(a) * 3.5, y - np.cos(a) * 3.5])
                    L.shape(
                        rot(np.c_[2.15 * np.cos(t), 2.75 * np.sin(t)], a, m), "S", 0.5
                    )
                L.eye((x, y), 1.0, 0.6)
    return L.finish(
        0.34 * (1 + 0.05 * tone) + 0.34 * net(c, 1.5, 0.36),
        0 * tone,
        6,
        solid=0.96,
        sheer=0.06,
        sway=0.25,
    ), (w, h)


def herringbone_tweed():
    """Herringbone wool, all-over, wales along v. R light yarn over dark, G height, B scattered flecks, A tone."""
    w = h = 96
    W = 512
    c = Cloth(w, h, W, W, ss=1)
    rng = np.random.default_rng(6)
    q = 2
    N = W * q
    X, Y = np.meshgrid((np.arange(N) + 0.5) * w / N, (np.arange(N) + 0.5) * h / N)
    col = 8.0
    k = np.floor(X / col).astype(int)
    u = X - k * col
    s = np.where(k % 2 == 0, 1.0, -1.0)
    wob = noise(N, N, 22, 1) * 0.24
    m = 24
    pit = h / m
    f = (Y + s * (u - col / 2) * 1.02 + wob + np.where(k % 2 == 0, 0, pit * 0.5)) / pit
    row = np.floor(f).astype(int) % m
    t = f - np.floor(f) - 0.5
    r = np.random.default_rng(2).normal(size=(m, 12))
    yarn = r[row, k % 12]
    half = 0.35 * (1 + 0.10 * yarn)
    e = np.clip(1 - (t / half) ** 2, 0, None)
    edge = np.minimum(u, col - u)
    taper = np.clip(edge / 0.8, 0, 1) ** 0.6
    lift = np.sqrt(e) * taper
    ply = np.cos(
        TAU * ((X * s * 0.55 - Y * 0.9) / 1.2) + yarn * 2 + noise(N, N, 30, 4) * 1.6
    )
    hair = noise(N, N, 170, 5)
    light = np.clip((lift - 0.28) / 0.34, 0, 1) * (
        0.80 + 0.09 * ply + 0.08 * yarn + 0.10 * hair
    )
    under = 0.10 + 0.07 * np.cos(TAU * (X * s + Y) / 2.4) + 0.05 * hair
    R = np.maximum(light, under * (1 - light))
    G = 0.18 + 0.66 * lift + 0.09 * ply * lift + 0.05 * hair
    A = 0.5 + 0.22 * noise(N, N, 5, 7) + 0.15 * yarn + 0.10 * noise(N, N, 14, 8)
    down = lambda a: cv2.resize(
        np.clip(a, 0, 1).astype(np.float32), (W, W), interpolation=cv2.INTER_AREA
    )
    F = c.layer()
    for _ in range(85):
        p = rng.random(2) * [w, h]
        a = rng.choice([-1, 1]) * (np.pi / 4) + rng.normal(0, 0.35)
        l = rng.uniform(0.4, 1.5)
        d = np.array([np.cos(a), np.sin(a)]) * l
        c.stroke(
            F,
            [p - d, p + d * 0.3 + rng.normal(0, 0.25, 2), p + d],
            rng.uniform(0.35, 0.7),
            c=int(rng.uniform(120, 255)),
        )
    return pack(
        down(R),
        down(G),
        cv2.GaussianBlur(F, (0, 0), 0.6).astype(np.float32) / 255,
        down(A),
    ), (w, h)


BLOSSOM_ROSE = {
    "ground": ("#f2c9c4", "#d99796"),
    "tide": "#d48e90",
    "petals": ("#fffaf6", "#fdeae5", "#f6cfcb"),
    "shade": "#d98f92",
    "deep": "#b9666f",
    "pollen": "#c98a4e",
}


def cherry_blossom(palette=BLOSSOM_ROSE, seed=12):
    """Watercolour cherry blossom print, all-over. Unlike the others this is sRGB colour with its ground painted in; A is 255 throughout."""
    S, W = 420, 2048
    k = W / S
    rng = np.random.default_rng(seed)
    col = lambda h: (
        np.array([int(h[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    )
    n1, n2 = noise(W, W, 5, 1).astype(np.float32), noise(W, W, 14, 2).astype(np.float32)
    grain = noise(W, W, 420, 3).astype(np.float32)
    t = np.clip(0.5 + 0.42 * n1 + 0.26 * n2, 0, 1)[..., None]
    I = col(palette["ground"][0]) * (1 - t) + col(palette["ground"][1]) * t
    q = n2 + 0.4 * n1 - 0.1
    edge = (np.exp(-np.maximum(q, 0) / 0.10) * (q > 0)).astype(np.float32)[..., None]
    I = (
        I * (1 - 0.16 * edge) + col(palette["tide"]) * 0.16 * edge
    )  # washes, with a tide line where one dried
    grow = noise(512, 512, 40, 4).astype(np.float32)

    def patch(x, y, r, f):
        R = int(r * k) + 3
        cx, cy = x * k, y * k
        ix, iy = int(cx), int(cy)
        g = np.arange(-R, R + 1)
        X, Y = np.meshgrid((g + ix - cx) / k, (g + iy - cy) / k)
        xi, yi = (g + ix) % W, (g + iy) % W
        ii = np.ix_(yi, xi)
        I[ii] = f(
            X.astype(np.float32),
            Y.astype(np.float32),
            I[ii],
            grow[np.ix_(yi // 4, xi // 4)],
        )

    def sm(a, b, x):
        q = np.clip((x - a) / (b - a), 0, 1)
        return q * q * (3 - 2 * q)

    stamens = []
    tor = lambda a, b: np.hypot(*((a - b + S / 2) % S - S / 2))

    def flower(x, y, r, a, sq, tl, pale, rose, al, detail=True):
        """Five notched petals; sq and tl turn it away from us; colour gathers at the heart and along the edges."""
        jit = rng.normal(0, 0.055, 5)
        ln = rng.uniform(0.92, 1.06, 5)
        hue = rng.uniform(-0.10, 0.12, 5)

        def f(X, Y, B, gn):
            c, s = np.cos(tl), np.sin(tl)
            U = X * c + Y * s
            V = (-X * s + Y * c) / sq
            d = np.hypot(U, V) / r + 1e-4
            th = (np.arctan2(U, -V) - a) / (TAU / 5)
            i = np.round(th)
            q = th - i
            j = i.astype(int) % 5
            q = q + jit[j] * 0.6
            m = np.abs(q) * 2
            R = (
                ln[j]
                * (1 - 0.055 * np.exp(-((q / 0.055) ** 2)) * 1.9)
                * np.clip(1 - np.maximum(m, 0) ** 3.4, 0, 1) ** 0.40
                * (1 + 0.035 * gn)
            )
            px = 1.1 / (k * r)
            in_ = sm(-px, px, R - d)
            e = R - d
            rim = np.exp(-np.maximum(e, 0) / 0.045) * in_
            heart = np.exp(-((d / 0.36) ** 2))
            vein = (
                (0.5 + 0.5 * np.cos(q * TAU * 4.5))
                * sm(0.18, 0.5, d)
                * sm(0.02, 0.3, e)
            )
            side = sm(0.72, 1.0, m) * sm(0.12, 0.4, d)
            mix_ = np.clip(
                0.04
                + 0.7 * hue[j]
                + 0.66 * heart
                + 0.30 * rim
                + 0.10 * vein
                + 0.30 * side
                + 0.22 * gn
                + 0.16 * sm(0.3, 1.0, d) * (V > 0),
                0,
                1,
            )[..., None]
            C = pale * (1 - mix_) + rose * mix_
            aa = (in_ * al * (0.93 + 0.07 * gn))[..., None]
            return B * (1 - aa) + C * aa

        patch(x, y, r * 1.12, f)
        for o in stamens:
            o[3] = (
                []
                if tor(np.array(o[:2]), np.array([x, y])) < r * 0.80
                else [
                    t
                    for t in o[3]
                    if tor(np.array(o[:2]) + t, np.array([x, y])) > r * 0.88
                ]
            )  # what this flower covers
        if detail:
            c, s = np.cos(tl), np.sin(tl)
            m = int(rng.integers(7, 11))
            T = []
            for q in range(m):
                b = q * TAU / m + rng.normal(0, 0.16)
                l = r * rng.uniform(0.22, 0.40)
                U, V = np.sin(b) * l, -np.cos(b) * l * sq
                T.append((U * c - V * s, U * s + V * c))
            stamens.append([x, y, r, T])

    def places(n, gap, tries=6000, avoid=()):
        P = []
        for _ in range(tries):
            q = rng.random(2) * S
            if all(tor(q, p) > gap for p in P) and all(tor(q, p) > g for p, g in avoid):
                P.append(q)
            if len(P) == n:
                break
        return P

    white, shell, pink, rose, deep = map(
        col, (*palette["petals"], palette["shade"], palette["deep"])
    )
    for p in places(46, 46):
        flower(
            *p,
            rng.uniform(19, 29),
            rng.uniform(0, TAU),
            rng.uniform(0.75, 1.0),
            rng.uniform(0, TAU),
            rose * 0.35 + pink * 0.65,
            rose * 0.8 + deep * 0.2,
            rng.uniform(0.30, 0.55),
            False,
        )  # far flowers, loose shapes
    for p in places(80, 36):
        flower(
            *p,
            rng.uniform(13, 20),
            rng.uniform(0, TAU),
            rng.uniform(0.65, 1.0),
            rng.uniform(0, TAU),
            shell * 0.75 + pink * 0.25,
            rose * 0.6 + pink * 0.4,
            rng.uniform(0.70, 0.90),
            True,
        )
    big = places(30, 56)
    for p in big:
        for _ in range(int(rng.integers(3, 5))):
            a = rng.uniform(0, TAU)
            d = rng.uniform(17, 29)
            flower(
                p[0] + np.cos(a) * d,
                p[1] + np.sin(a) * d,
                rng.uniform(12, 17),
                rng.uniform(0, TAU),
                rng.uniform(0.6, 0.95),
                rng.uniform(0, TAU),
                white * 0.5 + shell * 0.5,
                rose * 0.7 + pink * 0.3,
                0.94,
            )
        flower(
            *p,
            rng.uniform(18, 24),
            rng.uniform(0, TAU),
            rng.uniform(0.84, 1.0),
            rng.uniform(0, TAU),
            white,
            rose * 0.6 + pink * 0.4,
            0.97,
        )

    def petal(x, y, r, a, pale, rs, al):
        def f(X, Y, B, gn):
            U, V = X * np.cos(a) + Y * np.sin(a), (-X * np.sin(a) + Y * np.cos(a))
            v = V / r
            b = 0.52 * np.sqrt(np.clip(1 - v * v, 0, 1)) * (
                1 - 0.35 * v
            ) - 0.16 * np.exp(-((U / r / 0.13) ** 2)) * (v < -0.5)
            e = b - np.abs(U) / r
            i = sm(-0.05, 0.05, e)
            m = np.clip(
                0.12
                + 0.45 * np.exp(-np.maximum(e, 0) / 0.07)
                + 0.35 * sm(0, 1, v)
                + 0.2 * gn,
                0,
                1,
            )[..., None]
            q = (i * al)[..., None]
            return B * (1 - q) + (pale * (1 - m) + rs * m) * q

        patch(x, y, r * 1.1, f)

    for p in rng.random((130, 2)) * S:
        petal(
            *p,
            rng.uniform(3.6, 7.2),
            rng.uniform(0, TAU),
            *[
                (white, rose, 0.92),
                (shell, rose, 0.85),
                (pink, deep * 0.5 + rose * 0.5, 0.7),
            ][int(rng.integers(3))],
        )
    c = Cloth(S, S, W, W, ss=1)
    L, D = c.layer(), c.layer()
    for x, y, r, T in stamens:
        o = np.array([x, y])
        [c.stroke(L, [o, o + np.array(t) * [1, 1]], 0.32) for t in T]
        c.dots(D, [o + t for t in T], r * 0.022 + 0.16)
        c.dots(D, [o], r * 0.04) if T else None
    a = (L.astype(np.float32) / 255 * 0.40)[..., None]
    I = I * (1 - a) + (rose * 0.6 + deep * 0.4) * a
    a = (D.astype(np.float32) / 255 * 0.68)[..., None]
    I = I * (1 - a) + (deep * 0.75 + col(palette["pollen"]) * 0.25) * a
    I *= (1 + 0.022 * grain + 0.018 * n2)[..., None]
    return pack(I[..., 0], I[..., 1], I[..., 2], np.ones((W, W), np.float32)), (S, S)


def outline(coverage):
    """Outer silhouette of an edging: solid from the sewn edge down to the last thread, with the net and eyelets filled."""
    return np.maximum.accumulate(coverage[::-1])[::-1]

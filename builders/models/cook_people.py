"""Chefs, waiters and guests for the cooking game set.

They stand about 1.6 m tall, plus the hat, and face +Z. Hands and feet float
free of the body, so every pose is plain node motion with no skeleton. Hat,
eyes and tail are separate nodes. `hands` marks where a carried plate goes,
`tool` is in the right hand and `bubble` floats above the head.

Everything below is drawn at 1/SIZE scale. Hands reach a 0.9 m worktop from
0.8 m away, and the seated poses fit a 0.45 m chair at a 0.75 m table.
"""

from cook import entry
from cook_paint import BRASS, CHERRY, CREAM, INK, NAVY, TEAL, tint
from cook_shapes import (
    Random,
    V,
    X,
    Y,
    cos,
    curve,
    ease,
    lay,
    leaf,
    noise,
    np,
    pi,
    ramp,
    rgb,
    shade,
    sin,
    spin,
    tau,
)
from handpaint import Art, Piece
from scipy.spatial.transform import Rotation

SIZE, PAW = 1.3, 0.082
HEAD = (0.55, 0.47, 0.49)  # width, height, depth
HEAD_Y, SQUARE, PUFF = 0.70, 0.86, 0.84
MID = HEAD_Y + HEAD[1] / 2

SPECIES = {
    "cat": dict(name="Ginger cat", fur="e8923c", lit="f8b868", dark="b9601f", pale="fdf0dc", nose="d9707a", inner="f3b4a4", paw="fdf0dc"),
    "bear": dict(name="Brown bear", fur="8a5a38", lit="ad7a4e", dark="5f3a24", pale="e0b98a", nose="2f2430", inner="c99468", paw="8a5a38"),
    "rabbit": dict(name="Grey rabbit", fur="b9b0ac", lit="dbd4cf", dark="8d837f", pale="fbf5ee", nose="e39aa0", inner="f1bdb8", paw="fbf5ee"),
    "frog": dict(name="Green frog", fur="6ea63c", lit="99cb5c", dark="467426", pale="eaeab2", nose="467426", inner="eaeab2", paw="7fb648"),
    "pig": dict(name="Pink pig", fur="efa3a0", lit="fbc8c0", dark="cc7478", pale="f7bcb4", nose="d97f84", inner="e58d8e", paw="efa3a0"),
    "fox": dict(name="Red fox", fur="cf5a26", lit="ee8444", dark="8f3514", pale="fdf3e2", nose="2f2430", inner="fbe0c4", paw="4a2c26"),
}


def front(x, v, size=HEAD, square=SQUARE, puff=PUFF):
    """How far forward the head's surface lies at x, v metres from its middle."""
    w, h, d = np.asarray(size) / 2
    up = min(abs(v) / h, 0.999) ** (1 / puff)
    r = (1 - up * up) ** (puff / 2)
    side = min(abs(x) / (r * w), 0.999) ** (1 / square)
    return r * d * (1 - side * side) ** (square / 2)


def spot(x, y, at, size, soft=0.25):
    """1 inside an ellipse, easing to 0 across its edge."""
    d = np.hypot((x - at[0]) / size[0], (y - at[1]) / size[1])
    return ease(1 + soft / 2, 1 - soft / 2, d)


def stroke(x, y, points, width):
    """1 on a painted line through the points."""
    best = np.full(len(x), 9.0)
    for a, b in zip(points, points[1:]):
        a, b = np.array(a), np.array(b)
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]))
    return ease(width, width * 0.55, best)


def fur_paint(k, kind):
    def paint(s):
        x, y, z = s.w[:, 0], s.w[:, 1] - MID, s.w[:, 2]
        c = ramp(s.n[:, 1], (-1, k["dark"]), (-0.25, k["fur"]), (0.55, k["fur"]), (1, k["lit"]))
        c = shade(c, 0.05 * noise(s.w, 9, 1) + 0.035 * noise(s.w, (60, 16, 60), 2))
        face = z > 0
        if kind == "cat":
            for a, b, w in (((0, 0.21), (0, 0.115), 0.021), ((0.075, 0.2), (0.06, 0.118), 0.017), ((-0.075, 0.2), (-0.06, 0.118), 0.017)):
                c = lay(c, k["dark"], 0.85 * stroke(x, y, (a, b), w) * (s.n[:, 1] > -0.4) * (z > -0.12))
            for _i, v in enumerate((0.02, -0.05)):
                c = lay(c, k["dark"], 0.85 * stroke(np.abs(x), y, ((0.30, v + 0.012), (0.215, v)), 0.017))
            c = lay(c, k["dark"], 0.7 * stroke(x, z, ((-0.2, -0.13), (0.2, -0.13)), 0.018) * (y > 0.0))
        if kind == "fox":
            # White cheeks sweep up beside the eyes.
            m = np.maximum(spot(np.abs(x), y, (0.16, -0.10), (0.135, 0.105)), spot(x, y, (0, -0.17), (0.18, 0.09)))
            c = lay(c, k["pale"], m * (z > -0.02))
        if kind in ("cat", "rabbit", "bear"):
            c = lay(c, k["pale"], 0.95 * spot(x, y, (0, -0.105), (0.115, 0.085)) * face)
        if kind == "rabbit":
            c = lay(c, k["pale"], 0.8 * spot(x, y, (0, 0.12), (0.035, 0.12), 0.5) * face)
        if kind == "frog":
            c = lay(c, k["pale"], ease(-0.075, -0.115, y + 0.018 * np.cos(x * 9)) * (s.n[:, 1] < 0.5))
            for a, b, r in ((0.19, 0.1, 0.022), (-0.21, 0.06, 0.018), (0.22, 0.03, 0.014), (-0.13, 0.17, 0.02)):
                c = lay(c, k["dark"], 0.6 * spot(x, y, (a, b), (r, r)))
            c = lay(c, k["dark"], 0.95 * stroke(np.abs(x), y, ((0, -0.092), (0.09, -0.086), (0.17, -0.062), (0.20, -0.045)), 0.0095) * face)
        # Warm cheeks for everyone.
        c = lay(c, "ee6f62", (0.45 if kind != "pig" else 0.6) * spot(np.abs(x), y, (0.172, -0.075), (0.045, 0.032), 1.1) * face)
        if kind != "frog":
            c = lay(c, k["dark"], 0.9 * stroke(np.abs(x), y, ((0, -0.128), (0.022, -0.146), (0.05, -0.138), (0.062, -0.124)), 0.0072) * face * (kind != "pig"))
        return c

    return paint


def plain(k, part="fur"):
    return lambda s: shade(ramp(s.n[:, 1], (-1, k["dark"]), (0, k[part]), (1, k["lit"] if part == "fur" else tint(k[part], 0.1))), 0.05 * noise(s.w, 14, 1))


def head(m, k, kind):
    m.pillow((0, HEAD_Y, 0), HEAD, fur_paint(k, kind), n=34, rows=15, square=SQUARE, puff=PUFF, mat="matt", density=1.35)
    fur = plain(k)
    if kind in ("cat", "fox"):
        for s in (-1, 1):

            def ear(q, s=s):
                c = fur(q)
                c = lay(c, k["inner"], spot(q.x, q.y, (0, 0.05), (0.034, 0.055)) * (q.m[:, 2] > 0.2))
                return lay(c, "3a2420" if kind == "fox" else k["dark"], (0.95 if kind == "fox" else 0.5) * ease(0.095, 0.125, q.y))

            tri = lambda a, r, y: (r * np.sin(a) * 1.0, y, r * np.cos(a) * 0.42 - 0.012 * np.clip(np.cos(a), 0, 1))  # noqa: E731
            m.lathe(curve([(0.082, -0.03), (0.074, 0.03), (0.05, 0.088), (0.02, 0.134), (0, 0.146)], 2), 16, ear, at=(s * 0.165, HEAD_Y + HEAD[1] - 0.075, -0.005), R=spin(s * 14, -6, -s * 20), shape=tri, crease=75)
    elif kind == "bear":
        for s in (-1, 1):
            m.lathe(curve([(0, -0.03), (0.06, -0.022), (0.078, 0.006), (0.062, 0.03), (0.04, 0.034), (0, 0.022)], 2), 18, lambda q: lay(fur(q), k["inner"], ease(0.052, 0.04, q.r) * (q.y > 0.01)), at=(s * 0.2, HEAD_Y + HEAD[1] - 0.045, 0.0), R=spin(s * 14, 78, 0))
    elif kind == "rabbit":
        for s in (-1, 1):

            def long(q):
                return lay(fur(q), k["inner"], spot(q.x, q.y, (0, 0.15), (0.03, 0.12)) * (q.m[:, 2] > 0.15))

            flop = s > 0

            def bend(a, r, y, flop=flop):
                z = r * np.cos(a) * 0.45
                if not flop:
                    return r * np.sin(a), y, z
                q = np.clip((y - 0.15) / 0.17, 0, 1)
                return r * np.sin(a), np.where(y > 0.15, 0.15 + 0.07 * np.sin(q * 2.2), y), z + np.where(y > 0.15, 0.10 * (1 - np.cos(q * 2.0)) + 0.02 * q, 0)

            m.lathe(curve([(0.044, -0.03), (0.052, 0.06), (0.062, 0.16), (0.052, 0.25), (0.024, 0.305), (0, 0.318)], 3), 16, long, at=(s * 0.095, HEAD_Y + HEAD[1] - 0.03, -0.03), R=spin(s * 8, -4, -s * 10), shape=bend, crease=80)
    elif kind == "pig":
        for s in (-1, 1):
            P = lambda a, r, y: (r * np.sin(a), y - 0.05 * (np.clip(y, 0, 1) / 0.12) ** 2, r * np.cos(a) * 0.35 + 0.075 * (np.clip(y, 0, 1) / 0.12) ** 2)  # noqa: E731
            m.lathe(curve([(0.062, -0.03), (0.07, 0.03), (0.052, 0.09), (0.02, 0.13), (0, 0.138)], 2), 14, lambda q: lay(fur(q), k["inner"], 0.8 * (q.m[:, 2] < -0.2)), at=(s * 0.17, HEAD_Y + HEAD[1] - 0.06, 0.0), R=spin(s * 24, 4, -s * 26), shape=P, crease=80)
    elif kind == "frog":
        for s in (-1, 1):
            m.lathe(curve([(0.092, -0.05), (0.095, 0.0), (0.078, 0.052), (0.04, 0.082), (0, 0.09)], 2), 18, fur, at=(s * 0.135, HEAD_Y + HEAD[1] - 0.05, 0.03))
    # Muzzles stand out from the face.
    if kind in ("cat", "bear", "rabbit", "fox"):
        w, h, d = dict(cat=(0.17, 0.085, 0.07), bear=(0.20, 0.125, 0.10), rabbit=(0.14, 0.08, 0.06), fox=(0.15, 0.10, 0.17))[kind]
        z = front(0, -0.10) - 0.02

        def snout(q):
            c = shade(ramp(q.n[:, 1], (-1, tint(k["pale"], -0.18)), (0.2, k["pale"]), (1, tint(k["pale"], 0.05))), 0.03 * noise(q.w, 20, 1))
            if kind == "fox":
                c = lay(c, k["fur"], ease(0.25, 0.75, q.n[:, 1]))
            x, y = q.w[:, 0], q.w[:, 1] - MID
            c = lay(c, k["dark"] if kind != "bear" else "5a3a28", 0.95 * np.maximum(stroke(np.abs(x), y, ((0, -0.112), (0.017, -0.129), (0.045, -0.121)), 0.0066), stroke(x, y, ((0, -0.088), (0, -0.112)), 0.006)) * (q.n[:, 2] > 0.1))
            return c

        m.pillow((0, MID - 0.105 - h / 2, z), (w, h, d), snout, n=18, rows=8, square=0.95, puff=0.9, mat="matt", density=1.6)
        nz = z + d / 2
        m.pillow((0, MID - 0.092 + (0.012 if kind == "bear" else 0.004), nz - 0.006), (0.055, 0.036, 0.034) if kind != "bear" else (0.075, 0.048, 0.04), lambda q: lay(q.fill(k["nose"]), "ffffff", 0.35 * ease(0.5, 0.95, q.n[:, 1])), n=12, rows=6, mat="gloss")
    if kind == "pig":

        def nose(q):
            c = shade(ramp(q.n[:, 1], (-1, k["dark"]), (0, k["nose"]), (1, k["pale"])), 0.04 * noise(q.w, 20, 1))
            return lay(c, "8f4a50", spot(np.abs(q.w[:, 0]), q.w[:, 1] - MID, (0.026, -0.075), (0.0125, 0.0195)) * (q.n[:, 2] > 0.6))

        z = front(0, -0.075)
        m.lathe([(0.072, -0.03), (0.07, 0.03), (0.06, 0.042), (0, 0.043)], 20, nose, at=(0, MID - 0.075, z), R=spin(pitch=90), shape=lambda a, r, y: (r * np.sin(a) * 1.12, y, r * np.cos(a) * 0.86), mat="satin")
        m.tube([(-0.05, MID - 0.148, front(0.05, -0.148) + 0.001), (0, MID - 0.162, front(0, -0.162) + 0.001), (0.05, MID - 0.148, front(0.05, -0.148) + 0.001)], 0.0055, k["dark"], 5, steps=4)
    if kind == "rabbit":
        m.box((0, MID - 0.163, front(0, -0.14) + 0.012), (0.036, 0.034, 0.012), "fffdf6", 0.004)
    if kind == "frog":
        for s in (-1, 1):
            m.lathe([(0.0048, 0), (0, 0.002)], 7, k["dark"], at=(s * 0.017, MID - 0.035, front(0.017, -0.035)), R=spin(pitch=90))
    if kind == "cat":
        for s in (-1, 1):
            for v, up in ((-0.092, 0.006), (-0.115, -0.014)):
                m.tube([(s * 0.10, MID + v, 0.222), (s * 0.19, MID + v + up * 0.4, 0.245), (s * 0.29, MID + v + up, 0.215)], [0.0032, 0.0028, 0.0014], "fffaf0", 4, steps=2)


def eyes(m, kind):
    """Two glossy eyes in one node, so a blink is a squash of its height."""
    y = {"frog": HEAD[1] / 2 + 0.018, "pig": 0.03}.get(kind, 0.012)
    x = {"frog": 0.135, "bear": 0.098}.get(kind, 0.108)
    size = (0.058, 0.078, 0.03) if kind != "frog" else (0.07, 0.08, 0.034)
    z = front(x, y) if kind != "frog" else 0.112
    with m.joint("Eyes", (0, MID + y, z)):
        for s in (-1, 1):
            if kind == "frog":
                m.pillow((s * x, MID + y - 0.052, z - 0.008), (0.115, 0.104, 0.05), "fbf7e4", n=16, rows=8, square=1, puff=1, mat="gloss")

            def iris(q, s=s):
                c = ramp(q.w[:, 1] - MID - y, (-0.04, "5a4038"), (0.0, "2a2028"), (0.04, "1f1a24"))
                c = lay(c, "ffffff", spot(q.w[:, 0] - s * x, q.w[:, 1] - MID - y, (-0.009, 0.016), (0.0105, 0.0125)))
                return lay(c, "ffffff", 0.7 * spot(q.w[:, 0] - s * x, q.w[:, 1] - MID - y, (0.011, -0.018), (0.0055, 0.006)))

            m.pillow((s * x, MID + y - size[1] / 2, z + (0.012 if kind == "frog" else 0.0)), size, iris, n=16, rows=8, square=1, puff=1, mat="gloss", density=2.2)


BODY = curve([(0, 0.135), (0.12, 0.135), (0.168, 0.155), (0.196, 0.235), (0.2, 0.34), (0.186, 0.46), (0.156, 0.57), (0.118, 0.65), (0.09, 0.70)], 2)
OUTFITS = {
    "cat": ("e0a42e", "f6e2b0", "stripes"),
    "bear": ("2f6f77", "f3e3c0", "bands"),
    "rabbit": ("b8566a", "f8e6da", "dots"),
    "frog": ("d9783a", "fbe7c0", "bands"),
    "pig": ("4f7fa5", "f6efdc", "stripes"),
    "fox": ("5f7a42", "f0e2b8", "knit"),
}


def girth(y):
    return np.interp(y, BODY[4:, 1], BODY[4:, 0])


def body(m, k, kind, role):
    wool, trim, pattern = OUTFITS[kind]

    def cloth(s):
        a, y = s.a, s.y
        if role == "chef":
            c = shade(s.fill("f8f2e6"), 0.03 * noise(s.w, 10, 1) + 0.03 * np.sin(a * 13 + 8 * y))
            # The flap of the jacket crosses to one side.
            c = lay(c, "cfc4b2", 0.8 * stroke(a, y * 4, ((0.42, 2.7), (0.55, 1.5)), 0.05) * (y > 0.36))
            c = lay(c, TEAL, (y < 0.425) * ease(1.44, 1.40, np.abs(a)))
            c = lay(c, "f3e3c0", ease(0.0075, 0.0045, np.abs(y - 0.41)) * (np.abs(a) < 1.40))
            c = lay(c, tint(TEAL, -0.25), ease(0.016, 0.008, np.abs(y - 0.436)))
            pocket = np.maximum(np.abs(a) / 0.42, np.abs(y - 0.29) / 0.055)
            c = lay(c, tint(TEAL, 0.25), 0.8 * ease(1.12, 1.03, pocket) * ease(0.9, 0.97, pocket))
            return shade(c, -0.12 * ease(0.2, 0.14, y))
        if role == "waiter":
            c = shade(s.fill("fbf6ea"), 0.03 * noise(s.w, 10, 1))
            vest = (np.abs(a) > 0.16 + 1.5 * np.clip(y - 0.38, 0, 1)) & (y > 0.24)
            c = np.where((vest | (y < 0.42))[:, None], shade(s.fill("33303c"), 0.06 * noise(s.w, 12, 2)), c)
            c = lay(c, "f7f1e2", 0.98 * (y < 0.30) * ease(1.5, 1.46, np.abs(a)))
            return lay(c, "cfc4b2", 0.6 * ease(0.006, 0.003, np.abs(y - 0.296)) * (np.abs(a) < 1.45))
        c = shade(s.fill(wool), 0.05 * noise(s.w, 9, 1) + 0.045 * np.sin(a * 60) * np.sin(y * 330))
        if pattern == "stripes":
            c = lay(c, trim, ease(0.56, 0.48, np.abs(((y - 0.2) / 0.085) % 1 - 0.5) * 2) * (y > 0.22))
        elif pattern == "bands":
            c = lay(c, trim, ease(0.024, 0.02, np.abs(y - 0.42)))
            zig = 0.42 + 0.0095 * np.sign(np.sin(a * 14)) * np.abs(np.sin(a * 14))
            c = lay(c, wool, ease(0.006, 0.0035, np.abs(y - zig)))
        elif pattern == "dots":
            u, v = a * 11 / tau, y / 0.075
            d = np.hypot((u + 0.5 * (np.round(v) % 2) - np.round(u + 0.5 * (np.round(v) % 2))) * 1.05, v - np.round(v))
            c = lay(c, trim, ease(0.24, 0.17, d))
        else:
            c = lay(c, trim, 0.75 * ease(0.8, 1, np.sin(a * 9)) * ease(-0.3, 0.4, np.sin(y * 120 + 3 * np.sin(a * 9))))
        hem = np.minimum(np.abs(y - 0.185), np.abs(y - 0.66))
        return lay(c, trim, 0.85 * ease(0.02, 0.016, hem))

    m.lathe(BODY, 32, cloth, mat="matt")
    r = lambda y: girth(y)  # noqa: E731
    if role == "chef":
        p = m.part()
        p.lathe([(0.0125, 0), (0.0115, 0.006), (0, 0.0085)], 9, "3a3640", R=spin(pitch=90), mat="gloss")
        for y in (0.49, 0.55, 0.61):
            for a in (0.18, 0.62):
                m.place(p, ((r(y) - 0.001) * sin(a), y, (r(y) - 0.001) * cos(a)), spin(np.degrees(a), -16))
        scarf(m, CHERRY)
        # Apron strings tied behind.
        for s in (-1, 1):
            leaf(m, 0.09, 0.05, tint(TEAL, 0.12), curl=0.2, cup=0.1, tip=1.0, rows=4, cols=2, at=(0, 0.432, -0.192), R=spin(180 + s * 72, -8, s * 40))
            leaf(m, 0.13, 0.026, tint(TEAL, 0.05), curl=0.1, cup=0, tip=0.5, rows=3, cols=2, at=(0, 0.43, -0.195), R=spin(180 + s * 14, 74))
    elif role == "waiter":
        for s in (-1, 1):
            m.lathe(curve([(0, 0), (0.02, 0.012), (0.03, 0.044), (0.022, 0.058), (0, 0.062)], 1), 10, lambda q: shade(q.fill(CHERRY), 0.12 * np.sin(q.a * 5)), at=(0, 0.655, 0.118), R=spin(roll=-90 * s) @ spin(0), shape=lambda a, q, y: (q * np.sin(a), y, q * np.cos(a) * 0.55), crease=80)
        m.pillow((0, 0.642, 0.122), (0.028, 0.03, 0.026), tint(CHERRY, -0.12), n=9, rows=5)
        for y in (0.45, 0.52):
            m.lathe([(0.0105, 0), (0.0095, 0.005), (0, 0.007)], 9, BRASS, at=(0.0, y, r(y) - 0.002), R=spin(pitch=78), mat="brass")
        # A folded cloth over one side.
        P = np.array([[(0.0 + u * 0.05 + 0.13, 0.415 - 0.17 * v, 0.155 + 0.012 * sin(u * 5) + 0.03 * v * (1 - v)) for u in np.linspace(-1, 1, 5)] for v in (1, 0.66, 0.33, 0)])
        m.sheet_of(P, lambda q: lay(q.fill("fdf8ec"), CHERRY, 0.8 * ease(0.012, 0.009, np.abs(q.w[:, 1] - 0.275))))
    elif kind in ("bear", "fox"):
        scarf(m, {"bear": "c8553a", "fox": "e0b04a"}[kind], long=True)
    elif kind in ("rabbit", "pig"):
        # A bow at the neck.
        c = {"rabbit": "f8e6da", "pig": "c8402f"}[kind]
        for s in (-1, 1):
            m.lathe(curve([(0, 0), (0.022, 0.012), (0.038, 0.05), (0.028, 0.07), (0, 0.074)], 1), 10, lambda q: shade(q.fill(c), 0.12 * np.sin(q.a * 5)), at=(0, 0.655, 0.116), R=spin(roll=-90 * s), shape=lambda a, q, y: (q * np.sin(a), y, q * np.cos(a) * 0.55), crease=80)
        m.pillow((0, 0.64, 0.12), (0.032, 0.034, 0.03), tint(c, -0.12), n=9, rows=5)


def scarf(m, tone, long=False):
    a = np.linspace(0, tau, 21)[:-1]
    knit = lambda s: shade(s.fill(tone), 0.08 * np.sin(s.u * tau * 3 + s.v * 90) + 0.05 * noise(s.w, 16, 1))  # noqa: E731
    m.tube([(0.126 * sin(q), 0.664 + 0.008 * cos(q), 0.118 * cos(q)) for q in a], [0.034 + 0.004 * (i % 2) for i in range(20)], knit, 9, closed=True, squash=0.8, crease=80)
    for s, yaw, n in ((-1, -13, 0.115), (1, 13, 0.095)):
        k = 1.7 if long and s > 0 else 1.0
        leaf(m, n * k, 0.062, lambda q: shade(q.fill(tint(tone, -0.05)), 0.07 * np.sin(q.z * 160)), curl=0.0, cup=0.1, tip=0.9 if not long else 0.6, rows=5, cols=2, at=(s * 0.012, 0.655, 0.145), R=spin(yaw, 76))
    m.pillow((0, 0.632, 0.142), (0.05, 0.046, 0.042), tint(tone, 0.08), n=10, rows=6)


def toque(m):
    """A tall pleated chef's hat, tipped a little to one side."""
    y = HEAD_Y + HEAD[1] - 0.035
    with m.joint("Hat", (0, y, 0)):
        with m.at((0.0, y, -0.005), spin(0, -4, -5)):
            linen = lambda s: shade(lay(s.fill("fbf6ec"), "d9cdbb", 0.5 * ease(0.2, -0.8, s.n[:, 1])), 0.05 * np.sin(s.a * 16) * (s.y > 0.10))  # noqa: E731
            m.lathe([(0.125, 0.0), (0.145, 0.004), (0.147, 0.02), (0.143, 0.095), (0.137, 0.102)], 30, lambda s: lay(shade(s.fill("f6eedf"), 0.03 * noise(s.p, 12, 1)), CHERRY, 0.95 * ease(0.013, 0.010, np.abs(s.y - 0.03))), mat="matt")
            puff = lambda a, r, h: (r * (1 + 0.05 * np.abs(np.cos(8 * a)) ** 0.7 * ease(0.11, 0.17, h)), h + 0.01 * np.cos(3 * a + 1) * ease(0.15, 0.25, h))  # noqa: E731
            m.lathe(curve([(0.136, 0.1), (0.15, 0.125), (0.19, 0.175), (0.2, 0.215), (0.172, 0.252), (0.1, 0.268), (0, 0.262)], 2), 40, linen, shape=puff, mat="matt", crease=80)
        m.socket("hat", (0, y + 0.01, 0))


def tail(m, k, kind):
    if kind in ("pig", "rabbit", "bear"):
        with m.joint("Tail", (0, 0.27, -0.19)):
            if kind == "pig":
                t = np.linspace(0, 2.4 * pi, 15)
                m.tube([(0.03 * sin(q), 0.27 + 0.004 * q + 0.03 * cos(q) - 0.03, -0.19 - 0.0105 * q) for q in t], np.linspace(0.0135, 0.008, 15), plain(k), 7, steps=1)
            else:
                R = 0.06 if kind == "rabbit" else 0.045
                m.pillow((0, 0.27 - R, -0.19 - R * 0.5), (2 * R, 2 * R, 2 * R), lambda s: shade(s.fill(k["pale"] if kind == "rabbit" else k["fur"]), 0.08 * noise(s.w, 40, 1)), n=12, rows=7, square=1, puff=1, mat="matt")
    elif kind in ("cat", "fox"):
        with m.joint("Tail", (0, 0.24, -0.18)):
            if kind == "cat":
                path = [(0, 0.24, -0.17), (0.01, 0.23, -0.28), (0.05, 0.27, -0.36), (0.09, 0.37, -0.38), (0.09, 0.46, -0.34), (0.06, 0.50, -0.30)]
                m.tube(path, [0.036, 0.034, 0.033, 0.032, 0.031, 0.026], lambda s: lay(plain(k)(s), k["dark"], 0.85 * ease(0.62, 0.8, np.sin(s.v * 34))), 12, steps=3, mat="matt")
            else:
                path = [(0, 0.24, -0.16), (0.01, 0.22, -0.26), (0.03, 0.26, -0.37), (0.05, 0.37, -0.43), (0.05, 0.47, -0.41)]
                m.tube(path, [0.032, 0.058, 0.082, 0.072, 0.02], lambda s: lay(plain(k)(s), k["pale"], ease(0.70, 0.78, s.v + 0.03 * np.sin(s.u * tau * 5))), 14, steps=3, mat="matt")


def person(kind, role, held=None):
    k = SPECIES[kind]
    m = Piece(512, ao=0.07, mat="matt", crease=70)
    m.size = SIZE
    shoe = {"chef": INK, "waiter": "2b2833", "guest": {"cat": "6b4433", "bear": "3a3640", "rabbit": "7a4650", "frog": "4a5a3a", "pig": "3a4a66", "fox": "5a3a2c"}[kind]}[role]
    for s, name in ((1, "Foot L"), (-1, "Foot R")):
        with m.joint(name, (s * 0.095, 0.06, 0)):
            m.pillow((s * 0.095, 0.0, 0.03), (0.15, 0.115, 0.24), lambda q: lay(lay(shade(q.fill(shoe), 0.06 * noise(q.w, 16, 1)), tint(shoe, 0.5), 0.5 * ease(0.5, 1, q.n[:, 1])), "e9dcc4", ease(0.021, 0.018, q.w[:, 1])), n=18, rows=9, square=0.85, puff=0.7, mat="satin")
    with m.joint("Body", (0, 0.2, 0)):
        body(m, k, kind, role)
        tail(m, k, kind)
        for s, name in ((1, "Hand L"), (-1, "Hand R")):
            at = V(s * 0.275, 0.40, 0.055)
            with m.joint(name, at):
                glove = "f8f2e6" if role == "waiter" else k["paw"]
                skin_ = lambda q: shade(ramp(q.n[:, 1], (-1, tint(glove, -0.2)), (0.1, glove), (1, tint(glove, 0.1))), 0.04 * noise(q.w, 18, 1))  # noqa: E731
                m.pillow(at + V(0, -0.062, 0), (0.115, 0.125, 0.13), skin_, n=16, rows=9, square=0.95, puff=0.9)
                m.pillow(at + V(-s * 0.05, -0.022, 0.028), (0.05, 0.075, 0.055), skin_, n=10, rows=6, square=1, puff=1, R=spin(roll=-s * 24))
                cuff = {"chef": "f8f2e6", "waiter": "fbf6ea", "guest": OUTFITS[kind][0]}[role]
                m.lathe([(0.044, -0.012), (0.056, -0.008), (0.057, 0.022), (0.046, 0.028), (0, 0.028)], 16, lambda q: lay(shade(q.fill(cuff), 0.05 * noise(q.w, 20, 1)), OUTFITS[kind][1] if role == "guest" else tint(cuff, -0.16), 0.8 * ease(0.006, 0.003, np.abs(q.y - 0.007))), at=at + V(0, 0.052, -0.004))
                if held and s < 0:
                    hold(m, at, *held)
        with m.joint("Head", (0, 0.685, 0)):
            head(m, k, kind)
            eyes(m, kind)
            if role == "chef":
                toque(m)
            m.socket("bubble", (0, 1.62 if role == "chef" else 1.42, 0))
        m.socket("hands", (0, 0.595, 0.43))
        with_hand = m.index("Hand R")
        m.sockets.append(("tool", V(-0.275, 0.38, 0.115), 0, with_hand))
    clips(m, role)
    return m


def hold(m, at, maker, turn, offset):
    """Copy a hand tool into the right hand, so it moves with the clip."""
    import cook_tools

    tool = getattr(cook_tools, maker)()
    grip = next(p for name, p, *_ in tool.sockets if name == "grip")
    part = m.part()
    for q in tool.patches:
        part.patches.append(q.moved(np.eye(3), V(0, 0, 0), 0, None))
    k = 1 / SIZE
    m.place(part, at + (V(*offset) - turn @ grip) * k, turn, k)


# Motion


def loop(period, n, fn):
    """Keys sampled from fn(phase), where phase runs from 0 to a full turn."""
    return [(period * i / n, *fn(tau * i / n)) for i in range(n + 1)]


def blink(period, at):
    keys = [(0, 1, 1, 1)]
    for t in at:
        keys += [(t - 0.07, 1, 1, 1), (t, 1.08, 0.1, 1), (t + 0.08, 1, 1, 1)]
    return [*keys, (period, 1, 1, 1)]


def steps(period, n=12, stride=0.12, lift=0.055, bob=0.022):
    """Feet, body and head for one walking cycle of two steps."""
    foot = lambda f: loop(period, n, lambda q: (0, lift * max(0, sin(q + f)), -stride * cos(q + f)))  # noqa: E731
    roll = lambda f: loop(period, n, lambda q: (0, 26 * -sin(q + f + 0.5) * 0.6, 0))  # noqa: E731
    return {
        "Foot L": {"translation": foot(0), "rotation": roll(0)},
        "Foot R": {"translation": foot(pi), "rotation": roll(pi)},
        "Body": {"translation": loop(period, n, lambda q: (0, bob * abs(sin(q)), 0)), "rotation": loop(period, n, lambda q: (5 * cos(q), 3, 3.5 * sin(q)))},
        "Head": {"rotation": loop(period, n, lambda q: (-4 * cos(q), 1.5 * sin(2 * q), -3 * sin(q)))},
        "Tail": {"rotation": loop(period, n, lambda q: (16 * sin(q), 0, 0))},
    }


def reach(period, n, lean, left, right, *, rise=lambda q: 0.0, wrist=lambda q: np.eye(3)):
    """Body and hand tracks that put each paw at a point in the room, in metres, whatever the body does.

    lean gives the body's yaw, pitch and roll and rise its lift. wrist turns the right hand.
    """
    waist, keys = V(0, 0.2, 0), {"Body": [], "Hand L": [], "Hand R": []}
    turns = {"Hand L": [], "Hand R": []}
    for i in range(n + 1):
        t, q = period * i / n, tau * i / n
        body = Rotation.from_euler("YXZ", lean(q), degrees=True).as_matrix()
        keys["Body"].append((t, 0, rise(q), 0))
        for name, side, target, grip in (("Hand L", 1, left, np.eye(3)), ("Hand R", -1, right, wrist(q))):
            at = body.T @ (V(*target(q)) / SIZE - waist - V(0, rise(q), 0))
            keys[name].append((t, *(at - V(side * 0.275, 0.2, 0.055))))
            turns[name].append((t, *Rotation.from_matrix(body.T @ grip).as_euler("YXZ", degrees=True)))
    return {
        "Body": {"translation": keys["Body"], "rotation": loop(period, n, lean)},
        "Hand L": {"translation": keys["Hand L"], "rotation": turns["Hand L"]},
        "Hand R": {"translation": keys["Hand R"], "rotation": turns["Hand R"]},
    }


def clips(m, role):
    has_tail = any(j[0] == "Tail" for j in m.joints)

    def clip(name, tracks):
        if not has_tail:
            tracks.pop("Tail", None)
        m.clip(name, tracks)

    hand = lambda period, n, left, right: {"Hand L": {"translation": loop(period, n, left)}, "Hand R": {"translation": loop(period, n, right)}}  # noqa: E731
    clip(
        "Idle",
        {
            "Body": {"translation": loop(2.4, 12, lambda q: (0, 0.007 * sin(q), 0)), "rotation": loop(2.4, 12, lambda q: (0, 0, 1.2 * sin(q)))},
            "Head": {"rotation": loop(2.4, 12, lambda q: (5 * sin(q), 1.5 * sin(2 * q), -2.2 * sin(q)))},
            "Tail": {"rotation": loop(2.4, 12, lambda q: (12 * sin(q), 0, 0))},
            "Eyes": {"scale": blink(2.4, (0.9, 1.15))},
            **hand(2.4, 12, lambda q: (0, 0.009 * sin(q - 0.8), 0), lambda q: (0, 0.009 * sin(q - 1.1), 0)),
        },
    )
    clip("Walk", {**steps(0.7), **hand(0.7, 12, lambda q: (0, 0.02 * abs(cos(q)), 0.10 * cos(q)), lambda q: (0, 0.02 * abs(cos(q)), -0.10 * cos(q)))})
    if role in ("chef", "waiter"):
        clip("Carry", {**steps(0.7, stride=0.10), **hand(0.7, 12, lambda q: (-0.075, 0.185 + 0.006 * sin(2 * q), 0.36), lambda q: (0.075, 0.185 + 0.006 * sin(2 * q), 0.36))})
    if role == "chef":
        # A paw reaches PAW below its middle. Worktops are at 0.9 m, a board adds 0.035
        # and a pan's rim is at 1.0. Every station is centred 0.8 m ahead.
        board = 0.935 + PAW
        chop = lambda q: 0.5 + 0.5 * cos(q)  # noqa: E731
        clip(
            "Chop",
            {
                # The knife rocks on its tip: the higher the hand, the steeper the blade.
                **reach(0.5, 10, lambda q: (0, 7 + 1.5 * cos(q), 0), lambda q: (0.045, board, 0.74), lambda q: (-0.13, board + 0.12 * chop(q), 0.60), wrist=lambda q: spin(pitch=32 * chop(q))),
                "Head": {"rotation": loop(0.5, 10, lambda q: (0, 9 - 2 * cos(q), 0))},
            },
        )
        clip(
            "Stir",
            {
                # The left paw steadies the pan's handle.
                **reach(1.2, 12, lambda q: (3 * sin(q), 6, 2 * cos(q)), lambda q: (0.02, 1.015, 0.37), lambda q: (-0.10 + 0.055 * cos(q), 1.205, 0.545 + 0.055 * sin(q))),
                "Head": {"rotation": loop(1.2, 12, lambda q: (-4 * sin(q), 8, 0))},
            },
        )
        clip(
            "Wash",
            {
                # Paws half under water, which sits at 0.8 m.
                **reach(0.8, 10, lambda q: (6 * sin(q), 9, 0), lambda q: (0.11 + 0.05 * cos(q), 0.845 + 0.025 * sin(q), 0.67 + 0.05 * sin(q)), lambda q: (-0.11 - 0.05 * cos(q), 0.845 - 0.025 * sin(q), 0.67 - 0.05 * sin(q))),
                "Head": {"rotation": loop(0.8, 10, lambda q: (-5 * sin(q), 8, 0))},
            },
        )
    if role == "guest":
        table = 0.75 + PAW
        sit = lambda t: [(0, *t), (2.4, *t)]  # noqa: E731
        seat = {
            "Foot L": {"translation": sit((0, 0.165, 0.21)), "rotation": loop(2.4, 12, lambda q: (0, -16 + 7 * sin(q), 0))},
            "Foot R": {"translation": sit((0, 0.165, 0.21)), "rotation": loop(2.4, 12, lambda q: (0, -16 - 7 * sin(q), 0))},
        }
        clip(
            "Sit",
            {
                **seat,
                **reach(2.4, 12, lambda q: (0, 0, 0), lambda q: (0.2, table, 0.37), lambda q: (-0.2, table, 0.37), rise=lambda q: 0.215 + 0.005 * sin(q)),
                "Head": {"rotation": loop(2.4, 12, lambda q: (11 * sin(q), 2 * sin(2 * q), -2 * sin(q)))},
                "Eyes": {"scale": blink(2.4, (0.7,))},
                "Tail": {"rotation": loop(2.4, 12, lambda q: (10 * sin(q), 0, 0))},
            },
        )
        quick = lambda t: [(0, *t), (1.2, *t)]  # noqa: E731
        bite = lambda q: max(0, sin(q))  # noqa: E731
        clip(
            "Eat",
            {
                "Foot L": {"translation": quick((0, 0.165, 0.21))},
                "Foot R": {"translation": quick((0, 0.165, 0.21))},
                **reach(1.2, 12, lambda q: (0, 5 + 3 * sin(q), 0), lambda q: (0.2, table, 0.37), lambda q: (-0.21 + 0.11 * bite(q), table + 0.44 * bite(q), 0.38 + 0.05 * bite(q)), rise=lambda q: 0.215),
                "Head": {"rotation": loop(1.2, 12, lambda q: (0, 7 + 5 * sin(q), 0))},
            },
        )
        clip(
            "Grumble",
            {
                "Body": {"rotation": loop(1.2, 12, lambda q: (3 * sin(q), 4, 0))},
                "Head": {"rotation": loop(1.2, 12, lambda q: (15 * sin(2 * q), 8, 0))},
                "Foot R": {"rotation": loop(1.2, 12, lambda q: (0, -13 * max(0, sin(2 * q)), 0))},
                "Hand L": {"translation": loop(1.2, 12, lambda q: (-0.045, 0.045, 0.02)), "rotation": loop(1.2, 12, lambda q: (0, 0, 34))},
                "Hand R": {"translation": loop(1.2, 12, lambda q: (0.045, 0.045, 0.02)), "rotation": loop(1.2, 12, lambda q: (0, 0, -34))},
            },
        )
    hop = lambda q: 0.13 * max(0, sin(q)) + 0.0  # noqa: E731
    clip(
        "Cheer",
        {
            "Foot L": {"translation": loop(0.9, 12, lambda q: (0.01, hop(q), 0))},
            "Foot R": {"translation": loop(0.9, 12, lambda q: (-0.01, hop(q), 0))},
            "Body": {"translation": loop(0.9, 12, lambda q: (0, hop(q) - 0.02 * max(0, -sin(q)), 0))},
            "Head": {"rotation": loop(0.9, 12, lambda q: (0, -9, 5 * sin(q)))},
            "Tail": {"rotation": loop(0.9, 12, lambda q: (24 * sin(q), 0, 0))},
            **hand(0.9, 12, lambda q: (0.05, 0.40 + 0.04 * sin(q), 0.04), lambda q: (-0.05, 0.40 + 0.04 * sin(q + 0.6), 0.04)),
        },
    )


ROLE = dict(
    chef="a white jacket, teal apron and tall hat. Clips: Idle, Walk, Carry, Chop, Stir, Wash and Cheer.",
    waiter="a dark waistcoat, bow tie and white gloves. Clips: Idle, Walk, Carry and Cheer.",
    guest="out for dinner. Clips: Idle, Walk, Sit, Eat, Grumble and Cheer. Sits on a 0.45 m seat.",
)


def cast(role):
    text = {"chef": "{} in ", "waiter": "{} in ", "guest": "{} "}[role]
    return {k: text.format(v["name"]) + ROLE[role] for k, v in SPECIES.items()}


@entry("cook-chef", "Chef", (24, 12), scale="life", **cast("chef"))
def chef(kind):
    return person(kind, "chef")


@entry("cook-waiter", "Waiter", (24, 12), scale="life", **cast("waiter"))
def waiter(kind):
    return person(kind, "waiter")


@entry("cook-guest", "Restaurant guest", (24, 12), scale="life", **cast("guest"))
def guest(kind):
    return person(kind, "guest")


AT_WORK = {
    # Clip, species, role, tool in the right hand with its turn and offset in metres, and the moment to show.
    "chopping": ("Chop", "bear", "chef", ("chefs_knife", spin(yaw=90) @ spin(pitch=90), (0, -0.036, 0.03)), 0.1),
    "stirring": ("Stir", "cat", "chef", ("wooden_spoon", spin(yaw=110) @ spin(roll=40), (0, -0.02, 0.0)), 0.2),
    "washing": ("Wash", "pig", "chef", None, 0.1),
    "carrying": ("Carry", "rabbit", "chef", None, 0.1),
    "serving": ("Carry", "fox", "waiter", None, 0.1),
    "cheering": ("Cheer", "frog", "chef", None, 0.22),
}


@entry(
    "cook-staff-at-work",
    "Kitchen staff at work",
    (24, 12),
    scale="life",
    chopping="The bear chef chops on a 0.9 m worktop. Stand them 0.8 m from its centre.",
    stirring="The cat chef stirs a pan with a wooden spoon.",
    washing="The pig chef scrubs at the sink.",
    carrying="The rabbit chef holds both hands out for a plate or crate at the `hands` socket.",
    serving="The fox waiter brings a plate at the `hands` socket.",
    cheering="The frog chef jumps for joy.",
)
def staff_at_work(job):
    clip, kind, role, held, t = AT_WORK[job]
    m = person(kind, role, held)
    m.clips = [c for c in m.clips if c[0] == clip]
    m.pose(clip, t)
    return m


SEATED = {"cat": ("Eat", 0.32), "bear": ("Sit", 0.4), "rabbit": ("Eat", 0.8), "frog": ("Sit", 1.7), "pig": ("Eat", 0.2), "fox": ("Sit", 1.0)}


@entry("cook-seated-guest", "Seated guest", (24, 12), scale="life", **{k: SPECIES[k]["name"] + (" tucking in." if c == "Eat" else " waiting to order.") + " Put the pivot on the floor under a 0.45 m seat." for k, (c, _) in SEATED.items()})
def seated_guest(kind):
    clip, t = SEATED[kind]
    m = person(kind, "guest")
    m.clips = [c for c in m.clips if c[0] == clip]
    m.pose(clip, t)
    return m


__all__ = ["Art", "CREAM", "NAVY", "Random", "X", "Y", "rgb"]

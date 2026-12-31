"""Bread, dough, pizza, pancakes, pies and cakes, each through its baking stages.

Layers share a centre pivot. `top` marks where the next layer rests. A pizza is
0.25 m in radius, a cake 0.16 m and a pie 0.155 m inside its dish.
"""

from cook import entry
from cook_shapes import (
    Random,
    V,
    X,
    Y,
    cos,
    curve,
    disc,
    ease,
    heap,
    lay,
    leaf,
    noise,
    np,
    pi,
    ramp,
    rgb,
    rot,
    shade,
    sin,
    spin,
    tau,
    tone,
    unit,
)
from handpaint import Piece, inset

FLAT = (24, 46)
PIZZA, CAKE = 0.25, 0.16


def piece(sheet=256, **kw):
    kw.setdefault("mat", "satin")
    kw.setdefault("ao", 0.03)
    return Piece(sheet, **kw)


def crumb(s, base="f7e3b4", pore="d9b57c", freq=44, amount=0.6):
    """The soft inside of a loaf, with small open pores."""
    n = noise(s.p, freq, 5, 2)
    c = shade(s.fill(base), 0.04 * noise(s.p, 12, 1))
    c = lay(c, pore, amount * ease(0.28, 0.5, n))
    return lay(c, tone(base, 0.12), 0.5 * ease(-0.2, -0.5, n))


def crust(height, low="efc27c", mid="d98a3a", top="b2602a", seed=0):
    def paint(s):
        c = ramp(s.y / height, (0, low), (0.3, mid), (0.95, top))
        c = shade(c, 0.05 * noise(s.p, 13, seed + 1, 3))
        return lay(c, "f6c887", 0.3 * ease(0.3, 0.8, noise(s.p, 9, seed + 4)))

    return paint


# Buns and bread


CROWN = curve([(0.13, 0.001), (0.15, 0.006), (0.157, 0.026), (0.147, 0.058), (0.115, 0.086), (0.062, 0.1), (0, 0.1035)], 3)


def seeds(m, count, seed=1):
    p = m.part()
    p.lathe([(0, 0), (0.0034, 0.0006), (0.0032, 0.0022), (0, 0.0032)], 6, lambda s: ramp(s.y / 0.0032, (0, "d9b67c"), (0.6, "f8e6bd"), (1, "fff5d8")), shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * 1.8), crease=80, density=0.6)
    rng = Random(seed)
    for i in range(count):
        q = (i + 0.5) / count
        r = 0.138 * q**0.55
        a = i * 2.39996 + rng.uniform(-0.3, 0.3)
        y = np.interp(r, CROWN[::-1, 0], CROWN[::-1, 1])
        d = (np.interp(r + 0.004, CROWN[::-1, 0], CROWN[::-1, 1]) - y) / 0.004
        out = V(sin(a), 0, cos(a))
        m.place(p, out * r + Y * (y - 0.0006), rot(-np.degrees(np.arctan(d)), unit(np.cross(Y, out))) @ spin(rng.uniform(0, 360)), rng.uniform(0.95, 1.25))


def bun_crown(m, n=32, sesame=42):
    m.lathe([(0, 0), (0.13, 0.001)], n, lambda s: lay(crumb(s, "f3dba6"), "c98a48", 0.75 * ease(0.112, 0.128, s.r) + 0.4 * ease(0.1, 0.6, noise(s.p, 20, 2))))
    m.lathe(CROWN, n, crust(0.1035, "f0c27c", "de9240", "b9672b"))
    if sesame:
        seeds(m, sesame)


def bun_base(m, n=32):
    m.lathe(np.vstack(([(0, 0), (0.125, 0)], curve([(0.14, 0.003), (0.153, 0.016), (0.155, 0.032), (0.15, 0.042)], 2))), n, crust(0.05, "c98440", "dd9a48", "eec07c", 3))
    m.lathe(curve([(0.15, 0.042), (0.143, 0.046), (0.12, 0.0465), (0, 0.045)], 1), n, lambda s: lay(crumb(s, "f5dfac"), "c98744", 0.8 * ease(0.128, 0.148, s.r) + 0.45 * ease(0.15, 0.6, noise(s.p, 18, 2))))


def bun_whole(m, n=30, sesame=26):
    bun_base(m, n)
    with m.at((0, 0.04, 0)):
        bun_crown(m, n, sesame)


@entry("cook-burger-bun", "Burger bun", (24, 24), whole="A closed sesame bun, as it comes from the crate.", base="The toasted lower half. Build the burger on top of it.", crown="The sesame top. It sits on the last layer.", views={"base": (24, 38)})
def burger_bun(state):
    m = piece()
    dict(whole=bun_whole, base=bun_base, crown=bun_crown)[state](m)
    if state == "base":
        m.socket("top", (0, 0.046, 0))
    return m


def bread_outline(k=1.0):
    half = [(0, 0.115), (0.105, 0.115), (0.118, 0.104), (0.119, 0.04), (0.112, 0.0), (0.118, -0.026), (0.134, -0.055), (0.13, -0.088), (0.1, -0.112), (0.05, -0.122)]
    return np.array(half + [(0, -0.124)] + [(-x, z) for x, z in half[:0:-1]]) * k


def bread_slice(m, state="slice", h=0.03):
    from shapely import LinearRing, distance, points

    o = bread_outline()
    ring = LinearRing(o)
    face, spot, amount, rind = {"slice": ("f8e8c2", "d9b57c", 0.55, "bd7434"), "toast": ("dd9c50", "8e5423", 0.5, "9c5a26"), "burnt": ("3c2a22", "1d1514", 0.6, "241a18")}[state]

    def paint(s):
        c = crumb(s, face, spot, 42, amount)
        if state == "toast":
            c = lay(c, "f0c582", 0.7 * ease(0.034, 0.012, s.edge) * ease(0.004, 0.012, s.edge))
            c = lay(c, "a2612a", 0.55 * ease(0.03, 0.06, s.edge) * ease(-0.4, 0.5, noise(s.p, 11, 3)))
        if state == "burnt":
            c = lay(c, "7a5634", 0.6 * ease(0.03, 0.01, s.edge) * ease(-0.2, 0.5, noise(s.p, 12, 3)))
        return lay(c, shade(s.fill(rind), 0.08 * noise(s.p, 24, 2)), ease(0.0095, 0.006, s.edge) + (np.abs(s.m[:, 1]) < 0.4))

    m.prism(o, [(0.004, 0), (0, 0.005), (0, h - 0.005), (0.004, h)], paint, edge=lambda p: distance(points(p[:, 0], p[:, 2]), ring))


def bread_loaf(m, long=0.34):
    o = bread_outline(0.98)

    def rind(s):
        up = s.w[:, 1]
        c = ramp(up / 0.24, (0, "cf8f48"), (0.35, "c47a36"), (0.75, "a85c28"), (1, "c07632"))
        c = shade(c, 0.07 * noise(s.p, (24, 6, 24), 1, 3))
        c = lay(c, "f3d08e", 0.8 * ease(0.02, 0.008, np.abs(s.x + 0.012 * np.sin(s.y * 26))) * (up > 0.19))
        return lay(c, "f0c078", 0.4 * ease(0.3, 0.8, noise(s.p, 14, 5)))

    with m.at((0, 0.1225, 0), spin(pitch=90) @ spin(0)):
        # The outline now stands upright and the loaf runs along Z.
        rows = [(0.012, -long / 2), (0, -long / 2 + 0.014), (0, long / 2 - 0.014), (0.012, long / 2)]
        m.prism(o, rows, rind, crease=60)


@entry("cook-bread", "Bread", (30, 26), loaf="A tin loaf with a split crust.", sliced="One soft slice, the outer layer of a sandwich.", toast="The same slice, toasted.", burnt="Left in the toaster.", views={"sliced": FLAT, "toast": FLAT, "burnt": FLAT})
def bread(state):
    m = piece()
    if state == "loaf":
        bread_loaf(m)
    else:
        bread_slice(m, "slice" if state == "sliced" else state)
        m.socket("top", (0, 0.03, 0))
    return m


@entry("cook-hot-dog-bun", "Hot dog bun", (24, 34), "A split roll lying along X. The sausage sits in the slot.")
def hot_dog_bun():
    m = piece()
    n = 13
    t = np.linspace(-1, 1, n)
    long = 0.165 * np.sign(t) * np.abs(t) ** 0.8
    fat = np.clip(1 - np.abs(t) ** 4, 0, 1) ** 0.5
    # One closed skin: outside from lip to lip, then down into the slot.
    prof = np.array([(-0.022, 0.098), (-0.046, 0.101), (-0.072, 0.083), (-0.083, 0.05), (-0.07, 0.016), (-0.036, 0.001), (0.036, 0.001), (0.07, 0.016), (0.083, 0.05), (0.072, 0.083), (0.046, 0.101), (0.022, 0.098), (0.014, 0.062), (0.0, 0.046), (-0.014, 0.062)])
    rows = []
    for x, f in zip(long, fat):
        k = 0.3 + 0.7 * f
        rows.append([(x, 0.05 + (y - 0.05) * k, z * k) for z, y in prof])

    def paint(s):
        inside = (np.abs(s.z) < 0.026) & (s.y > 0.03)
        c = ramp(s.y / 0.1, (0, "cf8c44"), (0.35, "dd9a4a"), (0.8, "c0702e"), (1, "b2642a"))
        c = shade(c, 0.05 * noise(s.p, 14, 1))
        c = lay(c, "f6cd8c", 0.3 * ease(0.3, 0.8, noise(s.p, 9, 3)))
        return np.where(inside[:, None], crumb(s, "f7e4b4"), c)

    rows = np.array(rows)
    m.loft([r[::-1] for r in rows], paint, crease=70)
    m.socket("top", (0, 0.05, 0))
    return m


@entry("cook-tortilla", "Tortilla", (26, 34), flat="A soft round tortilla.", folded="Folded into a taco shell along X. Fill it from above.", crisp="A fried shell in the same shape.", rolled="Wrapped up as a burrito.", views={"flat": FLAT})
def tortilla(state):
    m = piece()
    R = 0.2
    base, char = ("f3dfb0", "b9793a") if state != "crisp" else ("e8ac3e", "a8651e")

    def paint(s):
        p = s.p if state == "flat" else np.column_stack((s.u * 0.36, 0 * s.u, s.v * 0.36))
        c = shade(s.fill(base), 0.05 * noise(p, 12, 1))
        c = lay(c, char, 0.75 * ease(0.38, 0.62, noise(p, 24, 3, 1)))
        return lay(c, "fff3d2", 0.35 * ease(-0.2, -0.6, noise(p, 16, 5)))

    if state == "flat":
        m.lathe([(0, 0), (R * 0.97, 0), (R, 0.004), (R * 0.97, 0.008), (R * 0.6, 0.009), (0, 0.008)], 36, paint, shape=lambda a, r, y: (r * (1 + 0.012 * np.cos(5 * a)), y + 0.003 * np.sin(3 * a) * (r / R) ** 2 * (y > 0.002)))
        m.socket("top", (0, 0.01, 0))
        return m
    if state == "rolled":
        t = np.array([-0.13, -0.06, 0.02, 0.09, 0.13])
        r = np.array([0.052, 0.058, 0.058, 0.057, 0.05])
        m.tube([(x, 0.054, 0) for x in t], r, paint, 20, steps=1, ends=(True, True))
        P = np.array([[(x + 0.02 * k, 0.054 + (0.0605 + 0.001) * sin(0.4 + 1.7 * k), (0.0605 + 0.001) * cos(0.4 + 1.7 * k)) for x in np.linspace(-0.12, 0.1, 6)] for k in np.linspace(0, 1, 7)])
        m.sheet_of(P, paint)
        return m
    # A folded round: chords of the circle hang either side of the fold.
    n, k = 16, 9
    x = np.linspace(-0.985, 0.985, n + 1) * R
    half = np.sqrt(np.maximum(R * R - x * x, 0)) * 0.98
    q = np.linspace(-1, 1, 2 * k + 1)
    gap, r = 0.046, 0.034
    rows = []
    for xi, h in zip(x, half):
        row = []
        for u in q:
            d = abs(u) * h * 0.9
            bend = min(d, r * pi / 2)
            y = r * (1 - cos(bend / r)) + max(d - r * pi / 2, 0)
            z = r * sin(bend / r) + max(d - r * pi / 2, 0) * 0.16
            row.append((xi, y + 0.004 + 0.004 * sin(xi * 40 + u) * (state == "folded") * abs(u), np.sign(u) * z * gap / 0.046))
        rows.append(row)
    P = np.array(rows)
    outer = P.copy()
    m.grid(outer, paint, mat="leaf", flip=True, crease=80)
    m.socket("top", (0, 0.03, 0))
    return m


@entry("cook-dough", "Dough", (24, 32), ball="A ball of kneaded dough with a floured top.", rolled="Rolled out into a pizza base.", kneading="Pressed flat by hand, between ball and base.", views={"rolled": FLAT})
def dough(state):
    m = piece()

    def paint(s):
        c = shade(ramp(s.n[:, 1], (-1, "d9bd8a"), (0, "efdcb0"), (1, "f8ebc8")), 0.04 * noise(s.p, 12, 1))
        return lay(c, "fffaf0", 0.7 * ease(0.15, 0.6, noise(s.p, 22, 3)) * ease(0.3, 0.9, s.n[:, 1]))

    if state == "ball":
        m.lathe(curve([(0, 0), (0.08, 0.001), (0.125, 0.026), (0.132, 0.068), (0.104, 0.112), (0.05, 0.134), (0, 0.136)], 2), 26, paint, shape=lambda a, r, y: (r * (1 + 0.02 * np.cos(3 * a) + 0.015 * np.cos(5 * a + 1)), y - 0.006 * np.cos(2 * a + 1) * ease(0.02, 0.1, r)))
    elif state == "kneading":

        def dent(a, r, y):
            h = y
            for x, z in ((0.06, 0.03), (-0.05, 0.05), (0.01, -0.06), (-0.08, -0.04), (0.09, -0.05)):
                d = np.hypot(r * np.sin(a) - x, r * np.cos(a) - z)
                h = h - 0.018 * np.exp(-((d / 0.032) ** 2)) * (y > 0.02)
            return r * (1 + 0.03 * np.cos(4 * a + 1)), h

        m.lathe(curve([(0, 0), (0.13, 0.001), (0.178, 0.02), (0.176, 0.042), (0.15, 0.052), (0.1, 0.055), (0.05, 0.055), (0, 0.055)], 2), 32, paint, shape=dent)
    else:
        m.lathe(curve([(0, 0), (0.21, 0.0), (0.243, 0.004), (PIZZA, 0.014), (0.243, 0.024), (0.222, 0.024), (0.205, 0.016), (0.15, 0.014), (0, 0.014)], 1), 44, paint, shape=lambda a, r, y: (r * (1 + 0.012 * np.cos(5 * a) + 0.006 * np.cos(9 * a + 1)), y))
        m.socket("top", (0, 0.016, 0))
    return m


@entry("cook-flour", "Flour", (22, 20), sack="A tied flour sack with a wheat print.", heap="A small heap with a well in the middle.", views={"heap": (24, 34)})
def flour(state):
    m = piece()
    if state == "heap":
        m.lathe(curve([(0.14, 0), (0.12, 0.009), (0.084, 0.042), (0.058, 0.058), (0.036, 0.05), (0.0, 0.022)], 3), 30, lambda s: shade(s.fill("efe6d3"), 0.05 * noise(s.p, 22, 2) - 0.2 * ease(0.04, 0.0, s.r)), mat="matt", shape=lambda a, r, y: (r * (1 + 0.04 * np.cos(3 * a) + 0.02 * np.cos(5 * a)), y))
        return m
    from handpaint import Art

    art = Art(0.17, 0.2)
    for s in (-1, 1):
        for k in range(5):
            y = -0.02 + 0.021 * k
            art.d.ellipse([v for p in art._at([(s * 0.018 - 0.011, y + 0.013), (s * 0.018 + 0.011, y - 0.013)]) for v in p], fill=art._ink("b3762e"))
    art.oval(0, 0.092, 0.009, 0.014, "b3762e")
    art.line([(0, -0.07), (0, 0.085)], "b3762e", 0.005)
    art.line([(-0.075, -0.086), (0.075, -0.086)], "9b3036", 0.008)

    def linen(s):
        c = shade(s.fill("ead9b6"), 0.05 * noise(s.p, 14, 1) + 0.035 * np.sin(s.p[:, 0] * 900) * np.sin(s.p[:, 1] * 900))
        return art.over(c, s.w[:, 0], s.w[:, 1] - 0.15)

    sack = lambda a, r, y: (r * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.75 * (1 + 0.02 * np.cos(9 * a) * ease(0.2, 0.28, y)), y, r * 0.68 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.8)  # noqa: E731
    m.lathe(curve([(0, 0.002), (0.1, 0.0), (0.128, 0.022), (0.134, 0.1), (0.128, 0.19), (0.1, 0.25), (0.056, 0.282)], 2), 28, lambda s: np.where((s.m[:, 2] > 0.2)[:, None], linen(s), shade(s.fill("ead9b6"), 0.05 * noise(s.p, 14, 1))), shape=sack, mat="matt")
    m.lathe(
        curve([(0.05, 0.28), (0.05, 0.292), (0.078, 0.325), (0.084, 0.345), (0.04, 0.33), (0, 0.32)], 2),
        24,
        lambda s: shade(s.fill("ead9b6"), 0.05 * noise(s.p, 18, 2) + 0.1 * np.sin(s.a * 12)),
        shape=lambda a, r, y: (r * (1 + 0.12 * np.cos(6 * a)) * np.sin(a), y, r * (1 + 0.12 * np.cos(6 * a)) * np.cos(a) * 0.8),
        mat="matt",
    )
    m.tube([(0.056 * sin(a), 0.286, 0.043 * cos(a)) for a in np.linspace(0, tau, 15)[:-1]], 0.0075, lambda s: shade(s.fill("a8783c"), 0.14 * np.sin(s.v * 300)), 7, closed=True)
    return m


# Pizza


@entry("cook-pizza", "Pizza", FLAT, sauced="A raw base spread with tomato sauce.", cheese="Topped with grated cheese, ready for the oven.", baked="Bubbling cheese and a browned crust.", burnt="Black at the rim.", slice="One baked slice, pointing towards +Z.")
def pizza(state):
    m = piece(512, mat="satin")
    ready = {"sauced": 0, "cheese": 0, "baked": 1, "burnt": 2, "slice": 1}[state]
    rim = [("f3dfae", "fbf0cf", "dcc08a"), ("d6923f", "efbf72", "8a4b1e"), ("3f2a20", "5f4232", "191211")][ready]
    sauce = ["c93a22", "b5321c", "4a1c14"][ready]

    def paint(s):
        k = 1 + 0.012 * np.cos(5 * s.a) + 0.006 * np.cos(9 * s.a + 1)
        q = s.r / (PIZZA * k)
        n = noise(s.p, 26, 3)
        edge = shade(lay(s.fill(rim[0]), rim[1], 0.6 * ease(0.1, 0.6, n)), 0.05 * noise(s.p, 12, 1))
        edge = lay(edge, rim[2], (0.75 if ready else 0.3) * ease(0.2, 0.62, noise(s.p, 17, 7)))
        edge = lay(edge, "fffaf0", (0.5 if not ready else 0.12) * ease(0.3, 0.7, noise(s.p, 30, 9)))
        red = shade(s.fill(sauce), 0.1 * noise(s.p, 20, 5))
        red = lay(red, "e8663a", 0.4 * ease(0.2, 0.7, noise(s.p, 34, 2)))
        c = red
        if state != "sauced":
            melt = [("fbe9ae", "f4d57c"), ("f7cf62", "e9a83a"), ("6b4a26", "3a2616")][ready]
            c = shade(s.fill(melt[0]), 0.05 * noise(s.p, 14, 8))
            if not ready:
                strand = np.abs(noise(s.p, 58, 11, 1))
                c = lay(c, melt[1], 0.75 * ease(0.09, 0.02, strand))
                c = lay(c, "fff6d4", 0.6 * ease(0.3, 0.6, noise(s.p, 60, 12, 1)))
            else:
                blister = noise(s.p, 21, 13)
                c = lay(c, melt[1], 0.6 * ease(0.0, 0.5, noise(s.p, 11, 14)))
                c = lay(c, "a85a1f" if ready == 1 else "120c0a", 0.7 * ease(0.42, 0.62, blister))
                c = lay(c, "fbe39a" if ready == 1 else "7a5a34", 0.7 * ease(0.3, 0.38, blister) * ease(0.48, 0.42, blister))
            c = lay(c, red, 0.9 * ease(0.34, 0.6, noise(s.p, 13, 15)) + ease(0.8, 0.84, q + 0.02 * n))
        c = lay(c, edge, ease(0.845, 0.87, q + 0.012 * n))
        return np.where((s.m[:, 1] < -0.3)[:, None], shade(s.fill(tone(rim[0], -0.15)), 0.1 * n), c)

    prof = curve([(0, 0), (0.21, 0.0), (0.243, 0.005), (PIZZA, 0.02), (0.244, 0.034), (0.226, 0.036), (0.21, 0.027), (0.16, 0.0225), (0, 0.022)], 1)
    bump = lambda a, r, y: (r * (1 + 0.012 * np.cos(5 * a) + 0.006 * np.cos(9 * a + 1)), y + (0.004 * np.sin(6 * a) * ease(0.2, 0.235, r) * (y > 0.02) if ready else 0) + 0.0016 * np.sin(37 * r * 6 + 5 * a) * ease(0.02, 0.05, r) * ease(0.2, 0.17, r) * (y > 0.015))  # noqa: E731
    if state != "slice":
        m.lathe(prof, 48, paint, shape=bump)
        m.socket("top", (0, 0.024, 0))
        return m
    half = pi / 8
    with m.at((0, 0, -0.13), spin(yaw=0)):
        # The crust is at -Z and the point towards +Z.
        turn = spin(yaw=180)
        m.lathe(prof, 12, paint, shape=bump, arc=(-half, half), R=turn, at=(0, 0, 0))
        for s in (-1, 1):
            a = s * half
            top = [(r, y) for r, y in prof[np.argmax(prof[:, 0]) :]]
            low = [(r, y) for r, y in prof[: np.argmax(prof[:, 0]) + 1]][::-1]
            t = np.linspace(0, 1, 7)
            up = np.column_stack((np.interp(t, np.linspace(0, 1, len(top)), [q[0] for q in top]), np.interp(t, np.linspace(0, 1, len(top)), [q[1] for q in top])))
            dn = np.column_stack((up[:, 0], np.interp(up[:, 0][::-1], [q[0] for q in low][::-1], [q[1] for q in low][::-1])[::-1]))
            rows = np.array([[(-r * sin(a), y, -r * cos(a)) for r, y in line] for line in (dn, up)])
            m.grid(rows, lambda q: lay(crumb(q, "f3d796"), "e9a83a", ease(0.012, 0.018, q.y)), flip=s < 0, density=1.5)
    m.socket("top", (0, 0.024, 0))
    return m


@entry("cook-pizza-topping", "Pizza toppings", FLAT, veg="Pepper strips, olives and mushrooms.", ham_and_pineapple="Ham squares and pineapple chunks.", margherita="Torn mozzarella and basil.", titles={"veg": "Garden vegetables"})
def pizza_topping(state):
    from cook_produce import mushroom_slice
    from cook_shapes import chunk, leafy

    m = piece()
    rng = Random(4)

    def scatter(parts, count, seed, lift=0.0, R=0.185):
        for i in range(count):
            q = (i + 0.5) / count
            a, r = i * 2.39996 + seed, R * q**0.5
            m.place(parts[i % len(parts)], (r * sin(a), lift + 0.001 * (i % 3), r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-5, 5), rng.uniform(-5, 5)), rng.uniform(0.9, 1.1))

    if state == "veg":
        a, b, c = m.part(), m.part(), m.part()
        t = np.linspace(-0.9, 0.9, 6)
        a.tube([(0.05 * sin(q), 0.007, 0.05 * cos(q) - 0.04) for q in t], 0.0075, lambda s: lay(shade(s.fill("6fa83a"), 0.05 * noise(s.p, 30, 1)), "b9dc7a", 0.6 * (s.n[:, 1] > 0.5)), 6, steps=1)
        b.lathe([(0.0095, 0), (0.021, 0), (0.021, 0.01), (0.0095, 0.01), (0.0095, 0)], 12, lambda s: ramp(s.r / 0.021, (0.45, "7d6a70"), (0.7, "4e4150"), (1, "2a2130")), crease=40, mat="gloss")
        with c.at(scale=0.5):
            mushroom_slice(c)
        scatter([a, c, b], 15, 0.3)
    elif state == "ham-and-pineapple":
        a, b = m.part(), m.part()
        chunk(a, (0.05, 0.009, 0.044), lambda s: lay(shade(s.fill("ee9d98"), 0.05 * noise(s.p, 30, 1)), "f9cdc0", 0.5 * ease(0.2, 0.6, noise(s.p, 26, 3))), b=0.003)
        b.prism([(-0.024, -0.016), (0.024, -0.016), (0.014, 0.018), (-0.014, 0.018)], [(0.003, 0), (0, 0.003), (0, 0.013), (0.003, 0.016)], lambda s: lay(shade(s.fill("f8d050"), 0.06 * np.sin(s.x * 420)), "fff0a8", 0.5 * ease(0.006, 0.001, s.edge)))
        scatter([a, b], 17, 1.0, 0.004)
    else:
        a = m.part()
        a.lathe(curve([(0, 0), (0.03, 0.001), (0.037, 0.006), (0.028, 0.0125), (0, 0.014)], 1), 13, lambda s: lay(s.fill("fdf7e6"), "f3e2b4", 0.5 * ease(0.2, 0.7, noise(s.p, 26, 2)) + 0.4 * ease(0.026, 0.036, s.r)), shape=lambda q, r, y: (r * (1 + 0.12 * np.cos(3 * q) + 0.06 * np.cos(5 * q)), y), mat="gloss")
        for i in range(7):
            q, r = (i * tau / 5, 0.135) if i < 5 else (i * pi + 0.8, 0.05)
            m.place(a, (r * sin(q), 0.0, r * cos(q)), spin(i * 70), 0.9 + 0.08 * (i % 3))
        for i, (x, z, yaw) in enumerate(((0.0, 0.03, 0), (0.09, -0.06, 120), (-0.1, -0.03, 230), (0.05, 0.13, 40))):
            leaf(m, 0.066, 0.042, leafy("2f6e22", "4f9a2e", "a4d25e", 0.066, 0.042, 4), curl=0.2, cup=0.3, tip=0.6, rows=5, cols=4, at=(x, 0.014, z), R=spin(yaw, -8))
    return m


# Pancakes


@entry("cook-pancake", "Pancake", FLAT, raw="Batter bubbling in the pan.", cooked="Golden, with a pale edge.", burnt="Stuck to the pan.")
def pancake(state):
    m = piece()
    R = 0.15
    face, rim, spot = {"raw": ("f6e2ae", "fbeecb", "e3c680"), "cooked": ("cb7f33", "f3d190", "a35c20"), "burnt": ("33241c", "7a5838", "15100e")}[state]

    def paint(s):
        k = s.r / (R * (1 + 0.02 * np.cos(3 * s.a) + 0.012 * np.cos(7 * s.a)))
        c = shade(s.fill(face), 0.05 * noise(s.p, 11, 1))
        if state == "raw":
            c = lay(c, spot, 0.8 * ease(0.40, 0.52, noise(s.p, 38, 3, 1)))
            c = lay(c, "fff8e0", 0.7 * ease(0.52, 0.6, noise(s.p, 38, 3, 1)))
            return lay(c, rim, 0.7 * ease(0.86, 0.98, k))
        c = lay(c, spot, 0.5 * ease(0.0, 0.6, noise(s.p, 18, 5)))
        c = lay(c, "e6a552" if state == "cooked" else "5a4230", 0.6 * ease(0.8, 0.9, k) * ease(0.98, 0.93, k))
        side = np.abs(s.m[:, 1]) < 0.6
        return lay(c, rim, np.maximum(ease(0.9, 0.98, k), side))

    h = 0.026 if state != "raw" else 0.012
    m.lathe([(0, 0), (R * 0.93, 0), (R * 0.985, h * 0.2), (R, h * 0.5), (R * 0.985, h * 0.8), (R * 0.93, h), (R * 0.5, h * 1.03), (0, h * 1.03)], 36, paint, shape=lambda a, r, y: (r * (1 + 0.02 * np.cos(3 * a) + 0.012 * np.cos(7 * a)), y), mat="satin")
    m.socket("top", (0, h, 0))
    return m


@entry("cook-pancake-topping", "Pancake toppings", FLAT, syrup="Maple syrup running over the edge, with a pat of butter.", berries="Strawberries, blueberries and a little cream.", chocolate="Chocolate sauce with banana.")
def pancake_topping(state):
    m = piece(mat="gloss", rough={"gloss": 0.22})
    R = 0.15

    def pour(tone_, lit, seed=1, drop=0.075):
        rng = Random(seed)
        arms = [(i * tau / 8 + rng.uniform(-0.2, 0.2), rng.uniform(0.3, 1.0), rng.uniform(0.15, 0.2)) for i in range(8)]

        def reach(a):
            # Each run is a tongue with a round end.
            return np.max([k * np.sqrt(np.clip(1 - ((np.remainder(a - c + pi, tau) - pi) / w) ** 2, 0, 1)) for c, k, w in arms], axis=0)

        def shape(a, r, y):
            f = reach(a)
            edge = r > 0.55 * R
            rr = np.where(edge, r * np.interp(f, [0, 0.25, 1], [0.86, 1.0, 1.0]), r)
            return rr, np.where(y < 0, y * f, y)

        def paint(s):
            c = shade(s.fill(tone_), 0.06 * noise(s.p, 14, 1))
            return lay(c, lit, 0.5 * ease(0.2, 0.7, noise(s.p, 12, 4)) * ease(0.5, 1, s.n[:, 1]))

        m.lathe([(R * 1.0, -drop), (R * 1.05, -drop * 0.94), (R * 1.058, -drop * 0.72), (R * 1.04, -drop * 0.3), (R * 1.03, 0.001), (R * 0.985, 0.007), (R * 0.8, 0.0085), (R * 0.45, 0.0078), (0, 0.0078)], 84, paint, shape=shape, crease=88)

    if state == "syrup":
        pour("a4571a", "e79a3a")
        with m.at((0.012, 0.006, -0.01), spin(20)):
            m.slab((0, 0, 0), (0.07, 0.024, 0.062), lambda s: lay(shade(s.fill("f9e08a"), 0.03 * noise(s.p, 16, 1)), "fff6c8", 0.6 * ease(0.01, 0.002, s.edge)), r=0.014, b=0.008, seg=3, soft=2)
    elif state == "chocolate":
        pour("4e2a1a", "8a5638", 5)
        p = m.part()
        disc(p, 0.034, 0.014, lambda s: ramp(s.r / 0.034, (0, "e9cf8a"), (0.4, "f8ecc0"), (1, "f1dc98")), n=14, mat="satin")
        for i in range(5):
            a, r = i * tau / 4, 0.055 if i < 4 else 0
            m.place(p, (r * sin(a), 0.008 + 0.005 * (i == 4), r * cos(a)), spin(i * 50, 8))
    else:
        cream = lambda s: lay(shade(s.fill("fbf4e6"), 0.03 * noise(s.p, 20, 1)), "e6d8c4", 0.5 * ease(0.2, -0.6, s.n[:, 1]))  # noqa: E731
        m.lathe(curve([(0.075, 0), (0.078, 0.012), (0.05, 0.03), (0.024, 0.045), (0, 0.055)], 2), 22, cream, shape=lambda a, r, y: (r * (1 + 0.13 * np.cos(5 * a + y * 70)), y), mat="satin")
        berry, blue = m.part(), m.part()

        def red(s):
            c = ramp(s.y / 0.055, (0, "a5141c"), (0.5, "d5252a"), (1, "e8483a"))
            row = s.y / 0.011
            q = s.a * 8 / tau + 0.5 * (np.round(row) % 2)
            d = np.hypot((q - np.round(q)) * s.r * tau / 8, (row - np.round(row)) * 0.011 * 0.6)
            return lay(c, "fbdc7a", ease(0.003, 0.0014, d))

        berry.lathe(curve([(0, 0), (0.012, 0.004), (0.026, 0.026), (0.028, 0.042), (0.016, 0.056), (0, 0.057)], 2), 13, red)
        blue.lathe([(0, 0), (0.011, 0.002), (0.0185, 0.012), (0.017, 0.021), (0.01, 0.028), (0.0055, 0.029), (0, 0.025)], 10, lambda s: lay(ramp(s.y / 0.03, (0, "27305c"), (0.5, "3f4f8a"), (1, "6f82b8")), "1b2148", ease(0.0078, 0.0055, s.r) * (s.y > 0.015)), crease=70)
        for i in range(4):
            a = i * tau / 4 + 0.4
            m.place(berry, (0.066 * sin(a), 0.03, 0.066 * cos(a)), spin(np.degrees(a), 116))
        m.place(berry, (0, 0.046, 0), spin(30, 14))
        for i in range(8):
            a = i * tau / 8 + 0.1
            r = 0.1 + 0.012 * (i % 2)
            m.place(blue, (r * sin(a), 0.0, r * cos(a)), spin(i * 63, (i % 3 - 1) * 24))
    return m


# Pies


def pastry(state):
    base, lit, dark = {"raw": ("f1dca6", "fbedc6", "d9bd80"), "baked": ("d9973f", "f2c06c", "9c5a20"), "burnt": ("3e2a20", "5f4431", "18110f")}[state]

    def paint(s):
        c = shade(s.fill(base), 0.05 * noise(s.p, 13, 1))
        c = lay(c, lit, 0.55 * ease(0.1, 0.7, noise(s.p, 15, 3)) * ease(-0.2, 0.6, s.n[:, 1]))
        return lay(c, dark, (0.55 if state != "raw" else 0.3) * ease(0.2, 0.65, noise(s.p, 19, 6)))

    return paint


@entry("cook-pie-crust", "Pie crust", FLAT, raw="An uncooked pastry case. It fits the pie dish.", baked="Blind baked until golden.", burnt="Too long in the oven.")
def pie_crust(state):
    m = piece()
    fork = lambda a, r, y: (r * (1 + 0.022 * np.abs(np.cos(14 * a)) * ease(0.17, 0.19, r)), y + 0.006 * np.abs(np.cos(14 * a)) * ease(0.165, 0.185, r))  # noqa: E731
    m.lathe([(0, 0), (0.148, 0), (0.156, 0.006), (0.176, 0.05), (0.2, 0.05), (0.204, 0.057), (0.198, 0.064), (0.172, 0.063), (0.162, 0.054), (0.147, 0.013), (0.138, 0.009), (0, 0.009)], 56, pastry(state), shape=fork, crease=60)
    m.socket("top", (0, 0.01, 0))
    return m


@entry("cook-pie-filling", "Pie filling", FLAT, apple="Sliced apple in cinnamon syrup.", cherry="Glossy red cherries.", blueberry="Dark berries in their juice.", beef="Chunks of beef in gravy.", pumpkin="Smooth spiced pumpkin.")
def pie_filling(state):
    m = piece(mat="gloss", rough={"gloss": 0.26})
    pool, lit = {"apple": ("c98a38", "efc06a"), "cherry": ("8e1424", "cf3546"), "blueberry": ("2c2450", "5a4f96"), "beef": ("5a3018", "96592c"), "pumpkin": ("c96a1e", "ec9438")}[state]

    def syrup(s):
        c = shade(s.fill(pool), 0.07 * noise(s.p, 14, 1))
        return lay(c, lit, 0.5 * ease(0.15, 0.7, noise(s.p, 11, 4)))

    m.lathe([(0.147, 0.0), (0.163, 0.042), (0.12, 0.046), (0, 0.048)], 30, syrup, mat="gloss")
    rng = Random(2)
    p = m.part()
    if state == "pumpkin":
        t = np.linspace(0, 5.2 * pi, 60)
        r = 0.125 * (1 - t / t[-1]) + 0.004
        m.tube([(q * sin(a), 0.047, q * cos(a)) for a, q in zip(t, r)], 0.009, lambda s: lay(shade(s.fill("d9782a"), 0.05 * noise(s.p, 20, 2)), "f2a44c", 0.5 * ease(0.3, 1, s.n[:, 1])), 5, steps=1, squash=0.6, mat="satin")
        m.socket("top", (0, 0.05, 0))
        return m
    if state in ("cherry", "blueberry"):
        R = 0.0275 if state == "cherry" else 0.02
        skin_ = ("7a1020", "b5202f", "e4555c") if state == "cherry" else ("27305c", "3f4f8a", "6f82b8")
        p.lathe(np.array([(0, -0.95), (0.6, -0.7), (0.98, -0.1), (0.86, 0.55), (0.45, 0.92), (0, 1.0)]) * R, 11, lambda s: ramp(s.y / R * 0.5 + 0.5, (0, skin_[0]), (0.55, skin_[1]), (1, skin_[2])), crease=80)
        count = 19 if state == "cherry" else 32
    elif state == "apple":
        a = np.linspace(-0.85, 0.85, 6)
        o = np.array([(0.05 * sin(q), 0.05 * cos(q) - 0.03) for q in a] + [(0.022 * sin(q), 0.034 * cos(q) - 0.03) for q in a[::-1]])
        p.prism(o, [(0.002, 0), (0, 0.003), (0, 0.011), (0.002, 0.014)], lambda s: lay(shade(s.fill("f0d089"), 0.05 * noise(s.p, 26, 1)), "c98a3c", 0.5 * ease(0.1, 0.6, noise(s.p, 30, 3))))
        count = 20
    else:
        from cook_shapes import chunk

        chunk(p, (0.044, 0.034, 0.038), lambda s: lay(shade(s.fill("7a4426"), 0.1 * noise(s.p, 26, 1)), "a86a3c", 0.4 * ease(0.1, 0.6, noise(s.p, 30, 3))), b=0.008)
        for q in p.patches:
            q.mat = "satin"
        count = 15
    for i in range(count):
        q = (i + 0.5) / count
        a, r = i * 2.39996, 0.133 * q**0.5
        flat = state == "apple"
        m.place(p, (r * sin(a), 0.044 + (0.002 * (i % 4) if flat else 0.004), r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-16, 16) if flat else rng.uniform(-40, 40), rng.uniform(-16, 16)))
    m.socket("top", (0, 0.05, 0))
    return m


@entry("cook-pie-lid", "Pie lid", FLAT, raw="A woven pastry lattice, uncooked.", baked="Golden and glazed.", burnt="Blackened.", solid="A plain baked lid with steam slots.")
def pie_lid(state):
    m = piece(mat="satin")
    paint = pastry("baked" if state == "solid" else state)
    if state == "solid":

        def slots(s):
            c = paint(s)
            for i in range(4):
                a = i * pi / 2 + 0.4
                u, v = s.x * cos(a) - s.z * sin(a), s.x * sin(a) + s.z * cos(a)
                d = np.maximum(np.abs(u) / 0.009, np.abs(v - 0.06) / 0.03)
                c = lay(c, "f6cf82", 0.7 * ease(1.7, 1.2, d))
                c = lay(c, "5a2f14", ease(1.1, 0.8, d))
            return c

        fork = lambda a, r, y: (r * (1 + 0.02 * np.abs(np.cos(14 * a)) * ease(0.17, 0.19, r)), y)  # noqa: E731
        m.lathe(curve([(0.198, 0.0), (0.203, 0.006), (0.19, 0.014), (0.16, 0.02), (0.1, 0.034), (0, 0.04)], 2), 56, slots, shape=fork)
        return m
    w, gap, R = 0.036, 0.062, 0.178
    for layer in (0, 1):
        for i in range(-2, 3):
            off = i * gap
            half = (R * R - off * off) ** 0.5
            t = np.linspace(-half, half, 13)
            weave = 0.0052 * np.cos(pi * t / gap + pi * (i + layer))
            rows = []
            for u, h in zip(t, weave):
                y = 0.014 + h - 0.011 * ease(half * 0.86, half, abs(u))
                ring = [(-w / 2, -0.003), (w / 2, -0.003), (w / 2, 0.003), (w * 0.3, 0.0062), (-w * 0.3, 0.0062), (-w / 2, 0.003)]
                rows.append([(off + a, y + b, u) if layer == 0 else (u, y + b, off - a) for a, b in ring])
            m.loft(rows, paint, crease=55)
    a = np.linspace(0, tau, 45)[:-1]
    m.tube([(0.187 * sin(q), 0.008, 0.187 * cos(q)) for q in a], [0.0145 + 0.0025 * (i % 2) for i in range(44)], paint, 7, closed=True, squash=0.7, crease=80)
    return m


# Cakes


FROST = {"vanilla": ("fbf1da", "fffaf0", "e3cfa8"), "chocolate": ("5a3322", "8a5638", "3a2016"), "strawberry": ("f4a9b4", "fcd3d8", "d97c8c"), "mint": ("a9dcc0", "d5f2e0", "74b796")}


@entry("cook-sponge", "Sponge cake", (24, 32), raw="Smooth batter. Pour it into the cake tin.", baked="One golden layer, turned out of the tin.", burnt="Cracked and black.")
def sponge(state):
    m = piece(mat="satin" if state == "raw" else "matt")
    if state == "raw":

        def wave(s):
            c = shade(s.fill("f6dc9a"), 0.04 * noise(s.p, 10, 1))
            swirl = np.sin(s.r * 150 + s.a * 1.0 + 0.8 * noise(s.p, 8, 3))
            return lay(lay(c, "fdeec2", 0.6 * ease(0.4, 1, swirl)), "e0bc6c", 0.5 * ease(-0.5, -1, swirl))

        m.lathe([(0, 0), (CAKE, 0), (CAKE + 0.002, 0.004), (CAKE + 0.002, 0.036), (CAKE - 0.004, 0.04), (0.1, 0.042), (0, 0.043)], 34, wave, mat="gloss")
        return m
    base, top_, rim = {"baked": ("eebf66", "cc8232", "f7dda0"), "burnt": ("4a3224", "241a17", "6a4a34")}[state]

    def paint(s):
        side = np.abs(s.m[:, 1]) < 0.6
        c = np.where(side[:, None], crumb(s, base, tone(base, -0.25), 40, 0.6), shade(s.fill(top_), 0.06 * noise(s.p, 12, 1)))
        c = lay(c, rim, 0.4 * ease(0.2, 0.7, noise(s.p, 14, 4)) * ~side)
        if state == "burnt":
            c = lay(c, "0f0b0a", 0.9 * ease(0.03, 0.008, np.abs(noise(s.p, 7, 8, 2))) * ~side)
        return lay(c, top_, side * ease(0.054, 0.066, s.y))

    m.lathe([(0, 0), (CAKE - 0.004, 0), (CAKE, 0.005), (CAKE, 0.058), (CAKE - 0.008, 0.067), (0.1, 0.071), (0, 0.073)], 36, paint)
    m.socket("top", (0, 0.07, 0))
    return m


def frosting(kind):
    base, lit, dark = FROST[kind]

    def paint(s):
        c = shade(s.fill(base), 0.03 * noise(s.p, 12, 1))
        lift = np.sin(s.a * 9 + s.y * 40)
        side = np.abs(s.m[:, 1]) < 0.7
        c = lay(c, lit, 0.5 * ease(0.3, 1, np.where(side, lift, np.sin(s.r * 120 + s.a * 2))))
        return lay(c, dark, 0.4 * ease(-0.4, -1, np.where(side, lift, np.sin(s.r * 120 + s.a * 2))))

    return paint


@entry("cook-frosting", "Cake frosting", (24, 30), vanilla="Swirled over the top of a sponge and dripping down its side. Fits any layer.", chocolate="Glossy chocolate.", strawberry="Pink, with a fluted rim.", mint="Pale green.")
def frosting_cap(kind):
    m = piece(mat="satin")
    rng = Random(3)
    drip = [(i * tau / 13 + rng.uniform(-0.1, 0.1), rng.uniform(0.35, 1.0)) for i in range(13)]
    reach = lambda a: np.clip(sum(k * np.exp(-(((np.remainder(a - c + pi, tau) - pi) / 0.13) ** 2)) for c, k in drip), 0, 1)  # noqa: E731
    R = CAKE
    m.lathe([(R + 0.004, 0.0), (R + 0.012, 0.004), (R + 0.0115, 0.016), (R + 0.003, 0.025), (R - 0.03, 0.022), (0.06, 0.021), (0, 0.021)], 66, frosting(kind), shape=lambda a, r, y: (r, np.where(y < 0.005, y - 0.012 - 0.036 * reach(a), y)), crease=80)
    p = m.part()
    swirl = lambda a, r, y: (r * (1 + 0.2 * np.cos(6 * a + y * 90)), y)  # noqa: E731
    p.lathe(curve([(0.028, 0), (0.03, 0.01), (0.021, 0.024), (0.009, 0.036), (0, 0.041)], 2), 18, frosting(kind), shape=swirl, crease=75)
    for i in range(8):
        a = i * tau / 8
        m.place(p, (0.124 * sin(a), 0.019, 0.124 * cos(a)), spin(np.degrees(a)))
    m.socket("top", (0, 0.022, 0))
    return m


@entry("cook-cake-topper", "Cake toppers", (24, 28), cherries="A ring of cherries with their stalks.", strawberries="Halved strawberries, points inward.", candles="Five lit birthday candles.")
def cake_topper(state):
    m = piece(mat="gloss", rough={"gloss": 0.24})
    p = m.part()
    if state == "cherries":
        p.lathe(np.array([(0, -0.9), (0.55, -0.75), (0.98, -0.1), (0.9, 0.5), (0.5, 0.85), (0.2, 0.84), (0, 0.72)]) * 0.026, 14, lambda s: lay(ramp(s.y / 0.026 * 0.5 + 0.5, (0, "7a1020"), (0.5, "bd1f30"), (1, "dd4450")), "fbd0c8", 0.7 * ease(0.007, 0.003, np.hypot(s.x + 0.012, s.y - 0.012)) * (s.z > 0)), crease=80)
        p.tube([(0, 0.018, 0), (0.004, 0.045, 0.0), (0.016, 0.068, 0.004)], [0.003, 0.0026, 0.0036], "7d8f3a", 5)
        for i in range(8):
            a = i * tau / 8
            m.place(p, (0.124 * sin(a), 0.052, 0.124 * cos(a)), spin(np.degrees(a) + 40 * (i % 3)))
    elif state == "strawberries":

        def face(s):
            c = ramp(np.hypot(s.x, (s.z - 0.004) * 0.8), (0, "fdeadd"), (0.012, "fbd3c0"), (0.022, "ee7566"), (0.03, "cf2430"))
            return c

        o = np.array([(0, 0.044), (0.016, 0.03), (0.028, 0.006), (0.03, -0.016), (0.018, -0.03), (0, -0.026)])
        o = np.vstack((o, o[-2:0:-1] * (-1, 1)))
        p.prism(o, [(0, 0), (0.001, 0.004), (0.004, 0.012), (0.012, 0.02)], lambda s: np.where((s.m[:, 1] < -0.6)[:, None], face(s), lay(s.fill("cf2430"), "fbdc7a", ease(0.5, 0.75, noise(s.p, 90, 2, 1)))))
        for i in range(8):
            a = i * tau / 8
            m.place(p, (0.104 * sin(a), 0.026, 0.104 * cos(a)), spin(np.degrees(a) + 180) @ spin(roll=180) @ spin(pitch=-14))
    else:
        from cook_shapes import flame, flicker

        tones = ("e2574c", "3f8fb5", "f2b33a", "6fae5a", "b46fb0")
        for i in range(5):
            a, r = i * tau / 5, 0.07
            at = V(r * sin(a), 0, r * cos(a))
            m.lathe([(0.0085, 0), (0.0085, 0.092), (0.006, 0.096), (0, 0.095)], 9, lambda s, i=i: lay(s.fill("fbf3e2"), tones[i], ease(0.4, 0.55, np.abs(((s.y / 0.022 + s.a / tau) % 1) - 0.5) * 2)), at=at)
            m.tube([at + Y * 0.092, at + Y * 0.107], 0.0016, "2b2a35", 4, ends=(False, False))
        tracks = {}
        for i in range(5):
            a, r = i * tau / 5, 0.07
            with m.joint(f"Flame {i + 1}", (r * sin(a), 0.1, r * cos(a))):
                flame(m, 0.036, 0.0095, at=(r * sin(a), 0.1, r * cos(a)), n=7)
            tracks.update(flicker(f"Flame {i + 1}", 1.6, 10, i))
        m.clip("Flicker", tracks)
    return m


@entry("cook-cake-slice", "Slice of cake", (38, 26), vanilla="Two layers of sponge with jam and vanilla frosting.", chocolate="Dark sponge and chocolate frosting.", strawberry="Pink frosting with a berry on top.")
def cake_slice(kind):
    m = piece(mat="satin")
    half, H, R = pi / 7, 0.15, 0.2
    cake, pore = ("f3cf80", "d9a552") if kind != "chocolate" else ("6b3d28", "482616")
    ice = frosting(kind)
    jam = {"vanilla": "c32c3a", "chocolate": "8a5638", "strawberry": "fbeedc"}[kind]

    def inside(s):
        y = s.w[:, 1]
        c = crumb(s, cake, pore, 40, 0.6)
        c = lay(c, FROST[kind][0], ease(0.006, 0.004, np.abs(y - 0.072)))
        c = lay(c, jam, ease(0.0055, 0.004, np.abs(y - 0.0655)))
        r = np.hypot(s.w[:, 0], s.w[:, 2] - 0.1)
        return lay(c, shade(s.fill(FROST[kind][0]), 0.02 * noise(s.p, 14, 1)), np.maximum(ease(0.132, 0.136, y), ease(R - 0.016, R - 0.012, r)))

    with m.at((0, 0, 0.1), spin(yaw=180)):
        a = np.linspace(-half, half, 9)
        # Built with the point at the origin, then turned to face +Z.
        m.grid(np.array([[(r * sin(q), y, r * cos(q)) for q in a] for r, y in ((R - 0.004, 0), (R, 0.004), (R, H - 0.01), (R - 0.01, H))]), ice)
        m.grid(np.array([[(r * sin(q), H, r * cos(q)) for q in a] for r in (R - 0.01, R * 0.5, 0.0)]), ice, planar=True)
        for s in (-1, 1):
            m.grid(np.array([[(r * sin(s * half), y, r * cos(half)) for r in (0, R * 0.5, R - 0.002)] for y in (0, H * 0.5, H)]), inside, flip=s > 0)
        p = m.part()
        p.lathe(curve([(0.03, 0), (0.032, 0.011), (0.022, 0.026), (0.009, 0.039), (0, 0.044)], 2), 18, ice, shape=lambda q, r, y: (r * (1 + 0.2 * np.cos(6 * q + y * 90)), y), crease=75)
        m.place(p, (0, H - 0.002, 0.158))
        if kind == "strawberry":

            def red(s):
                c = ramp(s.y / 0.06, (0, "a5141c"), (0.5, "d5252a"), (1, "e8483a"))
                return lay(c, "fbdc7a", ease(0.55, 0.75, noise(s.p, 80, 3, 1)))

            m.lathe(curve([(0, 0), (0.024, 0.006), (0.03, 0.022), (0.018, 0.048), (0, 0.062)], 2), 14, red, at=(0, H + 0.022, 0.158), mat="gloss")
        else:
            m.lathe(np.array([(0, -0.9), (0.55, -0.75), (0.98, -0.1), (0.9, 0.5), (0.5, 0.85), (0.2, 0.84), (0, 0.72)]) * 0.024, 13, lambda s: ramp(s.y / 0.024 * 0.5 + 0.5, (0, "7a1020"), (0.5, "bd1f30"), (1, "dd4450")), at=(0, H + 0.052, 0.158), mat="gloss", crease=80)
    return m


# Small bakes


@entry("cook-cookie", "Cookies", FLAT, raw="Three spoonfuls of dough with chocolate chips.", baked="Soft golden cookies.", burnt="Hard and black.")
def cookie(state):
    m = piece()
    base, lit, dark = {"raw": ("eed3a0", "f8e6c0", "d6b47c"), "baked": ("d4964a", "eab96e", "a4662a"), "burnt": ("3a2920", "5a4232", "1b1412")}[state]
    p = m.part()
    R, H = (0.058, 0.044) if state == "raw" else (0.082, 0.024)

    def paint(s):
        c = lay(shade(s.fill(base), 0.06 * noise(s.p, 18, 1)), lit, 0.5 * ease(0.1, 0.6, noise(s.p, 26, 3)))
        return lay(c, dark, 0.7 * ease(R * 0.8, R, s.r) + 0.4 * ease(0.03, 0.01, np.abs(noise(s.p, 22, 6))) * (state != "raw"))

    p.lathe(np.array([(0, 0), (0.84, 0), (0.98, 0.18), (1, 0.42), (0.9, 0.72), (0.66, 0.9), (0.3, 1), (0, 1)]) * (R, H), 22, paint, shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(3 * a) + 0.02 * np.cos(7 * a)), y + 0.0015 * np.cos(5 * a + r * 90)))
    chip = lambda s: lay(s.fill("4a2818"), "8a5a3c", 0.6 * ease(0.3, 1, s.n[:, 1]))  # noqa: E731
    for i in range(7):
        a, r = i * 2.39996, R * 0.74 * ((i + 0.3) / 7) ** 0.5
        p.lathe([(0.011, -0.004), (0.01, 0.003), (0.005, 0.008), (0, 0.009)], 7, chip, at=(r * sin(a), H * (1.0 - 0.3 * (r / R) ** 2), r * cos(a)), R=spin(i * 50, 10 * sin(i)), crease=80, density=0.8)
    for i in range(3):
        a = i * tau / 3 + 0.3
        d = 0.095 if state != "raw" else 0.08
        m.place(p, (d * sin(a), 0, d * cos(a)), spin(i * 110))
    return m


@entry("cook-doughnut", "Doughnut", (24, 38), raw="A pale ring of dough.", plain="Fried, with a pale waistline.", pink="Pink icing and sprinkles.", chocolate="Chocolate icing.")
def doughnut(state):
    m = piece(mat="satin")
    base, lit = ("f3dfb2", "fdf0cf") if state == "raw" else ("c67b32", "eab264")

    def paint(s):
        c = shade(s.fill(base), 0.06 * noise(s.p, 13, 1))
        c = lay(c, lit, 0.4 * ease(0.2, 0.7, noise(s.p, 16, 3)))
        if state != "raw":
            c = lay(c, "f5d596", 0.9 * ease(0.011, 0.004, np.abs(s.y - 0.046 - 0.003 * noise(s.p, 14, 4))) * (s.r > 0.1))
        return c

    m.lathe(np.array([(0.094 + 0.052 * sin(q), 0.046 - 0.045 * cos(q)) for q in np.linspace(0, tau, 14)]), 30, paint, crease=80)
    if state in ("pink", "chocolate"):
        ice, shine = {"pink": ("f08aa4", "fcc3cf"), "chocolate": ("55301f", "8f5e40")}[state]
        wavy = lambda a: 0.35 * np.sin(5 * a) + 0.2 * np.sin(9 * a + 1)  # noqa: E731
        q = np.linspace(-1.55, 1.55, 11)

        def shape(a, r, y):
            k = q[:, None] * (1 + 0.16 * wavy(a) * np.abs(q[:, None]) / 1.55)
            return 0.094 + 0.0555 * np.sin(k), 0.0465 + 0.0495 * np.cos(k)

        m.lathe(np.array([(0.094 + 0.055 * sin(k), 0.046 + 0.048 * cos(k)) for k in q])[::-1], 44, lambda s: lay(shade(s.fill(ice), 0.03 * noise(s.p, 14, 1)), shine, 0.6 * ease(0.2, 0.8, noise(s.p, 12, 5)) * ease(0.6, 1, s.n[:, 1])), shape=lambda a, r, y: tuple(g[::-1] for g in shape(a, r, y)), mat="gloss", crease=80)
        p = m.part()
        p.lathe([(0, -0.0085), (0.0034, -0.0075), (0.0034, 0.0075), (0, 0.0085)], 5, "ffffff", R=spin(roll=90), crease=80)
        tones = ("fff3c8", "7fd0d8", "ffd24a", "ff6f61", "9bd46a") if state == "pink" else ("fbe8c8", "f2b33a", "e2705c")
        rng = Random(5)
        for i in range(30):
            a, k = i * 2.39996, rng.uniform(-0.85, 0.85)
            at = V((0.094 + 0.057 * sin(k)) * sin(a), 0.046 + 0.0515 * cos(k), (0.094 + 0.057 * sin(k)) * cos(a))
            n = unit(V(sin(k) * sin(a), cos(k), sin(k) * cos(a)))
            R = np.column_stack((unit(np.cross(n, V(cos(rng.uniform(0, 6)), 0.2, sin(rng.uniform(0, 6))))), n, np.zeros(3)))
            R[:, 2] = np.cross(R[:, 0], R[:, 1])
            m.place(p, at, R, tint=tones[i % len(tones)])
    return m


@entry("cook-croissant", "Croissant", (18, 38), raw="Rolled and proved.", baked="Flaky and golden, with ridged layers.", burnt="Dark at every edge.")
def croissant(state):
    m = piece(mat="satin")
    base, lit, dark = {"raw": ("f3dda6", "fdf0ca", "ddbf82"), "baked": ("cc8634", "f3bf6a", "8e4f1c"), "burnt": ("3a281e", "5c4431", "191210")}[state]
    n, k = 15, 41
    t = np.linspace(-1, 1, k)
    ridge = 0.5 + 0.5 * np.cos(t * pi * 5.5)
    r = (0.018 + 0.048 * np.clip(1 - np.abs(t) ** 1.7, 0, 1)) * (0.86 + 0.14 * ridge**0.6)
    path = np.array([(0.165 * sin(1.35 * q), 0.055, 0.075 - 0.15 * cos(1.35 * q)) for q in t])

    def paint(s):
        v = s.v * 2 - 1
        q = 0.5 + 0.5 * np.cos(v * pi * 5.5)
        c = shade(s.fill(base), 0.06 * noise(s.p, 14, 1))
        c = lay(c, lit, 0.6 * ease(0.55, 1, q) * ease(-0.3, 0.6, s.n[:, 1]))
        c = lay(c, dark, 0.7 * ease(0.35, 0.02, q) + 0.3 * ease(0.2, 0.7, noise(s.p, (26, 40, 26), 5)))
        return lay(c, dark, 0.45 * ease(-0.3, -0.9, s.n[:, 1]))

    with m.resting():
        m.tube([(x, y * (0.6 + 0.4 * (1 - abs(q) ** 2)), z) for (x, y, z), q in zip(path, t)], r, paint, n, steps=1, squash=0.86, crease=80, density=1.1)
    return m


@entry("cook-waffle", "Waffle", FLAT, baked="A round waffle with deep pockets.", burnt="Left in the iron.")
def waffle(state):
    m = piece()
    base, lit, dark = ("dc9a44", "f6cb7e", "a2602a") if state == "baked" else ("3b2a20", "5f4633", "17110f")
    g = 0.044

    def paint(s):
        top = np.abs(s.m[:, 1]) > 0.5
        c = shade(s.fill(base), 0.06 * noise(s.p, 14, 1))
        well = ease(0.72, 0.58, np.maximum(np.abs((s.x / g) % 1 - 0.5), np.abs((s.z / g) % 1 - 0.5)) * 2) * (s.r < 0.142)
        c = lay(c, dark, 0.85 * well * top)
        c = lay(c, tone(dark, 0.35), 0.6 * well * ease(0.2, 0.5, ((s.z / g) % 1)) * top)
        return lay(c, lit, 0.55 * (1 - well) * top * ease(-0.2, 0.5, noise(s.p, 16, 3)))

    def dimple(a, r, y):
        return r * (1 + 0.012 * np.cos(4 * a)), y

    m.lathe([(0, 0), (0.148, 0), (0.156, 0.007), (0.156, 0.025), (0.148, 0.032), (0, 0.032)], 36, paint, shape=dimple)
    m.socket("top", (0, 0.032, 0))
    return m


__all__ = ["X", "bun_whole", "heap", "inset", "leaf", "rgb"]

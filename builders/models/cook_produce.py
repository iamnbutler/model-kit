"""Fruit and vegetables, whole and cut. Everything rests on Y = 0 around its own centre.

A sliced state is one flat layer about 0.3 m across. Its `top` socket marks where
the next layer of a burger or sandwich goes. Chopped states are loose heaps.
"""

from cook import entry
from cook_shapes import (
    Random,
    V,
    chunk,
    cos,
    curve,
    cut,
    disc,
    ease,
    fan,
    heap,
    lay,
    leaf,
    leafy,
    noise,
    np,
    pi,
    ramp,
    rgb,
    rot,
    ruffle,
    shade,
    sin,
    skin,
    spin,
    tau,
    tone,
    unit,
    wedge,
)
from handpaint import Piece, lobed

ON_SIDE = spin(roll=-90)  # turns +Y to +X


def piece(sheet=256, **kw):
    kw.setdefault("mat", "satin")
    kw.setdefault("ao", 0.03)
    return Piece(sheet, **kw)


def stalk(m, at, bend, r, c="6f8f35", n=6, end=None):
    a = V(*at)
    m.tube([a, a + V(*bend) * 0.5 + V(0, 0.006, 0), a + V(*bend)], [r * 1.15, r * 0.85, r * 1.15], lambda s: lay(shade(s.fill(c), 0.12 * noise(s.p, 60, 1)), end or tone(c, 0.35), ease(0.75, 1, s.v)), n, density=1.3)


# Tomato


def tomato_skin(s):
    c = ramp(s.y / 0.16, (0, "8f1a1c"), (0.25, "c4261f"), (0.62, "da3626"), (0.95, "e54a2c"))
    c = shade(c, 0.05 * noise(s.p, 11, 1))
    c = lay(c, "ef8a3a", 0.6 * ease(0.058, 0.02, s.r) * (s.y > 0.08))
    return lay(c, "ff8d68", 0.3 * ease(0.25, 0.8, noise(s.p, 8, 3)) * ease(0.05, 0.1, s.y))


def tomato_whole(m, n=30, rows=2, stem=True):
    m.lathe(
        curve([(0, 0.007), (0.03, 0.001), (0.063, 0.008), (0.091, 0.042), (0.1, 0.082), (0.09, 0.124), (0.064, 0.15), (0.034, 0.157), (0.012, 0.149), (0, 0.146)], rows),
        n,
        tomato_skin,
        mat="gloss",
        shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(5 * a + 0.6) * ease(0.02, 0.12, y)), y - 0.005 * np.cos(5 * a + 0.6) * ease(0.1, 0.15, y)),
    )
    if stem:
        for i in range(5):
            leaf(m, 0.066, 0.024, leafy("3f6a22", "5d8f2e", "9cc257", 0.066, 0.024, 1), curl=0.35, cup=0.15, tip=0.7, rows=4, cols=2, at=(0, 0.151, 0), R=spin(i * 72 + 12, -12 - 9 * (i % 2)))
        stalk(m, (0, 0.146, 0), (0.012, 0.036, 0.004), 0.0062)


def tomato_face(R, seed=0):
    def paint(s):
        r, a = s.r / R, s.a
        c = ramp(r, (0, "f3ab86"), (0.2, "ee7d59"), (0.5, "e55a3d"), (0.84, "de4630"), (0.92, "c62a20"), (1.0, "a91d1a"))
        q = (5 * a + seed) / tau
        f = q - np.round(q)
        jelly = ease(0.4, 0.26, np.abs(f)) * ease(0.3, 0.4, r) * ease(0.84, 0.76, r)
        c = lay(c, "f49a4c", 0.75 * jelly)
        for side, at in ((-0.13, 0.52), (0.13, 0.52), (0.0, 0.68), (-0.2, 0.7), (0.2, 0.7)):
            d = np.hypot((f - side) * r * R * tau / 5, (r - at) * R * 0.7)
            c = lay(c, "fbe6b0", 0.95 * ease(0.0058, 0.003, d))
        flat = np.abs(s.m[:, 1]) > 0.5
        return np.where(flat[:, None], shade(c, 0.05 * noise(s.p, 40, seed)), tomato_skin(s))

    return paint


@entry("cook-tomato", "Tomato", (24, 28), views={"sliced": (24, 50)}, whole="A ribbed red tomato with its green star.", sliced="Three overlapping slices, one layer of a burger.", chopped="A loose heap of diced tomato for salads, soups and sauces.")
def tomato(state):
    m = piece(mat="gloss", rough={"gloss": 0.34})
    if state == "whole":
        tomato_whole(m)
    elif state == "sliced":
        p = m.part()
        disc(p, 0.088, 0.016, tomato_face(0.088), n=24)
        fan(m, p, 3, 0.064, lift=0.003, lean=5, seed=3, turn=0.4)
        m.socket("top", (0, 0.023, 0))
    else:
        bits = []
        for k in range(3):
            p = m.part()
            chunk(p, (0.044, 0.03, 0.036), lambda s: lay(shade(s.fill("e8593c"), 0.12 * noise(s.p, 45, k)), "f6a659", ease(0.2, 0.7, noise(s.p, 36, k + 3))), "c4261f")
            bits.append(p)
        heap(m, bits, 34, 0.13, 0.075, seed=4, under="d24a30", size=0.036)
    return m


# Lettuce


def lettuce_leaf(s, R=0.17):
    r = np.clip(s.r / R, 0, 1.1)
    c = ramp(r, (0, "f1f0bd"), (0.28, "cfe07f"), (0.6, "93c244"), (0.88, "6fa733"), (1.05, "4f8a28"))
    c = shade(c, 0.07 * noise(s.p, 22, 2))
    v = np.abs(((s.a * 9 / tau + 0.12 * noise(s.p, 9, 4)) % 1) - 0.5)
    return lay(c, "eef3b8", 0.5 * ease(0.40, 0.5, v) * ease(0.95, 0.35, r))


def lettuce_whole(m, leaves=11, n=16, cols=8):
    m.lathe(curve([(0, 0.02), (0.07, 0.03), (0.12, 0.085), (0.122, 0.145), (0.088, 0.206), (0.034, 0.232), (0, 0.234)], 2), n, skin("8fb94a", "b9d56a", "d9e88f", 0.23, freq=9))

    def paint(s):
        v = s.v
        c = ramp(v, (0, "eef0c4"), (0.3, "c6dd7c"), (0.65, "8cc043"), (1, "5f9c2e"))
        c = shade(c, 0.08 * noise(s.p, 16, 1))
        u = np.abs(s.u - 0.5) * 2
        rib = np.abs(((v * 5 - u * 1.6) % 1) - 0.5)
        c = lay(c, "e9f1b4", 0.5 * ease(0.42, 0.5, rib) * ease(1, 0.5, u) * (v > 0.1))
        c = lay(c, "f2f4cf", 0.85 * ease(0.12, 0.03, u) * ease(0.95, 0.5, v))
        return lay(c, "a8d455", 0.5 * ease(0.93, 1, v))

    v, u = np.array([0.02, 0.18, 0.36, 0.54, 0.7, 0.82, 0.91, 0.97, 1.0])[:, None], np.linspace(-1, 1, cols + 1)[None]
    # Broad round leaves: three folded over the heart, then two rings around it.
    for i in range(leaves):
        ring = 0 if i < 3 else 1 if i < 7 else 2
        th = v * pi * (0.93, 0.76, 0.6)[ring]
        wide = np.sqrt(np.clip(1 - (np.clip(v - 0.6, 0, 1) / 0.4) ** 3, 0.004, 1)) * (0.35 + 0.65 * ease(0, 0.4, v))
        az = i * (tau / 3, tau / 4, tau / 4)[ring] + (0, 0.5, 1.2)[ring] + u * wide * (1.15, 1.0, 0.95)[ring]
        frill = 0.013 * np.sin(u * 9 + i * 1.7 + 6 * v) * np.clip(np.abs(u) ** 2 * ease(0.2, 0.6, v) + ease(0.8, 1, v), 0, 1)
        r = 0.124 + 0.011 * ring + 0.004 * (i % 2) + (0.0, 0.028, 0.055)[ring] * v**5 + frill
        P = np.stack((r * np.sin(th) * np.sin(az), np.broadcast_to(0.126 - r * np.cos(th), az.shape), r * np.sin(th) * np.cos(az)), -1)
        P[..., 1] = np.maximum(P[..., 1], 0.0)
        m.sheet_of(P, paint, crease=80)


def ribbons(m, count, R, H, tones, *, size=(0.075, 0.017), seed=0, under=None):
    """Shredded leaf: short curling strips over a mound."""
    parts = []
    for k, (lo, hi) in enumerate(tones):
        p = m.part()
        t = np.linspace(0, 1, 7)
        path = np.column_stack((size[0] * (t - 0.5), 0.017 * np.sin(pi * t * (1.2 + 0.5 * k)), 0.016 * np.sin(2.6 * t + k)))
        P = np.stack([path + V(0, 0.003 * j, (j - 0.5) * size[1]) for j in range(2)], 1)
        p.grid(P, lambda s, lo=lo, hi=hi: shade(ramp(s.v, (0, lo), (1, hi)), 0.1 * noise(s.p, 50, 2)), mat="leaf")
        parts.append(p)
    heap(m, parts, count, R, H, seed=seed, under=under, tumble=40, size=0.02, scale=(0.8, 1.25))


@entry("cook-lettuce", "Lettuce", (24, 30), views={"leaf": (24, 50)}, whole="A round head of lettuce wrapped in frilled leaves.", leaf="One frilled leaf that drapes over the edge of a bun.", shredded="A heap of cut leaves for a salad bowl.")
def lettuce(state):
    m = piece(ao=0.05)
    if state == "whole":
        lettuce_whole(m)
    elif state == "leaf":
        ruffle(m, 0.182, lettuce_leaf, depth=0.024, waves=8, y=0.008, seed=2, droop=0.014)
        m.socket("top", (0, 0.012, 0))
    else:
        ribbons(m, 62, 0.135, 0.08, [("dbe88f", "7fb53b"), ("a8cf57", "5d9a2d"), ("eef0b4", "a5cd55")], seed=5, under="7fae3e", size=(0.085, 0.022))
    return m


# Onion


def onion_skin(s):
    c = ramp(s.y / 0.17, (0, "531a3a"), (0.3, "74264e"), (0.7, "8c3a63"), (1, "a35f7c"))
    fine = np.sin(s.a * 34 + 1.2 * noise(s.p, 14, 2))
    c = shade(c, 0.05 * fine)
    c = lay(c, "d98fae", 0.4 * ease(0.75, 1, np.sin(s.a * 11 + noise(s.p, 6, 5))) * ease(0.02, 0.06, s.y))
    c = lay(c, "d2a878", 0.95 * ease(0.152, 0.172, s.y))
    return lay(c, "c9a57c", 0.8 * ease(0.03, 0.012, s.r) * (s.y < 0.03))


def onion_whole(m, n=26, rows=2):
    m.lathe(curve([(0, 0.003), (0.018, 0), (0.052, 0.012), (0.085, 0.048), (0.095, 0.085), (0.082, 0.123), (0.05, 0.148), (0.024, 0.162), (0.013, 0.182), (0.015, 0.2), (0, 0.204)], rows), n, onion_skin, shape=lambda a, r, y: (r * (1 + 0.012 * np.cos(7 * a)), y))


@entry("cook-onion", "Red onion", (22, 24), views={"sliced": (24, 50), "fried": (24, 50)}, whole="A plump red onion with a papery tip.", sliced="Loose rings, one layer of a burger.", chopped="Diced onion for soups and sauces.", fried="Soft golden rings from the pan.")
def onion(state):
    m = piece()
    if state == "whole":
        onion_whole(m)
    elif state in ("sliced", "fried"):
        hot = state == "fried"
        rng = Random(4)
        for i, r in enumerate((0.078, 0.062, 0.07, 0.05, 0.058, 0.04)):
            w = 0.011

            def paint(s, r=r):
                q = (s.r - (r - w)) / w
                c = ramp(q, (0, "efd9e2" if not hot else "e8b25c"), (0.7, "f7ecee" if not hot else "d8923c"), (0.86, "b8527e" if not hot else "a55f24"), (1, "8f2f5d" if not hot else "7d4018"))
                return shade(c, 0.05 * noise(s.p, 40, 1))

            a = i * 2.1 + 0.4
            d = 0.074 if i < 3 else 0.055
            at = (d * sin(a), 0.001 + 0.0032 * i, d * cos(a))
            m.lathe([(r - w, 0), (r, 0), (r, 0.013), (r - w, 0.013), (r - w, 0)], 22, paint, at=at, R=spin(rng.uniform(0, 360), rng.uniform(-5, 5), rng.uniform(-5, 5)), crease=40, density=1.2)
        m.socket("top", (0, 0.022, 0))
    else:
        bits = []
        for k in range(3):
            p = m.part()
            chunk(p, (0.034, 0.03, 0.03), lambda s: shade(lay(s.fill("f5e9ec"), "d9a9c0", 0.7 * ease(0.2, 0.9, np.sin(s.p[:, 1] * 420))), 0.04 * noise(s.p, 40, k)), "a2406c", b=0.004)
            bits.append(p)
        heap(m, bits, 40, 0.125, 0.07, seed=6, under="dcc0cb", size=0.03)
    return m


# Potato


def potato_whole(m, state="whole", n=22, rows=2, at=(0, 0.068, 0), R=None):
    peeled = state == "peeled"

    def paint(s):
        if peeled:
            c = ramp(s.w[:, 1] / 0.14, (0, "d9b968"), (0.5, "f0d88e"), (1, "f9ebb4"))
            band = np.sin(s.a * 9)
            c = lay(shade(c, 0.05 * band), "fff6d0", 0.4 * ease(0.8, 1, band))
            return shade(c, 0.03 * noise(s.p, 30, 1))
        c = ramp(s.w[:, 1] / 0.14, (0, "8a5a2c"), (0.4, "bd8545"), (1, "d9a862"))
        c = shade(c, 0.09 * noise(s.p, 16, 2, 3))
        c = lay(c, "a87440", 0.5 * ease(0.2, 0.8, noise(s.p, (24, 12, 24), 5)))
        for a, y in ((0.4, 0.03), (1.5, -0.045), (2.3, 0.05), (3.1, -0.01), (4.0, 0.06), (4.6, -0.05), (5.6, -0.02), (5.2, 0.045)):
            d = np.hypot((np.remainder(s.a - a + pi, tau) - pi) * s.r * 0.75, s.y - y)
            c = lay(c, "e6bf82", 0.6 * ease(0.013, 0.009, d))
            c = lay(c, "6f4522", 0.8 * ease(0.0085, 0.004, d))
        return lay(c, "8e6033", 0.5 * ease(0.35, 0.6, noise(s.p, 62, 3)))

    with m.at(at, (np.eye(3) if R is None else R) @ ON_SIDE):
        m.lathe(curve([(0, -0.106), (0.036, -0.1), (0.066, -0.07), (0.079, -0.02), (0.077, 0.03), (0.062, 0.076), (0.032, 0.103), (0, 0.108)], rows), n, paint, shape=lambda a, r, y: (r * (1 + 0.055 * np.cos(2 * a + 0.8) + 0.035 * np.cos(3 * a + 22 * y)) * (0.94 if peeled else 1), y))


@entry("cook-potato", "Potato", (26, 28), whole="A lumpy brown potato lying on its side.", peeled="The same potato with its skin off.")
def potato(state):
    m = piece()
    potato_whole(m, state)
    return m


BATON = {
    "raw": ("f3e2a4", "fbf1c8", "e2c878"),
    "cooked": ("eeb244", "f9cf6c", "c67d26"),
    "burnt": ("5a3a22", "7d5530", "2b1c16"),
}


def chips_pile(m, state, count=38, R=0.125, H=0.07, seed=3, stand=False):
    base, lit, dark = BATON[state]
    parts = []
    for k, long in enumerate((0.1, 0.12, 0.085)):
        p = m.part()

        def paint(s, long=long, k=k):
            c = shade(s.fill(base), 0.07 * noise(s.p, (14, 60, 60), k))
            c = lay(c, dark, (0.75 if state != "raw" else 0.3) * ease(0.40, 0.5, np.abs(s.p[:, 0]) / long) + 0.3 * ease(0.3, 0.8, noise(s.p, 26, k + 2)) * (state != "raw"))
            return lay(c, lit, 0.7 * ease(0.005, 0.001, s.edge))

        p.box((0, -0.0085, 0), (long, 0.017, 0.017), paint, 0.0035)
        parts.append(p)
    rng = Random(seed)
    if not stand:
        m.lathe(curve([(0.62 * R, 0), (0.58 * R, 0.2 * H), (0.34 * R, 0.52 * H), (0, 0.62 * H)], 2), 12, lambda s: shade(lay(s.fill(base), dark, 0.45), 0.2 * np.sin(s.x * 240 + 3 * noise(s.p, 20, 1))), density=0.5, mat="matt")
    for i in range(count):
        q = (i + 0.5) / count
        if stand:
            a, r = i * 2.39996, R * q**0.5
            m.place(parts[i % 3], (r * sin(a), H + rng.uniform(-0.012, 0.02), r * cos(a)), spin(np.degrees(a), 0, 0) @ spin(0, 14 * q, 90 + rng.uniform(-8, 8)))
            continue
        a, r = i * 2.39996, R * 0.8 * q**0.5
        y = 0.0085 + H * (1 - q**1.1)
        t = 0.8 + 0.2 * min(1, y / (0.5 * H))
        # Mostly lying across the slope of the heap, a few pointing down it.
        yaw = np.degrees(a) + (90 if i % 3 else 0) + rng.uniform(-32, 32)
        m.place(parts[i % 3], (r * sin(a), y, r * cos(a)), spin(yaw, rng.uniform(-8, 8), rng.uniform(-13, 13)), rng.uniform(0.92, 1.05), tint=np.full(3, 255 * t * rng.uniform(0.94, 1)))


@entry("cook-chips", "Chips", (26, 34), raw="Cut potato batons, ready for the fryer.", cooked="A golden portion of chips.", burnt="Left in the oil too long.")
def chips(state):
    m = piece()
    chips_pile(m, state)
    return m


# Mushroom


def mushroom_whole(m, n=28):
    def cap(s):
        c = ramp(s.y / 0.19, (0.42, "9a6a42"), (0.6, "c49460"), (0.85, "dcb689"), (1, "ecd2a8"))
        c = lay(c, "a87749", 0.5 * ease(0.15, 0.75, noise(s.p, (17, 9, 17), 3)) * ease(0.19, 0.11, s.y))
        c = lay(c, "f6e4c4", 0.4 * ease(0.3, 0.8, noise(s.p, 13, 6)) * ease(0.12, 0.17, s.y))
        gill = ramp(np.sin(s.a * 40) * 0.5 + 0.5, (0, "5f3d29"), (1, "946a4b"))
        return np.where((s.m[:, 1] < -0.35)[:, None], gill, c)

    m.lathe(np.vstack((curve([(0.028, 0.094), (0.06, 0.078), (0.082, 0.074)], 1), curve([(0.092, 0.08), (0.097, 0.097), (0.09, 0.134), (0.062, 0.168), (0.03, 0.184), (0, 0.188)], 3))), n, cap, shape=lambda a, r, y: (r * (1 + 0.02 * np.cos(3 * a + 1)), y + 0.003 * np.cos(2 * a) * (r > 0.03)))
    m.lathe(curve([(0, 0), (0.03, 0.001), (0.04, 0.014), (0.034, 0.05), (0.033, 0.1)], 2), 16, skin("cdb792", "f1e4ca", "d2b991", 0.1, freq=20))


def mushroom_outline(k=1.0):
    pts = [(0.0, 0.078), (0.016, 0.077), (0.021, 0.066), (0.018, 0.034), (0.021, 0.016), (0.052, 0.02), (0.07, 0.008), (0.071, -0.012), (0.056, -0.044), (0.03, -0.062), (0, -0.068)]
    return np.array(pts + [(-x, z) for x, z in pts[-2:0:-1]]) * k


def mushroom_slice(m, fried=False):
    base, rim, mark = ("f1e3c8", "b98c60", "9a6d48") if not fried else ("cf9a56", "7d4a24", "5c3218")

    def paint(s):
        d = s.edge
        c = shade(s.fill(base), 0.05 * noise(s.p, 34, 2))
        c = lay(c, rim, 0.85 * ease(0.0085, 0.003, d))
        gill = np.abs(np.hypot(s.x, s.z + 0.036) - 0.052)
        c = lay(c, mark, 0.75 * ease(0.005, 0.0015, gill) * (s.z > -0.02) * (np.abs(s.x) > 0.014))
        return lay(c, "7d4a24", (0.55 if fried else 0) * ease(0.1, 0.7, noise(s.p, 16, 5)))

    from handpaint import inset
    from shapely import LinearRing, distance, points

    o = mushroom_outline()
    ring = LinearRing(o)
    m.prism(o, [(0.002, 0), (0, 0.003), (0, 0.011), (0.002, 0.014)], paint, edge=lambda p: distance(points(p[:, 0], p[:, 2]), ring))
    return inset


@entry("cook-mushroom", "Mushroom", (24, 18), views={"sliced": (24, 50), "fried": (24, 50)}, whole="A fat brown-capped mushroom.", sliced="Four slices in one overlapping layer.", fried="The same slices, browned in butter.")
def mushroom(state):
    m = piece()
    if state == "whole":
        mushroom_whole(m)
    else:
        p = m.part()
        mushroom_slice(p, state == "fried")
        for i, (x, z, yaw) in enumerate(((-0.066, -0.06, 12), (0.066, -0.054, -14), (-0.062, 0.062, -10), (0.07, 0.066, 16))):
            m.place(p, (x, 0.001 + 0.003 * i, z), spin(yaw, 2, -2 if x > 0 else 2), 0.98)
        m.socket("top", (0, 0.02, 0))
    return m


# Roots and long vegetables


def carrot_whole(m, n=18, rows=2, tops=True):
    def paint(s):
        c = ramp(s.y / 0.24, (0, "c95a17"), (0.4, "e8741f"), (1, "ef8a2d"))
        ring = np.sin(s.y * 230 + 2.4 * noise(s.p, 12, 1) + np.sin(s.a) * 2)
        c = lay(c, "b04a10", 0.5 * ease(0.86, 1, ring) * ease(-0.2, 0.4, noise(s.p, 18, 4)))
        c = lay(c, "ffae5c", 0.3 * ease(0.2, 0.9, noise(s.p, (9, 3, 9), 3)))
        return lay(c, "8a7a2c", 0.8 * ease(0.235, 0.247, s.y))

    with m.at((-0.115, 0.055, 0), ON_SIDE @ spin(yaw=40)):
        m.lathe(curve([(0, -0.03), (0.009, -0.024), (0.023, 0.03), (0.039, 0.1), (0.053, 0.175), (0.055, 0.215), (0.043, 0.24), (0.018, 0.245), (0, 0.242)], rows), n, paint, shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(3 * a + 18 * y)), y))
        if tops:
            rng = Random(3)
            for i in range(7):
                R = spin(i * 51, 0) @ spin(0, -90 + rng.uniform(8, 30))
                leaf(m, rng.uniform(0.12, 0.17), 0.052, leafy("3f7a24", "5fa032", "a5d060", 0.14, 0.052, 7), curl=0.25, rows=6, cols=2, wave=0.006, waves=9, at=(0.01 * sin(i), 0.238, 0.01 * cos(i)), R=R)


@entry("cook-carrot", "Carrot", (22, 30), whole="A stout carrot with its feathery top, lying along X.", chopped="Carrot rounds for the soup pot.")
def carrot(state):
    m = piece()
    if state == "whole":
        carrot_whole(m)
    else:
        bits = []
        for R in (0.04, 0.034, 0.028):
            p = m.part()
            disc(p, R, 0.017, cut(R, "f7b04a", "f39434", "ee8527", "d9661a", rind_at=0.9), n=14)
            bits.append(p)
        heap(m, bits, 22, 0.125, 0.07, seed=2, under="d8701f", size=0.02, tumble=26)
    return m


@entry("cook-cucumber", "Cucumber", (24, 30), views={"sliced": (24, 50)}, whole="A striped cucumber lying along X.", sliced="Five thin rounds in one overlapping layer.", sticks="Batons for sushi and dips.")
def cucumber(state):
    m = piece()

    def peel(s):
        c = shade(s.fill("2f6b2c"), 0.08 * noise(s.p, 20, 1))
        c = lay(c, "8fbf4e", 0.55 * ease(0.55, 1, np.sin(s.a * 9 + 0.8 * noise(s.p, (6, 2, 6), 2))))
        return lay(c, "a9cc5e", 0.8 * ease(0.15, 0.18, np.abs(s.y)))

    def face(R):
        def paint(s):
            r = s.r / R
            c = ramp(r, (0, "e6f0b4"), (0.5, "d8eaa0"), (0.82, "c4e088"), (0.9, "7fb24a"), (0.95, "2f6b2c"), (1.1, "2f6b2c"))
            q = s.a * 9 / tau
            d = np.hypot((q - np.round(q)) * r * R * tau / 9, (r - 0.44) * R * 0.45)
            c = lay(c, "f7f7d2", 0.95 * ease(0.0052, 0.0026, d))
            return np.where((np.abs(s.m[:, 1]) < 0.5)[:, None], s.fill("2f6b2c"), shade(c, 0.03 * noise(s.p, 30, 1)))

        return paint

    if state == "whole":
        with m.at((0, 0.046, 0), ON_SIDE):
            m.lathe(curve([(0, -0.19), (0.02, -0.186), (0.039, -0.165), (0.046, -0.1), (0.047, 0.0), (0.045, 0.1), (0.038, 0.16), (0.02, 0.184), (0, 0.188)], 2), 20, peel, mat="gloss", shape=lambda a, r, y: (r * (1 + 0.02 * np.cos(5 * a) + 0.012 * np.sin(y * 110 + 3 * a)), y))
    elif state == "sliced":
        p = m.part()
        disc(p, 0.058, 0.011, face(0.058), n=20)
        fan(m, p, 5, 0.082, lift=0.0015, lean=5, seed=1)
        m.place(p, (0, 0.007, 0))
        m.socket("top", (0, 0.019, 0))
    else:
        parts = []
        for k in range(2):
            p = m.part()
            chunk(p, (0.14, 0.022, 0.022), lambda s: shade(lay(s.fill("d3e79a"), "f3f6cc", 0.5 * ease(0.2, 0.8, noise(s.p, (12, 50, 50), k))), 0.04 * noise(s.p, 30, 2)), "2f6b2c", b=0.003)
            parts.append(p)
        for i in range(8):
            row = i // 5
            m.place(parts[i % 2], (0.004 * (i % 3), 0.011 + 0.021 * row, (i - 2 if row == 0 else (i - 6)) * 0.029), spin((-1) ** i * 4, 0, 0))
    return m


@entry("cook-pepper", "Yellow pepper", (24, 24), views={"sliced": (24, 50)}, whole="A four-lobed yellow pepper.", sliced="Four rings in one overlapping layer.", chopped="A heap of diced pepper.")
def pepper(state):
    m = piece()

    def gloss(s):
        c = ramp(s.y / 0.19, (0, "c98312"), (0.3, "eba91c"), (0.75, "f7c22e"), (1, "f3b524"))
        c = lay(c, "b97a10", 0.55 * ease(0.86, 1, np.cos(4 * s.a + pi)) * ease(0.02, 0.06, s.y))
        c = lay(c, "ffe27a", 0.4 * ease(0.2, 0.9, noise(s.p, 8, 2)))
        return lay(c, "9aa83a", 0.7 * ease(0.034, 0.016, s.r) * (s.y > 0.12))

    if state == "whole":
        m.lathe(
            curve([(0, 0.014), (0.03, 0.004), (0.06, 0.003), (0.08, 0.026), (0.088, 0.08), (0.096, 0.135), (0.088, 0.17), (0.058, 0.186), (0.026, 0.174), (0, 0.164)], 2), 32, gloss, mat="gloss", shape=lambda a, r, y: (r * (1 + 0.1 * np.abs(np.cos(2 * a)) ** 0.7 - 0.07), y + 0.008 * np.cos(4 * a) * ease(0.1, 0.17, y))
        )
        stalk(m, (0, 0.166, 0), (0.014, 0.052, 0.006), 0.0105, n=8)
    elif state == "sliced":
        p = m.part()

        def ring(s):
            c = ramp(s.r / 0.074, (0.75, "f9dd84"), (0.92, "f6c83e"), (1, "e29f18"), (1.1, "d8940f"))
            return shade(c, 0.05 * noise(s.p, 30, 2))

        p.lathe([(0.055, 0), (0.074, 0), (0.074, 0.013), (0.055, 0.013), (0.055, 0)], 28, ring, crease=40, shape=lambda a, r, y: (r * (1 + 0.13 * np.abs(np.cos(2 * a)) ** 0.8 - 0.05), y))
        fan(m, p, 4, 0.066, lift=0.003, lean=5, seed=5)
        m.socket("top", (0, 0.022, 0))
    else:
        bits = []
        for k in range(3):
            p = m.part()
            chunk(p, (0.042, 0.016, 0.034), lambda s: shade(s.fill("f5cf55"), 0.07 * noise(s.p, 30, k)), "e8a81a", b=0.004)
            bits.append(p)
        heap(m, bits, 38, 0.125, 0.07, seed=8, under="dba326", size=0.026)
    return m


@entry("cook-corn", "Sweetcorn", (22, 30), whole="A cob in its folded-back husk, lying along X.", grilled="A husked cob with charred kernels.", chopped="A heap of loose kernels.")
def corn(state):
    m = piece()

    def kernels(s):
        q, h = s.a * 14 / tau, (s.y + 0.15) / 0.0165
        dq, dh = np.abs(q - np.round(q)), np.abs(h - np.round(h))
        c = ramp(np.maximum(dq, dh * 0.92), (0, "ffe27c"), (0.28, "f7c435"), (0.42, "dd9a1c"), (0.5, "a8690f"))
        c = shade(c, 0.07 * np.sin(np.round(q) * 5.1 + np.round(h) * 9.7))
        if state == "grilled":
            hot = np.sin(np.round(q) * 12.9 + np.round(h) * 78.2) * 0.45 + 0.7 * np.cos(np.round(q) * tau / 7) + 0.4 * np.sin(np.round(h) * 0.8)
            c = lay(c, "4a2814", 0.8 * ease(0.3, 0.9, hot) * ease(0.52, 0.3, np.maximum(dq, dh)))
        return c

    if state == "chopped":
        bits = []
        for _k in range(3):
            p = m.part()
            p.lathe([(0, 0), (0.0095, 0.002), (0.014, 0.013), (0.009, 0.022), (0, 0.024)], 6, lambda s: ramp(s.y / 0.024, (0, "fbf0c0"), (0.35, "f3b92c"), (1, "ffd95c")), crease=88)
            bits.append(p)
        heap(m, bits, 62, 0.118, 0.062, seed=3, under="e2a526", size=0.02)
        return m
    with m.at((0, 0.047, 0), ON_SIDE):
        m.lathe(curve([(0, -0.155), (0.028, -0.15), (0.04, -0.12), (0.046, -0.04), (0.043, 0.05), (0.032, 0.12), (0.016, 0.158), (0, 0.166)], 3), 28, kernels, mat="gloss", shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(14 * a)), y), density=1.2)
        if state == "whole":
            for i in range(6):
                a = i * 60 + 20
                leaf(m, 0.25 - 0.03 * (i % 2), 0.092, leafy("4d7f2c", "86b04a", "d5e59a", 0.24, 0.092, 1), curl=-0.12, cup=0.5, tip=0.8, rows=6, cols=4, at=(0.02 * sin(np.radians(a)), -0.17, 0.02 * cos(np.radians(a))), R=spin(a, -66 + 14 * (i % 2)))
        m.tube([(0, -0.15, 0), (0, -0.2, 0)], [0.022, 0.017], "b9c57a", 8)
    return m


def floret(m, R=0.05, H=0.09, n=14, seed=0):
    """One sprig of broccoli with a knobbly crown."""

    def crown(s):
        b = noise(s.w, 46, seed, 2)
        c = ramp(b * 0.5 + 0.5, (0.15, "1f4a22"), (0.5, "35702c"), (0.85, "5f9c3e"))
        return lay(c, "86bb55", 0.4 * ease(0.4, 1, s.n[:, 1]) * ease(0.1, 0.6, b))

    m.tube([(0, 0, 0), (0, H * 0.5, 0), (0, H * 0.7, 0)], [R * 0.36, R * 0.34, R * 0.6], skin("a9c46e", "b7cf7c", "8fb254", H * 0.7), 7, steps=1, ends=(True, False))
    rng = Random(seed)
    for i in range(6):
        a = i * tau / 5
        k = 0.62 if i < 5 else 0.0
        m.lathe(np.array([(0.5, -0.32), (0.78, 0.02), (0.68, 0.36), (0.38, 0.56), (0, 0.62)]) * R * 0.86, 8, crown, at=(k * R * sin(a), H * (0.7 + 0.12 * (i == 5)), k * R * cos(a)), R=spin(rng.uniform(0, 360), 0, 0), shape=lambda a, r, y: (r * (1 + 0.09 * np.sin(5 * a + 9 * y / R)), y))


@entry("cook-broccoli", "Broccoli", (24, 20), whole="A tight head on a stout stalk.", chopped="Six florets in a heap.")
def broccoli(state):
    m = piece(ao=0.05)
    if state == "whole":
        with m.at((0, 0, 0), scale=1.0):
            m.tube([(0, 0.012, 0), (0, 0.07, 0), (0.0, 0.11, 0)], [0.036, 0.032, 0.05], skin("9dbb62", "b9d080", "8fb254", 0.11), 12, ends=(True, False))
            p = m.part()
            floret(p, 0.052, 0.085, 11, 2)
            for i in range(6):
                a = i * tau / 6
                m.place(p, (0.042 * sin(a), 0.07, 0.042 * cos(a)), spin(np.degrees(a), 34))
            m.place(p, (0, 0.098, 0), scale=1.05)
    else:
        p, q = m.part(), m.part()
        floret(p, 0.046, 0.09, 11, 1)
        floret(q, 0.04, 0.08, 11, 4)
        rng = Random(1)
        for i in range(7):
            a, r = i * tau / 6, 0.08 if i < 6 else 0
            m.place(p if i % 2 else q, (r * sin(a), 0.028 if i < 6 else 0.05, r * cos(a)), spin(np.degrees(a) + rng.uniform(-30, 30), 62 if i < 6 else 10, rng.uniform(-30, 30)))
    return m


@entry("cook-aubergine", "Aubergine", (24, 28), views={"sliced": (24, 50)}, whole="A glossy purple aubergine lying along X.", sliced="Thick rounds in one overlapping layer.")
def aubergine(state):
    m = piece()
    if state == "whole":

        def peel(s):
            c = ramp(s.w[:, 1] / 0.13, (0, "241030"), (0.5, "43204f"), (1, "6a3a78"))
            return lay(c, "a06ab0", 0.35 * ease(0.3, 0.9, noise(s.p, (8, 3, 8), 2)) * ease(0.06, 0.12, s.w[:, 1]))

        with m.at((-0.01, 0.066, 0), ON_SIDE):
            m.lathe(curve([(0, -0.155), (0.034, -0.148), (0.062, -0.11), (0.068, -0.05), (0.055, 0.03), (0.04, 0.09), (0.033, 0.13), (0, 0.142)], 3), 26, peel, mat="gloss")
            star = lambda a, r, y: (r, y - (0.05 * (0.5 + 0.5 * np.cos(5 * a)) ** 1.6) * ease(0.02, 0.045, r))  # noqa: E731
            m.lathe([(0.0475, 0.088), (0.0455, 0.1), (0.039, 0.124), (0.02, 0.145), (0, 0.15)], 30, lambda s: lay(shade(s.fill("5f8f38"), 0.1 * noise(s.p, 30, 1)), "a7c668", 0.5 * ease(0.1, 0.13, s.y)), shape=star)
            stalk(m, (0, 0.135, 0), (0.012, 0.052, 0), 0.0105, n=8)
    else:

        def face(s):
            r = s.r / 0.078
            c = ramp(r, (0, "efe3b8"), (0.6, "f4ecca"), (0.88, "e6d6a4"), (0.95, "4a2358"), (1.1, "3a1b47"))
            n = noise(s.p, 34, 2, 1)
            c = lay(c, "b99a62", 0.75 * ease(0.45, 0.7, n) * ease(0.75, 0.6, r) * ease(0.1, 0.25, r))
            return np.where((np.abs(s.m[:, 1]) < 0.5)[:, None], s.fill("43204f"), c)

        p = m.part()
        disc(p, 0.078, 0.02, face, n=22)
        fan(m, p, 4, 0.07, lift=0.003, lean=6, seed=2)
        m.socket("top", (0, 0.028, 0))
    return m


@entry("cook-chilli", "Red chilli", (18, 34), views={"sliced": (24, 50)}, whole="Two curved red chillies.", sliced="Thin rings to scatter over a dish.")
def chilli(state):
    m = piece()

    def peel(s):
        c = lay(s.fill("c8221d"), "ef5a38", 0.6 * ease(0.2, 0.9, s.n[:, 1]))
        return shade(c, 0.06 * noise(s.p, 20, 1))

    if state == "whole":
        for _k, (z, yaw) in enumerate(((-0.03, 6), (0.035, -14))):
            with m.at((0, 0.018, z), spin(yaw)):
                m.tube([(-0.12, 0, 0.006), (-0.06, 0.004, -0.012), (0.02, 0.004, -0.014), (0.075, 0.002, 0), (0.115, 0.004, 0.026)], [0.017, 0.019, 0.017, 0.011, 0.003], peel, 12, mat="gloss")
                m.lathe([(0.0, 0), (0.014, 0), (0.0195, 0.008), (0.017, 0.016)], 10, "5d8f2e", at=(-0.134, 0, 0.0075), R=ON_SIDE)
                m.tube([(-0.13, 0, 0.007), (-0.15, 0.006, 0.012), (-0.172, 0.016, 0.01)], [0.0058, 0.0048, 0.006], "6f8f35", 6)
    else:
        p = m.part()

        def ring(s):
            c = ramp(s.r / 0.017, (0.4, "f8c98f"), (0.7, "ee6a44"), (0.95, "c8221d"), (1.1, "b01b18"))
            return c

        p.lathe([(0.0085, 0), (0.017, 0), (0.017, 0.008), (0.0085, 0.008), (0.0085, 0)], 12, ring, crease=40)
        rng = Random(5)
        for i in range(15):
            a, r = i * 2.39996, 0.125 * ((i + 0.5) / 15) ** 0.5
            m.place(p, (r * sin(a), 0.001 + 0.004 * (i % 2), r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-14, 14), rng.uniform(-14, 14)), rng.uniform(0.8, 1.15))
        m.socket("top", (0, 0.01, 0))
    return m


@entry("cook-garlic", "Garlic", (22, 26), whole="A papery white bulb.", cloves="Five loose cloves.")
def garlic(state):
    m = piece()

    def paper(s):
        c = ramp(s.w[:, 1] / 0.13, (0, "d8c3ae"), (0.3, "f1e6d8"), (1, "fbf5ea"))
        c = lay(c, "b98aa0", 0.4 * ease(0.6, 1, np.sin(s.a * 21 + 2 * noise(s.p, 10, 1))) * ease(-0.2, 0.6, noise(s.p, 12, 3)))
        return shade(c, 0.03 * noise(s.p, 24, 2))

    if state == "whole":
        m.lathe(curve([(0, 0.004), (0.02, 0), (0.055, 0.008), (0.077, 0.04), (0.068, 0.078), (0.036, 0.104), (0.016, 0.126), (0.012, 0.158), (0.014, 0.172), (0, 0.174)], 2), 32, paper, shape=lambda a, r, y: (r * (1 + 0.09 * (np.abs(np.cos(4 * a)) ** 0.6 - 0.6) * ease(0.12, 0.07, y)), y))
    else:
        p = m.part()
        p.lathe(curve([(0, -0.045), (0.016, -0.042), (0.027, -0.015), (0.022, 0.018), (0.008, 0.042), (0, 0.048)], 2), 14, paper, shape=lambda a, r, y: (r * np.sin(a) * 1.0, y, r * np.cos(a) * (0.86 + 0.2 * (np.cos(a) > 0))))
        rng = Random(6)
        for i in range(5):
            a, r = i * tau / 5 + 0.3, 0.055 if i else 0.0
            m.place(p, (r * sin(a), 0.024 + 0.024 * (i == 0), r * cos(a)), spin(rng.uniform(0, 360)) @ ON_SIDE @ spin(rng.uniform(0, 360)))
    return m


# Fruit


@entry(
    "cook-avocado",
    "Avocado",
    (24, 32),
    views={"sliced": (24, 50), "spread": (24, 50), "mashed": (24, 38), "skins": (24, 40)},
    whole="A dark pebbled avocado lying along X.",
    halved="Cut open, one half still holding its stone.",
    sliced="Green slivers fanned into one layer.",
    mashed="A rough green heap, straight from the fork.",
    spread="Mashed avocado shaped to a slice of toast.",
    skins="Two empty skins and the stone, for the bin.",
)
def avocado(state):
    m = piece()
    PEAR = curve([(0, -0.09), (0.034, -0.085), (0.064, -0.05), (0.07, -0.01), (0.056, 0.04), (0.038, 0.08), (0.022, 0.104), (0, 0.11)], 2)

    def peel(s):
        c = lay(shade(s.fill("33491f"), 0.12 * noise(s.p, 46, 2)), "56743a", 0.6 * ease(0.2, 0.9, s.n[:, 1]))
        return lay(c, "86a552", 0.45 * ease(0.35, 0.7, noise(s.p, 44, 5)))

    def flesh(s):
        k = s.p[:, 1]
        half = np.interp(k, PEAR[:, 1], PEAR[:, 0])
        d = half - np.abs(s.p[:, 0])
        return shade(ramp(d, (0, "39502a"), (0.003, "5f8a34"), (0.008, "9cc24c"), (0.022, "d4dd7c"), (0.05, "f0ecaa")), 0.03 * noise(s.p, 24, 1))

    if state in ("mashed", "spread"):

        def mash(s):
            c = shade(s.fill("a8c84e"), 0.08 * noise(s.p, 16, 1))
            c = lay(c, "e2e58c", 0.7 * ease(0.1, 0.5, noise(s.p, 34, 3)))
            c = lay(c, "6f9a36", 0.6 * ease(-0.12, -0.5, noise(s.p, 30, 5)))
            return lay(c, "4f7a2a", 0.8 * ease(0.62, 0.74, noise(s.p, 62, 6, 1)))

        lumpy = lambda x, z, k: k * (np.sin(x * 92 + 2 * np.sin(z * 60)) * np.cos(z * 84 + 1.4 * np.sin(x * 50)))  # noqa: E731
        if state == "mashed":

            def mound(a, r, y):
                x, z = r * np.sin(a), r * np.cos(a)
                return r * (1 + 0.07 * np.cos(3 * a) + 0.05 * np.cos(5 * a + 1)), y + lumpy(x, z, 0.006) * ease(0.0, 0.02, y)

            m.lathe(curve([(0.1, 0), (0.108, 0.01), (0.094, 0.028), (0.062, 0.046), (0.026, 0.054), (0, 0.055)], 2), 34, mash, shape=mound, mat="gloss", crease=80)
            m.socket("top", (0, 0.052, 0))
        else:
            from cook_bakes import bread_outline

            o = bread_outline(0.87) * (1, 0.98)
            n = len(o)
            o = np.array([o[i] * (1 - t) + o[(i + 1) % n] * t for i in range(n) for t in (0, 0.5)])
            c = o.mean(0)
            rows = []
            for k, y in ((1.0, -0.001), (1.03, 0.006), (0.97, 0.014), (0.8, 0.018), (0.55, 0.019), (0.28, 0.02), (0, 0.02)):
                q = c + (o - c) * k * (1 + 0.02 * np.sin(np.arange(len(o)) * 1.9))[:, None]
                rows.append(np.column_stack((q[:, 0], y + lumpy(q[:, 0], q[:, 1], 0.0035) * (0.2 < k < 0.99), q[:, 1])))
            P = np.array(rows)
            m.grid(np.concatenate((P, P[:, :1]), 1), mash, planar=True, mat="gloss", crease=80)
            m.socket("top", (0, 0.022, 0))
        return m
    if state == "skins":
        for s in (-1, 1):
            with m.at((s * 0.012, 0.064, s * 0.078), spin(90 + s * 12) @ spin(pitch=-90)):
                m.lathe(PEAR, 14, peel, arc=(pi / 2, 1.5 * pi))
                inside = lambda q: lay(shade(q.fill("8fb047"), 0.08 * noise(q.p, 20, 2)), "d4dd7c", 0.7 * ease(0.2, 0.6, noise(q.p, 26, 4)))  # noqa: E731
                m.lathe(np.array(PEAR) * (0.93, 0.95), 14, inside, arc=(pi / 2, 1.5 * pi), flip=True)
                for x in (-1, 1):
                    m.grid(np.array([[(x * r, y, 0) for r, y in PEAR], [(x * r * 0.93, y * 0.95, 0) for r, y in PEAR]]), "5f8a34", flip=x < 0)
        m.lathe(curve([(0, 0), (0.026, 0.004), (0.036, 0.03), (0.026, 0.056), (0, 0.062)], 2), 16, skin("5a2f16", "8a5026", "b87b40", 0.06), at=(0.0, 0.0, 0.0), mat="gloss")
        return m
    if state == "whole":
        with m.at((-0.01, 0.07, 0), ON_SIDE):
            m.lathe(PEAR, 24, peel, shape=lambda a, r, y: (r * (1 + 0.012 * np.sin(11 * a + 60 * y)), y))
            stalk(m, (0, 0.104, 0), (0.002, 0.018, 0), 0.006)
    elif state == "halved":
        for s in (-1, 1):
            with m.at((0, 0.066, s * 0.078), spin(90 + s * 12) @ spin(pitch=-90) @ spin(roll=0)):
                # Local +Z now points up, so the back half of the turned form is the shell.
                m.lathe(PEAR, 14, peel, arc=(pi / 2, 1.5 * pi))
                m.grid(np.stack([np.column_stack((x * PEAR[:, 0], PEAR[:, 1], 0 * PEAR[:, 0])) for x in (-1, 0, 1)], 1), flesh)
                if s > 0:
                    m.lathe(curve([(0.033, 0), (0.03, 0.016), (0.018, 0.029), (0, 0.033)], 2), 16, skin("5a2f16", "8a5026", "b87b40", 0.03), at=(0, -0.022, -0.004), R=spin(pitch=90), mat="gloss")
                else:
                    m.lathe(curve([(0.033, 0.001), (0.024, 0.0012), (0, 0.0013)], 1), 16, lambda q: ramp(q.r / 0.033, (0, "b5b65c"), (0.7, "c9c96a"), (1, "8f9a40")), at=(0, -0.022, 0), R=spin(pitch=90))
    else:
        o = np.array([(0.012 * cos(t) * (1.4 - 0.5 * abs(t)), 0.075 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 7)] + [(-0.004, 0.05), (-0.006, 0), (-0.004, -0.05)])
        p = m.part()
        p.prism(o * (1.9, 1), [(0.002, 0), (0, 0.003), (0, 0.013), (0.002, 0.016)], lambda s: ramp(s.x, (-0.012, "f0ecaa"), (0.012, "cfdc78"), (0.026, "7fae3e"), (0.032, "39502a")))
        for i in range(7):
            m.place(p, ((i - 3) * 0.032, 0.002 + 0.002 * (i % 2), 0.012 * ((i - 3) / 3) ** 2), spin(-(i - 3) * 5, 0, 10))
        m.socket("top", (0, 0.02, 0))
    return m


def segments(R, k, rind, pith, flesh, lit):
    """The cut face of a citrus fruit."""

    def paint(s):
        r = s.r / R
        q = s.a * k / tau
        d = np.abs(q - np.round(q - 0.5) - 0.5) * r * R * tau / k
        c = shade(ramp(r, (0, flesh), (0.8, lit)), 0.06 * noise(np.column_stack((s.a * 0.09, s.r * 0.35, s.y)), 60, 1))
        c = lay(c, pith, ease(0.0032, 0.0014, d))
        c = lay(c, pith, ease(0.8, 0.85, r) + ease(0.1, 0.06, r))
        c = lay(c, rind, ease(0.9, 0.95, r))
        return np.where((np.abs(s.m[:, 1]) < 0.5)[:, None], shade(s.fill(rind), 0.05 * noise(s.p, 60, 2)), c)

    return paint


@entry("cook-lemon", "Lemon", (24, 28), views={"sliced": (24, 50)}, whole="A dimpled lemon lying along X.", sliced="Three thin rounds in one layer.", wedges="Three wedges to serve with fish.")
def lemon(state):
    m = piece()

    def peel(s):
        c = ramp(s.w[:, 1] / 0.13, (0, "d99a16"), (0.4, "f2c52a"), (1, "fbdb4e"))
        c = shade(c, 0.05 * noise(s.p, 60, 2))
        return lay(c, "b9b04a", 0.6 * ease(0.095, 0.108, np.abs(s.y)))

    if state == "whole":
        with m.at((0, 0.064, 0), ON_SIDE):
            m.lathe(curve([(0, -0.112), (0.012, -0.108), (0.02, -0.092), (0.05, -0.066), (0.065, -0.02), (0.065, 0.02), (0.05, 0.066), (0.02, 0.09), (0.01, 0.1), (0, 0.101)], 2), 24, peel, mat="gloss")
    elif state == "sliced":
        p = m.part()
        disc(p, 0.066, 0.012, segments(0.066, 9, "f0bf24", "fdf3cf", "f3cf4c", "fbe27e"), n=22)
        fan(m, p, 3, 0.052, lift=0.003, lean=5, seed=1)
        m.socket("top", (0, 0.017, 0))
    else:
        prof = curve([(0, -0.1), (0.018, -0.088), (0.05, -0.058), (0.063, 0), (0.05, 0.058), (0.018, 0.088), (0, 0.1)], 2)

        def face(s):
            across = np.interp(s.y, prof[:, 1], prof[:, 0])
            r = np.hypot(s.x, s.z)
            c = shade(s.fill("f6d85c"), 0.08 * noise(s.p, (70, 26, 70), 1))
            c = lay(c, "fdf3cf", ease(0.011, 0.007, across - r) + ease(0.0045, 0.002, r))
            return lay(c, "f0bf24", ease(0.004, 0.002, across - r))

        for i in range(3):
            wedge(m, prof, pi / 5.5, lambda s: shade(s.fill("f2c52a"), 0.05 * noise(s.p, 60, 2)), face, at=((i - 1) * 0.088, 0, 0.014 * (i % 2)), R=spin(14 * (i - 1)), n=6)
    return m


@entry(
    "cook-orange",
    "Orange",
    (24, 28),
    views={"halved": (24, 38), "squeezed": (24, 42), "sliced": (24, 50)},
    whole="A bright orange with a green button.",
    halved="Two halves, cut face up, ready for the juicer.",
    squeezed="Two spent halves with a little pulp left. These go in the bin.",
    sliced="Three rounds in one layer, to dress a plate or glass.",
)
def orange(state):
    m = piece(mat="satin")

    def peel(s):
        c = ramp(s.w[:, 1] / 0.17, (0, "c05f12"), (0.4, "ec8420"), (1, "fba53c"))
        c = lay(c, "b85a10", 0.4 * ease(0.35, 0.6, noise(s.p, 120, 2, 1)))
        return shade(c, 0.05 * noise(s.p, 14, 1))

    if state == "whole":
        m.lathe(
            curve([(0, 0.004), (0.026, 0.001), (0.056, 0.016), (0.08, 0.048), (0.088, 0.085), (0.08, 0.124), (0.054, 0.156), (0.022, 0.168), (0, 0.166)], 2), 28, lambda s: lay(peel(s), "a8932e", 0.6 * ease(0.03, 0.012, s.r) * (s.y > 0.1)), mat="gloss", shape=lambda a, r, y: (r * (1 + 0.008 * np.cos(9 * a + 40 * y)), y)
        )
        m.lathe([(0.013, 0.162), (0.011, 0.17), (0.005, 0.174), (0, 0.174)], 8, "7c8a3c", shape=lambda a, r, y: (r * (1 + 0.2 * np.cos(4 * a)), y))
        leaf(m, 0.09, 0.044, leafy("2f6a22", "5a9630", "b3d472", 0.09, 0.044, 5), curl=0.25, cup=0.25, at=(0.006, 0.17, 0), R=spin(62, -14))
        return m
    if state == "sliced":
        p = m.part()
        disc(p, 0.074, 0.013, segments(0.074, 10, "ec8420", "fdeecb", "f59a2a", "fbb650"), n=24)
        fan(m, p, 3, 0.06, lift=0.003, lean=5, seed=2)
        m.socket("top", (0, 0.018, 0))
        return m
    shell = curve([(0, 0.0), (0.03, 0.003), (0.062, 0.022), (0.082, 0.054), (0.087, 0.08)], 3)
    face = segments(0.087, 10, "ec8420", "fdeecb", "f59a2a", "fbb650")
    for _i, (x, z, yaw, tilt) in enumerate(((-0.092, 0.01, 10, 0), (0.094, -0.012, 50, 0))):
        with m.at((x, 0, z), spin(yaw, tilt)):
            m.lathe(shell, 24, peel, mat="gloss")
            if state == "halved":
                m.lathe([(0.087, 0.08), (0.084, 0.0835), (0.05, 0.0845), (0, 0.0845)], 24, face, mat="gloss")
                continue

            # Scraped out: pith walls, torn membrane and a wet hollow.
            def hollow(s):
                c = ramp(s.y / 0.08, (0.2, "f3b765"), (0.6, "fbdca4"), (0.95, "fdf1d6"))
                web = np.abs(((s.a * 10 / tau) % 1) - 0.5)
                c = lay(c, "fff8e6", 0.8 * ease(0.40, 0.48, web) * ease(0.02, 0.05, s.r))
                c = lay(c, "f08c22", 0.75 * ease(0.15, 0.45, noise(s.p, 32, 3)) * ease(0.065, 0.03, s.y))
                return lay(c, "ec8420", ease(0.084, 0.0865, s.r))

            rag = lambda a, r, y: (r, y + 0.005 * np.sin(10 * a) * ease(0.02, 0.05, r) * ease(0.082, 0.06, r))  # noqa: E731
            m.lathe([(0.087, 0.08), (0.0845, 0.083), (0.078, 0.082), (0.07, 0.056), (0.052, 0.034), (0.026, 0.024), (0.012, 0.03), (0, 0.034)], 30, hollow, shape=rag, crease=80)
    return m


@entry("cook-strawberry", "Strawberries", (22, 30), views={"sliced": (24, 50)}, whole="Three ripe strawberries with their leaves.", sliced="Heart-shaped slices for cakes and pancakes.")
def strawberry(state):
    m = piece()

    def peel(s):
        c = ramp(s.y / 0.11, (0, "a5141c"), (0.4, "d5252a"), (0.85, "e8483a"), (1, "f3b58a"))
        row = s.y / 0.0165
        q = s.a * 11 / tau + 0.5 * (np.round(row) % 2)
        d = np.hypot((q - np.round(q)) * s.r * tau / 11, (row - np.round(row)) * 0.0165 * 0.6)
        c = lay(c, "8f1018", 0.5 * ease(0.0052, 0.003, d))
        return lay(c, "fbdc7a", ease(0.003, 0.0014, d))

    if state == "whole":
        p = m.part()
        p.lathe(curve([(0, 0), (0.014, 0.004), (0.034, 0.036), (0.05, 0.076), (0.046, 0.1), (0.026, 0.112), (0, 0.11)], 2), 16, peel, mat="gloss")
        for i in range(6):
            leaf(p, 0.058, 0.026, leafy("3f7a24", "5fa032", "a5d060", 0.058, 0.026, 1), curl=0.28, cup=0.1, tip=0.65, rows=4, cols=2, at=(0, 0.1125, 0), R=spin(i * 60, -10 - 8 * (i % 2)))
        p.tube([(0, 0.108, 0), (0.004, 0.134, 0.002)], [0.005, 0.0045], "86b04a", 6)
        # Three on their sides with the tips outward, and one on top.
        for i in range(3):
            m.place(p, (0.0, 0.05, 0.0), spin(i * 120 + 20) @ spin(pitch=104) @ spin(yaw=30 * i))
        m.place(p, (0.004, 0.074, 0.0), spin(40, 12, -8), 0.98)
    else:
        o = np.array([(0, 0.058), (0.018, 0.04), (0.036, 0.008), (0.04, -0.02), (0.03, -0.04), (0.012, -0.042), (0, -0.036)])
        o = np.vstack((o, o[-2:0:-1] * (-1, 1)))
        from shapely import LinearRing, distance, points

        ring = LinearRing(o)
        p = m.part()
        p.prism(
            o,
            [(0.0015, 0), (0, 0.002), (0, 0.009), (0.0015, 0.011)],
            lambda s: lay(ramp(s.edge, (0, "c4202a"), (0.004, "e0383a"), (0.012, "f08a78"), (0.022, "fbd3c0"), (0.03, "fdeadd")), "e0383a", 0.5 * ease(0.8, 1, np.sin(s.a * 13)) * ease(0.006, 0.014, s.edge)),
            edge=lambda q: distance(points(q[:, 0], q[:, 2]), ring),
        )
        for i in range(6):
            a = i * tau / 6
            m.place(p, (0.08 * sin(a), 0.003, 0.08 * cos(a)), spin(np.degrees(a), 8))
        m.place(p, (0, 0.012, 0), spin(30))
        m.socket("top", (0, 0.016, 0))
    return m


@entry("cook-banana", "Bananas", (20, 32), views={"sliced": (24, 50)}, whole="A hand of three bananas.", sliced="Banana coins in one layer.")
def banana(state):
    m = piece()

    def peel(s):
        c = ramp(s.w[:, 1] / 0.12, (0, "d79a1c"), (0.5, "f3c832"), (1, "fbdf62"))
        c = lay(c, "8f6a1e", 0.55 * ease(0.62, 0.85, noise(s.p, 44, 3)))
        c = lay(c, "9db03c", 0.7 * ease(0.86, 0.95, s.v))
        return lay(c, "5a3d1c", ease(0.045, 0.02, s.v))

    if state == "whole":
        t = np.linspace(-1.05, 1.0, 9)
        for i in range(3):
            path = [(0.155 * sin(q), 0.205 - 0.17 * cos(q) - 0.004 * i, 0) for q in t]
            with m.at((0, 0.0, 0), spin((i - 1) * 25) @ spin(pitch=(i - 1) * 16)):
                with m.at((0, 0, (i - 1) * 0.012)):
                    m.tube(path, [0.006, 0.02, 0.03, 0.033, 0.034, 0.033, 0.029, 0.019, 0.0105], peel, 7, steps=2)
        m.tube([(0.128, 0.115, 0), (0.15, 0.15, 0), (0.158, 0.172, 0)], [0.02, 0.0125, 0.013], lambda s: ramp(s.v, (0, "cfc23e"), (0.7, "8a7a2e"), (1, "5a3d1c")), 8)
    else:
        p = m.part()
        disc(p, 0.036, 0.014, cut(0.036, "e9cf8a", "f8ecc0", "f6e6b0", "f1dc98", rind_at=0.94), n=14)
        for i in range(9):
            a, r = i * tau / 7, 0.092 if i < 7 else 0.03
            m.place(p, (r * sin(a + i), 0.001 + 0.003 * (i % 2), r * cos(a + i)), spin(40 * i, 4, 4))
        m.socket("top", (0, 0.016, 0))
    return m


@entry("cook-apple", "Apple", (24, 26), whole="A red and gold apple with one leaf.", sliced="Wedges with the skin left on.")
def apple(state):
    m = piece()

    def peel(s):
        c = ramp(s.y / 0.17, (0, "8f1d22"), (0.3, "c62c2c"), (0.8, "d63f30"), (1, "c9402c"))
        face = 0.5 + 0.5 * np.cos(s.a - 0.7)
        c = lay(c, "efc04a", 0.7 * ease(0.62, 1, face + 0.2 * noise(s.p, 9, 2)))
        c = lay(c, "f0b04a", 0.4 * ease(0.55, 1, np.sin(s.a * 17 + 2 * noise(s.p, 8, 1))) * ease(0.04, 0.12, s.y))
        c = lay(c, "a99a3e", 0.8 * ease(0.034, 0.012, s.r) * (s.y > 0.08))
        return lay(c, "f7dd9a", 0.7 * ease(0.66, 0.8, noise(s.p, 60, 4)))

    if state == "whole":
        m.lathe(curve([(0, 0.024), (0.014, 0.018), (0.034, 0.002), (0.056, 0.002), (0.084, 0.036), (0.098, 0.088), (0.094, 0.126), (0.074, 0.158), (0.046, 0.168), (0.022, 0.156), (0, 0.134)], 2), 28, peel, mat="gloss", shape=lambda a, r, y: (r * (1 + 0.028 * np.cos(5 * a) * (1.2 - y / 0.16)), y))
        stalk(m, (0, 0.136, 0), (0.016, 0.06, 0.004), 0.0052, "6b4a2e", end="8a6238")
        leaf(m, 0.085, 0.046, leafy("3f7a24", "68a036", "b3d472", 0.085, 0.046, 5), curl=0.3, at=(0.004, 0.168, 0), R=spin(66, -24))
    else:
        prof = curve([(0, -0.07), (0.03, -0.078), (0.062, -0.058), (0.08, -0.012), (0.076, 0.03), (0.05, 0.066), (0.024, 0.066), (0, 0.05)], 2)

        def flesh(s):
            c = shade(s.fill("fbf0cc"), 0.03 * noise(s.p, 26, 1))
            r = np.hypot(s.x, s.z)
            c = lay(c, "dcc68c", 0.8 * ease(0.004, 0.0015, np.abs(np.hypot(r, s.y * 0.6 + 0.004) - 0.024)))
            seed = np.hypot((r - 0.013) * 1.5, s.y + 0.002)
            c = lay(c, "5a3218", ease(0.0088, 0.0066, seed))
            return lay(c, "c9402c", ease(0.004, 0.0015, np.interp(s.y, prof[:, 1], prof[:, 0]) - r))

        def rosy(s):
            c = lay(shade(s.fill("cc352c"), 0.05 * noise(s.p, 20, 1)), "efb24a", 0.5 * ease(0.5, 1, np.sin(s.a * 14)))
            return c

        for i in range(5):
            a = i * tau / 5 + 0.4
            with m.resting(0.001):
                wedge(m, prof * 0.92, pi / 8, rosy, flesh, at=(0.07 * sin(a), 0, 0.07 * cos(a)), R=spin(np.degrees(a) + 100) @ spin(roll=60), n=5)
    return m


@entry("cook-pumpkin", "Pumpkin", (24, 22), whole="A deep-ribbed orange pumpkin.", chopped="Bright cubes with the skin on one side.")
def pumpkin(state):
    m = piece(ao=0.05)
    if state == "whole":
        lobe = lambda a: np.abs(np.sin(4.5 * a + 0.3 * np.sin(2 * a))) ** 0.6  # noqa: E731

        def peel(s):
            c = ramp(s.y / 0.22, (0, "a8470f"), (0.3, "d96a1b"), (0.75, "ec8429"), (1, "e27a22"))
            c = lay(c, "a3400c", 0.8 * (1 - lobe(s.a)) ** 1.4)
            c = lay(c, "ffb866", 0.35 * ease(0.8, 1, lobe(s.a)) * ease(0.04, 0.16, s.y))
            c = lay(c, "f7c684", 0.45 * ease(0.6, 1, np.cos(s.a - 3.6)) * ease(0.13, 0.03, s.y))
            return shade(c, 0.05 * noise(s.p, 14, 2))

        m.lathe(curve([(0, 0.012), (0.05, 0.002), (0.1, 0.001), (0.15, 0.04), (0.168, 0.1), (0.16, 0.155), (0.122, 0.2), (0.07, 0.214), (0.03, 0.198), (0, 0.18)], 2), 54, peel, shape=lambda a, r, y: (r * (1 - 0.13 * (1 - lobe(a))), y - 0.02 * (1 - lobe(a)) * (y > 0.1) * (r > 0.02)))
        m.tube([(0, 0.18, 0), (0.002, 0.215, 0), (0.012, 0.25, 0.004), (0.036, 0.272, 0.006)], [0.03, 0.019, 0.015, 0.019], lambda s: lay(shade(s.fill("6d8240"), 0.16 * np.sin(s.u * tau * 6)), "c9b77c", ease(0.86, 0.95, s.v)), 12)
    else:
        bits = []
        for k in range(3):
            p = m.part()
            chunk(p, (0.046, 0.04, 0.044), lambda s: shade(s.fill("f09a35"), 0.08 * noise(s.p, (30, 60, 30), k)), "cf6a1c")
            bits.append(p)
        heap(m, bits, 26, 0.13, 0.08, seed=2, under="d98428", size=0.042)
    return m


@entry("cook-pineapple", "Pineapple", (22, 14), views={"sliced": (24, 50)}, whole="A golden pineapple under a spiky crown.", sliced="Three cored rings in one layer.")
def pineapple(state):
    m = piece(sheet=512 if state == "whole" else 256)
    if state == "whole":

        def peel(s):
            u, v = s.a * 8 / tau, s.y / 0.036
            a, b = u + v / 2, u - v / 2
            da, db = np.abs(a - np.round(a)), np.abs(b - np.round(b))
            c = ramp(np.maximum(da, db), (0, "f5c04a"), (0.25, "e39a2c"), (0.4, "b8701e"), (0.49, "70481a"))
            c = lay(c, "7a8a34", 0.5 * ease(0.16, 0.24, s.y))
            return lay(c, "5a3a16", ease(0.09, 0.05, np.hypot(da, db)))

        m.lathe(curve([(0, 0.006), (0.05, 0.002), (0.084, 0.022), (0.1, 0.08), (0.1, 0.15), (0.084, 0.21), (0.05, 0.24), (0, 0.246)], 3), 32, peel, shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(8 * a + y / 0.036 * pi) * np.cos(8 * a - y / 0.036 * pi)), y))
        for k in range(16):
            L = 0.17 - 0.004 * k
            leaf(m, L, 0.034, leafy("2f6a3a", "5f9a4a", "b3d089", L, 0.034, 1), curl=0.42 - 0.022 * k, cup=0.35, tip=0.75, rows=5, cols=2, at=(0, 0.238 + 0.002 * k, 0), R=spin(k * 137.5, -34 - 3.2 * k))
    else:

        def ring(s):
            r = s.r / 0.08
            c = ramp(r, (0.3, "e8b63c"), (0.5, "f8d65e"), (0.9, "f3c43e"), (1, "e0a52a"))
            q = np.abs(np.sin(s.a * 11))
            return lay(c, "dba02a", 0.45 * ease(0.25, 0.05, q) * (np.abs(s.m[:, 1]) > 0.5))

        p = m.part()
        p.lathe([(0.025, 0), (0.08, 0), (0.08, 0.018), (0.025, 0.018), (0.025, 0)], 22, ring, crease=40, shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(11 * a) * (r > 0.05)), y))
        fan(m, p, 3, 0.062, lift=0.003, lean=5, seed=1)
        m.socket("top", (0, 0.026, 0))
    return m


# Herbs and small things


@entry("cook-basil", "Basil", (24, 34), views={"leaves": (24, 50)}, sprig="A leafy sprig.", leaves="Three leaves to finish a dish.")
def basil(state):
    m = piece()
    paint = leafy("2f6e22", "4f9a2e", "a4d25e", 0.1, 0.06, 5)
    if state == "leaves":
        for i in range(3):
            leaf(m, 0.1, 0.062, paint, curl=0.18, cup=0.3, tip=0.6, rows=6, cols=4, at=(0, 0.004, 0), R=spin(i * 120 + 15, -14))
        m.socket("top", (0, 0.012, 0))
    else:
        with m.at((0, 0.03, -0.1)):
            m.tube([(0, -0.02, 0), (0, 0.0, 0.08), (0.004, 0.012, 0.16)], [0.006, 0.0045, 0.003], "7da544", 6)
            for z, k, up in ((0.05, 0.95, -4), (0.1, 0.85, -16), (0.14, 0.66, -30)):
                for s in (-1, 1):
                    leaf(m, 0.1, 0.062, paint, curl=0.25, cup=0.3, tip=0.6, at=(0, 0.0 + z * 0.05, z), R=spin(s * 64, up) * k)
            leaf(m, 0.1, 0.062, paint, curl=0.2, cup=0.35, tip=0.6, at=(0.003, 0.012, 0.155), R=spin(0, -26) * 0.7)
    return m


@entry("cook-spring-onion", "Spring onions", (20, 34), views={"chopped": (24, 50)}, whole="A tied bunch lying along X.", chopped="Green rings to scatter over noodles.")
def spring_onion(state):
    m = piece()
    if state == "whole":
        stem = lambda s: ramp(s.v, (0, "e9ddc6"), (0.06, "fbf6ea"), (0.25, "eef2cf"), (0.4, "9cc85a"), (0.7, "4f9436"), (1, "2f7030"))  # noqa: E731
        for i, (y, z) in enumerate(((0.014, -0.026), (0.014, 0.004), (0.014, 0.032), (0.038, -0.012), (0.038, 0.02))):
            k = 1 if i % 2 else -1
            m.tube([(-0.17, y, z * 1.25), (-0.13, y, z * 1.1), (-0.02, y, z), (0.08, y + 0.004, z * 1.4), (0.18, y + 0.012 + 0.006 * i, z * 2.2 + 0.006 * k)], [0.011, 0.0145, 0.0095, 0.010, 0.006], stem, 8, steps=2)
        m.tube([(-0.045, 0.014 + 0.026 * sin(a), 0.004 + 0.04 * cos(a)) for a in np.linspace(0, tau, 11)[:-1]], 0.0045, "c98c4a", 5, closed=True)
    else:
        rng = Random(7)
        kinds = []
        for a, b in (("7fbf4a", "3f8a32"), ("cfe59a", "6fae42"), ("f1f4d8", "a8cf6c")):
            p = m.part()
            p.lathe([(0.006, 0), (0.0125, 0), (0.0125, 0.011), (0.006, 0.011), (0.006, 0)], 9, lambda s, a=a, b=b: ramp(s.r / 0.0125, (0.5, a), (1, b)), crease=40)
            kinds.append(p)
        for i in range(22):
            a, r = i * 2.39996, 0.115 * ((i + 0.5) / 22) ** 0.55
            m.place(kinds[i % 3], (r * sin(a), 0.001 + 0.005 * (i % 3), r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-30, 30), rng.uniform(-30, 30)), rng.uniform(0.85, 1.2))
        m.socket("top", (0, 0.012, 0))
    return m


@entry("cook-olives", "Black olives", (24, 34), views={"sliced": (24, 50)}, whole="A small heap of olives.", sliced="Rings to scatter over a pizza.")
def olives(state):
    m = piece()
    if state == "whole":
        p = m.part()
        p.lathe(curve([(0, -0.03), (0.014, -0.026), (0.023, 0), (0.014, 0.026), (0, 0.03)], 2), 12, lambda s: lay(s.fill("2e2433"), "7a6488", 0.5 * ease(0.2, 0.9, s.n[:, 1])), mat="gloss")
        rng = Random(2)
        for i in range(13):
            ring = i < 8
            a, r = (i * tau / 8, 0.07) if ring else ((i - 8) * tau / 4 + 0.3, 0.036 if i < 12 else 0)
            m.place(p, (r * sin(a), 0.022 if ring else 0.05 if i < 12 else 0.076, r * cos(a)), spin(rng.uniform(0, 360)) @ ON_SIDE)
    else:
        p = m.part()
        p.lathe([(0.0095, 0), (0.021, 0), (0.021, 0.009), (0.0095, 0.009), (0.0095, 0)], 13, lambda s: ramp(s.r / 0.021, (0.45, "7d6a70"), (0.7, "4e4150"), (1, "2a2130")), crease=40, mat="gloss")
        rng = Random(3)
        for i in range(14):
            a, r = i * 2.39996 + 1, 0.17 * ((i + 0.5) / 14) ** 0.5
            m.place(p, (r * sin(a), 0.001, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-5, 5), rng.uniform(-5, 5)), rng.uniform(0.9, 1.1))
    return m


@entry("cook-blueberries", "Blueberries", (24, 34), "A handful of blueberries for pancakes, cakes and pies.")
def blueberries():
    m = piece()
    p = m.part()

    def peel(s):
        c = ramp(s.y / 0.03, (0, "27305c"), (0.5, "3f4f8a"), (1, "6f82b8"))
        c = lay(c, "a9b6dc", 0.4 * ease(0.1, 0.7, noise(s.p, 34, 1)))
        return lay(c, "1b2148", ease(0.0085, 0.006, s.r) * (s.y > 0.015))

    p.lathe([(0, 0), (0.012, 0.002), (0.0205, 0.012), (0.0195, 0.022), (0.012, 0.031), (0.006, 0.032), (0, 0.028)], 9, peel, crease=70)
    heap(m, p, 24, 0.1, 0.05, seed=2, under="33406f", size=0.034, tumble=70)
    return m


@entry("cook-pan-mushrooms", "Pan of mushrooms", (24, 38), raw="Pale slices tipped into the pan with a knob of butter.", cooked="Browned in butter, with a little parsley. Fits a frying pan or a plate.", burnt="Shrivelled and black.")
def pan_mushrooms(state):
    m = piece(mat="gloss" if state == "cooked" else "satin", rough={"gloss": 0.38})
    rng = Random(7)
    p, q = m.part(), m.part()
    for part, _turn in ((p, 0), (q, 1)):
        with part.at(scale=0.62 if state != "burnt" else 0.54):
            mushroom_slice(part, state != "raw")
    dark = {"raw": 1.0, "cooked": 1.0, "burnt": 0.27}[state]
    count = 17
    for i in range(count):
        t = (i + 0.4) / count
        a, r = i * 2.39996, 0.1 * t**0.5
        y = 0.036 * (1 - t) ** 0.8
        lean = 24 if i % 3 else 52
        k = dark * rng.uniform(0.86, 1.0)
        m.place(p if i % 2 else q, (r * sin(a), 0.004 + y, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-lean, lean) * (0.4 if t > 0.7 else 1), rng.uniform(-14, 14)), rng.uniform(0.9, 1.1), tint=(255 * k, 255 * k * (0.96 if state != "burnt" else 0.92), 255 * k * (0.92 if state != "burnt" else 0.9)))
    if state == "raw":
        m.slab((0.012, 0.047, 0.006), (0.046, 0.017, 0.04), lambda s: lay(shade(s.fill("f7dd7e"), 0.035 * noise(s.p, 16, 1)), "fff3b8", 0.6 * ease(0.008, 0.002, s.edge)), r=0.009, b=0.005, seg=3, soft=2, R=spin(24, 6), mat="gloss")
    if state == "cooked":
        m.lathe([(0.112, 0.0), (0.117, 0.002), (0.106, 0.0045), (0, 0.0045)], 34, lambda s: lay(shade(s.fill("b8791f"), 0.08 * noise(s.p, 12, 1)), "eebf5c", 0.6 * ease(0.1, 0.6, noise(s.p, 14, 3))), shape=lambda a, r, y: (r * (1 + 0.08 * np.cos(3 * a) + 0.05 * np.cos(5 * a + 1)), y))
        scatter_leaves(m, 16, 0.1, lambda r: 0.012 + 0.04 * (1 - r / 0.12), rng)
    m.socket("top", (0, 0.05, 0))
    return m


def scatter_leaves(m, count, R, height, rng, tone_="4f9a2e", size=0.017):
    p = m.part()
    leaf(p, size, size * 0.72, lambda s: lay(s.fill(tone_), tone(tone_, 0.5), 0.6 * ease(0.3, 0.0, np.abs(s.x) / (size * 0.36))), curl=0.2, cup=0.3, rows=2, cols=2, density=0.8)
    for i in range(count):
        a, r = i * 2.39996 + 0.7, R * ((i + 0.4) / count) ** 0.5
        m.place(p, (r * sin(a), height(r), r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-30, 30), rng.uniform(-20, 20)), rng.uniform(0.8, 1.25))


@entry("cook-garnish", "Finishing garnish", (24, 50), parsley="Chopped parsley to scatter over eggs, soup or fish.", chives="Snipped chives.", chilli_flakes="Dried chilli flakes, for avocado toast.", pepper="Cracked black pepper.", seeds="Mixed sesame seeds.")
def garnish(state):
    m = piece(mat="satin")
    rng = Random(9)
    if state == "parsley":
        scatter_leaves(m, 26, 0.085, lambda r: 0.004, rng)
    else:
        p, q = m.part(), m.part()
        if state == "chives":
            for part, (a, b) in ((p, ("6fae42", "3f8a32")), (q, ("8cc45c", "4f9a3a"))):
                part.lathe([(0.003, -0.012), (0.0058, -0.012), (0.0058, 0.012), (0.003, 0.012), (0.003, -0.012)], 7, lambda s, a=a, b=b: ramp(s.r / 0.0058, (0.5, a), (1, b)), crease=40, density=0.7)
        elif state == "chilli-flakes":
            for part, c in ((p, "c62a1c"), (q, "e2703a")):
                part.prism([(-0.0075, -0.004), (0.003, -0.0062), (0.0085, 0.001), (0.001, 0.0066)], [(0, 0), (0.0008, 0.0018)], c, bottom=False, density=0.7)
        elif state == "pepper":
            for part, c in ((p, "2b2528"), (q, "5a4a42")):
                part.lathe([(0, -0.003), (0.0042, -0.001), (0.0036, 0.0022), (0, 0.0034)], 5, c, crease=40, density=0.7)
        else:
            for part, c in ((p, "f3e2b8"), (q, "2f2a30")):
                part.lathe([(0, 0), (0.0036, 0.0006), (0.0034, 0.0024), (0, 0.0034)], 6, c, shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * 1.8), crease=80, density=0.7)
        n = {"chives": 24, "chilli-flakes": 34, "pepper": 40, "seeds": 44}[state]
        for i in range(n):
            a, r = i * 2.39996, 0.085 * ((i + 0.4) / n) ** 0.5
            tip = 90 + rng.uniform(-12, 12) if state == "chives" else rng.uniform(-14, 14)
            m.place(p if rng.random() < 0.6 else q, (r * sin(a) + rng.uniform(-0.006, 0.006), 0.0055 if state == "chives" else 0.0012 if state != "pepper" else 0.003, r * cos(a)), spin(rng.uniform(0, 360), tip), rng.uniform(0.75, 1.3))
    return m


__all__ = ["BATON", "chips_pile", "floret", "lettuce_whole", "lobed", "mushroom_whole", "onion_whole", "potato_whole", "scatter_leaves", "unit", "rgb", "rot", "tomato_whole"]

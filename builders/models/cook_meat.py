"""Meat, fish, eggs and dairy, each through its cooking stages.

Every stage shares one pivot, so swapping raw for cooked never moves the food.
`top` marks where the next layer of a burger or sandwich rests.
"""

from cook import entry
from cook_shapes import (
    Random,
    V,
    chunk,
    cos,
    curve,
    disc,
    ease,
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
    shade,
    sin,
    skin,
    spin,
    tau,
    tone,
    unit,
)
from handpaint import Piece, inset, lobed

FLAT = (24, 44)


def piece(sheet=256, **kw):
    kw.setdefault("mat", "satin")
    kw.setdefault("ao", 0.03)
    return Piece(sheet, **kw)


def rim_distance(outline):
    from shapely import LinearRing, distance, points

    ring = LinearRing(outline)
    return lambda p: distance(points(p[:, 0], p[:, 2]), ring)


def slab_of(m, outline, h, paint, *, b=0.008, soft=2, y=0.0, mat=None, dome=0.0, density=1.0):
    """A cut of meat: an outline with rounded edges and a slightly swollen top."""
    o = np.asarray(outline, float)
    q = np.linspace(0, pi / 2, soft + 1)
    rows = [(b * (1 - sin(t)), y + b * (1 - cos(t))) for t in q] + [(b * (1 - cos(t)), y + h - b * (1 - sin(t))) for t in q]
    edge = rim_distance(o)
    if not dome:
        m.prism(o, rows, paint, edge=edge, mat=mat, density=density)
        return
    m.prism(o, rows, paint, top=False, edge=edge, mat=mat, density=density)
    ring = inset(o, b)
    c = ring.mean(0)
    P = [[(*(c + (p - c) * k)[:1], y + h + dome * (1 - k * k), (c + (p - c) * k)[1]) for p in ring] for k in (1, 0.72, 0.38, 0)]
    P = np.array(P)
    m.grid(np.concatenate((P, P[:, :1]), 1), paint, planar=True, edge=edge, mat=mat, density=density)


def grill_marks(s, c, tone_="2f1710", gap=0.05, turn=0.6, amount=0.8, width=0.17):
    q = (s.x * cos(turn) + s.z * sin(turn)) / gap + 0.12 * noise(s.p, 12, 9)
    d = np.abs(q - np.round(q))
    top = ease(0.55, 0.85, np.abs(s.m[:, 1]))
    return lay(c, tone_, amount * ease(width, width * 0.45, d) * top * (0.75 + 0.35 * noise(s.p, 26, 4)))


# Beef


def mince(state, seed=0):
    base, fat, dark = {"raw": ("cf5f61", "eda9a0", "9e383f"), "cooked": ("7d4528", "a8693d", "4a2415"), "burnt": ("2e2422", "4d3d37", "171213")}[state]

    def paint(s):
        n = noise(s.p, 34, seed, 2)
        c = shade(s.fill(base), 0.10 * noise(s.p, 9, seed + 2))
        c = lay(c, fat, 0.75 * ease(0.22, 0.6, n))
        c = lay(c, dark, 0.6 * ease(-0.2, -0.65, n))
        return c

    return paint


@entry("cook-patty", "Burger patty", (24, 34), raw="A thick raw patty.", cooked="Browned, with grill marks.", burnt="Charred black at the edges and past saving.")
def patty(state):
    m = piece()
    meat = mince(state)

    def paint(s):
        c = meat(s)
        if state != "raw":
            c = grill_marks(s, c, "2b150d" if state == "cooked" else "0f0c0d")
        if state == "cooked":
            c = lay(c, "c98a52", 0.35 * ease(0.45, 0.9, s.n[:, 1]) * ease(0.1, 0.6, noise(s.p, 20, 7)))
        return c

    r = 0.158
    wobble = lambda a, q, y: (q * (1 + 0.018 * np.cos(5 * a + 1) + 0.012 * np.cos(9 * a) + 0.008 * np.cos(14 * a + 2)), y + 0.002 * np.cos(4 * a) * (q > 0.05))  # noqa: E731
    profile = np.array([(0, 0), (0.86, 0), (0.95, 0.005), (0.995, 0.015), (1, 0.026), (0.985, 0.036), (0.93, 0.045), (0.8, 0.049), (0.45, 0.0475), (0, 0.047)])
    m.lathe(profile * (r, 1), 40, paint, shape=wobble, mat="satin" if state == "cooked" else "matt")
    m.socket("top", (0, 0.046, 0))
    return m


def steak_outline(k=1.0):
    p = [(-0.15, 0.02), (-0.13, 0.075), (-0.07, 0.1), (0.0, 0.098), (0.07, 0.108), (0.135, 0.086), (0.168, 0.03), (0.158, -0.035), (0.11, -0.075), (0.045, -0.082), (-0.02, -0.092), (-0.085, -0.088), (-0.135, -0.05)]
    from softform import catmull

    q = np.array(p + p[:3])
    return catmull([(x, z, 0) for x, z in q], 3)[3 : 3 + 3 * len(p), :2] * k


@entry("cook-steak", "Steak", FLAT, raw="A raw sirloin with a white strip of fat.", rare="Seared outside and still pink at the edge.", medium="Brown with crossed grill marks.", well_done="Dark brown all through.", burnt="Charred black.")
def steak(state):
    m = piece()
    base, side, dark, fat = {
        "raw": ("a2383a", "922f33", "7a232a", "f1dcc8"),
        "rare": ("8a4a2e", "c2504a", "4a2416", "eed0a0"),
        "medium": ("754026", "a35a45", "3a1c11", "e5bd84"),
        "well-done": ("553020", "4d2a1c", "2a1610", "c4935a"),
        "burnt": ("2a2221", "201a1a", "120f10", "4e4038"),
    }[state]
    o = steak_outline()

    def paint(s):
        top = np.abs(s.m[:, 1]) > 0.5
        c = np.where(top[:, None], s.fill(base), s.fill(side))
        c = shade(c, 0.09 * noise(s.p, 14, 1))
        vein = np.abs(noise(s.p * (1, 1, 1.5), 13, 3, 1))
        c = lay(c, "eaa7a0" if state == "raw" else tone(base, 0.3), (0.7 if state == "raw" else 0.35) * ease(0.05, 0.015, vein) * ease(-0.1, 0.4, noise(s.p, 8, 6)))
        if state not in ("raw",):
            c = grill_marks(s, c, dark, 0.056, 0.75, 0.85)
            if state in ("medium", "well-done"):
                c = grill_marks(s, c, dark, 0.056, 0.75 + pi / 2, 0.6)
            c = lay(c, tone(base, 0.45), 0.3 * ease(0.2, 0.8, noise(s.p, 18, 5)) * top)
        # The strip of fat follows the back edge.
        fatty = ease(0.021, 0.013, s.edge + 0.05 * ease(0.0, -0.09, -s.z + 0.02) + (s.z > -0.02) * 0.04)
        return lay(c, shade(s.fill(fat), 0.06 * noise(s.p, 24, 2)), 0.95 * fatty) if state != "burnt" else lay(c, fat, 0.5 * fatty)

    slab_of(m, o, 0.05, paint, b=0.014, soft=2, dome=0.004, mat="satin")
    m.socket("top", (0, 0.053, 0))
    return m


@entry("cook-mince", "Mince", (24, 30), raw="A heap of raw mince.", cooked="Browned mince for tacos and pasta sauce.", burnt="Dried out and black.")
def mince_heap(state):
    m = piece()
    parts = []
    for k in range(3):
        p = m.part()
        p.lathe(curve([(0, -0.016), (0.013, -0.011), (0.017, 0.002), (0.011, 0.014), (0, 0.017)], 1), 7, mince(state, k), shape=lambda a, r, y, k=k: (r * (1 + 0.15 * np.cos(2 * a + k)) * 1.25, y), crease=88)
        parts.append(p)
    base = {"raw": "b04a4e", "cooked": "5e3320", "burnt": "1f1819"}[state]
    heap(m, parts, 46, 0.125, 0.07, seed=3, under=base, size=0.03)
    return m


@entry("cook-meatballs", "Meatballs", (24, 34), raw="Five raw meatballs.", cooked="Browned all over.", burnt="Rolled in the pan far too long.")
def meatballs(state):
    m = piece()
    p = m.part()
    paint = mince(state, 2)
    p.lathe(curve([(0, 0), (0.026, 0.003), (0.047, 0.026), (0.048, 0.052), (0.03, 0.081), (0, 0.088)], 2), 16, paint, shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(3 * a) + 0.02 * np.cos(7 * a + 40 * y)), y))
    for i in range(5):
        a, r = i * tau / 4 + 0.4, 0.068 if i < 4 else 0
        m.place(p, (r * sin(a), 0 if i < 4 else 0.058, r * cos(a)), spin(i * 77, 0))
    return m


# Pork


@entry("cook-bacon", "Bacon", FLAT, raw="Two raw streaky rashers.", cooked="Crisp and rippled.", burnt="Brittle black strips.")
def bacon(state):
    m = piece(mat="satin")
    lean, fat, edge, ripple = {"raw": ("c84f58", "f6d9c9", "b03a47", 0.35), "cooked": ("96392a", "e2a263", "6b2318", 1.0), "burnt": ("2d2020", "54423a", "171112", 1.15)}[state]
    for k, (z, yaw) in enumerate(((-0.052, 5), (0.052, -6))):
        t, u = np.linspace(-1, 1, 25)[:, None], np.linspace(-1, 1, 4)[None]
        x = 0.165 * t * (1 if state == "raw" else 0.93)
        wide = 0.044 * (1 + 0.07 * np.sin(9 * t + k)) * (1 if state == "raw" else 0.86)
        y = 0.012 + 0.0095 * ripple * np.sin(13 * t + 2 * k + 0.5 * u)
        P = np.stack((np.broadcast_to(x, (25, 4)), np.broadcast_to(y, (25, 4)), u * wide + 0.006 * np.sin(5 * t + k)), -1)

        def paint(s, k=k):
            v = s.z / 0.042 + 0.16 * noise(s.p * (1, 0, 0.4), 11, 2 + k)
            c = s.fill(lean)
            c = lay(c, fat, ease(0.45, 0.62, np.abs(v - 0.1) % 0.95) + ease(0.72, 0.88, np.abs(v)))
            c = shade(c, 0.1 * noise(s.p, (9, 30, 40), 4 + k))
            c = lay(c, edge, 0.5 * ease(0.86, 1.0, np.abs(v)))
            return shade(c, 0.14 * np.sin(13 * s.x / 0.16 + 2 * k) * (state != "raw"))

        with m.at((0, 0, z), spin(yaw)):
            m.sheet_of(P, paint, 0.007)
    m.socket("top", (0, 0.02, 0))
    return m


@entry("cook-sausage", "Sausage", (20, 34), raw="A plump raw sausage, lying along X.", cooked="Browned, with grill marks.", burnt="Split and blackened.")
def sausage(state):
    m = piece(mat="gloss" if state != "burnt" else "satin", rough={"gloss": 0.4})
    base, lit, dark = {"raw": ("d98a7c", "f0b3a2", "b9655c"), "cooked": ("9c4a24", "cf7f42", "57230f"), "burnt": ("30211d", "54403a", "120e0f")}[state]

    def paint(s):
        c = lay(shade(s.fill(base), 0.09 * noise(s.p, 18, 1)), lit, 0.55 * ease(0.2, 0.9, s.n[:, 1]))
        if state == "raw":
            return lay(c, "f7d6c6", 0.5 * ease(0.4, 0.7, noise(s.p, 44, 3)))
        q = s.x / 0.043 + 0.35 * s.z / 0.03
        return lay(c, dark, 0.8 * ease(0.2, 0.08, np.abs(q - np.round(q))) * ease(0.1, 0.5, s.n[:, 1]) + 0.4 * ease(0.3, 0.8, noise(s.p, 24, 6)))

    m.tube([(-0.155, 0.036, 0.012), (-0.09, 0.037, -0.004), (0, 0.037, -0.01), (0.09, 0.037, -0.004), (0.155, 0.036, 0.012)], [0.032, 0.0365, 0.036, 0.0365, 0.032], paint, 18, steps=3)
    for x in (-0.176, 0.176):
        m.tube([(x, 0.036, 0.016), (x * 1.09, 0.038, 0.019)], [0.011, 0.007], dark, 7)
    m.socket("top", (0, 0.074, -0.006))
    return m


@entry("cook-ham", "Ham", FLAT, joint="A glazed ham joint with a scored rind.", sliced="Three folded slices, one layer of a sandwich.")
def ham(state):
    m = piece()
    if state == "joint":

        def rind(s):
            c = ramp(s.w[:, 1] / 0.2, (0, "9c4a26"), (0.5, "cf7a35"), (1, "e8a24a"))
            u, v = (s.a * 7 / tau + s.y / 0.05), (s.a * 7 / tau - s.y / 0.05)
            d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
            c = lay(c, "7a3318", 0.75 * ease(0.09, 0.03, d))
            clove = np.maximum(np.abs(u - np.floor(u) - 0.5), np.abs(v - np.floor(v) - 0.5))
            return lay(c, "3a1c12", ease(0.1, 0.05, clove))

        def face(s):
            r = s.r / 0.095
            c = ramp(r, (0, "ee9f98"), (0.7, "e58a86"), (0.84, "e07f7c"), (0.9, "fbe3d2"), (1, "c97a3c"))
            c = lay(c, "f7c9bd", 0.5 * ease(0.3, 0.7, noise(s.p, 18, 2)) * (r < 0.84))
            return lay(c, "fdf2e4", ease(0.2, 0.15, r))

        with m.at((-0.02, 0.098, 0), spin(roll=-90)):
            m.lathe(curve([(0.095, -0.12), (0.1, -0.09), (0.1, 0.0), (0.09, 0.08), (0.05, 0.13), (0.026, 0.142)], 3), 26, rind, mat="gloss")
            m.lathe([(0, -0.122), (0.095, -0.12)], 26, face)
            m.tube([(0, 0.13, 0), (0, 0.18, 0), (0, 0.2, 0)], [0.022, 0.017, 0.026], "f4e7cd", 10)
        return m
    p = m.part()
    a = np.linspace(0, tau, 29)
    q = np.array([0, 0.4, 0.75, 1.0])[:, None]
    P = np.stack((0.1 * q * np.sin(a) * 1.15, 0.006 + 0.007 * q**2 * np.sin(3 * a), 0.1 * q * np.cos(a)), -1)
    P[:, -1] = P[:, 0]
    p.grid(P, lambda s: lay(shade(lay(s.fill("ee9d98"), "f9cdc0", 0.6 * ease(0.2, 0.7, noise(s.p, 16, 3))), 0.04 * noise(s.p, 40, 1)), "fbe6d6", ease(0.088, 0.1, np.hypot(s.x / 1.15, s.z))), planar=True, mat="leaf")
    for i, (x, z, yaw) in enumerate(((-0.05, -0.03, 10), (0.055, -0.01, 130), (0.0, 0.05, 250))):
        m.place(p, (x, 0.005 * i, z), spin(yaw))
    m.socket("top", (0, 0.02, 0))
    return m


@entry("cook-pepperoni", "Pepperoni", (22, 34), whole="A cured sausage with a few slices cut.", sliced="Slices scattered to fit a pizza.", baked="Curled and crisp at the rim.", views={"sliced": (24, 50), "baked": (24, 50)})
def pepperoni(state):
    m = piece()

    def face(R, hot):
        def paint(s):
            c = shade(s.fill("b8362c" if not hot else "a22a20"), 0.06 * noise(s.p, 20, 1))
            c = lay(c, "f3c2ac" if not hot else "e39a74", 0.85 * ease(0.24, 0.42, noise(s.p, 74, 3, 1)))
            return lay(c, "8a1f1c" if not hot else "5a1610", 0.8 * ease(0.82, 0.96, s.r / R))

        return paint

    if state == "whole":

        def rind(s):
            c = shade(s.fill("8f2a24"), 0.1 * noise(s.p, 20, 2))
            return lay(c, "e9c9b4", 0.55 * ease(0.3, 0.6, noise(s.p, 62, 5)))

        with m.at((-0.02, 0.048, 0), spin(roll=-90)):
            m.lathe(curve([(0.046, -0.1), (0.048, 0.0), (0.045, 0.09), (0.026, 0.125), (0.01, 0.132)], 2), 20, rind)
            m.lathe([(0, -0.1005), (0.046, -0.1)], 20, face(0.046, False))
            m.tube([(0, 0.13, 0), (0, 0.15, 0)], [0.011, 0.007], "c9b08a", 6)
        p = m.part()
        disc(p, 0.046, 0.009, face(0.046, False), n=20)
        m.place(p, (-0.16, 0.036, 0.002), spin(roll=62))
        m.place(p, (-0.19, 0.022, 0.012), spin(roll=28))
        return m
    hot = state == "baked"
    p = m.part()
    if hot:
        p.lathe([(0.0, 0.004), (0.03, 0.005), (0.043, 0.012), (0.045, 0.011), (0.043, 0.004), (0.03, 0.0), (0, 0)][::-1], 18, face(0.045, True), mat="gloss")
    else:
        disc(p, 0.045, 0.007, face(0.045, False), n=18)
    for i in range(9):
        a, r = (i * tau / 7 + 0.3, 0.148) if i < 7 else (i * pi + 0.7, 0.052)
        m.place(p, (r * sin(a), 0.001, r * cos(a)), spin(i * 47, (i % 3 - 1) * 2, 2))
    return m


# Poultry


@entry("cook-chicken", "Whole chicken", (32, 24), raw="Trussed and ready for the oven.", roast="Golden, with a crisp back.", burnt="Forgotten in the oven.")
def chicken(state):
    m = Piece(512, ao=0.06, mat="satin" if state != "roast" else "gloss", rough={"gloss": 0.42})
    base, lit, dark = {"raw": ("eebfa4", "fbe0cc", "cf8f7c"), "roast": ("c5752c", "efb04e", "7f3f16"), "burnt": ("35241c", "5f4433", "15100f")}[state]

    def paint(p, n):
        c = np.repeat(rgb(base)[None], len(p), 0)
        c = shade(c, 0.07 * noise(p, 11, 1))
        c = lay(c, dark, 0.6 * ease(-0.1, -0.8, n[:, 1]) + 0.35 * ease(0.1, 0.7, noise(p, 8, 4)) * (state != "raw"))
        return lay(c, lit, 0.7 * ease(0.35, 1.0, n[:, 1]) * ease(-0.5, 0.4, noise(p, 9, 6)))

    from softform import ball, bone

    # The bird lies on its back with the legs towards +Z.
    parts = [ball((0, 0.092, -0.02), (0.112, 0.084, 0.15)), ball((0, 0.128, -0.045), (0.086, 0.062, 0.1)), ball((0, 0.075, -0.165), (0.045, 0.035, 0.03))]
    for s in (-1, 1):
        parts += [ball((s * 0.098, 0.092, 0.062), (0.054, 0.06, 0.074)), bone((s * 0.1, 0.105, 0.1), (s * 0.062, 0.14, 0.196), 0.043, 0.017)]
        # Wings folded back along each side.
        parts += [bone((s * 0.112, 0.085, -0.1), (s * 0.158, 0.05, -0.035), 0.027, 0.023), bone((s * 0.158, 0.05, -0.035), (s * 0.15, 0.035, 0.04), 0.021, 0.013)]
    m.blend(parts, 0.0195, paint, soft=0.0085)
    for s in (-1, 1):
        m.tube([(s * 0.062, 0.14, 0.19), (s * 0.052, 0.149, 0.224)], [0.0135, 0.0125], "f3e4c4" if state != "burnt" else "4a3a30", 8)
        for k in (-1, 1):
            m.lathe(curve([(0, 0), (0.0135, 0.004), (0.0155, 0.014), (0, 0.024)], 1), 8, "f8ecd2" if state != "burnt" else "4a3a30", at=(s * 0.052 + k * 0.009, 0.149, 0.22), R=spin(pitch=78, roll=0))
    m.tube([(-0.078, 0.148, 0.186), (-0.04, 0.165, 0.196), (0.04, 0.165, 0.196), (0.078, 0.148, 0.186)], 0.0055, "f1e6cf" if state == "raw" else "8a6238", 6)
    return m


@entry("cook-drumstick", "Drumsticks", (26, 32), raw="Two raw chicken legs.", fried="Crisp and golden from the fryer.", burnt="Black and smoking.")
def drumstick(state):
    m = piece(mat="satin")
    base, lit, dark = {"raw": ("efb9a2", "fadccb", "d48f80"), "fried": ("c97c2e", "f0b654", "8a4818"), "burnt": ("33241d", "5a4335", "15100f")}[state]
    p = m.part()

    def paint(s):
        bump = noise(s.p, 34 if state != "raw" else 14, 3)
        c = shade(s.fill(base), 0.08 * noise(s.p, 12, 1))
        c = lay(c, lit, 0.75 * ease(0.1, 0.6, bump))
        return lay(c, dark, 0.65 * ease(-0.15, -0.6, bump))

    rough = 0.05 if state != "raw" else 0.0
    p.lathe(curve([(0, -0.09), (0.03, -0.084), (0.056, -0.05), (0.06, -0.012), (0.045, 0.035), (0.026, 0.07), (0.019, 0.095), (0.016, 0.1)], 3), 20, paint, shape=lambda a, r, y: (r * (1 + 0.05 * np.cos(2 * a) + rough * np.sin(6 * a + 60 * y) * np.sin(90 * y + 3 * a)), y))
    bone_ = "f6ead0" if state != "burnt" else "4d3d33"
    p.tube([(0, 0.09, 0), (0, 0.14, 0)], [0.0135, 0.0125], bone_, 9)
    for s in (-1, 1):
        p.lathe(curve([(0, -0.012), (0.014, -0.006), (0.0145, 0.006), (0, 0.014)], 1), 9, bone_, at=(s * 0.0095, 0.147, 0))
    with m.resting():
        m.place(p, (-0.012, 0.055, -0.052), spin(16) @ spin(roll=-90))
    with m.resting():
        m.place(p, (0.012, 0.055, 0.058), spin(200) @ spin(roll=-90) @ spin(60))
    return m


# Fish


def fish_scales(s, back, belly, scale):
    up = s.w[:, 1]
    c = ramp(up / 0.13, (0, belly), (0.4, belly), (0.62, scale), (1, back))
    u, v = s.x / 0.021, up / 0.017 + 0.5 * (np.round(s.x / 0.021) % 2)
    d = np.hypot(u - np.round(u) + 0.18, (v - np.round(v)) * 1.0)
    return lay(c, tone(back, -0.15), 0.3 * ease(0.36, 0.5, d) * ease(0.02, 0.05, up) * (s.x < 0.09))


@entry(
    "cook-fish",
    "Fish",
    (18, 28),
    whole="A whole blue-backed fish, lying along X.",
    fillet="A skinned white fillet.",
    battered="Dipped in pale batter, ready to fry.",
    fried="Crisp golden batter.",
    burnt="Dark and dry from the fryer.",
    views={"fillet": (24, 42), "battered": (24, 42), "fried": (24, 42), "burnt": (24, 42)},
)
def fish(state):
    m = piece()
    if state == "whole":
        from softform import catmull

        t = np.array([-0.22, -0.2, -0.15, -0.08, 0.0, 0.08, 0.14, 0.18, 0.205])
        hy = np.array([0.018, 0.022, 0.034, 0.054, 0.064, 0.061, 0.049, 0.032, 0.012])
        wz = np.array([0.008, 0.011, 0.018, 0.03, 0.036, 0.036, 0.031, 0.021, 0.008])
        rows = catmull(np.column_stack((t, hy, wz)), 2)
        n = 18
        a = np.linspace(0, tau, n + 1)[:-1]
        rings = [np.column_stack((np.full(n, x), 0.062 + h * np.cos(a), -w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.9)) for x, h, w in rows]

        def body(s):
            c = fish_scales(s, "39658a", "eef0e6", "8fb4c4")
            head = ease(0.098, 0.106, s.x + 0.02 * np.cos((s.y - 0.06) * 30))
            c = lay(c, "6b96ab", 0.5 * head)
            c = lay(c, "2c4f6d", 0.7 * ease(0.005, 0.002, np.abs(s.x + 0.02 * np.cos((s.y - 0.06) * 30) - 0.1)) * ease(0.015, 0.03, s.y) * ease(0.115, 0.1, s.y))
            c = lay(c, "e3997f", 0.35 * ease(0.03, 0.0, np.abs(s.y - 0.052)) * ease(-0.18, 0, s.x))
            d = np.hypot(s.x - 0.152, s.y - 0.078)
            c = lay(c, "fbf6df", ease(0.0165, 0.0145, d))
            c = lay(c, "1d2430", ease(0.0105, 0.0085, d))
            c = lay(c, "ffffff", ease(0.0045, 0.003, np.hypot(s.x - 0.156, s.y - 0.082)))
            return lay(c, "3a4a58", 0.8 * ease(0.004, 0.0015, np.abs(s.y - 0.052 + (0.2 - s.x) * 0.25)) * (s.x > 0.172))

        m.loft(rings, body, mat="gloss", density=1.3)

        def fin(s):
            return lay(shade(s.fill("4f84a3"), 0.2 * np.sin((s.x * 0.5 + s.y) * 520)), "a9cbd6", 0.4 * ease(0.1, 0.6, noise(s.p, 14, 2)))

        def blade(pts, thick=0.007):
            pts = np.array(pts, float)
            with m.at((0, 0, 0), spin(pitch=-90)):
                m.prism(np.column_stack((pts[:, 0], pts[:, 1])) * (1, 1), [(0.002, -thick / 2), (0, 0), (0.002, thick / 2)], fin)

        # Fins are cut in the upright plane: x along the fish, then height.
        with m.at((0, 0, 0)):
            for pts in (
                [(-0.2, 0.062), (-0.215, 0.08), (-0.27, 0.125), (-0.283, 0.118), (-0.255, 0.066), (-0.283, 0.01), (-0.27, 0.004), (-0.215, 0.046)],
                [(-0.09, 0.108), (-0.07, 0.14), (-0.02, 0.152), (0.05, 0.142), (0.075, 0.118), (0.0, 0.114)],
                [(-0.12, 0.024), (-0.11, 0.004), (-0.07, 0.0), (-0.05, 0.01), (-0.06, 0.02)],
            ):
                blade(pts)
        for s in (-1, 1):
            leaf(m, 0.075, 0.042, lambda q: shade(q.fill("5f94b0"), 0.2 * np.sin(q.z * 420)), curl=0.1, cup=0.1, tip=0.8, rows=4, cols=2, at=(0.075, 0.05, s * 0.033), R=spin(-90 - s * 28, 24))
        return m
    base, lit, dark = {"fillet": ("f6e6dc", "fffaf2", "e3b9a8"), "battered": ("f0dcae", "fbf0cf", "d9bd82"), "fried": ("d8912f", "f5bd55", "9c5a1c"), "burnt": ("4a2f1e", "6d4a30", "1f1512")}[state]
    o = np.array([(-0.2, 0.0), (-0.17, 0.045), (-0.1, 0.07), (0.0, 0.078), (0.1, 0.066), (0.17, 0.04), (0.21, 0.008), (0.17, -0.03), (0.09, -0.056), (0.0, -0.066), (-0.1, -0.06), (-0.17, -0.036)])
    from softform import catmull

    o = catmull([(x, z, 0) for x, z in np.vstack((o, o[:3]))], 3)[3 : 3 + 36, :2]

    def paint(s):
        n = noise(s.p, 30, 4)
        c = shade(s.fill(base), 0.05 * noise(s.p, 12, 1))
        if state == "fillet":
            flake = np.abs((s.x / 0.034 + 0.9 * np.abs(s.z) / 0.06) % 1 - 0.5)
            c = lay(c, dark, 0.55 * ease(0.09, 0.02, flake) * ease(0.02, 0.05, s.y))
            return lay(c, "e9b3a4", 0.5 * ease(0.012, 0.003, np.abs(s.z)) * ease(0.02, 0.05, s.y))
        c = lay(c, lit, 0.8 * ease(0.1, 0.55, n))
        c = lay(c, dark, 0.7 * ease(-0.1, -0.6, n) + 0.3 * ease(0.022, 0.005, s.edge))
        return c

    bump = 0.0 if state == "fillet" else 1.0
    before = len(m.patches)
    slab_of(m, o, 0.045, paint, b=0.018, soft=2, dome=0.012, mat="satin")
    if bump:
        # Batter puffs unevenly.
        for q in m.patches[before:]:
            d = 0.0035 * np.sin(q.W[..., 0] * 95 + 1) * np.sin(q.W[..., 2] * 120 + q.W[..., 1] * 60)
            q.W = q.W * 1.0
            q.W[..., 1] += np.where(q.W[..., 1] > 0.02, d, 0)
            q.L = q.W
            if q.ring is not None:
                q.W[..., 1] = q.W[..., 1].mean()
    m.socket("top", (0, 0.055, 0))
    return m


@entry("cook-salmon", "Salmon", FLAT, fillet="A thick raw fillet with its silver skin.", sliced="Thin slices for sushi and poke.", grilled="Seared, with crisp edges.", burnt="Charred right through.")
def salmon(state):
    m = piece(mat="gloss" if state in ("fillet", "sliced") else "satin", rough={"gloss": 0.42})
    base, stripe = {"fillet": ("f08a5c", "fbd3b8"), "sliced": ("f28f60", "fdddc6"), "grilled": ("dd8a58", "f4c49a"), "burnt": ("3d2820", "5a4034")}[state]

    def flesh(s):
        q = s.x / 0.026 + 0.55 * np.sin(s.z * 16) + 0.12 * noise(s.p, 14, 2)
        c = shade(s.fill(base), 0.06 * noise(s.p, 16, 1))
        c = lay(c, stripe, 0.85 * ease(0.13, 0.05, np.abs(q - np.round(q))))
        if state in ("grilled", "burnt"):
            c = grill_marks(s, c, "6b3018" if state == "grilled" else "120d0c", 0.06, 0.4, 0.8)
            c = lay(c, "a85a2c" if state == "grilled" else "181110", 0.6 * ease(0.03, 0.006, s.edge))
        return c

    if state == "sliced":
        p = m.part()
        slab_of(p, [(-0.075, 0.026), (-0.03, 0.036), (0.05, 0.034), (0.08, 0.016), (0.074, -0.02), (0.02, -0.034), (-0.05, -0.03), (-0.082, -0.006)], 0.013, flesh, b=0.004, soft=1)
        for i in range(4):
            m.place(p, ((i - 1.5) * 0.02, 0.003 + 0.004 * i, (i - 1.5) * 0.052), spin(8 * (i % 2) - 4, -12), tint=np.full(3, 255 * (0.93 + 0.023 * i)))
        return m
    o = [(-0.16, 0.055), (-0.1, 0.078), (0.02, 0.082), (0.12, 0.066), (0.165, 0.03), (0.158, -0.03), (0.09, -0.066), (-0.02, -0.074), (-0.12, -0.06), (-0.17, -0.02)]
    from softform import catmull

    o = catmull([(x, z, 0) for x, z in o + o[:3]], 3)[3 : 3 + 30, :2]
    skin_ = lambda s: lay(shade(s.fill("8fa0a8" if state != "burnt" else "2a2322"), 0.2 * np.sin(s.x * 260) * np.sin(s.z * 260)), "dfe7e8", 0.4 * ease(0.2, 0.7, noise(s.p, 18, 2)))  # noqa: E731
    slab_of(m, o, 0.016, skin_, b=0.004, soft=1)
    slab_of(m, np.asarray(o) * 0.985, 0.048, flesh, b=0.016, soft=2, y=0.014, dome=0.006)
    m.socket("top", (0, 0.066, 0))
    return m


@entry("cook-prawn", "Prawns", (20, 40), raw="Three grey-blue raw prawns.", cooked="Curled and pink.", tempura="Fried in a light crisp batter.")
def prawn(state):
    m = piece(mat="gloss" if state != "tempura" else "satin", rough={"gloss": 0.4})
    base, band, tail = {"raw": ("b9c4c0", "8a9c9f", "6f8f9c"), "cooked": ("f7b79a", "ee7448", "e2562f"), "tempura": ("f0c26a", "fbe3a4", "e2562f")}[state]
    p = m.part()

    def paint(s):
        c = shade(s.fill(base), 0.05 * noise(s.p, 24, 1))
        if state == "tempura":
            n = noise(s.p, 46, 3)
            return lay(lay(c, band, 0.8 * ease(0.1, 0.5, n)), "c98a34", 0.6 * ease(-0.1, -0.6, n))
        q = s.v * 7
        c = lay(c, band, 0.8 * ease(0.32, 0.5, np.abs(q - np.round(q))))
        return lay(c, "fdeee2", 0.5 * ease(0.2, 0.9, s.n[:, 1]) * (state == "cooked"))

    t = np.linspace(-0.4, 3.5, 11)
    path = [(0.052 * sin(q), 0.026, 0.052 * cos(q)) for q in t]
    p.tube(path, [0.02, 0.0265, 0.0275, 0.0265, 0.025, 0.023, 0.021, 0.0185, 0.016, 0.0135, 0.011], paint, 12, steps=2, squash=0.95)
    end = V(*path[-1])
    d = unit(V(*path[-1]) - V(*path[-2]))
    yaw = np.degrees(np.arctan2(d[0], d[2]))
    for k in (-1, 0, 1):
        leaf(p, 0.05, 0.022, lambda s: lay(s.fill(tail), tone(tail, 0.4), 0.7 * ease(0.03, 0.05, s.z)), curl=0.1, cup=0.2, rows=3, cols=2, at=end, R=spin(yaw + 26 * k, -8))
    for i in range(3):
        a = i * tau / 3 + 0.2
        m.place(p, (0.082 * sin(a), 0.001 + 0.002 * i, 0.082 * cos(a)), spin(np.degrees(a) + 40, 0, 0), 0.95)
    return m


# Eggs and dairy


@entry(
    "cook-egg",
    "Egg",
    (24, 28),
    whole="A speckled brown egg.",
    cracked="Raw yolk and clear white, fresh in the pan.",
    fried="Set white with a crisp frill and a runny yolk.",
    boiled="Two halves with jammy yolks.",
    beaten="Whisked egg that fills the mixing bowl to its `top` socket.",
    shells="Two halves of empty shell for the bin.",
    burnt="Brown lace and a hard grey yolk.",
    views={"cracked": FLAT, "fried": FLAT, "burnt": FLAT, "beaten": FLAT, "shells": (24, 36)},
)
def egg(state):
    m = piece(mat="gloss", rough={"gloss": 0.36})
    if state == "whole":

        def shell(s):
            c = ramp(s.w[:, 1] / 0.12, (0, "a86f48"), (0.5, "d39a6c"), (1, "e9bd92"))
            return lay(c, "8a5534", 0.5 * ease(0.42, 0.6, noise(s.p, 105, 3, 1)))

        with m.at((-0.004, 0.056, 0), spin(24) @ spin(roll=-78)):
            m.lathe(curve([(0, -0.066), (0.03, -0.06), (0.054, -0.028), (0.056, 0.004), (0.044, 0.042), (0.022, 0.07), (0, 0.078)], 2), 22, shell, mat="satin")
        return m
    if state == "beaten":
        # Sits at the bowl's `top` socket, so its surface is at Y = 0.
        def froth(s):
            c = lay(shade(s.fill("f6bf38"), 0.05 * noise(s.p, 9, 1)), "fde08a", 0.6 * ease(0.2, 0.9, np.sin(s.a * 2 - np.log(s.r + 0.03) * 7 + 0.5 * noise(s.p, 7, 3))))
            c = lay(c, "e09a1e", 0.5 * ease(0.16, 0.175, s.r))
            n = noise(s.p, 44, 5, 1)
            return lay(c, "fff4cc", 0.8 * ease(0.42, 0.5, n) * ease(0.62, 0.54, n))

        m.lathe([(0.1755, -0.0035), (0.168, -0.0015), (0.12, 0.0005), (0.06, 0.0015), (0, 0.002)], 34, froth, mat="gloss")
        rng = Random(3)
        for i in range(9):
            a, r, k = i * 2.39996, 0.15 * ((i + 0.6) / 9) ** 0.5, rng.uniform(0.005, 0.0095)
            m.lathe(np.array([(1, -0.2), (0.85, 0.45), (0.45, 0.85), (0, 1)]) * k, 9, lambda s, k=k: ramp(s.y / k, (0, "e9b43a"), (0.7, "fbdf86"), (1, "fffbe6")), at=(r * sin(a), 0, r * cos(a)), mat="gloss", crease=80, density=0.6)
        m.socket("top", (0, 0.002, 0))
        return m
    if state == "shells":

        def outside(s):
            c = ramp(s.y / 0.06, (0, "a86f48"), (0.5, "d39a6c"), (1, "e9bd92"))
            return lay(c, "8a5534", 0.5 * ease(0.42, 0.6, noise(s.p, 105, 3, 1)))

        for i, (x, z, R) in enumerate(((-0.062, 0.01, spin(20, 14, 8)), (0.066, -0.008, spin(160, 62, -10)))):
            jag = lambda a, r, y: (r, y + 0.008 * np.abs(((a * 11 / tau) % 1) - 0.5) * 2 * ease(0.034, 0.05, y))  # noqa: E731
            with m.resting():
                with m.at((x, 0.05, z), R):
                    m.lathe(curve([(0, 0), (0.024, 0.004), (0.046, 0.024), (0.0555, 0.05)], 2), 44, outside, shape=jag, crease=80)
                    m.lathe(np.array(curve([(0, 0.004), (0.022, 0.008), (0.043, 0.026), (0.0525, 0.05)], 2)), 44, lambda s: lay(shade(s.fill("fbf4e6"), 0.03 * noise(s.p, 20, 1)), "f6c04a", 0.6 * ease(0.03, 0.012, s.y) * ease(0.0, 0.4, noise(s.p, 20, 3))), shape=jag, flip=True, mat="gloss", crease=80)
        return m
    if state == "boiled":

        def face(s):
            r = np.hypot(s.x, s.z * 0.86 + 0.004)
            c = ramp(r, (0, "f59b1c"), (0.02, "f7a522"), (0.029, "e0861a"), (0.031, "fdf8ec"), (0.06, "fffdf6"))
            return lay(c, "ffd36a", 0.6 * ease(0.013, 0.004, np.hypot(s.x + 0.006, s.z - 0.006)))

        for i, (x, yaw) in enumerate(((-0.06, 12), (0.062, -30))):
            with m.at((x, 0, 0.012 * i), spin(yaw)):
                o = lambda a, r, y: (r * np.sin(a) * 0.9, y, r * np.cos(a) * (1.12 + 0.1 * np.cos(a)))  # noqa: E731
                m.lathe(curve([(0, 0), (0.03, 0.004), (0.05, 0.022), (0.054, 0.042)], 2), 22, "fbf7ec", shape=o)
                m.lathe([(0.054, 0.042), (0.05, 0.0445), (0, 0.0445)], 22, face, shape=o)
        return m
    white, frill, yolk, glow = {"cracked": ("eef0dc", "dfe6d0", "f5a31c", "ffd257"), "fried": ("fdf9ee", "d99a4a", "f6a01a", "ffd05a"), "burnt": ("8a6a48", "2f1e15", "8a6f3a", "a89058")}[state]
    R = 0.15 if state != "cracked" else 0.16

    def paint(s):
        k = 1 + 0.10 * np.cos(3 * s.a + 0.6) + 0.06 * np.cos(5 * s.a + 2) + 0.03 * np.cos(9 * s.a)
        q = s.r / (R * k)
        c = shade(s.fill(white), 0.03 * noise(s.p, 20, 1))
        if state == "cracked":
            c = lay(c, "c9d6bd", 0.5 * ease(0.5, 0.95, q))
        else:
            c = lay(c, frill, (0.9 if state == "burnt" else 0.75) * ease(0.86, 1.0, q + 0.06 * noise(s.p, 40, 2)))
            c = lay(c, "f0dcae" if state == "fried" else "5a3c26", 0.35 * ease(0.2, 0.7, noise(s.p, 22, 5)) * ease(0.4, 0.8, q))
        return c

    def shape(a, r, y):
        k = 1 + 0.10 * np.cos(3 * a + 0.6) + 0.06 * np.cos(5 * a + 2) + 0.03 * np.cos(9 * a)
        return r * k, y + (0.004 * np.cos(11 * a) * ease(0.1, 0.15, r) if state != "cracked" else 0)

    h = 0.012 if state != "cracked" else 0.008
    m.lathe([(0, 0), (R * 0.95, 0), (R, h * 0.4), (R * 0.965, h * 0.9), (R * 0.82, h), (R * 0.5, h * 1.35), (0, h * 1.6)], 44, paint, shape=shape, mat="gloss")
    m.lathe(
        curve([(0.052, h * 1.1), (0.05, h * 1.1 + 0.014), (0.036, h * 1.1 + 0.027), (0, h * 1.1 + 0.033)], 2),
        22,
        lambda s: lay(ramp(s.r / 0.052, (0, glow), (0.6, yolk), (1, tone(yolk, -0.14))), "fff1b8", 0.7 * ease(0.013, 0.006, np.hypot(s.x + 0.016, s.z + 0.012)) * (state != "burnt")),
        at=(0.012, 0, -0.008),
        mat="gloss",
    )
    m.socket("top", (0, h * 1.5, 0))
    return m


def cheese_paint(base="f3b32e", seed=0):
    return lambda s: lay(shade(s.fill(base), 0.04 * noise(s.p, 12, seed)), "ffdc7a", 0.4 * ease(0.01, 0.002, s.edge))


@entry("cook-cheese", "Cheese", (26, 24), block="A wedge with holes and a red wax rind.", sliced="A square slice, one layer of a burger.", melted="The same slice softened over what is below it.", grated="A heap of grated cheese.", views={"sliced": FLAT, "melted": FLAT})
def cheese(state):
    m = piece()
    if state == "block":

        def face(s):
            c = shade(s.fill("f4b93a"), 0.05 * noise(s.p, 11, 1))
            side = np.abs(s.m[:, 1]) < 0.5
            holes = ((0.03, 0.08, 0.018), (-0.03, 0.05, 0.022), (0.075, 0.045, 0.013), (-0.085, 0.09, 0.015), (0.01, 0.03, 0.01), (-0.06, 0.02, 0.012), (0.1, 0.09, 0.011))
            u = (0.125 - s.z) * 1.15 * np.where(s.x < 0, 1, -1) - 0.13 * np.where(s.x < 0, 1, -1)
            for x, y, r in holes:
                d = np.hypot(u - x, s.y - y)
                c = lay(c, "c98518", side * ease(r, r * 0.86, d))
                c = lay(c, "a86a12", side * 0.7 * ease(r * 0.95, r * 0.5, np.hypot(u - x, s.y - y - r * 0.3)))
            for x, z, r in ((0.02, -0.03, 0.02), (-0.04, 0.02, 0.014), (0.06, -0.07, 0.014), (-0.05, -0.07, 0.018), (0.005, 0.07, 0.01)):
                c = lay(c, "d9951f", ~side * ease(r, r * 0.8, np.hypot(s.x - x, s.z - z)))
            return lay(c, "ffe08a", 0.6 * ease(0.009, 0.002, s.edge))

        t = np.linspace(-0.62, 0.62, 9)
        arc = [(-0.25 * sin(q), 0.125 - 0.25 * cos(q)) for q in t]
        o = np.array([(0.0, 0.13), *arc])
        m.prism(o, [(0.004, 0), (0, 0.004), (0, 0.116), (0.004, 0.12)], face, edge=lambda p: np.minimum(rim_distance(o)(p) + np.minimum(p[:, 1], 0.12 - p[:, 1]), 1))
        P = np.array([[(x * k, y, (z - 0.125) * k + 0.125) for x, z in arc] for y, k in ((-0.0, 1.0), (0.0, 1.03), (0.12, 1.03), (0.12, 1.0))])
        m.grid(P, lambda s: shade(s.fill("b32c30"), 0.07 * noise(s.p, 14, 2)), mat="gloss", crease=40)
        return m
    if state == "grated":
        parts = []
        for k in range(3):
            p = m.part()
            t = np.linspace(-1, 1, 5)
            path = [(0.035 * q, 0.006 * (1 - q * q) * (k - 1), 0.007 * q * q) for q in t]
            p.tube(path, 0.0055, lambda s, k=k: shade(s.fill(("f7c64a", "f3b32e", "fad873")[k]), 0.05 * noise(s.p, 40, k)), 4, smooth=False, ends=(False, False), crease=30)
            parts.append(p)
        heap(m, parts, 70, 0.12, 0.062, seed=4, under="e8a62a", size=0.012, tumble=26)
        return m
    soft = state == "melted"
    n = 12
    u = np.linspace(-1, 1, n + 1)
    U, W = np.meshgrid(u, u)
    X_, Z_ = 0.148 * U, 0.148 * W
    r = np.hypot(X_, Z_)
    if soft:
        # Hangs over a round patty, with a drip at each corner.
        y = 0.004 - 0.075 * np.clip(r - 0.145, 0, 1) ** 1.05 / 0.06 * 0.9 - 0.0
        y = np.maximum(y, -0.05)
        pull = 1 - 0.18 * ease(0.15, 0.21, r)
        X_, Z_ = X_ * pull, Z_ * pull
    else:
        y = 0.004 - 0.022 * ease(0.15, 0.21, r)
    P = np.stack((X_, y, Z_), -1)
    m.sheet_of(P, lambda s: lay(shade(s.fill("f6b32a" if not soft else "f7ab22"), 0.04 * noise(s.p, 14, 1)), "ffd772", (0.5 if not soft else 0.35) * ease(0.012, 0.003, 0.148 - np.maximum(np.abs(s.x), np.abs(s.z)))), 0.008, mat="satin" if not soft else "gloss", crease=60)
    m.socket("top", (0, 0.008, 0))
    return m


@entry("cook-butter", "Butter", (28, 32), block="A block in half-open paper.", pat="A soft pat for toast and pancakes.")
def butter(state):
    m = piece(mat="satin")
    yellow = lambda s: lay(shade(s.fill("f7dd7e"), 0.035 * noise(s.p, 16, 1)), "fff3b8", 0.6 * ease(0.012, 0.003, s.edge))  # noqa: E731
    if state == "block":
        m.box((0.02, 0.006, 0), (0.24, 0.075, 0.105), yellow, 0.008)

        def paper(s):
            c = shade(s.fill("f4eee0"), 0.05 * noise(s.p, 20, 2))
            return lay(c, "3f6ea3", 0.9 * ease(0.46, 0.52, np.abs((s.x / 0.034) % 1 - 0.5) * 2) * (s.x < 0.0))

        m.box((-0.062, 0.002, 0), (0.12, 0.083, 0.113), paper, 0.006)
        P = np.array([[(-0.002 + 0.022 * k, 0.086 + 0.014 * k - 0.006 * k * k, z) for z in np.linspace(-0.055, 0.055, 7)] for k in (0, 0.5, 1.0, 1.4)])
        P[..., 1] += 0.004 * np.sin(P[..., 2] * 90)
        m.sheet_of(P, paper)
        return m
    m.slab((0, 0, 0), (0.07, 0.022, 0.062), yellow, r=0.012, b=0.007, seg=3, soft=2, mat="gloss")
    return m


@entry("cook-milk", "Milk", (24, 16), bottle="A glass bottle with a foil cap.", carton="A gabled carton with a blue wave.")
def milk(state):
    m = piece()
    if state == "bottle":

        def white(s):
            c = ramp(s.y / 0.3, (0, "e8e4da"), (0.1, "fbf8f0"), (0.7, "fffdf8"), (0.78, "cfe0df"), (1, "dcebea"))
            c = lay(c, "b9d3d4", 0.5 * ease(0.92, 1, np.sin(s.a + 0.6)))
            return lay(c, "ffffff", 0.8 * ease(0.985, 1, np.sin(s.a - 0.9)))

        m.lathe(curve([(0, 0.003), (0.05, 0), (0.063, 0.012), (0.064, 0.1), (0.063, 0.17), (0.046, 0.22), (0.034, 0.25), (0.034, 0.28)], 3), 24, white, mat="gloss")
        m.lathe([(0.0405, 0.276), (0.041, 0.292), (0.036, 0.3), (0, 0.302)], 22, lambda s: shade(s.fill("4f7fb5"), 0.16 * (np.sin(s.a * 22) > 0) * (s.y < 0.295)), mat="steel")
        return m
    from handpaint import Art

    art = Art(0.15, 0.24)
    art.poly([(-0.075, -0.12)] + [(x, -0.035 + 0.016 * sin(x * 60)) for x in np.linspace(-0.075, 0.075, 30)] + [(0.075, -0.12)], "3f79b5")
    art.poly([(-0.075, -0.12)] + [(x, -0.06 + 0.014 * sin(x * 60 + 1.5)) for x in np.linspace(-0.075, 0.075, 30)] + [(0.075, -0.12)], "2c5b91")
    art.text("MILK", 0, 0.045, 0.042, "2c5b91", bold=2.2)

    def card(s):
        c = shade(s.fill("fbf7ec"), 0.02 * noise(s.p, 14, 1))
        side = np.abs(s.m[:, 0]) > 0.6
        return art.over(c, np.where(side, -s.z * np.sign(s.m[:, 0]), s.x * np.sign(s.m[:, 2] + 1e-9)), s.y - 0.12)

    m.box((0, 0, 0), (0.15, 0.235, 0.15), card, 0.004, top=False)
    P = [[(-0.075, 0.232, 0.075), (0.075, 0.232, 0.075)], [(-0.075, 0.29, 0.006), (0.075, 0.29, 0.006)], [(-0.075, 0.318, 0.005), (0.075, 0.318, 0.005)], [(-0.075, 0.318, -0.005), (0.075, 0.318, -0.005)], [(-0.075, 0.29, -0.006), (0.075, 0.29, -0.006)], [(-0.075, 0.232, -0.075), (0.075, 0.232, -0.075)]]
    m.grid(np.array(P), lambda s: lay(shade(s.fill("fbf7ec"), 0.02 * noise(s.p, 14, 1)), "3f79b5", ease(0.286, 0.29, s.y)), crease=20)
    for s in (-1, 1):
        q = [(s * 0.075, 0.232, 0.075), (s * 0.075, 0.232, -0.075), (s * 0.06, 0.29, 0)]
        m.grid(np.array([[q[0], q[1]], [q[2], q[2]]]), "ece6d6", flip=s < 0)
    return m


@entry("cook-tofu", "Tofu", (28, 32), block="A smooth white block.", cubed="Cubes for soups and stir fries.", fried="Cubes with a golden skin.")
def tofu(state):
    m = piece()
    if state == "block":
        m.box((0, 0, 0), (0.24, 0.09, 0.16), lambda s: lay(shade(s.fill("f3ead2"), 0.03 * noise(s.p, 22, 1)), "fffaf0", 0.7 * ease(0.012, 0.002, s.edge)), 0.01)
        return m
    p = m.part()
    hot = state == "fried"
    chunk(p, (0.055, 0.05, 0.055), lambda s: lay(shade(s.fill("f3ead2" if not hot else "e2a94c"), 0.05 * noise(s.p, 30, 1)), "b5702a", (0.7 * ease(0.012, 0.002, s.edge) + 0.3 * ease(0.1, 0.6, noise(s.p, 26, 3))) * hot))
    rng = Random(3)
    for _i, (x, y, z) in enumerate([(-0.066, 0, -0.06), (0.002, 0, -0.072), (0.07, 0, -0.052), (-0.074, 0, 0.012), (0.068, 0, 0.018), (-0.036, 0, 0.074), (0.036, 0, 0.076), (0.0, 0, 0.004), (-0.026, 0.05, -0.026), (0.036, 0.05, 0.014)]):
        m.place(p, (x, y + 0.026, z), spin(rng.uniform(-28, 28)))
    return m


__all__ = ["Random", "chicken", "leafy", "lobed", "rot", "skin", "slab_of"]

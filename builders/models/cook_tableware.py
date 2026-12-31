"""Plates, glasses, serving pieces and takeaway packaging, standing on Y = 0.

A `top` socket marks the surface of the food or drink each piece holds.
"""

from cook import entry
from cook_paint import (
    BLUE,
    BRASS,
    CHERRY,
    CHINA,
    CREAM,
    OAK,
    TEAL,
    brass,
    china,
    cloth,
    enamel,
    steel,
    timber,
    tint,
)
from cook_shapes import Random, disc, leaf, leafy
from cook_tools import ON_SIDE, banded, cast, framed, glaze, pan, ring, rounding, strap
from handpaint import (
    Art,
    Piece,
    V,
    X,
    Y,
    cos,
    curve,
    ease,
    lay,
    noise,
    np,
    pi,
    ramp,
    rgb,
    rounded,
    shade,
    sin,
    spin,
    tau,
    unit,
)

SAUCE = ("a83217", "d4592a", "7d2110")


# Shared paint


def smears(s, c, marks, *, tones=SAUCE, seed=0):
    """Wiped sauce. Each mark is (x, z, angle, length, width), with fork tracks along it."""
    lo, hi, dark = tones
    for i, (x, z, a, long, wide) in enumerate(marks):
        a = np.radians(a)
        u, v = (s.x - x) * cos(a) + (s.z - z) * sin(a), -(s.x - x) * sin(a) + (s.z - z) * cos(a)
        v = v - 1.6 * u * u / long
        n = noise(np.column_stack((u, v, 0 * u)), (9, 34, 1), seed + i, 2)
        body = np.hypot(u / (long / 2), v / (wide / 2 * (1 + 0.35 * u / long)))
        k = ease(1.0, 0.72, body + 0.2 * n)
        tracks = ease(0.10, 0.22, np.abs((v / wide * 4.2) % 1 - 0.5)) if i % 2 == 0 else 1.0
        c = lay(c, hi, 0.92 * k * np.maximum(tracks, 0.12))
        c = lay(c, lo, 0.65 * k * tracks * ease(-0.5, 0.4, n))
        c = lay(c, dark, 0.5 * ease(0.10, 0.02, np.abs(body + 0.2 * n - 0.86)) * tracks)
    return c


def crumbs(m, spots, tones=("c98a45", "a9652c", "e0b070"), size=0.011, seed=0):
    """Scattered crusts, each with its own turn and size."""
    rng = Random(seed)
    kinds = []
    for t in tones:
        p = m.part()
        p.lathe([(0, 0), (0.72, 0.05), (1.0, 0.42), (0.7, 0.86), (0, 1.0)], 6, lambda s, t=t: shade(s.fill(t), 0.22 * noise(s.p, 1.6, 2) + 0.16 * s.n[:, 1]), mat="matt", shape=lambda a, r, y: (r * (1 + 0.2 * np.cos(2 * a + 1) + 0.12 * np.cos(3 * a)), y))
        kinds.append(p)
    for i, (x, y, z) in enumerate(spots):
        m.place(kinds[i % len(kinds)], (x, y, z), spin(rng.uniform(0, 360)), size * rng.uniform(0.6, 1.25))


def scrap(m, at, yaw=0, k=1.0):
    """A torn corner of lettuce."""
    leaf(m, 0.085 * k, 0.062 * k, leafy("4f8a28", "86b93e", "dcea9c", 0.085 * k, 0.062 * k, 4), curl=0.12, cup=0.34, tip=0.5, rows=5, cols=4, wave=0.006 * k, waves=6, at=at, R=spin(yaw, -4, 5))


def glass(tone="d5e9ea", rim=9.0):
    """Clear glass with two window highlights."""

    def paint(s):
        c = shade(s.fill(tone), 0.08 * s.n[:, 1])
        c = lay(c, "ffffff", 0.9 * ease(0.93, 0.99, np.cos(s.a + 0.75)) + 0.7 * ease(0.975, 1, np.cos(s.a - 0.75)))
        return lay(c, "ffffff", 0.9 * ease(rim - 0.006, rim - 0.002, s.y))

    return paint


def crystal(s):
    """Thick glass, for feet and lips. Solid, so the table never shows through it as a grey disc."""
    c = ramp(s.n[:, 1], (-1, "a9c3ca"), (0.0, "c4dade"), (0.6, "dcebec"), (1, "e8f3f3"))
    c = lay(c, "ffffff", 0.8 * ease(0.88, 0.99, np.cos(s.a + 0.75)) + 0.5 * ease(0.95, 1, np.cos(s.a - 0.9)))
    return lay(c, "9db9c1", 0.45 * ease(0.86, 1, np.cos(2 * s.a - 1.9)))


def lip(m, r, y, thick=0.0024, n=28, shape=None):
    """The bright rolled edge of a glass."""
    q = np.linspace(0, tau, 7)
    m.lathe(np.column_stack((r + thick * np.cos(q), y + thick * np.sin(q))), n, crystal, mat="gloss", density=0.6, shape=shape)


def drink(low, mid, top, lo, hi, *, fizz=0, seed=0, ring_tone=None):
    """A full glass: deep at the base, bright where light comes through, with an optional ring of bubbles."""

    def paint(s):
        t = (s.y - lo) / (hi - lo)
        c = ramp(t, (0, low), (0.55, mid), (0.95, top))
        c = lay(c, tint(top, 0.25), 0.4 * ease(0.8, 1, np.cos(s.a + 0.7)) * (t < 0.97))
        up = s.m[:, 1] > 0.6
        c = np.where(up[:, None], shade(s.fill(top), 0.05 * noise(s.p, 26, seed)), c)
        if ring_tone is not None:
            edge = np.hypot(s.x, s.z)
            c = lay(c, ring_tone, 0.75 * ease(0.006, 0.0, edge.max() - edge) * up)
        if fizz:
            n = noise(s.p, 120, seed + 3, 1)
            c = lay(c, tint(top, 0.5), fizz * ease(0.45, 0.7, n) * ease(0.3, 1.0, t))
        return c

    return paint


def straw(m, a, b, *, bend=None, tones=(CHERRY, "fbf3e2"), r=0.0058, turns=7):
    """A striped paper straw from a to b, with an optional bent tip."""

    def paint(s):
        k = (s.v * turns + s.u) % 1
        c = np.where((k < 0.5)[:, None], rgb(tones[0]), rgb(tones[1]))
        return shade(c, 0.1 * np.cos(s.a))

    path = [a, b] if bend is None else [a, V(*a) * 0.12 + V(*b) * 0.88, b, bend]
    m.tube(path, r, paint, 9, steps=3, ends=(False, False), smooth=bend is not None)


def ice(m, spots, k=0.024, seed=0):
    p = m.part()
    p.box((0, -k / 2, 0), (k, k, k), lambda s: lay(shade(s.fill("cfe4ea"), 0.08 * noise(s.p, 60, 1)), "ffffff", 0.8 * ease(0.0045, 0.001, s.edge)), k * 0.18, mat="gloss")
    rng = Random(seed)
    for x, y, z in spots:
        m.place(p, (x, y, z), spin(rng.uniform(0, 360), rng.uniform(-24, 24), rng.uniform(-24, 24)), rng.uniform(0.9, 1.08))


# Plates and bowls

RIM = [(0, 0.005), (0.124, 0.005), (0.131, 0), (0.146, 0), (0.153, 0.006), (0.200, 0.0165), (0.258, 0.0375), (0.2695, 0.0440), (0.2685, 0.0478)]
WELL = [(0.262, 0.0482), (0.248, 0.0440), (0.212, 0.0315), (0.199, 0.0250), (0.190, 0.022), (0, 0.022)]


def plate_face(extra=None):
    base = china()

    def paint(s):
        c = base(s)
        w = 0.0008 * noise(np.column_stack((s.x, s.z, 0 * s.x)), 9, 4)
        c = lay(c, "e6d8bd", 0.45 * ease(0.012, 0.0, np.abs(s.r - 0.197)))
        c = lay(c, shade(s.fill(BLUE), 0.10 * noise(s.p, 13, 2)), ease(0.2425 + w, 0.2442 + w, s.r))
        c = lay(c, BLUE, 0.9 * ease(0.0028, 0.0013, np.abs(s.r - 0.2345 - w)))
        return extra(s, c) if extra else c

    return paint


def skirt(s):
    c = china("f4ead4")(s)
    c = lay(c, BLUE, 0.9 * ease(0.0026, 0.0012, np.abs(s.r - 0.236)))
    return lay(c, BLUE, ease(0.2555, 0.2575, s.r))


def leftovers(s, c):
    return smears(s, c, [(0.02, 0.065, 12, 0.24, 0.085), (-0.095, -0.045, -58, 0.15, 0.050), (0.115, -0.06, 70, 0.10, 0.034), (0.03, -0.222, 5, 0.065, 0.022)], seed=2)


@entry("cook-plate", "Dinner plate", (26, 42), clean="Cream china with a broad blue rim. Food sits in the flat well, 0.38 m across at 0.022 m.", dirty="The plate after supper, with sauce, crumbs and a scrap of lettuce.")
def plate(state):
    m = Piece(512, ao=0.03, mat="gloss", rough={"gloss": 0.3})
    pan(m, RIM, WELL, 48, skirt, plate_face(leftovers if state == "dirty" else None))
    if state == "dirty":
        crumbs(m, [(0.07, 0.022, 0.005), (0.092, 0.022, 0.03), (-0.03, 0.022, -0.085), (-0.06, 0.022, 0.12), (0.135, 0.022, 0.075), (0.01, 0.022, -0.13), (0.052, 0.022, -0.015), (-0.13, 0.022, 0.05), (0.205, 0.032, -0.03)], seed=3)
        scrap(m, (-0.115, 0.026, -0.115), 38, 1.05)
    m.socket("top", (0, 0.022, 0))
    return m


@entry("cook-plate-stack", "Stack of plates", (26, 28), clean="Four clean plates. The top one is ready to use at 0.082 m.", dirty="Four plates waiting for the sink, with sauce and scraps between them.")
def plate_stack(state):
    dirty = state == "dirty"
    m = Piece(512, ao=0.035, mat="gloss", rough={"gloss": 0.3})
    p = m.part()

    def under(s):
        c = skirt(s)
        if dirty:
            drip = ease(0.25, 0.6, noise(np.column_stack((np.cos(s.a), np.sin(s.a), 0 * s.a)), 1.6, 5)) * ease(0.236, 0.262, s.r)
            c = lay(c, SAUCE[1], 0.9 * drip)
        return c

    p.lathe([*RIM[3:], (0.262, 0.0482)], 40, under)
    rng = Random(4)
    for i in range(3):
        k = 0.010 if dirty else 0.0035
        m.place(p, (rng.uniform(-k, k), 0.020 * i, rng.uniform(-k, k)), spin(i * 97))
    with m.at((-0.006 if dirty else 0.002, 0.060, 0.004 if dirty else 0), spin(35)):
        pan(m, RIM[3:], WELL, 44, under, plate_face(leftovers if dirty else None))
        if dirty:
            crumbs(m, [(0.07, 0.022, 0.005), (0.092, 0.022, 0.03), (-0.03, 0.022, -0.085), (0.135, 0.022, 0.075), (0.01, 0.022, -0.13), (-0.13, 0.022, 0.05)], seed=3)
            scrap(m, (-0.10, 0.026, -0.12), 30, 1.1)
    if dirty:
        scrap(m, (0.205, 0.053, 0.115), 62, 0.95)
        crumbs(m, [(-0.236, 0.047, 0.09), (-0.22, 0.068, 0.12)], seed=6, size=0.014)
    m.socket("top", (0, 0.082, 0))
    return m


BOWL_OUT = [(0, 0.007), (0.068, 0.007), (0.074, 0), (0.087, 0), (0.091, 0.010), (0.122, 0.034), (0.148, 0.070), (0.1625, 0.108), (0.1655, 0.120), (0.170, 0.1255), (0.1685, 0.1305)]
BOWL_IN = [(0.1615, 0.1285), (0.157, 0.115), (0.148, 0.092), (0.132, 0.062), (0.104, 0.034), (0.062, 0.0205), (0, 0.018)]


@entry("cook-bowl", "Soup bowl", (26, 34), clean="A deep cream bowl with a blue rim. Soup fills it to 0.095 m.", dirty="The bowl after lunch, with a tide mark of soup and a few crumbs.")
def bowl(state):
    m = Piece(512, ao=0.06, mat="gloss", rough={"gloss": 0.3})
    base = china()

    def inside(s):
        c = base(s)
        if state == "dirty":
            n = noise(s.p, (13, 20, 13), 3)
            line = 0.078 + 0.010 * n
            c = lay(c, "d98a4a", 0.6 * ease(line + 0.002, line - 0.003, s.y))
            c = lay(c, SAUCE[0], 0.7 * ease(0.0065, 0.001, np.abs(s.y - line + 0.003)) * ease(-0.6, 0.2, n))
            c = lay(c, "b04a22", 0.92 * ease(0.092, 0.074, s.r + 0.012 * n))
            c = lay(c, "e59a5c", 0.5 * ease(0.3, 0.7, noise(s.p, 21, 6)) * ease(0.085, 0.06, s.r))
        c = lay(c, shade(s.fill(BLUE), 0.08 * noise(s.p, 14, 2)), ease(0.1105, 0.1120, s.y))
        return c

    pan(m, BOWL_OUT, BOWL_IN, 40, banded(china(), (0.1175, 0.14, BLUE), (0.1035, 0.1070, BLUE)), inside)
    if state == "dirty":
        crumbs(m, [(0.03, 0.0195, 0.02), (-0.035, 0.0195, 0.03), (0.06, 0.022, -0.035), (-0.02, 0.0195, -0.045)], seed=5, size=0.012)
        scrap(m, (-0.055, 0.026, -0.012), 60, 0.85)
    m.socket("top", (0, 0.095, 0))
    m.socket("floor", (0, 0.018, 0))
    return m


def waves(s, c, y0, y1, n, tone, lit):
    """Two rows of overlapping seigaiha arcs between two heights."""
    k = tau / n
    for row in (1, 0):
        h = (y1 - y0) / 2
        q = s.a / k + 0.5 * row
        u, v = (q - np.round(q)) * 2, (s.y - y0 - h * row * 0.78) / h
        d = np.hypot(u, np.maximum(v, 0) * 0.95)
        on = (d < 1) & (v > -0.02) & (s.y < y1)
        rings = np.sin(d * pi * 3.0) ** 2
        c = np.where(on[:, None], lay(s.fill(tone), lit, ease(0.35, 0.6, rings)), c)
    return c


@entry("cook-noodle-bowl", "Noodle bowl", (26, 32), clean="A wide blue bowl with a band of painted waves. Broth fills it to 0.12 m.", dirty="Empty but for a puddle of broth, a noodle and a few rings of spring onion.")
def noodle_bowl(state):
    m = Piece(512, ao=0.06, mat="gloss", rough={"gloss": 0.3})
    deep = glaze("2f5786", glow=0.22)
    cream = china()

    def outside(s):
        c = deep(s)
        band = (s.y > 0.078) & (s.y < 0.137)
        c = np.where(band[:, None], waves(s, s.fill("2a4d78"), 0.080, 0.135, 22, "2a4d78", "efe6d2"), c)
        for y in (0.0775, 0.1375):
            c = lay(c, "efe6d2", ease(0.0024, 0.0013, np.abs(s.y - y)))
        return lay(c, "efe6d2", ease(0.0145, 0.013, s.y))

    def inside(s):
        c = cream(s)
        if state == "dirty":
            n = noise(s.p, (11, 18, 11), 4)
            c = lay(c, "d9a765", 0.55 * ease(0.112 + 0.006 * n, 0.106 + 0.006 * n, s.y))
            c = lay(c, "b06a2c", 0.6 * ease(0.005, 0.001, np.abs(s.y - 0.106 - 0.006 * n)) * ease(-0.6, 0.3, n))
        c = lay(c, BLUE, ease(0.1405, 0.1420, s.y))
        return lay(c, BLUE, ease(0.0020, 0.0010, np.abs(s.y - 0.1355)))

    pan(
        m,
        [(0, 0.012), (0.074, 0.012), (0.079, 0), (0.093, 0), (0.096, 0.014), (0.118, 0.024), (0.150, 0.056), (0.174, 0.096), (0.188, 0.138), (0.193, 0.150), (0.1995, 0.155), (0.1985, 0.160)],
        [(0.1905, 0.158), (0.1855, 0.143), (0.178, 0.120), (0.164, 0.086), (0.136, 0.048), (0.094, 0.028), (0.05, 0.0235), (0, 0.023)],
        44,
        outside,
        inside,
    )
    if state == "dirty":
        m.lathe([(0.0985, 0.0296), (0.092, 0.0305), (0, 0.0305)], 28, lambda s: lay(shade(s.fill("a8642a"), 0.08 * noise(s.p, 13, 1)), "e8b86c", 0.7 * ease(0.35, 0.6, noise(s.p, 26, 3)) + 0.6 * ease(0.088, 0.097, s.r)))
        a = np.linspace(0, 1, 9)
        m.tube([(0.066 * cos(5.2 * t) * (1 - 0.35 * t), 0.0325, 0.062 * sin(5.2 * t) + 0.012) for t in a], 0.0062, lambda s: shade(s.fill("f0d38a"), 0.12 * s.n[:, 1]), 7, steps=2)
        p = m.part()
        p.lathe([(0.0065, 0), (0.0125, 0), (0.0125, 0.007), (0.0065, 0.007), (0.0065, 0)], 10, lambda s: ramp(s.r / 0.0125, (0.5, "d5e9a4"), (1, "5e9f3c")), crease=40)
        for x, z, t in ((-0.03, -0.045, 8), (0.022, -0.058, -10), (-0.062, 0.022, 12), (0.012, 0.018, -6)):
            m.place(p, (x, 0.030, z), spin(t * 9, t, t / 2))
    m.socket("top", (0, 0.120, 0))
    m.socket("floor", (0, 0.023, 0))
    return m


# Drinks


def citrus(m, at, R, tones, r=0.032):
    """A thin wheel of fruit for the rim of a glass."""
    rind, pith, flesh = tones

    def paint(s):
        q = s.a * 8 / tau
        d = np.abs(q - np.round(q - 0.5) - 0.5) * s.r * tau / 8
        c = shade(s.fill(flesh), 0.08 * noise(s.p, 60, 1))
        c = lay(c, pith, ease(0.0022, 0.0008, d) + ease(0.80 * r, 0.86 * r, s.r) + ease(0.14 * r, 0.08 * r, s.r))
        return lay(c, rind, ease(0.89 * r, 0.93 * r, s.r))

    disc(m, r, 0.0072, paint, n=20, at=at, turn=R, mat="satin")


@entry("cook-tumbler", "Tumbler", (22, 22), empty="A plain drinking glass.", water="Water with two ice cubes.", cola="Cola over ice with a striped straw.", lemonade="Cloudy lemonade with a lemon wheel on the rim.", orange="Orange squash with an orange wheel and a straw.")
def tumbler(state):
    m = Piece(256, ao=0.0, mat="gloss", rough={"glass-alpha": 0.34, "haze": 0.12, "haze-alpha": 0.6})
    lo, hi = 0.0170, 0.130
    fill = [(0, lo), (0.0425, lo), (0.0445, lo + 0.003), (0.0525, hi - 0.002), (0.0520, hi), (0, hi)]
    if state == "water":
        m.lathe(fill, 24, drink("8fc3d8", "b4dcea", "d3eef5", lo, hi), mat="haze")
        ice(m, [(0.014, hi - 0.001, 0.010), (-0.018, hi - 0.004, -0.008)], seed=2)
    elif state == "cola":
        m.lathe(fill, 24, drink("24110d", "3d1c12", "5a2d1a", lo, hi, fizz=0.5, ring_tone="b98a5c"))
        ice(m, [(0.020, hi, 0.008), (-0.012, hi - 0.002, 0.020), (-0.010, hi - 0.001, -0.022)], seed=3)
        straw(m, (0.018, 0.03, -0.006), (-0.026, 0.200, 0.010), bend=(-0.052, 0.226, 0.018))
    elif state == "lemonade":
        m.lathe(fill, 24, drink("e2c552", "f0dc7c", "f8edaa", lo, hi, fizz=0.6, ring_tone="fffbe0"))
        ice(m, [(-0.012, hi - 0.001, 0.014), (0.012, hi, -0.016)], seed=4)
        citrus(m, (0.052, 0.168, 0.012), spin(25) @ spin(roll=0) @ spin(pitch=90) @ spin(yaw=0), ("efbd22", "fdf5d2", "f5d558"))
    elif state == "orange":
        m.lathe(fill, 24, drink("d9701a", "ee9026", "f7ad42", lo, hi, ring_tone="fcd085"))
        ice(m, [(0.012, hi, 0.016), (-0.016, hi - 0.002, -0.006)], seed=5)
        citrus(m, (0.052, 0.168, 0.010), spin(25) @ spin(pitch=90), ("e8791c", "fdeccb", "f5a03a"))
        straw(m, (0.014, 0.03, -0.010), (-0.030, 0.206, -0.004), tones=(TEAL, "fbf3e2"))
    m.lathe([(0, 0), (0.043, 0), (0.0475, 0.004), (0.0485, 0.0145), (0.044, 0.0165), (0, 0.0165)], 28, crystal, density=0.7)
    m.lathe([(0.0485, 0.0145), (0.0585, 0.160), (0.0590, 0.1655)], 28, glass(), mat="glass", density=0.7)
    m.lathe([(0.0555, 0.1655), (0.0545, 0.160), (0.0445, 0.0165)], 28, glass(), mat="glass", density=0.5)
    lip(m, 0.0573, 0.1660)
    m.socket("top", (0, hi, 0))
    m.socket("grip", (0, 0.08, 0))
    return m


@entry("cook-mug", "Mug", (24, 42), empty="A stout teal mug with a cream lining and its handle on +X.", coffee="Black coffee with a ring of crema.", latte="Milky coffee with a leaf poured into the foam.", tea="Tea with the bag still in.")
def mug(state):
    m = Piece(256, ao=0.04, mat="gloss", rough={"gloss": 0.32})
    out = banded(glaze(TEAL, glow=0.3), (0.0, 0.0135, CREAM))
    cream = china("f8efdb")
    pan(m, [(0, 0.004), (0.050, 0.004), (0.055, 0), (0.066, 0), (0.0715, 0.006), (0.0735, 0.03), (0.0735, 0.122), (0.0755, 0.129), (0.0740, 0.1335), (0.0690, 0.134)], [(0.0655, 0.130), (0.0655, 0.022), (0.056, 0.012), (0, 0.012)], 32, out, lambda s: lay(cream(s), TEAL, ease(0.1255, 0.1270, s.y)))
    m.tube([(0.070, 0.106, 0), (0.100, 0.110, 0), (0.121, 0.092, 0), (0.121, 0.060, 0), (0.104, 0.037, 0), (0.070, 0.032, 0)], [0.0145, 0.0118, 0.0112, 0.0112, 0.0118, 0.0145], glaze(TEAL, glow=0.0), 10, steps=3)
    y = 0.110
    if state != "empty":
        art = Art(0.14, 0.14, 2600)
        if state == "latte":
            art.oval(0, 0.002, 0.043, 0.045, "f3dfba")
            for k in range(4):
                h, w = 0.028 - 0.0165 * k, 0.034 - 0.005 * k
                art.line([(-w, h + 0.008), (-w * 0.5, h - 0.004), (0, h - 0.0085), (w * 0.5, h - 0.004), (w, h + 0.008)], "b9803f", 0.0045)
            art.line([(0, 0.038), (0, -0.040)], "b9803f", 0.0036)

        def surface(s):
            if state == "coffee":
                c = shade(s.fill("33190f"), 0.10 * noise(s.p, 16, 2))
                c = lay(c, "a8683a", 0.9 * ease(0.050, 0.063, s.r + 0.004 * noise(s.p, 24, 5)))
                c = lay(c, "7a4526", 0.6 * ease(0.35, 0.6, noise(s.p, 30, 4)) * ease(0.03, 0.055, s.r))
                return lay(c, "e0b27c", 0.8 * ease(0.4, 0.6, noise(s.p, 70, 6)) * ease(0.054, 0.062, s.r))
            if state == "latte":
                c = shade(s.fill("c08a4c"), 0.05 * noise(s.p, 18, 2))
                c = lay(c, "8f5a2c", 0.7 * ease(0.052, 0.064, s.r))
                return art.over(c, s.x, -s.z, 0.95)
            c = ramp(s.r / 0.0655, (0, "9c4416"), (0.7, "b85a1c"), (1, "dd8c34"))
            return lay(shade(c, 0.06 * noise(s.p, 15, 3)), "f0b866", 0.5 * ease(0.4, 0.6, noise(s.p, 34, 7)) * ease(0.04, 0.06, s.r))

        m.lathe([(0.0655, y - 0.001), (0.062, y), (0, y)], 32, surface)
    if state == "tea":
        m.tube([(-0.010, y + 0.001, 0.030), (-0.020, 0.124, 0.054), (-0.026, 0.137, 0.0685), (-0.030, 0.125, 0.0755), (-0.031, 0.098, 0.0775)], 0.0017, "f6eeda", 5, steps=2)
        tag = Art(0.05, 0.05, 3000)
        tag.poly([(0, 0.013), (0.0085, 0.001), (0, -0.013), (-0.0085, 0.001)], "4f8a3a").line([(0, 0.010), (0, -0.016)], "dfe9b8", 0.0016)
        with m.at((-0.031, 0.066, 0.0790), spin(-22) @ spin(pitch=-3)):
            m.box((0, 0, 0), (0.034, 0.034, 0.0032), lambda s: tag.over(lay(s.fill("f8efd9"), CHERRY, ease(0.0028, 0.0018, s.edge)), s.x, s.y - 0.017), 0.0012, mat="satin")
    m.socket("top", (0, y, 0))
    m.socket("grip", (0.121, 0.074, 0))
    return m


@entry("cook-wine-glass", "Wine glass", (22, 14), empty="A round-bowled glass on a slim stem.", red="A glass of red wine.", white="A glass of white wine.")
def wine_glass(state):
    m = Piece(256, ao=0.0, mat="gloss", rough={"glass-alpha": 0.36, "gloss": 0.16})
    if state != "empty":
        tones = ("3a0a16", "741628", "9c2a3a") if state == "red" else ("cfa93a", "e4c860", "f3e19a")
        m.lathe(np.vstack((curve([(0, 0.1145), (0.030, 0.119), (0.0545, 0.142), (0.0635, 0.172)], 2), [(0.0640, 0.183), (0.0632, 0.1845), (0, 0.1845)])), 26, drink(*tones, 0.112, 0.184, ring_tone=tint(tones[2], 0.35)))
    out = np.vstack((curve([(0.0095, 0.098), (0.018, 0.107), (0.034, 0.1165), (0.0585, 0.140), (0.0680, 0.173), (0.0655, 0.212), (0.0580, 0.256)], 2), [(0.0575, 0.2605)]))
    m.lathe([(0, 0), (0.058, 0), (0.063, 0.003), (0.060, 0.0065), (0.030, 0.011), (0.012, 0.019), (0.0082, 0.034), (0.0078, 0.070), (0.0105, 0.098), (0.019, 0.1075), (0, 0.113)], 24, crystal, density=0.8)
    m.lathe(out, 28, glass(), mat="glass", density=0.8)
    lip(m, 0.0572, 0.2605, 0.0021)
    m.socket("top", (0, 0.1845, 0))
    m.socket("grip", (0, 0.06, 0))
    return m


SHAKES = {
    "vanilla": (("dcc07c", "f1dca6", "f9ecc8"), "c98a3a"),
    "chocolate": (("4d2a1a", "80502f", "a5744a"), "3a1d12"),
    "strawberry": (("d56a7a", "ee9aa4", "f8c2c4"), "c2283a"),
}


@entry("cook-milkshake", "Milkshake", (22, 14), vanilla="Vanilla, with whipped cream, caramel sauce and a cherry.", chocolate="Chocolate, with whipped cream, dark sauce and a cherry.", strawberry="Strawberry, with whipped cream, berry sauce and a cherry.")
def milkshake(state):
    m = Piece(512, ao=0.03, mat="gloss", rough={"glass-alpha": 0.3})
    tones, sauce = SHAKES[state]
    flute = lambda a, r, y: (r * (1 + 0.035 * np.cos(10 * a) * ease(0.045, 0.07, y) * ease(0.215, 0.185, y)), y)  # noqa: E731

    def shake(s):
        c = drink(*tones, 0.045, 0.215)(s)
        # Sauce running down the inside of the glass.
        for at, long, w in ((-0.9, 0.105, 0.30), (0.15, 0.135, 0.24), (1.1, 0.075, 0.32), (2.2, 0.12, 0.26), (3.3, 0.09, 0.3), (4.4, 0.13, 0.24)):
            u = np.abs(np.remainder(s.a - at + pi, tau) - pi) / w
            end = 0.217 - long * np.sqrt(np.clip(1 - u**2, 0, 1)) * (1 - 0.45 * u**2)
            c = lay(c, sauce, 0.82 * ease(end - 0.0015, end + 0.0025, s.y) * (u < 1))
        return c

    m.lathe([(0, 0.046), (0.030, 0.047), (0.0405, 0.060), (0.0555, 0.150), (0.0640, 0.214), (0.0625, 0.218)], 40, shake, shape=flute)
    m.lathe([(0, 0), (0.050, 0), (0.0555, 0.0035), (0.052, 0.009), (0.022, 0.016), (0.015, 0.026), (0.022, 0.037), (0.036, 0.044)], 24, crystal, density=0.8)
    m.lathe([(0.036, 0.044), (0.0435, 0.058), (0.0585, 0.150), (0.0675, 0.216), (0.0690, 0.221)], 40, glass(), mat="glass", density=0.8, shape=flute)
    lip(m, 0.0685, 0.2215, 0.0028, 30)

    # Whipped cream piped in a ridged spiral.
    def cream(s):
        c = ramp(s.n[:, 1], (-0.6, "d9c4a2"), (0.1, "f3e6cd"), (0.8, "fffaf0"))
        c = shade(c, 0.05 * np.cos(9 * s.a + s.y * 130))
        run = noise(np.column_stack((np.cos(s.a), np.sin(s.a), 0 * s.a)), 1.5, 4)
        return lay(c, sauce, 0.96 * ease(0.03, -0.01, 0.292 - s.y - 0.016 - 0.026 * run - 0.004) * ease(0.268 - 0.022 * run, 0.274 - 0.022 * run, s.y))

    def twist(a, r, y):
        return r * (1 + 0.085 * np.cos(9 * a + y * 130) * ease(0.0, 0.02, r)), y + 0.0055 * np.cos(a - y * 55) * ease(0.0, 0.02, r) * ease(0.222, 0.235, y)

    prof = curve([(0.060, 0.219), (0.069, 0.229), (0.066, 0.244), (0.052, 0.250), (0.053, 0.262), (0.046, 0.273), (0.034, 0.277), (0.034, 0.287), (0.025, 0.298), (0.010, 0.306), (0, 0.308)], 1)
    m.lathe(prof, 45, cream, shape=twist, mat="satin", density=1.2)
    m.lathe(curve([(0, 0), (0.012, 0.002), (0.0185, 0.014), (0.0145, 0.027), (0.005, 0.030), (0, 0.027)], 2), 14, lambda s: lay(s.fill("b3121f"), "f2606a", 0.6 * ease(0.2, 0.9, s.n[:, 1])), at=(0.002, 0.300, 0.004))
    m.tube([(0.002, 0.326, 0.004), (0.008, 0.342, 0.004), (0.024, 0.354, 0.0)], 0.0022, "5d7a2c", 5, steps=3)
    straw(m, (-0.018, 0.225, -0.018), (-0.066, 0.372, -0.030), r=0.0072, turns=6, tones=({"strawberry": TEAL}.get(state, CHERRY), "fbf3e2"))
    m.socket("top", (0, 0.306, 0))
    m.socket("grip", (0, 0.13, 0))
    return m


@entry("cook-sundae-glass", "Sundae glass", (22, 20), "A footed glass with a scalloped rim. The first scoop of ice cream sits at 0.085 m.")
def sundae_glass():
    m = Piece(256, ao=0.0, mat="gloss", rough={"glass-alpha": 0.42})
    lobe = lambda a, r, y: (r * (1 + 0.05 * (np.abs(np.cos(4 * a)) ** 0.8 - 0.62) * ease(0.055, 0.15, y)), y)  # noqa: E731

    def paint(s):
        c = glass("cfe6e8")(s)
        rib = np.abs(np.cos(4 * s.a))
        c = lay(c, "ffffff", 0.55 * ease(0.75, 1.0, rib) * ease(0.05, 0.12, s.y))
        return lay(c, "93b7bf", 0.75 * ease(0.30, 0.04, rib) * ease(0.05, 0.12, s.y))

    m.lathe([(0, 0), (0.056, 0), (0.061, 0.004), (0.057, 0.010), (0.026, 0.017), (0.0155, 0.029), (0.022, 0.043), (0.042, 0.0535), (0, 0.060)], 26, crystal, density=0.8)
    m.lathe([(0.042, 0.0535), (0.060, 0.070), (0.078, 0.102), (0.0885, 0.138), (0.0945, 0.164)], 64, paint, mat="glass", shape=lobe)
    m.lathe([(0.0915, 0.164), (0.084, 0.134), (0.071, 0.098), (0.050, 0.068), (0.030, 0.058)], 32, paint, mat="glass", shape=lobe, density=0.5)
    lip(m, 0.0930, 0.1645, 0.0032, 64, shape=lobe)
    m.socket("top", (0, 0.085, 0))
    m.socket("grip", (0, 0.03, 0))
    return m


# On the table


@entry("cook-cutlery", "Knife, fork and napkin", (20, 50), "A table knife and fork on a folded linen napkin, for one place. Lies along Z with the tips towards -Z.")
def cutlery():
    m = Piece(512, ao=0.025)
    bright = steel("aab6bd", along="z")
    linen = cloth("f6ecd6", seed=2)

    def napkin(s):
        c = linen(s)
        u = np.abs(s.x)
        for x, w in ((0.086, 0.0070), (0.0725, 0.0024)):
            c = lay(c, BLUE, 0.92 * ease(w, w - 0.0014, np.abs(u - x)))
        c = lay(c, "c9b792", 0.5 * ease(0.0022, 0.0006, np.abs(s.z - 0.052 - 0.002 * np.sin(s.x * 40))))
        return shade(c, 0.05 * noise(s.p, (8, 8, 4), 7))

    m.slab((0.002, 0, 0), (0.224, 0.009, 0.372), napkin, r=0.007, b=0.0038, seg=2, soft=2)
    m.slab((0, 0.008, 0), (0.216, 0.008, 0.362), napkin, r=0.007, b=0.0036, seg=2, soft=2, bottom=False)
    x, y = -0.040, 0.0225
    strap(m, [(x, y, 0.166), (x, y, 0.156), (x, y, 0.105), (x, y + 0.001, 0.02), (x, y + 0.003, -0.026)], [0.014, 0.0305, 0.033, 0.0175, 0.0185], 0.011, bright, b=0.0042, mat="steel")
    neck = rounding([(x - 0.009, -0.020), (x + 0.009, -0.020), (x + 0.0265, -0.058), (x + 0.0265, -0.090), (x - 0.0265, -0.090), (x - 0.0265, -0.058)], [0, 0, 0.016, 0, 0, 0.016])
    cast(m, neck, [(0.0018, y - 0.003), (0, y), (0.0018, y + 0.0075)], bright, mat="steel")
    for i in range(4):
        u = x + (i - 1.5) * 0.0148
        strap(m, [(u, y + 0.0022, -0.086), (u, y + 0.0036, -0.120), (u, y + 0.0085, -0.162)], [0.0094, 0.0090, 0.0052], [0.0088, 0.0082, 0.0052], bright, b=0.0020, mat="steel", density=0.7)
    x = 0.042
    strap(m, [(x, y, 0.168), (x, y, 0.158), (x, y, 0.10), (x, y, 0.024), (x, y, 0.008)], [0.014, 0.0310, 0.034, 0.0250, 0.0230], [0.008, 0.013, 0.015, 0.014, 0.011], bright, b=0.0045, mat="steel")
    edge = rounding([(x + 0.0140, 0.014), (x - 0.0145, 0.014), (x - 0.0190, -0.060), (x - 0.0165, -0.140), (x + 0.005, -0.170), (x + 0.0150, -0.140)], [0, 0, 0.03, 0.026, 0.014, 0.03])
    cast(m, edge, [(0.0014, y - 0.0045), (0, y - 0.0015), (0.0014, y + 0.0035)], lambda s: lay(bright(s), "e3eaec", 0.8 * ease(0.0105, 0.0088, s.x - x + 0.0190)), mat="steel")
    return m


@entry("cook-chopsticks", "Chopsticks", (20, 44), "Red lacquered chopsticks with gold bands on a blue china rest. They lie along X with the tips towards -X.")
def chopsticks():
    m = Piece(256, ao=0.02, mat="gloss", rough={"gloss": 0.36})
    base = glaze("a3222c", glow=0.0)

    def lacquer(s):
        c = lay(base(s), "ef7a72", 0.55 * ease(0.75, 1, s.n[:, 1]))
        for a, b, tone in ((0.60, 0.625, "f0b13c"), (0.645, 0.655, "f0b13c"), (0.94, 1.0, "2b2a35")):
            c = lay(c, tone, ease(a - 0.004, a, s.v) * ease(b + 0.004, b, s.v))
        return c

    for z, dz, _k in ((-0.016, -0.026, 1), (0.016, 0.030, -1)):
        m.tube([(-0.235, 0.0375, z * 0.55), (-0.13, 0.0335, z), (0.10, 0.0215, z + dz * 0.4), (0.235, 0.0135, z + dz)], [0.0058, 0.0078, 0.0110, 0.0125], lacquer, 9, steps=2)
    blue = glaze("3f6ea3")

    def rest(s):
        c = blue(s)
        c = lay(c, "f3ead6", ease(0.0085, 0.0070, np.abs(np.abs(s.p[:, 2]) - 0.034)))
        return lay(c, "f3ead6", 0.95 * ease(0.0075, 0.0060, np.hypot(s.p[:, 0], s.p[:, 2])))

    x = np.linspace(-0.052, 0.052, 13)
    top = 0.0215 + 0.0075 * (np.abs(x) / 0.052) ** 2 - 0.0035 * np.exp(-(((np.abs(x) - 0.016) / 0.008) ** 2))
    rings = []
    for u, h in zip(x, top):
        w = 0.0165 * (1 - 0.12 * (abs(u) / 0.052) ** 2)
        q = np.array([(-w, 0.003), (-w + 0.003, 0), (w - 0.003, 0), (w, 0.003), (w, h - 0.005), (w - 0.005, h), (-w + 0.005, h), (-w, h - 0.005)])
        rings.append(np.column_stack((q[:, 0], q[:, 1], np.full(8, u))))
    with m.at((-0.13, 0, 0)):
        m.loft(rings, rest)
    m.socket("grip", (0.12, 0.022, 0))
    return m


@entry("cook-serving-tray", "Serving tray", (26, 42), "A round teal tray with a brass rim, 0.68 m across. It carries two plates or a round of drinks.")
def serving_tray():
    m = Piece(512, ao=0.035, mat="gloss", rough={"gloss": 0.38})
    base = glaze(TEAL, glow=0.0)
    petal = 16

    def face(s):
        c = shade(base(s), 0.05 * noise(s.p, 5, 2))
        c = lay(c, tint(TEAL, 0.35), 0.35 * ease(0.2, 0.9, noise(s.p, 2.4, 6)))
        c = lay(c, "f0c25c", 0.95 * ease(0.0036, 0.0022, np.abs(s.r - 0.276)))
        q = s.a * petal / tau
        u, v = np.abs(q - np.round(q)) * tau / petal * s.r, np.abs(s.r - 0.252)
        # Small gilt leaves between the ring and the well.
        c = lay(c, "f0c25c", 0.95 * ease(0.0022, -0.0010, np.hypot(u + 0.0085, v * 0.82) - 0.0165))
        between = np.abs(q - np.floor(q) - 0.5) * tau / petal * s.r
        return lay(c, "f0c25c", 0.95 * ease(0.0052, 0.0032, np.hypot(between, v)))

    pan(m, [(0, 0), (0.300, 0), (0.311, 0.003), (0.332, 0.022), (0.3375, 0.0315)], [(0.326, 0.030), (0.309, 0.0155), (0.300, 0.012), (0, 0.012)], 54, base, face)
    m.lathe([(0.3345, 0.0270), (0.3385, 0.0275), (0.3412, 0.0310), (0.3400, 0.0350), (0.3355, 0.0365), (0.3305, 0.0350), (0.3275, 0.0312)], 54, brass(), mat="brass", density=0.8)
    m.socket("top", (0, 0.012, 0))
    return m


@entry("cook-burger-basket", "Burger basket", (28, 38), "A red woven basket lined with checked paper. A burger and chips fit inside at 0.022 m.")
def burger_basket():
    m = Piece(512, ao=0.05, mat="satin")
    ex, ez = 1.0, 0.76

    def oval(a, r, y):
        return r * np.sin(a) * ex, y, r * np.cos(a) * ez

    def weave(s):
        q, h = s.a * 26 / tau, (s.y - 0.012) / 0.0165
        c = shade(s.fill("c22f36"), 0.10 * np.sin(np.pi * (q + np.floor(h))) ** 2 * 2 - 0.10 + 0.08 * s.n[:, 1])
        slot = np.maximum(np.abs(q + 0.5 * (np.floor(h) % 2) - np.round(q + 0.5 * (np.floor(h) % 2))) / 0.27, np.abs(h - np.floor(h) - 0.5) / 0.27)
        wall = ease(0.010, 0.014, s.y) * ease(0.082, 0.078, s.y) * (np.abs(s.m[:, 1]) < 0.8)
        c = lay(c, "f07a74", 0.5 * wall * ease(1.65, 1.3, slot))
        c = lay(c, "5a1118", 0.95 * wall * ease(1.12, 0.86, slot))
        return c

    m.lathe([(0, 0), (0.158, 0), (0.168, 0.004), (0.196, 0.078), (0.2025, 0.081), (0.2065, 0.087), (0.2045, 0.0935), (0.1975, 0.095), (0.1905, 0.090), (0.163, 0.012), (0, 0.010)], 44, weave, shape=oval)
    # The paper follows the basket, then folds out into soft corners.
    n = 60
    a = np.linspace(0, tau, n + 1)
    steps = ((0, 0.0175, 0), (0.09, 0.0175, 0), (0.142, 0.0185, 0), (0.166, 0.036, 0.1), (0.183, 0.074, 0.45), (0.196, 0.103, 1.0), (0.204, 0.114, 1.5))
    P, S = [], []
    along = 0
    prev = None
    for r, y, k in steps:
        peak = (0.5 + 0.5 * np.cos(4 * a + 0.7)) ** 1.6
        crimp = 0.0045 * k * np.sin(17 * a + 1) + 0.003 * k * np.sin(29 * a)
        rr = r + 0.030 * k * peak - 0.006 * k + crimp
        yy = y + 0.020 * k * peak - 0.010 * k + 0.6 * crimp
        P.append(np.stack((rr * np.sin(a), yy, rr * np.cos(a) * (ez + 0.02)), -1))
        along += 0 if prev is None else np.hypot(r - prev[0], y - prev[1])
        S.append(np.full(n + 1, along))
        prev = r, y
    P = np.array(P)
    P[:, -1] = P[:, 0]

    def paper(s):
        t = np.interp(s.y, [0.0175, 0.0185, 0.036, 0.074, 0.103, 0.114], [0, 0.0, 0.025, 0.066, 0.098, 0.112]) + np.minimum(s.r, 0.152)
        u, v = t * np.sin(s.a), t * np.cos(s.a)
        k = 0.0225
        f = 0.5 * ((np.floor(u / k) % 2) + (np.floor(v / k) % 2))
        c = lay(shade(s.fill("fbf4e6"), 0.03 * noise(s.p, 14, 1)), "d1423f", np.where(f > 0.9, 0.95, np.where(f > 0.4, 0.5, 0.0)))
        return shade(c, 0.10 * noise(s.p, (22, 9, 22), 5) * ease(0.02, 0.05, s.y))

    m.grid(P, paper, planar=True, mat="leaf", crease=75, density=1.15, flip=True)
    m.socket("top", (0, 0.022, 0))
    return m


@entry("cook-sushi-board", "Sushi board", (26, 27), "A pale cypress board on two feet. Sushi sits at 0.052 m.")
def sushi_board():
    m = Piece(512, ao=0.05)
    pale = timber("e3bd83", along="x", seed=12, grain=1.1, worn=0.8, lit="fbe7be")

    def board(s):
        c = pale(s)
        up = s.m[:, 1] > 0.6
        c = lay(c, "a06a34", 0.8 * up * ease(0.0030, 0.0014, np.abs(np.abs(s.x) - 0.236)))
        c = lay(c, "fdeecb", 0.5 * up * ease(0.0030, 0.0014, np.abs(np.abs(s.x) - 0.2325)))
        return shade(c, -0.12 * ease(0.8, 0.95, np.abs(s.m[:, 0])))

    for s in (-1, 1):
        m.box((s * 0.158, 0, 0), (0.044, 0.030, 0.226), timber("c08a4e", along="z", seed=3, worn=0.6), 0.005, bottom=False)
    m.slab((0, 0.027, 0), (0.54, 0.025, 0.25), board, r=0.012, b=0.005, seg=2, soft=2)
    m.socket("top", (0, 0.052, 0))
    return m


@entry("cook-cloche", "Cloche", (26, 18), "A polished dome with a brass knob. Its rim sits on Y = 0 and covers a dinner plate.")
def cloche():
    m = Piece(512, ao=0.05, rough={"steel": 0.24})

    def silver(s):
        t = s.y / 0.215
        c = ramp(t, (0, "8d9aa6"), (0.12, "cfd8dc"), (0.3, "9eacb6"), (0.55, "d5dde0"), (0.8, "eef3f3"), (1, "c5cfd4"))
        c = shade(c, 0.06 * np.sin(2 * s.a + 3 * t + 0.4))
        # A painted window, bent round the shoulder.
        u, v = np.remainder(s.a + 0.62 + pi, tau) - pi, t - 0.58
        w = ease(0.30, 0.26, np.abs(u) * (1 - 0.55 * v)) * ease(0.20, 0.17, np.abs(v))
        bars = ease(0.012, 0.022, np.abs(u)) * ease(0.012, 0.022, np.abs(v))
        c = lay(c, "ffffff", 0.75 * w * bars)
        return lay(c, "76848f", 0.6 * ease(0.0045, 0.0015, np.abs(s.y - 0.0215)))

    m.lathe([(0, 0.196), (0.10, 0.176), (0.18, 0.116), (0.219, 0.030), (0.222, 0.004), (0.226, 0)], 44, "6f7d88", mat="steel", density=0.35)
    m.lathe(np.vstack(([(0.226, 0), (0.2495, 0.001), (0.2530, 0.0055), (0.2500, 0.010), (0.2360, 0.0125), (0.2320, 0.018)], curve([(0.2305, 0.026), (0.2230, 0.076), (0.1980, 0.130), (0.1520, 0.176), (0.0880, 0.206), (0.0360, 0.2145), (0, 0.2155)], 2))), 48, silver, mat="steel")
    m.lathe(curve([(0.030, 0.212), (0.024, 0.220), (0.0115, 0.226), (0.0125, 0.236), (0.0255, 0.247), (0.0270, 0.262), (0.0150, 0.274), (0, 0.277)], 2), 18, brass(), mat="brass")
    m.socket("grip", (0, 0.258, 0))
    return m


@entry("cook-teapot", "Teapot", (24, 20), "A round cream teapot with blue bands. The spout points to +X and the handle to -X.")
def teapot():
    m = Piece(512, ao=0.05, mat="gloss", rough={"gloss": 0.28})
    base = glaze(CHINA, lit="fffdf6", low="cdbb9c", glow=0.35)
    art = Art(0.18, 0.11, 2200)
    # A spray of blue flowers across the front.
    art.line([(-0.056, -0.018), (-0.026, 0.004), (0.004, 0.006), (0.034, 0.020), (0.058, 0.012)], "4f7f4a", 0.0028)
    for x, y, t in ((-0.040, -0.002, 2.2), (-0.012, -0.012, -0.8), (0.022, 0.026, 1.9), (0.044, 0.002, -0.9), (-0.024, 0.018, 1.4)):
        art.poly([(x - 0.012 * cos(t), y - 0.012 * sin(t)), (x + 0.005 * sin(t), y - 0.005 * cos(t)), (x + 0.012 * cos(t), y + 0.012 * sin(t)), (x - 0.005 * sin(t), y + 0.005 * cos(t))], "6f9c4f")
    for x, y, k in ((0.004, 0.008, 1.0), (-0.052, -0.016, 0.68), (0.056, 0.014, 0.72)):
        for i in range(5):
            t = i * tau / 5 + 0.3
            art.oval(x + 0.0125 * k * cos(t), y + 0.0125 * k * sin(t), 0.0092 * k, 0.0092 * k, BLUE)
        art.oval(x, y, 0.0062 * k, 0.0062 * k, "f0b13c")

    def body(s):
        c = base(s)
        for y, w in ((0.150, 0.0045), (0.1395, 0.0016), (0.016, 0.0038)):
            c = lay(c, BLUE, ease(w + 0.0008, w - 0.0008, np.abs(s.y - y)))
        front = art.over(c, (np.remainder(s.a + pi, tau) - pi) * 0.118, s.y - 0.082)
        rear = art.over(c, (np.remainder(s.a, tau) - pi) * 0.118, s.y - 0.082)
        return np.where((np.cos(s.a) > 0)[:, None], front, rear)

    m.lathe(np.vstack(([(0, 0.004), (0.060, 0.004), (0.065, 0), (0.077, 0), (0.080, 0.007)], curve([(0.094, 0.020), (0.118, 0.056), (0.123, 0.090), (0.108, 0.126), (0.078, 0.150), (0.056, 0.157)], 2), [(0.052, 0.160)])), 34, body)

    def lid(s):
        c = base(s)
        c = lay(c, BLUE, ease(0.0038, 0.0026, np.abs(s.r - 0.045)) * (s.y < 0.18))
        return lay(c, BLUE, ease(0.1885, 0.1900, s.y))

    m.lathe(np.vstack(([(0.050, 0.157), (0.0565, 0.1595), (0.0565, 0.1635)], curve([(0.047, 0.1690), (0.026, 0.1770), (0.0095, 0.1800), (0.0090, 0.1850), (0.0175, 0.1940), (0.0165, 0.2050), (0, 0.2110)], 2))), 26, lid)
    spout = lambda s: lay(lay(base(s), "ffffff", 0.3 * ease(0.7, 1, s.n[:, 1])), BLUE, ease(0.952, 0.958, s.v))  # noqa: E731
    p = np.array([(0.096, 0.056, 0), (0.138, 0.072, 0), (0.166, 0.112, 0), (0.194, 0.150, 0), (0.209, 0.160, 0)])
    m.tube(p, [0.033, 0.0265, 0.0195, 0.0150, 0.0142], spout, 14, steps=3, ends=(False, False))
    m.lathe([(0.0142, 0), (0.0120, 0.002), (0.0095, 0.0005), (0.008, -0.010), (0, -0.012)], 14, lambda s: lay(s.fill(BLUE), "3a2a20", ease(0.0095, 0.008, s.r)), at=(0.2085, 0.1597, 0), R=spin(roll=-56))
    m.tube([(-0.106, 0.128, 0), (-0.150, 0.142, 0), (-0.182, 0.118, 0), (-0.176, 0.074, 0), (-0.142, 0.046, 0), (-0.108, 0.044, 0)], [0.0145, 0.0125, 0.0122, 0.0122, 0.0125, 0.0145], lambda s: lay(base(s), BLUE, 0.95 * ease(0.0035, 0.0022, np.abs(s.p[:, 2])) * ease(0.1, 0.16, s.v) * ease(0.9, 0.84, s.v)), 12, steps=3)
    m.socket("grip", (-0.180, 0.096, 0))
    m.socket("tip", (0.214, 0.163, 0))
    return m


@entry("cook-bread-basket", "Bread basket", (28, 32), "An oval willow basket with a plaited rim. Rolls sit on its floor at 0.02 m.")
def bread_basket():
    m = Piece(512, ao=0.05, mat="matt")
    n, rows, H, stakes = 52, 7, 0.108, 26
    ez = 0.72
    y0 = 0.008

    def shape(sign):
        def f(a, r, y):
            j = (y - y0) / (H - y0) * rows
            bump = 0.0048 * np.cos(stakes / 2 * a + pi * np.floor(np.clip(j, 0, rows - 0.01))) * ease(0.0, 0.5, j)
            return (r + sign * bump) * np.sin(a), y, (r + sign * bump) * np.cos(a) * ez

        return f

    def willow(s):
        j = (s.y - y0) / (H - y0) * rows
        i = np.floor(np.clip(j, 0, rows - 0.01))
        f = j - i
        q = np.cos(stakes / 2 * s.a + pi * i)
        c = shade(s.fill("c48b48"), 0.07 * np.sin(i * 5.1 + 1) + 0.05 * noise(np.column_stack((s.a * 0.2, s.y, 0 * s.y)), (7, 260, 1), 3))
        c = lay(c, "eec283", 0.65 * ease(-0.1, 0.9, q) * np.sin(pi * np.clip(f, 0, 1)))
        c = lay(c, "5c3718", 0.85 * ease(0.16, 0.02, np.minimum(f, 1 - f)))
        return lay(c, "6e4420", 0.7 * ease(-0.45, -0.95, q))

    wall = []
    for i in range(rows):
        a, b = y0 + (H - y0) * i / rows, y0 + (H - y0) * (i + 1) / rows
        wall += [(0.1755 + 0.030 * a / H, a), (0.1795 + 0.030 * (a + b) / 2 / H, (a + b) / 2)]
    wall.append((0.1755 + 0.030, H))
    m.lathe(np.array(wall), n, willow, shape=shape(1), crease=70)
    inner = [(0.200, H), (0.172, 0.022), (0.168, 0.0195)]
    m.lathe(inner, 44, lambda s: shade(willow(s), -0.2), shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * ez))

    def floor(s):
        c = shade(s.fill("b27a3c"), 0.06 * noise(s.p, 30, 2))
        q = s.a * 9 / pi
        ringy = (s.r / 0.0145) % 1
        over = np.cos(pi * (np.floor(q) + np.floor(s.r / 0.0145)))
        c = lay(c, "e2b374", 0.55 * np.sin(pi * ringy) * (0.6 + 0.4 * over))
        return lay(c, "5c3718", 0.7 * ease(0.16, 0.03, np.minimum(ringy, 1 - ringy)))

    m.lathe([(0.168, 0.0195), (0, 0.0195)], 44, floor, shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * ez))
    m.lathe([(0, 0), (0.170, 0), (0.1765, 0.004), (0.176, 0.010)], 44, "8a5a2a", density=0.4, shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * ez))
    # Plaited border: two strands crossing over each other.
    for k in (0, 1):
        a = np.linspace(0, tau, 43)[:-1]
        path = [((0.204 + 0.0062 * cos(11 * t + k * pi)) * sin(t), H + 0.002 + 0.0062 * sin(11 * t + k * pi), (0.204 + 0.0062 * cos(11 * t + k * pi)) * cos(t) * ez) for t in a]
        m.tube(path, 0.0092, lambda s: lay(shade(s.fill("bd8341"), 0.12 * s.n[:, 1]), "f0c98c", 0.55 * ease(0.5, 1, s.n[:, 1])), 6, closed=True, density=0.7)
    m.socket("top", (0, 0.0195, 0))
    return m


# Takeaway


def carton(m, w, h, d, t, outside, inside, *, r=0.006, **kw):
    """An open box with thin walls, standing on the origin."""

    def paint(s):
        # Walls that face the middle are the inside of the box.
        within = (np.abs(s.m[:, 1]) < 0.7) & ((s.m[:, 0] * s.x + s.m[:, 2] * s.z) < 0)
        return np.where(within[:, None], evaluate(inside, s), evaluate(outside, s))

    ring_at = lambda q: rounded(w - 2 * q, d - 2 * q, max(r - q, 0.0012), 1)  # noqa: E731
    rows = [(ring_at(q), y) for q, y in ((0.0015, 0), (0, 0.0015), (0, h - 0.0008), (t * 0.5, h), (t, h - 0.0008), (t, t))]
    m.prism(ring_at(0), rows, paint, cap=inside, edge=lambda p: np.where(p[:, 1] > h * 0.5, np.abs(p[:, 1] - h), 9.0), **kw)


def evaluate(paint, s):
    return paint(s) if callable(paint) else s.fill(paint)


def pizza_art():
    a = Art(0.54, 0.54, 1500)
    a.rect(0, 0, 0.50, 0.50, CHERRY, 0.030).rect(0, 0, 0.476, 0.476, "efdcb6", 0.020)
    a.oval(0, 0.026, 0.158, 0.158, "a8622a").oval(0, 0.026, 0.150, 0.150, "e5ab5a").oval(0, 0.026, 0.128, 0.128, "c43a22").oval(0, 0.026, 0.120, 0.120, "f6cf6a")
    rng = Random(3)
    for i in range(9):
        t, r = i * 2.4, 0.092 * ((i + 0.5) / 9) ** 0.5
        a.oval(r * cos(t), 0.026 + r * sin(t), 0.0185, 0.0185, "a52a1c").oval(r * cos(t) - 0.002, 0.028 + r * sin(t), 0.0145, 0.0145, "cf4a2e")
    for i in range(6):
        t, r = i * 1.07 + 0.5, 0.070 + 0.02 * (i % 2)
        x, y, q = r * cos(t), 0.026 + r * sin(t), rng.uniform(0, pi)
        a.poly([(x - 0.016 * cos(q), y - 0.016 * sin(q)), (x + 0.007 * sin(q), y - 0.007 * cos(q)), (x + 0.016 * cos(q), y + 0.016 * sin(q)), (x - 0.007 * sin(q), y + 0.007 * cos(q))], "4f8a2e")
    a.text("PIZZA", 0, -0.181, 0.052, CHERRY, bold=1.9)
    for s in (-1, 1):
        a.line([(s * 0.118, -0.181), (s * 0.198, -0.181)], CHERRY, 0.006).oval(s * 0.198, 0.200, 0.011, 0.011, CHERRY)
    return a


def card(tone="d9b27a", seed=0):
    """Brown corrugated card, paler along the cut edges."""

    def paint(s):
        c = shade(s.fill(tone), 0.016 * noise(s.p, (90, 90, 90), seed) + 0.03 * noise(s.p, 7, seed + 1))
        c = shade(c, 0.018 * np.sin(s.x * 2 * pi / 0.0085) * (np.abs(s.m[:, 1]) > 0.7))
        return lay(c, tint(tone, 0.28), 0.5 * ease(0.005, 0.001, s.edge))

    return paint


@entry("cook-pizza-box", "Pizza box", (26, 36), closed="A flat card box with a pizza printed on the lid.", open="The lid folded back and a sheet of greaseproof paper inside. A pizza sits at 0.012 m.")
def pizza_box(state):
    m = Piece(512 if state == "open" else (1024, 512), ao=0.05, mat="matt")
    W, H = 0.56, 0.066
    brown, art = card(), pizza_art()

    def printed(s):
        c = brown(s)
        top = s.m[:, 1] > 0.7
        c = np.where(top[:, None], art.over(c, s.x, -s.z), c)
        band = ease(0.012, 0.0135, s.y) * ease(H - 0.012, H - 0.0135, s.y) * (np.abs(s.m[:, 1]) < 0.4)
        stripe = np.floor((s.x + s.z) / 0.028) % 2
        return lay(c, CHERRY, 0.9 * band * stripe)

    if state == "closed":
        m.box((0, 0, 0), (W, H, W), printed, 0.004)
        for s in (-1, 1):
            m.box((s * 0.17, 0.030, W / 2 - 0.001), (0.064, 0.030, 0.006), card("cda268", 2), 0.0025, density=0.7)
        m.socket("top", (0, H, 0))
        return m
    t = 0.007

    def grease(s):
        c = card("e3c391", 3)(s)
        d = np.maximum(np.abs(s.x), np.abs(s.z))
        flat = s.m[:, 1] > 0.7
        k = ease(0.2445, 0.2415, d + 0.0045 * noise(s.p, 13, 4)) * flat
        sheet = shade(s.fill("fbf3e1"), 0.02 * noise(s.p, 30, 2))
        g = 0.0415
        line = np.minimum(np.abs(s.x / g - np.round(s.x / g)), np.abs(s.z / g - np.round(s.z / g))) * g
        sheet = lay(sheet, "d9534c", 0.75 * ease(0.0030, 0.0017, line))
        for a, off in ((0.35, 0.05), (1.9, -0.07), (2.6, 0.11)):
            e = np.abs(s.x * cos(a) + s.z * sin(a) - off)
            sheet = lay(lay(sheet, "c9b993", 0.5 * ease(0.0045, 0.0008, e)), "ffffff", 0.5 * ease(0.0025, 0.0010, np.abs(e - 0.005)))
        return lay(c, sheet, k) if np.ndim(k) == 0 else c + (sheet - c) * k[:, None]

    inside = Art(0.40, 0.30, 1500)
    inside.oval(0, 0.032, 0.088, 0.088, CHERRY).oval(0, 0.032, 0.081, 0.081, "e3c391")
    for q in np.arange(4) * pi / 4 + 0.2:
        inside.line([(-0.081 * cos(q), 0.032 - 0.081 * sin(q)), (0.081 * cos(q), 0.032 + 0.081 * sin(q))], CHERRY, 0.0052)
    inside.text("ENJOY", 0, -0.104, 0.036, CHERRY, bold=1.7)

    def sides(s):
        c = brown(s)
        band = ease(0.012, 0.0135, s.y) * ease(H - 0.012, H - 0.0135, s.y) * (np.abs(s.m[:, 1]) < 0.4)
        return lay(c, CHERRY, 0.9 * band * (np.floor((s.x + s.z) / 0.028) % 2))

    carton(m, W, H, W, t, sides, grease)
    # The lid turns on the back edge and leans away.
    lid = m.part()
    carton(lid, W, 0.050, W, t, lambda s: np.where((s.m[:, 1] < -0.7)[:, None], art.over(brown(s), s.x, s.z), brown(s)), lambda s: np.where((s.m[:, 1] > 0.7)[:, None], inside.over(card("e3c391", 5)(s), -s.x, s.z), card("e3c391", 5)(s)), r=0.005)
    with m.at((0, H - 0.003, -W / 2 + 0.002), spin(pitch=-112)):
        # Local -Z becomes up the lid; its hollow faces the pizza.
        m.place(lid, (0, 0, W / 2), spin(roll=180), (1, 1, 1))
    m.socket("top", (0, 0.012, 0))
    return m


@entry("cook-takeaway-bag", "Takeaway bag", (24, 14), "A brown paper bag with rope handles and a red cloche printed on the front.")
def takeaway_bag():
    m = Piece(512, ao=0.05, mat="matt")
    W, D, H = 0.30, 0.18, 0.33
    kraft = card("c99a62", 1)
    a = Art(0.26, 0.26, 1800)
    a.oval(0, 0.0, 0.092, 0.092, "f8ecd2").oval(0, 0, 0.084, 0.084, CHERRY).oval(0, 0, 0.078, 0.078, "f8ecd2")
    arc = [(0.050 * cos(t), -0.018 + 0.047 * sin(t)) for t in np.linspace(0, pi, 21)]
    a.poly(arc, CHERRY).rect(0, -0.027, 0.122, 0.0095, CHERRY, 0.0045).oval(0, 0.0345, 0.0085, 0.0085, CHERRY)
    a.line([(-0.034 * cos(t), -0.014 + 0.033 * sin(t)) for t in np.linspace(0.35, 1.25, 7)], "f8ecd2", 0.0048)

    def paper(s):
        c = kraft(s)
        side = np.abs(s.m[:, 0]) > 0.7
        # A folded gusset on each side and creases near the foot.
        g = np.abs(s.z)
        c = lay(c, "8f6536", 0.5 * side * ease(0.006, 0.001, np.abs(g - np.maximum(0, 0.075 - s.y))))
        c = lay(c, "a87845", 0.45 * ease(0.0035, 0.0008, np.abs(s.y - 0.078 - 0.004 * noise(s.p, 6, 3))))
        c = shade(c, 0.07 * noise(s.p, (9, 5, 9), 5, 3))
        c = lay(c, "e9c594", 0.6 * ease(H - 0.016, H - 0.013, s.y) * ease(H - 0.0095, H - 0.0125, s.y))
        for z in (-1, 1):
            face = z * s.m[:, 2] > 0.7
            c = np.where(face[:, None], a.over(c, z * s.x, s.y - 0.165), c)
        return c

    rings, _inner = [], []
    for y, k, puff in ((0, 0.975, 0), (0.006, 1.0, 0), (0.10, 1.015, 0.004), (0.22, 1.0, -0.002), (H, 0.985, -0.003)):
        o = rounded(W * k, D * k, 0.010, 1)
        o = np.vstack([np.linspace(o[i], o[(i + 1) % len(o)], 4 if i % 2 else 2)[:-1] for i in range(len(o))])
        o[:, 0] *= 1 - 0.10 * puff * np.cos(o[:, 1] * 30)
        rings.append(np.column_stack((o[:, 0], np.full(len(o), y) + (0.004 * np.sin(o[:, 0] * 31) if y == H else 0), o[:, 1])))
    m.loft(rings, paper, close=(True, False))
    top = rings[-1]
    low = top * (0.965, 1, 0.94) - (0, 0.14, 0)
    m.grid(np.concatenate((np.array([top, low]), np.array([top, low])[:, :1]), 1), lambda s: shade(kraft(s), -0.45 * ease(H, H - 0.10, s.y)))
    m.flat(np.array(low)[:, [0, 2]], H - 0.139, "5b3f22", density=0.3)
    for s in (-1, 1):
        z = s * (D / 2 - 0.004)
        m.tube(
            [(-0.062, H - 0.030, z + s * 0.004), (-0.062, H + 0.030, z + s * 0.002), (-0.040, H + 0.076, z - s * 0.012), (0.040, H + 0.076, z - s * 0.012), (0.062, H + 0.030, z + s * 0.002), (0.062, H - 0.030, z + s * 0.004)], 0.0062, lambda q: shade(q.fill("b07f48"), 0.24 * np.sin((q.v * 60 + q.u) * tau)), 7, steps=3
        )
        m.box((0, H - 0.050, s * (D / 2 - 0.0005)), (0.165, 0.030, 0.0045), card("bd8d54", 4), 0.002, density=0.6)
    m.socket("grip", (0, H + 0.074, 0))
    m.socket("top", (0, H - 0.139, 0))
    return m


@entry("cook-noodle-box", "Noodle box", (26, 28), "An open folded carton with red waves and a wire handle. Noodles fill it to 0.135 m.")
def noodle_box():
    m = Piece(512, ao=0.05, mat="satin")
    H = 0.165
    lo, hi = (0.150, 0.122), (0.212, 0.180)

    def white(s):
        c = shade(s.fill("f8f2e6"), 0.025 * noise(s.p, 9, 1))
        return lay(c, "d9cbb2", 0.4 * ease(0.03, 0.0, s.y))

    def printed(s):
        c = white(s)
        u = np.where(np.abs(s.m[:, 0]) > 0.6, s.z, s.x)
        k = 0.044
        for row in (2, 1, 0):
            h = 0.026
            q = u / k + 0.5 * (row % 2)
            d = np.hypot((q - np.round(q)) * 2, np.maximum(s.y - 0.004 - h * row * 0.72, 0) / h)
            on = d < 1
            c = np.where(on[:, None], lay(s.fill(CHERRY), "f8f2e6", ease(0.40, 0.62, np.sin(d * pi * 3) ** 2)), c)
        c = lay(c, CHERRY, ease(0.0034, 0.0022, np.abs(s.y - 0.140)) * (np.abs(s.m[:, 1]) < 0.7))
        face = np.abs(s.m[:, 2]) > 0.6
        d = np.hypot(s.x, s.y - 0.100)
        c = lay(c, CHERRY, face * ease(0.0265, 0.0250, d))
        for _a, b in ((0.0, 0.0145), (0.0, 0.0045)):
            c = lay(c, "f8f2e6", face * ease(0.0020, 0.0010, np.abs(np.hypot(s.x, (s.y - 0.0935) * 1.0) - b)) * (s.y > 0.0935))
        c = lay(c, "f8f2e6", face * ease(0.0022, 0.0012, np.abs(s.y - 0.0935)) * (np.abs(s.x) < 0.0165))
        return c

    def ring_at(y, w, d, r=0.006):
        o = rounded(w, d, r, 1)
        return np.column_stack((o[:, 0], np.full(len(o), y), o[:, 1]))

    loop = lambda q: np.concatenate((np.array(q), np.array(q)[:, :1]), 1)  # noqa: E731
    m.loft([ring_at(0, lo[0] - 0.004, lo[1] - 0.004), ring_at(0.003, *lo), ring_at(H, *hi)], printed, close=(True, False))
    m.grid(loop([ring_at(H, *hi), ring_at(H, hi[0] - 0.006, hi[1] - 0.006), ring_at(0.012, lo[0], lo[1])]), lambda s: shade(white(s), -0.32 * ease(0.15, 0.06, s.y)))
    m.flat(ring_at(0.012, lo[0], lo[1])[:, [0, 2]], 0.012, "b9a98c", density=0.4)
    # Four flaps folded outwards.
    for yaw, half, out, long, lift in ((0, 0.098, hi[1] / 2 - 0.002, 0.068, 34), (180, 0.098, hi[1] / 2 - 0.002, 0.068, 34), (90, 0.082, hi[0] / 2 - 0.002, 0.050, 22), (-90, 0.082, hi[0] / 2 - 0.002, 0.050, 22)):
        o = rounding([(-half, 0), (half, 0), (half * 0.72, long), (-half * 0.72, long)], [0, 0, 0.016, 0.016], 3)
        with m.at((0, H - 0.002, 0), spin(yaw)):
            with m.at((0, 0, out), spin(pitch=-lift)):
                cast(m, o, [(0.0008, 0), (0, 0.001), (0.0008, 0.0036)], white, density=0.7)
    wire = steel("a4b0b7")
    s = hi[0] / 2
    m.tube([(-s - 0.002, 0.112, 0), (-s - 0.016, 0.160, 0.0), (-s + 0.004, 0.232, 0.0), (-0.036, 0.276, 0.0), (0.036, 0.276, 0.0), (s - 0.004, 0.232, 0.0), (s + 0.016, 0.160, 0.0), (s + 0.002, 0.112, 0)], 0.0040, wire, 6, steps=3, mat="steel")
    for k in (-1, 1):
        ring(m, 0.0065, 0.0030, wire, at=(k * (s - 0.006), 0.110, 0), R=spin(roll=90), n=10, side=5, mat="steel")
    m.socket("top", (0, 0.135, 0))
    m.socket("grip", (0, 0.276, 0))
    return m


@entry("cook-chip-cone", "Chip cone", (24, 26), "A striped paper cone with a folded foot, open at the top. Chips fill it to 0.17 m.")
def chip_cone():
    m = Piece(512, ao=0.05, mat="satin")
    cut = lambda a, r, y: (r, y - 0.024 * np.cos(a) * ease(0.05, 0.20, y))  # noqa: E731

    def stripes(s):
        q = s.a * 10 / tau
        c = shade(s.fill("fbf2df"), 0.03 * noise(s.p, 14, 1))
        c = lay(c, shade(s.fill(CHERRY), 0.05 * noise(s.p, 12, 2)), ease(0.235, 0.258, np.abs(q - np.round(q))) * 1.0)
        c = lay(c, "fbf2df", ease(0.022, 0.020, s.y))
        seam = np.remainder(s.a - 2.4 + pi, tau) - pi
        return lay(c, "8c2730", 0.4 * ease(0.03, 0.0, np.abs(seam)) * (seam > 0))

    m.lathe([(0, 0), (0.030, 0), (0.034, 0.003), (0.104, 0.205), (0.1055, 0.2085)], 40, stripes, shape=cut)
    m.lathe([(0.1055, 0.2085), (0.1025, 0.2085), (0.0985, 0.200), (0.040, 0.030), (0, 0.028)], 40, lambda s: shade(lay(s.fill("f6ead0"), "d9c49c", 0.5 * ease(0.16, 0.05, s.y)), -0.25 * ease(0.15, 0.04, s.y)), shape=cut)
    m.socket("top", (0, 0.170, 0))
    m.socket("grip", (0, 0.10, 0))
    return m


@entry("cook-drink-cup", "Takeaway cup", (22, 16), "A striped paper cup with a white lid and a teal straw.")
def drink_cup():
    m = Piece(512, ao=0.03, mat="satin")
    a = Art(0.12, 0.12, 2200)
    a.oval(0, 0, 0.036, 0.036, "fbf2df").oval(0, 0, 0.032, 0.032, CHERRY).oval(0, 0, 0.0285, 0.0285, "fbf2df")
    a.rect(0, -0.004, 0.022, 0.026, CHERRY, 0.004).rect(0, 0.0105, 0.028, 0.006, CHERRY, 0.002).line([(0.002, 0.012), (0.008, 0.024)], CHERRY, 0.0034)

    def sides(s):
        q = s.a * 12 / tau
        c = shade(s.fill("fbf2df"), 0.03 * noise(s.p, 14, 1) + 0.05 * s.n[:, 1])
        c = lay(c, shade(s.fill(CHERRY), 0.05 * noise(s.p, 12, 2)), ease(0.235, 0.262, np.abs(q - np.round(q))))
        c = lay(c, "fbf2df", ease(0.0085, 0.0075, s.y))
        return a.over(c, (np.remainder(s.a + pi, tau) - pi) * 0.060, s.y - 0.098)

    m.lathe([(0, 0.004), (0.046, 0.004), (0.048, 0), (0.0515, 0), (0.0525, 0.003), (0.0685, 0.182), (0.0700, 0.186)], 36, sides, density=1.1)

    def lid(s):
        c = shade(s.fill("f6f2ea"), 0.08 * s.n[:, 1])
        c = lay(c, "cfc7b8", 0.55 * ease(0.0022, 0.0006, np.abs(s.r - 0.0425)) * (s.m[:, 1] > 0.6))
        for t in (0.7, 2.8, 4.9):
            d = np.hypot(s.x - 0.029 * sin(t), s.z - 0.029 * cos(t))
            c = lay(c, "c9c1b2", 0.7 * ease(0.0016, 0.0004, np.abs(d - 0.0068)))
        return c

    m.lathe([(0.0695, 0.180), (0.0735, 0.181), (0.0750, 0.1845), (0.0750, 0.1935), (0.0725, 0.1965), (0.0660, 0.1970), (0.0630, 0.2050), (0.0600, 0.2085), (0.0535, 0.2085), (0.0510, 0.2045), (0, 0.2045)], 36, lid, mat="gloss")
    straw(m, (0.004, 0.200, 0.0), (-0.012, 0.272, 0.004), bend=(-0.038, 0.306, 0.012), tones=(TEAL, "fbf3e2"), r=0.0066, turns=8)
    m.socket("grip", (0, 0.10, 0))
    return m


@entry("cook-ice-cream-cone", "Ice cream cone", (22, 12), "A crisp waffle cone standing on its tip. The scoop sits at 0.205 m.")
def ice_cream_cone():
    m = Piece(512, ao=0.03, mat="matt")

    def wafer(s):
        y = np.sqrt(np.clip(s.r / 0.062, 0, 2)) * 0.0 + s.y
        a, b = s.a * 9 / tau + y / 0.046, s.a * 9 / tau - y / 0.046
        d = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b)))
        c = ramp(d, (0, "f0bf74"), (0.10, "e2a553"), (0.22, "bd7a34"), (0.5, "c98840"))
        c = shade(c, 0.09 * noise(s.p, 24, 2, 3))
        return lay(c, "8f5522", 0.45 * ease(0.2, 0.8, noise(s.p, 11, 5)))

    grid_up = lambda a, r, y: (r * (1 + 0.022 * (np.maximum(np.cos(tau * (a * 9 / tau + y / 0.046)), np.cos(tau * (a * 9 / tau - y / 0.046))) - 0.4) * ease(0.01, 0.03, r)), y)  # noqa: E731
    wall = np.array([(0, 0.0), (0.0065, 0.003), *[(0.0085 + 0.0535 * t, 0.010 + 0.176 * t) for t in np.linspace(0, 1, 9)]])
    m.lathe(wall, 45, wafer, shape=grid_up)
    m.lathe([(0.0605, 0.180), (0.0685, 0.184), (0.0705, 0.192), (0.0715, 0.206), (0.0690, 0.2095), (0.0655, 0.207)], 36, lambda s: lay(shade(s.fill("d99a4a"), 0.10 * np.cos(s.a * 36) * (np.abs(s.m[:, 1]) < 0.6) + 0.06 * noise(s.p, 20, 1)), "f6cc86", 0.55 * ease(0.204, 0.209, s.y)))
    m.lathe([(0.0655, 0.207), (0.0610, 0.186), (0.030, 0.090), (0, 0.075)], 28, lambda s: shade(wafer(s), -0.25 * ease(0.2, 0.12, s.y)), density=0.6)
    m.socket("top", (0, 0.205, 0))
    m.socket("grip", (0, 0.10, 0))
    return m


__all__ = ["BRASS", "OAK", "ON_SIDE", "X", "Y", "V", "enamel", "framed", "unit"]

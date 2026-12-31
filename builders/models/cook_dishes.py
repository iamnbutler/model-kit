"""Soup, pasta, rice, noodles, sushi, ices and sauces: the parts that fill a plate or bowl.

Fills are discs that sit at a bowl's or pot's `top` socket. They fit the soup
bowl as they are. Scale by 1.2 for the noodle bowl and 1.35 for the stockpot.
"""

from cook import entry
from cook_shapes import (
    Random,
    V,
    X,
    Y,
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
    ruffle,
    shade,
    sin,
    spin,
    tau,
    tone,
    unit,
)
from handpaint import Piece

FLAT = (24, 46)
FILL = 0.146


def piece(sheet=256, **kw):
    kw.setdefault("mat", "satin")
    kw.setdefault("ao", 0.03)
    return Piece(sheet, **kw)


# Soup


SOUPS = {
    "tomato": ("cf4a26", "f0814a", "a33218"),
    "onion": ("b9772c", "e2ac58", "86501a"),
    "mushroom": ("b99a78", "dcc6a4", "8d7053"),
    "pumpkin": ("e2822a", "f8b055", "b85e18"),
    "pea": ("7ba63c", "add06a", "547d26"),
    "broth": ("b0702c", "dda14e", "7c4817"),
    "burnt": ("2c211d", "4d3a30", "15100f"),
}


@entry(
    "cook-soup",
    "Soup",
    FLAT,
    tomato="Tomato soup with a swirl of cream and basil.",
    onion="Onion soup with a floating cheese crouton.",
    mushroom="Cream of mushroom with three slices on top.",
    pumpkin="Pumpkin soup with cream and seeds.",
    pea="Pea soup with a few whole peas.",
    broth="Clear brown stock for noodles.",
    burnt="Scorched and still smoking. Nobody ordered this.",
)
def soup(kind):
    m = piece(mat="gloss", rough={"gloss": 0.24})
    base, lit, dark = SOUPS[kind]

    def paint(s):
        c = shade(s.fill(base), 0.05 * noise(s.p, 11, 1))
        c = lay(c, lit, 0.5 * ease(0.1, 0.8, noise(s.p, 9, 3)))
        c = lay(c, dark, 0.55 * ease(FILL * 0.86, FILL, s.r))
        if kind in ("tomato", "pumpkin"):
            # One spiral of cream, drawn out by a spoon.
            q = s.r / FILL * 2.1 - s.a / tau
            line = np.abs(q - np.round(q)) * FILL / 2.1
            c = lay(c, "fdf1da", 0.9 * ease(0.0085, 0.0045, line + 0.003 * noise(s.p, 14, 5)) * ease(0.1, 0.085, s.r) * ease(0.008, 0.02, s.r))
        if kind in ("onion", "broth"):
            d = noise(s.p, 34, 7, 1)
            c = lay(c, "f3cf7c", 0.55 * ease(0.4, 0.5, d) * ease(0.62, 0.52, d))
        if kind == "burnt":
            c = lay(c, "7a4a28", 0.6 * ease(0.03, 0.008, np.abs(noise(s.p, 9, 8, 2))))
        return c

    m.lathe([(FILL, -0.012), (FILL, 0.0), (FILL * 0.95, 0.0035), (FILL * 0.6, 0.005), (0, 0.005)], 34, paint, mat="gloss" if kind != "burnt" else "satin")
    rng = Random(3)
    if kind == "tomato":
        for i in range(2):
            leaf(m, 0.066, 0.042, leafy("2f6e22", "4f9a2e", "a4d25e", 0.066, 0.042, 4), curl=0.15, cup=0.25, tip=0.6, rows=5, cols=4, at=(-0.004, 0.007, 0), R=spin(40 + 130 * i, -10))
    elif kind == "onion":

        def melt(s):
            c = lay(shade(s.fill("f4c65a"), 0.05 * noise(s.p, 22, 1)), "b9702a", 0.7 * ease(0.2, 0.55, noise(s.p, 26, 3)))
            return np.where((s.m[:, 1] < 0.4)[:, None], shade(s.fill("c98a44"), 0.08 * noise(s.p, 30, 2)), c)

        m.lathe(curve([(0, 0.002), (0.058, 0.002), (0.063, 0.012), (0.058, 0.024), (0.03, 0.029), (0, 0.03)], 1), 20, melt, at=(0.012, 0, -0.012), mat="satin", shape=lambda a, r, y: (r * (1 + 0.04 * np.cos(4 * a)), y))
        p = m.part()
        p.tube([(-0.024, 0, 0), (0, 0.002, 0.008), (0.024, 0, 0)], 0.0036, "f3dba4", 5, steps=2)
        for i in range(7):
            a = i * tau / 7 + 0.4
            m.place(p, (0.103 * sin(a), 0.005, 0.103 * cos(a)), spin(rng.uniform(0, 360)))
    elif kind == "mushroom":
        from cook_produce import mushroom_slice

        p = m.part()
        with p.at(scale=0.52):
            mushroom_slice(p)
        for i in range(3):
            a = i * tau / 3 + 0.4
            m.place(p, (0.045 * sin(a), 0.004, 0.045 * cos(a)), spin(np.degrees(a) + 30, 3, 4))
        for i in range(12):
            a, r = i * 2.39996, 0.06 + 0.055 * rng.random()
            m.lathe([(0.0042, 0), (0.003, 0.0014), (0, 0.0018)], 5, "4f9a2e", at=(r * sin(a), 0.0045, r * cos(a)), density=0.5)
    elif kind == "pumpkin":
        p = m.part()
        p.lathe([(0.01, 0), (0.0085, 0.0034), (0, 0.0046)], 9, lambda s: lay(s.fill("7d9a4a"), "c9d68a", 0.7 * ease(0.004, 0.0085, s.r)), shape=lambda a, r, y: (r * np.sin(a) * 0.62, y, r * np.cos(a) * (1.1 + 0.35 * np.cos(a))))
        for i in range(8):
            a, r = i * 2.39996, 0.052 * ((i + 0.4) / 8) ** 0.5
            m.place(p, (r * sin(a), 0.0045, r * cos(a)), spin(rng.uniform(0, 360)))
    elif kind == "pea":
        p = m.part()
        p.lathe(np.array([(0.9, -0.35), (1.0, 0.1), (0.8, 0.62), (0.42, 0.92), (0, 1.0)]) * 0.0135, 10, lambda s: ramp(s.y / 0.0135, (-0.3, "4c7a24"), (0.4, "7fb43c"), (1, "b4dc74")), crease=80)
        for i in range(11):
            a, r = i * 2.39996 + 0.6, 0.09 * ((i + 0.4) / 11) ** 0.5
            m.place(p, (r * sin(a), 0.004, r * cos(a)), None, rng.uniform(0.9, 1.1))
        leaf(m, 0.05, 0.03, leafy("2f6e22", "5fa032", "b4dc74", 0.05, 0.03, 3), curl=0.1, rows=4, cols=2, at=(0.02, 0.01, 0.0), R=spin(70, -14))
    elif kind == "burnt":
        for i in range(6):
            a, r = i * 2.39996, 0.1 * ((i + 0.4) / 6) ** 0.5
            m.lathe(curve([(0.02, -0.002), (0.018, 0.007), (0.008, 0.012), (0, 0.013)], 1), 8, lambda s: shade(s.fill("1b1412"), 0.2 * noise(s.p, 40, 2)), at=(r * sin(a), 0.003, r * cos(a)), mat="matt", shape=lambda q, k, y: (k * (1 + 0.2 * np.cos(3 * q)), y), crease=80)
    m.socket("top", (0, 0.006, 0))
    return m


# Eggs in the pan


@entry("cook-scrambled-eggs", "Scrambled eggs", (24, 40), raw="Beaten egg poured across the pan.", setting="Soft curds pushed through egg that is still wet.", cooked="A loose golden heap. Fits a frying pan, toast or plate.", burnt="Brown, dry and stuck.")
def scrambled_eggs(state):
    m = piece(mat="gloss" if state != "burnt" else "satin", rough={"gloss": 0.36})
    base, lit, dark = {"raw": ("f5b932", "fddc7c", "dc951c"), "setting": ("f8cb48", "feeaa0", "dd9a24"), "cooked": ("fad25a", "fff0b0", "e0a030"), "burnt": ("7a5228", "a87c40", "33211a")}[state]

    def curd(s):
        c = shade(s.fill(base), 0.05 * noise(s.p, 16, 1))
        c = lay(c, lit, 0.65 * ease(0.05, 0.55, noise(s.p, 24, 3)) * ease(-0.5, 0.5, s.n[:, 1]))
        c = lay(c, dark, 0.5 * ease(-0.05, -0.5, noise(s.p, 22, 5)))
        return lay(c, "1d1412", 0.7 * ease(0.2, 0.6, noise(s.p, 18, 8))) if state == "burnt" else c

    if state in ("raw", "setting"):

        def pool(s):
            c = lay(shade(s.fill("f5b932"), 0.05 * noise(s.p, 8, 1)), "fddc7c", 0.6 * ease(0.05, 0.7, noise(s.p, 10, 3)))
            c = lay(c, "fff3cc", 0.75 * ease(0.93, 1.0, s.r / (0.188 * (1 + 0.02 * np.cos(4 * s.a)))))
            n = noise(s.p, 36, 5, 1)
            return lay(c, "fff4cc", 0.7 * ease(0.42, 0.5, n) * ease(0.62, 0.54, n))

        m.lathe([(0.185, 0), (0.189, 0.003), (0.182, 0.0075), (0.12, 0.009), (0, 0.009)], 42, pool, shape=lambda a, r, y: (r * (1 + 0.02 * np.cos(4 * a) + 0.012 * np.cos(7 * a)), y))
    if state != "raw":
        parts = []
        for k in range(3):
            p = m.part()
            # A soft fold: ruffled at the edge and dipped along the middle.
            fold = lambda a, r, y, k=k: (r * np.sin(a) * (1.3 + 0.12 * k), y + r * (0.34 * np.cos(2 * a + k) + 0.16 * np.sin(3 * a + 2 * k)) * (0.7 + 0.3 * (k == 1)), r * np.cos(a) * (0.95 + 0.2 * np.cos(3 * a + k) + 0.1 * np.sin(5 * a)))  # noqa: E731
            p.lathe(np.array([(0, -0.42), (0.6, -0.4), (1.0, -0.04), (0.84, 0.34), (0.42, 0.44), (0, 0.3)]) * 0.0215, 9, curd, shape=fold, crease=100)
            parts.append(p)
        if state == "setting":
            rng = Random(6)
            for i in range(24):
                a, r = i * 2.39996, 0.135 * ((i + 0.4) / 24) ** 0.5
                m.place(parts[i % 3], (r * sin(a), 0.013, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-20, 20), rng.uniform(-14, 14)), rng.uniform(0.75, 1.15))
        else:
            heap(m, parts, 34, 0.108, 0.05, seed=4, under=curd, size=0.024, tumble=38, scale=(0.8, 1.35), squash=0.94)
    if state == "cooked":
        from cook_produce import scatter_leaves

        scatter_leaves(m, 11, 0.075, lambda r: 0.06 - 3.2 * r * r, Random(2), size=0.013)
    m.socket("top", (0, 0.01 if state == "raw" else 0.05, 0))
    return m


# Rice, noodles and pasta


def grains(m, count, R, H, tones, seed=1):
    p = m.part()
    p.lathe([(0, -0.0095), (0.0042, -0.005), (0.0048, 0.003), (0, 0.0095)], 5, lambda s: ramp(s.y / 0.01, (-1, tones[1]), (0.4, tones[0]), (1, "fffdf6")), crease=80, density=0.7)
    rng = Random(seed)
    for i in range(count):
        q = (i + 0.5) / count
        r, a = R * q**0.5, i * 2.39996 + rng.uniform(-0.2, 0.2)
        y = H * (1 - (r / R) ** 2) ** 0.7
        m.place(p, (r * sin(a), y, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-35, 35), 90 + rng.uniform(-30, 30)), rng.uniform(0.9, 1.15))


@entry("cook-rice", "Rice", (24, 36), sack="A paper sack of rice, tied with string.", cooked="A fluffy mound for bowls and sushi.", fried="Fried rice with egg, peas and carrot.", burnt="The crust from the bottom of the pan.", views={"sack": (24, 18)})
def rice(state):
    m = piece()
    if state == "sack":
        from handpaint import Art

        art = Art(0.16, 0.2)
        art.oval(0, 0.0, 0.066, 0.066, "c8402f").oval(0, 0.0, 0.056, 0.056, "f7edd6")
        art.poly([(x, -0.008 + 0.026 * (1 - (x / 0.042) ** 2)) for x in np.linspace(-0.042, 0.042, 20)] + [(0.034, -0.032), (-0.034, -0.032)], "ffffff")
        art.poly([(-0.046, -0.006), (0.046, -0.006), (0.03, -0.038), (-0.03, -0.038)], "2f3f6b")

        def paper(s):
            c = shade(s.fill("e6cf9f"), 0.05 * noise(s.p, 12, 1) + 0.04 * np.sin(s.x * 190))
            return np.where((s.m[:, 2] > 0.2)[:, None], art.over(c, s.w[:, 0], s.w[:, 1] - 0.13), c)

        square = lambda a, r, y: (r * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.7, y, r * 0.66 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.75)  # noqa: E731
        m.lathe(curve([(0, 0.002), (0.1, 0.0), (0.122, 0.02), (0.126, 0.1), (0.121, 0.19), (0.094, 0.24), (0.05, 0.262)], 2), 28, paper, shape=square, mat="matt")
        m.lathe(curve([(0.048, 0.26), (0.046, 0.272), (0.066, 0.3), (0.074, 0.318), (0.03, 0.302), (0, 0.296)], 2), 22, lambda s: shade(s.fill("e6cf9f"), 0.12 * np.sin(s.a * 11)), shape=lambda a, r, y: (r * (1 + 0.13 * np.cos(6 * a)) * np.sin(a), y, r * (1 + 0.13 * np.cos(6 * a)) * np.cos(a) * 0.75), mat="matt")
        m.tube([(0.053 * sin(a), 0.265, 0.038 * cos(a)) for a in np.linspace(0, tau, 14)[:-1]], 0.007, "c8402f", 6, closed=True)
        return m
    white, deep = {"cooked": ("fbf6ea", "dccfb6"), "fried": ("f0cf8a", "c9964a"), "burnt": ("5a3c26", "2a1b14")}[state]
    R, H = 0.13, 0.062
    m.lathe(
        curve([(R, 0), (R * 0.97, H * 0.22), (R * 0.75, H * 0.68), (R * 0.4, H * 0.94), (0, H)], 2),
        24,
        lambda s: lay(shade(s.fill(white), 0.04 * noise(s.p, 60, 1)), deep, 0.6 * ease(0.15, 0.5, noise(s.p, 70, 3, 1))),
        mat="matt",
        shape=lambda a, r, y: (r * (1 + 0.03 * np.cos(4 * a)), y + 0.003 * np.cos(7 * a + r * 60)),
    )
    grains(m, 95 if state != "fried" else 70, R * 0.97, H, (white, deep))
    if state == "fried":
        bits = [m.part() for _ in range(3)]
        bits[0].lathe(np.array([(0, -1), (0.85, -0.5), (1, 0.1), (0.6, 0.8), (0, 1)]) * 0.0115, 8, "7fb43c", crease=80)
        chunk(bits[1], (0.018, 0.016, 0.018), "ee8527", b=0.003)
        chunk(bits[2], (0.03, 0.012, 0.024), lambda s: lay(s.fill("f8d352"), "fff2b0", 0.5 * ease(0.2, 0.7, noise(s.p, 40, 1))), b=0.004)
        rng = Random(8)
        for i in range(24):
            q = (i + 0.5) / 24
            r, a = R * 0.9 * q**0.5, i * 2.39996 + 1
            m.place(bits[i % 3], (r * sin(a), H * (1 - (r / R) ** 2) ** 0.7 + 0.004, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-30, 30)))
    m.socket("top", (0, H + 0.004, 0))
    return m


def strands(m, tone_, lit, dark, *, count=9, r=0.0075, R=0.13, H=0.05, seed=2, n=6, finish="satin"):
    """A nest of long strands: loops of different sizes laid over a low mound."""
    rng = Random(seed)

    def paint(s):
        c = lay(s.fill(tone_), lit, 0.6 * ease(0.0, 0.9, s.n[:, 1]))
        return lay(c, dark, 0.5 * ease(-0.1, -0.8, s.n[:, 1]))

    m.lathe(curve([(R * 0.98, -0.004), (R * 0.95, H * 0.3), (R * 0.6, H * 0.72), (0, H * 0.84)], 2), 20, lambda s: lay(shade(s.fill(tone_), -0.14 + 0.1 * np.sin(s.r * 700 + 6 * noise(s.p, 9, 3))), dark, 0.35), density=0.6, mat="matt")
    for i in range(count):
        q = i / max(count - 1, 1)
        big = R * (0.95 - 0.62 * q)
        off = V(rng.uniform(-1, 1), 0, rng.uniform(-1, 1)) * (R - big) * 0.45
        k = 26 if big > 0.08 else 20
        a = np.linspace(0, tau, k + 1)[:-1]
        f, g = rng.uniform(0, tau), rng.uniform(0, tau)
        rr = big * (1 + 0.07 * np.sin(3 * a + f) + 0.045 * np.sin(5 * a + g))
        P = np.column_stack((rr * np.sin(a) + off[0], np.zeros(k), rr * np.cos(a) + off[2]))
        d = np.hypot(P[:, 0], P[:, 2])
        P[:, 1] = np.maximum(H * (1 - np.clip(d / R, 0, 1) ** 2) ** 0.7, 0) + r * 0.7 + 0.35 * r * np.sin(4 * a + f)
        m.tube(P, r, paint, n, closed=True, mat=finish, density=0.8, crease=80)


@entry("cook-spaghetti", "Spaghetti", (24, 34), dry="A tied bundle of dry spaghetti, lying along X.", cooked="A nest of cooked spaghetti for a plate or bowl.", burnt="Boiled dry and stuck together.")
def spaghetti(state):
    m = piece()
    if state == "dry":
        rng = Random(2)
        p = m.part()
        p.lathe([(0, -0.17), (0.0052, -0.17), (0.0052, 0.17), (0, 0.17)], 5, lambda s: lay(shade(s.fill("eebf56"), 0.08 * np.sin(s.a * 2)), "fbe3a2", ease(0.165, 0.17, np.abs(s.y))), crease=80, density=0.6)
        for i in range(30):
            q = (i + 0.3) / 30
            a, r = i * 2.39996, 0.034 * q**0.5
            t = 6 * r / 0.034
            m.place(p, (rng.uniform(-0.006, 0.006), 0.036 + r * sin(a) * 0.9, r * cos(a)), spin(t * cos(a) * 0.5, 0, 90 + t * sin(a) * 0.4))
        m.tube([(0.0, 0.036 + 0.038 * sin(a), 0.042 * cos(a)) for a in np.linspace(0, tau, 15)[:-1]], 0.0065, "c8402f", 6, closed=True)
        return m
    strands(m, *(("f3d389", "fceabb", "c99b4a") if state == "cooked" else ("3a2a20", "5c4433", "18110f")), count=10)
    m.socket("top", (0, 0.052, 0))
    return m


@entry("cook-noodles", "Noodles", (24, 36), dry="A pressed cake of dry noodles.", cooked="A soft swirl of noodles that sits just under the broth line.", burnt="Dry, dark and tangled.")
def noodles(state):
    m = piece()
    if state == "dry":

        def wavy(s):
            q = np.sin(s.x * 260 + 5 * np.sin(s.z * 55)) * np.sin(s.z * 110 + 3 * np.sin(s.x * 38))
            c = shade(s.fill("efc872"), 0.05 * noise(s.p, 14, 1))
            return lay(lay(c, "fbe6ac", 0.7 * ease(0.1, 0.7, q)), "b9843a", 0.7 * ease(-0.05, -0.7, q))

        m.slab((0, 0, 0), (0.21, 0.05, 0.19), wavy, r=0.04, b=0.014, seg=4, soft=2)
        for i in range(7):
            z = (i - 3) * 0.0245
            t = np.linspace(-1, 1, 17)
            m.tube([(0.082 * q, 0.05 + 0.0025 * cos(q * 30 + i), z + 0.0068 * sin(q * 23 + i * 1.2)) for q in t], 0.0062, lambda s: lay(s.fill("f0cb78"), "fdebb8", 0.6 * ease(0.2, 1, s.n[:, 1])), 5, steps=1, crease=80)
        return m
    strands(m, *(("f7e2a4", "fff4cf", "cfa95c") if state == "cooked" else ("4a3322", "6b4c33", "1d1410")), count=8, r=0.0098, R=0.14, H=0.032, seed=6, n=6)
    # A few loops rise out of the bowl.
    m.socket("top", (0, 0.036, 0))
    return m


@entry("cook-pasta-sauce", "Pasta sauce", FLAT, tomato="Tomato sauce with a basil leaf.", bolognese="Rich meat sauce.", pesto="Green pesto with pine nuts.", carbonara="Creamy, with crisp bacon and pepper.")
def pasta_sauce(kind):
    m = piece(mat="gloss", rough={"gloss": 0.3})
    base, lit, dark = {"tomato": ("cb3a20", "ee7040", "97261a"), "bolognese": ("8e3a1e", "bd6233", "5a2212"), "pesto": ("5d8f2c", "9cc552", "3c661c"), "carbonara": ("f6e3b4", "fff6dc", "d9bd7e")}[kind]

    def paint(s):
        c = lay(shade(s.fill(base), 0.07 * noise(s.p, 16, 1)), lit, 0.55 * ease(0.1, 0.6, noise(s.p, 20, 3)))
        return lay(c, dark, 0.5 * ease(-0.1, -0.6, noise(s.p, 18, 5)))

    lump = 0.006 if kind != "carbonara" else 0.003

    def drape(a, r, y):
        k = 1 + 0.1 * np.cos(3 * a + 0.5) + 0.07 * np.cos(5 * a + 2) + 0.04 * np.cos(8 * a)
        q = r / 0.105
        return r * k, y - 0.024 * np.clip(q, 0, 1.2) ** 2 + lump * np.sin(r * 160 + 4 * a) * np.cos(3 * a + r * 90) * (q < 0.95)

    m.lathe([(0.1, -0.004), (0.107, 0.002), (0.104, 0.011), (0.088, 0.018), (0.062, 0.02), (0.034, 0.023), (0, 0.024)], 40, paint, shape=drape, crease=80)
    rng = Random(4)
    if kind == "bolognese":
        from cook_meat import mince

        p = m.part()
        p.lathe(np.array([(0, -1), (0.8, -0.6), (1.05, 0.1), (0.7, 0.75), (0, 1)]) * 0.0135, 7, mince("cooked"), crease=88, shape=lambda a, r, y: (r * (1 + 0.2 * np.cos(2 * a)), y))
        for i in range(17):
            a, r = i * 2.39996, 0.088 * ((i + 0.4) / 17) ** 0.5
            m.place(p, (r * sin(a), 0.024 - 1.9 * r * r, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-60, 60)))
    elif kind == "pesto":
        p = m.part()
        p.lathe([(0, 0), (0.0065, 0.003), (0.0055, 0.014), (0, 0.019)], 7, "f3dfa4", crease=80)
        for i in range(8):
            a, r = i * 2.39996 + 0.5, 0.075 * ((i + 0.4) / 8) ** 0.5
            m.place(p, (r * sin(a), 0.026 - 1.9 * r * r, r * cos(a)), spin(rng.uniform(0, 360), 80))
    elif kind == "carbonara":
        p = m.part()
        chunk(p, (0.026, 0.01, 0.018), lambda s: lay(s.fill("a8422e"), "e8b070", ease(0.15, 0.4, np.sin(s.x * 420))), b=0.003)
        for i in range(11):
            a, r = i * 2.39996, 0.082 * ((i + 0.4) / 11) ** 0.5
            m.place(p, (r * sin(a), 0.027 - 1.9 * r * r, r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-20, 20)))
    if kind in ("tomato", "carbonara"):
        for i in range(2):
            leaf(m, 0.062, 0.04, leafy("2f6e22", "4f9a2e", "a4d25e", 0.062, 0.04, 4), curl=0.15, cup=0.3, tip=0.6, rows=5, cols=4, at=(0, 0.027, 0), R=spin(30 + 140 * i, -12))
    m.socket("top", (0, 0.026, 0))
    return m


# Ramen and stir-fry toppings


@entry("cook-pork-slices", "Braised pork", FLAT, "Three rolled slices with a caramel edge, for a noodle bowl.")
def pork_slices():
    m = piece()
    p = m.part()
    R = 0.062

    def face(s):
        q = s.r / R
        spiral = q * 2.6 - s.a / tau
        d = np.abs(spiral - np.round(spiral))
        c = shade(s.fill("d9a27c"), 0.07 * noise(s.p, 24, 1))
        c = lay(c, "f8e4cc", 0.8 * ease(0.2, 0.1, d) * (q > 0.15))
        c = lay(c, "7d3f1e", 0.9 * ease(0.84, 0.96, q))
        return np.where((np.abs(s.m[:, 1]) < 0.5)[:, None], shade(s.fill("6b3418"), 0.1 * noise(s.p, 30, 2)), c)

    disc(p, R, 0.013, face, n=22, shape=lambda a, r, y: (r * (1 + 0.04 * np.cos(2 * a + 0.5)), y))
    for i, (x, z) in enumerate(((-0.05, -0.012), (0.0, 0.004), (0.05, 0.02))):
        m.place(p, (x, 0.004 + 0.008 * i, z), spin(i * 60, 0, 0) if i == 0 else spin(roll=9) @ spin(i * 60))
    m.socket("top", (0, 0.03, 0))
    return m


@entry("cook-fish-cake", "Swirled fish cake", FLAT, "Two scalloped slices with a pink spiral.")
def fish_cake():
    m = piece()
    p = m.part()
    R = 0.05

    def face(s):
        q = s.r / R
        spiral = q * 2.0 - s.a / tau
        d = np.abs(spiral - np.round(spiral))
        c = shade(s.fill("fdf8ee"), 0.02 * noise(s.p, 20, 1))
        return lay(c, "ef7f95", 0.95 * ease(0.17, 0.1, d) * ease(0.8, 0.72, q) * (np.abs(s.m[:, 1]) > 0.5))

    disc(p, R, 0.012, face, n=48, shape=lambda a, r, y: (r * (1 + 0.055 * np.cos(12 * a) * (r > R * 0.8)), y))
    m.place(p, (-0.03, 0.001, -0.004), spin(20))
    m.place(p, (0.034, 0.006, 0.01), spin(70, 5, 8))
    return m


@entry("cook-nori", "Seaweed", FLAT, sheet="A crisp square sheet for rolling sushi.", strips="Three strips to stand in a noodle bowl.", views={"strips": (24, 24)})
def nori(state):
    m = piece()

    def paint(s):
        c = shade(s.fill("23382a"), 0.12 * noise(s.p, 40, 1) + 0.06 * np.sin(s.p[:, 0] * 620))
        return lay(c, "4c6b48", 0.45 * ease(0.2, 0.6, noise(s.p, 26, 4)))

    if state == "sheet":
        u = np.linspace(-0.14, 0.14, 7)
        P = np.array([[(x, 0.004 + 0.003 * sin(x * 22 + z * 16), z) for x in u] for z in u])
        m.sheet_of(P, paint, 0.004)
        m.socket("top", (0, 0.007, 0))
    else:
        for i in range(3):
            x = (i - 1) * 0.03
            P = np.array([[(x + w * 0.032, h * 0.12, -0.012 * i + 0.006 * h + 0.004 * sin(w * 3 + h * 3)) for w in (-1, 0, 1)] for h in np.linspace(0, 1, 5)])
            with m.at((0, 0, 0), spin((i - 1) * -9, 14, (i - 1) * -7)):
                m.sheet_of(P, paint, 0.003)
    return m


@entry("cook-dumpling", "Dumplings", (24, 36), raw="Five pleated dumplings, uncooked.", steamed="Glossy and tender from the steamer.", fried="Browned underneath.", burnt="Stuck to the pan and black.")
def dumpling(state):
    m = piece(mat="gloss" if state == "steamed" else "satin", rough={"gloss": 0.34})
    base, lit, dark = {"raw": ("f1e2bd", "fcf3da", "d5bd8a"), "steamed": ("f4e6c6", "fffaea", "d3b98c"), "fried": ("efd59a", "fdeec6", "a8621f"), "burnt": ("3c2c22", "5f4837", "18110f")}[state]
    p = m.part()
    t = np.linspace(-1, 1, 17)
    rows = []
    for q in t:
        f = max(1 - abs(q) ** 2.2, 0.0) ** 0.6
        x = 0.078 * q
        bow = -0.016 * (1 - q * q)
        pleat = 0.0045 * np.sin(q * 19) * f
        w, h = 0.006 + 0.031 * f, 0.02 + 0.036 * f
        ring = [(-w, 0.004), (-w * 0.6, 0.0), (w * 0.6, 0.0), (w, 0.004), (w * 1.04, h * 0.34), (w * 0.62 + pleat, h * 0.72), (0.004 + pleat, h), (0.0035 + pleat, h + 0.012 * f + 0.004), (-0.0035 + pleat, h + 0.012 * f + 0.004), (-0.004 + pleat * 0.4, h), (-w * 0.62, h * 0.72), (-w * 1.04, h * 0.34)]
        rows.append([(x, y, z + bow) for z, y in ring][::-1])

    def paint(s):
        c = shade(ramp(s.y / 0.07, (0, dark), (0.3, base), (1, lit)), 0.04 * noise(s.p, 26, 1))
        c = shade(c, 0.08 * np.sin(s.x / 0.078 * 19 + 0.7) * ease(0.03, 0.06, s.y))
        if state == "fried":
            c = lay(c, "a8621f", 0.85 * ease(0.017, 0.004, s.y + 0.004 * noise(s.p, 30, 4)))
            c = lay(c, "d9923c", 0.5 * ease(0.03, 0.012, s.y))
        return c

    p.loft(rows, paint, crease=75)
    for i in range(5):
        a = i * tau / 5
        m.place(p, (0.104 * sin(a), 0, 0.104 * cos(a)), spin(np.degrees(a) + 90 + 8))
    return m


# Sushi


def rice_paint(s):
    return lay(shade(s.fill("f6efde"), 0.05 * noise(s.p, 60, 1)), "c9ba9c", 0.65 * ease(0.12, 0.42, noise(s.p, 66, 3, 1)))


@entry("cook-nigiri", "Nigiri", (26, 34), salmon="Two pieces with striped salmon.", tuna="Deep red tuna.", prawn="Butterflied pink prawn.", omelette="Sweet omelette tied with seaweed.")
def nigiri(kind):
    m = piece(mat="satin", rough={"gloss": 0.36})
    for _k, (z, yaw) in enumerate(((-0.058, 6), (0.058, -5))):
        with m.at((0, 0, z), spin(yaw)):
            m.pillow((0, 0, 0), (0.14, 0.052, 0.066), rice_paint, n=18, rows=8, square=0.72, puff=0.7, mat="matt")
            t, u = np.linspace(-1, 1, 11), np.linspace(-1, 1, 7)
            half = {"salmon": 0.04, "tuna": 0.039, "prawn": 0.036, "omelette": 0.036}[kind]
            P = np.array([[(0.088 * a, 0.054 - 0.013 * abs(a) ** 3 - 0.016 * abs(b) ** 2.4, half * b * (1 - 0.22 * max(a, 0) ** 3 * (kind != "omelette"))) for b in u] for a in t])

            def top(s):
                x, v = s.p[:, 0], s.p[:, 2]
                if kind == "salmon":
                    q = (x + 0.55 * np.abs(v)) / 0.021
                    return lay(shade(s.fill("f28a58"), 0.05 * noise(s.p, 18, 1)), "fddcc4", 0.85 * ease(0.15, 0.06, np.abs(q - np.round(q))))
                if kind == "tuna":
                    q = (x * 0.7 + v) / 0.03
                    return lay(shade(s.fill("b92f38"), 0.07 * noise(s.p, 18, 1)), "e0707a", 0.45 * ease(0.14, 0.04, np.abs(q - np.round(q))))
                if kind == "prawn":
                    q = (x) / 0.026
                    c = lay(s.fill("fdeadd"), "ee7a50", 0.85 * ease(0.26, 0.08, np.abs(q - np.round(q))) * ease(0.0, 0.02, np.abs(v)))
                    return lay(c, "f3a27c", 0.7 * ease(0.004, 0.001, np.abs(v)))
                return lay(shade(s.fill("f6cc48"), 0.05 * noise(s.p, 14, 1)), "e09a2c", 0.5 * ease(0.2, 0.6, noise(s.p, (9, 40, 40), 3)))

            m.sheet_of(P, top, 0.016 if kind == "omelette" else 0.011, mat="gloss", crease=70)
            if kind == "prawn":
                for q in (-1, 1):
                    leaf(m, 0.04, 0.02, lambda s: lay(s.fill("e2562f"), "f7a07c", 0.6 * ease(0.02, 0.04, s.z)), curl=0.0, cup=0.2, rows=3, cols=2, at=(0.082, 0.045, 0), R=spin(90 + 24 * q, 0))
            if kind == "omelette":
                a = np.linspace(-0.6, pi + 0.6, 12)
                band = np.array([[(x, 0.03 + 0.036 * sin(q), 0.041 * cos(q)) for q in a] for x in (-0.013, 0.013)])
                m.grid(band, lambda s: shade(s.fill("23382a"), 0.15 * noise(s.p, 40, 1)), mat="leaf", crease=60)
    return m


@entry("cook-sushi-roll", "Sushi rolls", (24, 40), salmon="Six pieces filled with salmon.", cucumber="Six pieces filled with cucumber.", avocado="Rice outside, avocado and salmon inside, rolled in sesame.", whole="A salmon roll before it is cut, lying along X.", titles={"avocado": "Inside out"})
def sushi_roll(kind):
    m = piece()
    R, H = 0.047, 0.055

    def face(s):
        q = s.r / R
        c = rice_paint(s)
        x, z = s.x, s.z
        if kind in ("salmon", "whole"):
            d = np.maximum(np.abs(x), np.abs(z))
            c = lay(c, "f0824e", ease(0.0185, 0.0165, d))
            c = lay(c, "fcd0b2", 0.7 * ease(0.0185, 0.0165, d) * ease(0.3, 0.1, np.abs((x + z) / 0.014 - np.round((x + z) / 0.014))))
        elif kind == "cucumber":
            d = np.maximum(np.abs(x), np.abs(z))
            c = lay(c, "cfe796", ease(0.0185, 0.0165, d))
            c = lay(c, "3f8a34", ease(0.0185, 0.0165, d) * ease(0.009, 0.012, z))
        else:
            c = lay(c, "23382a", ease(0.027, 0.025, s.r))
            c = lay(c, "fbf6ea", ease(0.0232, 0.0215, s.r))
            c = lay(c, "a9cf5a", ease(0.0215, 0.0195, s.r) * (x < 0.001))
            c = lay(c, "f0824e", ease(0.0215, 0.0195, s.r) * (x > 0.002))
        if kind != "avocado":
            c = lay(c, "23382a", ease(0.9, 0.95, q))
        return c

    def wrap(s):
        if kind == "avocado":
            c = rice_paint(s)
            n = noise(s.p, 110, 9, 1)
            return lay(lay(c, "3a2a20", 0.9 * ease(0.62, 0.72, n)), "f0c878", 0.9 * ease(-0.6, -0.7, n))
        return lay(shade(s.fill("23382a"), 0.12 * noise(s.p, 40, 1)), "4c6b48", 0.4 * ease(0.2, 0.6, noise(s.p, 26, 4)))

    if kind == "whole":
        with m.at((0, R, 0), spin(roll=-90)):
            m.lathe([(R - 0.003, -0.17), (R, -0.166), (R, 0.166), (R - 0.003, 0.17)], 20, wrap)
            m.lathe([(0, -0.17), (R - 0.003, -0.17)], 20, face)
            m.lathe([(R - 0.003, 0.17), (0, 0.17)], 20, face)
        return m
    p = m.part()
    p.lathe([(0, 0), (R - 0.004, 0), (R, 0.004), (R, H - 0.004), (R - 0.004, H)], 20, wrap)
    p.lathe([(R - 0.004, H), (0, H + 0.001)], 20, face)
    for i in range(6):
        x, z = (i % 3 - 1) * 0.106, (i // 3 - 0.5) * 0.108
        m.place(p, (x, 0, z), spin(i * 67))
    return m


@entry("cook-wasabi-ginger", "Wasabi and ginger", (24, 40), "A pinch of wasabi and a fold of pink ginger to finish a sushi board.")
def wasabi():
    m = piece()
    m.lathe(curve([(0.034, 0), (0.036, 0.01), (0.026, 0.028), (0.01, 0.038), (0, 0.039)], 2), 16, lambda s: lay(shade(s.fill("9cc552"), 0.07 * noise(s.p, 26, 1)), "cfe796", 0.5 * ease(0.2, 0.9, s.n[:, 1])), at=(-0.05, 0, 0.01), shape=lambda a, r, y: (r * (1 + 0.06 * np.cos(3 * a)), y))
    # Thin slices of ginger, gathered like a rose.
    petal = lambda s: lay(shade(s.fill("f4a898"), 0.06 * noise(s.p, 24, 1)), "fde3da", 0.7 * ease(0.022, 0.042, s.r))  # noqa: E731
    for i, (k, tilt) in enumerate(((1.0, 6), (0.86, 24), (0.74, 40), (0.6, 58), (0.46, 74))):
        with m.at((0.05, 0.006 + 0.0065 * i, 0), spin(i * 137) @ spin(pitch=tilt * 0.55), k):
            ruffle(m, 0.047, petal, depth=0.014, waves=5, n=30, rows=(0, 0.4, 0.75, 1), y=0, seed=i)
    return m


# Ice cream and sauces


ICES = {"vanilla": ("f8e8c0", "fffaea", "dcc48c"), "chocolate": ("6b4029", "95603f", "40251a"), "strawberry": ("f2a0ac", "fccdd2", "d2707f"), "mint": ("a6dcc0", "d8f4e4", "6fb392")}


@entry("cook-ice-cream", "Ice cream scoop", (24, 24), vanilla="One scoop with a ruffled skirt. Set it on a cone, a glass or another scoop.", chocolate="Dark chocolate.", strawberry="Pink with berry pieces.", mint="Pale green with chocolate chips.")
def ice_cream(kind):
    m = piece(mat="satin")
    base, lit, dark = ICES[kind]

    def paint(s):
        n = noise(s.p, (24, 60, 24), 1)
        c = lay(shade(s.fill(base), 0.04 * noise(s.p, 14, 2)), lit, 0.55 * ease(0.1, 0.6, n))
        c = lay(c, dark, 0.45 * ease(-0.15, -0.6, n))
        if kind == "mint":
            c = lay(c, "3f261a", ease(0.52, 0.6, noise(s.p, 52, 4, 1)))
        if kind == "strawberry":
            c = lay(c, "c43a50", 0.85 * ease(0.5, 0.62, noise(s.p, 44, 4, 1)))
        return c

    skirt = lambda a, r, y: (r * (1 + (0.05 * np.sin(9 * a) + 0.035 * np.sin(5 * a + 1)) * ease(0.026, 0.01, y) + 0.012 * np.sin(4 * a + y * 60)), y - 0.004 * np.sin(7 * a) * (y < 0.012))  # noqa: E731
    m.lathe(curve([(0, 0.001), (0.05, -0.002), (0.082, 0.004), (0.088, 0.014), (0.078, 0.022), (0.0785, 0.045), (0.066, 0.079), (0.038, 0.101), (0, 0.108)], 2), 34, paint, shape=skirt, crease=80)
    m.socket("top", (0, 0.1, 0))
    return m


@entry("cook-sauce", "Sauce squiggle", (24, 46), ketchup="A zigzag of ketchup for a burger or hot dog.", mustard="A zigzag of mustard.", mayonnaise="A zigzag of mayonnaise.", chocolate="Chocolate drizzle for desserts.", dollop="A round dollop of ketchup for the side of a plate.")
def sauce(kind):
    m = piece(mat="gloss", rough={"gloss": 0.2})
    base, lit = {"ketchup": ("c22a1e", "ee6a4c"), "mustard": ("e8ab1c", "fbdb66"), "mayonnaise": ("f8efd4", "fffdf4"), "chocolate": ("4e2a1a", "8a5638"), "dollop": ("c22a1e", "ee6a4c")}[kind]

    def paint(s):
        return lay(shade(s.fill(base), 0.05 * noise(s.p, 16, 1)), lit, 0.5 * ease(0.55, 1, s.n[:, 1]) * ease(-0.3, 0.5, noise(s.p, 20, 3)))

    if kind == "dollop":
        m.lathe(curve([(0.05, 0), (0.054, 0.008), (0.042, 0.02), (0.02, 0.027), (0.007, 0.036), (0, 0.04)], 2), 22, paint, shape=lambda a, r, y: (r * (1 + 0.05 * np.cos(3 * a)), y))
        return m
    # Hold back between the turns, so each one is a round loop instead of a kink.
    t = np.linspace(-1, 1, 82)
    wide, turn = 0.085 * (1 - 0.5 * t**2), t * 4.5 * pi
    pts = np.column_stack((0.116 * t - 0.0105 * np.sin(2 * turn), np.full(82, 0.0078), wide * np.sin(turn)))
    m.tube(pts, 0.0084 + 0.0014 * np.abs(np.sin(turn)), paint, 7, steps=1, crease=80)
    m.socket("top", (0, 0.012, 0))
    return m


@entry("cook-gravy", "Gravy", FLAT, gravy="A brown pool for a roast dinner.", curry="Golden curry sauce with herbs.", custard="Yellow custard for a slice of pie.")
def gravy(kind):
    m = piece(mat="gloss", rough={"gloss": 0.2})
    base, lit, dark = {"gravy": ("6b3a1c", "a4683a", "43220f"), "curry": ("d28a22", "f3bb52", "9c5e12"), "custard": ("f6d35c", "fdeca0", "d9a92e")}[kind]

    def paint(s):
        c = lay(shade(s.fill(base), 0.05 * noise(s.p, 10, 1)), lit, 0.5 * ease(0.1, 0.8, noise(s.p, 9, 3)))
        return lay(c, dark, 0.45 * ease(0.13, 0.155, s.r))

    m.lathe([(0.15, 0), (0.156, 0.003), (0.148, 0.0075), (0.1, 0.009), (0, 0.009)], 44, paint, shape=lambda a, r, y: (r * (1 + 0.07 * np.cos(3 * a + 1) + 0.05 * np.cos(5 * a)), y))
    if kind == "curry":
        rng = Random(2)
        for i in range(14):
            a, r = i * 2.39996, 0.12 * ((i + 0.4) / 14) ** 0.5
            leaf(m, 0.018, 0.013, "4f9a2e", curl=0.1, rows=2, cols=2, at=(r * sin(a), 0.011, r * cos(a)), R=spin(rng.uniform(0, 360), -6), density=0.6)
    m.socket("top", (0, 0.009, 0))
    return m


__all__ = ["FILL", "X", "Y", "heap", "rgb", "rot", "tone", "unit"]

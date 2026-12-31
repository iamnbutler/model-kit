"""Small appliances for a 0.9 m worktop. Each stands on Y = 0 with its controls towards +Z.

Moving parts are named joints. Lids and doors keep an `Open` clip in their closed state.
"""

from cook import entry
from cook_effects import puff_ball, puffs
from cook_paint import CHERRY, CREAM, INK, OAK, TEAL, brass, enamel, steel, timber, tint
from cook_shapes import Random, disc
from handpaint import (
    Art,
    Piece,
    V,
    cos,
    curve,
    ease,
    lay,
    noise,
    np,
    pi,
    ramp,
    rounded,
    shade,
    sin,
    spin,
    tau,
)
from scipy.spatial.transform import Rotation

MINT, CHROME = "86bfa8", "cfd8da"
ON_SIDE = spin(roll=-90)  # turns +Y to +X
FORWARD = spin(pitch=90)  # turns +Y to +Z, and local -Z to up


# Shared fittings


def coat(tone, seed=0, worn=0.4, **kw):
    """Stove enamel: smooth, with pale edges and hardly any chips."""
    return enamel(tone, worn=worn, chips=0.12, seed=seed, **kw)


def chrome(along="x", tone=CHROME):
    return steel(tone, along)


def ink(tone=INK):
    return enamel(tone, lit="6a6878", worn=0.5, chips=0)


def panel(m, at, size, paint, *, r=0.02, b=0.004, R=None, art=None, seg=3, soft=1, **kw):
    """A plate w by h by t standing off a face that looks towards +Z. art is laid over the paint."""
    w, h, t = size
    if art:
        under = paint

        def paint(s):
            c = under(s) if callable(under) else s.fill(under)
            front = s.m[:, 1] > 0.6
            return np.where(front[:, None], art.over(c, s.x, -s.z), c)

    with m.at(at, FORWARD if R is None else R @ FORWARD):
        m.slab((0, 0, 0), (w, t, h), paint, r=r, b=b, seg=seg, soft=soft, bottom=False, **kw)


def puck(m, at, r, t, paint, *, n=16, b=None, R=None, face=None, **kw):
    """A round button on a face that looks towards +Z. face paints its front."""
    base = paint
    if face:

        def paint(s):
            c = base(s) if callable(base) else s.fill(base)
            front = s.m[:, 1] > 0.6
            return np.where(front[:, None], face.over(c, s.x, -s.z) if isinstance(face, Art) else face(s), c)

    b = min(t * 0.45, r * 0.3) if b is None else b
    m.lathe([(r, 0), (r, t - b), (r - b * 0.35, t - b * 0.3), (r - b, t), (0, t)], n, paint, at=at, R=FORWARD if R is None else R @ FORWARD, **kw)


def knob(m, at, r=0.028, tone=CHERRY, *, R=None, n=14, turn=0.0):
    """A chunky control knob with a pale pointer."""
    mark = Art(2.2 * r, 2.2 * r).line([(0, r * 0.25), (0, r * 0.72)], "fff6e0", r * 0.2)
    R = np.eye(3) if R is None else R
    puck(m, at, r * 1.22, 0.006, chrome(), n=n, R=R, mat="steel")
    puck(m, V(*at) + R @ V(0, 0, 0.005), r, r * 0.85, coat(tone), n=n, R=R @ spin(roll=turn), face=mark, mat="gloss", b=r * 0.26, density=1.3)


def lamp(m, at, r=0.009, tone="7fe08a", on=True, R=None):
    """A pilot light."""
    puck(m, at, r * 1.4, 0.004, chrome(), n=9, R=R, mat="steel")
    puck(m, V(*at) + (np.eye(3) if R is None else R) @ V(0, 0, 0.003), r, 0.007, tone if on else tint(tone, -0.5), n=9, R=R, mat="glow" if on else "gloss", b=0.004)


def dial_art(r, marks=9, face="fbf4e2", ink_="3a3038", hot=None, sweep=(-130, 130)):
    a = Art(2.1 * r, 2.1 * r).oval(0, 0, r, r, face)
    for i in range(marks):
        t = np.radians(np.interp(i, [0, marks - 1], sweep))
        c = hot if hot and i >= marks - 3 else ink_
        a.line([(0.72 * r * sin(t), 0.72 * r * cos(t)), (0.86 * r * sin(t), 0.86 * r * cos(t))], c, r * 0.055)
    return a


def gauge(m, at, r, angle=-40, *, R=None, needle=True, **kw):
    """A round dial in a brass bezel."""
    R = np.eye(3) if R is None else R
    a = dial_art(r * 0.84, hot="c22f2f", **kw)
    if needle:
        t = np.radians(angle)
        a.line([(-0.12 * r * sin(t), -0.12 * r * cos(t)), (0.56 * r * sin(t), 0.56 * r * cos(t))], "b7323a", r * 0.07).oval(0, 0, r * 0.09, r * 0.09, "3a3038")
    m.lathe([(r, 0), (r, 0.012), (r * 0.93, 0.017), (r * 0.85, 0.012)], 18, brass(), at=at, R=R @ FORWARD, mat="brass")
    m.lathe([(r * 0.86, 0.0125), (0, 0.0125)], 18, lambda s: a.over(s.fill("fbf4e2"), s.x, -s.z), at=at, R=R @ FORWARD, mat="gloss", density=1.4)


def taper(m, w, d, r, rows, paint, *, seg=4, **kw):
    """A block that narrows by each row's inset, keeping its corners round."""
    outline = [(rounded(w - 2 * i, d - 2 * i, max(r - 0.4 * i, 0.012), seg), y) for i, y in rows]
    m.prism(outline[0][0], outline, paint, **kw)


def feet(m, w, d, r=0.02, h=0.018, n=9):
    p = m.part()
    p.lathe([(r * 0.8, 0), (r, h)], n, "2b2a30")
    for x in (-1, 1):
        for z in (-1, 1):
            m.place(p, (x * w / 2, 0, z * d / 2))


def grille(tone=CHROME, pitch=0.022, dark="2c2f36"):
    """A drip tray with dark slots running front to back."""
    base = steel(tone)

    def paint(s):
        d = np.abs(s.x / pitch - np.round(s.x / pitch)) * pitch
        top = np.abs(s.m[:, 1]) > 0.7
        return lay(base(s), dark, 0.92 * top * ease(0.0052, 0.0036, d) * ease(0.012, 0.018, s.edge))

    return paint


def tiny_cup(m, at, R=None, tone="fbf4e6", scale=1.0):
    p = m.part()
    p.lathe([(0, 0), (0.02, 0), (0.03, 0.02), (0.035, 0.05), (0.031, 0.05), (0.026, 0.02), (0, 0.012)], 12, lambda s: lay(s.fill(tone), "8a5a3a", 0.5 * ease(0.022, 0.012, s.y) * (s.r < 0.027) * (s.m[:, 1] > 0)))
    m.place(p, at, R, scale)


def bread_outline(w=0.15, h=0.15):
    """A slice from a tin loaf with its two soft shoulders. The crown points to -Z."""
    half = [(0.40, 0.5), (0.43, 0.42), (0.42, 0.0), (0.44, -0.14), (0.5, -0.24), (0.49, -0.36), (0.4, -0.46), (0.2, -0.5)]
    return np.array([(x * w, z * h) for x, z in half] + [(-x * w, z * h) for x, z in half[::-1]])


def toast(m, w=0.15, h=0.15, t=0.024, crust="8a4f22", crumb="e0a558", hot="c67f36"):
    from shapely import LinearRing, distance, points

    o = bread_outline(w, h)
    ring = LinearRing(o)
    d = lambda p: distance(points(p[:, 0], p[:, 2]), ring)  # noqa: E731

    def paint(s):
        c = lay(shade(s.fill(crumb), 0.09 * noise(s.p, 70, 1, 3)), hot, 0.75 * ease(-0.3, 0.6, noise(s.p, 11, 2)))
        side = np.abs(s.m[:, 1]) < 0.6
        c = lay(c, crust, np.maximum(ease(0.009, 0.004, s.edge), side))
        return shade(c, 0.05 * noise(s.p, 40, 4))

    m.prism(o, [(0.003, 0), (0, 0.004), (0, t - 0.004), (0.003, t)], paint, edge=d, mat="matt")


# Mixers


@entry("cook-stand-mixer", "Stand mixer", (20, 22), idle="A cherry red stand mixer with a steel bowl and a balloon whisk. The bowl socket is the inside of the bowl.", mixing="The whisk circles through pale batter in a two second loop.")
def stand_mixer(state):
    on = state == "mixing"
    m = Piece(512, ao=0.07, mat="gloss")
    red, cx = coat(CHERRY, 1), 0.13

    def head(s):
        c = red(s)
        # A cream flash along both cheeks.
        line = ease(0.013, 0.009, np.abs(s.x + 0.004)) * ease(0.19, 0.17, np.abs(s.y + 0.02)) * (np.abs(s.z) > 0.04)
        return lay(c, "f7e8c6", line)

    m.slab((0, 0, 0), (0.62, 0.05, 0.35), red, r=0.15, b=0.018, soft=2, seg=6)
    m.lathe([(0.112, 0.044), (0.09, 0.075), (0.075, 0.15), (0.077, 0.25), (0.088, 0.33), (0.07, 0.4)], 16, red, at=(-0.165, 0, 0), shape=lambda a, r, y: (r * 1.06 * np.sin(a), y, r * np.cos(a)))
    with m.at((0, 0.425, 0), ON_SIDE):
        m.lathe([(0, -0.3), (0.034, -0.296), (0.066, -0.277), (0.092, -0.236), (0.107, -0.17), (0.114, -0.08), (0.112, 0.02), (0.103, 0.11), (0.086, 0.2), (0.066, 0.258), (0.05, 0.272)], 22, head)
        m.lathe([(0.1035, 0.118), (0.1065, 0.122), (0.1025, 0.142), (0.099, 0.146)], 20, chrome(), mat="steel")
        m.lathe([(0.054, 0.262), (0.056, 0.276), (0.05, 0.29), (0.026, 0.294), (0.022, 0.302), (0, 0.304)], 16, chrome(), mat="steel")
    knob(m, (-0.165, 0.2, 0.074), 0.026, "f0dcae", turn=-35)
    disc(m, 0.092, 0.01, chrome(), n=18, at=(cx, 0.049, 0), mat="steel")
    with m.at((cx, 0.056, 0)):
        m.lathe([(0, 0.0), (0.064, 0), (0.068, 0.01), (0.064, 0.02), (0.108, 0.058), (0.138, 0.118), (0.148, 0.186), (0.155, 0.192), (0.151, 0.199), (0.143, 0.192), (0.131, 0.12), (0.098, 0.064), (0.05, 0.034), (0, 0.03)], 22, chrome(), mat="steel")
        m.tube([(0.142, 0.176, 0), (0.198, 0.176, 0), (0.206, 0.118, 0), (0.13, 0.092, 0)], [0.0105, 0.0095, 0.0095, 0.0105], chrome(), 6, mat="steel", ends=(False, False), steps=2)
    if on:

        def batter(s):
            c = ramp(np.sin(2 * s.a + s.r * 62) * 0.5 + 0.5, (0, "e3bd6d"), (0.5, "f4d998"), (1, "fdeebf"))
            return shade(c, 0.03 * noise(s.p, 20, 2))

        with m.joint("Batter", (cx, 0.2, 0)):
            m.lathe([(0.136, 0.0), (0.105, -0.002), (0.07, -0.006), (0.036, -0.012), (0, -0.014)], 22, batter, at=(cx, 0.202, 0), shape=lambda a, r, y: (r, y + 0.007 * np.sin(2 * a + r * 62) * ease(0, 0.03, r)))
    with m.joint("Orbit", (cx, 0.33, 0)):
        m.lathe([(0.036, 0.3), (0.036, 0.33)], 14, chrome(), at=(cx, 0, 0), mat="steel")
        with m.joint("Whisk", (cx + 0.026, 0.31, 0)):
            with m.at((cx + 0.026, 0, 0)):
                m.lathe([(0, 0.262), (0.012, 0.264), (0.015, 0.29), (0.013, 0.314)], 9, chrome(), mat="steel")
                # Four wires make two loops, a quarter turn apart.
                w = curve([(0.006, 0.272), (0.036, 0.224), (0.058, 0.166), (0.05, 0.116), (0.02, 0.094), (0, 0.091)], 2)
                loop = np.vstack((w, w[-2::-1] * (-1, 1)))
                for k in range(3):
                    a = k * pi / 3
                    m.tube([(r * sin(a), y, r * cos(a)) for r, y in loop], 0.0036, chrome(tone="e4eaea"), 4, smooth=False, ends=(False, False), mat="steel", density=0.7)
    m.socket("bowl", (cx, 0.088, 0))
    if on:
        q = 2.0
        m.clip("Mix", {"Orbit": {"rotation": [(q * i / 8, 45 * i, 0, 0) for i in range(9)]}, "Whisk": {"rotation": [(q * i / 24, -60 * i, 0, 0) for i in range(25)]}, "Batter": {"rotation": [(q * i / 8, 22.5 * i, 0, 0) for i in range(9)]}})
    return m


@entry("cook-blender", "Blender", (24, 18), idle="A teal blender with an empty glass jug. The jug socket is just above the blades.", blending="A berry smoothie whirls in the jug in a one second loop.")
def blender(state):
    on = state == "blending"
    m = Piece(512, ao=0.05, mat="gloss")
    teal = coat("2f8a80", 2)
    m.prism(rounded(0.27, 0.27, 0.08, 4), [(0.012, 0.0), (0.0, 0.012), (0.0, 0.05), (0.022, 0.125), (0.034, 0.142), (0.052, 0.15)], teal, cap=chrome())
    m.prism(rounded(0.276, 0.276, 0.083, 4), [(0.003, 0.018), (0.0, 0.02), (0.0, 0.032), (0.003, 0.034)], chrome(), top=False, bottom=False, mat="steel")
    tip = spin(pitch=-16)
    knob(m, (0, 0.084, 0.122), 0.034, CHERRY, R=tip, turn=40 if on else -40)
    lamp(m, (-0.066, 0.084, 0.123), 0.008, "ffb340", on, R=tip)
    lamp(m, (0.066, 0.084, 0.123), 0.008, "7fe08a", not on, R=tip)
    m.lathe([(0.088, 0.148), (0.092, 0.156), (0.09, 0.178), (0.084, 0.184)], 20, chrome(), mat="steel")
    side = np.array([(0.08, 0.182), (0.086, 0.21), (0.099, 0.3), (0.109, 0.4), (0.112, 0.446)])
    # Blades sit in the well.
    for k in range(4):
        m.box((0, 0.196, 0), (0.05, 0.004, 0.014), chrome(), 0.001, R=spin(k * 90 + 20, 0, 16) @ np.eye(3), mat="steel")
    m.lathe([(0.078, 0.186), (0, 0.187)], 14, chrome(), mat="steel")
    if on:
        with m.joint("Smoothie", (0, 0.2, 0)):

            def berry(s):
                k = 0.5 + 0.5 * np.sin(3 * s.a - s.y * 46 + 0.5 * noise(s.p, 14, 1))
                c = ramp(k, (0, "b83a63"), (0.5, "dd6a8c"), (1, "f6a9b8"))
                spot = noise(s.p, 40, 5, 1)
                return lay(lay(c, "6b1f42", 0.8 * ease(0.62, 0.8, spot)), "fff0ee", 0.8 * ease(-0.6, -0.8, spot))

            def swirl(s):
                k = 0.5 + 0.5 * np.sin(3 * s.a - s.r * 95)
                return ramp(k, (0, "c44a70"), (1, "fbc3cc"))

            fill = [(r - 0.005, y) for r, y in side[:4]]
            m.lathe(fill, 24, berry, density=1.2)
            m.lathe([(0.104, 0.4), (0.09, 0.394), (0.06, 0.372), (0.03, 0.334), (0, 0.312)], 24, swirl)
        m.clip("Blend", {"Smoothie": {"rotation": [(i / 8, -45 * i, 0, 0) for i in range(9)]}, "Lid": {"translation": [(i / 8, 0.0014 * (-1) ** i, 0, 0.001 * (-1) ** (i // 2)) for i in range(9)]}})

    def glass(s):
        c = s.fill("dff1ee")
        flash = ease(0.12, 0.05, np.abs(np.remainder(s.a + 0.7, tau) - pi)) + 0.7 * ease(0.07, 0.03, np.abs(np.remainder(s.a + 0.35, tau) - pi))
        mark = ease(0.003, 0.0015, np.abs((s.y - 0.22) / 0.04 - np.round((s.y - 0.22) / 0.04)) * 0.04) * (np.abs(s.a - 0.5) < 0.16) * (s.y < 0.41)
        return lay(lay(c, "ffffff", np.clip(flash, 0, 1)), "3a6f6a", mark)

    m.lathe(side, 24, glass, mat="glass")
    m.lathe([(0.1125, 0.44), (0.1165, 0.443), (0.1165, 0.456), (0.1125, 0.459)], 24, chrome(), mat="steel")
    m.tube([(0.104, 0.418, 0), (0.158, 0.41, 0), (0.17, 0.34, 0), (0.148, 0.262, 0), (0.093, 0.25, 0)], [0.013, 0.014, 0.0145, 0.014, 0.013], teal, 8, ends=(False, False))
    with m.joint("Lid", (0, 0.456, 0)):
        m.lathe([(0.112, 0.456), (0.112, 0.468), (0.104, 0.478), (0.05, 0.482)], 20, ink())
        m.lathe([(0.05, 0.478), (0.05, 0.505), (0.042, 0.514), (0, 0.515)], 14, coat(CHERRY, 3))
    m.socket("jug", (0, 0.205, 0))
    return m


@entry("cook-shake-mixer", "Milkshake mixer", (26, 16), idle="A mint green spindle mixer. The cup socket sits below the spindle.", mixing="A steel cup of strawberry shake turns to froth in a one second loop.")
def shake_mixer(state):
    on = state == "mixing"
    m = Piece(512, ao=0.06, mat="gloss")
    mint, z = coat(MINT, 4), 0.055
    m.lathe([(0, 0), (0.128, 0), (0.138, 0.012), (0.132, 0.03), (0.1, 0.042), (0, 0.046)], 24, mint, at=(0, 0, 0.01), shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * 1.18))
    m.lathe([(0.139, 0.012), (0.142, 0.016), (0.139, 0.022)], 24, chrome(), at=(0, 0, 0.01), mat="steel", shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * 1.18))
    m.lathe([(0.07, 0.036), (0.054, 0.07), (0.046, 0.2), (0.05, 0.33), (0.066, 0.42)], 18, mint, at=(0, 0, -0.088), shape=lambda a, r, y: (r * np.sin(a), y, r * np.cos(a) * 0.72))

    # Motor housing with chrome speed lines.
    def housing(s):
        c = mint(s)
        g = np.abs(s.w[:, 1] - 0.475)
        for h in (0.0, 0.016):
            c = lay(c, "eef3f0", 0.95 * ease(0.0042, 0.0026, np.abs(g - h)) * (np.abs(s.w[:, 0]) > 0.04) * (s.w[:, 2] > -0.09))
        return c

    m.pillow((0, 0.395, -0.015), (0.185, 0.17, 0.3), housing, n=24, rows=10, square=0.72, puff=0.6)
    puck(m, (0, 0.478, 0.128), 0.034, 0.016, chrome(), n=16, mat="steel", face=Art(0.07, 0.07).oval(0, 0, 0.026, 0.026, "b7323a").poly([(0.017 * sin(a) * (1 if i % 2 == 0 else 0.42), 0.017 * cos(a) * (1 if i % 2 == 0 else 0.42)) for i, a in enumerate(np.arange(10) * pi / 5)], "fbe9b8"))
    knob(m, (0.088, 0.48, -0.02), 0.02, CHERRY, R=spin(90), n=12)
    m.lathe([(0.03, 0.368), (0.036, 0.4)], 14, chrome(), at=(0, 0, z), mat="steel")
    with m.joint("Spindle", (0, 0.37, z)):
        with m.at((0, 0, z)):
            m.tube([(0, 0.38, 0), (0, 0.13, 0)], 0.0052, chrome(tone="e4eaea"), 6, mat="steel", smooth=False)
            m.lathe([(0, 0.122), (0.024, 0.125), (0.028, 0.131), (0.024, 0.136), (0, 0.139)], 12, chrome(), mat="steel", shape=lambda a, r, y: (r, y + 0.006 * np.sin(2 * a) * (r > 0.01)))
    if on:
        cup = lambda s: shade(chrome()(s), 0.05 * np.sin(s.y * 190) * (s.r > 0.05))  # noqa: E731
        with m.at((0, 0.047, z)):
            m.lathe([(0, 0), (0.05, 0), (0.054, 0.006), (0.066, 0.17), (0.072, 0.176), (0.07, 0.182), (0.062, 0.176), (0.056, 0.1)], 22, cup, mat="steel")
        with m.joint("Shake", (0, 0.2, z)):
            froth = lambda s: ramp(0.5 + 0.5 * np.sin(3 * s.a - s.r * 130), (0, "ee8fa6"), (0.6, "f9bfca"), (1, "fff0f0"))  # noqa: E731
            m.lathe([(0.062, 0.0), (0.05, 0.006), (0.03, 0.002), (0.012, -0.008), (0, -0.01)], 20, froth, at=(0, 0.205, z), shape=lambda a, r, y: (r, y + 0.004 * np.sin(3 * a - r * 130) * ease(0, 0.02, r)))
        m.clip("Mix", {"Spindle": {"rotation": [(i / 12, 90 * i, 0, 0) for i in range(13)]}, "Shake": {"rotation": [(i / 6, 60 * i, 0, 0) for i in range(7)]}})
    m.socket("cup", (0, 0.047, z))
    return m


# Bread and breakfast


@entry("cook-toaster", "Toaster", (26, 28), idle="A round-shouldered cream toaster with two slots.", toasting="The lever is down and both slots glow.", popped="Two slices of toast have just popped up. The Pop clip lifts them.")
def toaster(state):
    m = Piece(512, ao=0.06, mat="gloss")
    cream = coat(CREAM, 5, lit="fffaf0")
    # A little sunrise for the badge.
    sun = Art(0.2, 0.13)
    for a in np.linspace(-1.25, 1.25, 7):
        sun.line([(0.044 * sin(a), 0.044 * cos(a) - 0.03), (0.064 * sin(a), 0.064 * cos(a) - 0.03)], "d9902e", 0.0075)
    sun.poly([(0.033 * sin(a), 0.033 * cos(a) - 0.03) for a in np.linspace(-pi / 2, pi / 2, 24)], "b7323a").line([(-0.07, -0.035), (0.07, -0.035)], "2f8a80", 0.008)

    def body(s):
        front = s.n[:, 2] > 0.6
        return np.where(front[:, None], sun.over(cream(s), s.w[:, 0] + 0.045, s.w[:, 1] - 0.135), cream(s))

    m.slab((0, 0.018, 0), (0.47, 0.246, 0.28), body, r=0.1, b=0.07, soft=4, seg=7, bottom=False, density=1.5)
    m.slab((0, 0.012, 0), (0.482, 0.04, 0.292), chrome(), r=0.105, b=0.008, seg=7, bottom=False, mat="steel")
    feet(m, 0.34, 0.18, 0.024, 0.014)
    slot = lambda s: lay(s.fill("241d22"), "5a3a30", 0.6 * ease(0.006, 0.0, s.edge))  # noqa: E731
    for k in (-1, 1):
        z = k * 0.052
        m.slab((0, 0.262, z), (0.35, 0.006, 0.062), chrome(), r=0.014, b=0.003, seg=2, bottom=False, mat="steel")
        m.slab((0, 0.2655, z), (0.324, 0.0035, 0.038), slot, r=0.008, b=0.001, seg=2, bottom=False, mat="matt")
        if state == "toasting":
            hot = lambda s: ramp(0.5 + 0.5 * np.sin(s.x * 210), (0, "ff6a1c"), (1, "ffd36a"))  # noqa: E731
            m.slab((0, 0.267, z), (0.306, 0.003, 0.022), hot, r=0.006, b=0.001, seg=1, bottom=False, mat="glow")
    if state == "popped":
        with m.joint("Toast", (0, 0.27, 0)):
            p = m.part()
            toast(p, 0.2, 0.2, 0.026)
            for k in (-1, 1):
                m.place(p, (0.006 * k, 0.262, k * 0.052 - 0.013), FORWARD @ spin(yaw=2.5 * k))
        m.clip("Pop", {"Toast": {"translation": [(0, 0, -0.12, 0), (0.12, 0, 0.03, 0), (0.24, 0, -0.008, 0), (0.34, 0, 0.004, 0), (0.45, 0, 0, 0)]}})
    down = state == "toasting"
    panel(m, (0.2335, 0.142, 0), (0.026, 0.13, 0.004), "2a2830", r=0.012, R=spin(90), b=0.001)
    m.slab((0.262, 0.078 if down else 0.176, 0), (0.05, 0.024, 0.07), ink(), r=0.011, b=0.007, soft=2)
    knob(m, (0.135, 0.128, 0.139), 0.029, "2f8a80", turn=30)
    for i, k in enumerate((1, -1)):
        m.socket(f"slot-{i + 1}", (0, 0.27, k * 0.052))
    return m


@entry("cook-waffle-iron", "Waffle iron", (24, 26), closed="A round waffle iron with a cherry handle. The Open clip lifts the lid.", open="The lid is up over a golden waffle. The top socket is the waffle plate.")
def waffle_iron(state):
    m = Piece(512, ao=0.06, mat="gloss")
    m.lathe([(0, 0.012), (0.15, 0.012), (0.17, 0.02), (0.185, 0.05), (0.185, 0.066), (0.178, 0.072)], 28, coat(TEAL, 6))
    m.lathe([(0.178, 0.071), (0.182, 0.078), (0.176, 0.084), (0.168, 0.084)], 28, chrome(), mat="steel")
    feet(m, 0.2, 0.2, 0.024, 0.02)

    def lattice(s, hi, lo, k=0.036):
        a, b = (np.abs(q / k - np.round(q / k)) for q in (s.x, s.z))
        well = ease(0.36, 0.28, np.maximum(a, b)) if hi != lo else 0
        return lay(s.fill(hi), lo, well)

    iron_ = lambda s: shade(lattice(s, "23222a", "55535f"), 0.06 * noise(s.p, 30, 1))  # noqa: E731
    m.lathe([(0.17, 0.082), (0.16, 0.08), (0, 0.08)], 28, iron_, density=1.2)
    knob(m, (0, 0.044, 0.182), 0.022, "f0dcae", n=12, turn=30)
    lamp(m, (0.055, 0.045, 0.175), 0.008, "ff7a4a", True, R=spin(17))

    def lid():
        """Drawn about the hinge."""

        def top(s):
            c = chrome()(s)
            r = s.r
            c = lay(c, "f6faf8", 0.5 * ease(0.004, 0.0015, np.abs(r - 0.112)))
            petal = np.abs(np.sin(4 * s.a)) * 0.07
            return lay(c, "8f9ca3", 0.55 * ease(0.004, 0.0018, np.abs(r - 0.02 - petal)) * (r < 0.1))

        with m.at((0, -0.086, 0.176)):
            m.lathe([(0.176, 0.086), (0.186, 0.09), (0.186, 0.104), (0.17, 0.128), (0.1, 0.142), (0, 0.145)], 28, top, mat="steel")
            m.lathe([(0, 0.0875), (0.16, 0.0875), (0.176, 0.086)], 28, iron_)
            m.box((0, 0.094, 0.196), (0.05, 0.022, 0.06), chrome(), 0.006, mat="steel")
            m.tube([(-0.066, 0.105, 0.232), (0.066, 0.105, 0.232)], 0.0165, coat(CHERRY, 7), 10, smooth=False)

    hinge = (0, 0.086, -0.176)
    m.box((0, 0.05, -0.196), (0.12, 0.05, 0.034), chrome(), 0.008, mat="steel")
    if state == "open":

        def crisp(s):
            c = lattice(s, "eab054", "b8702a")
            c = lay(c, "f8d78a", 0.55 * ease(0.40, 0.47, np.maximum(np.abs(s.x / 0.036 - np.round(s.x / 0.036)), np.abs(s.z / 0.036 - np.round(s.z / 0.036)))))
            return shade(lay(c, "9a561d", 0.5 * ease(0.135, 0.158, s.r)), 0.05 * noise(s.p, 22, 3))

        m.lathe([(0.15, 0.08), (0.157, 0.088), (0.153, 0.101), (0.142, 0.106), (0, 0.106)], 28, crisp, density=1.3, mat="satin")
        with m.joint("Lid", hinge):
            with m.at(hinge, spin(pitch=-104)):
                lid()
    else:
        with m.joint("Lid", hinge):
            with m.at(hinge):
                lid()
        m.clip("Open", {"Lid": {"rotation": [(0, 0, 0, 0), (0.18, 0, -30, 0), (0.42, 0, -96, 0), (0.55, 0, -107, 0), (0.7, 0, -104, 0)]}})
    m.socket("top", (0, 0.082, 0))
    return m


@entry("cook-bread-bin", "Bread bin", (24, 24), closed="A cream enamel roll-top with a brass knob. The Open clip rolls the front back.", open="The front has rolled back over a crusty loaf.")
def bread_bin(state):
    m = Piece(512, ao=0.09, mat="gloss")
    cream, w, R, y0 = coat(CREAM, 8, lit="fffaf0"), 0.56, 0.2, 0.06
    m.slab((0, 0, 0), (w + 0.03, 0.03, 2 * R + 0.035), timber(OAK, seed=3), r=0.025, b=0.008, mat="satin")
    # Side walls, as half discs standing on a short plinth.
    side = np.array([(-0.03, -R), (-0.03, R)] + [(-(y0 + R * sin(t)), R * cos(t)) for t in np.linspace(0, pi, 15)])
    for k in (-1, 1):
        with m.at((k * (w / 2 - 0.011) - 0.011, 0, 0), ON_SIDE):
            m.prism(side, [(0.004, 0), (0, 0.004), (0, 0.018), (0.004, 0.022)], coat(TEAL, 9))
    n = 10

    def shell(a0, a1, r, paint, inner, x=w / 2 - 0.02, density=1.0):
        """A strip of the barrel from angle a0 to a1, measured up from +Z."""
        rows = np.array([[(-x, y0 + r * sin(t), r * cos(t)), (x, y0 + r * sin(t), r * cos(t))] for t in np.linspace(a0, a1, n)])
        back = np.array([[(-x, y0 + (r - 0.008) * sin(t), (r - 0.008) * cos(t)), (x, y0 + (r - 0.008) * sin(t), (r - 0.008) * cos(t))] for t in np.linspace(a0, a1, n)])
        m.grid(rows, paint, density=density)
        m.grid(back, inner, flip=True, density=0.5)
        for i in (0, -1):
            m.grid(np.array([back[i], rows[i]]) if i == 0 else np.array([rows[i], back[i]]), paint)

    dark = lambda s: shade(s.fill("8f8068"), 0.05 * noise(s.p, 9, 1))  # noqa: E731
    shell(pi * 0.49, pi, R - 0.001, cream, dark)
    for z, f in ((-R + 0.001, False), (-R + 0.009, True)):
        m.grid(np.array([[(x, y, z) for x in (w / 2 - 0.02, -w / 2 + 0.02)] for y in (0.03, y0)]), cream if not f else dark, flip=f)
    m.grid(np.array([[(-w / 2 + 0.02, 0.031, z) for z in (R - 0.004, -R)], [(w / 2 - 0.02, 0.031, z) for z in (R - 0.004, -R)]]), timber("b98a56", seed=6), flip=True)
    m.box((0, 0.03, R - 0.006), (w - 0.04, 0.03, 0.012), cream, 0.003)
    label = Art(0.36, 0.1).text("BREAD", 0, 0, 0.054, TEAL, bold=2.1, space=4.2)

    def front():
        def rolled(s):
            t = np.arctan2(s.y - y0, s.z)
            line = np.abs(t / (pi / 14) - np.round(t / (pi / 14))) * R * pi / 14
            c = lay(cream(s), "c9b48a", 0.6 * ease(0.003, 0.001, line))
            return label.over(c, s.x, (t - 0.62) * R)

        shell(0.0, pi * 0.5, R - 0.014, rolled, dark, density=1.9)
        with m.at((0, y0 + (R - 0.014) * sin(0.17), (R - 0.014) * cos(0.17)), spin(pitch=-10)):
            m.lathe([(0.011, 0), (0.009, 0.012), (0.021, 0.02), (0.022, 0.032), (0.014, 0.041), (0, 0.043)], 12, brass(), R=FORWARD, mat="brass")

    pivot = (0, y0, 0)
    if state == "open":
        with m.joint("Front", pivot):
            with m.at(pivot, spin(pitch=-84)), m.at((0, -y0, 0)):
                front()

        def crust(s):
            c = ramp(s.y / 0.13, (0, "a3602a"), (0.4, "c98240"), (0.8, "b8692c"), (1, "a55a24"))
            cutx = np.abs(np.remainder(s.x + 0.35 * s.z + 0.05, 0.075) - 0.0375)
            c = lay(c, "f1d196", 0.9 * ease(0.011, 0.006, cutx) * ease(0.075, 0.1, s.y) * ease(0.18, 0.15, np.abs(s.x)))
            return shade(lay(c, "f7e6c4", 0.45 * ease(0.2, 0.7, noise(s.p, 18, 2)) * ease(0.08, 0.12, s.y)), 0.05 * noise(s.p, 30, 1))

        m.pillow((-0.01, 0.032, 0.02), (0.4, 0.135, 0.2), crust, n=22, rows=8, square=0.72, puff=0.66, mat="satin")
    else:
        with m.joint("Front", pivot):
            front()
        m.clip("Open", {"Front": {"rotation": [(0, 0, 0, 0), (0.2, 0, -30, 0), (0.5, 0, -80, 0), (0.62, 0, -86, 0), (0.75, 0, -84, 0)]}})
    m.socket("top", (0, 0.032, 0.01))
    return m


# Rice, drinks and coffee


@entry("cook-rice-cooker", "Rice cooker", (24, 26), closed="A cream rice cooker with a teal band and a domed lid. The Open clip tips the lid back.", open="The lid is back over a pot of fluffy rice. The top socket is the surface of the rice.")
def rice_cooker(state):
    m = Piece(512, ao=0.07, mat="gloss")
    cream = coat(CREAM, 10, lit="fffaf0")

    def body(s):
        c = cream(s)
        band = ease(0.056, 0.059, s.y) * ease(0.093, 0.09, s.y)
        return lay(lay(c, "2f8a80", band), "d9a03f", ease(0.0035, 0.002, np.abs(s.y - 0.099)))

    m.lathe([(0, 0.014), (0.14, 0.014), (0.168, 0.02), (0.19, 0.055), (0.203, 0.12), (0.203, 0.19), (0.198, 0.212)], 28, body)
    m.lathe([(0.198, 0.21), (0.205, 0.216), (0.203, 0.23), (0.192, 0.232), (0.182, 0.226), (0.176, 0.19)], 28, chrome(), mat="steel")
    feet(m, 0.2, 0.2, 0.026, 0.02)
    for k in (-1, 1):
        m.pillow((k * 0.226, 0.145, 0), (0.075, 0.034, 0.13), ink(), n=14, rows=6, square=0.7, puff=0.7)
    # Switch plate: a cherry lever between two lights.
    panel(m, (0, 0.142, 0.196), (0.13, 0.085, 0.012), chrome(), r=0.03, b=0.005, mat="steel")
    panel(m, (0, 0.137, 0.206), (0.034, 0.05, 0.004), "2a2830", r=0.012, b=0.001)
    m.slab((0, 0.142 if state == "open" else 0.112, 0.218), (0.05, 0.02, 0.028), coat(CHERRY, 11), r=0.009, b=0.006, soft=2)
    lamp(m, (-0.045, 0.142, 0.207), 0.0085, "ffb340", state != "open")
    lamp(m, (0.045, 0.142, 0.207), 0.0085, "7fe08a", state == "open")

    def rice(s):
        a, b = noise(s.p, (150, 60, 90), 1, 1), noise(s.p[:, [2, 1, 0]], (150, 60, 90), 4, 1)
        k = np.maximum(a, b)
        c = ramp(k, (-0.3, "cfc3a6"), (0.15, "ece4d0"), (0.6, "fffdf5"))
        return shade(c, 0.05 * noise(s.p, 12, 3))

    lump = lambda a, r, y: (r, y + (0.006 * np.sin(3 * a + 40 * r) + 0.005 * np.sin(5 * a - 60 * r)) * ease(0.18, 0.13, r) * (r > 0))  # noqa: E731
    m.lathe([(0.179, 0.186), (0.15, 0.194), (0.11, 0.206), (0.06, 0.212), (0, 0.213)], 26, rice, mat="matt", shape=lump, density=1.3)
    hinge = (0, 0.232, -0.196)

    def lid():
        with m.at((0, -0.232, 0.196)):

            def dome(s):
                c = cream(s)
                return lay(c, "2f8a80", ease(0.004, 0.0025, np.abs(s.r - 0.13)))

            m.lathe([(0.19, 0.232), (0.2, 0.236), (0.2, 0.246), (0.185, 0.262), (0.13, 0.29), (0.06, 0.306), (0, 0.309)], 28, dome)
            m.lathe([(0, 0.24), (0.13, 0.24), (0.19, 0.232)], 28, chrome(), mat="steel")
            m.lathe([(0.024, 0.3), (0.018, 0.318), (0.034, 0.327), (0.036, 0.342), (0.022, 0.352), (0, 0.354)], 14, ink())
            m.lathe([(0.014, 0.284), (0.013, 0.3), (0.008, 0.302), (0, 0.297)], 9, brass(), at=(0.075, 0.004, -0.06), mat="brass")
        m.box((0, -0.03, -0.012), (0.08, 0.04, 0.03), chrome(), 0.008, mat="steel")

    with m.joint("Lid", hinge):
        with m.at(hinge, spin(pitch=-102 if state == "open" else 0)):
            lid()
    if state != "open":
        m.clip("Open", {"Lid": {"rotation": [(0, 0, 0, 0), (0.15, 0, -22, 0), (0.42, 0, -94, 0), (0.55, 0, -106, 0), (0.7, 0, -102, 0)]}})
    m.socket("top", (0, 0.212, 0))
    return m


@entry("cook-coffee-machine", "Coffee machine", (22, 20), idle="A teal two-group machine with a ribbed brass dome. Stand cups at the cup and cup-2 sockets.", pouring="Coffee runs from both groups while the dome puffs steam. The clip loops every 2.4 seconds.")
def coffee_machine(state):
    m = Piece((1024, 1024), ao=0.09, mat="gloss")
    teal, trim = coat(TEAL, 12), brass()
    feet(m, 0.64, 0.38, 0.034, 0.032, 10)
    m.slab((0, 0.03, 0), (0.78, 0.07, 0.5), teal, r=0.05, b=0.014, soft=2)
    m.slab((0, 0.094, 0.09), (0.66, 0.012, 0.27), grille(), r=0.02, b=0.004, bottom=False, mat="steel", density=1.2)
    back = lambda s: lay(chrome("y")(s), "5e6e78", 0.35 * ease(0.33, 0.1, s.w[:, 1]))  # noqa: E731
    m.box((0, 0.095, -0.13), (0.72, 0.31, 0.2), back, 0.012, mat="steel", bottom=False)
    for k in (-1, 1):
        m.slab((k * 0.372, 0.09, -0.12), (0.036, 0.32, 0.25), teal, r=0.014, b=0.01, soft=1)
    m.slab((0, 0.4, -0.02), (0.8, 0.125, 0.44), teal, r=0.07, b=0.03, soft=3, seg=4, density=1.2)
    for y in (0.412, 0.505):
        m.slab((0, y, -0.02), (0.806, 0.009, 0.446), trim, r=0.073, b=0.003, seg=4, top=False, bottom=False, mat="brass", density=0.7)
    # Dome with a ball finial over a pressed collar.
    ribs = lambda a, r, y: (r * (1 + 0.03 * np.cos(14 * a) * ease(0.155, 0.12, y) * ease(0.012, 0.03, y)), y)  # noqa: E731

    def shell(s):
        c = trim(s)
        return shade(c, 0.13 * np.cos(14 * s.a) * ease(0.15, 0.1, s.y) * ease(0.012, 0.03, s.y))

    with m.at((0, 0.52, -0.03)):
        m.lathe([(0.17, 0), (0.172, 0.012), (0.158, 0.018), (0.156, 0.028), (0.15, 0.068), (0.124, 0.112), (0.08, 0.142), (0.036, 0.155), (0.022, 0.158), (0.017, 0.17), (0.026, 0.18), (0.03, 0.194), (0.022, 0.21), (0, 0.216)], 28, shell, shape=ribs, mat="brass", density=1.1)
    gauge(m, (-0.055, 0.463, 0.2), 0.041, -60)
    gauge(m, (0.055, 0.463, 0.2), 0.041, 20)
    for k in (-1, 1):
        knob(m, (k * 0.31, 0.463, 0.197), 0.032, CHERRY, turn=25 * k)
    # Groups: head, basket and a long handle towards the barista.
    g = m.part()
    g.lathe([(0.06, 0.402), (0.06, 0.36), (0.066, 0.352), (0.066, 0.335), (0.05, 0.33), (0, 0.33)][::-1], 18, chrome(), mat="steel")
    g.lathe([(0, 0.295), (0.03, 0.296), (0.05, 0.304), (0.054, 0.334)], 16, chrome(tone="dfe5e4"), mat="steel")
    g.tube([(0, 0.316, 0.046), (0, 0.312, 0.085)], 0.0125, trim, 9, mat="brass", smooth=False, ends=(False, False))
    g.tube([(0, 0.312, 0.085), (0, 0.306, 0.13), (0, 0.298, 0.195)], [0.0165, 0.018, 0.0215], ink(), 10, steps=2)
    for k in (-1, 1):
        g.tube([(k * 0.008, 0.3, 0.004), (k * 0.022, 0.292, 0.008), (k * 0.025, 0.274, 0.01)], 0.0078, chrome(), 7, mat="steel", steps=2, ends=(False, False))
    for x in (-0.17, 0.17):
        m.place(g, (x, 0, 0.09))
    # Steam wands swing out at both ends.
    for k in (-1, 1):
        m.tube([(k * 0.335, 0.41, 0.13), (k * 0.35, 0.36, 0.15), (k * 0.355, 0.24, 0.165), (k * 0.345, 0.15, 0.175)], 0.0085, chrome(), 7, mat="steel", steps=2)
        m.tube([(k * 0.351, 0.31, 0.157), (k * 0.355, 0.26, 0.163)], 0.0145, ink(), 8, smooth=False)
    # Cup rail with a few cups keeping warm.
    rail = [(-0.375, 0.553, 0.165), (-0.375, 0.553, -0.2), (0.375, 0.553, -0.2), (0.375, 0.553, 0.165)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        m.tube([rail[a], rail[b]], 0.006, trim, 6, mat="brass", smooth=False, density=0.8)
    for x, _, z in rail:
        m.tube([(x, 0.52, z), (x, 0.556, z)], 0.007, trim, 6, mat="brass", smooth=False, density=0.8)
    for x, z in ((-0.3, 0.09), (-0.225, 0.05), (-0.29, -0.01), (0.28, 0.06), (0.3, -0.03)):
        tiny_cup(m, (x, 0.577, z), spin(pitch=180))
    m.socket("cup", (-0.17, 0.107, 0.1))
    m.socket("cup-2", (0.17, 0.107, 0.1))
    if state == "pouring":
        tracks, q = {}, 2.4
        for i, x in enumerate((-0.17, 0.17)):
            name = f"Stream {i + 1}"
            with m.joint(name, (x, 0.276, 0.1)):
                for k in (-1, 1):
                    m.lathe([(0.0085, 0.107), (0.0055, 0.118), (0.0045, 0.2), (0.0062, 0.276)], 7, lambda s: ramp(s.y, (0.107, "c98a4e"), (0.13, "6b3d20"), (0.27, "4a2814")), at=(x + k * 0.025, 0, 0.1))
            tracks[name] = {"scale": [(q * j / 16, 1 + 0.14 * sin(j * 2.1 + i), 1, 1 + 0.14 * cos(j * 2.6 + i)) for j in range(16)] + [(q, 1 + 0.14 * sin(i), 1, 1 + 0.14 * cos(i))]}
        tracks.update(puffs(m, "Steam", 4, q, (0, 0.745, -0.03), lambda t, i: (0.03 * sin(5 * t + i), 0.24 * t, 0.03 * t), lambda t, i: 1.35 * sin(pi * t) ** 0.8, puff_ball))
        m.clip("Pour", tracks)
    return m


@entry("cook-drinks-fountain", "Drinks fountain", (22, 18), "A cherry red fountain with taps for cola, orange and lime. Stand cups at the cup-left, cup and cup-right sockets.")
def drinks_fountain():
    m = Piece((1024, 1024), ao=0.09, mat="gloss")
    red, cream = coat(CHERRY, 14), coat(CREAM, 15, lit="fffaf0")
    feet(m, 0.6, 0.3, 0.03, 0.022)
    m.slab((0, 0.02, 0), (0.74, 0.062, 0.44), red, r=0.06, b=0.016, soft=2, seg=4)
    m.slab((0, 0.078, 0.075), (0.64, 0.01, 0.23), grille(), r=0.018, b=0.004, bottom=False, mat="steel", density=1.2)
    m.slab((0, 0.078, -0.115), (0.7, 0.43, 0.19), red, r=0.06, b=0.012, seg=4, top=False, bottom=False)
    # The splashback carries three painted labels.
    colours = (("6b3a22", "a8663a"), ("e8791f", "ffb65c"), ("7fae34", "cfe27a"))
    art = Art(0.62, 0.34)
    for i, (dark, lit) in enumerate(colours):
        x = (i - 1) * 0.2
        art.oval(x, 0.06, 0.082, 0.1, dark).oval(x, 0.062, 0.071, 0.088, lit).oval(x, 0.063, 0.063, 0.08, dark)
        art.poly([(x - 0.03, 0.1), (x + 0.03, 0.1), (x + 0.021, 0.02), (x - 0.021, 0.02)], "fff4dc").line([(x + 0.008, 0.1), (x + 0.026, 0.127)], "fff4dc", 0.007)
        for bx, by, br in ((-0.01, 0.045, 0.006), (0.009, 0.062, 0.0075), (-0.006, 0.08, 0.005)):
            art.oval(x + bx, by, br, br, lit)
    panel(m, (0, 0.285, -0.022), (0.62, 0.34, 0.012), cream, r=0.03, b=0.004, art=art, density=1.5)
    m.slab((0, 0.5, -0.06), (0.76, 0.1, 0.34), red, r=0.1, b=0.03, soft=3, seg=5)
    for y in (0.512, 0.578):
        m.slab((0, y, -0.06), (0.766, 0.01, 0.346), chrome(), r=0.103, b=0.003, seg=5, top=False, bottom=False, mat="steel", density=0.7)
    # A lit half-moon sign full of bubbles.
    arc = np.linspace(-pi / 2, pi / 2, 19)
    moon = np.array([(0.2 * sin(a), -0.155 * cos(a)) for a in arc])
    sign = Art(0.42, 0.2)
    rng = Random(4)
    sign.poly([(1.4 * x, -1.4 * z) for x, z in moon], "fff2c9")
    for _ in range(26):
        x, y = rng.uniform(-0.17, 0.17), rng.uniform(0.012, 0.13)
        r = rng.uniform(0.004, 0.011)
        sign.oval(x, y, r, r, rng.choice(("ffd27a", "ffc05a", "ffe6a8")))
    sign.text("FIZZ", 0, 0.062, 0.058, CHERRY, bold=2.2, space=3.4)
    with m.at((0, 0.604, -0.02), FORWARD):
        m.prism(moon * (1.09, 1.1), [(0.004, -0.045), (0, -0.04), (0, 0.004), (0.004, 0.009)], chrome(), mat="steel")
        m.prism(moon * 0.98, [(0.0, 0.006), (0, 0.012), (0.005, 0.016)], lambda s: sign.over(s.fill("fff2c9"), s.x, -s.z), bottom=False, mat="glow", density=1.5)
    for i, (dark, lit) in enumerate(colours):
        x = (i - 1) * 0.2
        with m.at((x, 0, 0)):
            m.lathe([(0.021, 0), (0.021, 0.08), (0.017, 0.088)], 12, chrome(), at=(0, 0.455, -0.012), R=FORWARD, mat="steel")
            m.lathe([(0, 0.35), (0.014, 0.35), (0.018, 0.362), (0.018, 0.4), (0.03, 0.418), (0.032, 0.46), (0.026, 0.482), (0.0, 0.487)], 14, chrome(), at=(0, 0, 0.08), mat="steel")
            with m.joint(f"Tap {i + 1}", (x, 0.475, 0.08)):
                m.tube([(0, 0.475, 0.08), (0, 0.51, 0.1), (0, 0.545, 0.125)], 0.007, chrome(), 7, mat="steel", steps=1)
                m.lathe([(0, 0), (0.016, 0.003), (0.0205, 0.02), (0.027, 0.055), (0.02, 0.075), (0, 0.08)], 12, coat(dark, 16 + i, lit=lit), at=(0, 0.538, 0.12), R=spin(pitch=28))
        m.socket(("cup-left", "cup", "cup-right")[i], (x, 0.088, 0.08))
    m.clip("Pour", {f"Tap {i + 1}": {"rotation": [(t, 0, p, 0) for t, p in ((0.6 * i, 0), (0.6 * i + 0.15, 32), (0.6 * i + 0.45, 32), (0.6 * i + 0.6, 0))] if i == 0 else [(0, 0, 0, 0), (0.6 * i, 0, 0, 0), (0.6 * i + 0.15, 0, 32, 0), (0.6 * i + 0.45, 0, 32, 0), (0.6 * i + 0.6, 0, 0, 0)]} for i in range(3)})
    return m


# Ovens and warmers


@entry("cook-microwave", "Microwave", (22, 18), closed="A teal microwave with a dotted window. The Open clip swings the door from its left hinge.", open="The door is open. The plate socket is the glass turntable.", running="The window glows and the timer counts down.")
def microwave(state):
    m = Piece((1024, 512), ao=0.09, mat="gloss")
    teal, cream = coat("2f8a80", 17), coat(CREAM, 18, lit="fffaf0")
    w, h, d, y0, zf = 0.64, 0.36, 0.4, 0.018, 0.17
    feet(m, 0.5, 0.26, 0.026, 0.02)
    # Shell, open at the front around the oven.
    ring = rounded(w, h, 0.05, 4)
    with m.at((0, y0 + h / 2, 0), FORWARD):
        m.prism(ring, [(0.014, -d / 2), (0, -d / 2 + 0.014), (0, zf - 0.012), (0.012, zf)], teal, top=False)
    cx, cw, cy, ch = -0.085, 0.4, y0 + 0.045, h - 0.09
    inner = np.repeat([(cx + cw / 2, cy), (cx + cw / 2, cy + ch), (cx - cw / 2, cy + ch), (cx - cw / 2, cy)], 5, 0)
    outer = np.array([(x, y0 + h / 2 - z) for x, z in rounded(w - 0.024, h - 0.024, 0.038, 4)])
    grid = np.array([[(x, y, zf) for x, y in q] for q in (outer, inner)])
    m.grid(np.concatenate((grid, grid[:, :1]), 1), cream, crease=20)
    warm = state in ("running",)
    inside = lambda s: lay(s.fill("cfc9bd" if not warm else "f2c878"), "8d8a86", 0.35 * ease(0.1, -0.12, s.z))  # noqa: E731
    m.cavity((cx, cy, zf - 0.14), (cw, ch, 0.28), inside, mat="satin", density=0.8)
    with m.joint("Turntable", (cx, cy + 0.01, zf - 0.14)):
        disc(m, 0.125, 0.008, lambda s: lay(s.fill("dfe9ea"), "a9bcc2", 0.6 * ease(0.004, 0.0015, np.abs(s.r - 0.09)) + 0.5 * ease(0.12, 0.125, s.r)), n=22, at=(cx, cy + 0.008, zf - 0.14))
    m.socket("plate", (cx, cy + 0.017, zf - 0.14))
    # Controls.
    digits = Art(0.09, 0.04).text("42", 0, 0, 0.022, "9ff0b4" if state != "running" else "ffc65a", bold=1.6, space=3)
    panel(m, (0.222, y0 + h / 2, zf), (0.14, h - 0.05, 0.01), cream, r=0.022, b=0.004)
    panel(m, (0.222, y0 + h - 0.085, zf + 0.008), (0.1, 0.048, 0.006), lambda s: digits.over(s.fill("1f2a2a"), s.x, -s.z), r=0.01, b=0.002, density=1.6)
    knob(m, (0.222, y0 + 0.182, zf + 0.009), 0.035, CHERRY, turn=70 if state == "running" else 0)
    for i in range(3):
        puck(m, (0.182 + 0.04 * i, y0 + 0.098, zf + 0.009), 0.0135, 0.01, coat(("d9a03f", "2f8a80", "b7323a")[i], 19 + i), n=12)
    m.slab((0.222, y0 + 0.042, zf + 0.012), (0.1, 0.03, 0.018), chrome(), r=0.008, b=0.006, soft=2, mat="steel")

    def door():
        """Drawn about the hinge at its left edge."""
        dw, dh = 0.44, h - 0.045
        with m.at((dw / 2, 0, 0)):
            panel(m, (0, 0, 0.002), (dw, dh, 0.034), teal, r=0.035, b=0.01, soft=2, seg=4)
            back = cream
            m.grid(np.array([[(x, y, 0.0015) for x in (dw / 2 - 0.02, -dw / 2 + 0.02)] for y in (-dh / 2 + 0.02, dh / 2 - 0.02)]), back)
            hot = state == "running"

            def window(s):
                x, y = s.x / 0.014, s.z / 0.014
                dot = np.hypot(x - np.round(x), y - np.round(y))
                if hot:
                    c = ramp(np.hypot(s.x, s.z * 1.3), (0.0, "ffdf8e"), (0.1, "ffb648"), (0.2, "d9702a"))
                    # The shadow of a bowl on the turntable.
                    bowl = (np.hypot(s.x / 1.7, s.z - 0.01) < 0.045) & (s.z > 0.005) | (np.abs(s.z - 0.06) < 0.006) & (np.abs(s.x) < 0.11)
                    c = lay(c, "8a3d18", 0.75 * bowl)
                    return lay(c, "b85a22", 0.35 * ease(0.34, 0.26, dot))
                c = lay(s.fill("3a4a50"), "8fb0b4", 0.4 * ease(0.02, 0.0, np.abs(s.x + 0.6 * s.z + 0.07) - 0.02))
                return lay(c, "1e292e", 0.6 * ease(0.34, 0.26, dot))

            panel(m, (-0.025, 0, 0.0345), (0.315, 0.215, 0.007), chrome(), r=0.034, b=0.003, seg=4, mat="steel")
            panel(m, (-0.025, 0, 0.039), (0.293, 0.193, 0.0045), window, r=0.026, b=0.001, seg=4, mat="glow" if hot else "gloss", density=1.3)
            for k in (-1, 1):
                m.lathe([(0.0105, 0), (0.009, 0.026)], 8, chrome(), at=(0.178, k * 0.085, 0.034), R=FORWARD, mat="steel")
            m.tube([(0.178, -0.115, 0.064), (0.178, 0.115, 0.064)], 0.0135, chrome(), 10, mat="steel", smooth=False)

    hinge = (-0.313, y0 + h / 2, zf + 0.003)
    with m.joint("Door", hinge):
        with m.at(hinge, spin(-112 if state == "open" else 0)):
            door()
    if state == "closed":
        m.clip("Open", {"Door": {"rotation": [(0, 0, 0, 0), (0.12, -14, 0, 0), (0.5, -104, 0, 0), (0.64, -116, 0, 0), (0.8, -112, 0, 0)]}})
    if state == "running":
        m.clip("Run", {"Turntable": {"rotation": [(0.5 * i, 45 * i, 0, 0) for i in range(9)]}})
    return m


@entry("cook-hot-dog-roller", "Hot dog roller", (22, 34), loaded="Four sausages turn on seven steel rollers in a two second loop.", empty="The rollers with nothing on them. Sausages rest at the food-1 to food-4 sockets.")
def hot_dog_roller(state):
    m = Piece((1024, 512), ao=0.07, mat="gloss")
    red = coat(CHERRY, 22)
    feet(m, 0.56, 0.3, 0.028, 0.024)
    m.slab((0, 0.022, 0), (0.68, 0.088, 0.42), red, r=0.04, b=0.014, soft=2, seg=4)
    m.slab((0, 0.106, 0), (0.62, 0.006, 0.36), lambda s: lay(chrome()(s), "5a666e", 0.4), r=0.02, b=0.002, bottom=False, mat="steel")
    for k in (-1, 1):
        m.slab((k * 0.314, 0.1, -0.01), (0.044, 0.1, 0.4), chrome("z"), r=0.02, b=0.012, soft=2, mat="steel")
    knob(m, (0.2, 0.066, 0.208), 0.028, "f0dcae", turn=45)
    lamp(m, (0.12, 0.066, 0.208), 0.009, "ff8a4a")
    art = Art(0.32, 0.06).text("HOT DOGS", 0, 0, 0.034, "fbe9b8", bold=2.0, space=3.6)
    panel(m, (-0.12, 0.066, 0.207), (0.34, 0.056, 0.005), coat("8f2028", 23), r=0.02, b=0.002, art=art, density=1.6)
    tracks = {}
    zs = np.linspace(-0.15, 0.15, 7)
    turn = lambda k: {"rotation": [(0.25 * i, 0, 45 * k * i, 0) for i in range(9)]}  # noqa: E731

    def bar(s):
        c = chrome()(s)
        return lay(c, "8d9aa2", 0.45 * ease(0.5, 0.9, np.sin(3 * s.a)))

    for i, z in enumerate(zs):
        with m.joint(f"Roller {i + 1}", (0, 0.146, z)):
            with m.at((-0.295, 0.146, z), ON_SIDE):
                m.lathe([(0.0205, 0), (0.0205, 0.59)], 10, bar, mat="steel", density=0.7)
        tracks[f"Roller {i + 1}"] = turn(1)
    for i in range(4):
        # Each sausage rides in the valley between two rollers.
        z = -0.125 + 0.1 * i if i < 2 else -0.125 + 0.1 * i - 0.05 * (i == 3)
        y = 0.146 + 0.0415
        if state == "loaded":

            def sausage(s, i=i):
                c = ramp(s.n[:, 1], (-1, "7d2f1c"), (0.2, "b5502c"), (1, "d47a48"))
                stripe = np.abs(np.remainder(s.y * 24 + s.a / tau, 1) - 0.5)
                c = lay(c, "4f1f14", 0.6 * ease(0.12, 0.04, stripe))
                return shade(lay(c, "6b2a1a", 0.6 * ease(0.145, 0.165, np.abs(s.y))), 0.06 * noise(s.p, 26, i))

            x = 0.03 * (-1) ** i
            with m.joint(f"Sausage {i + 1}", (x, y, z)):
                with m.at((x, y, z), ON_SIDE):
                    m.lathe(curve([(0, -0.172), (0.018, -0.166), (0.0305, -0.14), (0.032, 0), (0.0305, 0.14), (0.018, 0.166), (0, 0.172)], 2), 14, sausage)
            tracks[f"Sausage {i + 1}"] = turn(-1)
        m.socket(f"food-{i + 1}", (0, 0.156, z))
    # A curved guard on two chrome posts.
    for k in (-1, 1):
        m.tube([(k * 0.314, 0.19, -0.17), (k * 0.314, 0.3, -0.165)], 0.009, chrome(), 8, mat="steel", smooth=False)
    t = np.linspace(0, 1, 6)
    rows = np.array([[(x, 0.3 + 0.012 * sin(pi * q) - 0.05 * q**2, -0.19 + 0.27 * q) for x in (-0.335, 0.335)] for q in t])
    shine = lambda s: lay(s.fill("d5ecea"), "ffffff", ease(0.03, 0.0, np.abs(np.abs(s.x + 0.4 * s.z) - 0.18) - 0.012))  # noqa: E731
    m.sheet_of(rows, shine, 0.008, mat="glass")
    m.tube([(-0.34, 0.252, 0.083), (0.34, 0.252, 0.083)], 0.0075, chrome(), 7, mat="steel", smooth=False)
    m.clip("Roll", tracks)
    return m


# Cold things and squeezed things


@entry("cook-soft-serve", "Soft serve machine", (24, 16), "A cream ice cream machine with three levers under a giant swirl. Hold a cone at the cone socket, below the middle nozzle.")
def soft_serve():
    m = Piece((1024, 512), ao=0.09, mat="gloss")
    cream = coat("f6ead0", 24, lit="fffdf6")
    feet(m, 0.36, 0.4, 0.034, 0.026)

    def striped(s):
        c = cream(s)
        k = np.abs(np.remainder(s.w[:, 0] / 0.074, 1) - 0.5)
        front = (s.n[:, 2] > 0.7) | (np.abs(s.n[:, 0]) > 0.7)
        q = np.where(np.abs(s.n[:, 0]) > 0.7, np.abs(np.remainder(s.w[:, 2] / 0.074, 1) - 0.5), k)
        return lay(c, "e58a9a", 0.9 * front * ease(0.27, 0.24, q) * ease(0.31, 0.306, s.w[:, 1]))

    m.slab((0, 0.022, -0.055), (0.46, 0.56, 0.38), striped, r=0.05, b=0.03, soft=3, seg=4, bottom=False, density=1.1)
    m.slab((0, 0.022, 0.13), (0.42, 0.05, 0.25), coat(CHERRY, 25), r=0.045, b=0.014, soft=2, seg=4)
    m.slab((0, 0.068, 0.155), (0.34, 0.009, 0.17), grille(pitch=0.02), r=0.016, b=0.003, bottom=False, mat="steel", density=1.2)
    m.slab((0, 0.32, -0.055), (0.468, 0.012, 0.388), chrome(), r=0.053, b=0.004, seg=4, top=False, bottom=False, mat="steel", density=0.7)
    m.slab((0, 0.545, -0.055), (0.468, 0.012, 0.388), chrome(), r=0.053, b=0.004, seg=4, top=False, bottom=False, mat="steel", density=0.7)
    panel(m, (0, 0.44, 0.13), (0.38, 0.15, 0.03), chrome(), r=0.03, b=0.01, soft=2, mat="steel")
    tracks = {}
    for i, tone in enumerate(("f3e2b8", CHERRY, "e07f94")):
        x = (i - 1) * 0.12
        r = 0.031 if i == 1 else 0.026
        z = 0.2
        m.lathe([(r * 1.02, 0), (r * 1.02, 0.04)], 12, chrome(), at=(x, 0.415, 0.155), R=FORWARD, mat="steel")
        star = lambda a, q, y: (q * (1 + 0.14 * np.cos(6 * a) * ease(0.375, 0.35, y)), y)  # noqa: E731
        m.lathe([(0, 0.352), (r * 0.6, 0.35), (r * 0.85, 0.368), (r, 0.385), (r, 0.44), (r * 0.6, 0.45), (0, 0.45)], 18, chrome(), at=(x, 0, z), shape=star, mat="steel")
        name = f"Lever {i + 1}"
        with m.joint(name, (x, 0.46, 0.165)):
            m.tube([(x, 0.46, 0.16), (x, 0.485, 0.2), (x, 0.49, 0.235)], 0.007, chrome(), 7, mat="steel", steps=1)
            m.lathe([(0, 0), (0.015, 0.003), (0.019, 0.02), (0.016, 0.05), (0.022, 0.07), (0.015, 0.084), (0, 0.086)], 11, coat(tone, 26 + i), at=(x, 0.488, 0.226), R=spin(pitch=62))
        tracks[name] = {"rotation": [(0, 0, 0, 0), *([(0.7 * i, 0, 0, 0)] if i else []), (0.7 * i + 0.2, 0, 34, 0), (0.7 * i + 0.5, 0, 34, 0), (0.7 * i + 0.7, 0, 0, 0)]}
    knob(m, (0.17, 0.27, 0.134), 0.02, "f0dcae", n=12)
    knob(m, (-0.17, 0.27, 0.134), 0.02, "f0dcae", n=12)
    m.socket("cone", (0, 0.14, 0.2))
    # The swirl on top is a sign, tilted a little for charm.
    with m.at((0, 0.578, -0.055), spin(0, 5, -7)):

        def waffle(s):
            u, v = s.a * 10 / tau + s.y * 26, s.a * 10 / tau - s.y * 26
            k = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
            return lay(shade(s.fill("dfa04c"), 0.05 * noise(s.p, 20, 1)), "a8662a", 0.8 * ease(0.11, 0.05, k))

        m.lathe([(0.05, 0), (0.062, 0.03), (0.082, 0.085), (0.094, 0.09), (0.096, 0.11), (0.088, 0.115)], 20, waffle)
        turns, rows, n = 3.1, 25, 9
        t = np.linspace(0, 1, rows)
        R0, R1 = 0.072, 0.006
        path = np.column_stack(((R0 + (R1 - R0) * t**0.9) * np.sin(turns * tau * t), 0.128 + 0.155 * t, (R0 + (R1 - R0) * t**0.9) * np.cos(turns * tau * t)))
        ice = lambda s: ramp(s.n[:, 1], (-1, "e3c79c"), (0, "f7e7c8"), (1, "fffaf0"))  # noqa: E731
        m.lathe(curve([(0.075, 0.108), (0.07, 0.15), (0.045, 0.21), (0.012, 0.275)], 2), 16, ice)
        m.tube(path, np.interp(t, [0, 0.8, 1], [0.031, 0.02, 0.006]), ice, n, smooth=False)
        m.tube([(0.004, 0.27, 0), (0.0, 0.3, 0.003), (0.012, 0.318, 0.006)], [0.014, 0.007, 0.0025], ice, 7, steps=2)
    m.clip("Serve", tracks)
    return m


@entry("cook-kettle", "Stovetop kettle", (26, 22), "A speckled teal kettle with an oak grip and a cherry whistle. The spout points along +X.")
def kettle():
    m = Piece(512, ao=0.06, mat="gloss")

    def speck(s):
        c = lay(coat("2f7f7c", 30)(s), "4fa39a", 0.5 * ease(0.1, 0.9, s.n[:, 1]))
        return lay(c, "eaf4ea", 0.9 * ease(0.66, 0.76, noise(s.w, 88, 2, 1)))

    m.lathe(curve([(0, 0.004), (0.11, 0.002), (0.148, 0.012), (0.163, 0.05), (0.158, 0.1), (0.128, 0.154), (0.084, 0.182), (0.07, 0.186)], 2), 28, speck)
    m.lathe([(0.15, 0.006), (0.159, 0.012), (0.1625, 0.026), (0.158, 0.03)], 28, chrome(), mat="steel")
    m.lathe([(0.07, 0.184), (0.076, 0.188), (0.072, 0.196), (0.05, 0.206), (0.02, 0.212), (0, 0.213)], 20, speck)
    m.lathe([(0.013, 0.208), (0.011, 0.219), (0.024, 0.227), (0.026, 0.24), (0.017, 0.25), (0, 0.252)], 13, coat(CHERRY, 31))
    m.tube([(0.115, 0.075, 0), (0.17, 0.1, 0), (0.205, 0.15, 0), (0.232, 0.19, 0)], [0.044, 0.034, 0.024, 0.021], speck, 12, ends=(False, False))
    with m.at((0.24, 0.202, 0), spin(roll=-34)):
        m.lathe([(0.02, -0.018), (0.024, -0.012), (0.024, 0.004), (0.017, 0.012), (0.011, 0.024), (0.014, 0.032), (0, 0.038)], 12, coat(CHERRY, 32))
    # Handle: two steel straps and a turned oak grip.
    arch = np.array([(0.135 * cos(t), 0.165 + 0.185 * sin(t), 0) for t in np.linspace(0.12, pi - 0.12, 19)])
    m.tube(arch, 0.008, chrome(), 7, mat="steel", smooth=False)
    m.tube(arch[5:14], [0.0145, 0.0185, 0.0195, 0.0185, 0.0145], timber("b57440", seed=5, worn=0.2), 10, smooth=False)
    for k in (-1, 1):
        m.lathe([(0.02, 0), (0.018, 0.008), (0, 0.01)], 10, chrome(), at=(k * 0.132, 0.17, 0), R=spin(roll=-k * 62), mat="steel")
    return m


@entry("cook-juicer", "Lever juicer", (30, 20), "A heavy teal press with a chrome lever and half an orange on the cone. Stand a glass at the cup socket. The Press clip pulls the lever down.")
def juicer():
    m = Piece(512, ao=0.07, mat="gloss")
    teal, z = coat("2f8a80", 33), 0.05
    m.slab((0, 0, 0), (0.29, 0.042, 0.38), teal, r=0.09, b=0.016, soft=2, seg=7)
    disc(m, 0.082, 0.008, chrome(), n=26, at=(0, 0.041, z), mat="steel")
    m.prism(rounded(0.1, 0.085, 0.03, 3) + (0, -0.115), [(0, 0.03), (0.008, 0.07), (0.012, 0.3), (0.006, 0.45), (0.012, 0.462)], teal)
    # Strainer and cone.
    m.box((0, 0.232, -0.045), (0.05, 0.022, 0.11), teal, 0.006)
    m.lathe([(0, 0.205), (0.018, 0.206), (0.022, 0.226), (0.06, 0.238), (0.088, 0.262), (0.093, 0.268), (0.088, 0.273), (0.06, 0.256), (0.03, 0.252)], 22, chrome(), at=(0, 0, z), mat="steel")

    def peel(s):
        return shade(lay(s.fill("ee8a24"), "ffb255", 0.5 * ease(0, 1, s.n[:, 1])), 0.05 * noise(s.p, 60, 1))

    m.lathe([(0.071, 0.262), (0.074, 0.27), (0.07, 0.3), (0.05, 0.328), (0.022, 0.34), (0, 0.342)], 20, peel, at=(0, 0, z))
    m.lathe([(0, 0.258), (0.066, 0.258), (0.071, 0.262)], 20, "ffd58a", at=(0, 0, z), density=0.5)
    with m.joint("Press", (0, 0.4, z)):
        m.lathe([(0.08, 0.352), (0.086, 0.35), (0.086, 0.362), (0.074, 0.39), (0.04, 0.408), (0.02, 0.412), (0.016, 0.42), (0.016, 0.52), (0.02, 0.526), (0, 0.53)], 20, chrome(), at=(0, 0, z), mat="steel")
        m.lathe([(0.03, 0.395), (0.055, 0.38), (0.08, 0.352)], 20, "7d8990", at=(0, 0, z), density=0.4)
    m.box((0, 0.418, -0.04), (0.066, 0.05, 0.2), teal, 0.014)
    m.lathe([(0.03, 0.414), (0.034, 0.422), (0.034, 0.464), (0.028, 0.472), (0.016, 0.473)], 14, chrome(), at=(0, 0, z), mat="steel")
    with m.joint("Lever", (0.045, 0.443, -0.02)):
        with m.at((0.032, 0.443, -0.02)):
            m.lathe([(0.03, 0), (0.032, 0.008), (0.024, 0.02), (0, 0.022)], 14, chrome(), R=ON_SIDE, mat="steel")
            m.tube([(0.012, 0, 0), (0.026, 0.05, 0.03), (0.036, 0.13, 0.07)], 0.009, chrome(), 8, mat="steel", steps=2)
            m.lathe(curve([(0, -0.027), (0.019, -0.02), (0.028, 0), (0.019, 0.02), (0, 0.027)], 3), 14, coat(CHERRY, 34), at=(0.039, 0.152, 0.082))
    m.clip("Press", {"Lever": {"rotation": [(0, 0, 0, 0), (0.35, 0, 74, 0), (0.7, 0, 78, 0), (1.2, 0, 0, 0)]}, "Press": {"translation": [(0, 0, 0, 0), (0.35, 0, -0.046, 0), (0.7, 0, -0.05, 0), (1.2, 0, 0, 0)]}})
    m.socket("cup", (0, 0.05, z))
    return m


# Weighing and storing


def about(tilt, keys, sign=1):
    """Yaw, pitch and roll for (seconds, degrees) turns about the axis of a tilted face."""
    turns = Rotation.from_matrix(np.array([tilt @ spin(roll=sign * a) @ tilt.T for _, a in keys]))
    return [(t, *q) for (t, _), q in zip(keys, turns.as_euler("YXZ", degrees=True))]


@entry("cook-kitchen-scales", "Kitchen scales", (22, 20), "Teal dial scales under a brass pan. The top socket is the pan, and the Weigh clip dips it as the needle swings.")
def scales():
    m = Piece(512, ao=0.07, mat="gloss")
    teal = coat("2f8a80", 36)
    tall = 0.235
    m.slab((0, 0, 0), (0.33, 0.03, 0.27), teal, r=0.04, b=0.01, soft=2)
    taper(m, 0.29, 0.22, 0.05, [(0, 0.026), (0.004, 0.06), (0.03, 0.16), (0.045, 0.215), (0.062, tall)], teal)
    # The dial leans back with the case.
    tilt = spin(pitch=-12)
    at = V(0, 0.118, 0.1)
    face = dial_art(0.071, 13, hot=None, sweep=(-150, 150)).poly([(-0.012, -0.036), (0.012, -0.036), (0.008, -0.05), (-0.008, -0.05)], "b7323a")
    m.lathe([(0.086, -0.02), (0.088, 0.012), (0.08, 0.019), (0.073, 0.012)], 24, brass(), at=at, R=tilt @ FORWARD, mat="brass")
    m.lathe([(0.074, 0.0125), (0, 0.0125)], 24, lambda s: face.over(s.fill("fbf4e2"), s.x, -s.z), at=at, R=tilt @ FORWARD, density=1.8)
    with m.joint("Dial", at):
        with m.at(at, tilt):
            with m.joint("Needle", (0, 0, 0.016)):
                m.beam((0, -0.016, 0.0165), (0, 0.055, 0.0165), 0.0085, 0.003, "b7323a", 0.0012)
                puck(m, (0, 0, 0.0135), 0.009, 0.008, brass(), n=10, mat="brass")
    with m.joint("Pan", (0, tall, 0)):
        m.lathe([(0.024, tall - 0.012), (0.024, tall + 0.018), (0.06, tall + 0.024), (0.066, tall + 0.03)], 14, chrome(), mat="steel")
        m.lathe([(0.0, tall + 0.026), (0.07, tall + 0.027), (0.128, tall + 0.04), (0.165, tall + 0.068), (0.171, tall + 0.071), (0.166, tall + 0.076), (0.125, tall + 0.048), (0.07, tall + 0.036), (0, tall + 0.034)], 26, brass(), mat="brass")
        m.socket("top", (0, tall + 0.036, 0))
    keys = [(0, 0), (0.18, 118), (0.36, 74), (0.54, 100), (0.72, 86), (0.9, 90), (1.3, 90), (1.6, 0)]
    m.clip("Weigh", {"Needle": {"rotation": about(tilt, keys, -1)}, "Pan": {"translation": [(t, 0, -0.014 * a / 90, 0) for t, a in keys]}})
    return m


@entry("cook-spice-rack", "Spice rack", (20, 14), "Eight corked jars on two oak tiers. It stands on a worktop or hangs flat against a wall behind it.")
def spice_rack():
    m = Piece(512, ao=0.07, mat="satin")
    oak = timber(OAK, along="x", seed=8)
    w = 0.58
    for k in (-1, 1):
        o = np.array([(-0.0, 0.075), (-0.0, -0.075), (-0.4, -0.075), (-0.4, -0.02), (-0.36, 0.03), (-0.24, 0.035), (-0.2, 0.075)])
        with m.at((k * (w / 2 - 0.012) - 0.012, 0, 0), ON_SIDE):
            m.prism(o, [(0.004, 0), (0, 0.004), (0, 0.02), (0.004, 0.024)], timber(OAK, along="x", across="z", seed=9))
    m.box((0, 0, -0.066), (w - 0.044, 0.395, 0.014), timber("b9783e", along="x", plank=0.1, across="y", seed=10), 0.003)
    for y, d, z in ((0.012, 0.13, 0.004), (0.205, 0.09, -0.016)):
        m.box((0, y, z), (w - 0.044, 0.018, d), oak, 0.004)
        m.tube([(-w / 2 + 0.02, y + 0.062, z + d / 2 - 0.006), (w / 2 - 0.02, y + 0.062, z + d / 2 - 0.006)], 0.0065, brass(), 7, mat="brass", smooth=False)

    # One glass jar, tinted by what is inside.
    jar = m.part()

    def spice(s):
        c = shade(s.fill("ffffff"), 0.12 * noise(s.p, 46, 2, 3) - 0.04)
        return lay(c, "ffffff", 0.75 * ease(0.16, 0.06, np.abs(s.a + 0.62)) * ease(0.006, 0.012, s.y))

    jar.lathe([(0, 0), (0.044, 0), (0.05, 0.006), (0.05, 0.082), (0.047, 0.09)], 14, spice, mat="gloss")
    top_ = m.part()

    def neck(s):
        return lay(s.fill("e8f0ec"), "ffffff", 0.7 * ease(0.2, 0.05, np.abs(s.a + 0.62)))

    top_.lathe([(0.047, 0.09), (0.044, 0.102), (0.037, 0.11), (0.037, 0.115)], 14, neck, mat="gloss")
    top_.lathe([(0.034, 0.113), (0.037, 0.138), (0.033, 0.142), (0, 0.142)], 12, lambda s: shade(lay(s.fill("c79a62"), "8f6a3c", 0.7 * ease(0.35, 0.6, noise(s.p, 70, 3))), 0.05 * noise(s.p, 30, 1)), mat="matt")
    label = Art(0.06, 0.04).rect(0, 0, 0.05, 0.034, "fbf1da", 0.006).line([(-0.014, 0.004), (0.014, 0.004)], "7a5a40", 0.003).line([(-0.009, -0.006), (0.009, -0.006)], "7a5a40", 0.0022)
    top_.lathe([(0.0505, 0.026), (0.0505, 0.066)], 6, lambda s: label.over(s.fill("fbf1da"), s.a * 0.0505, s.y - 0.046), arc=(-0.56, 0.56), mat="matt")
    tones = ("c23a22", "e0a52a", "6f8a3a", "7a4326", "e9d9ae", "3b3438", "d9702a", "a83248")
    for i, c in enumerate(tones):
        row, k = divmod(i, 4)
        at = (-0.2 + 0.1333 * k, (0.03, 0.223)[row], (0.004, -0.016)[row])
        m.place(jar, at, spin(4 * (-1) ** i), tint=c)
        m.place(top_, at, spin(4 * (-1) ** i))
    return m

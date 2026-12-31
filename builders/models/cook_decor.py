"""Lamps, centrepieces, wall pieces and floor pieces for the four dining rooms.

Lamps and strings hang from their pivot. Wall pieces have their back at z = 0 and face +Z.
"""

from random import Random

from cook import entry
from cook_counters import ribbed
from cook_dining import (
    CHERRY,
    INDIGO,
    NAVY,
    PAPER,
    ROPE,
    SEA,
    TERRA,
    TURQ,
    VERM,
    WALNUT,
    chrome,
    planked,
    twisted,
)
from cook_paint import BRASS, brass, china, enamel, iron, steel, timber, tint
from cook_shapes import flame, flicker, leaf, leafy
from handpaint import (
    Art,
    Piece,
    V,
    cos,
    curve,
    ease,
    inset,
    lay,
    noise,
    np,
    pi,
    ramp,
    rgb,
    rot,
    rounded,
    shade,
    sin,
    spin,
    tau,
    unit,
)
from softform import ball, bone, catmull, seat

STAND = spin(pitch=90)  # a flat outline turned to face +Z


def plaque(m, outline, profile, paint, at=(0, 0, 0), **kw):
    """Extrude an (x, up) outline towards +Z. The paint reads front(s)."""
    kw.setdefault("edge", None)
    with m.at(at, STAND):
        m.prism([(x, -y) for x, y in outline], profile, paint, **kw)


def front(s):
    """Across, up, and where the surface faces the front of a plaque."""
    return s.p[:, 0], -s.p[:, 2], s.m[:, 1] > 0.75


def ring_path(r, n, y=0.0, z=None, squash=1.0):
    t = np.linspace(0, tau, n + 1)[:-1]
    if z is None:
        return [(r * sin(a), y, r * cos(a) * squash) for a in t]
    return [(r * sin(a), y + r * cos(a) * squash, z) for a in t]


# Lamps


def fixing(m, drop, cord="3a3038", rose="d8a13c"):
    """Ceiling rose and flex. The pivot is where it meets the ceiling."""
    m.lathe(curve([(0, -0.034), (0.012, -0.032), (0.03, -0.022), (0.042, -0.006), (0.042, 0)], 2), 18, brass(rose), mat="brass")
    m.tube([(0, -0.028, 0), (0, -drop, 0)], 0.0058, lambda s: shade(s.fill(cord), 0.25 * np.sin((s.v * 60 + s.u) * tau)), 6, smooth=False, ends=(False, False))


@entry("cook-raffia-lamp", "Raffia lamp", (20, 6), "A lit pendant with a woven raffia dome and a ragged fringe. The pivot is the ceiling fixing, 0.78 m above the bottom.", scale="life")
def raffia_lamp():
    m = Piece(512, ao=0.0)
    fixing(m, 0.46, "6b4a2e", "6b4028")

    def weave(s):
        t = np.clip((-0.44 - s.y) / 0.27, 0, 1)
        c = ramp(t, (0, "8f5f2a"), (0.45, "bd8638"), (0.8, "e0aa55"), (1, "f3c878"))
        band, rib = np.sin(-s.y * 2 * pi / 0.017), np.sin(s.a * 34)
        over = np.where(np.floor(-s.y / 0.017) % 2 == 0, rib, -rib)
        c = shade(c, 0.13 * band + 0.1 * over + 0.08 * noise(s.p, 40, 1))
        return lay(c, "fff0b8", 0.35 * ease(0.9, 1.0, over) * ease(0.3, 0.9, t))

    m.lathe(curve([(0.262, -0.705), (0.262, -0.67), (0.24, -0.6), (0.19, -0.53), (0.115, -0.478), (0.05, -0.452), (0.036, -0.446)], 2), 36, weave, mat="glow")
    m.lathe(curve([(0.05, -0.456), (0.115, -0.484), (0.186, -0.538), (0.234, -0.606), (0.256, -0.7)], 2)[::1], 36, lambda s: ramp(-s.y, (0.45, "ffe9ae"), (0.7, "f0bd66")), mat="glow", density=0.5)
    a = np.linspace(0, tau, 73)
    ragged = 0.066 + 0.014 * np.sin(a * 17) + 0.01 * np.sin(a * 41 + 1)
    ragged[-1] = ragged[0]
    P = np.array([np.column_stack((r * np.sin(a), y, r * np.cos(a))) for r, y in ((0.272, -0.7 - ragged), (0.27, -0.735 + 0 * a), (0.264, -0.698 + 0 * a))])
    m.grid(P, lambda s: shade(ramp(s.v, (0, "f6d796"), (1, "c08a3e")), 0.22 * np.sin(s.a * 150) + 0.1 * np.sin(s.a * 61)), mat="leaf", crease=80)
    m.tube(ring_path(0.265, 36, -0.7), 0.0095, twisted(60, "c08a3e", 2), 6, closed=True)
    m.lathe(curve([(0, -0.665), (0.03, -0.652), (0.046, -0.61), (0.034, -0.566), (0.018, -0.54), (0.018, -0.49)], 2), 16, lambda s: ramp(-s.y, (0.5, "e8b95a"), (0.56, "fff1c4"), (0.66, "fffbe8")), mat="glow")
    m.lathe(curve([(0.05, -0.455), (0.046, -0.436), (0.02, -0.424), (0.006, -0.42)], 1), 16, timber("8a5a30", along="y"))
    m.socket("light", (0, -0.62, 0))
    return m


@entry("cook-diner-lamp", "Diner lamp", (20, 8), "A lit opal globe under a stepped cherry enamel shade with chrome trim. The pivot is the ceiling fixing, 0.75 m above the bottom.", scale="life")
def diner_lamp():
    m = Piece(512, ao=0.05)
    m.lathe(curve([(0, -0.036), (0.014, -0.034), (0.03, -0.022), (0.044, -0.006), (0.044, 0)], 2), 18, chrome(), mat="steel")
    m.tube([(0, -0.028, 0), (0, -0.43, 0)], 0.0085, chrome(), 8, smooth=False, ends=(False, False), mat="steel")
    red = enamel(CHERRY, lit="e4848a", worn=0.5, chips=0.2, seed=2)
    shell = [(0.258, -0.612), (0.262, -0.6), (0.246, -0.572), (0.2, -0.546), (0.15, -0.534), (0.142, -0.52), (0.13, -0.505), (0.09, -0.492), (0.082, -0.478), (0.066, -0.462), (0.04, -0.45)]
    m.lathe(shell, 40, red, crease=32, mat="gloss")
    m.lathe([(0.04, -0.47), (0.12, -0.522), (0.2, -0.556), (0.252, -0.612)], 40, lambda s: ramp(-s.y, (0.46, "fff4d2"), (0.61, "f6dfae")), mat="glow", density=0.5)
    m.lathe([(0.25, -0.614), (0.262, -0.616), (0.268, -0.608), (0.262, -0.598)], 40, chrome(), mat="steel")
    m.lathe(curve([(0.042, -0.452), (0.036, -0.432), (0.018, -0.42), (0.0085, -0.41)], 2), 18, chrome(), mat="steel")
    m.lathe(curve([(0, -0.752), (0.05, -0.74), (0.092, -0.7), (0.106, -0.648), (0.092, -0.596), (0.06, -0.562), (0.05, -0.54)], 3), 26, lambda s: lay(ramp(-s.y, (0.54, "f6d99a"), (0.62, "fff3d0"), (0.75, "fffdf2")), "ffe3a4", 0.6 * ease(0.09, 0.106, s.r)), mat="glow")
    m.socket("light", (0, -0.65, 0))
    return m


BOWL = Art(0.22, 0.22, 1300)


def bowl_mark(art, c, k=1.0, x=0.0, y=0.0):
    """A steaming noodle bowl, drawn as a stencil."""
    art.poly([(x - 0.082 * k, y - 0.004 * k), (x + 0.082 * k, y - 0.004 * k)] + [(x + 0.078 * k * cos(a), y - 0.006 * k + 0.068 * k * sin(a)) for a in np.linspace(0, -pi, 15)], c)
    art.rect(x, y - 0.077 * k, 0.062 * k, 0.018 * k, c, 0.004 * k)
    art.line([(x + 0.012 * k, y + 0.008 * k), (x + 0.088 * k, y + 0.062 * k)], c, 0.0085 * k).line([(x + 0.034 * k, y + 0.008 * k), (x + 0.098 * k, y + 0.045 * k)], c, 0.0085 * k)
    for q in (-0.052, -0.022):
        art.line([(x + (q + 0.007 * sin(t * 5.4)) * k, y + (0.014 + 0.062 * t) * k) for t in np.linspace(0, 1, 9)], c, 0.0085 * k)
    return art


bowl_mark(BOWL, "2a1f28")


@entry("cook-paper-lantern", "Paper lantern", (18, 4), scale="life", red="A lit red paper lantern with a steaming bowl brushed on the front and a tassel below. The pivot is the ceiling fixing, 0.86 m above the bottom.", white="A round white lantern with indigo bamboo leaves.")
def paper_lantern(state):
    m = Piece(512, ao=0.0)
    red = state == "red"
    fixing(m, 0.29, "2b2530", "c99236")
    lac = lambda s: lay(shade(s.fill("2c2228"), 0.1 * noise(s.w, 30, 1)), "8a6d62", 0.5 * ease(0.4, 0.9, s.n[:, 1]))  # noqa: E731
    if red:
        prof = curve([(0.088, -0.66), (0.15, -0.625), (0.192, -0.555), (0.204, -0.475), (0.192, -0.395), (0.15, -0.325), (0.088, -0.29)], 4)
    else:
        prof = curve([(0.07, -0.665), (0.14, -0.63), (0.195, -0.56), (0.213, -0.475), (0.195, -0.39), (0.14, -0.32), (0.07, -0.285)], 4)
    bamboo = Art(0.34, 0.34, 1200)
    if not red:
        bamboo.line([(0.03, -0.16), (0.045, -0.05), (0.05, 0.05), (0.075, 0.15)], INDIGO, 0.011)
        for x, y, a, L in ((0.046, -0.03, 2.5, 0.1), (0.046, -0.03, 2.95, 0.085), (0.05, 0.04, 0.55, 0.1), (0.05, 0.04, 0.05, 0.085), (0.066, 0.11, 2.65, 0.1), (0.066, 0.11, 3.2, 0.09), (0.036, -0.11, 0.35, 0.09), (0.036, -0.11, -0.2, 0.08)):
            d, n = (cos(a), sin(a)), (-sin(a), cos(a))
            bamboo.poly([(x, y)] + [(x + d[0] * L * t + n[0] * w, y + d[1] * L * t + n[1] * w) for t, w in ((0.3, 0.013), (0.6, 0.011), (1, 0), (0.6, -0.007), (0.3, -0.01))], INDIGO)
    ribs = 13

    def paper(s):
        t = (s.y + 0.475) / 0.2
        c = ramp(np.abs(t), (0, "f0563a" if red else "fff4d8"), (0.55, "d93a27" if red else "f7e3b8"), (1, "a32219" if red else "d9b880"))
        q = (s.y + 0.29) / (0.37 / ribs)
        c = shade(c, 0.12 * np.cos(q * tau) + 0.05 * noise(s.p, (18, 60, 18), 2))
        c = lay(c, "7d1712" if red else "b98f58", 0.6 * ease(0.09, 0.02, np.abs(q - np.round(q))))
        x, y = np.where(s.z > 0, s.a * 0.2, 9), s.y + 0.475
        return BOWL.over(c, x / 1.25, y / 1.25, 0.92) if red else bamboo.over(c, x, y, 0.92)

    m.lathe(prof, 34, paper, mat="glow", shape=lambda a, r, y: (r * (1 + 0.012 * np.cos((y + 0.29) / (0.37 / ribs) * tau)), y), density=1.2)
    for y0, y1, r in ((-0.292, -0.262, prof[-1, 0]), (-0.692, -0.658, prof[0, 0])):
        m.lathe([(0, y0), (r + 0.006, y0), (r + 0.012, y0 + 0.007), (r + 0.012, y1 - 0.007), (r + 0.006, y1), (0, y1)], 26, lac, mat="gloss")
    m.tube(ring_path(0.02, 12, -0.247, 0), 0.0045, brass(), 6, closed=True, mat="brass")
    m.tube([(0, -0.69, 0), (0, -0.735, 0)], 0.005, VERM if red else INDIGO, 6, smooth=False, ends=(False, False))
    m.lathe(curve([(0, -0.765), (0.013, -0.76), (0.017, -0.748), (0.012, -0.735), (0, -0.732)], 2), 12, brass(), mat="brass")
    tone = VERM if red else INDIGO
    m.lathe(curve([(0, -0.862), (0.019, -0.86), (0.0185, -0.81), (0.013, -0.775), (0.009, -0.762)], 2), 18, lambda s: shade(s.fill(tone), 0.28 * np.sin(s.a * 18) + 0.1), shape=lambda a, r, y: (r * (1 + 0.1 * np.cos(9 * a)), y))
    m.socket("light", (0, -0.475, 0))
    return m


@entry("cook-harbour-lamp", "Harbour lamp", (22, 6), "A lit glass jar in a brass cage under a navy enamel hood. The pivot is the ceiling fixing, 0.8 m above the bottom.", scale="life")
def harbour_lamp():
    m = Piece(512, ao=0.05)
    fixing(m, 0.42, "cfa970", BRASS)
    m.T = V(0, -0.06, 0)
    m.tube(ring_path(0.02, 14, -0.375, 0), 0.0058, brass(), 7, closed=True, mat="brass")
    m.lathe(curve([(0.2, -0.522), (0.206, -0.514), (0.19, -0.49), (0.13, -0.462), (0.085, -0.446), (0.07, -0.425), (0.045, -0.404), (0.02, -0.396), (0, -0.395)], 2), 36, enamel(NAVY, seed=3, chips=0.4), mat="gloss")
    m.lathe([(0.075, -0.462), (0.13, -0.48), (0.196, -0.522)], 36, "f7ead0", mat="glow", density=0.4)
    m.lathe([(0.196, -0.526), (0.208, -0.523), (0.211, -0.515), (0.204, -0.508)], 36, brass(), mat="brass")
    m.lathe([(0.078, -0.488), (0.084, -0.484), (0.084, -0.452), (0.078, -0.446)], 24, brass(), mat="brass")
    m.lathe(curve([(0, -0.7), (0.03, -0.697), (0.06, -0.676), (0.076, -0.63), (0.076, -0.55), (0.066, -0.5), (0.062, -0.485)], 2), 24, lambda s: lay(s.fill("e9f0dc"), "ffffff", ease(0.6, 0.9, np.cos(s.a * 3 - 0.5))), mat="glass")
    m.lathe(curve([(0, -0.645), (0.02, -0.638), (0.034, -0.606), (0.028, -0.566), (0.015, -0.54), (0.015, -0.49)], 2), 16, lambda s: ramp(-s.y, (0.5, "d99a3c"), (0.55, "ffe9ae"), (0.64, "fffae4")), mat="glow")
    for i in range(6):
        a = i * tau / 6
        d = V(sin(a), 0, cos(a))
        m.tube([d * r + V(0, y, 0) for r, y in ((0.082, -0.47), (0.088, -0.56), (0.086, -0.645), (0.066, -0.7), (0.03, -0.722), (0.012, -0.726))], 0.0052, brass(), 6, steps=2, ends=(False, False), mat="brass", density=0.8)
    for y, r in ((-0.555, 0.0885), (-0.65, 0.086)):
        m.tube(ring_path(r, 24, y), 0.0052, brass(), 6, closed=True, mat="brass", density=0.8)
    m.lathe(curve([(0, -0.74), (0.009, -0.738), (0.016, -0.727), (0.012, -0.716), (0, -0.712)], 2), 10, brass(), mat="brass")
    m.socket("light", (0, -0.6, 0))
    m.T = V(0, 0, 0)
    return m


# Centrepieces


@entry("cook-bottle-candle", "Bottle candle", (22, 10), "A straw-wrapped wine bottle with a dripping candle in its neck. The flame flickers. Stands on a table.", scale="life")
def bottle_candle():
    m = Piece(512, ao=0.03, floor=True)
    glass = lambda s: lay(ramp(s.y, (0.1, "1f3a24"), (0.2, "2f5a34"), (0.3, "3d7040")), "a9cf9a", 0.55 * ease(0.8, 1, np.cos(s.a - 0.4)) * ease(-0.2, 0.3, noise(s.p, (6, 3, 6), 1)))  # noqa: E731

    def straw(s):
        band = np.sin(s.y * tau / 0.0125 + 0.4 * np.sin(s.a * 11))
        c = ramp(band, (-1, "8d6330"), (0, "c99a50"), (1, "e8c67e"))
        c = lay(c, "a8783c", 0.8 * ease(0.9, 1, np.abs(np.cos(s.a * 5))))
        return shade(c, 0.12 * noise(s.p, (50, 30, 50), 2))

    m.lathe(curve([(0, 0.002), (0.05, 0), (0.066, 0.01), (0.076, 0.04), (0.077, 0.08), (0.069, 0.112), (0.064, 0.118)], 2), 26, straw, mat="matt")
    m.tube(ring_path(0.0665, 22, 0.116), 0.0062, twisted(28, "b98544", 2), 6, closed=True)
    m.lathe(curve([(0.066, 0.108), (0.056, 0.142), (0.032, 0.172), (0.02, 0.198), (0.0175, 0.236), (0.0205, 0.243), (0.0205, 0.256), (0.016, 0.26), (0, 0.26)], 2), 22, glass, mat="gloss")
    for s in (-1, 1):
        m.tube([(s * 0.067, 0.112, 0), (s * 0.07, 0.15, 0), (s * 0.04, 0.186, 0), (s * 0.02, 0.2, 0)], 0.0055, twisted(9, "c99a50", 2), 6)
    wax = lambda s: lay(shade(s.fill("f6ecd2"), 0.03 * noise(s.p, 30, 1)), "ffdf9e", 0.7 * ease(0.33, 0.375, s.y))  # noqa: E731
    m.lathe(curve([(0.0135, 0.255), (0.0145, 0.3), (0.0135, 0.36), (0.0125, 0.37), (0.006, 0.366), (0, 0.364)], 1), 14, wax)
    rng = Random(4)
    for i in range(5):
        a = i * tau / 5 + rng.uniform(-0.2, 0.2)
        d = V(sin(a), 0, cos(a))
        low = rng.uniform(0.17, 0.235)
        pts = [d * 0.0125 + V(0, 0.366, 0), d * 0.0165 + V(0, 0.3, 0), d * 0.0225 + V(0, 0.258, 0), d * (0.0215 if low > 0.2 else 0.034) + V(0, low, 0)]
        m.tube(pts, [0.003, 0.0042, 0.005, 0.0062], wax, 6, steps=2, density=0.7)
    m.tube([(0, 0.362, 0), (0, 0.378, 0)], 0.0016, "3a2a24", 5, smooth=False)
    with m.joint("Flame", (0, 0.374, 0)):
        flame(m, 0.052, 0.0125, n=10, at=(0, 0.372, 0))
    m.clip("Flicker", flicker("Flame", 1.6, 14, 3))
    m.socket("light", (0, 0.395, 0))
    return m


def squeezy(m, at, tone, cap):
    def body(s):
        c = shade(s.fill(tone), 0.04 * noise(s.p, 30, 1))
        return lay(c, tint(tone, 0.5), 0.45 * ease(0.86, 1, np.cos(s.a - 0.5)))

    m.lathe(curve([(0, 0), (0.024, 0), (0.0285, 0.006), (0.0285, 0.07), (0.0265, 0.115), (0.022, 0.13)], 1), 18, body, at=at, mat="gloss")
    m.lathe(curve([(0.024, 0.128), (0.0235, 0.142), (0.014, 0.152), (0.008, 0.17), (0.0035, 0.192), (0, 0.193)], 2), 16, cap, at=at, mat="gloss")


@entry("cook-napkin-holder", "Napkin and sauce caddy", (26, 22), "A chrome napkin rack with squeezy ketchup and mustard bottles on one tray. Stands on a diner table.", scale="life")
def napkin_holder():
    m = Piece(512, ao=0.03, floor=True)
    m.slab((0, 0, 0), (0.29, 0.012, 0.15), chrome(), r=0.03, b=0.004, seg=4, mat="steel")
    arch = [(-0.062, 0), (0.062, 0)] + [(0.062 * cos(a), 0.095 + 0.05 * sin(a)) for a in np.linspace(0, pi, 13)]
    plate = steel("c3ccce")

    def rack(s):
        x, y, f = front(s)
        c = lay(plate(s), "f6faf8", 0.6 * f * ease(0.02, 0.0, np.abs(x + 0.5 * y - 0.045)) + 0.35 * f * ease(0.009, 0.0, np.abs(x + 0.5 * y - 0.012)))
        d = np.hypot(x, y - 0.078)
        c = lay(c, "7c8993", 0.7 * f * ease(0.004, 0.0015, np.abs(d - 0.033)))
        return lay(c, "f6faf8", 0.7 * f * ease(0.004, 0.0015, np.abs(d - 0.0365)))

    for z in (-0.034, 0.025):
        plaque(m, arch, [(0.002, 0), (0, 0.002), (0, 0.007), (0.002, 0.009)], rack, at=(0, 0.01, z), mat="steel")
    for k in range(4):
        m.box((0.002 * (-1) ** k, 0.012, -0.0185 + 0.0117 * k), (0.112 - 0.003 * k, 0.118 + 0.006 * (k % 2), 0.0098), lambda s: shade(s.fill("fbf5e8"), 0.05 * noise(s.w, 30, 2) - 0.08 * (np.abs(s.m[:, 2]) < 0.5)), 0.002)
    squeezy(m, (0.103, 0.011, 0.0), "c62c26", "f6ecd8")
    squeezy(m, (-0.103, 0.011, 0.0), "eeb32c", "f6ecd8")
    return m


@entry("cook-soy-set", "Soy and chopstick tray", (24, 26), "A lacquer tray with a red-capped soy bottle, a cup of chopsticks and a small dish. Stands on a table or bar.", scale="life")
def soy_set():
    m = Piece(512, ao=0.03, floor=True)
    lac = lambda s: lay(lay(shade(s.fill("33222a"), 0.08 * noise(s.w, 14, 1)), VERM, ease(0.0, 0.006, s.p[:, 1] - 0.006) * (s.m[:, 1] < 0.7)), "9a7a6e", 0.5 * ease(0.004, 0.001, s.edge))  # noqa: E731
    m.prism(rounded(0.28, 0.17, 0.028, 4), [(0.006, 0), (0, 0.006), (0, 0.022), (0.004, 0.024), (0.008, 0.02), (0.01, 0.01)], lac, mat="gloss")

    def soy(s):
        c = ramp(s.y, (0, "2a1512"), (0.05, "4a221a"), (0.075, "e4d9c4"), (0.09, "efe6d2"))
        return lay(c, "f7efe0", 0.6 * ease(0.88, 1, np.cos(s.a - 0.5)))

    m.lathe(curve([(0, 0.0), (0.028, 0), (0.034, 0.008), (0.032, 0.045), (0.02, 0.08), (0.0135, 0.098), (0.0135, 0.108)], 2), 20, soy, at=(-0.08, 0.011, 0.0), mat="gloss")
    m.lathe(curve([(0.017, 0.106), (0.018, 0.118), (0.014, 0.13), (0, 0.133)], 1), 16, enamel(VERM, chips=0), at=(-0.08, 0.011, 0.0), mat="gloss")
    m.tube([(-0.068, 0.133, 0), (-0.05, 0.142, 0), (-0.04, 0.136, 0)], [0.0055, 0.0045, 0.0032], enamel(VERM, chips=0), 7, mat="gloss")
    bamboo = lambda s: lay(shade(ramp(s.y, (0, "9a8a3e"), (0.1, "c9b85e")), 0.08 * noise(s.p, (40, 5, 40), 1)), "7d6f30", 0.7 * ease(0.004, 0.0015, np.abs(s.y - 0.05)))  # noqa: E731
    m.lathe([(0, 0), (0.03, 0), (0.0315, 0.003), (0.0315, 0.092), (0.0295, 0.095), (0.027, 0.093), (0.027, 0.05), (0, 0.05)], 20, bamboo, at=(0.03, 0.011, -0.012))
    rng = Random(2)
    for i in range(7):
        a = i * 2.4
        x, z = 0.03 + 0.014 * sin(a), -0.012 + 0.014 * cos(a)
        tip = V(x + 0.028 * sin(a) + rng.uniform(-0.006, 0.006), 0.205 + rng.uniform(-0.012, 0.012), z + 0.026 * cos(a))
        tone = ("a8352a", "3a2a2e", "c79a62")[i % 3]
        m.tube([(x, 0.065, z), tip], [0.003, 0.0044], lambda s, tone=tone: lay(shade(s.fill(tone), 0.08 * noise(s.p, 30, 2)), "e9c46a", ease(0.8, 0.82, s.v) * ease(0.9, 0.88, s.v)), 6, smooth=False, density=0.8)
    m.lathe(curve([(0, 0), (0.018, 0), (0.028, 0.006), (0.0345, 0.018), (0.032, 0.0185), (0.024, 0.0105), (0, 0.009)], 2), 22, lambda s: lay(china("e8efe6")(s), "2f5f8a", ease(0.0305, 0.032, s.r) + 0.0), at=(0.092, 0.011, 0.03), mat="gloss")
    m.lathe([(0.021, 0.0125), (0, 0.013)], 18, "3a1a14", at=(0.092, 0.011, 0.03), mat="gloss")
    return m


def daisy(m, at, up, r=0.024, petals="fbf6e8", eye="efb02e", n=12):
    """A round flower facing along up."""
    up = unit(V(*up))
    side = unit(np.cross(up, V(0.3, 0.2, 1)))
    R = np.column_stack((side, up, np.cross(side, up)))

    def paint(s):
        q = np.abs(np.sin(s.a * n / 2))
        c = lay(s.fill(petals), tint(petals, -0.28), 0.8 * ease(0.35, 0.05, q) * ease(0.2, 0.5, s.r / r))
        return lay(c, eye, 0.5 * ease(0.42, 0.28, s.r / r))

    m.lathe([(r, 0.0), (0, 0.004)], n * 2, paint, at=at, R=R, mat="leaf", shape=lambda a, q, y: (q * (1 - 0.2 * (np.abs(np.sin(a * n / 2)) < 0.3) * (q > r * 0.8)), y))
    m.lathe([(r * 0.36, 0.002), (r * 0.28, 0.008), (0, 0.0105)], 8, eye, at=at, R=R)


@entry("cook-flower-jug", "Flower jug", (22, 14), "A blue banded jug of daisies and lavender. Stands on a table or windowsill.", scale="life")
def flower_jug():
    m = Piece(512, ao=0.03, floor=True)
    glaze = china()

    def bands(s):
        c = glaze(s)
        for y, w in ((0.02, 0.004), (0.036, 0.008), (0.054, 0.004), (0.118, 0.003)):
            c = lay(c, SEA, 0.95 * ease(w + 0.0012, w - 0.0004, np.abs(s.y - y + 0.0012 * np.sin(s.a * 3))))
        return c

    m.lathe(
        np.vstack(([(0, 0), (0.038, 0)], curve([(0.044, 0.006), (0.056, 0.036), (0.056, 0.064), (0.044, 0.094), (0.036, 0.112), (0.041, 0.13)], 2), [(0.037, 0.131), (0.031, 0.105), (0, 0.1)])),
        23,
        bands,
        mat="gloss",
        shape=lambda a, r, y: (r * (1 + 0.24 * np.clip(np.cos(a - pi / 2), 0, 1) ** 8 * ease(0.108, 0.13, y)), y),
    )
    m.tube([(-0.036, 0.116, 0), (-0.066, 0.116, 0), (-0.082, 0.09, 0), (-0.074, 0.056, 0), (-0.054, 0.042, 0)], [0.0075, 0.0085, 0.008, 0.007, 0.0075], glaze, 8, mat="gloss")
    rng = Random(6)
    for i in range(9):
        a, k = i * 2.4 + 0.4, 0.35 + 0.65 * (i / 8) ** 0.7
        d = V(sin(a), 0, cos(a))
        top = d * 0.085 * k + V(0, 0.262 - 0.06 * k * k + rng.uniform(-0.012, 0.012), 0)
        m.tube([d * 0.014 + V(0, 0.1, 0), d * 0.045 * k + V(0, 0.19, 0), top], [0.0026, 0.0022, 0.0022], "6a8f3a", 4, steps=1, density=0.5)
        daisy(m, top, d * 0.75 * k + V(0, 0.9, 0.25), rng.uniform(0.023, 0.03), "fbf6e8" if i % 3 else "f3c9c0")
    for i in range(6):
        a = i * 1.05 + 0.2
        d = V(sin(a), 0, cos(a))
        lean = 0.075 + 0.02 * (i % 2)
        root, tip = d * 0.012 + V(0, 0.1, 0), d * lean + V(0, 0.255 + 0.02 * (i % 3), 0)
        m.tube([root, (root + tip) / 2 + V(0, 0.01, 0), tip], 0.002, "7f9a5a", 4, steps=1, density=0.5)
        m.tube([tip - d * 0.012 - V(0, 0.035, 0), tip, tip + d * 0.01 + V(0, 0.032, 0)], [0.004, 0.0085, 0.0035], lambda s: ramp(noise(s.p, (150, 80, 150), 1, 1), (-0.8, "5f4d94"), (-0.1, "8170b6"), (0.7, "b3a4dd")), 6, steps=2)
    for i in range(7):
        a = i * tau / 7 + 0.25
        leaf(m, 0.075, 0.026, leafy("4d7a34", "7aa04a", "b9d084", 0.075, 0.026, 3), curl=0.35, rows=4, cols=2, at=(0.018 * sin(a), 0.125, 0.018 * cos(a)), R=spin(np.degrees(a), -38 + 14 * (i % 2)))
    return m


def menu_art():
    a = Art(0.17, 0.24, 1700)
    a.rect(0, 0, 0.17, 0.24, "f7ecd2").rect(0, 0, 0.158, 0.228, "b7323a", 0.006).rect(0, 0, 0.152, 0.222, "f7ecd2", 0.005)
    a.text("MENU", 0, 0.083, 0.024, "7a2a24", bold=1.7)
    bowl_mark(a, "c1693f", 0.42, 0, 0.034)
    a.line([(-0.05, -0.006), (0.05, -0.006)], "c9a15a", 0.0016)
    rng = Random(3)
    for i in range(6):
        y = -0.022 - 0.0145 * i
        a.line([(-0.06, y), (-0.06 + rng.uniform(0.05, 0.075), y)], "6b5546", 0.0036).line([(0.045, y), (0.06, y)], "b7323a", 0.0036)
    return a


MENU = menu_art()


@entry("cook-menu-card", "Menu card", (24, 14), "A printed menu standing in an oak block, readable from both sides. Stands on a table or counter.", scale="life")
def menu_card():
    m = Piece(512, ao=0.03, floor=True)
    m.slab((0, 0, 0), (0.15, 0.03, 0.062), timber("c98648", seed=3), r=0.012, b=0.005, soft=2, seg=3)
    with m.at((0, 0.018, 0), spin(pitch=-7)):
        for s in (1, -1):
            with m.at((0, 0, 0), spin(0 if s > 0 else 180)):
                P = np.array([[(x, y, 0.0022 + 0.003 * (x / 0.085) ** 2 * (y / 0.24)) for x in np.linspace(-0.085, 0.085, 5)] for y in np.linspace(0, 0.24, 5)])
                m.grid(P, lambda q: MENU.over(q.fill("f7ecd2"), q.p[:, 0], q.p[:, 1] - 0.12), density=2.2, crease=80)
    return m


# Wall pieces


def hills_art(w=0.52, h=0.37):
    a = Art(w, h, 1300)
    for k in range(24):
        a.rect(0, h / 2 - (k + 0.5) * h / 24, w, h / 24 + 0.002, ramp(np.array([k / 23]), (0, "8fc0c9"), (0.4, "f3dfa8"), (0.75, "f7c980"))[0])
    a.oval(0.13, 0.085, 0.034, 0.034, "fff2c4")
    x = np.linspace(-w / 2, w / 2, 40)
    for base, amp, f, ph, c in ((0.02, 0.022, 9, 0.4, "a9b98a"), (-0.02, 0.026, 11, 2.0, "93a35c"), (-0.07, 0.03, 8, 4.2, "7d8f42")):
        a.poly([(-w / 2, -h / 2), *[(q, base + amp * np.sin(f * q + ph)) for q in x], (w / 2, -h / 2)], c)
    for q in np.linspace(-0.4, 0.4, 15):
        a.line([(q * 0.35, -0.06), (q * 1.1, -h / 2)], "5f7234", 0.0045)
    a.poly([(-0.155, -0.032), (-0.085, -0.032), (-0.085, 0.002), (-0.155, 0.002)], "f0d9a8").poly([(-0.163, 0), (-0.12, 0.026), (-0.077, 0)], "bf5a34")
    a.rect(-0.12, -0.02, 0.012, 0.022, "6b4028").rect(-0.142, -0.008, 0.009, 0.01, "6f8f9a").rect(-0.098, -0.008, 0.009, 0.01, "6f8f9a")
    for q, y, k in ((-0.2, -0.03, 1.0), (-0.055, -0.035, 0.85), (-0.03, -0.045, 1.1), (0.16, -0.05, 1.25), (0.195, -0.055, 1.0)):
        a.rect(q, y + 0.004, 0.005, 0.02, "5a3a24").oval(q, y + 0.045 * k, 0.0125 * k, 0.042 * k, "3f5a2c").oval(q - 0.003, y + 0.05 * k, 0.006 * k, 0.03 * k, "5a7a3a")
    return a


def burger_art(w=0.52, h=0.37):
    a = Art(w, h, 1300)
    a.rect(0, 0, w, h, "3f9f9c")
    for k in range(20):
        t0, t1 = k * tau / 20, (k + 0.5) * tau / 20
        a.poly([(0, 0.03), (0.6 * cos(t0), 0.03 + 0.6 * sin(t0)), (0.6 * cos(t1), 0.03 + 0.6 * sin(t1))], "f3e3c0")
    a.oval(0, 0.03, 0.142, 0.142, "b7323a").oval(0, 0.03, 0.134, 0.134, "f7ecd2")
    a.poly([(0.1 * cos(t), 0.043 + 0.072 * sin(t)) for t in np.linspace(0, pi, 24)], "d98a3a").poly([(0.088 * cos(t) - 0.004, 0.052 + 0.056 * sin(t)) for t in np.linspace(0.5, 2.2, 20)] + [(-0.03, 0.09), (0.05, 0.088)], "eaa95a")
    for x, y in ((-0.05, 0.085), (-0.018, 0.1), (0.018, 0.098), (0.05, 0.082), (-0.03, 0.068), (0.004, 0.077), (0.034, 0.064)):
        a.oval(x, y, 0.0058, 0.0036, "fbeccb")
    a.poly([(-0.108, 0.03), *[(q, 0.022 + 0.01 * np.sin(q * 150)) for q in np.linspace(-0.108, 0.108, 40)], (0.108, 0.045), (-0.108, 0.045)], "7fb53b")
    a.rect(0, 0.006, 0.2, 0.026, "6b3a22", 0.012)
    a.poly([(-0.1, 0.019), (0.1, 0.019), (0.07, -0.004), (0.045, 0.012), (-0.02, 0.012), (-0.045, -0.006), (-0.07, 0.012)], "f3b93a")
    a.rect(0, 0.024, 0.19, 0.008, "d8402e", 0.004)
    a.poly([(-0.1, -0.01), (0.1, -0.01), *[(0.1 - 0.02 + 0.02 * cos(t), -0.028 + 0.02 * sin(t)) for t in np.linspace(0, -pi / 2, 6)], *[(-0.08 - 0.02 * sin(t), -0.028 - 0.02 * cos(t)) for t in np.linspace(0, pi / 2, 6)]], "d98a3a")
    a.rect(0, -0.142, 0.4, 0.062, "b7323a", 0.012).text("BURGERS", 0, -0.142, 0.036, "f7ecd2", bold=1.9)
    return a


def wave_art(w=0.52, h=0.37):
    a = Art(w, h, 1300)
    a.rect(0, 0, w, h, "f3e3c0").oval(0.1, 0.06, 0.078, 0.078, "c8402f")
    for y, c in ((0.075, "e3cda0"), (0.05, "ead8b0"), (0.035, "e3cda0")):
        a.line([(-0.26, y), (0.0, y + 0.004)], c, 0.007)
    for x, y, k in ((-0.15, 0.12, 1.0), (-0.09, 0.1, 0.75)):
        a.line([(x - 0.03 * k, y + 0.012 * k), (x - 0.012 * k, y + 0.014 * k), (x, y), (x + 0.012 * k, y + 0.014 * k), (x + 0.03 * k, y + 0.012 * k)], "2f3f6b", 0.005)
    r = 0.058
    for row in range(8):
        y = 0.012 - row * 0.032
        for i in range(-6, 7):
            x = i * r * 1.72 + (row % 2) * r * 0.86
            lift = 0.062 * np.exp(-(((x + 0.13) / 0.1) ** 2)) * (1 - row / 7.5)
            for q, c in ((1, "f6ecd2"), (0.9, "2f3f6b"), (0.7, "f6ecd2"), (0.6, "3f5f95"), (0.4, "f6ecd2"), (0.3, "2f3f6b")):
                a.oval(x, y + lift, r * q, r * q, c)
    return a


def boat_art(w=0.52, h=0.37):
    a = Art(w, h, 1300)
    for k in range(20):
        a.rect(0, h / 2 - (k + 0.5) * h / 20, w, h / 20 + 0.002, ramp(np.array([k / 19]), (0, "7db8d6"), (0.6, "d9ecec"), (1, "f7e8c8"))[0])
    for x, y, k in ((-0.12, 0.11, 1.0), (0.05, 0.135, 0.7), (0.19, 0.09, 0.85)):
        for dx, r in ((-0.03, 0.017), (-0.008, 0.026), (0.02, 0.021), (0.042, 0.013)):
            a.oval(x + dx * k, y, r * k * 1.25, r * k * 0.85, "fffaf0")
    a.rect(0, -0.115, w, 0.15, "3a7fa3")
    rng = Random(5)
    for i in range(34):
        x, y = rng.uniform(-0.26, 0.26), rng.uniform(-0.18, -0.05)
        a.line([(x, y), (x + 0.018, y + 0.004), (x + 0.036, y)], ("8fc4d4", "2f6c90")[i % 2], 0.004)
    a.poly([(0.09, -0.05), (0.12, -0.02), (0.17, -0.012), (0.23, -0.03), (0.27, -0.022), (0.27, -0.075), (0.08, -0.075)], "8f7f6a").poly([(0.1, -0.048), (0.13, -0.022), (0.17, -0.014), (0.2, -0.024), (0.17, -0.034)], "7f9a4a")
    for k in range(5):
        y0, y1 = -0.018 + k * 0.024, 0.006 + k * 0.024
        w0, w1 = 0.024 - 0.0022 * k, 0.024 - 0.0022 * (k + 1)
        a.poly([(0.17 - w0, y0), (0.17 + w0, y0), (0.17 + w1, y1), (0.17 - w1, y1)], "c8402f" if k % 2 else "fbf4e4")
    a.rect(0.17, 0.108, 0.034, 0.006, "3a3640").rect(0.17, 0.122, 0.02, 0.022, "ffd86a").poly([(0.154, 0.133), (0.186, 0.133), (0.17, 0.152)], "3a3640")
    a.poly([(-0.17, -0.055), (-0.03, -0.055), (-0.05, -0.09), (-0.15, -0.09)], "b7323a").rect(-0.1, -0.058, 0.146, 0.009, "fbf4e4", 0.003)
    a.line([(-0.1, -0.055), (-0.1, 0.085)], "6b4028", 0.0055).poly([(-0.094, 0.08), (-0.094, -0.043), (-0.03, -0.043)], "fbf4e4").poly([(-0.106, 0.066), (-0.106, -0.043), (-0.158, -0.043)], "f0d9a0")
    a.poly([(-0.1, 0.085), (-0.1, 0.1), (-0.075, 0.092)], "c8402f")
    return a


PICTURES = {
    "hills": (hills_art, "6b4028", "f3e6c8"),
    "burger": (burger_art, "b7323a", "f7ecd2"),
    "wave": (wave_art, "4a2c22", "efe2c2"),
    "boat": (boat_art, "e9dfc8", "fbf6ea"),
}


@entry(
    "cook-wall-picture",
    "Framed picture",
    (16, 6),
    scale="life",
    hills="Cypress hills and a farmhouse in a dark wood frame. The back sits against the wall.",
    burger="A sunburst burger poster in a cherry frame.",
    wave="A red sun over layered waves in a walnut frame.",
    boat="A sailing boat and lighthouse in a worn white frame.",
)
def wall_picture(state):
    draw, tone, mount = PICTURES[state]
    art = draw()
    m = Piece(1024, ao=0.04)
    frame = enamel(tone, under="b98d5c", chips=0.9, seed=2) if state in ("burger", "boat") else timber(tone, seed=3, worn=0.8)
    up = enamel(tone, under="b98d5c", chips=0.9, seed=4) if state in ("burger", "boat") else timber(tone, along="y", seed=5, worn=0.8)
    W, H, b = 0.66, 0.51, 0.052
    for s in (-1, 1):
        m.box((0, s * (H - b) / 2 - b / 2, 0.02), (W, b, 0.04), frame, 0.008)
        m.box((s * (W - b) / 2, -(H - 2 * b) / 2 - 0.004, 0.0185), (b, H - 2 * b + 0.008, 0.037), up, 0.008)
    for z, w, h, paint, k in ((0.014, W - 2 * b + 0.01, H - 2 * b + 0.01, lambda s: shade(s.fill(mount), 0.03 * noise(s.w, 40, 1)), 0.6),):
        m.grid(np.array([[(x, y, z) for x in (-w / 2, w / 2)] for y in (-h / 2, h / 2)]), paint, density=k)
    w, h = art.w, art.h
    w2, h2 = 0.5, 0.356
    m.grid(np.array([[(x, y, 0.0155) for x in (-w2 / 2, w2 / 2)] for y in (-h2 / 2, h2 / 2)]), lambda s: shade(art.over(s.fill("ffffff"), s.p[:, 0] * w / w2, s.p[:, 1] * h / h2), 0.025 * noise(s.p, 90, 3) + 0.03 * noise(s.p, 9, 4)), density=2.0)
    m.grid(np.array([[(x, y, 0.0) for x in (W / 2 - 0.01, -W / 2 + 0.01)] for y in (-H / 2 + 0.01, H / 2 - 0.01)]), "9a7a52", density=0.3)
    return m


def bent(points, r, steps=3):
    """A closed path with its corners rounded, the way glass tube is bent."""
    p = np.asarray(points, float)
    out = []
    for a, b, c in zip(np.roll(p, 1, 0), p, np.roll(p, -1, 0)):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if (u @ v) / (lu * lv) < -0.9:
            out.append(b)
            continue
        k0, k1 = min(r, lu * 0.45) / lu, min(r, lv * 0.45) / lv
        for t in np.linspace(0, 1, steps + 1):
            out.append((1 - t) ** 2 * (b + u * k0) + 2 * t * (1 - t) * b + t * t * (b + v * k1))
    return np.array(out)


def sign_lines(kind):
    """Tube paths as (points, colour, closed)."""
    t = np.linspace
    if kind == "burger":
        return [
            ([(-0.2, 0.03), *[(0.2 * cos(a), 0.045 + 0.13 * sin(a)) for a in t(pi, 0, 13)], (0.2, 0.03)], "ff9a2e", True),
            ([(q, -0.008 + 0.014 * sin(q * 62)) for q in t(-0.215, 0.215, 33)], "6fdc4a", False),
            ([(-0.2, -0.055), (0.2, -0.055)], "ff4a3a", False),
            ([(-0.195, -0.095), (0.195, -0.095), (0.185, -0.14), (0.15, -0.155), (-0.15, -0.155), (-0.185, -0.14)], "ff9a2e", True),
            *[([(x - 0.012, y), (x + 0.012, y + 0.006)], "fff0c0", False) for x, y in ((-0.085, 0.1), (-0.015, 0.128), (0.065, 0.116), (0.02, 0.078))],
        ]
    if kind == "pizza":
        return [
            ([(0.19 * sin(a) * 1.05, 0.02 + 0.13 * cos(a)) for a in t(-1.25, 1.25, 11)], "ff9a2e", False),
            ([(-0.17, 0.045), (0.0, -0.2), (0.17, 0.045), (0.09, 0.078), (0, 0.09), (-0.09, 0.078)], "ffd24a", True),
            *[([(x + r * sin(a), y + r * cos(a)) for a in t(0, tau, 11)[:-1]], "ff4a3a", True) for x, y, r in ((-0.062, 0.022, 0.03), (0.065, 0.026, 0.027), (0.006, -0.07, 0.028))],
            ([(0.0, 0.04), (0.026, 0.024), (0.02, -0.004), (-0.004, 0.012)], "6fdc4a", True),
        ]
    if kind == "noodles":
        return [
            ([(-0.2, 0.0), *[(0.19 * cos(a), -0.005 + 0.15 * sin(a)) for a in t(pi, tau, 21)[1:-1]], (0.2, 0.0)], "ff4a3a", True),
            ([(-0.07, -0.175), (0.07, -0.175)], "ff4a3a", False),
            ([(-0.15, 0.03), (-0.12, 0.055), (-0.085, 0.03), (-0.05, 0.055), (-0.015, 0.03), (0.02, 0.055), (0.055, 0.03)], "ffd24a", False),
            ([(0.03, 0.03), (0.2, 0.19)], "4fd8e8", False),
            ([(0.09, 0.03), (0.225, 0.155)], "4fd8e8", False),
            *[([(x + 0.014 * sin(q * 5.5), 0.09 + 0.095 * q) for q in t(0, 1, 9)], "ffc8b8", False) for x in (-0.12, -0.05)],
        ]
    return [
        ([(-0.13, 0.0), (-0.07, 0.07), (0.02, 0.1), (0.12, 0.07), (0.19, 0.0), (0.12, -0.075), (0.02, -0.1), (-0.07, -0.07)], "4fd8e8", True),
        ([(-0.12, 0.0), (-0.21, 0.085), (-0.19, 0.0), (-0.21, -0.085)], "4fd8e8", True),
        ([(0.07, 0.065), (0.045, 0.0), (0.07, -0.068)], "ffd24a", False),
        ([(0.118 + 0.0165 * sin(a), 0.022 + 0.0165 * cos(a)) for a in t(0, tau, 11)[:-1]], "fff0c0", True),
        *[([(x - 0.012, 0.03), (x, 0.0), (x - 0.012, -0.03)], "ff7a5a", False) for x in (-0.005, -0.05)],
        *[([(x + r * sin(a), y + r * cos(a)) for a in t(0, tau, 9)[:-1]], "ffc8b8", True) for x, y, r in ((0.215, 0.078, 0.021), (0.228, 0.142, 0.017))],
    ]


@entry("cook-glow-sign", "Glowing tube sign", (14, 4), scale="life", burger="A burger in glowing glass tube on a dark panel, 0.6 m wide. The back sits against the wall.", pizza="A pizza slice in yellow, orange and red.", noodles="A steaming noodle bowl with chopsticks.", fish="A fish blowing bubbles.")
def glow_sign(state):
    from shapely import LineString, MultiLineString, distance, points

    m = Piece(512, ao=0.0)
    lines = sign_lines(state)
    smooth = []
    for pts, c, closed in lines:
        p = np.array([(x, y, 0) for x, y in pts], float)
        if state == "burger" and closed or state == "pizza" and c == "ffd24a" or state == "noodles" and closed:
            q = bent(p, 0.03)
        elif closed:
            q = catmull(np.vstack((p[-1:], p, p[:2])), 3)[3:-3][: len(p) * 3]
        else:
            q = catmull(p, 3) if len(p) > 2 else p
        smooth.append((q, c, closed))
    sets = {}
    for q, c, closed in smooth:
        sets.setdefault(c, []).append(LineString(np.vstack((q, q[:1]))[:, :2] if closed else q[:, :2]))
    o = rounded(0.6, 0.52, 0.06, 6)
    board = enamel("27313f", lit="4d6076", worn=0.6, chips=0, seed=1)

    def panel(s):
        c = board(s)
        x, y, face = front(s)
        for tone_, group in sets.items():
            d = distance(points(x, y), MultiLineString(group))
            c = lay(c, tone_, face * (0.6 * np.exp(-((d / 0.016) ** 2)) + 0.26 * np.exp(-d / 0.05)))
        return c

    plaque(m, o, [(0.006, 0), (0, 0.005), (0, 0.02), (0.006, 0.026)], panel, density=1.0)
    for s in (-1, 1):
        for t in (-1, 1):
            m.lathe([(0.011, 0), (0.0105, 0.006), (0.005, 0.009), (0, 0.009)], 10, chrome(), at=(s * 0.26, t * 0.22, 0.026), R=STAND, mat="steel")
    for q, c, closed in smooth:
        core = tint(c, 0.0)
        path = q + V(0, 0, 0.044)
        m.tube(path, 0.0088, lambda s, core=core: lay(s.fill(core), "fffdf0", 0.55 * ease(0.1, 0.95, s.n[:, 2])), 7 if len(q) > 3 else 6, closed=closed, smooth=False, mat="glow", density=0.6)
    seen = set()
    for q, c, closed in smooth:
        for k in (0, len(q) // 2) if closed else (0, len(q) - 1):
            at = q[k]
            key = tuple(np.round(at[:2], 2))
            if key in seen:
                continue
            seen.add(key)
            m.tube([(at[0], at[1], 0.024), (at[0], at[1], 0.042)], 0.0058, iron(), 6, smooth=False, ends=(False, False), density=0.4)
    return m


@entry("cook-hanging-string", "Hanging string", (18, 4), scale="life", garlic="A plait of ten garlic bulbs, 0.62 m long. The pivot is the hook on the wall.", chilli="A thick string of dried red chillies.", onion="Seven golden onions on a plaited string.")
def hanging_string(state):
    m = Piece(512, ao=0.05)
    m.tube([(0, -0.012, 0.0), (0, -0.012, 0.03), (0, 0.004, 0.046), (0, 0.02, 0.04)], 0.0052, iron(lit="8d8798"), 7)
    m.lathe([(0.018, 0), (0.016, 0.005), (0, 0.006)], 12, iron(), at=(0, -0.012, 0), R=STAND)
    rng = Random(8)
    z = 0.052
    m.tube([(0.018 * sin(a), -0.03 + 0.024 * cos(a), 0.036) for a in np.linspace(0, tau, 13)[:-1]], 0.0052, twisted(9, "c99a50", 2), 6, closed=True)
    if state == "chilli":
        m.tube([(0, -0.05, z - 0.01), (0, -0.56, z)], 0.007, twisted(22, "a9783c", 2), 5, smooth=False)
        kinds = []
        for k, (c, d) in enumerate((("b3201b", "7a1216"), ("c62f20", "8f1a18"), ("a01a1c", "6b1014"))):
            p = m.part()
            bend = (0.012, -0.014, 0.02)[k]
            p.tube(
                [(0, 0, 0), (bend * 0.6, -0.045, 0.006), (bend * 1.5, -0.095, 0.0), (bend * 2.4, -0.135, -0.004)],
                [0.0115, 0.0135, 0.009, 0.0025],
                lambda s, c=c, d=d: lay(lay(s.fill(c), d, 0.6 * ease(0.2, 0.8, noise(s.p, (60, 14, 60), 1))), "f08a70", 0.45 * ease(0.6, 1, np.cos(s.u * tau - 1))),
                5,
                steps=1,
                ends=(False, True),
                mat="gloss",
            )
            p.lathe([(0.012, -0.002), (0.0095, 0.008), (0.003, 0.026)], 5, "7a8a3c")
            kinds.append(p)
        for i in range(30):
            y = -0.055 - 0.445 * (i / 29) ** 1.02
            a = i * 2.39996
            out = 40 + rng.uniform(-10, 14)
            m.place(kinds[i % 3], (0.012 * sin(a), y, z + 0.012 * cos(a)), spin(np.degrees(a)) @ spin(pitch=-out) @ spin(rng.uniform(0, 360)), rng.uniform(0.9, 1.12))
        return m
    count = 10 if state == "garlic" else 7
    m.tube([(0.006 * sin(t * 9), -0.045 - 0.54 * t, z - 0.018) for t in np.linspace(0, 1, 10)], [0.012, 0.014, 0.012, 0.01], twisted(15, "d9c08a" if state == "garlic" else "c69a55", 3), 7, steps=1)
    p = m.part()
    if state == "garlic":

        def skin(s):
            c = ramp(s.y, (-0.045, "e6d6c4"), (0, "fbf3e6"), (0.04, "e9d8b8"))
            c = lay(c, "b98aa0", 0.4 * ease(0.6, 1, np.sin(s.a * 16 + 2 * noise(s.p, 14, 1))) * ease(-0.2, 0.6, noise(s.p, 16, 3)))
            return c

        p.lathe(curve([(0, -0.046), (0.02, -0.046), (0.042, -0.026), (0.046, -0.004), (0.034, 0.02), (0.014, 0.036), (0.008, 0.056), (0.009, 0.07)], 1), 14, skin, shape=lambda a, r, y: (r * (1 + 0.07 * (np.abs(np.cos(4 * a)) - 0.6) * ease(0.03, -0.01, y)), y))
    else:

        def skin(s):
            c = ramp(s.y, (-0.05, "9a5a22"), (0, "cf8a38"), (0.04, "e3ad5c"))
            c = shade(c, 0.07 * np.sin(s.a * 26 + noise(s.p, 14, 2)))
            c = lay(c, "f3cf8c", 0.4 * ease(0.8, 1, np.sin(s.a * 9 + noise(s.p, 8, 5))))
            return lay(c, "7a4a20", 0.5 * ease(0.02, 0.008, s.r) * (s.y < 0))

        p.lathe(curve([(0, -0.056), (0.022, -0.054), (0.05, -0.028), (0.056, 0.0), (0.042, 0.03), (0.018, 0.044), (0.01, 0.062), (0.011, 0.076)], 1), 15, skin, mat="gloss")
    for i in range(count):
        t = i / (count - 1)
        side = (-1) ** i
        last = i == count - 1
        y = -0.115 - (0.435 if state == "garlic" else 0.43) * t
        x = 0 if last else side * (0.04 if state == "garlic" else 0.05)
        m.place(p, (x, y, z + (0.012 if i % 2 else 0.0) + 0.006), spin(rng.uniform(0, 360)) if last else rot(side * 38, V(0, 0, 1)) @ spin(rng.uniform(0, 360)), rng.uniform(0.92, 1.08))
    return m


def vine_leaf(m, k=0.05):
    """A five-lobed vine leaf, stalk at the origin, growing along +Z."""
    n = 30
    a = np.linspace(-pi, pi, n + 1)
    r = k * (0.62 + 0.3 * np.abs(np.cos(2.5 * a)) ** 0.8 + 0.12 * np.cos(a)) * (1 - 0.5 * np.exp(-(((np.abs(a) - pi) / 0.3) ** 2)))
    q = np.array([0.0, 0.55, 1.0])[:, None]
    P = np.stack((q * r * np.sin(a), 0.14 * k * (q * np.cos(2.5 * a) * 0.5 - 1.1 * q**2), q * r * np.cos(a) + 0.42 * k), -1)
    P[:, -1] = P[:, 0]

    def paint(s):
        x, z = s.p[:, 0], s.p[:, 2] - 0.42 * k
        t, d = np.arctan2(x, z), np.hypot(x, z)
        c = lay(s.fill("6f9a3c"), "456f28", 0.7 * ease(0.4, 1, d / k))
        c = shade(c, 0.1 * noise(s.p, 60, 1))
        v = np.abs(((t * 2.5 / pi + 0.5) % 1) - 0.5)
        c = lay(c, "b9d27a", 0.8 * ease(0.06, 0.02, v * d / k) * ease(1.0, 0.7, d / k))
        return lay(c, "c98a3a", 0.35 * ease(0.8, 1.05, d / k) * ease(0, 0.6, noise(s.p, 30, 4)))

    m.grid(P, paint, planar=True, mat="leaf", crease=80)


def grapes(m, tone=("4a2f5f", "7a4f8f", "b99acb"), rows=(5, 5, 4, 3, 1), r=0.0155):
    p = m.part()
    p.lathe([(0, -1.0 * r), (0.72 * r, -0.7 * r), (r, 0.0), (0.72 * r, 0.7 * r), (0, r)], 8, lambda s: lay(ramp(s.n[:, 1], (-1, tone[0]), (0.2, tone[1]), (1, tone[2])), tone[2], 0.3 * ease(0.2, 0.7, noise(s.p, 60, 1))))
    y = 0.0
    for j, k in enumerate(rows):
        R = (k > 1) * r * (0.62 + 0.26 * k)
        for i in range(k):
            a = i * tau / k + j * 0.7
            m.place(p, (R * sin(a), y, R * cos(a)))
        y -= 1.55 * r


@entry("cook-vine-garland", "Vine garland", (12, 8), "A metre of grape vine with leaves, tendrils and three bunches of grapes. Both ends meet the next length at the same height. The pivot is level with the ends.", scale="life")
def vine_garland():
    m = Piece(512, ao=0.05)
    sag = lambda x: -0.075 * (0.5 + 0.5 * np.cos(tau * x))  # noqa: E731
    x = np.linspace(-0.5, 0.5, 17)
    bark = lambda s: shade(ramp(np.sin((s.v * 9 + s.u) * tau), (-1, "5a3c22"), (1, "94693c")), 0.15 * noise(s.p, 50, 1))  # noqa: E731
    m.tube([(q, sag(q) + 0.012 * np.sin(tau * q * 3), 0.03 + 0.01 * np.cos(tau * q * 2)) for q in x], 0.0105, bark, 7, steps=1, ends=(False, False))
    m.tube([(q, sag(q) - 0.012 * np.sin(tau * q * 3) + 0.004, 0.03 - 0.012 * np.cos(tau * q * 2)) for q in x], 0.0068, bark, 6, steps=1, ends=(False, False))
    p, q_ = m.part(), m.part()
    vine_leaf(p, 0.068)
    vine_leaf(q_, 0.054)
    rng = Random(12)
    for i in range(30):
        u = -0.48 + 0.96 * i / 29
        y = sag(u) + rng.uniform(-0.03, 0.04)
        yaw, drop = rng.uniform(-65, 65), rng.uniform(28, 88)
        m.place(p if i % 3 else q_, (u, y, 0.035 + rng.uniform(0, 0.02)), spin(yaw) @ spin(pitch=drop) @ spin(roll=rng.uniform(-25, 25)), rng.uniform(0.85, 1.1), tint=np.full(3, 255 * rng.uniform(0.86, 1)))
    for u in (-0.27, 0.05, 0.33):
        with m.at((u, sag(u) - 0.062, 0.05)):
            m.tube([(0, 0.06, -0.01), (0, 0.02, 0)], 0.0035, "7a8a3c", 5, smooth=False)
            grapes(m)
    for u in (-0.4, -0.1, 0.2, 0.44):
        t = np.linspace(0, 1, 12)
        m.tube([(u + 0.014 * (1 - k) * sin(k * 15), sag(u) - 0.02 - 0.085 * k, 0.045 + 0.014 * (1 - k) * cos(k * 15)) for k in t], [0.0024, 0.0014], "86a34a", 4, smooth=False, density=0.5)
    return m


@entry("cook-noren", "Noren curtain", (16, 4), "An indigo split curtain with a white noodle bowl, hung on a walnut rod 1 m wide. The pivot is the middle of the rod. Hang it in a doorway or against a wall.", scale="life")
def noren():
    m = Piece(1024, ao=0.05)
    m.tube([(-0.5, 0, 0), (0.5, 0, 0)], 0.0145, timber("6a3b28", seed=3, lit="a56c48"), 12, smooth=False)
    for s in (-1, 1):
        m.lathe(curve([(0.0145, 0), (0.021, 0.004), (0.022, 0.018), (0.012, 0.026), (0, 0.028)], 2), 12, brass(), at=(s * 0.478, 0, 0), R=spin(roll=-90 * s), mat="brass")
    big = bowl_mark(Art(0.62, 0.5, 900), "f0e8d4", 2.35, 0, -0.02)

    def cloth(s):
        c = shade(s.fill(INDIGO), 0.08 * noise(s.p, 9, 1) + 0.04 * noise(s.p, 90, 2))
        c = shade(c, -0.12 * ease(0.2, 0.9, noise(s.p, (26, 2, 9), 4)))
        c = big.over(c, s.p[:, 0], s.p[:, 1] + 0.31, 0.96)
        c = lay(c, "f0e8d4", 0.85 * ease(0.0045, 0.0025, np.abs(s.p[:, 1] + 0.535)) + 0.7 * ease(0.003, 0.0015, np.abs(s.p[:, 1] + 0.055)))
        return c

    w = 0.312
    for k in (-1, 0, 1):
        u = np.linspace(-w / 2, w / 2, 9)
        rows = []
        for t in np.linspace(1, 0, 9):
            y = -0.03 - 0.53 * t
            z = 0.018 * t * np.sin(u * 23 + k * 2.1) + 0.01 * t * np.sin(u * 9 + k)
            rows.append(np.column_stack((k * 0.318 + u * (1 - 0.02 * t), np.full(9, y) + 0.003 * np.sin(u * 20 + k), z)))
        m.grid(np.array(rows), cloth, mat="leaf", crease=80)
        for j in (-1, 0, 1):
            x0 = k * 0.318 + j * 0.115
            a = np.linspace(-0.35 * pi, 1.35 * pi, 9)
            loop = [(0.0165 * cos(q), 0.0165 * sin(q)) for q in a]
            pts = np.array([[(x0 + d, y, z) for d in (-0.021, 0.021)] for z, y in [(0.0, -0.04), *[(c, v) for c, v in loop[1:-1]], (0.0, -0.04)]])
            m.grid(pts, lambda s: shade(s.fill(INDIGO), 0.1 * noise(s.p, 40, 1)), mat="leaf", crease=80, density=0.6)
    return m


@entry("cook-lifebuoy", "Lifebuoy", (18, 6), "A painted lifebuoy with red bands and a looped rope, 0.65 m across. The back sits against the wall.", scale="life")
def lifebuoy():
    m = Piece(512, ao=0.05)
    R, r = 0.255, 0.068

    def paint(s):
        a = np.arctan2(s.p[:, 0], s.p[:, 1])
        q = np.abs(((a / (pi / 2) + 0.5) % 1) - 0.5) * (pi / 2)
        c = shade(s.fill("f4ecda"), 0.04 * noise(s.p, 12, 1) + 0.03 * noise(s.p, 60, 2))
        c = lay(c, "c8402f", ease(0.27, 0.255, q))
        c = lay(c, "8f2a22", 0.8 * ease(0.012, 0.004, np.abs(q - 0.262)))
        return lay(c, "b98d5c", 0.6 * ease(0.55, 0.7, noise(s.p, 34, 5)) * ease(0.3, 0.9, noise(s.p, 8, 7)))

    t = np.linspace(0, tau, 41)[:-1]
    # Flattened behind so it lies on the wall.
    m.tube([(R * sin(a), R * cos(a), r * 0.86) for a in t], r, paint, 14, closed=True, density=1.0)
    for i in range(4):
        a0 = i * pi / 2 + pi / 4
        for s in (-1, 1):
            a = i * pi / 2 + s * 0.262
            band = [(R + (r + 0.004) * cos(q)) for q in np.linspace(0, tau, 13)[:-1]]
            m.tube([(d * sin(a), d * cos(a), r * 0.86 + (r + 0.004) * sin(q)) for d, q in zip(band, np.linspace(0, tau, 13)[:-1])], 0.0072, twisted(16, ROPE, 2), 5, closed=True, density=0.6)
        span = np.linspace(-0.5, 0.5, 9)
        m.tube([((R + r + 0.03 * (1 - (2 * u) ** 2) - 0.002) * sin(a0 + u * (pi / 2 - 0.52)), (R + r + 0.03 * (1 - (2 * u) ** 2) - 0.002) * cos(a0 + u * (pi / 2 - 0.52)), 0.07) for u in span], 0.0085, twisted(13, ROPE, 3), 6, steps=1)
    return m


def fish_body(m, L=0.5, tone=("2f6f8a", "5fa9b8", "f3ead0"), at=(0, 0, 0)):
    """A plump fish facing +X with its flat side to the wall."""
    H = np.array([(-0.42, 0.028, 0.012), (-0.36, 0.036, 0.018), (-0.24, 0.078, 0.036), (-0.08, 0.122, 0.055), (0.1, 0.132, 0.062), (0.26, 0.104, 0.052), (0.38, 0.062, 0.034), (0.45, 0.03, 0.02)])
    H = catmull(H, 2)
    n = 18
    a = np.linspace(0, tau, n + 1)[:-1]
    rings = [np.column_stack((np.full(n, x * L), hy * L * 1.55 * np.sin(-a) + 0.004 * np.sin(x * 9), hz * L * 1.9 * np.cos(-a))) for x, hy, hz in H]

    def scales(s):
        x, y = s.p[:, 0] / L, s.p[:, 1] / L
        c = ramp(y, (-0.17, tone[2]), (-0.04, tone[2]), (0.03, tone[1]), (0.13, tone[0]))
        u, v = x / 0.042, y / 0.042
        row = np.floor(u)
        d = np.hypot(u - row - 0.0, (v + 0.5 * (row % 2)) % 1 - 0.5)
        c = lay(c, tint(tone[0], -0.1), 0.45 * ease(0.1, 0.02, np.abs(d - 0.62)) * (x > -0.33) * (x < 0.24))
        c = lay(c, "f3b04a", 0.75 * ease(0.03, 0.0, np.abs(y - 0.0 + 0.02 * np.sin(x * 14))) * (x < 0.24) * (x > -0.36) * 0.6)
        gill = np.abs(np.hypot(x - 0.42, y) - 0.17)
        c = lay(c, tint(tone[0], -0.3), 0.8 * ease(0.012, 0.004, gill) * (x < 0.34) * (np.abs(y) < 0.1))
        return shade(c, 0.05 * noise(s.p, 26, 1))

    with m.at(at):
        m.loft(rings, scales, mat="gloss")
        fin = lambda s: lay(shade(s.fill("e79a3a"), 0.14 * np.sin(np.arctan2(s.p[:, 1], s.p[:, 0]) * 60)), "f7d08a", 0.4 * ease(0.2, 0.9, noise(s.p, 40, 2)))  # noqa: E731
        for o in (
            [(-0.36, 0.03), (-0.44, 0.07), (-0.56, 0.16), (-0.6, 0.15), (-0.53, 0.0), (-0.6, -0.15), (-0.56, -0.16), (-0.44, -0.07), (-0.36, -0.03)],
            [(-0.16, 0.14), (-0.13, 0.235), (0.0, 0.265), (0.16, 0.225), (0.2, 0.16), (0.1, 0.15)],
            [(-0.18, -0.12), (-0.2, -0.205), (-0.1, -0.215), (0.0, -0.17), (0.0, -0.14)],
        ):
            plaque(m, [(x * L, y * L) for x, y in o], [(0.003, -0.006), (0, -0.002), (0, 0.002), (0.003, 0.006)], fin, density=1.0)
        with m.at((0.12 * L, -0.03 * L, 0.112 * L), spin(yaw=12)):
            plaque(m, [(0, 0.03 * L), (-0.09 * L, 0.03 * L), (-0.17 * L, -0.02 * L), (-0.15 * L, -0.075 * L), (-0.06 * L, -0.06 * L), (0, -0.02 * L)], [(0.002, -0.003), (0, 0), (0.002, 0.003)], fin, density=1.0)
        m.lathe(curve([(0.021, 0), (0.019, 0.006), (0.01, 0.0105), (0, 0.0115)], 2), 14, lambda s: lay(s.fill("fbf4e0"), "2a2430", ease(0.0125, 0.0105, s.r)), at=(0.33 * L, 0.035 * L, 0.078 * L), R=STAND @ spin(roll=-22), mat="gloss")
        m.tube([(0.452 * L, -0.018 * L, 0.028 * L), (0.42 * L, -0.03 * L, 0.05 * L), (0.375 * L, -0.026 * L, 0.066 * L)], 0.0035, "2f4a5a", 5)


@entry("cook-fish-plaque", "Mounted fish", (18, 6), "A plump painted fish on a varnished board, 0.76 m wide. The back sits against the wall.", scale="life")
def fish_plaque():
    m = Piece(512, ao=0.05)
    o = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        arc = [(0.38 - 0.055 * cos(q), 0.2 - 0.055 * sin(q)) for q in np.linspace(0, pi / 2, 5)]
        arc = arc if sx * sy > 0 else arc[::-1]
        o += [(sx * x, sy * y) for x, y in (arc[::-1] if sx * sy > 0 else arc[::-1])]
    c = np.array(o)
    o = c[np.argsort(np.arctan2(c[:, 1], c[:, 0]))]
    wood = timber("8a4f2c", seed=6, lit="c98a54", worn=0.9)
    from shapely import LinearRing, distance, points

    ring = LinearRing(o)
    face = timber("a8683a", seed=8, lit="c98a54")

    def board(s):
        x, y, f = front(s)
        d = distance(points(x, y), ring)
        c = np.where((f & (d > 0.026))[:, None], face(s), wood(s))
        return lay(c, "4a2818", 0.8 * f * ease(0.004, 0.001, np.abs(d - 0.026)))

    plaque(m, o, [(0.008, 0), (0, 0.004), (0, 0.018), (0.009, 0.028)], board)
    fish_body(m, 0.56, at=(0.015, 0.012, 0.062))
    m.box((0, -0.172, 0.027), (0.15, 0.03, 0.006), brass(), 0.002, mat="brass")
    return m


@entry("cook-net-and-floats", "Net and floats", (14, 6), "A draped fishing net with cork and glass floats and a starfish, 1.05 m wide. The back sits against the wall and the pivot is its centre.", scale="life")
def net_and_floats():
    m = Piece(512, ao=0.0)
    cord = lambda s: shade(s.fill("b89a6a"), 0.18 * np.sin(s.v * 300) + 0.1 * noise(s.p, 50, 1))  # noqa: E731

    def hang(u, v):
        """u across from -1 to 1, v down from 0 to 1."""
        top = 0.33 - 0.17 * (1 - u * u) ** 0.9 * 1.0
        drop = 0.5 * (1 - 0.35 * u * u)
        return V(0.5 * u * (1 - 0.16 * v), top - drop * v + 0.012 * np.sin(5 * u + 7 * v), 0.012 + 0.028 * np.sin(pi * v) * (1 - 0.4 * u * u) + 0.008 * np.sin(9 * u + 4 * v))

    m.tube([hang(u, 0) for u in np.linspace(-1, 1, 15)], 0.0095, twisted(44, ROPE, 3), 7, steps=1)
    N = 13
    for k in range(-N + 1, N):
        for s in (-1, 1):
            pts = []
            for q in np.linspace(0, 1, 9):
                u = s * (k / N * 2 - 1 + 2 * q * 0.62) if s > 0 else -(k / N * 2 - 1 + 2 * q * 0.62)
                if -1.0 <= u <= 1.0:
                    pts.append(hang(u, q))
            if len(pts) > 2 and k % 2 == 0:
                m.tube(pts, 0.0032, cord, 4, smooth=False, ends=(False, False), density=0.4)
    m.tube([hang(u, 1.0) for u in np.linspace(-0.86, 0.86, 13)], 0.0052, twisted(40, ROPE, 2), 5, steps=1, density=0.6)
    for s in (-1, 1):
        at = hang(s, 0)
        m.lathe([(0.02, 0), (0.018, 0.006), (0, 0.007)], 12, iron(), at=(at[0], at[1], 0), R=STAND)
        m.tube([(at[0], at[1], 0.004), (at[0], at[1] + 0.004, 0.03), (at[0], at[1] + 0.018, 0.034)], 0.0055, iron(lit="8d8798"), 6)
        m.tube([(at[0] + 0.004 * s, at[1] - 0.004, 0.024), (at[0] + 0.014 * s, at[1] - 0.09, 0.022), (at[0] + 0.006 * s, at[1] - 0.17, 0.026)], [0.0095, 0.0095, 0.0125], twisted(8, ROPE, 3), 7)
    p = m.part()
    p.lathe(curve([(0.007, -0.03), (0.024, -0.028), (0.031, 0), (0.024, 0.028), (0.007, 0.03)], 2), 14, lambda s: shade(lay(s.fill("c98a54"), "8a5530", 0.6 * ease(0.3, 0.7, noise(s.p, 70, 1))), 0.05 * noise(s.p, 20, 2)))
    for u in (-0.72, -0.4, -0.08, 0.24, 0.56, 0.86):
        d = unit(hang(u + 0.03, 0) - hang(u - 0.03, 0))
        side = unit(np.cross(d, V(0, 0, 1)))
        m.place(p, hang(u, 0) + V(0, 0, 0.004), np.column_stack((side, d, np.cross(side, d))))
    for u, v, r, tone in ((-0.36, 0.62, 0.07, "3f8f84"), (-0.02, 0.86, 0.056, "4a86a8"), (0.3, 0.5, 0.062, "7fa65a")):
        at = hang(u, v) + V(0, 0, r * 0.7)
        t0 = rgb(tone)
        m.lathe(
            curve([(0, -1), (0.55, -0.83), (0.9, -0.42), (1, 0), (0.9, 0.42), (0.55, 0.83), (0, 1)], 2) * r,
            20,
            lambda s, t0=t0, r=r: lay(lay(ramp(s.n[:, 1], (-1, tint(t0, -0.4)), (0, t0), (1, tint(t0, 0.35))), "f3fff6", 0.75 * ease(0.93, 0.985, s.n @ unit(V(-0.45, 0.6, 0.66)))), tint(t0, 0.5), 0.4 * ease(0.3, 0.9, noise(s.p, 12, 1))),
            at=at,
            mat="gloss",
        )
        for tilt in (0, 90):
            with m.at(at, spin(roll=24) @ spin(yaw=tilt)):
                m.tube(ring_path(r + 0.002, 18, 0, 0), 0.0035, cord, 5, closed=True, density=0.4)
    n = 40
    a = np.linspace(0, tau, n + 1)
    rad = 0.068 * (0.42 + 0.58 * (0.5 + 0.5 * np.cos(5 * a)) ** 1.6)
    q = np.array([0.0, 0.35, 0.7, 0.92, 1.0])[:, None]
    P = np.stack((q * rad * np.sin(a), 0.02 * (1 - q**2) ** 0.7 * (0.55 + 0.45 * (0.5 + 0.5 * np.cos(5 * a))), q * rad * np.cos(a)), -1)[::-1]
    P[:, -1] = P[:, 0]
    with m.at(hang(0.66, 0.42) + V(0, 0, 0.012), STAND @ spin(yaw=20)):
        m.grid(P, lambda s: lay(shade(s.fill("e0803f"), 0.1 * noise(s.p, 40, 1)), "f8d2a0", 0.8 * ease(0.35, 0.65, noise(s.p, 130, 3))), planar=True, mat="matt")
    return m


@entry("cook-ship-wheel", "Ship’s wheel", (18, 6), "An eight-spoked wheel of varnished wood with a brass hub and rings, 0.84 m across. The back sits against the wall.", scale="life")
def ship_wheel():
    m = Piece(512, ao=0.05)
    z = 0.042
    wood = timber("8f5530", along="y", seed=4, lit="d29a62", worn=0.9)
    p = m.part()
    p.lathe(curve([(0.017, 0.05), (0.013, 0.075), (0.018, 0.12), (0.022, 0.16), (0.015, 0.2), (0.017, 0.235)], 2), 10, wood)
    p.lathe(curve([(0.015, 0.3), (0.013, 0.318), (0.02, 0.345), (0.0225, 0.375), (0.018, 0.404), (0.008, 0.418), (0, 0.42)], 2), 10, wood)
    for i in range(8):
        m.place(p, (0, 0, z), spin(roll=-45 * i))

    def rim(s):
        a = np.arctan2(s.p[:, 0], s.p[:, 2])
        c = shade(s.fill("9c6238"), 0.08 * noise(np.column_stack((a * 0.3, s.r, s.y)), (4, 60, 60), 2, 2))
        q = np.abs(((a / (pi / 4) + 0.5) % 1) - 0.5)
        c = lay(c, "4a2818", 0.75 * ease(0.014, 0.006, np.abs(q - 0.5)))
        return lay(c, "d29a62", 0.7 * ease(0.005, 0.001, np.minimum(np.abs(s.r - 0.232), np.abs(s.r - 0.302))))

    with m.at((0, 0, 0), STAND):
        m.lathe([(0.24, z - 0.022), (0.294, z - 0.022), (0.302, z - 0.014), (0.302, z + 0.014), (0.294, z + 0.022), (0.24, z + 0.022), (0.232, z + 0.014), (0.232, z - 0.014), (0.24, z - 0.022)], 48, rim, crease=40)
        m.lathe([(0.259, z + 0.021), (0.262, z + 0.0255), (0.274, z + 0.0255), (0.277, z + 0.021)], 48, brass(), mat="brass")
        m.lathe(curve([(0, z - 0.03), (0.05, z - 0.03), (0.062, z - 0.024), (0.064, z + 0.018), (0.056, z + 0.026)], 1), 26, timber("8f5530", seed=7))
        m.lathe(curve([(0.05, z + 0.025), (0.05, z + 0.031), (0.032, z + 0.036), (0.022, z + 0.05), (0.01, z + 0.056), (0, z + 0.057)], 2), 22, brass(), mat="brass")
        for i in range(8):
            a = i * pi / 4 + pi / 8
            m.lathe([(0.0065, 0), (0.0045, 0.004), (0, 0.0045)], 7, brass(), at=(0.267 * sin(a), z + 0.0255, 0.267 * cos(a)), mat="brass")
    return m


# Floor pieces


@entry("cook-olive-tree", "Potted olive tree", (24, 10), "A twisted olive tree in a terracotta pot, 1.5 m tall. Fits one tile.", scale="life")
def olive_tree():
    m = Piece(1024, ao=0.1, floor=True)

    def clay(s):
        c = shade(ramp(s.y / 0.36, (0, "a4542f"), (0.6, TERRA), (1, "cf7c52")), 0.07 * noise(s.p, 14, 1) + 0.05 * noise(s.p, (8, 90, 8), 2))
        c = lay(c, "e9cba6", 0.6 * ease(0.25, 0.75, noise(s.p, 9, 5)) * ease(0.3, 0.05, s.y))
        for y in (0.245, 0.262):
            c = lay(c, "8c4526", 0.7 * ease(0.004, 0.0015, np.abs(s.y - y)))
        return c

    m.lathe(np.vstack(([(0, 0), (0.125, 0)], curve([(0.138, 0.012), (0.172, 0.12), (0.2, 0.27), (0.207, 0.3)], 2), curve([(0.226, 0.305), (0.234, 0.322), (0.234, 0.35), (0.224, 0.364)], 2), [(0.206, 0.36), (0.2, 0.32), (0, 0.325)])), 34, clay, mat="matt")
    m.lathe([(0.202, 0.318), (0.12, 0.336), (0, 0.345)], 20, lambda s: shade(s.fill("5a3f2a"), 0.3 * noise(s.p, 60, 1)), mat="matt")
    bark = lambda s: lay(shade(ramp(np.sin((s.u * 5 + s.v * 2.4) * tau + 1.5 * noise(s.p, 16, 2)), (-1, "6b5a45"), (0, "927d60"), (1, "b8a585")), 0.12 * noise(s.p, 40, 1)), "7f8f5a", 0.35 * ease(0.2, 0.8, noise(s.p, 9, 6)))  # noqa: E731
    m.tube([(0.02, 0.32, 0.01), (0.03, 0.42, 0.0), (-0.012, 0.56, 0.02), (0.016, 0.7, -0.012), (0.0, 0.84, 0.0)], [0.056, 0.041, 0.036, 0.033, 0.03], bark, 10, steps=3, ends=(False, False), mat="matt")
    m.tube([(-0.02, 0.32, -0.01), (-0.028, 0.42, 0.01), (0.026, 0.55, -0.014), (-0.012, 0.69, 0.016), (0.004, 0.83, 0.004)], [0.044, 0.032, 0.026, 0.024, 0.022], bark, 8, steps=3, ends=(False, False), mat="matt")
    rng = Random(9)
    tips = []
    for i in range(6):
        a, up = i * tau / 6 + 0.3, 1.08 + 0.12 * (i % 2)
        d = V(sin(a), 0, cos(a))
        end = d * (0.21 if i % 2 else 0.25) + V(0, up, 0)
        m.tube([(0, 0.8, 0), d * 0.08 + V(0, 0.93, 0), end], [0.022, 0.0145, 0.007], bark, 6, steps=2, density=0.7, mat="matt")
        tips.append(end)

    def inner(s):
        # Narrow painted leaves crossing in two directions over a shaded middle.
        c = shade(s.fill("5f7350"), 0.2 * noise(s.p, 20, 1))
        for k, (tilt, tone_) in enumerate(((0.8, "78905e"), (-0.7, "8fa472"), (0.25, "a3b588"))):
            q = np.column_stack((s.a * 0.18 + tilt * s.p[:, 1], s.p[:, 1] - tilt * s.a * 0.18, 0 * s.a + k))
            c = lay(c, tone_, 0.85 * ease(0.3, 0.45, noise(q, (46, 13, 1), k + 2, 1)))
        return c

    for at, r in (((0, 1.13, 0), 0.2), ((0.13, 1.06, 0.07), 0.13), ((-0.12, 1.08, -0.08), 0.14), ((-0.05, 1.25, 0.05), 0.13), ((0.07, 1.22, -0.08), 0.12)):
        m.lathe(curve([(0, -1), (0.7, -0.7), (1, 0), (0.7, 0.7), (0, 1)], 1) * r, 11, inner, at=at, density=0.5, mat="matt", shape=lambda a, q, y, r=r: (q * (1 + 0.12 * np.sin(3 * a + 20 * y)), y))
    sprays = []
    for k, (dark, mid, lit) in enumerate((("5c7050", "8a9f6c", "c3cfa2"), ("6a7f58", "9cae7c", "d2dcb4"), ("4f6646", "78905e", "aebf8c"))):
        p = m.part()
        for j in range(8):
            z = 0.008 + 0.016 * j
            leaf(p, 0.092 - 0.003 * j, 0.03, leafy(dark, mid, lit, 0.088, 0.03, 1), curl=0.12, cup=0.2, tip=0.75, rows=2, cols=2, at=(0, 0, z), R=spin((-1) ** j * (54 - 5 * j), -16 + 10 * ((j + k) % 3)))
        sprays.append(p)
    for i in range(70):
        q = (i + 0.5) / 70
        th, a = np.arccos(1 - 1.74 * q), i * 2.39996
        d = V(sin(th) * sin(a), cos(th), sin(th) * cos(a))
        at = V(0, 1.13, 0) + d * V(0.235, 0.215, 0.235) * rng.uniform(0.8, 1.06)
        yaw, pitch = np.degrees(np.arctan2(d[0], d[2])), -np.degrees(np.arcsin(np.clip(d[1], -1, 1)))
        m.place(sprays[i % 3], at, spin(yaw + rng.uniform(-35, 35), pitch * 0.75 + rng.uniform(-14, 26), rng.uniform(-50, 50)), rng.uniform(0.9, 1.15), tint=np.full(3, 255 * (0.82 + 0.18 * (1 - q)) * rng.uniform(0.93, 1)))
    olive = m.part()
    olive.lathe([(0, -0.017), (0.009, -0.0125), (0.013, 0), (0.009, 0.0125), (0, 0.017)], 8, lambda s: lay(s.fill("4a3550"), "a48fb0", 0.5 * ease(0.2, 0.9, s.n[:, 1])), mat="gloss")
    for i in range(18):
        a, y = i * 2.39996 + 0.6, 0.97 + 0.33 * ((i * 7) % 18) / 18
        r = 0.295 * (1 - ((y - 1.12) / 0.3) ** 2) ** 0.5
        m.place(olive, (r * sin(a), y, r * cos(a)))
    return m


@entry("cook-bamboo-planter", "Bamboo planter", (18, 8), "Seven bamboo canes in a walnut trough with pebbles, 1 m wide and 1.75 m tall. Troughs line up along X as a screen.", scale="life")
def bamboo_planter():
    m = Piece(1024, ao=0.1, floor=True)
    wood, up = timber(WALNUT, plank=0.0, seed=3, lit="b57a52"), timber("5f3524", along="y", seed=4, lit="a56c48")
    for y in (0.03, 0.135, 0.24):
        for s in (-1, 1):
            m.box((0, y, s * 0.128), (0.95, 0.1, 0.026), wood, 0.007)
            m.box((s * 0.462, y, 0), (0.026, 0.1, 0.24), timber(WALNUT, along="z", seed=6, lit="b57a52"), 0.006)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * 0.462, 0, sz * 0.129), (0.05, 0.365, 0.05), up, 0.009)
    m.flat([(-0.45, 0.12), (0.45, 0.12), (0.45, -0.12), (-0.45, -0.12)], 0.3, lambda s: shade(s.fill("4a3526"), 0.3 * noise(s.p, 50, 1)), mat="matt", density=0.6)
    rng = Random(3)
    stone = m.part()
    stone.lathe([(0.03, 0.004), (0.027, 0.017), (0, 0.024)], 8, lambda s: shade(lay(s.fill("cfc6b4"), "a59c8c", 0.6 * ease(0, 0.6, noise(s.p, 40, 1))), 0.05 * s.n[:, 1]), shape=lambda a, r, y: (r * (1 + 0.12 * np.cos(2 * a)), y))
    for i in range(26):
        m.place(stone, (rng.uniform(-0.42, 0.42), 0.296, rng.uniform(-0.095, 0.095)), spin(rng.uniform(0, 360)), rng.uniform(0.7, 1.15), tint=[rng.uniform(205, 255)] * 3)
    kinds = []
    for k, (dark, mid, lit) in enumerate((("3f6b2c", "6f9f40", "bcd884"), ("4f7f34", "86b550", "cfe39a"))):
        p = m.part()
        for _j, (yaw, pitch, L) in enumerate(((0, 6, 0.21), (38, 20, 0.18), (-36, 14, 0.19), (74, 30, 0.14), (-70, 34, 0.15))):
            leaf(p, L, 0.036, leafy(dark, mid, lit, L, 0.036, 1), curl=0.34, cup=0.25, tip=0.62, rows=3, cols=2, at=(0, 0, 0.012), R=spin(yaw, pitch + 6 * k))
        kinds.append(p)
    for i in range(7):
        x, z = (i - 3) * 0.128 + rng.uniform(-0.02, 0.02), rng.uniform(-0.05, 0.05)
        H, r = 1.18 + 0.27 * ((i * 3) % 7) / 6 + (0.1 if i == 3 else 0), 0.0165 + 0.004 * ((i * 5) % 3) / 2
        lean = V(rng.uniform(-0.045, 0.045), 0, rng.uniform(-0.035, 0.035))
        gap = 0.165 + 0.02 * (i % 3)
        ys = np.arange(0.28, 0.28 + H, gap)
        pts, rad = [], []
        for q, y in enumerate(ys):
            t = (y - 0.28) / H
            for dy, k in ((-0.004, 1.0), (0.004, 1.12)):
                pts.append(V(x, y + dy, z) + lean * t)
                rad.append(r * k * (1 - 0.4 * t))

        def cane(s, gap=gap):
            y = s.p[:, 1] - 0.28
            c = ramp(s.p[:, 1] / 1.5, (0.2, "8a9a3c"), (0.6, "7fa544"), (1, "9cc25c"))
            d = np.abs(y / gap - np.round(y / gap)) * gap
            c = lay(c, "e6e6b0", 0.7 * ease(0.017, 0.007, d))
            c = lay(c, "5b6a26", 0.85 * ease(0.0055, 0.002, d))
            return shade(c, 0.09 * noise(s.p, (90, 4, 90), 1) + 0.07 * np.cos(s.u * tau - 1))

        m.tube(pts, rad, cane, 7, smooth=False, ends=(False, True), mat="gloss", density=1.0)
        for q in range(2, len(ys)):
            t = (ys[q] - 0.28) / H
            node = V(x, ys[q], z) + lean * t
            for h in range(2 if q > 4 else 1):
                yaw = rng.uniform(0, 360)
                if abs(x) > 0.2 and np.sign(x) * sin(np.radians(yaw)) > 0.1:
                    yaw = -yaw
                d = V(sin(np.radians(yaw)), 0, cos(np.radians(yaw)))
                tip = node + d * rng.uniform(0.045, 0.075) + V(0, rng.uniform(0.03, 0.07), 0)
                m.tube([node, tip], [0.0045, 0.003], "86a54a", 4, smooth=False, ends=(False, False), density=0.4)
                m.place(kinds[(q + h) % 2], tip, spin(yaw + rng.uniform(-20, 20), rng.uniform(-22, 16)), rng.uniform(0.76, 1.0))
    return m


def arch_path(w, foot, spring, z, n=20, lift=0.0):
    """Up one side, over a half round and down the other, in the front plane."""
    a = np.linspace(pi, 0, n + 1)
    return [(-w, foot, z), (-w, (foot + spring) / 2, z), *[(w * cos(q), spring + w * sin(q) + lift, z) for q in a], (w, (foot + spring) / 2, z), (w, foot, z)]


@entry("cook-jukebox", "Jukebox", (22, 12), "A glowing arched jukebox in cherry and chrome, 1.38 m tall. The record turns behind the window. Stands against a wall and faces +Z.", scale="life")
def jukebox():
    m = Piece(1024, ao=0.08, floor=True)
    W, S = 0.36, 0.98  # half width, and the height where the arch starts
    red = enamel(CHERRY, lit="e4848a", worn=0.4, chips=0.15, seed=2)
    walnut = timber("7a4630", along="y", seed=3, lit="b57a52")
    a = np.linspace(0, pi, 21)
    shell = [(-W, 0.13), (W, 0.13), *[(W * cos(q), S + W * sin(q)) for q in a]]
    m.box((0, 0, 0), (0.8, 0.14, 0.5), ribbed("cfd7d8"), 0.012, mat="steel")
    plaque(m, shell, [(0.02, -0.22), (0, -0.2), (0, 0.17), (0.022, 0.2)], lambda s: np.where((s.m[:, 1] > 0.75)[:, None], red(s), walnut(s)))
    ff = 0.2  # the front face

    # Glowing arches, one inside the other, each between chrome beads.
    def bubbles(lo, hi):
        def paint(s):
            c = lay(s.fill(lo), hi, 0.5 + 0.5 * np.cos(s.u * tau - 0.9))
            n = noise(s.p, 52, 3, 1)
            return lay(c, "fffbe6", 0.85 * ease(0.62, 0.8, n))

        return paint

    m.tube(arch_path(0.315, 0.17, S, ff + 0.004), 0.034, bubbles("f08a24", "ffd66a"), 10, steps=1, ends=(False, False), mat="glow")
    m.tube(arch_path(0.238, 0.17, S, ff + 0.004), 0.026, bubbles("2fb3ae", "a6f2e4"), 9, steps=1, ends=(False, False), mat="glow")
    for w, r in ((0.353, 0.0105), (0.276, 0.0095), (0.206, 0.0095)):
        m.tube(arch_path(w, 0.15, S, ff + 0.012), r, chrome(), 7, steps=1, ends=(False, False), mat="steel", density=0.8)
    for x in (-0.315, -0.238, 0.238, 0.315):
        for y in (0.17, 0.62):
            m.lathe([(0.0, 0), (0.038, 0), (0.041, 0.006), (0.041, 0.03), (0.038, 0.036), (0, 0.036)], 14, chrome(), at=(x, y - 0.018, ff + 0.004), mat="steel", density=0.7)
    # The record window.
    win = [(-0.2, 0.8), (0.2, 0.8), *[(0.2 * cos(q), S + 0.2 * sin(q)) for q in a[1:-1]], (-0.2, S)]
    win = [(-0.2, 0.8), (0.2, 0.8), *[(0.2 * cos(q), S + 0.2 * sin(q)) for q in a]]

    def deep(s):
        x, y, f = front(s)
        c = ramp((y - 0.8) / 0.38, (0, "5a2430"), (0.5, "3a2038"), (1, "241a34"))
        for k in range(9):
            q = k * pi / 8
            along = x * cos(q) + (y - 0.83) * sin(q)
            off = np.abs(-x * sin(q) + (y - 0.83) * cos(q))
            c = lay(c, "f0a04a", 0.5 * ease(0.012 + 0.05 * along, 0.004, off) * (along > 0.02) * f)
        return c

    plaque(m, win, [(0.0, ff - 0.004), (0.0, ff + 0.003)], deep, bottom=False)
    m.box((0, 0.785, ff + 0.03), (0.4, 0.03, 0.06), chrome(), 0.008, mat="steel", density=0.7)
    disc_at = (0.0, 0.955, ff + 0.022)

    def vinyl_disc(s):
        r, q = s.r, s.a
        c = shade(s.fill("231f2a"), 0.35 * np.sin(r * 2200) * (r > 0.05) + 0.6 * ease(0.86, 1, np.abs(np.cos(q - 0.6))) * (r > 0.05))
        c = lay(c, "ee6a3c", ease(0.049, 0.047, r))
        c = lay(c, "f7ecd2", ease(0.03, 0.028, r))
        c = lay(c, "b7323a", 0.9 * ease(0.0035, 0.002, np.abs(r - 0.039)))
        c = lay(c, "2f5673", 0.9 * (np.abs(q) < 0.55) * ease(0.0235, 0.022, r) * ease(0.009, 0.0105, r))
        return lay(c, "3a3640", ease(0.006, 0.0045, r))

    with m.joint("Record", disc_at):
        with m.at(disc_at, STAND):
            m.lathe([(0, -0.004), (0.132, -0.004), (0.136, 0.0), (0.132, 0.004), (0, 0.004)], 36, vinyl_disc, mat="gloss", density=1.3)
    m.lathe(curve([(0.009, 0), (0.007, 0.012), (0, 0.016)], 1), 10, brass(), at=(0, 0.955, ff + 0.024), R=STAND, mat="brass")
    m.tube([(0.158, 1.07, ff + 0.016), (0.158, 1.05, ff + 0.044), (0.12, 0.985, ff + 0.046), (0.072, 0.93, ff + 0.038)], [0.0105, 0.0065, 0.006, 0.0095], chrome(), 8, steps=2, mat="steel", density=0.7)
    # Song cards and buttons.
    cards = Art(0.38, 0.13, 1500)
    cards.rect(0, 0, 0.38, 0.13, "3a2a34", 0.008)
    r2 = Random(6)
    for i in range(12):
        x, y = -0.1425 + 0.095 * (i % 4), 0.04 - 0.04 * (i // 4)
        cards.rect(x, y, 0.087, 0.033, "f7ecd2", 0.003).rect(x, y, 0.087, 0.009, "c8402f" if (i + i // 4) % 2 else "3f9f9c")
        for dy in (0.0105, -0.0105):
            q = r2.uniform(0.02, 0.034)
            cards.line([(x - q, y + dy), (x + q, y + dy)], "5a4a44", 0.0038)
    with m.at((0, 0.7, ff + 0.02), spin(pitch=-22)):
        m.box((0, -0.075, -0.02), (0.41, 0.15, 0.04), lambda s: np.where(((s.m[:, 2] > 0.8) & (s.edge > 0.012))[:, None], cards.over(s.fill("3a2a34"), s.p[:, 0], s.p[:, 1] - 0.075), chrome()(s)), 0.008, density=1.6)
    for i in range(8):
        tone = ("f3e3c0", "c8402f", "4fb3b0", "eeb32c")[i % 4]
        m.box(((i - 3.5) * 0.045, 0.585, ff + 0.055), (0.034, 0.018, 0.022), enamel(tone, chips=0, worn=0.5), 0.005, density=0.8)
    m.slab((0, 0.555, ff + 0.03), (0.41, 0.03, 0.09), chrome(), r=0.012, b=0.007, mat="steel", density=0.8)
    # Speaker cloth behind a chrome sunrise.
    cloth_ = [(-0.2, 0.18), (0.2, 0.18), (0.2, 0.545), (-0.2, 0.545)]

    def grille(s):
        x, y, f = front(s)
        c = shade(s.fill("d98a34"), 0.12 * np.sin(x * 520) * np.sin(y * 520) + 0.12 * ease(0.2, 0.55, y))
        return lay(c, "8a3a20", 0.55 * ease(0.03, 0.0, np.minimum(0.2 - np.abs(x), np.minimum(y - 0.18, 0.545 - y))))

    plaque(m, cloth_, [(0.0, ff - 0.004), (0.0, ff + 0.004)], grille, bottom=False)
    for k in range(-3, 4):
        q = k * 0.36
        tip = (0.195 * np.clip(np.tan(q) * 1.7, -1, 1), min(0.545, 0.2 + 0.345 / max(1, abs(np.tan(q)) * 1.7 / 1.0)))
        m.tube([(0.02 * k, 0.2, ff + 0.012), (tip[0], tip[1], ff + 0.012)], 0.0085, chrome(), 7, smooth=False, mat="steel", density=0.7)
    m.lathe(curve([(0, 0), (0.062, 0), (0.066, 0.008), (0.05, 0.02), (0, 0.026)], 1), 20, chrome(), at=(0, 0.205, ff + 0.004), R=STAND, mat="steel", density=0.8)
    # Crest.
    m.lathe(curve([(0, 0), (0.055, 0), (0.058, 0.008), (0.045, 0.022), (0, 0.03)], 2), 24, lambda s: lay(chrome()(s), "c8402f", ease(0.034, 0.031, s.r)), at=(0, S + W - 0.022, ff - 0.002), R=STAND, mat="steel")
    m.clip("Play", {"Record": {"rotation": [(1.8 * i / 12, 0, 0, -360 * i / 12) for i in range(13)]}})
    return m


@entry("cook-gumball-machine", "Gumball machine", (24, 14), "A glass globe of gumballs on a cherry red stand, 1.25 m tall.", scale="life")
def gumball_machine():
    m = Piece(512, ao=0.08, floor=True)
    red = enamel(CHERRY, lit="e4848a", worn=0.5, chips=0.3, seed=2)
    m.lathe(np.vstack(([(0, 0), (0.19, 0)], curve([(0.2, 0.01), (0.196, 0.028), (0.13, 0.05), (0.066, 0.078), (0.044, 0.13), (0.04, 0.3), (0.046, 0.48), (0.08, 0.545), (0.13, 0.57)], 2), [(0, 0.572)])), 28, red, mat="gloss")
    for y in (0.16, 0.44):
        m.lathe([(0.042, y - 0.014), (0.053, y - 0.009), (0.053, y + 0.009), (0.042, y + 0.014)], 24, chrome(), mat="steel", density=0.8)
    m.slab((0, 0.565, 0), (0.27, 0.2, 0.27), red, r=0.07, b=0.02, seg=4, soft=2, mat="gloss")
    # The coin plate, turning handle and chute.
    plaque(m, rounded(0.15, 0.15, 0.03, 4), [(0.0, 0), (0, 0.006), (0.004, 0.01)], steel("c9d2d4"), at=(0, 0.675, 0.13), bottom=False, mat="steel")
    m.lathe([(0.034, 0), (0.034, 0.01), (0.028, 0.014), (0, 0.014)], 20, chrome(), at=(0, 0.69, 0.139), R=STAND, mat="steel")
    m.beam((-0.027, 0.676, 0.162), (0.027, 0.704, 0.162), 0.016, 0.02, brass(), 0.005, mat="brass")
    m.box((0.044, 0.718, 0.138), (0.008, 0.03, 0.006), iron(), 0.002, density=0.6)
    m.box((0, 0.594, 0.142), (0.088, 0.05, 0.03), chrome(), 0.009, mat="steel")
    m.box((0, 0.6, 0.15), (0.062, 0.03, 0.026), "2a2430", 0.004)
    m.lathe([(0.118, 0.762), (0.142, 0.766), (0.146, 0.778), (0.14, 0.792), (0.122, 0.798)], 30, chrome(), mat="steel")
    cy, R = 0.972, 0.205
    kinds = []
    for c in ("d8402e", "f0b52e", "3f9f9c", "7fb53b", "f3ecdc", "e8803a", "c86a9a"):
        p = m.part()
        p.lathe(np.array([(0, -1), (0.72, -0.7), (1, 0), (0.72, 0.7), (0, 1)]) * 0.0285, 7, lambda s, c=c: lay(ramp(s.n[:, 1], (-1, tint(c, -0.35)), (0.1, c), (1, tint(c, 0.25))), "ffffff", 0.75 * ease(0.94, 0.985, s.n @ unit(V(-0.4, 0.7, 0.6)))), mat="gloss")
        kinds.append(p)
    rng = Random(4)
    top = cy + 0.075
    count = 0
    for layer in range(5):
        y = top - layer * 0.052
        room = max(R**2 - (y - cy) ** 2, 0) ** 0.5 - 0.032
        k = max(1, int(tau * room / 0.058))
        for i in range(k):
            q = i * tau / k + layer * 0.5
            m.place(kinds[(count * 3 + layer) % 7], (room * sin(q), y + rng.uniform(-0.006, 0.006), room * cos(q)))
            count += 1
    for r, k in ((0.115, 11), (0.055, 6), (0, 1)):
        for i in range(k):
            q = i * tau / k + r * 9
            m.place(kinds[(count * 3) % 7], (r * sin(q), top + 0.012 + 0.012 * (r < 0.1) + rng.uniform(-0.005, 0.005), r * cos(q)))
            count += 1
    m.lathe(curve([(0, -0.17), (0.09, -0.16), (0.15, -0.1), (0.168, 0.0), (0.12, 0.05), (0, 0.06)], 1), 18, lambda s: shade(s.fill("8a5a50"), 0.3 * noise(s.p, 40, 1)), at=(0, cy, 0), density=0.3)
    m.lathe(
        curve([(0.122, cy - 0.17), (0.175, cy - 0.105), (R, cy), (0.178, cy + 0.1), (0.11, cy + 0.172), (0.072, cy + 0.19)], 2),
        26,
        lambda s: lay(lay(s.fill("cfe6de"), "ffffff", ease(0.86, 0.93, np.cos(s.a + 0.6)) * ease(cy - 0.05, cy + 0.0, s.y) * ease(cy + 0.16, cy + 0.12, s.y)), "7fa39c", 0.6 * ease(cy + 0.165, cy + 0.185, s.y)),
        mat="glass",
    )
    m.lathe(np.vstack((curve([(0.07, cy + 0.184), (0.088, cy + 0.19), (0.09, cy + 0.204), (0.06, cy + 0.226), (0.024, cy + 0.236)], 2), curve([(0.014, cy + 0.244), (0.022, cy + 0.26), (0.014, cy + 0.276), (0, cy + 0.28)], 2))), 26, red, mat="gloss")
    return m


@entry("cook-lucky-cat", "Beckoning cat", (20, 10), "A round cream cat with ginger patches that waves one paw and holds a bowl of noodles. It sits on a vermilion cushion, 0.79 m tall, by a door or at the end of a bar. Faces +Z.", scale="life")
def lucky_cat():
    m = Piece(512, ao=0.05, floor=True)
    with m.at(scale=1.45):
        # Cushion.
        m.pillow(
            (0, 0, 0),
            (0.36, 0.072, 0.33),
            lambda s: lay(shade(s.fill(VERM), 0.05 * noise(s.w, 60, 1) + 0.05 * noise(s.w, 9, 2)), "e9b44a", 0.95 * ease(0.0055, 0.0035, np.abs(s.p[:, 1] - 0.036)) + 0.9 * (s.n[:, 1] > 0.5) * ease(0.004, 0.0025, np.abs(np.maximum(np.abs(s.p[:, 0]) / 0.18, np.abs(s.p[:, 2]) / 0.165) - 0.78) * 0.17)),
            square=0.32,
            puff=0.5,
            n=36,
            rows=6,
            mat="matt",
        )
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.lathe(curve([(0, -0.03), (0.009, -0.028), (0.007, -0.006), (0, 0.004)], 1), 8, "e9b44a", at=(sx * 0.168, 0.036, sz * 0.153), R=spin(np.degrees(np.arctan2(sx, sz))) @ spin(pitch=-70))

        cream, lit = "f6ead2", "fffaf0"

        def coat(p, n):
            up = np.clip(n[:, 1:2] * 0.5 + 0.5, 0, 1)
            c = rgb("d9c2a0") * (1 - up) + rgb(cream) * up
            c = c + (rgb(lit) - c) * np.clip(n[:, 1:2] * 1.4 - 0.5, 0, 1)
            for at, size, tone_ in (((0.085, 0.485, 0.0), (0.075, 0.07, 0.1), "e08a3c"), ((-0.12, 0.2, -0.05), (0.09, 0.1, 0.12), "e08a3c"), ((-0.075, 0.51, -0.06), (0.06, 0.055, 0.08), "4a3a40"), ((0.09, 0.14, -0.12), (0.1, 0.1, 0.08), "4a3a40")):
                f = np.linalg.norm((p - V(*at)) / np.array(size), axis=1)[:, None]
                f = np.clip((1.06 - f) / 0.16, 0, 1)
                c = c + (rgb(tone_) - c) * f * f * (3 - 2 * f)
            return c

        y0 = 0.055
        parts = [
            ball((0, y0 + 0.115, -0.01), (0.132, 0.125, 0.118)),
            ball((0, y0 + 0.2, -0.008), (0.1, 0.1, 0.09)),
            ball((0, y0 + 0.34, 0.012), (0.142, 0.115, 0.115)),
            ball((-0.052, y0 + 0.312, 0.096), (0.034, 0.028, 0.03)),
            ball((0.052, y0 + 0.312, 0.096), (0.034, 0.028, 0.03)),
            ball((0, y0 + 0.306, 0.098), (0.034, 0.026, 0.026)),
            bone((-0.094, y0 + 0.41, 0.0), (-0.112, y0 + 0.478, -0.004), 0.043, 0.012),
            bone((0.094, y0 + 0.41, 0.0), (0.112, y0 + 0.478, -0.004), 0.043, 0.012),
            ball((-0.082, y0 + 0.035, 0.085), (0.048, 0.036, 0.062)),
            ball((0.082, y0 + 0.035, 0.085), (0.048, 0.036, 0.062)),
            bone((-0.1, y0 + 0.2, 0.04), (-0.052, y0 + 0.15, 0.118), 0.034, 0.031),
            bone((0.03, y0 + 0.05, -0.11), (0.125, y0 + 0.062, -0.085), 0.03, 0.028),
            bone((0.125, y0 + 0.062, -0.085), (0.15, y0 + 0.12, -0.05), 0.028, 0.024),
        ]
        field, _, _ = m.blend(parts, 0.0176, coat, soft=0.011)

        def on(x, y, lift=0.0):
            return seat(field, x, y0 + y, 0.4, lift)

        # Face.
        ink = "3a2a30"
        for s in (-1, 1):
            arc = [on(s * 0.062 + 0.026 * cos(q), 0.352 + 0.019 * sin(q), 0.0006) for q in np.linspace(0.12 * pi, 0.88 * pi, 9)]
            m.tube(arc, [0.0032, 0.0052, 0.0052, 0.0032], ink, 6, steps=1)
            m.lathe(curve([(0.021, 0), (0.014, 0.003), (0, 0.004)], 1), 14, "f0a592", at=on(s * 0.092, 0.318, -0.001), R=STAND @ spin(roll=-s * 34))
            for _k, (dy, L) in enumerate(((0.012, 0.075), (-0.004, 0.08), (-0.02, 0.07))):
                a = on(s * 0.07, 0.312 + dy * 0.6, 0.001)
                m.tube([a, a + V(s * L * 0.55, dy * 1.1, -0.004), a + V(s * L, dy * 1.5 - 0.004, -0.024)], [0.0018, 0.0012], ink, 4, steps=2, density=0.3)
            # Inner ears.
            e = V(s * 0.104, y0 + 0.438, 0.034)
            m.sheet_of(np.array([[e + V(-s * 0.026, -0.018, 0.006), e + V(0, -0.024, 0.013), e + V(s * 0.022, -0.018, 0.001)], [e + V(-s * 0.012, 0.006, -0.003), e + V(s * 0.002, 0.004, 0.0015), e + V(s * 0.0145, 0.004, -0.006)], [e + V(s * 0.005, 0.028, -0.016)] * 3]), "f0a592", mat="leaf")
        m.lathe(curve([(0.0115, 0), (0.0095, 0.005), (0, 0.008)], 2), 12, "e2745f", at=on(0, 0.327, -0.001), R=STAND, mat="gloss", shape=lambda a, r, y: (r * np.sin(a) * 1.15, y, r * np.cos(a) * 0.8))
        for s in (-1, 1):
            m.tube([on(0.0, 0.312, 0.0004), on(s * 0.012, 0.301, 0.0004), on(s * 0.026, 0.305, 0.0004)], 0.0022, ink, 5, steps=3)
        # Bib and bell.
        n = 26
        t = np.linspace(-pi, pi, n + 1)
        collar = [(0.103 * sin(q), y0 + 0.248 - 0.016 * cos(q), -0.004 + 0.104 * cos(q)) for q in t[:-1]]
        m.tube(collar, 0.0125, enamel(VERM, chips=0, worn=0.3), 8, closed=True)
        bell_at = on(0, 0.214, 0.012)
        m.lathe(curve([(0, -0.024), (0.013, -0.021), (0.0235, -0.004), (0.02, 0.012), (0.01, 0.02), (0, 0.021)], 2), 16, lambda s: lay(brass()(s), "6b3a1a", 0.9 * ease(0.0035, 0.0018, np.abs(s.y + 0.006)) + 0.9 * ease(0.005, 0.0035, np.hypot(s.x, s.y + 0.012)) * (s.z > 0)), at=bell_at, mat="brass")
        # The held bowl.
        with m.at((-0.022, y0 + 0.118, 0.152), spin(roll=4, pitch=8)):
            m.lathe(
                np.vstack(([(0, 0), (0.022, 0)], curve([(0.024, 0.006), (0.043, 0.02), (0.055, 0.05)], 2), [(0.051, 0.05), (0.046, 0.04)])),
                22,
                lambda s: lay(china("f3ecdc")(s), INDIGO, 0.95 * ease(0.0045, 0.003, np.abs(s.y - 0.041)) + 0.8 * (np.abs(((s.a * 9 / tau) % 1) - 0.5) < 0.16) * ease(0.012, 0.014, s.y) * ease(0.034, 0.032, s.y)),
                mat="gloss",
            )
            m.lathe([(0.047, 0.041), (0.03, 0.049), (0, 0.052)], 18, lambda s: ramp(np.sin(s.r * 700 + 2 * np.sin(s.a * 3)), (-1, "c98a34"), (0.2, "f3cf7a"), (1, "fbe6a6")), density=1.2)
            for q in (0.0, 0.016):
                m.tube([(0.004 + q, 0.05, -0.01), (0.062 + q, 0.108, -0.03)], 0.0032, "a8352a", 5, smooth=False)
            m.lathe([(0, 0), (0.0135, 0), (0.0135, 0.005), (0, 0.006)], 12, lambda s: lay(s.fill("fbf4e4"), "e9788a", 0.9 * ease(0.0025, 0.0012, np.abs(s.r - 0.004 - 0.0011 * (s.a + pi)))), at=(-0.022, 0.05, 0.012), R=spin(pitch=12))
        # The waving arm turns at the shoulder.
        pivot = (0.1, y0 + 0.215, 0.02)
        with m.joint("Paw", pivot):
            arm = [bone(pivot, (0.168, y0 + 0.3, 0.05), 0.033, 0.029), bone((0.168, y0 + 0.3, 0.05), (0.176, y0 + 0.4, 0.062), 0.029, 0.031), ball((0.176, y0 + 0.418, 0.064), (0.036, 0.034, 0.032))]
            m.blend(arm, 0.0176, coat, soft=0.007)
            for x, y, r in ((0.176, 0.408, 0.012), (0.158, 0.431, 0.0065), (0.175, 0.438, 0.0065), (0.193, 0.431, 0.0065)):
                m.lathe(curve([(r, 0), (r * 0.8, r * 0.45), (0, r * 0.6)], 1), 10, "f0a592", at=(x, y0 + y, 0.0945 if r > 0.01 else 0.093), R=STAND)
    m.clip("Wave", {"Paw": {"rotation": [(1.6 * i / 16, 0, 9 - 21 * (0.5 - 0.5 * cos(tau * i / 16)), 0) for i in range(17)]}})
    return m


@entry("cook-perched-gull", "Gull on a post", (32, 10), "A plump gull keeps watch from a roped mooring post, 1.08 m tall. It turns and tilts its head.", scale="life")
def perched_gull():
    m = Piece(512, ao=0.07, floor=True)
    H = 0.74

    def post(s):
        c = ramp(s.y / H, (0, "5a4a38"), (0.25, "8a7050"), (1, "b39a74"))
        c = shade(c, 0.13 * noise(s.p, (46, 3, 46), 2, 2))
        c = lay(c, "4a3828", 0.75 * ease(0.93, 1.0, np.sin(s.a * 5 + 2.4 * noise(s.p, (5, 2, 5), 3))) * ease(-0.2, 0.5, noise(s.p, (9, 3, 9), 5)))
        c = lay(c, "6f8a5a", 0.6 * ease(0.2, 0.06, s.y) * ease(-0.3, 0.5, noise(s.p, 18, 6)))
        c = lay(c, "f4ecda", 0.8 * ease(H - 0.075, H - 0.055, s.y + 0.012 * noise(s.p, 22, 7)))
        ringy = np.sin(s.r * 330 + 2 * noise(s.p, 14, 4))
        return np.where((s.m[:, 1] > 0.8)[:, None], shade(lay(s.fill("e4d6b8"), "a98a5e", 0.55 * ease(0.2, 0.9, ringy)), 0.05 * noise(s.p, 30, 1)), c)

    m.lathe([(0, 0), (0.115, 0), (0.112, 0.2), (0.106, 0.5), (0.104, H - 0.02), (0.092, H), (0, H)], 26, post, shape=lambda a, r, y: (r * (1 + 0.025 * np.cos(3 * a + 1)), y), mat="matt")
    for k in range(3):
        m.tube(ring_path(0.119, 26, 0.44 + 0.034 * k), 0.018, twisted(18), 7, closed=True, mat="matt")
    m.tube([(0.07, 0.47, 0.1), (0.1, 0.4, 0.128), (0.092, 0.28, 0.13), (0.075, 0.2, 0.128)], [0.0175, 0.0175, 0.017, 0.022], twisted(5), 7, steps=2, mat="matt")
    white, grey, ink = "fbf6ea", "9fb0ba", "3a3640"

    def down(p, n):
        up = np.clip(n[:, 1:2] * 0.5 + 0.5, 0, 1)
        return rgb("cdc6b8") * (1 - up) + rgb(white) * up + 8 * np.clip(n[:, 1:2], 0, 1)

    with m.at((0, H, 0), spin(24)):
        for s in (-1, 1):
            m.tube([(s * 0.032, 0.0, 0.012), (s * 0.032, 0.05, 0.004), (s * 0.03, 0.1, -0.006)], [0.0066, 0.006, 0.014], "e8963a", 7, steps=1, density=0.6)
            foot = [(0, -0.018), (0.024, 0.034), (0.009, 0.029), (0, 0.043), (-0.009, 0.029), (-0.024, 0.034)]
            with m.at((s * 0.034, 0, 0.014), spin(s * 12)):
                m.prism(foot, [(0, 0), (0, 0.004), (0.002, 0.007)], "e8963a", density=0.8)
        # A long low body, deep chest and a short upright neck.
        m.blend([ball((0, 0.158, -0.03), (0.078, 0.07, 0.135), spin(pitch=-14)), ball((0, 0.178, 0.05), (0.068, 0.072, 0.066)), bone((0, 0.2, 0.056), (0, 0.262, 0.066), 0.052, 0.044)], 0.0125, down, soft=0.014)
        for s in (-1, 1):
            # Each wing lies close along the side and its dark tip crosses the tail.
            rows = []
            for t in np.linspace(0, 1, 10):
                h = 0.05 * np.sin(pi * np.clip(t * 0.9 + 0.07, 0, 1)) ** 0.7
                mid = V(s * (0.070 + 0.014 * np.sin(pi * min(1, t * 1.3)) - 0.056 * t**2.2), 0.192 - 0.062 * t, 0.05 - 0.285 * t)
                rows.append([mid + V(s * (0.012 * (1 - q * q) - 0.03 * max(q, 0) ** 2), q * h, 0) for q in np.linspace(-1, 1, 6)])

            def feathers(q):
                t, v = q.v, q.u
                c = ramp(t, (0, "b4c2ca"), (0.5, grey), (0.7, "8494a0"), (0.76, ink))
                bars = np.abs(((t * 10 + 1.4 * np.abs(v - 0.5)) % 1) - 0.5)
                c = lay(c, "e9eef0", 0.6 * ease(0.42, 0.49, bars) * (t < 0.72))
                c = lay(c, "fbf6ea", 0.95 * ease(0.03, 0.015, np.abs(t - 0.9)))
                return c

            m.sheet_of(np.array(rows), feathers, 0.012, density=1.3, crease=75)
        m.sheet_of(np.array([[(x * (0.6 + 0.4 * t), 0.128 - 0.016 * t, -0.13 - 0.085 * t) for x in (-0.034, -0.012, 0.012, 0.034)] for t in (0, 0.5, 1)]), lambda s: shade(s.fill(white), -0.12 * np.abs(np.sin(s.p[:, 0] * 130))), 0.008)
        with m.joint("Head", (0, 0.258, 0.064)):
            m.blend([ball((0, 0.296, 0.076), (0.047, 0.043, 0.058)), bone((0, 0.252, 0.064), (0, 0.286, 0.07), 0.043, 0.042), bone((0, 0.29, 0.1), (0, 0.284, 0.13), 0.026, 0.017)], 0.0105, down, soft=0.01)

            def beak(q):
                c = lay(q.fill("f0ae38"), "fbd27a", 0.6 * ease(0.2, 0.9, q.n[:, 1]))
                c = lay(c, "b98a2a", 0.8 * ease(0.0022, 0.001, np.abs(q.p[:, 1] - 0.281 + 0.12 * np.maximum(q.p[:, 2] - 0.175, 0))) * (q.p[:, 2] < 0.196))
                return lay(c, "c8402f", 0.95 * ease(0.0095, 0.007, np.hypot(q.p[:, 2] - 0.186, q.p[:, 1] - 0.27)))

            m.tube([(0, 0.283, 0.128), (0, 0.283, 0.155), (0, 0.281, 0.182), (0, 0.273, 0.2), (0, 0.262, 0.207)], [0.0175, 0.0145, 0.0135, 0.0105, 0.0045], beak, 10, steps=2, squash=1.1, ref=(1, 0, 0), mat="gloss", density=1.4)
            for s in (-1, 1):
                with m.at((s * 0.0435, 0.303, 0.094), spin(s * 74, -6) @ STAND):
                    m.lathe(curve([(0.0092, 0), (0.0078, 0.0036), (0, 0.0052)], 2), 12, lambda q: lay(q.fill("2a2430"), "ffffff", ease(0.0024, 0.0014, np.hypot(q.x + 0.0022, q.z + 0.0024))), mat="gloss")
                    m.lathe([(0.0108, -0.001), (0.0102, 0.0018), (0.0084, 0.0022)], 12, "d8703a", density=0.6)
    keys = [(0, 0, 0, 0), (0.8, 0, 0, 0), (1.1, 42, 4, 0), (2.2, 42, 4, 0), (2.45, 38, -6, 14), (3.1, 38, -6, 14), (3.5, -34, 2, 0), (4.6, -34, 2, 0), (4.8, -30, 10, -10), (5.3, -30, 10, -10), (5.7, 0, 0, 0), (6.0, 0, 0, 0)]
    m.clip("Look about", {"Head": {"rotation": keys}})
    return m


# Dividers, rugs and mats


@entry(
    "cook-room-divider",
    "Room divider",
    (24, 12),
    scale="life",
    trattoria="An oak trellis with climbing leaves over a planter, 1 m wide and 1.48 m tall. Lengths line up along X.",
    diner="Reeded glass in a chrome frame over a turquoise base.",
    noodle="A walnut lattice backed with paper.",
    harbour="Navy boards between white posts, with two swags of rope above.",
)
def room_divider(look):
    m = Piece(1024, ao=0.1, floor=True, rough={"glass-alpha": 0.42})
    if look == "trattoria":
        oak, up = timber("b98048", seed=2, worn=0.8), timber("b98048", along="y", seed=3, worn=0.8)
        for y in (0.03, 0.135, 0.24):
            for s in (-1, 1):
                m.box((0, y, s * 0.118), (0.94, 0.1, 0.024), oak, 0.007)
                m.box((s * 0.458, y, 0), (0.024, 0.1, 0.22), timber("b98048", along="z", seed=4), 0.006, density=0.7)
        for s in (-1, 1):
            m.box((s * 0.462, 0, 0), (0.056, 1.43, 0.056), up, 0.01)
            m.lathe(curve([(0.022, 0), (0.034, 0.012), (0.03, 0.034), (0, 0.048)], 2), 14, up, at=(s * 0.462, 1.43, 0))
        m.box((0, 1.34, 0), (0.88, 0.05, 0.042), oak, 0.009)
        m.flat([(-0.44, 0.106), (0.44, 0.106), (0.44, -0.106), (-0.44, -0.106)], 0.31, lambda s: shade(s.fill("5a3f2a"), 0.3 * noise(s.p, 50, 1)), mat="matt", density=0.5)
        lath = timber("cf9a5e", along="y", seed=6)
        y0, y1, w = 0.31, 1.345, 0.432
        for k in range(-7, 8):
            for s in (-1, 1):
                # Clip each 45 degree lath to the opening.
                c = k * 0.17
                pts = []
                for t in np.linspace(-1.2, 1.2, 241):
                    x, y = c + t, (y0 + y1) / 2 + s * t
                    if abs(x) <= w and y0 <= y <= y1:
                        pts.append((x, y))
                if len(pts) > 12:
                    (xa, ya), (xb, yb) = pts[0], pts[-1]
                    m.beam((xa, ya, s * 0.0065), (xb, yb, s * 0.0065), 0.026, 0.012, lath, 0.003, density=0.7)
        rng = Random(5)
        kinds = []
        for k in range(2):
            p = m.part()
            vine_leaf(p, 0.05 - 0.008 * k)
            kinds.append(p)
        for x0, tall, sway in ((-0.3, 0.86, 0.1), (0.02, 0.62, -0.09), (0.31, 0.95, -0.12)):
            pts = [(x0 + sway * np.sin(t * 5.2), 0.31 + tall * t, 0.024 * np.cos(t * 7)) for t in np.linspace(0, 1, 9)]
            m.tube(pts, [0.0085, 0.004], "6b7f3a", 5, steps=2, density=0.5)
            for i in range(17):
                t = 0.03 + 0.97 * i / 16
                side = (-1) ** i
                face = 1 if i % 3 else -1
                at = (x0 + sway * np.sin(t * 5.2) + side * 0.02, 0.31 + tall * t, 0.022 * face)
                R = (np.eye(3) if face > 0 else spin(180)) @ spin(side * face * rng.uniform(20, 70)) @ spin(pitch=rng.uniform(48, 84))
                m.place(kinds[i % 2], at, R, rng.uniform(0.85, 1.15), tint=[rng.uniform(215, 255)] * 3)
    elif look == "diner":
        base = enamel(TURQ, seed=2, chips=0.2)
        m.box((0, 0, 0), (0.98, 0.09, 0.15), iron(), 0.004, bottom=False, density=0.5)
        m.box((0, 0.085, 0), (1.0, 0.63, 0.19), base, 0.012)
        for s in (-1, 1):
            m.box((0, 0.15, s * 0.097), (1.0, 0.035, 0.012), ribbed("cfd7d8"), 0.003, mat="steel", density=0.8)
            m.box((0, 0.60, s * 0.097), (1.0, 0.035, 0.012), ribbed("cfd7d8"), 0.003, mat="steel", density=0.8)
        m.slab((0, 0.71, 0), (1.0, 0.034, 0.23), chrome(), r=0.014, b=0.01, mat="steel")
        m.tube([(x, 1.105 - z, 0) for x, z in rounded(0.93, 0.66, 0.1, 7)], 0.021, chrome(), 9, closed=True, mat="steel")
        for x in (-0.28, 0.28):
            m.lathe([(0.03, 0), (0.028, 0.01), (0.02, 0.02), (0.02, 0.05)], 14, chrome(), at=(x, 0.742, 0), mat="steel", density=0.7)
        x = np.linspace(-0.452, 0.452, 73)
        half = np.where(np.abs(x) > 0.365, 0.317 - 0.087 + np.sqrt(np.clip(0.087**2 - (np.abs(x) - 0.365) ** 2, 0, None)), 0.317)
        z = 0.0055 * np.cos(np.arange(73) * pi)
        for s in (-1, 1):
            m.grid(
                np.array([np.column_stack((x, 1.105 + k * half, s * 0.008 + z)) for k in (-1, 1)]),
                lambda q: lay(lay(q.fill("86cfc6"), "eafff8", 0.55 * ease(0.2, 0.9, np.sin(q.p[:, 0] * 250))), "ffffff", 0.75 * ease(0.055, 0.045, np.abs((q.p[:, 0] + 0.6 * q.p[:, 1] - 0.62 + 0.21) % 0.42 - 0.21))),
                mat="glass",
                flip=s < 0,
                crease=20,
                density=0.6,
            )
        with m.at((0, 1.105, 0)):
            star_ = [((0.075 if i % 2 == 0 else 0.022) * sin(i * pi / 4), (0.075 if i % 2 == 0 else 0.022) * cos(i * pi / 4)) for i in range(8)]
            plaque(m, star_, [(0.003, -0.014), (0, -0.01), (0, 0.01), (0.003, 0.014)], enamel(CHERRY, chips=0), mat="gloss", density=1.2)
    elif look == "noodle":
        wood, up = timber("6a3b28", seed=3, lit="a56c48"), timber("6a3b28", along="y", seed=4, lit="a56c48")
        for s in (-1, 1):
            m.box((s * 0.47, 0, 0), (0.06, 1.45, 0.06), up, 0.01)
            m.box((s * 0.47, 0, 0), (0.06, 0.045, 0.32), timber("6a3b28", along="z", seed=5, lit="a56c48"), 0.012)
        for y, h in ((0.09, 0.055), (0.52, 0.045), (1.375, 0.06)):
            m.box((0, y, 0), (0.885, h, 0.048), wood, 0.008)
        m.box((0, 0.14, 0), (0.885, 0.385, 0.02), timber("8a5236", along="y", plank=0.11, seed=7, lit="b57a52"), 0.003)

        def paper(s):
            c = shade(s.fill(PAPER), 0.035 * noise(s.w, 6, 1) + 0.03 * noise(s.w, 70, 2))
            return lay(c, "d9c596", 0.4 * ease(0.25, 0.7, noise(s.w, (26, 34, 26), 4)))

        m.box((0, 0.56, 0), (0.885, 0.82, 0.008), paper, 0.001)
        for s in (-1, 1):
            for k in (-1, 0, 1):
                m.box((k * 0.222, 0.56, s * 0.011), (0.018, 0.82, 0.015), up, 0.003, density=0.8)
            for y in (0.70, 0.86, 1.02, 1.18):
                m.box((0, y, s * 0.010), (0.885, 0.018, 0.013), wood, 0.003, density=0.8)
        for s in (-1, 1):
            m.lathe(curve([(0.024, 0), (0.026, 0.01), (0, 0.016)], 1), 12, brass(), at=(s * 0.47, 1.448, 0), mat="brass")
    else:
        white, navy = enamel("f1eadb", under="b98d5c", chips=1.0, seed=2), None
        from cook_counters import boards

        navy = boards(NAVY, width=0.105, seed=3)
        m.box((0, 0.07, 0), (0.90, 0.66, 0.05), navy, 0.006)
        m.slab((0, 0.725, 0), (0.92, 0.04, 0.12), planked(width=0.2), r=0.016, b=0.01, soft=2)
        m.box((0, 0.02, 0), (0.90, 0.07, 0.075), white, 0.008)
        for s in (-1, 1):
            m.box((s * 0.458, 0, 0), (0.084, 1.18, 0.084), white, 0.012)
            m.lathe(curve([(0.05, 0), (0.054, 0.012), (0.036, 0.024), (0.024, 0.032), (0.046, 0.056), (0.052, 0.086), (0.036, 0.118), (0, 0.13)], 2), 20, enamel(NAVY, seed=4), at=(s * 0.458, 1.178, 0), mat="gloss")
            for y in (0.92, 1.09):
                m.tube([(s * 0.458 + 0.05 * sin(a), y, 0.05 * cos(a)) for a in np.linspace(0, tau, 15)[:-1]], 0.012, brass(), 7, closed=True, mat="brass", density=0.7)
        for y in (0.92, 1.09):
            m.tube([(x, y - 0.075 * (1 - (x / 0.41) ** 2), 0) for x in np.linspace(-0.41, 0.41, 11)], 0.0165, twisted(17), 8, steps=1, ends=(False, False), mat="matt")
        port = m.part()
        port.tube(ring_path(0.115, 26, 0, 0), 0.0155, brass(), 8, closed=True, mat="brass")
        port.lathe([(0.105, 0.0), (0, 0.006)], 26, lambda s: lay(ramp(s.p[:, 2], (-0.1, "a9d3dc"), (0.1, "3f7f9a")), "f3fbf6", 0.8 * ease(0.016, 0.006, np.abs(s.p[:, 0] * 0.7 + s.p[:, 2] * 0.7 + 0.03))), R=STAND, mat="gloss")
        for i in range(8):
            a = i * pi / 4 + pi / 8
            port.lathe([(0.0062, 0), (0.0045, 0.0035), (0, 0.004)], 7, iron(), at=(0.115 * sin(a), 0.115 * cos(a), 0.0135), R=STAND, density=0.6)
        m.place(port, (0, 0.40, 0.028))
        m.place(port, (0, 0.40, -0.028), spin(180))
    return m


def rug(m, W, D, h, paint, edge, *, r=0.012, b=0.006):
    """A flat face at full resolution, with thin plain edges that don't crowd the sheet."""
    o = rounded(W, D, r, 4)
    m.flat(inset(o[::-1], b)[::-1], h, paint)
    P = np.array([np.column_stack((q[:, 0], np.full(len(q), y), q[:, 1])) for q, y in ((o, 0.0), (o, h - b), (inset(o[::-1], b)[::-1], h))])
    m.grid(np.concatenate((P, P[:, :1]), 1), edge, density=0.12)


def fringe(m, x, z0, z1, tone, count=46, L=0.055):
    """Knotted threads along one end of a rug, reaching out in the direction of x."""
    s = np.sign(x)
    z = np.linspace(z0, z1, count * 2 + 1)
    out = np.where(np.arange(len(z)) % 2 == 0, 0.35, 1.0) * L * (1 + 0.12 * np.sin(np.arange(len(z)) * 2.3))
    P = np.array([np.column_stack((np.full(len(z), x), np.full(len(z), 0.008), z)), np.column_stack((x + s * out, np.full(len(z), 0.0025), z + 0.004 * np.sin(np.arange(len(z)) * 1.7)))])
    m.grid(P, lambda q: shade(lay(q.fill(tone), tint(tone, -0.3), 0.7 * q.v), 0.2 * np.sin(q.p[:, 2] * 900)), mat="leaf", flip=s < 0, crease=80, density=0.45)


def woven(c, s, k=0.05):
    return shade(c, k * np.sin(s.p[:, 0] * 520) * np.sin(s.p[:, 2] * 520) + 0.04 * noise(s.p, 6, 1) + 0.05 * noise(s.p, (60, 60, 9), 2))


@entry(
    "cook-dining-rug",
    "Dining room rug",
    (20, 48),
    scale="life",
    trattoria="Terracotta, cream and olive bands with diamond motifs and a knotted fringe, 1.9 × 1.3 m.",
    diner="A black and cream chequered border around a turquoise field with cherry stars.",
    noodle="Indigo with a white hemp-leaf lattice and vermilion border.",
    harbour="Broad blue and white stripes bound in rope.",
)
def dining_rug(look):
    m = Piece(1024, ao=0.0, mat="matt")
    W, D = 1.8, 1.26

    def field(s):
        x, z = s.p[:, 0], s.p[:, 2]
        ex, ez = W / 2 - np.abs(x), D / 2 - np.abs(z)
        e = np.minimum(ex, ez)
        if look == "trattoria":
            c = s.fill("ead7b0")
            q = np.abs(x)
            for lo, hi, tone in ((0.0, 0.06, "b8573a"), (0.06, 0.075, "6d7a3c"), (0.215, 0.23, "6d7a3c"), (0.23, 0.36, "b8573a"), (0.36, 0.375, "6d7a3c"), (0.53, 0.545, "b8573a"), (0.545, 0.64, "6d7a3c"), (0.64, 0.655, "b8573a"), (0.80, 0.9, "b8573a")):
                c = np.where(((q >= lo) & (q < hi))[:, None], rgb(tone), c)
            for mid, half, size, tone in ((0.145, 0.055, 0.14, "b8573a"), (0.295, 0.05, 0.126, "ead7b0"), (0.452, 0.06, 0.14, "3f6f78"), (0.592, 0.036, 0.09, "ead7b0"), (0.727, 0.055, 0.14, "b8573a")):
                u, v = np.abs(q - mid) / half, np.abs((z / size) % 1 - 0.5) * 2
                d = u + v
                c = np.where((d < 0.92)[:, None], rgb(tone), c)
                c = np.where((d < 0.5)[:, None], rgb("ead7b0") if tone != "ead7b0" else rgb("8a3f28"), c)
                c = np.where((d < 0.22)[:, None], rgb("6d7a3c"), c)
            return woven(c, s)
        if look == "diner":
            c = s.fill("3f9f9c")
            u, v = x / 0.09, z / 0.09
            chk = (np.floor(u) + np.floor(v)) % 2
            c = np.where((e < 0.18)[:, None], np.where((chk == 0)[:, None], rgb("2b2830"), rgb("f3e3c0")), c)
            c = np.where(((e >= 0.18) & (e < 0.205))[:, None], rgb("b7323a"), c)
            c = np.where(((e >= 0.205) & (e < 0.217))[:, None], rgb("f3e3c0"), c)
            for cx, cz, k in ((0, 0, 1.0), (-0.42, 0.0, 0.62), (0.42, 0.0, 0.62), (-0.21, 0.24, 0.4), (0.21, -0.24, 0.4), (-0.21, -0.24, 0.4), (0.21, 0.24, 0.4), (-0.56, 0.24, 0.3), (0.56, -0.24, 0.3), (-0.56, -0.24, 0.3), (0.56, 0.24, 0.3)):
                a, r = np.arctan2(x - cx, z - cz), np.hypot(x - cx, z - cz) / k
                star = 0.05 + 0.135 * np.abs(np.cos(2 * a)) ** 5 + 0.055 * np.abs(np.sin(2 * a)) ** 7
                c = np.where((r < star + 0.014)[:, None], rgb("f3e3c0"), c)
                c = np.where((r < star)[:, None], rgb("b7323a" if k > 0.5 else "f3e3c0"), c)
                c = np.where((r < 0.03)[:, None], rgb("eeb32c"), c)
            return woven(c, s)
        if look == "noodle":
            c = s.fill(INDIGO)
            k = 0.18
            line = np.full(len(x), 9.0)
            for rot_ in (0, pi / 3, 2 * pi / 3):
                u = (x * cos(rot_) + z * sin(rot_)) / (k * 0.866)
                line = np.minimum(line, np.abs(u - np.round(u)) * k * 0.866)
                u = (x * cos(rot_ + pi / 6) + z * sin(rot_ + pi / 6)) / (k * 0.5)
                line = np.minimum(line, np.abs(u - np.round(u)) * k * 0.5)
            c = lay(c, "e9e2cc", 0.85 * ease(0.0068, 0.0042, line))
            c = np.where((e < 0.13)[:, None], rgb(VERM), c)
            c = np.where(((e >= 0.115) & (e < 0.13))[:, None], rgb("e9e2cc"), c)
            u = np.where(ez < ex, x, z) / 0.09
            dash = np.abs(u - np.round(u)) * 2 + np.abs(e - 0.062) / 0.034
            c = np.where(((dash < 1.0) & (e < 0.1))[:, None], rgb("e9e2cc"), c)
            c = np.where(((dash < 0.55) & (e < 0.1))[:, None], rgb(INDIGO), c)
            return woven(c, s)
        band = np.floor((z + 0.09) / 0.18).astype(int)
        c = np.where((band % 2 == 0)[:, None], rgb("f1e9d6"), rgb("3f6ea3"))
        w = np.abs(((z + 0.09) / 0.18) % 1 - 0.5) * 0.18
        c = np.where(((band % 2 == 0) & (np.abs(w - 0.068) < 0.0045))[:, None], rgb("3f6ea3"), c)
        return woven(c, s)

    rug(m, W, D, 0.014, field, {"trattoria": "b8573a", "diner": "b7323a", "noodle": "a8362a", "harbour": "3f6ea3"}[look])
    if look == "harbour":
        # Four lengths of rope, crossing at the corners.
        for k in (-1, 1):
            m.tube([(-W / 2 - 0.028, 0.017, k * D / 2), (W / 2 + 0.028, 0.017, k * D / 2)], 0.0165, twisted(34), 8, smooth=False, density=0.75)
            m.tube([(k * W / 2, 0.019, -D / 2 - 0.028), (k * W / 2, 0.019, D / 2 + 0.028)], 0.0165, twisted(24), 8, smooth=False, density=0.75)
    elif look == "diner":
        for k in (-1, 1):
            m.tube([(-W / 2 + 0.004, 0.0085, k * D / 2), (W / 2 - 0.004, 0.0085, k * D / 2)], 0.0095, "b7323a", 7, smooth=False, density=0.15)
            m.tube([(k * W / 2, 0.0085, -D / 2 + 0.004), (k * W / 2, 0.0085, D / 2 - 0.004)], 0.0095, "b7323a", 7, smooth=False, density=0.15)
    else:
        for k in (-1, 1):
            fringe(m, k * (W / 2 - 0.004), -D / 2 + 0.01, D / 2 - 0.01, {"trattoria": "ead7b0", "noodle": "e9e2cc"}[look])
    return m


@entry("cook-doormat", "Welcome mat", (18, 46), "A bristly coir mat with WELCOME between a knife and fork, 0.8 × 0.5 m. Reads from +Z.", scale="life")
def doormat():
    m = Piece(1024, ao=0.0, mat="matt")
    art = Art(0.8, 0.5, 1100)
    ink = "4a3024"
    art.text("WELCOME", 0, 0, 0.1, ink, bold=2.2, space=2.9)
    # A fork above and a knife below, laid along the lines.
    y = 0.138
    art.line([(-0.17, y), (0.09, y)], ink, 0.017).line([(-0.17, y), (-0.1, y)], ink, 0.024)
    art.poly([(0.085, y - 0.008), (0.105, y - 0.03), (0.122, y - 0.03), (0.122, y + 0.03), (0.105, y + 0.03), (0.085, y + 0.008)], ink)
    for d in (-0.0245, 0, 0.0245):
        art.line([(0.12, y + d), (0.178, y + d)], ink, 0.011)
    art.line([(-0.17, -y), (-0.04, -y)], ink, 0.021)
    art.poly([(-0.03, -y - 0.012), (0.18, -y - 0.012), (0.176, -y + 0.004), (0.14, -y + 0.02), (-0.03, -y + 0.02)], ink)

    def coir(s):
        c = shade(s.fill("c08f52"), 0.17 * noise(s.p, 170, 1, 1) + 0.1 * noise(s.p, 60, 2) + 0.05 * noise(s.p, 5, 3))
        top = s.m[:, 1] > 0.7
        x, z = s.p[:, 0], s.p[:, 2]
        e = np.minimum(0.4 - np.abs(x), 0.25 - np.abs(z))
        j = 0.0025 * noise(s.p, 150, 5, 1)
        c = lay(c, ink, 0.88 * top * ease(0.0075, 0.0055, np.abs(e - 0.036 + j)))
        c = art.over(c, x + j, -z + j, 0.9 * top)
        return lay(c, "8a5f32", 0.5 * ~top)

    rug(m, 0.8, 0.5, 0.024, coir, lambda s: shade(s.fill("94652f"), 0.2 * noise(s.p, 120, 1)), r=0.022, b=0.007)
    return m

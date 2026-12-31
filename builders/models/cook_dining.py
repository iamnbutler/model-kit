"""Tables, chairs and bars for the four dining rooms of the cooking game set.

Table tops are level at 0.75 m and fit one tile. Seats are about 0.45 m high and face +Z.
"""

from random import Random

from cook import entry
from cook_counters import FINISH, ribbed
from cook_paint import AXES, CREAM, NAVY, brass, enamel, iron, timber, tint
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
    rgb,
    rounded,
    shade,
    sin,
    spin,
    tau,
    unit,
)
from softform import catmull

TERRA, TOMATO, RUSH = "c1693f", "c23a30", "d8b06a"
CHERRY, TURQ, WHITE = "b7323a", "4fb3b0", "f3ecdc"
WALNUT, INDIGO, VERM, PAPER = "7a4630", "2f3f6b", "c8402f", "f3e6c8"
ROPE, SEA = "cfa970", "3f6ea3"
DARKWOOD = "6b4028"


# Paints shared by the dining rooms


def chrome():
    """Bright plated tube. The light and dark bands of its reflections are painted on."""

    def paint(s):
        k = 0.5 + 0.5 * np.cos(2 * (np.arctan2(s.n[:, 0], s.n[:, 2]) - 0.45))
        round_ = ramp(k, (0, "7d8993"), (0.2, "a5b0b6"), (0.36, "5d6974"), (0.48, "c3cccf"), (0.62, "e9eeec"), (0.8, "aab5ba"), (1, "d9e0e0"))
        up = s.n[:, 1]
        dome = ramp(up, (0.05, "a4afb5"), (0.28, "5d6a75"), (0.42, "8e9aa2"), (0.62, "cfd7d8"), (0.85, "e8edeb"), (1, "c9d2d4"))
        w = ease(0.06, 0.3, up)[:, None]
        c = round_ * (1 - w) + dome * w
        c = lay(c, "5a6570", 0.75 * ease(-0.2, -0.8, up))
        return shade(c, 0.03 * noise(s.w, 26))

    return paint


def vinyl(tone, lit=None):
    """Padded vinyl with a soft sheen on the crowns."""
    lit = lit or tint(tone, 0.5)

    def paint(s):
        c = shade(s.fill(tone), 0.05 * noise(s.w, 9, 1) + 0.03 * noise(s.w, 40, 2))
        c = lay(c, lit, 0.32 * ease(0.45, 1.0, s.n[:, 1]) + 0.18 * ease(0.6, 1, s.n[:, 2]))
        return lay(c, tint(tone, -0.45), 0.45 * ease(0.0, -0.8, s.n[:, 1]))

    return paint


def twisted(count, tone=ROPE, strands=3):
    """Laid rope for a tube: count turns along its length."""

    def paint(s):
        q = np.sin((s.v * count + s.u) * strands * tau)
        c = ramp(q, (-1, tint(tone, -0.42)), (-0.4, tint(tone, -0.1)), (0.5, tone), (1, tint(tone, 0.25)))
        return shade(c, 0.08 * noise(s.w, 60, 3))

    return paint


def gingham(u, v, size, tone=TOMATO, ground="f8eed8"):
    """Three-tone check from two coordinates in metres."""
    a, b = np.floor(u / size) % 2, np.floor(v / size) % 2
    mid = np.asarray(rgb(ground) * 0.5 + rgb(tone) * 0.5)
    c = np.where((a + b == 1)[:, None], mid, np.where((a + b == 2)[:, None], rgb(tone), rgb(ground)))
    # Threads show in the half tones.
    return shade(c, 0.05 * np.sin((u + v) * 900) * (a + b == 1))


def rush(w, d, tone=RUSH):
    """Woven rush: cords wrap each rail and turn along the diagonals."""

    def paint(s):
        side = np.abs(s.p[:, 0]) / w > np.abs(s.p[:, 2]) / d
        q = np.where(side, s.p[:, 2] / d, s.p[:, 0] / w)
        cord = np.sin(q * tau * 13)
        c = ramp(cord, (-1, tint(tone, -0.5)), (-0.3, tint(tone, -0.12)), (0.6, tone), (1, tint(tone, 0.22)))
        c = shade(c, 0.1 * noise(np.column_stack((q * 0.5, s.p[:, 1], np.where(side, s.p[:, 0], s.p[:, 2]))), (60, 20, 14), 2))
        seam = np.abs(np.abs(s.p[:, 0]) / w - np.abs(s.p[:, 2]) / d)
        c = lay(c, tint(tone, -0.45), 0.6 * ease(0.03, 0.0, seam) * (s.n[:, 1] > 0.3))
        return lay(c, "8f9a55", 0.25 * ease(0.3, 0.8, noise(s.p, 11, 5)))

    return paint


def sashiko(tone=INDIGO, stitch="e9e2cc", size=0.05):
    """Indigo cloth with rows of white running stitch crossing at right angles."""

    def paint(s):
        c = shade(s.fill(tone), 0.07 * noise(s.w, 12, 1) + 0.04 * noise(s.w, 90, 2))
        u, v = (s.p[:, 0] + s.p[:, 2]) * 0.7071, (s.p[:, 0] - s.p[:, 2]) * 0.7071
        for a, b in ((u, v), (v, u)):
            line = np.abs(a / size - np.round(a / size)) * size
            dash = np.abs(((b / size * 4) % 1) - 0.5)
            c = lay(c, stitch, 0.9 * ease(0.0028, 0.0014, line) * ease(0.36, 0.28, dash) * (s.n[:, 1] > 0.35))
        return lay(c, tint(tone, 0.35), 0.2 * ease(0.5, 1, s.n[:, 1]))

    return paint


def stripes(a, b, width, along="x", seed=0):
    """Two-colour canvas stripes."""
    k = AXES[along]

    def paint(s):
        q = np.abs((s.w[:, k] / width / 2) % 1 - 0.5) * 2
        c = lay(s.fill(a), b, ease(0.47, 0.53, q))
        c = shade(c, 0.04 * noise(s.w, 9, seed) + 0.03 * noise(s.w, 110, seed + 1))
        return lay(c, "fff8ea", 0.12 * ease(0.5, 1, s.n[:, 1]))

    return paint


def dense(w, d, r, n):
    """n evenly spaced points round a rectangle with round corners, anticlockwise from above."""
    o = rounded(w, d, r, 8)
    o = np.vstack((o, o[:1]))
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
    q = np.linspace(0, t[-1], n + 1)[:-1]
    return np.column_stack([np.interp(q, t, o[:, k]) for k in (0, 1)])


def spline(points, steps=2):
    """A smooth line through (across, up) points on either side of zero."""
    return catmull([(a, b, 0) for a, b in points], steps)[:, :2]


def turned(m, profile, paint, spots, *, n=12, steps=2, **kw):
    """The same turned leg at several places."""
    p = m.part()
    p.lathe(curve(profile, steps), n, paint, **kw)
    for x, z in spots:
        m.place(p, (x, 0, z))


def places(m, y=0.75):
    """A plate and a drink for each diner. The back pair faces the diner on -Z."""
    m.socket("top", (0, y, 0))
    m.socket("plate-front", (-0.05, y, 0.27))
    m.socket("drink-front", (0.36, y, 0.12))
    m.socket("plate-back", (0.05, y, -0.27), 180)
    m.socket("drink-back", (-0.36, y, -0.12), 180)


# Tables


@entry("cook-trattoria-table", "Trattoria table", (28, 24), "A square table under a red check cloth, on turned dark wood legs. Seats two, facing each other along Z.", scale="life")
def trattoria_table():
    m = Piece(1024, ao=0.12, floor=True, mat="matt")
    edge, y0, n = 0.465, 0.751, 80
    o = dense(2 * edge, 2 * edge, 0.03, n)

    def cloth(s):
        x, z = s.p[:, 0], s.p[:, 2]
        hang = np.maximum(y0 - s.p[:, 1], 0)
        side = np.abs(x) > np.abs(z)
        over = s.p[:, 1] < y0 - 0.002
        u = np.where(over & side, np.sign(x) * (edge + hang), x)
        v = np.where(over & ~side, np.sign(z) * (edge + hang), z)
        c = gingham(u + 0.0375, v + 0.0375, 0.075)
        c = shade(c, 0.05 * noise(s.p, 5, 1) + 0.04 * noise(s.p, 70, 2))
        return lay(c, "fff6e2", 0.55 * ease(0.955, 0.965, s.v) * over)

    m.flat(o, y0, cloth, mat="leaf", density=1.3)
    corner = (np.abs(o[:, 0]) * np.abs(o[:, 1])) / edge**2
    out = o / np.maximum(np.abs(o).max(1), 1e-9)[:, None]
    out = np.where(np.abs(out) > 0.93, np.sign(out), 0)
    out = out / np.maximum(np.linalg.norm(out, axis=1), 1)[:, None]
    along = np.arange(n) * tau / n
    fold = np.sin(along * 14 + 0.5) + 0.35 * np.sin(along * 23 + 2)
    rows = []
    for t in (0, 0.03, 0.12, 0.35, 0.62, 0.84, 1.0):
        drop = 0.205 + 0.075 * np.clip(corner, 0, 1) ** 5 + 0.006 * np.sin(along * 9)
        push = 0.01 * min(1, t * 16) + 0.013 * t**1.3 * fold + 0.02 * t * np.clip(corner, 0, 1) ** 4
        q = o + out * push[:, None]
        rows.append(np.column_stack((q[:, 0], y0 - t * drop - 0.002 * (t > 0), q[:, 1])))
    P = np.array(rows)[::-1]
    P = np.concatenate((P, P[:, :1]), 1)
    # One strip per side, so the check stays sharp.
    side = n // 4
    for k in range(4):
        m.grid(P[:, k * side : (k + 1) * side + 1], lambda s: cloth(Flip(s)), mat="leaf", crease=80, density=1.3)
    dark = timber(DARKWOOD, along="y", seed=3)
    m.box((0, 0.70, 0), (0.89, 0.046, 0.89), timber(DARKWOOD, seed=5), 0.008, density=0.5)
    for s in (-1, 1):
        m.box((s * 0.35, 0.60, 0), (0.026, 0.1, 0.66), timber(DARKWOOD, along="z", seed=6), 0.005, density=0.6)
        m.box((0, 0.60, s * 0.35), (0.66, 0.1, 0.026), timber(DARKWOOD, seed=7), 0.005, density=0.6)
    turned(m, [(0, 0), (0.026, 0), (0.034, 0.02), (0.031, 0.045), (0.02, 0.07), (0.024, 0.12), (0.036, 0.26), (0.039, 0.36), (0.028, 0.48), (0.024, 0.52), (0.036, 0.545), (0.036, 0.57), (0.03, 0.59), (0.036, 0.62), (0.036, 0.70)], dark, [(a * 0.35, b * 0.35) for a in (-1, 1) for b in (-1, 1)])
    places(m)
    return m


class Flip:
    """The same dab with its rows counted from the other end."""

    def __init__(self, s):
        self.__dict__.update(s.__dict__)
        self.v = 1 - s.v
        self.fill = s.fill


@entry("cook-diner-table", "Diner table", (28, 26), "Cream laminate flecked with boomerangs, inside a grooved chrome edge on a chrome pedestal. Seats two along Z, or slide a booth to each side.", scale="life")
def diner_table():
    m = Piece(1024, ao=0.12, floor=True)
    rng = Random(11)
    art = Art(0.95, 0.95, 900)
    for i in range(30):
        # Staggered rows, each shape turned its own way.
        row, col = divmod(i, 5)
        x, z = (col - 2 + 0.25 * (-1) ** row) * 0.185 + rng.uniform(-0.02, 0.02), (row - 2.5) * 0.155 + rng.uniform(-0.02, 0.02)
        a, k = rng.uniform(0, tau), rng.uniform(0.034, 0.042)
        bow = [(k * (0.95 - 1.15 * t * t), k * t) for t in np.linspace(-1, 1, 9)]
        pts = [(x + u * cos(a) - v * sin(a), z + u * sin(a) + v * cos(a)) for u, v in bow]
        art.line(pts, ("c4474a", "3f9f9c", "e0a63a")[i % 3], 0.016)
        art.oval(x - 0.03 * cos(a), z - 0.03 * sin(a), 0.006, 0.006, ("3f9f9c", "e0a63a", "c4474a")[i % 3])

    def laminate(s):
        c = shade(s.fill("efe0be"), 0.03 * noise(s.p, 6, 1))
        c = art.over(c, s.x, s.z)
        return c

    m.slab((0, 0.694, 0), (0.97, 0.052, 0.97), ribbed("cfd7d8"), r=0.15, b=0.008, seg=7, soft=2, mat="steel", density=0.5)
    m.slab((0, 0.742, 0), (0.944, 0.008, 0.944), "e3d3b0", r=0.137, b=0.003, seg=7, bottom=False, top=False, mat="gloss", density=0.12)
    m.flat(rounded(0.938, 0.938, 0.134, 7), 0.75, laminate, mat="gloss", density=1.5)
    m.lathe(np.vstack((curve([(0, 0.0), (0.24, 0.0), (0.268, 0.006), (0.274, 0.022), (0.24, 0.042), (0.14, 0.062), (0.066, 0.092), (0.046, 0.14)], 2), [(0.046, 0.6)], curve([(0.05, 0.62), (0.075, 0.655), (0.15, 0.68), (0.24, 0.694)], 2))), 30, chrome(), mat="steel")
    for y in (0.16, 0.585):
        m.lathe([(0.046, y - 0.012), (0.054, y - 0.008), (0.054, y + 0.008), (0.046, y + 0.012)], 24, vinyl(CHERRY), mat="gloss")
    places(m)
    return m


@entry("cook-noodle-table", "Noodle bar table", (30, 25), "A thick walnut top pegged to two slab legs, with a stitched indigo runner across the middle. Seats two along Z.", scale="life")
def noodle_table():
    m = Piece(1024, ao=0.12, floor=True)
    wood = timber(WALNUT, plank=0.3, seed=3, lit="b57a52")
    keys = Art(0.96, 0.95, 700)
    for x, z in ((-0.34, 0.15), (0.34, -0.15)):
        keys.poly([(x - 0.036, z + 0.02), (x, z + 0.008), (x + 0.036, z + 0.02), (x + 0.036, z - 0.02), (x, z - 0.008), (x - 0.036, z - 0.02)], "d7a368")
    m.slab((0, 0.688, 0), (0.96, 0.062, 0.95), lambda s: keys.over(wood(s), s.x, s.z, 0.9 * (s.m[:, 1] > 0.8)), r=0.028, b=0.013, soft=2)
    legs = timber("6a3b28", along="y", plank=0.2, seed=8, lit="a56c48")
    for s in (-1, 1):
        m.slab((s * 0.31, 0, 0), (0.075, 0.69, 0.68), legs, r=0.02, b=0.008)
        m.slab((s * 0.31, 0, 0), (0.105, 0.05, 0.78), legs, r=0.018, b=0.01)
        m.slab((s * 0.31, 0.64, 0), (0.105, 0.05, 0.78), legs, r=0.018, b=0.01)
        m.box((s * 0.395, 0.335, 0), (0.026, 0.13, 0.034), timber("d7a368", along="y"), 0.006, R=spin(roll=s * 4))
    m.box((0, 0.36, 0), (0.86, 0.085, 0.052), timber("6a3b28", seed=9, lit="a56c48"), 0.009)
    # The runner lies on the boards and hangs over both ends.
    w = 0.15
    path = [(-0.491, 0.60), (-0.491, 0.68), (-0.486, 0.738), (-0.47, 0.7535), (0, 0.7535), (0.47, 0.7535), (0.486, 0.738), (0.491, 0.68), (0.491, 0.60)]
    P = np.array([[(x, y, z) for x in np.linspace(-w, w, 5)] for z, y in path])

    def runner(s):
        c = shade(s.fill(INDIGO), 0.08 * noise(s.p, 11, 1) + 0.04 * noise(s.p, 90, 2))
        d = np.where(np.abs(s.p[:, 2]) > 0.475, np.abs(s.p[:, 2]) + 0.75 - s.p[:, 1], np.abs(s.p[:, 2]))
        for k in (0.118, 0.128):
            c = lay(c, "efe7d2", 0.9 * ease(0.0035, 0.0018, np.abs(np.abs(s.p[:, 0]) - k)) * (k > 0.12) + 0.75 * ease(0.0022, 0.001, np.abs(np.abs(s.p[:, 0]) - k)) * (np.abs((d / 0.02) % 1 - 0.5) < 0.3) * (k < 0.12))
        u, v = (s.p[:, 0] + d) / 0.075, (s.p[:, 0] - d) / 0.075
        for a, b in ((u, v), (v, u)):
            c = lay(c, "efe7d2", 0.85 * ease(0.034, 0.018, np.abs(a - np.round(a))) * (np.abs((b * 5) % 1 - 0.5) < 0.3) * (np.abs(s.p[:, 0]) < 0.108))
        return lay(c, "efe7d2", 0.8 * (np.abs(d - 0.62) < 0.006))

    m.sheet_of(P, runner, crease=60)
    places(m, 0.754)
    return m


def planked(tone="e9dfc8", width=0.105, seed=0, gap="8f8166"):
    """Pale painted boards running along X, worn through to the timber at their edges."""

    def paint(s):
        i = np.floor(s.p[:, 2] / width + 0.5)
        d = np.abs(s.p[:, 2] / width - np.round(s.p[:, 2] / width - 0.5) - 0.5) * width
        c = shade(s.fill(tone), 0.06 * np.sin(i * 5.3 + seed) + 0.05 * noise(s.p, (4, 40, 60), seed, 2))
        c = lay(c, "b99467", 0.55 * ease(0.35, 0.75, noise(s.p, (5, 30, 34), seed + 1)) * ease(0.03, 0.004, d))
        return lay(c, gap, 0.85 * ease(0.0042, 0.0014, d))

    return paint


def staves(count, tone, seed=0):
    """Upright barrel staves."""

    def paint(s):
        q = s.a * count / tau
        d = np.abs(q - np.round(q)) * s.r * tau / count
        c = shade(s.fill(tone), 0.1 * np.sin(np.floor(q + 0.5) * 4.7 + seed) + 0.07 * noise(s.p, (40, 2.5, 40), seed, 2))
        c = lay(c, tint(tone, 0.3), 0.35 * ease(0.012, 0.005, d) * ease(0.003, 0.005, d))
        return lay(c, "4a3322", 0.85 * ease(0.0042, 0.0014, d))

    return paint


@entry("cook-harbour-table", "Barrel table", (24, 26), "A round boarded top edged in rope, set on an old brass-hooped barrel. A faded compass is painted in the middle.", scale="life")
def harbour_table():
    m = Piece(1024, ao=0.12, floor=True)
    star = Art(0.6, 0.6, 1000)
    for k in range(16):
        a, long = k * tau / 16, (0.225, 0.1, 0.155, 0.1)[k % 4]
        if k % 2 == 0:
            for side, c in ((-1, "24506f"), (1, "6b9ab0")):
                b = a + side * pi / 8
                star.poly([(0, 0), (long * sin(a), long * cos(a)), (0.05 * sin(b), 0.05 * cos(b))], c)
    ring = Art(0.6, 0.6, 1000)
    t = np.linspace(0, tau, 60)
    ring.line([(0.245 * sin(a), 0.245 * cos(a)) for a in t], "2f5673", 0.007)
    ring.line([(0.262 * sin(a), 0.262 * cos(a)) for a in t], "2f5673", 0.003)
    base = planked()

    def boards(s):
        c = base(s)
        up = s.m[:, 1] > 0.8
        fade = 0.95 * ease(-1.0, -0.2, noise(s.p, 16, 6, 2)) * up
        return star.over(ring.over(c, s.x, s.z, fade), s.x, s.z, fade)

    m.lathe([(0, 0.692), (0.456, 0.692), (0.468, 0.70)], 40, planked(), density=0.5)
    m.lathe([(0.468, 0.70), (0.468, 0.738)], 40, boards, density=0.3)
    m.lathe([(0.468, 0.738), (0.456, 0.75), (0, 0.75)], 40, boards, density=1.4)
    a = np.linspace(0, tau, 37)[:-1]
    m.tube([(0.474 * sin(q), 0.717, 0.474 * cos(q)) for q in a], 0.0235, twisted(52), 8, closed=True, mat="matt", density=0.6)
    m.lathe(curve([(0.225, 0.0), (0.262, 0.1), (0.292, 0.24), (0.3, 0.345), (0.292, 0.45), (0.262, 0.59), (0.23, 0.692)], 2), 30, staves(16, "a9794a"))
    for y, r in ((0.045, 0.244), (0.16, 0.279), (0.53, 0.279), (0.645, 0.246)):
        slope = 0.007 * (-1 if y > 0.35 else 1)
        m.lathe([(r - slope, y - 0.021), (r + 0.007 - slope, y - 0.018), (r + 0.007 + slope, y + 0.018), (r + slope, y + 0.021)], 30, brass("d9a540"), mat="brass")
    places(m)
    return m


# Chairs


def slat(m, y, h, x, z, bow, paint, thick=0.018, crown=0.0, lean=0.0, n=8):
    """A curved back rail between two posts."""
    u = np.linspace(-1, 1, n + 1)
    rows = []
    for t in np.linspace(0, 1, 3):
        rows.append(np.column_stack((u * x, y + h * t + crown * t * (1 - u * u), z - bow * (1 - u * u) - lean * t)))
    P = np.array(rows)
    a, b = P + V(0, 0, thick / 2), P - V(0, 0, thick / 2)
    m.grid(a, paint)
    m.grid(b, paint, flip=True)
    loop = lambda q: np.vstack((q[0], q[1:, -1], q[-1, -2::-1], q[-2::-1, 0]))  # noqa: E731
    m.grid(np.array([loop(b), loop(a)]), paint, density=0.8)


@entry("cook-trattoria-chair", "Rush-seat chair", (32, 20), "A dark ladder-back chair with a woven rush seat 0.45 m high. Faces +Z.", scale="life")
def trattoria_chair():
    m = Piece(512, ao=0.1, floor=True)
    wood, along = timber(DARKWOOD, along="y", seed=2, worn=0.8), timber(DARKWOOD, seed=3, worn=0.8)
    for s in (-1, 1):
        m.lathe(curve([(0, 0), (0.019, 0), (0.023, 0.012), (0.0215, 0.2), (0.025, 0.4), (0.025, 0.445), (0.017, 0.458), (0, 0.46)], 1), 10, wood, at=(s * 0.195, 0, 0.18))
        m.tube([(s * 0.19, 0.0, -0.205), (s * 0.19, 0.22, -0.19), (s * 0.19, 0.45, -0.19), (s * 0.187, 0.7, -0.215), (s * 0.182, 0.9, -0.255)], [0.02, 0.0225, 0.024, 0.0225, 0.02], wood, 10, ends=(False, True))
        m.lathe(curve([(0.012, 0), (0.02, 0.006), (0.024, 0.02), (0.016, 0.036), (0, 0.041)], 2), 10, wood, at=(s * 0.18, 0.902, -0.256))
        for y in (0.17, 0.29):
            m.tube([(s * 0.193, y, 0.18), (s * 0.19, y, -0.195)], 0.0125, timber(DARKWOOD, along="z", seed=4), 8, smooth=False, ends=(False, False))
    for y, z in ((0.14, 0.18), (0.26, 0.18), (0.22, -0.193)):
        m.tube([(-0.193, y, z), (0.193, y, z)], 0.0125, along, 8, smooth=False, ends=(False, False))
    for y, z, h, crown in ((0.545, -0.198, 0.055, 0.008), (0.675, -0.213, 0.06, 0.012), (0.805, -0.236, 0.07, 0.024)):
        slat(m, y, h, 0.185, z, 0.022, along, crown=crown, lean=0.012)
    m.pillow((0, 0.402, -0.004), (0.43, 0.062, 0.42), rush(0.215, 0.21), square=0.32, puff=0.5, n=28, rows=8, density=1.5, mat="matt")
    m.socket("seat", (0, 0.46, 0))
    return m


@entry("cook-diner-chair", "Diner chair", (32, 20), "Cherry vinyl pads with cream piping on a bent chrome frame. The seat is 0.46 m high and faces +Z.", scale="life")
def diner_chair():
    m = Piece(512, ao=0.1, floor=True)
    # One bent tube makes the front legs, seat rails and back.
    half = [(0.2, 0.0, 0.205), (0.2, 0.2, 0.2), (0.2, 0.37, 0.19), (0.2, 0.408, 0.15), (0.2, 0.41, 0.0), (0.2, 0.415, -0.13), (0.197, 0.47, -0.185), (0.19, 0.65, -0.215), (0.182, 0.84, -0.255), (0.14, 0.905, -0.268), (0.0, 0.915, -0.272)]
    path = half + [(-x, y, z) for x, y, z in half[-2::-1]]
    m.tube(path, 0.0155, chrome(), 9, steps=2, mat="steel", density=0.8)
    for s in (-1, 1):
        m.tube([(s * 0.2, 0.41, 0.06), (s * 0.202, 0.36, -0.02), (s * 0.208, 0.18, -0.13), (s * 0.212, 0.0, -0.225)], 0.0155, chrome(), 9, steps=2, mat="steel", density=0.8)
        for z in (0.205, -0.225):
            m.lathe([(0, 0), (0.019, 0), (0.021, 0.008), (0.018, 0.024), (0.0155, 0.026)], 10, iron(), at=(s * (0.2 if z > 0 else 0.212), 0, z))
    m.tube([(-0.205, 0.2, -0.118), (0.205, 0.2, -0.118)], 0.0115, chrome(), 8, smooth=False, mat="steel", density=0.7)
    red = vinyl(CHERRY)
    m.pillow((0, 0.398, 0.01), (0.425, 0.082, 0.415), red, square=0.34, puff=0.42, n=30, rows=8, mat="gloss")
    o = dense(0.43, 0.42, 0.1, 30)
    m.tube([(x, 0.437, z + 0.01) for x, z in o], 0.0075, "f3e3c0", 6, closed=True, density=0.7)
    with m.at((0, 0.545, -0.2), spin(pitch=-9)):
        with m.at((0, 0, 0)):
            m.pillow((0, 0.0, 0.0), (0.375, 0.27, 0.072), lambda s: lay(red(s), CREAM, ease(0.052, 0.049, np.abs(s.p[:, 1] - 0.175)) * ease(0.033, 0.03, np.abs(s.p[:, 1] - 0.175)) * (np.abs(s.p[:, 0]) < 0.2)), square=0.3, puff=0.34, n=30, rows=10, mat="gloss")
    m.socket("seat", (0, 0.478, 0.01))
    return m


@entry("cook-noodle-stool", "Noodle bar stool", (26, 24), "A splayed walnut stool with a stitched indigo cushion, 0.46 m high.", scale="life")
def noodle_stool():
    m = Piece(512, ao=0.09, floor=True)
    wood = timber(WALNUT, along="y", seed=4, lit="b57a52")
    for i in range(4):
        a = i * pi / 2 + pi / 4
        d = V(sin(a), 0, cos(a))
        m.tube([d * 0.215 + V(0, 0.0, 0), d * 0.185 + V(0, 0.19, 0), d * 0.145 + V(0, 0.405, 0)], [0.0185, 0.022, 0.026], wood, 10, ends=(False, False), smooth=False)
        m.lathe([(0, 0), (0.022, 0), (0.022, 0.012), (0.0185, 0.016)], 10, brass(), at=d * 0.215, mat="brass")
    t = np.linspace(0, tau, 25)[:-1]
    m.tube([(0.187 * sin(a), 0.155, 0.187 * cos(a)) for a in t], 0.0135, timber(WALNUT, seed=6), 8, closed=True)
    m.lathe([(0, 0.385), (0.176, 0.385), (0.196, 0.394), (0.202, 0.408), (0.196, 0.422), (0.18, 0.428), (0, 0.428)], 32, timber(WALNUT, plank=0.1, seed=5, lit="b57a52"))
    pat = sashiko(size=0.044)
    m.lathe(curve([(0, 0.426), (0.13, 0.424), (0.18, 0.43), (0.19, 0.446), (0.176, 0.463), (0.11, 0.472), (0.03, 0.469), (0.012, 0.461), (0, 0.46)], 2), 32, lambda s: lay(pat(s), PAPER, 0.95 * ease(0.004, 0.002, np.abs(s.p[:, 1] - 0.4455)) * (s.r > 0.18)))
    m.lathe(curve([(0.016, 0.459), (0.014, 0.467), (0, 0.471)], 1), 12, VERM)
    m.socket("seat", (0, 0.468, 0))
    return m


ANCHOR = Art(0.12, 0.16, 1600)
ANCHOR.line([(0, 0.045), (0, -0.06)], "2f5673", 0.009).line([(-0.026, 0.026), (0.026, 0.026)], "2f5673", 0.009)
ANCHOR.line([(0.042 * sin(a), -0.018 - 0.042 * cos(a)) for a in np.linspace(-1.35, 1.35, 13)], "2f5673", 0.0095)
ANCHOR.line([(0.0115 * sin(a), 0.056 + 0.0115 * cos(a)) for a in np.linspace(0, tau, 15)], "2f5673", 0.0055)
for _s in (-1, 1):
    ANCHOR.poly([(_s * 0.026, -0.036), (_s * 0.054, -0.036), (_s * 0.044, -0.006)], "2f5673")


@entry("cook-harbour-chair", "Boathouse chair", (32, 20), "White painted boards with an anchor on the back and a blue striped cushion. The seat is 0.45 m high and faces +Z.", scale="life")
def harbour_chair():
    m = Piece(512, ao=0.1, floor=True)
    white = enamel(WHITE, lit="fffaf0", under="b98d5c", chips=1.0, seed=2)
    pine = timber("c79a62", along="y", seed=3)
    for s in (-1, 1):
        m.beam((s * 0.178, 0, 0.17), (s * 0.172, 0.40, 0.155), 0.046, 0.046, pine, 0.008)
        m.beam((s * 0.178, 0, -0.215), (s * 0.17, 0.40, -0.175), 0.046, 0.046, pine, 0.008)
        m.box((s * 0.176, 0.15, -0.012), (0.026, 0.05, 0.36), timber("c79a62", along="z", seed=4), 0.006, density=0.7)
    m.box((0, 0.158, 0), (0.33, 0.04, 0.026), timber("c79a62", seed=5), 0.006, density=0.7)
    m.slab((0, 0.388, -0.008), (0.45, 0.036, 0.43), white, r=0.03, b=0.008, soft=2)
    with m.at((0, 0.405, -0.196), spin(pitch=-9)):
        for k, (x, tall) in enumerate(((-0.146, 0.5), (0, 0.555), (0.146, 0.5))):
            w, r = 0.138, 0.062
            o = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 - r + r * cos(a), tall - r + r * sin(a)) for a in np.linspace(0, pi / 2, 5)] + [(-w / 2 + r - r * sin(a), tall - r + r * cos(a)) for a in np.linspace(0, pi / 2, 5)]

            def board(s, k=k):
                c = white(s)
                return ANCHOR.over(c, s.p[:, 0], -s.p[:, 2] - 0.375, 0.92 * (s.m[:, 1] > 0.8)) if k == 1 else c

            # Drawn flat, then stood upright with the good face to the front.
            with m.at((x, 0, 0), spin(pitch=90)):
                m.prism([(u, -v) for u, v in o], [(0.006, -0.013), (0, -0.007), (0, 0.007), (0.006, 0.013)], board, edge=None)
        for y in (0.09, 0.335):
            m.box((0, y, -0.026), (0.40, 0.045, 0.026), white, 0.007)
    canvas = stripes("f3ecdc", SEA, 0.0425)
    m.pillow((0, 0.418, 0.0), (0.40, 0.05, 0.385), canvas, square=0.32, puff=0.45, n=28, rows=8, mat="matt")
    m.socket("seat", (0, 0.464, 0))
    return m


@entry("cook-booth", "Diner booth", (30, 20), scale="life", cherry="A 1 m bench of cherry vinyl with a channelled back, cream piping and a chrome kick strip. Benches join edge to edge along X and face +Z.", turquoise="The same bench in turquoise vinyl.")
def booth(state):
    tone = CHERRY if state == "cherry" else TURQ
    m = Piece(1024, ao=0.12, floor=True)
    shell = enamel(tint(tone, -0.12), worn=0.3, chips=0, seed=2)
    m.box((0, 0, 0.0), (0.998, 0.09, 0.50), iron(), 0.003, bottom=False, top=False, density=0.5)
    m.box((0, 0.085, 0.0), (1.0, 0.232, 0.575), shell, 0.006, top=False)
    m.box((0, 0.10, 0.289), (1.0, 0.042, 0.012), ribbed("cfd7d8"), 0.003, mat="steel")
    m.box((0, 0.085, -0.268), (1.0, 0.945, 0.078), shell, 0.008)
    x = np.linspace(-0.5, 0.5, 41)
    bulge = np.abs(np.sin(pi * 5 * (x + 0.5))) ** 0.55
    pad = vinyl(tone)

    def channels(s):
        c = pad(s)
        d = np.abs((s.p[:, 0] * 5 + 0.5) - np.round(s.p[:, 0] * 5 + 0.5)) / 5
        return lay(c, tint(tone, -0.55), 0.6 * ease(0.012, 0.002, d))

    # Back cushion: up the front, over the top roll and down behind it.
    side = [(-0.232, 0.435), (-0.128, 0.44), (-0.1, 0.5), (-0.108, 0.66), (-0.128, 0.85), (-0.142, 0.95), (-0.17, 0.985), (-0.232, 0.99)]
    depth = [0, 0.3, 1, 1, 1, 0.7, 0.25, 0]
    q = np.array(side)
    P = np.array([np.column_stack((x, np.full(41, y), z + 0.036 * k * bulge)) for (z, y), k in zip(q, depth)])
    m.grid(P, channels, crease=75, mat="gloss", density=1.1)
    seat = [(-0.232, 0.30), (0.292, 0.30), (0.318, 0.325), (0.324, 0.38), (0.3, 0.432), (0.23, 0.45), (0.0, 0.452), (-0.232, 0.446)]
    wide = np.linspace(-0.5, 0.5, 9)
    S = np.array([np.column_stack((wide, np.full(9, y), np.full(9, z))) for z, y in spline(seat)])
    m.grid(S, pad, crease=60, mat="gloss")
    for s in (-1, 1):
        with m.at((s * 0.5, 0, 0), spin(roll=-90 * s)):
            for loop in (spline(seat), q):
                m.flat([(-s * y, z) for z, y in loop], 0, pad, mat="gloss", density=0.6)
    m.tube([(-0.5, 0.445, 0.262), (0.5, 0.445, 0.262)], 0.0085, CREAM, 6, smooth=False, ends=(False, False), density=0.6)
    m.tube([(-0.5, 0.99, -0.236), (0.5, 0.99, -0.236)], 0.0135, CREAM, 7, smooth=False, ends=(False, False), density=0.6)
    m.box((0, 1.018, -0.268), (1.0, 0.026, 0.092), chrome(), 0.008, mat="steel", density=0.8)
    m.socket("seat", (0, 0.452, 0.06))
    m.socket("seat-left", (-0.25, 0.452, 0.06))
    m.socket("seat-right", (0.25, 0.452, 0.06))
    return m


@entry(
    "cook-bar-stool",
    "Bar stool",
    (26, 18),
    scale="life",
    trattoria="Turned dark wood with a woven rush seat, 0.77 m high for the 1.05 m bar.",
    diner="A chrome pedestal with a cherry vinyl pad and a grooved rim.",
    noodle="Walnut legs, a square footrest and a stitched indigo cushion.",
    harbour="Pale pine legs wrapped in rope under a navy canvas seat.",
)
def bar_stool(look):
    m = Piece(512, ao=0.09, floor=True)
    if look == "diner":
        m.lathe(np.vstack((curve([(0, 0), (0.18, 0), (0.2, 0.006), (0.203, 0.02), (0.17, 0.04), (0.08, 0.062), (0.042, 0.1)], 2), [(0.038, 0.62)], curve([(0.045, 0.64), (0.1, 0.68)], 1))), 28, chrome(), mat="steel")
        t = np.linspace(0, tau, 25)[:-1]
        m.tube([(0.135 * sin(a), 0.265, 0.135 * cos(a)) for a in t], 0.013, chrome(), 8, closed=True, mat="steel", density=0.7)
        for i in range(3):
            a = i * tau / 3
            m.tube([(0.03 * sin(a), 0.265, 0.03 * cos(a)), (0.13 * sin(a), 0.265, 0.13 * cos(a))], 0.01, chrome(), 7, smooth=False, mat="steel", density=0.7)
        m.lathe([(0.1, 0.676), (0.176, 0.676), (0.186, 0.682), (0.186, 0.722), (0.18, 0.728)], 36, ribbed("cfd7d8"), mat="steel")
        m.lathe(curve([(0.182, 0.726), (0.19, 0.74), (0.176, 0.762), (0.11, 0.775), (0, 0.777)], 2), 32, vinyl(CHERRY), mat="gloss")
        m.lathe([(0.016, 0.774), (0.013, 0.781), (0, 0.783)], 12, vinyl(CREAM))
        m.socket("seat", (0, 0.777, 0))
        return m
    tone = {"trattoria": DARKWOOD, "noodle": WALNUT, "harbour": "c79a62"}[look]
    wood = timber(tone, along="y", seed=3, worn=0.8)
    feet, head, h = 0.2, 0.135, 0.715
    corner = lambda y: feet + (head - feet) * y / h  # noqa: E731
    for i in range(4):
        a = i * pi / 2 + pi / 4
        d = V(sin(a), 0, cos(a)) * 1.18
        if look == "trattoria":
            axis = d * (head - feet) + V(0, h, 0)
            up = unit(axis)
            R = np.column_stack((unit(np.cross(up, V(-d[2], 0, d[0]))), up, unit(V(-d[2], 0, d[0]))))
            if np.linalg.det(R) < 0:
                R[:, 0] *= -1
            m.lathe(curve([(0, 0), (0.018, 0), (0.023, 0.015), (0.017, 0.05), (0.021, 0.14), (0.027, 0.3), (0.022, 0.42), (0.018, 0.445), (0.026, 0.47), (0.019, 0.5), (0.024, 0.6), (0.025, 0.72)], 2), 9, wood, at=d * feet, R=R)
        else:
            m.tube([d * feet, d * corner(0.36) + V(0, 0.36, 0), d * head + V(0, h, 0)], [0.019, 0.023, 0.026], wood, 9, smooth=False, ends=(False, False))
        if look == "harbour":
            m.tube([d * corner(y) + V(0, y, 0) for y in (0.045, 0.16)], 0.0265, twisted(7), 9, smooth=False, ends=(False, False), mat="matt")
        if look == "noodle":
            m.lathe([(0, 0), (0.023, 0), (0.022, 0.016), (0.019, 0.02)], 9, brass(), at=d * feet, mat="brass")
    for y, r in ((0.26, 0.0145), (0.46, 0.0115)):
        k = corner(y) * 1.18 * 0.7071
        for x0, z0, x1, z1 in ((-k, k, k, k), (k, k, k, -k), (k, -k, -k, -k), (-k, -k, -k, k)):
            rung = timber(tone, along="x" if z0 == z1 else "z", seed=5)
            if look == "noodle":
                m.beam((x0, y, z0), (x1, y, z1), 0.022, 0.03, rung, 0.004, ref=(0, 1, 0), density=0.7)
            else:
                m.tube([(x0, y, z0), (x1, y, z1)], r, brass() if look == "harbour" and y < 0.3 else rung, 7, smooth=False, ends=(False, False), density=0.7, mat="brass" if look == "harbour" and y < 0.3 else None)
    if look == "trattoria":
        m.pillow((0, 0.705, 0), (0.37, 0.068, 0.36), rush(0.185, 0.18), square=0.32, puff=0.5, n=28, rows=8, density=1.4, mat="matt")
    elif look == "noodle":
        m.slab((0, 0.7, 0), (0.36, 0.034, 0.34), timber(WALNUT, plank=0.12, seed=7, lit="b57a52"), r=0.03, b=0.01, soft=2)
        m.pillow((0, 0.728, 0), (0.335, 0.052, 0.315), sashiko(size=0.05), square=0.3, puff=0.45, n=28, rows=8)
    else:
        m.lathe([(0, 0.7), (0.178, 0.7), (0.19, 0.708), (0.19, 0.722), (0.18, 0.732), (0, 0.732)], 30, timber(tone, plank=0.09, seed=6))
        m.lathe(curve([(0.176, 0.73), (0.184, 0.744), (0.168, 0.764), (0.1, 0.775), (0, 0.777)], 2), 30, lambda s: lay(shade(s.fill(NAVY), 0.05 * noise(s.w, 80, 1) + 0.05 * noise(s.w, 9, 2)), WHITE, 0.95 * ease(0.0075, 0.0055, np.abs(s.r - 0.132))), mat="matt")
        for i in range(12):
            a = i * tau / 12
            m.lathe([(0.0075, 0), (0.005, 0.005), (0, 0.006)], 7, brass(), at=(0.186 * sin(a), 0.7385, 0.186 * cos(a)), R=spin(np.degrees(a)) @ spin(pitch=78), mat="brass")
    m.socket("seat", (0, 0.776, 0))
    return m


@entry(
    "cook-bar-counter",
    "Bar counter",
    (32, 20),
    scale="life",
    teal="A 1 m length of bar in teal paint with an oak top at 1.05 m. Diners sit on +Z, where the top overhangs a foot rail. Lengths join along X.",
    olive="Olive paint with a marble top.",
    cherry="Cherry red and cream with a steel top and chrome trim.",
    navy="Navy boarding under a white tiled top.",
    walnut="Walnut slats under a near-black top.",
)
def bar_counter(look):
    f = FINISH[look]
    m = Piece(1024, ao=0.15, floor=True)
    z = -0.12
    m.box((0, 0, z), (0.998, 0.105, 0.38), enamel(f["kick"], worn=0.25, chips=0), 0.003, bottom=False, top=False, density=0.5)
    m.box((0, 0.1, z), (1.0, 0.875, 0.44), f["body"], 0.006, top=False)
    front = z + 0.22
    if look != "navy":
        for s in (-1, 1):
            m.box((s * 0.245, 0.18, front + 0.003), (0.40, 0.70, 0.018), f["panel"], 0.009, density=1.1)
        m.box((0, 0.17, z - 0.226), (0.86, 0.72, 0.016), f["panel"], 0.008, density=0.7)
    else:
        m.box((0, 0.11, front + 0.002), (1.0, 0.09, 0.022), f["body"], 0.006)
        m.box((0, 0.11, z - 0.222), (1.0, 0.09, 0.022), f["body"], 0.006, density=0.6)
    # Two shaped brackets carry the overhang.
    o = np.array([(0, 0), (0.25, 0), (0.25, -0.034), (0.17, -0.05), (0.095, -0.1), (0.05, -0.19), (0.034, -0.24), (0, -0.25)])
    for x in (-0.36, 0.36):
        with m.at((x, 0.972, front), spin(roll=90)):
            m.prism([(v, u) for u, v in o], [(0.004, -0.022), (0, -0.018), (0, 0.018), (0.004, 0.022)], f["body"], edge=None, density=0.8)
    top_z = 0.045  # deeper on the diners' side
    if f.get("trim"):
        m.slab((0, 0.965, top_z), (1.0, 0.075, 0.81), f["trim"], r=0.006, b=0.006, seg=2, top=False)
        m.slab((0, 1.038, top_z), (1.0, 0.012, 0.798), f["top"], r=0.004, b=0.004, seg=2, bottom=False, mat="steel" if look == "cherry" else "gloss")
    else:
        m.slab((0, 0.97, top_z), (1.0, 0.08, 0.81), f["top"], r=0.016, b=0.012, soft=2, mat="gloss" if look == "olive" else "satin")
    metal, kind = (chrome(), "steel") if look in ("cherry",) else (brass(), "brass") if look != "walnut" else (iron(lit="8d8798"), "satin")
    m.tube([(-0.5, 0.2, front + 0.115), (0.5, 0.2, front + 0.115)], 0.0185, metal, 12, smooth=False, ends=(False, False), mat=kind, density=0.8)
    for x in (-0.3, 0.3):
        m.tube([(x, 0.2, front + 0.005), (x, 0.2, front + 0.1)], 0.0115, metal, 8, smooth=False, ends=(False, False), mat=kind, density=0.7)
        m.lathe([(0.03, 0), (0.028, 0.008), (0.014, 0.012)], 14, metal, at=(x, 0.2, front), R=spin(pitch=90), mat=kind)
        m.lathe([(0.0, -0.022), (0.0235, -0.022), (0.026, -0.016), (0.026, 0.016), (0.0235, 0.022), (0, 0.022)], 12, metal, at=(x, 0.2, front + 0.115), R=spin(roll=90), mat=kind, density=0.8)
    m.socket("top", (0, 1.05, 0.0))
    m.socket("plate-front", (-0.08, 1.05, 0.2))
    m.socket("drink-front", (0.33, 1.05, 0.12))
    return m


@entry("cook-high-chair", "High chair", (32, 18), "A splayed oak high chair with a teal back, a tray and a padded seat 0.6 m high. Faces +Z.", scale="life")
def high_chair():
    m = Piece(512, ao=0.1, floor=True)
    oak = timber("c98648", along="y", seed=2, worn=0.8)
    teal = enamel("2a7f77", seed=3)
    for sx in (-1, 1):
        for z0, z1 in ((0.225, 0.13), (-0.235, -0.14)):
            m.tube([(sx * 0.225, 0.0, z0), (sx * 0.19, 0.3, (z0 + z1) / 2), (sx * 0.158, 0.565, z1)], [0.0195, 0.0235, 0.024], oak, 10, smooth=False, ends=(False, False))
            m.lathe([(0, 0), (0.0235, 0), (0.0245, 0.01), (0.0195, 0.022)], 10, "d9d0bd", at=(sx * 0.225, 0, z0))
        m.tube([(sx * 0.207, 0.16, 0.2), (sx * 0.207, 0.16, -0.207)], 0.0125, timber("c98648", along="z", seed=4), 8, smooth=False, ends=(False, False), density=0.7)
        # Arms carry the tray.
        m.beam((sx * 0.165, 0.6, -0.12), (sx * 0.168, 0.752, -0.1), 0.03, 0.036, oak, 0.007)
        m.beam((sx * 0.165, 0.6, 0.08), (sx * 0.168, 0.752, 0.09), 0.03, 0.036, oak, 0.007)
        m.slab((sx * 0.168, 0.748, 0.01), (0.044, 0.026, 0.29), timber("c98648", along="z", seed=5), r=0.018, b=0.007)
    m.slab((0, 0.215, 0.235), (0.40, 0.024, 0.085), timber("c98648", seed=6), r=0.03, b=0.008)
    m.slab((0, 0.558, 0), (0.37, 0.034, 0.34), timber("c98648", plank=0.12, seed=7), r=0.05, b=0.01, soft=2)
    m.pillow((0, 0.586, 0.004), (0.31, 0.04, 0.28), stripes("f3ecdc", "2a7f77", 0.034), square=0.32, puff=0.45, n=26, rows=8, mat="matt")
    with m.at((0, 0.58, -0.142), spin(pitch=-8)):
        r = 0.09
        o = [(-0.16, 0), (0.16, 0)] + [(0.17 - r + r * cos(a), 0.40 - r + r * sin(a)) for a in np.linspace(0, pi / 2, 7)] + [(-0.17 + r - r * sin(a), 0.40 - r + r * cos(a)) for a in np.linspace(0, pi / 2, 7)]
        bear = Art(0.24, 0.24, 1500)
        for s in (-1, 1):
            bear.oval(s * 0.042, 0.042, 0.022, 0.022, "f3e3c0").oval(s * 0.042, 0.042, 0.011, 0.011, "d98a5a")
        bear.oval(0, 0, 0.06, 0.054, "f3e3c0").oval(0, -0.018, 0.026, 0.02, "fffaf0").oval(0, -0.008, 0.0095, 0.007, "5a3a2a")
        for s in (-1, 1):
            bear.oval(s * 0.023, 0.012, 0.006, 0.007, "4a3328").oval(s * 0.04, -0.008, 0.009, 0.006, "eab093")
        bear.line([(-0.01, -0.024), (0, -0.029), (0.01, -0.024)], "5a3a2a", 0.0032)
        with m.at((0, 0, 0), spin(pitch=90)):
            m.prism([(u, -v) for u, v in o], [(0.007, -0.015), (0, -0.008), (0, 0.008), (0.007, 0.015)], lambda s: bear.over(teal(s), s.p[:, 0], -s.p[:, 2] - 0.27, s.m[:, 1] > 0.8), edge=None, density=1.3)
    o = dense(0.46, 0.27, 0.09, 36)

    def tray(s):
        c = shade(s.fill("f3e8d0"), 0.03 * noise(s.p, 9, 1))
        return lay(c, "fffaf0", 0.6 * ease(0.01, 0.002, s.edge))

    with m.at((0, 0.768, 0.2)):
        m.prism(o, [(0.02, 0), (0.004, 0.006), (0, 0.022), (0.004, 0.03), (0.012, 0.031), (0.018, 0.024), (0.024, 0.013)], tray, mat="gloss")
    m.socket("seat", (0, 0.624, 0))
    m.socket("top", (0, 0.782, 0.2))
    return m

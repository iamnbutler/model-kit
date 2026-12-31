"""Pans, knives and hand tools. Each piece rests on Y = 0 around its own centre.

Pans point their handle towards +Z and a `top` socket marks where the food rests.
Hand tools lie along X with the handle towards +X and a `grip` socket for the hand.
"""

from cook import entry
from cook_paint import (
    BLUE,
    BRASS,
    CHERRY,
    CHINA,
    CREAM,
    INK,
    IRON,
    OAK,
    PINE,
    STEEL,
    TEAL,
    brass,
    china,
    enamel,
    iron,
    steel,
    timber,
    tint,
)
from cook_shapes import disc, skin
from handpaint import (
    Art,
    Piece,
    V,
    X,
    Y,
    Z,
    cos,
    curve,
    ease,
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

AWAY = spin(pitch=90)  # turns +Y to +Z
ON_SIDE = spin(roll=-90)  # turns +Y to +X
UPRIGHT = spin(roll=-90)  # stands a lying tool on its handle, working end up
HANGING = spin(yaw=90) @ spin(roll=90)  # hangs a lying tool by its handle, facing +Z


# Finishes


def glaze(tone, *, lit=None, low=None, seed=0, glow=0.2, light=-0.5):
    """Vitreous enamel: deep colour, a soft window light on one side."""
    lit, low = lit or tint(tone, 0.28), low or tint(tone, -0.34)

    def paint(s):
        c = ramp(s.n[:, 1], (-1, low), (-0.35, tint(tone, -0.1)), (0.25, tone), (1, lit))
        c = shade(c, 0.035 * noise(s.w, 7, seed) + 0.015 * noise(s.w, 60, seed + 1))
        wall = ease(0.75, 0.3, np.abs(s.n[:, 1]))
        c = lay(c, "ffffff", glow * ease(0.86, 1, np.cos(s.a - light)) * wall)
        return lay(c, tint(tone, 0.5), 0.12 * ease(0.8, 1, np.cos(s.a - light - 2.3)) * wall)

    return paint


def banded(base, *bands):
    """Paint level bands on a turned form. Each band is (low, high, tone)."""

    def paint(s):
        c = base(s)
        for a, b, tone in bands:
            c = lay(c, shade(rgb(tone) + 0 * c, 0.04 * noise(s.w, 12, 3) + 0.12 * s.n[:, 1]), ease(a - 0.0012, a + 0.0012, s.y) * ease(b + 0.0012, b - 0.0012, s.y))
        return c

    return paint


def copper(seed=0):
    """Hammered copper with streaked reflections."""

    def paint(s):
        c = ramp(s.n[:, 1], (-1, "7a3a1f"), (-0.3, "b05a2b"), (0.3, "cf7a42"), (1, "f0a873"))
        wall = ease(0.8, 0.3, np.abs(s.n[:, 1]))
        c = shade(c, wall * (0.12 * np.sin(2 * s.a + 0.9) + 0.06 * np.sin(5 * s.a + 2)))
        c = lay(c, "ffd9b2", wall * (0.5 * ease(0.93, 1, np.cos(s.a + 0.45)) + 0.25 * ease(0.97, 1, np.cos(s.a - 0.9))))
        dent = noise(s.w, 34, seed, 1)
        return lay(shade(c, 0.07 * dent), "8c4524", 0.35 * ease(0.35, 0.8, -dent))

    return paint


def seasoned(floor, edge="6b6675", ring=0.0, tone="37343e"):
    """The dark inside of a well-used pan. floor is the height of its base."""

    def paint(s):
        c = shade(s.fill(tone), 0.10 * noise(s.p, 14, 2, 3) + 0.06 * noise(s.p, 5, 4))
        c = shade(c, 0.05 * np.sin(s.r * 420) * ease(0.03, 0.06, s.r) * (s.y < floor + 0.004))
        c = lay(c, "6a5a55", 0.35 * ease(0.1, 0.8, noise(s.p, 7, 5)))
        if ring:
            c = lay(c, "221f27", 0.5 * ease(0.012, 0.0, np.abs(s.r - ring)))
        return lay(c, edge, 0.6 * ease(-0.2, 0.9, s.n[:, 1]) * ease(floor + 0.03, floor + 0.06, s.y))

    return paint


def lipped(base, y, tone):
    """The outside colour rolled over the rim and a little way down inside."""

    def paint(s):
        c = lay(base(s), "1f1c24", 0.6 * ease(0.004, 0.0, np.abs(s.y - y)))
        return lay(c, shade(s.fill(tone), 0.28 * s.n[:, 1] - 0.06), ease(y - 0.0012, y + 0.0012, s.y))

    return paint


def tin(s):
    """Bright lining for copper pans."""
    c = shade(s.fill("cfcfca"), 0.05 * noise(s.p, 12, 1) + 0.03 * np.sin(s.r * 500) * (np.abs(s.m[:, 1]) > 0.8))
    return lay(c, "9d9a98", 0.35 * ease(0.2, 0.8, noise(s.p, 6, 4)))


def wood(tone=OAK, along="y", seed=0, **kw):
    return timber(tone, along=along, seed=seed, grain=0.8, **kw)


# Shapes


def ring(m, r, thick, paint, *, at=(0, 0, 0), R=None, n=14, side=6, mat="brass", **kw):
    """A round loop lying flat."""
    a = np.arange(n) * tau / n
    with m.at(at, R):
        m.tube([(r * sin(t), 0, r * cos(t)) for t in a], thick, paint, side, closed=True, mat=mat, **kw)


def strap(m, path, w, t, paint, *, up=Y, b=0.0022, **kw):
    """A flat bar bent through the points. w and t may vary along it."""
    p = np.array([V(*q) for q in path])
    w, t = (np.broadcast_to(np.asarray(v, float), len(p)) for v in (w, t))
    d = np.gradient(p, axis=0)
    rings = []
    for q, f, a, c in zip(p, d, w / 2, t / 2):
        f = unit(f)
        side = unit(np.cross(f, up))
        top = np.cross(f, side)
        e = min(b, a * 0.6, c * 0.8)
        pts = [(a, -c + e), (a, c - e), (a - e, c), (-a + e, c), (-a, c - e), (-a, -c + e), (-a + e, -c), (a - e, -c)]
        rings.append([q + side * u + top * v for u, v in pts])
    m.loft(rings, paint, **kw)


def handle(m, x0, x1, r, tone, *, y=0.0, waist=0.8, flat=0.86, n=12, hole=True, collar=True, seed=0, wooden=False):
    """A painted grip along +X with a brass collar and a hanging ring."""
    L = x1 - x0
    base = wood(tone, seed=seed) if wooden else enamel(tone, worn=0.35, chips=0.25, seed=seed, brush="x")

    def paint(s):
        c = base(s)
        return lay(shade(c, 0.12 * s.n[:, 1]), tint(tone, 0.5), 0.35 * ease(0.8, 1, s.n[:, 1]))

    with m.at((x0, y, 0), ON_SIDE):
        prof = curve([(0, 0), (r * waist, 0.004), (r * waist * 0.96, L * 0.14), (r * 0.94, L * 0.42), (r, L * 0.72), (r * 0.86, L * 0.93), (r * 0.45, L * 0.995), (0, L)], 2)
        m.lathe(prof, n, paint, shape=lambda a, q, h: (q * np.sin(a) * flat, h, q * np.cos(a)))
        if collar:
            m.lathe([(0, -0.004), (r * waist * 1.08, -0.004), (r * waist * 1.16, 0.004), (r * waist * 1.08, 0.016), (0, 0.017)], n, brass(), mat="brass", density=0.8)
    if hole:
        ring(m, r * 0.62, r * 0.17, brass(), at=(x1 + r * 0.42, y, 0), n=12, side=5)


def rivets(m, points, r=0.008, R=None, paint=None):
    p = m.part()
    p.lathe([(r, -0.001), (r * 0.9, r * 0.3), (r * 0.45, r * 0.55), (0, r * 0.6)], 8, paint or brass(), mat="brass")
    for q in points:
        m.place(p, q, R)


def rounding(points, r, seg=3):
    """Round the corners of an outline. r is one radius, or one per corner."""
    p = np.asarray(points, float)
    out = []
    for i, k in enumerate(np.broadcast_to(r, len(p))):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        t = min(k, lu * 0.48, lv * 0.48)
        if t < 1e-6:
            out.append(b)
            continue
        for q in np.linspace(0, 1, seg + 1):
            out.append((1 - q) ** 2 * (b + u / lu * t) + 2 * q * (1 - q) * b + q * q * (b + v / lv * t))
    return np.array(out)


def shrink(outline, d):
    """Move an outline inwards. Narrow tips close up instead of crossing over."""
    from shapely import Point, Polygon

    if d <= 0:
        return np.asarray(outline, float)
    shape = Polygon(outline).buffer(-d, join_style="mitre")
    if shape.is_empty:
        raise ValueError(f"nothing left {d} inside the outline")
    line = max(getattr(shape, "geoms", [shape]), key=lambda g: g.area).exterior
    at = [line.interpolate(line.project(Point(q))) for q in outline]
    return np.array([(q.x, q.y) for q in at])


def cast(m, outline, rows, paint, **kw):
    """A prism whose rows are (inset, y), safe for tight and hollow outlines."""
    from shapely import LinearRing, distance, points

    o = np.asarray(outline, float)
    edge = LinearRing(o)
    lo, hi = rows[0][1], rows[-1][1]
    kw.setdefault("edge", lambda p: np.hypot(distance(points(p[:, 0], p[:, 2]), edge), np.minimum(np.abs(p[:, 1] - lo), np.abs(p[:, 1] - hi))))
    m.prism(o, [(shrink(o, d), y) for d, y in rows], paint, **kw)


def framed(paint):
    """Read the paint in the part's own frame, so grain follows the timber when it turns."""
    from types import SimpleNamespace

    return lambda s: paint(SimpleNamespace(p=s.p, w=s.p, n=s.m, m=s.m, u=s.u, v=s.v, edge=s.edge, fill=s.fill, x=s.x, y=s.y, z=s.z, a=s.a, r=s.r))


def pierced(m, outer, hole, h, paint, *, b=0.004, wall=None):
    """A flat board with one hole right through it. Both outlines are star-shaped from the hole."""
    o, q = np.asarray(outer, float), np.asarray(hole, float)
    mid = q.mean(0)
    # One ray from the middle of the hole through every corner of the board, and a few between.
    a = np.arctan2(o[:, 0] - mid[0], o[:, 1] - mid[1])
    a = np.unique(np.round(np.r_[a, np.linspace(-pi, pi, 13)[:-1]], 4))

    def reach(shape):
        e0, e1 = shape - mid, np.roll(shape, -1, 0) - mid
        got = []
        for t in a:
            d = np.array([sin(t), cos(t)])
            k = e1 - e0
            den = d[0] * k[:, 1] - d[1] * k[:, 0]
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            s = (e0[:, 0] * k[:, 1] - e0[:, 1] * k[:, 0]) / den
            u = (e0[:, 0] * d[1] - e0[:, 1] * d[0]) / den
            ok = (u > -1e-6) & (u < 1 + 1e-6) & (s > 0)
            got.append(mid + d * s[ok].min())
        return np.array(got)

    big, small = reach(o), reach(q)
    lift = lambda p, y: np.vstack((np.column_stack((p[:, 0], np.full(len(p), y), p[:, 1])),) * 2)[: len(p) + 1]  # noqa: E731
    edge_in, wide = reach(shrink(o, b)), mid + (small - mid) * (1 + b / np.maximum(np.linalg.norm(small - mid, axis=1), 1e-6))[:, None]
    from shapely import LinearRing, distance, points

    rim = LinearRing(o)
    near = lambda p: np.hypot(distance(points(p[:, 0], p[:, 2]), rim), np.minimum(np.abs(p[:, 1] - h), np.abs(p[:, 1])))  # noqa: E731
    kw = dict(edge=near)
    m.grid(np.array([lift(edge_in, 0), lift(big, b), lift(big, h - b), lift(edge_in, h)]), paint, boost=np.array([[1.0], [40.0], [1.0]]) * np.ones(len(a)), **kw)
    m.grid(np.array([lift(edge_in, h), lift(wide, h), lift(small, h - b)]), paint, planar=True, boost=np.array([[80.0], [1.0]]) * np.ones(len(a)), **kw)
    m.grid(np.array([lift(small, h - b), lift(small, b)]), wall or paint, **kw)
    m.grid(np.array([lift(small, b), lift(wide, 0), lift(edge_in, 0)]), paint, planar=True, density=0.4, boost=np.array([[1.0], [80.0]]) * np.ones(len(a)), **kw)


# Boards and knives


@entry("cook-chopping-board", "Chopping board", (26, 42), "A thick oak board with a walnut stripe, a juice groove and a slot to hang it by. It fills two thirds of a worktop.")
def chopping_board():
    m = Piece(512, ao=0.035)
    base = timber(OAK, plank=0.092, seed=11, worn=0.75)
    dark = timber("8a5230", plank=0.092, seed=4, worn=0.5)
    groove = rounded(0.60, 0.385, 0.05, 6)
    from shapely import LinearRing, distance, points

    line = LinearRing(groove - (0.012, 0))
    rng = np.random.default_rng(5)
    cuts = [(rng.uniform(-0.2, 0.17), rng.uniform(-0.12, 0.12), rng.uniform(-0.9, 0.3), rng.uniform(0.05, 0.13)) for _ in range(15)]

    def paint(s):
        stripe = np.abs(s.z + 0.092) < 0.046
        c = np.where(stripe[:, None], dark(s), base(s))
        up = s.m[:, 1] > 0.7
        d = distance(points(s.x, s.z), line)
        c = lay(c, "6b3a1d", 0.75 * ease(0.0085, 0.004, d) * up)
        c = lay(c, "f4cf94", 0.55 * ease(0.014, 0.010, d) * ease(0.0075, 0.0095, d) * (s.z < 0.19) * up)
        for x, z, a, long in cuts:
            u, v = (s.x - x) * cos(a) + (s.z - z) * sin(a), -(s.x - x) * sin(a) + (s.z - z) * cos(a)
            c = lay(c, "8f5a30", 0.55 * up * ease(0.0016, 0.0006, np.abs(v)) * ease(long / 2, long / 2 - 0.02, np.abs(u)))
        return c

    slot = np.array([(0.306 + 0.011 * cos(t), 0.052 * np.sign(sin(t) + 1e-9) * (1 if abs(sin(t)) > 0.3 else 0.8) + 0.011 * sin(t)) for t in np.linspace(0, tau, 13)[:-1]])
    pierced(m, rounded(0.68, 0.46, 0.055, 5), slot[::-1], 0.035, paint, b=0.006, wall=lambda s: s.fill("7a4726"))
    m.socket("top", (-0.02, 0.035, 0))
    return m


def blade(m, outline, thick, y, *, edge, grind=0.014):
    """Steel laid flat. edge(x) gives z of the cutting edge."""
    base = steel("b0bcc3")

    def paint(s):
        c = base(s)
        d = edge(s.x) - s.z
        c = lay(c, "e3eaec", 0.75 * ease(grind, grind - 0.002, d))
        return lay(c, "75828b", 0.5 * ease(0.0014, 0.0002, np.abs(d - grind)))

    with m.at((0, y, 0)):
        cast(m, outline, [(0.0016, 0), (0, thick * 0.3), (0, thick * 0.7), (0.0016, thick)], paint, mat="steel")


def knife_grip(m, x0, x1, tone, seed=0, w=0.044, t=0.032):
    """A riveted handle along +X, lying flat."""
    L = x1 - x0
    o = rounding([(0, 0.5), (0.30 * L, 0.42), (0.72 * L, 0.5), (0.93 * L, 0.66), (L, 0.5), (L, -0.3), (0.9 * L, -0.5), (0.4 * L, -0.46), (0, -0.5)], 0.012)
    o = np.column_stack((o[:, 0] + x0, o[:, 1] * w))
    base = enamel(tone, worn=0.5, chips=0.3, seed=seed, brush="x")

    def paint(s):
        c = base(s)
        return lay(c, "f6eede", 0.6 * ease(0.0022, 0.0012, np.abs(s.y - t / 2)))

    q = t * 0.3
    cast(m, o, [(q, 0), (q * 0.3, q * 0.3), (0, q), (0, t - q), (q * 0.3, t - q * 0.3), (q, t)], paint)
    rivets(m, [(x0 + L * k, t, 0.0) for k in (0.2, 0.5, 0.8)], 0.0085)
    m.box((x0 - 0.004, 0.002, 0), (0.017, t - 0.004, w * 1.04), brass(), 0.004, mat="brass")


@entry("cook-chefs-knife", "Chef’s knife", (22, 48), "A broad steel blade with a cherry red handle and brass rivets. Lies flat along X with the edge towards +Z.")
def chefs_knife():
    m = Piece(512, ao=0.025)
    t = np.linspace(0, 1, 9)
    belly = np.column_stack((-0.218 + 0.258 * t, 0.046 - 0.072 * (1 - t) ** 2.4))
    o = np.vstack((belly, [(0.04, -0.034), (-0.08, -0.0355), (-0.165, -0.0345), (-0.205, -0.0325)]))
    blade(m, o, 0.012, 0.0105, edge=lambda x: np.interp(x, belly[:, 0], belly[:, 1]))
    knife_grip(m, 0.043, 0.216, CHERRY, w=0.050, t=0.035)
    m.socket("grip", (0.125, 0.0175, 0))
    return m


@entry("cook-cleaver", "Cleaver", (22, 48), "A heavy square blade with a hanging hole and a cherry red handle. Lies flat along X with the edge towards +Z.")
def cleaver():
    m = Piece(512, ao=0.025)
    base = steel("a9b5bc")

    def paint(s):
        c = base(s)
        d = 0.078 - s.z
        c = lay(c, "e0e8ea", 0.8 * ease(0.020, 0.018, d))
        return lay(c, "85919a", 0.5 * ease(0.0016, 0.0003, np.abs(d - 0.020)))

    o = rounding([(-0.205, 0.078), (0.035, 0.078), (0.035, -0.052), (-0.205, -0.058)], [0.012, 0.02, 0.012, 0.022])
    a = np.linspace(0, tau, 13)[:-1]
    with m.at((0, 0.008, 0)):
        pierced(m, o, np.column_stack((-0.178 + 0.0135 * np.sin(a), -0.030 + 0.0135 * np.cos(a))), 0.016, paint, b=0.003, wall=lambda s: s.fill("76828a"))
        for q in m.patches:
            q.mat = "steel"
    knife_grip(m, 0.038, 0.216, CHERRY, seed=3, w=0.050, t=0.036)
    m.socket("grip", (0.125, 0.017, 0))
    return m


# Pans


def pan(m, outer, inner, n, outside, inside, **kw):
    """An open vessel. The two profiles share the rim: outer rises to it, inner falls from it."""
    m.lathe(outer, n, outside, **kw)
    m.lathe(np.vstack((np.asarray(outer)[-1:], inner)), n, inside, **kw)


def long_handle(m, z0, y0, z1, y1, *, r=0.022, tone=OAK, collar=0.36, ferrule=brass, accent=None, plate=0.05):
    """An iron neck riveted to the pan, a turned wooden grip and a hanging ring along +Z."""
    a, b = V(0, y0, z0), V(0, y1, z1)
    d = unit(b - a)
    L = np.linalg.norm(b - a) - 0.02
    mid = a + d * L * collar
    strap(m, [a - d * 0.012 + Y * 0.004, a + d * 0.03, a + d * L * collar * 0.7, mid + d * 0.01], [plate, plate * 0.86, r * 1.35, r * 1.3], [0.012, 0.012, 0.014, 0.018], iron(), b=0.004, density=0.9)
    tilt = np.degrees(np.arcsin(d[1]))
    with m.at(mid, spin(pitch=90 - tilt)):
        G = L * (1 - collar)
        base = wood(tone, seed=6)

        def paint(s):
            c = base(s)
            if accent:
                c = lay(c, shade(s.fill(accent), 0.1 * s.n[:, 1] + 0.05 * noise(s.w, 20, 1)), ease(G * 0.70, G * 0.71, s.y))
                c = lay(c, "fff3d8", 0.8 * ease(0.0035, 0.002, np.abs(s.y - G * 0.70)))
            return c

        prof = curve([(0, 0), (r * 0.80, 0.003), (r * 0.80, G * 0.12), (r * 0.98, G * 0.45), (r * 1.04, G * 0.75), (r * 0.9, G * 0.94), (r * 0.45, G * 0.995), (0, G)], 2)
        m.lathe(prof, 14, paint, shape=lambda t, q, h: (q * np.sin(t), h, q * np.cos(t) * 0.82))
        m.lathe([(0, -0.012), (r * 0.86, -0.012), (r * 0.98, -0.004), (r * 0.96, 0.012), (r * 0.86, 0.017), (0, 0.017)], 14, ferrule(), mat="brass", shape=lambda t, q, h: (q * np.sin(t), h, q * np.cos(t) * 0.86))
        ring(m, r * 0.62, r * 0.17, brass(), at=(0, G + r * 0.4, 0), R=spin(pitch=90), n=12, side=5)


def ears(m, r, y, reach=0.06, span=0.066, thick=0.0125, paint=None, mat="brass"):
    """A looped handle on each side."""
    for s in (-1, 1):
        x = [r - 0.006, r + reach * 0.72, r + reach, r + reach * 0.72, r - 0.006]
        m.tube([(s * a, y + h, s * z * span) for a, z, h in zip(x, (-1, -0.86, 0, 0.86, 1), (0, 0.006, 0.010, 0.006, 0))], [thick * 1.25, thick, thick * 1.08, thick, thick * 1.25], paint or brass(), 9, steps=3, mat=mat)


@entry("cook-frying-pan", "Frying pan", (30, 40), "A deep red enamel pan with a dark cooking surface and an oak handle along +Z. Holds one burger patty or two fried eggs.")
def frying_pan():
    m = Piece(512, ao=0.05, mat="gloss", rough={"gloss": 0.36})
    pan(
        m,
        [(0, 0), (0.194, 0), (0.211, 0.007), (0.234, 0.050), (0.2425, 0.067), (0.2465, 0.0715), (0.2455, 0.0748), (0.2405, 0.0752)],
        [(0.2365, 0.0715), (0.230, 0.054), (0.2095, 0.0255), (0.201, 0.018), (0, 0.018)],
        42,
        glaze(CHERRY, glow=0.3),
        lipped(seasoned(0.018, ring=0.196), 0.0595, CHERRY),
    )
    long_handle(m, 0.238, 0.056, 0.592, 0.084, accent=CHERRY)
    rivets(m, [(x, y, 0.2255) for x, y in ((-0.013, 0.047), (0.013, 0.047))], 0.0085, spin(pitch=-62))
    m.socket("top", (0, 0.018, 0))
    m.socket("grip", (0, 0.078, 0.49))
    return m


@entry("cook-saucepan", "Copper saucepan", (30, 34), "Hammered copper with a bright lining and an oak handle along +Z. Sauce fills it to 0.115 m.")
def saucepan():
    m = Piece(512, ao=0.06, rough={"brass": 0.38})
    pan(
        m,
        [(0, 0), (0.146, 0), (0.1565, 0.006), (0.1585, 0.02), (0.1585, 0.143), (0.1625, 0.152), (0.1665, 0.1555), (0.165, 0.1597), (0.158, 0.160)],
        [(0.1525, 0.156), (0.150, 0.145), (0.150, 0.115), (0.150, 0.022), (0.144, 0.013), (0.134, 0.010), (0, 0.010)],
        34,
        copper(),
        tin,
        mat="brass",
    )
    long_handle(m, 0.160, 0.118, 0.50, 0.146, r=0.0205, accent=TEAL, collar=0.4)
    rivets(m, [(x, 0.118, 0.151) for x in (-0.016, 0.016)], 0.009, spin(pitch=-90), copper())
    m.socket("top", (0, 0.115, 0))
    m.socket("floor", (0, 0.010, 0))
    m.socket("grip", (0, 0.138, 0.40))
    return m


@entry("cook-stockpot", "Stockpot", (28, 30), "A deep teal enamel pot with a cream lining and a brass handle on each side. Soup fills it to 0.21 m.")
def stockpot():
    m = Piece(512, ao=0.09, mat="gloss", rough={"gloss": 0.34})

    def lining(s):
        c = shade(s.fill("efe4cb"), 0.03 * noise(s.p, 9, 2))
        c = lay(c, "d3bf9a", 0.5 * ease(0.12, 0.02, s.y) * ease(0.0, 0.7, noise(s.p, 11, 4)))
        return lay(c, "2f2e38", ease(0.2545, 0.2565, s.y))

    pan(
        m,
        [(0, 0), (0.192, 0), (0.209, 0.006), (0.2155, 0.022), (0.2175, 0.06), (0.2175, 0.238), (0.2205, 0.254), (0.2245, 0.2605), (0.2235, 0.2675), (0.2165, 0.270)],
        [(0.2105, 0.266), (0.2065, 0.252), (0.205, 0.21), (0.205, 0.034), (0.197, 0.017), (0.183, 0.012), (0, 0.012)],
        40,
        banded(glaze(TEAL), (0.2535, 0.28, "2f2e38"), (0.216, 0.2235, CREAM)),
        lining,
    )
    ears(m, 0.2175, 0.186, reach=0.058, span=0.064)
    rivets(m, [(s * 0.2175, 0.186, k * 0.0) for s in (-1, 1) for k in (1,)], 0.001)
    m.socket("top", (0, 0.21, 0))
    m.socket("floor", (0, 0.012, 0))
    return m


@entry("cook-pot-lid", "Pot lid", (28, 34), "The domed teal lid of the stockpot, with a brass knob. Its rim sits on Y = 0. Scale it to 0.73 for the saucepan.")
def pot_lid():
    m = Piece(512, ao=0.05, mat="gloss", rough={"gloss": 0.34})
    base = glaze(TEAL)

    def paint(s):
        c = base(s)
        c = lay(c, "2f2e38", ease(0.2115, 0.2135, s.r) * (s.y > -0.01))
        c = lay(c, CREAM, 0.95 * ease(0.0045, 0.0035, np.abs(s.r - 0.168)) * (s.m[:, 1] > 0))
        return lay(c, "d9cdb4", ease(0.0, -0.4, s.m[:, 1]) * (s.r < 0.2))

    m.lathe([(0, 0.052), (0.10, 0.040), (0.175, 0.014), (0.205, 0.004), (0.213, 0), (0.2225, 0.002), (0.2255, 0.007), (0.222, 0.0125), (0.205, 0.0165), (0.190, 0.026), (0.150, 0.046), (0.095, 0.061), (0.045, 0.068), (0, 0.070)], 40, paint)
    m.lathe(curve([(0.030, 0.066), (0.024, 0.074), (0.016, 0.084), (0.022, 0.096), (0.033, 0.108), (0.031, 0.121), (0.017, 0.129), (0, 0.131)], 2), 18, brass(), mat="brass")
    m.socket("grip", (0, 0.115, 0))
    m.socket("top", (0, 0.131, 0))
    return m


@entry("cook-wok", "Wok", (30, 38), "A wide steel wok, blued by the heat, with an oak handle along +Z and a small loop opposite.")
def wok():
    m = Piece(512, ao=0.05, rough={"gloss": 0.4}, mat="gloss")

    def heat(s):
        c = ramp(s.r / 0.29, (0, "4b464c"), (0.28, "5b463f"), (0.45, "4a4152"), (0.64, "3e4a63"), (0.84, "4c5566"), (0.97, "868c97"), (1.02, "b9bfc4"))
        c = shade(c, 0.10 * noise(s.p, 13, 3, 3))
        dent = noise(s.p, 24, 6, 1)
        return shade(c, 0.05 * dent)

    pan(
        m,
        [(0, 0), (0.060, 0), (0.092, 0.0045), (0.170, 0.0275), (0.234, 0.062), (0.274, 0.0955), (0.2865, 0.1055), (0.291, 0.1085), (0.2885, 0.1115)],
        [(0.2835, 0.1085), (0.271, 0.0935), (0.228, 0.060), (0.166, 0.0365), (0.104, 0.0245), (0.05, 0.0203), (0, 0.020)],
        44,
        lambda s: shade(heat(s), -0.14 + 0.1 * s.n[:, 1]),
        heat,
    )
    long_handle(m, 0.282, 0.092, 0.63, 0.130, r=0.022, accent=CHERRY, collar=0.38)
    m.tube([(-0.052, 0.090, -0.268), (-0.046, 0.108, -0.312), (0, 0.114, -0.328), (0.046, 0.108, -0.312), (0.052, 0.090, -0.268)], [0.011, 0.0095, 0.0105, 0.0095, 0.011], brass(), 8, steps=3, mat="brass")
    m.socket("top", (0, 0.020, 0))
    m.socket("grip", (0, 0.122, 0.52))
    return m


def bamboo(tone="d9ae62", seed=0):
    def paint(s):
        c = shade(s.fill(tone), 0.05 * noise(s.w, (60, 9, 60), seed) + 0.05 * noise(s.w, 6, seed + 1))
        return lay(c, "f6dc9c", 0.5 * ease(0.007, 0.001, s.edge))

    return paint


def hoop(s, lo, hi, *, stitch=0.0):
    """Bent bamboo: long pale fibres with a darker line at each edge."""
    c = shade(s.fill("dcb267"), 0.055 * noise(np.column_stack((s.a * 0.1, s.y, 0 * s.y)), (6, 190, 1), 2) + 0.05 * np.sin(3 * s.a + 1))
    c = lay(c, "f7dfa4", 0.55 * ease(0.005, 0.001, np.minimum(np.abs(s.y - lo), np.abs(s.y - hi))))
    if stitch:
        # Two crossed cane laces, front and back.
        for at in (0.55, 0.55 + pi):
            u = (np.remainder(s.a - at + pi, tau) - pi) * 0.2
            for k in (-1, 0, 1):
                c = lay(c, "8a5a28", 0.85 * ease(0.0052, 0.0036, np.abs(u - 0.016 * k + 0.12 * (s.y - (lo + hi) / 2))))
                c = lay(c, "c58f45", 0.9 * ease(0.0034, 0.0022, np.abs(u - 0.016 * k + 0.12 * (s.y - (lo + hi) / 2))))
    return c


@entry("cook-bamboo-steamer", "Bamboo steamer", (26, 38), open="One steamer tier with a slatted floor at 0.03 m. Stack more tiers at 0.11 m.", closed="The tier under its woven lid.")
def bamboo_steamer(state):
    m = Piece(512, ao=0.06)

    def slats(s):
        q = (s.z + 0.015) / 0.031
        f = np.abs(q - np.round(q)) * 0.031
        i = np.round(q)
        c = shade(s.fill("e3bd78"), 0.05 * np.sin(i * 7.3) + 0.05 * noise(s.p, (10, 1, 120), 3))
        c = lay(c, "f8e4b4", 0.5 * ease(0.0045, 0.008, f) * ease(0.013, 0.009, f))
        batten = np.abs(np.abs(s.x) - 0.075) < 0.012
        return lay(c, np.where(batten[:, None], rgb("8d6532"), rgb("4a3118")), ease(0.0042, 0.0028, np.abs(0.0155 - f)))

    wall = lambda s: hoop(s, 0.030, 0.080)  # noqa: E731
    m.lathe([(0, 0.014), (0.183, 0.014), (0.184, 0), (0.2, 0), (0.2035, 0.004), (0.2035, 0.026), (0.2, 0.030)], 38, lambda s: hoop(s, 0, 0.03, stitch=1), density=0.9)
    m.lathe([(0.2, 0.030), (0.1965, 0.031), (0.1965, 0.080), (0.2, 0.081)], 38, wall)
    m.lathe([(0.2, 0.081), (0.2035, 0.085), (0.2035, 0.106), (0.2, 0.110), (0.1865, 0.110), (0.1835, 0.107)], 38, lambda s: hoop(s, 0.08, 0.11, stitch=1))
    if state == "open":
        m.lathe([(0.1835, 0.107), (0.183, 0.030)], 38, lambda s: shade(hoop(s, 0.03, 0.11), -0.12))
        m.lathe([(0.184, 0.030), (0, 0.030)], 38, slats)
        m.socket("top", (0, 0.030, 0))
        m.socket("stack", (0, 0.110, 0))
        return m

    def weave(s):
        k = 0.021
        a, b = (s.x + s.z) / k / 2**0.5, (s.x - s.z) / k / 2**0.5
        i, j = np.floor(a), np.floor(b)
        over = (i + j) % 2 == 0
        fa, fb = a - i - 0.5, b - j - 0.5
        across, run = np.where(over, fa, fb), np.where(over, fb, fa)
        c = shade(ramp(np.abs(across), (0, "efcd86"), (0.36, "d9ab5c"), (0.5, "9a6b30")), 0.05 * np.sin(np.where(over, i, j) * 5.3))
        return shade(c, -0.22 * ease(0.3, 0.5, np.abs(run)))

    m.lathe([(0.1945, 0.111), (0.2055, 0.111), (0.2085, 0.115), (0.2085, 0.139), (0.205, 0.143), (0.198, 0.1435)], 38, lambda s: hoop(s, 0.11, 0.1435, stitch=1))
    m.lathe(np.vstack(([(0.198, 0.1435)], curve([(0.192, 0.149), (0.150, 0.166), (0.090, 0.177), (0.035, 0.181), (0, 0.1815)], 2))), 38, weave)
    m.tube([(-0.036, 0.178, 0), (-0.024, 0.200, 0), (0, 0.207, 0), (0.024, 0.200, 0), (0.036, 0.178, 0)], 0.0085, bamboo("c48a3e"), 8)
    m.socket("top", (0, 0.030, 0))
    m.socket("grip", (0, 0.205, 0))
    return m


@entry("cook-baking-tray", "Baking tray", (26, 44), "A dark steel tray with a rolled rim, 0.72 m wide. It slides into the oven and holds one pizza or a row of loaves.")
def baking_tray():
    m = Piece(512, ao=0.045, rough={"steel": 0.42})
    from shapely import LinearRing, distance, points

    corner = LinearRing(rounded(0.65, 0.43, 0.04, 5))

    def paint(s):
        c = shade(s.fill("6d6f7d"), 0.09 * noise(s.p, 6, 2, 3) + 0.03 * noise(s.p, (3, 60, 90), 4))
        d = distance(points(s.x, s.z), corner)
        inside = (s.y < 0.02) & (s.m[:, 1] > 0.7)
        c = lay(c, "4a3b38", 0.6 * ease(0.05, 0.0, d) * ease(-0.5, 0.6, noise(s.p, 9, 5)) * inside)
        c = lay(c, "9da3b0", 0.35 * ease(0.2, 0.9, noise(s.p, 3.4, 8)) * inside)
        for x, z, r in ((-0.17, 0.05, 0.075), (0.12, -0.06, 0.09)):
            c = lay(c, "56505a", 0.45 * ease(0.010, 0.0, np.abs(np.hypot(s.x - x, s.z - z) - r)) * inside)
        return lay(c, "b9c0c8", 0.7 * ease(0.024, 0.029, s.y))

    ring_at = lambda q: rounded(0.72 - 2 * q, 0.50 - 2 * q, 0.058 - q, 5)  # noqa: E731
    lip = ((0.034, 0), (0.024, 0.003), (0.007, 0.019), (0, 0.024), (0.002, 0.0292), (0.009, 0.0305), (0.0145, 0.027), (0.030, 0.0135), (0.036, 0.012))
    m.prism(ring_at(0), [(ring_at(q), y) for q, y in lip], paint, mat="steel")
    m.socket("top", (0, 0.012, 0))
    return m


@entry("cook-cake-tin", "Cake tin", (30, 38), "A springform tin with a brass clip on +X. The base is 0.33 m across.")
def cake_tin():
    m = Piece(256, ao=0.05)
    base = steel("aab4b9", along="x")

    def outside(s):
        wall = ease(0.75, 0.3, np.abs(s.n[:, 1]))
        c = shade(base(s), wall * (0.10 * np.sin(2 * s.a + 0.7) + 0.04 * np.sin(7 * s.a)))
        c = lay(c, "7f8b94", 0.55 * ease(0.003, 0.001, np.abs(s.y - 0.012)))
        return lay(c, "ffffff", wall * 0.35 * ease(0.95, 1, np.cos(s.a + 0.4)))

    def inner(s):
        c = shade(s.fill("98a2a9"), 0.05 * noise(s.p, 9, 3) + 0.03 * np.sin(s.r * 420) * (s.m[:, 1] > 0.8))
        return lay(c, "8a7668", 0.35 * ease(0.1, 0.8, noise(s.p, 7, 5)))

    pan(m, [(0, 0), (0.166, 0), (0.1735, 0.004), (0.1735, 0.013), (0.1695, 0.016), (0.1695, 0.074), (0.1735, 0.0785), (0.1745, 0.083), (0.170, 0.0855)], [(0.1655, 0.083), (0.165, 0.072), (0.165, 0.013), (0.160, 0.008), (0, 0.008)], 36, outside, inner, mat="steel")
    for z in (-0.016, 0.016):
        m.box((0.172, 0.028, z), (0.012, 0.034, 0.012), steel(), 0.003, mat="steel")
    strap(m, [(0.180, 0.046, -0.030), (0.186, 0.046, 0.0), (0.182, 0.046, 0.036), (0.178, 0.046, 0.054)], [0.017, 0.019, 0.017, 0.012], 0.006, brass(), up=X, mat="brass")
    m.socket("top", (0, 0.008, 0))
    return m


@entry("cook-pie-dish", "Pie dish", (28, 40), "A fluted dish, teal outside and cream inside. The base of the pie sits at 0.01 m.")
def pie_dish():
    m = Piece(512, ao=0.05, mat="gloss", rough={"gloss": 0.32})
    flute = lambda a, r, y: (r * (1 + 0.05 * (np.abs(np.cos(8 * a)) ** 0.75 - 0.7) * ease(0.150, 0.186, r)), y + 0.003 * (np.abs(np.cos(8 * a)) - 0.6) * ease(0.175, 0.195, r))  # noqa: E731
    base, cream = glaze(TEAL), china("f8efdb")

    def outside(s):
        c = base(s)
        return lay(shade(c, 0.3 * (np.abs(np.cos(8 * s.a)) ** 0.75 - 0.75) * ease(0.155, 0.18, s.r)), "8cc7b8", 0.35 * ease(0.050, 0.058, s.y))

    def inner(s):
        c = cream(s)
        c = shade(c, 0.16 * (np.abs(np.cos(8 * s.a)) ** 0.75 - 0.75) * ease(0.158, 0.18, s.r))
        c = lay(c, "e2cfa6", 0.35 * ease(0.0, 0.8, noise(s.p, 8, 6)) * ease(0.1, 0.16, s.r))
        return lay(c, tint(TEAL, 0.12), ease(0.0545, 0.0565, s.y))

    pan(m, [(0, 0), (0.148, 0), (0.158, 0.004), (0.180, 0.044), (0.190, 0.0545), (0.1985, 0.0575), (0.1985, 0.0605)], [(0.189, 0.0605), (0.179, 0.052), (0.1605, 0.0165), (0.155, 0.010), (0, 0.010)], 96, outside, inner, shape=flute)
    m.socket("top", (0, 0.010, 0))
    return m


@entry("cook-mixing-bowl", "Mixing bowl", (28, 36), empty="A big cream bowl with blue bands and a pouring lip on +X.", batter="Half full of pancake batter.", dough="A soft ball of dough proving in the bowl.")
def mixing_bowl(state):
    m = Piece(512, ao=0.07, mat="gloss", rough={"gloss": 0.34})

    def lip(a, r, y):
        k = np.exp(-(((np.remainder(a - pi / 2 + pi, tau) - pi) / 0.24) ** 2)) * ease(0.09, 0.15, y)
        return r * (1 + 0.075 * k), y - 0.004 * k

    out = banded(china(), (0.082, 0.104, BLUE), (0.112, 0.119, BLUE))
    cream = china()

    def inner(s):
        c = lay(cream(s), "dccbb0", 0.35 * ease(0.09, 0.02, s.y))
        return lay(c, BLUE, ease(0.1395, 0.1415, s.y))

    pan(
        m,
        [(0, 0.006), (0.084, 0.006), (0.090, 0), (0.104, 0), (0.108, 0.010), (0.142, 0.042), (0.172, 0.082), (0.189, 0.124), (0.1945, 0.141), (0.2005, 0.146), (0.2, 0.1505), (0.194, 0.1515)],
        [(0.188, 0.147), (0.183, 0.128), (0.166, 0.085), (0.136, 0.048), (0.095, 0.023), (0.05, 0.0175), (0, 0.017)],
        40,
        out,
        inner,
        shape=lip,
    )
    if state == "batter":

        def swirl(s):
            r = s.r / 0.17
            c = shade(s.fill("f2d98f"), 0.04 * noise(s.p, 9, 3))
            f = np.sin(s.a * 2 - np.log(s.r + 0.03) * 7.5 + 0.35 * noise(s.p, 7, 4))
            c = lay(c, "fff0c0", 0.65 * ease(0.35, 0.95, f) * ease(1.0, 0.7, r))
            c = lay(c, "d3ac5a", 0.45 * ease(-0.45, -0.95, f) * ease(1.0, 0.75, r))
            for a, q, w in ((0.7, 0.72, 0.0075), (2.4, 0.5, 0.0055), (3.6, 0.8, 0.0085), (5.1, 0.62, 0.006)):
                d = np.hypot(s.x - 0.17 * q * sin(a), s.z - 0.17 * q * cos(a))
                c = lay(c, "c9a050", 0.7 * ease(0.0022, 0.0006, np.abs(d - w)))
            return lay(c, "e4c070", 0.5 * ease(0.93, 1.0, r))

        wavy = lambda a, r, y: (r, y + 0.0035 * np.sin(2 * a - np.log(r + 0.03) * 7.5) * ease(0.17, 0.10, r) * ease(0.0, 0.03, r))  # noqa: E731
        m.lathe([(0.1755, 0.1015), (0.168, 0.1035), (0.145, 0.105), (0.115, 0.1055), (0.085, 0.106), (0.055, 0.1065), (0.025, 0.107), (0, 0.107)], 32, swirl, shape=wavy)
        m.socket("top", (0, 0.105, 0))
    elif state == "dough":

        def floury(s):
            c = ramp(s.y / 0.19, (0.4, "d9b981"), (0.65, "efd9ab"), (1, "f8ebca"))
            c = lay(c, "fffaf0", 0.75 * ease(0.1, 0.7, noise(s.p, 17, 2, 3)) * ease(0.12, 0.17, s.y))
            fold = np.abs(s.x * 0.5 + s.z * 0.87 - 0.02 * np.sin(s.x * 24))
            return lay(c, "cda56c", 0.65 * ease(0.0055, 0.001, fold) * ease(0.105, 0.05, s.r))

        lump = lambda a, r, y: (r * (1 + 0.022 * np.cos(3 * a + 1) + 0.012 * np.cos(5 * a)), y - 0.004 * np.cos(2 * a) * ease(0, 0.08, r))  # noqa: E731
        m.lathe(curve([(0.158, 0.080), (0.163, 0.110), (0.150, 0.146), (0.112, 0.175), (0.055, 0.189), (0, 0.192)], 3), 34, floury, shape=lump, mat="satin")
        m.socket("top", (0, 0.192, 0))
    else:
        m.socket("top", (0, 0.105, 0))
    m.socket("floor", (0, 0.017, 0))
    return m


@entry("cook-colander", "Colander", (28, 34), "Cream enamel with a cherry rim, two handles and rings of drain holes. Stands on a small foot.")
def colander():
    m = Piece(512, ao=0.05, mat="gloss", rough={"gloss": 0.36})
    outer = np.array([(0, 0.016), (0.058, 0.018), (0.112, 0.034), (0.156, 0.066), (0.183, 0.106), (0.1915, 0.130), (0.198, 0.1345), (0.1985, 0.139), (0.193, 0.141)])
    inner = np.array([(0.187, 0.1365), (0.178, 0.107), (0.1515, 0.0705), (0.108, 0.0405), (0.056, 0.0255), (0, 0.024)])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(inner[::-1], axis=0), axis=1))]
    radii = inner[::-1, 0]
    rows = [(0.0, 1)] + [(0.026 * k, 6 * k) for k in range(1, 5)] + [(0.026 * k + 0.004, 26) for k in (5, 6)]

    def holes(s, c, dark, lit):
        t = np.interp(s.r, radii, arc)
        for i, (at, n) in enumerate(rows):
            q = s.a * n / tau + 0.5 * (i % 2)
            d = np.hypot((q - np.round(q)) * tau / n * s.r, t - at) if n > 1 else t
            c = lay(c, lit, 0.7 * ease(0.0095, 0.0075, d))
            c = lay(c, dark, ease(0.0072, 0.0056, d))
        return c

    base = china("f4ead2")

    def outside(s):
        c = lay(base(s), "ffffff", 0.3 * ease(0.9, 1, np.cos(s.a + 0.5)) * (s.n[:, 1] < 0.6))
        return lay(holes(s, c, "57484a", "fffaf0"), CHERRY, ease(0.1285, 0.1305, s.y))

    def within(s):
        c = lay(base(s), "d9c8a8", 0.3 * ease(0.09, 0.02, s.y))
        return lay(holes(s, c, "57484a", "fffaf0"), CHERRY, ease(0.1285, 0.1305, s.y))

    pan(m, outer, inner, 40, outside, within)
    m.lathe([(0.082, 0.024), (0.078, 0.004), (0.083, 0), (0.094, 0), (0.0965, 0.005), (0.097, 0.026)], 30, glaze(CHERRY), density=0.8)
    ears(m, 0.194, 0.124, reach=0.05, span=0.058, thick=0.0105, paint=glaze(CHERRY), mat="gloss")
    m.socket("top", (0, 0.024, 0))
    return m


@entry("cook-fry-basket", "Fry basket", (32, 36), "A wire basket for the fryer with a red grip along +Z. Chips and fish sit on its floor at 0.012 m.")
def fry_basket():
    m = Piece(256, ao=0.0, mat="steel")
    wire = lambda s: shade(steel("aab6bd")(s), 0.18 * s.n[:, 1])  # noqa: E731
    w, d, h, r = 0.312, 0.232, 0.156, 0.0043
    for y, k, t in ((0.0065, 0.90, r), (0.056, 0.945, r), (0.104, 0.98, r), (h, 1.02, 0.0085)):
        o = rounded(w * k, d * k, 0.035, 2)[::-1]
        m.tube([(x, y, z) for x, z in o], t, wire, 6 if t > r else 4, closed=True, density=0.7 if t == r else 1.0)
    for axis, count, half, across in (("x", 8, w / 2, d / 2), ("z", 6, d / 2, w / 2)):
        p = m.part()
        a = across
        pts = [(-a * 1.02, h, 0), (-a * 0.945, 0.056, 0), (-a * 0.86, 0.0065, 0), (a * 0.86, 0.0065, 0), (a * 0.945, 0.056, 0), (a * 1.02, h, 0)]
        p.tube(pts, r, wire, 4, smooth=False, ends=(False, False), density=0.7)
        for i in range(count):
            u = (i - (count - 1) / 2) * (2 * half * 0.80 / (count - 1))
            m.place(p, (u, 0, 0) if axis == "x" else (0, 0.004, u), spin(90 if axis == "x" else 0))
    for s in (-1, 1):
        m.tube([(s * 0.052, 0.118, 0.112), (s * 0.052, 0.160, 0.128), (s * 0.030, 0.196, 0.20), (s * 0.018, 0.214, 0.29)], 0.0068, wire, 7)
    m.box((0, 0.108, 0.1155), (0.135, 0.020, 0.008), wire, 0.003)
    with m.at((0, 0.212, 0.275), spin(pitch=84)):
        m.lathe(curve([(0, 0), (0.024, 0.003), (0.0225, 0.03), (0.026, 0.11), (0.027, 0.165), (0.020, 0.198), (0, 0.204)], 2), 14, enamel(CHERRY, worn=0.3, chips=0), mat="satin", shape=lambda a, q, y: (q * np.sin(a) * 1.15, y, q * np.cos(a) * 0.86))
    m.tube([(-0.032, 0.154, -0.118), (-0.03, 0.150, -0.150), (0.03, 0.150, -0.150), (0.032, 0.154, -0.118)], 0.0062, wire, 6)
    m.socket("top", (0, 0.012, 0))
    m.socket("grip", (0, 0.222, 0.38))
    return m


# Hand tools. Each draw function lays the tool along X with its handle towards +X.


def draw_ladle(m, tone=TEAL, grip=True):
    bright = steel("b1bdc4")
    with m.at((-0.145, 0, 0)):
        pan(m, [(0, 0), (0.030, 0.002), (0.052, 0.016), (0.0655, 0.040), (0.0685, 0.056), (0.0665, 0.0585)], [(0.063, 0.055), (0.0595, 0.040), (0.047, 0.0195), (0.028, 0.0075), (0, 0.006)], 24 if grip else 16, bright, lambda s: shade(bright(s), -0.1 + 0.12 * ease(0.01, 0.05, s.y)), mat="steel")
    strap(m, [(-0.083, 0.050, 0), (-0.070, 0.063, 0), (-0.040, 0.068, 0), (0.02, 0.057, 0), (0.075, 0.043, 0)], [0.038, 0.030, 0.023, 0.021, 0.021], [0.008, 0.009, 0.011, 0.012, 0.013], bright, b=0.0035, mat="steel")
    if grip:
        with m.at((0.060, 0.047, 0), spin(roll=-8.5)):
            handle(m, 0, 0.158, 0.0225, tone)


def draw_turner(m, tone=TEAL, grip=True):
    bright = steel("b1bdc4")
    for z in (-0.051, -0.017, 0.017, 0.051):
        m.box((-0.137, 0.002, z), (0.112, 0.008, 0.0195), bright, 0.0025, mat="steel")
    cast(m, rounding([(-0.224, 0.063), (-0.186, 0.0607), (-0.186, -0.0607), (-0.224, -0.063)], [0.014, 0.0, 0.0, 0.014]), [(0.002, 0), (0, 0.003), (0.0015, 0.0095)], bright, mat="steel")
    cast(m, rounding([(-0.092, 0.0607), (-0.066, 0.050), (-0.048, 0.016), (-0.048, -0.016), (-0.066, -0.050), (-0.092, -0.0607)], [0, 0.016, 0.012, 0.012, 0.016, 0]), [(0.001, 0.001), (0, 0.004), (0.0015, 0.0105)], bright, mat="steel")
    strap(m, [(-0.068, 0.0055, 0), (-0.042, 0.015, 0), (-0.012, 0.036, 0), (0.035, 0.040, 0), (0.075, 0.036, 0)], [0.032, 0.028, 0.022, 0.020, 0.021], [0.008, 0.010, 0.011, 0.012, 0.013], bright, b=0.0035, mat="steel")
    if grip:
        with m.at((0.058, 0.0385, 0), spin(roll=-6)):
            handle(m, 0, 0.158, 0.0225, tone)


def draw_whisk(m, tone=TEAL, loops=5, n=12, hole=True, side_count=5):
    wire = lambda s: shade(steel("bcc7cd")(s), 0.16 * s.n[:, 1])  # noqa: E731
    p = m.part()
    side = [(0.03, 0.010), (-0.035, 0.033), (-0.105, 0.060), (-0.168, 0.053), (-0.206, 0.027)]
    p.tube([(x, y, 0) for x, y in side] + [(-0.2165, 0, 0)] + [(x, -y, 0) for x, y in side[::-1]], 0.0042, wire, side_count, steps=2, ends=(False, False), mat="steel", density=0.6)
    for i in range(loops):
        m.place(p, (0, 0, 0), rot(i * 180 / loops + 18, X))
    handle(m, 0.026, 0.205, 0.0235, tone, n=n, hole=hole)


def draw_spoon(m, tone=OAK, n=16):
    """One piece of oak: a shallow bowl running into a long handle."""
    base = timber(tone, along="x", seed=5, grain=0.9, worn=0.5)
    # A round-ended bowl, then a stem that thickens towards the end of the handle.
    q = np.array([0.0, 0.06, 0.22, 0.5, 0.86, 1.22, 1.5])
    bowl = [(-0.227 + 0.0755 * (1 - cos(t)), 0.0465 * sin(min(t, 1.45)) ** 0.85 if t < 1.6 else 0) for t in q]
    x = np.array([u for u, _ in bowl] + [-0.128, -0.100, -0.078, -0.055, 0.0, 0.09, 0.175, 0.214, 0.226])
    half = np.array([max(w, 0.004) for _, w in bowl] + [0.0445, 0.034, 0.022, 0.0145, 0.0125, 0.0150, 0.0175, 0.0145, 0.005])
    k = len(x)
    deep = np.interp(np.arange(k), [0, 1, 3, 6, 8, 11, 14, 15], [0.005, 0.010, 0.0145, 0.0165, 0.016, 0.0115, 0.0125, 0.004])
    rise = np.interp(np.arange(k), [0, 2, 5, 7, 9, 10, 12, 15], [0.0235, 0.0185, 0.0165, 0.0175, 0.026, 0.0285, 0.022, 0.0125])
    dish = np.interp(np.arange(k), [0, 2, 4, 6, 8, 9, 15], [0.0, 0.004, 0.0165, 0.018, 0.010, 0, 0])
    a = np.linspace(0, tau, n + 1)[:-1]
    rings = []
    for u, w, d, y, h in zip(x, half, deep, rise, dish):
        z, v = np.sin(a) * w, np.cos(a) * d
        v = np.where(v > 0, np.minimum(v, d * 0.7) - h * np.clip(1 - (z / w / 0.86) ** 2, 0, 1), v)
        rings.append(np.column_stack((np.full(n, u), y + v, z)))

    def paint(s):
        c = base(s)
        e = np.hypot((s.x + 0.152) / 0.066, s.z / 0.040)
        up = ease(0.0, 0.5, s.m[:, 1])
        c = lay(c, "8a4f26", 0.55 * ease(1.0, 0.25, e) * up)
        return lay(c, "f3cc92", 0.6 * ease(0.10, 0.0, np.abs(e - 1.06)) * up)

    m.loft(rings, paint, flip=False, crease=66)


def draw_tongs(m, tone=TEAL):
    bright = steel("b1bdc4")
    for s in (-1, 1):
        path = [(0.200, 0.016, s * 0.006), (0.170, 0.016, s * 0.022), (0.09, 0.016, s * 0.041), (-0.03, 0.016, s * 0.058), (-0.115, 0.016, s * 0.064), (-0.152, 0.016, s * 0.050)]
        strap(m, path, [0.026, 0.030, 0.032, 0.029, 0.029, 0.031], 0.012, bright, up=V(0, 0, s), b=0.0035, mat="steel")
        # Padded grip over the middle of the arm.
        strap(m, [(0.150, 0.016, s * 0.0268), (0.10, 0.016, s * 0.039), (0.03, 0.016, s * 0.0500), (0.005, 0.016, s * 0.0535)], [0.030, 0.0365, 0.0365, 0.031], [0.018, 0.0250, 0.0250, 0.018], enamel(tone, worn=0.3, chips=0, brush="x"), up=V(0, 0, s), b=0.005)
        with m.at((-0.176, 0.016, s * 0.035), spin(roll=90) @ spin(yaw=0)):
            m.pillow((0, -0.034, 0), (0.034, 0.072, 0.024), bright, n=14, rows=6, square=0.7, puff=0.6, mat="steel")
    with m.at((0.205, 0.016, 0)):
        m.lathe([(0, -0.015), (0.012, -0.015), (0.015, -0.011), (0.015, 0.011), (0.012, 0.015), (0, 0.015)], 14, brass(), mat="brass")


@entry("cook-ladle", "Ladle", (24, 42), "A deep steel ladle with a teal grip and a hanging ring.")
def ladle():
    m = Piece(256, ao=0.03)
    draw_ladle(m)
    m.socket("grip", (0.145, 0.031, 0))
    m.socket("top", (-0.145, 0.045, 0))
    return m


@entry("cook-turner", "Fish slice", (24, 46), "A slotted steel turner with a teal grip. The blade slides under a patty on -X.")
def turner():
    m = Piece(256, ao=0.02)
    draw_turner(m)
    m.socket("grip", (0.140, 0.026, 0))
    m.socket("top", (-0.140, 0.009, 0))
    return m


@entry("cook-whisk", "Balloon whisk", (24, 40), "Five steel loops on a teal handle, resting on its side.")
def whisk():
    m = Piece(256, ao=0.0)
    with m.resting():
        with m.at((0, 0.06, 0), spin(roll=-6.8)):
            draw_whisk(m)
    m.socket("grip", (0.120, 0.034, 0))
    return m


@entry("cook-tongs", "Tongs", (24, 48), "Sprung steel tongs with teal grips. The jaws open towards -X.")
def tongs():
    m = Piece(256, ao=0.025)
    draw_tongs(m)
    m.socket("grip", (0.08, 0.016, 0))
    return m


@entry("cook-wooden-spoon", "Wooden spoon", (24, 46), "A broad oak spoon with a darkened bowl.")
def wooden_spoon():
    m = Piece(256, ao=0.02)
    with m.resting():
        draw_spoon(m)
    m.socket("grip", (0.13, 0.018, 0))
    return m


@entry("cook-rolling-pin", "Rolling pin", (24, 34), "A floury oak roller with teal handles, 0.56 m long.")
def rolling_pin():
    m = Piece(256, ao=0.03)
    base = timber(PINE, along="y", seed=8, grain=1.1, worn=0.5)

    def roller(s):
        c = base(s)
        c = lay(c, "fff8e8", 0.6 * ease(0.15, 0.7, noise(s.p, (13, 6, 13), 3, 3)) * ease(0.17, 0.11, np.abs(s.y)))
        return lay(c, "a66f38", 0.4 * ease(0.168, 0.176, np.abs(s.y)))

    with m.at((0, 0.044, 0), ON_SIDE):
        m.lathe([(0, -0.18), (0.034, -0.18), (0.0425, -0.174), (0.044, -0.162), (0.044, 0.162), (0.0425, 0.174), (0.034, 0.18), (0, 0.18)], 22, roller)
        for s in (-1, 1):
            with m.at((0, 0, 0), np.eye(3) if s > 0 else spin(roll=180)):
                m.lathe([(0, 0.178), (0.021, 0.178), (0.0235, 0.183), (0.0225, 0.192), (0, 0.193)], 14, brass(), mat="brass")
                m.lathe(curve([(0.0135, 0.19), (0.0165, 0.205), (0.0215, 0.235), (0.0205, 0.262), (0.0125, 0.278), (0, 0.281)], 2), 14, enamel(TEAL, worn=0.4, chips=0.2))
    m.socket("grip", (0.235, 0.044, 0))
    m.socket("grip-left", (-0.235, 0.044, 0))
    return m


@entry("cook-pizza-peel", "Pizza peel", (28, 46), "A broad planked paddle that carries one pizza. The handle runs along +Z.")
def pizza_peel():
    m = Piece(512, ao=0.03)
    o = rounding(
        [(-0.27, 0.16), (-0.27, -0.255), (-0.20, -0.285), (0.20, -0.285), (0.27, -0.255), (0.27, 0.16), (0.205, 0.262), (0.052, 0.318), (0.026, 0.42), (0.026, 0.78), (-0.026, 0.78), (-0.026, 0.42), (-0.052, 0.318), (-0.205, 0.262)],
        [0.06, 0.05, 0.05, 0.05, 0.05, 0.06, 0.06, 0.05, 0.08, 0.024, 0.024, 0.08, 0.05, 0.06],
        3,
    )
    base = timber(PINE, along="z", plank=0.108, seed=14, worn=0.7)

    def paint(s):
        c = base(s)
        up = s.m[:, 1] > 0.6
        c = lay(c, "6b3f22", 0.45 * up * ease(0.03, 0.0, np.abs(np.hypot(s.x - 0.03, s.z + 0.01) - 0.215)) * ease(0.0, 0.6, noise(s.p, 11, 6, 3)))
        c = lay(c, "fff8e8", 0.65 * up * ease(0.2, 0.7, noise(s.p, 14, 3, 3)) * ease(0.26, 0.16, np.hypot(s.x, s.z)))
        c = lay(c, shade(s.fill(CHERRY), 0.05 * noise(s.p, 18, 2)), ease(0.655, 0.658, s.z))
        c = lay(c, CREAM, ease(0.0075, 0.006, np.abs(s.z - 0.656)))
        return c

    cast(m, o, [(0.005, 0), (0, 0.006), (0, 0.018), (0.005, 0.024)], paint)
    ring(m, 0.0165, 0.0042, brass(), at=(0, 0.018, 0.792), n=12, side=5)
    m.socket("top", (0, 0.024, 0))
    m.socket("grip", (0, 0.012, 0.58))
    return m


@entry("cook-pizza-cutter", "Pizza cutter", (24, 44), "A bright steel wheel on a red handle, lying flat.")
def pizza_cutter():
    m = Piece(256, ao=0.025)
    base = steel("b9c4ca")

    def wheel(s):
        c = shade(base(s), 0.05 * np.sin(s.r * 700) + 0.08 * np.sin(2 * s.a + 0.6))
        c = lay(c, "e6edee", 0.8 * ease(0.066, 0.070, s.r))
        return lay(c, "8b979e", 0.5 * ease(0.0016, 0.0004, np.abs(s.r - 0.066)))

    with m.at((-0.115, 0.017, 0)):
        m.lathe([(0, 0), (0.066, 0), (0.0815, 0.0032), (0.066, 0.0064), (0, 0.0064)], 34, wheel, mat="steel")
        for y in (-0.0055, 0.0064):
            m.lathe([(0, 0), (0.0155, 0), (0.0145, 0.0045), (0, 0.0055)], 12, brass(), at=(0, y, 0), R=None if y > 0 else None, mat="brass")
    for s in (-1, 1):
        strap(m, [(-0.117, 0.0205 + s * 0.0095, 0), (-0.07, 0.0205 + s * 0.0105, 0), (-0.025, 0.0205 + s * 0.0065, 0), (0.030, 0.0205 + s * 0.0035, 0)], [0.026, 0.024, 0.022, 0.022], 0.005, base, mat="steel")
    handle(m, 0.012, 0.195, 0.0205, CHERRY, y=0.0205)
    m.socket("grip", (0.105, 0.0205, 0))
    return m


@entry("cook-grater", "Box grater", (30, 20), "A four-sided steel grater standing upright under a red handle.")
def grater():
    m = Piece(512, ao=0.04)
    base = steel("b7c2c8", along="y")
    H = 0.225

    def paint(s):
        c = base(s)
        side = np.abs(s.m[:, 0]) > np.abs(s.m[:, 2])
        u = np.where(side, s.z, s.x)
        half = np.where(side, 0.062, 0.084) - 0.021 * s.y / H
        panel = ease(half - 0.013, half - 0.016, np.abs(u)) * ease(0.022, 0.026, s.y) * ease(H - 0.026, H - 0.030, s.y)
        # Coarse teeth on the wide faces, fine ones on the narrow faces.
        for on, k, r in ((~side, 0.0265, 0.0075), (side, 0.0165, 0.0043)):
            j = np.round(s.y / k)
            q = u / k + 0.5 * (j % 2)
            dx, dy = (q - np.round(q)) * k, s.y - j * k
            d = np.hypot(dx, dy * np.where(dy > 0, 1.5, 0.95))
            c = lay(c, "f6fafa", 0.85 * on * panel * ease(r * 1.45, r * 1.15, np.hypot(dx, dy + r * 0.35)))
            c = lay(c, "55606a", on * panel * ease(r, r * 0.78, d))
        return c

    rings = []
    for y, k in ((0, 0), (0.004, 1), (H - 0.004, 1), (H, 0)):
        f = 1 - 0.27 * y / H
        o = rounded(0.176 * f - 0.006 * (1 - k), 0.132 * f - 0.006 * (1 - k), 0.014, 2)
        rings.append(np.column_stack((o[:, 0], np.full(len(o), y), o[:, 1])))
    m.loft(rings, paint, close=(True, True), mat="steel", boost=None)
    red = enamel(CHERRY, worn=0.4, chips=0.2, brush="x")
    m.slab((0, H - 0.002, 0), (0.134, 0.016, 0.100), red, r=0.02, b=0.005)
    m.tube([(-0.044, H + 0.006, 0), (-0.046, H + 0.042, 0), (-0.026, H + 0.062, 0), (0.026, H + 0.062, 0), (0.046, H + 0.042, 0), (0.044, H + 0.006, 0)], 0.0115, red, 10, steps=3)
    m.slab((0, 0, 0), (0.186, 0.012, 0.142), red, r=0.02, b=0.004)
    m.socket("grip", (0, H + 0.062, 0))
    return m


# Condiments and storage


@entry("cook-pepper-mill", "Pepper mill", (24, 18), "A turned walnut mill with a brass collar and knob.")
def pepper_mill():
    m = Piece(256, ao=0.03, mat="satin", rough={"satin": 0.42})
    dark = timber("7d4a30", along="y", seed=3, grain=1.1, worn=0.0)
    paint = lambda s: lay(shade(dark(s), 0.14 * s.n[:, 1]), "e0a070", 0.35 * ease(0.93, 1, np.cos(s.a + 0.5)) * ease(0.7, 0.3, np.abs(s.n[:, 1])))  # noqa: E731
    m.lathe(np.vstack(([(0, 0), (0.046, 0)], curve([(0.052, 0.006), (0.052, 0.024), (0.040, 0.036), (0.032, 0.066), (0.034, 0.104), (0.045, 0.136), (0.044, 0.158), (0.034, 0.168)], 2))), 24, paint)
    m.lathe([(0.034, 0.166), (0.039, 0.169), (0.040, 0.176), (0.036, 0.181), (0.030, 0.182)], 24, brass(), mat="brass")
    m.lathe(curve([(0.032, 0.181), (0.045, 0.194), (0.049, 0.214), (0.040, 0.236), (0.020, 0.247), (0, 0.249)], 2), 24, paint)
    m.lathe(curve([(0.010, 0.246), (0.009, 0.253), (0.0165, 0.262), (0.014, 0.274), (0, 0.279)], 2), 14, brass(), mat="brass")
    m.socket("grip", (0, 0.10, 0))
    return m


@entry("cook-salt-cellar", "Salt cellar", (26, 34), "A blue and cream pot heaped with salt, with a tiny oak scoop.")
def salt_cellar():
    m = Piece(256, ao=0.03, mat="gloss")
    out = banded(china(), (0.028, 0.050, BLUE), (0.056, 0.060, BLUE))
    pan(m, [(0, 0.003), (0.042, 0.003), (0.047, 0), (0.056, 0), (0.060, 0.006), (0.070, 0.036), (0.0725, 0.062), (0.0755, 0.068), (0.074, 0.073), (0.069, 0.0735)], [(0.0655, 0.070), (0.064, 0.052)], 30, out, china())

    def salt(s):
        c = shade(s.fill("f8f6f0"), 0.06 * noise(s.p, 80, 2, 2))
        c = lay(c, "c9d2dc", 0.4 * ease(0.2, 0.7, noise(s.p, 46, 4)))
        return lay(c, "ffffff", 0.8 * ease(0.35, 0.6, noise(s.p, 110, 6)))

    m.lathe(curve([(0.065, 0.060), (0.052, 0.071), (0.030, 0.085), (0.012, 0.0925), (0, 0.094)], 2), 24, salt, mat="satin", shape=lambda a, r, y: (r, y + 0.0035 * np.sin(3 * a + 40 * r) * ease(0.065, 0.045, r) * ease(0, 0.01, r)))
    oak = framed(timber(OAK, along="y", seed=2, grain=0.8))
    with m.at((-0.010, 0.099, 0.010), spin(32) @ spin(roll=-64)):
        m.tube([(0, 0.018, 0), (0, 0.06, 0), (0, 0.118, 0)], [0.0075, 0.0068, 0.0100], oak, 10)
        with m.at((0, -0.004, 0), spin(roll=64)):
            pan(m, [(0, -0.020), (0.013, -0.017), (0.0235, -0.006), (0.0255, 0.004), (0.0235, 0.0055)], [(0.0205, 0.003)], 16, oak, oak)
            m.lathe(curve([(0.021, 0.001), (0.013, 0.008), (0, 0.0105)], 1), 14, salt, mat="satin")
    m.socket("top", (0, 0.094, 0))
    return m


@entry("cook-sauce-bottle", "Sauce bottle", (8, 14), ketchup="A red squeezy bottle with a tomato on the label.", mustard="Yellow, with a mustard flower on the label.", mayonnaise="Cream, with an egg on the label.")
def sauce_bottle(state):
    m = Piece(512, ao=0.03, mat="gloss", rough={"gloss": 0.38})
    body, cap = {"ketchup": ("c4271f", "8f1a18"), "mustard": ("eeb01f", "b57a12"), "mayonnaise": ("f3e7c8", "2f6f9a")}[state]
    a = Art(0.15, 0.085)
    a.rect(0, 0, 0.128, 0.076, "fbf3df", 0.018).rect(0, 0, 0.118, 0.066, cap, 0.014).rect(0, 0, 0.111, 0.059, "fbf3df", 0.012)
    if state == "ketchup":
        a.oval(0, -0.004, 0.0225, 0.019, "d2321f").oval(-0.008, 0.002, 0.0065, 0.0042, "f58a68")
        for k in range(5):
            t = k * tau / 5 + 0.3
            a.poly([(0.005 * cos(t + 1.4), 0.0135 + 0.003 * sin(t + 1.4)), (0.017 * cos(t), 0.0135 + 0.0085 * sin(t)), (0.005 * cos(t - 1.4), 0.0135 + 0.003 * sin(t - 1.4))], "4f8a2e")
    elif state == "mustard":
        for k in range(4):
            t = k * tau / 4 + pi / 4
            a.oval(0.0115 * cos(t), 0.003 + 0.0115 * sin(t), 0.0105, 0.0105, "f3bd2c").line([(0.004 * cos(t), 0.003 + 0.004 * sin(t)), (0.013 * cos(t), 0.003 + 0.013 * sin(t))], "d98f17", 0.0016)
        a.oval(0, 0.003, 0.006, 0.006, "b5651a").line([(0, -0.008), (0.003, -0.024)], "4f8a2e", 0.003).oval(0.0115, -0.017, 0.008, 0.004, "5f9c35")
    else:
        a.oval(0, 0, 0.026, 0.019, "ffffff").oval(0.014, -0.006, 0.013, 0.011, "ffffff").oval(-0.013, 0.006, 0.013, 0.010, "ffffff").oval(0, 0.001, 0.0105, 0.0095, "f6b52c").oval(-0.003, 0.004, 0.0036, 0.0026, "ffe08a")
    base = glaze(body, glow=0.35)

    def paint(s):
        c = base(s)
        c = lay(c, tint(body, -0.22), 0.4 * ease(0.0035, 0.001, np.abs(s.y - 0.128)))
        return a.over(c, s.a * 0.054, s.y - 0.070)

    m.lathe([(0, 0.003), (0.040, 0.003), (0.046, 0), (0.0525, 0.004), (0.0545, 0.012), (0.0545, 0.118), (0.0525, 0.126), (0.0525, 0.131), (0.054, 0.138), (0.049, 0.156), (0.036, 0.171), (0.030, 0.175)], 30, paint, density=1.2)
    m.lathe([(0.030, 0.174), (0.0365, 0.176), (0.038, 0.180), (0.037, 0.198), (0.032, 0.2035), (0.018, 0.2065), (0.0145, 0.212), (0.0085, 0.250), (0.0060, 0.256), (0, 0.257)], 24, lambda s: shade(glaze(cap)(s), -0.13 * (np.cos(s.a * 20) > 0.2) * ease(0.179, 0.182, s.y) * ease(0.199, 0.196, s.y)))
    m.socket("grip", (0, 0.075, 0))
    m.socket("tip", (0, 0.257, 0))
    return m


@entry("cook-oil-bottle", "Olive oil bottle", (8, 12), "Golden oil in a green glass bottle with a brass pourer.")
def oil_bottle():
    m = Piece(512, ao=0.0, rough={"glass-alpha": 0.42})
    a = Art(0.15, 0.10)
    a.rect(0, 0, 0.118, 0.092, "f8ecd0", 0.012).rect(0, 0, 0.108, 0.082, "6d7a3c", 0.010).rect(0, 0, 0.102, 0.076, "f8ecd0", 0.008)
    a.line([(-0.034, -0.020), (-0.012, -0.004), (0.012, 0.004), (0.036, 0.022)], "6b5a2c", 0.0024)
    for x, y, t in ((-0.026, -0.006, 2.1), (-0.008, 0.008, 1.9), (0.012, 0.016, 1.8), (0.030, 0.026, 1.3), (-0.012, -0.018, -0.9), (0.012, -0.012, -0.9), (0.034, 0.008, -0.6)):
        a.poly([(x - 0.012 * cos(t), y - 0.012 * sin(t)), (x + 0.0044 * sin(t), y - 0.0044 * cos(t)), (x + 0.014 * cos(t), y + 0.014 * sin(t)), (x - 0.0044 * sin(t), y + 0.0044 * cos(t))], "7f9a42")
    a.oval(-0.004, -0.017, 0.0085, 0.0105, "4d5a26").oval(0.021, -0.006, 0.0085, 0.0105, "5f6e2c")

    def oil(s):
        c = ramp(s.y / 0.2, (0, "b98a14"), (0.5, "dcae24"), (1, "f2cf4c"))
        c = lay(c, "f7ec8c", 0.5 * ease(0.85, 1, np.cos(s.a + 0.6)))
        return lay(c, "f4e680", ease(0.194, 0.197, s.y))

    m.lathe([(0, 0.008), (0.044, 0.008), (0.049, 0.014), (0.049, 0.168), (0.045, 0.184), (0.034, 0.196), (0, 0.197)], 22, oil, mat="gloss", density=0.7)
    m.lathe([(0.0555, 0.034), (0.0562, 0.036), (0.0562, 0.126), (0.0555, 0.128)], 30, lambda s: a.over(shade(s.fill("f8ecd0"), 0.02 * noise(s.p, 30, 1)), s.a * 0.0562, s.y - 0.081), mat="satin", density=1.3, arc=(-1.12, 1.12))
    m.lathe([(0, 0), (0.048, 0), (0.0545, 0.006), (0.0548, 0.165), (0.050, 0.188), (0.034, 0.208), (0.0215, 0.224), (0.0195, 0.250), (0.0225, 0.254), (0.0225, 0.262), (0.018, 0.264)], 26, lambda s: lay(shade(s.fill("a9cf8e"), 0.1 * s.n[:, 1]), "ffffff", 0.7 * ease(0.93, 1, np.cos(s.a + 0.7))), mat="glass", density=0.6)
    m.lathe([(0, 0.230), (0.0165, 0.230), (0.0165, 0.262), (0.021, 0.266), (0.021, 0.274), (0.013, 0.278), (0, 0.278)], 16, skin("a9743c", "c9975a", "dfb67c", 0.28), density=0.7)
    m.tube([(0, 0.274, 0), (0, 0.294, 0), (0.010, 0.312, 0), (0.030, 0.324, 0)], [0.0085, 0.0070, 0.0062, 0.0055], brass(), 10, mat="brass")
    m.socket("grip", (0, 0.09, 0))
    m.socket("tip", (0.034, 0.326, 0))
    return m


@entry("cook-oven-gloves", "Oven gloves", (22, 48), "A pair of quilted red mitts with cream cuffs, one laid over the other.")
def oven_gloves():
    m = Piece(512, ao=0.035, mat="matt")
    o = rounding(
        [(-0.060, 0.125), (-0.066, 0.02), (-0.070, -0.07), (-0.045, -0.135), (0.012, -0.140), (0.050, -0.085), (0.054, -0.025), (0.078, -0.055), (0.108, -0.050), (0.116, -0.015), (0.092, 0.030), (0.060, 0.070), (0.062, 0.125)], [0.012, 0.03, 0.045, 0.045, 0.045, 0.04, 0.012, 0.022, 0.022, 0.026, 0.03, 0.03, 0.012], 3
    )
    from shapely import LinearRing, distance, points

    edge = LinearRing(o)

    def mitt(s):
        c = shade(s.fill("b9333a"), 0.05 * noise(s.p, 9, 1) + 0.04 * noise(s.p, 90, 2, 1))
        a, b = (s.x + s.z) / 0.047, (s.x - s.z) / 0.047
        fa, fb = np.abs(a - np.round(a)), np.abs(b - np.round(b))
        d = np.minimum(fa, fb) * 0.047 / 2**0.5
        c = lay(c, "e2656a", 0.45 * ease(0.004, 0.016, d))
        c = lay(c, "7d1d25", 0.7 * ease(0.0034, 0.0008, d))
        # Cream binding round the edge and a deep checked cuff.
        cuff = s.z > 0.082
        ch = ((np.floor(s.x / 0.0165) + np.floor(s.z / 0.0165)) % 2)[:, None]
        c = np.where(cuff[:, None], np.where(ch > 0, rgb("f4e6c8"), rgb("cf6a62")), c)
        c = lay(c, "8c2730", 0.8 * ease(0.0028, 0.001, np.abs(s.z - 0.082)))
        k = distance(points(s.x, s.z), edge)
        return lay(c, "f7ecd2", ease(0.0085, 0.0065, k) * ease(0.012, 0.020, s.y))

    p = m.part()
    cast(p, o, [(0.013, 0), (0.004, 0.005), (0, 0.016), (0.003, 0.027), (0.0105, 0.035), (0.0185, 0.039)], mitt, density=1.2)
    p.tube([(-0.050, 0.020, 0.118), (-0.052, 0.022, 0.150), (-0.036, 0.022, 0.160), (-0.026, 0.020, 0.120)], 0.0055, "f4e6c8", 7)
    m.place(p, (-0.050, 0, 0.0), spin(16))
    m.place(p, (0.062, 0.034, 0.012), spin(-26) @ spin(roll=4), (-1, 1, 1))
    m.socket("grip", (0, 0.03, 0.05))
    return m


@entry("cook-knife-block", "Knife block", (30, 24), "A leaning oak block with five red-handled knives.")
def knife_block():
    m = Piece(512, ao=0.05)
    # The side of the block as (z, y). Its top face leans forward, square to the knives.
    side = rounding([(-0.112, 0), (0.092, 0), (0.092, 0.046), (0.112, 0.124), (-0.036, 0.2095), (-0.112, 0.078)], [0.010, 0.010, 0.030, 0.012, 0.012, 0.030], 2)
    grain = framed(timber(OAK, along="z", seed=9, worn=0.7, plank=0))

    def paint(s):
        c = grain(s)
        c = lay(c, "6f3d1f", 0.7 * ease(0.0026, 0.0008, np.abs(np.abs(s.y - 0.080) - 0.027)) * (np.abs(s.m[:, 1]) < 0.5))
        return lay(c, "f0c78c", 0.35 * ease(0.0055, 0.003, np.abs(np.abs(s.y - 0.080) - 0.027)) * ease(0.0024, 0.0034, np.abs(np.abs(s.y - 0.080) - 0.027)) * (np.abs(s.m[:, 1]) < 0.5))

    with m.at((-0.080, 0, 0), np.column_stack((Z, X, Y))):
        cast(m, side, [(0.007, 0), (0.002, 0.002), (0, 0.007), (0, 0.153), (0.002, 0.158), (0.007, 0.160)], paint)
    out = unit(V(0, 0.866, 0.5))
    face, down = V(0, 0.1668, 0.038), V(0, -0.5, 0.866)
    p = m.part()
    knife_grip(p, 0.0, 0.128, CHERRY, w=0.042, t=0.030)
    R = np.column_stack((out, X, np.cross(out, X)))
    for x, u, k in ((-0.050, -0.038, 1.0), (0.0, -0.036, 1.12), (0.050, -0.038, 1.0), (-0.027, 0.040, 0.84), (0.027, 0.040, 0.84)):
        m.place(p, face + down * u + X * (x - 0.015 * k) + out * 0.004, R, k)
    m.socket("grip", (0, 0.09, 0))
    return m


@entry("cook-utensil-pot", "Pot of utensils", (24, 20), "A cream crock holding a wooden spoon, whisk, ladle and fish slice.")
def utensil_pot():
    m = Piece(512, ao=0.05, mat="satin")
    out = banded(glaze(CHINA, lit="ffffff", low="cdbb9d", glow=0.3), (0.050, 0.104, TEAL), (0.112, 0.117, TEAL), (0.037, 0.042, TEAL))
    pan(
        m,
        [(0, 0.003), (0.064, 0.003), (0.070, 0), (0.081, 0), (0.086, 0.006), (0.0895, 0.040), (0.0895, 0.128), (0.086, 0.147), (0.089, 0.156), (0.0945, 0.162), (0.093, 0.168), (0.086, 0.169)],
        [(0.081, 0.164), (0.080, 0.148), (0.081, 0.05), (0, 0.048)],
        28,
        out,
        lambda s: shade(china()(s), -0.45 * ease(0.16, 0.10, s.y)),
        mat="gloss",
    )
    for draw, at, yaw, tilt, k in ((draw_spoon, (-0.040, 0.225, 0.010), 90, -13, 1.0), (draw_whisk, (0.040, 0.262, 0.018), 20, 13, 0.95), (draw_ladle, (0.020, 0.235, -0.040), 100, 7, 0.95), (draw_turner, (-0.022, 0.245, -0.044), 78, -7, 0.95)):
        with m.at(at, spin(roll=-tilt) @ spin(yaw) @ UPRIGHT, k):
            if draw is draw_whisk:
                draw(m, CHERRY, loops=3, n=8, hole=False, side_count=4)
            elif draw is draw_spoon:
                draw(m, n=10)
            else:
                draw(m, CHERRY, grip=False)
    m.socket("grip", (0, 0.09, 0))
    return m


@entry("cook-tool-rail", "Tool rail", (18, 10), "A brass rail with hanging tools and a small copper pan. The back sits on Z = 0, so place it against a wall.")
def tool_rail():
    m = Piece(512, ao=0.05)
    y = 0.512
    m.box((0, y - 0.052, 0.012), (0.98, 0.104, 0.024), timber(OAK, along="x", seed=6, worn=0.7), 0.008)
    m.tube([(-0.45, y, 0.066), (0.45, y, 0.066)], 0.0115, brass(), 12, mat="brass", smooth=False)
    end = m.part()
    end.lathe(curve([(0, 0), (0.014, 0.002), (0.021, 0.014), (0.014, 0.027), (0, 0.030)], 2), 14, brass(), mat="brass")
    for s in (-1, 1):
        m.place(end, (s * 0.445, y, 0.066), ON_SIDE if s > 0 else spin(roll=90))
        m.lathe([(0, 0), (0.024, 0), (0.022, 0.007), (0.011, 0.012), (0.0095, 0.048), (0, 0.050)], 14, brass(), at=(s * 0.34, y, 0.022), R=AWAY, mat="brass")
    hook = m.part()
    hook.tube([(0, 0.004, -0.0145), (0, 0.0155, 0), (0, 0.006, 0.0145), (0, -0.026, 0.0135), (0, -0.044, 0.020), (0, -0.040, 0.032)], 0.0040, brass(), 6, steps=2, mat="brass")
    gap = 0.066
    for x, draw, drop in ((-0.355, draw_ladle, 0.285), (-0.175, draw_turner, 0.285), (0.165, draw_whisk, 0.285), (0.355, draw_spoon, 0.285)):
        m.place(hook, (x, y, gap))
        with m.at((x, y - drop, gap + 0.018), HANGING):
            if draw is draw_whisk:
                draw(m, TEAL, loops=4)
            else:
                draw(m)
    # A little copper pan between them.
    m.place(hook, (0, y, gap))
    with m.at((0, y - 0.330, gap + 0.012), spin(pitch=90) @ spin(yaw=180)):
        pan(m, [(0, 0), (0.078, 0), (0.086, 0.005), (0.092, 0.044), (0.096, 0.050), (0.092, 0.054)], [(0.0875, 0.050), (0.082, 0.010), (0.074, 0.006), (0, 0.006)], 28, copper(), tin, mat="brass")
        strap(m, [(0, 0.040, 0.090), (0, 0.044, 0.14), (0, 0.042, 0.20), (0, 0.040, 0.262)], [0.030, 0.020, 0.019, 0.024], [0.008, 0.009, 0.009, 0.008], iron(), b=0.003)
        ring(m, 0.0125, 0.0038, iron(), at=(0, 0.040, 0.272), n=12, side=5, mat="satin")
    m.socket("rail", (0, y, 0.066))
    return m


__all__ = ["AWAY", "HANGING", "ON_SIDE", "STEEL", "Z", "banded", "copper", "disc", "draw_ladle", "draw_spoon", "draw_turner", "draw_whisk", "glaze", "handle", "pan", "pierced", "ring", "rounding", "strap", "wood", "INK", "IRON", "BRASS"]

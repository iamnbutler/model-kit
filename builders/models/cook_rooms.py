"""Walls, doors, floors and awnings on the 1 m grid.

A wall is 1 m long, 2.2 m high and 0.12 m thick, centred on the line between two
tiles, with its pivot at the foot. Both faces are finished. Paint, trim and
shading carry across the joints, so lengths meet along X without a seam.
"""

from cook import entry
from cook_counters import ribbed
from cook_dining import (
    CHERRY,
    DARKWOOD,
    INDIGO,
    NAVY,
    ROPE,
    SEA,
    WALNUT,
    chrome,
    twisted,
)
from cook_paint import TEAL, brass, enamel, iron, steel, timber, tint
from handpaint import (
    Art,
    Dab,
    Piece,
    V,
    cos,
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
)

HIGH, THICK, LOW = 2.2, 0.12, 1.0
# Faces pass the joint by a hair and closed ends stop short of it, so nothing shows between lengths.
LAP, END = 0.0004, 0.4992
F = THICK / 2
STAND = spin(pitch=90)


class Run(Piece):
    """A piece that repeats every metre along X. Its trim also shades the next length."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.trim = set()

    def _occluder(self, joint, copy=None):
        keep = self.patches
        mine = [q for q in keep if q.joint == joint and (copy is None or q.copy is copy)]
        self.patches = mine + [q.moved(np.eye(3), V(d, 0, 0), joint, None) for d in (-1, 1) for q in mine if id(q.chart) in self.trim]
        try:
            return super()._occluder(joint)
        finally:
            self.patches = keep

    def both_sides(self, faces, trim=None):
        """Build one face, then use it for the front and, turned round, the back."""
        p = self.part()
        faces(p)
        n = len(p.patches)
        if trim:
            trim(p)
        self.trim |= {id(q.chart) for q in p.patches[n:]}
        self.place(p)
        self.place(p, R=spin(180))


def joined(paint, *axes, band=0.16):
    """Fade a paint into its own start across the joint, so copies meet without a line."""

    def run(s):
        c = np.array(paint(s), float)
        for k in axes:
            t = ease(0.5 - band, 0.5, s.w[:, k])
            on = t > 0
            if on.any():
                q = Dab.__new__(Dab)
                for name in ("p", "w", "n", "m", "u", "v", "edge"):
                    setattr(q, name, np.array(getattr(s, name)[on]))
                q.p[:, k] -= 1
                q.w[:, k] -= 1
                c[on] = c[on] * (1 - t[on, None]) + paint(q) * t[on, None]
        return c

    if len(axes) > 1:
        first, *rest = axes
        inner = joined(paint, *rest, band=band)
        return joined(inner, first, band=band)
    return run


# Wall finishes. Each paints a whole face from its height and position.


def grid_lines(a, b):
    """Distance to the nearest line of a unit grid, and the cell indices."""
    i, j = np.floor(a), np.floor(b)
    return np.minimum(np.minimum(a - i, i + 1 - a), np.minimum(b - j, j + 1 - b)), i, j


def jitter(i, j, seed=0, period=None):
    """A repeatable value from -1 to 1 for each cell."""
    if period:
        i, j = np.mod(i, period), np.mod(j, period)
    k = np.sin(i * 12.9898 + j * 78.233 + seed * 3.7) * 43758.5453
    return (k - np.floor(k)) * 2 - 1


def tile(s, a, b, size, tone, grout="8d8474", vary=0.06, lit="fffaf0", gap=0.0045, seed=0, period=8):
    d, i, j = grid_lines(a / size, b / size)
    d = d * size
    c = shade(s.fill(tone) if isinstance(tone, str) else tone, vary * jitter(i, j, seed, period) + 0.03 * noise(s.w, 7, seed))
    c = lay(c, lit, 0.5 * ease(0.011, 0.006, d) * ease(gap, gap * 1.4, d))
    return lay(c, grout, 0.85 * ease(gap, gap * 0.45, d))


def kitchen_face(s):
    x, y = np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]), s.w[:, 1]
    c = tile(s, x, y, 0.125, "ece5d2")
    band = (y > 1.125) & (y < 1.25)
    c = np.where(band[:, None], tile(s, x, y, 0.125, "2a7f77", grout="5f6f66", lit="6fb8a8", seed=4), c)
    row = (y > 1.0) & (y < 1.125)
    q = (x / 0.125) % 1 - 0.5
    v = (y - 1.0625) / 0.125
    diamond = np.abs(q) + np.abs(v)
    c = np.where((row & (diamond < 0.3))[:, None], rgb("e0a63a"), c)
    c = np.where((row & (diamond < 0.16))[:, None], rgb("ece5d2"), c)
    up = shade(s.fill("a9cdbf"), 0.035 * noise(s.w, 5, 2) + 0.03 * noise(s.w, (30, 4, 30), 3))
    return np.where((y > 1.375)[:, None], up, c)


SPRIG = Art(0.25, 0.11, 1600)
_t = np.linspace(-0.112, 0.112, 25)
SPRIG.line([(x, 0.011 * sin(x * tau / 0.25)) for x in np.linspace(-0.125, 0.125, 33)], "5f6f34", 0.0034)
for _k in range(6):
    _x = -0.104 + _k * 0.0417
    _s = 1 if _k % 2 else -1
    _y, _a = 0.011 * sin(_x * tau / 0.25), _s * 0.85
    _d, _n = (cos(_a), sin(_a)), (-sin(_a), cos(_a))
    SPRIG.poly([(_x + _d[0] * 0.038 * q + _n[0] * w, _y + _d[1] * 0.038 * q + _n[1] * w) for q, w in ((0, 0), (0.25, 0.0062), (0.55, 0.0068), (1, 0), (0.55, -0.0052), (0.25, -0.0048))], "6d7a3c" if _k % 3 else "87924f")
for _x, _y in ((-0.06, 0.021), (0.022, -0.026), (0.105, 0.016)):
    SPRIG.oval(_x, _y, 0.0074, 0.0094, "4a3550")


def trattoria_face(s):
    x, y = np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]), s.w[:, 1]
    trowel = noise(s.w, (7, 13, 7), 1, 3)
    hi = lay(shade(s.fill("efd9ab"), 0.045 * trowel), "f6e6c3", 0.45 * ease(0.0, 0.8, noise(s.w, (6, 9, 6), 4)))
    hi = lay(hi, "dcbb85", 0.22 * ease(0.2, 0.9, noise(s.w, (17, 11, 17), 6)))
    lo = lay(shade(s.fill("c4714a"), 0.07 * trowel), "d99468", 0.5 * ease(0.15, 0.7, noise(s.w, (6, 9, 6), 3)))
    c = np.where((y > 0.96)[:, None], hi, lo)
    c = np.where(((y > 0.80) & (y < 0.96))[:, None], shade(s.fill("f1e0b8"), 0.04 * trowel), c)
    for at in (0.812, 0.948):
        c = lay(c, "8a4a2e", 0.9 * ease(0.0055, 0.0035, np.abs(y - at)))
    return SPRIG.over(c, (x + 0.125) % 0.25 - 0.125, y - 0.88, 0.95 * (np.abs(s.n[:, 1]) < 0.5))


def diner_face(s):
    x, y = np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]), s.w[:, 1]
    size = 0.125
    chk = (np.floor(x / size) + np.floor(y / size)) % 2
    c = tile(s, x, y, size, np.where((chk == 0)[:, None], rgb("2f2b34"), rgb("f1e6cc")), grout="6f665c", vary=0.05, gap=0.003, lit="8d8798")
    a = x / 0.0625
    d = np.abs(a - np.round(a)) * 0.0625
    bead = shade(s.fill("4fb3b0"), 0.04 * noise(s.w, (40, 4, 40), 2) + 0.04 * noise(s.w, 5, 1))
    bead = lay(bead, "2b6f70", 0.75 * ease(0.0042, 0.0012, d))
    bead = lay(bead, "a5e0d8", 0.5 * ease(0.010, 0.006, d) * ease(0.0036, 0.005, d))
    c = np.where((y > 0.5)[:, None], bead, c)
    hi = shade(s.fill("f3e5c4"), 0.03 * noise(s.w, 5, 3))
    for at, w, tone in ((1.18, 0.022, CHERRY), (1.24, 0.008, CHERRY), (1.27, 0.008, "3f9f9c")):
        hi = lay(hi, tone, 0.95 * ease(w + 0.0016, w - 0.0016, np.abs(y - at)))
    return np.where((y > 1.0)[:, None], hi, c)


def noodle_face(s):
    y = s.w[:, 1]
    a = np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]) / 0.0625
    d = np.abs(a - np.round(a)) * 0.0625
    i = np.floor(a + 0.5) % 16
    wood = timber("6b3d2a", along="y", seed=2, worn=0.0)
    lo = shade(wood(s), 0.1 * jitter(i, 0 * i, 3))
    lo = lay(lo, "2a1712", 0.9 * ease(0.0085, 0.0055, d))
    lo = lay(lo, "a56c48", 0.4 * ease(0.0135, 0.0105, d) * ease(0.0085, 0.0105, d))
    hi = shade(s.fill("ecdcb6"), 0.05 * noise(s.w, 6, 1, 3))
    for k, (f, tone) in enumerate((((60, 9, 60), "cdb078"), ((11, 70, 11), "f8edcf"))):
        hi = lay(hi, tone, 0.35 * ease(0.45, 0.75, noise(s.w, f, 4 + k, 1)))
    return np.where((y > 0.9)[:, None], hi, lo)


def harbour_face(s):
    x, y = np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]), s.w[:, 1]
    navy = enamel(NAVY, seed=3, worn=0)
    a = x / 0.1
    d = np.abs(a - np.round(a)) * 0.1
    lo = shade(navy(s), 0.06 * jitter(np.floor(a + 0.5) % 10, 0 * a, 5))
    lo = lay(lo, "10222f", 0.8 * ease(0.0045, 0.0014, d))
    lo = lay(lo, "5f86a0", 0.4 * ease(0.0105, 0.006, d) * ease(0.0036, 0.0055, d))
    b = (y - 0.95) / 0.156
    d = (b - np.floor(b)) * 0.156
    hi = shade(s.fill("ede5d3"), 0.035 * jitter(np.floor(b), 0 * b, 7) + 0.04 * noise(s.w, (4, 46, 46), 2, 2))
    hi = lay(hi, "8f8370", 0.75 * ease(0.0062, 0.002, d))
    hi = lay(hi, "fffaf0", 0.6 * ease(0.0165, 0.009, d) * ease(0.005, 0.008, d))
    hi = lay(hi, "c3ab84", 0.45 * ease(0.5, 0.75, noise(s.w, (5, 34, 34), 8)))
    return np.where((y > 0.95)[:, None], hi, lo)


STYLE = {
    "tiled-kitchen": dict(face=kitchen_face, frame=enamel("f0e4c8", lit="fffaf0", seed=2, chips=0.3), base=enamel(TEAL, seed=5, chips=0.2), cap=enamel("f0e4c8", lit="fffaf0", seed=6, chips=0.2), rail=(1.372, 0.028, enamel("2a7f77", seed=4, chips=0)), low=steel("cfd7d8"), pane="d3ebe4"),
    "trattoria": dict(face=trattoria_face, frame=timber(DARKWOOD, along="y", seed=2), base=timber(DARKWOOD, seed=3), cap=timber(DARKWOOD, seed=5), rail=None, low=timber(DARKWOOD, seed=7), pane="e6efd9"),
    "diner": dict(face=diner_face, frame=enamel(CHERRY, seed=2, chips=0.2), base=iron("2f2b34"), cap=chrome(), rail=(0.985, 0.036, ribbed("cfd7d8")), low=chrome(), pane="d6f0ee"),
    "noodle": dict(face=noodle_face, frame=timber(WALNUT, along="y", seed=2, lit="b57a52"), base=timber("4a2c22", seed=3, lit="8a5a40"), cap=timber("4a2c22", seed=5, lit="8a5a40"), rail=(0.90, 0.05, timber("5a3424", seed=6, lit="a56c48")), low=timber("4a2c22", seed=7, lit="8a5a40"), pane="f1e8cf"),
    "harbour": dict(face=harbour_face, frame=enamel("f0e8d8", under="b98d5c", chips=0.9, seed=2), base=enamel("f0e8d8", under="b98d5c", chips=0.9, seed=3), cap=timber("c79a62", seed=5), rail=(0.95, 0.052, enamel("f0e8d8", under="b98d5c", chips=0.9, seed=6)), low=timber("c79a62", seed=7), pane="d3e9f0"),
}
LOOKS = dict(
    tiled_kitchen="Cream tiles with a teal band under mint paint.",
    trattoria="Warm plaster over a terracotta dado with a painted olive border.",
    diner="Chequered tiles, turquoise beadboard and cream paint with chrome trim.",
    noodle="Walnut slats under pale plaster, framed in dark timber.",
    harbour="White shiplap over navy boards with a rope rail.",
)


# Wall construction


def bar(m, loop, paint, x0=-0.5, x1=0.5, *, mat=None, caps=True, **kw):
    """A moulding along X. loop is its (z, y) outline, up the front, back over the top and down behind."""
    q = np.asarray(loop, float)
    lap0, lap1 = x0 - LAP * (x0 <= -0.5), x1 + LAP * (x1 >= 0.5)
    P = np.array([[(x, y, z) for x in (lap0, lap1)] for z, y in np.vstack((q, q[:1]))])

    def edge(p):
        return np.sqrt(((p[:, None, [2, 1]] - q[None]) ** 2).sum(2)).min(1)

    long = x0 <= -0.5 and x1 >= 0.5
    m.grid(P, joined(paint, 0) if long else paint, crease=48, edge=edge, mat=mat, **kw)
    if caps:
        for s, x in ((1, min(x1, END)), (-1, max(x0, -END))):
            with m.at((x, 0, 0), spin(roll=-90 * s)):
                m.flat([(-s * y, z) for z, y in q], 0, paint, mat=mat, density=0.5)


def plane(m, x0, x1, y0, y1, z, paint, back=False, **kw):
    """An upright face looking along +Z, or -Z when back is set."""
    x0, x1 = x0 - LAP * (x0 <= -0.5), x1 + LAP * (x1 >= 0.5)
    xs = (x1, x0) if back else (x0, x1)
    m.grid(np.array([[(x, y, z) for x in xs] for y in (y0, y1)]), paint, **kw)


def ends(m, y0, y1, paint, x=END):
    for s in (-1, 1):
        m.grid(np.array([[(s * x, y, z) for z in (s * F, -s * F)] for y in (y0, y1)]), paint, density=0.6)


def loop_at(points, centre, angles):
    """Where rays from the centre cross a closed outline."""
    from shapely import LineString, Polygon

    ring = Polygon(points).exterior
    out = []
    for a in angles:
        ray = LineString([centre, (centre[0] + 3 * cos(a), centre[1] + 3 * sin(a))])
        hit = ring.intersection(ray)
        hit = hit if hit.geom_type == "Point" else list(hit.geoms)[-1]
        out.append((hit.x, hit.y))
    return np.array(out)


def pierced(m, hole, box, z, paint, back=False, **kw):
    """The face around an opening of any shape, out to a rectangle (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = box
    c = (np.mean([p[0] for p in hole]), np.mean([p[1] for p in hole]))
    corners = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    turn = lambda p: np.arctan2(p[1] - c[1], p[0] - c[0]) % tau  # noqa: E731
    raw = np.sort(np.array([turn(p) for p in [*hole, *corners]]))
    angles = raw[np.r_[True, np.diff(raw) > 1e-4]]
    inner, outer = loop_at(hole, c, angles), loop_at(corners, c, angles)
    rows = [np.column_stack((q[:, 0], q[:, 1], np.full(len(q), z))) for q in (outer, inner)]
    P = np.array(rows)
    P = np.concatenate((P, P[:, :1]), 1)
    if back:
        P = P[:, ::-1]
    # Cells near the hole share one flat normal, so paint it as seen from the front.
    with m.at(R=STAND):
        L = np.stack((P[..., 0], P[..., 2], -P[..., 1]), -1)
        m.grid(L, paint, planar=True, **kw)


def frame(m, hole, paint, wide=0.055, out=0.02, *, mat=None):
    """A moulded frame lining an opening and standing proud of both faces. hole runs anticlockwise from the front."""
    p = np.asarray(hole, float)
    e = np.roll(p, -1, 0) - p
    e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
    n = np.column_stack((e[:, 1], -e[:, 0]))
    k = n + np.roll(n, 1, 0)
    k /= np.maximum((k * k).sum(1), 0.4)[:, None] / 2
    d = F + out
    section = [(0, d - 0.006), (0, -d + 0.006), (0.007, -d), (wide - 0.008, -d), (wide, -d + 0.008), (wide, -F + 0.004), (wide, F - 0.004), (wide, d - 0.008), (wide - 0.008, d), (0.007, d), (0, d - 0.006)]
    P = np.array([np.column_stack((p + k * w, np.full(len(p), z))) for w, z in section])
    m.grid(np.concatenate((P, P[:, :1]), 1), paint, crease=50, mat=mat)


def glazing(m, x0, x1, y0, y1, tone, z=0.0):
    """Two-sided glass with a painted glint."""

    def glass(s):
        q = (s.w[:, 0] + 0.75 * s.w[:, 1]) % 0.62
        return lay(s.fill(tone), "ffffff", 0.8 * ease(0.05, 0.035, np.abs(q - 0.2)) + 0.6 * ease(0.018, 0.01, np.abs(q - 0.29)))

    for back in (False, True):
        plane(m, x0, x1, y0, y1, z + (-0.004 if back else 0.004), glass, back, mat="glass", density=0.6)


def rect_hole(x, y0, y1, r=0.0, seg=5):
    if not r:
        return [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    o = rounded(2 * x, y1 - y0, r, seg)
    return [(a, (y0 + y1) / 2 - b) for a, b in o]


def trims(m, theme, high, hole=None, margin=0.0):
    """Skirting, rail and beams for the front face. They stop at an opening."""
    st = STYLE[theme]

    def spans(y0, y1):
        if hole is None or y1 < hole[2] - margin or y0 > hole[3] + margin:
            return [(-0.5, 0.5)]
        return [(-0.5, hole[0] - margin), (hole[1] + margin, 0.5)]

    def run(loop, paint, y0, y1, **kw):
        for a, b in spans(y0, y1):
            bar(m, loop, paint, a, b, **kw)

    run([(F - 0.004, 0.0), (F + 0.018, 0.0), (F + 0.018, 0.108), (F + 0.008, 0.124), (F - 0.004, 0.128)], st["base"], 0, 0.128, density=0.8)
    if st["rail"] and high > 2:
        y, h, paint = st["rail"]
        a, b = y - h / 2, y + h / 2
        run([(F - 0.004, a), (F + 0.012, a), (F + 0.02, a + 0.008), (F + 0.02, b - 0.008), (F + 0.012, b), (F - 0.004, b)], paint, a, b, mat="steel" if theme == "diner" else None, density=0.9)
        if theme == "harbour":
            for x0, x1 in spans(a, b):
                m.tube([(x0, y, F + 0.026), (x1, y, F + 0.026)], 0.0125, twisted(round((x1 - x0) * 20)), 8, smooth=False, ends=(False, False), mat="matt", density=0.9)
    if theme == "diner":
        run([(F - 0.004, 0.488), (F + 0.01, 0.488), (F + 0.01, 0.512), (F - 0.004, 0.512)], chrome(), 0.488, 0.512, mat="steel", density=0.7)
    if theme == "noodle" and high > 2:
        # Half a post at each end, eased on its inner side only, so two halves meet as one.
        post = timber("5a3424", along="y", seed=8, lit="a56c48")
        out = F + 0.015
        path = [(-0.5, out), (-0.456, out), (-0.45, out - 0.006), (-0.45, F - 0.004)]
        for q in (path, [(-x, z) for x, z in path[::-1]]):
            m.grid(np.array([[(x, y, z) for x, z in q] for y in (0.9, high - 0.05)]), post, density=0.8)
        run([(F - 0.004, 1.72), (F + 0.014, 1.72), (F + 0.014, 1.768), (F - 0.004, 1.768)], timber("5a3424", seed=9, lit="a56c48"), 1.72, 1.768, density=0.8)


def coping(m, theme, high):
    """The cap along the top. It is what you see most of from above."""
    st, low = STYLE[theme], high < 2
    n = len(m.patches)
    d, t = F + (0.034 if low else 0.022), 0.05 if low else 0.06
    loop = [(d, high - t), (d, high - 0.012), (d - 0.012, high), (-d + 0.012, high), (-d, high - 0.012), (-d, high - t)]
    bar(m, loop, st["low" if low else "cap"], mat="steel" if theme == "diner" or (low and theme == "tiled-kitchen") else None)
    m.trim |= {id(q.chart) for q in m.patches[n:]}
    if theme == "noodle" and not low:
        post = timber("5a3424", along="y", seed=8, lit="a56c48")
        for s in (-1, 1):
            m.grid(np.array([[(s * END, y, z) for z in (s * (F + 0.015), -s * (F + 0.015))] for y in (0.9, high - 0.05)]), post, density=0.4)


def wall_face(m, theme, high, box=None, hole=None):
    """The front of a wall around a rectangle (x0, x1, y0, y1). hole is an opening of another shape inside it."""
    face, top = joined(STYLE[theme]["face"], 0), high - 0.03
    if box is None:
        return plane(m, -0.5, 0.5, 0, top, F, face)
    x0, x1, y0, y1 = box
    plane(m, -0.5, x0, 0, top, F, face)
    plane(m, x1, 0.5, 0, top, F, face)
    if y0 > 0:
        plane(m, x0, x1, 0, y0, F, face)
    if y1 < top:
        plane(m, x0, x1, y1, top, F, face)
    if hole is not None:
        pierced(m, hole, box, F, face)


def finishes(fmt):
    return {k: fmt.format(v) for k, v in LOOKS.items()}


@entry("cook-wall", "Restaurant wall", (26, 16), scale="life", **finishes("{} A 1 m length, 2.2 m high and 0.12 m thick, finished on both sides."))
def wall(theme):
    m = Run(1024, ao=0.09, floor=True)
    m.both_sides(lambda p: wall_face(p, theme, HIGH), lambda p: trims(p, theme, HIGH))
    ends(m, 0, HIGH - 0.03, STYLE[theme]["face"])
    coping(m, theme, HIGH)
    return m


@entry("cook-low-wall", "Low restaurant wall", (28, 24), scale="life", **finishes("{} A 1 m length, 1 m high, to divide a room or show the kitchen."))
def low_wall(theme):
    m = Run(1024, ao=0.09, floor=True)
    face = STYLE[theme]["face"]
    drop = {"tiled-kitchen": 0.3125, "noodle": -0.1, "harbour": -0.1}.get(theme)
    if drop:
        # Slide the finish so the tile band sits under the cap, and the boards reach it.
        def face(s, base=face):
            q = Dab.__new__(Dab)
            for name in ("p", "w", "n", "m", "u", "v", "edge"):
                setattr(q, name, np.array(getattr(s, name)))
            q.w[:, 1] += drop
            return base(q)

    top = LOW - 0.03
    m.both_sides(lambda p: plane(p, -0.5, 0.5, 0, top, F, joined(face, 0)), lambda p: trims(p, theme, LOW))
    ends(m, 0, top, face)
    coping(m, theme, LOW)
    m.socket("top", (0, LOW, 0))
    return m


@entry("cook-wall-post", "Restaurant wall post", (30, 14), scale="life", **finishes("{} A 0.17 m square post that covers a corner or the end of a run."))
def wall_post(theme):
    m = Piece(512, ao=0.09, floor=True)
    st = STYLE[theme]
    paint = {"tiled-kitchen": enamel(TEAL, seed=5), "trattoria": timber(DARKWOOD, along="y", seed=4), "diner": enamel(CHERRY, seed=3, under="f0d9b8"), "noodle": timber("5a3424", along="y", seed=4, lit="a56c48"), "harbour": enamel("f0e8d8", under="b98d5c", chips=1.0, seed=5)}[theme]
    m.box((0, 0.0, 0), (0.17, HIGH - 0.02, 0.17), paint, 0.013, top=False, bottom=False)
    metal = theme == "diner"
    m.box((0, 0, 0), (0.205, 0.15, 0.205), chrome() if metal else st["base"], 0.012, bottom=False, mat="steel" if metal else None)
    m.box((0, HIGH - 0.075, 0), (0.215, 0.085, 0.215), st["cap"], 0.014, mat="steel" if metal else None)
    if theme == "tiled-kitchen":
        m.box((0, 1.12, 0), (0.182, 0.13, 0.182), enamel("e0a63a", seed=2, chips=0), 0.008)
    elif theme == "trattoria":
        for y, w, h in ((HIGH - 0.17, 0.188, 0.034), (HIGH - 0.115, 0.2, 0.045), (0.93, 0.186, 0.03), (0.8, 0.186, 0.03)):
            m.box((0, y, 0), (w, h, w), timber(DARKWOOD, seed=6), 0.009, density=0.7)
        sprig = lambda s: SPRIG.over(shade(s.fill("f1e0b8"), 0.04 * noise(s.w, 12, 1)), (np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]) + 0.125) % 0.25 - 0.125, s.w[:, 1] - 0.88, 0.95)  # noqa: E731
        m.box((0, 0.825, 0), (0.176, 0.11, 0.176), sprig, 0.003, top=False, bottom=False, density=1.4)
    elif metal:
        for y in (0.98, 1.05, 1.12):
            m.box((0, y, 0), (0.184, 0.03, 0.184), chrome(), 0.008, mat="steel")
    elif theme == "noodle":
        m.box((0, 0.875, 0), (0.19, 0.05, 0.19), timber("4a2c22", seed=6, lit="8a5a40"), 0.009)
        for s in (-1, 1):
            for R in (spin(0), spin(90)):
                with m.at((0, 1.5, 0), R):
                    m.box((0, 0, s * 0.0865), (0.075, 0.3, 0.012), enamel(INDIGO, chips=0, seed=3), 0.004)
                    m.lathe([(0.021, 0), (0.021, 0.003), (0, 0.004)], 14, "e9e2cc", at=(0, 0.15, s * 0.0925), R=STAND if s > 0 else spin(180) @ STAND)
    else:
        for k in range(4):
            a = 0.094
            path = []
            for cx, cz, q in ((1, 1, 0), (1, -1, 1), (-1, -1, 2), (-1, 1, 3)):
                for t in (0.15, 0.5, 0.85):
                    ang = (q + t) * pi / 2
                    path.append((cx * (a - 0.02) + 0.03 * sin(ang), 0.88 + 0.031 * k, cz * (a - 0.02) + 0.03 * cos(ang)))
            m.tube(path, 0.0165, twisted(11), 7, closed=True, mat="matt", density=0.8)
    return m


def bracket(m, x, y, side, paint):
    """A small scrolled bracket under a shelf, on the front (1) or back (-1)."""
    o = [(0, 0), (0.12, 0), (0.12, -0.02), (0.075, -0.035), (0.04, -0.07), (0.025, -0.13), (0, -0.14)]
    with m.at((x, y, side * F), (np.eye(3) if side > 0 else spin(180)) @ spin(roll=90)):
        m.prism([(v, u) for u, v in o], [(0.003, -0.018), (0, -0.014), (0, 0.014), (0.003, 0.018)], paint, edge=None, density=0.8)


@entry(
    "cook-wall-window",
    "Restaurant window wall",
    (26, 14),
    scale="life",
    tiled_kitchen="Cream and teal tiles around a four-pane window. The same size as the plain wall, finished on both sides.",
    trattoria="Plaster and terracotta around an arched window in dark timber.",
    diner="Beadboard and chequer around a round-cornered window with a cherry frame.",
    noodle="Slats and plaster around a square walnut lattice.",
    harbour="Shiplap around a brass-rimmed porthole.",
)
def wall_window(theme):
    m = Run(1024, ao=0.09, floor=True)
    st = STYLE[theme]
    x, y0, y1 = 0.33, 1.02, 1.88
    shape = {
        "tiled-kitchen": rect_hole(x, y0, y1),
        "trattoria": [(-x, y0), (x, y0), *[(x * cos(a), y1 - x + x * sin(a)) for a in np.linspace(0, pi, 17)]],
        "diner": rect_hole(x, y0, y1, 0.13, 6),
        "noodle": rect_hole(x, y0, y1 - 0.2),
        "harbour": [(0.325 * cos(a), 1.5 + 0.325 * sin(a)) for a in np.linspace(0, tau, 33)[:-1]],
    }[theme]
    hx = max(p[0] for p in shape)
    lo, hi = min(p[1] for p in shape), max(p[1] for p in shape)
    odd = theme in ("trattoria", "diner", "harbour")
    box = (-0.42, 0.42, lo - 0.08, min(hi + 0.08, HIGH - 0.06)) if odd else (-hx, hx, lo, hi)
    m.both_sides(lambda p: wall_face(p, theme, HIGH, box, shape if odd else None), lambda p: trims(p, theme, HIGH, (-hx, hx, lo, hi), 0.05))
    ends(m, 0, HIGH - 0.03, st["face"])
    coping(m, theme, HIGH)
    if theme == "harbour":
        frame(m, shape, brass("e8ad3c"), 0.05, 0.022, mat="brass")
        with m.at((0, 1.5, 0)):
            for s in (-1, 1):
                for i in range(10):
                    a = i * tau / 10 + 0.3
                    m.lathe([(0.0095, 0), (0.007, 0.005), (0, 0.006)], 8, brass("c98f30"), at=(0.351 * sin(a), 0.351 * cos(a), s * (F + 0.021)), R=STAND if s > 0 else spin(180) @ STAND, mat="brass", density=0.6)
        m.box((0, 1.18, 0), (0.02, 0.64, 0.026), brass("e8ad3c"), 0.005, mat="brass")
        m.box((0, 1.49, 0), (0.64, 0.02, 0.026), brass("e8ad3c"), 0.005, mat="brass")
    else:
        frame(m, shape, st["frame"])
        wood, across = st["frame"], enamel("f0e4c8", lit="fffaf0", seed=3, chips=0.3)
        if theme in ("trattoria",):
            across = timber(DARKWOOD, seed=8)
        elif theme == "noodle":
            across = timber(WALNUT, seed=8, lit="b57a52")
        elif theme == "diner":
            across = enamel(CHERRY, seed=8, chips=0.2)
        verts, horiz = {"tiled-kitchen": ((0,), (1.45,)), "trattoria": ((-0.11, 0.11), (1.3, 1.58)), "diner": ((0,), ()), "noodle": ((-0.198, -0.066, 0.066, 0.198), (1.152, 1.284, 1.416, 1.548))}[theme]
        for q in verts:
            top_y = hi if theme != "trattoria" else y1 - x + (x * x - q * q) ** 0.5
            m.box((q, lo - 0.002, 0), (0.024 if theme != "noodle" else 0.02, top_y - lo + 0.004, 0.034), wood, 0.005, density=0.8)
        for q in horiz:
            half = hx if theme != "trattoria" or q < y1 - x else (x * x - (q - y1 + x) ** 2) ** 0.5
            m.box((0, q - 0.011, 0), (2 * half + 0.004, 0.022 if theme != "noodle" else 0.02, 0.032), across, 0.005, density=0.8)
        for s in (-1, 1):
            sill = [(s * (F - 0.004), lo - 0.085), (s * (F + 0.05), lo - 0.085), (s * (F + 0.06), lo - 0.075), (s * (F + 0.06), lo - 0.058), (s * (F + 0.05), lo - 0.05), (s * (F - 0.004), lo - 0.05)]
            sill = sill if s > 0 else sill[::-1]
            bar(m, sill, across, -0.41, 0.41, density=0.9)
    if theme == "trattoria" or theme == "diner" or theme == "harbour":
        # Glass cut to the opening.
        glint = lambda s: lay(s.fill(st["pane"]), "ffffff", 0.8 * ease(0.05, 0.035, np.abs((s.w[:, 0] + 0.75 * s.w[:, 1]) % 0.62 - 0.2)) + 0.6 * ease(0.018, 0.01, np.abs((s.w[:, 0] + 0.75 * s.w[:, 1]) % 0.62 - 0.29)))  # noqa: E731
        with m.at(R=STAND):
            for back in (False, True):
                m.flat([(a, -b) for a, b in shape], -0.004 if back else 0.004, glint, down=back, mat="glass", density=0.6)
    else:
        glazing(m, -hx, hx, lo, hi, st["pane"])
    return m


@entry("cook-wall-door", "Restaurant doorway", (28, 12), scale="life", **finishes("{} An open doorway 0.84 m wide and 2 m high in a 1 m length of wall."))
def wall_door(theme):
    m = Run(1024, ao=0.09, floor=True)
    st = STYLE[theme]
    x, y1 = 0.42, 2.0
    m.both_sides(lambda p: wall_face(p, theme, HIGH, (-x, x, 0, y1)), lambda p: trims(p, theme, HIGH, (-x, x, 0, y1), 0.062))
    ends(m, 0, HIGH - 0.03, st["face"])
    coping(m, theme, HIGH)
    d = THICK + 0.05
    for s in (-1, 1):
        m.box((s * (x + 0.031), 0, 0), (0.062, y1 + 0.002, d), st["frame"], 0.008)
        m.box((s * (x + 0.034), 0, 0), (0.068, 0.16, d + 0.016), st["frame"], 0.008)
    across = {"trattoria": timber(DARKWOOD, seed=8), "noodle": timber(WALNUT, seed=8, lit="b57a52")}.get(theme, st["frame"])
    m.box((0, y1, 0), (0.998, 0.09, d + 0.012), across, 0.009)
    return m


@entry("cook-wall-hatch", "Serving hatch", (28, 20), scale="life", **finishes("{} A serving hatch with a shelf level with the 0.9 m worktops. Set the valance towards the diners on +Z."))
def wall_hatch(theme):
    m = Run(1024, ao=0.09, floor=True)
    st = STYLE[theme]
    x, y0, y1 = 0.43, 0.9, 1.66
    m.both_sides(lambda p: wall_face(p, theme, HIGH, (-x, x, y0 - 0.02, y1)), lambda p: trims(p, theme, HIGH, (-x, x, y0 - 0.02, y1), 0.05))
    ends(m, 0, HIGH - 0.03, st["face"])
    coping(m, theme, HIGH)
    d = THICK + 0.05
    for s in (-1, 1):
        m.box((s * (x + 0.027), y0 - 0.01, 0), (0.054, y1 - y0 + 0.012, d), st["frame"], 0.008)
    across = {"trattoria": timber(DARKWOOD, seed=8), "noodle": timber(WALNUT, seed=8, lit="b57a52")}.get(theme, st["frame"])
    m.box((0, y1, 0), (0.998, 0.075, d + 0.012), across, 0.009)
    shelf = {"tiled-kitchen": timber("c98648", seed=9, plank=0), "trattoria": timber("8a5a34", seed=9), "diner": steel("d3dadb"), "noodle": timber("4a2c22", seed=9, lit="8a5a40"), "harbour": timber("d3b07a", seed=9)}[theme]
    z = 0.2
    bar(m, [(z, y0 - 0.05), (z, y0 - 0.012), (z - 0.012, y0), (-z + 0.012, y0), (-z, y0 - 0.012), (-z, y0 - 0.05)], shelf, mat="steel" if theme == "diner" else None, density=1.1)
    for s in (-1, 1):
        for q in (-0.32, 0.32):
            bracket(m, q, y0 - 0.048, s, across)
    # A scalloped valance over the diners' side.
    a, b = {"tiled-kitchen": ("2a7f77", "f3e8cf"), "trattoria": ("b8432f", "f3e4c2"), "diner": (CHERRY, "f3e3c0"), "noodle": (INDIGO, "ece2c6"), "harbour": (SEA, "f3ecdc")}[theme]
    n = 8
    t = np.linspace(-0.5, 0.5, n * 6 + 1)
    drop = 0.066 + 0.05 * np.abs(np.sin(pi * n * (t + 0.5))) ** 0.7
    rows = [np.column_stack((t, y1 + 0.04 - drop * k, F + 0.034 + 0.05 * k + 0.006 * np.cos(tau * n * (t + 0.5)) * k)) for k in (1, 0.8, 0.4, 0)]

    def canvas(s):
        q = np.floor((s.w[:, 0] + 0.5) * n) % 2
        c = np.where((q == 0)[:, None], rgb(a), rgb(b))
        c = shade(c, 0.05 * noise(s.w, 80, 1))
        return lay(c, "fff8ea", 0.8 * ease(0.93, 0.95, 1 - s.v) * ease(1.0, 0.985, 1 - s.v))

    m.grid(np.array(rows), joined(canvas, 0), mat="leaf", crease=80, density=0.9)
    bar(m, [(F + 0.02, y1 + 0.026), (F + 0.045, y1 + 0.026), (F + 0.045, y1 + 0.052), (F + 0.02, y1 + 0.052)], brass() if not theme == "diner" else chrome(), mat="brass" if theme != "diner" else "steel", density=0.6)
    # The cooks' side has a rail for order tickets.
    rail = [(-F - 0.03, y1 + 0.024), (-F - 0.03, y1 + 0.062), (-F - 0.044, y1 + 0.062), (-F - 0.05, y1 + 0.024)]
    bar(m, rail, steel("d3dadb"), -0.4, 0.4, mat="steel", density=0.6)
    m.socket("top", (0, y0, 0))
    m.socket("ticket", (0, y1 + 0.024, -F - 0.042), 180)
    return m


# Doors


def turn_track(name, keys):
    return {name: {"rotation": [(t, a, 0, 0) for t, a in keys]}}


@entry("cook-kitchen-door", "Kitchen swing door", (28, 12), "A teal and cream swing door with a round window and steel kick plates. It swings both ways. Place it at the pivot of a restaurant doorway.", scale="life")
def kitchen_door():
    m = Piece(1024, ao=0.06)
    W, H, T = 0.82, 1.975, 0.046
    hx = -W / 2
    f = T / 2
    teal, cream = enamel(TEAL, seed=2), enamel("f0e4c8", lit="fffaf0", under="1f6b66", seed=3)

    def leaf_face(s):
        y = s.w[:, 1]
        c = np.where((y > 1.0)[:, None], cream(s), teal(s))
        c = lay(c, "e0a63a", 0.95 * ease(0.013, 0.011, np.abs(y - 1.0)))
        e = np.minimum(W / 2 - np.abs(s.w[:, 0]), np.minimum(y - 0.012, H - y))
        lit = np.where((y > 1.0)[:, None], rgb("fffaf0"), rgb("5fa898"))
        return lay(c, lit, 0.7 * ease(0.013, 0.002, e))

    with m.joint("Door", (hx, 0, 0)):
        hole = [(0.135 * cos(a), 1.5 + 0.135 * sin(a)) for a in np.linspace(0, tau, 29)[:-1]]
        p = m.part()
        plane(p, hx, -hx, 0.012, 1.3, f, leaf_face)
        plane(p, hx, -hx, 1.7, H, f, leaf_face)
        plane(p, hx, -0.2, 1.3, 1.7, f, leaf_face)
        plane(p, 0.2, -hx, 1.3, 1.7, f, leaf_face)
        pierced(p, hole, (-0.2, 0.2, 1.3, 1.7), f, leaf_face)
        # Steel plate at the foot.
        p.box((0, 0.045, f + 0.002), (W - 0.05, 0.25, 0.007), steel("c9d2d4"), 0.003, mat="steel", density=0.8)
        for q in (-0.36, 0.36):
            for y in (0.07, 0.27):
                p.lathe([(0.0085, 0), (0.006, 0.004), (0, 0.005)], 8, chrome(), at=(q, y, f + 0.0055), R=STAND, mat="steel", density=0.6)
        for R in (np.eye(3), spin(180)):
            m.place(p, R=R)
        for s in (-1, 1):
            m.box((0.31, 1.08, s * (f + 0.002)), (0.09, 0.22, 0.007), steel("c9d2d4"), 0.003, mat="steel")
        edge = lambda s: shade(teal(s), -0.08)  # noqa: E731
        for x, s in ((hx, -1), (-hx, 1)):
            m.grid(np.array([[(x, y, z) for z in (s * f, -s * f)] for y in (0.012, H)]), edge, density=0.6)
        m.grid(np.array([[(x, H, z) for x in (hx, -hx)] for z in (f, -f)]), cream, density=0.6)
        for s in (-1, 1):
            ring = []
            for w, z in ((0.133, 0.0), (0.133, f + 0.012), (0.141, f + 0.019), (0.163, f + 0.019), (0.171, f + 0.009), (0.171, f - 0.002)):
                ring.append([(w * cos(a), 1.5 + w * sin(a), s * z) for a in np.linspace(0, tau, 29)])
            m.grid(np.array(ring), chrome(), mat="steel", crease=45, flip=s > 0)
        with m.at((0, 1.5, 0), STAND):
            for back in (False, True):
                m.lathe([(0.134, 0), (0, 0)] if not back else [(0, 0), (0.134, 0)], 28, lambda s: lay(s.fill("cfe8e2"), "ffffff", 0.85 * ease(0.03, 0.018, np.abs(s.p[:, 0] - s.p[:, 2] * 0.8 + 0.035))), at=(0, -0.003 if back else 0.003, 0), mat="glass")
        for y in (0.28, 1.72):
            m.lathe([(0, 0), (0.016, 0), (0.0175, 0.004), (0.0175, 0.085), (0.016, 0.089), (0, 0.089)], 12, chrome(), at=(hx + 0.003, y, 0), mat="steel", density=0.7)
    m.clip("Swing", turn_track("Door", [(0, 0), (0.15, 22), (0.32, 60), (0.5, 78), (0.66, 70), (0.85, 30), (1.02, -14), (1.18, -34), (1.32, -30), (1.5, -6), (1.65, 12), (1.8, 14), (1.95, 4), (2.1, -4), (2.25, -4), (2.45, 0), (2.8, 0)]))
    return m


def swing_sign(m, words, tone, y, z, back=False):
    """A small hanging board."""
    art = Art(0.3, 0.13, 1300)
    art.rect(0, 0, 0.27, 0.1, "f6ead0", 0.012).rect(0, 0, 0.258, 0.088, tone, 0.009).text(words, 0, 0, 0.045, "fbf3de", bold=1.9)
    wood = timber("a8683a", seed=4)
    with m.at((0, y, z), (spin(180) if back else np.eye(3)) @ STAND):
        o = rounded(0.3, 0.13, 0.02, 3)
        m.prism(o, [(0.0, 0), (0, 0.01), (0.003, 0.013)], lambda s: art.over(wood(s), s.p[:, 0], -s.p[:, 2], s.m[:, 1] > 0.8), bottom=False, edge=None, density=1.2)
    d = -1 if back else 1
    for s in (-1, 1):
        m.tube([(s * 0.11, y + 0.055, z + d * 0.006), (0, y + 0.17, z + d * 0.003)], 0.0028, twisted(12, ROPE, 2), 5, smooth=False, density=0.4)
    m.lathe([(0.009, 0), (0.007, 0.007), (0, 0.009)], 8, brass(), at=(0, y + 0.17, z - d * 0.001), R=(spin(180) if back else np.eye(3)) @ STAND, mat="brass", density=0.6)


@entry(
    "cook-front-door",
    "Shop front door",
    (28, 12),
    scale="life",
    trattoria="An olive glazed door with an arched light, a brass handle and a sign that reads OPEN outside and CLOSED inside. Place it at the pivot of a restaurant doorway, with +Z to the street.",
    diner="Cherry red with a round-cornered window and a chrome push bar.",
    noodle="A walnut lattice backed with paper.",
    harbour="Navy boards with a brass porthole.",
)
def front_door(theme):
    m = Piece(1024, ao=0.06)
    W, H, T = 0.82, 1.975, 0.05
    hx, f = -W / 2, T / 2
    body = {"trattoria": enamel("6d7a3c", seed=2), "diner": enamel(CHERRY, seed=2, under="f0d9b8"), "noodle": timber("6a3b28", along="y", seed=2, lit="a56c48"), "harbour": enamel(NAVY, seed=2)}[theme]
    panel = {"trattoria": enamel("7f8d48", seed=4), "diner": enamel("f3e3c0", seed=4, lit="fffaf0", under=CHERRY), "noodle": timber("8a5236", along="y", plank=0.13, seed=4, lit="b57a52"), "harbour": enamel("2f5673", seed=4)}[theme]

    def face(s):
        e = np.minimum(W / 2 - np.abs(s.w[:, 0]), np.minimum(s.w[:, 1] - 0.012, H - s.w[:, 1]))
        c = body(s)
        if theme == "harbour":
            a = s.w[:, 0] / 0.1025
            d = np.abs(a - np.round(a)) * 0.1025
            c = lay(lay(c, "10222f", 0.8 * ease(0.0042, 0.0014, d)), "5f86a0", 0.4 * ease(0.0105, 0.006, d) * ease(0.0036, 0.0055, d))
        return lay(c, {"trattoria": "a3ad70", "diner": "e4848a", "noodle": "b57a52", "harbour": "7f9fb5"}[theme], 0.7 * ease(0.013, 0.002, e))

    x, y0, y1 = 0.27, 0.86, 1.82
    shape = {
        "trattoria": [(-x, y0), (x, y0), *[(x * cos(a), y1 - x + x * sin(a)) for a in np.linspace(0, pi, 17)]],
        "diner": rect_hole(x, y0, y1, 0.13, 6),
        "noodle": rect_hole(0.32, 0.74, 1.86),
        "harbour": [(0.21 * cos(a), 1.46 + 0.21 * sin(a)) for a in np.linspace(0, tau, 33)[:-1]],
    }[theme]
    lo, hi = min(p[1] for p in shape), max(p[1] for p in shape)
    wide = max(p[0] for p in shape)
    box = (-wide - 0.03, wide + 0.03, lo - 0.03, hi + 0.03)
    with m.joint("Door", (hx, 0, 0)):
        p = m.part()
        plane(p, hx, -hx, 0.012, box[2], f, face)
        plane(p, hx, -hx, box[3], H, f, face)
        plane(p, hx, box[0], box[2], box[3], f, face)
        plane(p, box[1], -hx, box[2], box[3], f, face)
        pierced(p, shape, box, f, face)
        if theme in ("trattoria", "diner"):
            p.box((0, 0.16, f + 0.001), (0.6, 0.52, 0.018), panel, 0.008)
        elif theme == "noodle":
            p.box((0, 0.1, f + 0.001), (0.64, 0.54, 0.014), panel, 0.005)
        else:
            p.box((0, 0.045, f + 0.002), (W - 0.06, 0.22, 0.008), brass("e8ad3c"), 0.003, mat="brass", density=0.7)
            for y in (0.4, 0.95):
                p.box((0, y, f + 0.004), (W - 0.02, 0.075, 0.016), panel, 0.006)
        for R in (np.eye(3), spin(180)):
            m.place(p, R=R)
        for px, s in ((hx, -1), (-hx, 1)):
            m.grid(np.array([[(px, y, z) for z in (s * f, -s * f)] for y in (0.012, H)]), body, density=0.6)
        m.grid(np.array([[(q, H, z) for q in (hx, -hx)] for z in (f, -f)]), body, density=0.6)
        # The glazing bead reuses the wall frame, drawn thinner.
        bead = brass("e8ad3c") if theme == "harbour" else chrome() if theme == "diner" else body
        kind = {"harbour": "brass", "diner": "steel"}.get(theme)
        q = np.asarray(shape, float)
        e = np.roll(q, -1, 0) - q
        e /= np.linalg.norm(e, axis=1)[:, None]
        n = np.column_stack((e[:, 1], -e[:, 0]))
        k = n + np.roll(n, 1, 0)
        k /= np.maximum((k * k).sum(1), 0.4)[:, None] / 2
        section = [(-0.012, f + 0.004), (-0.012, -f - 0.004), (-0.004, -f - 0.012), (0.018, -f - 0.012), (0.026, -f - 0.002), (0.026, f + 0.002), (0.018, f + 0.012), (-0.004, f + 0.012), (-0.012, f + 0.004)]
        P = np.array([np.column_stack((q + k * w, np.full(len(q), z))) for w, z in section])
        m.grid(np.concatenate((P, P[:, :1]), 1), bead, crease=50, mat=kind)
        if theme == "noodle":
            paper = lambda s: lay(shade(s.fill("f3e8cc"), 0.035 * noise(s.w, 7, 1)), "d9c596", 0.4 * ease(0.25, 0.7, noise(s.w, (26, 34, 26), 4)))  # noqa: E731
            m.box((0, lo, 0), (0.64, hi - lo, 0.006), paper, 0.001)
            rail = timber("6a3b28", seed=6, lit="a56c48")
            for s in (-1, 1):
                for q in (-0.16, 0, 0.16):
                    m.box((q, lo, s * 0.013), (0.017, hi - lo, 0.018), body, 0.003, density=0.7)
                for i in range(1, 7):
                    m.box((0, lo + (hi - lo) * i / 7 - 0.008, s * 0.012), (0.64, 0.016, 0.016), rail, 0.003, density=0.7)
        else:
            pane = STYLE[theme]["pane"]
            glint = lambda s: lay(s.fill(pane), "ffffff", 0.8 * ease(0.045, 0.03, np.abs((s.w[:, 0] + 0.75 * s.w[:, 1]) % 0.62 - 0.2)))  # noqa: E731
            with m.at(R=STAND):
                for back in (False, True):
                    m.flat([(a, -b) for a, b in shape], -0.003 if back else 0.003, glint, down=back, mat="glass", density=0.5)
            if theme == "trattoria":
                m.box((0, lo, 0), (0.022, hi - lo, 0.036), body, 0.005, density=0.7)
                m.box((0, y1 - x - 0.011, 0), (2 * x, 0.022, 0.034), body, 0.005, density=0.7)
        # Handles.
        for s in (-1, 1):
            if theme == "diner":
                m.tube([(-0.3, 0.8, s * (f + 0.05)), (0.3, 0.8, s * (f + 0.05))], 0.0135, chrome(), 10, smooth=False, mat="steel")
                for q in (-0.26, 0.26):
                    m.tube([(q, 0.8, s * f), (q, 0.8, s * (f + 0.046))], 0.0095, chrome(), 8, smooth=False, ends=(False, False), mat="steel", density=0.6)
            elif theme == "noodle":
                m.box((0.365, 0.96, s * (f + 0.001)), (0.034, 0.2, 0.01), iron(lit="8d8798"), 0.004)
                m.box((0.365, 0.985, s * (f + 0.0035)), (0.018, 0.15, 0.009), "1d1a20", 0.003, density=0.6)
            else:
                m.slab((0.352, 0.93, s * (f + 0.003)), (0.04, 0.17, 0.009), brass(), r=0.004, b=0.002, mat="brass")
                m.tube([(0.352, 1.03, s * f), (0.352, 1.03, s * (f + 0.05)), (0.335, 1.03, s * (f + 0.056)), (0.25, 1.026, s * (f + 0.056))], [0.0085, 0.0085, 0.0095, 0.0105], brass(), 9, steps=2, mat="brass")
        if theme != "noodle":
            z = f + 0.014 if theme != "harbour" else f + 0.008
            y = {"trattoria": 1.29, "diner": 1.33, "harbour": 1.08}[theme]
            tone = {"trattoria": "b8432f", "diner": "2f8f8c", "harbour": "b7323a"}[theme]
            swing_sign(m, "OPEN", tone, y, z)
            swing_sign(m, "CLOSED", "5a4a44", y, -z, True)
        for y in (0.28, 1.0, 1.72):
            m.lathe([(0, 0), (0.0145, 0), (0.016, 0.004), (0.016, 0.076), (0.0145, 0.08), (0, 0.08)], 10, brass() if theme != "diner" else chrome(), at=(hx + 0.002, y, -f), mat="brass" if theme != "diner" else "steel", density=0.6)
    m.clip("Open", turn_track("Door", [(0, 0), (0.12, 4), (0.3, 24), (0.5, 54), (0.7, 76), (0.86, 85), (1.0, 87), (1.15, 85)]))
    return m


# Floors


def quarry(s):
    x, z = s.w[:, 0], s.w[:, 2]
    c = tile(s, x, z, 0.25, "a4532f", grout="54402f", vary=0.075, lit="c9784c", gap=0.007, period=4)
    c = lay(c, "7d3a22", 0.4 * ease(0.2, 0.8, noise(s.w, 13, 4)))
    return lay(c, "d08a5c", 0.3 * ease(0.45, 0.8, noise(s.w, 30, 6)))


def chequer(s):
    x, z = s.w[:, 0], s.w[:, 2]
    k = (np.floor(x / 0.25) + np.floor(z / 0.25)) % 2
    c = tile(s, x, z, 0.25, np.where((k == 0)[:, None], rgb("35303a"), rgb("efe3c6")), grout="6f665c", vary=0.05, lit="a59da8", gap=0.004, period=4)
    vein = np.abs(noise(s.w, 7, 5, 3))
    return lay(c, "8d8478", 0.35 * ease(0.05, 0.0, vein))


def boards_floor(tone, width, seed=0, along=0, gap="3f2618", lit=None, nails=False, wear=None):
    """Staggered floorboards. Eight or fewer boards fill a metre, so the pattern repeats."""
    lit = lit or tint(tone, 0.24)
    n = round(1 / width)

    def paint(s):
        a, b = s.w[:, along], s.w[:, 2 - along]
        j = np.floor((b + 0.5) / width) % n
        # One butt joint per board, moved along by a different amount each time.
        cut = ((np.sin(j * 5.13 + seed) * 43.7) % 1) - 0.5
        half = np.where(((a - cut) % 1) < 0.5, 0, 1)
        q = np.column_stack((a + 5.3 * j + 1.9 * half, s.w[:, 1], b))
        flow = noise(q, (1.6, 40, 40), seed + 1, 2)
        big = noise(q, (1.0, 11, 11), seed + 2, 1)
        c = shade(s.fill(tone), 0.09 * jitter(j, half, seed) + 0.06 * flow + 0.05 * big)
        line = np.sin((b + 0.012 * big + 0.004 * flow) * 300)
        c = shade(c, -0.1 * np.clip(line - 0.5, 0, 1))
        if wear is not None:
            c = lay(c, wear, 0.45 * ease(0.25, 0.75, noise(q, (3, 24, 24), seed + 4)))
        d = np.minimum((b + 0.5) % width, width - (b + 0.5) % width)
        e = np.minimum((a - cut) % 0.5, 0.5 - (a - cut) % 0.5)
        near = np.minimum(d, e)
        c = lay(c, lit, 0.4 * ease(0.009, 0.0045, near) * ease(0.0028, 0.0045, near))
        c = lay(c, gap, 0.85 * ease(0.0036, 0.0012, near))
        if nails:
            for off in (0.022, -0.022):
                w = np.hypot(((a - cut - off + 0.25) % 0.5) - 0.25, np.minimum(np.abs(d - 0.032), 9))
                c = lay(c, "6f6350", 0.8 * ease(0.0048, 0.0028, w))
        return c

    return paint


def octagons(s):
    x, z = s.w[:, 0], s.w[:, 2]
    size = 0.25
    u, v = np.abs((x / size) % 1 - 0.5), np.abs((z / size) % 1 - 0.5)
    corner = (1 - u - v) * size  # small where four tiles meet
    dot = corner < 0.047
    d = np.minimum(np.minimum(0.5 - u, 0.5 - v) * size, np.abs(corner - 0.047) * 0.7071)
    d = np.where(dot, np.abs(corner - 0.047) * 0.7071, d)
    i, j = np.floor(x / size), np.floor(z / size)
    c = shade(s.fill("c4714a"), 0.07 * jitter(i, j, 3, 4) + 0.06 * noise(s.w, 12, 2))
    c = lay(c, "dd9468", 0.45 * ease(0.15, 0.7, noise(s.w, 9, 4)))
    c = np.where(dot[:, None], shade(s.fill("e9dcb8"), 0.04 * noise(s.w, 30, 5)), c)
    flower = np.abs(np.cos(2 * np.arctan2((x / size + 0.5) % 1 - 0.5, (z / size + 0.5) % 1 - 0.5)))
    c = np.where((dot & (corner < 0.012 + 0.02 * flower**2))[:, None], rgb("6d7a3c"), c)
    c = lay(c, "f0b48a", 0.4 * ease(0.012, 0.007, d) * ease(0.004, 0.006, d) * ~dot)
    return lay(c, "7a5a44", 0.85 * ease(0.005, 0.0022, d))


def tread(s):
    """Raised lozenges on brushed steel."""
    x, z = s.w[:, 0], s.w[:, 2]
    c = steel("8d999f", bright=0.5)(s)
    size = 0.0625
    i, j = np.floor(x / size), np.floor(z / size)
    u, v = (x / size) % 1 - 0.5, (z / size) % 1 - 0.5
    a = np.where((i + j) % 2 == 0, pi / 4, -pi / 4)
    p, q = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a)
    d = np.hypot(p / 0.44, q / 0.13)
    lift = -(q / 0.13) * np.sign(np.cos(a)) * 0.6 - v
    c = lay(c, "5f6b73", 0.6 * ease(1.35, 1.0, d))
    c = lay(c, ramp(np.clip(lift + 0.5, 0, 1), (0, "87949b"), (1, "eef3f1")), ease(1.05, 0.9, d))
    return c


def mosaic(s):
    x, z = s.w[:, 0], s.w[:, 2]
    size = 0.03125
    i, j = np.floor((x + 0.5) / size), np.floor((z + 0.5) / size)
    # A star on each half metre, with small crosses between, all in whole tiles.
    u, v = np.abs((i % 16) - 7.5), np.abs((j % 16) - 7.5)
    tone = np.repeat(rgb("ece2c8")[None], len(x), 0)
    ring = u + v
    big = np.maximum(u, v)
    for test, c in (
        (ring == 14, "3f8f87"),
        (ring == 13, "3f8f87"),
        ((ring <= 8) & (ring >= 7), "c4513a"),
        ((u <= 1.5) & (v <= 5.5) | (v <= 1.5) & (u <= 5.5), "c4513a"),
        ((big <= 1.5), "e0a63a"),
        ((u >= 6.5) & (v >= 6.5), "2f5673"),
        ((u >= 6.5) & (v >= 4.5) & (v < 6.5) | (v >= 6.5) & (u >= 4.5) & (u < 6.5), "7fb0a8"),
    ):
        tone = np.where(np.asarray(test)[:, None], rgb(c), tone)
    return tile(s, x, z, size, tone, grout="a3957c", vary=0.09, gap=0.0032, period=32)


FLOORS = {
    "quarry": (joined(quarry, 0, 2), "7d3f26"),
    "chequer": (joined(chequer, 0, 2), "5a5058"),
    "planks": (joined(boards_floor("c08a50", 0.125, 1), 0, 2), "8a5a30"),
    "terracotta": (joined(octagons, 0, 2), "9a5636"),
    "dark-planks": (joined(boards_floor("6b3f2b", 0.2, 4, along=2, gap="1f120e", lit="9a6244"), 0, 2), "4a2a1e"),
    "bleached-boards": (joined(boards_floor("d3c4a4", 1 / 6, 7, gap="7a6c54", lit="f3ead6", nails=True, wear="b9a27a"), 0, 2), "a59472"),
    "steel-mat": (joined(tread, 0, 2), "6b777e"),
    "mosaic": (joined(mosaic, 0, 2), "a3957c"),
}


@entry(
    "cook-floor-tile",
    "Restaurant floor tile",
    (28, 42),
    scale="life",
    quarry="Red quarry tiles for a kitchen. One 1 m tile with its top at Y = 0. The pattern joins on every side.",
    chequer="Black and cream chequer for a diner.",
    planks="Oak boards running along X.",
    terracotta="Terracotta octagons with small painted insets.",
    dark_planks="Wide walnut boards running along Z.",
    bleached_boards="Pale nailed boards running along X.",
    steel_mat="Raised steel tread plate for behind the counter.",
    mosaic="Small tiles set in a star pattern.",
)
def floor_tile(kind):
    paint, side = FLOORS[kind]
    m = Piece(1024, ao=0.0, mat={"steel-mat": "steel", "chequer": "gloss", "mosaic": "gloss"}.get(kind, "satin"), rough={"gloss": 0.42})
    square = [(-0.5, 0.5), (0.5, 0.5), (0.5, -0.5), (-0.5, -0.5)]
    m.flat([(x * (1 + 2 * LAP), z * (1 + 2 * LAP)) for x, z in square], 0.0, paint)
    P = np.array([[(x, y, z) for x, z in [*square, square[0]]] for y in (-0.05, 0.0)])
    m.grid(P, lambda s: shade(s.fill(side), 0.12 * noise(s.w, 18, 1)), crease=20, density=0.1, mat="satin")
    return m


# Outside


@entry(
    "cook-shop-awning",
    "Striped shop awning",
    (28, 14),
    scale="life",
    red="Red and cream canvas with a scalloped edge on iron arms. A 1 m length that joins along X. The back of the rail is at z = 0 and its top is the pivot. Hang it 2.15 m up a wall.",
    green="Bottle green and cream canvas.",
    blue="Blue and white canvas.",
)
def awning(tone):
    dark = {"red": "b8322f", "green": "2f6b4a", "blue": SEA}[tone]
    m = Run(1024, ao=0.08)
    n = 4
    x = np.linspace(-0.5, 0.5, n * 8 + 1)
    # Canvas dips a little between the ribs and rolls over the front bar.
    dip = np.abs(np.sin(pi * 2 * (x + 0.5)))
    rows = []
    for t in np.linspace(1, 0, 8):
        y, z = -0.035 - 0.33 * t - 0.02 * t * t, 0.045 + 0.735 * t
        rows.append(np.column_stack((x, y - 0.018 * dip * np.sin(pi * t), np.full(len(x), z))))
    front = rows[0][:, 1].mean()
    scallop = 0.1 + 0.055 * np.abs(np.sin(pi * n * (x + 0.5))) ** 0.65
    skirt = [np.column_stack((x, front - 0.008 - scallop * k, 0.79 + 0.012 * k + 0.004 * np.cos(tau * n * x) * k)) for k in (1, 0.82, 0.45, 0.08)]

    def canvas(s):
        q = np.floor((s.w[:, 0] + 0.5) * n) % 2
        c = np.where((q == 0)[:, None], rgb(dark), rgb("f3e6c8"))
        e = np.abs(((s.w[:, 0] + 0.5) * n) - np.round((s.w[:, 0] + 0.5) * n)) / n
        c = lay(c, tint(dark, -0.25), 0.35 * ease(0.005, 0.0015, e))
        c = shade(c, 0.05 * noise(s.w, 90, 1) + 0.05 * noise(s.w, 6, 2))
        return lay(c, "cbb48a", 0.3 * ease(0.3, 0.8, noise(s.w, (7, 4, 4), 5)))

    run = joined(canvas, 0)

    def hemmed(s):
        c = run(s)
        return lay(c, "fff8ea" if tone != "blue" else "fffdf6", 0.85 * ease(0.055, 0.04, np.abs(s.v - 0.075)))

    m.grid(np.array([skirt[0], skirt[1], skirt[2], skirt[3], rows[0]]), hemmed, mat="leaf", crease=70)
    m.grid(np.array(rows), run, mat="leaf", crease=70)
    wood = timber("6b4028", seed=3) if tone != "blue" else enamel("f0e8d8", under="b98d5c", chips=0.9, seed=3)
    bar(m, [(0.0, -0.075), (0.052, -0.075), (0.06, -0.066), (0.06, -0.01), (0.05, 0.0), (0.0, 0.0)], wood)
    m.tube([(-0.5, front - 0.012, 0.772), (0.5, front - 0.012, 0.772)], 0.0125, iron(), 8, smooth=False, ends=(False, False), density=0.6)
    for q in (-0.4, 0.4):
        m.tube([(q, -0.56, 0.018), (q, -0.52, 0.1), (q, -0.44, 0.4), (q, front - 0.012, 0.765)], 0.0115, iron(), 8, steps=2, density=0.7)
        m.box((q, -0.62, 0.006), (0.05, 0.16, 0.014), iron(), 0.005)
        for y in (-0.6, -0.49):
            m.lathe([(0.0085, 0), (0.006, 0.004), (0, 0.005)], 7, iron(lit="8d8798"), at=(q, y, 0.013), R=STAND, density=0.5)
    return m

"""Fixed kitchen stations on 1 m tiles, level with the counters at 0.9 m.

Appliances are cream enamel and steel, so they sit between counters of any
finish. Fronts face +Z. Moving doors and baskets are separate named nodes.
"""

from cook import entry
from cook_counters import FINISH, base, pull, side_panels, tiles
from cook_paint import (
    BRASS,
    CHERRY,
    CREAM,
    INK,
    IRON,
    OAK,
    TEAL,
    TOP,
    brass,
    china,
    cloth,
    enamel,
    iron,
    steel,
    timber,
    tint,
)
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
    flame,
    flicker,
    lay,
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
    unit,
)
from handpaint import Art, Piece, inset, rounded, wave

SHELL = enamel("f0e2c4", lit="fffaf0", worn=0.6, under="b9a98c", chips=0.35)
DOOR = enamel("f5e9ce", lit="fffcf2", worn=0.5, under="b9a98c", chips=0.2, seed=4)
KNOB = enamel(CHERRY, worn=0.4, chips=0)


def station(sheet=1024, **kw):
    kw.setdefault("ao", 0.13)
    kw.setdefault("floor", True)
    return Piece(sheet, **kw)


def carcase(m, paint=None, h=0.72, r=0.05, front=True):
    """A rounded enamel cabinet on a dark plinth. The front face is at z = 0.47."""
    m.box((0, 0, 0), (0.88, 0.105, 0.82), enamel(INK, worn=0.25, chips=0), 0.004, bottom=False, top=False, density=0.4)
    m.slab((0, 0.1, 0), (0.976, h, 0.94), paint or SHELL, r=r, b=0.012, seg=3, top=False, density=1.0 if front else 0.8)


def worktop(m, y=TOP, h=0.08, paint=None, r=0.035):
    m.slab((0, y - h, 0), (1.0, h, 1.0), paint or steel("cbd3d5"), r=r, b=0.013, soft=2, mat="steel")


def shrunk(w, d, r, seg, i, at=(0, 0)):
    """A round-cornered rectangle moved inwards by i, with the same number of points."""
    return rounded(w - 2 * i, d - 2 * i, max(r - i, 0.004), seg) + at


def holed(m, size, hole, y, paint, *, at=(0, 0), h=0.08, r=0.035, hr=0.06, b=0.012, lip=0.0, mat="steel", seg=4):
    """A worktop with an opening. lip raises a rolled edge around it."""
    o = lambda i: shrunk(*size, r, seg, i)  # noqa: E731
    q = lambda i: shrunk(*hole, hr, seg, i, at)  # noqa: E731
    rows = [(o(0), y - h), (o(0), y - b), (o(b * 0.3), y - b * 0.3), (o(b), y), (q(-b), y), (q(-b * 0.4), y + lip), (q(0), y - b * 0.4 + lip * 0.6), (q(0), y - h)]
    P = np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in rows])
    P = np.concatenate((P, P[:, :1]), 1)
    boost = np.ones((len(rows) - 1, P.shape[1] - 1))
    boost[3] = 60
    m.grid(P, paint, mat=mat, boost=boost, crease=60)


def basin(m, hole, top_y, depth, paint, *, at=(0, 0), hr=0.06, taper=0.03, mat="steel", seg=4, floor=None):
    """The inside of a sink or tank, hanging from a hole of the same size."""
    q = lambda i: shrunk(*hole, hr, seg, i, at)  # noqa: E731
    rows = [(q(0), top_y), (q(taper * 0.5), top_y - depth * 0.6), (q(taper), top_y - depth + 0.03), (q(taper + 0.03), top_y - depth)]
    P = np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in rows])
    m.grid(np.concatenate((P, P[:, :1]), 1), paint, mat=mat, crease=70)
    m.flat(rows[-1][0], rows[-1][1], floor or paint, mat=mat)


def knob(m, at, r=0.034, paint=KNOB, turn=0, face=None):
    """A chunky control knob on a face that looks towards +Z."""

    def cap(s):
        c = (face or paint)(s)
        return lay(c, "fff6e2", ease(0.0055, 0.0035, np.abs(s.x)) * (s.z < 0) * (s.y > r * 0.5) * (s.r > r * 0.2))

    m.lathe([(r * 1.28, 0), (r * 1.28, 0.006), (r * 1.1, 0.010)], 18, steel("dbe1e2"), at=at, R=spin(pitch=90), mat="steel")
    m.lathe([(r, 0.006), (r * 0.98, r * 0.62), (r * 0.8, r * 0.8), (0, r * 0.82)], 18, cap, at=at, R=spin(pitch=90) @ spin(turn), shape=lambda a, q, y: (q * (1 + 0.03 * np.cos(9 * a) * (y < r * 0.7)), y), mat="gloss")


def bar_handle(m, a, b, out=0.055, r=0.0135, paint=None):
    a, b = V(*a), V(*b)
    for p in (a * 0.88 + b * 0.12, a * 0.12 + b * 0.88):
        m.tube([p, p + V(0, 0, out)], r * 0.8, steel("dfe6e6"), 8, ends=(False, False), mat="steel", density=0.7)
    m.tube([a + V(0, 0, out), b + V(0, 0, out)], r, paint or steel("e6ecec"), 12, mat="steel" if paint is None else "gloss")


def dial(m, at, r=0.045, label=None):
    """A small round gauge with a needle."""
    art = Art(2 * r, 2 * r, 5000)
    art.oval(0, 0, r * 0.9, r * 0.9, "fdf6e4")
    for i in range(9):
        a = -2.2 + i * 4.4 / 8
        art.line([(r * 0.66 * sin(a), r * 0.66 * cos(a)), (r * 0.8 * sin(a), r * 0.8 * cos(a))], "b7323a" if i > 6 else "3a3640", 0.0022)
    art.line([(0, 0), (r * 0.55 * sin(0.7), r * 0.55 * cos(0.7))], "b7323a", 0.0036).oval(0, 0, r * 0.1, r * 0.1, "3a3640")
    x, y, z = at
    m.lathe([(r * 1.16, 0), (r * 1.16, 0.012), (r * 1.02, 0.018), (r * 0.95, 0.013)], 22, brass(), at=at, R=spin(pitch=90), mat="brass")
    m.lathe([(r * 0.96, 0.0125), (0, 0.0125)], 22, lambda s: art.over(s.fill("fdf6e4"), s.x, -s.z), at=at, R=spin(pitch=90), mat="gloss")


# Heat


def burner(m, y, lit=False):
    """A cast-iron ring and pan stand. The pan rests 0.043 m above y."""
    dark = iron("2f2c36", lit="605b6c")
    m.lathe([(0.0, y + 0.004), (0.33, y + 0.004), (0.345, y + 0.001)][::-1], 36, lambda s: lay(iron("34313b")(s), "57525f", 0.5 * ease(0.3, 0.34, s.r)), mat="gloss", density=0.8)
    m.lathe([(0.15, y), (0.15, y + 0.016), (0.135, y + 0.024), (0.105, y + 0.024), (0.095, y + 0.014)], 28, brass("d99a38"), mat="brass")
    m.lathe([(0.1, y + 0.012), (0.1, y + 0.026), (0.085, y + 0.031), (0, y + 0.032)], 24, dark)
    a = np.linspace(0, tau, 33)[:-1]
    m.tube([(0.262 * sin(q), y + 0.030, 0.262 * cos(q)) for q in a], 0.0105, dark, 7, closed=True, crease=80)
    p = m.part()
    p.box((0.232, 0.018, 0), (0.17, 0.025, 0.02), dark, 0.005)
    p.box((0.305, 0.0, 0), (0.026, 0.038, 0.024), dark, 0.005)
    for i in range(4):
        m.place(p, (0, y, 0), spin(i * 90 + 45))
    if lit:
        for k in range(2):
            with m.joint(f"Flames {k + 1}", (0, y + 0.02, 0)):
                # Flames lie outwards under the pan and lick up past its base.
                q = m.part()
                flame(q, 0.105, 0.0175, blue=0.5, n=6)
                for i in range(9):
                    t = (i + k / 2) * tau / 9
                    m.place(q, (0.138 * sin(t), y + 0.012, 0.138 * cos(t)), spin(np.degrees(t), 74), 0.86 + 0.28 * ((i * 7 + k) % 3) / 2)


def flames_clip(m, count=2, name="Burn", period=1.2):
    tracks = {}
    for k in range(count):
        tracks.update(flicker(f"Flames {k + 1}", period, 12, k, tall=0.22, wide=0.05))
    m.clip(name, tracks)


@entry("cook-hob", "Gas hob", (24, 34), scale="life", off="One large burner, set for a pan or pot. The pan stand is at 0.925 m.", lit="A ring of blue-tipped flames that flickers in a loop.")
def hob(state):
    m = station()
    carcase(m)
    worktop(m, 0.882, 0.062)
    m.slab((0, 0.881, 0), (0.86, 0.006, 0.86), iron("3a3741", lit="7a7588"), r=0.07, b=0.004, seg=4, bottom=False, mat="gloss")
    burner(m, 0.885, state == "lit")
    # A sloping control strip and a deep pan drawer.
    m.slab((0, 0.69, 0.462), (0.86, 0.105, 0.03), steel("c3cccf"), r=0.012, b=0.006, mat="steel")
    knob(m, (0, 0.742, 0.477), 0.042, turn=-60 if state == "lit" else 0)
    for s in (-1, 1):
        m.lathe([(0.014, 0), (0.013, 0.007), (0, 0.010)], 12, lambda q: q.fill("ffb84a" if state == "lit" else "8c5a34"), at=(s * 0.15, 0.742, 0.477), R=spin(pitch=90), mat="glow" if state == "lit" else "gloss")
    m.slab((0, 0.16, 0.468), (0.85, 0.49, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.565, 0.496), (0.27, 0.565, 0.496))
    p = m.part()
    p.slab((0, 0, 0), (0.30, 0.022, 0.008), iron("57525f"), r=0.003, b=0.003, seg=1)
    for i in range(4):
        m.place(p, (0, 0.24 + 0.052 * i, 0.497))
    m.socket("top", (0, 0.925, 0))
    if state == "lit":
        flames_clip(m)
    return m


OVEN = dict(pivot=(0, 0.175, 0.462), w=0.80, h=0.47)


def oven_door(m, glow=False):
    """The door as it stands closed, hinged along its bottom edge."""
    y0, w, h = OVEN["pivot"][1], OVEN["w"], OVEN["h"]
    m.slab((0, y0, 0.482), (w, h, 0.044), DOOR, r=0.012, b=0.010, seg=2)
    with m.at((0, y0 + 0.215, 0.504), spin(pitch=90)):
        o = rounded(0.52, 0.27, 0.07, 5)
        m.prism(o, [(0, 0), (0, 0.008), (0.006, 0.012)], steel("dbe1e2"), top=False, bottom=False, mat="steel")
        ring = inset(o, 0.006)
        m.grid(np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in ((np.vstack((ring, ring[:1])), 0.012), (np.vstack((inset(o, 0.026), inset(o, 0.026)[:1])), 0.009))]), steel("dbe1e2"), mat="steel")

        def glass(s):
            u, v = s.x, -s.z
            if glow:
                c = ramp(np.hypot(u / 0.26, (v - 0.02) / 0.15), (0, "ffd87a"), (0.6, "ff9f3a"), (1.1, "a8431a"))
                c = lay(c, "5a2410", 0.75 * ease(0.007, 0.003, np.abs(v + 0.048)))
                loaf = np.where(np.abs(u) < 0.13, 0.058 * np.sqrt(np.clip(1 - (u / 0.13) ** 2, 0, 1)), -1)
                return lay(c, "8a3f16", 0.8 * ease(-0.004, 0.004, loaf - (v + 0.044)) * (v > -0.046))
            c = ramp(v, (-0.12, "241f2a"), (0.12, "3f3a4a"))
            band = np.abs(((u + v * 0.9) / 0.2) % 1 - 0.5)
            return lay(c, "8f94a8", 0.3 * ease(0.16, 0.07, band))

        m.flat(inset(o, 0.022), 0.009, glass, mat="glow" if glow else "gloss")
    bar_handle(m, (-0.3, y0 + 0.415, 0.504), (0.3, y0 + 0.415, 0.504), 0.05)


@entry("cook-oven", "Oven", (26, 24), scale="life", closed="A cream enamel oven with a steel top you can still work on. The door opens in the Open door clip.", open="The door is down and two racks are ready. Trays go in at 0.42 m.", baking="Closed, with something rising in the light of the window.")
def oven(state):
    m = station()
    m.box((0, 0, 0), (0.88, 0.105, 0.82), enamel(INK, worn=0.25, chips=0), 0.004, bottom=False, top=False, density=0.4)
    # A shell with a real cavity behind the door.
    x, r = 0.488, 0.05
    o = rounded(0.976, 0.94, r, 3)
    run = np.vstack(([(x, 0.462)], o[o[:, 1] < 0.45], [(-x, 0.462)]))
    m.grid(np.array([np.column_stack((run[:, 0], np.full(len(run), y), run[:, 1])) for y in (0.1, 0.82)]), SHELL, crease=50, density=0.8)
    m.box((0, 0.1, 0.44), (0.976, 0.075, 0.05), SHELL, 0.008)
    m.box((0, 0.655, 0.44), (0.976, 0.165, 0.05), SHELL, 0.008)
    for s in (-1, 1):
        m.box((s * 0.446, 0.17, 0.44), (0.084, 0.49, 0.05), SHELL, 0.006)
    m.cavity((0, 0.175, 0.04), (0.808, 0.48, 0.80), enamel("4a4654", worn=0, chips=0, lit="5d5868"), density=0.6)
    rail = steel("aab4b8")
    for y in (0.30, 0.45):
        for z in (-0.32, 0.38):
            m.tube([(-0.4, y, z), (0.4, y, z)], 0.007, rail, 6, ends=(False, False), mat="steel", density=0.5)
        p = m.part()
        p.tube([(0, 0, -0.32), (0, 0, 0.38)], 0.0045, rail, 5, ends=(False, False), mat="steel", density=0.5)
        for i in range(9):
            m.place(p, (-0.36 + 0.09 * i, y + 0.006, 0))
    worktop(m)
    for i, k in enumerate((-0.33, -0.21, 0.21, 0.33)):
        knob(m, (k, 0.735, 0.465), 0.031, turn=(-50 if state == "baking" and i < 2 else 0))
    dial(m, (0, 0.737, 0.465), 0.045)
    with m.joint("Door", OVEN["pivot"]):
        if state == "open":
            px, py, pz = OVEN["pivot"]
            with m.at((px, py, pz), spin(pitch=86)), m.at((-px, -py, -pz)):
                oven_door(m)
        else:
            oven_door(m, state == "baking")
    m.socket("top", (0, TOP, 0))
    m.socket("rack", (0, 0.462, 0.03))
    m.socket("lower-rack", (0, 0.312, 0.03))
    if state != "open":
        m.clip("Open door", {"Door": {"rotation": [(0, 0, 0, 0), (0.12, 0, 6, 0), (0.55, 0, 80, 0), (0.7, 0, 87, 0), (0.85, 0, 85, 0), (1.0, 0, 86, 0)]}})
    return m


@entry("cook-grill", "Flat-top grill", (24, 36), scale="life", cold="A ribbed half for steaks and a smooth half for patties. Food sits at 0.905 m.", hot="Glowing underneath, with a sheen of oil.")
def grill(state):
    m = station()
    hot = state == "hot"
    carcase(m)
    worktop(m, 0.868, 0.05)
    # Splash guard on three sides.
    guard = steel("c9d1d3")
    m.box((0, 0.862, -0.462), (0.94, 0.13, 0.03), guard, 0.008, mat="steel")
    for s in (-1, 1):
        m.box((s * 0.462, 0.862, -0.04), (0.03, 0.085, 0.84), guard, 0.008, mat="steel")

    def plate(s):
        c = shade(s.fill("3b3841"), 0.06 * noise(s.p, 26, 1) + 0.05 * s.n[:, 1])
        c = lay(c, "6a6472", 0.35 * ease(0.1, 0.7, noise(s.p, (7, 20, 20), 3)))
        c = lay(c, "231f26", 0.5 * ease(0.2, 0.7, noise(s.p, 13, 5)))
        rib = np.abs(((s.p[:, 0] + 0.44) / 0.045) % 1 - 0.5) * 2
        ribs = (s.p[:, 0] < -0.012) * (np.abs(s.p[:, 0]) < 0.42) * (s.p[:, 2] < 0.3) * (s.p[:, 2] > -0.38)
        c = lay(c, "17141a", 0.85 * ease(0.52, 0.66, rib) * ribs)
        c = lay(c, "7d7786", 0.7 * ease(0.18, 0.04, rib) * ribs)
        if hot:
            c = lay(c, "d8551c", 0.55 * ease(0.62, 0.85, rib) * ribs)
            c = lay(c, "a87b3a", 0.3 * ease(0.1, 0.6, noise(s.p, 10, 8)) * (s.p[:, 0] > 0))
        return lay(c, "9b95a4", 0.5 * ease(0.01, 0.002, s.edge))

    m.slab((0, 0.862, -0.03), (0.886, 0.043, 0.80), plate, r=0.02, b=0.008, seg=2, mat="gloss", density=1.2)
    # Gutter and drip tray along the front.
    m.box((0, 0.862, 0.425), (0.88, 0.02, 0.07), iron("55505e"), 0.006)
    m.slab((0, 0.69, 0.462), (0.86, 0.11, 0.03), steel("c3cccf"), r=0.012, b=0.006, mat="steel")
    for s in (-1, 1):
        knob(m, (s * 0.24, 0.745, 0.477), 0.04, turn=-70 if hot else 0)
    m.slab((0, 0.705, 0.47), (0.2, 0.075, 0.03), iron("4a4654"), r=0.012, b=0.006, seg=2)
    if hot:
        m.box((0, 0.846, 0.462), (0.80, 0.014, 0.02), lambda s: ramp(np.abs(s.x) / 0.4, (0, "ffcf6a"), (0.7, "ff8a2e"), (1, "b8401a")), 0.004, mat="glow")
    m.slab((0, 0.16, 0.468), (0.85, 0.49, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.565, 0.496), (0.27, 0.565, 0.496))
    m.socket("top", (0.0, 0.905, -0.03))
    m.socket("top-left", (-0.22, 0.905, -0.03))
    m.socket("top-right", (0.22, 0.905, -0.03))
    return m


def wire_basket(m, w, h, d, r=0.0042, handle=0.3):
    """An open frying basket standing on y = 0, with its handle towards +Z."""
    wire = steel("cfd6d8")
    k = dict(ends=(False, False), smooth=False, mat="steel", density=0.45, crease=60)
    for y, g in ((0.004, 0.02), (h * 0.36, 0.012), (h * 0.7, 0.005)):
        o = rounded(w - 2 * g, d - 2 * g, 0.03, 2)
        m.tube([(x, y, z) for x, z in o], r * 0.85, wire, 4, closed=True, mat="steel", density=0.45)
    o = rounded(w, d, 0.034, 3)
    m.tube([(x, h, z) for x, z in o], r * 2.1, wire, 7, closed=True, mat="steel")
    p, q = m.part(), m.part()
    p.tube([(-w / 2, h, 0), (-w / 2 + 0.02, 0.004, 0), (w / 2 - 0.02, 0.004, 0), (w / 2, h, 0)], r * 0.8, wire, 4, **k)
    q.tube([(0, h, -d / 2), (0, 0.004, -d / 2 + 0.02), (0, 0.004, d / 2 - 0.02), (0, h, d / 2)], r * 0.8, wire, 4, **k)
    for i in range(6):
        m.place(p, (0, 0, (i - 2.5) * d / 6.4))
    for i in range(6):
        m.place(q, ((i - 2.5) * w / 6.4, 0, 0))
    for s in (-1, 1):
        m.tube([(s * 0.03, h, d / 2 - 0.004), (s * 0.022, h + 0.02, d / 2 + 0.05), (0, h + 0.03, d / 2 + 0.11)], 0.0055, wire, 6, mat="steel", density=0.6)
    m.tube([(0, h + 0.028, d / 2 + 0.1), (0, h + 0.034, d / 2 + 0.1 + handle)], [0.014, 0.0165], enamel(CHERRY, worn=0.2, chips=0), 10, mat="gloss")


@entry("cook-fryer", "Deep fryer", (24, 34), scale="life", raised="The basket hangs above clean hot oil. It lowers in the Lower basket clip.", frying="The basket is down and the oil is bubbling.")
def fryer(state):
    m = station()
    down = state == "frying"
    carcase(m)
    hole, at = (0.52, 0.56), (0, -0.03)
    holed(m, (1.0, 1.0), hole, TOP, steel("cbd3d5"), at=at, hr=0.05, lip=0.012)
    basin(m, hole, 0.83, 0.30, steel("9aa6ac"), at=at, hr=0.05, taper=0.02)

    def oil(s):
        c = lay(shade(s.fill("d08a1e"), 0.05 * noise(s.p, 8, 1)), "f3bb48", 0.6 * ease(0.1, 0.8, noise(s.p, 7, 3)))
        c = lay(c, "8a5210", 0.55 * ease(0.05, 0.0, 0.26 - np.maximum(np.abs(s.x), np.abs(s.z + 0.03))))
        if down:
            n = noise(s.p, 26, 5, 1)
            c = lay(c, "fdeab0", 0.8 * ease(0.32, 0.44, n) * ease(0.62, 0.5, n))
        return c

    m.flat(rounded(0.515, 0.555, 0.05, 4) + at, 0.80, oil, mat="gloss")
    # Heating element guard, controls and a drain tap.
    m.box((0, TOP - 0.002, -0.40), (0.62, 0.16, 0.10), steel("c3cccf"), 0.012, mat="steel")
    dial(m, (0.18, 0.985, -0.35), 0.046)
    knob(m, (-0.18, 0.985, -0.35), 0.036, turn=-60 if down else 0)
    m.slab((0, 0.16, 0.468), (0.85, 0.62, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.70, 0.496), (0.27, 0.70, 0.496))
    m.tube([(0, 0.27, 0.49), (0, 0.27, 0.555), (0, 0.235, 0.575)], [0.02, 0.018, 0.018], brass(), 10, mat="brass")
    m.box((0, 0.288, 0.535), (0.07, 0.014, 0.018), KNOB, 0.005)
    lift = 0.20
    y0 = 0.70 + (0 if down else lift)
    with m.joint("Basket", (0, y0, -0.03)):
        with m.at((0, y0, -0.03)):
            wire_basket(m, 0.40, 0.19, 0.40, handle=0.26)
            m.socket("top", (0, 0.02, 0))
    m.socket("oil", (0, 0.80, -0.03))
    if down:
        rng = Random(3)
        tracks = {}
        for k in range(7):
            a = k * 2.39996
            x, z = 0.2 * sin(a) * (0.5 + 0.5 * rng.random()), -0.03 + 0.21 * cos(a) * (0.5 + 0.5 * rng.random())
            r = rng.uniform(0.014, 0.024)
            with m.joint(f"Bubble {k + 1}", (x, 0.80, z)):
                m.lathe(curve([(1, 0), (0.86, 0.5), (0.5, 0.86), (0, 1)], 1) * r, 9, lambda s, r=r: ramp(s.y / r, (0, "e0a030"), (0.7, "f8d47c"), (1, "fff6d8")), at=(x, 0.80, z), mat="gloss", crease=80, density=0.6)
            f = k / 7
            keys = []
            for i in range(13):
                t = i / 12
                u = (t * 2 + f) % 1
                v = max(0.02, sin(pi * min(u / 0.8, 1)) ** 0.6 if u < 0.8 else 0.02)
                keys.append((t * 1.6, v, v, v))
            keys[-1] = (1.6, *keys[0][1:])
            tracks[f"Bubble {k + 1}"] = {"scale": keys}
        m.clip("Bubble", tracks)
    else:
        m.clip("Lower basket", {"Basket": {"translation": [(0, 0, 0, 0), (0.15, 0, 0.012, 0), (0.6, 0, -lift + 0.01, 0), (0.75, 0, -lift, 0)]}})
    return m


@entry("cook-noodle-boiler", "Noodle boiler", (24, 36), text="A steel tank of simmering water with four long-handled baskets.", scale="life")
def noodle_boiler():
    m = station()
    carcase(m)
    hole, at = (0.72, 0.62), (0, -0.04)
    holed(m, (1.0, 1.0), hole, TOP, steel("cbd3d5"), at=at, hr=0.07, lip=0.012)
    basin(m, hole, 0.83, 0.26, steel("9aa6ac"), at=at, hr=0.07, taper=0.02)

    def water(s):
        c = lay(shade(s.fill("a9c4bf"), 0.04 * noise(s.p, 8, 1)), "e2efe8", 0.6 * ease(0.1, 0.7, noise(s.p, 9, 3)))
        n = noise(s.p, 24, 5, 1)
        return lay(c, "ffffff", 0.75 * ease(0.3, 0.42, n) * ease(0.6, 0.48, n))

    m.flat(rounded(0.715, 0.615, 0.07, 4) + at, 0.84, water, mat="gloss")
    wire = steel("d3dadb")
    p = m.part()
    p.lathe([(0.0, -0.07), (0.075, -0.05), (0.105, 0.0), (0.112, 0.055), (0.118, 0.055), (0.118, 0.066), (0.108, 0.066), (0.1, 0.0), (0.07, -0.042), (0, -0.056)], 20, lambda s: lay(wire(s), "5c666c", 0.75 * ease(0.62, 0.8, np.abs(np.sin(s.a * 11)) * 0.5 + 0.5 * np.abs(np.sin(s.y * 260))) * (s.y < 0.05)), mat="steel")
    p.tube([(0, 0.06, 0.11), (0, 0.10, 0.20), (0, 0.115, 0.30)], [0.008, 0.008, 0.0085], wire, 7, mat="steel")
    p.tube([(0, 0.112, 0.28), (0, 0.128, 0.41)], [0.0155, 0.018], timber("8a5532", along="z"), 9)
    for i, x in enumerate((-0.18, 0.18)):
        for j, z in enumerate((-0.17, 0.085)):
            m.place(p, (x, 0.875 + 0.012 * j, z), spin((x / 0.18) * 8))
            m.socket(f"basket-{2 * j + i + 1}", (x, 0.85, z))
    m.slab((0, 0.69, 0.462), (0.86, 0.11, 0.03), steel("c3cccf"), r=0.012, b=0.006, mat="steel")
    for s in (-1, 1):
        knob(m, (s * 0.26, 0.745, 0.477), 0.036, turn=-60)
    dial(m, (0, 0.745, 0.477), 0.04)
    m.slab((0, 0.16, 0.468), (0.85, 0.49, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.565, 0.496), (0.27, 0.565, 0.496))
    return m


@entry("cook-pizza-oven", "Wood-fired oven", (22, 20), scale="life", lit="A plastered dome on a brick base, with logs burning inside. Covers 2 × 2 tiles. Pizzas go in at 0.98 m.", cold="Swept out, with split logs stacked underneath.")
def pizza_oven(state):
    m = Piece((1024, 1024), ao=0.22, floor=True)

    def bricks(tones=("a85a3c", "c0714a", "97492f"), size=(0.2, 0.082)):
        def paint(s):
            side = np.abs(s.n[:, 0]) > 0.7
            u = np.where(side, s.w[:, 2], s.w[:, 0]) / size[0]
            v = s.w[:, 1] / size[1]
            j = np.floor(v)
            u = u + 0.5 * (j % 2)
            i = np.floor(u)
            k = np.sin(i * 12.9 + j * 78.2) * 43758.5
            k = k - np.floor(k)
            c = ramp(k, (0, tones[2]), (0.5, tones[0]), (1, tones[1]))
            c = shade(c, 0.08 * noise(s.w, 26, 1))
            d = np.minimum(np.minimum(u - i, i + 1 - u) * size[0], np.minimum(v - j, j + 1 - v) * size[1])
            c = lay(c, "e8a07a", 0.35 * ease(0.014, 0.008, d) * ease(0.005, 0.008, d))
            return lay(c, "d9c3a2", ease(0.0065, 0.004, d))

        return paint

    # Brick base with a log store.
    for s in (-1, 1):
        m.box((s * 0.80, 0, 0), (0.36, 0.86, 1.9), bricks(), 0.012, top=False, bottom=False)
    m.box((0, 0, -0.80), (1.3, 0.86, 0.3), bricks(), 0.01, top=False, bottom=False, density=0.6)
    m.box((0, 0.70, 0.80), (1.3, 0.16, 0.3), timber("8a5532", seed=3), 0.012, top=False)
    m.box((0, 0, 0.1), (1.28, 0.03, 1.6), enamel("4a3a34", worn=0, chips=0), 0.004, bottom=False, density=0.4)
    m.slab((0, 0.86, 0), (2.0, 0.09, 2.0), lambda q: lay(shade(q.fill("d9cbb0"), 0.06 * noise(q.w, 9, 1)), "fff6e2", 0.6 * ease(0.014, 0.002, q.edge)), r=0.05, b=0.018, soft=2)
    # Logs.
    p = m.part()
    p.lathe(
        [(0, -0.3), (0.062, -0.3), (0.066, -0.29), (0.064, 0.29), (0.06, 0.3), (0, 0.3)], 9, lambda s: np.where((np.abs(s.m[:, 1]) > 0.6)[:, None], lay(ramp((s.r / 0.066 * 4) % 1, (0, "e3b577"), (1, "c98f50")), "7a4a28", ease(0.055, 0.062, s.r)), shade(s.fill("7d5234"), 0.16 * noise(s.p, (40, 6, 40), 2))), crease=60
    )
    for row, n in enumerate((7, 6, 5)):
        for i in range(n):
            m.place(p, ((i - (n - 1) / 2) * 0.142, 0.096 + row * 0.122, 0.52), spin(pitch=90) @ spin(i * 50))

    # The dome is a turned shell with an arched mouth pushed into its front.
    def plaster(s):
        c = shade(s.fill("e9d6b0"), 0.05 * noise(s.w, 5, 1, 3))
        c = lay(c, "fbf0d6", 0.5 * ease(0.1, 0.7, noise(s.w, 7, 3)))
        soot = ease(0.42, 0.18, np.hypot(s.w[:, 0], (s.w[:, 1] - 1.42) * 1.2)) * (s.w[:, 2] > 0.45)
        return lay(c, "5a4638", 0.55 * soot)

    prof = curve([(0.88, 0.95), (0.885, 1.05), (0.85, 1.25), (0.74, 1.45), (0.54, 1.62), (0.28, 1.71), (0, 1.735)], 3)
    # Leave the front open where the porch joins.
    k = int(np.argmin(np.abs(prof[:, 1] - 1.48))) + 1
    gap = np.arcsin(0.42 / 0.88)
    m.lathe(prof[:k], 34, plaster, at=(0, 0, -0.06), density=0.8, arc=(gap, tau - gap))
    m.lathe(prof[k - 1 :], 40, plaster, at=(0, 0, -0.06), density=0.8)
    # A brick porch frames the mouth.
    R, base_y, zf = 0.36, 0.95, 0.93
    a = np.linspace(-pi / 2 - 0.001, pi / 2 + 0.001, 15)
    arch = lambda r, lift=0.0: [(r * sin(q), base_y + 0.16 + r * cos(q) + lift) for q in a]  # noqa: E731
    path = lambda r: np.array([(-r, base_y), *arch(r), (r, base_y)])  # noqa: E731
    outer, inner = path(R + 0.16), path(R)

    def voussoir(s):
        ang = np.arctan2(s.w[:, 0], s.w[:, 1] - base_y - 0.16)
        q = ang / 0.2
        d = np.abs(q - np.round(q)) * 0.2 * np.hypot(s.w[:, 0], s.w[:, 1] - base_y - 0.16)
        k = np.sin(np.round(q - 0.5) * 7.7) * 0.5 + 0.5
        c = shade(ramp(k, (0, "9b4a30"), (1, "c8774e")), 0.08 * noise(s.w, 24, 1))
        d = np.where(s.w[:, 1] < base_y + 0.16, np.abs(((s.w[:, 1] - base_y) / 0.08) % 1 - 0.0) * 0.08, np.abs(np.abs(q - np.floor(q) - 0.5) - 0.5) * 0.2 * R)
        return lay(c, "ddc7a6", ease(0.0075, 0.0045, d))

    z0 = 0.45
    rows = np.array([[(x, y, z0) for x, y in outer], [(x, y, zf - 0.012) for x, y in outer], [(x * 0.99, y - 0.004, zf) for x, y in outer], [(x * 1.02, y + 0.004, zf) for x, y in inner], [(x, y, zf - 0.012) for x, y in inner], [(x, y, z0 - 0.1) for x, y in inner]])
    m.grid(rows[:, ::-1], voussoir, crease=40)
    # Inside: a dark vault that glows when lit.
    lit = state == "lit"

    def vault(s):
        c = ramp(s.w[:, 2], (-0.5, "3a2620"), (0.6, "2a1f1f"))
        if lit:
            d = np.linalg.norm(s.w - V(-0.16, 1.0, -0.2), axis=1)
            c = lay(c, "e8701e", 0.9 * ease(0.75, 0.15, d))
            c = lay(c, "ffc45a", 0.7 * ease(0.4, 0.1, d))
        return c

    deep = path(R - 0.002)
    m.grid(np.array([[(x, y, z) for x, y in deep] for z in (-0.5, 0.0, z0 - 0.08)]), vault, mat="glow" if lit else "matt", crease=60)
    m.grid(np.array([[(x, y, -0.5) for x, y in deep], [(0, base_y + 0.2, -0.52)] * len(deep)])[:, ::-1], vault, mat="glow" if lit else "matt")
    m.box((0, base_y - 0.012, 0.2), (0.72, 0.016, 1.46), tiles("c98a62", "7a4a34", 0.18, 3, 0.12, "e3ab80"), 0.004, bottom=False)
    q = m.part()
    q.lathe([(0, -0.16), (0.045, -0.16), (0.048, 0.16), (0, 0.16)], 8, lambda s: lay(shade(s.fill("3a2620"), 0.2 * noise(s.p, 30, 2)), "ff8a2e" if lit else "6b4a38", 0.7 * ease(0.1, 0.6, noise(s.p, 18, 4))), crease=60)
    for i, (x, y, z, yaw) in enumerate(((-0.17, 1.0, -0.12, 70), (-0.13, 1.0, -0.26, 110), (-0.15, 1.075, -0.19, 20))):
        if lit or i < 2:
            m.place(q, (x, y, z), spin(yaw) @ spin(roll=90))
    if lit:
        for k in range(2):
            with m.joint(f"Flames {k + 1}", (-0.15, 1.04, -0.18)):
                for i in range(4):
                    t = i * tau / 4 + k * 0.8
                    flame(m, 0.24 + 0.05 * ((i + k) % 3), 0.055, n=8, at=(-0.15 + 0.1 * sin(t), 1.02, -0.18 + 0.09 * cos(t)), lean=0.12 * sin(t))
        flames_clip(m)
    # Chimney.
    m.lathe(curve([(0.17, 1.55), (0.15, 1.7), (0.125, 1.8)], 2), 22, plaster, at=(0, 0, 0.32), density=0.6)
    m.lathe([(0.12, 1.79), (0.12, 2.12), (0.16, 2.13), (0.16, 2.16), (0.11, 2.165), (0.1, 2.12)], 20, iron("4a4450"), at=(0, 0, 0.32), density=0.6)
    m.socket("top", (0.1, 0.962, 0.2))
    return m


# Washing up


def tap(m, at, tall=0.30, reach=0.26):
    """A swan-necked brass tap with two china-topped handles."""
    x, y, z = at
    b = brass()
    m.box((x, y - 0.004, z), (0.30, 0.034, 0.075), b, 0.012, mat="brass")
    m.tube([(x, y + 0.02, z), (x, y + tall * 0.55, z), (x, y + tall, z + reach * 0.22), (x, y + tall * 1.04, z + reach * 0.62), (x, y + tall * 0.86, z + reach * 0.96), (x, y + tall * 0.7, z + reach)], [0.024, 0.02, 0.019, 0.019, 0.019, 0.021], b, 12, steps=4, mat="brass")
    m.lathe([(0.026, 0), (0.026, 0.02), (0.02, 0.026)], 14, b, at=(x, y + tall * 0.66, z + reach + 0.002), mat="brass")
    for s in (-1, 1):
        p = (x + s * 0.112, y + 0.026, z)
        m.lathe([(0.02, 0), (0.014, 0.012), (0.014, 0.04)], 12, b, at=p, mat="brass")
        for yaw in (20, 110):
            m.tube([(p[0] + 0.045 * sin(np.radians(yaw)) * k, p[1] + 0.047, p[2] + 0.045 * cos(np.radians(yaw)) * k) for k in (-1, 1)], [0.0095, 0.0095], china("fdf6e6"), 8, mat="gloss")
        m.lathe([(0.016, 0.04), (0.016, 0.055), (0.01, 0.06), (0, 0.06)], 12, lambda q, s=s: lay(b(q), "3f6ea3" if s < 0 else CHERRY, ease(0.0125, 0.01, q.r) * (q.y > 0.056)), at=p, mat="brass")


def foam(m, spots, seed=1):
    p = m.part()
    p.lathe(curve([(1, -0.35), (1, 0.05), (0.86, 0.5), (0.5, 0.86), (0, 1)], 1), 12, lambda s: lay(ramp(s.y, (-0.3, "b9d6e6"), (0.3, "eaf5fa"), (1, "ffffff")), "cfe0f6", 0.5 * ease(0.1, 0.6, noise(s.p, 1.3, 2))), crease=80, mat="gloss")
    rng = Random(seed)
    for x, y, z, r in spots:
        m.place(p, (x, y, z), spin(rng.uniform(0, 360)), r)


@entry("cook-sink", "Sink", (24, 38), scale="life", empty="A deep steel basin under a brass swan-neck tap.", full="Filled with clear water.", suds="Piled with soap suds, ready for a stack of plates.", dirty="Murky water, with plates waiting underneath.")
def sink(state):
    m = station()
    carcase(m)
    hole, at = (0.76, 0.56), (0, 0.06)
    holed(m, (1.0, 1.0), hole, TOP, steel("cbd3d5"), at=at, hr=0.09, seg=5)
    basin(m, hole, 0.83, 0.25, steel("aebabf"), at=at, hr=0.09, taper=0.03, seg=5)
    m.lathe([(0.05, 0.583), (0.045, 0.587), (0.03, 0.582), (0, 0.581)], 18, lambda s: lay(steel("c9d1d3")(s), "2b2a35", ease(0.028, 0.02, s.r)), at=(0, 0, 0.06), mat="steel")
    tap(m, (0, TOP, -0.36))
    if state != "empty":
        base_, lit = {"full": ("7fb9cf", "cfeaf2"), "suds": ("8fc3d6", "e2f3f8"), "dirty": ("8d8a5c", "b9b487")}[state]

        def water(s):
            c = lay(shade(s.fill(base_), 0.05 * noise(s.p, 7, 1)), lit, 0.65 * ease(0.05, 0.6, noise(s.p, 9, 3)))
            line = np.abs(noise(s.p, 6.5, 6, 2))
            c = lay(c, "ffffff" if state != "dirty" else "d9d4a8", 0.55 * ease(0.035, 0.008, line))
            return c

        m.flat(rounded(0.752, 0.552, 0.088, 5) + at, 0.80, water, mat="gloss")
    if state in ("suds", "dirty"):
        rng = Random(5)
        n = 34 if state == "suds" else 11
        spots = []
        for i in range(n):
            a, q = i * 2.39996, ((i + 0.5) / n) ** 0.5
            x, z = 0.33 * q * sin(a), 0.06 + 0.23 * q * cos(a)
            r = rng.uniform(0.035, 0.075) * (1.15 - 0.4 * q)
            spots.append((x, 0.795 + (0.03 * (1 - q) if state == "suds" else 0), z, r if state == "suds" else r * 0.55))
        foam(m, spots)
        if state == "suds":
            foam(m, [(0.38, TOP, 0.41, 0.032), (0.33, TOP, 0.43, 0.022), (-0.40, TOP, -0.25, 0.028)], 3)
    if state == "dirty":

        def plate(s):
            c = lay(china()(s), "3f6ea3", ease(0.215, 0.222, s.r) * ease(0.245, 0.238, s.r))
            return lay(c, "a5522a", 0.75 * ease(0.2, 0.5, noise(s.p, 11, 4)) * ease(0.2, 0.1, s.r))

        p = m.part()
        p.lathe([(0, 0), (0.15, 0), (0.25, 0.028), (0.253, 0.034), (0.245, 0.036), (0.155, 0.014), (0, 0.012)], 30, plate, mat="gloss")
        for i, (x, tilt, yaw) in enumerate(((-0.13, 62, 80), (-0.03, 58, 86), (0.07, 60, 76), (0.18, 52, 92))):
            m.place(p, (x, 0.79, 0.06 + 0.01 * i), spin(yaw) @ spin(pitch=tilt), 0.9)
    m.slab((0, 0.16, 0.468), (0.85, 0.62, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.70, 0.496), (0.27, 0.70, 0.496))
    # A tea towel over the handle.
    a = np.linspace(-0.105, 0.105, 7)
    fold = [(0.52, 0.545), (0.655, 0.548), (0.708, 0.548), (0.716, 0.552 + 0.004), (0.706, 0.571), (0.62, 0.573), (0.43, 0.571)]
    P = np.array([[(0.14 + x, y, z + 0.004 * sin(x * 42 + y * 9) * (y < 0.68)) for x in a] for y, z in fold])
    m.sheet_of(P, lambda s: lay(cloth("f7efdc", weave=0.6)(s), CHERRY, ease(0.4, 0.5, np.abs(np.remainder(s.x / 0.05, 1) - 0.5) * 2) * 0.8 * (np.abs(s.x - 0.14) > 0.05)))
    m.socket("top", (0, 0.80, 0.06))
    m.socket("basin", (0, 0.585, 0.06))
    return m


def rack_plates(m, n, y=0.0, dirty=False):
    p = m.part()

    def paint(s):
        return lay(china()(s), "3f6ea3", ease(0.205, 0.213, s.r) * ease(0.24, 0.232, s.r))

    p.lathe([(0, 0), (0.14, 0), (0.235, 0.024), (0.24, 0.03), (0.232, 0.032), (0.145, 0.013), (0, 0.011)], 28, paint, mat="gloss")
    for i in range(n):
        m.place(p, (-0.25 + i * 0.1, y + 0.215, 0), spin(90) @ spin(pitch=78))


@entry("cook-dish-rack", "Draining board", (24, 34), scale="life", empty="A ribbed steel drainer with a wooden rack for five plates.", full="Five clean plates left to dry.")
def dish_rack(state):
    m = station()
    carcase(m)

    def ribs(s):
        c = steel("cbd3d5")(s)
        q = np.abs((s.w[:, 0] / 0.05) % 1 - 0.5) * 2
        area = (np.abs(s.w[:, 0]) < 0.42) * (np.abs(s.w[:, 2]) < 0.40) * (s.n[:, 1] > 0.8)
        c = lay(c, "7f8c94", 0.6 * ease(0.7, 0.95, q) * area)
        return lay(c, "ffffff", 0.5 * ease(0.6, 0.45, np.abs(q - 0.35) * 4) * area)

    worktop(m, paint=ribs)
    wood = timber("b97a42", along="x")
    for z in (-0.13, 0.13):
        m.box((0, TOP + 0.03, z), (0.74, 0.03, 0.032), wood, 0.007)
        m.box((0, TOP + 0.15, z), (0.74, 0.026, 0.028), wood, 0.007)
    for x in (-0.352, 0.352):
        for z in (-0.13, 0.13):
            m.box((x, TOP, z), (0.034, 0.2, 0.034), timber("b97a42", along="y"), 0.007)
        m.box((x, TOP + 0.032, 0), (0.028, 0.026, 0.25), timber("b97a42", along="z"), 0.006)
    p = m.part()
    p.tube([(0, 0.045, 0), (0, 0.165, 0)], 0.0085, wood, 7, ends=(False, False), density=0.6)
    for i in range(6):
        for z in (-0.13, 0.13):
            m.place(p, (-0.29 + i * 0.1, TOP, z))
    if state == "full":
        rack_plates(m, 5, TOP + 0.01)
    m.slab((0, 0.16, 0.468), (0.85, 0.62, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.70, 0.496), (0.27, 0.70, 0.496))
    for i in range(5):
        m.socket(f"plate-{i + 1}", (-0.25 + i * 0.1, TOP + 0.225, 0))
    return m


@entry("cook-dishwasher", "Dishwasher", (28, 20), scale="life", closed="A pass-through washer with its steel hood down. The hood lifts in the Open hood clip.", open="Hood up, with a rack ready at 0.92 m.", running="Steam curls from the hood while it runs.")
def dishwasher(state):
    m = station()
    carcase(m)
    worktop(m, 0.9, 0.07)
    m.slab((0, 0.899, 0), (0.80, 0.012, 0.80), steel("9aa6ac"), r=0.05, b=0.004, seg=3, bottom=False, mat="steel")
    crate = enamel("3f8fa0", worn=0.3, chips=0)
    for s in (-1, 1):
        m.box((0, 0.91, s * 0.32), (0.68, 0.06, 0.022), crate, 0.006)
        m.box((s * 0.33, 0.91, 0), (0.022, 0.06, 0.62), crate, 0.006)
    p = m.part()
    p.box((0, 0.914, 0), (0.64, 0.014, 0.016), crate, 0.004)
    q = m.part()
    q.box((0, 0.914, 0), (0.016, 0.014, 0.62), crate, 0.004)
    for i in range(5):
        m.place(p, (0, 0, (i - 2) * 0.11))
        m.place(q, ((i - 2) * 0.115, 0, 0))
    # Two back posts guide the hood.
    for s in (-1, 1):
        m.box((s * 0.40, 0.88, -0.44), (0.07, 1.0, 0.07), steel("b3bdc1"), 0.012, mat="steel", density=0.7)
    m.box((0, 1.84, -0.44), (0.87, 0.07, 0.07), steel("b3bdc1"), 0.012, mat="steel", density=0.7)
    lift = 0.44
    y0 = 0.915 + (lift if state == "open" else 0)
    with m.joint("Hood", (0, y0, 0)):
        ring = lambda i: shrunk(0.90, 0.84, 0.07, 4, i)  # noqa: E731
        inner = ring(0.02)
        rows = [(inner, y0 + 0.36), (inner, y0 + 0.004), (ring(0), y0), (ring(0), y0 + 0.40), (ring(0.02), y0 + 0.445), (ring(0.06), y0 + 0.46)]
        P = np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in rows])
        m.grid(np.concatenate((P, P[:, :1]), 1), steel("d3dadb"), mat="steel", crease=50)
        m.flat(rows[-1][0], rows[-1][1], steel("d3dadb"), mat="steel")
        m.flat(inner, y0 + 0.36, steel("8a979d"), down=True, mat="steel", density=0.5)
        bar_handle(m, (-0.32, y0 + 0.09, 0.42), (0.32, y0 + 0.09, 0.42), 0.06, 0.017, KNOB)
        m.slab((0, y0 + 0.23, 0.415), (0.36, 0.09, 0.014), enamel(TEAL, worn=0.4), r=0.02, b=0.006, seg=3)
        art = Art(0.3, 0.07, 3000)
        for i in range(3):
            x = (i - 1) * 0.085
            art.oval(x, -0.004, 0.017, 0.017, "f3e3c0").poly([(x - 0.013, 0.006), (x, 0.031), (x + 0.013, 0.006)], "f3e3c0")
        m.grid(np.array([[(-0.15, y0 + 0.24, 0.4225), (0.15, y0 + 0.24, 0.4225)], [(-0.15, y0 + 0.31, 0.4225), (0.15, y0 + 0.31, 0.4225)]]), lambda s: art.over(enamel(TEAL, worn=0)(s), s.x, s.y - y0 - 0.275))
    m.slab((0, 0.66, 0.462), (0.86, 0.12, 0.03), steel("c3cccf"), r=0.012, b=0.006, mat="steel")
    knob(m, (-0.27, 0.72, 0.477), 0.036, turn=-60 if state == "running" else 0)
    dial(m, (0.27, 0.72, 0.477), 0.04)
    for i, c in enumerate(("6fae5a", "f2b33a", "e2574c")):
        on = state == "running" and i == 0
        m.lathe([(0.015, 0), (0.014, 0.007), (0, 0.010)], 12, tint(c, 0.25 if on else -0.35), at=((i - 1) * 0.055, 0.72, 0.477), R=spin(pitch=90), mat="glow" if on else "gloss")
    m.slab((0, 0.16, 0.468), (0.85, 0.46, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    m.socket("top", (0, 0.928, 0))
    if state == "closed":
        m.clip("Open hood", {"Hood": {"translation": [(0, 0, 0, 0), (0.15, 0, 0.02, 0), (0.7, 0, lift + 0.012, 0), (0.85, 0, lift, 0)]}})
    if state == "running":
        steam_puffs(m, [(-0.38, 0.95, 0.44), (0.36, 0.95, 0.44), (0.05, 0.95, 0.47)])
    return m


def steam_puffs(m, spots, rise=0.55, period=3.0, name="Steam", size=0.07):
    p = m.part()
    p.lathe(curve([(0, -0.9), (0.7, -0.62), (1, 0), (0.72, 0.64), (0, 0.92)], 1), 10, lambda s: lay(s.fill("ffffff"), "dfe9f2", 0.7 * ease(0.3, -0.8, s.n[:, 1])), crease=88, mat="haze", density=0.4)
    tracks = {}
    for i, (x, y, z) in enumerate(spots):
        for j in range(2):
            label = f"{name} {2 * i + j + 1}"
            with m.joint(label, (x, y, z)):
                m.place(p, (x, y, z), None, size)
                m.place(p, (x + size * 0.7, y + size * 0.3, z), None, size * 0.7)
            keys_t, keys_s = [], []
            for k in range(13):
                t = k / 12
                u = (t + j / 2 + i * 0.17) % 1
                keys_t.append((t * period, 0.05 * sin(u * 5 + i), rise * u, 0.03 * cos(u * 4 + i)))
                v = max(0.001, (0.35 + 1.0 * u) * sin(pi * min(u, 0.999)) ** 0.7)
                keys_s.append((t * period, v, v, v))
            # Hide the jump back to the start while the puff is at nothing.
            tracks[label] = {"translation": keys_t, "scale": keys_s}
    m.clip(name, tracks)


# Cold and dry stores


@entry("cook-fridge", "Fridge", (28, 14), scale="life", closed="A rounded cream fridge with a chrome handle and a few magnets. The door swings in the Open door clip.", open="Door wide open on three shelves. Shelf sockets mark where food goes.")
def fridge(state):
    m = Piece((1024, 1024), ao=0.16, floor=True)
    H, W, D = 1.86, 0.96, 0.80
    shell = enamel("efe0c0", lit="fffaf0", worn=0.5, under="b9a98c", chips=0.2)
    for x in (-0.38, 0.38):
        for z in (-0.33, 0.27):
            m.lathe([(0.03, 0), (0.026, 0.05)], 10, iron(), at=(x, 0, z), density=0.5)
    # Cabinet: outside, a front frame, then the lining.
    y0 = 0.05
    o = rounded(W, D, 0.07, 4) + (0, -0.05)
    keep = o[:, 1] < D / 2 - 0.05 - 0.069
    run = np.vstack(([(W / 2, D / 2 - 0.06)], o[keep], [(-W / 2, D / 2 - 0.06)]))
    m.grid(np.array([np.column_stack((run[:, 0], np.full(len(run), y), run[:, 1])) for y in (y0, H - 0.07)]), shell, crease=50, density=0.7)
    crown = [(shrunk(W, D, 0.07, 4, i, (0, -0.05)), y) for i, y in ((0, H - 0.07), (0.006, H - 0.035), (0.028, H - 0.008), (0.06, H))]
    P = np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in crown])
    m.grid(np.concatenate((P, P[:, :1]), 1), shell, crease=60, density=0.7)
    m.flat(crown[-1][0], H, shell, density=0.7)
    zf = D / 2 - 0.05
    for s in (-1, 1):
        m.box((s * (W / 2 - 0.035), y0, zf - 0.03), (0.07, H - 0.13, 0.05), shell, 0.008)
    m.box((0, y0, zf - 0.03), (W - 0.04, 0.09, 0.05), shell, 0.008)
    m.box((0, H - 0.135, zf - 0.03), (W - 0.04, 0.07, 0.05), shell, 0.008)
    cool = enamel("dfeaec", worn=0, chips=0, lit="f4fbfc")
    m.cavity((0, 0.14, -0.03), (W - 0.14, 1.585, 0.66), cool, density=0.45)
    glass = lambda s: lay(shade(s.fill("a9ccd2"), 0.03 * noise(s.p, 6, 1)), "f2fbfb", 0.8 * ease(0.012, 0.002, s.edge))  # noqa: E731
    for i, y in enumerate((0.44, 0.80, 1.16)):
        m.box((0, y, -0.03), (W - 0.15, 0.022, 0.60), glass, 0.006, density=0.6)
        m.socket(f"shelf-{i + 1}", (0, y + 0.022, 0.02))
    m.box((0, 0.16, 0.0), (W - 0.18, 0.22, 0.56), lambda s: lay(shade(s.fill("cfe3dd"), 0.03 * noise(s.p, 6, 1)), "7fb08a", 0.35 * ease(0.1, 0.6, noise(s.p, 8, 3)) * (s.n[:, 2] > 0.5)), 0.012)
    m.box((0, 0.335, 0.285), (0.24, 0.02, 0.02), steel("e6ecec"), 0.006, mat="steel")
    m.lathe([(0.05, 0), (0.045, 0.03), (0, 0.036)], 14, "fff3c8", at=(0, 1.665, 0.0), R=spin(pitch=180), mat="glow")
    # Two doors on one hinge line at -X.
    hinge = (-W / 2 + 0.03, 0, zf)

    def door(y, h, high):
        m.slab((0, y, zf + 0.045), (W - 0.01, h, 0.085), DOOR, r=0.02, b=0.016, seg=3, soft=2)
        m.box((0, y + 0.03, zf - 0.004), (W - 0.13, h - 0.06, 0.02), "d9e3e4", 0.006, density=0.4)
        x = W / 2 - 0.10
        hy = y + h - 0.40 if not high else y + 0.05
        bar_handle(m, (x, hy, zf + 0.085), (x, hy + (0.32 if not high else 0.24), zf + 0.085), 0.05, 0.0155)

    def fronts():
        with m.joint("Door", (hinge[0], 0.10, hinge[2])):
            door(0.09, 1.16, False)
            for _i, y in enumerate((0.30, 0.62)):
                m.box((0.02, y, zf - 0.055), (W - 0.22, 0.10, 0.10), "e6eff0", 0.012, density=0.5)
            for x, y, c, r in ((-0.20, 1.02, "e2574c", 0.026), (-0.10, 0.96, "f2b33a", 0.022), (-0.24, 0.90, "3f8fb5", 0.022)):
                m.lathe([(r, 0), (r * 0.9, 0.012), (0, 0.014)], 14, enamel(c, worn=0.3, chips=0), at=(x, y, zf + 0.087), R=spin(pitch=90), mat="gloss")
            note = Art(0.15, 0.19, 2200)
            note.rect(0, 0, 0.15, 0.19, "fdf3d2")
            for k in range(5):
                note.line([(-0.05, 0.05 - 0.028 * k), (0.05 - 0.02 * (k % 3), 0.05 - 0.028 * k)], "7a86a8", 0.005)
            m.grid(np.array([[(-0.27, 0.72 + 0.0, zf + 0.0895), (-0.12, 0.72, zf + 0.0895)], [(-0.27, 0.91, zf + 0.0895), (-0.12, 0.91, zf + 0.0895)]]), lambda s: note.over(s.fill("fdf3d2"), s.x + 0.195, s.y - 0.815))
        with m.joint("Freezer door", (hinge[0], 1.27, hinge[2])):
            door(1.265, 0.50, True)
            m.slab((-0.25, 1.62, zf + 0.087), (0.22, 0.045, 0.012), brass(), r=0.02, b=0.005, seg=3, mat="brass")

    if state == "open":
        # Built closed, then swung about the hinge.
        before = len(m.patches)
        fronts()
        for name, deg in (("Door", -108), ("Freezer door", -16)):
            j = m.index(name)
            pivot = m.joints[j][1]
            R = rot(deg, Y)
            for q in m.patches[before:]:
                if q.joint == j:
                    q.W = (q.W - pivot) @ R.T + pivot
                    q.M = R @ q.M
                    if q.frame:
                        a, u, v = q.frame
                        q.frame = R @ (a - pivot) + pivot, R @ u, R @ v
    else:
        fronts()
        ease_keys = lambda d: [(0, 0, 0, 0), (0.15, d * 0.08, 0, 0), (0.6, d * 0.85, 0, 0), (0.85, d * 1.02, 0, 0), (1.0, d, 0, 0)]  # noqa: E731
        m.clip("Open door", {"Door": {"rotation": ease_keys(-108)}})
        m.clip("Open freezer", {"Freezer door": {"rotation": ease_keys(-100)}})
    return m


def fill_crate(m, part, spots, tints=0.08, seed=1):
    rng = Random(seed)
    for x, y, z, R, k in spots:
        m.place(part, (x, y, z), R, k, tint=np.full(3, 255 * (1 - rng.uniform(0, tints))))


def layers(pitch, y, lift, *, n=4, jitter=0.012, seed=1, tilt=16, size=1.0, spinner=True):
    """An outer ring of n by n pieces and a smaller square on top."""
    rng = Random(seed)
    out = []
    for k, m_ in ((0, n), (1, n - 1)):
        for i in range(m_):
            for j in range(m_):
                if k == 0 and 0 < i < m_ - 1 and 0 < j < m_ - 1:
                    continue
                x, z = (i - (m_ - 1) / 2) * pitch, (j - (m_ - 1) / 2) * pitch
                bump = 0.02 * (1 - (abs(x) + abs(z)) / (pitch * n)) if k else 0
                out.append((x + rng.uniform(-jitter, jitter), y + k * lift + bump, z + rng.uniform(-jitter, jitter), spin(rng.uniform(0, 360) if spinner else 0, rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt)), size * rng.uniform(0.95, 1.05)))
    return out


CRATE = dict(
    tomato="Ripe tomatoes.",
    lettuce="Heads of lettuce.",
    onion="Red onions.",
    potato="Brown potatoes.",
    carrot="Carrots with their tops.",
    mushroom="Brown-capped mushrooms.",
    cucumber="Striped cucumbers.",
    pepper="Yellow peppers.",
    lemon="Lemons.",
    apple="Red apples.",
    bun="Sesame buns.",
    cheese="Wedges of waxed cheese.",
    meat="Raw patties on paper.",
    fish="Whole fish on ice.",
    egg="Eggs in straw.",
    flour="Three sacks of flour.",
    avocado="Dark avocados.",
    orange="Bright oranges.",
    bread="Tin loaves.",
    empty="An empty crate.",
)


@entry("cook-crate", "Ingredient crate", (24, 40), scale="life", **{k: v + " Take one from the top at about 0.85 m." if k != "empty" else v + " Fill it with anything about 0.2 m across." for k, v in CRATE.items()})
def crate(kind):
    from cook_produce import (
        carrot_whole,
        lettuce_whole,
        onion_whole,
        potato_whole,
        tomato_whole,
    )

    m = station(ao=0.12)
    wood = timber("c48a50", along="x", seed=3, worn=0.7)
    side = timber("c48a50", along="z", seed=5, worn=0.7)
    band = enamel(TEAL, brush="x", worn=0.8, chips=0.8)
    H = 0.70
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * 0.448, 0, sz * 0.448), (0.075, H + 0.03, 0.075), timber("a86a3a", along="y", seed=2), 0.010)
    p, q, b, c = m.part(), m.part(), m.part(), m.part()
    p.box((0, 0, 0), (0.86, 0.135, 0.026), wood, 0.007)
    q.box((0, 0, 0), (0.026, 0.135, 0.86), side, 0.007)
    b.box((0, 0, 0), (0.86, 0.135, 0.028), band, 0.007)
    c.box((0, 0, 0), (0.028, 0.135, 0.86), enamel(TEAL, brush="z", worn=0.8, chips=0.8), 0.007)
    for i in range(4):
        y = 0.075 + i * 0.158
        for s in (-1, 1):
            m.place(b if i == 2 else p, (0, y, s * 0.462))
            m.place(c if i == 2 else q, (s * 0.462, y, 0))
    m.box((0, 0.05, 0), (0.88, 0.02, 0.88), timber("8a5a34", plank=0.11), 0.004, bottom=False, density=0.4)
    m.socket("top", (0, 0.86 if kind != "empty" else 0.07, 0))
    if kind == "empty":
        return m
    dark = {"fish": "dbe9ee", "egg": "d9b45c", "meat": "f3e7d0"}.get(kind, "4a3222")
    level = 0.60

    def bed(s):
        c_ = shade(s.fill(dark), 0.12 * noise(s.p, 22, 1))
        if kind == "fish":
            c_ = lay(c_, "ffffff", 0.7 * ease(0.1, 0.4, noise(s.p, 34, 3, 1)))
        if kind == "egg":
            c_ = lay(c_, "f3dc94", 0.7 * ease(0.06, 0.02, np.abs(noise(s.p, (16, 16, 40), 4, 1))))
        return c_

    m.box((0, level - 0.02, 0), (0.90, 0.02, 0.90), bed, 0.004, bottom=False, density=0.7)
    g = m.part()
    if kind == "tomato":
        tomato_whole(g, 14, 1, stem=False)
        for i in range(4):
            g.lathe([(0.012, 0), (0.03, 0.004), (0, 0.007)][::-1], 4, "4f7d28", at=(0, 0.15, 0), R=spin(i * 45), crease=80, density=0.5) if i == 0 else None
        fill_crate(m, g, layers(0.212, level, 0.115, size=1.08))
    elif kind == "lettuce":
        lettuce_whole(g, leaves=7, n=8, cols=3)
        fill_crate(m, g, layers(0.29, level - 0.06, 0.12, n=3, seed=2, size=1.02))
    elif kind == "onion":
        onion_whole(g, 13, 1)
        fill_crate(m, g, layers(0.205, level, 0.11, seed=3, tilt=26, size=1.06))
    elif kind == "potato":
        potato_whole(g, "whole", 12, 1)
        fill_crate(m, g, layers(0.205, level - 0.01, 0.1, seed=4, tilt=14, size=1.05))
    elif kind == "mushroom":

        def cap(s):
            c_ = ramp(s.y / 0.19, (0.4, "8d5f3b"), (0.6, "c49460"), (1, "ecd2a8"))
            c_ = lay(c_, "a87749", 0.5 * ease(0.15, 0.75, noise(s.p, (17, 9, 17), 3)))
            return np.where((s.y < 0.075)[:, None], s.fill("e7d6b8"), c_)

        g.lathe([(0.036, 0.0), (0.034, 0.07), (0.088, 0.078), (0.097, 0.1), (0.084, 0.143), (0.046, 0.179), (0, 0.188)], 14, cap)
        fill_crate(m, g, layers(0.2, level - 0.02, 0.1, seed=5, tilt=18, size=1.0))
    elif kind == "bun":
        from cook_bakes import CROWN, crust

        def bake(s):
            c_ = crust(0.15, "f3cf92", "de9240", "b9672b")(s)
            c_ = lay(c_, "7a4418", 0.55 * ease(0.006, 0.002, np.abs(s.y - 0.046)))
            n_ = noise(s.p, 95, 6, 1)
            return lay(c_, "fbeccb", 0.95 * ease(0.62, 0.7, n_) * ease(0.1, 0.12, s.y))

        g.lathe(np.vstack(([(0, 0), (0.12, 0), (0.15, 0.012), (0.153, 0.038), (0.145, 0.046), (0.156, 0.058)], CROWN[8::2] + (0, 0.04))), 18, bake)
        fill_crate(m, g, layers(0.285, level, 0.11, n=3, seed=6, tilt=8, size=0.93))
    elif kind == "carrot":
        carrot_whole(g, 9, 1)
        spots = [((i - 2.5) * 0.145, level + 0.02 + 0.085 * k, 0.14 + 0.02 * ((i * 3 + k) % 3 - 1), spin(90 + 5 * ((i * 5 + k) % 3 - 1)), 1.75) for k, row in enumerate((range(6), range(1, 5))) for i in row]
        fill_crate(m, g, [(x + (0.0 if y < level + 0.06 else 0.01), y, z, R, k) for x, y, z, R, k in spots])
    elif kind == "cucumber":
        from cook_produce import ON_SIDE

        g.lathe(curve([(0, -0.38), (0.05, -0.36), (0.066, -0.2), (0.067, 0.1), (0.055, 0.34), (0, 0.37)], 1), 12, lambda s: lay(shade(s.fill("2f6b2c"), 0.08 * noise(s.p, 20, 1)), "8fbf4e", 0.6 * ease(0.55, 1, np.sin(s.a * 9 + 0.6 * noise(s.p, (6, 2, 6), 2)))), R=ON_SIDE, mat="gloss")
        spots = [(0.01 * ((i * 7) % 3 - 1), level + 0.066 + 0.108 * k, (i - (5 - k) / 2) * 0.142, spin(3 * ((i * 5) % 3 - 1), 40 * i), 1.0) for k in range(2) for i in range(6 - k)]
        fill_crate(m, g, spots)
    elif kind == "pepper":

        def gloss(s):
            c_ = ramp(s.y / 0.19, (0, "c98312"), (0.3, "eba91c"), (0.75, "f7c22e"), (1, "f3b524"))
            c_ = lay(c_, "b97a10", 0.55 * ease(0.86, 1, np.cos(4 * s.a + pi)) * ease(0.02, 0.06, s.y))
            return lay(c_, "7d8f3a", 0.9 * ease(0.022, 0.012, s.r) * (s.y > 0.12))

        g.lathe(curve([(0, 0.012), (0.045, 0.002), (0.08, 0.026), (0.09, 0.09), (0.094, 0.15), (0.07, 0.186), (0.026, 0.174), (0, 0.166)], 1), 16, gloss, mat="gloss", shape=lambda a, r, y: (r * (1 + 0.1 * np.abs(np.cos(2 * a)) ** 0.7 - 0.07), y))
        g.tube([(0, 0.165, 0), (0.006, 0.19, 0), (0.014, 0.215, 0.004)], [0.012, 0.009, 0.012], "6f8f35", 6, steps=1)
        fill_crate(m, g, layers(0.205, level - 0.02, 0.105, seed=7, tilt=34, size=1.04))
    elif kind in ("lemon", "apple", "egg"):
        prof = {
            "lemon": [(0, -0.112), (0.02, -0.092), (0.055, -0.06), (0.066, 0), (0.05, 0.066), (0.018, 0.092), (0, 0.101)],
            "apple": [(0, 0.02), (0.045, 0.002), (0.084, 0.036), (0.098, 0.09), (0.082, 0.15), (0.046, 0.168), (0, 0.138)],
            "egg": [(0, -0.066), (0.034, -0.057), (0.056, -0.01), (0.048, 0.034), (0.022, 0.07), (0, 0.078)],
        }[kind]
        tone_ = {"lemon": ("d99a16", "f2c52a", "fbdb4e"), "apple": ("8f1d22", "cc332c", "e0604a"), "egg": ("a86f48", "d8a274", "f0cba4")}[kind]

        def paint(s):
            c_ = ramp(s.n[:, 1], (-1, tone_[0]), (0, tone_[1]), (1, tone_[2]))
            if kind == "apple":
                c_ = lay(c_, "efc04a", 0.65 * ease(0.62, 1, 0.5 + 0.5 * np.cos(s.a - 0.7) + 0.2 * noise(s.p, 9, 2)))
                c_ = lay(c_, "6b4a2e", ease(0.02, 0.008, s.r) * (s.y > 0.08))
            if kind == "egg":
                c_ = lay(c_, "8a5534", 0.5 * ease(0.42, 0.6, noise(s.p, 105, 3, 1)))
            return shade(c_, 0.04 * noise(s.p, 30, 1))

        up = np.eye(3) if kind == "apple" else spin(roll=-82)
        g.lathe(curve(prof, 1), 14, paint, R=up, at=(0, 0 if kind == "apple" else 0.06, 0), mat="gloss" if kind != "egg" else "satin")
        if kind == "apple":
            g.tube([(0, 0.13, 0), (0.012, 0.19, 0)], [0.0065, 0.0055], "6b4a2e", 5, steps=1)
        fill_crate(m, g, layers({"lemon": 0.2, "apple": 0.21, "egg": 0.172}[kind], level + (0.0 if kind != "egg" else -0.02), {"lemon": 0.1, "apple": 0.115, "egg": 0.07}[kind], n=4 if kind != "egg" else 5, seed=8, tilt=20, size=1.06 if kind != "egg" else 1.3))
    elif kind in ("avocado", "orange"):
        prof = {"avocado": [(0, 0), (0.05, 0.008), (0.071, 0.06), (0.062, 0.115), (0.04, 0.165), (0.02, 0.196), (0, 0.2)], "orange": [(0, 0.003), (0.05, 0.012), (0.084, 0.055), (0.088, 0.098), (0.064, 0.15), (0.022, 0.168), (0, 0.166)]}[kind]
        tone_ = {"avocado": ("22331a", "3f5a2a", "6f8f48"), "orange": ("c05f12", "ec8420", "fba53c")}[kind]

        def rind(s):
            c_ = ramp(s.n[:, 1], (-1, tone_[0]), (0, tone_[1]), (1, tone_[2]))
            c_ = lay(c_, tone_[2], 0.4 * ease(0.35, 0.65, noise(s.p, 46, 5)))
            return lay(c_, "7c8a3c", ease(0.014, 0.010, s.r) * (s.y > 0.1))

        up = np.eye(3) if kind == "orange" else spin(roll=-84)
        g.lathe(curve(prof, 1), 14, rind, R=up, at=(0 if kind == "orange" else -0.1, 0 if kind == "orange" else 0.068, 0), mat="gloss" if kind == "orange" else "satin")
        fill_crate(m, g, layers({"avocado": 0.2, "orange": 0.205}[kind], level, {"avocado": 0.1, "orange": 0.115}[kind], seed=9, tilt=20, size=1.1))
    elif kind == "bread":
        from cook_bakes import bread_loaf

        bread_loaf(g)
        spots = [(-0.29, level, 0.0, spin(2), 1.18), (0.0, level, 0.01, spin(-2), 1.18), (0.29, level, -0.01, spin(1), 1.18), (-0.15, level + 0.245, 0.0, spin(88), 1.12), (0.16, level + 0.245, 0.02, spin(94), 1.12)]
        fill_crate(m, g, [(x, y, z, R, k) for x, y, z, R, k in spots[:3]] + [(0.0, level + 0.262, 0.0, spin(84), 1.18)])
    elif kind == "cheese":
        from cook_meat import cheese as wedge_of

        src = wedge_of("block")
        for q_ in src.patches:
            g.patches.append(q_.moved(np.eye(3), V(0, 0, 0), 0, None))
        spots = [(-0.2, level, -0.2, spin(20), 1.35), (0.2, level, -0.2, spin(-160), 1.35), (-0.2, level, 0.2, spin(200), 1.35), (0.2, level, 0.2, spin(-20), 1.35), (0.0, level + 0.16, 0.0, spin(8), 1.35), (-0.24, level + 0.16, 0.02, spin(100), 1.2)]
        fill_crate(m, g, spots)
    elif kind == "meat":
        from cook_meat import mince

        meat = mince("raw")
        g.lathe([(0, 0), (0.136, 0), (0.157, 0.014), (0.158, 0.03), (0.14, 0.046), (0, 0.047)], 20, meat, mat="satin")
        g.box((0, -0.004, 0), (0.33, 0.004, 0.33), lambda s: shade(s.fill("fbf4e2"), 0.03 * noise(s.p, 9, 1)), 0.0015, density=0.5)
        spots = [(x, level + 0.052 * k, z, spin(12 * ((k * 5 + i) % 5 - 2)), 1.16) for i, (x, z) in enumerate(((-0.215, -0.215), (0.215, -0.215), (-0.215, 0.215), (0.215, 0.215))) for k in range((5, 4, 4, 3)[i])]
        fill_crate(m, g, spots)
    elif kind == "fish":
        from cook_meat import fish as whole_fish

        src = whole_fish("whole")
        for q_ in src.patches:
            g.patches.append(q_.moved(np.eye(3), V(0, 0, 0), 0, None))
        for i, (z, y, yaw) in enumerate(((-0.32, 0.0, 4), (-0.13, 0.0, -5), (0.06, 0.0, 5), (0.26, 0.0, -3), (-0.2, 0.09, 176), (0.02, 0.09, 183), (0.2, 0.09, 174))):
            m.place(g, (0.05 * (1 if i < 4 else -1), level + 0.05 + y, z), spin(yaw) @ spin(pitch=-62), 1.5, tint=np.full(3, 255 * (1 - 0.03 * (i % 3))))
    elif kind == "flour":
        from cook_bakes import flour as sack

        src = sack("sack")
        for q_ in src.patches:
            g.patches.append(q_.moved(np.eye(3), V(0, 0, 0), 0, None))
        for x, z, yaw, k in ((-0.21, -0.17, 12, 1.32), (0.22, -0.16, -14, 1.36), (0.0, 0.2, 4, 1.4)):
            m.place(g, (x, level - 0.04, z), spin(yaw), k)
    return m


# Serving, moving and rubbish


@entry(
    "cook-pass",
    "Serving pass",
    (24, 24),
    scale="life",
    lit="A tiled counter under two warm lamps. Finished plates wait here. The kitchen side is -Z and the customers' side is +Z.",
    unlit="The lamps are off.",
    olive="Olive paint to match the counters, lamps lit.",
    cherry="Cherry red with cream panels, lamps lit.",
    navy="Navy boarding, lamps lit.",
    walnut="Dark walnut slats, lamps lit.",
)
def serving_pass(state):
    m = station(ao=0.16)
    look = "teal" if state in ("lit", "unlit") else state
    f = FINISH[look]
    base(m, look)
    side_panels(m, look, "xXz")
    # The front carries a scalloped cherry and cream valance.
    m.box((0, 0.165, 0.474), (0.70, 0.40, 0.016), f["panel"], 0.007)
    n = 8
    w = 0.98 / n
    for i in range(n):
        x = (i - (n - 1) / 2) * w
        t = np.linspace(0, pi, 7)
        o = np.array([(x - w / 2, 0.0), *[(x - w / 2 * cos(q), 0.07 + 0.045 * sin(q)) for q in t], (x + w / 2, 0.0)])
        with m.at((0, 0.80, 0.478), spin(pitch=90)):
            m.prism(o, [(0, 0), (0.0, 0.008), (0.003, 0.012)], enamel(CHERRY if i % 2 else CREAM, worn=0.4, chips=0.1, brush="y"), bottom=False, density=0.7)
    m.slab((0, TOP - 0.08, 0), (1.0, 0.08, 1.0), timber(OAK, seed=5), r=0.022, b=0.013, soft=2)
    m.slab((0, TOP - 0.004, 0), (0.88, 0.008, 0.88), tiles("efe7d4", "8d8474", 0.11, 2), r=0.012, b=0.003, seg=2, bottom=False, mat="gloss")
    # Brass gantry at the kitchen side.
    b = brass()
    for s in (-1, 1):
        m.lathe([(0.036, 0), (0.034, 0.02), (0.019, 0.03)], 14, b, at=(s * 0.43, TOP, -0.40), mat="brass", density=0.7)
        m.tube([(s * 0.43, TOP + 0.02, -0.40), (s * 0.43, 1.62, -0.40)], 0.0165, b, 10, ends=(False, True), mat="brass", density=0.8)
    m.box((0, 1.60, -0.40), (1.0, 0.045, 0.06), timber("8a5532", seed=6), 0.010)
    m.box((0, 1.40, -0.395), (0.86, 0.03, 0.018), steel("dfe6e6"), 0.005, mat="steel")
    lit = state != "unlit"
    p = m.part()
    p.tube([(0, 0.30, -0.02), (0, 0.29, 0.08), (0, 0.24, 0.19), (0, 0.16, 0.21)], 0.0095, b, 8, mat="brass")
    p.lathe(curve([(0.115, 0), (0.108, 0.03), (0.07, 0.078), (0.032, 0.1), (0.028, 0.135), (0, 0.142)], 2), 24, enamel(CHERRY, worn=0.6, chips=0), at=(0, 0.03, 0.21), mat="gloss")
    p.lathe([(0.0, 0.07), (0.06, 0.06), (0.104, 0.02), (0.113, 0.0), (0.115, 0.0)], 24, lambda s: ramp(s.y / 0.07, (0, "f3d79c"), (1, "fff3cf")) if lit else s.fill("d9c49a"), at=(0, 0.03, 0.21), mat="glow" if lit else "satin", flip=False)
    p.lathe(curve([(0, -0.018), (0.03, -0.008), (0.036, 0.018), (0.02, 0.045)], 2), 14, "fff6d8" if lit else "efe4c8", at=(0, 0.03, 0.21), mat="glow" if lit else "gloss")
    for s in (-1, 1):
        m.place(p, (s * 0.235, 1.325, -0.38))
    # Order tickets on the rail.
    for i, (x, c) in enumerate(((-0.33, "fdf3d2"), (-0.05, "fbf0e0"), (0.1, "fdf3d2"), (0.36, "fbf0e0"))):
        slip = Art(0.09, 0.14, 2200)
        slip.rect(0, 0, 0.09, 0.14, c)
        for k in range(4):
            slip.line([(-0.028, 0.036 - 0.026 * k), (0.028 - 0.014 * ((k + i) % 3), 0.036 - 0.026 * k)], "6b7088", 0.0045)
        slip.rect(0, 0.058, 0.09, 0.02, ("6fae5a", "f2b33a", "6fae5a", "e2574c")[i])
        P = np.array([[(x + u * 0.045, 1.405 - 0.13 * v, -0.384 + 0.012 * v * v) for u in (-1, 0, 1)] for v in (1, 0.5, 0)])
        m.grid(P, lambda s, slip=slip, x=x: slip.over(s.fill("fdf3d2"), s.x - x, s.y - 1.34), mat="leaf")
    m.socket("top", (0, TOP + 0.004, 0.06))
    return m


@entry("cook-bin", "Kitchen bin", (24, 32), scale="life", empty="A teal bin with a fresh bag folded over the rim.", full="Heaped with peelings, a fish bone and crumpled paper.")
def bin_(state):
    m = station(512, ao=0.12)
    R, H = 0.29, 0.72

    def drum(s):
        c = enamel(TEAL, worn=0.5, chips=0.4)(s)
        c = shade(c, 0.07 * np.sin(s.a * 24) * ease(0.1, 0.16, s.y) * ease(0.6, 0.54, s.y))
        return lay(c, "e9dcc0", ease(0.004, 0.002, np.abs(np.abs(s.y - 0.36) - 0.22)))

    m.lathe([(0, 0.012), (0.25, 0.012), (0.262, 0), (0.272, 0.0), (0.276, 0.03), (R * 0.965, H * 0.5), (R, H - 0.03), (R + 0.012, H - 0.02), (R + 0.012, H)], 36, drum, mat="satin")
    bag = lambda s: lay(shade(s.fill("4a4656"), 0.12 * noise(s.w, 14, 1)), "8d889c", 0.55 * ease(0.2, 0.7, noise(s.w, 12, 3)))  # noqa: E731
    ripple = lambda a, r, y: (r * (1 + 0.012 * np.cos(17 * a) * (y < H)), y + 0.008 * np.sin(11 * a) * (y < H - 0.03) * (r > R))  # noqa: E731
    m.lathe([(R + 0.017, H - 0.10), (R + 0.021, H - 0.02), (R + 0.016, H + 0.012), (R - 0.01, H + 0.016), (R - 0.028, H - 0.01), (R - 0.04, H - 0.2), (0.16, H - 0.33), (0, H - 0.36)], 40, bag, shape=ripple, mat="gloss", crease=70)
    for s in (-1, 1):
        m.tube([(s * (R + 0.002), 0.5, -0.05), (s * (R + 0.04), 0.51, -0.03), (s * (R + 0.04), 0.51, 0.03), (s * (R + 0.002), 0.5, 0.05)], 0.011, brass(), 8, mat="brass")
    if state == "full":
        from cook_shapes import leaf, leafy

        m.lathe(curve([(R - 0.03, H - 0.03), (0.2, H + 0.05), (0.1, H + 0.1), (0, H + 0.12)], 2), 24, lambda s: lay(shade(s.fill("6b6470"), 0.14 * noise(s.p, 16, 1)), "a89f9a", 0.5 * ease(0.2, 0.6, noise(s.p, 13, 3))), shape=lambda a, r, y: (r, y + 0.02 * np.sin(3 * a + 20 * r)), mat="matt")
        # Crumpled paper.
        q = m.part()
        q.lathe(curve([(0, -1), (0.7, -0.7), (1, 0), (0.75, 0.65), (0, 1)], 1) * 0.055, 9, lambda s: shade(s.fill("f3ead6"), 0.14 * noise(s.p, 34, 2)), shape=lambda a, r, y: (r * (1 + 0.16 * np.cos(4 * a + y * 40)), y + 0.006 * np.sin(5 * a)), crease=35)
        for x, y, z in ((0.13, 0.085, 0.06), (-0.12, 0.1, -0.05), (0.02, 0.09, -0.15)):
            m.place(q, (x, H + y, z), spin(x * 900, z * 500))
        # A fish skeleton and a banana skin.
        with m.at((-0.02, H + 0.135, 0.06), spin(-24, 0, 8)):
            m.tube([(-0.13, 0, 0), (0, 0.012, 0), (0.12, 0, 0)], 0.0065, "f7f1de", 6)
            for i in range(5):
                x = -0.075 + 0.036 * i
                w = 0.042 - 0.005 * abs(i - 2)
                m.tube([(x - 0.014, 0.004, -w), (x, 0.012, 0), (x - 0.014, 0.004, w)], 0.0046, "f7f1de", 5, steps=2)
            m.prism([(0.11, -0.036), (0.15, -0.028), (0.178, 0.0), (0.15, 0.028), (0.11, 0.036), (0.1, 0.0)], [(0.003, -0.008), (0, -0.004), (0, 0.008), (0.003, 0.012)], lambda s: lay(shade(s.fill("8fb4c4"), 0.06 * noise(s.p, 26, 1)), "1d2430", ease(0.0075, 0.0055, np.hypot(s.x - 0.142, s.z - 0.004))))
            m.prism([(-0.12, 0), (-0.165, 0.036), (-0.155, 0), (-0.165, -0.036)], [(0.002, -0.004), (0.002, 0.004)], "8fb4c4")
        for i in range(4):
            leaf(m, 0.13, 0.042, lambda s: lay(shade(s.fill("f3c832"), 0.06 * noise(s.p, 24, 1)), "8f6a1e", 0.6 * ease(0.5, 0.7, noise(s.p, 40, 3)) + ease(0.11, 0.13, s.z)), curl=0.7, cup=-0.2, tip=0.5, rows=6, cols=2, at=(0.12, H + 0.15, -0.05), R=spin(i * 90 + 30, -18))
        leaf(m, 0.11, 0.08, leafy("4f8a28", "7fb43c", "d3e79a", 0.11, 0.08, 4), curl=0.4, at=(-0.17, H + 0.05, 0.12), R=spin(-60, -10), wave=0.008)
    m.socket("top", (0, H + (0.12 if state == "full" else -0.2), 0))
    return m


def slat(p, long, wide, arrow=True):
    """One belt slat, moving towards +Z, with a chevron."""

    def rubber(s):
        c = shade(s.fill("3d3a47"), 0.05 * noise(s.p, 30, 1))
        if arrow:
            d = np.abs(s.z - (0.022 - np.abs(s.x) * 0.55)) * 0.87
            c = lay(c, "f0b13c", ease(0.011, 0.008, d) * (np.abs(s.x) < 0.085) * (s.n[:, 1] > 0.5))
        return lay(c, "6b6778", 0.7 * ease(0.007, 0.001, s.edge))

    p.box((0, 0, 0), (long, 0.022, wide), rubber, 0.005)


@entry("cook-conveyor", "Conveyor belt", (30, 34), scale="life", moving="Carries plates towards +Z at 0.25 m a second. Loops without a jump.", stopped="The belt at rest.")
def conveyor(state):
    m = station()
    carcase(m, h=0.66)
    st = steel("cbd3d5")
    for s in (-1, 1):
        m.slab((s * 0.45, 0.74, 0), (0.10, 0.175, 1.0), st, r=0.02, b=0.012, seg=2, mat="steel")
        m.box((s * 0.45, 0.905, 0), (0.05, 0.012, 0.9), enamel(CHERRY, worn=0.5, chips=0.2), 0.004)
    m.box((0, 0.74, 0), (0.82, 0.10, 0.96), iron("2b2833"), 0.004, bottom=False, density=0.4)
    for z in (-0.47, 0.47):
        m.tube([(-0.40, 0.862, z), (0.40, 0.862, z)], 0.026, steel("9aa6ac"), 12, ends=(False, False), mat="steel", density=0.6)
    p = m.part()
    slat(p, 0.79, 0.116)
    pitch = 0.125
    with m.joint("Belt", (0, 0.86, 0)):
        for i in range(8):
            m.place(p, (0, 0.866, (i - 4) * pitch))
    m.slab((0, 0.70, 0.475), (0.30, 0.1, 0.02), enamel(TEAL, worn=0.5), r=0.02, b=0.006, seg=3)
    knob(m, (-0.07, 0.75, 0.485), 0.026)
    m.lathe([(0.016, 0), (0.014, 0.008), (0, 0.011)], 12, "7fe08a" if state == "moving" else "8a4a40", at=(0.06, 0.75, 0.485), R=spin(pitch=90), mat="glow" if state == "moving" else "gloss")
    m.socket("top", (0, 0.888, 0))
    m.socket("entry", (0, 0.888, -0.5))
    m.socket("exit", (0, 0.888, 0.5))
    if state == "moving":
        m.clip("Move", {"Belt": {"translation": [(0, 0, 0, 0), (0.5, 0, 0, pitch)]}})
    return m


@entry("cook-conveyor-turn", "Conveyor turn", (24, 44), scale="life", left="Takes plates in from -Z and turns them out at -X.", right="Takes plates in from -Z and turns them out at +X.")
def conveyor_turn(state):
    m = station()
    s = -1 if state == "left" else 1
    carcase(m, h=0.66)
    st = steel("cbd3d5")
    m.box((0, 0.74, 0), (0.94, 0.10, 0.94), iron("2b2833"), 0.004, bottom=False, density=0.4)
    # The belt sweeps a quarter circle about the inside corner.
    cx, cz = s * 0.5, -0.5

    def rail(r0, r1, y0, y1, paint, mat=None, n=12, hollow=False):
        t = np.linspace(0, pi / 2, n + 1)
        prof = [(r0, y0), (r0, y1 - 0.012), (r0 + 0.012, y1), (r1 - 0.012, y1), (r1, y1 - 0.012), (r1, y0)]
        P = np.array([[(cx - s * r * cos(k), y, cz + r * sin(k)) for k in t] for r, y in prof])
        m.grid(P, paint, mat=mat, crease=40, flip=s > 0)
        for k, fl in ((0, True), (pi / 2, False)):
            q = np.array([(cx - s * r * cos(k), y, cz + r * sin(k)) for r, y in prof])
            m.grid(np.array([[q[0], q[1], q[2]], [q[5], q[4], q[3]]]), paint, mat=mat, flip=(fl ^ (s > 0)))

    rail(0.0001, 0.10, 0.74, 0.915, st, "steel")
    rail(0.90, 1.0, 0.74, 0.915, st, "steel")
    # Fill the outside corner of the tile.
    t = np.linspace(0, pi / 2, 13)
    arc = [(cx - s * 0.995 * cos(k), cz + 0.995 * sin(k)) for k in t]
    m.flat(np.array([*arc, (-s * 0.5, 0.5)]), 0.905, st, mat="steel")
    wall = [(-s * 0.5, -0.5), (-s * 0.5, 0.5), (s * 0.5, 0.5)]
    m.grid(np.array([[(x, y, z) for x, z in wall] for y in (0.74, 0.905)]), st, mat="steel", flip=s < 0, crease=20)
    pivot = (cx, 0.86, cz)
    n = 9
    step = pi / 2 / n
    p = m.part()
    r0, r1, g = 0.105, 0.895, 0.006
    half = step / 2
    ring = [(r0 * cos(half) - 0, -r0 * sin(half) + g / 2), (r1 * cos(half), -r1 * sin(half) + g / 2), (r1 * cos(half), r1 * sin(half) - g / 2), (r0 * cos(half), r0 * sin(half) - g / 2)]

    def rubber(q):
        c = shade(q.fill("3d3a47"), 0.05 * noise(q.p, 30, 1))
        u, v = q.p[:, 0] - 0.5, q.p[:, 2]
        d = np.abs(v - (0.022 - np.abs(u) * 0.55)) * 0.87
        c = lay(c, "f0b13c", ease(0.011, 0.008, d) * (np.abs(u) < 0.085) * (q.n[:, 1] > 0.5))
        return lay(c, "6b6778", 0.6 * ease(0.006, 0.001, q.edge))

    p.prism(ring, [(0, 0), (0, 0.018), (0.004, 0.022)], rubber, bottom=False)
    with m.joint("Belt", pivot):
        for i in range(n):
            k = (i + 0.5) * step
            # Local +X points out from the corner, local +Z along the travel.
            out, along = V(-s * cos(k), 0, sin(k)), V(s * sin(k), 0, cos(k))
            m.place(p, V(cx, 0.866, cz), np.column_stack((out, Y, along)))
    m.socket("top", (cx - s * 0.5 * cos(pi / 4), 0.888, cz + 0.5 * sin(pi / 4)))
    m.socket("entry", (0, 0.888, -0.5))
    m.socket("exit", (s * 0.5, 0.888, 0))
    m.clip("Move", {"Belt": {"rotation": [(0, 0, 0, 0), (0.5, -s * -np.degrees(step) * 1.0, 0, 0)]}})
    return m


@entry("cook-prep-counter", "Topping counter", (24, 38), text="Six chilled tubs of toppings behind an oak worktop: tomato sauce, cheese, peppers, olives, onion and lettuce.", scale="life")
def prep_counter():
    m = station(1024, ao=0.12)
    carcase(m)
    y = TOP
    hole, at = (0.88, 0.50), (0, -0.21)
    holed(m, (1.0, 1.0), hole, y, steel("cbd3d5"), at=at, hr=0.03, lip=0.006)
    m.box((0, 0.74, -0.21), (0.90, 0.02, 0.52), iron("4a4654"), 0.004, bottom=False, density=0.3)
    m.slab((0, y - 0.002, 0.28), (0.96, 0.034, 0.38), timber(OAK, plank=0.095, seed=4), r=0.02, b=0.010, seg=2)
    tub = china("f6efe0")
    w, d = 0.27, 0.225
    q = m.part()
    rows = [(shrunk(w, d, 0.03, 3, i), y) for i, y in ((0.012, -0.012), (-0.004, -0.002), (-0.004, 0.006), (0.006, 0.010), (0.012, 0.002), (0.02, -0.05))]
    P = np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in rows])
    q.grid(np.concatenate((P, P[:, :1]), 1), tub, crease=60, mat="gloss")
    fills = [("c93a22", "e8663a"), ("f6cf62", "fdeeb4"), ("e8a81a", "f8d860"), ("2e2433", "6a5a70"), ("e6cdd8", "a2406c"), ("6fa733", "b9dc7a")]
    rng = Random(6)
    for i in range(6):
        x, z = (i % 3 - 1) * 0.292, at[1] + (i // 3 - 0.5) * 0.246
        m.place(q, (x, y, z))
        a, b = fills[i]
        lump = lambda s, a=a, b=b, i=i: lay(shade(s.fill(a), 0.1 * noise(s.p, 26, i)), b, 0.65 * ease(0.1, 0.5, noise(s.p, 34, i + 2)))  # noqa: E731
        u = np.linspace(-1, 1, 6)
        G = np.array([[(x + p * (w / 2 - 0.016), y - 0.012 + 0.022 * (1 - p * p) * (1 - r * r) + 0.004 * sin(9 * p + i) * cos(7 * r), z + r * (d / 2 - 0.016)) for p in u] for r in u])
        m.grid(G, lump, flip=True, crease=80, mat="gloss" if i in (0, 3) else "satin")
        if i == 0:
            continue
        g = m.part()
        if i == 1:
            g.tube([(-0.022, 0, 0), (0, 0.004, 0.004), (0.022, 0, 0)], 0.0046, "fbdc80", 4, steps=1, ends=(False, False))
        elif i == 3:
            g.lathe([(0.0095, 0), (0.021, 0), (0.021, 0.009), (0.0095, 0.009), (0.0095, 0)], 10, lambda s: ramp(s.r / 0.021, (0.45, "7d6a70"), (0.7, "4e4150"), (1, "2a2130")), crease=40, density=0.7)
        elif i == 5:
            g.sheet_of(np.array([[(0.03 * t, 0.008 * sin(3 * t + k), 0.016 * (k - 0.5)) for t in np.linspace(-1, 1, 4)] for k in range(2)]), lambda s: ramp(s.u, (0, "d3e79a"), (1, "7fb53b")))
        else:
            chunk(g, (0.036, 0.014, 0.03), a, b, b=0.004)
        for k in range(12):
            u_, v_ = rng.uniform(-0.8, 0.8), rng.uniform(-0.75, 0.75)
            m.place(g, (x + u_ * (w / 2 - 0.03), y + 0.012 * (1 - u_ * u_) * (1 - v_ * v_) - 0.002, z + v_ * (d / 2 - 0.03)), spin(rng.uniform(0, 360), rng.uniform(-24, 24), rng.uniform(-24, 24)))
        m.socket(f"tub-{i + 1}", (x, y, z))
    m.slab((0, 0.16, 0.468), (0.85, 0.62, 0.03), DOOR, r=0.012, b=0.009, seg=2)
    bar_handle(m, (-0.27, 0.70, 0.496), (0.27, 0.70, 0.496))
    m.slab((0, 0.24, 0.484), (0.26, 0.16, 0.012), iron("4a4654"), r=0.03, b=0.005, seg=3)
    for k in range(4):
        m.box((0, 0.265 + 0.032 * k, 0.488), (0.2, 0.012, 0.014), steel("9aa6ac"), 0.003, mat="steel", density=0.5)
    m.socket("top", (0, y + 0.032, 0.28))
    return m


@entry("cook-extractor", "Extractor hood", (28, -8), text="A steel hood with a brass rail, for the wall above a hob or grill. The back is at z = -0.5 and the lower edge at Y = 0. Hang it at about 1.75 m.", scale="life")
def extractor():
    m = station(512, floor=False, ao=0.14)
    o = lambda w, d, z=0.0: rounded(w, d, 0.03, 2) + (0, z)  # noqa: E731
    skin_ = steel("c9d1d3")
    rows = [(o(0.90, 0.74, -0.08), 0.16), (o(0.95, 0.80, -0.08), 0.006), (o(0.98, 0.84, -0.08), 0.0), (o(0.98, 0.84, -0.08), 0.13), (o(0.95, 0.81, -0.095), 0.15), (o(0.44, 0.36, -0.32), 0.52), (o(0.42, 0.34, -0.33), 0.55), (o(0.42, 0.34, -0.33), 1.0)]
    P = np.array([np.column_stack((g[:, 0], np.full(len(g), v), g[:, 1])) for g, v in rows])
    m.grid(np.concatenate((P, P[:, :1]), 1), skin_, mat="steel", crease=40)
    m.flat(rows[-1][0], 1.0, skin_, mat="steel", density=0.3)

    def mesh_(s):
        c = steel("8a979d")(s)
        return lay(c, "3a3640", 0.6 * ease(0.5, 0.8, np.maximum(np.abs(np.sin(s.x * 120)), np.abs(np.sin(s.z * 120)))))

    m.flat(o(0.90, 0.74, -0.08), 0.10, mesh_, down=True, mat="steel")
    for s in (-1, 1):
        m.lathe([(0.05, 0), (0.045, 0.012), (0, 0.016)], 16, "fff3cf", at=(s * 0.25, 0.10, 0.08), R=spin(pitch=180), mat="glow")
        m.tube([(s * 0.42, 0.065, 0.33), (s * 0.42, 0.065, 0.385)], 0.0075, brass(), 7, mat="brass", density=0.6)
    m.tube([(-0.45, 0.065, 0.385), (0.45, 0.065, 0.385)], 0.0125, brass(), 10, mat="brass")
    m.box((0, 0.135, -0.09), (0.985, 0.02, 0.845), brass(), 0.006, mat="brass", density=0.6)
    for i in range(5):
        m.lathe([(0.011, 0), (0.008, 0.006), (0, 0.008)], 8, brass(), at=((i - 2) * 0.2, 0.08, 0.34), R=spin(pitch=90), mat="brass", density=0.5)
    return m


@entry("cook-wall-shelf", "Kitchen shelf", (22, 10), scale="life", stocked="Two oak boards with jars, bowls and a stack of plates. The back is at z = 0.", empty="The same shelf with nothing on it. Boards are at 0.03 m and 0.45 m.")
def wall_shelf(state):
    m = station(512, floor=False, ao=0.1)
    wood = timber(OAK, seed=3)
    for y in (0.0, 0.42):
        m.box((0, y, 0.13), (0.98, 0.034, 0.26), wood, 0.009)
    for s in (-1, 1):
        for y in (0.0, 0.42):
            m.tube([(s * 0.36, y - 0.12, 0.012), (s * 0.36, y - 0.03, 0.05), (s * 0.36, y - 0.008, 0.2)], [0.011, 0.011, 0.009], iron(lit="8d8798"), 7)
        m.box((s * 0.36, -0.14, 0.006), (0.032, 0.62, 0.012), iron(lit="8d8798"), 0.004)
    m.socket("top", (0, 0.034, 0.13))
    m.socket("upper", (0, 0.454, 0.13))
    if state == "empty":
        return m

    def jar(fill, lid, r=0.062, h=0.17):
        q = m.part()

        def paint(s):
            c = lay(shade(s.fill(fill[0]), 0.1 * noise(s.p, 40, 1)), fill[1], 0.6 * ease(0.1, 0.5, noise(s.p, 46, 3)))
            c = lay(c, "dfe9e4", ease(h * 0.76, h * 0.8, s.y))
            return lay(c, "ffffff", 0.55 * ease(0.93, 0.99, np.cos(s.a + 0.7)))

        q.lathe(curve([(0, 0), (r * 0.9, 0.001), (r, 0.012), (r, h * 0.7), (r * 0.86, h * 0.88), (r * 0.8, h)], 2), 16, paint, mat="gloss")
        q.lathe([(r * 0.92, h - 0.006), (r * 0.95, h + 0.02), (r * 0.8, h + 0.03), (0, h + 0.032)], 16, lid, mat="satin")
        return q

    cork, tin = timber("c99a62"), brass()
    a, b, c = jar(("d9a03f", "f6d890"), cork), jar(("8a3a22", "c96a3c"), tin, 0.055, 0.15), jar(("5d7a34", "9cb85c"), cork, 0.05, 0.13)
    m.place(a, (-0.38, 0.034, 0.13))
    m.place(b, (-0.24, 0.034, 0.12))
    m.place(c, (-0.12, 0.034, 0.14))
    m.place(c, (0.40, 0.454, 0.12), tint="ffd0b0")
    m.place(a, (0.26, 0.454, 0.13), tint="ffe0d0")
    plate = m.part()
    plate.lathe([(0, 0), (0.07, 0), (0.115, 0.012), (0.117, 0.016), (0.11, 0.017), (0, 0.008)], 22, lambda s: lay(china()(s), "3f6ea3", ease(0.1, 0.104, s.r)), mat="gloss")
    for i in range(6):
        m.place(plate, (0.2, 0.034 + 0.0125 * i, 0.13), spin(i * 40))
    bowl = m.part()
    bowl.lathe(curve([(0, 0.0), (0.04, 0.0), (0.045, 0.01), (0.085, 0.05), (0.095, 0.075), (0.088, 0.075), (0.05, 0.02), (0, 0.014)], 2), 20, lambda s: lay(china("f6e6c8")(s), TEAL, ease(0.058, 0.062, s.y) * (s.r > 0.07)), mat="gloss")
    for i in range(3):
        m.place(bowl, (-0.3, 0.454 + 0.024 * i, 0.13))
    m.lathe(curve([(0, 0), (0.05, 0.001), (0.062, 0.03), (0.056, 0.09), (0.036, 0.12), (0.042, 0.145)], 2), 18, enamel(CHERRY, worn=0.3, chips=0), at=(-0.05, 0.454, 0.13), mat="gloss")
    from cook_shapes import leaf, leafy

    for i in range(9):
        leaf(m, 0.13, 0.036, leafy("3f6a22", "6f9f3a", "b3d472", 0.13, 0.036, 5), curl=0.5 + 0.1 * (i % 3), at=(-0.05, 0.585, 0.13), R=spin(i * 40, -52 + 9 * (i % 3)), rows=5, cols=2)
    return m


__all__ = ["BRASS", "IRON", "TEAL", "X", "carcase", "cloth", "disc", "pull", "rgb", "timber", "unit", "wave"]

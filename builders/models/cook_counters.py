"""Worktops on 1 m tiles. Every top is level at 0.9 m and meets its neighbours edge to edge.

Fronts face +Z. All four sides are finished, so a run can turn a corner or stand alone.
"""

from cook import entry
from cook_paint import (
    BRASS,
    CHERRY,
    CREAM,
    INK,
    NAVY,
    OAK,
    TEAL,
    TOP,
    WALNUT,
    brass,
    enamel,
    iron,
    steel,
    timber,
    tint,
)
from handpaint import Piece, ease, lay, noise, np, rgb, shade, spin

BODY = 0.72


def marble(seed=0):
    """Pale stone with a few drifting veins."""

    def paint(s):
        c = shade(s.fill("e3dac8"), 0.05 * noise(s.w, 5, seed))
        warp = noise(s.w, 3.2, seed + 1, 3)
        for k, (f, w, tone, a) in enumerate(((2.3, 0.06, "8f918f", 0.7), (4.1, 0.035, "b08f66", 0.6))):
            v = np.abs(np.sin((s.w[:, 0] * 0.8 + s.w[:, 2] * 0.6 + 0.16 * warp) * f * 3.1 + k * 2))
            c = lay(c, tone, a * ease(w * 3, 0, v) * ease(-0.6, 0.5, noise(s.w, 4, seed + 3 + k)))
        return lay(c, "fffdf6", 0.7 * ease(0.012, 0.001, s.edge))

    return paint


def tiles(tone="e9e2d0", grout="8d8474", size=0.125, seed=0, vary=0.06, lit="fffaf0", gap=0.005):
    """Square glazed tiles. The grid starts at the centre of the piece."""

    def paint(s):
        up = np.abs(s.n[:, 1]) > 0.7
        side = np.abs(s.n[:, 0]) > 0.7
        a = np.where(side, s.p[:, 2], s.p[:, 0]) / size
        b = np.where(up, s.p[:, 2], s.p[:, 1]) / size
        i, j = np.floor(a), np.floor(b)
        k = np.sin(i * 12.99 + j * 78.23 + seed) * 43758.5
        k = k - np.floor(k)
        c = shade(s.fill(tone), vary * (k - 0.5) * 2)
        d = np.minimum(np.minimum(a - i, i + 1 - a), np.minimum(b - j, j + 1 - b)) * size
        c = lay(c, lit, 0.55 * ease(0.011, 0.006, d))
        return lay(c, grout, 0.85 * ease(gap, gap * 0.45, d))

    return paint


def ribbed(tone="c6ced0"):
    """The grooved chrome trim of a diner counter."""
    base = steel(tone)

    def paint(s):
        g = np.sin(s.p[:, 1] * 2 * np.pi / 0.0165)
        return shade(base(s), 0.17 * g * (np.abs(s.n[:, 1]) < 0.7))

    return paint


def boards(tone, width=0.09, seed=0, worn=0.5):
    """Upright painted boarding with a groove at each joint."""
    base = enamel(tone, seed=seed, worn=worn)

    def paint(s):
        a = np.where(np.abs(s.n[:, 0]) > 0.7, s.w[:, 2], s.w[:, 0]) / width
        d = np.abs(a - np.round(a)) * width
        c = shade(base(s), 0.07 * np.sin(np.floor(a + 0.5) * 7.7 + seed))
        c = lay(c, tint(tone, -0.5), 0.75 * ease(0.004, 0.0012, d))
        return lay(c, tint(tone, 0.35), 0.3 * ease(0.010, 0.005, d) * ease(0.0035, 0.005, d))

    return paint


def slats(tone=WALNUT, seed=0):
    base = timber(tone, along="y", plank=0.055, seed=seed, worn=0.4)
    return lambda s: base(s)


# body, raised panel, top, plinth, handle, top thickness and corner radius
FINISH = {
    "teal": dict(body=enamel(TEAL), panel=enamel("2a7f77", seed=3), top=timber(OAK, plank=0.125, seed=2), kick=INK, pull="knob"),
    "olive": dict(body=enamel("6d7a3c", seed=1), panel=enamel("7f8d48", seed=4), top=marble(), kick="4a3a2c", pull="cup"),
    "cherry": dict(body=enamel(CHERRY, seed=2, under="f0d9b8"), panel=enamel(CREAM, seed=5, lit="fffaf0", under="b7323a"), top=steel("d3dadb"), kick="2a2a30", pull="bar", trim=ribbed()),
    "navy": dict(body=boards(NAVY, seed=3), panel=boards("2f5673", seed=6), top=tiles(), kick="1d2a36", pull="cup", trim=timber(OAK, seed=4)),
    "walnut": dict(body=slats("6b3d2a", 1), panel=slats("7d4a32", 2), top=timber("3b2c2b", plank=0.25, seed=7, grain=0.6, lit="6d5650"), kick="1f1a1c", pull="ring"),
}
LOOKS = dict(
    teal="Teal paint, a planked oak top and brass knobs.",
    olive="Olive paint, a veined marble top and brass cup handles.",
    cherry="Cherry red with cream panels, a steel top and grooved chrome trim.",
    navy="Navy boarding under a white tiled top with an oak lip.",
    walnut="Dark walnut slats, a near-black timber top and iron rings.",
)


def pull(m, kind, at, wide=0.16):
    """A handle on a face that looks towards +Z."""
    x, y, z = at
    if kind == "knob":
        m.lathe([(0, 0), (0.013, 0), (0.010, 0.014), (0.021, 0.022), (0.026, 0.034), (0.020, 0.046), (0, 0.050)], 12, brass(), at=at, R=spin(pitch=90), mat="brass", density=1.4)
    elif kind == "cup":

        def dome(a, r, h):
            return r * np.sin(a) * 1.75, np.maximum(r * np.cos(a), -0.004), h

        with m.at(at):
            m.lathe([(0.040, 0), (0.039, 0.014), (0.030, 0.030), (0.014, 0.038), (0, 0.039)], 16, brass(), R=spin(pitch=90) @ spin(yaw=180), shape=dome, mat="brass", density=1.4)
    elif kind == "bar":
        for s in (-1, 1):
            m.lathe([(0.010, 0), (0.009, 0.030)], 8, steel(), at=(x + s * wide * 0.38, y, z), R=spin(pitch=90), mat="steel")
        m.tube([(x - wide / 2, y, z + 0.034), (x + wide / 2, y, z + 0.034)], 0.011, steel("dfe6e6"), 10, mat="steel", density=1.3)
    else:
        m.lathe([(0, 0), (0.016, 0), (0.014, 0.012), (0, 0.014)], 10, iron(), at=(x, y + 0.02, z), R=spin(pitch=90))
        a = np.linspace(0, 2 * np.pi, 15)[:-1]
        m.tube([(x + 0.030 * np.sin(t), y - 0.008 + 0.030 * np.cos(t), z + 0.013) for t in a], 0.0055, iron(lit="8d8798"), 6, closed=True)


def base(m, look, *, back=True, height=BODY, mask=None):
    """Plinth and carcase. The front face is at z = 0.47."""
    f = FINISH[look]
    m.box((0, 0, 0), (0.9, 0.105, 0.84), enamel(f["kick"], worn=0.25, chips=0), 0.004, bottom=False, top=False, density=0.5)
    m.box((0, 0.1, 0), (0.976, height, 0.94), f["body"], 0.012, top=False)


def side_panels(m, look, faces="xXz", inner=True):
    """A framed panel on each plain side."""
    f = FINISH[look]
    p = m.part()
    if f.get("trim") is None or look == "cherry":
        p.box((0, 0.165, 0), (0.70, 0.575, 0.016), f["panel"], 0.007, bottom=True)
    if not p.patches:
        return
    for k, (yaw, d) in dict(x=(-90, 0.488), X=(90, 0.488), z=(180, 0.47), Z=(0, 0.47)).items():
        if k in faces:
            R = spin(yaw)
            m.place(p, R @ np.array([0, 0, d + 0.004]), R)


def top(m, look, y=TOP, hole=None):
    f = FINISH[look]
    if f.get("trim"):
        m.slab((0, y - 0.085, 0), (0.996, 0.075, 0.996), f["trim"], r=0.02, b=0.006, seg=2, top=False)
        m.slab((0, y - 0.012, 0), (0.984 if look == "navy" else 1.0, 0.012, 0.984 if look == "navy" else 1.0), f["top"], r=0.016, b=0.004, seg=2, bottom=False, mat="steel" if look == "cherry" else "gloss")
    else:
        m.slab((0, y - 0.08, 0), (1.0, 0.08, 1.0), f["top"], r=0.022, b=0.013, soft=2, mat="gloss" if look == "olive" else "satin")
    m.socket("top", (0, y, 0))


def finishes(fmt):
    return {k: fmt.format(v) for k, v in LOOKS.items()}


@entry("cook-counter", "Kitchen counter", (28, 26), scale="life", **finishes("{} Two doors face +Z. One 1 m tile, 0.9 m high."))
def counter(look):
    f = FINISH[look]
    m = Piece(1024, ao=0.13, floor=True)
    base(m, look)
    for s in (-1, 1):
        m.box((s * 0.233, 0.15, 0.473), (0.424, 0.612, 0.030), f["body"], 0.009, density=1.15)
        m.box((s * 0.233, 0.218, 0.489), (0.296, 0.476, 0.018), f["panel"], 0.010, density=1.15)
        pull(m, f["pull"], (s * (0.058 if f["pull"] == "knob" else 0.233), dict(knob=0.64, cup=0.735, bar=0.727, ring=0.62)[f["pull"]], 0.488 if f["pull"] != "ring" else 0.507), 0.2)
    side_panels(m, look)
    top(m, look)
    return m


@entry("cook-drawer-counter", "Drawer counter", (28, 26), scale="life", **finishes("{} Three deep drawers face +Z."))
def drawers(look):
    f = FINISH[look]
    m = Piece(1024, ao=0.13, floor=True)
    base(m, look)
    for y, h in ((0.148, 0.262), (0.420, 0.196), (0.626, 0.140)):
        m.box((0, y, 0.473), (0.894, h, 0.030), f["body"], 0.009, density=1.15)
        m.box((0, y + 0.036, 0.489), (0.80, h - 0.072, 0.018), f["panel"], 0.009, density=1.15)
        for s in (-1, 1) if f["pull"] == "knob" else (0,):
            pull(m, f["pull"], (s * 0.22, y + h / 2 + (0.012 if f["pull"] in ("cup", "ring") else 0), 0.505), 0.26)
    side_panels(m, look)
    top(m, look)
    return m


@entry("cook-corner-counter", "Plain counter block", (36, 27), scale="life", **finishes("{} Plain panels on all four sides, for corners and islands."))
def corner(look):
    m = Piece(1024, ao=0.13, floor=True)
    base(m, look)
    side_panels(m, look, "xXzZ")
    top(m, look)
    return m


@entry("cook-shelf-counter", "Open shelf counter", (24, 20), scale="life", **finishes("{} Open from the front, with one shelf at 0.46 m."))
def shelf(look):
    f = FINISH[look]
    m = Piece(1024, ao=0.2, floor=True)
    m.box((0, 0, 0), (0.9, 0.105, 0.84), enamel(f["kick"], worn=0.25, chips=0), 0.004, bottom=False, top=False, density=0.5)
    inside = timber(OAK if look != "walnut" else "5a3626", along="x", plank=0.16, seed=9)
    for s in (-1, 1):
        m.box((s * 0.463, 0.1, 0), (0.05, BODY, 0.94), f["body"], 0.009)
    m.box((0, 0.1, -0.45), (0.89, BODY, 0.036), f["body"], 0.004)
    m.box((0, 0.1, 0.012), (0.88, 0.036, 0.90), inside, 0.006)
    m.box((0, 0.44, 0.0), (0.88, 0.036, 0.86), inside, 0.008)
    m.box((0, 0.755, 0.44), (0.88, 0.065, 0.05), f["body"], 0.008)
    side_panels(m, look)
    top(m, look)
    m.socket("shelf", (0, 0.476, 0))
    m.socket("floor-shelf", (0, 0.136, 0))
    return m


__all__ = ["BODY", "BRASS", "FINISH", "base", "boards", "marble", "pull", "rgb", "ribbed", "side_panels", "tiles", "top"]

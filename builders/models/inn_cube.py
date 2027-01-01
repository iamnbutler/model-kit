"""A jelly cube out for dinner. It is a cube with two eyes, and you can see right into it."""

from io import BytesIO

from handpaint import V, X, Y, cos, ease, lay, noise, np, pi, sin, tau
from inn_acts import HOP, LAND, bump, hop, patience, ring, squash, through, write
from inn_eyes import drowsy, eye, full, glad, heavy, lidded
from inn_motion import shut, thud
from inn_shapes import SEAT, Patron, carried, coat, smooth_normals
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

MINT, PALE, EDGE, CORE, EYE = "74d495", "b4f2bd", "dcfbd2", "4fb07c", "14201a"
# Half the cube, its middle, and how round its edges are. The chair and the plate leave less depth than width.
HALF, MID, SOFT = V(0.335, 0.325, 0.238), V(0, SEAT + 0.326, 0.018), 0.082
# What shows inside it is a second skin that faces inwards.
THICK = 0.011
INNER = HALF - THICK
# The eyes are on its top, near the front edge, so all four sides of a table see them and which way it faces.
LOOK, WINK = V(0.128, MID[1] + HALF[1], MID[2] + 0.092), V(0.043, 0.062)
# Points along a face on each axis, and round half of an edge.
WAY, BEND = (15, 11, 9), 3


# The cube


def sides(n, bend):
    """Points along one edge of the cube, from -1 to 1: a flat run with a rounding at each end. Gives (place, tilt)."""
    turn = np.linspace(0, pi / 4, bend + 1)[1:]
    return [(-1.0, -t) for t in turn[::-1]] + [(v, 0.0) for v in np.linspace(-1, 1, n)] + [(1.0, t) for t in turn]


def swelling(u, v):
    """How far a face bulges, so that nothing is dead flat."""
    return 0.008 * (1 - u * u) * (1 - v * v)


def face(axis, sign, half=HALF, soft=SOFT):
    """One face of a soft cube, as a grid that meets the others along the middle of each rounded edge."""
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    across, along = (sides(WAY[k], BEND) for k in (i, j))
    P = np.zeros((len(along), len(across), 3))
    for r, (v, b) in enumerate(along):
        for c, (u, a) in enumerate(across):
            out, core = np.zeros(3), np.zeros(3)
            out[axis], out[i], out[j] = sign, np.tan(a), np.tan(b)
            core[axis], core[i], core[j] = sign * (half[axis] - soft + swelling(u, v)), u * (half[i] - soft), v * (half[j] - soft)
            P[r, c] = core + out / np.linalg.norm(out) * soft
    return P + MID


# The heap it melts into


def table(*rows):
    q, out, high = np.array(rows).T
    return PchipInterpolator(q, out), PchipInterpolator(q, high)


# How far out and how high the skin lies, from the crown at 0, down a slope that flares into a fat lip, to the middle of
# the base at 1. The front drops steeply below the brow, and the slope behind is gentler.
AHEAD = table(
    (0.00, 0.00, 0.312),
    (0.08, 0.15, 0.318),
    (0.16, 0.30, 0.318),
    (0.24, 0.43, 0.303),
    (0.30, 0.505, 0.268),
    (0.38, 0.575, 0.198),
    (0.46, 0.70, 0.136),
    (0.56, 0.905, 0.077),
    (0.63, 0.97, 0.032),
    (0.69, 1.00, -0.012),
    (0.75, 0.985, -0.050),
    (0.81, 0.92, -0.074),
    (0.87, 0.81, -0.070),
    (0.93, 0.66, -0.020),
    (1.00, 0.00, 0.000),
)
ACROSS = table(
    (0.00, 0.00, 0.312),
    (0.08, 0.14, 0.317),
    (0.16, 0.28, 0.313),
    (0.24, 0.41, 0.288),
    (0.32, 0.53, 0.240),
    (0.40, 0.64, 0.184),
    (0.48, 0.745, 0.130),
    (0.56, 0.845, 0.086),
    (0.63, 0.915, 0.050),
    (0.69, 0.98, 0.008),
    (0.75, 1.00, -0.038),
    (0.81, 0.96, -0.076),
    (0.87, 0.86, -0.084),
    (0.93, 0.70, -0.036),
    (1.00, 0.00, 0.000),
)
HEAP = V(0, SEAT, 0.014)
# Fat drips, one for each upright edge of the cube: which way it hangs, in degrees from the front, how far and how wide.
DRIPS = ((-114, 0.150, 10.5), (-64, 0.080, 9.5), (86, 0.135, 10.5), (130, 0.080, 9))


def beside(turn, at, wide):
    """1 at the middle of a drip and 0 away from it."""
    d = (np.degrees(turn) - at + 180) % 360 - 180
    return np.exp(-(np.abs(d / wide) ** 3.4))


def heap(turn, q):
    """A point on the skin of the heap at a bearing and a place from the crown to the base."""
    # The front is broad and steep.
    face = np.cos(turn) > 0
    side = 1 - ease(np.where(face, 0.0, 0.15), np.where(face, 0.45, 0.85), np.abs(np.cos(turn)))
    out, high = (a(q) * (1 - side) + b(q) * side for a, b in zip(AHEAD, ACROSS))
    square = 2.3 + 1.1 * ease(0.0, 0.5, np.cos(turn))
    far = 1 / (np.abs(np.sin(turn) / 0.440) ** square + np.abs(np.cos(turn) / np.where(face, 0.258, 0.234)) ** square) ** (1 / square)
    lip, sunk = ease(0.50, 0.70, q) * ease(1.0, 0.90, q), ease(0.58, 0.76, q) * ease(1.0, 0.91, q)
    drip = sum(beside(turn, at, wide) * long for at, long, wide in DRIPS)
    # Each one starts as a soft ridge up the slope and ends in a round drop.
    ridge = sum(beside(turn, at, 1.5 * wide) * long for at, long, wide in DRIPS) * ease(0.30, 0.55, q) * ease(0.95, 0.70, q)
    out = out * (1 + 0.35 * lip * drip + 0.30 * ridge + 0.030 * lip * np.sin(2 * turn + 0.4))
    high = high - sunk * drip + 0.020 * lip + 0.10 * ridge
    # The crown lies further back, and the whole of it has slumped to one side.
    up = ease(0.62, 0.0, q)
    x, z = far * out * np.sin(turn) - 0.018 * up, HEAP[2] + far * out * np.cos(turn) - 0.030 * up
    # Two soft shoulders with a dip between them, one higher than the other.
    top = ease(0.50, 0.12, q)
    high = high + top * (0.032 * np.exp(-(((x + 0.120) / 0.090) ** 2)) + 0.014 * np.exp(-(((x - 0.120) / 0.085) ** 2)) - 0.020 * np.exp(-(((x - 0.015) / 0.060) ** 2)))
    return np.stack((x, HEAP[1] + high, z), -1)


def under(turn, q, deep):
    """A point the same way round the heap, but some way below its skin."""
    e = 1e-3
    a, b = heap(turn + e, q) - heap(turn - e, q), heap(turn, np.minimum(q + e, 1)) - heap(turn, np.maximum(q - e, 0))
    at, n = heap(turn, q), np.cross(b, a)
    size = np.linalg.norm(n, axis=-1, keepdims=True)
    n = np.where(size > 1e-10, n / np.maximum(size, 1e-10), Y)
    return at - deep * n * np.sign((n * (at - HEAP - V(0, 0.10, 0))).sum(-1, keepdims=True))


# From the cube to the heap


def round_it(p, half=HALF):
    """The bearing of a point of the cube, and its place from the middle of the top at 0 to the middle of the floor at 1."""
    x, y, z = np.clip((p - MID) / half, -1.02, 1.02).T
    a, b = x * np.sqrt(np.maximum(1 - z * z / 2, 0)), z * np.sqrt(np.maximum(1 - x * x / 2, 0))
    r = np.minimum(np.hypot(a, b), 1.0)
    return np.arctan2(a, b), np.arctan2(r * np.sqrt(1 - y * y / 2), y * np.sqrt(1 - r * r / 2)) / pi


def dealt(cards, line, marks):
    """Deal rows of points along a line so that none has far to go or much to turn. marks pairs the cards that are fixed with their places."""
    t = np.linspace(line[0], line[1], 2001)
    p = line[2](t)
    step = np.diff(p, axis=0)
    long = np.linalg.norm(step, axis=1)
    bend = np.degrees(np.arccos(np.clip((step[1:] * step[:-1]).sum(1) / np.maximum(long[1:] * long[:-1], 1e-12), -1, 1)))
    cost = np.r_[0, np.cumsum(long / 0.060 + np.r_[bend, 0] / 13)]
    out = np.zeros(len(cards))
    for (i, a), (j, b) in zip(marks, marks[1:]):
        c = np.interp((a, b), t, cost)
        out[i : j + 1] = np.interp(np.linspace(*c, j - i + 1), cost, t)
    return PchipInterpolator(cards, out)


def drawn_in(row, at, *close):
    """An edge of the cube and the rows on both sides of it, close together, which thins the bright band that lies there."""
    return [(row, at)] + [(row + s * k, at + s * d) for k, d in enumerate(close, 1) for s in (-1, 1)]


def middles(P):
    """The middle row and the middle column of a grid."""
    return P[len(P) // 2], P[:, P.shape[1] // 2]


def slope(q):
    """The front of the heap and its side at once, to tell how much either of them turns."""
    return (heap(0 * q, q) + heap(0 * q + pi / 2, q)[:, [2, 1, 0]] * 0.7) / 1.2


def _deal():
    """How the rows and columns of the cube lie on the heap. Each upright edge runs down into a drip, and the edge round the top lies along its brow."""
    # The columns of a side face run up it, and those of the front run across.
    ring = [middles(face(axis, sign))[0 if axis == 2 else 1] for axis, sign in ((2, 1), (0, 1), (2, -1), (0, -1))]
    turns = np.unique(np.round(np.concatenate([round_it(P)[0] for P in ring]), 7))
    n, wide = len(turns), np.r_[turns - tau, turns, turns + tau]
    row = lambda a: n + int(np.argmin(np.abs(turns - np.radians(a))))  # noqa: E731
    # The middle of each face stays about where it was, and the edges between them go to the drips.
    held = [q for a, (at, *_) in zip((-133, -47, 47, 133), DRIPS) for q in drawn_in(row(a), at, 1.1, 3.6)] + [(row(a), at) for a, at in ((-90, -89), (0, 9), (90, 108), (179.9, 188))]
    marks = sorted((i + n * k, np.radians(at) + tau * k) for k in (-1, 0, 1) for i, at in held)
    low = dealt(wide, (-3 * pi, 3 * pi, lambda t: heap(t, 0 * t + 0.70)), marks)
    top, front, base = (round_it(P)[1] for P in (middles(face(1, 1))[0], middles(face(2, 1))[1], middles(face(1, -1))[0]))
    rows = np.unique(np.round(np.r_[top, front, base], 7))
    at = [int(np.argmin(np.abs(rows - q))) for q in (0, 0.242, 0.758, 1)]
    down = dealt(rows, (0, 1, slope), sorted([(at[0], 0), *drawn_in(at[1], 0.305, 0.008, 0.028), *drawn_in(at[2], 0.735, 0.012, 0.040), (at[3], 1)]))
    return low, down


LOW, DOWN = _deal()
# Near the crown the front is only a little broader than it was.
_a = np.radians((-227, -133, -47, 47, 133, 227))
CROWN = PchipInterpolator(_a, np.radians((-232, -128, -59, 59, 128, 232)) + 0 * _a)


def place(p, half=HALF):
    """Where a point of the cube lies on the heap: its bearing, and its place from the crown to the base."""
    turn, q = round_it(p, half)
    q = np.clip(DOWN(np.clip(q, 0, 1)), 0, 1)
    k = ease(0.20, 0.56, q)
    return CROWN(turn) * (1 - k) + LOW(turn) * k, q


def early(p):
    """How far the cube has gone at the point where its corners give way. The corners go first, and one of them before the others."""
    x, _, z = np.clip((p - MID) / HALF, -1, 1).T
    corner = np.minimum((x * z) ** 2 / 0.72, 1)
    return (0.32 + corner * (0.32 + 0.14 * ease(-0.3, 0.3, x) * ease(-0.3, 0.3, z)))[:, None]


# Shapes for the skin and what shows inside it


def sag(p):
    """Melt the cube into a low heavy heap."""
    return heap(*place(p))


def give(p):
    return p + early(p) * (sag(p) - p)


def stretch(p):
    """The top runs ahead of the base, and narrows as it goes."""
    x, y, z = p.T
    ahead, up = ease(-HALF[2], HALF[2], z - MID[2]), np.clip((y - SEAT) / (2 * HALF[1]), 0, 1)
    thin = 1 - 0.27 * up**1.2 * (0.55 + 0.45 * ahead) + 0.05 * np.sin(pi * up)
    return np.column_stack((x * thin, y + 0.045 * up * ahead - 0.030 * up * (1 - ahead), z + 0.27 * ahead * up**2 - 0.015 * (1 - ahead) * (1 - up)))


def curl(p):
    """How far a point lies to the front, and into the hollow below the lip that leans over a plate."""
    ahead, up = ease(-HALF[2], HALF[2], p[:, 2] - MID[2]), np.clip((p[:, 1] - SEAT) / (2 * HALF[1]), 0, 1)
    return ahead, up, np.sin(pi * up) ** 1.5


def reach(p):
    """Stretch from a chair over a table. The front stays behind its edge, and only the top reaches over the plate."""
    q, (ahead, up, hollow) = stretch(p), curl(p)
    q[:, 2] += ahead * (0.27 * (up**6 - up**2) - 0.022 * hollow) + 0.015 * (1 - ahead) * (1 - up)
    return q


SKIN = [face(axis, sign) for axis in range(3) for sign in (1, -1)]
# The walls and the ceiling show inside. The heart hides the floor.
WALLS = (0, 1, 2, 4, 5)


def quads(rows, columns):
    """The triangles of a grid."""
    a = np.arange(rows * columns).reshape(rows, columns)
    a, b, c, d = (q.ravel() for q in (a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]))
    return np.vstack((np.column_stack((a, b, c)), np.column_stack((a, c, d))))


def few(n):
    """All of the points round the edges, and one in three or four between them."""
    a, b = BEND, n - 1 - BEND
    return np.r_[:a, np.rint(np.linspace(a, b, round((b - a) / 3.5) + 1)).astype(int), b + 1 : n]


def lining(shape):
    """The walls once a shape has set in, a little way inside the skin."""
    p, at = np.concatenate([P.reshape(-1, 3) for P in SKIN]), np.cumsum([0, *[P[..., 0].size for P in SKIN]])
    f = np.vstack([quads(*P.shape[:2])[:, :: -1 if k % 2 else 1] + at[k] for k, P in enumerate(SKIN)])
    q = shape(p)
    if shape is sag:
        # The heart covers all but the back edge of them, so everywhere else they draw well back from it.
        turn, down = place(p)
        q = under(turn, down, (0.028 + 0.050 * np.maximum(ease(0.29, 0.16, down), ease(0.38, 0.50, down)) + 0.030 * ease(0.1, 0.6, np.cos(turn)))[:, None])
    else:
        # They have few points, and would cut across the hollow in front.
        ahead, _, hollow = curl(p)
        q = q - smooth_normals(p, q, f) * (THICK + 0.016 * ahead * hollow * (shape is reach))[:, None]
    return [q[at[k] : at[k + 1]].reshape(SKIN[k].shape)[np.ix_(few(len(SKIN[k])), few(SKIN[k].shape[1]))] for k in WALLS]


# While it eats, the jelly over the dinner clears. The top has a clear window in it, and this veil fills that until it
# sinks below the dinner.
VEIL = SKIN[2][np.ix_(*(np.rint(np.linspace(BEND - 1, n - BEND, k)).astype(int) for n, k in zip(SKIN[2].shape, (8, 6))))] - V(0, 0.0015, 0)


def parted(p):
    """The veil sinks and spreads, and nothing else moves."""
    mine = cKDTree(VEIL.reshape(-1, 3)).query(p)[0] < 2e-5
    return np.where(mine[:, None], (p - MID) * (1.15, 1, 1.27) + MID - V(0, 0.30, 0), p)


# The deeper heart of it lies on the floor of the cube, and swells up under the skin as that sinks.
# Its rim goes just through the walls, so that the two never share a line.
HEARTH = MID + (face(1, -1, INNER, SOFT - THICK) - MID) * (1.012, 1, 1.012) + V(0, 0.008, 0)


def _rings():
    P = middles(face(1, -1, INNER, SOFT - THICK))[1]
    r = np.hypot(*disc(P[len(P) // 2 :]).T)
    return dealt(r, (0, 0.77, slope), [(0, 0), (len(r) - 1, 0.77)])


def disc(p):
    """A point of the floor as a point of a round one."""
    x, _, z = np.clip((p - MID) / INNER, -1.02, 1.02).T
    return np.column_stack((x * np.sqrt(np.maximum(1 - z * z / 2, 0)), z * np.sqrt(np.maximum(1 - x * x / 2, 0))))


RINGS = _rings()


def spot(p):
    a, b = disc(p).T
    turn, q = np.arctan2(a, b), np.clip(RINGS(np.minimum(np.hypot(a, b), RINGS.x[-1])), 0, 0.78)
    k = ease(0.20, 0.56, q)
    return CROWN(turn) * (1 - k) + LOW(turn) * k, q


def swell(p):
    turn, q = spot(p)
    # It has fewer points than the skin, so it keeps further below where the skin dips.
    return under(turn, q, (0.017 - 0.006 * ease(0.55, 0.68, q))[:, None])


def risen(p):
    """The heart when the corners have just gone. Its rim keeps up with the foot of the walls."""
    rim = ease(0.70, 0.98, np.hypot(*disc(p).T))[:, None]
    return p + np.minimum(early(p), 0.42) * (swell(p) - p) + rim * ((p - MID) * (0.014, 0, 0.018) + V(0, 0.012, 0))


# The eyes


def on_top(s, P, wide=1.0):
    """An eye laid out on the top of the cube."""
    x, z = s * LOOK[0] + WINK[0] * wide * P[..., 0], LOOK[2] - WINK[1] * P[..., 1]
    return np.stack((x, LOOK[1] + swelling((z - MID[2]) / (HALF[2] - SOFT), x / (HALF[0] - SOFT)) + P[..., 2], z), -1)


def laid(s, P, ride, slant=0.0, wide=1.0, tall=1.0, lift=1.0):
    """An eye of its own size on the top of the cube once a shape has set in, over the skin that was below it."""
    at = LOOK * (s, 1, 1)
    top = lambda x, z: ride(np.column_stack((x, LOOK[1] + swelling((z - MID[2]) / (HALF[2] - SOFT), x / (HALF[0] - SOFT)), z)))  # noqa: E731
    x, z, e = np.full(P[..., 0].size, at[0]), np.full(P[..., 0].size, at[2]), 1e-3
    mid = top(x[:1], z[:1])[0]
    right, front = (top(x[:1] + e, z[:1]) - top(x[:1] - e, z[:1]))[0], (top(x[:1], z[:1] + e) - top(x[:1], z[:1] - e))[0]
    up = np.cross(front, right)
    up /= np.linalg.norm(up)
    right = X - up * up[0]
    right /= np.linalg.norm(right)
    back = np.cross(up, right)
    a, b, c, t = wide * WINK[0] * P[..., 0].ravel(), tall * WINK[1] * P[..., 1].ravel(), cos(slant), s * sin(slant)
    want = np.column_stack((a * c - b * t, a * t + b * c))
    flat = np.stack((right, back), 1)
    for _ in range(40):
        miss = np.clip(want - (top(x, z) - mid) @ flat, -0.012, 0.012)
        Jx, Jz = (top(x + e, z) - top(x - e, z)) @ flat / (2 * e), (top(x, z + e) - top(x, z - e)) @ flat / (2 * e)
        det = Jx[:, 0] * Jz[:, 1] - Jx[:, 1] * Jz[:, 0]
        x, z = x + (miss[:, 0] * Jz[:, 1] - miss[:, 1] * Jz[:, 0]) / det, z + (miss[:, 1] * Jx[:, 0] - miss[:, 0] * Jx[:, 1]) / det
    return (top(x, z) + lift * P[..., 2:].reshape(-1, 1) * up).reshape(P.shape)


# Finish


def edges(p):
    """How far a point lies from the nearest edge of the cube, and from the nearest corner."""
    d = np.sort(HALF - np.abs(p - MID), axis=1)
    return d[:, 1], np.hypot(d[:, 1], d[:, 2])


# Long level strokes on every face.
ALONG = (0.10, 0.55, 0.60)


def glow(s):
    """A pale band along every edge, laid on with a soft brush."""
    near, corner = edges(s.w)
    near = near + 0.0028 * noise(s.w, 9, 4, 2)
    return np.maximum(ease(0.056, 0.034, near), 0.9 * ease(0.125, 0.055, corner))


def skin(s):
    near, corner = edges(s.w)
    c = coat(MINT, 3, 0.06, along=ALONG)(s)
    c = lay(c, PALE, 0.42 * ease(0.17, 0.045, near + 0.020 * noise(s.w, 6, 9, 2)))
    c = lay(c, PALE, 0.70 * ease(0.45, 0.93, s.n[:, 1]))
    return lay(lay(c, EDGE, glow(s)), "f4ffec", 0.45 * ease(0.110, 0.050, corner))


def clear(s):
    return s.fill("ffffff") * (0.40 + 0.16 * ease(0.19, 0.05, edges(s.w)[0]) + 0.40 * glow(s))[:, None]


skin.solid = clear


def top(s):
    return skin(s)


def veil(s):
    return skin(s)


def open_top(s):
    """How solid the top is without its veil."""
    a, (x, _, z) = clear(s), np.abs(s.w - MID).T / (np.abs(VEIL - MID).reshape(-1, 3).max(0) + V(1e-9, 1, 1e-9))[:, None]
    return a + ease(1.0, 0.66, (x**4 + z**4) ** 0.25)[:, None] * (np.minimum(a, 255 * 0.08) - a)


def veiled(s):
    """What the veil adds, so that the two together are as solid as the rest of the skin."""
    return 255 - 255 * (255 - clear(s)) / (255 - open_top(s))


top.solid, veil.solid = open_top, veiled


def inside(s):
    return lay(coat(CORE, 8, 0.06, along=ALONG)(s), MINT, 0.45 * ease(0.5, 1.0, s.n[:, 1]))


class Jelly(Patron):
    """A patron whose glassy parts are clearer in some places than others."""

    def bake(self, corners):
        got = super().bake(corners)
        colour, paints = self.pixels, [q.paint for q in self.patches]
        for q in self.patches:
            q.paint = getattr(q.paint, "solid", "ffffff")
        super().bake(corners)
        self.solid, self.pixels = self.pixels.convert("L"), colour
        for q, paint in zip(self.patches, paints):
            q.paint = paint
        return got

    def arrays(self):
        """Glass is drawn in the order of its triangles. The lowest come first, so nothing shows through what hangs over it."""
        fresh = self.kept is None
        got = super().arrays()
        for key, (p, *rest, f) in got.items():
            if fresh and key[1] == "glass":
                got[key] = p, *rest, f[np.argsort(p[f][:, :, 1].mean(1), kind="stable")]
        return got

    def image_bytes(self):
        im, out = self.pixels.convert("RGBA"), BytesIO()
        im.putalpha(self.solid)
        im.save(out, "PNG", optimize=True)
        return "image/png", out.getvalue()


# Motion

HAPPY = {"melt": {}, "move": V(0, 0, 0), "turn": V(0, 0, 0), "size": V(1, 1, 1), "sway": V(0, 0, 0), "shut": 0.0, "look": V(0, 0, 0), "dinner": V(0, 0, 0), "bite": 1.0}
SLACK = {**HAPPY, "melt": {"Give": 1.0}}
CROSS = {**HAPPY, "melt": {"Sag": 1.0}}
STAND = {**HAPPY, "move": V(0, -SEAT, 0)}


# How each eye lies on the skin of each shape. On the heap its lid slants in towards the other.
RIDE = {"": on_top, "Give": lambda s, P: laid(s, P, give, 0.08, 1.07, 1.0, 1.2), "Sag": lambda s, P: laid(s, P, sag, 0.20, 1.18, 0.95, 1.3), "Stretch": lambda s, P: laid(s, P, stretch, 0.0, 1.0, 1.12)}


def posed(p):
    # A blink lies on the skin as well, so it has a shape of its own for each stage of the melting.
    melt = dict(p["melt"])
    set_in = {k: melt.get(k, 0.0) for k in ("Give", "Sag")}
    melt |= {f"Blink {k}".strip(): p["shut"] * v for k, v in {"": 1 - sum(set_in.values()), **set_in}.items()}
    return {
        "Body": {"translation": p["move"], "rotation": tuple(p["turn"]), "scale": p["size"]},
        "Sway": {"rotation": tuple(p["sway"])},
        "Eyes": {"translation": p["look"]},
        "Dinner": {"translation": p["dinner"], "rotation": (p.get("spin", 0.0), 0, 0), "scale": V(1, 1, 1) * p["bite"]},
        "melt": melt,
    }


def wobble(p, t, long, wide=1.0):
    """The base rocks a little from side to side, and the top is always late."""
    q = tau * t / long
    return {**p, "move": p["move"] + V(0.011 * wide * sin(q), 0, 0), "sway": p["sway"] + V(2.2 * sin(q - 0.7), 1.3 * sin(2 * q - 0.4), 3.6 * wide * sin(q - 1.2)), "size": squash(0.016 * sin(2 * q + 0.5)), "shut": shut(t, 1.30, 1.56)}


def rally(p, t):
    """It pulls itself together and trembles with the effort. Then its corners give way again."""
    hold, hit = ease(0.10, 0.50, t) * ease(1.42, 1.15, t), ring(t, 1.50, 3.0, 5.0)
    k = float(through(t, (0, 1.0), (0.48, 0.36, "spring"), (1.16, 0.42, "even"), (1.50, 1.10, "fall"), (1.76, 0.95), (2.05, 1.02), (2.40, 1.0), (3.20, 1.0)))
    return {**p, "melt": {"Give": k}, "size": squash(0.045 * hold - 0.055 * hit), "sway": V(0, -2.5 * hold - 2 * hit, hold * 1.1 * sin(tau * 7.5 * t) + 4.5 * hit), "look": V(0.013, 0.003, 0) * bump(t, 2.10, 0.95), "shut": shut(t, 2.12, 3.02)}


def simmer(p, t):
    """It heaves itself up and drops, twice, like someone drumming on the table. Then a long sigh."""
    lands = 0.46, 0.94
    hit, sigh = sum(ring(t, at, 3.2, 6.5) for at in lands), bump(t, 1.70, 1.10)
    up = sum(thud(t, at - 0.36, 0.36) for at in lands)
    return {**p, "melt": {"Sag": min(1.0, 1 - 0.27 * up + 0.05 * hit)}, "look": V(0, 0.005 * up + 0.004 * sigh, 0), "size": squash(0.03 * up - 0.085 * hit + 0.085 * sigh), "sway": V(0, 3.0 * hit - 3 * sigh, 2.5 * up - 2.5 * hit), "shut": 0.75 * bump(t, 1.85, 0.95)}


def slump(t):
    """It pulls itself up once more. Then its corners go all at once, and the heap wobbles."""
    shaken = ring(t, 0.32, 2.6, 6.0) * ease(0.74, 0.56, t)
    p = through(t, (0, SLACK), (0.12, {**HAPPY, "melt": {"Give": 0.72}, "size": squash(0.07)}), (0.32, {**HAPPY, "melt": {"Sag": 1.0}, "size": squash(-0.03)}, "fall"), (0.74, CROSS))
    return {**p, "size": p["size"] * squash(-0.11 * shaken), "sway": V(0, 3.5 * shaken, -3.5 * shaken)}


def squeeze(k):
    """Shorter and wider, but hardly any deeper, since the jelly shows whatever goes into it and the chair's back is close behind."""
    x, y, z = squash(k)
    return V(x, y, 1 + 0.2 * (z - 1))


def jump(t, rest, high=0.10, lean=0.0):
    """A crouch, a leap, and a landing that goes on wobbling."""
    hit = ring(t, 0.50, 3.2, 5.0) * ease(1.10, 0.85, t)
    k = lambda u, size, y=0.0, way="soft": (u, {**rest, "size": squeeze(size), "move": rest["move"] + V(0, y, 0), "melt": {"Smile": 1.0}}, way)  # noqa: E731
    p = through(t, (0, rest), k(0.13, -0.14), k(0.31, 0.13, high, "spring"), k(0.50, -0.02, 0, "fall"), k(0.86, 0), (1.10, rest))
    return {**p, "size": p["size"] * squeeze(-0.15 * hit), "sway": V(0, 2.5 * hit, lean * (ring(t, 0.22, 1.7, 2.6) if t < 1.05 else 0) * ease(1.1, 0.8, t))}


# The middle of a dish on its plate, and where it floats, both from the middle of the cube.
SERVED, AFLOAT = V(0, 0.768, 0.51) - MID, V(0, 0.100, 0)


def eat(t):
    """Lean over the plate, take the dinner in, spring back a touch bigger, and dissolve it."""
    ready = {**HAPPY, "sway": V(0, -2.5, 0), "size": squeeze(-0.07), "dinner": SERVED}
    over = {**HAPPY, "melt": {"Stretch": 1.0}, "sway": V(0, 21, 0), "size": squeeze(0.02), "dinner": SERVED}
    back = {**HAPPY, "melt": {"Smile": 1.0}, "sway": V(0, -3, 0), "size": V(1.06, 1.06, 1.01), "dinner": AFLOAT}
    full = {**back, "sway": V(0, 0, 0)}
    p = through(t, (0, {**HAPPY, "dinner": SERVED}), (0.26, ready), (0.46, over, "fall"), (0.62, {**over, "sway": V(0, 23, 0), "dinner": SERVED + V(0, 0.045, 0)}), (0.90, back), (1.10, full), (2.30, full), (2.80, HAPPY))
    gulps = 1.22, 1.60, 1.98
    hit = 1.3 * ring(t, 0.90, 3.0, 5.5) + sum(ring(t, at, 3.0, 8.0) for at in gulps)
    # Dinner bobs and turns slowly, and every gulp leaves less of it.
    left = float(through(t, (0, 1.0), (0.62, 1.0), (0.90, 0.95), (1.20, 0.95), (1.34, 0.70), (1.58, 0.70), (1.72, 0.42), (1.96, 0.42), (2.12, 0.001), (2.80, 0.001)))
    inside = ease(0.80, 1.05, t) * ease(2.3, 2.1, t)
    # The jelly in front of it is clearest at first, and closes over as the dinner goes. The veil stops above the plate
    # until the top is clear of the table.
    seen = float(through(t, (0, 0.0), (0.40, 0.0), (0.54, 0.40), (0.62, 0.42), (0.82, 1.0), (1.22, 1.0), (2.12, 0.0), (2.80, 0.0)))
    return {**p, "melt": {**p["melt"], "Clear": seen}, "size": p["size"] * squeeze(-0.055 * hit), "sway": p["sway"] + V(0, 1.5 * hit, 0), "dinner": p["dinner"] + V(0, 0.022 * inside * sin(5.2 * (t - 0.9)), 0), "spin": 210 * ease(0.70, 2.20, t), "bite": left}


# One loop of the walk takes this long and covers this far.
STEP, STRIDE = 0.5, 0.60


def slide(t):
    """The top runs ahead while the base stays put. Then the back catches up all at once, and the cube shivers."""
    u = t / STEP % 1
    base, lead = ease(0.36, 0.86, u) - u, ease(0.0, 0.42, u) * ease(0.80, 0.46, u)
    wave = lambda v: ring(v, 0.78, 2.2, 5.0) * ease(1.78, 1.4, v)  # noqa: E731
    hit = wave(u) + wave(u + 1)
    return {**STAND, "melt": {"Stretch": 0.85 * lead}, "move": STAND["move"] + V(0, 0, STRIDE * base), "size": squash(0.045 * lead - 0.085 * hit), "sway": V(0, 9.5 * lead - 5.0 * hit, 0)}


def seat(t, side, up):
    """Up onto the chair from beside it, or down again. side is 1 to come from the guest's left."""
    p = hop(t, side, up)
    crouch, air, hit = p.pop("crouch"), p.pop("air"), p.pop("hit")
    # On the seat it goes straight on to wobble.
    on = ease(LAND, HOP, t) if up else 0.0
    return {**HAPPY, **p, "size": squash(-0.17 * crouch + 0.15 * air - 0.20 * hit), "sway": V(0, 3.0 * hit, -side * (5 * air - 3.5 * hit)) + on * wobble(HAPPY, 0, LOOP)["sway"], "melt": {"Smile": 1.0 * air}}


# One length for the three loops, so the game can blend along them as patience runs out.
LOOP = 3.2
SEATED = {
    "Wait": (LOOP, lambda t: wobble(HAPPY, t, LOOP)),
    "Fidget": (LOOP, lambda t: rally(SLACK, t)),
    "Drop": (0.74, slump),
    "Grumble": (LOOP, lambda t: simmer(CROSS, t)),
    "Patience": patience(HAPPY, SLACK, CROSS),
    "Served": (1.1, lambda t: jump(t, HAPPY)),
    "Eat": (2.8, eat),
}
STANDING = {
    "Walk": (STEP, slide),
    "Idle": (LOOP, lambda t: wobble(STAND, t, LOOP, 1.3)),
    **{f"Hop {way} {name}": (HOP, lambda t, side=side, up=way == "up": seat(t, side, up)) for way in ("up", "down") for name, side in (("left", 1), ("right", -1))},
}


STATES = {"seated": ("happy", SEATED), "standing": ("standing", STANDING)}


# The whole guest


def melting(shape):
    """One move for the skin and for the walls inside it."""
    now, then = (np.concatenate([P.reshape(-1, 3) for P in lining(f)]) for f in (lambda p: p, shape))
    tree = cKDTree(now)

    def move(p):
        far, i = tree.query(p)
        return np.where((far < 2e-5)[:, None], then[i], shape(p))

    return move


def cube(state="seated"):
    # Only the seated one has a table in front of it.
    ahead = reach if state == "seated" else stretch
    m = Jelly((768, 512), ao=0, rough={"glass": 0.38, "glass-alpha": 1.0, "matt": 0.9})
    m.steady = False
    up = lambda k: np.column_stack((1 - k, k))  # noqa: E731
    with m.joint("Body", (0, SEAT, 0)):
        with m.joint("Skin", (0, SEAT, 0)):
            for k, P in enumerate(SKIN):
                m.grid(P, top if k == 2 else skin, mat="glass", flip=k % 2 == 1, density=0.4 if k == 3 else 0.8)
            m.grid(VEIL, veil, mat="glass", density=0.4)
            # The far walls, seen through the near ones.
            for k, P in zip(WALLS, lining(lambda p: p)):
                m.grid(P, inside, flip=k % 2 == 0, density=0.35, crease=180)
        with m.joint("Core", (0, SEAT, 0)):
            m.grid(HEARTH, inside, density=0.4, crease=180)
        with m.joint("Sway", (0, SEAT, 0)), m.joint("Eyes", (0, *LOOK[1:])):
            for s in (-1, 1):
                m.grid(on_top(s, eye(full)), EYE, density=0.4)
        with m.joint("Dinner", MID):
            m.socket("food", MID)
        m.socket("bubble", (0, SEAT + 0.92, 0))
    m.bends = {
        "Skin": ("Jelly", ["Body", "Sway"], lambda p: up(np.clip((p[:, 1] - SEAT) / (2 * HALF[1]), 0, 1) ** 1.5)),
        # The heart hardly sways, or its floor would tip into the chair.
        "Core": ("Heart", ["Body", "Sway"], lambda p: up(0.15 * ease(0.73, 0.36, spot(p)[1]))),
    }
    # The eyes keep to the skin below them.
    look = lambda how, on="": {s: RIDE[on](s, eye(how)) for s in (-1, 1)}  # noqa: E731
    open_ = look(full)
    ride = lambda then, was=open_: carried([(open_[s], open_[s] + then[s] - was[s]) for s in (-1, 1)])  # noqa: E731
    half, lids = look(drowsy, "Give"), look(heavy, "Sag")
    m.melts = {
        "Skin": {"Give": melting(give), "Sag": melting(sag), "Stretch": melting(ahead), "Clear": parted},
        "Core": {"Give": risen, "Sag": swell, "Stretch": ahead},
        "Eyes": {"Give": ride(half), "Sag": ride(lids), "Stretch": ride(look(full, "Stretch")), "Smile": ride({s: on_top(s, eye(glad), 1.15) for s in (-1, 1)}), "Blink": ride(look(lidded)), "Blink Give": ride(look(lidded, "Give"), half), "Blink Sag": ride(look(lidded, "Sag"), lids)},
    }
    m.moods = {"happy": posed(HAPPY), "cross": posed(CROSS), "standing": posed(STAND)}
    write(m, {name: (long, lambda t, pose=pose: posed(pose(t)), *keyed) for name, (long, pose, *keyed) in STATES[state][1].items()})
    return m


__all__ = ["cube"]

"""A bedsheet with an appetite. It is plump while it's happy, and the air goes out of it as it waits."""

from functools import lru_cache

from handpaint import V, cos, ease, lay, noise, np, pi, shade, sin, spin, tau
from inn_acts import BESIDE, bump, patience, ring, squash, through, write
from inn_eyes import eye, full, glad, heavy, lidded
from inn_motion import shut
from inn_shapes import SEAT, Patron, carried, coat, tint
from scipy.interpolate import CubicSpline, PchipInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter1d

# Cooler and a little darker than the plates, so the two stand apart.
WHITE, PALE, SHADE, RED, EYE = "dce5f4", "f7faff", "9fb0dc", "d8322c", "17161a"


def curves(rows, along=None):
    """Smooth curves through the columns of a table, from its first row at 0 to its last at 1."""
    t = np.array(rows, float)
    k = np.r_[0, np.cumsum(np.hypot(np.diff(t[:, 0]), np.diff(t[:, 3])))] if along is None else t[:, along]
    return [PchipInterpolator(k / k[-1], t[:, i]) for i in range(t.shape[1]) if i != along], (k / k[-1], t)


# The bell from its crown to its hem: half its width, how far it reaches in front and behind, its height and the depth of its folds.
# The head leans back, so the face looks up at a high camera, but not so far that its eyes show from behind.
(WIDE, FRONT, REAR, HIGH, FOLD), (_k, _bell) = curves([
    (0.000, -0.024, -0.024, 1.205, 0.000), (0.076, 0.056, -0.092, 1.198, 0.000), (0.138, 0.112, -0.138, 1.175, 0.000), (0.187, 0.150, -0.172, 1.137, 0.000), (0.221, 0.175, -0.196, 1.087, 0.000),
    (0.241, 0.191, -0.210, 1.031, 0.000), (0.249, 0.201, -0.214, 0.973, 0.000), (0.244, 0.202, -0.206, 0.922, 0.000), (0.232, 0.193, -0.190, 0.870, 0.003), (0.240, 0.195, -0.187, 0.805, 0.012),
    (0.268, 0.206, -0.192, 0.722, 0.022), (0.304, 0.222, -0.199, 0.632, 0.031), (0.338, 0.238, -0.204, 0.550, 0.038), (0.362, 0.249, -0.206, 0.482, 0.042), (0.370, 0.253, -0.206, 0.436, 0.043), (0.362, 0.248, -0.203, 0.398, 0.043),
])  # fmt: skip
PLACE = PchipInterpolator(_bell[::-1, 3], _k[::-1])
# The scallops: one in front, then one every 46 degrees to each side, and none behind, where the cloth hangs straight down into the seat.
FOLDS = np.radians([0, 47, 93, 135])
_phase = PchipInterpolator(np.r_[-pi, -FOLDS[:0:-1], FOLDS, pi], pi * np.r_[-7, -6, -4, -2, 0, 2, 4, 6, 7])


def wrap(turn):
    return (turn + pi) % tau - pi


def crease(turn):
    """Soft folds: 1 on the crest of each scallop and -1 between them."""
    return np.cos(_phase(wrap(turn)))


def behind(turn):
    return ease(-0.72, -0.95, np.cos(turn))


def corner(turn, at, wide):
    """1 in the direction of a scallop on either side, with a round top."""
    return np.exp(-(np.abs((np.abs(wrap(turn)) - at) / wide) ** 2.7))


def bell(turn, k, out=0.0):
    """The cloth at a bearing and a place from the crown to the hem, moved out by a little."""
    f, back, low = FOLD(k) * crease(turn) * (1 - 0.8 * behind(turn)), behind(turn), ease(0.62, 1.0, k)
    mid, deep = (FRONT(k) + REAR(k)) / 2, (FRONT(k) - REAR(k)) / 2
    tail = corner(turn, FOLDS[3], 0.5)
    high = HIGH(k) - 0.040 * low * (0.5 + 0.5 * crease(turn)) * (1 - back) * (1 - tail) + low * (0.012 * tail - 0.012 * back)
    # From the side it would be as narrow as its head, so its back corners sweep past the posts of the chair and the front ones reach for the table.
    sweep = ease(0.42, 1.0, k) * (0.055 * corner(turn, FOLDS[1], 0.34) - 0.088 * corner(turn, FOLDS[3], 0.40))
    return np.stack(((WIDE(k) + 0.95 * f + out) * np.sin(turn), high, mid + (deep + 0.42 * f + out) * np.cos(turn) + sweep), -1)


# The heap it sinks into: how far out and how high, in front where its eyes must show, to the sides and behind. The front is steep,
# so the eyes on it never show from behind.
AHEAD, ACROSS, BEHIND = (curves(rows, along=0)[0] for rows in (
    [(0.00, 0.00, 0.816), (0.10, 0.12, 0.815), (0.20, 0.24, 0.814), (0.30, 0.36, 0.812), (0.40, 0.48, 0.808), (0.46, 0.555, 0.800), (0.51, 0.625, 0.778), (0.56, 0.690, 0.735), (0.62, 0.755, 0.682), (0.69, 0.825, 0.615), (0.77, 0.890, 0.540), (0.85, 0.945, 0.470), (0.93, 0.985, 0.412), (1.00, 1.00, 0.372)],
    [(0.00, 0.00, 0.816), (0.10, 0.11, 0.814), (0.20, 0.22, 0.808), (0.30, 0.33, 0.795), (0.40, 0.44, 0.770), (0.50, 0.560, 0.727), (0.58, 0.665, 0.676), (0.66, 0.765, 0.612), (0.74, 0.855, 0.542), (0.82, 0.930, 0.472), (0.91, 0.980, 0.412), (1.00, 1.00, 0.368)],
    [(0.00, 0.00, 0.816), (0.10, 0.14, 0.815), (0.20, 0.28, 0.811), (0.30, 0.42, 0.801), (0.40, 0.56, 0.782), (0.50, 0.70, 0.745), (0.58, 0.80, 0.700), (0.66, 0.88, 0.648), (0.74, 0.94, 0.594), (0.82, 0.98, 0.545), (0.91, 1.00, 0.503), (1.00, 1.00, 0.474)],
))  # fmt: skip


def heap(turn, k, out=0.0):
    c = np.cos(turn)
    fore, back = ease(0.0, 0.62, c), ease(0.0, 0.75, -c)
    share = [(AHEAD, fore), (ACROSS, 1 - fore - back), (BEHIND, back)]
    reach, high = (sum(q[i](k) * w for q, w in share) for i in (0, 1))
    far = 1 / (np.abs(np.sin(turn) / 0.425) ** 2.5 + np.abs(c / np.where(c > 0, 0.252, 0.212)) ** 2.5) ** (1 / 2.5)
    # Slack cloth lies in soft rolls round the sides, each a little askew, and falls in the same folds as before.
    slack = ease(0.44, 0.58, k) * ease(1.0, 0.88, k) * (1 - fore) * (1 - 0.6 * back)
    roll = np.sin(tau * 2.7 * k + 1.1 * np.sin(turn + 0.8))
    hem = ease(0.66, 1.0, k) * (1 - behind(turn))
    pleat = ease(0.30, 0.72, k) * (1 - behind(turn)) * (1 - 0.75 * fore) * crease(turn)
    r = far * reach + 0.012 * slack * roll + 0.012 * hem * crease(turn) + 0.022 * pleat + out
    high = high + 0.010 * slack * roll - 0.030 * hem * (0.5 + 0.5 * crease(turn)) + 0.012 * pleat + 0.012 * ease(0.0, 0.3, k) * ease(0.6, 0.3, k) * np.sin(turn + 0.5)
    return np.stack((r * np.sin(turn), high, r * c), -1)


# The napkin comes untied and lies askew on the front half of the heap. Its middle, then the bearing of each corner in degrees and
# how far off it is. The one in front dips between the eyes. The one behind was in the knot, so it stands up.
MIDDLE = V(0.012, 0, 0.070)
CORNERS = [(6, 0.112), (98, 0.232), (184, 0.140), (282, 0.205)]


def outline():
    """The outline of the settled napkin, with soft corners, as bearings and reaches."""
    c = np.array([(k * sin(np.radians(t)), k * cos(np.radians(t))) for t, k in CORNERS])
    p = np.vstack([a + (b - a) * np.linspace(0, 1, 120, endpoint=False)[:, None] for a, b in zip(c, np.roll(c, -1, 0))])
    p = gaussian_filter1d(p, 14, axis=0, mode="wrap")
    turn, k = np.unwrap(np.arctan2(p[:, 0], p[:, 1])), np.hypot(*p.T)
    return np.r_[turn - tau, turn, turn + tau], np.tile(k, 3)


_turn, _reach = outline()


def compass(x, z):
    """The bearing of a point from the middle of the settled napkin, and how much of the way to its edge the point is."""
    turn = np.arctan2(x - MIDDLE[0], z - MIDDLE[2])
    return turn, np.hypot(x - MIDDLE[0], z - MIDDLE[2]) / np.interp(turn, _turn, _reach)


# The face lies on the slope below the brow. So the cloth of the crown covers the top, and nothing slides along the cloth on the way down.
SLIP = PchipInterpolator((0, 0.11, 0.21, 0.267, 0.357, 0.444, 1), (0, 0.30, 0.48, 0.545, 0.575, 0.605, 1))


def fallen(turn, k, blown=0.0):
    """The heap, by places on the cloth. Under the napkin it has sunk in, so the head is gone before the napkin closes. It fills in where the napkin gets blown up."""
    p = heap(turn, k + ease(0.0, 0.62, np.cos(turn)) * (SLIP(k) - k))
    turn, far = compass(p[..., 0], p[..., 2])
    near = lambda i, wide: np.exp(-((wrap(turn - np.radians(CORNERS[i][0])) / wide) ** 2))  # noqa: E731
    # The hollow starts well inside the edge of the napkin, or the points of the sheet would stick up along it like teeth.
    # There is none under the corner that stands up, where it would show.
    p[..., 1] -= 0.120 * ease(0.80, 0.46, far) * (1 - near(2, 0.95) * ease(0.08, 0.60, far)) * (1 - blown * near(0, 1.25) * ease(0.10, 0.30, far))
    return p


# Half of its air has gone. Its head is a low cushion: half its width, its reach in front and behind, and its height, for the same rows as the bell.
_half = [
    (0.000, -0.020, -0.020, 1.000), (0.075, 0.052, -0.088, 0.997), (0.137, 0.100, -0.135, 0.986), (0.188, 0.138, -0.170, 0.965), (0.227, 0.167, -0.194, 0.935), (0.254, 0.190, -0.210, 0.899),
    (0.269, 0.206, -0.217, 0.860), (0.273, 0.214, -0.214, 0.822), (0.264, 0.212, -0.205, 0.780), (0.268, 0.210, -0.200, 0.724), (0.294, 0.222, -0.202, 0.652), (0.334, 0.238, -0.204, 0.570),
]  # fmt: skip
CUSHION = [PchipInterpolator(_k[: len(_half)], column) for column in zip(*_half)]


def sunk(turn, k, out=0.0):
    """Halfway down. The head has slumped to one side, with a dent where it was fullest."""
    turn, k = np.broadcast_arrays(np.asarray(turn, float), np.asarray(k, float))
    wide, ahead, back, high = (c(np.minimum(k, _k[len(_half) - 1])) for c in CUSHION)
    p = np.stack((wide * np.sin(turn), high, (ahead + back) / 2 + (ahead - back) / 2 * np.cos(turn)), -1)
    loose = ease(0.55, 0.10, k)
    lean = 0.17 * loose
    x, y = p[..., 0], p[..., 1] - 0.80
    p[..., 0], p[..., 1] = x * np.cos(lean) + y * np.sin(lean), 0.80 + y * np.cos(lean) - x * np.sin(lean)
    p[..., 1] -= 0.024 * loose * np.exp(-((p[..., 0] + 0.055) ** 2 + (p[..., 2] - 0.010) ** 2) / 0.085**2)
    low = (bell(turn, k) + fallen(turn, k)) / 2
    p = p + ease(0.50, 0.75, k)[..., None] * (low - p)
    return p + np.asarray(out)[..., None] * np.stack((np.sin(turn), 0 * turn, np.cos(turn)), -1)


def rows(*table):
    k, *columns = np.array(table).T
    return [PchipInterpolator(k, c) for c in columns]


# Air under the skirt opens it like an umbrella: how far out and how far up it goes.
OPEN = rows((0, 0, 0), (0.50, 0, 0), (0.562, 0.045, 0.040), (0.651, 0.100, 0.093), (0.75, 0.150, 0.143), (0.84, 0.187, 0.185), (0.913, 0.208, 0.218), (0.96, 0.215, 0.239), (1, 0.218, 0.247))
# On the move the skirt hangs long and narrow, and trails behind: how far out, up and ahead.
HANG = rows((0, 0, 0, 0), (0.50, 0, 0, 0), (0.562, -0.004, -0.008, -0.006), (0.651, -0.022, -0.020, -0.022), (0.75, -0.052, -0.035, -0.045), (0.84, -0.078, -0.050, -0.070), (0.913, -0.094, -0.062, -0.092), (0.96, -0.100, -0.070, -0.104), (1, -0.100, -0.078, -0.112))


def moved(turn, k, out, up, ahead=0.0, deep=1.0):
    """The bell with its cloth moved out, up and ahead."""
    return bell(turn, k) + np.stack(np.broadcast_arrays(out * np.sin(turn), up, deep * out * np.cos(turn) + ahead), -1)


def billow(turn, k):
    out, up = (c(k) for c in OPEN)
    # The table and the back of the chair leave little room in front and behind.
    return moved(turn, k, out * (1 + 0.16 * crease(turn) * ease(0.7, 1, k)), up, deep=0.42 * (1 - 0.5 * behind(turn)))


def trail(turn, k):
    out, up, ahead = (c(k) for c in HANG)
    return moved(turn, k, out + 0.012 * crease(turn) * ease(0.6, 1, k), up, ahead, deep=0.5)


def ripple(turn, k, late):
    """A wave that runs back along the skirt. Two of these, a quarter of a wave apart, make it travel."""
    q = tau * bell(turn, k)[..., 2] / 0.42 + late
    much = ease(0.58, 1, k) ** 1.5 * (1 - 0.6 * behind(turn))
    return moved(turn, k, 0.022 * np.cos(q) * much, 0.016 * np.sin(q) * much)


# Over the plate

NECK, PLATE = V(0, 0.84, -0.010), V(0, 0.768, 0.51)
# How high the sheet lies over the plate.
FLAT = 0.802
HAPPY = {"melt": {}, "move": V(0, 0, 0), "turn": V(0, 0, 0), "size": V(1, 1, 1), "lift": V(0, 0, 0), "nod": V(0, 0, 0), "look": V(0, 0, 0), "shut": 0.0, "bite": 1.0, "loose": 0.0, "hump": V(0, 1, 1)}
# How it holds itself while the front of the sheet lies over the plate.
COVER = {**HAPPY, "melt": {"Drape": 1.0}, "lift": V(0, -0.055, 0.050), "nod": V(0, 3, 0)}


def grip(p):
    """How much of each point of the cloth goes with the head. The rest goes with the hem."""
    return ease(0.42, 0.80, p[..., 1])


def reach(p, pose):
    """How a pose turns and moves each point of the cloth."""
    B, base = spin(*pose["turn"]) * pose["size"], V(0, SEAT, 0)
    H, k = B @ spin(*pose["nod"]), grip(p)[..., None]
    b = base + pose["move"]
    h = b + B @ (NECK + pose["lift"] - base)
    return k[..., None] * H + (1 - k[..., None]) * B, k * (h - H @ NECK) + (1 - k) * (b - B @ base)


def worn(p, pose):
    """Where points of the cloth are in a pose."""
    A, at = reach(p, pose)
    return (A @ p[..., None])[..., 0] + at


def unworn(p, want, pose):
    """Where points of the cloth must lie at rest, to be where they are wanted in a pose."""
    A, at = reach(p, pose)
    return np.linalg.solve(A, (want - at)[..., None])[..., 0]


# The hem on the table, by bearing: round the plate, back beside it, and off the edge of the table. It is drawn in where the plates of the neighbours are.
ROUND = rows((0, 0, 0.772, 0.745), (12, 0.082, 0.776, 0.730), (23.5, 0.150, 0.796, 0.662), (35, 0.205, 0.782, 0.585), (47, 0.238, 0.772, 0.505), (56, 0.254, 0.774, 0.415), (65, 0.274, 0.774, 0.335), (73, 0.298, 0.700, 0.270), (81, 0.330, 0.560, 0.190), (93, 0.400, 0.390, 0.000), (180, 0.400, 0.390, 0.000))


def cover(turn, k):
    """The sheet over the bare plate, where it lies in the room."""
    turn, k = np.broadcast_arrays(np.asarray(turn, float), np.asarray(k, float))
    a, s = np.degrees(np.abs(wrap(turn))), np.clip((k - 0.5) / 0.5, 0, 1)
    hang, start, end = worn(bell(turn, k), COVER), worn(bell(turn, np.full(k.shape, 0.5)), COVER), np.stack([c(a) for c in ROUND], -1)
    end[..., 0] *= np.sign(wrap(turn))
    p = start + (end - start) * s[..., None]
    fall = ease(0.92 - 0.53 * ease(60, 85, a), 1.0, s)
    # It leaves the neck at once and passes high over the near rim of the plate, because it dips when the head does.
    p[..., 1] = start[..., 1] + (FLAT - start[..., 1]) * ease(0, 0.11, s) + 0.016 * ease(0.02, 0.12, s) * ease(0.42, 0.18, s) + (end[..., 1] - FLAT) * fall
    return hang + (ease(93, 64, a) * ease(0, 0.30 - 0.20 * ease(70, 40, a), s))[..., None] * (p - hang)


# Dinner is a round hump under the sheet: its middle on the flat cloth, and from the foot up how far it reaches and how high it is.
# It is a part of its own, so its whole outline shrinks with every gulp. Until then it waits inside the body at half its size.
HUMP, STOWED = V(0, FLAT, 0.505), V(0, 0.500, 0.0)
MOUND = (0.206, 0.001), (0.182, 0.006), (0.163, 0.026), (0.151, 0.068), (0.134, 0.118), (0.104, 0.163), (0.060, 0.192), (0, 0.202)


@lru_cache(None)
def crest():
    """The point of the sheet that comes to lie on the middle of the plate, one to its left and one nearer the hem: where they are at rest, and how far each shape moves them."""
    ks = np.linspace(0.5, 1, 501)
    k = np.interp(HUMP[2], cover(0 * ks, ks)[:, 2], ks)
    turn, k = V(0, 2e-3, 0), V(k, k, k + 2e-3)
    rest = bell(turn, k)
    shapes = {"Billow": billow(turn, k), "Trail": trail(turn, k), "Drape": unworn(rest, cover(turn, k), COVER), "Ripple A": ripple(turn, k, 0.0), "Ripple B": ripple(turn, k, pi / 2)}
    return rest, {name: p - rest for name, p in shapes.items()}


def mound(pose):
    """Where the hump is and how large. It rides on the sheet, so dinner is under it by the time the sheet comes down."""
    on, wide, tall = pose["hump"]
    if on < 0.5:
        return {"translation": V(0, 0, 0), "rotation": (0.0, 0.0, 0.0), "scale": V(wide, tall, wide)}
    rest, moves = crest()
    A, at = reach(rest, pose)
    p = (A @ (rest + sum(pose["melt"].get(name, 0.0) * d for name, d in moves.items()))[..., None])[..., 0] + at
    ahead = p[2] - p[0]
    up = np.cross(ahead, p[1] - p[0])
    ahead, up = ahead / np.linalg.norm(ahead), up / np.linalg.norm(up)
    B, base = spin(*pose["turn"]), V(0, SEAT, 0)
    return {"translation": B.T @ (p[0] - base - pose["move"]) / pose["size"] + base - STOWED, "rotation": B.T @ np.column_stack((np.cross(up, ahead), up, ahead)), "scale": 2 * V(wide, tall, wide)}


def lie(shape, turn, k, off):
    """Points on a shape, lifted off it along its normal."""
    e, k = 2e-3, np.clip(np.broadcast_to(k, np.shape(turn)), 4e-3, 1 - 4e-3)
    n = np.cross(shape(turn + e, k) - shape(turn - e, k), shape(turn, k - e) - shape(turn, k + e))
    n /= np.maximum(np.linalg.norm(n, axis=-1), 1e-12)[..., None]
    return shape(turn, k) + n * np.asarray(off)[..., None]


def height(x, z):
    """How high the top of the heap is at x and z."""
    turn, far = np.arctan2(x, z), np.hypot(x, z)
    lo, hi = np.zeros(np.shape(turn)), np.full(np.shape(turn), 0.95)
    for _ in range(26):
        k = (lo + hi) / 2
        p = heap(turn, k)
        short = np.hypot(p[..., 0], p[..., 2]) < far
        lo, hi = np.where(short, k, lo), np.where(short, hi, k)
    return heap(turn, (lo + hi) / 2)[..., 1]


def atop(x, z, off):
    """Points on top of the heap at x and z, lifted off it along its slope."""
    e = 0.014
    n = np.stack((height(x - e, z) - height(x + e, z), np.full(np.shape(x), 2 * e), height(x, z - e) - height(x, z + e)), -1)
    return np.stack((x, height(x, z), z), -1) + n / np.linalg.norm(n, axis=-1)[..., None] * np.asarray(off)[..., None]


def find(shape, x, y, turn, k):
    """The bearing and place on the front of a shape that stand at x and y."""
    turn, k, e = np.full(np.shape(x), float(turn)), np.full(np.shape(x), float(k)), 1e-4
    for _ in range(12):
        p, a, b = shape(turn, k), (shape(turn + e, k) - shape(turn - e, k)) / (2 * e), (shape(turn, k + e) - shape(turn, k - e)) / (2 * e)
        dx, dy = x - p[..., 0], y - p[..., 1]
        d = a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
        turn, k = turn + np.clip((dx * b[..., 1] - dy * b[..., 0]) / d, -0.2, 0.2), k + np.clip((dy * a[..., 0] - dx * a[..., 1]) / d, -0.05, 0.05)
    return turn, k


# Parts


def cloth(s):
    """White, brushed down the fall of the cloth. It is cool between the folds and low on the skirt, and paler along its edges."""
    k = PLACE(np.clip(s.w[:, 1], _bell[-1, 3], _bell[0, 3]))
    turn = np.arctan2(s.w[:, 0] / np.maximum(WIDE(k), 1e-4), (s.w[:, 2] - (FRONT(k) + REAR(k)) / 2) / np.maximum((FRONT(k) - REAR(k)) / 2, 1e-4))
    # The strokes would all meet on the crown, so they fade out there.
    fine = noise(np.column_stack((0.30 * np.sin(turn), 0.16 * s.w[:, 1], 0.30 * np.cos(turn))), 34, 43, 2) * ease(0.06, 0.30, k)
    c = shade(s.fill(WHITE), 0.050 * noise(s.w, (5, 8, 5), 3, 2) + 0.024 * fine)
    # The front stays light, because it ends up on the table. So does the shade under the head, which ends up on top of the heap.
    light = 1 - 0.55 * ease(52, 28, np.degrees(np.abs(turn)))
    c = lay(c, SHADE, 0.66 * light * ease(0.35, -0.75, s.n[:, 1]) * (0.22 + 0.78 * ease(0.50, 0.66, k)))
    c = lay(c, SHADE, light * (0.08 * ease(0.45, 1.0, k) + 0.44 * ease(0.52, 1.0, k) * ease(0.35, -1.0, crease(turn)) * (1 + 0.25 * fine)))
    crest, edge = ease(0.55, 1.0, crease(turn)) * ease(0.55, 0.85, k) * (1 - behind(turn)), ease(0.044, 0.028, s.v) * (k > 0.6)
    return lay(c, PALE, np.maximum(0.45 * crest, 0.75 * edge) * (1 + 0.35 * fine))


def kerchief(now, then):
    """Red, brushed along the band. The inside of the band is spread out in the end, so that is painted as it lies there."""
    far = lambda axis, of: np.r_[0, np.cumsum(of(np.linalg.norm(np.diff(now, axis=axis), axis=2), axis))]  # noqa: E731
    across, along = far(0, lambda d, _: d.mean(1)), far(1, lambda d, _: d.max(0))
    place = RegularGridInterpolator((across / across[-1], along / along[-1]), then)

    def paint(s):
        p = place(np.column_stack((s.v, s.u)))
        x, z = p[:, 0], p[:, 2]
        rim = ease(0.80, 0.97, compass(x, z)[1])
        fine = noise(s.w * (0.10, 1, 0.10), 62, 45, 2) * rim
        c = shade(s.fill(RED), 0.045 * noise(p, 7, 5, 2) + 0.035 * fine)
        fold = folds(x, z) / 0.011 * (1 - rim)
        c = lay(c, tint(RED, -0.42), 0.34 * ease(0.1, -0.9, fold))
        return lay(c, lay(tint(RED, 0.36), "fff0cf", 0.26), 0.20 * ease(0.1, 0.9, fold) + 0.16 * rim * ease(0.2, 0.9, s.n[:, 1]))

    return paint


def heaped(s):
    """White like the sheet. It is only shaded in the crease round its foot, which fades out on the cloth, and in the folds that run down to it."""
    p = (s.w - STOWED) * 2
    k, turn = np.hypot(p[:, 0], p[:, 2]) / MOUND[2][0], np.arctan2(p[:, 0], p[:, 2])
    fine = noise(np.column_stack((0.30 * np.sin(turn), 0.16 * p[:, 1], 0.30 * np.cos(turn))), 34, 47, 2) * ease(0.1, 0.5, k)
    c = shade(s.fill(WHITE), 0.050 * noise(p, (5, 8, 5), 7, 2) + 0.024 * fine)
    c = lay(c, PALE, 0.15 * ease(0.85, 0.3, k))
    fold = ease(0.10, 0.95, np.sin(7 * turn + 0.9 * np.sin(2 * turn + 1) + 0.6)) * ease(0.55, 0.92, k) * ease(1.24, 1.05, k)
    crease = ease(0.84, 1.02, k) * ease(1.24, 1.06, k)
    # Its brim is as cool as the front of the sheet, so no edge shows between the two.
    return lay(c, SHADE, 0.39 * ease(0.72, 1.12, k) + (0.48 * crease + 0.24 * fold) * (1 + 0.25 * fine))


ROWS = np.r_[0, 0.05, np.linspace(0.11, 1.0, 19)]
TUCK = (0.003, -0.010), (0.016, -0.012), (0.060, 0.050)


def sheet(shape, around):
    """The whole cloth from the crown down to the hem, which turns under into the dark."""
    P = [shape(around, np.full(len(around), k)) for k in ROWS]
    edge, inward = P[-1], -np.column_stack((np.sin(around), 0 * around, np.cos(around)))
    under = [edge + inward * d + V(0, h, 0) for d, h in TUCK]
    if shape is cover:
        # On the table the turned edge lies flat.
        way = np.gradient(edge, axis=0)
        flat = np.column_stack((way[:, 2], 0 * around, -way[:, 0]))
        flat /= np.linalg.norm(flat, axis=1)[:, None]
        k = ease(80, 62, np.degrees(np.abs(around)))[:, None]
        under = [p + k * (edge + flat * d + V(0, h, 0) - p) for p, (d, h) in zip(under, ((0.003, -0.008), (0.015, -0.010), (0.045, -0.004)))]
    P = np.array(P + under)[::-1]
    P[:, -1] = P[:, 0]
    return P


@lru_cache(None)
def columns(many=32):
    """Bearings with a column on every crest, closest together where the cloth turns most sharply."""
    u, need = np.linspace(0, pi, 1801), 0.0
    for shape, k, much in ((bell, 0.2, 1.0), (bell, 1.0, 1.0), (fallen, 1.0, 0.8), (sunk, 1.0, 1.0), (trail, 1.0, 0.8), (cover, 1.0, 0.25)):
        p = shape(u, np.full(len(u), k))
        way = np.gradient(p, u, axis=0)
        way /= np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None]
        bend = np.gradient(np.gradient(p, u, axis=0), u, axis=0)
        need = np.maximum(need, much * gaussian_filter1d(np.linalg.norm(bend - (bend * way).sum(1)[:, None] * way, axis=1), 16, mode="mirror"))
    done = np.r_[0, np.cumsum(((need[1:] + need[:-1]) / 2) ** 0.7)]
    stops = np.interp(np.r_[FOLDS, pi], u, done)
    count = np.maximum(np.round(np.diff(stops) / done[-1] * (many - 1)), 2).astype(int)
    count[0] += many - 1 - count.sum()
    half = np.interp(np.r_[0, np.concatenate([np.linspace(a, b, n + 1)[1:] for a, b, n in zip(stops, stops[1:], count)])], done, u)
    return np.r_[-half[:0:-1], half]


def look(shape, how, at, size, tilt=0.0, near=(0.4, 0.33), lift=1.0):
    """Both eyes on a shape, as they look from the front: where the left one is, half its width and height, and how it tilts."""
    P, out = eye(how), []
    for s in (-1, 1):
        a, b, c, t = size[0] * P[..., 0], size[1] * P[..., 1], cos(tilt), s * sin(tilt)
        # Flush with the cloth along the top and proud of it below, so no edge shows from behind.
        up = lift * (0.0004 + (P[..., 2] - 0.0004) * ease(1.0, -0.4, P[..., 1]))
        out.append(lie(shape, *find(shape, s * at[0] + a * c - b * t, at[1] + a * t + b * c, s * near[0], near[1]), up))
    return np.array(out)


# Where the eyes are when it is happy, halfway down and in a heap: open, heavy, and down to slits.
OPEN_EYES = look(bell, full, (0.090, 1.004), (0.047, 0.085), 0.05)
HALF_EYES = look(sunk, heavy, (0.100, 0.872), (0.056, 0.068), -0.22, (0.45, 0.38))
SLITS = look(heap, full, (0.116, 0.724), (0.054, 0.027), -0.10, (0.6, 0.56), 0.8)


def collar(turn):
    """The band dips in front and rises at the back, over the chair."""
    return 0.914 - 0.050 * np.cos(turn)


def slung(turn):
    """Halfway down the band rests on the back of the chair, and hangs low in front."""
    return 0.860 - 0.095 * np.cos(turn) - 0.010 * np.sin(turn)


def level(shape, turn, high):
    """The place on a shape at a bearing and a height."""
    lo, hi = np.zeros(np.shape(turn)), np.ones(np.shape(turn))
    for _ in range(26):
        k = (lo + hi) / 2
        above = shape(turn, k)[..., 1] > high
        lo, hi = np.where(above, k, lo), np.where(above, hi, k)
    return (lo + hi) / 2


def stiff(turn, k):
    """1 at the tip of the corner that was in the knot, and still stands up."""
    return np.exp(-((wrap(turn - np.radians(CORNERS[2][0])) / 0.62) ** 2)) * np.broadcast_to(k, np.shape(turn)) ** 2.2


def spread(turn, k, off):
    """The settled napkin at a bearing and a part of the way from its middle to its edge."""
    far, off = np.interp(turn, _turn, _reach) * k, np.broadcast_to(off, np.shape(turn))
    p = atop(MIDDLE[0] + far * np.sin(turn), MIDDLE[2] + far * np.cos(turn), off)
    p[..., 1] += 0.104 * stiff(turn, k)
    p[..., 2] += 0.020 * stiff(turn, k)
    return p


def folds(x, z):
    """Two soft folds that cross the settled napkin at an angle."""
    return 0.007 * np.sin(19 * x + 9 * z + 0.9) + 0.004 * np.sin(-11 * x + 27 * z + 1.8)


def flap(p):
    """How a puff of breath folds up the corner of the settled napkin that hangs between its eyes."""
    turn, long = np.radians(CORNERS[0][0]), CORNERS[0][1]
    far = np.clip(((p[..., 0] - MIDDLE[0]) * sin(turn) + (p[..., 2] - MIDDLE[2]) * cos(turn)) / long + 0.10, 0, 1.2)[..., None]
    return far**1.6 * V(0, 0.092, 0) - far**2.4 * V(0, 0, 0.038)


def napkin():
    """The band as it is tied, halfway down, settled on the heap, and with its corner blown up. The upper side comes first and then the lower one."""
    # More of its columns run to the corners, which keeps them soft.
    a = np.linspace(0, tau, 721)
    w = np.r_[0, np.cumsum(1 + 1.6 * sum(np.exp(-((((np.degrees(a[1:]) - at + 180) % 360 - 180) / 20) ** 2)) for at, _ in CORNERS))]
    around = np.interp(np.linspace(0, w[-1], 49), w, a)
    away = np.column_stack((np.sin(around), 0 * around, np.cos(around)))
    # Round the band: up its outer side, over its top, and down into the cloth.
    turns = np.radians([-90, -45, 0, 45, 90, 96, 100, 104, 108, 112, 115, 118, 119, 150, 210, 270])

    def band(shape, high, k):
        base = shape(around, k, 0.010)
        base[:, 1] = high
        return np.array([base + away * 0.028 * cos(q) + V(0, 0.035 * sin(q), 0) for q in turns])

    now, half = band(bell, collar(around), PLACE(collar(around))), band(sunk, slung(around), level(sunk, around, slung(around)))
    # Inside the sunken head its inner edge is already on the way up, most of all in front, so that it stays above the head as it slides over it.
    front = ease(-0.05, 0.60, np.cos(around))[:, None]
    half[5:12] += np.array([0.25, 0.5, 0.75, 1, 1, 1, 1])[:, None, None] * ((0.026 + 0.045 * front) * V(0, 1, 0) - (0.046 + 0.020 * front) * away)
    # Its under side goes down into the cloth, except in the corners that stand up or get blown up.
    down = 0.014 * (1 - stiff(around, 1.0)) * (1 - np.exp(-((wrap(around - np.radians(CORNERS[0][0])) / 0.8) ** 2)))
    then = [spread(around, 1.0, 0.017 + 0.017 * sin(q) - down * (sin(q) < -0.9)) + away * 0.016 * cos(q) for q in turns[:5]]
    # Its inner edge slides over the sinking head from behind, like a hood, and ends just inside the front corner.
    edge, last = away * np.interp(around, _turn, _reach)[:, None], 0.80 * CORNERS[0][1] * V(sin(np.radians(CORNERS[0][0])), 0, cos(np.radians(CORNERS[0][0])))
    for far, off in ((0.86, 0.034), (0.72, 0.034), (0.58, 0.034), (0.44, 0.034), (0.29, 0.034), (0.14, 0.034), (0, 0.034), (0, 0.0335), (0.10, 0.016), (0.55, -0.010)):
        p = MIDDLE + last + (edge - last) * far
        turn, k = compass(p[:, 0], p[:, 2])
        p = spread(turn, k, off if off > 0 else 0.004 - down)
        p[:, 1] += (1 - np.minimum(k, 1) ** 3) * folds(p[:, 0], p[:, 2])
        then.append(p)
    then = np.array([*then, then[0]])

    def cut(P):
        P[:, -1] = P[:, 0]
        return P[:12], P[12:]

    return cut(now), cut(half), cut(then), cut(now + flap(then))


def along(P, turn, k):
    """What a grid laid out like the sheet has at a bearing and a place."""
    around, P = columns(), P[::-1]
    i, j = np.clip(np.searchsorted(ROWS, k, "right") - 1, 0, len(ROWS) - 2), np.clip(np.searchsorted(around, turn, "right") - 1, 0, len(around) - 2)
    u, v = ((k - ROWS[i]) / (ROWS[i + 1] - ROWS[i]))[..., None], ((turn - around[j]) / (around[j + 1] - around[j]))[..., None]
    return (P[i, j] * (1 - v) + P[i, j + 1] * v) * (1 - u) + (P[i + 1, j] * (1 - v) + P[i + 1, j + 1] * v) * u


def _point(long=1.0):
    """The point of the napkin that lies on the chest: the bearings and places it covers, how far it stands off the sheet, and its outline from -1 to 1 and from 0 to 1."""
    u, t = np.meshgrid(np.linspace(-1, 1, 15), (1.0, 0.95, 0.85, 0.70, 0.52, 0.34, 0.16, 0.0))
    turn, full = u * (0.90 * (1 - t) ** 0.9 + 0.05 * (t < 1)), t < 1
    return turn, PLACE(collar(turn) - 0.215 * long * t + 0.018 * long * t * (1 - t) * 4 * u**2), (0.021 * (1 - np.abs(u) ** 7)) * full - 0.004, u, t


# On the way to the plate the sheet lies nearly flat, where the whole point would look like a beak. So less of it comes out from under the band.
TUCKED = 0.30


def bib(shape, P=None, long=1.0):
    """The point of the napkin on a sheet of some shape. It lies on the sheet as it is drawn, so neither comes through the other."""
    turn, k, off, u, t = _point(long)
    if shape is heap:
        # It is the corner that hangs between the eyes.
        return spread(np.radians(CORNERS[0][0]) + u * 0.30 * (1 - t) ** 0.9, 0.80 + 0.17 * t, 0.014 + 0.35 * off)
    return along(sheet(shape, columns()) if P is None else P, turn, k) + lie(shape, turn, k, off) - lie(shape, turn, k, 0 * off)


def knot():
    a, q = np.linspace(0, tau, 15), np.linspace(-pi / 2, pi / 2, 8)
    P = np.array([np.column_stack((0.050 * cos(t) * np.sin(a), np.full(15, 0.046 * sin(t)), 0.044 * cos(t) * np.cos(a))) for t in q])
    P[:, -1] = P[:, 0]
    back = np.array([pi])

    def put(shape, high):
        at = shape(back, level(shape, back, high), 0.034)[0]
        return V(at[0], high[0] + 0.004, at[2])

    # It comes undone, and ends as nothing in the corner that stands up.
    return P + put(bell, collar(back)), P + put(sunk, slung(back)), 0.10 * P + spread(np.radians(CORNERS[2][:1]), 0.93, 0.017)[0]


# Motion

SLACK = {**HAPPY, "melt": {"Sink": 1.0}}
CROSS = {**HAPPY, "melt": {"Deflate": 1.0}}
STAND = {**HAPPY, "move": V(0, -0.26, 0)}


def posed(p):
    # A blink lies on the cloth as well, so it has a shape of its own for each stage of the way down.
    melt = dict(p["melt"])
    set_in = {k: melt.get(k, 0.0) for k in ("Sink", "Deflate")}
    melt |= {f"Blink {k}".strip(): p["shut"] * v for k, v in {"": 1 - sum(set_in.values()), **set_in}.items()}
    # The napkin goes down along with the head, unless a pose says otherwise.
    melt = {"Slip": set_in["Sink"], "Flop": set_in["Deflate"], **melt}
    return {
        "Body": {"translation": p["move"], "rotation": tuple(p["turn"]), "scale": p["size"]},
        "Head": {"translation": p["lift"], "rotation": tuple(p["nod"])},
        "Eyes": {"translation": p["look"]},
        "Napkin": {"translation": V(0, 0.12, 0) * p["loose"], "scale": V(1 + p["loose"], 1, 1 + p["loose"])},
        "Hump": mound(p),
        "Dinner": {"scale": V(1, 1, 1) * p["bite"]},
        "melt": melt,
    }


def airy(p, turn, much=1.0, **more):
    """A pose with a wave running back along its hem. turn is how far round the wave is."""
    return {**p, "melt": {**p["melt"], "Ripple A": much * cos(turn), "Ripple B": much * sin(turn), **more}}


# One length for the three loops, so the game can blend along them as patience runs out.
LOOP = 3.2


def breathe(p, t):
    """It hangs there as if in water, and its hem breathes."""
    q = tau * t / LOOP
    p = {**p, "lift": p["lift"] + V(0, 0.013 * sin(q), 0), "nod": p["nod"] + V(4 * sin(q - 0.4), -1.5 * sin(2 * q), 2.5 * sin(q + 0.6)), "size": squash(0.014 * sin(q - 0.5)), "shut": shut(t, 1.30, 1.56)}
    return airy(p, 2 * q, 0.55, Billow=0.05 * (1 - cos(q - 0.5)))


def leak(p, t):
    """It fills itself up with one deep breath. Then the air gets away again in three puffs, and its hem flutters."""
    full = float(through(t, (0, 0.0), (0.18, -0.06), (0.85, 0.95, "spring"), (1.08, 1.0), (1.30, 0.62, "fall"), (1.42, 0.64), (1.62, 0.26, "fall"), (1.74, 0.28), (1.98, -0.12, "fall"), (2.35, 0.0), (LOOP, 0.0)))
    out = sum(bump(t, at, 0.34) for at in (1.12, 1.46, 1.78))
    # It mostly swells, because the napkin only fits its head when that is as far down as the napkin.
    p = {**p, "melt": {"Sink": 1 - 0.18 * max(full, 0)}, "size": squash(0.17 * full - 0.040 * out), "nod": V(0, -7 * max(full, 0) + 3 * out, 2.4 * out * sin(tau * 7 * t)), "look": V(0.006, 0.001, 0) * bump(t, 2.20, 0.95), "shut": shut(t, 2.30, half=0.09)}
    return airy(p, tau * (2 * t / LOOP + 5 * ease(1.10, 2.10, t)), 0.35 + 0.75 * min(out, 1), Billow=0.20 * out)


# How much wider the ring of the napkin gets for the head to pass through it.
LOOSE = 0.17


def collapse(t):
    """The last air goes out of it. The napkin slackens and its head sinks down through the ring. Then the napkin comes undone and flops flat over the top."""
    head = float(through(t, (0, 0), (0.06, -0.10), (0.26, 1, "fall"), (0.72, 1)))
    over = float(through(t, (0, 0), (0.19, 0), (0.40, 1, "fall"), (0.72, 1)))
    hit, landed, done = ring(t, 0.26, 2.6, 7.0), ring(t, 0.40, 2.8, 8.0), ease(0.72, 0.58, t)
    p = {**HAPPY, "melt": {"Sink": 1 - max(head, 0) + 0.6 * min(head, 0), "Deflate": max(head, 0), "Slip": 1 - over, "Flop": over}, "size": squash(0.07 * bump(t, 0, 0.18) - (0.050 * hit + 0.045 * landed) * done), "shut": 0.95 * bump(t, 0.12, 0.34), "loose": LOOSE * ease(0.03, 0.13, t) * ease(0.36, 0.24, t)}
    return airy(p, tau * ease(0, 1, t / 0.72), 0.35 - 0.17 * ease(0.3, 0.72, t) + 0.7 * bump(t, 0.10, 0.50), Billow=0.35 * bump(t, 0.16, 0.40), Flap=0.40 * bump(t, 0.36, 0.30))


def huff(p, t):
    """It takes a breath and blows the corner of the napkin out of its eyes, twice. Then a long sigh."""
    puff = lambda at, much: much * ease(at - 0.02, at + 0.10, t) * ease(at + 0.52, at + 0.16, t)  # noqa: E731
    first, second, sigh = puff(0.62, 1.0), puff(1.56, 0.75), bump(t, 2.05, 1.10)
    drawn = bump(t, 0.02, 1.16) * (t < 0.60) + 0.75 * bump(t, 1.02, 1.04) * (t < 1.54)
    blow = bump(t, 0.60, 0.46) + 0.75 * bump(t, 1.54, 0.46)
    p = {**p, "size": squash(0.075 * drawn - 0.060 * blow - 0.045 * sigh), "lift": V(0, 0.022 * drawn - 0.010 * blow, 0), "nod": V(0, -2.5 * drawn + 2.5 * blow, 1.6 * blow * sin(tau * 6 * t)), "shut": 0.85 * bump(t, 2.10, 1.0)}
    return airy(p, tau * (2 * t / LOOP + 2 * ease(0.60, 1.05, t) + 2 * ease(1.54, 1.98, t)), 0.18 + 0.8 * blow, Billow=0.30 * blow, Flap=first + second)


def rise(t):
    """Dinner is here. It floats up off the chair for joy, and sinks back like a sheet."""
    up = {**HAPPY, "melt": {"Smile": 1.0, "Trail": 0.45}, "move": V(0, 0.15, 0), "size": squash(0.06), "lift": V(0, 0.02, 0), "nod": V(0, -6, 0)}
    p = through(
        t,
        (0, HAPPY),
        (0.13, {**HAPPY, "size": squash(-0.09), "lift": V(0, -0.02, 0)}),
        (0.40, up, "spring"),
        (0.62, {**up, "melt": {"Smile": 1.0, "Billow": 0.50}, "move": V(0, 0.10, 0), "size": squash(0)}),
        (0.90, {**HAPPY, "melt": {"Smile": 1.0, "Billow": 0.10}, "size": squash(-0.07)}),
        (1.05, {**HAPPY, "melt": {"Smile": 0.6}, "size": squash(0.02)}),
        (1.25, HAPPY),
    )
    return airy(p, tau * 2 * t / 1.25, 0.55 + 0.4 * bump(t, 0.1, 0.9))


# When it gulps, and how wide and high the hump is before and after each one.
GULPS, LEFT = (1.04, 1.46, 1.88), [V(1, 1), V(0.80, 0.64), V(0.58, 0.34), V(0, 0)]


def trick(t):
    """It throws the front of the sheet over the plate. Dinner shows as a hump, which jumps and loses a third with each of three gulps. Then it whips the sheet away, and the plate is bare."""
    back = lambda high, lean, **melt: {**HAPPY, "melt": melt, "move": V(0, high, -0.020), "turn": V(0, lean, 0)}  # noqa: E731
    lies = {**COVER, "move": V(0, 0.016, 0), "melt": {"Drape": 1.0, "Smile": 1.0}}
    p = through(
        t,
        (0, HAPPY),
        (0.12, {**HAPPY, "size": squash(-0.07)}),
        (0.38, back(0.33, -20, Billow=0.30), "spring"),
        (0.50, {**back(0.34, -17, Drape=0.55, Billow=0.15), "lift": 0.4 * COVER["lift"]}, "even"),
        (0.72, lies, "fall"),
        (2.24, lies),
        (2.44, {**back(0.32, -16, Drape=0.55, Smile=1.0), "lift": 0.4 * COVER["lift"]}, "spring"),
        (2.56, back(0.24, -14, Billow=0.35, Smile=1.0), "even"),
        (2.80, {**HAPPY, "melt": {"Smile": 1.0, "Billow": 0.12}, "size": squash(-0.05)}),
        (3.10, HAPPY),
    )
    landed, gulps = ring(t, 0.72, 2.6, 6.0), sum(ring(t, at + 0.10, 3.0, 8.0) for at in GULPS)
    # The head dips less than it bobs up, which keeps the cloth clear of the rim of the plate.
    hit = landed + 0.8 * gulps
    hit = max(hit, 0) * 0.5 + min(hit, 0)
    wide, tall = through(t, (0, LEFT[0]), *(key for at, a, b in zip(GULPS, LEFT, LEFT[1:]) for key in ((at + 0.03, a), (at + 0.10, b, "fall"))), (3.10, LEFT[-1]))
    # The hump rises as the sheet comes down on dinner, springs up before each gulp and lands smaller.
    jump = 0.34 * sum(bump(t, at - 0.09, 0.20) for at in GULPS) - 0.20 * landed - 0.24 * gulps
    on = 0.46 < t < 2.30
    hump = V(1, *np.maximum((wide * ease(0.64, 0.70, t) * (1 - 0.25 * jump), tall * ease(0.65, 0.71, t) * (1 + jump)), 0.001)) if on else V(0, 1, 1) * max(ease(0.42, 0.30, t) + ease(2.40, 2.60, t), 0.001)
    p = {**p, "hump": hump, "lift": p["lift"] - V(0, 0.018, -0.006) * hit, "nod": p["nod"] + V(0, 3 * hit, 0), "bite": max(tall * (1 - 0.26 * ease(0.60, 0.71, t)), 0.001)}
    return airy(p, tau * 3 * t / 3.10, 0.45 * ease(0.70, 0.50, t) + 0.45 * ease(2.36, 2.56, t))


# One loop of the walk takes this long and covers this far. It bobs twice, like a jellyfish.
STEP, STRIDE = 1.0, 1.20


def drift(t):
    """The skirt opens as it sinks, and hangs long and narrow as it rises."""
    q, slow = tau * 2 * t / STEP, tau * t / STEP
    sinks, climbs = max(sin(q + 0.45), 0) ** 1.3, max(-sin(q + 0.15), 0)
    p = {**STAND, "melt": {"Trail": 0.35 + 0.55 * climbs - 0.20 * sinks}, "move": STAND["move"] + V(0.012 * sin(slow), -0.034 * sin(q), 0), "turn": V(0, 0, 2.5 * sin(slow - 0.8)), "lift": V(0, 0.012 * climbs - 0.030 * sinks, 0.012), "nod": V(3 * sin(slow - 0.5), 7 + 3 * sin(q - 0.5), 3 * sin(slow))}
    return airy(p, q, 0.85, Billow=0.46 * sinks)


def hover(t):
    """It bobs on the spot, and looks about."""
    q = tau * 2 * t / LOOP
    p = {**STAND, "move": STAND["move"] + V(0, -0.024 * sin(q), 0), "turn": V(0, 0, 1.5 * sin(q / 2 - 0.8)), "lift": V(0, -0.012 * sin(q + 0.4), 0), "nod": V(9 * sin(q / 2), 1.5 * sin(q - 0.5), 2.5 * sin(q / 2 + 0.5)), "shut": shut(t, 1.44)}
    return airy(p, q, 0.60, Billow=0.13 * (1 + sin(q + 0.45)))


def path(times, values, start=0.0, end=0.0):
    """A smooth way through some values, with the speed it starts and ends at."""
    return CubicSpline(times, values, bc_type=((1, start), (1, end)))


# Onto the chair and off it again. It never stops on the way, so it comes in and leaves at the speed of its walk.
ON, OFF = 2.2, 1.8
DOWNWARD = -0.034 * tau * 2 / STEP
_on, _off = (0, 0.34, 0.66, 0.98, 1.30, 1.62, 1.92, ON), (0, 0.30, 0.60, 0.92, 1.28, OFF)
ALIGHT = path(_on, (BESIDE[0], 0.55, 0.35, 0.13, 0.015, 0, 0, 0), -1.1), path(_on, (0, 0.33, 0.71, 0.78, 0.69, 0.51, 0.31, 0.26), DOWNWARD), path(_on, (BESIDE[2], -0.09, 0.012, 0.018, 0.012, -0.023, 0, 0)), path(_on, (-90, -50, -12, -1, 0, 0, 0, 0))
LEAVE = path(_off, (0, 0.015, 0.12, 0.37, 0.60, BESIDE[0]), 0, 1.0), path(_off, (0.26, 0.42, 0.68, 0.76, 0.52, 0), 0, DOWNWARD), path(_off, (0, 0.020, 0.050, 0.040, -0.10, BESIDE[2])), path(_off, (0, 1, 6, 20, 58, 90))


def seat(t, side, up):
    """It drifts over from beside the chair and comes down like a sheet being laid. When it leaves, it is lifted like one, by its middle. side is 1 for its left."""
    x, y, z, yaw = (c(t) for c in (ALIGHT if up else LEAVE))
    go = drift(0)
    if up:
        # The air gets out from under it last of all, and then it fills up again.
        k = lambda at, way="soft", nod=(0, 0, 0), lift=(0, 0, 0), size=0.0, **melt: (at, {**HAPPY, "melt": melt, "nod": V(*nod) * (side, 1, side), "lift": V(*lift), "size": squash(size)}, way)  # noqa: E731
        p = through(
            t,
            (0, {**go, "move": V(0, 0, 0)}),
            k(0.32, nod=(0, 6, 5), lift=(0, 0.02, 0.01), Trail=0.70),
            k(0.72, nod=(4, -2, 8), lift=(0, 0.02, 0), Trail=0.05, Billow=0.32),
            k(1.22, nod=(0, -5, 2), lift=(0, 0.03, 0), Billow=1.0, Smile=0.2),
            k(1.58, nod=(0, -2, -2), Billow=0.32, Smile=1.0),
            k(1.88, nod=(0, 4, 0), lift=(0, -0.02, 0), size=-0.05, Billow=0.10, Sink=0.30, Smile=0.7),
            k(2.06, size=0.02),
            (ON, breathe(HAPPY, 0)),
        )
        lean = V(0, 0, side * (7 * bump(t, 0.20, 1.05) - 3 * bump(t, 1.05, 0.7)))
        wave = tau * 3 * t / ON
    else:
        k = lambda at, way="soft", nod=(0, 0, 0), lift=(0, 0, 0), size=0.0, **melt: (at, {**HAPPY, "melt": melt, "nod": V(*nod) * (side, 1, side), "lift": V(*lift), "size": squash(size)}, way)  # noqa: E731
        p = through(
            t,
            (0, breathe(HAPPY, 0)),
            k(0.14, size=-0.06, lift=(0, -0.02, 0)),
            k(0.42, nod=(0, -5, 0), lift=(0, 0.075, 0), size=0.03, Trail=0.45),
            k(0.80, nod=(6, 0, -6), lift=(0, 0.03, 0), Trail=0.15, Billow=0.38),
            k(1.30, nod=(2, 5, -3), Trail=0.30, Billow=0.42),
            (OFF, {**go, "move": V(0, 0, 0)}),
        )
        lean = V(0, 0, -side * 7 * bump(t, 0.35, 1.0))
        wave = tau * 2 * t / OFF
    much = 0.85 if t < (ON if up else OFF) else 0.0
    begins, ends = (drift(0), breathe(HAPPY, 0)) if up else (breathe(HAPPY, 0), drift(0))
    out = airy(p, wave, much)
    # It starts and ends on the wave of the clips before and after it.
    for at, near in ((ease(0.25, 0, t), begins), (ease((ON if up else OFF) - 0.30, ON if up else OFF, t), ends)):
        for n in ("Ripple A", "Ripple B"):
            out["melt"][n] += at * (near["melt"][n] - out["melt"][n])
    return {**out, "move": V(side * x, y - 0.26, z) + (p["move"] if up else 0 * p["move"]), "turn": V(side * yaw, 0, 0) + lean + go["turn"] * (ease(0.30, 0, t) if up else ease(OFF - 0.30, OFF, t))}


SEATED = {
    "Wait": (LOOP, lambda t: breathe(HAPPY, t)),
    "Fidget": (LOOP, lambda t: leak(SLACK, t)),
    "Drop": (0.72, collapse),
    "Grumble": (LOOP, lambda t: huff(CROSS, t)),
    "Patience": patience(HAPPY, SLACK, CROSS),
    "Served": (1.25, rise),
    "Eat": (3.10, trick),
}
STANDING = {
    "Walk": (STEP, drift),
    "Idle": (LOOP, hover),
    **{f"Hop {way} {name}": (ON if way == "up" else OFF, lambda t, side=side, up=way == "up": seat(t, side, up)) for way in ("up", "down") for name, side in (("left", 1), ("right", -1))},
}
STATES = {"seated": ("happy", SEATED), "standing": ("standing", STANDING)}


# The whole guest


def ghost(state="seated"):
    # Its folds are shaded by hand, so it needs no contact shade. The sheet has two sides, because it is open underneath.
    m = Patron((512, 1024), ao=0, rough={"matt": 0.9, "leaf": 0.9})
    m.exact = True
    around, red = columns(), coat(RED, 5, 0.04)
    cloth_, band, point, tie = {s: sheet(s, around) for s in (bell, sunk, fallen, billow, trail)}, napkin(), {s: bib(s) for s in (bell, sunk, heap, billow, trail)}, knot()
    rest, tip = cloth_[bell], point[bell]
    with m.joint("Body", (0, SEAT, 0)):
        with m.joint("Sheet", (0, SEAT, 0)):
            m.grid(rest[:2], SHADE, density=0.3, mat="leaf")
            m.grid(rest[1:19], cloth, crease=180, mat="leaf")
            m.grid(rest[18:], cloth, crease=180, planar=True, mat="leaf")
        with m.joint("Bib", (0, SEAT, 0)):
            m.grid(tip, red, crease=180)
        with m.joint("Head", NECK):
            with m.joint("Eyes", (0, 1.000, 0.200)):
                for P in OPEN_EYES:
                    m.grid(P, EYE, density=0.4)
            with m.joint("Napkin", (0, 0.914, 0)):
                for now, then in zip(band[0], band[2]):
                    m.grid(now, kerchief(now, then), crease=180)
                # On its own joint, so it leaves no contact shade on the cloth it moves away from.
                with m.joint("Knot", (0, 0.968, -0.270)):
                    m.grid(tie[0], red, crease=180)
        with m.joint("Hump", STOWED):
            a = np.linspace(0, tau, 21)
            P = np.array([STOWED + np.column_stack((r * np.sin(a), np.full(len(a), y), r * np.cos(a))) / 2 for r, y in MOUND])
            P[:, -1] = P[:, 0]
            m.grid(P, heaped, crease=180, density=2.0)
        m.socket("bubble", (0, 1.38, 0))
    with m.joint("Dinner", PLATE):
        m.socket("food", PLATE)
    share = lambda p: np.column_stack((1 - grip(p), grip(p)))  # noqa: E731
    m.bends = {"Sheet": ("Ghost", ["Body", "Head"], share), "Bib": ("Point", ["Body", "Head"], share)}

    def to(now, then):
        return carried([(now, then)])

    laid = sheet(cover, around)
    filled = lambda turn, k: fallen(turn, k, 1.0)  # noqa: E731
    wave = {f"Ripple {n}": lambda turn, k, late=late: ripple(turn, k, late) for n, late in (("A", 0.0), ("B", pi / 2))}
    m.melts = {
        "Sheet": {
            "Sink": to(rest, cloth_[sunk]),
            "Deflate": to(rest, cloth_[fallen]),
            "Billow": to(rest, cloth_[billow]),
            "Trail": to(rest, cloth_[trail]),
            "Drape": to(rest, unworn(rest, laid, COVER)),
            "Flap": to(rest, rest + sheet(filled, around) - cloth_[fallen]),
            **{k: to(rest, sheet(w, around)) for k, w in wave.items()},
        },
        "Bib": {
            "Slip": to(tip, point[sunk]),
            "Flop": to(tip, point[heap]),
            "Billow": to(tip, point[billow]),
            "Trail": to(tip, point[trail]),
            "Drape": to(tip, unworn(tip, bib(cover, laid, TUCKED), COVER)),
            "Flap": to(tip, tip + flap(point[heap])),
        },
        "Napkin": {name: carried(list(zip(band[0], band[i]))) for i, name in enumerate(("Slip", "Flop", "Flap"), 1)},
        "Knot": {"Slip": to(tie[0], tie[1]), "Flop": to(tie[0], tie[2])},
        "Eyes": {
            "Sink": to(OPEN_EYES, HALF_EYES),
            "Deflate": to(OPEN_EYES, SLITS),
            "Smile": to(OPEN_EYES, look(bell, glad, (0.092, 1.004), (0.062, 0.078), 0.05)),
            "Blink": to(OPEN_EYES, look(bell, lidded, (0.090, 1.004), (0.047, 0.085), 0.05)),
            "Blink Sink": to(OPEN_EYES, OPEN_EYES + look(sunk, lidded, (0.100, 0.872), (0.056, 0.068), -0.22, (0.45, 0.38)) - HALF_EYES),
            "Blink Deflate": to(OPEN_EYES, OPEN_EYES + look(heap, lidded, (0.116, 0.724), (0.054, 0.027), -0.10, (0.6, 0.56), 0.8) - SLITS),
        },
    }
    m.moods = {"happy": posed(HAPPY), "cross": posed(CROSS), "standing": posed(STAND)}
    write(m, {name: (long, lambda t, pose=pose: posed(pose(t)), *keyed) for name, (long, pose, *keyed) in STATES[state][1].items()})
    return m


__all__ = ["ghost"]

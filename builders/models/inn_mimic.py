"""A treasure chest that has sat down for dinner. The lid is its face, and the tongue does everything hands would do."""

from handpaint import V, Y, cos, ease, noise, np, pi, ramp, sin, spin, tau
from inn_acts import (
    HOP,
    LAND,
    LIFT,
    bump,
    hop,
    mix,
    patience,
    ring,
    squash,
    through,
    write,
)
from inn_motion import thud
from inn_shapes import SEAT, Patron, chain, closed, coat, course, dome, follow, skin

CRIMSON, GOLD, TOOTH, TONGUE, DARK = "c22f36", "e0a54c", "f6e4bf", "ec6f7c", "2c0a17"
# The mouth is above the table, which would hide the teeth of a lower box. The front stops short of a plate's rim.
MOUTH = SEAT + 0.360
WIDE, BACK, FRONT = 0.408, -0.212, 0.226
MID, DEEP = (FRONT + BACK) / 2, (FRONT - BACK) / 2
BAND, SQUARE = 0.052, 0.36
# The lid is a little larger than the box, so its teeth close outside.
OVER = 0.030
HINGE = V(0, MOUTH, BACK - 0.004)
# The lid's loaf: half its width and depth, where it starts, its height and how plump it is.
LOAF = dict(w=WIDE + OVER - 0.012, d=DEEP + OVER - 0.012, y=MOUTH + BAND - 0.004, high=0.222, square=SQUARE, z=MID, full=0.94)


# Paint. Strokes run the length of the chest, and its edges are rubbed paler.
LONG = (0.1, 1, 1)


def corner(s, w=WIDE, d=DEEP):
    """1 on the upright corners of the chest."""
    return ease(0.79, 0.885, np.minimum(np.abs(s.w[:, 0]) / w, np.abs(s.w[:, 2] - MID) / d))


def walls(s):
    """Crimson boards, deeper towards the foot and paler down the corners."""
    return coat(CRIMSON, 1, 0.07, along=LONG, pale=lambda s: 0.30 * corner(s), deep=lambda s: 0.42 * ease(MOUTH - 0.13, SEAT + 0.03, s.w[:, 1]))(s)


def loaf(s):
    """The lid catches the light along its crown."""
    return coat(CRIMSON, 2, 0.07, along=LONG, pale=lambda s: 0.26 * ease(0.62, 1.0, s.n[:, 1]) + 0.12 * corner(s, WIDE + OVER, DEEP + OVER))(s)


def gold(across, seed=3):
    """Painted metal with a pale top edge and a deep lower one. Its shadows stay warm. across(s) runs from 0 to 1 over a band."""

    def paint(s):
        k, under = across(s), ease(0.25, -0.8, s.n[:, 1])
        return coat(GOLD, seed, 0.08, along=LONG, high="f6c978", low="93501f", pale=lambda s: 0.60 * ease(0.66, 0.95, k) * (1 - under) + 0.10, deep=lambda s: 0.42 * ease(0.40, 0.04, k) + 0.45 * under)(s)

    return paint


def rubbed(s):
    """Gold that is pale all over, for narrow rims."""
    return gold(lambda s: np.full(len(s.p), 0.86))(s)


def hollow(s):
    """The dark of the mouth, a little redder towards its rim."""
    return ramp(np.abs(s.w[:, 1] - MOUTH), (0.0, "4e1530"), (0.05, "38102a"), (0.13, DARK)) * (1 + 0.05 * noise(s.w, 8, 6)[:, None])


def band(m, y, out, w=WIDE, d=DEEP, thick=0.012, e=0.005, under=True):
    """A flat strap of gold round the chest, standing out from the walls."""
    a, b = out, out + thick
    rows = [(a - 0.006, y), (b - e, y), (b, y + e), (b, y + BAND - e), (b - e, y + BAND), (a - 0.006, y + BAND)][0 if under else 1 :]
    with m.turning():
        skin(m, [(w + o, d + o, h, SQUARE, MID) for o, h in rows], gold(lambda s: (s.w[:, 1] - y) / BAND), crease=50, density=0.7)


def over(x, n):
    """Points of the loaf from its front edge over the top to its back edge, this far from its middle."""
    w, d, y, high, square, z, full = LOAF.values()
    q = np.arccos((abs(x) / w) ** (1 / full)) * (1 - (1 - np.linspace(0, 1, 240)) ** 3)
    k, s = np.cos(q) ** full, square + (1 - square) * (q / (pi / 2)) ** 1.5
    far = d * k * np.maximum(1 - (abs(x) / (w * k)) ** (2 / s), 0) ** (s / 2)
    up = y + high * np.sin(q) ** full
    p = np.column_stack((np.full(480, x), np.r_[up, up[::-1]], z + np.r_[far, -far[::-1]]))
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]
    step = np.diff(p, axis=0)
    size = np.linalg.norm(step, axis=1)
    # Closer together where it bends.
    bend = np.arccos(np.clip((step[1:] * step[:-1]).sum(1) / np.maximum(size[1:] * size[:-1], 1e-12), -1, 1))
    walk = np.r_[0, np.cumsum(size + 0.16 * np.r_[0, bend])]
    at = np.linspace(0, walk[-1], n)
    return np.column_stack([np.interp(at, walk, p[:, i]) for i in range(3)])


def strap(m, x, half=0.050, n=33):
    """A broad flat band over the lid from front to back. Both ends run into the rim."""
    e, high = 0.005, 0.011
    # Several points across, so that it curves with the lid that way too.
    across = [(-half, -0.004), (-half, high - 0.004), *((u, high) for u in np.linspace(-half + e, half - e, 5)), (half, high - 0.004), (half, -0.004)]
    rows = []
    for u, lift in across:
        p = over(x + u, n)
        side, along = over(x + u + 1e-3, n) - over(x + u - 1e-3, n), np.gradient(p, axis=0)
        up = np.cross(side, along)
        rows.append(p + lift * up / np.linalg.norm(up, axis=1)[:, None])
    # Paler along both edges, because either may face the light.
    with m.turning():
        m.grid(np.array(rows), gold(lambda s: 0.45 + 0.52 * np.abs(s.w[:, 0] - x) / half, 4), crease=50, density=0.8, flip=True)


def tooth(m):
    """A big blunt cone."""
    part = m.part()
    h, r = 0.108, 0.050
    root = lambda s: s.p[:, 1] / h  # noqa: E731
    part.lathe([(r * 0.99, -0.008), (r * 0.84, h * 0.40), (r * 0.53, h * 0.74), (r * 0.25, h * 0.95), (0, h)], 13, coat(TOOTH, 5, 0.05, pale=lambda s: 0.30 * ease(0.30, 1.0, root(s)), deep=lambda s: 0.30 * ease(0.75, -0.05, root(s)), low="b98a4e"), shape=lambda a, q, y: (q * np.sin(a), y, 0.62 * q * np.cos(a)))
    return part


def box(m):
    foot = 0.945
    skin(m, [(0, 0, SEAT + 0.001, SQUARE, MID), (WIDE * foot + 0.007, DEEP * foot + 0.007, SEAT + 0.001, SQUARE, MID)], coat(CRIMSON, 1), planar=True, density=0.3)
    skin(m, [(WIDE * foot, DEEP * foot, SEAT + 0.001, SQUARE, MID), (WIDE, DEEP, MOUTH - 0.004, SQUARE, MID)], walls)
    # The rim turns in and the walls run down into the dark.
    skin(m, [(WIDE - 0.034, DEEP - 0.034, MOUTH - 0.17, SQUARE, MID), (WIDE - 0.028, DEEP - 0.028, MOUTH - 0.010, SQUARE, MID)], hollow, inside=True, density=0.4)
    skin(m, [(0, 0, MOUTH - 0.165, SQUARE, MID), (WIDE - 0.03, DEEP - 0.03, MOUTH - 0.165, SQUARE, MID)], hollow, inside=True, planar=True, density=0.2)
    skin(m, [(WIDE + 0.004, DEEP + 0.004, MOUTH - 0.001, SQUARE, MID), (WIDE - 0.026, DEEP - 0.026, MOUTH - 0.001, SQUARE, MID), (WIDE - 0.030, DEEP - 0.030, MOUTH - 0.014, SQUARE, MID)], rubbed, crease=50, density=0.5)
    band(m, SEAT + 0.001, 0.0, WIDE * foot, DEEP * foot, under=False)
    band(m, MOUTH - BAND, 0.0)


def lid(m):
    w, d = WIDE + OVER, DEEP + OVER
    closed(m, dome(*(LOAF[k] for k in ("w", "d", "y", "high", "square", "z")), full=LOAF["full"], rows=12), loaf, thinner=True, crease=80)
    band(m, MOUTH + 0.001, OVER - 0.012)
    for x in (-0.300, 0.300):
        strap(m, x)
    skin(m, [(w - 0.010, d - 0.010, MOUTH + 0.002, SQUARE, MID), (w - 0.046, d - 0.046, MOUTH + 0.002, SQUARE, MID)], rubbed, inside=True, crease=50, density=0.5)
    skin(m, dome(w - 0.044, d - 0.044, MOUTH + 0.002, 0.20, SQUARE, MID, rows=4), hollow, inside=True, density=0.3)


# The tongue, from inside the mouth. It lies out on the table beside the plate, short of the next plate round the corner.
OUT = [(-0.150, 0.735, -0.13), (-0.150, 0.806, 0.00), (-0.152, 0.858, 0.12), (-0.176, 0.860, 0.208), (-0.226, 0.831, 0.288), (-0.274, 0.799, 0.358), (-0.304, 0.786, 0.420), (-0.314, 0.786, 0.462)]
# With its head down it lolls further out along the same line.
LOLL = [(-0.150, 0.660, -0.085), (-0.150, 0.760, -0.055), *OUT[1:3], (-0.206, 0.842, 0.258), (-0.253, 0.814, 0.328), (-0.291, 0.790, 0.392), (-0.313, 0.787, 0.448), (-0.324, 0.788, 0.496)]
# Curled up behind its teeth, stretched over the plate, and thrown up in the air.
IN = [(-0.150, 0.700, -0.13), (-0.150, 0.700, -0.05), (-0.150, 0.700, 0.03), (-0.150, 0.712, 0.11), (-0.150, 0.775, 0.160), (-0.150, 0.838, 0.125), (-0.150, 0.858, 0.055), (-0.150, 0.858, -0.015), (-0.150, 0.854, -0.08)]
REACH = [(-0.150, 0.790, -0.04), (-0.150, 0.838, 0.04), (-0.148, 0.876, 0.12), (-0.136, 0.910, 0.20), (-0.112, 0.944, 0.280), (-0.078, 0.964, 0.350), (-0.044, 0.960, 0.412), (-0.018, 0.932, 0.456), (0.000, 0.888, 0.486)]
UP = [(-0.150, 0.735, -0.13), (-0.150, 0.800, -0.03), (-0.150, 0.850, 0.07), (-0.156, 0.880, 0.15), (-0.180, 0.925, 0.215), (-0.215, 0.985, 0.255), (-0.250, 1.050, 0.270), (-0.275, 1.110, 0.260), (-0.285, 1.165, 0.230)]
# Standing, it hangs over the front of the box.
HANG = [(-0.150, 0.735, -0.13), (-0.150, 0.800, -0.04), (-0.150, 0.848, 0.05), (-0.152, 0.866, 0.14), (-0.160, 0.862, 0.225), (-0.170, 0.810, 0.288), (-0.176, 0.735, 0.308), (-0.180, 0.655, 0.312), (-0.182, 0.580, 0.314)]
# Swung up beside the lid before it slaps down, where a high camera sees it.
WHIP = [(-0.150, 0.760, -0.02), (-0.150, 0.815, 0.04), (-0.152, 0.856, 0.11), (-0.162, 0.872, 0.19), (-0.215, 0.862, 0.330), (-0.285, 0.886, 0.392), (-0.345, 0.946, 0.412), (-0.390, 1.022, 0.396), (-0.415, 1.100, 0.352)]
# Which of the nine points of a curve belong to the room. The first four stay inside the box and move with it.
FREE = 4
# How far each point goes when the end of the tongue is lifted.
TIP = np.array([0, 0, 0, 0, 0, 0.06, 0.28, 0.62, 1.0])[:, None]


def even(points, n=9):
    """The same curve as n points, evenly spaced."""
    p, far = course(points, 24)
    return np.column_stack([np.interp(np.linspace(0, far[-1], n), far, p[:, i]) for i in range(3)])


CURVES = {"out": even(OUT), "hang": even(HANG), "up": even(UP)} | {k: np.array(v) for k, v in dict(loll=LOLL, curled=IN, reach=REACH, whip=WHIP).items()}

# Poses. The size, place and turn of the box, how far the lid is open and how far it leans, the shares of the curves
# that the tongue follows, and how far its end is lifted off them. A tongue that is tied lies still on the table while the
# box moves, and one that is not goes along with the box. It draws in as it slips back into the mouth.
PLAIN = dict(size=V(1, 1, 1), move=V(0, 0, 0), turn=V(0, 0, 0), lid=0.0, lean=0.0, tongue={"out": 1.0}, tip=V(0, 0, 0), tied=1.0, long=1.0)
HAPPY = {**PLAIN, "lid": 40.0}
# It slumps over the edge of the plate, and its foot comes off the seat behind. The lid is clamped, with the teeth outside.
CROSS = {**PLAIN, "turn": V(3, 16, 7), "move": V(0, 0.129, -0.03), "lid": 5.0, "lean": -2.6, "tongue": {"loll": 1.0}}
# On the way there: the lid droops and the front end grows heavy.
RESTLESS = {**mix(HAPPY, CROSS, 0.30), "lid": 24.0, "tongue": {"out": 0.4, "loll": 0.6}}
FLOOR = V(0, -SEAT, 0)
PROUD = {**PLAIN, "move": FLOOR, "lid": 34.0, "tongue": {"hang": 1.0}}
# Between two hops, with the mouth shut.
AFOOT = {**PLAIN, "move": FLOOR, "lid": 4.0, "tongue": {"curled": 1.0}, "tied": 0.0, "long": 0.6}


def tongue(m):
    """A fat slab with one soft pale stroke down its middle, deep sides and a deep root."""
    at, long, wide, thick = V(*OUT[0]), course(OUT)[1][-1], lambda k: 0.088 + 0.008 * min(1, 2 * k), 0.033

    def paint(s):
        # By its place on the tongue and not by the way it faces, so no line shows where links overlap.
        u, up, k = ((s.p - at) / (0.096, thick, long)).T
        c = coat(TONGUE, 7, 0.05, along=lambda w: np.column_stack((0.09 * u, 0.06 * k, 0 * k)), pale=lambda s: 0.42 * ease(0.62, 0.10, np.abs(u + 0.12)) * ease(-0.1, 0.45, up) * ease(0.25, 0.55, k), deep=lambda s: 0.48 * ease(0.62, 1.0, np.abs(u)) + 0.32 * ease(0.30, 0.0, k) + 0.30 * ease(0.0, -0.5, up))
        return c(s)

    return chain(m, "Tongue", at, long, 10, wide, lambda k: thick, paint, square=0.62, tip=2.2, last=lambda m, at: m.socket("food", at + V(0, 0.05, 0)))


def posed(tongue, p):
    """The joints of a pose. Opening the lid lifts and pushes its hinge forward, so it clears the back of the chair."""
    R, arm, sum_ = spin(*p["turn"]), {}, 0.0
    for name, share in p["tongue"].items():
        if share < 1e-4:
            continue
        points = CURVES[name] + TIP * p["tip"]
        # The curves are drawn at the height of the seat.
        still = (points[FREE:] - V(0, SEAT, 0) - p["move"] + (FLOOR if p["move"][1] < -0.2 else 0)) @ R / p["size"] + V(0, SEAT, 0)
        points[FREE:] += p["tied"] * (still - points[FREE:])
        # Halves of two curves would make a shorter one, so it is their bends that are mixed.
        laid, sum_ = follow(tongue, points, R.T @ Y), sum_ + share
        arm = mix(arm, laid, share / sum_) if arm else laid
    arm[tongue.names[0]] |= {"scale": V(1, 1, 1) * p["long"]}
    lift = V(0, 0.045, 0.062) * np.interp(p["lid"], (8, 40, 70), (0, 1, 1.4))
    return {"Body": {"translation": p["move"], "rotation": tuple(p["turn"]), "scale": p["size"]}, "Lid": {"translation": lift, "rotation": (0, -p["lid"], p["lean"])}, **arm}


def breathe(p, t, long, lick=None):
    """The lid breathes, and now and then the end of the tongue curls up and pats back down."""
    q = tau * t / long
    return {**p, "lid": p["lid"] + 8 * sin(q), "size": squash(0.026 * (0.5 - 0.5 * cos(q + 0.5))), "turn": p["turn"] + V(1.5 * sin(q + 0.8), 0, 1.2 * cos(q)), "tip": bump(t, 0.50 * long, 0.34 * long) * (V(0.010, 0.120, -0.045) if lick is None else lick)}


def slap(p, t, *lands, up="whip"):
    """The tongue swings up and slaps down. The whole chest rises with it and drops, and the lid rattles."""
    k, hit = sum(thud(t, at - 0.42, 0.42) for at in lands), sum(ring(t, at) for at in lands)
    return {**p, "tongue": mix(p["tongue"], {up: 1.0}, k), "lid": p["lid"] + max(0.0, 9 * hit), "move": p["move"] + V(0, 0.030 * k - 0.016 * hit, 0), "turn": p["turn"] + V(0, 2.4 * hit - 2 * k, 2.5 * k - 1.6 * hit), "size": squash(0.03 * k - 0.050 * hit)}


def drum(p, t, *lands):
    """The end of the tongue taps the table like impatient fingers."""
    hit = sum(ring(t, at, 3, 12) for at in lands)
    return {**p, "tip": sum(thud(t, at - 0.21, 0.21) for at in lands) * V(-0.035, 0.105, 0.015), "lid": p["lid"] + 3 * hit, "size": squash(-0.018 * hit)}


def huff(p, t, start, long=0.46, hard=1.0):
    """The lid lifts and slams. The whole chest hops with it, because that is all a seat with its back to us shows."""
    k, hit = thud(t, start, long), ring(t, start + long)
    return {**p, "lid": p["lid"] + 21 * hard * k + max(0.0, 4 * hard * hit), "move": p["move"] + V(0, 0.040 * hard * k, 0), "turn": p["turn"] - V(0, 3 * hard * k, 0), "size": squash(hard * (0.045 * k - 0.062 * hit))}


def clap(t):
    """The lid claps shut and bounces once, and the whole chest slumps over its plate."""
    shaken = ring(t, 0.30, 3.0, 8.0) * ease(0.72, 0.55, t)
    gasp = {**mix(HAPPY, CROSS, 0.14), "lid": 44.0, "tongue": {"out": 0.35, "loll": 0.40, "whip": 0.25}}
    p = through(t, (0, RESTLESS), (0.13, gasp, "spring"), (0.30, {**CROSS, "lid": 2.0}, "fall"), (0.41, {**CROSS, "lid": 16.0}, "spring"), (0.53, {**CROSS, "lid": 3.5}, "fall"), (0.72, CROSS))
    return {**p, "size": squash(-0.075 * shaken), "turn": p["turn"] + V(0, 3.0 * shaken, 0)}


def jump(t, rest, high=0.090):
    """A crouch, a jump with the lid flung open and the tongue in the air, and a landing."""
    k = lambda u, **kw: (u, {**rest, **kw})  # noqa: E731
    return through(t, k(0.00), k(0.15, size=squash(-0.110), lid=20.0), (*k(0.36, size=squash(0.080), lid=64.0, move=V(0, high, 0), turn=V(0, -4, 0), tongue={"up": 1.0}), "spring"), (*k(0.55, size=squash(-0.090), lid=54.0, turn=V(0, 2, 0)), "fall"), k(0.74, size=squash(0.030), lid=42.0), k(1.10))


# One loop of the walk is one hop. It takes this long and covers this far, and it is off the floor between these times.
STEP, STRIDE, OFF, ON = 2 / 3, 0.80, 0.12, 0.50


def bounce(t):
    """One hop of the walk, seen by someone who goes along with it at an even speed."""
    u = float(np.clip((t - OFF) / (ON - OFF), 0, 1))
    wide = float(through(t, (0, 0), (OFF - 0.02, 0), (0.27, 1, "spring"), (0.38, 1), (ON + 0.02, 0, "fall"), (STEP, 0)))
    # The tongue unrolls as the lid opens, its end lagging behind, and is back inside before the lid shuts.
    lick = float(through(t, (0, 0), (OFF, 0), (0.29, 1, "spring"), (0.35, 1), (ON - 0.02, 0), (STEP, 0)))
    crouch = ease(0, 0.09, t) * ease(OFF + 0.05, OFF, t)
    hit = sum(ring(t + k * STEP, ON, 3.2, 7.5) for k in (0, 1))
    return {
        **AFOOT,
        "lid": AFOOT["lid"] + 60 * wide + max(0.0, 5 * hit),
        "tongue": {"curled": 1 - lick, "up": lick},
        "long": AFOOT["long"] + (1 - AFOOT["long"]) * lick,
        "tip": V(0, -0.10, 0.10) * bump(t, OFF, 0.20) + V(-0.02, 0.05, -0.07) * bump(t, 0.26, 0.20),
        "move": FLOOR + V(0, 4 * 0.17 * u * (1 - u), STRIDE * (u - t / STEP)),
        "turn": V(0, -15 * sin(pi * u) * (1 - 1.7 * u), 0),
        "size": squash(-0.12 * crouch + 0.09 * sin(pi * u) - 0.15 * hit),
    }


def seat(t, side, up):
    """Up onto the chair from beside it, or down again. side is 1 to come from the guest's left. On the floor it is ready to walk."""
    p = hop(t, side, up)
    crouch, air, hit = p.pop("crouch"), p.pop("air"), p.pop("hit")
    leap = (0.27, 66, "spring"), (LAND - 0.08, 64), (LAND + 0.02, 3, "fall")
    lid = through(t, (0, 4), (LIFT - 0.03, 4), *leap, (LAND + 0.10, 20), (HOP, 40)) if up else through(t, (0, 40), (LIFT - 0.03, 26), *leap, (LAND + 0.08, 10), (HOP, 4))
    # How far out the tongue is, in the air and on the table.
    lick = float(through(t, (0, 0), (LIFT, 0), (0.29, 1, "spring"), (LAND - 0.10, 1), (LAND - 0.01, 0), (HOP, 0)))
    laid = ease(LAND + 0.07, HOP, t) if up else ease(LIFT - 0.02, 0, t)
    return {
        **PLAIN,
        "tied": float(t >= LAND if up else t <= LIFT),
        "lid": float(lid),
        "tongue": {"curled": 1 - lick - laid, "up": lick, "out": laid},
        "long": AFOOT["long"] + (1 - AFOOT["long"]) * max(lick, min(1.0, 1.5 * laid)),
        "move": p["move"],
        # The seat gives a little under one end, and the floor does not.
        "turn": p["turn"] + V(0, -6 * air + 3 * hit * up, side * (7 * air - 3 * hit * up)),
        "size": squash(-0.16 * crouch + 0.10 * air - 0.17 * hit),
    }


def eat(t):
    """Gape, drag the food in, snap, chew twice and swallow."""
    gape, pull = {**HAPPY, "lid": 62.0, "turn": V(0, 6, 0), "move": V(0, 0.013, 0), "tongue": {"reach": 1.0}}, {**HAPPY, "lid": 60.0, "turn": V(0, -3, 0), "move": V(0, 0.006, 0.012), "tongue": {"curled": 1.0}}
    shut = {**pull, "lid": 1.0, "turn": V(0, 0, 0), "move": V(0, 0, 0)}
    chew = lambda lean: {**shut, "lid": 17.0, "turn": V(0, -1.5, lean), "size": squash(0.040)}  # noqa: E731
    bite = lambda lean: {**shut, "turn": V(0, 1, lean), "size": squash(-0.050)}  # noqa: E731
    return through(
        t,
        (0, HAPPY),
        (0.28, {**gape, "tip": V(0, 0.070, 0)}),
        (0.40, gape, "fall"),
        (0.52, gape),
        (0.86, pull),
        (0.97, {**shut, "size": squash(-0.080)}, "fall"),
        (1.12, {**shut, "size": squash(0.02)}),
        (1.30, chew(3.5)),
        (1.44, bite(1.5), "fall"),
        (1.62, chew(-3.5)),
        (1.76, bite(-1.5), "fall"),
        (1.98, {**shut, "size": squash(0.070), "turn": V(0, -4, 0), "move": V(0, 0, 0.018)}),
        (2.14, {**shut, "size": squash(-0.020)}),
        (2.40, {**HAPPY, "lid": 54.0, "tongue": {"curled": 0.5, "out": 0.5}}),
        (2.80, HAPPY),
    )


# One length for the three loops, so the game can blend along them as patience runs out.
LOOP = 3.2


def seated(p):
    return {
        "Wait": (LOOP, lambda t: p(breathe(HAPPY, t, LOOP))),
        "Fidget": (LOOP, lambda t: p(huff(drum(RESTLESS, t, 0.42, 0.66, 0.90, 1.14), t, 1.90, 0.60, 0.5))),
        "Drop": (0.72, lambda t: p(clap(t))),
        "Grumble": (LOOP, lambda t: p(huff(slap(CROSS, t, 0.50, 0.98), t, 2.00))),
        "Patience": patience(HAPPY, RESTLESS, CROSS, p),
        "Served": (1.1, lambda t: p(jump(t, HAPPY))),
        "Eat": (2.8, lambda t: p(eat(t))),
    }


def standing(p):
    return {
        "Walk": (STEP, lambda t: p(bounce(t))),
        "Idle": (LOOP, lambda t: p(breathe(PROUD, t, LOOP, V(0.015, 0.030, 0.090)))),
        **{f"Hop {way} {name}": (HOP, lambda t, side=side, up=way == "up": p(seat(t, side, up))) for way in ("up", "down") for name, side in (("left", 1), ("right", -1))},
    }


STATES = {"seated": ("happy", seated), "standing": ("proud", standing)}


def mimic(state="seated"):
    # Tall, for the long strips that run round the chest.
    m = Patron((512, 1024))
    fang = tooth(m)
    with m.joint("Body", (0, SEAT, 0)):
        box(m)
        for x, k in ((-0.310, 0.94), (0.010, 0.94), (0.230, 0.94)):
            m.place(fang, (x, MOUTH - 0.004, FRONT - 0.026), None, V(1, 1, 1) * k)
        with m.turning():
            limb = tongue(m)
        with m.joint("Lid", HINGE):
            lid(m)
            for x in (-0.300, -0.100, 0.100, 0.300):
                m.place(fang, (x, MOUTH + 0.010, FRONT + OVER - 0.040), np.diag((1.0, -1.0, -1.0)))
        m.socket("bubble", (0, 1.34, 0))
    p = lambda pose: posed(limb, pose)  # noqa: E731
    m.moods = {"happy": p(HAPPY), "cross": p(CROSS), "proud": p(PROUD)}
    write(m, STATES[state][1](p))
    return m


__all__ = ["mimic"]

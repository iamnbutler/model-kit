"""A gorgon in sunglasses, for everyone's safety. Her snakes stand out like the leaves of a palm while she's happy, sag as she waits, and end up as wet hair. They do the eating, so she has no hands."""

from handpaint import V, Y, cos, ease, lay, noise, np, pi, shade, sin, spin, tau, unit
from inn_acts import LAND, LIFT, bump, hop, mix, patience, ring, squash, through, write
from inn_motion import turns
from inn_shapes import SEAT, Patron, ball, closed, coat, course, rounded

# Quieter than they look: the lights of the game push them up.
SNAKE, PALE, DEEP, LIME, MOSS, DRESS, SHADE, GLASS, EYE = "378a84", "7fc2a8", "1f5f74", "98ae3c", "4f7a3c", "e4ddd8", "a9a6c4", "1f1c20", "141618"
# Her head, and how far it tips back to look up at a high camera.
HEAD, R, TIP = V(0, 0.965, -0.005), 0.172, -20
PLATE = V(0, 0.768, 0.51)


# The snakes. Each one is a curve of eight points from the crown to the tip of its head.
# Which way each one grows, in degrees from the front, and where it hangs when it is limp. The gap in front leaves room for her face.
# The first three are on her left: a front, a side and a back one. The other three mirror them.
GROW, HANG = np.array([47, 99, 152, -152, -99, -47]), np.array([62, 108, 153, -153, -108, -62])
PAIR, LEFT = np.array([0, 1, 2, 2, 1, 0]), np.sign(GROW)
OUT, ACROSS = (np.array([(f(np.radians(a)), 0, g(np.radians(a))) for a in GROW]) for f, g in ((sin, cos), (cos, lambda a: -sin(a))))


def fan(angles, rows, bend=0.0):
    """Six curves that leave the crown in their own directions. rows gives how far out and how high the points of a front, a side and a back snake are."""
    out = []
    for a, pair in zip(angles, PAIR):
        r, y = np.array(rows[pair], float).T
        turn = np.radians(a + np.sign(a) * bend)
        out.append(np.column_stack((r * np.sin(turn), y, r * np.cos(turn) + HEAD[2])))
    return np.array(out)


def shorter(rows, k):
    return [(r * k, y) for r, y in rows]


def pairs(front, side, back):
    """Six curves in the room from the three on her left."""
    return np.array([np.array((front, side, back)[k]) * (s, 1, 1) for k, s in zip(PAIR, LEFT)])


# Proud: up from the crown, out, and over, with the head lifted at the end. All of them bend away from her face.
_star = [(-0.030, 1.080), (0.030, 1.150), (0.100, 1.204), (0.178, 1.219), (0.254, 1.202), (0.318, 1.180), (0.368, 1.182), (0.410, 1.202)]
STAR = fan(GROW, (shorter(_star, 0.88), _star, _star), np.array([0, 0, 1, 4, 5, 3, 0, -4]))
# Limp: over the crown and straight down. Those behind stay in front of the back of the chair.
_sides = [(-0.030, 1.080), (0.045, 1.128), (0.125, 1.122), (0.183, 1.050), (0.204, 0.955), (0.206, 0.855), (0.222, 0.765), (0.262, 0.690)]
_behind = [(-0.030, 1.080), (0.045, 1.128), (0.120, 1.125), (0.172, 1.060), (0.190, 0.975), (0.192, 0.890), (0.190, 0.810), (0.188, 0.735)]
LIMP = fan(HANG, (_sides, _sides, _behind))
# Halfway: they arch over like a weeping palm. The two behind rest their chins on the back of the chair.
_weep = [(-0.030, 1.080), (0.034, 1.143), (0.098, 1.184), (0.168, 1.182), (0.230, 1.142), (0.276, 1.078), (0.300, 1.005), (0.306, 0.934)]
_lean = [(-0.030, 1.080), (0.034, 1.143), (0.095, 1.176), (0.155, 1.166), (0.206, 1.126), (0.243, 1.076), (0.275, 1.032), (0.310, 1.002)]
DROOP = fan(GROW * 0.6 + HANG * 0.4, (shorter(_weep, 0.94), _weep, _lean))
# Thrown up for joy.
_up = [(-0.030, 1.080), (0.030, 1.156), (0.082, 1.232), (0.134, 1.306), (0.188, 1.368), (0.236, 1.406), (0.276, 1.420), (0.312, 1.416)]
PROUD = fan(GROW, (shorter(_up, 0.9), _up, _up))
# At the plate: the front pair and the pair at the sides come round, and the pair behind comes over the top of her head. Those two have to roll over, or their eyes would be below.
BITE = pairs(
    [(-0.022, 1.080, -0.020), (0.030, 1.155, 0.022), (0.090, 1.225, 0.085), (0.145, 1.240, 0.175), (0.170, 1.190, 0.275), (0.155, 1.100, 0.360), (0.120, 0.985, 0.415), (0.080, 0.870, 0.450)],
    [(-0.030, 1.080, 0.000), (0.035, 1.155, -0.004), (0.130, 1.225, 0.006), (0.235, 1.220, 0.065), (0.300, 1.150, 0.175), (0.290, 1.055, 0.305), (0.205, 0.960, 0.410), (0.100, 0.880, 0.490)],
    [(-0.014, 1.080, 0.020), (0.016, 1.155, -0.026), (0.046, 1.250, -0.044), (0.074, 1.335, 0.028), (0.090, 1.335, 0.160), (0.088, 1.240, 0.305), (0.068, 1.080, 0.425), (0.040, 0.890, 0.515)],
)
OVER = np.array([0, 0, -133, 133, 0, 0])
# A limp snake that lifts its chin to push her glasses back up.
NUDGE = LIMP[0].copy()
NUDGE[4:8] = (0.206, 0.962, 0.112), (0.222, 0.878, 0.150), (0.198, 0.850, 0.204), (0.138, 0.892, 0.226)

# How freely each point swings with the head of its snake, and how much of the way it goes along when her own head moves.
FREE = np.array([0, 0, 0.05, 0.16, 0.36, 0.60, 0.84, 1.0])
FIRM = np.linspace(1, 0.72, 8)[:, None]


def sway(hair, side=0.0, up=0.0, out=0.0):
    """Swing the snakes to their own left, up and outward, most of all at the head. An amount is one number, six for the snakes, eight for the points along each, or both."""
    hair = hair.copy()
    for amount, way in ((side, ACROSS), (up, np.tile(Y, (6, 1))), (out, OUT)):
        amount = np.asarray(amount, float)
        amount = np.broadcast_to(amount[:, None] if amount.shape == (6,) else amount, (6, 8))
        hair += (FREE * amount)[:, :, None] * way[:, None]
    return hair


def behind(hair):
    """The back of the chair stops those that hang behind her."""
    hair = hair.copy()
    hair[..., 2] = np.maximum(hair[..., 2], -0.1765 - 0.25 * ease(0.95, 1.05, hair[..., 1]))
    return hair


def glance(hair, yaw, nod=0.0):
    """Turn the heads of the snakes about their necks: to their left and down, in degrees."""
    hair = hair.copy()
    for c, way, a, b in zip(hair, OUT, *(np.broadcast_to(k, 6) for k in (yaw, nod))):
        turn = np.degrees(np.arctan2(way[0], way[2]))
        c[6:] = c[5] + (c[6:] - c[5]) @ (spin(turn + a, b) @ spin(turn).T).T
    return hair


# Each snake turns at six joints, evenly spaced up to its neck. Beyond the last one its head keeps its shape. To give every point
# to the right joint, they are made straight and flat, like the spokes of a wheel.
LONG, HEADS, JOINTS, START, HIGH = 0.53, 0.127, 6, 0.14, 1.10
LINK = (LONG - HEADS) / (JOINTS - 1)
NAMES = [[f"Snake {i + 1}{'ABCDEF'[j]}" for j in range(JOINTS)] for i in range(6)]
ROOTS = V(0, HIGH, 0) + START * OUT


def thick(k):
    """Fat at the root, a little neck, then a round head."""
    return (np.interp(k, (0, 0.20, 0.70), (0.044, 0.047, 0.041)) + 0.018 * ease(0.68, 0.88, k)) * rounded(k, 0.86)


def hold(p):
    """How much of each point every joint holds. It passes over from one to the next like the weights of a smooth curve, so a bend has no elbow."""
    along = p @ OUT.T
    off = np.linalg.norm(p[:, None] * (1, 0, 1) - along[:, :, None] * OUT, axis=2) + (along < 0)
    i = off.argmin(1)
    k = np.clip((along[np.arange(len(p)), i] - START) / LINK - 0.5, -0.5, JOINTS - 0.5)
    far = np.abs(k[:, None] - np.arange(-1, JOINTS + 1))
    share = np.where(far < 0.5, 0.75 - far**2, 0.5 * np.maximum(1.5 - far, 0) ** 2)
    # The first and the last one also take what would go to joints beyond them.
    share[:, 1] += share[:, 0]
    share[:, -2] += share[:, -1]
    out = np.zeros((len(p), 6, JOINTS))
    out[np.arange(len(p)), i] = share[:, 1:-1]
    return out.reshape(len(p), -1)


def lie(i, curve, roll=0.0):
    """The joints of a snake that lies along a curve. It stretches to the length of the curve, and rolls over by so many degrees on its way to the head."""
    p, far = course(curve, 10)
    stops = np.r_[np.linspace(0, far[-1] - HEADS, JOINTS), far[-1]]
    q = np.column_stack([np.interp(stops, far, p[:, k]) for k in range(3)])
    step = np.diff(q, axis=0)
    long = np.linalg.norm(step, axis=1)
    ways = step / long[:, None]
    was, side, sides = ways[0], ACROSS[i] - ways[0] * (ways[0] @ ACROSS[i]), []
    for way in ways:
        # The smallest turn from one link to the next carries the side along, so its back stays on top.
        axis = np.cross(was, way)
        side = side + np.cross(axis, side) + np.cross(axis, np.cross(axis, side)) / (1 + max(was @ way, -0.9))
        side = unit(side - way * (way @ side))
        was = way
        sides.append(side)
    rest, turn, out = np.column_stack((ACROSS[i], Y, OUT[i])).T, np.eye(3), {}
    for j, (way, side) in enumerate(zip(ways, sides)):
        a = np.radians(roll) * (j + 1) / JOINTS
        side = cos(a) * side + sin(a) * np.cross(way, side)
        now = np.column_stack((side, np.cross(way, side), way)) @ rest
        out[NAMES[i][j]] = {"translation": q[0] - ROOTS[i] if j == 0 else (long[j - 1] - LINK) * OUT[i], "rotation": turns([turn.T @ now])[0]}
        turn = now
    return out


# Poses. "nod" turns her head and "lift" moves it, with her snakes. "slip" is how far her glasses have slid down, and "jump" how far they are off her nose.
HAPPY = {"melt": {}, "move": V(0, 0, 0), "turn": V(0, 0, 0), "size": V(1, 1, 1), "nod": V(0, 0, 0), "lift": V(0, 0, 0), "hair": STAR, "roll": np.zeros(6), "slip": 0.0, "jump": 0.0, "bite": 1.0}
WILT = {**HAPPY, "hair": DROOP, "slip": 0.30, "nod": V(0, 2, 0)}
CROSS = {**HAPPY, "hair": LIMP, "slip": 1.0, "nod": V(0, 4, 0)}
# On her feet she floats just off the floor, if she has any feet.
HOVER = 0.046
STAND = {**HAPPY, "move": V(0, HOVER - SEAT, 0)}


def posed(p):
    H = spin(*p["nod"])
    out = {
        "Body": {"translation": p["move"], "rotation": tuple(p["turn"]), "scale": p["size"]},
        "Head": {"translation": p["lift"], "rotation": turns([H @ spin(0, TIP, 0)])[0]},
        "Glasses": {"translation": V(0, 0.8, 0.6) * p["jump"], "rotation": tuple(p["slip"] * V(0, 13, -7))},
        "Dinner": {"scale": V(1, 1, 1) * p["bite"]},
        "melt": p["melt"],
    }
    for i, c in enumerate(p["hair"]):
        along = HEAD + p["lift"] + (c - HEAD) @ H.T
        out |= lie(i, c + FIRM * (along - c), p["roll"][i])
    return out


# Motion

# One length for the three loops, so the game can blend along them as patience runs out.
LOOP = 3.2
# How far behind the crown each point of a snake moves, in seconds.
LAG = 0.16 * np.linspace(0, 1, 8)
PHASE = np.array([0.0, 2.2, 4.1, 5.4, 1.1, 3.3])


def plateau(t, start, end, up=0.16, down=0.22):
    return ease(start, start + up, t) * ease(end, end - down, t)


def drifting(t, much=1.0, period=LOOP):
    """How far each snake drifts sideways and up as if in slow water. All of them are where they started at the start of the loop."""
    q = lambda k, late: np.sin(tau * k * (t - LAG[None]) / period + late[:, None]) - np.sin(tau * k * (0 - LAG[None]) / period + late[:, None])  # noqa: E731
    return much * (0.028 * q(1, PHASE) + 0.012 * q(2, 1.7 * PHASE)), much * 0.016 * q(2, 2.3 * PHASE)


# When each snake has a look round, and which way.
LOOKS = np.array([(0.35, 1), (1.75, -1), (1.00, 1), (2.20, 1), (0.15, 1), (1.30, -1)])


def looking(hair, t, looks=LOOKS, long=0.95, wide=48):
    k = np.array([plateau(t, a, a + long) for a, _ in looks])
    return glance(sway(hair, 0.030 * k * looks[:, 1], 0.034 * k), wide * k * looks[:, 1], -8 * k)


def wait(t):
    """Her snakes sway, and one after the other has a look round."""
    q = tau * t / LOOP
    side, up = drifting(t)
    return {**HAPPY, "hair": looking(sway(STAR, side, up), t), "nod": V(6 * sin(q), 1.5 * sin(2 * q), 2 * sin(q + 0.5) - 2 * sin(0.5)), "size": squash(0.012 * sin(2 * q))}


def sag(t):
    """Two by two her snakes pull themselves up to look for their dinner, and sink again. Her glasses slide, until she tosses her head and puts them back."""
    q = tau * t / LOOP
    lifts = [((0.25, 1.05), (0, 3)), ((0.95, 1.75), (4, 2)), ((1.55, 2.20), (1, 5))]
    up, drop = np.zeros(6), np.zeros(6)
    for (a, b), who in lifts:
        for n, i in enumerate(who):
            a_, b_ = a + 0.07 * n, b + 0.07 * n
            up[i] += float(through(t, (0, 0), (a_, 0), (a_ + 0.26, 1.0, "spring"), (b_ - 0.20, 0.92), (b_, 0, "fall"), (LOOP, 0)))
            drop[i] += ring(t, b_, 2.6, 6.5) * ease(LOOP, LOOP - 0.25, t)
    toss = float(through(t, (0, 0), (2.18, 0), (2.32, 0.55), (2.46, -1.0, "spring"), (2.72, 0.18), (2.95, 0), (LOOP, 0)))
    late = np.array([float(through(max(t - k, 0), (0, 0), (2.18, 0), (2.32, 0.4), (2.48, -1.0, "spring"), (2.74, 0.45), (2.94, -0.10), (3.06, 0), (LOOP, 0))) for k in 0.5 * LAG])
    side, high = drifting(t, 0.45)
    hair = DROOP + (0.92 * up)[:, None, None] * (STAR - DROOP)
    hair = sway(hair, side, high - 0.045 * drop[:, None] - 0.075 * late * np.cos(np.radians(GROW))[:, None], 0.02 * drop[:, None])
    hair = glance(hair, 42 * up * np.array([1, -1, 1, 1, 1, -1]), -10 * up)
    slip = float(through(t, (0, 0.30), (2.10, 0.72), (2.34, 0.80), (2.46, -0.10, "spring"), (2.60, 0.02), (LOOP, 0.30)))
    return {**WILT, "hair": hair, "slip": slip, "nod": WILT["nod"] + V(5 * sin(q), 13 * toss, 2.5 * sin(q)), "turn": V(0, 2.5 * toss, 0), "size": squash(0.012 * sin(2 * q) - 0.03 * toss)}


def flop(t):
    """All six give up at once. They slap down round her face, and her glasses slide off her nose."""
    hair = through(t, (0, DROOP), (0.10, DROOP + 0.42 * (STAR - DROOP), "spring"), (0.30, LIMP, "fall"), (0.70, LIMP))
    done = ease(0.70, 0.55, t)
    hit = np.array([ring(t - k, 0.30, 2.6, 7.0) for k in 0.5 * LAG]) * done
    # They bounce off her and swing.
    hair = sway(hair, 0.045 * np.array([1, -1, 1, 1, -1, 1])[:, None] * np.array([bump(t - k, 0.30, 0.38) for k in LAG]) * done, 0.030 * np.maximum(hit, 0) * (t > 0.31), 0.075 * np.abs(hit) * (t > 0.31))
    return {
        **CROSS,
        "hair": hair + ease(0.20, 0.30, t) * (behind(hair) - hair),
        "slip": float(through(t, (0, 0.30), (0.10, 0.0, "spring"), (0.29, 0.10), (0.40, 1.28, "fall"), (0.50, 0.86), (0.60, 1.05), (0.70, 1.0))),
        "nod": V(0, float(through(t, (0, 2), (0.10, -7, "spring"), (0.30, 13, "fall"), (0.44, 1), (0.58, 5.5), (0.70, 4))), 0),
        "size": squash(float(through(t, (0, 0), (0.10, 0.055, "spring"), (0.30, -0.075, "fall"), (0.44, 0.025), (0.58, -0.008), (0.70, 0)))),
    }


def mope(t):
    """Wet hair. One snake lifts its chin and pushes her glasses back up. They slide down again, and she shakes her head."""
    q = tau * t / LOOP
    reach = float(through(t, (0, 0), (0.20, 0), (0.50, 1.0), (0.98, 1.0), (1.26, 0, "fall"), (LOOP, 0)))
    push = float(through(t, (0, 0), (0.56, 0), (0.74, 1.0, "spring"), (0.98, 1.0), (1.26, 0, "fall"), (LOOP, 0)))
    slip = float(through(t, (0, 1.0), (0.56, 1.0), (0.74, 0.0, "spring"), (1.42, 0.06), (1.56, 0.42, "fall"), (1.76, 0.46), (1.90, 1.08, "fall"), (2.02, 1.0), (LOOP, 1.0)))
    shake = lambda u: bump(u, 2.02, 0.98) * sin(tau * 2.6 * (u - 2.02))  # noqa: E731
    swing = np.array([shake(t - k) for k in LAG]) * ease(LOOP, LOOP - 0.2, t)
    fell = ring(t, 1.26, 2.6, 6.0) * ease(2.2, 1.9, t)
    hair = LIMP.copy()
    hair[0] += reach * (NUDGE - LIMP[0]) + push * FREE[:, None] * V(0.004, 0.066, -0.014)
    # Hair swings the way her head has just been, so round her and not out to the sides.
    hair = sway(hair, -0.085 * swing[None] + 0.004 * np.sin(q + PHASE)[:, None] - 0.004 * np.sin(PHASE)[:, None], 0.030 * np.abs(swing)[None], 0.030 * np.abs(swing)[None] + 0.040 * np.abs(fell) * np.eye(6)[0][:, None])
    sigh = bump(t, 1.10, 0.95)
    return {**CROSS, "hair": behind(hair), "slip": slip, "nod": CROSS["nod"] + V(11 * shake(t), -5 * push - 2.5 * sigh, -3 * push + 2 * sin(q) ** 2), "size": squash(0.040 * sigh - 0.02 * bump(t, 1.75, 0.5))}


def cheer(t):
    """Dinner is here. Her snakes shoot up and dance, and her glasses jump off her nose."""
    hair = through(t, (0, STAR), (0.12, STAR + 0.40 * (DROOP - STAR)), (0.34, PROUD, "spring"), (0.72, STAR + 0.80 * (PROUD - STAR)), (1.04, STAR), (1.25, STAR))
    dance = np.array([bump(t - k, 0.26, 0.86) * sin(tau * 3.1 * (t - k - 0.26)) for k in LAG]) * ease(1.25, 1.10, t)
    hit = ring(t, 0.56, 2.8, 7.0) * ease(1.25, 1.05, t)
    return {
        **HAPPY,
        "hair": sway(hair, 0.085 * dance[None]),
        "move": V(0, 0.075 * float(through(t, (0, 0), (0.12, 0), (0.33, 1, "spring"), (0.56, 0, "fall"), (1.25, 0))), 0),
        "size": squash(float(through(t, (0, 0), (0.12, -0.10), (0.32, 0.08, "spring"), (0.56, 0, "fall"), (1.25, 0))) - 0.055 * hit),
        "nod": V(7 * bump(t, 0.30, 0.9) * sin(tau * 3.1 * (t - 0.30)), float(through(t, (0, 0), (0.12, 4), (0.34, -9, "spring"), (0.62, 3), (0.85, 0), (1.25, 0))), 0),
        "jump": float(through(t, (0, 0), (0.17, 0), (0.40, 0.085, "spring"), (0.64, 0, "fall"), (0.72, 0.014), (0.79, 0, "fall"), (1.25, 0))),
        "slip": 0.45 * bump(t, 0.62, 0.42),
        "melt": {"Flare": 0.8 * bump(t, 0.24, 0.42) + 0.25 * max(hit, 0)},
    }


# The order in which they bite, and when. They take a sixth of dinner each. AIM is where they bite, from the middle of a whole roast chicken.
BITES = {0: 0.60, 4: 0.84, 2: 1.08, 5: 1.32, 1: 1.56, 3: 1.80}
AIM = np.array([(s * (0.065, 0.085, 0.035)[k], 0.088, (-0.055, -0.005, 0.030)[k]) for k, s in zip(PAIR, LEFT)])


def feast(t):
    """They all look at dinner. Then they strike one after the other, while she sits and waits politely, and each takes its own bite."""
    hair, over, dip = [], [], 0.0
    ready = STAR + 0.20 * (PROUD - STAR)
    for i in range(6):
        at, n = BITES[i], list(BITES).index(i)
        # Dinner gets smaller with every bite, and they never touch the plate.
        mark = PLATE + np.maximum(AIM[i] * (1 - n / 6), (-1, 0.084, -1))
        bite = BITE[i] + FREE[:, None] * (mark - BITE[i][7])
        # Rearing back like a cobra, with its head towards the plate.
        rear = ready[i] + 0.30 * (BITE[i] - ready[i]) + FREE[:, None] * V(0, 0.030, 0)
        full = STAR[i] + 0.35 * (PROUD[i] - STAR[i])
        hair.append(through(t, (0, STAR[i]), (0.32, rear), (at - 0.17, rear + 0.10 * (ready[i] - bite)), (at, bite, "fall"), (at + 0.08, bite), (at + 0.36, full, "spring"), (max(at + 0.62, 2.35), full), (max(at + 0.92, 2.72), STAR[i]), (3.0, STAR[i])))
        over.append(OVER[i] * float(through(t, (0, 0), (at - 0.17, 0), (at, 1), (at + 0.08, 1), (at + 0.32, 0), (3.0, 0))))
        dip += bump(t, at - 0.06, 0.24)
    # Those that have had theirs chew with their heads up.
    chew = np.array([plateau(t, BITES[i] + 0.34, 2.60) * sin(tau * 3.4 * (t - BITES[i])) for i in range(6)])
    hair = glance(sway(np.array(hair), 0, 0.020 * chew), 0, 16 * chew)
    left = 1 - sum(float(ease(at - 0.01, at + 0.07, t)) for at in BITES.values()) / 6
    down = plateau(t, 0.10, 2.35, 0.3, 0.45)
    return {**HAPPY, "hair": hair, "roll": np.array(over), "nod": V(0, 7 * down + 1.5 * dip, 0), "slip": 0.22 * down, "size": squash(-0.010 * dip + 0.030 * bump(t, 2.25, 0.60)), "bite": max(left, 0.001)}


# One loop of the walk takes this long and covers this far. Her hem sways twice in it, and every snake has one look round.
STEP, STRIDE = 2.0, 2.40
AWAY = np.array([(0.30, 1), (1.00, -1), (0.55, -1), (1.18, 1), (0.10, -1), (0.80, 1)])
# At this speed they stream back a little, and those in front most.
STREAM = STAR + FREE[:, None] * V(0, 0.012, -0.050)


def glide(t):
    """She floats along at an even speed. Her hem swings from side to side below her, and her snakes look round in different directions."""
    q = tau * 2 * t / STEP
    side, up = drifting(t, 0.8, STEP)
    bob = np.array([sin(2 * (q - tau * 2 * k / STEP) - 0.6) for k in LAG])
    return {
        **STAND,
        "move": STAND["move"] + V(0.010 * sin(q), 0.018 * sin(2 * q), 0),
        "turn": V(0, 5, -2.5 * sin(q)),
        "nod": V(3 * sin(q - 0.5), -4 + 1.5 * sin(2 * q - 0.8), 2.5 * sin(q - 0.4)),
        "hair": looking(sway(STREAM, side, up - 0.014 * bob[None]), t, AWAY, 0.80, 50),
        "size": squash(0.028 * sin(2 * q + 0.5)),
        "melt": {"Sway": 0.95 * sin(q - 0.7), "Drag": 0.55 + 0.30 * cos(2 * q - 0.8), "Flare": 0.35 * (1 - sin(2 * q + 0.5))},
    }


def linger(t):
    """She floats on the spot, and her snakes keep watch."""
    q = tau * t / LOOP
    side, up = drifting(t)
    return {**STAND, "move": STAND["move"] + V(0, 0.011 * sin(2 * q), 0), "turn": V(3 * sin(q), 0, 1.5 * sin(q)), "nod": V(9 * sin(q - 0.4), 1.5 * sin(2 * q), 2 * sin(q)), "hair": looking(sway(STAR, side, up), t), "melt": {"Sway": 0.45 * sin(q - 0.6), "Flare": 0.12 * (1 - sin(2 * q))}}


def seat(t, side, up):
    """Up onto the chair from beside it, or down again. Her skirt opens as she comes down, and her snakes trail behind and flop over when she lands."""
    p, whole = hop(t, side, up, 0.20), 0.70
    crouch, air, hit = p["crouch"], p["air"], p["hit"]
    u = float(np.clip((t - LIFT) / (LAND - LIFT), 0, 1))
    w = u if up else 1 - u
    a, b = (glide(0), wait(0)) if up else (wait(0), glide(0))
    k = ease(0.02, 0.60, t)
    base = mix({n: v for n, v in a.items() if n != "melt"}, {n: v for n, v in b.items() if n != "melt"}, k)
    melt = {n: (1 - k) * a["melt"].get(n, 0.0) + k * b["melt"].get(n, 0.0) for n in ("Sway", "Drag", "Flare")}
    # They hang back as she rises, float up as she falls, and slap down after she has landed.
    late = np.array([float(through(max(t - q, 0), (0, 0), (0.10, 0.03), (0.24, -0.085, "spring"), (LAND - 0.03, 0.105), (LAND + 0.10, -0.095, "fall"), (LAND + 0.18, 0.030), (LAND + 0.24, -0.008), (whole, 0))) for q in 0.4 * LAG]) * ease(whole, whole - 0.10, t)
    return {
        **base,
        # As she bends forward she rises a little, or the front of her hem would go through the floor.
        "move": p["move"] + V(0, (1 - w) * (a if up else b)["move"][1] + (1 - w) * SEAT + 0.026 * crouch, 0),
        "turn": p["turn"] + base["turn"] + V(0, 8 * crouch - 8 * air + 4 * hit, side * 6 * air * (1 if up else -1)),
        "size": base["size"] * squash(-0.12 * crouch + 0.08 * air - 0.13 * hit),
        "hair": sway(base["hair"], 0, late[None], -0.25 * np.minimum(late, 0)[None]),
        "jump": base["jump"] + 0.030 * bump(t, LAND - 0.04, 0.20),
        "melt": {"Sway": melt["Sway"], "Drag": melt["Drag"] + 0.7 * air * (1 if up else 0.6), "Flare": melt["Flare"] + 1.1 * bump(t, LAND - 0.17, 0.30) + 0.35 * max(hit, 0)},
    }


SEATED = {
    "Wait": (LOOP, wait),
    "Fidget": (LOOP, sag),
    "Drop": (0.70, flop),
    "Grumble": (LOOP, mope),
    "Patience": patience(HAPPY, WILT, CROSS),
    "Served": (1.25, cheer),
    "Eat": (3.0, feast),
}
STANDING = {
    "Walk": (STEP, glide),
    "Idle": (LOOP, linger),
    **{f"Hop {way} {name}": (0.70, lambda t, side=side, up=way == "up": seat(t, side, up)) for way in ("up", "down") for name, side in (("left", 1), ("right", -1))},
}
STATES = {"seated": ("happy", SEATED), "standing": ("standing", STANDING)}


# Parts

# Her dress from the hem up: half its width and depth, its height above the seat and its middle.
BELL = [(0.0, 0.0, 0.010, 0.010), (0.225, 0.196, 0.002, 0.010), (0.250, 0.216, 0.020, 0.010), (0.246, 0.212, 0.060, 0.008), (0.212, 0.184, 0.150, 0.004), (0.166, 0.148, 0.250, 0.0), (0.118, 0.108, 0.345, 0.0), (0.076, 0.072, 0.420, 0.0), (0.0, 0.0, 0.450, 0.0)]


def dress(m):
    """One plain white bell, brushed down its fall. It is cool under her head and towards the hem, which has a paler edge."""

    def cloth(s):
        turn, y = np.arctan2(s.w[:, 0], s.w[:, 2]), s.w[:, 1] - SEAT
        fine = noise(np.column_stack((0.24 * np.sin(turn), 0.10 * y, 0.24 * np.cos(turn))), 58, 46, 2)
        c = shade(s.fill(DRESS), 0.035 * noise(s.w, (5, 8, 5), 6, 2) + 0.010 * fine)
        c = lay(c, SHADE, (0.52 * ease(0.60, -0.25, s.n[:, 1]) * ease(0.34, 0.03, y) + 0.40 * ease(0.26, 0.40, y)) * (1 + 0.08 * fine))
        return lay(c, "fbf6ee", 0.55 * ease(0.013, 0.022, y) * ease(0.044, 0.028, y) * (1 + 0.3 * fine))

    closed(m, [(w, d, SEAT + y, 1.0, z) for w, d, y, z in BELL], cloth, split=0.75, n=36, crease=180)


def low(p):
    """1 at the hem and 0 where the dress is narrow."""
    return ease(0.31, 0.0, p[:, 1] - SEAT)[:, None] ** 1.2


HEMS = {
    # The hem swings to her left, and rises on that side as a bell does.
    "Sway": lambda p: p + low(p) * np.column_stack((np.full(len(p), 0.075), 0.115 * p[:, 0] + 0.012, 0 * p[:, 0])),
    # It trails behind.
    "Drag": lambda p: p + low(p) * np.column_stack((0 * p[:, 0], 0.010 - 0.100 * p[:, 2], np.full(len(p), -0.062))),
    # Air opens it, but not at the back, where the chair is.
    "Flare": lambda p: p + low(p) * np.column_stack((0.20 * p[:, 0], np.full(len(p), 0.020), 0.20 * np.maximum(p[:, 2], 0))),
}


def scales(i):
    """One plain colour, brushed along the snake. It is paler along its back and cool below."""

    def paint(s):
        along, off = (s.w - ROOTS[i]) @ OUT[i], (s.w - ROOTS[i]) @ ACROSS[i]
        fine = noise(np.column_stack((off, s.w[:, 1] - HIGH, 0.10 * along + i)), 62, 43, 2)
        c = shade(s.fill(SNAKE), 0.060 * noise(np.column_stack((off, s.w[:, 1], along + i)), 7, 3, 2) + 0.034 * fine)
        c = lay(c, PALE, 0.36 * ease(0.30, 1.0, s.n[:, 1] + 0.12 * fine) * ease(0.02, 0.12, along))
        # Where they meet on her crown it is darker.
        return lay(c, DEEP, 0.52 * ease(0.12, -0.90, s.n[:, 1]) + 0.30 * ease(0.11, 0.0, along))

    return paint


def snake(m, i):
    at = lambda k: ROOTS[i] + LONG * k * OUT[i]  # noqa: E731
    # Its head has 20 sides, because that outline shows most, and its body 14. Some corners of the body's rings share their place.
    head = np.linspace(0, tau, 21)
    body = np.round(np.linspace(0, 14, 21)) / 14 * tau
    # The rings are closest where it bends most in her clips: over her crown and behind its head.
    k = np.array([0, 0.100, 0.145, 0.180, 0.220, 0.265, 0.305, 0.350, 0.400, 0.455, 0.515, 0.575, 0.620, 0.675, 0.725, 0.760, 0.805, 0.855, 0.895, 0.940, 0.975, 0.992, 1.0])
    P = np.array([at(q) + thick(q) * (np.outer(np.cos(a), ACROSS[i]) + np.outer(np.sin(a), Y)) for q in k for a in (head if q > 0.78 else body,)])
    P[:, -1] = P[:, 0]
    m.grid(P, scales(i), crease=180)
    # Two dot eyes on top of its head, where a high camera sees them. Like buttons, their edges stand up from it, so they stay round.
    b = np.linspace(0, tau, 17)
    for s in (-1, 1):
        q = pi / 2 - s * 0.56
        n, c = cos(q) * ACROSS[i] + sin(q) * Y, -sin(q) * ACROSS[i] + cos(q) * Y
        mid = at(0.89) + thick(0.89) * n
        P = np.array([mid + up * n + 0.0135 * j * (np.outer(np.cos(b), c) + np.outer(np.sin(b), OUT[i])) for j, up in ((1.0, -0.0045), (0.90, 0.0030), (0.0, 0.0055))])
        P[:, -1] = P[:, 0]
        m.grid(P, EYE, density=0.4)


def glasses(m):
    """A pair of very large round sunglasses. They turn a little round her face, and their arms run back into her hair, so they show from the side."""

    def lens(s):
        """A soft glint near the top tells dark glass from a hole."""
        x, y = s.p[:, 0] - np.sign(s.p[:, 0]) * 0.086, s.p[:, 1] - 0.010
        along, across = x * 0.74 - y * 0.67, x * 0.67 + y * 0.74
        return lay(s.fill(GLASS), "8b97a8", 0.80 * ease(0.010, 0.002, np.abs(across - 0.030) - 0.006) * ease(0.044, 0.030, np.abs(along)))

    b = np.linspace(0, tau, 27)
    for s in (-1, 1):
        a = np.radians(20) * s
        mid, right, out = V(s * 0.086, 0.010, 0.168), V(cos(a), 0, -sin(a)), V(sin(a), 0, cos(a))
        P = np.array([mid + up * out + r * (np.outer(np.cos(b), right) + np.outer(np.sin(b), Y)) for r, up in ((0.070, -0.022), (0.082, -0.014), (0.084, 0.000), (0.080, 0.009), (0.052, 0.013), (0.0, 0.015))])
        P[:, -1] = P[:, 0]
        m.grid(P, lens, crease=60)
        # Their ends narrow and sink into her head.
        t, thin = np.radians(np.linspace(44, 122, 9)) * s, np.r_[np.ones(6), 0.92, 0.72, 0.30]
        arm = np.array([np.column_stack(((R + up * thin) * np.sin(t), 0.024 + dy * thin, (R + up * thin) * np.cos(t))) for dy, up in ((-0.011, -0.004), (-0.011, 0.012), (0.011, 0.012), (0.011, -0.004))])
        m.grid(arm if s > 0 else arm[:, ::-1], GLASS, density=0.4, crease=40)
    m.tube([(-0.020, 0.030, 0.196), (0, 0.036, 0.200), (0.020, 0.030, 0.196)], 0.011, GLASS, 8, smooth=False, density=0.4)


def gorgon(state="seated"):
    m = Patron((512, 1024), ao=0)
    m.exact = True
    skin = coat(LIME, 5, 0.035, along=(1, 0.14, 1), dry=0.016, pale=lambda s: 0.22 * ease(0.2, 0.9, s.n[:, 1]))
    # Darker below, and up where the snakes grow.
    face = lambda s: lay(skin(s), MOSS, 0.45 * ease(0.05, -0.90, s.n[:, 1]) + 0.34 * ease(0.115, 0.170, s.w[:, 1] - HEAD[1]))  # noqa: E731
    with m.joint("Body", (0, SEAT, 0)):
        dress(m)
        with m.joint("Head", HEAD):
            ball(m, HEAD, R, face, n=26)
            with m.joint("Glasses", HEAD), m.at(HEAD):
                glasses(m)
        with m.joint("Snakes", (0, HIGH, 0)):
            for i in range(6):
                snake(m, i)

        def link(i, j):
            with m.joint(NAMES[i][j], ROOTS[i] + j * LINK * OUT[i]):
                if j + 1 < JOINTS:
                    link(i, j + 1)
                else:
                    # Where it bites.
                    m.socket(f"snout {i + 1}", ROOTS[i] + LONG * OUT[i])

        for i in range(6):
            link(i, 0)
        m.socket("bubble", (0, 1.44, 0))
    with m.joint("Dinner", PLATE):
        m.socket("food", PLATE)
    m.bends = {"Snakes": ("Snakes", [n for one in NAMES for n in one], hold)}
    m.melts = {"Body": HEMS}
    m.moods = {"happy": posed(HAPPY), "cross": posed(CROSS), "standing": posed(STAND)}
    write(m, {name: (long, lambda t, pose=pose: posed(pose(t)), *keyed) for name, (long, pose, *keyed) in STATES[state][1].items()})
    return m


__all__ = ["gorgon"]

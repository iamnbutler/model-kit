"""A skeleton in a bow tie. It keeps its head while it's happy, and loses it onto the plate when it's kept waiting."""

from handpaint import V, cos, ease, lay, noise, np, pi, shade, sin, spin, tau
from inn_acts import LAND, LIFT, bump, hop, mix, patience, ring, squash, through, write
from inn_motion import matrix, shut, swing, thud, turns
from inn_shapes import SEAT, TABLE, Patron, ball, coat, power

# Warm and a little deep, so it stands apart from white plates and the ghost.
IVORY, PALE, SHADE, RED, DARK, HOLE = "e6d2ac", "f7ead0", "b9a8b4", "d8322c", "2b2426", "1d181b"
# Half the skull. It is small enough to leave the plate in view when it sits with its back to us.
SKULL = V(0.246, 0.232, 0.236)
# Where the middle of the skull rests on the neck, and how far it tips back to look up at a high camera.
HEAD, TIP = V(0, 1.030, -0.020), -21
# The face is a little flatter than the rest of the skull, so its sockets look the same way. It is flattest round the nose. A flat brow would cut the top off the ball from behind.
FLAT, FRONT = 0.216, V(0, -sin(np.radians(15)), cos(np.radians(15)))
# The middle of the left socket on the face, and how wide it is. The outer sides hang a little, or they would slant upwards and look angry from above.
SOCKET, WIDE, HANG = V(0.096, -0.006, 0), 0.069, 0.22


def dome(way):
    """Points of the skull in the directions given: an egg with a flatter face."""
    way = way / np.linalg.norm(way, axis=-1)[..., None]
    out = 1 / np.linalg.norm(way / SKULL, axis=-1)
    face = np.maximum(way @ FRONT, 1e-3) / FLAT
    return way * ((1 / out) ** 10 + face**10)[..., None] ** (-1 / 10)


def onto(x, y, lift=0.0):
    """Points on the face at x and y, lifted off it."""
    z = np.full(np.shape(x), FLAT)
    for _ in range(90):
        way = np.stack((x, y, z), -1)
        z = z * np.linalg.norm(dome(way), axis=-1) / np.linalg.norm(way, axis=-1)
    return np.stack((x, y, z + lift), -1)


# Paint


def under(s):
    return ease(0.15, -0.85, s.n[:, 1])


# Ivory, brushed and cool where it turns under. The strokes run round a rib and across a hand.
RIB = coat(IVORY, 4, 0.045, along=(0.1, 1, 0.1), dry=0.034, high=PALE, low=SHADE, pale=lambda s: 0.34 * ease(0.66, 1.0, np.hypot(s.n[:, 0], s.n[:, 2])), deep=lambda s: 0.55 * under(s))
KNUCKLE = coat(IVORY, 6, 0.045, along=(0.1, 1, 1), dry=0.034, high=PALE, low=SHADE, pale=lambda s: 0.30 * ease(0.45, 1.0, s.n[:, 1]), deep=lambda s: 0.55 * under(s))
CLOTH = coat(RED, 5, 0.045, along=(0.1, 1, 1), pale=lambda s: 0.22 * ease(0.62, 1.0, s.n[:, 1]), deep=lambda s: 0.30 * under(s))
BARREL = coat(DARK, 3, 0.05, along=(0.1, 1, 0.1), high="6a5a58", pale=lambda s: 0.26 * ease(0.2, 0.9, s.n[:, 1]))


def head(s, tone=IVORY):
    """Plain smooth bone. Brush lines would look like combed hair from behind. It has hardly any shade of its own, because it ends up on its side. Its brow is pale, and that faces the light either way."""
    c = shade(s.fill(tone), 0.030 * noise(s.p, (4, 5, 4), 4, 1))
    c = lay(c, SHADE, 0.16 * under(s))
    c = lay(c, PALE, 0.34 * ease(0.35, 1.0, s.n @ V(0, 0.70, 0.71)))
    # It sinks in a little round each socket.
    x = np.abs(s.p[:, 0]) - SOCKET[0]
    far = np.hypot(x, s.p[:, 1] - SOCKET[1] + HANG * x) / WIDE
    return lay(c, "a58d78", 0.34 * ease(1.42, 0.98, far) * (s.p[:, 2] > 0.05))


def enamel(s):
    """A tooth, paler than the skull, with soft edges."""
    c = shade(s.fill(PALE), 0.04 * noise(s.p, 14, 8, 2))
    return lay(c, "b59a78", 0.42 * ease(0.62, 1.0, np.maximum(np.abs(2 * s.u - 1), np.abs(2 * s.v - 1))))


def pit(s):
    """The dark of a socket, with a little light at its lower edge."""
    return lay(shade(s.fill(HOLE), 0.10 * noise(s.p, 12, 9, 2)), "5b4448", 0.34 * ease(-0.35, -1.0, (s.p[:, 1] - SOCKET[1]) / WIDE))


# Parts. The skull is built about its own middle, with its face to +Z.


def skull(m):
    turn = np.linspace(0, tau, 37)
    rise = np.radians(np.r_[-90, np.arange(-80, 81, 10), 90])
    P = dome(np.array([np.column_stack((cos(e) * np.sin(turn), np.full(37, sin(e)), cos(e) * np.cos(turn))) for e in rise]))
    P[0], P[-1] = P[0].mean(0), P[-1].mean(0)
    P[:, -1] = P[:, 0]
    m.grid(P[:11], head, crease=180)
    m.grid(P[10:], head, crease=180, planar=True)


def oval(m, at, size, paint, n=24, high=0.005, hang=0.0):
    b = np.linspace(0, tau, n + 1)
    # Flush with the skull along the top, so no dark edge shows from behind.
    proud = lambda k: ease(1.0, -0.2, k * np.sin(b))  # noqa: E731
    P = np.array([onto(at[0] + size[0] * k * np.cos(b), at[1] + size[1] * k * np.sin(b) - hang * size[0] * k * np.cos(b), 0.0008 + up * high * proud(k)) for k, up in ((1.0, 0.0), (0.93, 0.7), (0.6, 1.0), (0.0, 1.0))])
    P[:, -1] = P[:, 0]
    m.grid(P, paint, density=0.6)


def face(m):
    oval(m, (0, -0.066), (0.016, 0.019), HOLE, 12, 0.004)
    # A dark mouth with five teeth in it, a little apart so they show at true size. It goes on under the skull, for when the jaw drops.
    smile = lambda x: 0.75 * x**2  # noqa: E731
    k = np.linspace(-1, 1, 13)
    rows = [(0.098, 0.030, 1), (0.108, 0.024, 1), (0.112, 0.008, 1), (0.112, -0.030, 1), (0.108, -0.058, 0.4), (0.104, -0.082, 0), (0.092, -0.098, 0)]
    m.grid(np.array([onto(w * k, y - 0.124 + bend * smile(w * k), 0.003) for w, y, bend in rows]), HOLE, density=0.5, flip=True)
    U, W = np.meshgrid(np.sin(np.linspace(-1.5, 1.5, 7)), np.sin(np.linspace(-1.5, 1.5, 6)))
    up = 0.019 * ((1 - np.abs(U) ** 4) * (1 - np.abs(W) ** 4)) ** 0.5
    for i in range(-2, 3):
        x = 0.0435 * i + 0.0182 * U
        m.grid(onto(x, -0.124 + smile(0.0435 * i) + 0.0245 * W, 0.002) + up[..., None] * V(0, 0, 1), enamel, density=0.8, crease=180)


def jaw(m):
    """A square jaw, narrower than the skull, so its outline is a light bulb and not a ball."""
    rows = [(0.030, 0.026, -0.273), (0.076, 0.064, -0.270), (0.104, 0.090, -0.255), (0.116, 0.102, -0.228), (0.119, 0.105, -0.196), (0.117, 0.100, -0.150)]
    a = np.linspace(0, tau, 25)
    P = np.array([np.column_stack((w * power(np.sin(a), 0.7), np.full(25, y), 0.094 + d * power(np.cos(a), 0.7))) for w, d, y in rows])
    P = np.concatenate((np.repeat(P[:1].mean(1, keepdims=True), 25, 1), P))
    P[:, -1] = P[:, 0]
    rim = lambda s: lay(head(s), PALE, 0.5 * ease(-0.166, -0.152, s.p[:, 1]))  # noqa: E731
    m.grid(P, rim, crease=180)
    # Its rim turns in under the teeth, over a dark mouth.
    lip = np.array([np.column_stack((w * power(np.sin(a), 0.7), np.full(25, y), 0.094 + d * power(np.cos(a), 0.7))) for w, d, y in ((0.117, 0.100, -0.150), (0.112, 0.094, -0.138), (0.098, 0.080, -0.136))])
    lip[:, -1] = lip[:, 0]
    m.grid(lip, rim, crease=180)
    m.grid(np.concatenate((lip[-1:], np.repeat(lip[-1:].mean(1, keepdims=True) - V(0, 0.03, 0), 25, 1))), HOLE, density=0.4, crease=180)


# The knot of the bow tie. Its ends sweep back round the neck and reach past the skull, so they show from above and behind.
BOW = V(0, 0.748, 0.136)


def bow(m, s):
    """One end of the bow tie: a fat round cushion, as deep as it is high, so it is never a thin line from the side."""
    k = np.sin(np.linspace(0, pi / 2, 15)) ** 1.15
    high = (0.030 + 0.074 * ease(-0.10, 0.72, k)) * np.sqrt(np.maximum(1 - np.maximum((k - 0.66) / 0.34, 0) ** 2.3, 0))
    a = np.linspace(0, tau, 23)
    P = np.array([np.column_stack((np.full(23, s * (0.016 + 0.330 * q)), h * np.sin(a) - 0.052 * q, 0.96 * h * np.cos(a) - 0.190 * q**1.4)) for q, h in zip(k, high)])
    P[:, -1] = P[:, 0]
    # It gathers towards the knot.
    m.grid(P + BOW, lambda c: lay(CLOTH(c), "8e1a24", 0.50 * ease(0.120, 0.040, np.abs(c.w[:, 0]))), flip=s > 0, crease=180)


HOOPS = (0.514, 0.594, 0.674)


def body(m):
    """A dark barrel with three hoops of rib all the way round it, and a red collar round the hole where the head goes."""
    r = lambda y: 0.150 * (1 - 0.50 * (np.abs(y - 0.600) / 0.200) ** 2.6)  # noqa: E731
    m.lathe([(r(q), q) for q in (SEAT + 0.002, 0.487, *HOOPS)], 30, BARREL, crease=180)
    m.lathe([(r(HOOPS[2]), HOOPS[2]), (r(0.735), 0.735), (0.100, 0.768), (0.066, 0.790), (0.056, 0.828), (0.0, 0.834)], 26, BARREL, crease=180)
    for q in HOOPS:
        m.lathe([(r(q) - 0.008 + 0.032 * cos(e), q + 0.026 * sin(e)) for e in np.linspace(-pi / 2, pi / 2, 5)], 30, RIB, crease=180)
    # The band of the bow tie, higher in front. It joins the two ends from behind, and stays on when the head comes off.
    a = np.linspace(0, tau, 27)
    out = [(r(0.735) + 0.004 + 0.030 * cos(e), 0.726 + 0.030 * sin(e)) for e in np.linspace(-pi / 2, pi / 2, 5)]
    P = np.array([np.column_stack((w * np.sin(a), y + 0.018 * np.cos(a), w * np.cos(a))) for w, y in out])
    P[:, -1] = P[:, 0]
    m.grid(P, CLOTH, crease=180)


# Poses. The turn and place of the body, the size of its ribs, where the skull is and how it lies, how far the jaw is open, the
# sockets are shut, the ends of the bow stand up and the whole bow tilts, and where its feet and hands are. Whatever is held stays where it is in the
# room while the body moves. The rest goes along with the body.

SIDES = {"L": 1, "R": -1}
FEET = {n: V(s * 0.100, SEAT + 0.062, 0.168) for n, s in SIDES.items()}
# Its hands rest at its sides, below the table. Beside a plate they would look like eggs.
HANDS = {n: V(s * 0.236, SEAT + 0.112, 0.050) for n, s in SIDES.items()}
# Where the skull sits on the neck, and where a plate stands.
NECK, PLATE = V(0, 0.800, -0.020), V(0, 0.768, 0.51)
HAPPY = {
    "move": V(0, 0, 0),
    "turn": V(0, 0, 0),
    "size": V(1, 1, 1),
    "skull": {"at": HEAD, "rotation": (0, TIP, 0), "held": 0.0, "spun": 0.0},
    "jaw": 0.0,
    "shut": 0.0,
    "stare": 1.0,
    "bow": 9.0,
    "tilt": 0.0,
    "feet": FEET,
    "hands": {n: {"at": at, "held": 0.0} for n, at in HANDS.items()},
    "dinner": {"at": PLATE, "rotation": (0, 0, 0), "bite": 1.0},
}


def perch(yaw=0.0, nod=0.0, roll=0.0, *, lean=(0.0, 0.0), up=0.0, spun=0.0):
    """The skull on the neck: how it turns about its own middle, and how far it leans over forwards and to the guest's right."""
    L = spin(0, *lean)
    return {"at": NECK + L @ (HEAD - NECK) + V(0, up, 0), "rotation": L @ spin(yaw, TIP + nod, roll), "held": 0.0, "spun": spun}


def lying():
    """On its side, staring straight up, so all four seats see its face. Its chin points along the table to the guest's left."""
    crown, nose = V(-1, 0.10, -0.02), V(0.10, 1, 0.10)
    crown, nose = crown / np.linalg.norm(crown), nose - crown * (nose @ crown) / (crown @ crown)
    nose /= np.linalg.norm(nose)
    turn = np.column_stack((np.cross(crown, nose), crown, nose))
    low = (dome(np.random.default_rng(2).normal(size=(9000, 3))) @ turn.T)[:, 1].min()
    # It rests on the rim of a plate. That is little enough to look right on a bare table as well.
    return {"at": V(-0.030, TABLE + 0.020 - low, 0.400), "rotation": turn, "held": 1.0, "spun": 0.0}


FALLEN = lying()
# One hand comes up to drum on the table, on the side where a neighbour's tongue never lies.
TAP = V(-0.345, TABLE + 0.066, 0.372)
CROSS = {**HAPPY, "skull": FALLEN, "jaw": 9.0, "bow": -20.0, "hands": {**HAPPY["hands"], "R": {"at": TAP, "held": 1.0}}}
# Its head has sunk and lolls to one side.
LOOSE = {**HAPPY, "skull": perch(-6, 9, -4, lean=(7, 8), up=-0.012), "jaw": 6.0, "bow": -3.0}
HIGH = 0.095
STAND = {**HAPPY, "move": V(0, HIGH - SEAT, 0), "feet": {n: V(s * 0.082, 0.064, 0) for n, s in SIDES.items()}}


def posed(p):
    """The joints of a pose."""
    R, base = spin(*p["turn"]), V(0, SEAT, 0)
    # The ribs carry whatever sits on them.
    on = V(0, (p["size"][1] - 1) * (NECK[1] - SEAT), 0)
    here = lambda q: R.T @ (np.asarray(q) - base - p["move"]) + base  # noqa: E731
    out = {"Body": {"translation": p["move"], "rotation": tuple(p["turn"])}, "Ribs": {"scale": p["size"]}}
    for n, s in SIDES.items():
        hand = p["hands"][n]
        out[f"Foot {n}"] = {"translation": here(p["feet"][n]) - FEET[n]}
        out[f"Hand {n}"] = {"translation": mix(hand["at"], here(hand["at"]), hand["held"]) - HANDS[n]}
        out[f"Bow {n}"] = {"rotation": (0, 0, s * p["bow"] - p["tilt"])}
    k = p["skull"]
    M = spin(k["spun"]) @ matrix(k["rotation"])
    out["Skull"] = {"translation": mix(k["at"] + on, here(k["at"]), k["held"]) - HEAD, "rotation": turns([swing(M, R.T @ M, k["held"])])[0]}
    out["Eyes"] = {"scale": V(1, 1 - 0.93 * p["shut"], 1) * V(p["stare"], p["stare"], 1)}
    out["Jaw"] = {"rotation": (0, p["jaw"], 0)}
    d = p["dinner"]
    out["Dinner"] = {"translation": d["at"] - PLATE, "rotation": turns([d["rotation"]])[0], "scale": V(1, 1, 1) * d["bite"]}
    return out


# Motion

# One length for the three loops, so the game can blend along them as patience runs out.
LOOP = 3.2


def chatter(t, start, clacks=4, gap=0.11):
    """The jaw clacks a few times in a row."""
    return sum(bump(t, start + i * gap, gap * 1.05) for i in range(clacks))


# How far it looks round to each side, and when.
ROUND = (0, 0), (0.72, 1), (0.94, 1), (2.24, -1), (2.46, -1), (LOOP, 0)


def wait(t):
    """Skull high. It looks right round to one side and then to the other, so that its face can be seen from behind as well, and its jaw chatters at what it sees."""
    q, talk = tau * t / LOOP, chatter(t, 0.64, 4, 0.10)
    look = float(through(t, *ROUND))
    # The chin swings over the ends of the bow tie, which tip out of its way.
    return {**HAPPY, "skull": perch(88 * look, -1.5 * sin(2 * q), 0, lean=(0.8 * sin(2 * q), 3.0 * look), up=0.016 * look**2 + 0.004 * talk), "jaw": 9 * talk, "shut": shut(t, 1.62), "size": squash(0.014 * sin(2 * q)), "bow": 9 - 5 * look**2 + 2.5 * sin(2 * q), "tilt": 9 * look}


def wobble(t):
    """Its head goes round and round like a plate that is about to stop spinning, tips over the edge, and is caught just in time."""
    much, turn = float(through(t, (0, 0), (0.45, 0.45), (1.30, 1.0), (1.72, 0.40), (1.98, 0), (LOOP, 0))), tau * 2.25 * float(np.clip(t / 1.9, 0, 1)) ** 1.15
    # It hangs over the edge, trembling, and is jerked back.
    tip = float(through(t, (0, 0), (1.55, 0), (1.98, 1.0), (2.26, 1.06), (2.42, -0.30, "spring"), (2.62, 0.10), (2.85, 0), (LOOP, 0)))
    shake = bump(t, 1.92, 0.42) * sin(tau * 9 * t)
    nod, roll = 7 + 13 * much * cos(turn) + 23 * tip, 8 + 14 * much * sin(turn) - 8 * tip + 1.8 * shake
    talk = chatter(t, 2.42, 3, 0.10)
    loose = perch(-6 + 7 * much * sin(turn), 9 + 7 * tip, -4, lean=(nod, roll), up=-0.012 + 0.006 * tip)
    # The body leans the other way to hold it.
    return {**LOOSE, "skull": loose, "jaw": 6 + 13 * max(tip, 0) + 8 * talk, "stare": 1 + 0.07 * max(tip, 0), "shut": shut(t, 2.66), "turn": V(0, -0.20 * (nod - 7), -0.20 * (roll - 8)), "size": squash(0.012 * much - 0.030 * max(tip, 0) + 0.05 * bump(t, 2.26, 0.4)), "bow": -3 + 8 * bump(t, 2.24, 0.40) - 5 * max(tip, 0)}


TAPS = 0.36, 0.54, 0.72, 1.58, 1.76, 1.94


def drum(t):
    """Headless. One hand drums on the table, and the skull chatters at it from the plate."""
    up, hit = sum(thud(t, at - 0.17, 0.17) for at in TAPS), sum(ring(t, at, 3, 12) for at in TAPS)
    q, talk, sigh = tau * t / LOOP, chatter(t, 2.36, 5, 0.105), bump(t, 0.86, 0.72)
    rock = 3.2 * bump(t, 2.30, 0.72) * sin(tau * 4.5 * t) - 0.8 * hit
    tap = {"at": TAP + V(0.010 * up, 0.095 * up, -0.018 * up), "held": 1.0}
    return {
        **CROSS,
        "skull": {**FALLEN, "at": FALLEN["at"] + V(-0.004 * rock, 0, 0), "rotation": spin(0, 0, rock) @ FALLEN["rotation"]},
        "jaw": 9 + 13 * talk,
        "shut": shut(t, 1.24, 1.42),
        "hands": {**CROSS["hands"], "R": tap},
        "turn": V(5 * up, 2 * sin(q) ** 2 - 2.5 * sigh, 2.5 * up - 1.2 * hit),
        "size": squash(0.045 * sigh - 0.010 * hit),
        "bow": -20 + 7 * sigh + 3 * hit,
    }


def drop(t):
    """Off it comes. It topples onto the plate, bounces once and rolls onto its side, and the hand that wanted to catch it starts to drum."""
    start, rest = LOOSE["skull"], drum(0)["skull"]
    over = perch(-4, 12, -6, lean=(34, 14), up=0.045)
    # It turns over in the air, a little past where it ends up, and rocks back.
    mid = {**start, "at": V(-0.022, 1.14, 0.235), "rotation": swing(matrix(over["rotation"]), rest["rotation"], 0.55), "held": 1.0}
    rolled = lambda up, turn: {**rest, "at": rest["at"] + V(-0.0040 * turn, up, 0), "rotation": spin(0, 0, turn) @ rest["rotation"]}  # noqa: E731
    skull = through(t, (0, start), (0.15, over, "fall"), (0.25, mid, "even"), (0.36, rolled(0, 13), "fall"), (0.45, rolled(0.052, 4), "spring"), (0.54, rolled(0, -7), "fall"), (0.64, rolled(0, 3)), (0.76, rest))
    hand = through(t, (0, HAPPY["hands"]["R"]), (0.10, HAPPY["hands"]["R"]), (0.27, {"at": V(-0.250, 1.02, 0.16), "held": 1.0}, "spring"), (0.42, {"at": V(-0.300, 1.00, 0.24), "held": 1.0}), (0.60, {"at": TAP, "held": 1.0}, "fall"), (0.76, drum(0)["hands"]["R"]))
    hit = ring(t, 0.36, 3.4, 9) + 0.6 * ring(t, 0.54, 3.4, 11)
    base = through(t, (0, LOOSE), (0.76, drum(0)))
    lean = through(t, (0, V(0, 0, 0)), (0.16, V(0, 9, -2)), (0.40, V(0, -9, 2)), (0.60, V(0, 3, 0)), (0.76, V(0, 0, 0)))
    done = ease(0.76, 0.66, t)
    return {
        **base,
        "skull": skull,
        "jaw": float(through(t, (0, 6), (0.14, 22), (0.34, 30), (0.38, 0, "fall"), (0.47, 24), (0.55, 2, "fall"), (0.64, 14), (0.76, 9))),
        "stare": 1 + 0.12 * bump(t, 0.02, 0.60),
        "shut": 0.9 * bump(t, 0.33, 0.12),
        "hands": {"L": HAPPY["hands"]["L"], "R": hand},
        "turn": base["turn"] + lean,
        "move": V(0, -0.010 * hit * done, 0),
        "size": squash(0.05 * bump(t, 0.10, 0.35) - 0.035 * hit * done),
        "bow": float(through(t, (0, -3), (0.15, 6), (0.36, 14), (0.50, -28), (0.64, -15), (0.76, drum(0)["bow"]))),
    }


def whirl(t):
    """Dinner is here. Its head jumps off its neck for joy, spins right round and lands with a clack."""
    up = 0.150 * float(through(t, (0, 0), (0.13, -0.20), (0.40, 1.0, "spring"), (0.52, 0.94), (0.72, -0.17, "fall"), (0.82, 0.10), (0.93, 0)))
    air = float(through(t, (0, 0), (0.13, 0), (0.36, 1, "spring"), (0.62, 0.8), (0.76, 0, "fall"), (1.25, 0)))
    hit, done = ring(t, 0.72, 3.0, 7.5), ease(1.25, 1.05, t)
    hands = {n: {"at": HANDS[n] + air * V(s * 0.115, 0.235, 0.010), "held": 0.0} for n, s in SIDES.items()}
    return {
        **HAPPY,
        "move": V(0, 0.045 * float(through(t, (0, 0), (0.14, 0), (0.30, 1, "spring"), (0.48, 0, "fall"), (1.25, 0))), 0),
        "size": squash(float(through(t, (0, 0), (0.12, -0.12), (0.30, 0.10, "spring"), (0.48, -0.05, "fall"), (0.62, 0), (1.25, 0))) - 0.055 * hit * done),
        "skull": perch(0, -4 * air + 3 * hit * done, 0, up=up, spun=float(through(t, (0, 0), (0.13, 0), (0.74, 360, "even"), (1.25, 360)))),
        "jaw": float(through(t, (0, 0), (0.12, 0), (0.30, 24, "spring"), (0.68, 20), (0.74, 0, "fall"), (1.25, 0))) + 9 * chatter(t, 0.80, 3, 0.10),
        "bow": 9 + 13 * air + 9 * hit * done,
        "hands": hands,
    }


GRIP = V(-0.165, 0.045, -0.010)


def supper(t):
    """One hand lifts dinner off the plate and tips it into its wide open mouth. The jaw snaps shut and grinds."""
    dish = lambda x, y, z, roll, bite, nod=0.0: {"at": V(x, y, z), "rotation": spin(0, nod, roll), "bite": bite}  # noqa: E731
    back = lambda nod, jaw, lean=0.0, up=0.0, **kw: {**HAPPY, "skull": perch(-7 if nod < -10 else 0, nod, 0, lean=(lean, 0), up=up), "jaw": jaw, **kw}  # noqa: E731
    p = through(
        t,
        (0, HAPPY),
        (0.20, back(9, 4, 5)),
        (0.62, back(-31, 47, -7, 0.010, bow=15.0)),
        (0.98, back(-36, 54, -7, 0.012, bow=17.0)),
        (1.08, back(-4, 0, 3, -0.010, size=squash(-0.060), bow=2.0), "fall"),
        (1.18, back(-2, 3, 0)),
        (2.06, back(0, 0)),
        (2.22, back(-13, 0, -3, 0.020, size=squash(0.045), bow=14.0)),
        (2.42, back(2, 10, 0, -0.004, size=squash(-0.030))),
        (2.56, back(-2, 0, 0)),
        (3.00, HAPPY),
    )
    meal = through(
        t,
        (0, dish(*PLATE, 0, 1.0)),
        (0.26, dish(*PLATE, 0, 1.0)),
        (0.58, dish(-0.120, 1.200, 0.470, 14, 1.0)),
        (0.76, dish(-0.160, 1.330, 0.330, -12, 0.95)),
        (0.94, dish(-0.075, 1.235, 0.270, -88, 0.62), "fall"),
        (1.04, dish(0.000, 1.080, 0.120, -100, 0.02), "fall"),
        (3.00, dish(0.000, 1.080, 0.120, -100, 0.001)),
    )

    def hold(d):
        # Lift the hand above the rim until the meal clears the plate.
        rise = 0.040 * ease(0.92, PLATE[1], d["at"][1])
        return d["at"] + matrix(d["rotation"]) @ (GRIP * max(d["bite"], 0.62)) + V(0, rise, 0)

    home = HAPPY["hands"]["R"]
    if t < 0.26:
        # Up past the edge of the table first.
        hand = through(t, (0, home), (0.12, {"at": V(-0.285, 0.850, 0.230), "held": 1.0}), (0.24, {"at": hold(meal), "held": 1.0}), (0.26, {"at": hold(meal), "held": 1.0}))
    else:
        hand = through(t, (0.26, {"at": hold(meal), "held": 1.0}), (0.94, {"at": hold(meal), "held": 1.0}), (1.16, {"at": V(-0.250, 1.240, 0.280), "held": 1.0}), (1.60, home), (3.00, home))
    # Three bites, from side to side.
    grind = lambda at: bump(t, at, 0.28)  # noqa: E731
    bites = [grind(at) for at in (1.20, 1.48, 1.76)]
    k = p["skull"]
    side = bites[0] - bites[1] + bites[2]
    return {
        **p,
        "skull": {**k, "at": k["at"] + V(0.012 * side, 0.010 * sum(bites), 0), "rotation": matrix(k["rotation"]) @ spin(5 * side, 0, 5 * side)},
        "jaw": p["jaw"] + 15 * sum(bites),
        "dinner": meal,
        "hands": {**HAPPY["hands"], "R": hand},
        "shut": 0.92 * bump(t, 1.06, 1.05),
        "size": p["size"] * squash(0.018 * sum(bites)),
    }


# One loop of the walk is two steps. It takes this long and covers this far, and each foot is on the floor for this share of it.
STEP, STRIDE, DOWN = 0.80, 0.96, 0.44
# How much later than its body the skull moves: half a beat.
LATE = STEP / 4


def foot(s, side):
    """Where a foot is, by the share of a loop since it came down: carried back by the walk, kicked up behind and thrown forward."""
    s, half = s % 1, DOWN * STRIDE / 2
    if s < DOWN:
        return V(side * 0.070, 0.064, half - STRIDE * s)
    u, m = (s - DOWN) / (1 - DOWN), -STRIDE * (1 - DOWN)
    # It leaves the floor and lands at the speed of the walk, so it never slides.
    z = (2 * u**3 - 3 * u**2 + 1) * -half + (u**3 - 2 * u**2 + u) * m + (3 * u**2 - 2 * u**3) * half + (u**3 - u**2) * m
    y = float(through(u, (0, 0), (0.34, 0.120, "spring"), (0.62, 0.060), (0.82, 0.085), (1, 0, "fall")))
    return V(side * (0.070 + 0.014 * sin(pi * u)), 0.064 + y, z)


def swagger(t):
    """The body in the walk. It sinks over each foot in turn, with its hips to one side and its shoulders to the other."""
    q = tau * t / STEP
    return V(0.020 * cos(q), HIGH - SEAT - 0.022 * cos(2 * q), 0), V(-9 * sin(q), 5 + 3 * cos(2 * q), 6 * cos(q))


def strut(t):
    q, base = tau * t / STEP, V(0, SEAT, 0)
    (move, turn), (was, turned) = swagger(t), swagger(t - LATE)
    R, S = spin(*turn), spin(*turned)
    # The skull goes where the neck was half a beat ago.
    at = S @ (HEAD - base) + base + was
    own = S @ spin(0, TIP - 3 + 6 * cos(2 * (q - 0.9)), 0)
    clack = max(cos(2 * (q - 0.75)), 0) ** 1.5
    return {
        **STAND,
        "move": move,
        "turn": turn,
        "size": squash(-0.035 * cos(2 * q)),
        "skull": {"at": R.T @ (at - base - move) + base + V(0, 0.008, 0), "rotation": R.T @ own, "held": 0.0, "spun": 0.0},
        "jaw": 3 + 17 * clack,
        "bow": 8 - 9 * cos(2 * (q - 0.6)),
        "feet": {n: foot(t / STEP + DOWN / 2 + (n == "R") / 2, s) for n, s in SIDES.items()},
        "hands": {n: {"at": HANDS[n] + V(s * 0.018, 0.016 * abs(sin(q)), s * 0.115 * sin(q)), "held": 0.0} for n, s in SIDES.items()},
    }


def loiter(t):
    """It shifts from foot to foot and looks about, and its jaw chatters."""
    q, talk = tau * t / LOOP, chatter(t, 1.90, 4)
    return {**STAND, "move": STAND["move"] + V(0.016 * sin(q), -0.006 * (1 - cos(2 * q)), 0), "turn": V(4 * sin(q), 0, 3 * sin(q)), "skull": perch(15 * sin(q - 0.5), 4 + 2 * sin(2 * q), 5 * sin(q - 0.9), lean=(0, -4 * sin(q - 0.5)), up=0.004 * talk), "jaw": 10 * talk, "shut": shut(t, 1.20), "bow": 9 + 2.5 * sin(2 * q)}


def seat(t, side, up):
    """Up onto the chair from beside it, or down again, with its head a moment behind."""
    p = hop(t, side, up, 0.20)
    crouch, air, hit = p["crouch"], p["air"], p["hit"]
    u = float(np.clip((t - LIFT) / (LAND - LIFT), 0, 1))
    w, whole = u if up else 1 - u, 0.70
    walk, sit = strut(0), wait(0)
    a, b = (walk, sit) if up else (sit, walk)
    base = mix(a, b, ease(0.02, 0.62, t))
    face = spin(*p["turn"])
    # Off the neck in the air, and back on it late.
    off = float(through(t, (0, 0), (LIFT, -0.012), (0.25, -0.014), (0.40, 0.060), (LAND + 0.02, 0.066), (LAND + 0.09, -0.020, "fall"), (LAND + 0.16, 0.012), (LAND + 0.22, 0), (whole, 0)))
    clap = float(through(t, (0, a["jaw"]), (LIFT, 0), (0.34, 20), (LAND + 0.05, 22), (LAND + 0.09, 0, "fall"), (LAND + 0.15, 9), (whole, b["jaw"])))
    k = base["skull"]
    # The feet trail as it goes up and swing forward as it comes down.
    trail = -0.040 * bump(t, LIFT, 0.20) + 0.030 * bump(t, LAND - 0.17, 0.17)
    kick = -0.060 * bump(t, LIFT, 0.20) + 0.050 * bump(t, LAND - 0.17, 0.17)
    floor = lambda n: walk["feet"][n] + ease(0, 0.08, t if up else whole - t) * (STAND["feet"][n] - walk["feet"][n])  # noqa: E731
    feet = {n: p["move"] + V(0, SEAT, 0) + face @ (w * (FEET[n] - V(0, SEAT, 0)) + (1 - w) * floor(n) + V(0, trail, kick)) for n in SIDES}
    lift = (1 - w) * (walk["move"][1] + SEAT)
    return {
        **base,
        "move": p["move"] + V(0, lift - 0.028 * crouch, 0),
        "turn": p["turn"] + base["turn"] + V(0, 9 * crouch - 7 * air + 4 * hit, side * 5 * air * (1 if up else -1)),
        "size": base["size"] * squash(-0.12 * crouch + 0.09 * air - 0.13 * hit),
        "skull": {**k, "at": k["at"] + V(0, off, 0)},
        "jaw": clap,
        "bow": base["bow"] + 16 * air - 14 * hit,
        "feet": feet,
        "hands": {n: {"at": base["hands"][n]["at"] + air * V(s * 0.060, 0.140, 0), "held": 0.0} for n, s in SIDES.items()},
    }


SEATED = {
    "Wait": (LOOP, wait),
    "Fidget": (LOOP, wobble),
    "Drop": (0.76, drop),
    "Grumble": (LOOP, drum),
    "Patience": patience(HAPPY, LOOSE, CROSS),
    "Served": (1.25, whirl),
    "Eat": (3.0, supper),
}
STANDING = {
    "Walk": (STEP, strut),
    "Idle": (LOOP, loiter),
    **{f"Hop {way} {name}": (0.70, lambda t, side=side, up=way == "up": seat(t, side, up)) for way in ("up", "down") for name, side in (("left", 1), ("right", -1))},
}
STATES = {"seated": ("happy", SEATED), "standing": ("standing", STANDING)}


# The whole guest


def skeleton(state="seated"):
    # The shade is painted by hand. Automatic contact shade smudges the thin parts of the face.
    m = Patron((512, 1024), ao=0)
    m.exact = True
    with m.joint("Body", (0, SEAT, 0)):
        with m.joint("Ribs", (0, SEAT, 0)):
            body(m)
            with m.joint("Bow", BOW):
                ball(m, BOW + V(0, 0, 0.020), 0.052, CLOTH, flat=(0.86, 1.0, 0.95), n=14)
                for n, s in SIDES.items():
                    with m.joint(f"Bow {n}", BOW):
                        bow(m, s)
        for n in SIDES:
            with m.joint(f"Foot {n}", FEET[n]):
                ball(m, FEET[n], 0.064, KNUCKLE, n=18)
            with m.joint(f"Hand {n}", HANDS[n]):
                ball(m, HANDS[n], 0.066, KNUCKLE, n=20)
        with m.joint("Skull", HEAD), m.turning():
            with m.at(HEAD):
                skull(m)
                face(m)
            # Its sockets can blink.
            with m.joint("Eyes", HEAD + V(0, SOCKET[1], FLAT)), m.at(HEAD):
                for s in (-1, 1):
                    oval(m, (s * SOCKET[0], SOCKET[1]), (WIDE, WIDE), pit, hang=s * HANG)
            with m.joint("Jaw", HEAD + V(0, -0.120, 0.020)), m.at(HEAD):
                jaw(m)
        m.socket("bubble", (0, 1.42, 0))
    with m.joint("Dinner", PLATE):
        m.socket("food", PLATE)
    m.moods = {"happy": posed(HAPPY), "cross": posed(CROSS), "standing": posed(STAND)}
    write(m, {name: (long, lambda t, pose=pose: posed(pose(t)), *keyed) for name, (long, pose, *keyed) in STATES[state][1].items()})
    return m


__all__ = ["skeleton"]

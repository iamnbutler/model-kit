"""Clips for the tavern's guests.

A pose maps a joint to its "translation" in metres from rest, its "rotation" as (yaw, pitch,
roll) in degrees or a matrix, and its "scale". "melt" says how far each shape has set in. A
clip starts and ends on one of the guest's moods, so the game can move from any clip to any
other. As patience runs out the game blends from `Wait` to `Fidget`, plays `Drop` once and stays
in `Grumble`. `Patience` is the same way down without any movement, for the game to scrub.
"""

from inn_motion import matrix, swing, thin
from inn_shapes import SEAT, V, cos, ease, np, pi, sin, tau

STILL = {"translation": (0.0, 0.0, 0.0), "rotation": (0.0, 0.0, 0.0), "scale": (1.0, 1.0, 1.0)}
RATE = 30
# How a move gets going and comes to rest.
WAYS = {"soft": lambda u: u * u * (3 - 2 * u), "fall": lambda u: u**2.2, "spring": lambda u: 1 - (1 - u) ** 2.4, "even": lambda u: u}


def mix(a, b, k):
    """Part of the way from one thing to another: numbers, arrays, poses or dictionaries of them."""
    if isinstance(a, dict) or isinstance(b, dict):
        still = lambda key, other: STILL.get(key, {} if isinstance(other, dict) else 0.0)  # noqa: E731
        both = dict.fromkeys((*a, *b))
        return {q: turn(a.get(q, STILL[q]), b.get(q, STILL[q]), k) if q == "rotation" else mix(a.get(q, still(q, b.get(q))), b.get(q, still(q, a.get(q))), k) for q in both}
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def turn(a, b, k):
    return swing(matrix(a), matrix(b), k)


def through(t, *keys):
    """What (time, value, way) keys give at one moment. The way is how a move into that key goes."""
    at = [k[0] for k in keys]
    i = int(np.clip(np.searchsorted(at, t, "right"), 1, len(keys) - 1))
    (a, was, *_), (b, now, *way) = keys[i - 1], keys[i]
    return mix(was, now, WAYS[way[0] if way else "soft"](float(np.clip((t - a) / (b - a), 0, 1))))


def ring(t, start, beats=2.5, fade=7.0):
    """A knock at one moment and the shiver after it: 1 when it lands, then dying away."""
    return float(np.exp(-fade * (t - start)) * cos(tau * beats * (t - start))) if t >= start else 0.0


def bump(t, start, long):
    """Up and back down again, softly."""
    u = (t - start) / long
    return sin(pi * u) ** 2 if 0 < u < 1 else 0.0


def squash(k):
    """Taller or shorter with the same bulk."""
    return V(1 - 0.5 * k, 1 + k, 1 - 0.5 * k)


# Where a guest stands to get onto its chair: how far to the side of the seat's middle, and how far back from it.
BESIDE = V(0.70, 0, -0.20)
# How long the whole hop takes, when the guest leaves the ground and when it lands.
HOP, LIFT, LAND = 0.70, 0.13, 0.44


def hop(t, side, up, high=0.24):
    """A hop onto a chair from beside it, or down again. side is 1 for the guest's left and -1 for its right.

    It sets off facing the chair and lands facing the table, or lands facing away from the chair and ready to walk off. Gives
    where the guest is and which way it faces, with how far it crouches, stretches in the air and shakes from the landing.
    """
    u = float(np.clip((t - LIFT) / (LAND - LIFT), 0, 1))
    # The height of a throw that passes high above the seat.
    top = SEAT / 2 + high
    k = (top + (top * top - SEAT * SEAT / 4) ** 0.5) / 2
    # It comes forward past the chair's back before it goes across, and goes back the same way.
    w = u if up else 1 - u
    at = V(side * BESIDE[0] * (1 - w**1.4), 4 * k * w * (1 - w) - SEAT * (1 - w), BESIDE[2] * (1 - w) ** 2.6)
    # It turns beside the chair, where there is room.
    turn = -90 * side * ease(0.24, 0.04, t) if up else 90 * side * ease(0.36, 0.60, t)
    air = sin(pi * min(u * 1.15, 1)) if 0 < u < 1 else 0.0
    return {"move": at, "turn": V(turn, 0, 0), "crouch": ease(0, LIFT * 0.8, t) * ease(LIFT + 0.06, LIFT, t), "air": air, "hit": ring(t, LAND, 2.6, 8.0) * ease(HOP, HOP - 0.12, t)}


# How much of its wait a guest has behind it when it drops, and when it has dropped. The game waits 90 seconds, so that is half a second.
WANE, GONE = 0.80, 0.806


def patience(happy, middle, cross, pose=lambda p: p):
    """The clip `Patience`: slowly down to the middle stage, then a quick drop to the last one."""
    keys = (0, happy), (WANE, middle, "even"), (GONE, cross, "even"), (1, cross)
    return 1.0, lambda t: pose(through(t, *keys)), np.unique(np.r_[np.arange(RATE + 1) / RATE, np.linspace(WANE, GONE, 5)])


def write(m, acts):
    """Put clips on a guest. acts is {name: (length, pose at a moment)}, and may add the moments to key. Every clip keys all that any of them moves, so none leaves a part behind for the next."""
    rows, at = {}, {}
    for name, (long, pose, *keyed) in acts.items():
        n = max(2, round(long * RATE))
        rows[name] = [pose(t) for t in keyed[0]] if keyed else [pose(long * i / n) for i in range(n + 1)]
        at[name] = keyed[0] if keyed else np.linspace(0, long, n + 1)
    joints = [name for name, *_ in m.joints]
    moving = sorted({(joints.index(j), path) for r in rows.values() for pose in r for j, p in pose.items() if j != "melt" for path in p})
    shapes = list(dict.fromkeys(s for r in rows.values() for pose in r for s in pose.get("melt", ())))
    m.clips, m.fades = [], {}
    for name, poses in rows.items():
        times, tracks = at[name], {}
        for i, path in moving:
            tracks.setdefault(joints[i], {})[path] = thin(times, [p.get(joints[i], {}).get(path, STILL[path]) for p in poses], path)
        m.clip(name, tracks)
        m.fades[name] = {s: [(float(t), float(p.get("melt", {}).get(s, 0.0))) for t, p in zip(times, poses)] for s in shapes}


__all__ = ["BESIDE", "HOP", "V", "bump", "cos", "ease", "hop", "mix", "np", "patience", "pi", "ring", "sin", "squash", "tau", "through", "write"]

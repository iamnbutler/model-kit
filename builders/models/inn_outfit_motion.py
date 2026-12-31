"""Socket-relative loops for the inn outfits. One Stride cycle covers two steps."""

from handpaint import cos, sin, tau
from inn_motion import Rig, beat


def stride(m, joint, movement):
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, lambda t: {joint: movement(t * tau / 0.8)})
    rig.write()


def lampshade_sway(m):
    # The high end of the cone trails the step, then tips forward as it settles.
    stride(m, "Crown", lambda q: {"r": (0, 1.8 * sin(2 * q), 5.5 * sin(q - 0.46))})


def curtain_sway(m):
    stride(m, "Curtain", lambda q: {"r": (8 * sin(q), 0.8 * cos(2 * q), -1.3 * sin(q))})


def yolk_bounce(m):
    def wobble(q):
        lift = 0.5 - 0.5 * cos(2 * q)
        return {"s": (1.06 - 0.11 * lift, 0.84 + 0.29 * lift, 1.06 - 0.11 * lift),
                "r": (0, 0, 8 * sin(q)), "t": (0.012 * sin(q), 0.012 * lift, 0)}

    stride(m, "Yolk", wobble)


def links_swing(m):
    def sway(t):
        q = t * tau / 0.8
        pose = {}
        for side, offset in (("L", 0.07), ("R", -0.07)):
            # The ends lag by a fraction of a step and kick out as the foot lands.
            pose[f"Link {side} 1"] = {"r": (0, 6 - 6 * cos(2 * q), 12 * sin(q + offset))}
            pose[f"Link {side} 2"] = {"r": (0, 4 - 6 * cos(2 * q - 1), 13 * sin(q - 0.78 + offset))}
        return pose

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, sway)
    rig.write()


def chest_snap(m):
    """Pull the tip up over the lip, gather the tongue inside and bite down."""
    def snap(t):
        curl = beat(t, (0, 0), (0.19, 0), (0.43, 1), (0.95, 1), (1.21, 0), (1.6, 0))
        tuck = beat(t, (0, 0), (0.4, 0), (0.54, 1), (0.81, 1), (0.97, 0), (1.6, 0))
        bite = beat(t, (0, 0), (0.24, 1.4), (0.55, 1.6), (0.635, -8.5),
                    (0.70, -6.2), (0.76, -8.5), (0.89, 1.6), (1.13, 0), (1.6, 0))
        flick = beat(t, (0, 0), (0.96, 0), (1.16, 12), (1.36, 0), (1.6, 0))
        return {"Lid": {"r": (0, bite, 0)},
                "Tongue 1": {"s": (1, 1 - 0.56 * tuck, 1 - 0.61 * tuck)},
                "Tongue 2": {"s": (1, 1 - 0.91 * curl, 1), "r": (0, flick, 0)}}

    rig = Rig(m)
    rig.add("Snap", 1.6, 60, snap)
    rig.write()


def feelers_sway(m):
    def wave(t):
        q = t * tau / 0.8
        pose = {}
        for side, phase in (("L", 0), ("R", 0.45)):
            pose[f"Feeler {side} 1"] = {"r": (0, 5 * cos(2 * q), 8 * sin(q + phase))}
            pose[f"Feeler {side} 2"] = {"r": (0, 7 * cos(2 * q - 1), 12 * sin(q + phase - 0.78))}
        return pose

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, wave)
    rig.write()


def plume_lift(m):
    stride(m, "Plume", lambda q: {"r": (6 * sin(q), 0, 5 + 5 * sin(2 * q))})


def valve_bob(m):
    stride(m, "Valve", lambda q: {"t": (0, 0.007 * (1 - cos(2 * q)), 0)})


def spoons_rattle(m):
    """Each spoon kicks out as its foot lands, then settles against its mate."""
    def rattle(t):
        q = t * tau / 0.8
        return {f"Spoon {name}": {"r": (0, 0, side * (2.4 - 2.4 * cos(q) * side + 0.75 * sin(2 * q)))}
                for name, side in (("L", -1), ("R", 1))}

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, rattle)
    rig.write()


def tail_swing(m):
    """Let the swing travel down the links, with a little lift at the tip."""
    def wag(t):
        q = t * tau / 0.8
        return {"Tail 1": {"r": (5 * sin(q), 1.6 * sin(2 * q), 0)},
                "Tail 2": {"r": (8 * sin(q - 0.64), 2 * sin(2 * q - 0.81), 0)},
                "Tail 3": {"r": (12 * sin(q - 1.32), 4 * sin(2 * q - 1.61), 0)}}

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, wag)
    rig.write()


def doughnut_bounce(m):
    def bounce(q):
        press = cos(2 * q)
        return {"s": (1 + 0.028 * press, 1 - 0.089 * press, 1 + 0.028 * press),
                "r": (0, 0, 3.8 * sin(q - 0.28)), "t": (0, 0.005 * (1 - press), 0)}

    stride(m, "Doughnut", bounce)


def scarf_flutter(m):
    def flutter(t):
        q = t * tau / 0.8
        pose = {}
        for side, sign in (("L", 1), ("R", -1)):
            wave = q + 0.45 * sign
            pose[f"Tie {side} 1"] = {"r": (sign * (6 + 6 * sin(2 * wave)), 0, 7 * sin(wave))}
            pose[f"Tie {side} 2"] = {"r": (sign * (4 + 9 * sin(2 * wave - 0.84)), 0, 12 * sin(wave - 0.7))}
        return pose

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, flutter)
    rig.write()


def bread_rattle(m):
    def settle(t):
        q = t * tau / 0.8
        return {f"Loaf {i + 1}": {"r": (0, 0.72 * sin(2 * q + i), 0.54 * sin(q + i)),
                                  "t": (0, 0.003 * (1 - cos(2 * q + i)), 0)} for i in range(4)}

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, settle)
    rig.write()


def horn_bob(m):
    # The weight arrives half a footfall late.
    stride(m, "Horn", lambda q: {"t": (0, -0.010 * cos(2 * q - tau / 2), 0)})


def spare_eye_look(m):
    """A slow glance in either direction and one blink in eight strides."""
    def look(t):
        tilt = beat(t, (0, 0), (1.8, 4), (2.8, 0), (4.8, -6), (6.4, 0))
        roll = beat(t, (0, 0), (1.5, -15), (2.3, -14), (3.6, 0), (4.9, 16), (5.4, 16), (6.4, 0))
        close = beat(t, (0, 0), (3.32, 0), (3.51, 1), (3.59, 1), (3.80, 0), (6.4, 0))
        scale = (1 + 0.088 * min(1, close * 5),) * 3
        return {"Gaze": {"r": (0, tilt, roll)},
                "Lid Front": {"r": (0, -104 * close, 0), "s": scale},
                "Lid Back": {"r": (0, 98 * close, 0), "s": scale}}

    rig = Rig(m)
    rig.add("Look", 6.4, 40, look)
    rig.write()

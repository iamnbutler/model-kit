"""Where a tavern guest sits, and the knife and fork they bring down on the table.

Points are in metres from the seat's pivot, on the floor, with the guest facing +Z.
The middle of a 1 m table is 0.8 m ahead, so its edge is 0.3 m ahead.
"""

from handpaint import V
from inn_motion import aim
from inn_paint import leather, metal

SEAT, TABLE = 0.457, 0.75
# The middle of the plate's well, from the `plate-*` sockets of the kit's tables. The rim is 0.27 m out.
PLATE = V(0.05, 0.772, 0.53)
# The fists rest either side of the plate, so a dish can be set down between them.
FISTS = {1: (0.355, 0.385), -1: (-0.275, 0.385)}
HANDS = {1: "Hand L", -1: "Hand R"}
# The end of the cutlery, and of an empty paw, from the middle of the hand.
TINES, PAW_TIP = V(0, -0.012, 0.206), V(0, -0.040, 0.050)


def fist(rig, s, up=0.0, ahead=0.0, arm=(0.10, 0.34, -1), at=None):
    """A hand upright on the table's edge, holding its cutlery like a candle. up and ahead move it off its rest."""
    turn = aim((s * 0.10, 1, 0.10), (s * arm[0], *arm[1:]))
    x, z = at or FISTS[s]
    return {HANDS[s]: {"at": rig.resting(HANDS[s], x, z, TABLE, turn) + V(0, up, ahead), "turn": turn}}


SILVER = metal("b3bfc8", "f6f6ee", "6d7890", seed=2, turning=True)


def fork(m, at):
    """A dinner fork gripped in the fist, pointing along +Z."""
    with m.at(at + V(0, -0.012, 0)):
        m.tube([(0, 0, -0.078), (0, 0, 0.03), (0, 0, 0.115)], [0.0120, 0.0090, 0.0075], SILVER, 7, smooth=False)
        w, t = 0.0265, 0.0080
        o = [(-0.0075, 0.112), (0.0075, 0.112), (w, 0.138), (w, 0.205), (w - 0.013, 0.205), (w - 0.014, 0.158), (0.0065, 0.158), (0.0055, 0.208), (-0.0055, 0.208), (-0.0065, 0.158), (-w + 0.014, 0.158), (-w + 0.013, 0.205), (-w, 0.205), (-w, 0.138)]
        m.prism(o, [(0, -t / 2), (0, t / 2)], SILVER, crease=40)


def knife(m, at):
    with m.at(at + V(0, -0.012, 0)):
        m.tube([(0, 0, -0.078), (0, 0, 0.03), (0, 0, 0.075)], [0.0125, 0.0110, 0.0090], leather("5b3524", seed=7), 7, smooth=False)
        o = [(-0.0115, 0.072), (0.0105, 0.072), (0.0140, 0.160), (0.0085, 0.198), (-0.0045, 0.214), (-0.0150, 0.190), (-0.0180, 0.130)]
        m.prism(o, [(0.001, -0.0040), (0, 0), (0.001, 0.0040)], SILVER, crease=40)


__all__ = ["FISTS", "HANDS", "PAW_TIP", "PLATE", "SEAT", "TABLE", "TINES", "fist", "fork", "knife"]

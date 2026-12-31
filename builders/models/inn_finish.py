"""Shared finishes for the inn. All distances in the paints are metres."""

from cook_paint import iron, timber
from handpaint import Piece as PaintedPiece
from handpaint import ease, lay, noise, np, ramp, shade, spin

BEER = "bd783c"
OAK = "99532e"
DARK = "66371f"
MARINE = "23615b"
HONEY = "d59a50"
FORGE = "403941"


class Piece(PaintedPiece):
    """Paint the sheen into the grain and leave a cool trace of skylight in the joints."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, mat="matt", **kwargs)

    def _shadow(self, scene, p, n, samples=28):
        dim = super()._shadow(scene, p, n, samples)
        return 1 - (1 - dim) * np.array([1.19, 0.94, 0.55])


def board(tone=OAK, along="x", seed=0, knot=False):
    """Split knots bend the late wood lines. Sapwood shows on worn arrises."""
    base = timber(tone, along, seed=seed, worn=0.75, grain=1.36)
    d, e = {"x": (0, 2), "y": (1, 0), "z": (2, 0)}[along]

    def paint(s):
        c = base(s)
        # A few long, broken splits follow each board rather than the world axes.
        a, b = s.p[:, d], s.p[:, e]
        line = abs(np.sin(48 * b + seed + 0.46 * np.sin(5 * a + seed)))
        run = ease(-0.25, 0.7, np.sin(a * 19 + 6 * b + seed))
        c = lay(c, "502923", 0.30 * ease(0.19, 0.035, line) * run)
        if not knot:
            return c
        x = s.p[:, d] - (0.48 * (0.618 * seed % 1) - 0.24)
        z = s.p[:, e] + (0.054 * (0.373 * seed % 1) - 0.027)
        rough = noise(s.p, 14, seed)
        d2 = np.hypot(0.36 * x, z + 0.0015 * rough)
        loop = np.sin(d2 * 645 + rough) * ease(0.062, 0.011, d2)
        c = shade(c, 0.089 * loop)
        line = np.maximum(0, np.abs(z + 0.003 * np.sin(x * 53)) - 0.001)
        return lay(c, DARK, 0.67 * ease(0.013, 0.007, d2) + 0.55 * ease(0.05, 0, abs(x)) * ease(0.002, 0, line))

    return paint


def bronze(seed=0, copper=False):
    """A warmer rubbed edge on cast fittings and a little tarnish in the hollows."""
    row = ("4a2823", "95442d", "c47748", "ffd18a") if copper else ("62411f", "a4692d", "dea651", "ffdc83")

    def paint(s):
        p = s.w
        grain = noise(p, 21, seed)
        v = s.n[:, 1] * 0.39 + 0.52 + 0.064 * grain + 0.12 * ease(0.014, 0, s.edge)
        c = ramp(v, (0, row[0]), (0.25, row[1]), (0.68, row[2]), (1, row[3]))
        stain = noise(p, 5.5, seed + 2) + 0.42 * grain
        return lay(c, "37665b", 0.52 * ease(0.93, 1.86, stain) * ease(0.9, 0.4, v))

    return paint


def stone(seed=0, tone="907c69"):
    def paint(s):
        low = noise(s.w, 3.6, seed)
        high = noise(s.w, 24, seed + 1)
        c = shade(s.fill(tone), 0.074 * low + 0.04 * high)
        c = lay(c, "e0c89e", 0.35 * ease(0.025, -0.012, s.edge + high * 0.005))
        return lay(c, "413739", 0.31 * ease(1.4, 2.1, low - high))

    return paint


def stud(m, at, r=0.016, *, R=None, gold=True):
    """A short domed rivet centred on a surface, facing outwards along +Z."""
    m.lathe(
        [(0, -0.18 * r), (r, -0.18 * r), (r, 0.13 * r), (0.71 * r, 0.47 * r), (0, 0.59 * r)],
        10,
        bronze(4) if gold else iron(FORGE),
        at=at,
        R=R if R is not None else spin(0, 90),
        mat="matt",
        density=0.8,
    )


def hoops(m, axis, y, r, length, *, at=(0, 0, 0), copper=False, n=14):
    b = min(length / 4, r * 0.2)
    m.lathe(
        [(0, y), (r - b, y), (r, y + b), (r, y + length - b), (r - b, y + length), (0, y + length)],
        n,
        bronze(1, copper),
        at=at,
        R=axis,
        mat="matt",
    )

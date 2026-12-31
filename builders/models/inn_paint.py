"""The dungeon tavern's finish: matte paint, bold dark grain, pale edges and cool shadows.

Metal is painted too, so nothing shines until the game lights it.
"""

from contextlib import contextmanager

from handpaint import Piece, ease, evaluate, lay, noise, np, ramp, rgb, shade

AXES = {"x": 0, "y": 1, "z": 2}
# How much red, green and blue a deep shadow takes away.
SHADOW = np.array([0.66, 0.58, 0.40])


def tint(c, k):
    """A colour made lighter or darker by 1 + k."""
    return np.clip(shade(rgb(c), k), 0, 255)


def cooled(paint):
    """Warm the faces that look up and let those that look down fall towards blue."""

    def coat(s):
        c = evaluate(paint, s)
        down, up = ease(0.35, -0.9, s.n[:, 1])[:, None], ease(0.2, 1.0, s.n[:, 1])[:, None]
        return c * (1 - down * SHADOW * 0.62) * (1 + up * np.array([0.07, 0.045, 0.0]))

    return coat


class Painted(Piece):
    """A Piece with one matte material, plus a soft sheen for eyes, noses and glass."""

    def __init__(self, sheet, **kw):
        super().__init__(sheet, **{"ao": 0.07, "mat": "matt", "crease": 70, "rough": {"matt": 0.9, "gloss": 0.42}, **kw})
        self.steady = True

    @contextmanager
    def turning(self):
        """Parts that turn over in a clip, such as hands, are painted without a lit side."""
        self.steady = False
        yield self
        self.steady = True

    def _shadow(self, scene, p, n, samples=28):
        dark = (1 - super()._shadow(scene, p, n, samples)[:, :1]) / 0.5
        return 1 - dark * SHADOW

    def _add(self, L, paint, *rest, **kw):
        return super()._add(L, cooled(paint) if self.steady else paint, *rest, **kw)


def strokes(across, along, pitch, wide, seed=0, wander=0.35):
    """Long brush lines, 1 on a line. Each one wavers, swells and breaks off."""
    q = np.column_stack((along * 1.6, across * 9, 0 * along + seed))
    a = across / pitch + wander * noise(q, 1.0, seed, 1)
    line = np.round(a)
    k = np.random.default_rng(seed).uniform(0, 1, 97)[(line.astype(int) * 7) % 97]
    swell = 0.55 + 0.45 * np.sin(along * (9 + 8 * k) + 31 * k)
    return ease(wide * swell, wide * swell * 0.35, np.abs(a - line) * pitch) * ease(0.06, 0.24, swell), (a - line) * pitch


def timber(tone, along="x", across="y", *, plank=0.0, pitch=0.030, seed=0, dark=None, lit=None, bold=1.0):
    """Painted boards: a few dark grain lines, each with a pale one beside it, and lit upper edges."""
    dark, lit = dark or lay(rgb(tone) * 0.42, "2c2440", 0.35), lit or lay(tint(tone, 0.42), "ffd79a", 0.25)
    i, j = AXES[along], AXES[across]

    def paint(s):
        a, b = s.p[:, i], s.p[:, j]
        c = shade(s.fill(tone), 0.07 * noise(s.p, np.where(np.arange(3) == i, 2.0, 11.0), seed, 1))
        if plank:
            k = np.floor(b / plank + 0.5)
            c = shade(c, 0.16 * np.random.default_rng(seed + 5).uniform(-1, 1, 31)[k.astype(int) % 31])
            a = a + 1.7 * k
        line, off = strokes(b, a, pitch, 0.0042, seed)
        c = lay(c, dark, 0.62 * bold * line)
        c = lay(c, lit, 0.30 * bold * ease(0.0030, 0.0012, np.abs(off + 0.0052)) * ease(0.35, 0.7, noise(s.p, np.where(np.arange(3) == i, 3.0, 20.0), seed + 2, 1) + 0.5))
        if plank:
            gap = (b / plank + 0.5 - np.round(b / plank + 0.5)) * plank
            c = lay(c, dark, 0.95 * ease(0.0052, 0.0022, np.abs(gap)))
            c = lay(c, lit, 0.62 * ease(0.0050, 0.0022, np.abs(gap + 0.0085)))
        return lay(c, lit, 0.7 * ease(0.013, 0.003, s.edge) * (0.65 + 0.5 * noise(s.p, 14, seed + 3)))

    return paint


def metal(tone, lit, dark, *, seed=0, lean=(0.9, 1.4, -0.6), turning=False):
    """Painted metal: one broad pale stroke, dark hollows and rubbed edges."""

    def paint(s):
        c = s.fill(tone) if turning else ramp(s.n[:, 1], (-0.9, dark), (-0.1, tint(tone, -0.14)), (0.45, tone), (1.0, tint(tone, 0.10)))
        sweep = np.sin(s.w @ np.array(lean) * 9 + seed) + 0.25 * noise(s.w, 9, seed)
        c = lay(c, lit, 0.42 * ease(0.62, 0.95, sweep))
        c = lay(c, dark, 0.32 * ease(-0.5, -1.0, sweep))
        c = lay(c, lit, 0.35 * ease(0.62, 0.85, noise(s.w, (90, 14, 90), seed + 1, 1)))
        return lay(c, lit, 0.8 * ease(0.0075, 0.002, s.edge))

    return paint


def iron(seed=0):
    return metal("5b6478", "a9b7c6", "2b2c40", seed=seed)


def steel(seed=0):
    return metal("8d99a8", "dfe6e6", "474c63", seed=seed)


def brass(seed=0):
    return metal("c98f34", "f7d88a", "6b3d2c", seed=seed)


def leather(tone, *, seed=0, stitch=None):
    """Worn hide. stitch(s) gives the distance to a line of thread and the way along it."""

    def paint(s):
        c = shade(s.fill(tone), 0.12 * noise(s.w, 20, seed))
        c = lay(c, tint(tone, -0.45), 0.45 * ease(0.45, 0.8, noise(s.w, (26, 70, 26), seed + 1, 1)))
        c = lay(c, lay(tint(tone, 0.6), "ffc98a", 0.2), 0.34 * ease(0.4, 1.0, s.n[:, 1]))
        if stitch:
            far, way = stitch(s)
            c = lay(c, tint(tone, -0.55), 0.7 * ease(0.0068, 0.004, np.abs(far)))
            c = lay(c, "f0d5a0", 0.9 * ease(0.0036, 0.002, np.abs(far)) * (np.sin(way) > -0.2))
        return c

    return paint


__all__ = ["Painted", "brass", "cooled", "iron", "leather", "metal", "steel", "strokes", "timber", "tint"]

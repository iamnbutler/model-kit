"""Sizes, colours and surface finishes shared by the cooking game set.

The room is laid out on 1 m tiles with worktops at 0.9 m. Furniture is life size.
Food and tools are drawn about twice life size so they read from above.
"""

from handpaint import ease, lay, noise, np, ramp, rgb, shade

TOP = 0.9

TEAL, NAVY, CHERRY, CREAM = "1f6b66", "274a63", "b7323a", "f3e3c0"
OAK, WALNUT, PINE = "c98648", "7a4630", "dba765"
STEEL, IRON, BRASS, INK = "bcc5c8", "3a3640", "f0b13c", "2b2a35"
CHINA, BLUE = "fbf4e4", "3f6ea3"
AXES = {"x": 0, "y": 1, "z": 2}


def _table(seed, n=64):
    return np.random.default_rng(seed).uniform(-1, 1, n)


def timber(tone=OAK, along="x", across=None, plank=0.0, seed=0, worn=0.6, grain=1.0, lit=None):
    """Straight-grained wood. Set plank to split it into boards that wide."""
    k = AXES[along]
    j = AXES[across] if across else (2 if k == 0 else 0)
    lit = lit or shade(rgb(tone), 0.24)

    def paint(s):
        _a, b = s.p[:, k], s.p[:, j]
        q = s.p.copy()
        c = s.fill(tone)
        if plank:
            i = np.floor(b / plank + 0.5).astype(int)
            q[:, k] += i * 3.71
            c = shade(c, 0.09 * _table(seed + 5)[i % 64])
            c = lay(c, "a8552f", 0.16 * np.clip(_table(seed + 6)[i % 64], 0, 1))
        f = np.full(3, 34.0)
        f[k] = 1.7
        flow = noise(q, f, seed, 2)
        big = noise(q, np.where(f > 5, 9.0, 0.9), seed + 1, 1)
        c = shade(c, grain * (0.055 * flow + 0.05 * big))
        # Dark growth lines drift with the broad figure of the board.
        line = np.sin((q[:, 3 - k - j] * 0.6 + b + 0.010 * big + 0.004 * flow) * 330)
        c = shade(c, -0.11 * grain * np.clip(line - 0.55, 0, 1) * (0.6 + 0.6 * np.clip(big, -1, 1)))
        end = np.abs(s.n[:, k]) > 0.8
        c = np.where(end[:, None], shade(c, -0.1), c)
        if plank:
            gap = np.abs(b / plank + 0.5 - np.round(b / plank + 0.5)) * plank
            c = lay(c, "4a2618", 0.75 * ease(0.0036, 0.0008, gap))
            c = lay(c, lit, 0.3 * ease(0.009, 0.004, gap) * ease(0.003, 0.0045, gap))
        return lay(c, lit, worn * ease(0.013, 0.001, s.edge) * (0.75 + 0.35 * flow))

    return paint


def enamel(tone=TEAL, lit=None, worn=0.6, under="d9b98a", chips=0.5, seed=0, brush="y"):
    """Brushed paint with pale rubbed edges and a few chips down to the primer."""
    lit = lit or shade(rgb(tone) * 0.86 + 34, 0.12)

    def paint(s):
        f = np.full(3, 46.0)
        f[AXES[brush]] = 3.0
        c = shade(s.fill(tone), 0.035 * noise(s.w, f, seed, 2) + 0.045 * noise(s.w, 4.0, seed + 1))
        rub = ease(0.012, 0.0015, s.edge)
        c = lay(c, lit, worn * rub * (0.7 + 0.4 * noise(s.w, 14, seed + 2)))
        chip = ease(0.42, 0.62, noise(s.w, 38, seed + 3, 2)) * ease(0.007, 0.002, s.edge)
        return lay(c, under, chips * chip)

    return paint


def steel(tone=STEEL, along="x", seed=0, bright=1.0):
    """Brushed metal with a broad painted reflection."""

    def paint(s):
        f = np.full(3, 150.0)
        f[AXES[along]] = 2.5
        c = shade(s.fill(tone), 0.035 * noise(s.w, f, seed, 1))
        sweep = np.sin((s.w[:, 0] * 0.8 + s.w[:, 1] * 1.5 - s.w[:, 2] * 0.7) * 5.2 + 0.6)
        c = shade(c, 0.07 * bright * sweep + 0.02 * noise(s.w, 5, seed + 1))
        c = lay(c, "8a97a4", 0.3 * ease(0.1, -0.7, s.n[:, 1]))
        return lay(c, "f4f8f6", 0.65 * ease(0.009, 0.001, s.edge))

    return paint


def brass(tone=BRASS, seed=0):
    def paint(s):
        c = ramp(s.n[:, 1], (-1, "9c5f22"), (-0.2, "d08d2c"), (0.35, tone), (1, "ffd980"))
        return shade(c, 0.03 * noise(s.w, 30, seed))

    return paint


def iron(tone=IRON, seed=0, lit="6b6675"):
    """Dark cast metal, a little violet in the light."""

    def paint(s):
        c = shade(s.fill(tone), 0.07 * noise(s.w, 40, seed, 2) + 0.1 * s.n[:, 1])
        return lay(c, lit, 0.55 * ease(0.009, 0.001, s.edge))

    return paint


def china(tone=CHINA, seed=0):
    def paint(s):
        c = shade(s.fill(tone), 0.018 * noise(s.w, 9, seed))
        return lay(c, "d9c9b4", 0.4 * ease(0.0, -0.8, s.n[:, 1]))

    return paint


def tint(c, k):
    """A colour made lighter or darker by 1 + k."""
    return np.clip(shade(rgb(c), k), 0, 255)


def cloth(tone, second=None, *, check=0.0, stripe=0.0, along="x", seed=0, weave=1.0):
    """Woven fabric, plain, checked or striped. check and stripe are band widths in metres."""

    def paint(s):
        p = s.w
        c = shade(s.fill(tone), 0.035 * noise(p, 7, seed) + 0.03 * weave * noise(p, 95, seed + 1, 1))
        if check:
            a, b = (np.floor(p[:, i] / check) % 2 for i in (0, 2))
            wall = np.abs(s.n[:, 1]) < 0.6
            b = np.where(wall, np.floor(p[:, 1] / check) % 2, b)
            a = np.where(wall & (np.abs(s.n[:, 0]) > 0.7), np.floor(p[:, 2] / check) % 2, a)
            c = lay(c, second, 0.5 * a + 0.5 * b)
        if stripe:
            q = p[:, AXES[along]] / stripe
            c = lay(c, second, ease(0.46, 0.54, np.abs((q / 2) % 1 - 0.5) * 2))
        return c

    return paint

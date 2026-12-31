"""The players' wardrobe: one big simple shape each, in at most two colours.

Every piece is modelled in place on the player, and its origin is the node it sits on, so it
drops onto that node with no offset. Its colours are the materials `main` and `trim`, painted
in neutral shades like the body, so each can be changed with one value.
"""

from handpaint import FINISHES, V, X, Y, Z, cos, ease, lay, noise, np, pi, rot, shade, sin
from inn_player import BUILD, SIDES, Player, linear, paint, tinted
from inn_shapes import ball, course, limb

FINISHES.update({k: (0.0, 0.9, {}) for k in ("main", "trim")})


def brushed(tone, seed=0, brush=0.05):
    """Broad, soft strokes on the smaller wardrobe pieces."""
    return lambda s: shade(s.fill(tone), brush * noise(s.w, (5, 9, 5), seed, 2))


def under(tone, main):
    """The paint that shows as a tone on a material whose colour is main."""
    k = np.clip(np.array(linear(tone)) / np.array(linear(main)), 0, 1)
    return 255 * np.where(k <= 0.0031308, 12.92 * k, 1.055 * k ** (1 / 2.4) - 0.055)


class Wear(Player):
    """An accessory for one node of the player."""

    def __init__(self, node, tones, b=BUILD, sheet=(384, 384)):
        super().__init__(sheet, mat="main")
        self.node, self.tones, self.b = node, tones, b

    def worn(self):
        """Lengths inside are measured from the player's feet."""
        return self.at(-self.b.nodes[self.node])

    def glb(self, name, mood="rest", look=None):
        return tinted(super(Player, self).glb(name, mood), {**self.tones, **(look or {})})


# Hats


def paddle(m, at, way, long, wide, thick, coat, *, hole=0.018, soft=0.007):
    """A flat handle with a round end and a hole to hang it by. It runs from at along way, and its broad face looks up."""
    root, end = wide
    c, up = long - end, np.cross(X, way)
    turn = np.radians(np.arange(180 / 8, 180, 180 / 8))
    x = np.r_[root, (root + end) / 2, end, end * np.cos(turn), -end, -(root + end) / 2, -root]
    y = np.r_[0, c / 2, c, c + end * np.sin(turn), c, c / 2, 0]
    edge = np.column_stack((x, y))
    # In from the edge by the width of its soft corner, and round the hole with the same number of points.
    ways = np.roll(edge, -1, 0) - np.roll(edge, 1, 0)
    inside = edge + soft * np.column_stack((-ways[:, 1], ways[:, 0])) / np.linalg.norm(ways, axis=1)[:, None]
    a = -pi / 2 + (np.arange(len(edge)) + 0.5) * 2 * pi / len(edge)
    ring = lambda r: np.column_stack((r * np.cos(a), c + r * np.sin(a)))  # noqa: E731
    low = thick - soft
    rows = [(edge, -low), (edge, low), (inside, thick), (ring(hole + soft), thick), (ring(hole), low), (ring(hole), -low), (ring(hole + soft), -thick), (inside, -thick), (edge, -low)]
    P = np.array([at + np.outer(q[:, 0], X) + np.outer(q[:, 1], way) + t * up for q, t in rows])
    m.grid(np.concatenate((P, P[:, :1]), 1), coat, crease=60)


def pan(b=BUILD):
    """A shallow copper saucepan, upside down and tipped back, with a flat handle that rises behind."""
    shine = "f3b98d"
    m, r, k = Wear("hat", dict(main=shine, trim="fbd0b0")), b.r, b.scale
    copper, dark = under("b8683e", shine), under("7e3f28", shine)

    def metal(s):
        """Polished copper. Whichever side faces you has one broad bright patch, and so has the base."""
        x, y, z = (s.p / r).T
        out, far = np.hypot(x, z), np.abs((np.degrees(np.arctan2(x, z)) + 24 + 90) % 180 - 90)
        # On the base it is a crescent along one side.
        way = np.degrees(np.arctan2(x, z)) - 58
        flat, wall = ease(1.0, 0.62, np.abs(out - 0.50) / (0.17 * np.sqrt(np.clip(1 - (way / 62) ** 2, 1e-6, 1)))) * (np.abs(way) < 61), ease(25, 17, far) * ease(0.10, 0.22, y) * ease(0.60, 0.50, y)
        c = lay(s.fill(copper), dark, np.where(out < 0.80, 0.25 * ease(0.45, 0.80, out), np.maximum(0.85 * ease(0.26, 0.09, y), 0.60 * ease(48, 90, far))))
        c = lay(c, "ffffff", 0.42 * np.exp(-(((y - 0.675) / 0.030) ** 2)) * ease(0.74, 0.80, out))
        return shade(lay(c, "ffffff", 0.92 * np.where(out < 0.80, flat, wall)), 0.02 * noise(s.w, (9, 4, 9), 12))

    def handled(s):
        c = lay(s.fill(copper), dark, 0.85 * ease(0.1, -0.6, s.n[:, 1]))
        return lay(c, "ffffff", 0.80 * ease(0.014, 0.004, np.abs(s.p[:, 0] + 0.012 * k)) * ease(0.3, 0.7, s.n[:, 1]))

    # The rim's plane, measured from the middle of the head.
    with m.worn(), m.at(b.middle, rot(-17, X)), m.at((0, 0.445 * r, 0)):
        turned = lambda wall, coat, **kw: m.lathe([(x * r, y * r) for x, y in wall], 32, coat, **kw)  # noqa: E731
        turned([(0.790, 0.160), (0.925, 0.150), (0.935, 0.0)], metal)
        turned([(0.935, 0.0), (0.952, -0.034), (0.994, -0.046), (1.036, -0.020), (1.040, 0.030), (1.008, 0.066), (0.958, 0.080)], paint(14, deep=0.05), mat="trim", crease=60)
        turned([(0.958, 0.080), (0.948, 0.30), (0.930, 0.48), (0.900, 0.590), (0.840, 0.665), (0.745, 0.705), (0.600, 0.716), (0, 0.718)], metal, crease=60)
        up = np.radians(54)
        paddle(m, V(0, 0.36 * r, -0.88 * r), V(0, sin(up), -cos(up)), 0.300 * k, (0.040 * k, 0.060 * k), 0.021 * k, handled, hole=0.020)
    return m


# Outfits


def on_body(b, across, t, lift):
    """A point off the front of the body: degrees round from the front, and a height from 0 at its bottom to 1 at the head."""
    y, a = b.waist(t), np.radians(across)
    r = b.girth(y) + lift
    return np.stack((r * np.sin(a), np.full_like(a, y), r * np.cos(a)), -1)


def apron(b=BUILD):
    """A cream bib apron with one stripe near its hem, tied behind in one fat bow."""
    m, up = Wear("outfit", dict(main="ead2b3", trim="3f4f78")), 0.010
    # Its height on the body and how far round it reaches, from the hem to the top of the bib.
    cut = [(0.10, 116), (0.16, 118), (0.225, 120), (0.30, 121), (0.38, 121), (0.445, 118), (0.490, 101), (0.530, 81), (0.575, 63), (0.625, 51), (0.69, 43), (0.77, 38), (0.855, 36)]
    widest = 0.34

    def row(t, reach, lift, n=20):
        a = np.linspace(-reach, reach, n + 1)
        # Below the belly the cloth hangs straight in front and flares a little, and tucks in behind.
        hang = (b.wide / 2 - b.girth(b.waist(t)) + 0.055 * (widest - t)) * ease(150, 60, np.abs(a)) if t < widest else 0.0
        return on_body(b, a, t, lift + hang)

    cloth, plain = paint(21, deep=0.05), paint(22, deep=0.05)
    with m.worn():
        out = np.array([row(t, a, up) for t, a in cut])
        for lo, hi, mat, coat in ((0, 1, "main", cloth), (1, 2, "trim", plain), (2, len(cut) - 1, "main", cloth)):
            m.grid(out[lo : hi + 1], coat, mat=mat, crease=80)
        under = np.array([row(t, a, up - 0.012) for t, a in cut])
        m.grid(under[:2], cloth, mat="main", flip=True, crease=80, density=0.4)
        edge = lambda q: np.vstack((q[0], q[1:, -1], q[-1, -2::-1], q[-2::-1, 0]))  # noqa: E731
        m.grid(np.array([edge(under), edge(out)]), cloth, mat="main", crease=80, density=0.6)
        strip(m, b, [(a, 0.375, 0.445) for a in np.linspace(114, 246, 9)], up - 0.002, cloth)
        for s in (1, -1):
            lean(m, b, s, up - 0.002, cloth)
        bow(m, on_body(b, np.array(180.0), 0.375, up + 0.010), cloth)
    return m


def bow(m, at, coat):
    """Two plump loops, a round knot and two short tails, on the back."""
    gathered = lambda s: coat(s) * (1 - 0.20 * ease(0.062, 0.016, np.linalg.norm(s.p, axis=1)))[:, None]  # noqa: E731
    loop = [(0.018, 0.004), (0.054, 0.034), (0.082, 0.086), (0.096, 0.140), (0.093, 0.182), (0.072, 0.214), (0.038, 0.231), (0, 0.235)]
    with m.at(at, rot(180, Y) @ rot(-14, X)):
        for s in (1, -1):
            m.lathe(loop, 12, gathered, at=(0, 0, 0.012), R=rot(-s * 94, Z), shape=lambda a, r, y: (r * np.sin(a), y, 0.74 * r * np.cos(a)), crease=180)
            m.tube([(s * 0.010, -0.016, 0.004), (s * 0.026, -0.068, 0.016), (s * 0.048, -0.116, 0.008)], [0.024, 0.036, 0.041], coat, 6, smooth=False, squash=0.42, ref=X, ends=(False, True), crease=180)
        ball(m, (0, 0, 0.012), 0.044, coat, flat=(1, 1.1, 0.85), n=8, crease=180)


def strip(m, b, cuts, up, coat):
    """A band round the body. Each cut is degrees round, and its lower and upper heights."""
    rows = [np.array([on_body(b, np.array(float(a)), t, lift) for a, t, lift in line]) for line in ([(a, lo, 0.0) for a, lo, _ in cuts], [(a, lo, up) for a, lo, _ in cuts], [(a, hi, up) for a, _, hi in cuts], [(a, hi, 0.0) for a, _, hi in cuts])]
    m.grid(np.array(rows), coat, mat="main", crease=40)


def lean(m, b, s, up, coat):
    """One strap from behind the top of the bib to the neck."""
    t = np.linspace(0.825, 0.995, 4)
    lines = [np.array([on_body(b, np.array(float(s * a)), q, lift) for q in t]) for a, lift in ((35, 0.0), (35, up), (21, up), (21, 0.0))]
    P = np.array(lines[:: -s]).transpose(1, 0, 2)
    m.grid(P, coat, mat="main", crease=40)


# Neck


def broadside(line, up=(0, 0.80, -0.60)):
    """The way a ribbon's width runs along a line, for its broad side to look up and back."""
    p, far = course(line)

    def side(t):
        i = np.clip(np.searchsorted(far, t * far[-1]), 1, len(p) - 1)
        return np.cross(up, p[i] - p[i - 1])

    return side


def scarf(b=BUILD):
    """A chunky scarf wound twice round the neck. Two fat tails lift off the back and sweep out to the left."""
    m, k = Wear("neck", dict(main="d59a35")), b.scale
    wool = paint(31, deep=0.14)
    y = b.neck
    low, high = (0.172 * k, y - 0.080 * k), (0.160 * k, y - 0.008 * k)
    roll = lambda c, w, h, turns: [(c[0] + w * k * cos(a), c[1] + h * k * sin(a)) for a in np.radians(turns)]  # noqa: E731
    with m.worn():
        with m.at((0, y - 0.04 * k, 0), rot(5, X)), m.at((0, -y + 0.04 * k, 0)):
            m.lathe([(0.12 * k, low[1] - 0.030 * k), *roll(low, 0.052, 0.050, (-85, -50, -15, 20, 52)), *roll(high, 0.046, 0.044, (-38, -8, 24, 58, 95)), (0.11 * k, high[1] + 0.030 * k)], 24, wool, mat="main", crease=180)
        for s in (1, -1):
            sweep = ((0.095, 0.074, 0.156), (0.165, 0.180, 0.212), (0.255, 0.265, 0.232), (0.350, 0.312, 0.226), (0.425, 0.318, 0.212)) if s > 0 else ((0.000, 0.086, 0.176), (0.035, 0.190, 0.275), (0.100, 0.268, 0.355), (0.190, 0.305, 0.412), (0.255, 0.285, 0.440))
            line = [V(x, -y, -z) * k + V(0, b.neck, 0) for x, y, z in sweep]
            limb(m, f"Tail {SIDES[s]}", line, 3, lambda q: (0.045 + 0.027 * q) * k, lambda q: 0.026 * k, wool, side=broadside(line), n=8, rows=3, square=0.75, tip=2.3, blunt=0.5)
    return m


WARDROBE = {"pan": pan, "apron": apron, "scarf": scarf}

__all__ = ["WARDROBE", "Wear", "apron", "pan", "scarf"]
